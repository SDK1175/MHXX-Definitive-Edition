/* ems049_shot.c: Delex's sand spit, 4U uShell001 KIND 84, as the class uShellDlx001 on the core shell framework
 * (module/shell.c; the pattern: Red Khezu's em003_01_shots.c uShellRk001 and Dalamadur's dala_shell001.c, the same 4U
 * class). C = read in code / data, S = strong, G = guess. 4U = MH4U v1.1, GU = MHGU 1.4. Read 2026-12-13
 * (tools/dis4u.py; the per-kind tables are asserted by tools/shots_delex.py check_4u every build).
 *
 * The post (C): action 7/2 (0x873630, ems049_move.c dlx_h_873630) at motion frame 42: 0x661bec(mgr, this, &data, 84,
 * 0xffff) -> 0x660e88 type 1 -> ctor 0xc4fd84; data = {u32 100, vec (0, -50, 120), byte +0x18 = 0, u16 +26 = the
 * pitch to target slot 0, u16 +28 = 0}.
 * Ctor 0xc4fd84 for kind 84 (C): +0x288 = 0 (0xc4fe50 -> 0xc4ff6c), +0x289 = data +0x18 = 0, x angle = the owner's
 * W+0x1a8 + data +26 (data +26 alone when W+0x1c8 == 5, 0xc4ff88), y = the owner's yaw W+0x1ac + data +28, z = 0,
 * +0x270 = data +0 = 100 (the joint), +0x100 = the offset, area = the owner's W+0x14c, hit group = the request's
 * 0xffff (none).
 * Init 0xc4c54c (C): the flight effect 0x1017980[84] = (group 1, file 151, mask -1) = qe014_005 at scale
 * 0x101b214[168] = 1.5 on the shell (0xc08698, request +0x5c = the shell), no colour (0x10ba3fc[84] = ffffffff:
 * 0xc48378 is called but sets white); position = joint 100's matrix row 3 (0x930894, +0x270 != 255); velocity
 * 0x10ba5ec[84] = (0, 0, 50), acceleration 0x10babbc[84] = (0, -1, 0) (.bss, the static init 0xd34794, emulated);
 * case 0xc4d384 (jump table 0xc4c83c[84]): position += the offset through the matrix rows 0..2, previous = position,
 * velocity x 0x101b5f4[+0x289 = 0] = 1.0 (the acceleration factor is for +0x289 == 7 only); 0xc4d720: the velocity
 * turned by z, x, then the yaw (0xaad5b0), the acceleration by the yaw with its y kept; life 0x101b024[84] = 72;
 * 0x9ab120(records 0x1019f30, volumes 0x1019e50, 0x101ae30[84] = 78, 31, 2); no start sound (0x1018520[84] id -1);
 * state 1 and the frame in the same tick (0xc4d91c).
 * Frame 0xc4d940 for kind 84 (C; it takes the general path 0xc4df64 -> 0xc4e32c, no kind case of its own):
 *   owner gone (0x917620) -> attack off, state 3. Life: 0x9aad4c; at 0 (0xc4da10) state 2, life 10, the frame goes on.
 *   previous = position, the window +448 = 100. Then
 *   - the attack connected (slot byte +0x16e != 255, 0xc4e32c -> 0xc4e2fc): no move; the impact of type 2 at its
 *     position;
 *   - else 0x9ab0a0 (position += v dt + a dt^2 / 2, v += a dt) and the map test from the new to the previous position
 *     (0xc4e450: 0x2b96e4, mask 48, flags 0x9aad8c, no | 128): a hit with bits 0x22 = type 0 (wall), else type 1
 *     (ground), the position = the hit point.
 *   Impact (0xc4e4c4): state 2; 0xc4eb80(this, point, info, type): sound 0x1018900[84] = 202 at the point for every
 *   type (0x312484), then the effect at the point (0xc08628) at scale 0x101b214[169] = 1.5: type 0 and type 2 the wall
 *   record 0x1018140[84] = (1, 153) = qe014_007; type 1 the ground record 0x1017d60[84] = (1, 152) = qe014_006 turned
 *   to the ground (0xaad40c(m, flight direction with y 0, the hit's normal) -> 0xd076b0 angles), and for kind 84 only
 *   (0xc4ef78) on ground whose attribute word (info +8) has bits 6 the file 148 = qe014_002 instead. 0xc4f13c: no
 *   follow-up shell and no camera shake (0x1019c60[84] / 0x1019a70[84] = ffffff00; type 2 posts none at all).
 *   No hit: age += dt, no flight sound (0xc4f9bc: 0x10194a0[84] id -1). Tail 0xc4eb1c: the angles from the velocity.
 *   A hit on a hunter does nothing else: the shell ends there; the damage is the record's (no status bytes).
 * Compared with kinds 79 / 80 (em003_01_shots.c): same ctor, life-out and tail; other init case (0xc4d384, not
 * 0xc4ca74: the same offset step + the speed factor), the general frame path with the attack-connected test (79 / 80
 * skip it), the map flags without | 128, impact effects (79 / 80 have none), no field shell (0xc4e91c is 79 / 80's).
 *
 * GU pairs: jointMtx 0xc1660 [0x930894] (C: em003_01_shots.c / em089_shell016.c), mapSegment 0x1838fc [0x2b96e4] and
 * colFlags 0x4a2a8c [0x9aad8c] (C: em089_shell.c), basisUp 0x2329b8 [0xaad40c] and mtxEuler 0x7c6914 [0xd076b0] (C:
 * Stygian em057_01_mv_d.c sites efdc34 / efdc40), the map info record: attribute word +8 [+8], normal +32 [+24] (C
 * there: 0x1815a4 fills it for the ray; that the segment test hands the same record on is em003_01_shots.c's reading,
 * S, so the normal is checked for unit length), attack slot byte +6 = 4U +0x16e (C: Tidal / Berserk / Dah'ren),
 * sounds through the owner's request (shell.h). Owner fields: REC_ANGLES / REC_YAW / REC_STATE (game.h, C).
 * Effects (tools/shots_delex.py; PEL list-2 records of Delex's own PEL u, converted from 4U's common files by
 * efl4u2gu with the area colour as the MEF records): DLX_EFX_*. Hit data: HDS entry 0 of the family
 * shell\em\ems49_00_shell00\ems49_00_00 (GU Kushala's family 00 renamed, row 175, with 4U record 78 / volume 47).
 * Deviations (as the other ports of this class): 4U's kill 0xc4fcf0 leaves the flight effect to itself (it releases
 * +0x290 for kinds 110..113 only); here the kill stops it and the shell waits for it (GU's effect reads its unit every
 * frame). Not ported, logged once (dlx_stub): the impact effects' ground-kind element set (0xc094e8(info +8) ->
 * request +0x18: efx_world has no such field).
 * Multiplayer: no net test in 4U's post or class (C), none here. A set-list Delex is every machine's own monster
 * (ems049_pack.c file head): each machine's Delex decides 7/2 itself and posts its own shell; nothing of the shell
 * (post, flight, impact, effect, sound) is shipped or needs to be. Were a Delex ever shipped by GU (set byte a = 0),
 * the action 7/2 would run on every machine from the controller's action and each would post one shell, as the large
 * ports' shells do. No hook: the post comes from our own handler. Logs: prefix "delex: spit". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "shell.h"
#include "efx.h"
#include "ems049.h"

/* the family's def (tools/shots_delex.py SHELL_FILE_ID; the arc builder asserts both) and GU's row of its donor */
#define DLX_SHELL_FILE PORT_FID(0x1105du)
#define DLX_SHELL_ROW  175u
static const struct shell_family dlx_shells = {DLX_SHELL_FILE, DLX_SHELL_ROW, "delex"};
enum { DLX_HDS_SPIT = 0 };     /* shots_delex.py SHELL_HDS: uShell001 record 78 */
/* PEL records (shots_delex.py CODE_FX; the builder asserts them) */
enum {
    DLX_EFX_FLIGHT = 4700,     /* qe014_005 at 1.5, follows the shell */
    DLX_EFX_WALL = 4701,       /* qe014_007 at 1.5, world point: wall and hunter impacts */
    DLX_EFX_GROUND = 4702,     /* qe014_006 at 1.5, world point */
    DLX_EFX_GROUND6 = 4703,    /* qe014_002 at 1.5, world point: ground with attribute bits 6 */
};
#define DLX_SND_HIT    202u    /* 0x1018900[84]: wall / ground / hunter */
#define DLX_JOINT      100u    /* the request's +0 (0x873688) */
#define DLX_LIFE       72.0f   /* 0x101b024[84] */
#define EFX_DIE_MAX    300.0f

