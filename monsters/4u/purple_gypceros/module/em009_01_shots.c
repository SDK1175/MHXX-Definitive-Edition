/* em009_01_shots.c: Purple Gypceros' own 4U shots on GU Gypceros' shell families. C = read in code,
 * S = strong, G = guess. 4U = MH4U v1.1, GU = MHGU 1.4.
 *
 * 4U (C): Gypceros' class uEm009 runs both species and gives each shot of his its own kind (deadly poison where
 * Gypceros' is poison, his code colour 690f41, gas clouds with his EFLs at twice the radius, their own drift):
 * uShell001 30 / 109 / 116 / 22, uShell012 19 / 49, uShell003 43, uShell037 1 / 3 / 5 / 7 (tools/shots_em009_01.py).
 * GU (C): his class uEm009_00 posts Gypceros' families 118..123 for any variant (slot 86 d56094 preloads them), owner =
 * the unit, and its shell classes post their children with the shot's owner (0x4a1b6c). So:
 *  1. The swap (core module/shellswap.c, struct shellswap): every request of 118..123 whose owner is he takes his copy
 *     of the family (GU's def on his PEL u, hit data, hit sizes and kind parameters; found by file ID), whoever posts
 *     it: his class's posts and the children of his shots. A Gypceros next to him keeps GU's families.
 *  2. 7/23 (GU d5e384 mode 2 = 4U 0x6fddfc mode 2, motion 0x406): GU reads the variant at d5e4a8 and skips the
 *     shell-120 post for variant 1 (d5e4b0 at G, d5e538 below G), where 4U posts uShell012 49 / 19 for him. A hook at
 *     d5e4a0 (`movw r6, #0xffff; cmp r0, #5`, r1 = 0xb5f5, r4 = this) points the load's offset at a zero byte (Black
 *     Diablos' em007_02.c alias): the variant reads 0 there, GU goes on to its post (kind 1 at G, kind 0 below: d5e4e0
 *     / d5e568), and the swap gives it his family (deadly poison 75, his aim distance 480 in the kind parameters). r1
 *     is read nowhere else before its next write (d5e4bc / d5e544, C).
 *  3. The slope limit of the cloud's direction: on impact, 4U takes the shot's flight direction for the cloud when the
 *     ground is flatter than 5 degrees for his kinds 30 / 109 / 116 (and Gypceros' 115; uShell001 0xc4f75c) and 19 /
 *     49 (uShell012 0xc62bb4), 10 for Gypceros' 29 / 108 / 18 / 48, else the ground's normal (4U's 21 / 22 post the
 *     residue, no cloud: table 0x1019c60 / 0x1019a70 type 1, C). GU's twins are the 121 posts d62cc0 / d63ccc of the
 *     hit handlers d62a74 / d63a74 of Gypceros' two shot classes (vtable slots 0x17a4c58 / 0x17a4f44; S, shell00's and
 *     shell13's: their param inits d62810 / d637f8 read 8 ints + 5 floats and 6 ints + 7 floats, the shapes of those
 *     two families' sh files). They compare with `vmov.f32 s4, #10.0` (d62d98 / d63da4) for every shot. A hook right
 *     after it (d62d9c / d63da8, `stmib sp, {r4, r5}; vmul.f32 s0, s0, s2`; r5 = the shot, its owner 0x4a1b6c(r5) =
 *     the request's +0xc at d62ed0 / d63edc) sets the saved s4 to 5.0 for his shots (the trampoline's d0..d7 lie right
 *     below regs, Tidal Najarala's em068_01.c). GU's 122 posts d62fc8 / d63fd4 already test 5.0 (d630d8 / d640e4, C)
 *     for every shot, 4U's limit for all his clouds; shell00's kinds 12..14 (4U 115 / 116) post only 122 (sh int
 *     params 2 = -1, 6 = 0, read by d62810 into the flags +0x1660 / +0x1661: S), so they need nothing.
 *  4. His cloud on sloped ground: 4U takes its drift and its look from (kind, flat flag): drift 200 flat / 700 sloped
 *     for his kind 1, and the EFL element set (mask 1 / 2 below G, 4 / 8 at G); GU's shell44 kinds go by rank only
 *     (his copy: kind 0 200, kind 1 700; his PEL u ids 3 / 4 masks 1 / 4). The slope hook above notes a sloped post
 *     of his, a hook in the cloud's param reader (d645b0) gives that cloud 700, and one before its effect post
 *     (0x423138) the sloped mask (section 4).
 * Not ported (DEVIATIONS): 4U's ground marker type 3 (0xc07d54 -> 0xc0765c type 8, uEffect008) for
 * his uShell001 116 / uShell037 7: GU has no uEffect classes and its Gypceros shell classes call no marker (S); the
 * drift of his G-rank cloud kind 5 (700 vs 600): GU's shell52 class has no drift parameter (G).
 * Multiplayer: every machine runs GU's handlers and posts its own shells, as 4U (no net test in its posts, C) and the
 * other ports; the swap is local and lasts one request. All addresses through MAIN / FN. Logs: "mhgu-de: shell swap pg"
 * (module/shellswap.c), "pgport:". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"
#include "shellswap.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define IS_PG(p)   ((p) && FIELD(uint16_t, (p), EN_ID) == PURPLE_GYPCEROS_EM_ID)

/* ---- 1. the swap: his family copies by GU shell id (tools/shots_em009_01.py FAMILIES; the build asserts the IDs) */
#define FID_00  PORT_FID(0x10d8au)    /* 118 em009_00_shell00: the spit (4U uShell001) */
#define FID_01  PORT_FID(0x10d8bu)    /* 119 em009_00_shell01: kind 0 the residue (uShell003), 1..4 the flash */
#define FID_13  PORT_FID(0x10d8cu)    /* 120 em009_00_shell13: 7/23's shot (uShell012) */
#define FID_44  PORT_FID(0x10d8du)    /* 121 em009_00_shell44: the gas cloud (uShell037 kinds 1 / 3) */
#define FID_52  PORT_FID(0x10d8eu)    /* 122 em009_00_shell52: the G-rank cloud (kind 5) */
#define FID_53  PORT_FID(0x10d8fu)    /* 123 em009_00_shell53: the cloud it leaves (kind 7) */

