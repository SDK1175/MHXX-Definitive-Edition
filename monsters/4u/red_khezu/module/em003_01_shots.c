/* em003_01_shots.c: Red Khezu's own 4U shots, which GU dropped. C = read in code, S = strong, G = guess.
 * 4U = MH4U v1.1, GU = MHGU 1.4.
 *
 * 4U (C): the handlers 0x7f6f1c (7/47 mode 0, 7/54 mode 1, 7/75 mode 2) and 0x7f8a20 (7/83 / 7/84 / 7/85, modes 0 / 1 /
 * 2) aim at frame 86 / 92 of step 1 for modes 0 and 2 (0x925fac: origin = joint 3 + 30 along its y axis, target =
 * target slot 0 with y - 350 / - 150, turn clamps, then (-1.2, 15, 0.01, 300, 2000 / 1000, 0)) and post uShell012
 * 0x661f6c(mgr, this, 22 (mode 0) / 23 (mode 2), &origin, &velocity, &(0, -1.2, 0), 0xffff); mode 1 posts nothing.
 * No rank switch there: 22 / 23 at every rank. 7/47, 7/84 and 7/85 are started by no AI script (findings), so in play
 * 7/75 fires 23 and 7/83 fires 22. GU's twins d1d200 and d1ef4c keep the same aim (0xc1190 at d1d5a8 / d1f38c with
 * 4U's arguments: origin sp+112, target sp+96, velocity out sp+16) but post nothing (C). GU's Khezu has none of the
 * three shells below (no HDS entry of em003_00's families converts their records, no em003_00_011 / _018 EFL: C,
 * tools/shots_em003_01.py), so they come as our own classes on the core shell framework (module/shell.c; G-rank
 * Crimson Fatalis' pattern), with GU's shell request left alone:
 *  - the ball, uShell012 22 / 23 (688 B, init 0xc61058 case 0xc61a84, frame 0xc61b80; C): ctor 0xc63a8c: position =
 *    the post's origin, velocity / acceleration as posted (not turned), angles 0, area = the owner's. Init: flight
 *    effect (47, 9) = em036_009 element mask 2 (GU's record 32, its conversion: shots_em003_01.py), life 180, hit
 *    record 22 (a 31, b 2), sound 209 at its position (0xc61b44 {2, joint 255}); the frame runs in the same tick.
 *    Frame: owner gone -> 3; life out -> 2 (no impact for 22 / 23); else previous = position, the window length = 100,
 *    position += v dt + a dt^2 / 2, v += a dt (0x9ab0a0), the map test from the new to the previous position (0x2b96e4,
 *    mask 48, flags 0x9aad8c | 128). A hit: state 2, position = the hit point, sound 210 there (0xc62588: table
 *    0x10278d8 + 1104), no impact effect or follow-up (0x10278d8 / 0xc62918 tables: none); then (0xc62204) every hit
 *    posts the field 0x662160(mgr, owner, 0 (22) / 1 (23), &position, &angles, its hit group +0x19c, flag 1): a
 *    ground hit (bits 0x22 clear, 0xc62230) with the angles of the ground's normal (x = atan2(-ny, horizontal) +
 *    0x4000, y = atan2(nx, nz), z = 0), a wall hit (bits 0x22, 0xc622d0) with the owner's angles W+424 (GU rec+0x50,
 *    REC_ANGLES). Angles from the velocity every frame (0xc62514). No flight sound (0x10283a0[22 / 23] = -1).
 *  - the field, uShell018 0 / 1 (632 B, init 0xc72504, frame 0xc7277c; C): effect (47, 11) = em036_011 (all elements)
 *    at its position with its x / y angles (every frame in 4U; it never moves, so posted once: RK_EFX_FIELD, a world
 *    record), hit record 0 (a 31, b 2) in the ball's hit group, life 180 (0) / 78 (1). Frame: owner gone -> 3; life
 *    out -> 2: 0x2fff74(mgr, 230, owner, -2) (= GU 0x4eff88: 230 on the owner's sound component, C) and the blast 33
 *    (0) / 79 (1) at its position with its angles (0x663c58(.., &pos, &angles +0x110, area, 0xffff) at 0xc72940 /
 *    0xc72984); else previous = position, window 100, and sound 230 at its position each time its timer runs out (60
 *    frames first, then 75: table 0xc72da4). Kill: the effect is released.
 *  - the blast, uShell003 33 / 79 (default init / frame paths, Dalamadur's dala_shell003.c reading; C): ctor 0xc55b10
 *    copies the request's three angles to +0x110; effect (47, 18) = em036_018 at its position, turned by those angles
 *    (0xc557c4: x, y, z), scale 1.0 / 1.2 (RK_EFX_BLAST / _BIG), hit record 33 / 79 (window 0 + 25, a 31, b 2), no
 *    sound; ends when its attack window is over or at age 200; the kill releases the effect.
 * Hooks: right after GU's aim in each twin (d1d5ac / d1f390, `mov r0, r4; bl 0xb0a84`, replayed). Both sites are
 * reached every frame of step 1 (GU's not-yet / no-aim paths branch there too), so the post repeats GU's own gate: the
 * step byte 1, GU's frame test 0xb0a30 (86 / 92) and the mode by action number; the aim's origin and velocity are read
 * from GU's stack (the trampoline's saved registers sit right below it: regs + 8 words = GU's sp). The angle clamps
 * and the target live in GU's identical code (C: same constants as 4U at d1d2cc..d1d5a8 / d1f04c..d1f38c).
 * His uShell001 shots (phase 3, C):
 *  - 7/76 (4U 0x7eff6c(1, 3, 1), GU d17010): at frame 85 of step 1 (0x7f00d4: r2 1 / 3 = 7/60 / 7/76, 0x941dbc(85))
 *    4U posts uShell001 kind 79 / 80 = 0x661bec(mgr, this, &{joint 3, offset (0, 30, 0), angles 0}, kind, 0xffff);
 *    GU dropped that block (its d17124 frame-96 post follows where it stood). 79 / 80 are the ball of 7/75 again:
 *    em036_009 mask 2, life 180, start sound 209, impact sound 210 (static tables, asserted by shots_em003_01.py),
 *    and at any map hit its frame (0xc4e91c) posts the field uShell018 0 (79) / 1 (80) like the ball's 0xc62204. So
 *    they are the class uShellRk001 below on the ball's code, with uShell001's init (0xc4c54c: the joint's matrix,
 *    case 0xc4ca74 + 0xc4d720) and life-out (0xc4da10) and hit record 73 (HDS entry 4). Hook em003_01_k76 at d17128.
 *  - 7/65 (4U 0x7f457c(1), GU d199b4(1)): 4U posts uShell001 kind 18 at its three points where mode 0 (7/1) posts 17
 *    (0x7f4748 0x7f47b0 0x7f485c); GU posts family 101 kind 0 (= 4U 17) there, each skipped when the mode is not 0
 *    (`cmp r5, #0` at d19afc d19bcc d19cb8). Hooks em003_01_k65a / b / c on the pair before each test set r5 = 0 for
 *    his 7/65 and mark the request (module/shellswap.c): it takes his copy of family 101 (RK_SHELL00_FILE), whose kind
 *    0 is his 18 on GU's own class uShellEm003_sp_00 (GU's twin of 4U uShell001 for 17 / 43), so GU's frames, motion
 *    and muzzle stay. 4U's 0x7fdacc(this, mode) after each post tints its muzzle effect (47, 3) by the mode; GU posts
 *    that effect from a PSL (PEL u list-1 record 290, colour switch off: see shots_em003_01.py).
 *  - 7/86 (4U 0x7f8f04, GU d1f3ec): at the end of step 1 4U posts 0x7f3850 (uShell005 kind 1 = GU's family 102 kind 4,
 *    which d1f3ec keeps) and uShell001 kind 106 (0x7f9158) = Khezu's 43 but its gravity; GU dropped the second post.
 *    Hook em003_01_k86 at d1f5e8 (after GU's step change, motion 0x255 and its record writes, before its own post's
 *    ground test) posts his copy's kind 1 (his 106) through GU's request, as GU's 7/51 posts kind 1 (d1e194..d1e234).
 *    4U posts the uShell005 first; here his 106 comes first in the same frame (S: two independent shells).
 * Multiplayer: GU runs these handlers on every machine; each posts its own shells, as 4U (no net test in 4U's posts or
 * classes, C) and the other ports. All addresses through MAIN / FN. Logs: prefix "rkport:". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "shell.h"
#include "shellswap.h"
#include "efx.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

/* the shell family shell\em\em003_01_shell01\em003_01_01 (tools/shots_em003_01.py shell_family; the arc builder asserts
 * its file ID: the extra 'shell01'); row 102 = GU's em003_00_shell01, param class EmBase01 (DTI 0x188cb88) */
