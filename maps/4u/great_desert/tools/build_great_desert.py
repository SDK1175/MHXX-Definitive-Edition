"""build_great_desert.py : the Great Desert (4U stage 6, m06: the sand sea of the Dragonship fight) for MHGU, as an alias
of GU stage 26, the Fortress (3 areas, as 4U m06; host = maps/4u/great_desert/package.toml gu_stage / folder), the map
package maps/4u/great_desert (notes/plan.md: state, choices, deviations, the module work it needs).

  build_great_desert.py [--out DIR]    write (default DIR = maps/4u/great_desert/romfs)
                                         DIR/nativeNX/arc/stage/m33d/{m33d,a00..a02}.arc
                                         DIR/nativeNX/loc/arc/stage/map_com/m33.arc
                                         DIR/nativeNX/sound/bgm/map/m33d/wav/m33_aNNd.opus (4U str_m06 streams)
                                       report: dump/converted/great_desert/great_desert_report.json

Route = the night Dunes' / Heaven's Mount's (maps/4u/dunes_night/tools/build_dunes_night.py,
maps/4u/heavens_mount/tools/build_heavens_mount.py: their generic helpers are reused, their lighting / filter rules too):
our arcs keep GU stage 26's INTERNAL paths (stage\\m26d\\..., sound\\...\\m26d\\...), so every file ID GU computes for
stage 26 resolves by path hash to our resources; they ship at new RomFS paths (folder m33) that the core asks for while
a quest of the map runs (module/stage_alias.c). GU's own Fortress stays untouched: its quests keep loading m26.

  area arcs a00..a02 (GU m26 aNN.arc as the base; 4U area k -> GU area k, same numbers):
    - main model m26aNNd <- 4U m06aNNd (stage4u2gu convert_models / build_mrl / textures; 4U alpha textures keep their
      alpha: the night Dunes' keep_alpha, here the sand mist cards m06a01d_kiri1 / 2, m06a02d_kiri00..02)
    - set schedulers: GU's (Fortress props) go with their props; the 4U sets of the area (SETS4U: -a00 / -a01, C:
      every -a0N of the 4U area arc) take the GU slots -a00..; 4U m06 keeps no sky in its filters (no uBaseModel in
      any -f, C: the sky is part of the area models, texture sora*)
    - filter -f: GU's own objects (no props in GU m26's), 4U's -f for lights / fog (port_filter, filter_4u_only,
      gu_corrector, mhfilter_gradient). 4U -col: not shipped (Heaven's Mount's rule: GU has no MhEffect
      controller). It places no effect (C, 2026-12-10): its only tracks are the area colours area_color_soil /
      water / tuta / poison / lens_flare that tint 4U's dust; 4U m06 places no sand / dust effects at all (aMap06's
      per-area list 0x6569f8 names only the -a00 / -a01 sets; its sand haze = the mist cards above)
    - area SE: 4U m06aNNd bank, request and waves (tools/snd_area.py convert_area) replace GU's; areas 1 / 2 with
      4U's call (ambient emitters), area 0 with an empty call: 4U m06a00 has no call file (C: its arc)
  stage arc m33d.arc (GU m26d.arc): the Fortress KowareObj schedulers (a01 k01..k03, a02 k01 / k02) dropped with their
    models; 4U's Dragonship m06a01d-s00 (KowareObj mType 2, mId 1, 14 actions Id 15..28 = the tilts, model s00 with the
    ship pieces c00..c08 parented to it, SoundControl area 1) -> GU slot m26a01d-k01 (area 1, mId 1): the ship model
    s00 keys mRot about z (-15..+14 deg over the 14 actions, C: the converted keys) per action, and its three ScrollCollisionSbc objects (Owner = s00, SbcGroup
    2) carry the deck floor m06a01d-a-g00-s00 (SbcType 17), the deck walls -a-w00-s00 (34) and the camera plane -a-cam
    (256) with it: GU's own uScrollCollisionSbc (same class hash 0x24e6fdaf, same four properties; GU 0x9c3fac reads
    the owner's position + rotation quaternion every frame and 0xc4754c makes the collision's world matrix from them,
    C; SbcType bits 1/2/16/32/256 = GU's own area collision kinds, 0x4ff9dc, C). Their SBC files are converted
    (tools/sbc.py) and shipped at their 4U paths in this arc. SbcGroup's track type 4 (4U, u8) -> 6 (u32: GU's
    property, 0x9c242c registers it with SbcType's type, every GU scroll object carries type 6, C). Area streams: 4U
    str_m06 (sequence = area); 4U m06 has no quest-start jingle and no stage battle theme of its own (bgm_st_06 asks
    bgm_em046 / _2 / Eiyu: Dah'ren's, the monster package's), GU m26 has no jingle either (C).
  map_com m33.arc (GU m26.arc):
    - area collision: 4U m06 (5 kinds x 3 areas; a missing 4U shell -> its main file, the m19 camp rule): area 1's
      static floor is the sand plane at y 0 (+-20000); the deck is the ship's scroll collision above
    - area info SIS: 4U m06's, every area (hm.exits_walkable): ballista kind 3 (GU st004), Dragonator switch kind 5
      at 4U's points; 4U's kind 6 is the Hunting Gong (not GU's st008 cannon) -> kind 11 (nothing in GU, gong_points;
      the module makes the gong's prompt); 4U's kind 4 (two per ship) has no GU handler (OPEN); arrivals added
      where GU would find none (arrival_fallbacks: areas 1 / 2 from the camp, at 4U's fallback point)
    - item pops: 4U m06d points verbatim (icon 0 everywhere: no pile mesh, C), the Low / High / G lists in GU item IDs
    - kowareObjData: empty (4U keeps no state table A for stage 6: 0xfcf4c4[6] = 0, C; the Fortress' 5 rows named its
      dropped gates)
    - whole-map record: 4U m06's area offsets (aMap06 0x656b74: W 30000, records 0xdedc6c, C) and its supply rocket
      points (0, 0, 0 in all three areas: none, C)
    - the camp camera etc\\m26a00d-cam <- 4U m06a00d-cam (stage4u2gu convert_camp_cam: 4U's only zone is a type-1
      rail / follow zone, which it does not convert -> GU's default record alone, the Fortress camp zones gone:
      DEVIATION: GU has the rail type in code but no GU file defines its rail-point class, notes/plan.md);
      relation\\m26\\m26a01 / a02
      regenerated from the 4U floors (stage4u2gu relation_for); area_patrol\\_map26 emptied (GU patrol points on
      Fortress terrain); stage effect lists m26_000 / m26_100 emptied (the Fortress' own; 4U m06 has no placed
      sand effects to replace them with, see -col above)
    - siege weapons: the ballista / Dragonator models GU's shells draw (m26d-ballista1 / 2, m26d-gekiryusou) <- 4U
      m06d-ballista1 / 2 / -gekiryusou (the ship's own, other models than GU's Fortress ones: sizes differ, C); 4U's
      m06d-ballista, -ballista3 and the gong stick m06d-bachi at their 4U paths (for the module); GU st003 FUP: the
      spear positions vec 3 / 4 <- 4U aMap06's two Dragonators (area 1 (0, 119, -1593), area 2 (9686, 41, -913),
      0x656a88.., C), its (pitch, yaw) <- area 1's rot (-0.1658, pi) in degrees (G: GU's pitch sign); area 2's spear:
      GU's sub-type 2 files st003_{ef,snd,hit,sh}002 <- copies of sub-type 1's with sh002 at area 2's own rot (-0.1623,
      -1.2392) (SPEAR2_FROM; the module's stage_spear_kind gives the area-2 spear sub-type 2); the spear count / area
      are module work
"""
import argparse, json, math, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)                          # maps/4u/great_desert
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(PKG)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                                         # noqa: E402
sys.path.insert(0, paths.GU_PY)
import arcpack, efl4u2gu, sbc, sdl, sis, snd_bgm, snd_area, snd4u2gu   # noqa: E402
import stage4u2gu as s4                              # noqa: E402
for _d in ('heavens_mount', 'sunken_hollow', 'dunes_night'):
    sys.path.insert(0, os.path.join(ROOT, 'maps', '4u', _d, 'tools'))
