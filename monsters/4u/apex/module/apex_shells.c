/* apex_shells.c: Apex Deviljho's own shell families (core module/shellswap.c, struct shellswap; tools/shots_apex.py)
 * and his breath's two Apex hits (issue #67); Apex Rajang's boulder and his own rock family (at the end). C = read in
 * code, S = strong.
 * Stomps: GU's 7/49 / 7/50 (and 7/6 / 7/7) post family-04 kind 1 / 2 on [this+0xcacc] = 213 while Apex (4U's
 * uShell026 stomps, 0x80ebd0), which GU Deviljho's em043_00_shell04 lacks: the stomp hit nothing. GU caches one def
 * per shell id for every monster (0x48c388) and a GU Deviljho can share his quests, so rows 213 / 212 stay GU's: every
 * request of them he owns takes his copy (GU's kinds + 4U's Apex ones), found by file ID (tools/build_apex_arc.py
 * asserts the IDs, rows, kind and HDS entry below). Log: "mhgu-de: shell swap apex".
 * Breath (C): 4U 0x817efc (GU twin 0xe7cb10, r9 = the Apex flag of the remapped 7/142 / 7/143 and the callers' own
 * Apex tests) posts at frame 128 (96 for motions 0x21d / 0x227) uShell003 record 241 when Apex, 80 otherwise; GU posts
 * family-01 kind 4 (= 80) and nothing when Apex. Hook apex_breath_mouth at 0xe7cb30 (`mov r9, r2; mov r7, r1`: r2 the
 * flag, r4 this) posts his kind 5 (= 241) with GU's own frame test and GU's request fields (0xe7cba0..0xe7cc64).
 * When Apex 4U also fills two WORK slots that 0x817420 (GU twin 0xe771dc, the tail of vt119) steps every 10 frames:
 * 8 points 780 + 450 k ahead, each snapped to the ground (0x183ad0, |dy| <= 400), where 4U posts uShell003 200 (151 in
 * state 4, the same record) with the slot's hit group (u16 slot +0x18) and the unit's area; GU computes the points and
 * dropped the post. Hook apex_breath_line at 0xe77410 (`mov r5, r4; add r4, sp, #80`: past the ground stores, r0 =
 * slot +0x10, r4 this, the point at GU's sp + 160) posts it: our uShell003 default-path shell (as G-rank Crimson
 * Fatalis' em013_06_shell003.c) armed with his HDS AD_HDS_LINE. Not posted: its effect (83, 20), no GU file (the
 * regular breath's look) and sound 219 (in neither Deviljho's 4U nor GU request list: 4U plays nothing, S). */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "shell.h"
#include "shellswap.h"

#define AD_FAM04_ID     213u        /* GU shell table row em043_00_shell04 (setup 0xe75948, variant 0) */
#define AD_SHELL04_FILE PORT_FID(0x10b0au)    /* his em043_03_shell04 def (the arc builder's EXTRA, after the fields' IDs) */
#define AD_FAM01_ID     212u        /* GU shell table row em043_00_shell01 ([this+0xcac8] for variant 0) */
#define AD_SHELL01_FILE PORT_FID(0x10b0bu)    /* his em043_03_shell01 def */
#define AD_KIND_MOUTH   5u          /* his family-01 kind of 4U uShell003 241 */
#define AD_HDS_LINE     5u          /* his family-01 HDS entry of 4U uShell003 200 */

static uint32_t ad_fid(uint32_t id)
{
    return id == AD_FAM04_ID ? AD_SHELL04_FILE : id == AD_FAM01_ID ? AD_SHELL01_FILE : 0;
}
static int ad_any(uint32_t id) { return id == AD_FAM04_ID || id == AD_FAM01_ID; }

const struct shellswap em043_03_shellswap = { APEX_DEVILJHO_EM_ID, "apex", ad_fid, ad_any };

enum { R0, R1, R2, R3, R4, R5, R12, LR };
#define GU_SP(regs)    ((uint8_t *)((regs) + 8))   /* the trampoline's push {r0-r5, r12, lr} sits right below GU's sp */
typedef int (*at_frame_t)(void *self, float f);
#define atFrame        FN(at_frame_t, 0xb0a30)     /* GU's frame test of 0xe7cb7c */
typedef void (*shell_request_t)(void *mgr, void *param, uint32_t a, uint32_t b);
#define shellRequest   FN(shell_request_t, 0x48c4f0)
#define GU_SHELL_MGR   (*(void **)MAIN(0x1892550))  /* GOT 0x1838da0 */
#define VEC_PARAM30    MAIN(0x1627640)              /* GOT 0x1839284 */
#define EM043_FAM01    0xcac8                       /* u32 family-01 row */
#define REC_GROUP      0xb0a                        /* u16 the request group GU's breath posts take */
#define EN_AREA        0x1054