#define RK_SHELL_FILE PORT_FID(0x10d4cu)
#define RK_SHELL_ROW  102u
static const struct shell_family rk_shells = {RK_SHELL_FILE, RK_SHELL_ROW, "rkport"};
/* his copy of GU family 101 shell\em\em003_01_shell00\em003_01_00 (shots_em003_01.py fam00; the builder asserts the
 * file ID: the extra 'shell00', the row and his kinds: RK_K<4U kind> = the copy's kind) */
#define RK_SHELL00_FILE PORT_FID(0x10d4du)
#define RK_FAM00_ID     101u       /* GU shell id (row 101, cSetupParamEmBase00): uEm003_00 this+0xcac4 */
#define RK_K18          0u         /* 7/65's shot (GU's kind 0 = 4U 17) */
#define RK_K106         1u         /* 7/86's shot (GU's kind 1 = 4U 43; kind 1 posts 43's ground child, d247d8) */

/* HDS entries (shots_em003_01.py SHELL_HDS, same order; the builder asserts them) */
enum {
    RK_HDS_BALL = 0,           /* uShell012 record 22 */
    RK_HDS_FIELD = 1,          /* uShell018 record 0 */
    RK_HDS_BLAST = 2,          /* uShell003 record 33 */
    RK_HDS_BLAST_BIG = 3,      /* uShell003 record 79 */
    RK_HDS_BALL001 = 4,        /* uShell001 record 73 (kinds 79 / 80) */
};
/* PEL u list-2 records (shots_em003_01.py CODE_FX and BALL_FX; the builder asserts them) */
enum {
    RK_EFX_BALL = 32,          /* GU em003_00u's: em003_00_009 element mask 2, follows its unit */
    RK_EFX_FIELD = 4300,       /* em036_011, world point */
    RK_EFX_BLAST = 4301,       /* em036_018, world point */
    RK_EFX_BLAST_BIG = 4302,   /* em036_018 at scale 1.2, world point */
};
#define SND_SHOT   209u        /* 0xc61b44[22 / 23], uShell001 0x1018520[79 / 80] {2, joint 255}: at the position */
#define SND_HIT    210u        /* 0x10278d8 + 1104 [22 / 23], uShell001 0x1018900 + 24 k [79 / 80]: every hit kind */
#define SND_FIELD  230u        /* 0xc72da4[0 / 1] and the field's end (0x2fff74) */
#define BALL_LIFE  180.0f      /* 0x10291c8[22 / 23] */
#define FIELD_SND_FIRST 60.0f  /* uShell018 init 0xc72630: +624 = 60 for subtypes 0 / 1 */
#define FIELD_SND_EVERY 75.0f  /* 0xc72da4[0 / 1] +4 */
#define BLAST_AGE  200.0f      /* uShell003 default frame 0xc54b88 */
#define EFX_DIE_MAX 300.0f

/* ---- GU calls */
typedef uint32_t (*map_segment_t)(void *mgr, const float *from, const float *to, uint32_t area, float *out,
                                  void *info, uint32_t mask, uint32_t flags);
#define mapSegment     FN(map_segment_t, 0x1838fc)    /* = 4U 0x2b96e4 */
typedef uint32_t (*shell_flags_t)(void *self);
#define colFlags       FN(shell_flags_t, 0x4a2a8c)    /* = 4U 0x9aad8c */
typedef void (*shell_fn_t)(void *self);
#define shellMove      FN(shell_fn_t, 0x4a2304)       /* base slot 9: owner gone -> kill [4U state 3] */
#define shellKill      FN(shell_fn_t, 0x4a247c)       /* base slot 16 */
typedef int (*shell_setup_t)(void *self, void *param);
#define shellSetup     FN(shell_setup_t, 0x43b4bc)    /* uShellEnemy slot 79 */
typedef int (*at_frame_t)(void *self, float f);
#define atFrame        FN(at_frame_t, 0xb0a30)        /* [4U 0x941dbc]; GU's own frame test of d1d2d4 / d1f054 */
#define COL_MGR        (*(void **)MAIN(0x21270e0))
/* 4U 0x2fff74(mgr, id, owner, -2) = GU 0x4eff88 (C, same body): the owner's sound component (4U 0x39d330(owner + 0xd90,
 * 0) / GU 0x4d5e14(owner + 0x111c, 0), the getter GU's 0x4eff24 = 4U 0x301074 uses) plays the owner's request id
 * (4U 0xbd81ec / GU 0xbf0e58: the same request block {3, 1, zeros}); both ignore r0 (own manager literal). GU hands
 * its 4th argument on where 4U passes the owner; 4U's callers pass -2 as GU's own callers do (S: the same parameter) */
typedef void (*owner_snd_t)(void *unused, uint32_t id, void *owner, int32_t m2);
#define ownerSnd       FN(owner_snd_t, 0x4eff88)
#define SLOT_KILL      16
#define EN_AREA        0x1054   /* u8 unit area [4U W+0x14c] */
#define HIT_INFO_N     0x20     /* float[3] the hit's normal in the map test's info: GU 0x1838fc hands the info to
                                 * 0x1815a4, which stores a direction vector (0x183240, w 0) at +0x20 (C); that it is
                                 * the normal 4U's frame reads at its info +0x18 (sp+56 of 0xc61b80) is S, so it is
                                 * checked for unit length below */

#define VEC(p, off) (&FIELD(float, p, off))

static int ours(const void *self)
{
    return self && FIELD(uint16_t, self, EN_ID) == RED_KHEZU_EM_ID;
}

