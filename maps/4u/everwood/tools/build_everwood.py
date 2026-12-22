"""build_everwood.py : Everwood (4U stage 13, m13) for MHGU, as an alias of GU stage 24 (the Ruined Pinnacle, 10
areas; Heaven's Mount's host too: each map has its own folder, the quest decides), loaded from folder m35.

  build_everwood.py [--out DIR] [--map NAME]   write (default NAME = everwood, DIR = maps/NAME/romfs; the chain =
                                         maps/NAME/package.toml chain_4u, default BUILD_QUEST 1001)
                                         DIR/nativeNX/arc/stage/m35d/{m35d,a00..a09}.arc
                                         DIR/nativeNX/loc/arc/stage/map_com/m35.arc
                                         DIR/nativeNX/sound/bgm/map/m35d/wav/m35aNNd.opus (4U str_m13 streams)
                                         DIR/nativeNX/sound/bgm/map/m35d/wav/m35cmpd.opus (4U bgm_map_13)
                                         DIR/nativeNX/sound/bgm/battle/wav/bgm_stage_m35.opus (4U bgm_stage_13)
                                       report: dump/converted/everwood/everwood_report.json
  build_everwood.py chains               print the 4U chains of every fixed stage-13 quest (no files)

4U Everwood is no fixed map (notes/plan.md, all C): 13 area pieces m13a00 (camp) .. m13a12; each quest names a
chain of up to 5 pieces after the camp (its record +0xF3: entries {kind, piece, gate in, gate out}; kind 2 = the
last area, kind 1 = then piece 9), so the same piece is a different area number in another quest, and its gathering
set (m13d_A .. _H / _X / _tuto1 / _tuto2, record byte 1). CHAINS holds the 13 fixed quests' chains.

GU loads one fixed stage layout per folder. This build makes the chain of one quest (BUILD_QUEST, 4U m01001: the only
stage-13 quest whose monster is ported, Apex Seregios) into GU areas 0..4 = camp + its 4 pieces in chain order (4U's
own area numbering for that quest, C: 0x69dbf0 maps area k to the piece of chain entry k); GU areas 5..9 keep the
Ruined Pinnacle's files and no exit leads there (S: unreachable, as Heaven's Mount's area 9). Another chain = another
folder (one map package or variant each; notes/plan.md "Other chains").

  area arcs a00..a04 (GU m24 aNN.arc as the base):
    - main model m24aNNd <- 4U m13aPPd of the chain's piece PP, without the mesh groups 4U hides for the chain's
      gates (gate_hidden: 4U 0x6582d8, C for the ids; S that the model groups follow the collision parts)
    - set schedulers: 4U's -a0N sets of the piece take the GU slots -a00.. (Heaven's Mount's rule; -col / -e0N run
      the "Effect" controller GU lacks: not shipped)
    - filter -f: GU's structure without its props, 4U light / fog values of the piece's -f (hm.filter_4u_only);
      the pieces' -f01..-f03 are not used (G: their trigger is not traced; notes/plan.md open)
    - area SE: 4U m13aPPd bank, request, waves and call (tools/snd_area.py) replace GU's
  a05..a09: GU m24 aNN.arc unchanged.
  stage arc m35d.arc (GU m24d.arc): the Ruined Pinnacle's 5 KowareObj schedulers dropped with their models (they
    stand in GU areas 3 / 4 / 7: inside our pieces); the chain's 4U KowareObj (the breakable rocks, kobj_plan: 4U's
    stage-13 state table A 0xfcf460 lists pieces 8 (mId 1..8), 11 (1..7) and 12 (1), C) from the pieces' m13aPPqr
    arcs: slots k01..k04 of their area, piece 12's k00 -> k01, piece 11's k05..k07 in the host's files of area 10..
    ([stage] kobj_extra, created by the core); "Effect" controller dropped (the 4U break dust: not shipped, the earlier
    maps' rule), mKowareSeReqArea piece -> area. Area stream STQR bgm_m24d <- 4U str_m13 (sequence = area -> the chain
    piece's stream), the quest-start jingle <- 4U bgm_map_13, the map's battle STQR (4U bgm_stage_13).
  map_com m35.arc (GU m24.arc): collision (5 kinds x 5 areas; a missing 4U shell -> its main file) without the parts
    4U switches off for the chain's gates (gate_hidden, C); area info SIS of each piece rewritten for the chain
    (sis_for_chain: exit / arrival of gate out -> next area, of gate in -> previous area, the other gates' records
    dropped: their walls stay up; GU's variant 0); item pops: 4U m13d_<set> points of the chain's pieces in chain
    order, the set's item lists in GU item IDs for Low / High / G (one set per fixed quest in 4U, C); stage effect
    lists emptied; kowareObjData = one row per KowareObj of the chain (build_kod; the collision keeps their parts
    2 * mId - 1 / 2 * mId, GU's KowareObj swaps them); relation tables of areas 1..4 regenerated from
    the 4U floors; point_pos of areas 1..4 from the chain links, way_point / area_patrol emptied, the per-area camera
    XFS of areas 0..4 removed (Heaven's Mount's rules); monster routes: package.toml [routes] (routes_everwood).
Kept GU: areas 5..9, the stage SE, pec_m24d, snd_fs_ase24, setItemData, stage shells, whole-map offsets (G: 4U places
its pieces on no whole map: its m13d_ID is a START / GOAL picture, notes/plan.md), area_select\\_map24.
"""
import argparse, json, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)                          # maps/4u/everwood
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(PKG)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                                         # noqa: E402
sys.path.insert(0, paths.GU_PY)
import arcpack, efl4u2gu, sbc, sdl, sis, snd_area, snd_bgm   # noqa: E402
import stage4u2gu as s4                              # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'maps', '4u', 'heavens_mount', 'tools'))
import build_heavens_mount as hm                     # noqa: E402  (generic stage-alias helpers)
import items_everwood                                # noqa: E402  (4U -> GU items, the earlier maps' substitutes)

A4, S4 = 13, 'm13'                                   # 4U stage
N_PIECES = 13                                        # 4U m13a00 .. m13a12 (SIS m13a00d-info .. m13a12d-info, C)
U4 = os.path.join(ROOT, 'dump', '4u', 'm13_unpacked')      # 4U arcs unpacked (done here when missing)
SRC4U = os.path.join(ROOT, 'dump', '4u', 'romfs', 'loc', 'data')
QR4U = os.path.join(ROOT, 'dump', '4u', 'romfs', 'data')   # m13aNNqr.arc: the pieces' collision (C)
U4_ARCS = [(SRC4U, S4)] + [(SRC4U, '%sa%02d' % (S4, a)) for a in range(N_PIECES)] + \
          [(QR4U, '%sa%02dqr' % (S4, a)) for a in range(1, N_PIECES)]
