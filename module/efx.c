/* efx.c: code-posted effects of the ports (efx.h). */
#include "game.h"
#include "util.h"
#include "efx.h"

typedef void *(*efx_post_t)(void *self, uint32_t mode, uint32_t id, void *req);
#define efx_post_u   FN(efx_post_t, 0x6ff74)     /* PEL u (this+0xb624) list `mode`, owner attach; effect or 0 */
typedef void *(*unit_efx_post_t)(void *unit, void *pel, uint32_t mode, uint32_t id, void *req, void *tied);
#define unitEfxPost  FN(unit_efx_post_t, 0x53b500)
typedef void (*efx_req_t)(void *req);
#define efx_req_ctor FN(efx_req_t, 0x40b10)
#define efx_req_dtor FN(efx_req_t, 0x40b50)
typedef void (*efx_stop_t)(void *eff, uint32_t now);
#define efx_stop     FN(efx_stop_t, 0x32a400)
typedef void *(*pel_reg_t)(void *mgr, void *pel);
#define pelRegister  FN(pel_reg_t, 0x3268d8)    /* the PEL's slot handle (+4 = slot, -1 none), slot ref +1 */
typedef void (*pel_unreg_t)(void *mgr, void *handle);
#define pelRelease   FN(pel_unreg_t, 0x326c78)  /* slot ref -1: at 0 the slot is freed */
#define EFX_MGR      (*(void **)MAIN(0x18509e8))  /* GOT 0x1838be4: uEnemy's 0x70d88 / 0x6efc8 */

#define LIST_CODE    2u       /* PEL list 2 = code posts */
#define PEL_U_OBJ    0xb624   /* the monster's PEL u */
#define PEL_SE_OBJ   0xb628   /* its PEL-tied sounds */
#define REQ_SIZE     0x100u   /* request object ~0xd8 B */
#define REQ_MODE     0x8
#define REQ_FIELDS   0x14     /* body field-override bits */
#define REQ_ROT      0x30     /* float[4] degrees, bit 1 */
#define REQ_FLAGS    0x1c     /* 1: world position, 2: attach */
#define REQ_POS      0xc0
#define REQ_TARGET   0xd0     /* attach model */
#define VT_ATTACH    0x130    /* unit slot 76: the attach model getter (monsters and shells) */
#define UNIT_AREA    0x1054   /* u8 map area of a monster / shell */
#define EN_REQ       0xb640   /* the monster's own effect request: GU's code posts (0xa4274 -> slot 116 / 115 -> 0x6ff74)
                                 pass it with its byte +0xc set to the monster's area first (C) */

static void post_log(uint32_t id, const char *how, void *eff)
{
    static uint32_t s_n;
    if (++s_n <= 60) logf("mhgu-de: efx post id %u %s -> %x%s", id, how, (uint32_t)eff,
                          eff ? "" : " (no PEL list-2 record: the arc builder's code records)");
}

void *efx_world(void *owner, uint32_t id, const float *pos, const float *rot)
{
    uint32_t buf[REQ_SIZE / 4 + 4];
    void *req = (void *)(((uint32_t)buf + 15u) & ~15u);
    if (!owner || !pos) return 0;
    if (FIELD(uint8_t, owner, EN_ACT_CAT) == 12 && FIELD(uint8_t, owner, EN_ACT_NUM) == 255) return 0;   /* 0x6ff94 */
    efx_req_ctor(req);
    FIELD(uint32_t, req, REQ_FLAGS) |= 1u;
    for (int i = 0; i < 3; i++) FIELD(float, req, REQ_POS + 4 * i) = pos[i];
    FIELD(float, req, REQ_POS + 12) = 0.0f;
    if (rot) {
        FIELD(uint32_t, req, REQ_FIELDS) |= 2u;
        for (int i = 0; i < 3; i++) FIELD(float, req, REQ_ROT + 4 * i) = rot[i] * 57.2957795f;
        FIELD(float, req, REQ_ROT + 12) = 0.0f;
    }
    void *eff = unitEfxPost(owner, FIELD(void *, owner, PEL_U_OBJ), LIST_CODE, id, req, FIELD(void *, owner, PEL_SE_OBJ));
    efx_req_dtor(req);
    post_log(id, "at a point", eff);
    return eff;
}

void *efx_on(void *owner, uint32_t id, void *unit)
{
    uint32_t buf[REQ_SIZE / 4 + 4];
    void *req = (void *)(((uint32_t)buf + 15u) & ~15u);
    if (!owner || !unit) return 0;
    efx_req_ctor(req);
    typedef void *(*attach_t)(void *);
    FIELD(void *, req, REQ_TARGET) = ((attach_t)((*(uint32_t **)unit)[VT_ATTACH / 4]))(unit);
    FIELD(uint32_t, req, REQ_FLAGS) |= 3u;
    for (int i = 0; i < 3; i++) FIELD(float, req, REQ_POS + 4 * i) = FIELD(float, unit, 0x40 + 4 * i);
    FIELD(float, req, REQ_POS + 12) = 0.0f;
    FIELD(void *, req, 0x4) = unit;
    FIELD(uint8_t, req, 0xc) = FIELD(uint8_t, unit, UNIT_AREA);
    void *eff = efx_post_u(owner, LIST_CODE, id, req);
    efx_req_dtor(req);
    post_log(id, "on a unit", eff);
    return eff;
}

void *efx_self(void *owner, uint32_t id)
{
    if (!owner) return 0;
    FIELD(uint8_t, owner, EN_REQ + 0xc) = FIELD(uint8_t, owner, UNIT_AREA);
    return efx_post_u(owner, LIST_CODE, id, (uint8_t *)owner + EN_REQ);
}

