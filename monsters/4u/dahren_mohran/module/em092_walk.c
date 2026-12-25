/* em092_walk.c: walking on Dah'ren Mohran's back (uEm092_00 = 4U uEm046), Dalamadur's dala_walk.c pattern.
 * C = read in code, S = strong, G = guess. 4U = MH4U v1.1, GU = MHGU 1.4.
 *
 * 4U (C): emd word 10 holds 17 walk sets of bone-local ground strips; the class picks the active set every frame at
 * the start of slot 48 (0x833954 -> 0x832d7c, C) into W+0x28e through 0x8349c8(this, kind), and the base routine
 * 0x94cd6c copies the set into the enemy manager's walk slots (only while W+0x143 == 1, C there; GU field for W+0x143
 * not traced: OPEN, not applied), where the players' ground queries find it (dala_walk.c header).
 * GU (as Dalamadur, C there): tools/build_em092_arc.py (walk step) turned each distinct (4U joint, strip list) into
 * one ground SBC (attribute 0x41) = 27 files, file IDs DAHREN_MOHRAN_FILE_ID_FIRST + 0x20.. (manifest "extra"
 * walk_bJJJ_V, set -> file table "walk_sets"). At spawn each file is fetched by ID, registered in sCollision as ground
 * (type 1) in the monster's area, owned by the monster and disabled; every frame (GU slot 168, after the motion
 * update, Dalamadur's slot) the 4U selector picks the set, its pieces are enabled and each follows its joint (joint
 * matrix 0xc1660 -> quaternion 0x72ea8 -> still move 0xc4754c, flag 1 as dala_walk.c's second pass); on delete the
 * entries and resources are released.
 * Port-only bookkeeping: GU's collision entries belong to one area (colAdd's area argument); when the monster's area
 * byte this+0x1054 changes, the pieces are released and registered again in the new area (logged). 4U's walk slots
 * have no area.
 *
 * The hunters' side (2026-12-10, not played): Dalamadur's hunter ground / camera hooks (dala_walk.c dala_ground_pre /
 * dala_ground / dala_cam_* / dala_camtilt_*) serve every walkable port, as 4U's walk slots serve every monster: they
 * switch these pieces off for GU's rays (dah_walk_enable_all) and run 4U's strip query on Dah'ren's back too
 * (dah_walk_strip_query on section WALK, tools/walk_em092.py), with 4U's windows (remote: 120, not em024 / em083's
 * 300, C 0x68225c). So, as Dalamadur's third pass, the back counts for hunters only through 4U's windows. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "port.h"
#include "em092.h"

#define SRES_PTR   0x18571e8u   /* sResource singleton (dala_walk.c, C) */
#define DTI_RCOLL  0x2125dd4u   /* rCollision DTI */
#define SCOL_PTR   0x21270e0u   /* sCollision singleton */
typedef void *(*resGet_t)(void *sres, uint32_t file_id, void *dti);
#define resGet     FN(resGet_t, 0x152960)
typedef void (*resRef_t)(void *res);
#define resAddRef  FN(resRef_t, 0x887648)
#define resRelease FN(resRef_t, 0x887660)
typedef int32_t (*colAdd_t)(void *scol, void *res, uint32_t type, uint32_t area, uint32_t a5, uint32_t a6);
#define colAdd     FN(colAdd_t, 0xc47f68)
typedef void (*colOwner_t)(void *scol, void *owner, int32_t h);
#define colOwner   FN(colOwner_t, 0xc47dc8)
typedef void (*colEnable_t)(void *scol, uint32_t on, int32_t h);
#define colEnable  FN(colEnable_t, 0xc47dec)
typedef void (*colMove_t)(void *scol, int32_t h, const float *pos, const float *quat, uint32_t flag);
#define colMove    FN(colMove_t, 0xc4754c)
typedef void (*colDel_t)(void *scol, int32_t h);
#define colDel     FN(colDel_t, 0xc482a0)
typedef void (*jointMtx_t)(void *self, uint32_t joint, float *out16);
#define jointMtx   FN(jointMtx_t, 0xc1660)
typedef void (*mtxQuat_t)(float *quat, const float *m16);
#define mtxQuat    FN(mtxQuat_t, 0x72ea8)
#define REC_PARTFLAGS 0x3b4     /* u16 part flags [4U W+0x42c] (em092_slots.c, C) */