STR4U = os.path.join(ROOT, 'dump', '4u', 'romfs', 'sound', 'bgm', 'str_map', S4)
STAGE4U = os.path.join(ROOT, 'dump', '4u', 'romfs', 'sound', 'bgm', 'stage', 'wav')
JINGLE4U = os.path.join(STAGE4U, 'bgm_map_13.mca')
T_STQ4U = 0x3a6a5a4d
# The map package built: everwood (4U m01001's chain) or another chain's own package (--map NAME, e.g.
# everwood_kirin = 4U m01010's chain): its package.toml gives folder, links, routes and `chain_4u` (the 4U quest whose
# chain it builds; default BUILD_QUEST). GU loads one layout per stage folder, so each chain is its own package
# (notes/plan.md 6). Read from argv here because the chain decides the module's tables below.
MAP = sys.argv[sys.argv.index('--map') + 1] if '--map' in sys.argv[:-1] else 'everwood'
REPORT = os.path.join(ROOT, 'dump', 'converted', 'everwood',
                      'everwood_report.json' if MAP == 'everwood' else '%s_report.json' % MAP)
PKGT = paths.package_toml(MAP)
STAGE, FOLDER = PKGT['gu_stage'], PKGT['folder']     # 24, 35
NGU = 10                                             # GU 0x162bbe8[24]
G = 'm%02d' % STAGE
T_MOD, T_MRL, T_SDL = s4.T_MOD, s4.T_MRL, s4.T_SDL
T_SBC, T_SIS, T_STQR, T_WMAP, T_REL = s4.T_SBC, s4.T_SIS, s4.T_STQR, s4.T_WMAP, s4.T_REL
T_IPS, T_IPL, T_KOD, T_CAMX, T_PEL, T_PATROL = hm.T_IPS, hm.T_IPL, hm.T_KOD, hm.T_CAMX, hm.T_PEL, hm.T_PATROL
T_PP, T_WP = hm.T_PP, hm.T_WP
MEM4U = hm.MEM4U
KOD_4U = hm.KOD_4U
UBASEMODEL, GRASS2, BILLBOARD = hm.UBASEMODEL, hm.GRASS2, hm.BILLBOARD

# The 13 fixed stage-13 quests (4U quest-start switch 0x69b80c / 0x69b9a0, records from the literal pool 0x69c40c ..
# 0x69c44c, 0x107 B each, C): 4U quest -> (gathering set, [(kind, piece, gate in, gate out)]). Record +0xF3 = the
# chain (copied to session +0xE1CF, read by 0x6c2130 into entries 1..5 after the camp's {0, 0, 0xff, 1}); record
# byte 1 = the gathering index into the suffix table 0xfb8a48 (0x6b589c: the record's byte for every fixed quest,
# 0x6ac550 true for all 13). kind 2 = the last area; kind 1 = then piece 9 (0x6c2130: next entry {0, 9, 1, 0xff}).
CHAINS = {
    714: ('C', [(0, 2, 2, 3), (0, 12, 2, 8), (0, 6, 8, 2), (2, 11, 3, 1)]),
    906: ('C', [(0, 11, 8, 1), (0, 3, 5, 1), (0, 12, 5, 7), (2, 5, 7, 6)]),
    1001: ('C', [(0, 4, 8, 6), (0, 12, 6, 1), (0, 2, 6, 4), (2, 11, 5, 8)]),
    1010: ('C', [(0, 7, 4, 6), (0, 2, 2, 8), (0, 4, 7, 2), (2, 5, 1, 6)]),
    1015: ('X', [(0, 8, 4, 8), (0, 6, 5, 7), (0, 11, 7, 2), (2, 4, 5, 1)]),
    1021: ('X', [(0, 4, 4, 8), (0, 11, 5, 1), (0, 12, 8, 5), (2, 11, 8, 1)]),
    1024: ('X', [(0, 11, 1, 6), (0, 7, 3, 7), (0, 12, 8, 1), (2, 8, 2, 6)]),
    1250: ('tuto1', [(0, 1, 1, 6), (0, 6, 1, 8), (0, 4, 2, 4), (1, 5, 1, 4)]),
    1251: ('tuto2', [(0, 1, 4, 1), (0, 4, 2, 7), (0, 2, 1, 8), (0, 5, 3, 8), (1, 10, 6, 4)]),
    1350: ('A', [(0, 6, 1, 8), (0, 3, 6, 1), (0, 1, 5, 1), (2, 5, 5, 7)]),
    1450: ('A', [(0, 6, 8, 3), (1, 4, 6, 7)]),
    1550: ('A', [(0, 4, 2, 8), (0, 3, 6, 1), (0, 6, 1, 8), (2, 5, 5, 7)]),
    1650: ('A', [(0, 5, 1, 5), (0, 2, 1, 8), (0, 4, 2, 8), (2, 3, 2, 5)]),
}
BUILD_QUEST = PKGT.get('chain_4u', 1001)             # 4U m01001 "Death of a Thousand Cuts" (Apex Seregios) for
                                                     # everwood; 1010 for everwood_kirin (Oroshi Kirin)
CHAIN_REC = {714: 0xfc85f0, 906: 0xfc86f8, 1001: 0xfc8800, 1010: 0xfc8908, 1015: 0xfc8a10, 1021: 0xfc8b18,
             1024: 0xfc8c20, 1250: 0xfc7fc0, 1251: 0xfc80c8, 1350: 0xfc82d8, 1450: 0xfc81d0, 1550: 0xfc83e0,
             1650: 0xfc84e8}
SUFFIX = ('A', 'B', 'C', 'C', 'D', 'E', 'F', 'F', 'G', 'G', 'H', 'X', 'tuto1', 'tuto2')   # 0xfb8a48 (C)