static uint32_t pg_fid(uint32_t id)
{
    switch (id) {
    case 118: return FID_00;
    case 119: return FID_01;
    case 120: return FID_13;
    case 121: return FID_44;
    case 122: return FID_52;
    case 123: return FID_53;
    default: return 0;
    }
}
static int pg_any(uint32_t id) { return id >= 118 && id <= 123; }
const struct shellswap em009_01_shellswap = { PURPLE_GYPCEROS_EM_ID, "pg", pg_fid, pg_any };

/* ---- 2. 7/23: GU's variant skip of its shell-120 post (hook em009_01_shot23 0xd5e4a0) */
static const uint8_t k_variant0 = 0;

int em009_01_shot23_c(uint32_t *regs)          /* r0 = the quest rank tier (0x3a8d68 at d5e498; 5 = G) */
{
    static uint32_t s_n;
    void *self = (void *)regs[R4];
    if (!IS_PG(self) || regs[R1] != 0xb5f5) return 0;
    regs[R1] = (uint32_t)(uintptr_t)&k_variant0 - regs[R4];
    if (++s_n <= 30) logf("pgport: 7/23 posts its shot (GU shell 0x78 kind %u, 4U uShell012 %u)",
                          regs[R0] >= 5 ? 1u : 0u, regs[R0] >= 5 ? 49u : 19u);
    return 0;
}

/* ---- 3. the slope limit (hooks em009_01_slope_a 0xd62d9c, em009_01_slope_b 0xd63da8; r5 = the shot) */
typedef void *(*shell_owner_t)(void *shell);
#define shellOwner FN(shell_owner_t, 0x4a1b6c)   /* the unit that posted a shell (GU's own getter; 0 = none) */
#define SLOPE_GU   10.0f                         /* d62d98 / d63da4 */
#define SLOPE_4U   5.0f                          /* 4U 0xc4f75c / 0xc62bb4 for his kinds */
#define S0         0                             /* s0 in the saved d0..d7: the angle in radians (0x13efe24) */
#define S2         2                             /* s2: GU's degrees factor (d62d94 / d63da0) */
#define S4         4                             /* s4: the limit */