static const float k_off[3] = {0.0f, -50.0f, 120.0f};   /* the request's vector (0x873690..0x8736a4) */
static const float k_vel[3] = {0.0f, 0.0f, 50.0f};      /* 0x10ba5ec[84] x 0x101b5f4[0] = 1.0 */
static const float k_acc[3] = {0.0f, -1.0f, 0.0f};      /* 0x10babbc[84] */

/* ---- GU calls */
typedef void (*joint_mtx_t)(void *unit, uint32_t joint, float *out);
#define jointMtx       FN(joint_mtx_t, 0xc1660)       /* [0x930894]: float[16], rows x, y, z, position */
typedef uint32_t (*map_segment_t)(void *mgr, const float *from, const float *to, uint32_t area, float *out,
                                  void *info, uint32_t mask, uint32_t flags);
#define mapSegment     FN(map_segment_t, 0x1838fc)    /* [0x2b96e4] */
typedef uint32_t (*shell_flags_t)(void *self);
#define colFlags       FN(shell_flags_t, 0x4a2a8c)    /* [0x9aad8c] */
typedef void (*shell_fn_t)(void *self);
#define shellMove      FN(shell_fn_t, 0x4a2304)       /* base slot 9: owner gone -> kill [4U state 3] */
#define shellKill      FN(shell_fn_t, 0x4a247c)       /* base slot 16 */
typedef int (*shell_setup_t)(void *self, void *param);
#define shellSetup     FN(shell_setup_t, 0x43b4bc)    /* uShellEnemy slot 79 */
typedef void (*basis_up_t)(float *m, const float *fwd, const float *up);
#define basisUp        FN(basis_up_t, 0x2329b8)       /* [0xaad40c] */
typedef void (*mtx_euler_t)(float *e, const float *m);
#define mtxEuler       FN(mtx_euler_t, 0x7c6914)      /* [0xd076b0] */
#define COL_MGR        (*(void **)MAIN(0x21270e0))
#define SLOT_KILL      16
#define EN_AREA        0x1054   /* u8 unit area [4U W+0x14c] */
#define ATK_HIT        6        /* attack slot 0 +6: 255 until the attack connects [4U +0x16e] */
#define HIT_ATTR       8        /* u32 attribute word of the map info [4U info +8] */
#define HIT_NORMAL     32       /* float[3] the hit's normal [4U info +24] */