# Gate walls (4U 0x6582d8, called per area with the chain entry's gates, C): a gate's side = SIDE[gate - 1] (byte
# table 0xfbf00a); r7 = the gate bits (gate in; gate out unless the entry is kind 2), r6 = the side bits (+ bit 1
# when gate out lies on another side than gate in). Every id 51..99 is switched off (0x6c675c(obj, area, id, 0):
# the area's collision objects +0x458 / +0x554, 0x177c5c), then on: 51 + side for each r6 bit, 61 (side 0) / 62, 63,
# 64 (side 1) / 65 (side 2) / 66 (side 3) where the tested r6 bits are clear, and per gate g 91 + g - 1 if used,
# else 81 + g - 1 (the wall across an unused gate). The pieces' w00 parts and model mesh groups carry these ids
# (81..88 at the gates' exits, C: bboxes; a11 also 91..98).
SIDE = (0, 0, 1, 1, 2, 2, 3, 3)


def chain_record(q):
    """(gathering suffix, [(kind, piece, in, out)]) read again from 4U's record of quest q (CHAINS is checked
    against it)"""
    m = open(MEM4U, 'rb').read()
    r = m[CHAIN_REC[q] - 0x100000:CHAIN_REC[q] - 0x100000 + 0x107]
    ents = []
    for i in range(5):
        e = tuple(r[0xF3 + 4 * i:0xF7 + 4 * i])
        if e[1] == 0: break
        ents.append(e)
    return SUFFIX[r[1]], ents


def gate_hidden(entry):
    """the ids (collision parts / mesh groups 51..99) 4U switches off in an area of chain entry `entry`"""
    kind, piece, gin, gout = entry
    r6 = r7 = 0
    for i, g in enumerate((gin, gout)):
        if g in (0, 0xff): continue
        s = SIDE[g - 1] if g - 1 < 8 else 0
        if i:
            if not r6 & (1 << s): r6 |= 2
            if kind == 2:
                r6 |= 1 << s
                continue
        r7 |= 1 << (g - 1)
        r6 |= 1 << s
    on = set()
    for s in range(4):
        if not r6 & (1 << s): continue
        on.add(51 + s)
        if s == 0 and not r6 & 2: on.add(61)
        if s == 1:
            on |= {i for i, b in ((62, 1), (63, 4), (64, 8)) if not r6 & b}
        if s in (2, 3) and not r6 & 2: on.add(63 + s)
    for g in range(8):
        on.add((91 if r7 >> g & 1 else 81) + g)
    return set(range(51, 100)) - on


def chain_areas(q=None):
    """[(GU area, entry)] of quest q's chain: area 0 = the camp {0, 0, 0xff, 1}, then the entries"""
    suffix, ents = CHAINS[q or BUILD_QUEST]
    return [(0, (0, 0, 0xff, 1))] + list(enumerate(ents, 1))


AREAS = dict(chain_areas())                          # GU area -> chain entry (piece = entry[1])
NA = len(AREAS)
assert NA <= NGU

# KowareObj (the breakable rocks, notes/plan.md 5): 4U keeps each piece's breakables in its collision arc
# m13aPPqr.arc (scheduler + models, C): piece 11 k01..k07 (mId 1..7), piece 12 k00 (mId 1: the pillar k01m00 / its
# fallen form k01m01); piece 8 has 8 (mId 1..8; no chain built here holds it). 4U's state table A for stage 13
# (0xfcf4c4[13] -> 0xfcf460) lists exactly (8, 1..8), (11, 1..7), (12, 1) (C, kod_4u). The piece collision carries
# their parts 2 * mId - 1 (intact) / 2 * mId (broken), which GU's KowareObj swaps itself (0x513e2c) as 4U does.
# GU slots: 0x4fe9c0 makes k01..k04 per area (C, module/stage_alias.c): 4U's k01..k04 keep their slot, piece 12's k00
# takes k01 (dunes_night's a10 k00 -> k01); piece 11's k05..k07 go to the host's KowareObj files of area 10.. (file
# IDs 0x4fe9c0 never asks: stage 24 has 10 areas), which the core creates for their area ([stage] kobj_extra,
# stage_alias.c stage_kobj_more_c; asserted against package.toml).
KOBJ_4U = {8: [(k, k) for k in range(1, 9)], 11: [(k, k) for k in range(1, 8)], 12: [(0, 1)]}   # piece -> [(4U k, mId)]
KOBJ_FILE_AREA0 = NGU                                # first host file area 0x4fe9c0 never asks (GU 0x162bbe8[24] = 10)


def kobj_plan():
    """[(GU scheduler path, 4U scheduler path, mId, GU area, piece, extra)] for the chain; extra = (file area, file k)
    for a KowareObj past k04 (else None)"""
    out, n_extra = [], 0
    for k in range(1, NA):
        piece = AREAS[k][1]
        for k4, mid in KOBJ_4U.get(piece, []):
            p4 = 'stage\\%sd\\%sa%02dd\\sdl\\%sa%02dd-k%02d' % (S4, S4, piece, S4, piece, k4)
            slot = max(k4, 1)
            if slot <= 4:
                ga, gk, extra = k, slot, None
            else:
                ga, gk = KOBJ_FILE_AREA0 + n_extra // 4, n_extra % 4 + 1
                extra = (ga, gk)
                n_extra += 1
            gp = 'stage\\%sd\\%sa%02dd\\sdl\\%sa%02dd-k%02d' % (G, G, ga, G, ga, gk)
            out.append((gp, p4, mid, k, piece, extra))
    assert KOBJ_FILE_AREA0 * 4 + n_extra <= 52, ('more KowareObj files than the stage has', n_extra)
    return out


def check_kobj_plan():
    """package.toml [stage] kobj_extra / hold_kobj_areas = this chain's KowareObj plan"""
    plan = kobj_plan()
    st = PKGT['stage']
    want = [[k, e[0], e[1]] for gp, p4, mid, k, piece, e in plan if e]
    assert st.get('kobj_extra', []) == want, ('package.toml [stage] kobj_extra', st.get('kobj_extra'), want)
    held = sorted({k for gp, p4, mid, k, piece, e in plan})
    assert st.get('hold_kobj_areas', []) == held, ('package.toml [stage] hold_kobj_areas', st.get('hold_kobj_areas'),
                                                   held)
    return plan


def piece_name(k):
    return '%sa%02dd' % (S4, AREAS[k][1])


