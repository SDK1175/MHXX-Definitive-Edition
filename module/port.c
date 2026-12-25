/* port.c: the ported monsters' data files, installed check, file IDs and quest ownership (port.h).
 *
 * Files are read through main's nn::fs import stubs (dump/gu_plt.json); GU mounts its RomFS as "app" (MountRom
 * calls 0xb860f4 / 0xb86228, name "app" at 0x157aadf), so mod RomFS files are app:/nativeNX/... too. The first
 * caller loads a data file, whatever its thread (an atomic state per monster); the first hooks that need data run
 * at boot (rItemData load), long after the mount. */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"
#include "frenzy.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

typedef struct { void *h; } fs_file;
typedef uint32_t (*fs_entry_type_t)(uint32_t *type, const char *path);
typedef uint32_t (*fs_open_t)(fs_file *out, const char *path, int mode);
typedef uint32_t (*fs_size_t)(int64_t *out, fs_file f);
typedef uint32_t (*fs_read_t)(uint32_t *out, fs_file f, int64_t offset, void *buf, uint32_t size);
typedef void (*fs_close_t)(fs_file f);
#define fs_entry_type FN(fs_entry_type_t, 0x13f049c)   /* nn::fs::GetEntryType */
#define fs_open FN(fs_open_t, 0x13f04b4)               /* nn::fs::OpenFile (mode 1 = read) */
#define fs_size FN(fs_size_t, 0x13f043c)               /* nn::fs::GetFileSize */
#define fs_read FN(fs_read_t, 0x13f0448)               /* nn::fs::ReadFile(size_t *, handle, offset, buf, size) */
#define fs_close FN(fs_close_t, 0x13f046c)             /* nn::fs::CloseFile */

#define DATA_DIR "app:/nativeNX/mhgu_de/"
#define POOL_SIZE PORT_DATA_POOL       /* every monster's data file, each rounded up to 16 B (tools/alloc.py DATA_POOL; module/build.py
                                          refuses a build that does not fit: a file that doesn't is not loaded here, and its monster
                                          then runs on its donor's manifest) */
#define FORMAT 2u          /* 2: every text in the 7 languages of items.c LANGS (core 2.1.0) */
/* the pool is taken from GU's heap at the first load (pool()), not kept in the module's bss: a 1.5 MiB array put the
 * module's image past MHGU Recomp's code region (subsdk1 must end by 0x2ab000, else "no room for exefs/subsdk1",
 * exit 23) */
static uint8_t *s_pool;
static uint32_t s_pool_state;           /* 0 not asked, 1 being allocated, 2 asked (s_pool, 0 = no room) */
static uint32_t s_pool_used;
static const uint8_t *s_data[PORT_DATA_N];
static uint32_t s_state[PORT_DATA_N];   /* 0 not tried, 1 loading, 2 loaded, 3 missing / invalid */
static uint32_t s_missing;              /* data files not found: core ships them all */
static uint32_t s_installed[PORT_N];    /* 0 not checked, 1 yes, 2 no */
uint32_t port_manifests[PORT_N][51] __attribute__((aligned(4)));

static char *put(char *p, const char *s) { while (*s) *p++ = *s++; *p = 0; return p; }

/* the header's char name[16] = the entry's name, cut to 16 bytes (NUL-padded when shorter: tools/portdata.py) */
static int header_name_eq(const char *h, const char *name)
{
    for (int i = 0; i < 16; i++) {
        if (h[i] != name[i]) return 0;
        if (!h[i]) return 1;
    }
    return 1;
}

static void sleep_ns(uint32_t ns)          /* svcSleepThread */
{
    register uint32_t r0 __asm__("r0") = ns, r1 __asm__("r1") = 0;
    __asm__ volatile("svc #0x0b" : "+r"(r0), "+r"(r1) : : "memory");
}

/* the data pool: POOL_SIZE bytes from sEquipBox's heap ("Resource", equipbox_alloc, kept until the game closes),
 * asked once. The first load is the boot's rItemData one (items.c item_data_loaded_c), after GU made its heaps */