static void *s_slope_shot;     /* his shot whose cloud post found sloped ground by 4U's limit (section 4) */
static void *s_slope_cloud;    /* the cloud that post made, until its effect post (section 4) */

static int slope(uint32_t *regs, const char *what)
{
    static uint32_t s_n;
    float *fp = (float *)(void *)(regs - 16);
    void *owner = regs[R5] ? shellOwner((void *)regs[R5]) : 0;
    s_slope_shot = s_slope_cloud = 0;            /* every 121 post passes here first: nothing stale (section 4) */
    if (!IS_PG(owner) || fp[S4] != SLOPE_GU) return 0;
    fp[S4] = SLOPE_4U;
    /* GU's own test right after the site: `vmul.f32 s0, s0, s2; vcmpe.f32 s0, s4; bpl` = sloped (C); !(a < b)
     * takes an unordered angle to the sloped branch as bpl does */
    if (!(fp[S0] * fp[S2] < SLOPE_4U)) s_slope_shot = (void *)regs[R5];
    if (++s_n <= 30) logf("pgport: cloud of his %s shot: slope limit %d -> %d degrees (%s ground)", what,
                          (int)SLOPE_GU, (int)SLOPE_4U, s_slope_shot ? "sloped" : "flat");
    return 0;
}
int em009_01_slope_a_c(uint32_t *regs) { return slope(regs, "spit (GU shell 0x76)"); }       /* d62d9c */
int em009_01_slope_b_c(uint32_t *regs) { return slope(regs, "7/23 (GU shell 0x78)"); }       /* d63da8 */

/* ---- 4. his cloud on sloped ground (hooks em009_01_drift 0xd645b0, r4 = the new cloud; em009_01_cloudfx 0x423138)
 * 4U (C): uShell037's drift +0x278 = table 0x102f7c0[kind * 2 + byte +0xf3] (0xc83d48), +0xf3 = the request's byte
 * 2 = the flat flag the impact handlers pass (uShell001 0xc4f804 / 0xc4f810, uShell012 0xc62be8 / 0xc62c20: 1 when
 * flatter than the limit; 0x6626a4 stores it at request +2). His kind 1 (posted by 4U uShell001 30 / uShell012 19,
 * below G) drifts 200 on flat ground and 700 on a slope, his G kind 3 700 on both. GU (C): the 121 posts pick
 * shell44's kind by rank alone (`cmp r5, #4; movwgt r1, #1` at d62ed8 / d63ee4), and the drift is the kind's float
 * param 0: his copy holds 200 in kind 0 (below G) and 700 in kind 1 (G). The post 0x48c4f0 runs the new cloud's init
 * at once (0x48c640: vt +0x13c = 0x422e5c, the request in r1), which calls the class's param reader (0x422fe4: vt
 * +0x14c = d6451c for shell44's class, vtable 0x17a4f70) and then copies param 0 from +0x15d0 to the drift +0x15f0
 * (0x423074). Between the slope test (section 3) and that reader the post calls nothing that makes another shell, so
 * the hook at the reader's last store (d645b0, `movw r1, #0x15dc; str r0, [r4, r1]`) writes 4U's sloped drift into
 * param 0 of the cloud his sloped post makes. 700 holds for both ranks (his kinds 1 and 3; tools/shots_em009_01.py
 * asserts it and this constant), so the kind stays GU's, and with it its effect record (his PEL u ids 3 / 4: scale
 * 1.2 below G, 1.0 at G, GU's own). The cloud's owner is known there: the init first stores the request at +0x136c
 * (0x422e74 -> 0x43b4bc -> 0x4a24f8), which 0x4a1b6c reads (C). A post GU refuses before the init leaves
 * s_slope_shot set only until the next 121 post resets it, and only a cloud of his own can take it.
 * The look (4U, C): uShell037's init 0xc836a8 sets its effect request's element mask +0x10 from the same flag: kinds
 * 0 / 1 mask 1 on flat ground, 2 on a slope (0xc839dc), kinds 2 / 3 4 / 8 (0xc839c4); em009_006 and his em010_000
 * hold one element set per mask (tools/effects_em009_01.py asserts both and the constants below). His PEL u ids 3 /
 * 4 (shell44 kinds 0 / 1) carry the flat masks 1 / 4. GU (C): the init posts the cloud's effect with a request of
 * its own (0x40b10 at sp + 16, r8): 0x4a1d34(cloud, req, ..) at 0x423138, then 0x4a1e50(cloud, effect slot, req) ->
 * vt +0x138 0x4a1e08 -> 0x53b500 -> 0x40978, whose body copy 0x31c3a8 takes req + 0x68 into the effect body for bit
 * 18 of req + 0x14 (case 0x31c708: r1 = req + 0x20, [r1 + 0x48]), the place of the PEL record's element mask (+0x48
 * of the record, bit 19 its flags +0x4c; GU's own post helper sets bit 18 at 0x179dc4). So a hook on that call
 * (0x423138, r1 = the request, r4 = the cloud; 0x4a1d34 only ORs other bits into +0x14) gives the cloud his sloped
 * mask. That the overridden mask reaches the element build as a record's does is S (the record's mask selects
 * elements, GU 0x9be8c4: G Crimson Fatalis' notes; bit 1, the rotation, takes the same path for the core's
 * efx_world). */