def unpack_4u():
    """4U arcs -> U4/<arc>/<path>.<type> (the arcpack unpack layout read by stage4u2gu.u4_find); under a lock: the
    three Everwood maps share U4 and build in parallel"""
    with paths.lock('m13_unpacked'):
        missing = [a for d, a in U4_ARCS if not os.path.exists(os.path.join(d, a + '.arc'))]
        if missing or not os.path.exists(JINGLE4U):
            import subprocess
            subprocess.run([sys.executable, '-I', '-B', os.path.join(ROOT, 'tools', 'ctr.py'), 'x', paths.ROM_4U,
                            r'^/(loc/data/m13|data/m13a\d\dqr|sound/bgm/str_map/m13/|sound/bgm/stage/wav/bgm_(map|stage)_13\.)',
                            os.path.join(ROOT, 'dump', '4u', 'romfs')], check=True)
        for d, a in U4_ARCS:
            out = os.path.join(U4, a)
            if os.path.exists(os.path.join(out, '_order.txt')): continue
            ver, ents = arcpack.read(open(os.path.join(d, a + '.arc'), 'rb').read())
            order = []
            for path, th, data in ents:
                rel = path.replace('\\', '/') + '.%08x' % th
                os.makedirs(os.path.dirname(os.path.join(out, rel)), exist_ok=True)
                open(os.path.join(out, rel), 'wb').write(data)
                order.append(rel)
            open(os.path.join(out, '_order.txt'), 'w', encoding='utf-8').write(''.join(r + '\n' for r in order))


u4, u4_has = hm.u4, hm.u4_has


def set_names(a4):
    """the piece's set schedulers -a0N (4U order)"""
    out = []
    for n in range(10):
        if u4_has('stage\\%sd\\%s\\sdl\\%s-a%02d' % (S4, a4, a4, n), T_SDL): out.append('a%02d' % n)
    return out


def area_sound(k, ents, log):
    p = AREAS[k][1]
    new = snd_area.convert_area(k, 'a%02d' % p, True, log, u4=U4, s4=S4, sg=G)
    mine = ('sound\\se\\map\\%sd\\%sa%02dd\\' % (G, G, k), 'sound\\call\\map\\%sd\\%sa%02dd' % (G, G, k))
    gone = [e for e in ents if e[1] in hm.T_SOUND and e[0].startswith(mine)]
    return [e for e in ents if e not in gone] + new, '%d GU entries -> %d (4U %s)' % (len(gone), len(new),
                                                                                       piece_name(k))


def build_area(k, rep):
    g, a4 = '%sa%02dd' % (G, k), piece_name(k)
    ver, ents = arcpack.read(hm.gu_file('arc/stage/%sd/a%02d.arc' % (G, k)))
    main4 = 'stage\\%sd\\%s\\%s' % (S4, a4, a4)
    gmain = 'stage\\%sd\\%s\\%s' % (G, g, g)
    d4, mrl4 = u4(main4, T_MOD), u4(main4, T_MRL)
    hide = gate_hidden(AREAS[k]) if k else set()
    gmod, mats = s4.convert_models([(d4, '')], drop_groups=hide, solid_alpha=s4.alpha_tested_4u(mrl4))
    s4.check_model(gmod, [d4], drop_groups=hide)
    gmrl, texs, rows = s4.build_mrl(mats, {0: mrl4})
    models = [(gmain, gmrl, gmod, texs)]
    r = rep['a%02d' % k] = dict(model=gmain, source=main4, chain_entry=AREAS[k], meshes=len(mats),
                                materials=len(rows), hidden_groups=sorted(hide & set(range(51, 100))))
    drop = {gmain}
    gsets = [(p, d) for p, t, d in ents if t == T_SDL and re.search(r'-a0\d$', p)]
    for p, d in gsets:
        drop |= set(sdl.resource_paths(sdl.parse(d)))
    ents = [e for e in ents if not (e[1] == T_SDL and re.search(r'-a0\d$', e[0]))]
    tail = []
    r['sets'] = {}
    for slot, n4 in enumerate(set_names(a4)):
        ns = sdl.parse(sdl.convert_4u(u4('stage\\%sd\\%s\\sdl\\%s-%s' % (S4, a4, a4, n4), T_SDL),
                                      drop_ctrl=s4.sdl_drop_ctrl, drop_keyless=True))
        hm.camcheck_drawmode(ns)
        ms, cols = hm.props_of(ns, r)
        assert not cols, (a4, n4, 'a set scheduler with collision', cols)
        models += ms
        tail.append(('stage\\%sd\\%s\\sdl\\%s-a%02d' % (G, g, g, slot), T_SDL, sdl.build(ns)))
        r['sets']['a%02d' % slot] = dict(source=n4, objects=len(sdl.objects(ns)), props=[m[0] for m in ms])
    r['dropped_gu_sets'] = [p for p, d in gsets]
    fpath = 'stage\\%sd\\%s\\sdl\\%s-f' % (G, g, g)
    k_f = [i for i, e in enumerate(ents) if e[0] == fpath and e[1] == T_SDL][0]
    fs = sdl.parse(ents[k_f][2])
    props = set(sdl.resource_paths(fs))
    gone = sdl.remove_objects(fs, lambda c, n: c in (UBASEMODEL, GRASS2, BILLBOARD))
    drop |= props - set(sdl.resource_paths(fs))
    f4 = u4('stage\\%sd\\%s\\sdl\\%s-f' % (S4, a4, a4), T_SDL)
    fd, done = s4.port_filter(sdl.build(fs), f4)
    fd, own = hm.filter_4u_only(fd, f4)
    ents[k_f] = (fpath, T_SDL, fd)
    r['filter'] = dict(dropped_objects=gone, ported=len(done), lights_4u_only=own, source='-f')
    ents, r['sound'] = area_sound(k, ents, r.setdefault('sound_log', []))
    out, ndrop = hm.ordered(ents, drop, hm.models_textures(models), models, tail)
    r['dropped_gu'] = dict(models=len(drop), textures=ndrop)
    return out


def kobj_se_area(sd, piece, k):
    """the SoundControl's mKowareSeReqArea tracks (the break sound's area bank) 4U piece -> GU area k: 4U holds the
    piece number there (11 / 12, C), GU's own m24 KowareObj their area (3 / 4 / 7, C); convert_kobj rewrites only
    mSdlSeReqArea, which these schedulers lack"""
    s = sdl.parse(sd)
    ctrl, n = None, 0
    for e in s['ents']:
        if e['kind'] == 3: ctrl = e['x']
        elif e['kind'] in (1, 2, 4): ctrl = None
        elif ctrl == s4.SOUND_CTRL and e['name'] == 'mKowareSeReqArea' and e['times'] is not None:
            assert sdl.values(s, e) == [piece] * len(e['times']), (piece, sdl.values(s, e))
            sdl.set_values(s, e, [k] * len(e['times'])); n += 1
    assert n, ('no mKowareSeReqArea track', piece, k)
    return sdl.build(s)