static uint32_t rad_ang(float r) { return (uint32_t)(int32_t)(r * (65536.0f / 6.28318531f)) & 0xffff; }
static float ang_rad(uint32_t a) { return (float)a * (6.28318531f / 65536.0f); }   /* the full u32, as 4U converts it */
static float fsqrt(float x)
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(x));
    return r;
}

static void *rk_field_post(void *owner, uint32_t sub, const float *pos, const uint32_t *ang, uint32_t group);
static void *rk_blast_post(void *owner, uint32_t sub, const float *pos, const uint32_t *ang, uint32_t area);

/* ================================================================== the ball, uShell012 22 / 23 ============ */
#define B_SUB     (SHELL_FIELDS + 0x00)   /* u8 subtype [+0xfd] */
#define B_STATE   (SHELL_FIELDS + 0x01)   /* u8 0 new, 1 flying, 2 done [+0xf1] */
#define B_ARMED   (SHELL_FIELDS + 0x02)
#define B_DYING   (SHELL_FIELDS + 0x03)   /* u8 1 = killed, waiting for the effect */
#define B_LIFE    (SHELL_FIELDS + 0x04)   /* float [+0x26c] */
#define B_EFX     (SHELL_FIELDS + 0x08)   /* void * [+0x274] */
#define B_SERIAL  (SHELL_FIELDS + 0x0c)
#define B_DIE_T   (SHELL_FIELDS + 0x10)   /* float frames waited for the effect */
#define B_START   (SHELL_FIELDS + 0x14)   /* float[3] the post's origin [+0x278] */
#define B_VEL     (SHELL_FIELDS + 0x20)   /* float[3] [+0x140] */
#define B_ACC     (SHELL_FIELDS + 0x2c)   /* float[3] [+0x150] */
#define B_PREV    (SHELL_FIELDS + 0x38)   /* float[3] [+0x120] */
#define B_U001    (SHELL_FIELDS + 0x44)   /* u8 1 = 4U uShell001 79 / 80 (uShellRk001), 0 = uShell012 22 / 23 */
#define B_SIZE    (SHELL_FIELDS + 0x48)

static shcls_t s_ball, s_ball001;
static uint32_t s_ball_n;

/* the field's subtype: uShell012 0xc62204 (22 -> 0, 23 -> 1), uShell001 0xc4e978 / 0xc4e9c4 (79 -> 0, 80 -> 1) */
static uint32_t field_sub(const void *self)
{
    uint32_t s = FIELD(uint8_t, self, B_SUB);
    return s == 22 || s == 79 ? 0 : 1;
}

static void ball_angles(void *self)               /* 0xc62514 */
{
    const float *v = VEC(self, B_VEL);
    FIELD(uint32_t, self, SH_ANGLES) = rad_ang(atan2f_gu(-v[1], fsqrt(v[0] * v[0] + v[2] * v[2])));
    FIELD(uint32_t, self, SH_ANGLES + 4) = rad_ang(atan2f_gu(v[0], v[2]));
    FIELD(uint32_t, self, SH_ANGLES + 8) = rad_ang(atan2f_gu(-v[0], v[1]));
}

/* 0xc62204 with a ground hit: the field on the ground's normal */
static void ball_field(void *self, void *owner, const float *pos, const float *n_in)
{
    float n[3] = {n_in[0], n_in[1], n_in[2]};
    float l2 = n[0] * n[0] + n[1] * n[1] + n[2] * n[2];
    if (!(l2 > 0.9f && l2 < 1.1f)) {               /* not a unit normal: GU's info differs from 4U's here (G) */
        static uint32_t s_n;
        if (++s_n <= 10) logf("rkport: ball %u: hit normal length^2 %d/1000, the field lies flat",
                              FIELD(uint32_t, self, B_SERIAL), (int32_t)(l2 * 1000.0f));
        n[0] = 0.0f; n[1] = 1.0f; n[2] = 0.0f;
    }
    uint32_t ang[3];
    ang[1] = rad_ang(atan2f_gu(n[0], n[2]));
    ang[0] = rad_ang(atan2f_gu(-n[1], fsqrt(n[0] * n[0] + n[2] * n[2]))) + 0x4000;
    ang[2] = 0;
    rk_field_post(owner, field_sub(self), pos, ang, shell_group(self));
}

/* 4U frame 0xc61b80 (uShell012) / 0xc4d940 (uShell001 79 / 80) after the owner test; 1 = done. The two take the same
 * steps (C): window 100, 0x9ab0a0, the map test with mask 48 and 0x9aad8c | 128 (uShell001: 0xc4e088 -> 0xc4e39c),
 * at a hit sound 210 there, no impact effect, shake or follow-up (uShell001 0xc4eb80 / 0xc4f13c: none for 79 / 80)
 * and the field (0xc62204 / 0xc4e91c: ground by the normal, wall by the owner's angles), the angles from the velocity
 * (0xc62514 / 0xc4eb1c); only the life-out differs */
static int ball_step(void *self, void *owner)
{
    float *life = &FIELD(float, self, B_LIFE);
    int done = 0;
    shell_timer(self, life);                                          /* 0xc61bf0 / 0xc4d9ec */
    if (*life <= 0.0f) {
        if (!FIELD(uint8_t, self, B_U001)) return 1;                  /* 0xc61c7c: done, nothing posted */
        *life = 10.0f;                                                /* 0xc4da10: state 2, life 10, the frame goes */
        done = 1;                                                     /* on (move, map test, a field at a hit) */
    }
    float *pos = VEC(self, SH_POS), *prev = VEC(self, B_PREV), *p2 = VEC(self, SH_POS2);
    float *vel = VEC(self, B_VEL), *acc = VEC(self, B_ACC);
    for (int i = 0; i < 3; i++) prev[i] = p2[i] = pos[i];             /* 0xc61c98 */
    FIELD(float, self, SH_ATK0 + ATK_TIME) = 100.0f;
    float dt = shell_dt(self), h = dt * dt * 0.5f;                    /* 0x9ab0a0 */
    for (int i = 0; i < 3; i++) { pos[i] += vel[i] * dt + acc[i] * h; vel[i] += acc[i] * dt; }
    float out[4] = {0}, info[32] = {0};
    uint32_t hit = mapSegment(COL_MGR, pos, prev, FIELD(uint8_t, self, SH_AREA), out, info, 48, colFlags(self) | 128);
    ball_angles(self);
    if (!hit) return done;
    int ground = !(hit & 0x22);                                       /* 0xc61f88 / 0xc4e4ac */
    for (int i = 0; i < 3; i++) pos[i] = out[i];
    shell_snd_pos(owner, SND_HIT, pos, FIELD(uint8_t, self, SH_AREA));
    static uint32_t s_n;
    if (++s_n <= 40) logf("rkport: ball %u sub %u hit %s (bits %x) at %d %d %d", FIELD(uint32_t, self, B_SERIAL),
                          FIELD(uint8_t, self, B_SUB), ground ? "the ground" : "a wall", hit, (int32_t)pos[0],
                          (int32_t)pos[1], (int32_t)pos[2]);
    if (ground) ball_field(self, owner, pos, info + HIT_INFO_N / 4);
    else rk_field_post(owner, field_sub(self), pos,         /* 0xc622d0 / 0xc4e9c0: the owner's W+424 */
                       &FIELD(uint32_t, FIELD(uint8_t *, owner, EN_RECORD), REC_ANGLES), shell_group(self));
    return 1;
}