static uint8_t *pool(void)
{
    uint32_t zero = 0;
    if (__atomic_compare_exchange_n(&s_pool_state, &zero, 1, 0, __ATOMIC_ACQ_REL, __ATOMIC_ACQUIRE)) {
        uint8_t *p = equipbox_alloc(POOL_SIZE);
        if (p) logf("mhgu-de: data pool of %u B at %x (GU's heap)", POOL_SIZE, (uint32_t)(uintptr_t)p);
        else logf("mhgu-de: data pool of %u B could NOT be allocated: no data file loads", POOL_SIZE);
        s_pool = p;
        __atomic_store_n(&s_pool_state, 2u, __ATOMIC_RELEASE);
    }
    while (__atomic_load_n(&s_pool_state, __ATOMIC_ACQUIRE) == 1) sleep_ns(100000);
    return s_pool;
}

/* header 32 B {"MH4P", u16 format, u16 sections, char name[16], u32 version, u32 em_id}, sections 12 B each
 * {tag, offset, size} (tools/portdata.py) */
static int valid(int m, const uint8_t *d, uint32_t size)
{
    const char *name = port_data_names[m];
    uint32_t n = size >= 32 ? FIELD(uint16_t, d, 6) : 0, em = m < PORT_N ? port_monsters[m].em_id : 0;  /* map, shared: 0 */
    if (size < 32 || FIELD(uint32_t, d, 0) != 0x5034484du || FIELD(uint16_t, d, 4) != FORMAT ||
        !header_name_eq((const char *)d + 8, name) || FIELD(uint32_t, d, 28) != em || 32 + 12 * n > size) {
        logf("mhgu-de: %s data: bad header (format %u, em %x), not used", name, size >= 32 ? d[4] : 0,
             size >= 32 ? FIELD(uint32_t, d, 28) : 0);
        return 0;
    }
    for (uint32_t k = 0; k < n; k++) {
        uint32_t off = FIELD(uint32_t, d, 36 + 12 * k), len = FIELD(uint32_t, d, 40 + 12 * k);
        if ((off & 3) || off > size || len > size - off) {
            logf("mhgu-de: %s data: section %u outside the file, not used", name, k);
            return 0;
        }
    }
    return 1;
}

static const uint8_t *section_of(const uint8_t *d, const char *tag, int nth, uint32_t *size)
{
    uint32_t n = FIELD(uint16_t, d, 6), t = (uint32_t)(uint8_t)tag[0] | (uint32_t)(uint8_t)tag[1] << 8 |
                 (uint32_t)(uint8_t)tag[2] << 16 | (uint32_t)(uint8_t)tag[3] << 24;
    for (uint32_t k = 0; k < n; k++) {
        if (FIELD(uint32_t, d, 32 + 12 * k) != t || nth-- > 0) continue;
        if (size) *size = FIELD(uint32_t, d, 40 + 12 * k);
        return d + FIELD(uint32_t, d, 36 + 12 * k);
    }
    return 0;
}

