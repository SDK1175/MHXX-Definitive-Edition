/* em093_slots.c: Great Jaggi's class slots beyond em093.c, literal ports of 4U MH4U v1.1 uEm015 (vtable 0xe66184),
 * read 2026-12-15 in dump/4u/mh4u.asm with their literal pools. C = read in code, S = strong, G = guess.
 *
 * 4U -> GU slots (pairs.tsv, S: Rathian's pairs uEm001_vt48 / 54 / 61 = uEm001_00_vt130 / 137 / 144):
 *   48 0x71b83c -> 130 (per frame: camera quakes on motion frames)
 *   54 0x71c45c -> 137 (the entry action of a later spawn: GU's spawn reset 0xb8c54 asks it for spawn kinds 1 / 5;
 *      a boss at the quest start takes 0/0 without it, Red Khezu em003_01.c point 6, S)
 *   61 0x71c5d0 -> 144 (asked by GU's reaction pick 0x99bfc: 1 -> reaction code rec+0x3ae = 37; GU's uFestaEnemy base
 *      0x6bf74 returns 0, Rathian's 4U 0x6ec7d0 and GU 0xd0c8bc both return 1, C)
 *   66 0x71c098 (no GU slot: GU moved the choice into the area files): its sleep / eating areas are data (fields 40..43,
 *      tools/routes_native.py, C); its writes of the mode byte W+0x1c9 (GU REC_MODE, game.h) are em093_mode_frame below
 *   36 0x71c638: NOT ported. Event 2 puts him at (926, -61, 1293) yaw 0xecce in 13/0 (a scripted placement); GU has no
 *      slot for 4U's 36 (Dah'ren Mohran em092_slots.c: GU 243's base 0xa7e80 is `bx lr`, 4U's base 0x94dd8c is real
 *      code), and none of his four quests has such an event (S). Listed in notes/plan.md.
 * Also here: AI condition 2's probe (4U slot 51) and the battle theme (module/bgm.c). */
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"
#include "em093.h"
#include "b0gate.h"

#define atFrameB      FN(int (*)(void *, float), 0xb0a6c)     /* [0x94a50c] (Dah'ren em092.h / Dalamadur em090.h, C) */
#define EN_AREA_B     0x1054   /* 4U W+0x14c (Dah'ren em092.h, C) */
#define EN_MOVE_ON    0x73f0   /* u8 GU's area move runs (op 0x61, Tigerstripe notes/area-move.md, C) */
#define EN_REASON     0x73f5   /* u8 the move's reason = 4U W+0x1f3 (tools/leave4u.py STOP_REASONS, module/area4u.c) */
#define EN_DEST       0x73f6   /* u8 the move's destination (module/area4u.c EN_DEST) */

/* ---- the broken frill (4U em015 emd +0x88 rows, evaluator 0x948378 cond 6, C): group 2 (whole) hidden and group 3
 * (broken) shown once part 0's break count reaches 3. 4U tests the rows every frame on every machine; his arc's parts
 * states all hold the spawn look and GU's uFestaEnemy slot 132 is empty, so nothing else switches them. ---- */
static void head_break_look(void *self)
{
    uint32_t *vis = &FIELD(uint32_t, self, EN_GROUP_VIS);
    if (partRank(self, 0) < 3 || !(*vis & 1u << 2)) return;
    *vis = (*vis & ~(1u << 2)) | 1u << 3;
    logf("gjport: %x head broken: count %u, reward flags %x", (uint32_t)self, partRank(self, 0), REC(self)[0x5cbe]);
}

/* ---- 4U slot 48 0x71b83c = GU 130 (C): curMotion 0x90f994; on the frame 0x94a50c = atFrameB: 0x910c6c(this, -1, 8)
 * = camShakeJoint(self, -1, 8, 0) (Monoblos / Dalamadur, C). Frames from the pool 0x71b9c4..0x71b9e4: 7 / 14: 6,
 * 32: 5, 35: 16 and 151, 38: 8, 517: 80, 524: 146, 531: 28, 773: 14. Motion numbers are 4U's (the arc keeps his
 * banks). Runs on every machine, as 4U's per-frame slot (a camera effect of the local view). */