/* slot 16: deferred kill while the attached effect lives (Dalamadur's fireball, Crimson's heatwave) */
static void ball_kill(void *self)
{
    void *e = FIELD(void *, self, B_EFX);
    if (e && !efx_alive(e)) FIELD(void *, self, B_EFX) = e = 0;
    if (!e) { FIELD(uint8_t, self, B_DYING) = 0; shellKill(self); return; }
    if (FIELD(uint8_t, self, B_DYING)) return;
    FIELD(uint8_t, self, B_DYING) = 1;
    FIELD(uint8_t, self, B_STATE) = 2;
    FIELD(float, self, B_DIE_T) = 0.0f;
    shell_slots_off(self);
    efx_finish(e);
}

static void ball_dying(void *self)
{
    void *e = FIELD(void *, self, B_EFX);
    float *t = &FIELD(float, self, B_DIE_T);
    *t += shell_dt(self);
    if (efx_alive(e) && *t >= EFX_DIE_MAX && *t < EFX_DIE_MAX + 1000.0f) {
        efx_kill(e);
        *t = EFX_DIE_MAX + 1000.0f;           /* one more frame for the effect's own kill */
        return;
    }
    if (efx_alive(e) && *t < EFX_DIE_MAX + 1000.0f + 30.0f) return;
    FIELD(void *, self, B_EFX) = 0;
    FIELD(uint8_t, self, B_DYING) = 0;
    shellKill(self);
}

/* slot 79: base set-up, the ctor 0xc63a8c fields, init 0xc61058 (case 0xc61a84) and its slot-23 tail call */
static int ball_setup(void *self, void *param)
{
    if (shellSetup(self, param) != 1) return 0;
    void *owner = FIELD(void *, param, 0xc);
    FIELD(uint8_t, self, SH_AREA) = FIELD(uint8_t, owner, EN_AREA);
    float *pos = VEC(self, SH_POS), *p2 = VEC(self, SH_POS2), *prev = VEC(self, B_PREV), *st = VEC(self, B_START);
    for (int i = 0; i < 3; i++) pos[i] = p2[i] = prev[i] = st[i];
    for (int i = 0; i < 3; i++) FIELD(uint32_t, self, SH_ANGLES + 4 * i) = 0;
    FIELD(float, self, B_LIFE) = BALL_LIFE;
    FIELD(uint8_t, self, B_ARMED) = (uint8_t)shell_arm(&rk_shells, self, RK_HDS_BALL, 31, 2, 0xffff);
    shell_snd_pos(owner, SND_SHOT, pos, FIELD(uint8_t, self, SH_AREA));
    /* 4U posts the effect before its sound; GU's first effect update reads the shell: posted once it is placed */
    FIELD(void *, self, B_EFX) = efx_on(owner, RK_EFX_BALL, self);
    FIELD(uint8_t, self, B_STATE) = 1;
    static uint32_t s_n;
    if (++s_n <= 40) {
        const float *v = VEC(self, B_VEL);
        logf("rkport: ball %u sub %u at %d %d %d v %d %d %d (x100) area %u hit %u efx %x", FIELD(uint32_t, self, B_SERIAL),
             FIELD(uint8_t, self, B_SUB), (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], (int32_t)(v[0] * 100.0f),
             (int32_t)(v[1] * 100.0f), (int32_t)(v[2] * 100.0f), FIELD(uint8_t, self, SH_AREA),
             FIELD(uint8_t, self, B_ARMED), (uint32_t)FIELD(void *, self, B_EFX));
    }
    if (ball_step(self, owner)) FIELD(uint8_t, self, B_STATE) = 2;
    return 1;
}

/* slot 9 = 4U slot 23 */
static void ball_move(void *self)
{
    if (FIELD(void *, self, B_EFX) && !efx_alive(FIELD(void *, self, B_EFX))) FIELD(void *, self, B_EFX) = 0;
    shellMove(self);
    if (FIELD(uint8_t, self, B_DYING)) { ball_dying(self); return; }
    if (!shell_live(self)) return;
    if (FIELD(uint8_t, self, B_STATE) == 2) { VCALL0(self, SLOT_KILL); return; }
    if (FIELD(uint8_t, self, B_STATE) != 1) return;
    void *owner = shell_owner(self);
    if (owner && ball_step(self, owner)) FIELD(uint8_t, self, B_STATE) = 2;
}

static void *ball_new(MtDTI *dti) { (void)dti; return shell_new(&s_ball); }
static MtDTI *ball_dti(void *self) { (void)self; return &s_ball.dti; }
static void *ball001_new(MtDTI *dti) { (void)dti; return shell_new(&s_ball001); }
static MtDTI *ball001_dti(void *self) { (void)self; return &s_ball001.dti; }

static void ball_delete(void *self)
{
    efx_kill(FIELD(void *, self, B_EFX));          /* deleted without our kill (area / quest teardown) */
    FIELD(void *, self, B_EFX) = 0;
    shell_free(FIELD(uint8_t, self, B_U001) ? &s_ball001 : &s_ball, self);
}

/* 4U 0x661f6c(mgr, owner, sub, &origin, &velocity, &acceleration, 0xffff) */
static void *ball_post(void *owner, uint32_t sub, const float *origin, const float *vel, const float *acc)
{
    if (!s_ball.registered)
        shell_register(&s_ball, &rk_shells, "uShellRk012", B_SIZE, ball_new, ball_delete, ball_dti, ball_move,
                       ball_setup, ball_kill);
    void *param = shell_param(&rk_shells, owner, "ball");
    if (!param) return 0;
    void *shell = shell_new(&s_ball);
    if (!shell) { shell_param_free(param); return 0; }
    FIELD(uint8_t, shell, B_SUB) = (uint8_t)sub;
    for (int i = 0; i < 3; i++) {
        FIELD(float, shell, B_START + 4 * i) = origin[i];
        FIELD(float, shell, B_VEL + 4 * i) = vel[i];
        FIELD(float, shell, B_ACC + 4 * i) = acc[i];
    }
    FIELD(uint32_t, shell, B_SERIAL) = ++s_ball_n;
    return shell_start(&rk_shells, shell, param, "ball");
}

/* ================================================================== the ball of 7/76, uShell001 79 / 80 ===== */
typedef void (*joint_mtx_t)(void *unit, uint32_t joint, float *out);
#define jointMtx       FN(joint_mtx_t, 0xc1660)       /* = 4U 0x930894: float[16], rows x, y, z, position */
#define U001_JOINT     3u                             /* 7/76's post data +0 (0x7f0108) [+0x270: S, the joint
                                                       * 0xc4c6c4 reads; 3 = GU's sh joint of the twin kinds] */
#define U001_LIFE      180.0f                         /* 0x101b024[79 / 80] */

/* 4U data +8 (0x7f0114 / 0x7f011c: s16 0, s17 = 30.0 at 0x7f0234, 0) and the velocity / acceleration tables
 * 0x10ba5ec / 0x10babbc[79 / 80] (bss, the static init 0xd34794, emulated in phase 2) */