import build_heavens_mount as hm                     # noqa: E402  (generic stage-alias helpers)
import build_sunken_hollow as sh                     # noqa: E402  (filter helpers gu_corrector / mhfilter_gradient)
import build_dunes_night as dn                       # noqa: E402  (keep_alpha)
import items_dunes_night                             # noqa: E402  (4U -> GU item names, the earlier maps' substitutes)

A4, S4 = 6, 'm06'                                    # 4U stage
N4 = 3                                               # 4U areas (SIS m06a00d..a02d)
U4 = os.path.join(ROOT, 'dump', '4u', 'm06_unpacked')      # 4U loc/data/m06*.arc unpacked (done here when missing)
U4_ARCS = (S4,) + tuple('%sa%02d' % (S4, a) for a in range(N4))
SRC4U = os.path.join(ROOT, 'dump', '4u', 'romfs', 'loc', 'data')
STR4U = os.path.join(ROOT, 'dump', '4u', 'romfs', 'sound', 'bgm', 'str_map', S4)
REPORT = os.path.join(ROOT, 'dump', 'converted', 'great_desert', 'great_desert_report.json')
PKGT = paths.package_toml('great_desert')
STAGE, FOLDER = PKGT['gu_stage'], PKGT['folder']     # 26, 33
NGU = 3                                              # GU stage 26 areas (whole-map record: 3 x 20 B, C)
G = 'm%02d' % STAGE
T_MOD, T_MRL, T_TEX, T_SDL = s4.T_MOD, s4.T_MRL, s4.T_TEX, s4.T_SDL
T_SBC, T_SIS, T_STQR, T_WMAP, T_REL = s4.T_SBC, s4.T_SIS, s4.T_STQR, s4.T_WMAP, s4.T_REL
T_IPS, T_IPL, T_KOD, T_CAMX, T_PEL, T_PATROL = hm.T_IPS, hm.T_IPL, hm.T_KOD, hm.T_CAMX, hm.T_PEL, hm.T_PATROL
T_SOUND = hm.T_SOUND
T_FUP = s4.T_FUP
MEM4U = hm.MEM4U
KOD_4U = hm.KOD_4U
# 4U m06 set schedulers per area (every -a0N of its area arc, C) -> GU slots -a00.. in this order
SETS4U = {0: ['a00'], 1: ['a00'], 2: ['a00', 'a01']}
AREAS = {a: ('stage\\%sd\\%sa%02dd\\%sa%02dd' % (S4, S4, a, S4, a), SETS4U[a]) for a in range(N4)}
# the Dragonship: 4U KowareObj scheduler (stage arc m06.arc, a copy in m06a01.arc) -> GU slot (area 1, k01)
SHIP_GU = 'stage\\%sd\\%sa01d\\sdl\\%sa01d-k01' % (G, G, G)
SHIP_4U = 'stage\\%sd\\%sa01d\\sdl\\%sa01d-s00' % (S4, S4, S4)
SHIP_MID, SHIP_AREA, SHIP_ACTIONS = 1, 1, list(range(15, 29))
SCROLL_SBC = hm.SCROLL_SBC                           # 0x24e6fdaf, both games
KOWARE_OBJ = hm.KOWARE_OBJ
GU_U32 = 6                                           # property type u32 (GU's SbcType / SbcGroup)
# 4U aMap06 setup 0x656a04 (C): 0x6c3bb0(stage, 6, 1, 0) loads the gimmick models of the list 0xef57fc (ballista,
# ballista1..3, gekiryusou, bachi); 0x6c53d4 = the gong stick (type-1 gimmick) of areas 1 / 2; 0x6c1cc0 = the
# Dragonator (type-2 gimmick) of areas 1 / 2 with its rot (literals 0x656b38..0x656b70)
GONG_4U = {1: (-88.0, 470.0, 1409.0), 2: (9872.0, 463.0, 1409.0)}
DRAGONATOR_4U = {1: ((0.0, 119.0, -1593.0), (-0.16580, 3.14159)), 2: ((9686.0, 41.0, -913.0), (-0.16230, -1.23920))}
SIEGE_MODELS = {'stage\\%sd\\%sd-etc\\%sd-ballista1' % (G, G, G): 'stage\\m06d\\m06d-etc\\m06d-ballista1',
                'stage\\%sd\\%sd-etc\\%sd-ballista2' % (G, G, G): 'stage\\m06d\\m06d-etc\\m06d-ballista2',
                'stage\\%sd\\%sd-etc\\%sd-gekiryusou' % (G, G, G): 'stage\\m06d\\m06d-etc\\m06d-gekiryusou'}
EXTRA_MODELS = ['stage\\m06d\\m06d-etc\\m06d-ballista', 'stage\\m06d\\m06d-etc\\m06d-ballista3',
                'stage\\m06d\\m06d-etc\\m06d-bachi']
ITEM_POPS = {('stage\\%sd\\%sd' % (G, G), T_IPS): 'stage\\%sd\\%sd' % (S4, S4),
             ('stage\\%sd\\%sd_low' % (G, G), T_IPL): 'stage\\%sd\\%sd' % (S4, S4),
             ('stage\\%sd\\%sd_high' % (G, G), T_IPL): 'stage\\%sd\\%sd_high' % (S4, S4),
             ('stage\\%sd\\%sd_g' % (G, G), T_IPL): 'stage\\%sd\\%sd_g' % (S4, S4)}