int em093_slot130(void *self)
{
    float f, f2 = -1.0f;
    head_break_look(self);
    switch (curMotion(self)) {
    case 7: case 14: f = 6.0f; break;
    case 32: f = 5.0f; break;
    case 35: f = 16.0f; f2 = 151.0f; break;
    case 38: f = 8.0f; break;
    case 517: f = 80.0f; break;
    case 524: f = 146.0f; break;
    case 531: f = 28.0f; break;
    case 773: f = 14.0f; break;
    default: return 0;
    }
    if (atFrameB(self, f)) camShakeJoint(self, -1, 8, 0);
    if (f2 >= 0.0f && atFrameB(self, f2)) camShakeJoint(self, -1, 8, 0);
    return 0;
}

/* his 4U stage from GU's (the AI-table numbers of build_em093_arc.py STAGE_CASE: 4U 1 -> 11, 2 -> 254 (Sunken Hollow
 * alias), 13 -> 250 (Everwood alias), 17 -> 5); 0 = none of his (4U 11, the Arena, has no GU stage in his table) */
uint32_t gj_stage4u(void *self)
{
    switch (port_ai_stage(self, FIELD(uint8_t, self, EN_STAGE))) {
    case 11: return 1;
    case 254: return 2;
    case 250: return 13;
    case 5: return 17;
    }
    return 0;
}

/* his leaves (MEF em015_0, qe006_050 / 053) are pairs, one per leaf colour, by 4U's ground bits (0x3934b8, C): stages 1
 * and 13 -> bit 30, 2 -> bit 31, 17 -> none. Ungated, both colours play at once (module/b0gate.c).
 * tools/build_em093_arc.py asserts s_b0 against the MEF. */
static const struct b0rec s_b0[] = { {100, 30}, {101, 31}, {102, 30}, {103, 31}, {104, 30}, {105, 31} };
static uint32_t ground_bits(const void *self)
{
    switch (gj_stage4u((void *)self)) {
    case 1:
    case 13: return 1u << 30;
    case 2: return 1u << 31;
    }
    return 0;
}
const struct b0port em093_00_b0port = {
    GREAT_JAGGI_EM_ID, "gjport", s_b0, sizeof s_b0 / sizeof s_b0[0], 0, 0, ground_bits,
};

/* GU's target-slot step 0xc4ba8 (= 4U 0x93aab4 / 0x92d0d4's work, Dah'ren em092_area.c, C): slot 0 worked out from its
 * kind (own point kind 5 sub 8: area_patrol records of field 44, Dah'ren build_em092_arc.py patrol_file, C) */
typedef void (*tgtUpdate_t)(void *self, const float *src, float *pos, uint8_t *kind, uint8_t *sub, uint8_t *par,
                            uint8_t *flags, float *f, uint16_t *h);
#define tgtUpdate     FN(tgtUpdate_t, 0xc4ba8)
static void tgt_resolve(void *self)
{
    uint8_t *rec = REC(self);
    tgtUpdate(self, 0, &FIELD(float, rec, REC_TARGET), rec + REC_TGT_KIND, rec + REC_TGT_KIND + 2,
              rec + REC_TGT_KIND + 4, rec + REC_TGT_KIND + 6, &FIELD(float, rec, REC_TGT_KIND + 8),
              &FIELD(uint16_t, rec, REC_TGT_KIND + 16));
}

/* 4U 0x91b278(this, a, b, slot 0, s0 0.0) (C): a != 255: position = own point a of his area (0x689f7c, key a | area
 * << 8); target slot 0 flags W+0x27e = (0.0 > 0.0) = 0, its float W+640 = 0.0; setTarget(5, 8, b, 0) (0x916bcc) and
 * 0x92d0d4(this, 0, 0); a != 255: angle x = 0, yaw = 0x568c8c(target x - x, target z - z), angle z = 0.
 * GU: own point a through the same target step (setTarget(5, 8, a) + 0xc4ba8), then 4U's order. */
static void place_91b278(void *self, uint32_t a, uint32_t b)
{
    uint8_t *rec = REC(self);
    float *p = POS(self), *t = TARGET(self);
    if (a != 255) {
        setTarget(self, 5, 8, a, 0);
        tgt_resolve(self);
        p[0] = t[0]; p[1] = t[1]; p[2] = t[2];
    }
    rec[REC_TGT_KIND + 6] = 0;
    FIELD(float, rec, REC_TGT_KIND + 8) = 0.0f;
    setTarget(self, 5, 8, b, 0);
    tgt_resolve(self);
    if (a != 255) {
        uint32_t *ang = (uint32_t *)(rec + REC_ANGLES);
        ang[0] = 0;
        ang[1] = gj_atan(t[0] - p[0], t[2] - p[2]);
        ang[2] = 0;
    }
}