static const float k_u001_off[3] = {0.0f, 30.0f, 0.0f};
static const float k_u001_vel[3] = {0.0f, 3.0f, 20.0f};
static const float k_u001_acc[3] = {0.0f, -0.75f, 0.0f};

/* (a, b) turned by the u16 angle: a' = c a - s b, b' = s a + c b (0xc4d73c.. z on (x, y), 0xc4d780.. x on (y, z)) */
static void rot_ab(float *a, float *b, uint32_t ang)
{
    float r = ang_rad(ang & 0xffff), s = sinf_gu(r), c = cosf_gu(r), x = c * *a - s * *b, y = s * *a + c * *b;
    *a = x; *b = y;
}

/* 0xaad5b0(v, a): (x, z) turned by the yaw: x' = c x + s z, z' = c z - s x (Dalamadur's dala_shell001.c rot_y) */
static void rot_y(float *v, uint32_t ang)
{
    float r = ang_rad(ang & 0xffff), s = sinf_gu(r), c = cosf_gu(r), x = c * v[0] + s * v[2], z = c * v[2] - s * v[0];
    v[0] = x; v[2] = z;
}

/* slot 79: base set-up, the ctor 0xc4fd84 fields, init 0xc4c54c (case 0xc4ca74 -> 0xc4d5f4 -> 0xc4d720) and its
 * slot-23 tail call (0xc4d91c) */
static int ball001_setup(void *self, void *param)
{
    if (shellSetup(self, param) != 1) return 0;
    void *owner = FIELD(void *, param, 0xc);
    uint8_t *rec = FIELD(uint8_t *, owner, EN_RECORD);
    FIELD(uint8_t, self, SH_AREA) = FIELD(uint8_t, owner, EN_AREA);
    /* ctor (Dalamadur's reading): x = data +26 (0) + the owner's x W+0x1a8 unless W+0x1c8 == 5, y = the owner's yaw
     * W+0x1ac + data +28 (0), z = 0 */
    uint32_t xa = (rec[REC_STATE] == 5 ? 0 : FIELD(uint32_t, rec, REC_ANGLES)) & 0xffff;
    uint32_t ya = FIELD(uint32_t, rec, REC_YAW) & 0xffff, za = 0;
    FIELD(uint32_t, self, SH_ANGLES) = xa;
    FIELD(uint32_t, self, SH_ANGLES + 4) = ya;
    FIELD(uint32_t, self, SH_ANGLES + 8) = za;
    /* 0xc4c6d8: position = joint 3's matrix row 3; 0xc4ca74: + the data offset through its rows 0..2 */
    float m[16];
    jointMtx(owner, U001_JOINT, m);
    float *pos = VEC(self, SH_POS), *p2 = VEC(self, SH_POS2), *prev = VEC(self, B_PREV), *st = VEC(self, B_START);
    for (int i = 0; i < 3; i++) {
        pos[i] = m[12 + i] + k_u001_off[0] * m[i] + k_u001_off[1] * m[4 + i] + k_u001_off[2] * m[8 + i];
        p2[i] = prev[i] = st[i] = pos[i];
    }
    /* 0xc4c7ac: velocity and acceleration from the tables; 0xc4d720: the velocity turned by z, x, then y (0xc4d7c4),
     * the acceleration by y (0xc4d7d0) with its y kept (0xc4d7d4) */
    float *vel = VEC(self, B_VEL), *acc = VEC(self, B_ACC);
    for (int i = 0; i < 3; i++) { vel[i] = k_u001_vel[i]; acc[i] = k_u001_acc[i]; }
    rot_ab(&vel[0], &vel[1], za);
    rot_ab(&vel[1], &vel[2], xa);
    rot_y(vel, ya);
    rot_y(acc, ya);
    acc[1] = k_u001_acc[1];
    FIELD(float, self, B_LIFE) = U001_LIFE;                                     /* 0xc4d7ec */
    /* 0xc4d814: 0x9ab120(records, volumes, 0x101ae30[k] = 73, 31, 2); request group 0xffff (0x7f0128): none */
    FIELD(uint8_t, self, B_ARMED) = (uint8_t)shell_arm(&rk_shells, self, RK_HDS_BALL001, 31, 2, 0xffff);
    shell_snd_pos(owner, SND_SHOT, pos, FIELD(uint8_t, self, SH_AREA));     /* 0xc4d8f0: joint 255 -> 0x312484 */
    /* the flight effect 0x1017980[k] (47, 9, mask 2), no colour (0x10ba3fc[k] = -1): GU's record 32 as the ball's;
     * 4U posts it first (0xc4c664), here once the shell is placed (GU's first effect update reads it) */
    FIELD(void *, self, B_EFX) = efx_on(owner, RK_EFX_BALL, self);
    FIELD(uint8_t, self, B_STATE) = 1;
    static uint32_t s_n;
    if (++s_n <= 40)
        logf("rkport: ball %u kind %u (uShell001) at %d %d %d v %d %d %d (x100) angles %x %x area %u hit %u efx %x",
             FIELD(uint32_t, self, B_SERIAL), FIELD(uint8_t, self, B_SUB), (int32_t)pos[0], (int32_t)pos[1],
             (int32_t)pos[2], (int32_t)(vel[0] * 100.0f), (int32_t)(vel[1] * 100.0f), (int32_t)(vel[2] * 100.0f), xa,
             ya, FIELD(uint8_t, self, SH_AREA), FIELD(uint8_t, self, B_ARMED), (uint32_t)FIELD(void *, self, B_EFX));
    if (ball_step(self, owner)) FIELD(uint8_t, self, B_STATE) = 2;
    return 1;
}

/* 4U 0x661bec(mgr, owner, &{3, (0, 30, 0), angles 0}, 79 / 80, 0xffff) -> 0x660e88 type 1 -> ctor 0xc4fd84 */
static void *ball001_post(void *owner, uint32_t kind)
{
    if (!s_ball001.registered)
        shell_register(&s_ball001, &rk_shells, "uShellRk001", B_SIZE, ball001_new, ball_delete, ball001_dti,
                       ball_move, ball001_setup, ball_kill);
    void *param = shell_param(&rk_shells, owner, "ball001");
    if (!param) return 0;
    void *shell = shell_new(&s_ball001);
    if (!shell) { shell_param_free(param); return 0; }
    FIELD(uint8_t, shell, B_SUB) = (uint8_t)kind;
    FIELD(uint8_t, shell, B_U001) = 1;
    FIELD(uint32_t, shell, B_SERIAL) = ++s_ball_n;
    return shell_start(&rk_shells, shell, param, "ball001");
}

