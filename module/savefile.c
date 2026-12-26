/* savefile.c: the mod's own save files in the game (notes/mod-save-format.md "In the module"; modsave.c does the
 * split and the merge). GU's save image is the save scene's buffer (5,159,064 B: the 3 slots' offsets at +0x10 + 4k,
 * their used bytes at +4..+6, C: NEWSAVE R1). Every path between a live character and its slot's bytes goes through
 * 0x3e0ea4 (pack) and 0x3e0db8 (parse), and every file goes through the save thread's write 0x877c20 / read 0x8778cc.
 *
 * - pack (0x3e0ea4 entry): the slot is marked; the image stays complete.
 * - write (0x877c58, mounted): for a marked slot of the image being written, the split; its file written whole (in
 *   the commit GU makes after its own write), then the slot cleaned in place, link record "split". If the file can't
 *   be written, the slot stays complete and its link record says "full" (today's layout; the next save tries again).
 *   One file per GU write at most: a second changed slot stays complete this time (the journal holds about 5 blocks
 *   past GU's own file).
 * - read (0x877b60, still mounted): after GU read `system` (or `system_backup`, which GU writes from the same buffer
 *   and reads when `system` is damaged), each slot's file goes to a cache, which then mirrors the file on disk (the
 *   write updates it); the image's marks are dropped (they never split bytes that came from disk).
 * - parse (0x3e0db8 entry / 0x3e0e64): a slot whose link says "split" gets its cached file merged in before GU parses
 *   it, and is put back as read right after (the journal), so a later write of that buffer is still clean.
 * - A slot whose file exists but could not be read, checked or merged this session never has that file overwritten
 *   (s_keep stays set until the game closes, whatever a later read finds).
 * - D10: the first split of a character from before 3.0.0 first copies GU's file as it is on disk (the save before
 *   the split) to `system_premigration`, once (premigration_copy).
 * - The first save after equipbox_loaded turned weapons of an older save into their tree's levels (#108) first copies
 *   that character's files as last read to `mhgu_de_<slot>_before_trees.bin` (and `.._eq_before_trees.bin`), once
 *   (trees_backup).
 * - The item box's slots 2300..4599 (notes/item-box.md) are in no GU byte: pack snapshots them from the live box (every
 *   pack serializes the live character, its box included, into the slot: 0x3e75f8, so the live box's are that
 *   slot's), the split writes them first as the extension record, the parse's merge hands them to the loader hook
 *   (itembox.c). A slot that can't be split keeps an extension-only file. A slot left "full" (go_full) names a file
 *   that holds them as packed (link state MS_FULL_EXT and its generation: the one on disk when it holds the same, else
 *   one written at the next write of the same image, GU's system_backup and its own commit); the parse lays those.
 * - The equipment box's entries 2000..3999 (notes/equip-box.md, notes/mod-save-format.md "The equipment pair"), with
 *   the gate on only: the read takes both pair files of each slot and keeps the one ms_eq_pick takes; the pack
 *   snapshots the live box's entries for a slot of the live character (else the slot's taken file's); the write, for
 *   every marked slot before anything else, runs the pair's split, writes the file not taken when its content changed
 *   (or it is a leftover) and commits it on its own, so the main file stays in GU's commit; the parse merges the pair
 *   after the main file (one journal) and hands its entries to sEquipBox's loader hook (equipbox.c). A slot whose pair
 *   is blocked (a file that may be the named one can't be read) is neither merged nor written this session and its
 *   character's box keeps 2000 entries. With the gate off the pair files are never read, written or deleted. */
#include "port.h"
#include "game.h"
#include "util.h"
#include "modsave.h"
#include "modsave_quests.h"         /* module/build.py: MS_QUESTS[], MS_QUEST_N (tools/modsave.py quest_bits) */

enum { R0, R1, R2, R3, R4, R5, R12, LR };

typedef struct { void *h; } fs_file;
typedef uint32_t (*fs_open_t)(fs_file *out, const char *path, int mode);
typedef uint32_t (*fs_create_t)(const char *path, int64_t size);
typedef uint32_t (*fs_size_t)(int64_t *out, fs_file f);
typedef uint32_t (*fs_read_t)(uint32_t *out, fs_file f, int64_t offset, void *buf, uint32_t size);
typedef uint32_t (*fs_write_t)(fs_file f, int64_t offset, const void *buf, uint32_t size, const int *option);
typedef uint32_t (*fs_flush_t)(fs_file f);
typedef void (*fs_close_t)(fs_file f);
typedef uint32_t (*fs_delete_t)(const char *path);
typedef uint32_t (*fs_commit_t)(const char *mount);
#define fs_open FN(fs_open_t, 0x13f04b4)       /* nn::fs::OpenFile (1 read, 2 write) */
#define fs_create FN(fs_create_t, 0x13f04a8)   /* nn::fs::CreateFile(path, size) */
#define fs_size FN(fs_size_t, 0x13f043c)
#define fs_read FN(fs_read_t, 0x13f0448)
#define fs_write FN(fs_write_t, 0x13f0454)     /* nn::fs::WriteFile(handle, offset, buf, size, const WriteOption &) */
#define fs_flush FN(fs_flush_t, 0x13f0460)
#define fs_close FN(fs_close_t, 0x13f046c)
#define fs_delete FN(fs_delete_t, 0x13f0424)   /* nn::fs::DeleteFile (GU's own import table, as the six above) */
#define fs_commit FN(fs_commit_t, 0x13f0db4)   /* nn::fs::CommitSaveData(mount) (its PLT slot's import, C) */

#define IMAGE_SIZE 0x481D88u        /* MHXX's save image (its file header's blob size; GU: 0x4eb898) */
#define SLOTS 3
#define JOURNAL (96u * 1024u)
#define ASIDE_CAP 2048u

static const struct ms_quest s_quests[] = MS_QUESTS;