def build_stage_arc(streams, rep):
    ver, ents = arcpack.read(hm.gu_file('arc/stage/%sd/%sd.arc' % (G, G)))
    drop = set()
    gu_k = [(p, d) for p, t, d in ents if t == T_SDL and re.search(r'-k0\d$', p)]
    for p, d in gu_k:
        drop |= set(sdl.resource_paths(sdl.parse(d)))
    ents = [e for e in ents if not (e[1] == T_SDL and re.search(r'-k0\d$', e[0]))]
    # the chain's 4U KowareObj (kobj_plan; dunes_night's / Heaven's Mount's route: convert_kobj drops the "Effect"
    # controller GU lacks, kowareModel Draw 1; their models converted at their 4U paths, once each: piece 11 stands
    # twice in m01021's chain)
    models, tail, rows = [], [], []
    for gp, p4, mid, k, piece, extra in check_kobj_plan():
        sd = kobj_se_area(s4.convert_kobj(p4, mid, 0), piece, k)
        ns = sdl.parse(sd)
        ms, cs = hm.props_of(ns, rep)
        assert not cs, (p4, 'a KowareObj scheduler with collision', cs)
        models += [m for m in ms if m[0] not in [x[0] for x in models]]
        tail.append((gp, T_SDL, sd))
        rows.append((gp, p4, 'area %d mId %d%s' % (k, mid, ' (kobj_extra file area %d k%02d)' % extra if extra else ''),
                     [m[0] for m in ms], [(n, hex(c)) for i, n, c, tr in sdl.objects(ns)]))
    assert not rep.get('unresolved_resources'), rep['unresolved_resources']
    ents = [(p, t, streams if t == T_STQR else d) for p, t, d in ents]
    # the ground dust's colours: 4U's soil of each piece (the host map's palette is another ground's)
    soils = {k: s4.soil_4u(piece_name(k)) for k in range(NA)}
    ents = [(p, t, efl4u2gu.soil_palette(d, soils) if t == efl4u2gu.T_PEC else d) for p, t, d in ents]
    out, ndrop = hm.ordered(ents, drop, hm.models_textures(models), models, tail)
    rep['stage_arc'] = dict(kobj=rows, dropped_gu_kobj=[p for p, d in gu_k], dropped_gu_models=sorted(drop),
                            dropped_gu_textures=ndrop)
    return out


def collision_4u(a4, kind):
    """4U m13aPPd collision of one kind; a missing shell -> the main file of its family"""
    for kk in (kind, kind.replace('-shell', '')):
        p = 'stage\\%sd\\%s\\collision\\%s-a-%s' % (S4, a4, a4, kk)
        if u4_has(p, T_SBC):
            return kk, u4(p, T_SBC)
    raise SystemExit('4U collision %s %s missing' % (a4, kind))


def sis_for_chain(k):
    """the piece's 4U area info with its gates linked for the chain: exit / arrival records of gate out -> area
    k + 1 (none for the last area: 4U keeps its wall up, kind 2), of gate in -> area k - 1; other gates' records
    dropped; variant 0 (GU's: every m24 record); +00 = 0.0 on every kept record (GU's walking exit). The camp: its
    exit (4U variant 1, area 1) and arrivals (quest start 255, from area 1) kept with variant 0. Points and spheres
    verbatim (4U kinds 7 / 2311 / 8 in pieces 7 / 9 / 12: G). The camp's points: 4U m13a00d-info has one point, kind
    0 (record kind 7 via 4U's table 0xfb8ab8, C), and no kind 1 / 2 (the supply-box points of every other 4U and GU
    camp, S: an arena has kind 1 only); 4U's only SIS-record maker 0x5b9908 adds none for stage 13 (C), so no box
    point is added (2026-12-14)"""
    a4 = piece_name(k)
    s = sis.parse(u4('stage\\%sd\\%s\\%s-info' % (S4, a4, a4), T_SIS))
    kind, piece, gin, gout = AREAS[k]
    last = k == NA - 1
    to = {} if k == 0 else {gin: k - 1}
    if k and not last: to[gout] = k + 1
    for sec in (1, 2):
        keep = []
        for r in s['sec'][sec]:
            if k == 0:
                if sec == 2 and r[17] == 0xff:
                    keep.append(r); r[16] = 0; struct.pack_into('<f', r, 0, 0.0); continue
                assert r[17] == 1, (a4, sec, r[16], r[17])
                if NA > 1: r[16] = 0; struct.pack_into('<f', r, 0, 0.0); keep.append(r)
                continue
            assert r[17] == 253, (a4, sec, r[16], r[17])
            if r[16] in to:
                r[17], r[16] = to[r[16]], 0
                struct.pack_into('<f', r, 0, 0.0)
                keep.append(r)
        s['sec'][sec] = keep
    # +00 = 0.0 on every kept exit / arrival (Heaven's Mount's exits_walkable rule, issue 7): 4U m13 holds its gate
    # number there as f32 (1.0 .. 8.0, C); GU writes 0.0 on 463 of 478 exits and on every arrival, 1.0 only on exits
    # taken while climbing (S), so a 1.0 .. 8.0 exit was no walking exit and the camp could not be left (user test
    # 2026-12-14, quests 11154 / 11155)
    assert all(struct.unpack_from('<f', r, 0)[0] == 0.0 for sec in (1, 2) for r in s['sec'][sec]), (a4, 'exit +00')
    want = sorted(to.values()) if k else ([1] if NA > 1 else [])
    assert sorted(r[17] for r in s['sec'][1]) == want, (a4, [r[17] for r in s['sec'][1]], want)
    return sis.write(s), 'gates %s -> areas %s' % (sorted(to), [to[g] for g in sorted(to)]) if k else 'camp'


def area_graph():
    """the chain's links {area: neighbours} over areas 1..NA-1 (the camp's link to area 1 is the hunters' only)"""
    return {a: [b for b in (a - 1, a + 1) if 1 <= b < NA] for a in range(1, NA)}


