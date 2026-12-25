/* em092_shell.h: Dah'ren Mohran's shells (em092_shell*.c), the port of the four 4U shell classes uEm046 posts:
 * uShell005 (0x661d18), uShell012 (0x661f6c), uShell016 (0x6620c4), uShell020 (0x6621a0). The public entry points
 * (dah_shell_4u / dah_shell_frame / dah_shell_release) are in em092.h; this header is the shell files' own, plus the
 * uShell020 accessors the other em092 files need (AI condition 9, part break, the launch calls of cat 7).
 * C = read in 4U code, S = strong, G = guess. */
#pragma once
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "shell.h"
#include "efx.h"
#include "em092.h"

/* The family shell\em\em092_00_shell00\em092_00_00 (build_em092_arc.py shell_family: Kushala's family 00 copied as
 * Dalamadur's, HDS / HTS from the 4U inline records below). Def file ID = em092_00's manifest extra 'shell00' (the
 * build asserts it equals this); row id param+4 = 175 as Kushala's / Gogmazios' / Dalamadur's family. */
#define DAH_SHELL_FILE PORT_FID(0x10f3bu)
#define DAH_SHELL_ROW  175u
extern const struct shell_family dah_shells;     /* em092_shell.c, log prefix "dahport" */

/* HDS entries in the build's order (build_em092_arc.py SHELL_HDS); 4U 0x9ab120(shell, records, volumes, record) */
enum {
    DAH_HDS_U012_2 = 0,   /* uShell012 records 0x1028958 / volumes 0x1028904, record 2 (sub 2, the thrown rock) */
    DAH_HDS_U005_9 = 1,   /* uShell005 records 0x1025bc8 / volumes 0x1025b58, record 9 (sub 9, tremor) */
    DAH_HDS_U016_5 = 2,   /* uShell016 records 0x102b3d0 / volumes 0x102b370, record 5 (0x102bad8[5]) */
    DAH_HDS_U016_6 = 3,   /* the same, record 6 (0x102bad8[6]) */
    DAH_HDS_U020_1 = 4,   /* uShell020 records 0x102c5e0 / volumes 0x102c528, record 1 (init, on the back) */
    DAH_HDS_U020_0 = 5,   /* the same, record 0 (= kind 0, re-armed by the launch 0xc743a4) */
};

/* PEL u list-2 records the class code posts (efx.h): tools/build_em092_arc.py CODE_FX appends them (2026-12-10; list
 * 2 = list 1 there, list2=None), from em046's own EFLs at the 4U element masks. 4U group 55 = em046 EFLs (table
 * 0xef895c[55] -> 0xef6e80, C). */
#define DAH_EFX_ROCK_FLY    4600u   /* em046_005 (55, 5), mask -1, scale 1.0, on the uShell012 sub 2 shell (0xc61058) */
#define DAH_EFX_ROCK_HIT    4601u   /* em046_006 (55, 6), mask -1, scale 1.0, world point (0xc62588) */
#define DAH_EFX_LAND        4602u   /* em046_010 (55, 8), mask -1 (request +0x10; +0xc 0x2101 = flags), on the uShell020
                                       shell (0xc740e8) */
#define DAH_EFX_LAND_SAND   4603u   /* em046_033 (55, 24), mask -1, the same, area 2 off ground byte 1 */
#define DAH_EFX_ROCK_BREAK  4604u   /* em046_012 (55, 10), mask -1 (request +0x10; 0x100 = the post's flags argument), world point, yaw rotation
                                       (0xc7435c) */
#define DAH_EFX_SPRAY_A     4605u   /* em046_001 (55, 1), 7.21 frame 200 on the monster, joint 255 (0x82e390) */
#define DAH_EFX_SPRAY_B     4606u   /* em046_021 (55, 17), 7.21 frame 1480 on joint 4 (0x82e460) */
#define DAH_EFX_JET_A       4607u   /* em046_000 (55, 0) = uEffect002 26, world, moved along the uShell016 sub 5 capsule */
#define DAH_EFX_JET_B       4608u   /* em046_002 (55, 2) = uEffect002 32, the same (em092_shell016.c) */
#define DAH_EFX_GONG_RING   4609u   /* 4U m06's m06com_000 (group 99 file 0), mask -1, world point: the Hunting Gong's
                                       ring (uShell022 kind 1 0xc76304, em092_gong.c) */
#define DAH_EFX_ARROW       4610u   /* + i (i < 15): 4U common cm000_002 (uEffect002 28 = (0, 2)), element 2 (mask 4),
                                       scale 1.75, following joint + offset of em092_slots.c k_arrow[i] */