AMAP06_WMAP = 0x656b8c                               # literals {records, W} of aMap06's 0x6c2ac8 call (0x656b74, C)
CAMP_CAM_4U = 'stage\\%sd\\%sa00d\\etc\\%sa00d-cam' % (S4, S4, S4)


def unpack_4u():
    """4U arcs -> U4/<arc>/<path>.<type> (Heaven's Mount's layout); the arcs and the area streams come from dump/4u/romfs
    (extracted from the 4U ROM with tools/ctr.py x when missing)"""
    if not all(os.path.exists(os.path.join(SRC4U, a + '.arc')) for a in U4_ARCS) or not os.path.isdir(STR4U):
        import subprocess
        subprocess.run([sys.executable, '-I', '-B', os.path.join(ROOT, 'tools', 'ctr.py'), 'x', paths.ROM_4U,
                        r'^/(loc/data/m06|sound/bgm/str_map/m06/)', os.path.join(ROOT, 'dump', '4u', 'romfs')], check=True)
    for a in U4_ARCS:
        out = os.path.join(U4, a)
        if os.path.exists(os.path.join(out, '_order.txt')): continue
        ver, ents = arcpack.read(open(os.path.join(SRC4U, a + '.arc'), 'rb').read())
        order = []
        for path, th, data in ents:
            rel = path.replace('\\', '/') + '.%08x' % th
            os.makedirs(os.path.dirname(os.path.join(out, rel)), exist_ok=True)
            open(os.path.join(out, rel), 'wb').write(data)
            order.append(rel)
        open(os.path.join(out, '_order.txt'), 'w', encoding='utf-8').write(''.join(r + '\n' for r in order))


u4, u4_has = hm.u4, hm.u4_has


def gu_file(rel):
    return hm.gu_file(rel)


# ------------------------------------------------------------------ area sounds
def call_file(a4):
    return os.path.join(U4, '%s%s' % (S4, a4), 'sound/call/map/%s/%s_%sd.%08x' % (S4, S4, a4, snd_area.T_SES4))


def convert_area_no_call(k, a4, log):
    """snd_area.convert_area's bank, request and waves of a 4U area without a call file (4U m06a00: C), with an empty
    GU call (no emitter: 4U places none there)"""
    src = os.path.join(U4, S4 + a4)
    gdir = 'sound\\se\\map\\%sd\\%sa%02dd\\' % (G, G, k)
    gbank = gdir + 'snd_%sa%02dd' % (G, k)
    gcall = 'sound\\call\\map\\%sd\\%sa%02dd' % (G, G, k)
    b4p = os.path.join(src, 'sound/se/map/%s/%s%sd/snd_%s%sd' % (S4, S4, a4, S4, a4))
    b4 = snd4u2gu.bank_parse(open(b4p + '.%08x' % snd4u2gu.T4['BANK'], 'rb').read())
    p4 = 'sound\\se\\map\\%s\\%s%sd\\wave\\' % (S4, S4, a4)

    def rename(p):
        assert p.startswith(p4), p
        return gdir + 'wav\\' + p[len(p4):]
    files, used = [], []
    for p, _, _ in b4['ents']:
        if p not in used: used.append(p)
    for p in used:
        d = open(os.path.join(src, p.replace('\\', '/') + '.%08x' % snd4u2gu.T4['WAVE']), 'rb').read()
        files.append((rename(p), snd4u2gu.TG['WAVE'], snd4u2gu.gu_wave(snd4u2gu.madp_parse(d))))
    files.append((gbank, snd4u2gu.TG['BANK'], snd4u2gu.bank_build(b4, rename)))
    r4 = snd4u2gu.req4_parse(open(b4p + '.%08x' % snd4u2gu.T4['REQ'], 'rb').read())
    req, _ = snd4u2gu.req_build(r4, {}, [gbank], keep_volume=True)
    files.append((gbank, snd4u2gu.TG['REQ'], req))
    files.append((gcall, snd_area.T_SESG, snd_area.ses_build_gu([])))
    log.append('  %s -> a%02d: %d waves, bank %d entries, request %d entries, empty call (4U has none)' % (
        a4, k, len(used), len(b4['ents']), len(r4['ents'])))
    return files


def area_sound(k, ents, log):
    a4 = 'a%02d' % k
    if os.path.exists(call_file(a4)):
        new = snd_area.convert_area(k, a4, True, log, u4=U4, s4=S4, sg=G)
    else:
        new = convert_area_no_call(k, a4, log)
    mine = ('sound\\se\\map\\%sd\\%sa%02dd\\' % (G, G, k), 'sound\\call\\map\\%sd\\%sa%02dd' % (G, G, k))
    gone = [e for e in ents if e[1] in T_SOUND and e[0].startswith(mine)]
    req_gu = [d for p, t, d in gone if t == snd4u2gu.TG['REQ']]
    ids_gu = sorted(w[0] & 0xFFFF for w in snd4u2gu.reqgu_parse(req_gu[0])['ents']) if req_gu else []
    req_new = [d for p, t, d in new if t == snd4u2gu.TG['REQ']][0]
    ids_new = sorted(w[0] & 0xFFFF for w in snd4u2gu.reqgu_parse(req_new)['ents'])
    return [e for e in ents if e not in gone] + new, dict(
        what='%d GU entries -> %d (4U %sa%02dd)' % (len(gone), len(new), S4, k),
        gu_request_ids_dropped=[i for i in ids_gu if i not in ids_new],
        request_ids_4u_only=[i for i in ids_new if i not in ids_gu])


