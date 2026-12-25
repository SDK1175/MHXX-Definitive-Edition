/* em032_02.h: Molten Tigrex (GU Tigrex variant 2, ID 0x220): what its module files share. The arc builder asserts the
 * file ID, the row, the HDS order and the effect id against tools/shells_em032_02.py (check_header). C = read in
 * code / data, S = strong, G = guess. Log prefix "mtig:". */
#pragma once
#include <stdint.h>
#include "game.h"
#include "shell.h"

#define MT_EM_ID 0x220u        /* full ID (Tigrex 0x20, Brute 0x120 and every other variant never pass the gates) */

/* PEL u list-2 record of his PEL em032_02u (tools/effects_em032_02.py CODE_FX_ID) */
#define MT_EFX_BLAST   6219u   /* em080_020, follows the shell: uShell041 sub 0's live effect */

/* his shell's family shell\em\em032_02_shell01\em032_02_01 (the arc's extra 'shell01'); row 190 = GU em032_00_shell01,
 * param class EmBase01 (DTI 0x188cb88, the core request's). MT_SHELL_FILE = the file ID build_em032_02_arc.py gives the
 * extra 'shell01' (its check_header call asserts it: keep in step) */
#define MT_SHELL_FILE PORT_FID(0x1110fu)
#define MT_SHELL_ROW  190u
extern const struct shell_family mt_shells;     /* em032_02_shell.c */

/* HDS entries (shells_em032_02.py SHELL_HDS, same order) */
enum {
    MT_HDS_BLAST = 0,          /* uShell041 record 0: window 0 + 99, element byte 0x01, sphere bone 1001 r180 */
    MT_HDS_BURST = 1,          /* uShell003 record 137: window 4 + 10, power 60, element byte 0x01, bone 255 r350 */
};

/* his rock family shell\em\em032_02_shell00\em032_02_00 (the arc's extra 'shell00'): GU em032_00_shell00 (row 189 =
 * [this+0xcac8] for variants != 4, param class cSetupParamEmBase00) + kind 18 = his 4U uShell001 kind 19
 * (shells_em032_02.rock_family; check_header asserts these three) */
#define MT_ROCK_FILE PORT_FID(0x11110u)
#define MT_ROCK_ROW  189u
#define MT_ROCK_KIND 18u
/* 4U 0x663c58(mgr, this, 137, &pos, &angles, area, group): his 7/58 burst (uShell003 137, em032_02_shell.c) */
void *mt_burst_post(void *owner, const float *pos, uint32_t area, uint32_t group);

int mt_is_molten(const void *self);
/* u16-angle turns about x / y (yaw) / z, the formulas of 4U 0x7163f4 and uShell041's init (C; em032_02_shell.c) */
void mt_rot_x(float *v, uint32_t a);
void mt_rot_y(float *v, uint32_t a);
void mt_rot_z(float *v, uint32_t a);
/* 4U 0x6627b8(mgr, this, sub, subb, &point, &angles, group): one blast shot (uShell041 sub 0) */
void *mt_blast_post(void *owner, uint32_t subb, const float *pos, const uint32_t *angles, uint32_t group);