/* ---- 4U slot 54 0x71c45c = GU 137 (self, u8 *cat, u8 *num) (C): 0x9167ec(this, 0) = setTargetMode(0), *cat = 12,
 * *num = 1; by the 4U stage W+0x14b and area W+0x14c: 1 / area 4 -> 0x91b278(2, 3); 2 / area 4 -> (19, 20); 13 -> (7,
 * 8); 11 / area 1 -> (0, 1); 17 / area 4 -> (3, 15); any other: position (0, 0, 0), the three angles 0,
 * 0x916bcc(this, 5, 2, 10, slot 0) = setTarget(5, 2, 10, 0). */
void em093_entry(void *self, uint8_t *cat, uint8_t *num)
{
    static uint32_t s_n;
    setTargetMode(self, 0);
    *cat = 12;
    *num = 1;
    uint32_t st = gj_stage4u(self), area = FIELD(uint8_t, self, EN_AREA_B), a = 255, b = 0;
    int pts = 1;
    if (st == 1 && area == 4) { a = 2; b = 3; }
    else if (st == 2 && area == 4) { a = 19; b = 20; }
    else if (st == 13) { a = 7; b = 8; }
    else if (st == 11 && area == 1) { a = 0; b = 1; }
    else if (st == 17 && area == 4) { a = 3; b = 15; }
    else pts = 0;
    if (pts) place_91b278(self, a, b);
    else {
        float *p = POS(self);
        uint32_t *ang = (uint32_t *)(REC(self) + REC_ANGLES);
        p[0] = p[1] = p[2] = 0.0f;
        ang[0] = ang[1] = ang[2] = 0;
        setTarget(self, 5, 2, 10, 0);
    }
    if (++s_n <= 16)
        logf("gjport: %x entry 12/1 (4U slot 54) 4U stage %u area %u: %s %u -> %u, pos %d %d %d yaw %x", (uint32_t)self,
             st, area, pts ? "own points" : "origin, target 5/2/10", a, b, (int)POS(self)[0], (int)POS(self)[1],
             (int)POS(self)[2], YAW(self) & 0xffff);
}

/* ---- 4U slot 61 0x71c5d0 = GU 144 (self, r1) (C): s = u8 sum of 0x94741c(this, i) (= GU partRank 0x9d428) for i < 8;
 * 1 when s % 3 == 0 or s == 1 (the 0xaaaaaaab division), else 0. r1 (GU passes rec+0x3b2) is not read, as 4U. */
int em093_slot144(void *self, uint32_t r1)
{
    (void)r1;
    uint8_t s = 0;
    for (uint32_t i = 0; i < 8; i++) s = (uint8_t)(s + partRank(self, i));
    return s % 3 == 0 || s == 1;
}

/* ---- 4U slot 66 0x71c098's mode byte (C for the writes, S for the GU moment): on his stages 1 / 2 / 13 / 17 it sets
 * up his moves; the weakened move to the sleep area (stage 1: 9, 2: 7, 17: 5; 13: a lookup 0x94c21c not traced) writes
 * W+0x1c9 = 1, every other move it sets up (the hunger move 0x942358 -> 0x71c274 included) W+0x1c9 = 0. GU's own move
 * setup (op 0x94 0x8f004) decides the move from the area files, so here, when GU's move starts (this+0x73f0 0 -> 1):
 * REC_MODE = 1 for reason 1 (weakened) toward that area, else 0; other stages: kept (slot 66 writes nothing there);
 * stage 13 (no quest of his): 0, logged. Only where this machine controls him (REC_MODE is net-synced, game.h); called
 * from GU 119 every frame. Condition 0 (W+0x1c9 == 1) reads it (his move kind script, 2/0x2d on the weakened move). */