static const struct shell_family ad_breath = {AD_SHELL01_FILE, AD_FAM01_ID, "apex"};

static int ours(void *self) { return FIELD(uint16_t, self, EN_ID) == APEX_DEVILJHO_EM_ID; }

int apex_breath_mouth_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    if (regs[R2] != 1 || !ours(self)) return 0;
    uint32_t m = curMotion(self);
    if (!atFrame(self, m == 0x21d || m == 0x227 ? 96.0f : 128.0f)) return 0;
    uint8_t *p = shell_param(&ad_breath, self, "mouth hit");
    if (!p) return 0;
    const uint32_t *v30 = (const uint32_t *)VEC_PARAM30;
    FIELD(uint32_t, p, 4) = FIELD(uint32_t, self, EM043_FAM01);
    FIELD(uint32_t, p, 8) = AD_KIND_MOUTH;
    for (int i = 0; i < 3; i++) {
        FIELD(uint32_t, p, 0x10 + 4 * i) = 0;
        FIELD(uint32_t, p, 0x30 + 4 * i) = v30[i];
    }
    FIELD(uint16_t, p, 0x3c) = FIELD(uint16_t, FIELD(uint8_t *, self, EN_RECORD), REC_GROUP);
    shellRequest(GU_SHELL_MGR, p, 0, 0);
    static uint32_t s_n;
    if (++s_n <= 20) logf("apex: breath mouth hit (family %u kind %u, motion %x)", FIELD(uint32_t, self, EM043_FAM01),
                          AD_KIND_MOUTH, m);
    return 0;
}

/* ---- the line hit: 4U uShell003 200, default init / frame path (em013_06_shell003.c's reading, C) ---- */
typedef void (*shell_fn_t)(void *self);
#define shellMove      FN(shell_fn_t, 0x4a2304)    /* base slot 9: owner gone -> kill */
typedef int (*shell_setup_t)(void *self, void *param);
#define shellSetup     FN(shell_setup_t, 0x43b4bc) /* uShellEnemy slot 79 */
#define SLOT_KILL      16

#define L_STATE   (SHELL_FIELDS + 0x00)   /* u8 1 active, 2 done */
#define L_AREA    (SHELL_FIELDS + 0x01)
#define L_GROUP   (SHELL_FIELDS + 0x02)   /* u16 the slot's hit group */
#define L_AGE     (SHELL_FIELDS + 0x04)   /* float [4U +316] */
#define L_START   (SHELL_FIELDS + 0x08)   /* float[3] the point */
#define L_SIZE    (SHELL_FIELDS + 0x18)

static shcls_t s_line;

static int line_setup(void *self, void *param)
{
    if (shellSetup(self, param) != 1) return 0;
    FIELD(uint8_t, self, SH_AREA) = FIELD(uint8_t, self, L_AREA);
    for (int i = 0; i < 3; i++) {
        FIELD(float, self, SH_POS + 4 * i) = FIELD(float, self, SH_POS2 + 4 * i) = FIELD(float, self, L_START + 4 * i);
        FIELD(uint32_t, self, SH_ANGLES + 4 * i) = 0;
    }
    FIELD(uint8_t, self, L_STATE) = 1;
    int armed = shell_arm(&ad_breath, self, AD_HDS_LINE, 31, 2, FIELD(uint16_t, self, L_GROUP));
    static uint32_t s_n;
    if (++s_n <= 24)
        logf("apex: breath line hit at %d %d %d area %u group %x armed %d", (int32_t)FIELD(float, self, SH_POS),
             (int32_t)FIELD(float, self, SH_POS + 4), (int32_t)FIELD(float, self, SH_POS + 8),
             FIELD(uint8_t, self, SH_AREA), FIELD(uint16_t, self, L_GROUP), armed);
    return 1;
}

/* 4U slot 23 0xc54b04, default path 0xc54b88: age += dt; done once the attack window is over or at age 200 */
static void line_move(void *self)
{
    shellMove(self);
    if (!shell_live(self) || FIELD(uint8_t, self, L_STATE) != 1) return;
    float *age = &FIELD(float, self, L_AGE);
    *age += shell_dt(self);
    if (!FIELD(uint8_t, self, SH_ATK0 + ATK_ACTIVE) || *age >= 200.0f) {
        FIELD(uint8_t, self, L_STATE) = 2;
        VCALL0(self, SLOT_KILL);
    }
}

static void *line_new(MtDTI *dti) { (void)dti; return shell_new(&s_line); }
static MtDTI *line_dti(void *self) { (void)self; return &s_line.dti; }
static void line_delete(void *self) { shell_free(&s_line, self); }