# ------------------------------------------------------------------ area arcs
def build_area(k, rep):
    g, a4 = '%sa%02dd' % (G, k), '%sa%02dd' % (S4, k)
    ver, ents = arcpack.read(gu_file('arc/stage/%sd/a%02d.arc' % (G, k)))
    main4, sets4 = AREAS[k]
    gmain = 'stage\\%sd\\%s\\%s' % (G, g, g)
    d4, mrl4 = u4(main4, T_MOD), u4(main4, T_MRL)
    # 0.1.5 (2026-12-15, study-black-body-sand.md): 4U area 1's floor (mesh 5) has a hole exactly under the painted ship
    # shadow (mesh 6, blended); in GU, Dah'ren's body below the sand showed through it as black. One extra solid mesh
    # = mesh 6's 117 full-alpha triangles with the floor's material and drawMode 0xE5C5 (covered by the decal at alpha
    # 255, so the look stays). Area 1 only; asserted: 117 triangles, all facing up like the floor.
    fill = {6: 5} if k == 1 else None
    info = {}
    gmod, mats = s4.convert_models([(d4, '')], solid_alpha=s4.alpha_tested_4u(mrl4), opaque_fill=fill, fill_info=info)
    s4.check_model(gmod, [d4])
    if fill:
        n_fill, up, share = info[6]
        assert n_fill == 117 and up == 1 and share == 1.0, ('area 1 floor fill', info)
        last = s4.modlib.parse(gmod)['mesh_list'][-1]
        assert last['drawMode'] == 0xE5C5, hex(last['drawMode'])
    gmrl, texs, rows = s4.build_mrl(mats, {0: mrl4})
    models = [(gmain, gmrl, gmod, texs)]
    r = rep['a%02d' % k] = dict(model=gmain, source=main4, meshes=len(mats), materials=len(rows))
    if fill:
        r['floor_fill'] = '4U mesh 6: %d full-alpha triangles as a solid mesh with mesh 5\'s material' % info[6][0]
    drop = {gmain}
    gsets = [(p, d) for p, t, d in ents if t == T_SDL and re.search(r'-a0\d$', p)]
    for p, d in gsets:
        drop |= set(sdl.resource_paths(sdl.parse(d)))
    ents = [e for e in ents if not (e[1] == T_SDL and re.search(r'-a0\d$', e[0]))]
    tail = []
    r['sets'] = {}
    for slot, n4 in enumerate(sets4):
        ns = sdl.parse(sdl.convert_4u(u4('stage\\%sd\\%s\\sdl\\%s-%s' % (S4, a4, a4, n4), T_SDL),
                                      drop_ctrl=s4.sdl_drop_ctrl, drop_keyless=True))
        hm.camcheck_drawmode(ns)
        ms, cols = hm.props_of(ns, r)
        assert not cols, (n4, 'a set scheduler with collision', cols)
        models += [m for m in ms if m[0] not in [x[0] for x in models]]
        tail.append(('stage\\%sd\\%s\\sdl\\%s-a%02d' % (G, g, g, slot), T_SDL, sdl.build(ns)))
        r['sets']['a%02d' % slot] = dict(source=n4, objects=len(sdl.objects(ns)), props=[m[0] for m in ms])
    r['dropped_gu_sets'] = [p for p, d in gsets]
    assert not r.get('unresolved_resources'), ('set resources with no 4U model', r['unresolved_resources'])
    fpath = 'stage\\%sd\\%s\\sdl\\%s-f' % (G, g, g)
    k_f = [i for i, e in enumerate(ents) if e[0] == fpath and e[1] == T_SDL][0]
    gu_f = ents[k_f][2]
    assert not sdl.resource_paths(sdl.parse(gu_f)) or sdl.resource_paths(sdl.parse(gu_f)) == \
        ['system\\texture\\DefaultCube_CM'], 'GU m26 filter with props'
    f4 = u4('stage\\%sd\\%s\\sdl\\%s-f' % (S4, a4, a4), T_SDL)
    assert not [n for i, n, c, tr in sdl.objects(sdl.parse(f4)) if c == hm.UBASEMODEL], '4U filter with a sky model'
    fd, done = s4.port_filter(gu_f, f4)
    fd, own = hm.filter_4u_only(fd, f4)
    fd, cc = sh.gu_corrector(fd, gu_f, f4)
    fd, mhf = sh.mhfilter_gradient(fd, f4)
    ents[k_f] = (fpath, T_SDL, fd)
    r['filter'] = dict(kept_gu_objects=[n for i, n, c, tr in sdl.objects(sdl.parse(gu_f))], ported=len(done),
                       lights_4u_only=own, corrector=cc, mhfilter=mhf, source='-f')
    ents, r['sound'] = area_sound(k, ents, r.setdefault('sound_log', []))
    out, ndrop = hm.ordered(ents, drop, hm.models_textures(models), models, tail)
    out, r['alpha_fixed'] = dn.keep_alpha(out)
    r['dropped_gu'] = dict(models=len(drop), textures=ndrop)
    return out


# ------------------------------------------------------------------ the Dragonship (stage arc)
def scroll_group_u32(s):
    """SbcGroup tracks of the ScrollCollisionSbc objects: 4U property type 4 -> GU's 6 (same 4-byte key value)"""
    n = 0
    cls = None
    for e in s['ents']:
        if e['kind'] == 2: cls = e['x']
        elif e['kind'] in (1, 3, 4, 5): cls = None if e['kind'] != 5 else cls
        elif cls == SCROLL_SBC and e['name'] == 'SbcGroup' and e['ptype'] != GU_U32:
            assert e['kind'] == 6 and e['ptype'] == 4, e
            e['ptype'] = GU_U32; n += 1
    return n


def convert_ship(rep):
    """4U m06a01d-s00 -> the GU KowareObj scheduler of slot SHIP_GU, its models and its scroll collision files"""
    n_se = len(hm.se_tracks(sdl.convert_4u(u4(SHIP_4U, T_SDL), drop_ctrl=lambda c, n: c == s4.EFFECT_CTRL,
                                           drop_keyless=True)))
    sd = s4.convert_kobj(SHIP_4U, SHIP_MID, n_se, se_area=(SHIP_AREA, SHIP_AREA))
    ns = sdl.parse(sd)
    fixed = scroll_group_u32(ns)
    objs = sdl.objects(ns)
    kobj = [tr for i, n, c, tr in objs if c == KOWARE_OBJ]
    assert len(kobj) == 1 and sdl.values(ns, kobj[0]['mType']) == [2], 'the ship is KowareObj mType 2'
    ids = [sdl.values(ns, e)[0] for e in ns['ents'] if e['name'] == 'Id' and e['times'] is not None]
    assert sorted(ids) == SHIP_ACTIONS, ids
    scroll = [(n, {k: sdl.values(ns, tr[k])[0] for k in ('Owner', 'Resource(rCollision)', 'SbcType', 'SbcGroup')})
              for i, n, c, tr in objs if c == SCROLL_SBC]
    owner = [i for i, n, c, tr in objs if n == 'm06a01d-s00' and c == s4.KOWARE_MODEL]
    assert len(scroll) == 3 and all(v['Owner'] == owner[0] for n, v in scroll), (scroll, owner)
    assert sorted(v['SbcType'] for n, v in scroll) == [17, 34, 256], scroll
    rot = [tr for i, n, c, tr in objs if i == owner[0]][0]['mRot']
    zs = [v[2] for v in sdl.values(ns, rot)]
    assert all(v[0] == 0 and v[1] == 0 for v in sdl.values(ns, rot)), 'the ship tilts about z only'
    sd = sdl.build(ns)
    ms, cs = hm.props_of(ns, rep)
    assert not rep.get('unresolved_resources'), rep.get('unresolved_resources')
    assert sorted(c[0].split('\\')[-1] for c in cs) == ['m06a01d-a-cam', 'm06a01d-a-g00-s00', 'm06a01d-a-w00-s00'], cs
    rep['ship'] = dict(slot=SHIP_GU, source=SHIP_4U, mid=SHIP_MID, actions=ids, scroll=scroll,
                       sbcgroup_type_fixed=fixed, tilt_deg=[round(min(zs) * 180 / math.pi, 2),
                                                            round(max(zs) * 180 / math.pi, 2)],
                       models=[m[0] for m in ms], collision=[(c[0], sbc.parse(c[2])['nB']) for c in cs],
                       objects=[(n, hex(c)) for i, n, c, tr in objs])
    return sd, ms, cs