/* our fields (4U uShell001 offset in brackets) */
#define S_STATE   (SHELL_FIELDS + 0x00)   /* u8 0 new, 1 flying, 2 done [+0xf1] */
#define S_ARMED   (SHELL_FIELDS + 0x01)
#define S_DYING   (SHELL_FIELDS + 0x02)   /* u8 1 = killed, waiting for the flight effect */
#define S_PITCH   (SHELL_FIELDS + 0x04)   /* u32 the request's x angle (data +26) */
#define S_LIFE    (SHELL_FIELDS + 0x08)   /* float [+0x26c] */
#define S_EFX     (SHELL_FIELDS + 0x0c)   /* void * the flight effect [+0x290] */
#define S_SERIAL  (SHELL_FIELDS + 0x10)
#define S_DIE_T   (SHELL_FIELDS + 0x14)   /* float frames waited for the effect */
#define S_VEL     (SHELL_FIELDS + 0x18)   /* float[3] [+0x140] */
#define S_ACC     (SHELL_FIELDS + 0x24)   /* float[3] [+0x150] */
#define S_PREV    (SHELL_FIELDS + 0x30)   /* float[3] [+0x120] */
#define S_SIZE    (SHELL_FIELDS + 0x40)

#define VEC(p, off) (&FIELD(float, p, off))

static shcls_t s_cls;
static uint32_t s_serial;

static uint32_t rad_ang(float r) { return (uint32_t)(int32_t)(r * (65536.0f / 6.28318531f)) & 0xffff; }
static float ang_rad(uint32_t a) { return (float)(a & 0xffff) * (6.28318531f / 65536.0f); }
static float fsqrt(float x)
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(x));
    return r;
}

/* (a, b) turned by the u16 angle: a' = c a - s b, b' = s a + c b (0xc4d73c.. z on (x, y), 0xc4d780.. x on (y, z)) */
static void rot_ab(float *a, float *b, uint32_t ang)
{
    float r = ang_rad(ang), s = sinf_gu(r), c = cosf_gu(r), x = c * *a - s * *b, y = s * *a + c * *b;
    *a = x; *b = y;
}

