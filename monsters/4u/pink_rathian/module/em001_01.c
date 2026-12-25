/* em001_01.c: Pink Rathian (GU Rathian variant 1, ID 0x101): what her 4U code does differently from GU's Rath class
 * uEm001_00, and her log (prefix "prport:"). C = confirmed in code, S = strong, G = guess.
 *
 * 4U runs her in the Rath class uEm001 (em 1..6: Rathian, Rathalos, Pink, Azure, Gold, Silver; no uEm002..006 DTI, C).
 * GU's uEm001_00 (ctor 0xcefe98, vtable 0x179acf8) runs Rathian and Rathalos as variants 0 / 2 / 4 and still holds 4U's
 * variant-1 branches (her action swaps in slot 127, 4/24's frame check, reaction 10/148's table, the AI table's
 * variant-1 bodies = 4U em003's): nothing to do there. Azure Rathalos (em 4 in 4U, GU Rathalos
 * variant 1, ID 0x102: monsters/4u/azure_rathalos) shares this class, so every hook below that he needs too is ONE
 * handler for both IDs (the porting guide: a hook site's second user turns its handler into a shared dispatcher); his
 * own lines name him ("arport:").
 * 1. Slot 86 d0ca90 preloads the three shell families (this+0xcac4 / cac8 / cacc, then 0x48c388 per family) only for
 *    variants 0 / 2 / 4 (em 1: 84 / 90 / 96, 85 / 91 / 97, 86 / 92 / 98; em 2: 87 / 93 / none, 88 / 94 / 99, 89 / 95 /
 *    100); variant 1 keeps the ctor's 0x19d and gets none, so every shot (fireballs, the 7/0 family's uShell003 hits of
 *    family 90) would be refused (the G-rank Crimson Fatalis lesson). Hook em001_01_preload at d0cbc0, the tail every
 *    path reaches (`movw r0, #0xcac4; movw r5, #0x19d`, r4 = this), before the three preload checks: her variant 0's
 *    families. Review 2026-12-01 (C), solved in section 6: two of her actions post family-01 kinds that Rathian's
 *    family 90 (em001_00_shell01: kinds 0..2, 6..9, 13..15, 20, 44..46) lacks, through d0ccfc on [this+0xcac8]: 7/77
 *    (d008e8 mode 1 -> d0d1ec) kinds 3 / 4 / 5 (above rank 4: 38 / 39 / 40) and 7/117 (d06cd8 mode 1 -> d0eba4) the
 *    same; only Gold's family 91 and Dreadqueen's 92 hold them (4U posts her uShell003 85 / 86, G 201 / 202 there, the
 *    records she shares with Gold). Her own copy of family 90 with Gold's kinds takes those requests (section 6).
 *    Azure Rathalos takes Rathalos'
 *    variant-0 families 87 / 93 here, and every request of them he owns takes his own copies (the core's
 *    module/shellswap.c, monsters/4u/azure_rathalos/module/em002_01.c: Rathalos' kinds + 7/112's 37 and the G 7/17's
 *    41..43, which only Silver's / Dreadking's families hold).
 * 2. Her eating cost (4U 1/6 0x6dee6c: 0x93bac0(this, 1, 20) for em 3 / 4, 30 for em 1 / 2) is data in GU (0x9cf7c
 *    reads [this+0x75f0]+196 = the dtbparts of the variant's own arc, C): her arc's dtbparts holds 20
 *    (tools/build_em001_01_arc.py), no hook.
 * 3. The partner (4U slot 47 0x6eb79c -> 0x6dea60: em 1 <-> 2, 3 <-> 4, 5 <-> 6, then 0x93c198 / 0x917a2c find that em
 *    in another area, C): 4U Pink's partner is Azure Rathalos. GU's twin, slot 129 cf0658, maps the full ID (1 <-> 2,
 *    0x201 <-> 0x202, 0x401 <-> 0x402) and gives every other ID the default 2 (Rathalos), passed to 0xbe5ec(this,
 *    partner, area) / 0xbe9e8(this, partner, area, 100, -1.0, ..) at seven calls. Hooks em001_01_partner_a..g at the
 *    `mov r0, r4; bl` pair of each call (r1 = the partner, r4 = this): for her (0x101) GU's default 2 becomes 0x102,
 *    for Azure (0x102) 0x101, as 4U's map (S that GU's seven calls are 4U's four: the same map at every one).
 * 4. The log (no change to the game): the first Pink Rathian of each quest, each new action with the AI script that
 *    started it, and each new motion, from slot 125 cf1550 (hook em001_01_act at its entry, `movw r1, #0x73e0; ldrb r1,
 *    [r0, r1]`: r0 = this). Her actions come from GU's em001_00 AI table, whose variant-1 bodies are 4U em001_cmd's
 *    em-3 scripts. Also each start of the six actions whose motions GU's Rathian bank lacked
 *    (7/80, 7/83, 7/88, 7/89, 7/113, 7/114: her own bank 4, effects_em001_01.py) is in that log, with its motion.
 * 5. Her 4U stage cases on her two maps' aliases. The AI table's op 0x2a cases are the
 *    core's (module/stage_alias.c stage_ai_case, allocations.toml ai_stage_maps: Sunken Hollow 254, Heaven's Mount
 *    182). The class code reads the stage itself once where 4U had a stage-5 case: AI condition 2 (slot 133 cf48d8,
 *    the twin of 4U slot 51 case 2 0x6ec080: 4U stage 0 -> 0, stage 1 area 5 -> 2, stage 5 area 8 -> 2; GU stage 0
 *    -> 0, 182 area 8 -> 2, 11 area 5 -> 2, else 0; C). On the Heaven's Mount alias vt slot 39 gives the host's 24,
 *    which no case takes. Hook em001_01_cond2 at cf48e8 (`mov r6, #0; cmp r0, #0` right after the slot-39 call, r0 =
 *    the stage, r4 = this) puts the core's port_ai_stage(this, r0) in r0, so the 182 case runs for her there (for
 *    Azure Rathalos too, once his entry lists the map). GU's Rathian and every other caller keep the stage they read.
 *    Her other stage reads hold no 4U stage-2 / 5 case (C, phase-1 study: slot 227 cf05fc stages 5 / 11 GU's own,
 *    slot 230 cf1378 11, slot 137 cf5c44 1 / 7, cf40d4 / cf5fdc / cf63e0 / cf650c GU stage 2). */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define AZURE_ID     AZURE_RATHALOS_EM_ID   /* alloc.h: GU Rathalos variant 1 */
