/* apex_orbs.c: Apex Zinogre's thunderbug orbs (the Discord report "pink balls never seen"): a literal translation of
 * 4U uShell044 subtypes 5..9 (DTI 0x10bc1d0, the class of Stygian's pillar, em057_01_shell.c) and of the uShell003 207
 * burst they leave, on the core shell framework (module/shell.h, as apex_shells.c), with their poster from the orb
 * family 0x84c280 (GU efa930; the hooks are Stygian's, em057_01_posts.c, which hand Apex Zinogre to apex_zinogre_orbs).
 * GU reaches efa930 only from variant 0's 7/211..7/213; his thunderbug shots 7/33 34 66 87 (every Apex block's
 * natives) run f00c6c, a 5-step twin with the same two posts f03708(this, r8, 0 / 1) at frame 88 (0xf00d74) / 58
 * (0xf00e64), r4 = this (C): apex_zinogre_shot1 / 2 below hook them the same way. The poster takes the aim, sound and
 * angles from the unit (target slots, work+0x18), so it serves both functions unchanged.
 * Data: tools/orbs_apex.py (his em057_03_shell01, PEL u list-2 records). C = read in code, S = strong, G = guess.
 * 4U = MH4U v1.1, GU = MHGU 1.4.
 *
 * Poster (4U 0x84c280, C): em 114, quest rank >= 5 (0x69ae70) and Apex (0x936418(this, 0x20)) make the orb kind 5, else
 * 0 (= Zinogre's orbs, GU's own f03708 posts: variant 0, as the Apex alias reads, apex_alias.c). Kind 5 at frame 88 of
 * step 1 (0x84c738): 0x8550cc(this, &ofs, &ang), sound 228 at the position (0x312484, area W+0x14c), then 0x84ee48(this,
 * 5, ofs, ang, sub) for sub 1 then 0 when charged (0x90f90c), sub 1 otherwise; at frame 58 of step 2 (0x84cde8): the
 * aim (below), the same 0x8550cc and sound, subs 4 then 3 charged, 4 otherwise. Kind 5 posts none of kind 0's orbs.
 * - aim: saved target kind W+0x279 == 1 and W+0x27d != 255: t = 0x92c960(this, W+0x27b, W+0x27d); t, 0xb0861c(t),
 *   present (0x6832c8) and 0x91f8bc(this, t, 0) -> 0x916bcc(this, W+0x279, W+0x27b, W+0x27d, 0) (target slot 0).
 * - 0x8550cc (Zinogre branch): ofs = (0, W+444 * 150, 0) turned about x by W+424; ang = (pitch, work+0x18, W+0x1b0)
 *   with pitch = 0x568c8c(-(dy), |dxz|) towards W+536, clamped: 0x1555..0x8000 -> 0x1555, 0x8000..0xeaab -> 0xeaab.
 * - 0x84ee48 (kind 5): per sub a vector, a speed and a draw count n: 0 (-1000, 250, -500) 20 n 1, 1 (-400, 200, -300)
 *   15 n 2, 3 (1000, 250, -500) 20 n 3, 4 (400, 200, -300) 15 n 4; subtype = 5 + x % 5, x = 0x2b02c0 drawn n + 1
 *   times, each from the last (the first from the action serial W+0x1d2); work+0x118 / +0x11a = 0xbe9a0c's serial when
 *   0xffff; post 0x662858(subtype, ofs, ang, group work+0x118, b8 = sub, &vec, speed, burst group work+0x118).
 * Class (C): ctor 0xc8835c: position = ofs + the owner's, angles 0, goal +0x2a0 = owner + vec turned z, x, y by ang,
 *   speed +0x2c0, stage +0x2d0 = 1 with timer +0x2cc 56 (112 for subtype 8), target kind +0x2d1 = W+0x278 and for kind
 *   < 2 with W+0x27c != 255 the hunter 0x92c960(owner, W+0x27a, W+0x27c) when 0x91f8bc holds (else kind 255).
 *   init 0xc87f10: effect (84, 26) mask 1 on the shell (0xc880ec), arm 0x9ab120(record = subtype, 23, 2), group.
 *   frame 0x9a9a3c: slot inactive or age >= 220 / 260 / 300 / 340 / 180 (subtypes 5..9, 0x10302c4) -> sound 232 at
 *   the position and the burst 0x664160(207, position, the angles, area, group +0x270), done; effect gone -> done;
 *   sound 229 on the shell every 30 frames until stage 2; phase 0 -> 1 (leg time to the goal at the speed), 1 -> 2 at
 *   its end, 2: every 60 frames while homing, the goal = the target hunter (valid, kind 0 / 1) + 150 up, b8 0 / 3 put
 *   it 300 left / right of the orb's line; then capsule end = position, sound 231 every 15 frames from stage 2; stage
 *   timer out: stage 4 -> done, else the effect released and posted again with mask 1 << stage (stage 1 also: sound
 *   230, the 229 loop ends), stage + 1, timer 45 / 90 (stage 2: subtypes 5 9 / 6 7 8) or 66 / 99 / 33 (stage 3: 5 6 /
 *   7 8 / 9), else 999; homing: velocity = unit(goal - position) * 10 (0xc881b0: y doubled when >= 0, plus 6 sin(5 deg
 *   x age)), xz stopped within 50 of the goal; position += velocity * dt; angles = the step's; window length 100;
 *   0xc882ac: attack connected -> homing over and velocity y 0; map segment hit -> (84, 27) mask -1 + sound 216 at the
 *   point, done; age += dt, stage timer -= dt.
 * Burst uShell003 207 (C, uShell003's default path as 135 / 236 in em057_01_shell.c): arm (record 207, 31, 2) with
 *   the group, effect (84, 27) mask -1 at the position (table 0x101dfcc), no sound (0x101e7c4 kind 0), done when the
 *   slot is inactive or at age 200; kill 0xc5598c asks the effect to finish.
 * GU (C unless marked): twins as em057_01_shell046.c (tgtHunter 0xc2eb4, presence + area for 0x91f8bc, map segment
 * 0x1838fc / flags 0x4a2a8c), setTarget 0xc6e14, serial 0x16b920 (em057_01_mv_f.c), work+0x118 / +0x11a = GU
 * work+0x11e / +0x120 (reset by GU's action start ef0688 as 4U's 0x846630, em057_01_start.c), W+0x1d2 = EN_ACT_SERIAL,
 * Apex = rec+0x5e08 & 0x20 (frenzy.c), W+444 = rec+0x1b0 (S, seltas_hold.c), W+536 = REC_TARGET (S, game.h).
 * DEVIATIONS: 0xb0861c(t) (aim) and t+0xa29c != 0 (re-aim) have no GU twin found and are left out (G: both read the
 * hunter's state); the orb effect is posted without the owner's ground kind (core efx_on has none) and the point
 * effects without the request's ground kind 0 (efx_world), S: their records' own; 4U's init ends with a first frame,
 * left to GU's next unit update (as em057_01_shell046.c).
 * Multiplayer: no net test at any 4U site (C); every machine runs the synced action and posts its own orbs (subtype
 * from the synced action serial: the same everywhere); the aim writes target slot 0 from the saved slot on each
 * machine (S: GU syncs the slot from the host, a guest's write may be overwritten). LDN untested. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "shell.h"
#include "efx.h"
#include "em057_01.h"

#define AZ_FAM01_ID     247u        /* GU shell table row em057_00_shell01 (this+0xcafc, variant 0) */
#define AZ_SHELL01_FILE PORT_FID(0x10b4du)    /* his em057_03_shell01 def (the arc builder's EXTRA, after the fields' IDs) */
#define AZ_HDS_ORB      3u          /* HDS entry of 4U uShell044 records 5..9 */
#define AZ_HDS_BURST    4u          /* HDS entry of 4U uShell003 record 207 */
#define AZ_EFX_ORB      3300u       /* + k: em114_000 element k, on the shell (4U (84, 26) mask 1 << k) */
#define AZ_EFX_BURST    3310u       /* em114_001 k -1 at a point (4U (84, 27)) */