static int load(int m)
{
    const char *name = port_data_names[m];
    char path[80];
    fs_file f;
    int64_t size = 0;
    uint32_t got = 0, base = 0;
    put(put(put(path, DATA_DIR), name), ".bin");
    if (fs_open(&f, path, 1)) {
        logf("mhgu-de: %s: no data file %s: its gear / items / quests stay off, later monsters' tables too", name,
             path);
        __atomic_fetch_add(&s_missing, 1, __ATOMIC_RELAXED);
        return 0;
    }
    uint8_t *pl = pool();
    int ok = pl && !fs_size(&size, f) && size > 0 && size <= POOL_SIZE;
    if (ok) {
        uint32_t need = ((uint32_t)size + 15u) & ~15u;
        base = __atomic_fetch_add(&s_pool_used, need, __ATOMIC_ACQ_REL);
        ok = base + need <= POOL_SIZE && !fs_read(&got, f, 0, pl + base, (uint32_t)size) && got == (uint32_t)size;
    }
    fs_close(f);
    if (!ok || !valid(m, pl + base, (uint32_t)size)) {
        logf("mhgu-de: %s: data file %s unreadable (size %u, read %u, pool %u of %u)", name, path, (uint32_t)size, got,
             s_pool_used, POOL_SIZE);
        return 0;
    }
    s_data[m] = pl + base;
    uint32_t v = FIELD(uint32_t, s_data[m], 24);
    logf("mhgu-de: %s data %u.%u.%u loaded (%u bytes, %u sections)", name, v >> 16, (v >> 8) & 0xff, v & 0xff,
         (uint32_t)size, FIELD(uint16_t, s_data[m], 6));
    /* the registry manifest of its index (reg_files[index] = port_manifests[m]); a map's or shared package's data
     * file has none */
    uint32_t fsz;
    const uint8_t *fs = m < PORT_N ? section_of(s_data[m], "FILE", 0, &fsz) : 0;
    if (fs && fsz >= 8 + 51 * 4) {
#ifndef NATIVE_DONOR
        /* MHXX build: a port's own file ID is PORT_FID's; any other is GU's numbering of the donor's file: MHXX's
         * number for it is the donor's MHXX manifest's, already here (module_init) */
        for (int k = 0; k < 51; k++) {
            uint32_t id = PORT_U32(fs, 8 + 4 * k);
#ifdef NATIVE_DONOR_FIELDS
            /* test (GOG_DEFINES="NATIVE_DONOR_FIELDS=<mask>"): fields whose bit is set keep the donor's file, to
             * find the file of ours MHXX can't use (fields: notes/registry.md) */
            if ((uint64_t)(NATIVE_DONOR_FIELDS) >> k & 1) continue;
#endif
#ifdef NATIVE_DONOR_EMPTY
            /* test: a field ours leaves empty keeps the donor's MHXX file (one GU never used may be MHXX's need) */
            if (id == 0xffffffffu) {
                logf("mhgu-de: %s field %d empty: donor's %x kept", name, k, port_manifests[m][k]);
                continue;
            }
#endif
            if (id == 0xffffffffu) port_manifests[m][k] = id;   /* none, as on GU (shifted it named a game file) */
            else if (id >= PORT_FILE_ID_MIN) port_manifests[m][k] = PORT_FID(id);
        }
#endif
    }
    return 1;
}

int port_data(int m)
{
    uint32_t st = __atomic_load_n(&s_state[m], __ATOMIC_ACQUIRE), zero = 0;
    if (st >= 2) return st == 2;
    if (__atomic_compare_exchange_n(&s_state[m], &zero, 1, 0, __ATOMIC_ACQ_REL, __ATOMIC_ACQUIRE)) {
        int ok = load(m);
        __atomic_store_n(&s_state[m], ok ? 2u : 3u, __ATOMIC_RELEASE);
        if (ok && m < PORT_N) notes_data_loaded(m);   /* after the state: it reads the data through port_section */
        return ok;
    }
    while ((st = __atomic_load_n(&s_state[m], __ATOMIC_ACQUIRE)) == 1) sleep_ns(100000);
    return st == 2;
}

void port_load_all(void)
{
    static int s_told;                  /* the rItemData hook can run this more than once */
    for (int m = 0; m < PORT_DATA_N; m++) port_data(m);
    /* a zip extracted only in part (issue #61) leaves files out without any error the player sees */
    if (s_missing && !s_told++)
        logf("mhgu-de: INCOMPLETE INSTALL: %u of %d data files missing from nativeNX/mhgu_de/ (core ships them all): "
             "extract the release zip again, or use the installer", s_missing, PORT_DATA_N);
}

const uint8_t *port_section(int m, const char *tag, int nth, uint32_t *size)
{
    return port_data(m) ? section_of(s_data[m], tag, nth, size) : 0;
}

/* installed = its monster arc nativeNX/arc/enemy/emNNN_VV.arc exists (id = variant << 8 | em) and, with a stage alias,
 * its map's stage arc nativeNX/arc/stage/mNNd/mNNd.arc (kind 56 of the folder: the map package it requires,
 * maps/<game>/<map>, core 2.0.0): without its arena, its quests would load a stage that is not there */
