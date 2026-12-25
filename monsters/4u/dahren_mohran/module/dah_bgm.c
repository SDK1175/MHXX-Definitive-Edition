/* dah_bgm.c: Dah'ren Mohran's three 4U themes through the core's BGM hooks (module/bgm.c). C = read in code.
 *
 * 4U (C, 2026-12-10): the battle-music selector 0x30e16c, em 46 (jump table entry 35 at 0x30e278 -> 0x30e4e4):
 *   stage area [stage+0xc90] != 2 -> sequence 11 (bgm_em046);
 *   area 2: byte [r0]+0x1779 != 0 -> 13 (bgm_Eiyu), else 12 (bgm_em046_2).
 * The byte +0x1779 is set by uEm046's slot 47 when reaction 10/136 starts (0x834e00: strb 1, C); its clear was not
 * traced (G: quest start). Here: dah_bgm_eiyu() from the action start (em092_slots.c), cleared when a Dah'ren spawns.
 * Files: tools/bgm_em092.py -> sequences 11 / 12 / 13 = DAHREN_MOHRAN_BGM_ID0 / ID1 / ID2 in the arc's extra STQR.
 * GU: the area is the local player's (0x4971c, module/shell.c playerArea), as 4U's stage area. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"
#include "em092.h"

/* build_em092_arc.py extras: 'bgm_stqr' = 0x10f1f (tools/em092_00_manifest.json; IDs only ever grow) */
#define DAH_FILE_BGM_STQR PORT_FID(0x10f1fu)
#define playerArea FN(uint32_t (*)(void), 0x4971c)

static uint8_t s_eiyu;

void dah_bgm_eiyu(uint32_t on)
{
    if (on && !s_eiyu) logf("dahport: bgm Eiyu armed (10/136)");
    s_eiyu = (uint8_t)on;
}

static int dah_quest(void) { return port_running_quest(0) == DAHREN_MOHRAN_PORT; }
static int dah_area2(void *unit) { (void)unit; return playerArea() == 2; }
static int dah_eiyu(void *unit) { (void)unit; return playerArea() == 2 && s_eiyu; }

static const struct port_bgm k_bgm = {
    "dahport", "em092", {EM092_ID & 0xffu, 0, 0, 0}, {DAHREN_MOHRAN_STANDIN_ID & 0xffu, 0}, dah_quest,
    DAH_FILE_BGM_STQR, {DAHREN_MOHRAN_BGM_ID0, DAHREN_MOHRAN_BGM_ID1}, dah_area2,
};

void dah_bgm_register(void)
{
    port_bgm_register(&k_bgm);
    port_bgm_third(&k_bgm, DAHREN_MOHRAN_BGM_ID2, dah_eiyu);   /* bgm_Eiyu (core: module/bgm.c port_bgm_third) */
}