static uint8_t s_cache[SLOTS][MS_FILE_SIZE], s_out[MS_FILE_SIZE], s_journal[JOURNAL], s_aside[SLOTS][ASIDE_CAP];
static uint32_t s_cache_n[SLOTS];          /* bytes read (0: no file) */
static uint8_t s_cache_state[SLOTS];       /* 0 none, 1 read, 2 could not be read (keep it) */
static uint8_t s_keep[SLOTS];              /* this session never overwrites that slot's file */
static uint32_t s_aside_n[SLOTS], s_link[SLOTS], s_gen[SLOTS], s_body[SLOTS];   /* s_body: FNV of the last file's records */
static volatile uint32_t s_marked_image;   /* the image whose slots s_marked holds */
static volatile uint8_t s_marked[SLOTS];
static uint8_t *s_merged;                  /* the slot a parse merged into (put back at 0x3e0e64) */
static uint8_t s_ext[MS_EXT_BYTES];        /* the item box's slots 2300.. the parse's merge found (save_parsed_ext) */
static uint8_t s_ext_live[SLOTS][MS_EXT_BYTES];   /* the same of the live box when slot k was last packed */
static uint32_t s_packed_k;                /* the slot packed last: the write takes it first (one file per commit) */
static uint8_t s_ext_ready;                /* s_ext holds a full slot's slots 2300.. from its file (no merge) */
/* whose character the live box is: the slot parsed last (every box load is a slot's parse: 0x19a4ec's one caller
 * 0x3e77b0 is 0x3e0db8's), OWNER_NEW after GU's new-character init, -1 when unknown. Every pack serializes the live
 * character (0x3e75f8), but only a slot of the live character's takes the live box's slots 2300.. */
#define OWNER_NEW SLOTS
static int s_box_owner = -1;
static uint8_t s_ext_disk[MS_EXT_BYTES];   /* the same from a slot's file on disk, compared by go_full */
static uint8_t s_pending[SLOTS];           /* MS_FULL_EXT slots whose file the next write of the image writes */
static uint32_t s_jlen;
static uint32_t s_box_entries;             /* the equipment box's entries this session: 0 until the first read */

/* the equipment pair, gate on: one block from sEquipBox's heap at the first read (equipbox_alloc) */
static uint8_t *s_eqf[SLOTS];              /* the pair file ms_eq_pick took for slot k (MS_EQ_FILE_SIZE) */
static uint8_t *s_eq_spare;                /* the other file's read, the split's output; swapped in when written */
static uint8_t *s_eq_live[SLOTS];          /* entries 2000.., sets 40.. as slot k was last packed (MS_EQ_DATA) */
static uint8_t *s_eq_entries;              /* the parse's merge: entries 2000.., sets 40.. for the loader hooks */
static uint32_t s_eqf_n[SLOTS];            /* bytes used of the taken file, 0 = none */
static uint32_t s_eq_to[SLOTS], s_eq_seq[SLOTS];   /* the next write's file (0 / 1) and sequence */
static uint8_t s_eq_leftover[SLOTS];       /* the file not taken is newer than the taken one: write it at the next save */
static uint8_t s_eq_blocked[SLOTS];        /* neither merged nor written this session, its box at 2000 entries */
static uint8_t s_trees[SLOTS];             /* weapons of slot k's box became tree levels: trees_backup before its write */
static uint8_t s_eq_ready;                 /* s_eq_entries holds the parsed slot's entries */

static void path_of(char *p, uint32_t k)   /* GU's own form: savedata:\system */
{
    const char *s = "savedata:\\mhgu_de_";
    while (*s) *p++ = *s++;
    *p++ = (char)('1' + k);
    s = ".bin";
    while (*s) *p++ = *s++;
    *p = 0;
}

/* the pair's files: savedata:\mhgu_de_<slot>_eq0.bin / _eq1.bin */
static void pair_path(char *p, uint32_t k, uint32_t which)
{
    path_of(p, k);
    while (*p != '.') p++;
    const char *s = "_eq0.bin";
    for (uint32_t i = 0; s[i]; i++) p[i] = i == 3 ? (char)('0' + which) : s[i];
    p[8] = 0;
}

static int name_is(const char *a, const char *b)
{
    while (*a && *a == *b) a++, b++;
    return *a == *b;
}

/* slot k of an image whose slot starts at ptr, or -1 */
static int slot_of(uint32_t base, uint32_t ptr)
{
    if (!base || ptr < base || ptr >= base + IMAGE_SIZE) return -1;
    for (int k = 0; k < SLOTS; k++) {
        uint32_t off = FIELD(uint32_t, base, 0x10 + 4 * k);
        if (off && off + MS_SLOT_SIZE <= IMAGE_SIZE && base + off == ptr) return k;
    }
    return -1;
}

static uint8_t *slot_ptr(uint32_t base, int k)
{
    uint32_t off = FIELD(uint32_t, base, 0x10 + 4 * k);
    return off && off + MS_SLOT_SIZE <= IMAGE_SIZE ? (uint8_t *)(uintptr_t)(base + off) : 0;
}

static uint32_t tick(void)
{
    uint32_t hi, lo = systick(&hi);
    return lo ^ (hi << 7);
}

static uint32_t tick0(void) { return systick(0); }

static uint32_t us_since(uint32_t t0) { return (systick(0) - t0) / 192u * 10u; }

/* ---------------------------------------------------------------------------------------------- pack */

/* the stacks of an extension (slots 2300..), for the log */
static uint32_t ext_stacks(const uint8_t *x)
{
    uint32_t n = 0;
    for (uint32_t i = 0; i < MS_EXT_BYTES; i += 4) n += x[i] || x[i + 1];
    return n;
}

/* the pair's entries 2000.. for slot k as packed (gate on): the live box's when it is that slot's character, else
 * what the slot's taken pair file holds (the slot, before GU packs it, linked as that file), else none */