#define RATHALOS_ID  0x2u       /* GU's default partner in slot 129 */

static int pink(const void *self)
{
    return self && FIELD(uint16_t, self, EN_ID) == PINK_RATHIAN_EM_ID;
}

static int azure(const void *self)
{
    return self && FIELD(uint16_t, self, EN_ID) == AZURE_ID;
}

static const char *tag(const void *self)
{
    return pink(self) ? "prport" : "arport";
}

/* ---- 1. the shell preload (hook em001_01_preload 0xd0cbc0: r4 = this) */
#define SHELL_IDS    0xcac4u    /* three u32 shell family ids, ctor 0x19d = none (cefeb8..cefecc) */
#define SHELL_NONE   0x19du
int em001_01_preload_c(uint32_t *regs)
{
    static uint32_t s_n;
    uint8_t *self = (uint8_t *)regs[R4];
    uint32_t f0, f1, f2;
    if ((!pink(self) && !azure(self)) || FIELD(uint32_t, self, SHELL_IDS) != SHELL_NONE) return 0;
    if (pink(self)) f0 = 84, f1 = 90, f2 = 96;                       /* em 1 variant 0: d0cad0..d0caec */
    else f0 = 87, f1 = 93, f2 = SHELL_NONE;                          /* em 2 variant 0: d0cb0c..d0cb28 */
    FIELD(uint32_t, self, SHELL_IDS) = f0;
    FIELD(uint32_t, self, SHELL_IDS + 4) = f1;
    FIELD(uint32_t, self, SHELL_IDS + 8) = f2;
    if (++s_n <= 8) logf("%s: shell families %u / %u / %u preloaded (variant 0's branch of slot 86 d0ca90)", tag(self),
                         f0, f1, f2);
    return 0;
}