int apex_breath_line_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    if (!ours(self)) return 0;
    if (!s_line.registered)
        shell_register(&s_line, &ad_breath, "uShellAd003", L_SIZE, line_new, line_delete, line_dti, line_move,
                       line_setup, 0);
    void *param = shell_param(&ad_breath, self, "line hit");
    if (!param) return 0;
    void *shell = shell_new(&s_line);
    if (!shell) { shell_param_free(param); return 0; }
    const float *pt = (const float *)(GU_SP(regs) + 160);
    for (int i = 0; i < 3; i++) FIELD(float, shell, L_START + 4 * i) = pt[i];
    FIELD(uint8_t, shell, L_AREA) = FIELD(uint8_t, self, EN_AREA);
    FIELD(uint16_t, shell, L_GROUP) = FIELD(uint16_t, (void *)regs[R0], 8);
    shell_start(&ad_breath, shell, param, "line hit");
    return 0;
}

/* ---- Apex Rajang's boulder (retest 2026-12-08: none in 7/77 -> 7/78 -> 1/60..1/62) ----
 * 4U slot 47 0x73825c (C): 1/60's start sets the rock kind W+0x15 = 3 (0x7383dc); 1/61's posts the rock shell of that
 * kind (0x7383e8: 0x66238c, message 27 of 0x660e88, ctor 0xc7b230) at joint 8 + (62, -135, -378); 1/57's posts it at
 * joint 12 + (10, -90, -15). GU's slot 129 0xde5384 (C) kept 1/57's post (row 170, kind W+0x15, 0xde5578) and the
 * kind stores 1/54 / 1/55 / 1/56 / 1/63 = 0 / 1 / 2 / 3, and has no 1/60 / 1/61 case: his 1/60..1/62 had no rock.
 * Kind (C, tools/efxpreview.py, dump/efxpreview/rajang_rock_kinds.png): 4U's rock ctor reads EFL (group, id) and
 * element mask per kind from 0x102dc00: kinds 0..2 em019_030 masks 4 / 1 / 2, kind 3 em112_003 (the Apex's own plain
 * brown rock). GU's em023_00_015 holds 4U's three as masks 4 / 1 / 2 (PEL u 262 / 260 / 261) and gives its kind 3 a
 * lava rock of its own (mask 8, PEL u 266; kind 0's sh physics, HDS entry 0 with 4 bytes changed), which GU's AI
 * (em023_00_cmdtbl g1 s28, not in 4U's em019_cmd) starts as 1/63 on stage 8 (Volcano) areas 4 / 5 / 7 (ops 0x2a / 0x07:
 * enemy+0x1053 / +0x1054) and as 1/54 (kind 0, 4U's base rock) everywhere else. So his 1/60 starts as that same pick:
 * the Apex's plain rock is GU's kind 0, the lava rock where a GU Rajang lifts one. DEVIATION (S): 4U's em112_003 rock
 * model (no GU file) is drawn as GU's kind-0 rock.
 * 1/61 starts as 1/57 (GU's own post), marked (module/shellswap.c) so the request takes his copy of the family
 * (tools/rock_apex.py): GU's sh FUPs hold every kind at 1/57's joint 12 + offset (C), his at 4U 1/61's joint 8 (GU's
 * em023 skeleton = 4U em019's, C), offset fitted to GU's smaller rock (S); his base 1/57 keeps GU's family. Multiplayer: every machine
 * runs slot 129 at its action start and posts its own rock, as GU's 1/57 (the swap is local, one request). */
#define AR_FAM22_ID     170u        /* GU shell table row em023_00_shell22 (0xde55f0, variant 0) */
#define AR_SHELL22_FILE PORT_FID(0x10ad1u)    /* his em023_03_shell22 def (the arc builder's EXTRA_LATE, after bodydata) */
#define GU_VOLCANO      8u

static uint32_t ar_fid(uint32_t id) { return id == AR_FAM22_ID ? AR_SHELL22_FILE : 0; }

const struct shellswap em023_03_shellswap = { APEX_RAJANG_EM_ID, "apexr", ar_fid, 0 };

int apex_rajang_rock_c(uint32_t *regs)       /* 0xde5384 entry: r0 = this, r1 = category, r2 = number */
{
    void *self = (void *)regs[R0];
    if (regs[R1] != 1 || (regs[R2] != 60 && regs[R2] != 61) || FIELD(uint16_t, self, EN_ID) != APEX_RAJANG_EM_ID)
        return 0;
    if (regs[R2] == 61) {
        shellswap_mark(self);
        regs[R2] = 57;
        return 0;
    }
    uint8_t area = FIELD(uint8_t, self, EN_AREA);
    regs[R2] = FIELD(uint8_t, self, EN_STAGE) == GU_VOLCANO && (area == 4 || area == 5 || area == 7) ? 63 : 54;
    return 0;
}