int port_installed(int m)
{
    if (s_installed[m]) return s_installed[m] == 1;
    uint32_t id = port_monsters[m].em_id, em = id & 0xff, var = id >> 8 & 0xf, type = 0;
    /* a small monster's arc is enemy\ems%03d_%02d (path builder 0x15339c, bit 12 of the ID; Delex: ems049_00) */
    char path[64], *p = put(path, id & 0x1000 ? "app:/nativeNX/arc/enemy/ems" : "app:/nativeNX/arc/enemy/em");
    *p++ = (char)('0' + em / 100); *p++ = (char)('0' + em / 10 % 10); *p++ = (char)('0' + em % 10); *p++ = '_';
    *p++ = (char)('0' + var / 10 % 10); *p++ = (char)('0' + var % 10);
    put(p, ".arc");
    uint32_t r = fs_entry_type(&type, path);
    s_installed[m] = !r && type == 1 ? 1 : 2;        /* DirectoryEntryType_File */
    const struct port_stage *st = port_monsters[m].stage ? &port_stages[port_monsters[m].stage - 1] : 0;
    if (s_installed[m] == 1 && st && !port_stage_installed(st)) {
        s_installed[m] = 2;
        logf("mhgu-de: %s NOT installed (its map %s is missing)", port_monsters[m].name, st->name);
        return 0;
    }
    logf("mhgu-de: %s %s (%s)", port_monsters[m].name, s_installed[m] == 1 ? "installed" : "NOT installed", path);
    return s_installed[m] == 1;
}

/* the map's stage arc nativeNX/arc/stage/m<folder>d/m<folder>d.arc (kind 56 of the folder) */
int port_stage_installed(const struct port_stage *s)
{
    static uint8_t s_state[PORT_STAGE_N + 1];        /* 0 not checked, 1 yes, 2 no */
    int k = (int)(s - port_stages);
    if (k < 0 || k >= PORT_STAGE_N) return 0;
    if (s_state[k]) return s_state[k] == 1;
    uint32_t f = s->folder, type = 0;                /* 28..99 (allocations.toml pool stage_folder) */
    char map[64], a = (char)('0' + f / 10 % 10), b = (char)('0' + f % 10), *p = put(map, "app:/nativeNX/arc/stage/m");
    *p++ = a; *p++ = b; p = put(p, "d/m"); *p++ = a; *p++ = b; put(p, "d.arc");
    s_state[k] = !fs_entry_type(&type, map) && type == 1 ? 1 : 2;
    logf("mhgu-de: map %s %s (%s)", s->name, s_state[k] == 1 ? "installed" : "NOT installed", map);
    return s_state[k] == 1;
}

/* MHXX keeps loose quests in quest/questData/ (MHXX 0x155856f "quest\\questData\\questData_%07d"; GU: loc/quest/
 * questData/), their text beside them as questData_%07d_<lang>.gmd (0x1546d6e): tools/mhxx_romfs.py puts the release's
 * files there */
#define QUESTDATA_DIR "quest/questData/"

static int questdata_present(uint32_t id)
{
    uint32_t type = 0;
    char path[64], *p = put(path, "app:/nativeNX/" QUESTDATA_DIR "questData_");
    for (uint32_t d = 1000000; d; d /= 10) *p++ = (char)('0' + id / d % 10);
    put(p, ".ext");
    return !fs_entry_type(&type, path) && type == 1;
}

int port_tour_of(uint32_t quest_id)
{
    for (int t = 0; quest_id && t < PORT_TOUR_N; t++)
        if (port_tours[t].quest == quest_id) return t;
    return -1;
}

/* a tour ships in its map's package: its questData file and the map's stage arc; a shared package's quest: its
 * questData file (the package's own files come with it), and its map's stage arc when it runs on one */
int port_tour_present(int t)
{
    static uint8_t s_present[PORT_TOUR_N + 1];       /* 0 not checked, 1 yes, 2 no */
    if (t < 0 || t >= PORT_TOUR_N) return 0;
    if (!s_present[t]) {
        const struct port_tour *pt = &port_tours[t];
        s_present[t] = questdata_present(pt->quest) && (pt->stage ? port_stage_installed(&port_stages[pt->stage - 1])
                                                                  : !pt->tour) ? 1 : 2;
        logf("mhgu-de: %s %u (%s) %s", pt->tour ? "tour" : "package quest", pt->quest,
             pt->stage ? port_stages[pt->stage - 1].name : "GU stage", s_present[t] == 1 ? "present" : "NOT present");
    }
    return s_present[t] == 1;
}

/* present = nativeNX/loc/quest/questData/questData_%07d.ext exists, a quest on a map of its own (quest_maps) has that
 * map, and, when it has a frenzied GU-native boss, its frenzy arc (the frenzy package it requires) */
