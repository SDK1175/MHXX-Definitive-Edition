/* em065_01.c: Ash Kecha Wacha (GU Kecha Wacha variant 1, ID 0x141): its 4U shots and their sound (prefix "akport:").
 * C = confirmed in code, S = strong, G = guess. 4U = MH4U v1.1, GU = MHGU 1.4. The 4U facts: notes/study-4u.md item 1,
 * monsters/4u/ash_kecha_wacha/tools/shots_em065_01.py and sound_em065_01.py.
 *
 * 4U (C): Ash runs on Kecha Wacha's class uEm020; its four shot handlers 0x73f524 (motion 0x24e), 0x73f8a4 (0x250),
 * 0x742a88 (0x24d) and 0x741050 (0x272 / 0x273, Ash-only actions 7/72 / 7/73) post Kecha's shells with Ash's kinds
 * (uShell012 sub 31 / 32, uShell003 155 / 154: fire balls, a fireblight splash) and, for em 90 only (W+0x1c0 == 90),
 * sound 206 (the kachikachi wave) at joint 131 (0x93093c(this, 131) -> 0x312484, a point request, area W+0x14c) each
 * time the motion passes the next frame of a per-handler table (counter W[0xe28]+0x145, 0x941dbc frame test, table
 * ends at -1.0): 0xe0a290 {66, 85, 91}, 0xe0a2a0 {13, 28, 46, 54}, 0xe0a2c8 {10, 57, 66, 84}, 0xe0a2b8 {5, 15, 27}.
 * GU (C): the twins 0xf538a4, 0xf53b4c, 0xf56aa0, 0xf5513c load the variant byte (+0xb5f5) once, `movw r0, #0xb5f5;
 * mov rX, r4; ldrb r0, [rX, r0]!` (rX = r9 / r8 / r9 / r8), run for variant 1 the frame-table counter ([+0x1428]+0x1a2,
 * 0xb0a30 = 4U's frame test) without the sound, and post their shells (0x116..0x119) only when [rX] reads 0 (0xf539e4,
 * 0xf53c9c / 0xf53d28, 0xf56bdc, 0xf556fc); rX is read nowhere else in them (C, every use listed).
 * So (hooks em065_01_shot_a..d at the `mov rX, r4` of each: `mov rX, r4; ldrb r0, [rX, r0]!` displaced, r0 = 0xb5f5,
 * r4 = this): for Ash the hook runs 4U's sound step (its own counter on GU's byte, 4U's table) and points the load at a
 * zero byte (Purple Gypceros' em009_01_shots.c alias), so GU's variant-1 counter block is skipped (its work done here)
 * and every gate below takes GU's Kecha posts; the core swap (module/shellswap.c) gives every 0x116..0x119 request of
 * Ash its own family copy (shots_em065_01.py: its hit data with 4U's fire / fireblight, its PEL u with its 4U EFLs),
 * whoever posts it: its class and the children its shells post (owner = Ash).
 * The sound plays from Ash's own request (manifest field 13, sound_em065_01.py: GU Kecha's + 206) through GU's point
 * request 0x4efb98 (= 4U 0x312484; module/shell.c shell_snd_joint_pos).
 * Multiplayer: every machine runs GU's handlers and posts its own shells and sounds, as 4U (no net test in its posts,
 * C). All addresses through MAIN / FN. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"
#include "shell.h"
#include "shellswap.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define IS_ASH(p)     ((p) && FIELD(uint16_t, (p), EN_ID) == ASH_KECHA_WACHA_EM_ID)
#define VARIANT_OFF   0xb5f5u       /* the handlers' `movw r0, #0xb5f5` */
#define WORK          0x1428        /* [this+0x1428] = 4U W+0xe28 (the handlers' `ldr r0, [r7, r0]!`) */
#define COUNT         0x1a2         /* 4U +0x145 */
#define EN_AREA_B     0x1054        /* u8 map area [4U W+0x14c] */
#define SE_KACHIKACHI 206u          /* 4U request 206 = em090_se_kachikachi_pre_atk (sound_em065_01.py) */
#define SE_JOINT      131u