def point_pos(a, sis_d, graph):
    """point_pos of area a from our area info (hm.point_pos_4u's records: far = exit centre, edge = arrival)"""
    s = sis.parse(sis_d[a])['sec']
    exits = {r[17]: struct.unpack_from('<3f', r, 4) for r in s[1]}
    arrs = {r[17]: (struct.unpack_from('<3f', r, 4), struct.unpack_from('<H', r, 18)[0]) for r in s[2]}
    deg = lambda u: (u * 360 + 32768) // 65536 % 360

    def rec(pos, flags, var, ang, other):
        return struct.pack('<3fHHHHfhBBI', *pos, flags, 0, 0, var, 500.0, (ang + 180) % 360 - 180, other, 0,
                           0xffffffff)
    recs = []
    for b in graph[a]:
        edge, face = arrs[b]
        far = exits[b]
        ang = deg(face)
        recs += [rec(far, 1, 0, ang, b), rec(edge, 1, 2, ang, b), rec(edge, 2, 0, ang + 180, b),
                 rec(far, 2, 2, ang + 180, b)]
    pts = [p for p, _ in arrs.values()]
    c = [sum(p[i] for p in pts) / len(pts) for i in range(3)]
    p, u = min(arrs.values(), key=lambda pu: sum((pu[0][i] - c[i]) ** 2 for i in range(3)))
    recs.append(struct.pack('<3fHHHHfhBBI', *p, 0x34, 0, 0, 2, 500.0, (deg(u) + 180) % 360 - 180, 0, 0, 0xffffffff))
    return (hm.PP_HEAD + struct.pack('<I', len(recs)) + b''.join(recs),
            'point_pos: %d points, entry / exit for areas %s + one fixed point' % (len(recs), graph[a]))


def gathering_set():
    return CHAINS[BUILD_QUEST][0]


def build_ips():
    """4U m13d_<set> gather points (13 per-piece tables, C) -> GU areas: the chain's pieces in chain order, areas
    NA..NGU-1 empty (no 4U area); sections 2 / 3 moved the same way (an empty block for the leftover areas)"""
    d4 = u4('stage\\%sd\\%sd_%s' % (S4, S4, gathering_set()), T_IPS)
    n4, (s1, s2, s3) = s4.ips_sections(d4)
    assert n4 == N_PIECES, n4
    pts = s4.ips_points(s1, n4)
    order = [AREAS[k][1] for k in range(NA)]
    empty = [i for i in range(n4) if not pts[i] and i not in order]
    assert empty, 'no empty 4U piece table to stand for the leftover areas'
    full = order + [empty[0]] * (NGU - NA)
    dead = set().union(*dead_lists().values())
    gone = [(k, r[0]) for k, p in enumerate(order) for r in pts[p] if r[0] in dead]
    areas = [[r for r in pts[p] if r[0] not in dead] if k < NA else [] for k, p in enumerate(full)]
    d = s4.ips_build(NGU, (s4.ips_pack_points(areas), s4.ips_nested(s2, n4, full), s4.ips_nested(s3, n4, full)))
    return d, 'm13d_%s points per GU area %s (4U pieces %s; dropped (area, list) %s: every item of the list is one GU ' \
        'lacks)' % (gathering_set(), [len(x) for x in areas], order, gone)


_GU_ITEM = []


def gu_item():
    if not _GU_ITEM: _GU_ITEM.append(items_everwood.item_map())
    return _GU_ITEM[0]


def dead_lists():
    """{section: list indices} of the set's lists whose every item is dropped (items_everwood.DROPPED: the camp's
    Torch list, the Cathangea lists)"""
    _, secs = hm.ipl_sections(u4('stage\\%sd\\%sd_%s' % (S4, S4, gathering_set()), T_IPL))
    return {s: {i for i, e in enumerate(l) if all(gu_item()(k) is None for _, _, k in e)} for s, l in enumerate(secs)}


def gu_ipl(d4):
    """hm.gu_ipl, but a list whose every item is dropped stays as an empty list (its index kept; no point of the build
    uses it: build_ips drops those points)"""
    head, secs = hm.ipl_sections(d4)
    out, dropped, dead = [], 0, 0
    for lists in secs:
        conv = []
        for ents in lists:
            assert sum(w for w, _, _ in ents) == 100, ents
            keep = [(w, c, gu_item()(k)) for w, c, k in ents if gu_item()(k) is not None]
            if not keep:
                conv.append([]); dead += 1
                continue
            extra = 100 - sum(w for w, _, _ in keep)
            if extra:
                top = max(range(len(keep)), key=lambda i: (keep[i][0], -i))
                keep[top] = (keep[top][0] + extra, keep[top][1], keep[top][2])
                dropped += 1
            conv.append(keep)
        out.append(conv)
    return hm.ipl_build(head, out), '%d + %d lists in GU item IDs (%d with a dropped item, %d emptied)' % (
        len(out[0]), len(out[1]), dropped, dead)


def kod_4u():
    """4U state table A of stage 13 [(piece, mId, bit)] (0xfcf4c4[13], 3-B rows until 255; the 16 piece-0 rows
    {0, 0, 16..31} that follow hold no object: skipped)"""
    m = open(MEM4U, 'rb').read()
    p = struct.unpack_from('<I', m, KOD_4U + 4 * A4 - 0x100000)[0]
    out = []
    while m[p - 0x100000] != 255:
        r = tuple(m[p - 0x100000:p - 0x100000 + 3])
        if r[0]: out.append(r)
        p += 3
    return out


def build_kod(d):
    """kowareObjData: the Ruined Pinnacle's rows -> one row per KowareObj of the chain {area, mId, bit, type 0,
    hm.KOD_VITAL}, bits 0.. in kobj_plan order. 4U keys its table A by piece (a piece used twice shares its bits, S);
    GU keys the rows by area, so each area gets bits of its own (deviation). GU's state word mgr+0x280 is 32 bits wide
    (0x501864: `orr r1, r1, 1 << bit`, C)"""
    ver_k, n = struct.unpack_from('<fI', d, 0)
    rows4 = kod_4u()
    assert rows4 == [(8, k, k - 1) for k in range(1, 9)] + [(11, k, k + 7) for k in range(1, 8)] + [(12, 1, 15)], rows4
    plan = kobj_plan()
    assert all((piece, mid) in [r[:2] for r in rows4] for gp, p4, mid, k, piece, e in plan), 'a KowareObj 4U lacks'
    rows = [(k, mid, bit, 0, hm.KOD_VITAL) for bit, (gp, p4, mid, k, piece, e) in enumerate(plan)]
    assert len(rows) <= 32 and len({r[:2] for r in rows}) == len(rows), rows
    return (struct.pack('<fI', ver_k, len(rows)) + b''.join(struct.pack('<4BH', *r) for r in rows),
            'kod %d GU rows -> %d (4U stage-13 table A %s for the chain\'s pieces, by GU area: %s)' % (
                n, len(rows), sorted({(r[0], r[1]) for r in rows4 if r[0] in {e[4] for e in plan}}), rows))