#define DAH_EFX_SANDFX      4625u   /* em046_015 (55, 12), mask -1, follows joint 0: 4U effect controller kind 5
                                       (uMhEffCtrl000 0x32402c) while surfaced (em092_slots.c sand_fx) */
#define DAH_EFX_SEVER       4626u   /* em046_007 (55, 7), mask -1, world point: 4U 0x949a74's brace sever effect
                                       (em092_slots.c sever_fx) */
/* 4U's hunter dust of the rope pull-back and the deck fall (4U pl_qe records; build_em092_arc.py HUNTER_DUST, posted
 * at the hunter by em092_dust.c): world records, the request carries place, rotation, scale and ground set */
#define DAH_EFX_DUST_6      4627u   /* qe007_000: rope lie frame 20 */
#define DAH_EFX_DUST_5      4628u   /* cm007_002: rope lie frame 54 */
#define DAH_EFX_DUST_53     4629u   /* qe007_005, rot 180, scale 1.2, every 26 frames: rope lie / pull */
#define DAH_EFX_DUST_7      4630u   /* qe007_000, scale 1.6: deck fall / hold */
#define DAH_EFX_DUST_11     4631u   /* qe007_005: deck fall frame 32 */
/* uShell020's model, 4U effect model {group 55, model 0} (0xc736e4 -> 0xc0a360; table 0xef8c4c, C):
 * effect\base\em\em046\em046_missle, converted with a stage material into the em092 arc (build_em092_arc.py MISSLE);
 * em092_shell020.c finds it by MISSLE_HASH = crc32(path) ^ ~0 (the build asserts it) */
#define DAH_MISSLE_PATH     "effect\\base\\em\\em046\\em046_missle"

/* 4U sound request ids of snd_em046 (names: the bank entry their group / note picks, C) */
#define DAH_SND_ROCK_SHIP   202u    /* em046_se_iwa_sentai_hit */
#define DAH_SND_ROCK_SAND   203u    /* em046_se_iwa_sabaku_hit */
#define DAH_SND_BIG_ROCK    207u    /* em046_se_Big_Rock (uShell020 landing) */
#define DAH_SND_ROCK_CRUSH  208u    /* em046_se_Big_Rock_Crush (uShell020 broken) */
#define DAH_SND_FIRE        213u    /* em046_se_fire (uShell016 sub 5, once) */
#define DAH_SND_RELOAD      220u    /* em046_se_rock_reload (uShell020 init) */

/* uShell016's spawn block as 4U lays it out (the caller's r2; C from the ctor 0xc6f900 reads) */
typedef struct {
    uint32_t joint;       /* +0x00 -> +0x2a4 */
    uint32_t pad04;
    float off[3];         /* +0x08 -> +0x270 */
    uint32_t pad14;
    uint8_t b18;          /* +0x18 -> +0xf3 */
    uint8_t pad19;
    uint16_t xang;        /* +0x1a -> +0x290 (+ owner W+0x1a8) */
    uint16_t yang;        /* +0x1c -> +0x294 (+ owner W+0x1ac) */
    uint16_t pad1e;
} dah_spawn016;

/* ---- per class posts (the dispatcher's translation of the 4U wrapper arguments) ---- */
void *dah_s005_post(void *owner, uint32_t sub, const float *pos, uint32_t group, float scale);
void *dah_s012_post(void *owner, uint32_t sub, const float *a, const float *b, const float *c, uint32_t group);
void *dah_s016_post(void *owner, const dah_spawn016 *sp, uint32_t sub, uint32_t group, float f2a8, float len,
                    const float *v280);
void *dah_s020_post(void *owner, uint32_t kind, uint32_t joint, const float *a, const float *b, float dur);

/* ---- uShell020 accessors for the other em092 files (prototypes to be copied into em092.h by the coordinator) ---- */
uint32_t dah_shell20_state(void *sh);   /* 4U +0xf2: 0 on the back, 1 flying, 2 landed; 0 for an unknown pointer */
void dah_shell20_break(void *sh);       /* 4U part-2 break (slot 64): +0x26c = 0 when +0xf2 == 0 */
/* 4U 0xc743a4(shell, &target, &velocity, &acceleration, station, flag) */
void dah_shell20_launch(void *sh, const float *target, const float *vel, const float *acc, uint32_t station,
                        uint32_t flag);

/* ---- registry (em092_shell.c): every live shell of ours with its owner ---- */
void dah_shell_track(void *shell, void *owner);
void dah_shell_untrack(void *shell);
void *dah_shell_tracked_owner(void *shell);     /* 0 = unknown shell or owner released */
int dah_shell_is_ours(void *shell);