/* ================================================================== the field, uShell018 0 / 1 ============== */
#define F_SUB     (SHELL_FIELDS + 0x00)   /* u8 subtype [+0xfd] */
#define F_STATE   (SHELL_FIELDS + 0x01)   /* u8 0 new, 1 alive, 2 done [+0xf1] */
#define F_ARMED   (SHELL_FIELDS + 0x02)
#define F_LIFE    (SHELL_FIELDS + 0x04)   /* float [+0x13c] */
#define F_SND_T   (SHELL_FIELDS + 0x08)   /* float [+0x270] */
#define F_EFX     (SHELL_FIELDS + 0x0c)   /* void * [+0x26c] */
#define F_SERIAL  (SHELL_FIELDS + 0x10)
#define F_GROUP   (SHELL_FIELDS + 0x14)   /* u32 the request's hit group [+0x274] */
#define F_START   (SHELL_FIELDS + 0x18)   /* float[3] request position */
#define F_ANG     (SHELL_FIELDS + 0x24)   /* u32[3] request angles [+0x110..] */
#define F_SIZE    (SHELL_FIELDS + 0x30)

static shcls_t s_field;
static uint32_t s_field_n;

/* 4U frame 0xc7277c after the owner test; 1 = done */
static int field_step(void *self, void *owner)
{
    uint32_t area = FIELD(uint8_t, self, SH_AREA);
    float *pos = VEC(self, SH_POS);
    if (shell_timer(self, &FIELD(float, self, F_LIFE))) {            /* 0xc727cc */
        ownerSnd(0, SND_FIELD, owner, -2);              /* 0xc7293c / 0xc72980: 0x2fff74(mgr, 230, owner +0x134, -2) */
        uint32_t sub = FIELD(uint8_t, self, F_SUB);
        /* 0xc72960 / 0xc729a4: with its angles +0x110 (= the request's, never changed) */
        void *b = rk_blast_post(owner, sub == 0 ? 33 : 79, pos, &FIELD(uint32_t, self, F_ANG), area);
        static uint32_t s_n;
        if (++s_n <= 30) logf("rkport: field %u end: blast %u -> %x", FIELD(uint32_t, self, F_SERIAL), sub == 0 ? 33 : 79,
                              (uint32_t)b);
        return 1;
    }
    float *p2 = VEC(self, SH_POS2);                                    /* 0xc72c04 */
    for (int i = 0; i < 3; i++) p2[i] = pos[i];
    FIELD(float, self, SH_ATK0 + ATK_TIME) = 100.0f;
    if (shell_timer(self, &FIELD(float, self, F_SND_T))) {            /* 0xc72d18 */
        FIELD(float, self, F_SND_T) = FIELD_SND_EVERY;
        shell_snd_pos(owner, SND_FIELD, pos, area);
    }
    return 0;
}

/* slot 16 = 4U slot 24 0xc72dac: the effect released, then the base kill */
static void field_kill(void *self)
{
    efx_finish(FIELD(void *, self, F_EFX));
    FIELD(void *, self, F_EFX) = 0;
    shellKill(self);
}

/* slot 79: base set-up, the ctor 0xc72dd8 fields, init 0xc72504 and its slot-23 tail call */
static int field_setup(void *self, void *param)
{
    if (shellSetup(self, param) != 1) return 0;
    void *owner = FIELD(void *, param, 0xc);
    FIELD(uint8_t, self, SH_AREA) = FIELD(uint8_t, owner, EN_AREA);
    float *pos = VEC(self, SH_POS), *st = VEC(self, F_START), *p2 = VEC(self, SH_POS2);
    for (int i = 0; i < 3; i++) pos[i] = p2[i] = st[i];
    for (int i = 0; i < 3; i++) FIELD(uint32_t, self, SH_ANGLES + 4 * i) = FIELD(uint32_t, self, F_ANG + 4 * i);
    float rot[3] = {ang_rad(FIELD(uint32_t, self, F_ANG)), ang_rad(FIELD(uint32_t, self, F_ANG + 4)), 0.0f};
    FIELD(void *, self, F_EFX) = efx_world(owner, RK_EFX_FIELD, pos, rot);
    FIELD(uint8_t, self, F_ARMED) = (uint8_t)shell_arm(&rk_shells, self, RK_HDS_FIELD, 31, 2,
                                                       FIELD(uint32_t, self, F_GROUP));
    FIELD(float, self, F_LIFE) = FIELD(uint8_t, self, F_SUB) == 0 ? 180.0f : 78.0f;   /* 0x102c344[0 / 1] */
    FIELD(float, self, F_SND_T) = FIELD_SND_FIRST;
    FIELD(uint8_t, self, F_STATE) = 1;
    static uint32_t s_n;
    if (++s_n <= 30)
        logf("rkport: field %u sub %u at %d %d %d angles %x %x area %u hit %u group %x efx %x",
             FIELD(uint32_t, self, F_SERIAL), FIELD(uint8_t, self, F_SUB), (int32_t)pos[0], (int32_t)pos[1],
             (int32_t)pos[2], FIELD(uint32_t, self, F_ANG), FIELD(uint32_t, self, F_ANG + 4), FIELD(uint8_t, self, SH_AREA),
             FIELD(uint8_t, self, F_ARMED), FIELD(uint32_t, self, F_GROUP), (uint32_t)FIELD(void *, self, F_EFX));
    if (field_step(self, owner)) FIELD(uint8_t, self, F_STATE) = 2;
    return 1;
}

/* slot 9 = 4U slot 23 */
static void field_move(void *self)
{
    if (FIELD(void *, self, F_EFX) && !efx_alive(FIELD(void *, self, F_EFX))) FIELD(void *, self, F_EFX) = 0;
    shellMove(self);
    if (!shell_live(self)) return;
    if (FIELD(uint8_t, self, F_STATE) == 2) { VCALL0(self, SLOT_KILL); return; }
    if (FIELD(uint8_t, self, F_STATE) != 1) return;
    void *owner = shell_owner(self);
    if (owner && field_step(self, owner)) FIELD(uint8_t, self, F_STATE) = 2;
}

static void *field_new(MtDTI *dti) { (void)dti; return shell_new(&s_field); }
static MtDTI *field_dti(void *self) { (void)self; return &s_field.dti; }

static void field_delete(void *self)
{
    efx_kill(FIELD(void *, self, F_EFX));
    FIELD(void *, self, F_EFX) = 0;
    shell_free(&s_field, self);
}

/* 4U 0x662160(mgr, owner, sub, &pos, &angles, group, flag 1) */
static void *rk_field_post(void *owner, uint32_t sub, const float *pos, const uint32_t *ang, uint32_t group)
{
    if (!pos || !ang || sub > 1) return 0;
    if (!s_field.registered)
        shell_register(&s_field, &rk_shells, "uShellRk018", F_SIZE, field_new, field_delete, field_dti, field_move,
                       field_setup, field_kill);
    void *param = shell_param(&rk_shells, owner, "field");
    if (!param) return 0;
    void *shell = shell_new(&s_field);
    if (!shell) { shell_param_free(param); return 0; }
    FIELD(uint8_t, shell, F_SUB) = (uint8_t)sub;
    FIELD(uint32_t, shell, F_GROUP) = group & 0xffff;
    for (int i = 0; i < 3; i++) {
        FIELD(float, shell, F_START + 4 * i) = pos[i];
        FIELD(uint32_t, shell, F_ANG + 4 * i) = ang[i];
    }
    FIELD(uint32_t, shell, F_SERIAL) = ++s_field_n;
    return shell_start(&rk_shells, shell, param, "field");
}