static void eq_pack(uint32_t base, uint32_t k, int live)
{
    uint32_t used, link, seq, n = 0, sn = 0, slink, gen, state;
    if (live) {
        equipbox_live(s_eq_live[k]);
        return;
    }
    uint8_t *slot = slot_ptr(base, (int)k);
    int own = slot && s_eqf_n[k] && ms_link(slot, &slink, &gen, &state) &&
              !ms_eq_parse(s_eqf[k], s_eqf_n[k], &used, &link, &seq, &n, &sn) && link == slink;
    for (uint32_t i = 0; i < MS_EQ_BYTES; i++) s_eq_live[k][i] = own && i < 36 * n ? s_eqf[k][MS_HEADER + i] : 0;
    for (uint32_t i = 0; i < MS_EQ_SET_BYTES; i++)
        s_eq_live[k][MS_EQ_BYTES + i] = own && i < MS_EQ_SET * sn ? s_eqf[k][MS_HEADER + 36 * n + i] : 0;
    logf("mhgu-de: save: slot %u packed while the live box is another's: its equipment entries past 1999 and My Sets "
         "past 40 from %s", k + 1, own ? "its taken pair file" : "nowhere (none)");
}

/* 0x3e0ea4(scene, stream {vtable, bit, pointer, image}, flag): one character packed into its slot */
int save_pack_c(uint32_t *regs)
{
    uint32_t st = regs[R1], base = st ? FIELD(uint32_t, st, 12) : 0;
    int k = st ? slot_of(base, FIELD(uint32_t, st, 8)) : -1;
    if (k < 0) return 0;
    if (s_marked_image != base) {
        for (int j = 0; j < SLOTS; j++) s_marked[j] = s_pending[j] = 0;
        s_marked_image = base;
    }
    s_marked[k] = 1;
    s_packed_k = (uint32_t)k;
    if (s_eq_live[0]) eq_pack(base, (uint32_t)k, s_box_owner == k || s_box_owner == OWNER_NEW);
    if (s_box_owner == k || s_box_owner == OWNER_NEW) {
        const uint8_t *x = itembox_ext_live();
        for (uint32_t i = 0; i < MS_EXT_BYTES; i++) s_ext_live[k][i] = x[i];
        s_box_owner = k;
        return 0;
    }
    /* another character's live box: the slot keeps what its own file holds for it (the slot, before GU packs it,
     * names that file as the parse would take it), else none */
    uint8_t *slot = slot_ptr(base, k);
    uint32_t link, gen, state, used, flink, fgen, h;
    int own = slot && ms_link(slot, &link, &gen, &state) && s_cache_state[k] == 1 &&
              !ms_parse(s_cache[k], s_cache_n[k], &used, &flink, &fgen, &h) && link == flink &&
              (state == MS_SPLIT || (state == MS_FULL_EXT && gen == fgen)) && ms_ext(s_cache[k], used, s_ext_live[k]) == 1;
    if (!own)
        for (uint32_t i = 0; i < MS_EXT_BYTES; i++) s_ext_live[k][i] = 0;
    logf("mhgu-de: save: slot %u packed while the live box is %s%d's: %u item box stack(s) past slot 2299 from %s",
         k + 1, s_box_owner < 0 ? "no known slot" : "slot ", s_box_owner + 1, ext_stacks(s_ext_live[k]),
         own ? "its own file" : "nowhere (none)");
    return 0;
}

/* 0x198da8 (GU's new-character init, from 0x5217d0): the live box is no slot's yet */
void save_box_new(void)
{
    s_box_owner = OWNER_NEW;
}

/* ---------------------------------------------------------------------------------------------- write */

/* path written whole (created once at size). A write never extends a file: one smaller than n (a pair file from before
 * My Sets 40..199, 0x18000 B) is deleted and created again at size; the file written is never the one a load takes */
static int write_path(uint32_t k, const char *path, uint32_t size, const uint8_t *f, uint32_t n)
{
    fs_file h;
    int opt = 0;
    int64_t have = 0;
    int open = !fs_open(&h, path, 2);
    if (open && (fs_size(&have, h) || have < (int64_t)n)) {
        fs_close(h);
        open = 0;
        logf("mhgu-de: save: slot %u: %s holds %u B, %u needed: created again at %u B (delete %x)", k + 1, path,
             (uint32_t)have, n, size, fs_delete(path));
    }
    if (!open) {
        uint32_t r = fs_create(path, size);
        if (r || fs_open(&h, path, 2)) {
            logf("mhgu-de: save: slot %u: %s could not be created (%x)", k + 1, path, r);
            return 0;
        }
    }
    uint32_t r = fs_write(h, 0, f, n, &opt);
    if (!r) r = fs_flush(h);
    fs_close(h);
    if (r) logf("mhgu-de: save: slot %u: writing %s failed (%x)", k + 1, path, r);
    return !r;
}

static int write_file(uint32_t k, const uint8_t *f, uint32_t n)
{
    char path[40];
    path_of(path, k);
    return write_path(k, path, MS_FILE_SIZE, f, n);
}

#define PREMIGRATION "savedata:\\system_premigration"

/* D10: GU's file as it is on disk, the save from before the first split, copied to system_premigration, once (an
 * existing copy is kept). GU imports no free-space call, so the copy is tried: where the save's size is enforced (a
 * Switch: GU's two files and about 170 KB, NEWSAVE A2) CreateFile is expected to refuse it (G: untested) and the
 * split goes on without it. A copy that breaks halfway is deleted. s_out is the buffer: the split fills it next. */