/* ---- 3. the partner (hooks em001_01_partner_a..g at slot 129's seven partner calls: r1 = partner ID, r4 = this) */
static int partner(uint32_t *regs, const char *call)
{
    static uint32_t s_n, s_quest;
    void *self = (void *)regs[R4];
    uint32_t want;
    if (regs[R1] != RATHALOS_ID || (!pink(self) && !azure(self))) return 0;
    want = pink(self) ? AZURE_ID : PINK_RATHIAN_EM_ID;             /* 4U 0x6dea60: em 3 <-> 4 */
    regs[R1] = want;
    if (port_quest_id() != s_quest) {
        s_quest = port_quest_id();
        s_n = 0;
    }
    if (++s_n <= 12)
        logf("%s: partner call %s in action %u/%u, area %u: GU's default %x -> %x (4U 0x6dea60)", tag(self), call,
             FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM), FIELD(uint8_t, self, 0x1054),
             RATHALOS_ID, want);
    return 0;
}

int em001_01_partner_a_c(uint32_t *regs) { return partner(regs, "cf0d38 0xbe5ec"); }
int em001_01_partner_b_c(uint32_t *regs) { return partner(regs, "cf0f30 0xbe5ec"); }
int em001_01_partner_c_c(uint32_t *regs) { return partner(regs, "cf0fe0 0xbe5ec"); }
int em001_01_partner_d_c(uint32_t *regs) { return partner(regs, "cf1034 0xbe9e8"); }
int em001_01_partner_e_c(uint32_t *regs) { return partner(regs, "cf10a8 0xbe5ec"); }
int em001_01_partner_f_c(uint32_t *regs) { return partner(regs, "cf111c 0xbe9e8"); }
int em001_01_partner_g_c(uint32_t *regs) { return partner(regs, "cf1154 0xbe5ec"); }

/* ---- 4. the log (hook em001_01_act at slot 125 cf1550: r0 = this) */
#define REC(self)    FIELD(uint8_t *, self, EN_RECORD)
#define EN_AREA      0x1054      /* u8 current area (Black Diablos' em007_02.c) */
#define EN_SCRIPT    0x72fc      /* u8 group, u8 script of the running AI script (Monoblos' em007_01_diag.c) */
#define MAX_LINES    3000u

static int bank4_act(uint32_t act)      /* her actions whose motions her own bank 4 adds (d01444, d067a4) */
{
    return act == 0x750 || act == 0x753 || act == 0x758 || act == 0x759 || act == 0x771 || act == 0x772;
}

