/* em011_01.h: Oroshi Kirin (GU Kirin variant 1, ID 0x10b): what its module files share. The arc builder asserts the
 * file ID, the row, the HDS order and the effect ids against tools/build_em011_01_arc.py (CODE_FX) and
 * tools/shells_em011_01.py (SHELL_HDS, SHELL_FX). C = read in code / data, S = strong, G = guess. */
#pragma once
#include <stdint.h>
#include "game.h"
#include "shell.h"

/* PEL u list-2 records of its own PEL em011_01u (keep in step with the tools) */
#define OK_EFX_START   3500u   /* em035_003, joint 255 (the monster), plays once: 1/6 step 0 */
#define OK_EFX_BODY    3501u   /* em035_004, joint 0, once: 1/6 frame 60, aura timer A (enraged) */
#define OK_EFX_CALM    3502u   /* em035_000, joint 0, once: aura timer B (calm) */
#define OK_EFX_LIVE    3503u   /* em035_005, joint 2, once (finished at frame 150 as 4U) */
#define OK_EFX_ICE     3504u   /* em035_006, world point (the ice attack) */
#define OK_EFX_STRIKE  3505u   /* em035_001, world: uShell039 at its first-hit time */
#define OK_EFX_MARK0   3506u   /* em035_002 mask 1, world: uShell039 init, subtype 0 */
#define OK_EFX_MARK2   3507u   /* em035_002 mask 2, world: uShell039 init, subtype 2 */
#define OK_EFX_SHATTER 3508u   /* em035_011, world: uShell039 kill */
#define OK_EFX_PATCH0  3509u   /* em035_202, world: uShell054 init */
#define OK_EFX_PATCH   3510u   /* em035_200, world: uShell054 at 70 frames */
#define OK_EFX_PATCH_END 3511u /* em035_201, world: uShell054 kill */

/* its shells' family shell\em\em011_01_shell01\em011_01_01 (the arc's extra 'shell01'); row 126 = GU em011_00_shell01,
 * param class EmBase01 (DTI 0x188cb88, the core request's) */
#define OK_SHELL_FILE PORT_FID(0x1108au)
#define OK_SHELL_ROW  126u
extern const struct shell_family ok_shells;     /* em011_01_shell.c, log prefix "okport" */

/* HDS entries (shells_em011_01.py SHELL_HDS, same order) */
enum {
    OK_HDS_BURST = 0,          /* uShell003 108: window 0 + 50, power 80, ice, capsule r280 from z 210 to 1000 ahead */
    OK_HDS_STRIKE = 1,         /* uShell039 record 0: window 20 + 8, power 50, ice, sphere r160 */
    OK_HDS_STRIKE2 = 2,        /* record 1: window 28 + 99, power 30, ice, sphere r200 (quest rank below 4) */
    OK_HDS_STRIKE2_G = 3,      /* record 2: as 1 with byte 0x0b 20 (rank 4 and up) */
};

int ok_is_oroshi(const void *self);
/* 4U 0x663c58(mgr, this, 108, &point, angles, area, 0xffff): the ice burst's hit, turned by the monster's angles */
void *ok_burst_post(void *owner, const float *pos, const uint32_t *angles, uint32_t area);
/* 4U 0x662728(mgr, this, subtype, 0xffff, area, &pos, byte, &angles): one ice strike (uShell039) */
void *ok_strike_post(void *owner, uint32_t subtype, const float *pos, const uint32_t *angles, uint32_t area);
/* 4U 0x662c20(mgr, this, 0, 0xffff, &pos, &angles): the ice patch at the target (uShell054) */
void *ok_patch_post(void *owner, const float *pos, const uint32_t *angles);
/* every frame from slot 130: the local hunter in a patch for 60 frames becomes a snowman (4U 0xb30530) */
void ok_patch_hunter_tick(void *self);