static void premigration_copy(void)
{
    static int s_tried;
    fs_file in, out;
    int64_t size = 0, at = 0;
    int opt = 0;
    if (s_tried) return;
    s_tried = 1;
    if (!fs_open(&out, PREMIGRATION, 1)) {
        fs_close(out);
        logf("mhgu-de: save: %s is there already: kept", PREMIGRATION);
        return;
    }
    uint32_t r = fs_open(&in, "savedata:\\system", 1);
    if (r) {
        logf("mhgu-de: save: system could not be opened for the copy (%x): migrating without it", r);
        return;
    }
    if ((r = fs_size(&size, in)) || size <= 0) {
        fs_close(in);
        logf("mhgu-de: save: system's size unknown (%x): migrating without the copy", r);
        return;
    }
    if ((r = fs_create(PREMIGRATION, size))) {
        fs_close(in);
        logf("mhgu-de: save: no room for %s (%x): migrating without it", PREMIGRATION, r);
        return;
    }
    if ((r = fs_open(&out, PREMIGRATION, 2))) {
        fs_close(in);
        fs_delete(PREMIGRATION);
        logf("mhgu-de: save: %s could not be opened (%x): deleted, migrating without it", PREMIGRATION, r);
        return;
    }
    uint32_t t0 = tick0();
    while (!r && at < size) {
        uint32_t n = size - at > (int64_t)MS_FILE_SIZE ? MS_FILE_SIZE : (uint32_t)(size - at), got = 0;
        r = fs_read(&got, in, at, s_out, n);
        if (!r && got != n) r = 0xFFFFFFFFu;
        if (!r) r = fs_write(out, at, s_out, n, &opt);
        at += n;
    }
    if (!r) r = fs_flush(out);
    fs_close(out);
    fs_close(in);
    if (r) {
        fs_delete(PREMIGRATION);
        logf("mhgu-de: save: the copy to %s failed (%x): deleted, migrating without it", PREMIGRATION, r);
        return;
    }
    logf("mhgu-de: save: %s written: GU's file before the first split (%u bytes, %u us)", PREMIGRATION,
         (uint32_t)size, us_since(t0));
}

static int same_bytes(const uint8_t *a, const uint8_t *b, uint32_t n)
{
    while (n--) if (*a++ != *b++) return 0;
    return 1;
}

/* slot k stays full this save: GU's slot keeps everything, its file is not rewritten in this commit. Its slots 2300..
 * are in no GU byte, so the link names a file holding them as packed: the one on disk when it holds exactly those
 * (its generation), else the one the next write of this image writes (generation + 1, s_pending). A full slot's file
 * is otherwise stale and never merged; only that extension is laid from it (save_parse_c) */
static void go_full(uint8_t *slot, uint32_t k, uint32_t link, uint32_t gen)
{
    uint32_t used, flink, fgen, h, n = ext_stacks(s_ext_live[k]);
    if (!n) {
        ms_set_link(slot, link, gen, MS_FULL);
        return;
    }
    if (s_cache_state[k] == 1 && !ms_parse(s_cache[k], s_cache_n[k], &used, &flink, &fgen, &h) && flink == link &&
        ms_ext(s_cache[k], used, s_ext_disk) == 1 && same_bytes(s_ext_disk, s_ext_live[k], MS_EXT_BYTES)) {
        ms_set_link(slot, link, fgen, MS_FULL_EXT);
        logf("mhgu-de: save: slot %u full: its file (generation %u) holds its %u item box stack(s) past slot 2299 as "
             "they are", k + 1, fgen, n);
        return;
    }
    ms_set_link(slot, link, gen + 1, MS_FULL_EXT);
    s_pending[k] = 1;
    logf("mhgu-de: save: slot %u full: its %u item box stack(s) past slot 2299 go to a file at the next write of this "
         "save (generation %u)", k + 1, n, gen + 1);
}

/* the files go_full left for this write of the same image (GU's system_backup, its own commit): one per commit, 1 =
 * written. The slot stays full in both of GU's files, so the split only computes (the slot unchanged). A slot packed
 * again since is this write's own (its link record is the live character's again) */
static int write_pending(uint32_t base, const char *name)
{
    int written = 0;
    for (uint32_t k = 0; k < SLOTS; k++) {
        if (!s_pending[k]) continue;
        s_pending[k] = 0;
        if (s_marked[k]) continue;
        uint8_t *slot = slot_ptr(base, (int)k);
        uint32_t link, gen, state, left = 0, n_ext = ext_stacks(s_ext_live[k]);
        if (!slot || !ms_link(slot, &link, &gen, &state) || state != MS_FULL_EXT) continue;
        int n = written ? -1 : ms_split(slot, s_ext_live[k], s_quests, MS_QUEST_N, link, gen, s_aside[k], s_aside_n[k],
                                        s_out, MS_FILE_SIZE, 0, &left);
        if (n < 0 || !write_file(k, s_out, (uint32_t)n)) {
            logf("mhgu-de: save: slot %u: its file was not written before %s: its %u item box stack(s) past slot 2299 "
                 "are in no file (the live box keeps them for the next save)", k + 1, name, n_ext);
            continue;
        }
        written = 1;
        for (uint32_t i = 0; i < (uint32_t)n; i++) s_cache[k][i] = s_out[i];
        s_cache_state[k] = 1;
        s_cache_n[k] = (uint32_t)n;
        s_body[k] = ms_fnv(s_out + MS_HEADER, (uint32_t)n - MS_HEADER, link);
        s_link[k] = link;
        s_gen[k] = gen;
        logf("mhgu-de: save: slot %u: its file (generation %u, %u bytes, %u item box stack(s) past slot 2299) written "
             "before %s", k + 1, gen, (uint32_t)n, n_ext, name);
    }
    return written;
}

/* the pair's step for a marked slot (gate on), before any main file: the split of the slot as packed and its entries
 * 2000..; the file not taken written when its content changed or it is a leftover, and committed on its own (GU's
 * file is not written yet, the main file goes into GU's commit after it); then the slot gets the replacements of its
 * indexes past 1999 and names the file holding its entries (the old one when the write failed). Nothing past 1999
 * and no pair: nothing (the slot stays as it is) */