/* 0xaad5b0(v, a): (x, z) turned by the yaw: x' = c x + s z, z' = c z - s x */
static void rot_y(float *v, uint32_t ang)
{
    float r = ang_rad(ang), s = sinf_gu(r), c = cosf_gu(r), x = c * v[0] + s * v[2], z = c * v[2] - s * v[0];
    v[0] = x; v[2] = z;
}

static void spit_angles(void *self)               /* 0xc4eb1c */
{
    const float *v = VEC(self, S_VEL);
    FIELD(uint32_t, self, SH_ANGLES) = rad_ang(atan2f_gu(-v[1], fsqrt(v[0] * v[0] + v[2] * v[2])));
    FIELD(uint32_t, self, SH_ANGLES + 4) = rad_ang(atan2f_gu(v[0], v[2]));
    FIELD(uint32_t, self, SH_ANGLES + 8) = rad_ang(atan2f_gu(-v[0], v[1]));
}

/* 0xc4eb80(this, point, info, type) + 0xc4f13c (nothing for kind 84): type 0 wall, 1 ground, 2 the attack connected */
static void spit_impact(void *self, void *owner, uint32_t type, const uint8_t *info)
{
    const float *pos = VEC(self, SH_POS), *prev = VEC(self, S_PREV);
    uint32_t area = FIELD(uint8_t, self, SH_AREA), id = DLX_EFX_WALL, attr = 0;
    float rot[4] = {0.0f, 0.0f, 0.0f, 0.0f};
    int turned = 0;
    if (type == 1 && info) {
        /* 0xc4ebd8..0xc4ec34: the flight direction (the point - the previous position, y = 0) and the hit's normal */
        float fwd[4] = {pos[0] - prev[0], 0.0f, pos[2] - prev[2], 0.0f}, m[16], e[4];
        const float *n = (const float *)(info + HIT_NORMAL);
        float l2 = n[0] * n[0] + n[1] * n[1] + n[2] * n[2];
        attr = FIELD(uint32_t, info, HIT_ATTR);
        id = (attr & 6) ? DLX_EFX_GROUND6 : DLX_EFX_GROUND;             /* 0xc4ef78 */
        if (l2 > 0.9f && l2 < 1.1f) {
            basisUp(m, fwd, n);
            mtxEuler(e, m);
            rot[0] = e[0]; rot[1] = e[1]; rot[2] = e[2];
            turned = 1;
        } else {                                  /* not a unit normal: GU's info differs from 4U's here (G) */
            static uint32_t s_n;
            if (++s_n <= 10) logf("delex: spit %u: hit normal length^2 %d/1000, the ground effect lies flat",
                                  FIELD(uint32_t, self, S_SERIAL), (int32_t)(l2 * 1000.0f));
        }
    }
    shell_snd_pos(owner, DLX_SND_HIT, pos, area);                       /* 0xc4ed60 / 0xc4ee6c / 0xc4edd8 */
    void *e = efx_world(owner, id, pos, turned ? rot : 0);              /* 0xc4efd8 */
    static uint32_t s_stub;
    if (++s_stub <= 1) dlx_stub(owner, "0xc094e8 ground kind of the spit's impact effect (no request field)", type, attr);
    static uint32_t s_n;
    if (++s_n <= 40)
        logf("delex: spit %u impact %s at %d %d %d area %u attr %x efx %u -> %x", FIELD(uint32_t, self, S_SERIAL),
             type == 0 ? "wall" : type == 1 ? "ground" : "hunter", (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2],
             area, attr, id, (uint32_t)e);
}