/* ================================================================== the blast, uShell003 33 / 79 ============ */
#define X_SUB     (SHELL_FIELDS + 0x00)   /* u8 subtype [+0xfd] */
#define X_STATE   (SHELL_FIELDS + 0x01)   /* u8 0 new, 1 active, 2 done [+0xf1] */
#define X_ARMED   (SHELL_FIELDS + 0x02)
#define X_AREA    (SHELL_FIELDS + 0x03)   /* u8 request area [+0x130] */
#define X_AGE     (SHELL_FIELDS + 0x04)   /* float [+316] */
#define X_EFX     (SHELL_FIELDS + 0x08)   /* void * [+0x29c] */
#define X_SERIAL  (SHELL_FIELDS + 0x0c)
#define X_START   (SHELL_FIELDS + 0x10)   /* float[3] request position */
#define X_ANG     (SHELL_FIELDS + 0x1c)   /* u32[3] request angles (the field's) [+0x110..] */
#define X_SIZE    (SHELL_FIELDS + 0x28)

static shcls_t s_blast;
static uint32_t s_blast_n;

static void blast_end(void *self, const char *why)
{
    static uint32_t s_n;
    if (++s_n <= 20) logf("rkport: blast %u end at age %d: %s", FIELD(uint32_t, self, X_SERIAL),
                          (int32_t)FIELD(float, self, X_AGE), why);
    FIELD(uint8_t, self, X_STATE) = 2;
    VCALL0(self, SLOT_KILL);
}

/* slot 16 = 4U slot 24 0xc5598c: the effect released, then the base kill */
static void blast_kill(void *self)
{
    efx_finish(FIELD(void *, self, X_EFX));
    FIELD(void *, self, X_EFX) = 0;
    shellKill(self);
}

/* slot 79: base set-up + init 0xc544d0 (default case 0xc54ad4) */
static int blast_setup(void *self, void *param)
{
    if (shellSetup(self, param) != 1) return 0;
    void *owner = FIELD(void *, param, 0xc);
    uint32_t big = FIELD(uint8_t, self, X_SUB) == 79;
    FIELD(uint8_t, self, SH_AREA) = FIELD(uint8_t, self, X_AREA);
    float *pos = VEC(self, SH_POS), *st = VEC(self, X_START), *p2 = VEC(self, SH_POS2);
    for (int i = 0; i < 3; i++) pos[i] = p2[i] = st[i];
    for (int i = 0; i < 3; i++) FIELD(uint32_t, self, SH_ANGLES + 4 * i) = FIELD(uint32_t, self, X_ANG + 4 * i);
    FIELD(uint8_t, self, X_STATE) = 1;
    FIELD(float, self, X_AGE) = 0.0f;
    FIELD(uint8_t, self, X_ARMED) = (uint8_t)shell_arm(&rk_shells, self, big ? RK_HDS_BLAST_BIG : RK_HDS_BLAST, 31, 2,
                                                       0xffff);
    float rot[3];                                   /* 0xc557c4: the shell's x, y, z angles, u32 * 2 pi / 65536 */
    for (int i = 0; i < 3; i++) rot[i] = ang_rad(FIELD(uint32_t, self, X_ANG + 4 * i));
    FIELD(void *, self, X_EFX) = efx_world(owner, big ? RK_EFX_BLAST_BIG : RK_EFX_BLAST, pos, rot);
    static uint32_t s_n;
    if (++s_n <= 20)
        logf("rkport: blast %u sub %u at %d %d %d area %u hit %u efx %x", FIELD(uint32_t, self, X_SERIAL),
             FIELD(uint8_t, self, X_SUB), (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], FIELD(uint8_t, self, SH_AREA),
             FIELD(uint8_t, self, X_ARMED), (uint32_t)FIELD(void *, self, X_EFX));
    return 1;
}

/* slot 9 = 4U slot 23 0xc54b04 (default path 0xc54b88) */
static void blast_move(void *self)
{
    if (FIELD(void *, self, X_EFX) && !efx_alive(FIELD(void *, self, X_EFX))) FIELD(void *, self, X_EFX) = 0;
    shellMove(self);
    if (!shell_live(self) || FIELD(uint8_t, self, X_STATE) != 1) return;
    float *age = &FIELD(float, self, X_AGE);
    *age += shell_dt(self);
    if (!FIELD(uint8_t, self, SH_ATK0 + ATK_ACTIVE)) blast_end(self, "attack window over");
    else if (*age >= BLAST_AGE) blast_end(self, "age 200");
}

static void *blast_new(MtDTI *dti) { (void)dti; return shell_new(&s_blast); }
static MtDTI *blast_dti(void *self) { (void)self; return &s_blast.dti; }

static void blast_delete(void *self)
{
    efx_kill(FIELD(void *, self, X_EFX));
    FIELD(void *, self, X_EFX) = 0;
    shell_free(&s_blast, self);
}

/* 4U 0x663c58(mgr, owner, sub, &pos, &angles, area, 0xffff) -> 0x661c5c, type 3 */
static void *rk_blast_post(void *owner, uint32_t sub, const float *pos, const uint32_t *ang, uint32_t area)
{
    if (!pos || !ang || (sub != 33 && sub != 79)) return 0;
    if (!s_blast.registered)
        shell_register(&s_blast, &rk_shells, "uShellRk003", X_SIZE, blast_new, blast_delete, blast_dti, blast_move,
                       blast_setup, blast_kill);
    void *param = shell_param(&rk_shells, owner, "blast");
    if (!param) return 0;
    void *shell = shell_new(&s_blast);
    if (!shell) { shell_param_free(param); return 0; }
    FIELD(uint8_t, shell, X_SUB) = (uint8_t)sub;
    FIELD(uint8_t, shell, X_AREA) = (uint8_t)area;
    for (int i = 0; i < 3; i++) {
        FIELD(float, shell, X_START + 4 * i) = pos[i];
        FIELD(uint32_t, shell, X_ANG + 4 * i) = ang[i];
    }
    FIELD(uint32_t, shell, X_SERIAL) = ++s_blast_n;
    return shell_start(&rk_shells, shell, param, "blast");
}

/* ================================================================== the posts (hooks) ======================= */
#define GU_SP(regs)   ((uint8_t *)((regs) + 8))   /* the trampoline's push {r0-r5, r12, lr} sits right below GU's sp */
#define AIM_VEL       16                          /* GU sp+16: 0xc1190's velocity (its [sp] argument) */
#define AIM_ORIGIN    112                         /* GU sp+112: the origin it was given (r1) */

static const float k_acc[3] = {0.0f, -1.2f, 0.0f};   /* 4U 0x7f727c / 0x7f8dec: (0, -1.2, 0) */