void *efx_pel(void *owner, void *pel, void *tied, uint32_t id, uint32_t mode, const float *pos)
{
    uint32_t buf[REQ_SIZE / 4 + 4];
    void *req = (void *)(((uint32_t)buf + 15u) & ~15u);
    if (!owner || !pel || !pos) return 0;
    if (FIELD(uint8_t, owner, EN_ACT_CAT) == 12 && FIELD(uint8_t, owner, EN_ACT_NUM) == 255) return 0;   /* 0xfc3c64 */
    efx_req_ctor(req);
    typedef void *(*attach_t)(void *);
    FIELD(uint32_t, req, REQ_MODE) = mode;
    FIELD(uint8_t, req, 0xc) = FIELD(uint8_t, owner, UNIT_AREA);
    FIELD(void *, req, REQ_TARGET) = ((attach_t)((*(uint32_t **)owner)[VT_ATTACH / 4]))(owner);
    FIELD(uint32_t, req, REQ_FLAGS) |= 3u;
    for (int i = 0; i < 3; i++) FIELD(float, req, REQ_POS + 4 * i) = pos[i];
    FIELD(float, req, REQ_POS + 12) = 0.0f;
    /* 0x40978 takes the PEL's slot handle, not the resource (its +4 = the slot 0x3267d0 reads), as this+0xb624
     * holds; the effect takes its own reference to the resource (0x329308: +0x34, 0x887648), so the slot goes again */
    void *h = pelRegister(EFX_MGR, pel);
    void *eff = unitEfxPost(owner, h, LIST_CODE, id, req, tied);
    pelRelease(EFX_MGR, h);
    efx_req_dtor(req);
    post_log(id, "from another PEL", eff);
    return eff;
}

void efx_finish(void *eff)
{
    if (efx_alive(eff)) efx_stop(eff, 0);
}

void efx_kill(void *eff)
{
    if (efx_alive(eff)) efx_stop(eff, 1);
}

int efx_alive(void *eff)
{
    return eff && (FIELD(uint32_t, eff, 0xc) & 7) - 1 < 2;
}

/* ---- hook efx_soil 0x321584 (C): an effect that takes the stage's dust palette reads its entry once, when it starts
 * (0x43ff4 -> 0x3214f0: r2 = the effect + 0x220, r3 = the palette) and draws its units at a lerp factor of 0.5 towards it
 * (PEL record +0x68), too little for MH4U's brighter dust. The maps that hold MH4U's soil colours mark their entries with
 * alpha 0xFE (tools/efl4u2gu.py soil_palette; GU's have 0xFF or 0xCD): factor 0.9. Lerp modes 3 (monsters, the units
 * keep their alpha) and 0 (the hunter's and Palicoes' cm001 dust: alpha too, but theirs is 0xFF already).
 * On a vine floor a map may give another colour (Heaven's Mount, the user's wish): the entry PEC_VINE further on, the
 * index GU reads right after the hook; without the 0xFE mark it is drawn at GU's factor. Vines = bit 3 of the ground word with none of the other kinds' bits
 * (GU's rule 0x41d30) in the record +0x1060 under the effect's owner; the owner as 0x43ff4 gets it (effect + 0x310), so
 * for that class only (vtable 0x17317dc).
 * In water (bits 2 and 4, the same rule) GU's shallow splash cm002_012 takes the ground palette too and came out brown at
 * 0.9 (user, 2026-12-20, Heaven's Mount). MH4U multiplies effects in water by area_color_water, white in all areas of
 * Heaven's Mount and near white on most maps (C), so on these maps they take the splash's own water grey (its units'
 * 157, 172, 173) in mode 3 instead, its faint units keep their alpha. */
#define PEC_VINE 16u           /* tools/efl4u2gu.py */
#define WATER_GREY 0xffadac9du /* RGBA bytes */

static uint32_t ground(const uint8_t *eff)
{
    void *unit = FIELD(void *, eff, 0x310 - 0x220);
    if (FIELD(uint32_t, eff, -0x220) != MAIN(0x17317dc) || !unit) return 0;
    typedef uint8_t *(*owner_t)(void *);
    const uint8_t *en = FIELD(owner_t *, unit, 0)[1](unit);
    return en ? FIELD(uint32_t, en, 0x1060 + 8) & (0x800000 | 0x1040 | 0x800 | 8 | 6) : 0;
}

int efx_soil_c(uint32_t *regs)
{
    uint8_t *eff = (uint8_t *)regs[2], *pec = (uint8_t *)regs[3];
    uint32_t area = FIELD(uint16_t, eff, 0xa6), n = FIELD(uint32_t, pec, 0x68);
    if (area < n && FIELD(uint8_t **, pec, 0x74)[area][8 + 3] == 0xFE && (ground(eff) & 6)) {
        static uint32_t entry[3] = { 0, 0, WATER_GREY }, *entries[1];
        static uint32_t water[0x78 / 4];        /* as much of an rPec as the getter reads: count, entries */
        entries[0] = entry;
        FIELD(uint32_t, water, 0x68) = 1;
        FIELD(void *, water, 0x74) = entries;
        regs[3] = (uint32_t)water;
        FIELD(uint16_t, eff, 0xa6) = 0;
        FIELD(uint8_t, eff, 0xb1) = 3;
        FIELD(float, eff, 0xa8) = 0.9f;
        return 0;
    }
    if (area + PEC_VINE < n && ground(eff) == 8) FIELD(uint16_t, eff, 0xa6) = (uint16_t)(area += PEC_VINE);
    if (area < n && FIELD(uint8_t **, pec, 0x74)[area][8 + 3] == 0xFE &&
        (FIELD(uint8_t, eff, 0xb1) == 3 || FIELD(uint8_t, eff, 0xb1) == 0))
        FIELD(float, eff, 0xa8) = 0.9f;
    return 0;
}