int port_quest_present(int m, int k)
{
    static uint8_t s_present[PORT_N][PORT_QUESTS];   /* 0 not checked, 1 yes, 2 no */
    if (s_present[m][k]) return s_present[m][k] == 1;
    uint32_t id = port_monsters[m].quests[k], type = 0;
    char path[64], *p = put(path, "app:/nativeNX/" QUESTDATA_DIR "questData_");
    for (uint32_t d = 1000000; d; d /= 10) *p++ = (char)('0' + id / d % 10);
    put(p, ".ext");
    uint32_t r = fs_entry_type(&type, path);
    s_present[m][k] = !r && type == 1 ? 1 : 2;
    int s = port_quest_stage(m, id);
    if (s_present[m][k] != 1) logf("mhgu-de: %s quest %u NOT present (%s)", port_monsters[m].name, id, path);
    else if (s && s != port_monsters[m].stage && !port_stage_installed(&port_stages[s - 1])) {   /* quest_maps */
        s_present[m][k] = 2;
        logf("mhgu-de: %s quest %u NOT present (its map %s is missing)", port_monsters[m].name, id, port_stages[s - 1].name);
    }
    else if (!frenzy_quest_ready(id)) {             /* a frenzied GU-native boss without its arc (frenzy.c) */
        s_present[m][k] = 2;
        logf("mhgu-de: %s quest %u NOT present (its frenzy arcs are missing)", port_monsters[m].name, id);
    }
    return s_present[m][k] == 1;
}

int port_by_em(uint32_t em_id)
{
    for (int m = 0; m < PORT_N; m++)
        if (port_monsters[m].em_id == em_id) return m;
    return -1;
}

/* 0xac0ec(enemy, pos, chance %, 0), the item drop [4U 0x911f58], entry: log only (the first 40 calls), so a test log shows
 * whether a ported monster's shiny triggers run. rec+0x5d54 = the drops it has left. */
int enemy_drop_log_c(uint32_t *regs)
{
    static uint32_t s_n;
    void *self = (void *)regs[0];
    int m;
    if (s_n >= 40 || (m = port_by_em(FIELD(uint16_t, self, EN_ID))) < 0) return 0;
    s_n++;
    logf("mhgu-de: item drop call: %s, action %u/%u, chance %u, drops left %d", port_monsters[m].name,
         FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM), regs[2],
         (int)FIELD(int8_t, FIELD(uint8_t *, self, EN_RECORD), 0x5d54));
    return 0;
}

int port_by_index(uint32_t index)
{
    for (int m = 0; m < PORT_N; m++)
        if (port_monsters[m].index == index) return m;
    return -1;
}

/* Quest ID sources (static trace, monsters/4u/gogmazios/notes/stage.md section 9):
 *  - [[0x188ae38]+0xd68] = the ACCEPTED quest: written by the board accept 0x784e94 (0x784ec8), read by the quest
 *    start state machine 0x5d74 (q%07d.arc request 0x60d0, stage byte 0x6c0380 via 0x3bd2a8), and CLEARED at
 *    0x7608 right after the quest setup 0x3ade34 -> reads 0 from then on.
 *  - [[0x188ad90]+0xe0] = the RUNNING quest: set by the setup 0x3ade34 (0x3adf1c, from questData record +8), cleared
 *    at quest end (0x39f230). The setup and the spawn loader 0x3adbcc work on this object (r4).
 * port_quest_id() = the first while it is set, else the second: valid from accept to quest end. */
static uint32_t quest_word(uint32_t ptr_word, uint32_t field)
{
    void *q = *(void **)MAIN(ptr_word);
    return q ? FIELD(uint32_t, q, field) : 0;
}

uint32_t port_quest_id(void)
{
    uint32_t id = quest_word(0x188ae38u, 0xd68u);
    return id ? id : quest_word(0x188ad90u, 0xe0u);
}

int port_quest_owner(uint32_t quest_id, int *which)
{
    for (int m = 0; quest_id && m < PORT_N; m++)
        for (int k = 0; k < PORT_QUESTS; k++)
            if (port_monsters[m].quests[k] == quest_id) {
                if (which) *which = k;
                return m;
            }
    return -1;
}