def build_stage_arc(streams, rep):
    ver, ents = arcpack.read(gu_file('arc/stage/%sd/%sd.arc' % (G, G)))
    drop = set()
    gu_k = [(p, d) for p, t, d in ents if t == T_SDL and re.search(r'-k0\d$', p)]
    gu_cols = set()
    for p, d in gu_k:
        res = set(sdl.resource_paths(sdl.parse(d)))
        drop |= res
        gu_cols |= {x for x in res if '\\collision\\' in x}
    ents = [e for e in ents if not (e[1] == T_SDL and re.search(r'-k0\d$', e[0]))]
    assert not [e for e in ents if e[1] == T_SBC and e[0] in gu_cols]
    sd, models, cols = convert_ship(rep)
    tail = [(SHIP_GU, T_SDL, sd)]
    ents = [(p, t, streams if t == T_STQR else d) for p, t, d in ents]
    # the ground dust's colours: 4U's soil per area (GU's palette is the Fortress': black sand, the user 2026-12-20)
    soils = {a: s4.soil_4u('%sa%02dd' % (S4, a)) for a in range(N4)}
    ents = [(p, t, efl4u2gu.soil_palette(d, soils) if t == efl4u2gu.T_PEC else d) for p, t, d in ents]
    out, ndrop = hm.ordered(ents, drop, hm.models_textures(models), models, cols + tail)
    rep['stage_arc'] = dict(dropped_gu_kobj=[p for p, d in gu_k], dropped_gu_models=sorted(drop),
                            dropped_gu_textures=ndrop)
    return out


# ------------------------------------------------------------------ area streams
def build_streams(outroot, rep):
    """4U str_m06 area streams -> GU opus (m33d paths) + the stage STQR (GU m26's sequences: 0..3 = areas, 0x14 =
    rain): GU sequence id = 4U sequence id where 4U has it, levels = 4U dB + the median battle-theme delta (Heaven's
    Mount's build_streams); GU's sequence 3 (its area 3 stream, no 4U area) and 0x14 (no stream) stay GU's"""
    log = []
    med, _ = snd_bgm.levels(log)
    stq = open(os.path.join(STR4U, 'str_%s.stq' % S4), 'rb').read()
    ns4, q4 = hm.stq4u(stq)
    wavs = sorted(f[:-4] for f in os.listdir(os.path.join(STR4U, 'wav')) if f.endswith('.mca'))
    assert wavs == ['%s_a%02dd' % (S4, a) for a in range(N4)], wavs
    ver, ents = arcpack.read(gu_file('arc/stage/%sd/%sd.arc' % (G, G)))
    base = [d for p, t, d in ents if t == T_STQR][0]
    s = snd_bgm.stqr_parse(base)
    assert snd_bgm.stqr_build(s) == base, 'bgm_m26d.stqr does not rebuild byte-identically'
    names4 = []
    for i in range(ns4):
        o = struct.unpack_from('<I', stq, 0x18 + 36 * i)[0]
        names4.append(stq[o:stq.index(b'\0', o)].decode().split('\\')[-1])
    gu_streams = s['streams']
    streams, idx4 = [], {}
    for si, nm in enumerate(names4):
        if nm not in wavs:
            log.append('4U stream %d %s: no wav (not used by an area sequence)' % (si, nm)); continue
        path = 'sound\\bgm\\map\\m%02dd\\wav\\m%02d%sd' % (FOLDER, FOLDER, nm[3:-1])
        log.append(path)
        opus, n, ls, le, rms = snd_bgm.convert_track(open(os.path.join(STR4U, 'wav', nm + '.mca'), 'rb').read(), log)
        f = os.path.join(outroot, 'nativeNX', path.replace('\\', '/') + '.opus')
        os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, 'wb').write(opus)
        streams.append([path, len(opus), n, 2, snd_bgm.RATE, ls, le, snd_bgm.STREAM_HASH, 0])
        idx4[si] = len(streams) - 1
    seqs, kept = [], []
    for q in s['seqs']:
        q = bytearray(q)
        sid = struct.unpack_from('<I', q, 0)[0]
        gst = struct.unpack_from('<I', q, 92)[0]
        if sid in q4 and q4[sid][0] in idx4:
            struct.pack_into('<I', q, 92, idx4[q4[sid][0]])
            struct.pack_into('<f', q, 36, q4[sid][1] + med)
        elif gst == 0xFFFFFFFF:
            kept.append('%#x: no stream (GU)' % sid)
        else:                                        # GU's own stream (GU RomFS path), appended unchanged
            streams.append(list(gu_streams[gst]))
            struct.pack_into('<I', q, 92, len(streams) - 1)
            kept.append('%#x: GU %s' % (sid, gu_streams[gst][0]))
        seqs.append(bytes(q))
    s['streams'], s['seqs'] = streams, seqs
    out = snd_bgm.stqr_build(s)
    chk = snd_bgm.stqr_parse(out)
    assert [x[0] for x in chk['streams']] == [x[0] for x in streams]
    rep['streams'] = dict(log=log, kept_gu=kept, streams_4u=names4,
                          sequences=[(hex(struct.unpack_from('<I', q, 0)[0]), struct.unpack_from('<I', q, 92)[0],
                                      round(struct.unpack_from('<f', q, 36)[0], 2)) for q in seqs])
    return out


# ------------------------------------------------------------------ map_com
def collision_4u(area, kind):
    """4U m06aNNd collision of one kind; a missing shell -> the main file of its family"""
    for kk in (kind, kind.replace('-shell', '')):
        p = 'stage\\%sd\\%s\\collision\\%s-a-%s' % (S4, area, area, kk)
        if u4_has(p, T_SBC):
            return kk, u4(p, T_SBC)
    raise SystemExit('4U collision %s %s missing' % (area, kind))


def wholemap_4u():
    """4U m06 whole map (aMap06's records, Heaven's Mount's wholemap_4u layout): (W, [(x, z) offset per area],
    [per-area point (x, y, z), the u16 triple at +0x12])"""
    m = open(MEM4U, 'rb').read()
    u = lambda a: struct.unpack_from('<I', m, a - 0x100000)[0]
    recs, w = u(AMAP06_WMAP), u(AMAP06_WMAP + 4)
    return w, [struct.unpack_from('<2i', m, recs + 24 * a - 0x100000) for a in range(N4)], \
        [struct.unpack_from('<3h', m, recs + 24 * a + 0x12 - 0x100000) for a in range(N4)]