/* 4U frame 0xc4d940 after the owner test; 1 = done (state 2) */
static int spit_step(void *self, void *owner)
{
    float *life = &FIELD(float, self, S_LIFE);
    int done = 0;
    shell_timer(self, life);                                            /* 0xc4d9ec */
    if (*life <= 0.0f) {                                                /* 0xc4da10: state 2, life 10, the frame */
        *life = 10.0f;                                                  /* goes on */
        done = 1;
    }
    float *pos = VEC(self, SH_POS), *prev = VEC(self, S_PREV), *p2 = VEC(self, SH_POS2);
    float *vel = VEC(self, S_VEL), *acc = VEC(self, S_ACC);
    for (int i = 0; i < 3; i++) prev[i] = p2[i] = pos[i];               /* 0xc4df70 */
    FIELD(float, self, SH_ATK0 + ATK_TIME) = 100.0f;                    /* 0xc4df90 */
    if (FIELD(uint8_t, self, SH_ATK0 + ATK_HIT) != 255) {               /* 0xc4e32c -> 0xc4e2fc */
        spit_impact(self, owner, 2, 0);
        spit_angles(self);
        return 1;
    }
    float dt = shell_dt(self), h = dt * dt * 0.5f;                      /* 0x9ab0a0 */
    for (int i = 0; i < 3; i++) { pos[i] += vel[i] * dt + acc[i] * h; vel[i] += acc[i] * dt; }
    float out[4] = {0}, info[32] = {0};
    uint32_t hit = mapSegment(COL_MGR, pos, prev, FIELD(uint8_t, self, SH_AREA), out, info, 48, colFlags(self));
    if (hit) {
        for (int i = 0; i < 3; i++) pos[i] = out[i];                    /* 0xc4e4e4 */
        spit_impact(self, owner, (hit & 0x22) ? 0 : 1, (const uint8_t *)info);
        done = 1;
    }
    spit_angles(self);
    return done;
}

/* slot 16: deferred kill while the flight effect lives (Dalamadur's fireball, Red Khezu's ball) */
static void spit_kill(void *self)
{
    void *e = FIELD(void *, self, S_EFX);
    if (e && !efx_alive(e)) FIELD(void *, self, S_EFX) = e = 0;
    if (!e) { FIELD(uint8_t, self, S_DYING) = 0; shellKill(self); return; }
    if (FIELD(uint8_t, self, S_DYING)) return;
    FIELD(uint8_t, self, S_DYING) = 1;
    FIELD(uint8_t, self, S_STATE) = 2;
    FIELD(float, self, S_DIE_T) = 0.0f;
    shell_slots_off(self);
    efx_finish(e);
}

static void spit_dying(void *self)
{
    void *e = FIELD(void *, self, S_EFX);
    float *t = &FIELD(float, self, S_DIE_T);
    *t += shell_dt(self);
    if (efx_alive(e) && *t >= EFX_DIE_MAX && *t < EFX_DIE_MAX + 1000.0f) {
        efx_kill(e);
        *t = EFX_DIE_MAX + 1000.0f;               /* one more frame for the effect's own kill */
        return;
    }
    if (efx_alive(e) && *t < EFX_DIE_MAX + 1000.0f + 30.0f) return;
    FIELD(void *, self, S_EFX) = 0;
    FIELD(uint8_t, self, S_DYING) = 0;
    shellKill(self);
}

/* slot 79: base set-up, the ctor 0xc4fd84 fields, init 0xc4c54c (case 0xc4d384 -> 0xc4d720) and its slot-23 tail
 * call (0xc4d91c) */