void em093_mode_frame(void *self)
{
    static uint32_t s_n;
    uint8_t on = FIELD(uint8_t, self, EN_MOVE_ON) != 0;
    if (on && !FIELD(uint8_t, self, GJ_F_MOVEON) && FIELD(uint8_t, self, EN_CONTROLLED) == 1) {
        uint32_t r = FIELD(uint8_t, self, EN_REASON), st = gj_stage4u(self), was = MODE(self);
        uint32_t sleep = st == 1 ? 9 : st == 2 ? 7 : st == 17 ? 5 : 255;
        if (st) MODE(self) = r == 1 && FIELD(uint8_t, self, EN_DEST) == sleep;
        if (++s_n <= 60)
            logf("gjport: %x area move starts: reason %u, area %u -> %u, 4U stage %u, mode %u -> %u (4U slot 66)",
                 (uint32_t)self, r, FIELD(uint8_t, self, EN_AREA_B), FIELD(uint8_t, self, EN_DEST), st, was,
                 MODE(self));
    }
    FIELD(uint8_t, self, GJ_F_MOVEON) = on;
}

/* ---- AI condition 2 (4U slot 51 0x71be3c, C): from = his position, to = position + (0, 0, 400) turned by his yaw
 * (x' = c x + s z, z' = c z - s x with x = 0.0, y + 0.0), 0x2b9cd4(*0x10574fc, this, from, to, s0 30.0, area, pos out,
 * normal out, info out, mask 0) and info+8 & 0x10400 -> 1. GU 0x1835b8 is the same wrapper (Gogmazios em089_act.c
 * mapSweep, S/C); info+8 is attribute word 1 in both fillers (4U 0x2b95a4 `str r8, [r4, #8]` from 0xcd3a14(.., 1), GU
 * 0x1815a4 `str [sp+0xc], [r4, #8]` from 0xc1c2fc(.., 1), C). */
typedef uint32_t (*map_sweep_t)(void *col, void *owner, const float *from, const float *to, float yoff, uint32_t area,
                                float *pos_out, float *normal_out, uint8_t *info_out, uint32_t mask);
#define mapSweep      FN(map_sweep_t, 0x1835b8)
#define COL_MGR_GU    (*(void **)MAIN(0x21270e0))
int gj_cond2(void *self)
{
    void *col = COL_MGR_GU;
    if (!col) return 0;
    const float *p = POS(self);
    uint32_t yaw = YAW(self) & 0xffff;
    float s = gj_sin(yaw), c = gj_cos(yaw);
    float from[4] = {p[0], p[1], p[2], 0.0f};
    float to[4] = {p[0] + s * 400.0f, p[1], p[2] + c * 400.0f, 0.0f};
    float pos[4] = {0}, nrm[4] = {0};
    uint8_t info[0x60] = {0};
    if (!mapSweep(col, self, from, to, 30.0f, FIELD(uint8_t, self, EN_AREA_B), pos, nrm, info, 0)) return 0;
    return (FIELD(uint32_t, info, 8) & 0x10400u) != 0;
}

/* ---- his battle theme (4U bgm_mid01, sequence GREAT_JAGGI_BGM_ID0, tools/bgm_em093.py; 4U's selector 0x30e16c gives
 * em 15 request 23 on every stage but 7 / 11 / 12, none of his quests', C there). One theme: no second phase. */
#define GJ_FILE_BGM_STQR PORT_FID(0x1119fu)   /* build_em093_arc.py extra 'bgm_stqr' (tools/em093_00_manifest.json) */
static int gj_quest(void) { return port_running_quest(0) == GREAT_JAGGI_PORT; }
static int gj_phase2(void *unit) { (void)unit; return 0; }
static const struct port_bgm k_bgm = {
    "gjport", "em093", {EM093_ID & 0xffu, 0, 0, 0}, {GREAT_JAGGI_STANDIN_ID & 0xffu, 0}, gj_quest,
    GJ_FILE_BGM_STQR, {GREAT_JAGGI_BGM_ID0, GREAT_JAGGI_BGM_ID0}, gj_phase2,
};

void em093_slots_register(uint32_t *vt)
{
    vt[130] = (uint32_t)&em093_slot130;      /* [4U 48] */
    vt[137] = (uint32_t)&em093_entry;        /* [4U 54] */
    vt[144] = (uint32_t)&em093_slot144;      /* [4U 61] */
    port_bgm_register(&k_bgm);
}