static void eq_write(uint8_t *slot, uint32_t k)
{
    uint32_t link, gen, state, used = 0, flink, tseq = 0, tn, tsn, name = 0;
    if (!ms_link(slot, &link, &gen, &state) && !(link = s_link[k]))
        link = s_link[k] = (tick() * 2654435761u ^ (k + 1) * 0x9E3779B9u) | 1u;   /* as the main split makes one */
    int have = s_eqf_n[k] && !ms_eq_parse(s_eqf[k], s_eqf_n[k], &used, &flink, &tseq, &tn, &tsn) &&
               flink == link;
    int n = ms_eq_split(slot, s_eq_live[k], link, s_eq_seq[k], s_eq_spare, MS_EQ_FILE_SIZE, 0);
    if (n < 0 || (!have && n == (int)MS_HEADER)) return;
    int changed = !have || (uint32_t)n != used || !same_bytes(s_eq_spare + 24, s_eqf[k] + 24, used - 24);
    if (have) name = tseq;
    if (changed || s_eq_leftover[k]) {
        char path[40];
        uint32_t to = s_eq_to[k], seq = s_eq_seq[k], r = 1, en = FIELD(uint16_t, s_eq_spare, 24),
                 esn = FIELD(uint16_t, s_eq_spare, 26);
        pair_path(path, k, to);
        if (write_path(k, path, MS_EQ_FILE_SIZE, s_eq_spare, (uint32_t)n) && (r = fs_commit("savedata")))
            logf("mhgu-de: save: slot %u: committing %s failed (%x)", k + 1, path, r);
        if (!r) {
            uint8_t *t = s_eqf[k];
            s_eqf[k] = s_eq_spare;
            s_eq_spare = t;
            s_eqf_n[k] = (uint32_t)n;
            s_eq_to[k] = 1 - to;
            s_eq_seq[k] = seq + 1;
            s_eq_leftover[k] = 0;
            name = seq;
        }
        logf("mhgu-de: save: slot %u: equipment pair %s (%u bytes, %u entries past 1999, %u sets past 40, sequence "
             "%u%s)%s", k + 1, path, (uint32_t)n, en, esn, seq, changed ? "" : ", a leftover overwritten",
             r ? ": NOT written, the slot keeps naming the file before (what changed past 1999 since is in no file; "
                 "the live box keeps it for the next save)" : " written and committed");
    }
    ms_eq_split(slot, s_eq_live[k], link, name, s_eq_spare, MS_EQ_FILE_SIZE, 1);
}

/* the slot's files as they were read, before the first write of a box whose weapons became tree levels, committed on
 * their own as the pair is. A copy already there is kept: it is the older one. Without room (a Switch may refuse the
 * new file, as premigration_copy) the save goes on: an older core reads a converted weapon as its tree's first step */
static void trees_backup(uint32_t k)
{
    static const char *const ends[2] = { "_before_trees.bin", "_eq_before_trees.bin" };
    const uint8_t *file[2] = { s_cache[k], s_eqf[k] };
    const uint32_t n[2] = { s_cache_n[k], s_eqf_n[k] }, size[2] = { MS_FILE_SIZE, MS_EQ_FILE_SIZE };
    for (uint32_t i = 0; i < 2; i++) {
        char path[48], *p = path;
        fs_file h;
        if (!n[i]) continue;
        path_of(path, k);
        while (*p != '.') p++;
        for (const char *s = ends[i]; (*p = *s); s++) p++;
        if (!fs_open(&h, path, 1)) {
            fs_close(h);
            logf("mhgu-de: save: %s is there already: kept", path);
        } else if (write_path(k, path, size[i], file[i], n[i])) {
            uint32_t r = fs_commit("savedata");
            logf("mhgu-de: save: slot %u: %s written (%u bytes, commit %x)", k + 1, path, n[i], r);
        }
    }
}