/* ---- the 27 walk files (manifest "extra" walk_b002_0 .. walk_b144_0 in file-ID order) ---- */
#define WALK_N     27
#define WALK_SETS  17
#define WALK_FILE(i) PORT_FID(DAHREN_MOHRAN_FILE_ID_FIRST + 0x20u + (uint32_t)(i))   /* 0x10f20.. */
static const uint8_t k_joint[WALK_N] = {2, 4, 4, 4, 14, 14, 15, 15, 16, 18, 18, 19, 19, 20, 21, 100, 100, 100, 100,
                                        100, 101, 101, 140, 141, 142, 143, 144};
/* 4U set -> files (bit i = file i), from the manifest "walk_sets" (4U emd word 10 order, C) */
static const uint32_t k_set[WALK_SETS] = {
    0x7d0c003u, 0x7d0c005u, 0x7d16b53u, 0x7d16b55u, 0x7d26a03u, 0x7d26a05u, 0x7d44153u, 0x7d44155u,
    0x0000000u,   /* set 8: empty */
    0x7d0c001u, 0x0000008u, 0x7e854a3u, 0x7e854a5u, 0x7e85403u, 0x7e85405u, 0x7e840a3u, 0x7e840a5u,
};

/* ---- F_WALK (0x80 bytes) ---- */
#define WK_H     0x00   /* int32[27] sCollision handles (-1 = none) */
#define WK_SET   0x6c   /* u8 set applied to the pieces (0xff = none yet) */
#define WK_SEL   0x6d   /* u8 4U W+0x28e: the selector's value this frame */
#define WK_AREA  0x6e   /* u8 area the pieces are registered in */
#define WK_LIVE  0x6f   /* u8 1 = this object owns the pieces */
#define WALK(T, self, off) FIELD(T, self, F_WALK + (off))

/* the rCollision resources (one Dah'ren at a time; s_owner = the object holding them) */
static void *s_owner;
static void *s_res[WALK_N];

static void *scol(void) { return *(void **)MAIN(SCOL_PTR); }

static int32_t *handles(void *self) { return &WALK(int32_t, self, WK_H); }

static void walk_register(void *self)
{
    void *sres = *(void **)MAIN(SRES_PTR), *sc = scol();
    int32_t *h = handles(self);
    uint32_t n = 0, area = FIELD(uint8_t, self, EN_AREA_B);
    WALK(uint8_t, self, WK_AREA) = (uint8_t)area;
    WALK(uint8_t, self, WK_SET) = 0xff;
    if (!sres || !sc) { logf("dahport: walk: no sResource / sCollision (%x %x)", (uint32_t)sres, (uint32_t)sc); return; }
    for (uint32_t i = 0; i < WALK_N; i++) {
        void *res = s_res[i];
        if (!res) {
            res = resGet(sres, WALK_FILE(i), (void *)MAIN(DTI_RCOLL));
            if (!res) { logf("dahport: walk: file %x not loaded", WALK_FILE(i)); continue; }
            resAddRef(res);
            resRelease(res);                      /* as em084 / dala_walk.c: released once on delete */
            s_res[i] = res;
        }
        h[i] = colAdd(sc, res, 1, area, 1, 0);
        colOwner(sc, self, h[i]);
        colEnable(sc, 0, h[i]);
        n++;
    }
    logf("dahport: walk: %u of %u pieces registered in area %u (handles %d %d .. %d)", n, WALK_N, area, h[0], h[1],
         h[WALK_N - 1]);
}

static void walk_unregister(void *self)
{
    void *sc = scol();
    int32_t *h = handles(self);
    for (uint32_t i = 0; i < WALK_N; i++) {
        if (h[i] != -1 && sc) colDel(sc, h[i]);
        h[i] = -1;
    }
}