int port_running_quest(int *which)
{
    int m = port_quest_owner(port_quest_id(), which);
    return m >= 0 && port_installed(m) ? m : -1;
}

int port_quest_stage(int m, uint32_t id)
{
    for (int i = 0; i < port_quest_map_n; i++)      /* quest_maps first: a quest on another map */
        if (port_quest_maps[i].quest == id) return port_quest_maps[i].stage;
    for (int k = 0; id && k < PORT_QUESTS; k++)     /* stage_mask: which of its own quests run on its alias (port.h) */
        if (port_monsters[m].quests[k] == id) return port_monsters[m].stage_mask >> k & 1 ? port_monsters[m].stage : 0;
    return port_monsters[m].stage;
}

static const struct port_stage *stage_of(uint32_t id)
{
    int m = port_quest_owner(id, 0), t, s = m >= 0 ? port_quest_stage(m, id) : 0;
    if (m >= 0) return s && port_installed(m) ? &port_stages[s - 1] : 0;
    t = port_tour_of(id);
    return t >= 0 && port_tours[t].stage && port_tour_present(t) ? &port_stages[port_tours[t].stage - 1] : 0;
}

const struct port_stage *port_running_stage(void)
{
    return stage_of(port_quest_id());
}

/* port_running_stage, only while the running quest's stage is the map's GU stage: a monster with a map can have quests
 * on other GU maps (one quest on the ported map, another on a GU map of the same host or not), and the map's GU
 * monster data (routes, ceiling areas, exits) belongs to its stage only. Stage = byte [[0x188ca48]+0x48]
 * (set at 0x6c0380 from the accepted quest's record, the stage the stage requests use: module/stage_alias.c).
 * Hot (AI, wall and file hooks, every frame), so port_running_stage's answer, which depends on the quest ID only, is
 * kept per quest ID: in one word (ID << 8 | stage + 1; quest IDs < 2^24), read and written whole, as the sound and
 * loader threads call this too. */
const struct port_stage *port_running_alias(void)
{
    static uint32_t s_cache;
    uint32_t id = port_quest_id(), c = s_cache;
    if (c >> 8 != id) {
        const struct port_stage *r = stage_of(id);
        c = id << 8 | (r ? (uint32_t)(r - port_stages) + 1 : 0);
        s_cache = c;
    }
    const struct port_stage *s = c & 0xff ? &port_stages[(c & 0xff) - 1] : 0;
    uint32_t q = s ? *(uint32_t *)MAIN(0x188ca48) : 0;
    return q && *(uint8_t *)(uintptr_t)(q + 0x48) == s->from ? s : 0;
}

uint16_t port_standin(int m, int k)
{
    const struct port_monster *p = &port_monsters[m];
    if (p->standin_alt && k >= 0 && k < PORT_QUESTS && (p->standin_alt_mask >> k & 1)) return p->standin_alt;
    return p->standin_id;
}

int port_guest_index(int m, uint32_t quest_id)
{
    for (int k = 0; quest_id && k < PORT_QUESTS; k++)
        if (port_monsters[m].guest_in[k] == quest_id) return k;
    return -1;
}

int port_guest(int m, uint32_t quest_id)
{
    return port_guest_index(m, quest_id) >= 0;
}

/* alloc.h (tools/alloc.py, allocations.toml alt_in): {quest, guest's ID, the ID naming it there} */
static const uint32_t s_guest_alts[PORT_GUEST_ALT_COUNT][3] = PORT_GUEST_ALTS;

uint16_t port_guest_standin(int m, uint32_t quest_id)
{
    for (uint32_t i = 0; i < PORT_GUEST_ALT_COUNT; i++)
        if (s_guest_alts[i][0] == quest_id && s_guest_alts[i][1] == port_monsters[m].em_id)
            return (uint16_t)s_guest_alts[i][2];
    return port_monsters[m].standin_id;
}

void *port_resource(uint32_t hash, uint32_t type)
{
    void *mgr = *(void **)MAIN(0x2126a64);
    if (!mgr) return 0;
    typedef void *(*find_t)(void *, uint32_t, uint32_t, uint32_t);
    find_t find = (*(find_t **)mgr)[0x38 / 4];
    return find(mgr, (uint32_t)find, hash, type);
}