typedef void (*shell_fn_t)(void *self);
#define shellMove   FN(shell_fn_t, 0x4a2304)    /* base slot 9: owner gone -> kill [0x917620] */
#define shellKill   FN(shell_fn_t, 0x4a247c)    /* base slot 16 [0x9ab16c] */
typedef int (*shell_setup_t)(void *self, void *param);
#define shellSetup  FN(shell_setup_t, 0x43b4bc)
#define SLOT_KILL   16
#define ATK_HIT     0x6                         /* u8 255 until the attack connects [4U +0x16e - 360] */
typedef void *(*tgtHunter_t)(void *self, uint32_t sub, uint32_t param);
#define tgtHunter   FN(tgtHunter_t, 0xc2eb4)    /* [0x92c960] */
typedef int (*plAbsent_t)(uint32_t index);
#define plAbsent    FN(plAbsent_t, 0x49240)     /* [0x6832c8(mgr, index)] */
typedef uint32_t (*map_segment_t)(void *mgr, const float *from, const float *to, uint32_t area, float *out,
                                  void *info, uint32_t mask, uint32_t flags);
#define mapSegment  FN(map_segment_t, 0x1838fc) /* [0x2b96e4] */
#define colFlags    FN(uint32_t (*)(void *), 0x4a2a8c)   /* [0x9aad8c] */
#define COL_MGR     (*(void **)MAIN(0x21270e0))
typedef uint32_t (*nextSerial_t)(void *mgr);
#define nextSerial  FN(nextSerial_t, 0x16b920)  /* [0xbe9a0c] */
#define SERIAL_MGR  (*(void **)MAIN(0x1857830))
#define PL_INDEX    0x1051                      /* u8 [4U [t+0xe30]+0x33] */
#define PL_AREA     0x1054                      /* u8 [4U [t+0xe30]+9] */
#define PL_POS      0x40                        /* float[3] [4U [t+0xe30]+0x10] */
#define REC_SIZE    0x1b0                       /* float size scale [4U W+444] */
#define REC_APEX    0x5e08                      /* u8 bit 0x20 = Apex [4U W+0x7e80] */
#define WK_GROUP    0x11e                       /* u16 hit group of the action [4U work+0x118] */
#define WK_GROUP2   0x120                       /* u16 [4U work+0x11a] */