/* 0x877c58 (r4 = the save manager, savedata mounted): GU is about to write its fields to the file named at +0xe98 */
int save_write_c(uint32_t *regs)
{
    uint32_t mgr = regs[R4];
    if (!mgr || FIELD(int32_t, mgr, 0xcc4) < 1 || FIELD(uint32_t, mgr, 0x4c) != 0xc || FIELD(uint32_t, mgr, 0x48) != IMAGE_SIZE)
        return 0;
    uint32_t base = FIELD(uint32_t, mgr, 0x44);
    const char *name = (const char *)(uintptr_t)(mgr + 0xe98);
    if (!base || base != s_marked_image) return 0;
    uint8_t linked_before[SLOTS];                  /* D10's test: the pair's split may link the slot */
    for (uint32_t k = 0; k < SLOTS; k++) {
        uint8_t *slot = slot_ptr(base, (int)k);
        uint32_t l, g, st;
        linked_before[k] = slot && ms_link(slot, &l, &g, &st);
        if (s_marked[k] && s_trees[k]) {
            s_trees[k] = 0;
            trees_backup(k);
        }
        if (slot && s_marked[k] && FIELD(uint8_t, base, 4 + k) && s_eq_live[0] && !s_eq_blocked[k]) eq_write(slot, k);
    }
    int written = write_pending(base, name);
    for (uint32_t i = 0; i < SLOTS; i++) {
        uint32_t k = (s_packed_k + i) % SLOTS;
        if (!s_marked[k]) continue;
        s_marked[k] = 0;
        uint8_t *slot = slot_ptr(base, (int)k);
        if (!slot || !FIELD(uint8_t, base, 4 + k)) continue;
        uint32_t link, gen, state, left = 0, has_file = s_cache_n[k] || s_body[k], ext_n = ext_stacks(s_ext_live[k]);
        if (s_keep[k]) {                            /* the live character lacks that file's things: touch nothing */
            logf("mhgu-de: save: slot %u: its file could not be read this session: slot and file left as they are "
                 "(%u item box stack(s) past slot 2299 not saved)", k + 1, ext_n);
            continue;
        }
        int linked = ms_link(slot, &link, &gen, &state);
        if (!linked) link = s_link[k], gen = s_gen[k];
        if (!link) link = (tick() * 2654435761u ^ (k + 1) * 0x9E3779B9u) | 1u;
        if (gen < s_gen[k]) gen = s_gen[k];
        uint32_t t0 = tick0();
        int n = ms_split(slot, s_ext_live[k], s_quests, MS_QUEST_N, link, gen + 1, s_aside[k], s_aside_n[k], s_out,
                         MS_FILE_SIZE, 0, &left);
        if (n < 0) {
            logf("mhgu-de: save: slot %u: not split (the hunter holds an added weapon and the box has no room): full", k + 1);
            ms_set_link(slot, link, gen, MS_FULL);
            continue;
        }
        if (n == (int)MS_HEADER && !has_file) continue;   /* nothing added, no file: GU's slot is already vanilla */
        uint32_t body = ms_fnv(s_out + MS_HEADER, (uint32_t)n - MS_HEADER, link);
        int need = !has_file || body != s_body[k];
        if (need && written) {
            logf("mhgu-de: save: slot %u: a second file in one commit: the slot stays full until its next save", k + 1);
            go_full(slot, k, link, gen);
            continue;
        }
        if (!linked_before[k] && !has_file && n > (int)MS_HEADER) premigration_copy();   /* D10, before the slot is cleaned */
        n = ms_split(slot, s_ext_live[k], s_quests, MS_QUEST_N, link, gen + 1, s_aside[k], s_aside_n[k], s_out,
                     MS_FILE_SIZE, 1, &left);
        if (need && !write_file(k, s_out, (uint32_t)n)) {
            struct ms_stats st;                     /* everything back into the slot: it stays full */
            uint32_t jl, al;                        /* (the extension comes back as split: the same bytes) */
            int r = ms_merge(slot, s_ext_live[k], s_out, (uint32_t)n, s_quests, MS_QUEST_N, s_journal, JOURNAL, &jl,
                             s_aside[k], ASIDE_CAP, &al, &st);
            if (!r) s_aside_n[k] = al;
            logf("mhgu-de: save: slot %u: file not written before %s: the slot keeps everything (merge %d, %u placed, "
                 "%s)", k + 1, name, r, st.placed, st.exact ? "exact" : "NOT exact");
            go_full(slot, k, link, gen);
            continue;
        }
        written |= need;
        if (need) {                                 /* the cache mirrors the file: a parse later this session merges it */
            for (uint32_t i = 0; i < (uint32_t)n; i++) s_cache[k][i] = s_out[i];
            s_cache_state[k] = 1;
        }
        s_cache_n[k] = (uint32_t)n;
        s_body[k] = body;
        s_link[k] = link;
        s_gen[k] = gen + 1;
        s_aside_n[k] = 0;
        logf("mhgu-de: save: slot %u split before %s: %u of %u bytes (link %x, generation %u, slot hash %x), %u "
             "record(s) left in the slot by the budget, %u item box stack(s) past slot 2299, file %s, %u us", k + 1,
             name, (uint32_t)n, MS_FILE_SIZE, link, gen + 1, FIELD(uint32_t, s_out, 24), left, ext_n,
             need ? "written" : "unchanged", us_since(t0));
    }
    return 0;
}

/* ---------------------------------------------------------------------------------------------- read */

#define GATE_PROBE "savedata:\\mhgu_de_gate"
#define EQ_BLOCK (4u * MS_EQ_FILE_SIZE + 4u * MS_EQ_DATA)

/* the pair's buffers, once: without them the box keeps 2000 entries (nothing past 1999 could be saved) */
static void eq_buffers(void)
{
    uint8_t *p = equipbox_alloc(EQ_BLOCK);
    if (!p) {
        s_box_entries = 2000;
        logf("mhgu-de: equip box: NO room for the pair's %u B in sEquipBox's heap: 2000 entries this session, the pair "
             "files untouched", EQ_BLOCK);
        return;
    }
    for (uint32_t k = 0; k < SLOTS; k++) {
        s_eqf[k] = p + k * MS_EQ_FILE_SIZE;
        s_eq_live[k] = p + 4 * MS_EQ_FILE_SIZE + k * MS_EQ_DATA;
        s_eq_seq[k] = 1;                           /* a read that found no save picks nothing: sequence 0 names none */
    }
    s_eq_spare = p + 3 * MS_EQ_FILE_SIZE;
    s_eq_entries = p + 4 * MS_EQ_FILE_SIZE + 3 * MS_EQ_DATA;
    logf("mhgu-de: equip box: the pair's %u B from sEquipBox's heap at %x", EQ_BLOCK, (uint32_t)p);
}

/* the platform gate (notes/equip-box.md): a Switch's save has about 160 KiB free and refuses a 1 MiB file, emulators
 * keep the save in a host folder and take it. Never committed: created and deleted inside GU's read, a probe a crash
 * left behind deleted first */
static void gate_probe(void)
{
#ifdef TEST_EQUIP_GATE_OFF
    s_box_entries = 2000;
    logf("mhgu-de: equip box: TEST_EQUIP_GATE_OFF: no probe, 2000 entries this session (as a Switch)");
#else
    uint32_t stale = !fs_delete(GATE_PROBE), r = fs_create(GATE_PROBE, 1 << 20), d = r ? 0 : fs_delete(GATE_PROBE);
    s_box_entries = r ? 2000 : 4000;
    logf("mhgu-de: equip box: a 1 MiB file in savedata %s (create %x, delete %x%s): %u entries this session",
         r ? "refused" : "taken", r, d, stale ? ", a leftover probe deleted first" : "", s_box_entries);
#endif
    if (s_box_entries == 4000) eq_buffers();
}

uint32_t save_equip_box_entries(void) { return s_box_entries; }

int save_equip_big(void)
{
    return s_box_entries == 4000 && !(s_box_owner >= 0 && s_box_owner < SLOTS && s_eq_blocked[s_box_owner]);
}

/* pair file k / which into buf: its bytes, 0 = none (*exists 0) or not read (*failed set) */
static uint32_t read_pair(uint32_t k, uint32_t which, uint8_t *buf, int *exists, int *failed)
{
    char path[40];
    fs_file h;
    int64_t size = 0;
    uint32_t got = 0;
    pair_path(path, k, which);
    *exists = !fs_open(&h, path, 1);
    if (!*exists) return 0;
    int ok = !fs_size(&size, h) && size >= MS_HEADER;
    uint32_t n = size > (int64_t)MS_EQ_FILE_SIZE ? MS_EQ_FILE_SIZE : (uint32_t)size;
    ok = ok && !fs_read(&got, h, 0, buf, n) && got == n;
    fs_close(h);
    if (ok) return got;
    *failed = 1;
    logf("mhgu-de: save: %s could not be read", path);
    return 0;
}