/* A map's routes (package.toml [routes], port.h port_route): while a quest on its alias runs, a GU monster's area
 * file (area_link / area_eat / map_info / area_select / area_patrol of its registry manifest, GU file IDs) resolves to
 * the alias's own copy instead (same type, its path hash; shipped in the map's map_com arc, loaded with the stage):
 * the copy's records describe the 4U stage's area graph (maps/<game>/<map>/tools: GU's records of the host map rebuilt,
 * maps/4u/sunken_hollow/notes/sunken-hollow.md section 18). Lookup only, as for the ported monsters' IDs below; a copy
 * not loaded falls back to GU's own file. A port's own area file can take a GU monster's copy too (package.toml
 * [port_routes]: Desert Seltas on the Sunken Hollow, whose 4U data there is Seltas'): its file ID is its manifest's
 * field (its data file's, read at load; until then its donor's, which the donor's route earlier in the list matches
 * with the same copy). */
static int route_c(uint32_t *regs)
{
    const struct port_stage *s = port_running_alias();
    if (!s || !s->n_routes) return 0;
    for (uint32_t k = 0; k < s->n_routes; k++) {
        const struct port_route *r = &s->routes[k];
        if ((r->port < 0 ? r->file_id : port_manifests[r->port][r->field]) != regs[R1]) continue;
        void *mgr = *(void **)MAIN(0x2126a64);
        typedef void *(*find_t)(void *, uint32_t, uint32_t, uint32_t);
        find_t find = (*(find_t **)mgr)[0x38 / 4];
        uint32_t res = (uint32_t)find(mgr, (uint32_t)find, s->routes[k].hash, s->routes[k].type);
        static uint32_t s_n;
        if (++s_n <= 40 || !res)
            logf("mhgu-de: %s route file %x -> hash %x type %x -> %x lr=%x", s->name, regs[R1], s->routes[k].hash,
                 s->routes[k].type, res, regs[LR] - MAIN_BASE);
        if (!res) return 0;                       /* not loaded: GU's own file, its arguments untouched */
        regs[R0] = res;
        return 1;
    }
    return 0;
}

/* hook 0x152960(_, fileId) -> resource. The game indexes its (path hash, type) table with IDs up to 0x106d0,
 * then tail-calls mgr->vt[0x38/4](mgr, <that function>, hash, type); IDs from PORT_FILE_ID_MIN are the ported
 * monsters' (data file section FILE: first ID, count, manifest[51], {hash, type}[count]), unless a map's port route
 * takes one; below it, a map's routes. */
int file_id_c(uint32_t *regs)
{
    if (regs[R1] < PORT_FID(PORT_FILE_ID_MIN)) return route_c(regs);   /* (MHXX's own, game.h PORT_FID) */
    if (route_c(regs)) return 1;                              /* a map's port route: the map's copy */
    for (int m = 0; m < PORT_N; m++) {
        uint32_t size;
        const uint8_t *fs = port_section(m, "FILE", 0, &size);
        if (!fs) continue;
        uint32_t k = regs[R1] - PORT_FID(PORT_U32(fs, 0)), n = PORT_U32(fs, 4);
        if (k >= n || 212 + 8 * n > size) continue;
        uint32_t hash = PORT_U32(fs, 212 + 8 * k), type = PORT_U32(fs, 216 + 8 * k);
        void *mgr = *(void **)MAIN(0x2126a64);                /* behind GOT 0x1839450 */
        typedef void *(*find_t)(void *, uint32_t, uint32_t, uint32_t);
        find_t find = (*(find_t **)mgr)[0x38 / 4];
        regs[R0] = (uint32_t)find(mgr, (uint32_t)find, hash, type);
        static uint32_t s_logged[PORT_N][8], s_misses;
        if ((k < 256 && !(s_logged[m][k / 32] & (1u << (k % 32)))) || (!regs[R0] && ++s_misses <= 40)) {
            if (k < 256) s_logged[m][k / 32] |= 1u << (k % 32);
            logf("mhgu-de: %s file %x (hash %x type %x) -> %x lr=%x", port_monsters[m].name, regs[R1], hash, type,
                 regs[R0], regs[LR] - MAIN_BASE);
        }
        return 1;
    }
    return 0;
}