#define O_SUB    (SHELL_FIELDS + 0x00)  /* u8 subtype 5..9 [4U +0xfd] */
#define O_STATE  (SHELL_FIELDS + 0x01)  /* u8 1 active, 2 done [+0xf1] */
#define O_PHASE  (SHELL_FIELDS + 0x02)  /* u8 [+0xf2] */
#define O_STAGE  (SHELL_FIELDS + 0x03)  /* u8 effect stage 1..4 [+0x2d0] */
#define O_TKIND  (SHELL_FIELDS + 0x04)  /* u8 target slot kind, 255 = none [+0x2d1] */
#define O_STOP   (SHELL_FIELDS + 0x05)  /* u8 1: homing over [+0x2d8] */
#define O_QUIET  (SHELL_FIELDS + 0x06)  /* u8 1: the sound-229 loop is over [+0x2d9] */
#define O_SIDE   (SHELL_FIELDS + 0x07)  /* u8 the post's sub (0 / 3: re-aim beside the target) [+0x26c] */
#define O_GROUP  (SHELL_FIELDS + 0x08)  /* u16 hit group [+0x26e] */
#define O_GROUP2 (SHELL_FIELDS + 0x0a)  /* u16 the burst's hit group [+0x270] */
#define O_ARMED  (SHELL_FIELDS + 0x0c)
#define O_SERIAL (SHELL_FIELDS + 0x10)
#define O_TARGET (SHELL_FIELDS + 0x14)  /* void * the target hunter [+0x2d4] */
#define O_EFX    (SHELL_FIELDS + 0x18)  /* void * [+0x27c] */
#define O_AGE    (SHELL_FIELDS + 0x1c)  /* float [+316] */
#define O_SNDT   (SHELL_FIELDS + 0x20)  /* float sound-229 timer [+0x274] */
#define O_SND2T  (SHELL_FIELDS + 0x24)  /* float sound-231 timer [+0x278] */
#define O_AIMT   (SHELL_FIELDS + 0x28)  /* float re-aim timer [+0x294] */
#define O_SPEED  (SHELL_FIELDS + 0x2c)  /* float [+0x2c0] */
#define O_T      (SHELL_FIELDS + 0x30)  /* float leg time [+0x2c4] */
#define O_TT     (SHELL_FIELDS + 0x34)  /* float leg timer [+0x2c8] */
#define O_STAGET (SHELL_FIELDS + 0x38)  /* float stage timer [+0x2cc] */
#define O_POS    (SHELL_FIELDS + 0x3c)  /* float[3] spawn position [+0x100 at the ctor] */
#define O_VEL    (SHELL_FIELDS + 0x48)  /* float[3] [+0x140] */
#define O_GOAL   (SHELL_FIELDS + 0x54)  /* float[3] [+0x2a0] */
#define O_SIZE   (SHELL_FIELDS + 0x60)
#define O_LINES  160u

#define B_STATE  (SHELL_FIELDS + 0x00)  /* u8 1 active, 2 done [+0xf1] */
#define B_ARMED  (SHELL_FIELDS + 0x01)
#define B_GROUP  (SHELL_FIELDS + 0x02)  /* u16 [+0x26e] */
#define B_AGE    (SHELL_FIELDS + 0x04)  /* float [+316] */
#define B_EFX    (SHELL_FIELDS + 0x08)  /* void * [+0x29c] */
#define B_POS    (SHELL_FIELDS + 0x0c)  /* float[3] [+0x100] */
#define B_ANG    (SHELL_FIELDS + 0x18)  /* u32[3] the orb's angles [+0x110] */
#define B_SIZE   (SHELL_FIELDS + 0x24)

#define V(self, off) (&FIELD(float, self, off))

static const struct shell_family az_orbs = {AZ_SHELL01_FILE, AZ_FAM01_ID, "apex"};
static shcls_t s_orb, s_burst;
static uint32_t s_serial, s_lines;