typedef int (*atFrame_t)(void *self, float frame);
#define atFrame       FN(atFrame_t, 0xb0a30)      /* [4U 0x941dbc] */

static void note(const char *fmt, uint32_t a, uint32_t b)
{
    static uint32_t s_n, s_quest;
    if (port_quest_id() != s_quest) { s_quest = port_quest_id(); s_n = 0; }
    if (s_n++ < 60) logf(fmt, a, b);
}

/* ---- the swap: its family copies by GU shell id (shots_em065_01.py FAMILIES; the arc builder asserts these IDs) */
static uint32_t ak_fid(uint32_t id)
{
    switch (id) {
    case 0x116: return PORT_FID(0x10fd0u);    /* em065_01_shell00: the 7/72 / 7/73 ball (4U uShell012 32, record 27) */
    case 0x117: return PORT_FID(0x10fd1u);    /* em065_01_shell01: kind 1 the splash (uShell003 154), 2 / 3 the hit (155) */
    case 0x118: return PORT_FID(0x10fd2u);    /* em065_01_shell13: the ball (uShell012 31, record 26) */
    case 0x119: return PORT_FID(0x10fd3u);    /* em065_01_shell23: the ball (uShell012 31, record 26) */
    default: return 0;
    }
}
static int ak_any(uint32_t id) { return id >= 0x116 && id <= 0x119; }
const struct shellswap em065_01_shellswap = { ASH_KECHA_WACHA_EM_ID, "ak", ak_fid, ak_any };

/* ---- the four handlers (hooks em065_01_shot_a..d) */
static const uint8_t k_variant0 = 0;
static const float k_frames_a[] = { 66.0f, 85.0f, 91.0f };              /* 4U 0xe0a290 (0x73f524) */
static const float k_frames_b[] = { 13.0f, 28.0f, 46.0f, 54.0f };       /* 4U 0xe0a2a0 (0x73f8a4) */
static const float k_frames_c[] = { 10.0f, 57.0f, 66.0f, 84.0f };       /* 4U 0xe0a2c8 (0x742a88) */
static const float k_frames_d[] = { 5.0f, 15.0f, 27.0f };               /* 4U 0xe0a2b8 (0x741050) */

static int shot(uint32_t *regs, const float *frames, uint32_t n, char which)
{
    void *self = (void *)regs[R4];
    if (!IS_ASH(self) || regs[R0] != VARIANT_OFF) return 0;
    uint8_t *w = FIELD(uint8_t *, self, WORK);
    if (w) {
        uint8_t c = w[COUNT];
        if (c < n && atFrame(self, frames[c])) {        /* 4U: frame test of table[counter], then the -1 end test */
            w[COUNT] = (uint8_t)(c + 1);
            shell_snd_joint_pos(self, SE_KACHIKACHI, SE_JOINT, FIELD(uint8_t, self, EN_AREA_B));
            note("akport: handler %c: sound 206 at joint 131, frame %u", (uint32_t)which, (uint32_t)frames[c]);
        }
    }
    regs[R0] = (uint32_t)(uintptr_t)&k_variant0 - regs[R4];   /* rX = &k_variant0, r0 = 0: GU's Kecha posts */
    return 0;
}

int em065_01_shot_a_c(uint32_t *regs) { return shot(regs, k_frames_a, 3, 'a'); }    /* 0xf53950 (0xf538a4) */
int em065_01_shot_b_c(uint32_t *regs) { return shot(regs, k_frames_b, 4, 'b'); }    /* 0xf53bf8 (0xf53b4c) */
int em065_01_shot_c_c(uint32_t *regs) { return shot(regs, k_frames_c, 4, 'c'); }    /* 0xf56b40 (0xf56aa0) */
int em065_01_shot_d_c(uint32_t *regs) { return shot(regs, k_frames_d, 3, 'd'); }    /* 0xf55634 (0xf5513c) */