def build_map_com(rep):
    import routes_everwood
    ver, ents = arcpack.read(hm.gu_file('loc/arc/stage/map_com/%s.arc' % G))
    E = {(p, t): d for p, t, d in ents}
    empty_pp = E[('stage\\_point_pos\\map%d\\%sa00' % (STAGE, G), T_PP)]
    empty_wp = E[('stage\\_way_point\\map%d\\%sa00' % (STAGE, G), T_WP)]
    graph = area_graph()
    g00, sis_d = {}, {}
    for k in range(NA):
        sis_d[k], _ = sis_for_chain(k)
    rows, out, dropped = [], [], []
    area_rx = '|'.join('%02d' % a for a in range(NA))
    ips_done = False
    for p, t, d in ents:
        name = p.split('\\')[-1]
        m = re.match(r'%sa(%s)d-a-(.*)$' % (G, area_rx), name)
        if t == T_SBC and m:
            k = int(m.group(1))
            a4 = piece_name(k)
            src, d4 = collision_4u(a4, m.group(2))
            hide = gate_hidden(AREAS[k]) if k else set()
            d = sbc.drop_parts(sbc.convert_4u(d4), hide)
            s = sbc.parse(d)
            if m.group(2) == 'g00': g00[k] = d
            rows.append((p, a4 + '-a-' + src, len(s['parts']), s['nA'], s['nB'], s['nC']))
        elif t == T_SIS and re.match(r'%sa(%s)d-info$' % (G, area_rx), name):
            k = int(name[4:6])
            d = sis_d[k]
            rows.append((p, '%s-info: %s' % (piece_name(k), sis_for_chain(k)[1])))
        elif t == T_IPS and p == 'stage\\%sd\\%sd' % (G, G):
            d, what = build_ips()
            ips_done = True
            rows.append((p, what))
        elif t == T_IPL and re.match(r'stage\\%sd\\%sd_(low|high|g)$' % (G, G), p):
            d, what = gu_ipl(u4('stage\\%sd\\%sd_%s' % (S4, S4, gathering_set()), T_IPL))
            rows.append((p, 'm13d_%s: %s' % (gathering_set(), what)))
        elif t == T_PEL and re.match(r'effect\\pel\\st\\%s_[01]00$' % G, p):
            assert d[:16] == hm.PEL_EMPTY[:16], p
            rows.append((p, 'emptied (%d Ruined Pinnacle stage effects; 4U m13 has no effect list)' %
                         struct.unpack_from('<I', d, 16)[0]))
            d = hm.PEL_EMPTY
        elif t == T_KOD:
            d, what = build_kod(d)
            rows.append((p, what))
        elif t == T_PP and re.match(r'%sa\d\d$' % G, name) and int(name[-2:]) < NGU:
            a = int(name[-2:])
            if a in graph:
                assert d[:8] == hm.PP_HEAD, p
                d, what = point_pos(a, sis_d, graph)
                rows.append((p, what))
            else:                                     # the camp and the leftover areas 5..9
                rows.append((p, 'point_pos %d B -> GU empty form' % len(d)))
                d = empty_pp
        elif t == T_WP and re.match(r'%sa\d\d$' % G, name):
            rows.append((p, 'way_point %d B -> GU empty form' % len(d)))
            d = empty_wp
        elif t == T_PATROL:
            d, n = hm.empty_xfs_array(d)
            rows.append((p, 'area_patrol: %d GU patrol records removed' % n))
        elif t == T_CAMX and re.match(r'%sa(%s)d-cam$' % (G, area_rx), name):
            dropped.append(p)
            continue
        elif t == T_REL:
            continue
        out.append((p, t, d))
    assert ips_done, 'no GU IPS'
    rel = []
    for p, t, d in ents:
        if t != T_REL: continue
        a = int(p[-2:])
        if a in g00:
            d, what = s4.relation_for(g00[a], d)
            rel.append((p, '%s floors: %s' % (piece_name(a), what)))
        out.append((p, t, d))
    spots = {a: s4.rocket_spot(g00[a], sis_d[a]) or s4.rocket_spot(g00[a], sis_d[a], up=100) for a in range(NA)}
    # (the second try only where the first finds none: piece 2 of m01010's chain, its arrivals under the floor)
    assert all(spots.values()), ('no supply rocket spot', spots)
    wmap = ('stage\\%sd\\%sd' % (G, G), T_WMAP)
    out = [(p, t, s4.rocket_spots(d, spots) if (p, t) == wmap else d) for p, t, d in out]
    rows.append((wmap[0], 'supply rocket landing points -> %s (rocket_spot on the 4U floors)' % spots))
    for p, t, d in routes_everwood.routes_entries(rep):
        out.append((p, t, d))
        rows.append((p, 'GU %s with map 24 from 4U stage 13, chain of m%05d (routes_everwood)' % (
            p.split('\\')[1], BUILD_QUEST)))
    rep['map_com'] = rows + rel
    rep['map_com_dropped'] = dropped
    assert len([r for r in rows if r[0].endswith(('-g00', '-w00', '-g00-shell', '-w00-shell', '-cam'))]) == 5 * NA
    assert len(rel) == NA - 1, rel
    return out