static int line(void)
{
    if (s_lines >= O_LINES) return 0;
    s_lines++;
    return 1;
}

static void copy3(float *d, const float *s) { d[0] = s[0]; d[1] = s[1]; d[2] = s[2]; }

static float vsqrt(float d)
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(d));
    return r;
}

static void sincos_u16(uint32_t a, float *s, float *c)
{
    float r = (float)(a & 0xffff) * 0x1.921fb6p-14f;
    *s = sinf_gu(r);
    *c = cosf_gu(r);
}

/* v turned about z by az, then x by ax, then y by ay (the ctor's, as em057_01_shell046.c turn_zxy) */
static void turn_zxy(float *out, const float *v, uint32_t ax, uint32_t ay, uint32_t az)
{
    float s, c, x, y, z, t;
    sincos_u16(az, &s, &c);
    x = c * v[0] - s * v[1];
    y = s * v[0] + c * v[1];
    z = v[2];
    sincos_u16(ax, &s, &c);
    t = c * y - s * z;
    z = s * y + c * z;
    y = t;
    sincos_u16(ay, &s, &c);
    t = c * x + s * z;
    z = c * z - s * x;
    x = t;
    out[0] = x;
    out[1] = y;
    out[2] = z;
}

/* 4U 0x91f8bc(owner, t, 0) as GU translated it (em057_01_shell046.c) */
static int hunter_valid(void *owner, void *pl)
{
    return pl && owner && !plAbsent(FIELD(uint8_t, pl, PL_INDEX)) &&
           FIELD(uint8_t, pl, PL_AREA) == FIELD(uint8_t, owner, EN_AREA);
}

/* 4U 0x2b02c0(mgr, s): the 16-bit draw (the manager is not read) */
static uint32_t rand4u(uint32_t s)
{
    uint32_t v = (s ? s : 1u) * 176u, q = (uint32_t)(((uint64_t)v * 0x2015aea7u + 0x2015aea7u) >> 45);
    return (q * 173u + v) & 0xffff;
}

/* 0xc881b0: velocity towards p at speed v (subtypes 5..9: y doubled when rising, plus the bob); returns the leg time */
static float orb_leg(void *self, const float *p, float v)
{
    const float *pos = V(self, SH_POS);
    float d[3] = {p[0] - pos[0], p[1] - pos[1], p[2] - pos[2]}, len, t, *vel = V(self, O_VEL);
    len = vsqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]);
    t = len / v;
    if (len >= 0x1p-23f)
        for (int i = 0; i < 3; i++) d[i] *= 1.0f / len;
    for (int i = 0; i < 3; i++) vel[i] = d[i] * v;
    if (vel[1] >= 0.0f) vel[1] *= 2.0f;
    vel[1] += sinf_gu(FIELD(float, self, O_AGE) * 5.0f * 0.0174533f) * 6.0f;
    return t;
}

static void orb_end(void *self, const char *why)
{
    if (line())
        logf("apex: orb %u end at age %d: %s", FIELD(uint32_t, self, O_SERIAL), (int32_t)FIELD(float, self, O_AGE), why);
    FIELD(uint8_t, self, O_STATE) = 2;
    VCALL0(self, SLOT_KILL);
}

/* slot 16 = 4U slot 24 (the base kill 0x9ab16c); the effect rides the shell in 4U and ends with it (S) */
static void orb_kill(void *self)
{
    void *h = FIELD(void *, self, O_EFX);
    shellKill(self);
    if (efx_alive(h)) efx_finish(h);
    FIELD(void *, self, O_EFX) = 0;
}

/* ---- the burst: uShell003 207 */
static void burst_kill(void *self)
{
    void *h = FIELD(void *, self, B_EFX);
    shellKill(self);
    if (efx_alive(h)) efx_finish(h);
    FIELD(void *, self, B_EFX) = 0;
}

static int burst_setup(void *self, void *param)
{
    void *owner;
    if (shellSetup(self, param) != 1) return 0;
    owner = FIELD(void *, param, 0xc);
    for (int i = 0; i < 3; i++) {
        FIELD(float, self, SH_POS + 4 * i) = FIELD(float, self, SH_POS2 + 4 * i) = FIELD(float, self, B_POS + 4 * i);
        FIELD(uint32_t, self, SH_ANGLES + 4 * i) = FIELD(uint32_t, self, B_ANG + 4 * i);
    }
    FIELD(uint8_t, self, B_STATE) = 1;
    FIELD(uint8_t, self, B_ARMED) = (uint8_t)shell_arm(&az_orbs, self, AZ_HDS_BURST, 31, 2, FIELD(uint16_t, self, B_GROUP));
    FIELD(void *, self, B_EFX) = efx_world(owner, AZ_EFX_BURST, V(self, B_POS), 0);
    if (line())
        logf("apex: orb burst at %d %d %d group %x hit %u efx %x", (int32_t)FIELD(float, self, B_POS),
             (int32_t)FIELD(float, self, B_POS + 4), (int32_t)FIELD(float, self, B_POS + 8),
             FIELD(uint16_t, self, B_GROUP), FIELD(uint8_t, self, B_ARMED), (uint32_t)FIELD(void *, self, B_EFX));
    return 1;
}