static int spit_setup(void *self, void *param)
{
    if (shellSetup(self, param) != 1) return 0;
    void *owner = FIELD(void *, param, 0xc);
    uint8_t *rec = FIELD(uint8_t *, owner, EN_RECORD);
    FIELD(uint8_t, self, SH_AREA) = FIELD(uint8_t, owner, EN_AREA);
    /* ctor: x = data +26 + the owner's x W+0x1a8 unless W+0x1c8 == 5, y = the owner's yaw W+0x1ac + data +28 (0),
     * z = 0 */
    uint32_t xa = ((rec[REC_STATE] == 5 ? 0 : FIELD(uint32_t, rec, REC_ANGLES)) + FIELD(uint32_t, self, S_PITCH)) & 0xffff;
    uint32_t ya = FIELD(uint32_t, rec, REC_YAW) & 0xffff, za = 0;
    FIELD(uint32_t, self, SH_ANGLES) = xa;
    FIELD(uint32_t, self, SH_ANGLES + 4) = ya;
    FIELD(uint32_t, self, SH_ANGLES + 8) = za;
    /* 0xc4c6d8: position = joint 100's matrix row 3; 0xc4d384: + the offset through its rows 0..2 */
    float m[16];
    jointMtx(owner, DLX_JOINT, m);
    float *pos = VEC(self, SH_POS), *p2 = VEC(self, SH_POS2), *prev = VEC(self, S_PREV);
    for (int i = 0; i < 3; i++) {
        pos[i] = m[12 + i] + k_off[0] * m[i] + k_off[1] * m[4 + i] + k_off[2] * m[8 + i];
        p2[i] = prev[i] = pos[i];
    }
    /* 0xc4c7ac: velocity and acceleration from the tables (x 1.0, 0xc4d434); 0xc4d720: the velocity turned by z, x,
     * then y (0xc4d7c4), the acceleration by y (0xc4d7d0) with its y kept (0xc4d7d4) */
    float *vel = VEC(self, S_VEL), *acc = VEC(self, S_ACC);
    for (int i = 0; i < 3; i++) { vel[i] = k_vel[i]; acc[i] = k_acc[i]; }
    rot_ab(&vel[0], &vel[1], za);
    rot_ab(&vel[1], &vel[2], xa);
    rot_y(vel, ya);
    rot_y(acc, ya);
    acc[1] = k_acc[1];
    FIELD(float, self, S_LIFE) = DLX_LIFE;                                      /* 0xc4d7ec */
    /* 0xc4d814: 0x9ab120(records, volumes, 78, 31, 2); the request's group 0xffff: none */
    FIELD(uint8_t, self, S_ARMED) = (uint8_t)shell_arm(&dlx_shells, self, DLX_HDS_SPIT, 31, 2, 0xffff);
    /* no start sound (0xc4d844: id -1). The flight effect: 4U posts it first (0xc4c664), here once the shell is
     * placed (GU's first effect update reads it) */
    FIELD(void *, self, S_EFX) = efx_on(owner, DLX_EFX_FLIGHT, self);
    FIELD(uint8_t, self, S_STATE) = 1;
    static uint32_t s_n;
    if (++s_n <= 40)
        logf("delex: spit %u at %d %d %d v %d %d %d (x100) angles %x %x area %u hit %u efx %x",
             FIELD(uint32_t, self, S_SERIAL), (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2],
             (int32_t)(vel[0] * 100.0f), (int32_t)(vel[1] * 100.0f), (int32_t)(vel[2] * 100.0f), xa, ya,
             FIELD(uint8_t, self, SH_AREA), FIELD(uint8_t, self, S_ARMED), (uint32_t)FIELD(void *, self, S_EFX));
    if (spit_step(self, owner)) FIELD(uint8_t, self, S_STATE) = 2;
    return 1;
}

/* slot 9 = 4U slot 23 */
static void spit_move(void *self)
{
    if (FIELD(void *, self, S_EFX) && !efx_alive(FIELD(void *, self, S_EFX))) FIELD(void *, self, S_EFX) = 0;
    shellMove(self);
    if (FIELD(uint8_t, self, S_DYING)) { spit_dying(self); return; }
    if (!shell_live(self)) return;
    if (FIELD(uint8_t, self, S_STATE) == 2) { VCALL0(self, SLOT_KILL); return; }
    if (FIELD(uint8_t, self, S_STATE) != 1) return;
    void *owner = shell_owner(self);
    if (owner && spit_step(self, owner)) FIELD(uint8_t, self, S_STATE) = 2;
}

static void *spit_new(MtDTI *dti) { (void)dti; return shell_new(&s_cls); }
static MtDTI *spit_dti(void *self) { (void)self; return &s_cls.dti; }

static void spit_delete(void *self)
{
    efx_kill(FIELD(void *, self, S_EFX));          /* deleted without our kill (area / quest teardown) */
    FIELD(void *, self, S_EFX) = 0;
    shell_free(&s_cls, self);
}

/* 4U 0x661bec(mgr, owner, &{100, (0, -50, 120), 0, pitch, 0}, 84, 0xffff) of 7/2 (0x873714) */
void *dlx_shot_post(void *owner, uint32_t pitch)
{
    if (!s_cls.registered)
        shell_register(&s_cls, &dlx_shells, "uShellDlx001", S_SIZE, spit_new, spit_delete, spit_dti, spit_move,
                       spit_setup, spit_kill);
    void *param = shell_param(&dlx_shells, owner, "spit");
    if (!param) return 0;
    void *shell = shell_new(&s_cls);
    if (!shell) { shell_param_free(param); return 0; }
    FIELD(uint32_t, shell, S_PITCH) = pitch & 0xffff;
    FIELD(uint32_t, shell, S_SERIAL) = ++s_serial;
    void *s = shell_start(&dlx_shells, shell, param, "spit");
    static uint32_t s_n;
    if (++s_n <= 30) logf("delex: spit post kind 84 pitch %x -> %x", pitch & 0xffff, (uint32_t)s);
    return s;
}