/* both pair files of slot k after GU's read: the one ms_eq_pick takes for the slot as read is kept, with where the
 * next write goes. A file that can't be read, or a name that may be in a file that is not valid (blocked), blocks
 * the slot's pair until the game closes: never merged nor written, that character's box at 2000 entries */
static void eq_read(uint32_t base, uint32_t k)
{
    uint32_t n0, n1, out[3] = { 0, 1, 0 }, used, link, seq = 0, n = 0, sn = 0;
    int e0, e1, failed = 0, pick = -1;
    uint8_t *slot = slot_ptr(base, (int)k);
    s_eqf_n[k] = 0;
    if (s_eq_blocked[k] || !slot) return;
    n0 = read_pair(k, 0, s_eqf[k], &e0, &failed);
    n1 = read_pair(k, 1, s_eq_spare, &e1, &failed);
    if (!failed) pick = ms_eq_pick(slot, e0 ? s_eqf[k] : 0, n0, e1 ? s_eq_spare : 0, n1, out);
    if (failed || pick == -2) {
        s_eq_blocked[k] = 1;
        logf("mhgu-de: save: slot %u: its equipment pair is blocked (%s): not merged nor written this session, its box "
             "at 2000 entries", k + 1, failed ? "a file could not be read" : "the slot names a file that is not valid");
        return;
    }
    if (pick == 1) {
        uint8_t *t = s_eqf[k];
        s_eqf[k] = s_eq_spare;
        s_eq_spare = t;
    }
    if (pick >= 0 && !ms_eq_parse(s_eqf[k], pick ? n1 : n0, &used, &link, &seq, &n, &sn)) s_eqf_n[k] = used;
    s_eq_to[k] = out[0];
    s_eq_seq[k] = out[1];
    s_eq_leftover[k] = (uint8_t)out[2];
    if (e0 || e1)
        logf("mhgu-de: save: slot %u: equipment pair read (%s%s): %s %u (sequence %u, %u entries past 1999); next "
             "write _eq%u, sequence %u%s", k + 1, e0 ? "_eq0" : "", e1 ? " _eq1" : "", pick < 0 ? "none taken" : "took _eq",
             pick < 0 ? 0 : (uint32_t)pick, seq, n, out[0], out[1], out[2] ? ", a leftover" : "");
}

/* 0x877b60 (r4 = the save manager, still mounted): GU's read of the file named at +0xe98 ended, result at +0x24 */
int save_read_c(uint32_t *regs)
{
    uint32_t mgr = regs[R4];
    if (!mgr || FIELD(int32_t, mgr, 0xcc4) < 1 || FIELD(uint32_t, mgr, 0x48) != IMAGE_SIZE) return 0;
    if (!s_box_entries) gate_probe();
    uint32_t base = FIELD(uint32_t, mgr, 0x44);
    if (base == s_marked_image) {
        for (int j = 0; j < SLOTS; j++) s_marked[j] = s_pending[j] = 0;
        s_marked_image = 0;
    }
    const char *name = (const char *)(uintptr_t)(mgr + 0xe98);
    if (FIELD(uint32_t, mgr, 0x24) || !(name_is(name, "system") || name_is(name, "system_backup"))) return 0;
    for (uint32_t k = 0; k < SLOTS; k++) {
        char path[40];
        fs_file h;
        int64_t size = 0;
        uint32_t got = 0;
        path_of(path, k);
        s_cache_n[k] = 0;
        s_cache_state[k] = 0;
        s_body[k] = 0;
        uint32_t r = fs_open(&h, path, 1);
        if (r) {                                       /* no file (a used slot's open result logged) */
            if (base && FIELD(uint8_t, base, 4 + k)) logf("mhgu-de: save: %s: none after %s (open %x)", path, name, r);
            continue;
        }
        int ok = !fs_size(&size, h) && size >= MS_HEADER && size <= MS_FILE_SIZE &&
                 !fs_read(&got, h, 0, s_cache[k], (uint32_t)size) && got == (uint32_t)size;
        fs_close(h);
        uint32_t used, link, gen, hash;
        if (!ok) {
            s_cache_state[k] = 2;
            s_keep[k] = 1;
            logf("mhgu-de: save: %s could not be read: kept as it is this session", path);
            continue;
        }
        if (ms_parse(s_cache[k], got, &used, &link, &gen, &hash)) {
            s_cache_state[k] = 2;
            s_keep[k] = 1;
            logf("mhgu-de: save: %s is damaged or of a newer format (check word, size, version): not merged, kept as "
                 "it is this session", path);
            continue;
        }
        s_cache_n[k] = used;
        s_cache_state[k] = 1;
        s_body[k] = ms_fnv(s_cache[k] + MS_HEADER, used - MS_HEADER, link);
        if (gen > s_gen[k]) s_gen[k] = gen;
        logf("mhgu-de: save: %s read after %s: %u bytes, link %x, generation %u, slot hash %x", path, name, used, link,
             gen, hash);
    }
    for (uint32_t k = 0; s_eq_live[0] && k < SLOTS; k++) eq_read(base, k);
    return 0;
}

/* ---------------------------------------------------------------------------------------------- parse */