/* 4U slot 23 0xc54b04, default path: age += dt; done once the attack window is over or at age 200 */
static void burst_move(void *self)
{
    void *h = FIELD(void *, self, B_EFX);
    float *age = &FIELD(float, self, B_AGE);
    if (h && !efx_alive(h)) FIELD(void *, self, B_EFX) = 0;
    shellMove(self);
    if (!shell_live(self) || FIELD(uint8_t, self, B_STATE) != 1) return;
    *age += shell_dt(self);
    if (!FIELD(uint8_t, self, SH_ATK0 + ATK_ACTIVE) || *age >= 200.0f) {
        FIELD(uint8_t, self, B_STATE) = 2;
        VCALL0(self, SLOT_KILL);
    }
}

static void *burst_new(MtDTI *dti) { (void)dti; return shell_new(&s_burst); }
static MtDTI *burst_dti(void *self) { (void)self; return &s_burst.dti; }
static void burst_delete(void *self)
{
    void *h = FIELD(void *, self, B_EFX);
    if (efx_alive(h)) efx_finish(h);
    shell_free(&s_burst, self);
}

/* 0x664160(mgr, owner, 207, &position, &angles, area, group, 0xff, 0): uShell003 message 3, no rotation, ground kind 0 */
static void burst_post(void *owner, const float *pos, const uint32_t *ang, uint32_t group)
{
    void *param, *shell;
    if (!s_burst.registered)
        shell_register(&s_burst, &az_orbs, "uShellAz003", B_SIZE, burst_new, burst_delete, burst_dti, burst_move,
                       burst_setup, burst_kill);
    param = shell_param(&az_orbs, owner, "orb burst");
    if (!param) return;
    shell = shell_new(&s_burst);
    if (!shell) { shell_param_free(param); return; }
    copy3(V(shell, B_POS), pos);
    for (int i = 0; i < 3; i++) FIELD(uint32_t, shell, B_ANG + 4 * i) = ang[i];
    FIELD(uint16_t, shell, B_GROUP) = (uint16_t)group;
    shell_start(&az_orbs, shell, param, "orb burst");
}

/* ---- the orb: uShell044 5..9 */
static void orb_stage(void *self, void *owner)
{
    static const float k_t2[5] = {45.0f, 90.0f, 90.0f, 90.0f, 45.0f}, k_t3[5] = {66.0f, 66.0f, 99.0f, 99.0f, 33.0f};
    uint32_t stage = FIELD(uint8_t, self, O_STAGE), sub = FIELD(uint8_t, self, O_SUB);
    void *h = FIELD(void *, self, O_EFX);
    if (efx_alive(h)) efx_finish(h);                       /* 0xc470dc */
    if (stage == 1) {
        shell_snd_obj(owner, 230, self, FIELD(uint8_t, self, SH_AREA));
        FIELD(uint8_t, self, O_QUIET) = 1;
    }
    FIELD(void *, self, O_EFX) = efx_on(owner, AZ_EFX_ORB + stage, self);   /* mask 1 << stage */
    FIELD(uint8_t, self, O_STAGE) = (uint8_t)++stage;
    FIELD(float, self, O_STAGET) = stage == 2 ? k_t2[sub - 5] : stage == 3 ? k_t3[sub - 5] : 999.0f;
    if (line())
        logf("apex: orb %u stage %u at age %d: efx %x", FIELD(uint32_t, self, O_SERIAL), stage,
             (int32_t)FIELD(float, self, O_AGE), (uint32_t)FIELD(void *, self, O_EFX));
}

/* phase 2's re-aim (0x9aa820..0x9aa94c) */
static void orb_reaim(void *self, void *owner)
{
    void *pl = FIELD(void *, self, O_TARGET);
    float *g = V(self, O_GOAL), *pos = V(self, SH_POS), s, c, side;
    uint32_t b8 = FIELD(uint8_t, self, O_SIDE);
    if (!shell_timer(self, V(self, O_AIMT)) || FIELD(uint8_t, self, O_STOP)) return;
    FIELD(float, self, O_AIMT) = 60.0f;
    if (!pl || FIELD(uint8_t, self, O_TKIND) > 1 || !hunter_valid(owner, pl)) return;   /* t+0xa29c: header */
    copy3(g, V(pl, PL_POS));
    g[1] += 150.0f;
    if (b8 != 0 && b8 != 3) return;
    side = b8 == 3 ? 300.0f : -300.0f;
    sincos_u16(atan_u16(g[0] - pos[0], g[2] - pos[2]), &s, &c);
    g[0] += c * side;
    g[2] -= s * side;
}