void dah_walk_spawn(void *self)
{
    int32_t *h = handles(self);
    for (uint32_t i = 0; i < WALK_N; i++) h[i] = -1;
    WALK(uint8_t, self, WK_SEL) = 0;
    WALK(uint8_t, self, WK_LIVE) = 0;
    if (s_owner && s_owner != self) {
        logf("dahport: walk: %x already holds the pieces, %x gets none", (uint32_t)s_owner, (uint32_t)self);
        return;
    }
    s_owner = self;
    WALK(uint8_t, self, WK_LIVE) = 1;
    walk_register(self);
}

void dah_walk_release(void *self)
{
    if (s_owner != self || !WALK(uint8_t, self, WK_LIVE)) return;
    walk_unregister(self);
    for (uint32_t i = 0; i < WALK_N; i++) {
        if (s_res[i]) resRelease(s_res[i]);
        s_res[i] = 0;
    }
    WALK(uint8_t, self, WK_LIVE) = 0;
    s_owner = 0;
}

/* ---- the 4U selector ---- */
/* 4U 0x8349c8(this, kind) (C): kinds 0 / 2 / 11 pick a set by the part flags W+0x42c bits 0x100 / 0x80 / 0x40 (the
 * broken outcrops / fins: cond-1 visibility rows 256 / 128 / 64, em092_slots_48.c), any other kind is the set */
static uint32_t walk_pick(void *self, uint32_t kind)
{
    uint32_t f = FIELD(uint16_t, REC(self), REC_PARTFLAGS);
    uint32_t b = f & 0x100, x = f & 0x80, y = f & 0x40;
    if (kind == 2 || kind == 11) x = y = 1;   /* DEVIATION (the maintainer, 2026-12-18: in 4U the arms are walkable
                                               * with the braces intact): 4U's code (0x8349c8, sets read from em046
                                               * emd word 10, C) adds an arm's strips only once its brace is broken
                                               * (W+0x42c 0x80 / 0x40); here both arms join during the lean (kind 2:
                                               * motions 18 / 19) and motion 828 (kind 11) */
    if (kind == 0) return b ? 1 : 0;
    if (kind == 2) {
        if (b) return x ? (y ? 3 : 7) : (y ? 5 : 1);
        return x ? (y ? 2 : 6) : (y ? 4 : 0);
    }
    if (kind == 11) {
        if (b) return x ? (y ? 12 : 16) : (y ? 14 : 1);
        return x ? (y ? 11 : 15) : (y ? 13 : 0);
    }
    return kind;
}

/* motionCheckB(this, kind, 0, frame, 0.0) [0x93906c] */
static int mcb(void *self, uint32_t kind, float frame) { return motionCheckB(self, kind, 0, frame, 0.0f); }

/* 4U 0x832d7c (C; slot 48's first call): the walk-set kind by action category, stage / area and current motion
 * (literals 0x833098..0x8330c0, 0x83315c / 0x833160; jump tables 0x832e98 / 0x832fc8) */