int em001_01_act_c(uint32_t *regs)
{
    static void *s_self[2];
    static uint32_t s_act[2], s_mot[2], s_lines, s_quest;
    void *self = (void *)regs[R0];
    uint8_t *rec;
    uint32_t act, mot, k;
    if ((!pink(self) && !azure(self)) || !(rec = REC(self))) return 0;
    k = azure(self);
    if (port_quest_id() != s_quest) {
        s_quest = port_quest_id();
        s_self[0] = s_self[1] = 0;
        s_lines = 0;
    }
    if (s_lines >= MAX_LINES) return 0;
    if (!s_self[k]) {
        s_self[k] = self;
        s_act[k] = s_mot[k] = ~0u;
        s_lines++;
        logf("%s: em%s %x first dispatch, quest %u, hp %d", tag(self), k ? "002_01" : "001_01",
             (uint32_t)(uintptr_t)self, s_quest, FIELD(int32_t, rec, REC_HP + 4));
    }
    if (self != s_self[k]) return 0;
    act = (uint32_t)FIELD(uint8_t, self, EN_ACT_CAT) << 8 | FIELD(uint8_t, self, EN_ACT_NUM);
    mot = curMotion(self);
    if (act != s_act[k]) {
        int32_t hp = FIELD(int32_t, rec, REC_HP), mx = FIELD(int32_t, rec, REC_HP + 4);
        s_lines++;
        logf("%s: em%s action %u/%u (motion %x%s) area %u hp %d%% script g%u s%u", tag(self), k ? "002_01" : "001_01",
             act >> 8, act & 0xff, mot, !k && bank4_act(act) ? ", her bank-4 move" : "", FIELD(uint8_t, self, EN_AREA),
             mx > 0 ? hp * 100 / mx : 0, FIELD(uint8_t, self, EN_SCRIPT), FIELD(uint8_t, self, EN_SCRIPT + 1));
    } else if (mot != s_mot[k]) {
        s_lines++;
        logf("%s: em%s motion %x (action %u/%u)", tag(self), k ? "002_01" : "001_01", mot, act >> 8, act & 0xff);
    }
    s_act[k] = act;
    s_mot[k] = mot;
    return 0;
}

/* ---- 5. AI condition 2's stage (hook em001_01_cond2 0xcf48e8, case 2 of slot 133 right after its vt slot 39 call:
 * r0 = the stage, r4 = this; the displaced `mov r6, #0; cmp r0, #0` then test r0) */
int em001_01_cond2_c(uint32_t *regs)
{
    static uint32_t s_n, s_quest;
    void *self = (void *)regs[R4];
    uint32_t stage = regs[R0], v = port_ai_stage(self, stage);
    if (v == stage) return 0;
    if (port_quest_id() != s_quest) {
        s_quest = port_quest_id();
        s_n = 0;
    }
    if (++s_n <= 4) logf("%s: AI condition 2 reads stage %u as %u (4U's stage case), area %u", tag(self), stage, v,
                         FIELD(uint8_t, self, EN_AREA));
    regs[R0] = v;
    return 0;
}

/* ---- 6. her own shell family (core module/shellswap.c, struct shellswap; tools/shots_em001_01.py).
 * Her 7/77 and 7/117 post family-01 kinds 3 / 4 / 5 (above rank 4: 38 / 39 / 40) through d0ccfc on
 * [this+0xcac8] = 90 (section 1), which Rathian's em001_00_shell01 lacks; GU holds them only in Gold's 91 /
 * Dreadqueen's 92 (C). GU caches one def per shell id for every monster (0x48c388) and a GU Rathian can share her
 * quests, so family 90 stays GU's: every request of 90 she owns (her class's posts and their shells' children) takes
 * her copy (Rathian's family + Gold's six kinds: 4U uShell003 85 / 86 / 201 / 202, her 4U records), found by file ID
 * PR_SHELL01_FILE (tools/build_em001_01_arc.py asserts it and the row). Log: "mhgu-de: shell swap pr". */
#include "shellswap.h"
#define PR_FAM01_ID     90u         /* GU shell table row em001_00_shell01 (slot 86 d0cad0.., variant 0 of em 1) */
#define PR_SHELL01_FILE PORT_FID(0x10dd4u)    /* her em001_01_shell01 def (the arc builder's EXTRA_ORDER 'shell01') */

static uint32_t pr_fid(uint32_t id) { return id == PR_FAM01_ID ? PR_SHELL01_FILE : 0; }
static int pr_any(uint32_t id) { return id == PR_FAM01_ID; }

const struct shellswap em001_01_shellswap = { PINK_RATHIAN_EM_ID, "pr", pr_fid, pr_any };