static void orb_frame(void *self)
{
    static const float k_age[5] = {220.0f, 260.0f, 300.0f, 340.0f, 180.0f};
    void *owner = shell_owner(self), *h = FIELD(void *, self, O_EFX);
    float *pos = V(self, SH_POS), *cap = V(self, SH_POS2), *vel = V(self, O_VEL), *g = V(self, O_GOAL), d[3];
    float out[4] = {0, 0, 0, 0};
    uint32_t sub = FIELD(uint8_t, self, O_SUB), area = FIELD(uint8_t, self, SH_AREA), r = 255, done = 0;
    if (!FIELD(uint8_t, self, SH_ATK0 + ATK_ACTIVE) || FIELD(float, self, O_AGE) >= k_age[sub - 5]) {
        shell_snd_pos(owner, 232, pos, area);
        burst_post(owner, pos, &FIELD(uint32_t, self, SH_ANGLES), FIELD(uint16_t, self, O_GROUP2));
        orb_end(self, FIELD(uint8_t, self, SH_ATK0 + ATK_ACTIVE) ? "age limit: burst" : "attack slot inactive: burst");
        return;
    }
    if (h && !efx_alive(h)) {
        FIELD(void *, self, O_EFX) = 0;
        orb_end(self, "effect gone");
        return;
    }
    if (!FIELD(uint8_t, self, O_QUIET) && shell_timer(self, V(self, O_SNDT))) {
        shell_snd_obj(owner, 229, self, area);
        FIELD(float, self, O_SNDT) = 30.0f;
    }
    switch (FIELD(uint8_t, self, O_PHASE)) {
    case 0:
        FIELD(uint8_t, self, O_PHASE) = 1;
        FIELD(float, self, O_T) = orb_leg(self, g, FIELD(float, self, O_SPEED));
        FIELD(float, self, O_TT) = 0.0f;
        /* fall through: phase 1's test (0x9aa7e4) */
    case 1:
        if (FIELD(float, self, O_TT) >= FIELD(float, self, O_T)) FIELD(uint8_t, self, O_PHASE)++;
        else FIELD(float, self, O_TT) += shell_dt(self);
        break;
    case 2:
        orb_reaim(self, owner);
        break;
    default:
        break;
    }
    copy3(cap, pos);                                         /* +0x12c (the capsule end's w) = 0: GU's has none */
    if (FIELD(uint8_t, self, O_STAGE) > 1 && shell_timer(self, V(self, O_SND2T))) {
        shell_snd_obj(owner, 231, self, area);
        FIELD(float, self, O_SND2T) = 15.0f;
    }
    if (FIELD(float, self, O_STAGET) <= 0.0f) {
        if (FIELD(uint8_t, self, O_STAGE) >= 4) done = 1;   /* state 2, the frame goes on (0x9aaa0c) */
        else orb_stage(self, owner);
    }
    if (!FIELD(uint8_t, self, O_STOP)) {
        orb_leg(self, g, 10.0f);
        for (int i = 0; i < 3; i++) d[i] = g[i] - pos[i];
        if (vsqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]) <= 50.0f) vel[0] = vel[2] = 0.0f;
    }
    for (int i = 0; i < 3; i++) pos[i] += vel[i] * shell_dt(self);   /* 0x9ab05c */
    for (int i = 0; i < 3; i++) d[i] = pos[i] - cap[i];
    if ((d[0] < 0 ? -d[0] : d[0]) <= 0.01f && (d[1] < 0 ? -d[1] : d[1]) <= 0.01f &&
        (d[2] < 0 ? -d[2] : d[2]) <= 0.01f)
        cap[1] -= 1.0f;
    FIELD(uint32_t, self, SH_ANGLES) = atan_u16(-d[1], vsqrt(d[0] * d[0] + d[2] * d[2]));
    FIELD(uint32_t, self, SH_ANGLES + 4) = atan_u16(d[0], d[2]);
    FIELD(float, self, SH_ATK0 + ATK_TIME) = 100.0f;
    if (FIELD(uint8_t, self, SH_ATK0 + ATK_HIT) != 255) {   /* 0xc882ac: 2 = the attack connected */
        FIELD(uint8_t, self, O_STOP) = 1;
        vel[1] = 0.0f;
    } else {
        void *col = COL_MGR;
        r = col ? mapSegment(col, pos, cap, area, out, 0, 48, colFlags(self)) : 0;
        if (r) {
            void *e = efx_world(owner, AZ_EFX_BURST, out, 0);
            shell_snd_pos(owner, 216, out, area);
            if (line())
                logf("apex: orb %u map hit (%x) at %d %d %d: efx %x", FIELD(uint32_t, self, O_SERIAL), r,
                     (int32_t)out[0], (int32_t)out[1], (int32_t)out[2], (uint32_t)e);
            orb_end(self, "map hit");
            return;
        }
    }
    FIELD(float, self, O_AGE) += shell_dt(self);
    shell_timer(self, V(self, O_STAGET));
    if (done) orb_end(self, "stage 4 over");
}