static uint32_t walk_kind(void *self)
{
    if (FIELD(uint8_t, self, EN_ACT_CAT) == 11) return 8;   /* W+0x1ca == 11 */
    uint32_t m = curMotion(self);                            /* 0x90f994 */
    if (dah_on_desert() && FIELD(uint8_t, self, EN_AREA_B) == 1) {   /* W+0x14b == 6 && W+0x14c == 1 */
        if (m == 529) return 8;
        if (m > 529) {
            switch (m - 529) {
            case 1: case 2: case 3: case 4: return 8;
            case 7: case 8: return 9;
            case 9: case 10: return mcb(self, 1, 312.0f) ? 9 : 0;
            case 11: case 12: return mcb(self, 1, 320.0f) ? 9 : 0;
            }
            return 0;
        }
        if (m == 519) return mcb(self, 1, 370.0f) ? 8 : 0;
        if (m > 519) {
            switch (m - 519) {
            case 1: return mcb(self, 1, 80.0f) ? 8 : 0;
            case 4: return 9;
            case 7: return mcb(self, 1, 370.0f) ? 8 : 0;
            case 9: return mcb(self, 1, 260.0f) ? 9 : 0;
            }
            return 0;
        }
        if (m == 19) return 2;
        if (m > 19) {
            if (m == 514) return mcb(self, 1, 260.0f) ? 9 : 0;
            return m == 517 ? 8 : 0;
        }
        if (m == 2) return 8;
        return m == 18 ? 2 : 0;
    }
    if (m == 819) return 8;
    if (m > 819) {
        switch (m - 819) {
        case 1: return mcb(self, 2, 230.0f) ? 10 : 8;
        case 2: return 8;
        case 3: return 10;
        case 4: return mcb(self, 1, 40.0f) ? 8 : 0;
        case 9: return 11;
        }
        return 0;
    }
    if (m == 563) return mcb(self, 1, 210.0f) ? 9 : 0;
    if (m > 563) {
        if (m == 564) return mcb(self, 1, 280.0f) ? 9 : 0;
        if (m == 566) return mcb(self, 1, 130.0f) ? 9 : 0;
        return 0;
    }
    if (m == 56) return 8;
    if (m == 562) return mcb(self, 1, 130.0f) ? 9 : 0;
    return 0;
}

/* GU slot 168 (per frame, after the motion update) */
void dah_walk_frame(void *self)
{
    static const float k_w1[4] = {0.0f, 0.0f, 0.0f, 1.0f};
    if (!WALK(uint8_t, self, WK_LIVE)) return;
    void *sc = scol();
    if (!sc) return;
    uint32_t sel = walk_pick(self, walk_kind(self));
    WALK(uint8_t, self, WK_SEL) = (uint8_t)sel;                  /* 4U W+0x28e */
    if (FIELD(uint8_t, self, EN_AREA_B) != WALK(uint8_t, self, WK_AREA)) {
        static uint32_t s_na;
        if (++s_na <= 20) logf("dahport: walk: area %u -> %u, pieces registered again", WALK(uint8_t, self, WK_AREA),
                               FIELD(uint8_t, self, EN_AREA_B));
        walk_unregister(self);
        walk_register(self);
    }
    int32_t *h = handles(self);
    uint32_t mask = sel < WALK_SETS ? k_set[sel] : 0;
    if (sel != WALK(uint8_t, self, WK_SET)) {
        static uint32_t s_n;
        if (++s_n <= 80) logf("dahport: walk set %u -> %u (pieces %x) motion %x action %u/%u", WALK(uint8_t, self, WK_SET),
                              sel, mask, curMotion(self), FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM));
        WALK(uint8_t, self, WK_SET) = (uint8_t)sel;
        for (uint32_t i = 0; i < WALK_N; i++)
            if (h[i] != -1) colEnable(sc, (mask >> i) & 1, h[i]);
    }
    for (uint32_t i = 0; mask && i < WALK_N; i++) {
        if (h[i] == -1 || !((mask >> i) & 1)) continue;
        float m[16] __attribute__((aligned(16))), q[4] __attribute__((aligned(16))), pos[4] __attribute__((aligned(16)));
        jointMtx(self, k_joint[i], m);
        pos[0] = m[12]; pos[1] = m[13]; pos[2] = m[14]; pos[3] = m[15];
        m[12] = k_w1[0]; m[13] = k_w1[1]; m[14] = k_w1[2]; m[15] = k_w1[3];
        mtxQuat(q, m);
        colMove(sc, h[i], pos, q, 1);     /* still entry (teleport), as dala_walk.c */
    }
}

/* ---- for the hunters' ground / camera hooks (dala_walk.c's dala_ground_pre_c / dala_ground_c / dala_cam_* /
 * dala_camtilt_*; their dispatch to these is the coordinator's, see the report) ---- */

/* 1 = this machine has a Dah'ren whose pieces are registered (Dalamadur's hooks include it then) */
int dah_walk_live(void)
{
    return s_owner && WALK(uint8_t, s_owner, WK_LIVE);
}