def wholemap_record(d):
    """GU whole-map records: 4U m06's offsets; supply rocket points (GU +12, stage4u2gu rocket_spots) = 4U's per-area
    points, all (0, 0, 0) = none (C: 4U's records; the Fortress' own areas 0 / 2 carry (0, 0, 0) too, S: GU reads
    0 as no point). No rocket spot is searched (Battlequarters did: its 4U arena has a supply box in 4U, G here)"""
    w, offs, pts = wholemap_4u()
    b = bytearray(d)
    assert struct.unpack_from('<I', b, 4)[0] == NGU and len(b) == 8 + 20 * NGU, len(b)
    for a in range(N4):
        struct.pack_into('<2i', b, 8 + 20 * a, *offs[a])
        struct.pack_into('<3h', b, 8 + 20 * a + 12, *pts[a])
    return bytes(b), 'whole-map offsets -> 4U m06 %s (W %d), supply rocket points -> 4U %s' % (offs, w, pts)


def kod_empty(d):
    ver, n = struct.unpack_from('<fI', d, 0)
    old = [struct.unpack_from('<4BH', d, 8 + 6 * i) for i in range(n)]
    m = open(MEM4U, 'rb').read()
    assert struct.unpack_from('<I', m, KOD_4U + 4 * A4 - 0x100000)[0] == 0, '4U has a stage-6 state table'
    return struct.pack('<fI', ver, 0), old


def camp_cam(d):
    """4U m06a00d-cam's fixed zones -> GU's camp camera (stage4u2gu convert_camp_cam, its 4U source set to m06's)"""
    keep = s4.CAMP_CAM_4U
    s4.CAMP_CAM_4U = CAMP_CAM_4U
    try:
        return s4.convert_camp_cam(d)
    finally:
        s4.CAMP_CAM_4U = keep


def dragonator_fup(d):
    ints, fl, vs = s4.fup_parse(d)
    assert len(vs) == 10 and [round(c) for c in vs[3]] == [380, 1080, -5500], vs[3]
    for i, a in enumerate((1, 2)):
        vs[3 + i] = list(DRAGONATOR_4U[a][0])
    return s4.fup_write(ints, fl, vs), 'Dragonator spears vec 3 / 4 -> 4U aMap06 area 1 / 2 %s (vec 5 / 6 unused)' % (
        [DRAGONATOR_4U[a][0] for a in (1, 2)],)


def dragonator_angles(d, area=1):
    ints, fl, vs = s4.fup_parse(d)
    assert fl == [0.0, 0.0], fl
    pitch, yaw = DRAGONATOR_4U[area][1]
    py = [round(math.degrees(pitch), 2), round(math.degrees(yaw), 2)]
    return s4.fup_write(ints, py, vs), 'spear sub-type %d (pitch, yaw) -> %s deg (4U area %d rot)' % (area, py, area)


GIMMICK_EDITS = {('shell\\st\\st003\\st003', T_FUP): dragonator_fup,
                 ('shell\\st\\st003\\st003_sh001', T_FUP): dragonator_angles}
# The area-2 spear (2026-12-10): the module (monsters/4u/gogmazios/module/stage_gimmick.c stage_spear_kind) spawns it as
# sub-type 2 on m33; its files here = sub-type 1's (GU's Fortress spear: effects, sounds, hits), sh002 with 4U's area-2
# rot. GU's own sub-type-2 files of m26's map_com are replaced (only this alias loads this map_com).
SPEAR2_FROM = {'shell\\st\\st003\\st003_%s002' % k: 'shell\\st\\st003\\st003_%s001' % k
               for k in ('ef', 'snd', 'hit', 'sh')}


def siege_models(ents, rows):
    """GU's ballista / Dragonator model paths <- 4U m06's own models; 4U's other gimmick models at their 4U paths"""
    out, done_tex = [], set()
    conv = {gp: s4.convert_prop(p4) for gp, p4 in SIEGE_MODELS.items()}
    extra = [(p4, s4.convert_prop(p4)) for p4 in EXTRA_MODELS]
    old_tex = set()
    for p, t, d in ents:
        if t == T_MRL and p in SIEGE_MODELS: old_tex |= set(s4.mrl_textures(d))
    keep_tex = set()
    for p, t, d in ents:
        if t == T_MRL and p not in SIEGE_MODELS: keep_tex |= set(s4.mrl_textures(d))
    for p, t, d in ents:
        if t == T_TEX and p in old_tex - keep_tex: continue
        if p in conv and t == T_MRL:
            pm, pr, pt, prow = conv[p]
            for tp in pt:
                if tp not in done_tex: out.append((tp, T_TEX, s4.convert_texture(tp))); done_tex.add(tp)
            out += [(p, T_MRL, pr), (p, T_MOD, pm)]
            rows.append((p, SIEGE_MODELS[p] + ' (4U model, %d textures)' % len(pt)))
            if p.endswith('gekiryusou'):             # the 4U gimmick models without a GU path, after GU's spear
                for p4, (em, er, et, erow) in extra:
                    for tp in et:
                        if tp not in done_tex: out.append((tp, T_TEX, s4.convert_texture(tp))); done_tex.add(tp)
                    out += [(p4, T_MRL, er), (p4, T_MOD, em)]
                    rows.append((p4, '4U model at its 4U path (for the module)'))
            continue
        if p in conv and t == T_MOD: continue
        out.append((p, t, d))
    assert all(sum(1 for p, t, d in out if p == gp and t == T_MOD) == 1 for gp in SIEGE_MODELS), 'siege models'
    return out


SIS_GONG_4U, SIS_NONE = 6, 11
IPS_KIND, IPS_AMMO_4U, IPS_GATHER_GU = 0x1e, 18, 0


def ammo_points(d):
    """test 2 (2026-12-10): no cannonballs, and a mining icon on each ship. 4U m06's cannonball point (one per ship,
    area 1 (-11, 411, 1135) / area 2 (9957, 350, 1209), item list = cannonball, GU 2115) has point kind (+0x1e) 18, a
    kind no other 4U or GU map uses (scan of 4U stages 1..24 and every GU map_com, C). GU reads the kind as the
    gather type: its gather start 0x3007c4 jumps by kind through a 32-entry table, kind 18 -> the mining case of kind 2
    (r7 = 2, 0x30089c, C) = a mining point with the mining prompt where 4U has its ammo pile. GU's own Fortress ammo
    piles (cannonballs, bolts) are kind 0 = gathering (m26 IPS, all 13 points, C). -> kind 0; icon 0 and flags 0 stay
    4U's (kind 0 / icon 0 / flags 0 is GU's most common point, 101 / 422 points, C). 4U's meaning of 18 itself not
    traced (its gather switch 0xb0fda4 has no case 18: G that 4U gathers it as a plain pile)."""
    n, secs = s4.ips_sections(d)
    areas = s4.ips_points(secs[0], n)
    assert s4.ips_pack_points(areas) == secs[0], 'IPS section 0 layout'
    out, k = [], 0
    for recs in areas:
        new = []
        for r in recs:
            if r[IPS_KIND] == IPS_AMMO_4U:
                r = r[:IPS_KIND] + bytes((IPS_GATHER_GU,)) + r[IPS_KIND + 1:]; k += 1
            new.append(r)
        out.append(new)
    assert k == 2, ('4U ammo points', k)
    return s4.ips_build(n, (s4.ips_pack_points(out), secs[1], secs[2])), k