/* slot 79: base set-up, then 4U init 0xc87f10 (subtypes 5..9) */
static int orb_setup(void *self, void *param)
{
    void *owner;
    if (shellSetup(self, param) != 1) return 0;
    owner = FIELD(void *, param, 0xc);
    copy3(V(self, SH_POS), V(self, O_POS));
    copy3(V(self, SH_POS2), V(self, O_POS));
    for (int i = 0; i < 3; i++) FIELD(uint32_t, self, SH_ANGLES + 4 * i) = 0;
    FIELD(void *, self, O_EFX) = efx_on(owner, AZ_EFX_ORB, self);   /* (84, 26) mask 1 */
    FIELD(uint8_t, self, O_ARMED) = (uint8_t)shell_arm(&az_orbs, self, AZ_HDS_ORB, 23, 2, FIELD(uint16_t, self, O_GROUP));
    FIELD(uint8_t, self, O_STATE) = 1;
    if (line()) {
        const float *p = V(self, O_POS), *g = V(self, O_GOAL);
        logf("apex: orb %u sub %u side %u at %d %d %d goal %d %d %d speed %d target %d (kind %u) hit %u efx %x",
             FIELD(uint32_t, self, O_SERIAL), FIELD(uint8_t, self, O_SUB), FIELD(uint8_t, self, O_SIDE), (int32_t)p[0],
             (int32_t)p[1], (int32_t)p[2], (int32_t)g[0], (int32_t)g[1], (int32_t)g[2],
             (int32_t)FIELD(float, self, O_SPEED), FIELD(void *, self, O_TARGET) ?
             (int32_t)FIELD(uint8_t, FIELD(void *, self, O_TARGET), PL_INDEX) : -1, FIELD(uint8_t, self, O_TKIND),
             FIELD(uint8_t, self, O_ARMED), (uint32_t)FIELD(void *, self, O_EFX));
    }
    return 1;
}

/* slot 9 = 4U slot 23 */
static void orb_move(void *self)
{
    shellMove(self);
    if (shell_live(self) && FIELD(uint8_t, self, O_STATE) == 1) orb_frame(self);
}

static void *orb_new(MtDTI *dti) { (void)dti; return shell_new(&s_orb); }
static MtDTI *orb_dti(void *self) { (void)self; return &s_orb.dti; }
static void orb_delete(void *self)
{
    void *h = FIELD(void *, self, O_EFX);
    if (efx_alive(h)) efx_finish(h);
    shell_free(&s_orb, self);
}

/* 4U 0x84ee48(this, 5, ofs, ang, sub) + message 44 + ctor 0xc8835c */
static void orb_post(void *self, uint32_t sub, const float *ofs, const uint32_t *ang)
{
    static const struct { float v[3], speed; uint8_t n; } k_sub[5] = {
        {{-1000.0f, 250.0f, -500.0f}, 20.0f, 1}, {{-400.0f, 200.0f, -300.0f}, 15.0f, 2}, {{0, 0, 0}, 15.0f, 0},
        {{1000.0f, 250.0f, -500.0f}, 20.0f, 3}, {{400.0f, 200.0f, -300.0f}, 15.0f, 4}};
    uint8_t *rec = REC(self), *wk = WORK(self);
    const uint8_t *k = rec + REC_TGT_KIND;
    void *param, *shell, *pl = 0, *mgr = SERIAL_MGR;
    uint32_t x = FIELD(uint16_t, self, EN_ACT_SERIAL), subtype;
    for (uint32_t i = 0; i <= k_sub[sub].n; i++) x = rand4u(x);
    subtype = 5 + x % 5;
    if (FIELD(uint16_t, wk, WK_GROUP) == 0xffff && mgr) FIELD(uint16_t, wk, WK_GROUP) = (uint16_t)nextSerial(mgr);
    if (FIELD(uint16_t, wk, WK_GROUP2) == 0xffff && mgr) FIELD(uint16_t, wk, WK_GROUP2) = (uint16_t)nextSerial(mgr);
    if (!s_orb.registered)
        shell_register(&s_orb, &az_orbs, "uShellAz044", O_SIZE, orb_new, orb_delete, orb_dti, orb_move, orb_setup,
                       orb_kill);
    param = shell_param(&az_orbs, self, "orb");
    if (!param) return;
    shell = shell_new(&s_orb);
    if (!shell) { shell_param_free(param); return; }
    FIELD(uint8_t, shell, O_SUB) = (uint8_t)subtype;
    FIELD(uint8_t, shell, O_SIDE) = (uint8_t)sub;
    FIELD(uint16_t, shell, O_GROUP) = FIELD(uint16_t, shell, O_GROUP2) = FIELD(uint16_t, wk, WK_GROUP);
    turn_zxy(V(shell, O_GOAL), k_sub[sub].v, ang[0], ang[1], ang[2]);
    for (int i = 0; i < 3; i++) {
        V(shell, O_POS)[i] = ofs[i] + RF(rec, REC_POS_X + 4 * i);
        V(shell, O_GOAL)[i] += RF(rec, REC_POS_X + 4 * i);
    }
    FIELD(float, shell, O_SPEED) = k_sub[sub].speed;
    FIELD(uint8_t, shell, O_STAGE) = 1;
    FIELD(float, shell, O_STAGET) = subtype == 8 ? 112.0f : 56.0f;
    FIELD(uint8_t, shell, O_TKIND) = k[0];
    if (k[0] < 2 && k[4] != 255) pl = tgtHunter(self, k[2], k[4]);
    if (hunter_valid(self, pl)) FIELD(void *, shell, O_TARGET) = pl;
    else FIELD(uint8_t, shell, O_TKIND) = 255;
    FIELD(uint32_t, shell, O_SERIAL) = ++s_serial;
    shell_start(&az_orbs, shell, param, "orb");
}