/* GU's post-aim instruction of the twin, every frame of step 1 (r4 = this): the ball when GU's aim ran this frame */
static int ball_site(uint32_t *regs, uint32_t a0, uint32_t a2, float frame, const char *where)
{
    void *self = (void *)regs[R4];
    if (!ours(self) || FIELD(uint8_t, self, EN_ACT_CAT) != 7) return 0;
    uint32_t num = FIELD(uint8_t, self, EN_ACT_NUM);
    if (num != a0 && num != a2) return 0;                            /* mode 1 (7/54, 7/84): no aim, no shot */
    uint8_t *rec = FIELD(uint8_t *, self, EN_RECORD);
    if (!rec || rec[REC_STEP0] != 1 || !atFrame(self, frame)) return 0;
    uint8_t *sp = GU_SP(regs);
    void *b = ball_post(self, num == a0 ? 22 : 23, (const float *)(sp + AIM_ORIGIN), (const float *)(sp + AIM_VEL), k_acc);
    static uint32_t s_n;
    if (++s_n <= 30) logf("rkport: 7/%u %s: ball %u -> %x", num, where, num == a0 ? 22 : 23, (uint32_t)b);
    return 0;
}

int em003_01_ball_a_c(uint32_t *regs) { return ball_site(regs, 47, 75, 86.0f, "d1d200 frame 86"); }   /* 0xd1d5ac */
int em003_01_ball_b_c(uint32_t *regs) { return ball_site(regs, 83, 85, 92.0f, "d1ef4c frame 92"); }   /* 0xd1f390 */

/* 7/76 (and 7/60, which no AI script starts): d17010 step 1, every frame, at d17128 (`mov r0, r8; bl 0xb0a30` of the
 * frame-96 test, where 4U's frame-85 block 0x7f00d4 stood; r4 = this + 0x1428 since d17044's writeback, r5 = r2:
 * 7/60 1, 7/64 2, 7/76 3, C: phase-1 dispatch d1fa98) */
int em003_01_k76_c(uint32_t *regs)
{
    uint8_t *self = (uint8_t *)regs[R4] - EN_RECORD;
    if (!ours(self) || FIELD(uint8_t, self, EN_ACT_CAT) != 7) return 0;
    uint32_t r2 = regs[R5];
    if ((r2 != 1 && r2 != 3) || !atFrame(self, 85.0f)) return 0;      /* 0x7f00dc / 0x7f00f0 */
    void *b = ball001_post(self, r2 == 3 ? 80 : 79);                   /* 0x7f0140 / 0x7f01f4 */
    static uint32_t s_n;
    if (++s_n <= 30) logf("rkport: 7/%u d17010 frame 85: ball kind %u -> %x", FIELD(uint8_t, self, EN_ACT_NUM),
                          r2 == 3 ? 80 : 79, (uint32_t)b);
    return 0;
}

/* ---- his kinds of GU family 101 (7/65, 7/86): his copy swapped in for the requests marked here */
static uint32_t rk_fid(uint32_t id) { return id == RK_FAM00_ID ? RK_SHELL00_FILE : 0; }
const struct shellswap em003_01_shellswap = { RED_KHEZU_EM_ID, "rk", rk_fid, 0 };

/* 7/65 = d199b4(1): on the pair before each of GU's mode tests (r4 = this, r5 = the mode): mode 0 for his 7/65, so
 * GU's own post follows (nothing but its param allocation in between), and that post marked */
static int k65(uint32_t *regs, uint32_t k)
{
    void *self = (void *)regs[R4];
    if (!ours(self) || FIELD(uint8_t, self, EN_ACT_CAT) != 7 || FIELD(uint8_t, self, EN_ACT_NUM) != 65) return 0;
    regs[R5] = 0;
    shellswap_mark(self);
    static uint32_t s_n;
    if (++s_n <= 30) logf("rkport: 7/65 d199b4 post %u: family %u kind %u (4U kind 18) on his copy", k, RK_FAM00_ID,
                          RK_K18);
    return 0;
}
int em003_01_k65a_c(uint32_t *regs) { return k65(regs, 1); }   /* 0xd19af4, test d19afc (4U 0x7f4748) */
int em003_01_k65b_c(uint32_t *regs) { return k65(regs, 2); }   /* 0xd19bc8, test d19bcc (4U 0x7f47b0) */
int em003_01_k65c_c(uint32_t *regs) { return k65(regs, 3); }   /* 0xd19cb0, test d19cb8 (4U 0x7f485c) */

/* GU's family-101 request as its 7/51 builds it (d1e194..d1e234, C): cSetupParamEmBase00 (48 B, 0x3f94a8(48, 16)),
 * +4 the family id this+0xcac4, +8 the kind, +0xc the owner, +0x10 the zero vector, +0x1c 0, +0x20 the vector at
 * 0x1627640 (zero), +0x2c 0, +0x2e 0xffff; 0x48c4f0(*0x1892550, param, 0, 0). uShellEm003_sp_00 places it at its sh
 * joint with the owner's angles (setup 0x3f97ec, flags 0: the param's vectors unused) */
typedef void *(*param00_alloc_t)(uint32_t size, uint32_t align);
#define param00Alloc   FN(param00_alloc_t, 0x3f94a8)
typedef void (*shell_request_t)(void *mgr, void *param, uint32_t a, uint32_t b);
#define shellRequest   FN(shell_request_t, 0x48c4f0)
#define GU_SHELL_MGR   (*(void **)MAIN(0x1892550))
#define VT_PARAM00     MAIN(0x17554e8)       /* GOT 0x183cd28 (d1e2e0) + 8 */
#define VEC_ZERO       MAIN(0x191e850)       /* GOT 0x1838b4c (d1e2e4) */
#define VEC_PARAM20    MAIN(0x1627640)       /* GOT 0x1839284 (d1e2e8) */
#define SHELL_ID00     0xcac4                /* u32 family 101 (em003_01.c's preload) */

static void post00(void *self, uint32_t kind, const char *what)
{
    void *mgr = GU_SHELL_MGR;
    uint8_t *p = mgr ? param00Alloc(48, 16) : 0;
    if (!p) return;
    const uint32_t *zv = (const uint32_t *)VEC_ZERO, *v20 = (const uint32_t *)VEC_PARAM20;
    FIELD(uint32_t, p, 0x4) = FIELD(uint32_t, self, SHELL_ID00);
    FIELD(uint32_t, p, 0x8) = kind;
    FIELD(void *, p, 0xc) = self;
    FIELD(uint32_t, p, 0x0) = VT_PARAM00;
    FIELD(uint16_t, p, 0x2e) = 0xffff;
    for (int i = 0; i < 3; i++) FIELD(uint32_t, p, 0x10 + 4 * i) = zv[i];
    FIELD(uint32_t, p, 0x1c) = 0;
    for (int i = 0; i < 3; i++) FIELD(uint32_t, p, 0x20 + 4 * i) = v20[i];
    FIELD(uint8_t, p, 0x2c) = 0;
    shellswap_mark(self);
    shellRequest(mgr, p, 0, 0);
    static uint32_t s_n;
    if (++s_n <= 30) logf("rkport: %s: family %u kind %u on his copy", what, FIELD(uint32_t, self, SHELL_ID00), kind);
}

/* 7/86 = d1f3ec, at the end of step 1 (d1f5e8 `movw r0, #0x73e0; ldrb`, r4 = this): 4U's 0x7f9158 post of kind 106 */
int em003_01_k86_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    if (!ours(self) || FIELD(uint8_t, self, EN_ACT_CAT) != 7 || FIELD(uint8_t, self, EN_ACT_NUM) != 86) return 0;
    post00(self, RK_K106, "7/86 d1f3ec step 1 end (4U kind 106)");
    return 0;
}