def build_streams(outroot, rep):
    """4U str_m13 streams (one per piece, a00d .. a12d, sequence id = piece, C: str_m13.stq) -> GU opus (m35d paths)
    + the stage STQR (GU m24's sequences: id = GU area -> the stream of its chain piece; GU areas without a piece ->
    the camp's (G: never played)); 0x32 (quest-start jingle) -> 4U bgm_map_13; level = 4U dB + the median
    battle-theme delta (Heaven's Mount's rule). Returns (stage STQR, the map's battle STQR)"""
    log = []
    med, _ = snd_bgm.levels(log)
    ns4, q4 = hm.stq4u(open(os.path.join(STR4U, 'str_m13.stq'), 'rb').read())
    pieces = sorted({AREAS[k][1] for k in range(NA)})
    wavs = ['m13_a%02dd' % p for p in pieces]
    assert all(os.path.exists(os.path.join(STR4U, 'wav', w + '.mca')) for w in wavs), wavs
    ver, ents = arcpack.read(hm.gu_file('arc/stage/%sd/%sd.arc' % (G, G)))
    base = [d for p, t, d in ents if t == T_STQR][0]
    s = snd_bgm.stqr_parse(base)
    assert snd_bgm.stqr_build(s) == base, 'bgm_m24d.stqr does not rebuild byte-identically'
    streams, idx = [], {}
    for p, wav in zip(pieces, wavs):
        path = 'sound\\bgm\\map\\m%02dd\\wav\\m%02da%02dd' % (FOLDER, FOLDER, p)
        log.append(path)
        opus, n, ls, le, rms = snd_bgm.convert_track(open(os.path.join(STR4U, 'wav', wav + '.mca'), 'rb').read(), log)
        f = os.path.join(outroot, 'nativeNX', path.replace('\\', '/') + '.opus')
        os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, 'wb').write(opus)
        streams.append([path, len(opus), n, 2, snd_bgm.RATE, ls, le, snd_bgm.STREAM_HASH, 0])
        idx[p] = len(streams) - 1
    st4 = u4('sound\\bgm\\stage\\bgm_st_13', T_STQ4U)
    _, jseq = hm.stq4u(st4)
    assert jseq[10][0] == 0 and b'bgm_map_13' in st4, jseq
    jpath = 'sound\\bgm\\map\\m%02dd\\wav\\m%02dcmpd' % (FOLDER, FOLDER)
    log.append(jpath)
    opus, n, ls, le, rms = snd_bgm.convert_track(open(JINGLE4U, 'rb').read(), log)
    open(os.path.join(outroot, 'nativeNX', jpath.replace('\\', '/') + '.opus'), 'wb').write(opus)
    streams.append([jpath, len(opus), n, 2, snd_bgm.RATE, ls, le, snd_bgm.STREAM_HASH, 0])
    cmp_new = len(streams) - 1
    s['streams'] = streams
    seqs = []
    for q in s['seqs']:
        q = bytearray(q)
        sid = struct.unpack_from('<I', q, 0)[0]
        if sid == 0x32:
            struct.pack_into('<I', q, 92, cmp_new)
            struct.pack_into('<f', q, 36, jseq[10][1] + med)
        else:
            p = AREAS[sid][1] if sid < NA else 0
            k4, db = q4[p]
            assert k4 == p, (p, k4)
            struct.pack_into('<I', q, 92, idx.get(p, idx[0]))
            struct.pack_into('<f', q, 36, db + med)
        seqs.append(bytes(q))
    s['seqs'] = seqs
    out = snd_bgm.stqr_build(s)
    rep['streams'] = dict(log=log, sequences=[(hex(struct.unpack_from('<I', q, 0)[0]),
                                               struct.unpack_from('<I', q, 92)[0],
                                               round(struct.unpack_from('<f', q, 36)[0], 2)) for q in seqs])
    return out, hm.build_battle_theme(outroot, MAP, st4, jseq, med, rep, os.path.dirname(REPORT))


def print_chains():
    for q, (suffix, ents) in sorted(CHAINS.items()):
        print('4U m%05d: set m13d_%s, chain %s' % (q, suffix, ' / '.join(
            '%spiece %d (in %d, out %d)' % ('last ' if e[0] == 2 else 'then 9 ' if e[0] == 1 else '', e[1], e[2],
                                             e[3]) for e in ents)))


def check_chains():
    bad = [(q, CHAINS[q], chain_record(q)) for q in CHAINS if chain_record(q) != (CHAINS[q][0], CHAINS[q][1])]
    assert not bad, ('CHAINS differ from 4U\'s records', bad)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('what', nargs='?', choices=['chains'])
    ap.add_argument('--out', default=paths.map_romfs(MAP))
    ap.add_argument('--map', default='everwood', help='the map package to build (its package.toml chain_4u)')
    a = ap.parse_args()
    check_chains()
    if a.what == 'chains':
        print_chains()
        return
    unpack_4u()
    s4.set_source(U4, S4)
    s4.VCOL_FLOOR = 0.15                             # Heaven's Mount's rule (issue 7: 4U vertex RGB 0 = black)
    s4.STAGE_LIGHTS = True                           # 4U's hemisphere light -> GU AmbientLight (as Heaven's Mount)
    rep = dict(chain=dict(quest=BUILD_QUEST, set=gathering_set(), areas={k: AREAS[k] for k in range(NA)}))
    sdir = os.path.join(a.out, 'nativeNX', 'arc', 'stage', 'm%02dd' % FOLDER)
    os.makedirs(sdir, exist_ok=True)
    for k in range(NA):
        ents = build_area(k, rep)
        open(os.path.join(sdir, 'a%02d.arc' % k), 'wb').write(arcpack.build(ents))
        r = rep['a%02d' % k]
        print('built a%02d.arc = %s: %d entries (%s); sets %s; hidden gate ids %s; unresolved %s' % (
            k, piece_name(k), len(ents), r['sound'], {s: v['source'] for s, v in r['sets'].items()},
            r['hidden_groups'], r.get('unresolved_resources')), flush=True)
    for k in range(NA, NGU):
        open(os.path.join(sdir, 'a%02d.arc' % k), 'wb').write(hm.gu_file('arc/stage/%sd/a%02d.arc' % (G, k)))
        print('a%02d.arc: GU m24 a%02d.arc unchanged (no Everwood area)' % (k, k))
    stqr, battle = build_streams(a.out, rep)
    import alloc
    ents = build_stage_arc(stqr, rep) + [(alloc.battle_stqr_path(FOLDER), T_STQR, battle)]
    open(os.path.join(sdir, 'm%02dd.arc' % FOLDER), 'wb').write(arcpack.build(ents))
    print('built m%02dd.arc: %d entries, kobj %s, dropped GU kobj %s' % (
        FOLDER, len(ents), [r[:3] for r in rep['stage_arc']['kobj']], rep['stage_arc']['dropped_gu_kobj']))
    print('stream sequences (id, stream, dB):', rep['streams']['sequences'])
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