/* 0x8550cc, Zinogre branch */
static void orb_aim(void *self, float *ofs, uint32_t *ang)
{
    uint8_t *rec = REC(self);
    const float *pos = &RF(rec, REC_POS_X), *t = &RF(rec, REC_TARGET);
    float h = RF(rec, REC_SIZE) * 150.0f, s, c, dx = t[0] - pos[0], dz = t[2] - pos[2];
    uint32_t p;
    sincos_u16(RU(rec, REC_ANGLES), &s, &c);
    ofs[0] = 0.0f;
    ofs[1] = c * h;
    ofs[2] = s * h;
    p = atan_u16(-(t[1] - pos[1]), vsqrt(dx * dx + dz * dz));
    if (p - 0x1555u <= 0x6aabu) p = 0x1555;
    else if (p - 0x8000u <= 0x6aabu) p = 0xeaab;
    ang[0] = p;
    ang[1] = RU(WORK(self), WK_ANG);
    ang[2] = RU(rec, REC_ANGLES + 8);
}

/* GU efa930's post points 0xefaa6c (step 0, frame 88) / 0xefaab4 (step 1, frame 58), from em057_01_posts.c: 1 = the
 * Apex orbs are posted, GU's own (f03708, kind 0) skipped (module/build.py MID_EXIT) */
int apex_zinogre_orbs(void *self, uint32_t step)
{
    uint8_t *rec = REC(self);
    void *q = QUEST_GLOBAL;
    float ofs[3];
    uint32_t ang[3], charged;
    if (!q || questRank(q) < 5 || !(FIELD(uint8_t, rec, REC_APEX) & 0x20)) return 0;
    if (step) {                                              /* the aim (0x84ce20..0x84cec0) */
        const uint8_t *k = rec + REC_TGT_KIND;
        void *pl = k[1] == 1 && k[5] != 255 ? tgtHunter(self, k[3], k[5]) : 0;
        if (hunter_valid(self, pl)) setTarget(self, k[1], k[3], k[5], 0);
    }
    orb_aim(self, ofs, ang);
    shell_snd_pos(self, 228, &RF(rec, REC_POS_X), FIELD(uint8_t, self, EN_AREA));
    charged = isCharged(self) != 0;
    if (line())
        logf("apex: orbs %u/%u step %u charged %u", FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM),
             step + 1, charged);
    orb_post(self, step ? 4 : 1, ofs, ang);
    if (charged) orb_post(self, step ? 3 : 0, ofs, ang);
    return 1;
}

/* GU f00c6c 0xf00d50 / 0xf00e40 (r4 = this; atFrame 88 / 58 was true): MID_EXIT 0xf00d78 / 0xf00e68 = the `b` after
 * GU's post, where its other variants go too */
static int shot(uint32_t *regs, uint32_t step)
{
    void *self = (void *)regs[4];
    return FIELD(uint16_t, self, EN_ID) == APEX_ZINOGRE_EM_ID ? apex_zinogre_orbs(self, step) : 0;
}
int apex_zinogre_shot1_c(uint32_t *regs) { return shot(regs, 0); }
int apex_zinogre_shot2_c(uint32_t *regs) { return shot(regs, 1); }