/* the Dah'ren of this quest (spawned, not yet deleted) or 0: the gong ring's effect owner (its PEL u holds the ring's
 * record, em092_gong.c) */
void *dah_walk_owner(void)
{
    return s_owner && WALK(uint8_t, s_owner, WK_LIVE) ? s_owner : 0;
}

/* every piece off (0) or back to the active set (1), around the GU rays 4U's strips never meet */
void dah_walk_enable_all(uint32_t on)
{
    void *self = s_owner, *sc = scol();
    if (!self || !sc || !WALK(uint8_t, self, WK_LIVE)) return;
    uint32_t set = WALK(uint8_t, self, WK_SET), mask = on && set < WALK_SETS ? k_set[set] : 0;
    int32_t *h = handles(self);
    for (uint32_t i = 0; i < WALK_N; i++)
        if (h[i] != -1) colEnable(sc, (mask >> i) & 1, h[i]);
}

/* 4U's ground query on the body (dala_walk.c strip_query, C there): the HIGHEST triangle of the active pieces whose
 * XZ projection holds p, between p.y - down and p.y + up. Data: section WALK of the Dah'ren data file, u32 n,
 * n x {u16 piece (file index 0..26), u16 triangles, u32 offset}, triangles x 9 f32 bone-local (the piece's joint
 * k_joint[piece]): tools/walk_em092.py (per file, since joints 4 / 14 / 15 / 18 / 19 / 100 / 101 have variants; it
 * asserts its piece order against k_joint / k_set). 0 = none / no data. */
int dah_walk_strip_query(const float *p, float up, float down, float *y_out, uint32_t *joint)
{
    void *self = s_owner;
    uint32_t size = 0;
    if (!self || !WALK(uint8_t, self, WK_LIVE)) return 0;
    uint32_t set = WALK(uint8_t, self, WK_SET), mask = set < WALK_SETS ? k_set[set] : 0;
    if (!mask) return 0;
    const uint8_t *s = port_section(DAHREN_MOHRAN_PORT, "WALK", 0, &size);
    if (!s || size < 4) return 0;
    float best = -1.0e30f;
    for (uint32_t k = 0, np = PORT_U32(s, 0); k < np && 4 + 8 * (k + 1) <= size; k++) {
        const uint8_t *e = s + 4 + 8 * k;
        uint32_t pc = *(const uint16_t *)e, nt = *(const uint16_t *)(e + 2), off = PORT_U32(e, 4);
        if (pc >= WALK_N || !((mask >> pc) & 1) || off + 36 * nt > size) continue;
        float m[16] __attribute__((aligned(16)));
        jointMtx(self, k_joint[pc], m);
        const float *t = (const float *)(s + off);
        for (uint32_t q = 0; q < nt; q++, t += 9) {
            float w[3][3];
            for (int v = 0; v < 3; v++)
                for (int c = 0; c < 3; c++)
                    w[v][c] = t[3 * v] * m[c] + t[3 * v + 1] * m[4 + c] + t[3 * v + 2] * m[8 + c] + m[12 + c];
            float d = (w[1][2] - w[2][2]) * (w[0][0] - w[2][0]) + (w[2][0] - w[1][0]) * (w[0][2] - w[2][2]);
            if (d > -1e-6f && d < 1e-6f) continue;
            float l1 = ((w[1][2] - w[2][2]) * (p[0] - w[2][0]) + (w[2][0] - w[1][0]) * (p[2] - w[2][2])) / d;
            float l2 = ((w[2][2] - w[0][2]) * (p[0] - w[2][0]) + (w[0][0] - w[2][0]) * (p[2] - w[2][2])) / d;
            float l3 = 1.0f - l1 - l2;
            if (l1 < 0.0f || l2 < 0.0f || l3 < 0.0f) continue;
            float y = l1 * w[0][1] + l2 * w[1][1] + l3 * w[2][1];
            if (y <= p[1] + up && y >= p[1] - down && y > best) { best = y; *joint = k_joint[pc]; }
        }
    }
    if (best < -1.0e29f) return 0;
    *y_out = best;
    return 1;
}