#define EN_P_DRIFT     0x15d0                    /* float param 0 (stored at d6456c), the drift source of 0x423074 */
#define DRIFT_SLOPE_4U 700.0f                    /* 4U 0x102f7c0[1 * 2 + 0] = [3 * 2 + 0] */
#define SH_REQ         0x136c                    /* the shell's request (0x4a24f8); +0x8 = the kind (d62efc / d63f08) */
#define REQ_FIELDS     0x14                      /* the effect request's override bits (module/efx.c) */
#define REQ_ELEM_BIT   (1u << 18)                /* -> the element mask (0x31c708) */
#define REQ_ELEM_MASK  0x68
#define SLOPE_MASK_LOW 2u                        /* 4U kind 1 on a slope (0xc839dc; shell44 kind 0, below G) */
#define SLOPE_MASK_G   8u                        /* 4U kind 3 on a slope (0xc839c4; shell44 kind 1, G) */

int em009_01_drift_c(uint32_t *regs)             /* d645b0 */
{
    static uint32_t s_n;
    void *cloud = (void *)regs[R4], *shot = s_slope_shot;
    if (!shot || !cloud || !IS_PG(shellOwner(cloud))) return 0;
    s_slope_shot = 0;
    s_slope_cloud = cloud;
    float was = FIELD(float, cloud, EN_P_DRIFT);
    FIELD(float, cloud, EN_P_DRIFT) = DRIFT_SLOPE_4U;
    if (++s_n <= 30) logf("pgport: his cloud on sloped ground: drift %d -> %d", (int)was, (int)DRIFT_SLOPE_4U);
    return 0;
}

int em009_01_cloudfx_c(uint32_t *regs)           /* 0x423138: r1 = the effect request, r4 = the cloud */
{
    static uint32_t s_n;
    void *cloud = (void *)regs[R4], *req = (void *)regs[R1], *sreq;
    if (!cloud || cloud != s_slope_cloud) return 0;
    s_slope_cloud = 0;
    sreq = FIELD(void *, cloud, SH_REQ);
    if (!req || !sreq || !IS_PG(shellOwner(cloud))) return 0;
    uint32_t kind = FIELD(uint8_t, sreq, 8), mask = kind ? SLOPE_MASK_G : SLOPE_MASK_LOW;
    if (kind > 1) return 0;
    FIELD(uint32_t, req, REQ_FIELDS) |= REQ_ELEM_BIT;
    FIELD(uint32_t, req, REQ_ELEM_MASK) = mask;
    if (++s_n <= 30) logf("pgport: his cloud on sloped ground (shell44 kind %u): element mask %u", kind, mask);
    return 0;
}