def gong_points(d):
    """4U SIS kind 6 is the Hunting Gong switch (4U table 0xfb8ab8[6] = interaction 12 -> player action 144, C), but
    GU's kind 6 is the st008 cannon (spawner 0x50249c spawns for kinds 3 / 6, table 0x1629d0c[6] = kind 30, C): a
    GU cannon stood at the gong. -> kind 11 (255 in both tables, no spawn: no record, nothing built); the gong's
    prompt is the module's own record (monsters/4u/dahren_mohran em092_gong.c) at the same point."""
    s = sis.parse(d); n = 0
    for r in s['sec'][0]:
        if struct.unpack_from('<H', r, 16)[0] == SIS_GONG_4U:
            struct.pack_into('<H', r, 16, SIS_NONE); n += 1
    return sis.write(s), '; %d gong point(s) kind 6 -> 11 (no GU cannon)' % n if n else ''


SIS_BALLISTA = 3
BALLISTA_IDS_A2 = {1.0: 7.0, 3.0: 8.0}


def ballista_ids(d, area):
    """4U m06 numbers the ballistas of each area 1 and 3, GU numbers them across the stage (m26: 1..4 in area 1,
    5..8 in area 2). GU's mount lookup 0x2aa10c takes the nearest kind-8 record's id (+0x58) and the first ballista
    shell (0x5041a8, slots 0..7) whose +0x15a4 (spawn request +0x24) matches, with no area test (C): an area-2 hunter
    mounted area 1's shell and was put ~9700 units away (community report, 2026-12-18). Area 2's -> 7 / 8, ids no
    point of this stage uses (GU's range). The module's station table (em092_shell020.c) keys on kind and x / z."""
    if area != 2:
        return d, ''
    s = sis.parse(d); n = 0
    for r in s['sec'][0]:
        i = struct.unpack_from('<f', r, 0)[0]
        if struct.unpack_from('<H', r, 16)[0] == SIS_BALLISTA and i in BALLISTA_IDS_A2:
            struct.pack_into('<f', r, 0, BALLISTA_IDS_A2[i]); n += 1
    assert n == len(BALLISTA_IDS_A2), n
    return sis.write(s), '; ballista ids 1 / 3 -> 7 / 8 (unique on the stage, GU 0x2aa10c)'


def arrival_fallbacks():
    """{area: [SIS arrival records]} = 4U's arrival fallback written out as GU arrivals (2026-12-10).
    4U (C): the arrival getter 0x2efaa8(info, source, variant) takes an arrival whose source (record +0x11) is the
    area left (or 253) and whose variant (+0x10) matches; with none it returns the area's reference point and angle
    (object +0x6c / +0x7a = SIS +0x08 pos, u16 +0x16). m06: a01d's only arrival has source 1 and a02d has none, so a
    hunter coming from the camp lands on the reference point of area 1 / 2.
    GU (C): the hunter exit loop 0x50005c changes the area only when the target area has an arrival with source = the
    current area (*0x188ca48 +0x49) and the exit's variant (0x5001fc..0x500244); with 4U's SIS verbatim the camp exits
    led nowhere. So each exit (area a -> t, variant v) without such an arrival in t gets one at t's reference point and
    angle, i.e. where 4U puts the hunter (GU's own getter 0x50057c has the same reference-point fallback, +0x80 / +0x92).
    FORCED (2026-12-10 night): area changes 4U makes without an exit, (from, to, variant): Dah'ren's move to area 2
    takes the hunter along (slot 55 -> 0x6c6d24 -> 0x2b16ac(sGame, 2, 0): next area 2, variant 0, from any area, C);
    a02d has no arrival, so 4U lands it on a02's reference point (0x2efaa8). GU's change needs an arrival (source =
    the hunter's area, variant 0) in area 2: from the camp the camp exit's covers it, from area 1 this one
    (monsters/4u/dahren_mohran/module/em092_area.c makes the request)."""
    info = {a: sis.parse(u4('stage\\%sd\\%sa%02dd\\%sa%02dd-info' % (S4, S4, a, S4, a), T_SIS)) for a in range(N4)}
    add = {a: [] for a in range(N4)}
    exits = [(a, e[16], e[17]) for a, s in info.items() for e in s['sec'][1]]
    for a, v, t in exits + [(a, v, t) for a, t, v in FORCED]:
        have = [r for r in info[t]['sec'][2] + add[t] if r[16] == v and r[17] == a]
        if have: continue
        head = info[t]['head']
        r = bytearray(20)
        r[4:16] = head[0:12]                     # reference point
        r[16], r[17] = v, a                      # variant, source area
        r[18:20] = head[14:16]                   # u16 angle (SIS +0x16)
        add[t].append(r)
    return add


FORCED = [(1, 2, 0)]     # arrival_fallbacks: (from, to, variant) of 4U's forced area changes (Dah'ren's area 2)