/* the main file merged into slot k before GU parses it */
static void parse_main(uint8_t *slot, int k)
{
    uint32_t link = 0, gen = 0, state = 0, used, flink, fgen, hash;
    int linked = ms_link(slot, &link, &gen, &state);
    if (s_cache_state[k] != 1 || ms_parse(s_cache[k], s_cache_n[k], &used, &flink, &fgen, &hash)) {
        if (linked && state == MS_SPLIT)
            logf("mhgu-de: save: slot %u says split (link %x) but has no readable file: nothing to merge", k + 1, link);
        return;
    }
    if (linked && state == MS_FULL_EXT && link == flink && gen == fgen && ms_ext(s_cache[k], used, s_ext) == 1) {
        s_ext_ready = 1;                               /* GU's slot holds everything else */
        logf("mhgu-de: save: slot %u is full: only its file's %u item box stack(s) past slot 2299 laid (generation %u)",
             k + 1, ext_stacks(s_ext), fgen);
        return;
    }
    if (linked && (state == MS_FULL || state == MS_FULL_EXT)) {
        logf("mhgu-de: save: slot %u is full (state %u, generation %u; its file's %u): file not merged", k + 1, state,
             gen, fgen);
        return;
    }
    if (linked && link != flink) {
        logf("mhgu-de: save: slot %u (link %x) and its file (link %x) are another character's: not merged", k + 1,
             link, flink);
        return;
    }
    if (!linked) {                                     /* a restored save of before the split (D11), or a new character */
        uint8_t probe[64];                             /* any record (or one the tiny budget left) = added things */
        uint32_t left = 0;
        int n = ms_split(slot, 0, s_quests, MS_QUEST_N, flink, fgen, 0, 0, probe, sizeof probe, 0, &left);
        if (n >= 0 && n <= (int)MS_HEADER && !left) {   /* -1: an added weapon held: added things */
            logf("mhgu-de: save: slot %u has no link and nothing added: its file (link %x) is not this character's",
                 k + 1, flink);
            return;
        }
        logf("mhgu-de: save: slot %u has no link but holds added things: merging its file too (D11)", k + 1);
    }
    struct ms_stats ms;
    uint32_t jl = 0, al = 0, t0 = tick0(), h0 = ms_fnv(slot, MS_SLOT_SIZE, 0x811C9DC5u);
    int r = ms_merge(slot, s_ext, s_cache[k], s_cache_n[k], s_quests, MS_QUEST_N, s_journal, JOURNAL, &jl,
                     s_aside[k], ASIDE_CAP, &al, &ms);
    if (r) {
        s_keep[k] = 1;
        logf("mhgu-de: save: slot %u: merge refused (%d): the file is kept as it is this session", k + 1, r);
        return;
    }
    s_aside_n[k] = al;
    s_merged = slot;
    s_jlen = jl;
    s_link[k] = flink;
    logf("mhgu-de: save: slot %u merged (%s, slot hash %x): %u placed, %u moved, %u kept as GU has them, %u aside, "
         "journal %u bytes, %u item box stack(s) past slot 2299, %u us", k + 1, ms.exact ? "exact" : "careful", h0,
         ms.placed, ms.moved, ms.kept, ms.aside, jl, ext_stacks(s_ext), us_since(t0));
    return;
}

/* the pair after the main merge (gate on): its records back where GU's slot still holds the replacements, its
 * journal right after the main one (one ms_restore at 0x3e0e64), its entries to sEquipBox's loader hook */
static void parse_pair(uint8_t *slot, uint32_t k)
{
    struct ms_stats ms;
    uint32_t link, gen, state, used, flink, seq, n, sn, jl = 0;
    if (!s_eqf_n[k] || !ms_link(slot, &link, &gen, &state) ||
        ms_eq_parse(s_eqf[k], s_eqf_n[k], &used, &flink, &seq, &n, &sn) || flink != link)
        return;
    /* s_merged: parse_main's ms_merge ran on this slot, so its moved pieces are this slot's */
    int r = ms_eq_merge(slot, s_eq_entries, s_eqf[k], s_eqf_n[k], s_merged == slot, s_journal + s_jlen,
                        JOURNAL - s_jlen, &jl, &ms);
    if (r) {
        s_eq_blocked[k] = 1;
        logf("mhgu-de: save: slot %u: equipment pair merge refused (%d): not merged nor written this session, its box at "
             "2000 entries", k + 1, r);
        return;
    }
    if (!s_merged && !s_ext_ready)                 /* save_parsed_ext reads s_ext when s_merged is set */
        for (uint32_t i = 0; i < MS_EXT_BYTES; i++) s_ext[i] = 0;
    s_jlen += jl;
    s_merged = slot;
    s_eq_ready = 1;
    logf("mhgu-de: save: slot %u: equipment pair merged (sequence %u): %u entries past 1999, %u sets past 40, %u placed, "
         "%u kept as GU has them, journal %u bytes", k + 1, seq, n, sn, ms.placed, ms.kept, jl);
}

/* 0x3e0db8(scene, stream): one slot parsed into the live character */
int save_parse_c(uint32_t *regs)
{
    uint32_t st = regs[R1], base = st ? FIELD(uint32_t, st, 12) : 0;
    int k = st ? slot_of(base, FIELD(uint32_t, st, 8)) : -1;
    s_merged = 0;
    s_ext_ready = 0;
    s_eq_ready = 0;
    s_jlen = 0;
    s_box_owner = k;
    if (k < 0) return 0;
    uint8_t *slot = slot_ptr(base, k);
    parse_main(slot, k);
    if (s_eq_live[0] && !s_eq_blocked[k]) parse_pair(slot, (uint32_t)k);
    return 0;
}

const uint8_t *save_parsed_ext(void) { return s_merged || s_ext_ready ? s_ext : 0; }

const uint8_t *save_parsed_eq(void) { return s_eq_ready ? s_eq_entries : 0; }

/* 0x3e0e64: right after the slot's parse (0x3e77b0): the slot back as read */
int save_parsed_c(uint32_t *regs)
{
    (void)regs;
    itembox_loaded();
    if (equipbox_loaded() && s_box_owner >= 0 && s_box_owner < (int)SLOTS) s_trees[s_box_owner] = 1;
    s_ext_ready = 0;
    s_eq_ready = 0;
    if (!s_merged) return 0;
    ms_restore(s_merged, s_journal, s_jlen);
    s_merged = 0;
    return 0;
}
