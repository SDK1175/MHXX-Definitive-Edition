/* modsave.h: the mod's save files (notes/mod-save-format.md): split and merge of one character's slot (modsave.c,
 * pure: no game call; tools/modsave.py is the reference, tools/test_modsave.py compares them) */
#pragma once
#include <stdint.h>

#define MS_SLOT_SIZE 0x11E7C0u      /* one character's bytes in MHXX's image (its slots 0x11e7c0 apart; GU: 0x11f8c4,
                                       the same layout up to past every offset split here) */
#define MS_FILE_SIZE 0x8000u        /* each file's fixed size, the budget */
#define MS_HEADER 32u
#define MS_RESERVED 0x50BEu         /* the reserved block (sUserInfo +0x3684) in the slot; the link record at its start */
#define MS_LINK_N 16u
#define MS_SPLIT 1u
#define MS_FULL 2u
#define MS_FULL_EXT 3u              /* full, and the file of the link's generation holds the item box's slots 2300.. as
                                       they were when the slot was packed: the parse lays those, nothing else */
#define MS_EXT_N 2300u              /* the item box's slots 2300..4599 (notes/item-box.md): GU's slot never holds them */
#define MS_EXT_BYTES (4u * MS_EXT_N) /* sItemBox's layout of those slots: {u16 item ID, u16 count} each */

struct ms_quest { uint32_t index, id; };       /* a quest list index that is the mod's, and its quest */

struct ms_stats {
    uint32_t exact;                 /* the slot's hash matched the file's: unchanged since the split */
    uint32_t placed, moved, kept;   /* records put back, put back elsewhere, left as GU's slot has them */
    uint32_t aside;                 /* records that found no place (kept for the next file) */
};

uint32_t ms_fnv(const uint8_t *p, uint32_t n, uint32_t h);

/* the split: writes the mod file into file[cap] and returns its size, or -1 when the slot cannot be split (the
 * hunter holds an added weapon and the box has neither a vanilla weapon nor an empty entry) and ext is empty; with
 * something in ext, such a slot gets a file of the extension record and the asides alone, the rest staying in it.
 * With clean, the slot loses what the file holds and gets the link record "split". ext = the item box's slots
 * 2300..4599 (MS_EXT_BYTES), 0 = empty. aside[aside_n] = records a merge could not place, appended as aside records.
 * *left = records the budget kept in the slot. */
int ms_split(uint8_t *slot, const uint8_t *ext, const struct ms_quest *q, uint32_t qn, uint32_t link, uint32_t gen,
             const uint8_t *aside, uint32_t aside_n, uint8_t *file, uint32_t cap, int clean, uint32_t *left);

/* the file's header fields; 0 = a valid file */
int ms_parse(const uint8_t *file, uint32_t len, uint32_t *used, uint32_t *link, uint32_t *gen, uint32_t *slot_hash);

/* the merge: the file's records back into the slot, its extension record into ext[MS_EXT_BYTES] (all zero without
 * one). Every byte it overwrites goes to journal[jcap] first (*jlen); records without a place go to aside[acap]
 * (*alen). 0 = merged; -1 = not a valid file, -2 = the journal or the aside buffer is full (the slot is then put back
 * as it was) */
int ms_merge(uint8_t *slot, uint8_t *ext, const uint8_t *file, uint32_t len, const struct ms_quest *q, uint32_t qn,
             uint8_t *journal, uint32_t jcap, uint32_t *jlen, uint8_t *aside, uint32_t acap, uint32_t *alen,
             struct ms_stats *st);

/* the file's extension record alone into ext[MS_EXT_BYTES] (all zero without one): 1 = found, 0 = none, -1 = not a
 * valid file */
int ms_ext(const uint8_t *file, uint32_t len, uint8_t *ext);

/* the slot back as it was before the merge */
void ms_restore(uint8_t *slot, const uint8_t *journal, uint32_t jlen);

/* the link record of a slot: 1 = found (link, generation, state) */
int ms_link(const uint8_t *slot, uint32_t *link, uint32_t *gen, uint32_t *state);
/* bytes 13..15 (the equipment pair's name) are kept when the slot is linked already */
void ms_set_link(uint8_t *slot, uint32_t link, uint32_t gen, uint32_t state);

/* the equipment pair (notes/mod-save-format.md "The equipment pair"): the box's entries 2000..3999 and My Sets
 * 40..199 in mhgu_de_<slot>_eq0.bin / _eq1.bin, written alternately, each in its own commit before GU's. A pair's
 * payload: the entries, then the sets */
#define MS_EQ_N 2000u
#define MS_EQ_BYTES (36u * MS_EQ_N)  /* GU's 36-B file layout of each entry */
/* the weapon count of GU's class t (category - 7): a ported weapon's ID is from there on */
uint32_t ms_gu_weapons(uint32_t t);

#define MS_EQ_SET_N 160u             /* My Sets 40..199: GU's file keeps sets 0..39 */
#define MS_EQ_SET 0x88u              /* sEquipBox's layout of a set: +0x2a 7 x u16 box index, +0x38 decoration copies */
#define MS_EQ_SET_BYTES (MS_EQ_SET * MS_EQ_SET_N)
#define MS_EQ_DATA (MS_EQ_BYTES + MS_EQ_SET_BYTES)
#define MS_EQ_FILE_SIZE 0x1A000u     /* each pair file's size: the largest file fits (a smaller one is re-created) */

/* the pair file of a slot as packed and data[MS_EQ_DATA] (0 = empty; a set all zero is not stored): every box index
 * past 1999 in the worn gear and My Sets 0..39 is replaced (tools/modsave.py eq_split), the originals kept in the
 * file. With clean the slot gets the replacements and its link record (made "full", generation 0, when it has none)
 * names seq. Run before ms_split. Returns the size, -1 when cap is too small (MS_EQ_FILE_SIZE never is). */
int ms_eq_split(uint8_t *slot, const uint8_t *data, uint32_t link, uint32_t seq, uint8_t *file, uint32_t cap,
                int clean);

/* the pair file's header fields (n entries, sn sets stored); 0 = a valid file of version 1 or 2 */
int ms_eq_parse(const uint8_t *file, uint32_t len, uint32_t *used, uint32_t *link, uint32_t *seq, uint32_t *n,
                uint32_t *sn);

/* run after ms_merge: the file's payload into data[MS_EQ_DATA] (the sets not stored all zero), its records back where
 * GU's slot still holds what the split gave it (st: placed, kept). With moved, the sets' indexes follow the pieces the
 * last ms_merge put back at another entry, as that merge's sets 0..39 do. Every overwritten byte goes to
 * journal[jcap] first (*jlen): placed right after a main merge's journal, one ms_restore of both lengths puts the slot
 * back. 0 = merged, -1 = not a valid file, -2 = the journal is full (the slot is then put back as it was) */
int ms_eq_merge(uint8_t *slot, uint8_t *data, const uint8_t *file, uint32_t len, int moved, uint8_t *journal,
                uint32_t jcap, uint32_t *jlen, struct ms_stats *st);

/* which pair file a load takes (f0 / f1 = _eq0 / _eq1, 0 = no file): 0 or 1, -1 none, -2 blocked (the name GU's slot
 * holds is in no valid file and some file can't be read: merge nothing, write nothing this session). out[3] = the
 * file the next write goes to, its sequence, and leftover (that file is newer than the one taken: write it at the
 * next save even when nothing changed) */
int ms_eq_pick(const uint8_t *slot, const uint8_t *f0, uint32_t n0, const uint8_t *f1, uint32_t n1, uint32_t *out);