def build_map_com(rep):
    ver, ents = arcpack.read(gu_file('loc/arc/stage/map_com/%s.arc' % G))
    g00, sis_d = {}, {}
    rows, out, dropped = [], [], []
    area_rx = '|'.join('%02d' % a for a in range(N4))
    gu_item = items_dunes_night.gu_item()
    arrivals = arrival_fallbacks()
    sub1 = {(p, t): d for p, t, d in ents if p in SPEAR2_FROM.values()}
    assert len(sub1) == 4 and len({p for p, t in sub1}) == 4, sorted(sub1)
    for p, t, d in ents:
        name = p.split('\\')[-1]
        m = re.match(r'%sa(%s)d-a-(.*)$' % (G, area_rx), name)
        if t == T_SBC and m:
            a4 = '%sa%sd' % (S4, m.group(1))
            src, d4 = collision_4u(a4, m.group(2))
            d = sbc.convert_4u(d4)
            s = sbc.parse(d)
            if m.group(2) == 'g00': g00[int(m.group(1))] = d
            rows.append((p, a4 + '-a-' + src, len(s['parts']), s['nA'], s['nB'], s['nC']))
        elif t == T_SIS and re.match(r'%sa(%s)d-info$' % (G, area_rx), name):
            a = name[4:6]
            d, walk = hm.exits_walkable(u4('stage\\%sd\\%sa%sd\\%sa%sd-info' % (S4, S4, a, S4, a), T_SIS))
            d, gong = gong_points(d)
            d, ids = ballista_ids(d, int(a))
            walk += gong + ids
            if arrivals[int(a)]:
                s = sis.parse(d)
                s['sec'][2] += arrivals[int(a)]
                d = sis.write(s)
                walk += '; + arrival(s) from area(s) %s at the reference point (4U fallback 0x2efaa8)' % (
                    [r[17] for r in arrivals[int(a)]],)
            sis_d[int(a)] = d
            rows.append((p, '%sa%sd-info (verbatim: same area numbers%s)' % (S4, a, walk)))
        elif (p, t) in ITEM_POPS and t == T_IPL:
            d, what = hm.gu_ipl(u4(ITEM_POPS[(p, t)], t), gu_item)
            rows.append((p, '%s: %s' % (ITEM_POPS[(p, t)], what)))
        elif (p, t) in ITEM_POPS:
            d, k = ammo_points(u4(ITEM_POPS[(p, t)], t))
            rows.append((p, ITEM_POPS[(p, t)] + ' (4U gather points: icon 0, no pile mesh; %d ammo point(s) kind %d -> '
                         'GU gathering %d, ammo_points)' % (k, IPS_AMMO_4U, IPS_GATHER_GU)))
        elif t == T_KOD:
            d, old = kod_empty(d)
            rows.append((p, 'kod %s -> empty (4U has no stage-6 state table)' % old))
        elif t == T_WMAP and p == 'stage\\%sd\\%sd' % (G, G):
            d, what = wholemap_record(d)
            rows.append((p, what))
        elif t == T_CAMX and p == s4.CAMP_CAM:
            d, what = camp_cam(d)
            rows.append((p, what))
        elif t == T_CAMX:
            dropped.append(p)
            continue
        elif t == T_PEL and re.match(r'effect\\pel\\st\\%s_[01]00$' % G, p):
            n = struct.unpack_from('<I', d, 16)[0]
            assert d[:16] == hm.PEL_EMPTY[:16], p
            d = hm.PEL_EMPTY
            rows.append((p, 'emptied (%d Fortress stage effects)' % n))
        elif t == T_PATROL:
            d, n = hm.empty_xfs_array(d)
            rows.append((p, 'area_patrol: %d GU patrol records removed' % n))
        elif (p, t) in GIMMICK_EDITS:
            d, what = GIMMICK_EDITS[(p, t)](d)
            rows.append((p, what))
        elif p in SPEAR2_FROM:
            d = sub1[(SPEAR2_FROM[p], t)]
            what = 'copy of %s' % SPEAR2_FROM[p]
            if t == T_FUP and p.endswith('_sh002'):
                d, what = dragonator_angles(d, 2)
                what = 'copy of %s, %s' % (SPEAR2_FROM[p], what)
            rows.append((p, what + ' (area-2 spear, stage_spear_kind)'))
        elif t == T_REL:
            a = int(p[-2:])
            d, what = s4.relation_for(g00[a], d)
            rows.append((p, '%sa%02dd floors: %s' % (S4, a, what)))
        out.append((p, t, d))
    out = siege_models(out, rows)
    rep['map_com'] = rows
    rep['map_com_dropped'] = dropped
    assert len([r for r in rows if r[0].endswith(('-g00', '-w00', '-g00-shell', '-w00-shell', '-cam'))]) == \
        5 * N4 + 1, rows                             # + the camp camera
    assert len(sis_d) == N4 and len([r for r in rows if r[0].startswith('relation')]) == 2, rows
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', default=paths.map_romfs('great_desert'))
    a = ap.parse_args()
    unpack_4u()
    s4.set_source(U4, S4)
    s4.VCOL_FLOOR = 0.15                             # Heaven's Mount's issue 7: 4U vertex RGB 0 -> not pure black
    s4.STAGE_LIGHTS = True                           # 4U's hemisphere light -> GU AmbientLight (Heaven's Mount)
    rep = {}
    sdir = os.path.join(a.out, 'nativeNX', 'arc', 'stage', 'm%02dd' % FOLDER)
    os.makedirs(sdir, exist_ok=True)
    for k in AREAS:
        ents = build_area(k, rep)
        open(os.path.join(sdir, 'a%02d.arc' % k), 'wb').write(arcpack.build(ents))
        r = rep['a%02d' % k]
        print('built a%02d.arc: %d entries (%s); sets %s; filter %s; alpha %s' % (
            k, len(ents), r['sound']['what'], {s: v['source'] for s, v in r['sets'].items()},
            {x: r['filter'][x] for x in ('corrector', 'mhfilter') if r['filter'][x]}, r['alpha_fixed']), flush=True)
        print('   SE: GU request ids dropped %s, 4U-only ids %s' % (r['sound']['gu_request_ids_dropped'],
                                                                   r['sound']['request_ids_4u_only']))
    stqr = build_streams(a.out, rep)
    ents = build_stage_arc(stqr, rep)
    open(os.path.join(sdir, 'm%02dd.arc' % FOLDER), 'wb').write(arcpack.build(ents))
    sh_ = rep['ship']
    print('built m%02dd.arc: %d entries; ship %s <- %s mId %d actions %s, tilt %s deg, scroll %s, SbcGroup type '
          'fixed %d; dropped GU kobj %s' % (FOLDER, len(ents), sh_['slot'], sh_['source'], sh_['mid'], sh_['actions'],
                                             sh_['tilt_deg'], [(n, v['SbcType']) for n, v in sh_['scroll']],
                                             sh_['sbcgroup_type_fixed'], rep['stage_arc']['dropped_gu_kobj']))
    print('stream sequences (id, stream, dB):', rep['streams']['sequences'], 'kept GU:', rep['streams']['kept_gu'])
    mp = os.path.join(a.out, 'nativeNX', 'loc', 'arc', 'stage', 'map_com', 'm%02d.arc' % FOLDER)
    os.makedirs(os.path.dirname(mp), exist_ok=True)
    ents = build_map_com(rep)
    open(mp, 'wb').write(arcpack.build(ents))
    print('built map_com m%02d.arc: %d entries (dropped GU cameras %s)' % (FOLDER, len(ents), rep['map_com_dropped']))
    for row in rep['map_com']: print('  ', *row)
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    json.dump(rep, open(REPORT, 'w', encoding='utf-8'), indent=1, default=str)
    print('report:', os.path.relpath(REPORT, ROOT))


if __name__ == '__main__':
    main()
