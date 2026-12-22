"""build_em093_arc.py : build Great Jaggi's arc + its file manifest and data file section FILE.

  build_em093_arc.py            build, verify, then write (paths in monsters/4u/great_jaggi/):
      romfs/nativeNX/arc/enemy/em093_00.arc   Great Jaggi (4U em015)
      tools/em093_00_manifest.json            51 manifest fields, file IDs, sources, notes
      gen/FILE.sec                            manifest + file table (tools/portdata.py)

Pattern: Dah'ren Mohran's build_em092_arc.py (a 4U monster GU lacks, its own class number, data on a donor class), one
arc, no shells (4U uEm015 posts none: no call of the 4U shell creators 0x660e88 / 0x661bec in its code, C), no walk
collision. C = read in code / data, S = strong, G = guess.
  own (4U em015, dump/4u/romfs/data/em015.arc):
      mod\\em093_00 MOD + MRL, textures (his own 4U model, skeleton and colours; Dah'ren's textures() / model() rules)
      mot\\em093_00_0 / 2 / 3       4U motion lists em015_0 / 2 / 3 (LMT 67, unchanged; 4U bone IDs kept)
      mot\\em093_00_cam             4U camera list e015_cam (tools/lcm4u2gu.py)
      cmd_tbl\\em093_00_cmdtbl      4U em015_cmd (emc.to_gu); its op-0x2a stage cases in GU's numbering (STAGE_CASE)
      XFS parts visibility          every donor state = 4U's spawn visibility (emdata4u.row_visible, state word 0)
      attackdata, hitsize (off2_gu), bodydata, cambodydata (tools/emdata4u.py), dtbase / dttune (tools/dt_convert.py on
          the donor, dump/converted/em015/dt_em015, --sensor)
      effects (tools/efl4u2gu.py effect_set): his 4U MEF em015_0, PEL u, PSL per motion list, the Ancestral Steppe soil
          (Blue Yian Kut-Ku's steppe_soil: three of his four quests are there); grey debris hidden (issue #6). No effect
          added that 4U lacks.
      sound call / waves / bank / request (tools/snd4u2gu.py monster_entries)
      hagi s0..s4 (tools/hagi_em093.py)
      extras (no manifest field, IDs after the fields'): bgm_stqr (tools/bgm_em093.py)
  donor (Great Maccao em085_00, registry index 70; 31 of his 34 bone IDs are Maccao's, C): renamed under em093_00
      paths: dtbparts (with his own break record, dtbparts()), actiontune (placeholder), area_link / eat / map_info /
      select (Maccao's with GU maps 11 / 5 from his 4U data, area()), area_patrol (Maccao's + his 4U own points,
      patrol_file()); its effect / sound chain under its original paths and file IDs (pts c / u, pel c). Field 36
      keeps the donor's -2.
  gen/AATO.sec: his own area-move kinds (area_kinds_section(), core module/area_kinds.c)
"""
import collections, json, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/great_jaggi
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
sys.path.insert(0, HERE)
import hagi_em093, items_em093                      # this package's carve / item tools
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'dalamadur', 'tools'))
import build_dalamadur_arc as DA                    # noqa: E402  (pel_slot_end, manifest readers; registers 'solid_e1')
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'dahren_mohran', 'tools'))
import build_em092_arc as DM                        # noqa: E402  (textures(), std_int(), visibility_xfs())
import alloc, arcpack, efl4u2gu, emc, emdata4u, lcm4u2gu, leave4u, mod as modlib, mod4u2gu, mrl, mrl_anim, mrl_build, \
    portdata, snd4u2gu, tex

T = DA.T
NAME, EM4 = 'great_jaggi', 'em015'
GU = 'em093_00'
P = 'enemy\\em093\\em093_00\\'
P4 = 'enemy\\em015\\'
SRC = os.path.join(ROOT, 'dump/4u/romfs/data/em015.arc')
DONOR, DONOR_INDEX = 'em085_00', 70                 # Great Maccao (allocations.toml donor_index)
DT_DIR = os.path.join(ROOT, 'dump/converted/em015/dt_em015')
BANKS = (0, 2, 3)
FIELD_KIND = DA.FIELD_KIND
RENAMED = [34, 35, 40, 41, 42, 43, 44]
HAGI = [46, 47, 48, 49, 50]
KEPT = [14, 15, 16]
SPECIAL = {36: -2}                                  # the donor's own value, kept (not a file ID)
OWN_ORDER = [0, 3, 4, 6, 7, 11, 37, 12, 13, 17, 18, 20, 21, 26, 28, 30, 31, 32, 33] + RENAMED + HAGI
BGM_STQR = 'sound\\bgm\\battle\\bgm_em093'
STQR_FILE = os.path.join(ROOT, 'dump/converted/em015/bgm_em093.stqr')
T_STQR = 0x167DBBFF
GU_RS = DM.GU_RS
# 4U op-0x2a stage cases -> GU's numbers (module/stage_alias.c: GU's own tables align 4U 1 -> 11, 2 -> 254, 13 -> 250,
# 17 -> 5, C in em001_00_cmdtbl; 254 / 250 are what the core's port_ai_stage gives on the Sunken Hollow / Everwood
# aliases, allocations.toml ai_stage_maps). His four built quests run on GU's 11 and 5 (no alias).
STAGE_CASE = {1: 11, 2: 254, 13: 250, 17: 5}
REACH_STAGES = [(1, 11), (2, 254), (17, 5)]    # his quests' maps: Ancestral Steppe, Sunken Hollow alias, Dunes
GAP_4U = {}
# dtbparts (field 34): u8 break record count at +8, the 4-byte records at +77 (GU loader 0x5575c, tools/gu_schema.py)
DTBPARTS_FIELD, BRK_COUNT_AT, BRK_AT = 34, 8, 77
DONOR_BREAKS = bytes((0, 2, 2, 1, 2, 2, 3, 2))      # Great Maccao's: part 0 count 2 group 1, part 2 count 2 / 3 group 2
# his area files (fields 40..43, 2026-12-15): Great Maccao's with GU's maps 11 / 5 from his 4U data (tools/
# routes_native.py: hop table, stay timers, AI routing of the stage case); (4U stage, sleep areas, eating areas) =
# uEm015 slot 66 0x71c098 (stage 1 sleep 9 / eat 9, stage 17 sleep 5 / eat 4, C; the same areas spots4u finds for 1/3
# and 1/4, C). GU's move types are Great Maccao's (em085_00: the class that runs him until em093). Sunken Hollow (4U
# stage 2): no quest of his there yet; its map package's [routes] has no Great Maccao entry to copy from (notes/plan.md)
AREA_FIELDS = {40: 'area_link', 41: 'area_eat', 42: 'map_info', 43: 'area_select'}
NATIVE_MAPS = [(1, [9], [9]), (17, [5], [4])]


def routes_native_maps():
    import routes_native
    return routes_native.MAPS


def area(rom, S, files, notes):
    """{kind: data} of fields 40..43: the donor's files with NATIVE_MAPS' records from 4U em015's data"""
    import routes_native
    out, blocked = routes_native.area_files(rom, 15, S[(P4 + 'data\\%s_cmd' % EM4, T['EMC'])], files, NATIVE_MAPS,
                                            DONOR, notes)
    notes.append('area files: GU maps %s from 4U em015; hops without GU points (left out, the user decides): %s' % (
        [routes_native.MAPS[s] for s, _, _ in NATIVE_MAPS], blocked))
    return out


def model(S, rom, notes):
    """the 4U MOD + MRL with its own textures -> [(path, type, data)] (textures before MRL and MOD), the parsed 4U MOD
    (Dah'ren Mohran's model() without its sand band / drawMode special cases: GU's default conversion)"""
    src = P4 + 'mod\\' + EM4
    d4, d4m = S[(src, T['MOD'])], S[(src, T['MRL'])]
    m4, r4 = modlib.parse(d4), mrl.read(d4m)
    anims4 = mrl_anim.material_anims(d4m)[1]
    out, tex_paths, tex_index, mats, gu_tex = [], [], {}, [], {}
    gp_all = {}
    for mname in m4['material_names']:
        mm = [x for x in r4['mats'] if x['name'] == mrl_build.name_hash(mname)]
        assert len(mm) == 1, mname
        mm = mm[0]
        states = [s for s in mm['states'] if s]
        mask_type = DM.std_int(mm, 'iMaterialStdSpecularMaskType') or 0
        col_type = DM.std_int(mm, 'iMaterialStdSpecularColorType')
        assert mask_type in (0, 1, 2), (mname, mask_type)
        opaque = 'BSSolid' in states and not mm['words'][7] & mrl_build.W7_ALPHATEST
        # DM.textures writes Dah'ren's paths (DM.P / DM.GU / DM.EM4): pointed at ours for this call
        DM.P, DM.GU, DM.EM4 = P, GU, EM4
        gp = DM.textures(S, r4, {n: v for n, _, v in mm['params'] if n in ('tAlbedoMap', 'tNormalMap', 'tExtendMap')},
                         out, gu_tex, mask_type, opaque)
        slots = {}
        for slot, path in gp.items():
            slot = 'tSphereMap' if slot == 'tExtendMap' else slot
            if path not in tex_index:
                tex_paths.append(path); tex_index[path] = len(tex_paths)
            slots[slot] = tex_index[path]
        w7 = mm['words'][7]
        alpha_test = 'BSSolid' in states and w7 & mrl_build.W7_ALPHATEST
        std_off = [v for n, t, v in mm['params'] if t == 1 and n == 'CBMaterialStd']
        mt = re.search(r'_m(\d\d)_', mname)
        extra = dict(mtype=int(mt.group(1)) if mt else 0, bias=(w7 >> 16) & 0xF)
        consts = {}
        if 'BSBlendAlpha' in states:
            key = 'blend'
        elif 'BSAddAlpha' in states:
            key = 'add'
        elif alpha_test:
            key = 'tar' if 'tNormalMap' in slots else 'solid_at'
            extra['alpha_ref'] = (w7 >> 8) & 0xFF
        elif 'tSphereMap' in slots and col_type == 1:
            key = 'solid_e1'
        elif 'tSphereMap' in slots:
            raise SystemExit('%s: extend map with specular colour type %s: no template chosen' % (mname, col_type))
        elif 'tNormalMap' in slots:
            key = 'solid_nm'
        else:
            key = 'solid'
        if key == 'solid_e1':
            slots['tSpecularMap'] = slots['tAlbedoMap']
        if std_off and key in ('solid_nm', 'solid', 'solid_e1', 'tar', 'solid_at'):
            consts = {k: v for k, v in mrl_anim.static_constants(mm['block'][std_off[0]:], 1.0).items()
                      if k in DM.CONST_KEEP}
        ents4 = anims4.get(mm['name'], [])
        if key == 'blend':
            consts.update(mrl_anim.static_constants(mm['block'][std_off[0]:], 1.0))
            if ents4:
                consts.update(mrl_anim.solid_constants(ents4[0], 1.0))
        anote = ''
        if ents4:   # 4U material animations: converted, none autoplays; the class plays them (module work)
            try:
                extra['anim'] = mrl_anim.build(mrl_anim.gu_entries(ents4, mrl_build.cb_words(rom, key), alpha=1.0))
                anote = ', %d 4U animations' % len(ents4)
            except Exception as e:      # noqa: BLE001 (reported, the material stays static)
                anote = ', %d 4U animations NOT converted (%s)' % (len(ents4), e)
        rs = [s for s in states if s.startswith('RS')]
        rs_gu = [s for s in rs if s in GU_RS]
        mats.append((mname, key, slots, rs_gu[:1], consts, extra))
        gp_all[mname] = gp
        notes.append('material %s: template %s, type %d, %s, 4U mask type %d colour type %s%s%s' % (
            mname, key, extra['mtype'], sorted(p.split('\\')[-1] for p in gp.values()), mask_type, col_type, anote,
            ', 4U states %s -> %s' % (rs, rs_gu[:1]) if rs != rs_gu[:1] else ''))
    mod_bytes = mod4u2gu.convert(d4)
    cnt = collections.Counter(x['drawMode'] for x in m4['mesh_list'])
    notes.append('model: %d meshes, %d bones, 4U drawMode %s (GU default conversion)' % (
        len(m4['mesh_list']), len(m4['bone_list']), ', '.join('%d x 0x%04X' % (n, k) for k, n in sorted(cnt.items()))))
    mrl_bytes = mrl_build.build(rom, mats, tex_paths)
    assert [m[0] for m in mats] == modlib.parse(mod_bytes)['material_names'], 'MOD / MRL material lists differ'
    out += [(P + 'mod\\' + GU, T['MRL'], mrl_bytes), (P + 'mod\\' + GU, T['MOD'], mod_bytes)]
    return out, m4


def dtbparts(gu, emd, notes):
    """the donor's dtbparts with his 4U break records (emd word 32: 32-byte rows {u8 part, u8 count, .., u8 group at
    +4}, closed by part 0xff; 4U 0x944e80) as GU's {part, Low count, High count, group} (0x99f98). GU group = 4U group
    - 1, as GU's own versions of 4U monsters (group 2, the head, is GU's 1: reward cond 20, subquest code 1); 4U's
    group 8 has no reward (0x6a895c) and no GU row. The donor's gave his head Great Maccao's count 2 (issue #110)."""
    assert gu[BRK_COUNT_AT] == 2 and gu[BRK_AT:BRK_AT + 8] == DONOR_BREAKS, 'GU %s_dtbparts: break records' % DONOR
    p, rows = emdata4u.hw(emd, 32), []
    while emd[p] != 0xFF:
        part, count, group = emd[p], emd[p + 1], emd[p + 4]
        if group != 8: rows.append((part, count, count, group - 1))
        p += 32
    assert rows == [(0, 3, 3, 1)], ('4U %s break records' % EM4, rows)
    out = bytearray(gu[:BRK_AT] + b''.join(map(bytes, rows)) + gu[BRK_AT + 8:])
    out[BRK_COUNT_AT] = len(rows)
    notes.append('field %d: donor %s\'s dtbparts with his 4U break records %s (part, Low / High count, GU group)' % (
        DTBPARTS_FIELD, DONOR, rows))
    return bytes(out)


def data_files(mod4, notes):
    """4U emd / etd -> {field: (path, type, data)}: attackdata, hitsize, bodydata, cambodydata, dtbase / dttune"""
    d4 = emdata4u.load_4u(EM4)
    ids = {i for i in range(256) if mod4['remap'][i] != 255}
    out = {26: ('enemy\\hit_data\\%s_attackdata' % GU, 0x70BB64BA, emdata4u.attackdata(d4['etd'])),
           # off2_gu: GU reads a capsule's far end at record +0x20, 4U at +0x1c (Monoblos / Desert Seltas / Dah'ren)
           28: ('enemy\\hit_data\\%s_hitsize' % GU, 0x5653C1B0, emdata4u.hitsize(d4['etd'], off2_gu=True)),
           30: ('enemy\\body_data\\%s_bodydata' % GU, T['BDD'], emdata4u.bodydata(d4['emd'], 8)),
           31: ('enemy\\cam_body_data\\%s_cambodydata' % GU, T['BDD'], emdata4u.bodydata(d4['emd'], 9))}
    bad = sorted({b for b in DA.hts_bones(out[28][2])} - ids - {255})
    assert not bad, 'hitsize names bones missing from the model: %s' % bad
    for k in (30, 31):
        b = out[k][2]
        n = struct.unpack_from('<I', b, 8)[0]
        # 255 = no bone (58 of GU's 116 monster bodydata files use it, Great Maccao's too: C, scratch gjb/bdd.py)
        bad = {struct.unpack_from('<H', b, 16 + 44 * i + o)[0] for i in range(n) for o in (0, 2)} - ids - {0xFFFF, 255}
        assert not bad, '%s names bones missing from the model: %s' % (FIELD_KIND[k], sorted(bad))
    for k, kind, typ in ((32, 'dtbase', T['DTB']), (33, 'dttune', 0x48E8AC29)):
        pre = os.path.join(DT_DIR, '%s.bin' % kind)
        assert os.path.exists(pre), 'run build.py step dt first (%s)' % pre
        out[k] = ('enemy\\%s\\%s_%s' % ('dt_base' if k == 32 else 'dt_tune', GU, kind), typ, open(pre, 'rb').read())
    notes.append('data: %d attacks, %d hitsize groups, bodydata %d / cambodydata %d records (4U %s)' % (
        struct.unpack_from('<I', out[26][2], 8)[0], struct.unpack_from('<I', out[28][2], 8)[0],
        struct.unpack_from('<I', out[30][2], 8)[0], struct.unpack_from('<I', out[31][2], 8)[0], EM4))
    return out


# ---- his area moves in GU's language (2026-12-15, Phase 3; C unless marked). GU replaced 4U's script-driven move with
# engine ops (monsters/4u/tigerstripe_zamtrios/notes/area-move.md): 0x94 / 0x95 (setup, start), 0x9e (a step per think),
# the patrol 0x96 / 0x97, the arrival 0xa0 / 0xa1; 4U's 0x03 / 0x06 / 0x36 / 0x40 / 0x4d / 0x5d are no-ops in GU
# (handler 0x8470c; Desert Seltas EMC_4U_ONLY). Desert Seltas' cmdtbl() is the pattern: these scripts become GU's form,
# every other script stays 4U's.
#   g0 s0: `61` body (4U: run script g1 s32 / s53 by condition 0 = route ops 0x06 only) -> `9e 00 00`; `54` body (the
#          same) -> empty (GU em067_00 / em085_00 s0, C)
#   g0 s5: the patrol `4e 00 4e 02 36 00 00 4e ff 4d 00` -> 0x96 / 0x97 (Capcom's conversion, asserted in
#          monsters/4u/purple_gypceros/tools/ai_em009_01.py)
#   g0 s6: 4U's move setup (0x40 reason switch of 0x03 routes) -> `94 00 00 95 00 00` (GU em085_00 g0 s8)
#   g20 s0: the arrival (4U calls g1 s42 / s63: route ops 0x06 + 1/0x1d walks) -> GU em085_00's `88 a0 00 00 a1 00`
# His own area-move kinds (section AATO, core module/area_kinds.c), appended to group 1 after his 81 4U scripts:
#   wait  = `00 01 01` (4U's own else of his run scripts g1 s32 / s53, S: GU's wait kind has no 4U script)
#   move  = 4U g2 s0 (the script of each 4U route step: 2/0x2b, or 2/0x2d on his weakened move) without 0x5d; its 0x40
#           reason switch (4U W+0x1f3 = GU this+0x73f5, same numbers: tools/leave4u.py) becomes condition 0x40 of his
#           class (em093.c em093_cond), the cases kept. Its `3f` stays 4U's (GU clears this+0x73f3 at op 0x95, so the
#           ELSE runs during GU's walk: S, logged in notes/plan.md)
#   sleep = 4U g1 s14 without its stage / area switch of route ops 0x06 (GU's area files route him): `6b, 1/3`
#   meat  = 4U g1 s41 without its stage / area switch of route ops 0x06
#   kinds 11 / 18 / 19 (Great Maccao's special 0 / vine up / down, s76 / s74 / s75 by his numbers): the wait script; his
#           class never asks kind 11 (only GU's em085 code does, S), his maps 11 / 5 have no vine hops in his area
#           files (S); 4U Great Jaggi has no vine script
AAT_TAG, AAT_ENTRY = 'AATO', struct.Struct('<H4B26B')      # module/area_kinds.c: em ID, types (0xff keep), kinds (0 keep)
AAT_KEEP_TYPE = 0xff
DONOR_KINDS = {0: 70, 1: 71, 2: 72, 3: 73, 11: 76, 18: 74, 19: 75}   # GU record 70's script per kind (C, file bytes)
DONOR_TYPES = [2, 2, 2, 2]                                           # walkers (0x8f460), kept
ROOT_BODY_4U = bytes.fromhex('6f0000 6f0101 1420 6f02 1435 6fff'.replace(' ', ''))
S6_4U = bytes.fromhex('4000 400101 0302fd 1421 1420 400109 0301fd 1437 1435 400103 0302fd 1437 1435 4002 1406 40ff ff'
                      .replace(' ', ''))
S6_GU = bytes.fromhex('940000 950000 ff'.replace(' ', ''))
G20_4U = bytes.fromhex('88 6f0000 6f0101 142a 6f02 143f 6fff ff'.replace(' ', ''))
G20_GU = bytes.fromhex('88 a00000 a100 ff'.replace(' ', ''))
PATROL_4U = bytes.fromhex('4e00 4e02 360000 4eff 4d00'.replace(' ', ''))
PATROL_GU = bytes.fromhex('4e00 4e02 960000 4eff 9700'.replace(' ', ''))
HOLE_SCRIPT = leave4u.STEP_KIND1['em015'][4]   # his group-1 copy of 4U g2 s4 (area_scripts)
COND_REASON = 0x40                  # his class's condition id for the move reason (em093.c), unused by his 4U table (C)
ROUTE_OPS = {0x06}                  # 4U's route op (0x9411a8) in the stage switches dropped from sleep / meat
FOUR_ONLY = {0x03, 0x05, 0x06, 0x36, 0x40, 0x46, 0x49, 0x4a, 0x4d, 0x5d, 0x7e, 0x8a, 0x8b, 0x8c, 0x8d}


def _block(toks, i):
    """index of the END token of the block opened at toks[i] (`XX 00 ..`), nested blocks of any op skipped"""
    op, depth = toks[i][0], 0
    for j in range(i, len(toks)):
        t = toks[j]
        if len(t) >= 2 and t[1] == 0x00 and _is_block(t[0]):
            depth += 1
        elif len(t) == 2 and t[1] == 0xff and _is_block(t[0]):
            depth -= 1
            if depth == 0:
                assert t[0] == op, ('block end of another op', toks[i].hex(), t.hex())
                return j
    raise AssertionError('open block %s' % toks[i].hex())


_LENS = None


def _is_block(op):
    return _LENS[op] >= 0x80


def _drop_route_switch(toks):
    """toks without the leading `2a` stage switch whose bodies hold only 4U's route ops (asserted)"""
    i = next(k for k, t in enumerate(toks) if t[:2] == b'\x2a\x00')
    j = _block(toks, i)
    body = [t for t in toks[i + 1:j] if not (_is_block(t[0]) and t[1] in (0x00, 0x01, 0x02, 0xff))]
    assert body and {t[0] for t in body} <= ROUTE_OPS, ('stage switch holds more than route ops', b''.join(body).hex())
    return toks[:i] + toks[j + 1:]


def area_scripts(groups, lens):
    """groups (4U em015 table, stage cases already GU's) -> the same with g0 s0 / s5 / s6 and g20 s0 in GU's form and
    his four kind scripts appended to group 1; returns {kind: script number}"""
    tok = lambda s: emc.tokens(s, lens)
    s0 = tok(groups[0][0])
    for op in (0x61, 0x54):
        i = next(k for k, t in enumerate(s0) if t == bytes((op, 0)))
        j = next(k for k in range(i + 1, len(s0)) if s0[k] == bytes((op, 2)))
        assert b''.join(s0[i + 1:j]) == ROOT_BODY_4U, ('4U g0 s0 changed', op)
        s0 = s0[:i + 1] + ([b'\x9e\x00\x00'] if op == 0x61 else []) + s0[j:]
    groups[0][0] = b''.join(s0)
    s5 = groups[0][5]
    n_patrol = s5.count(PATROL_4U)
    assert n_patrol and sum(1 for t in tok(s5) if t[0] in (0x36, 0x4d)) == 2 * n_patrol, '4U g0 s5 patrol changed'
    groups[0][5] = s5.replace(PATROL_4U, PATROL_GU)
    assert groups[0][6] == S6_4U, '4U g0 s6 changed'
    groups[0][6] = S6_GU
    assert groups[20][0] == G20_4U, '4U g20 s0 changed'
    groups[20][0] = G20_GU
    # move: 4U g2 s0
    walk = tok(groups[2][0])
    assert [t for t in walk if t[0] in FOUR_ONLY] == [b'\x5d', b'\x40\x00', b'\x40\x01\x06', b'\x40\x02', b'\x40\xff'], \
        ('4U g2 s0 changed', groups[2][0].hex())
    conv = {b'\x40\x00': bytes((0x6f, 0, COND_REASON)), b'\x40\x01\x06': b'\x6f\x01\x06', b'\x40\x02': b'\x6f\x02',
            b'\x40\xff': b'\x6f\xff'}
    move = b''.join(conv.get(t, t) for t in walk if t != b'\x5d')
    sleep = b''.join(_drop_route_switch(tok(groups[1][14])))
    assert sleep == bytes.fromhex('6b000103ff'), ('4U g1 s14 changed', sleep.hex())
    meat = b''.join(_drop_route_switch(tok(groups[1][41])))
    assert (1, 4) in {(t[1], t[2]) for t in tok(meat) if t[0] == 0 and len(t) == 3}, '4U g1 s41 changed'
    wait = bytes.fromhex('000101ff')
    assert len(groups[1]) == 81, ('4U group 1 count', len(groups[1]))
    out = {}
    for kind, s in ((0, wait), (1, move), (2, sleep), (3, meat)):
        assert not {t[0] for t in tok(s)} & FOUR_ONLY, ('4U op left in kind %d' % kind, s.hex())
        out[kind] = len(groups[1])
        groups[1].append(s)
    for kind in (11, 18, 19):
        out[kind] = out[0]
    # 4U's step script g2 s4 (turn 2/11, then walk 2/15 / run 2/22 when weakened, both with W+0x978 = no stage
    # collision) for the legs at the Steppe's hole: GU's kind 1 there (tools/leave4u.py STEP_KIND1, module/area4u.c
    # area4u_kind1); its `5d` (4U's route pass flag) dropped as in kind 1
    hole = [t for t in tok(groups[2][4]) if t != b'\x5d']
    assert [t for t in hole if t[0] == 0] == [b'\x00\x02\x0b', b'\x00\x02\x16', b'\x00\x02\x0f'], \
        ('4U g2 s4 changed', groups[2][4].hex())
    assert not {t[0] for t in hole} & FOUR_ONLY and len(groups[1]) == HOLE_SCRIPT, ('g2 s4', len(groups[1]))
    groups[1].append(b''.join(hole))
    return out


def area_kinds_section(kinds):
    """section AATO of his own area-move record (module/area_kinds.c), checked against GU's donor record 70"""
    import routes_hm
    routes_hm.gu_move('em001_00')
    rec = routes_hm._MOVE[1][12 + 44 * DONOR_INDEX:][:44]
    assert list(rec[32:36]) == DONOR_TYPES and {k: rec[k] for k in range(26) if rec[k]} == DONOR_KINDS, \
        ('GU donor record changed', rec.hex())
    assert set(kinds) == set(DONOR_KINDS), 'every donor kind needs his script'
    ks = [0] * 26
    for k, s in kinds.items():
        assert 0 < s < 256
        ks[k] = s
    sec = portdata.Section(AAT_TAG)
    sec.u32(1)
    sec.raw(AAT_ENTRY.pack(alloc.monster(NAME)['em_id'], *([AAT_KEEP_TYPE] * 4), *ks))
    return sec


# ---- field 44 (area_patrol): the donor's records + his 4U own points (emd word 18) as walk-point records of GU maps 11
# / 5 (4U stages 1 / 17, routes_native.MAPS), key 127 (the own-point lookup 0x69e664 scans (map, area, key) for setTarget
# kind 5 sub 8: maps/4u/sunken_hollow build_sunken_hollow.py PATROL_KEY, C), radius = 4U's, the other fields the donor's
# (the same in every record, asserted). His slot 54 entry (em093_slots.c) and his table's `01 00 05 08 n` read them.
# The donor's records (key 105, map 1 only) are kept as they are. His 4U patrol routes are emd word 7 (op 0x36 / 0x4d;
# word 19 = op 0x06's route walks): the core gives op 0x96 those routes itself (PR 89 Nachtrag 8: tools/patrol4u.py
# section PT4U, module/patrol4u.c), so no record here carries them.
OWN_POINT_KEY = 127
PATROL_MAPS = ((1, 11), (17, 5))


def patrol_file(donor, notes):
    import copy, routes4u, xfs
    f2i = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]
    root = xfs.parse(donor)
    arr = root['RouteFindDataResource']['mpArray']
    arr = arr if isinstance(arr, list) else [arr]
    plist = lambda o: o['mAreaDataArray']['mpArray'] if isinstance(o['mAreaDataArray']['mpArray'], list) else \
        [o['mAreaDataArray']['mpArray']]
    every = [p for o in arr for p in plist(o)]
    assert {(p['mMoveNo'], p['mActNo'], p['mFlag'], p['mPointPos'] >> 96) for p in every} == {(1, 0, 0, 0)}, \
        'donor point fields'
    assert {o['mMapNo'] for o in arr} == {1} and {o['mIndex'] for o in arr} == {105}, 'donor records'
    assert {o['mAreaDataArray']['mAutoDelete'] for o in arr} == {0}, 'donor auto-delete'
    tpl_rec, tpl_pt = arr[0], plist(arr[0])[0]
    what = []
    for st, gmap in PATROL_MAPS:
        assert routes_native_maps()[st] == gmap
        pts = routes4u.emd_points(EM4, st)
        assert pts, ('no 4U own points', st)
        for area_no in sorted(pts):
            r = copy.deepcopy(tpl_rec)
            r['mMapNo'], r['mAreaNo'], r['mIndex'] = gmap, area_no, OWN_POINT_KEY
            r['mAreaDataArray']['mpArray'] = [dict(copy.deepcopy(tpl_pt), mRadius=f2i(rad), mPointPos=sum(
                f2i(v) << (32 * k) for k, v in enumerate((x, y, z, 0.0)))) for x, y, z, rad in pts[area_no]]
            arr.append(r)
        what.append('map %d (4U stage %d): %s' % (gmap, st, ', '.join('area %d %d' % (a, len(v))
                                                                      for a, v in sorted(pts.items()))))
    root['RouteFindDataResource']['mpArray'] = arr
    out = xfs.build(donor, root)
    back = xfs.parse(out)['RouteFindDataResource']['mpArray']
    assert len(back) == len(arr), 'records lost'
    assert xfs.build(out, xfs.parse(out)) == out
    notes.append('area_patrol: donor records + own points (key %d) %s' % (OWN_POINT_KEY, '; '.join(what)))
    return out


def cmd_table(S, img, notes, kinds_out=None):
    """4U em015_cmd -> GU: emc.to_gu, op-0x46 em switches reduced to em 15's body (none expected), op-0x2a stage cases
    renumbered (STAGE_CASE), his area-move scripts in GU's form and his kind scripts appended (area_scripts; the kind
    numbers go to kinds_out). The 4U-only ops GU does not run that stay are counted in the notes."""
    lens = img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    g = emc.to_gu(S[(P4 + 'data\\%s_cmd' % EM4, T['EMC'])])
    ver, groups = emc.parse(g)
    n46 = sum(1 for gr in groups for s in gr for t in emc.tokens(s, lens) if t[0] == 0x46)
    groups = [[emc.em_only(s, 15, lens) for s in gr] for gr in groups] if n46 else groups
    cases, out_groups = collections.Counter(), []
    four_only = collections.Counter()
    for gr in groups:
        new = []
        for s in gr:
            b = bytearray()
            for t in emc.tokens(s, lens):
                if t[0] == 0x2a and len(t) == 3 and t[1] == 0x01:
                    assert t[2] in STAGE_CASE, ('4U stage case without a GU number', t.hex())
                    cases[t[2]] += 1
                    t = bytes((0x2a, 0x01, STAGE_CASE[t[2]]))
                if t[0] in (0x03, 0x06, 0x5d): four_only[t[0]] += 1
                b += t
            assert len(b) == len(s)
            new.append(bytes(b))
        out_groups.append(new)
    global _LENS
    _LENS = lens
    kinds = area_scripts(out_groups, lens)
    if kinds_out is not None: kinds_out.update(kinds)
    left = collections.Counter(t[0] for gr in out_groups for s in gr for t in emc.tokens(s, lens) if t[0] in FOUR_ONLY)
    # PR 89 Nachtrag 3 (2026-12-15): every action 4U em015_cmd starts on his maps is started by a reachable script of
    # ours (roots g0 s0, groups 2.., his area kinds), but GAP_4U (Oroshi Kirin's rule, tools/ai4u.py)
    import ai4u
    ai4u.check_reach(groups, out_groups, lens, REACH_STAGES, sorted(set(kinds.values()) | {HOLE_SCRIPT}), GAP_4U,
                     notes, label='Great Jaggi')
    out = emc.build(out_groups, ver)
    notes.append('command table: %d groups (%s scripts), %d em-number switch tokens (op 0x46) reduced to em 15; op-0x2a '
                 'stage cases 4U -> GU %s; area moves in GU\'s form (g0 s0 / s5 / s6, g20 s0); area-move kinds '
                 '(AATO) %s; 4U-only ops left (no-ops in GU, in scripts GU\'s engine does not run for him or in 4U '
                 'stage cases of other maps): %s' % (
                     len(out_groups), [len(gr) for gr in out_groups], n46,
                     {'%d->%d' % (k, STAGE_CASE[k]): v for k, v in sorted(cases.items())},
                     {k: 'g1 s%d' % v for k, v in sorted(kinds.items())},
                     {'0x%02x' % k: v for k, v in sorted(left.items())} or 'none'))
    return out


def effects(rom, notes):
    """his 4U effects (tools/efl4u2gu.py effect_set): MEF em015_0 = PEL list 1, MEF slot mode 1 -> PEL end mode 1"""
    sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'blue_yian_kut_ku', 'tools'))
    import build_em008_01_arc as BK
    S = efl4u2gu.sources(SRC, [])
    mef_path = 'effect\\mef\\em\\%s_0' % EM4
    assert ('effect\\mef\\em\\%s_1' % EM4, T['MEF']) not in S, 'a MEF _1 appeared: convert it'
    mef = efl4u2gu.mef_records(S[(mef_path, T['MEF'])])
    # the 4U condition bits (MEF byte 0) that module/em093_slots.c s_b0 gives the core PSL gate (module/b0gate.c)
    src = open(os.path.join(ROOT, 'monsters/4u/great_jaggi/module/em093_slots.c'), encoding='utf-8').read()
    rows = re.findall(r'\{(\d+), (\d+)\}', re.search(r's_b0\[\] = \{(.*?)\};', src, re.S).group(1))
    assert [(int(i), int(b)) for i, b in rows] == [(r['id'], r['b0']) for r in mef if r['b0']], \
        'module/em093_slots.c s_b0 differs from his MEF'
    grps = sorted({r['grp'] for r in mef})
    groups = {15: 'effect\\efl\\em\\em015\\em015_%03d'}
    for g in grps:
        if g == 15: continue
        groups[g] = 'effect\\efl\\qe\\qe%03d\\qe%03d_%%03d' % (g, g)
    pel = 'effect\\pel\\em\\%su' % GU
    psl = 'effect\\psl\\enemy\\em093\\%s\\mot\\%s_%%d' % (GU, GU)
    spec = dict(arc=SRC, stage_unpacked=[], mef=mef_path, em_efl='effect\\efl\\em\\em015\\', groups=groups, extra=[],
                lmts=[(P4 + 'mot\\%s_%d' % (EM4, b), psl % b) for b in BANKS], pel=pel, soil=BK.steppe_soil(notes),
                list2=None, hide_grey_models='chunks')   # issue #6 white debris (efl4u2gu.CHUNK_MODELS)
    log = []
    out = efl4u2gu.effect_set(spec, log)
    notes.append('effects: %d entries (tools/efl4u2gu.py effect_set), %d MEF records, groups %s' % (len(out), len(mef),
                                                                                                    grps))
    notes.extend('  ' + l for l in log if not l.startswith('EFL '))
    slot2 = [(r['id'], r['interval']) for r in mef if r['slot'] == 2]   # Delex's rule: the tail's end mode stays
    notes.append('MEF slot mode 2 (repeat interval, NOT mapped: the PEL tail end mode stays; Phase 3 checks whether '
                 'a code post must repeat them): (id, interval) %s' % slot2)
    out[(pel, efl4u2gu.T['PEL'])], ids = DA.pel_slot_end(out[(pel, efl4u2gu.T['PEL'])],
                                                         {r['id'] for r in mef if r['slot'] == 1})
    notes.append('PEL list 1: end mode 1 on the %d records of MEF slot mode 1: %s' % (len(ids), ' '.join(map(str, ids))))
    # his 4U dust takes 4U's soil of each area on the Sunken Hollow (the user, 2026-12-20), unchanged elsewhere
    notes.append('4U dust on the 4U maps\' palettes: %s' % ', '.join(
        efl4u2gu.dust_to_palette(out, efl4u2gu.sources(SRC, []), keep=True)))
    fields = {17: (pel, efl4u2gu.T['PEL'])}
    fields.update({18 + b: (psl % b, efl4u2gu.T['PSL']) for b in BANKS})
    return [(p, t, d) for (p, t), d in out.items()], fields


def sound(rom, notes):
    """4U sound call, waves, bank, request (tools/snd4u2gu.py monster_entries)"""
    spec = dict(name=EM4, src=SRC, p4_wave='sound\\se\\em\\%s\\wave\\' % EM4, pg_wave='sound\\se\\em\\%s\\wav\\' % GU,
                p4_bank='sound\\se\\em\\%s\\snd_%s' % (EM4, EM4), pg_bank='sound\\se\\em\\%s\\snd_%s' % (GU, GU),
                p4_call='sound\\call\\em\\%s' % EM4, pg_call='sound\\call\\em\\%s' % GU,
                donor_arc='/nativeNX/arc/enemy/%s.arc' % DONOR, donor_name='GU Great Maccao', donor_extra=False)
    log = []
    out = snd4u2gu.monster_entries(spec, rom=rom, log=log)
    snd4u2gu.verify(out, spec)
    notes.extend(log)
    return out, {12: (spec['pg_call'], snd4u2gu.TG['CALL']), 13: (spec['pg_bank'], snd4u2gu.TG['REQ'])}


def main():
    img = open(paths.GU_MAIN, 'rb').read()
    rom = RomFS(paths.GU_ROMFS)
    _, dents = arcpack.read(rom.read('/nativeNX/arc/enemy/%s.arc' % DONOR))
    D = {(p, t): d for p, t, d in dents}
    dhash = {(DA.phash(p), t): (p, t) for p, t, _ in dents}
    dman = DA.manifest_of(img, DONOR_INDEX)
    assert {k: v for k, v in enumerate(dman) if v < -1} == SPECIAL, 'donor special fields'
    dfield = {k: (fid,) + dhash[DA.fileid_entry(img, fid)] for k, fid in enumerate(dman) if fid >= 0}
    a = alloc.monster(NAME)
    assert a['donor_index'] == DONOR_INDEX and a['em_id'] == 0x5d
    notes, own, ext, extras = [], {}, [], []
    S = {(p, t): d for p, t, d in arcpack.read(open(SRC, 'rb').read())[1]}
    hg = hagi_em093.files()
    for k in HAGI:
        _, path, typ = dfield[k]
        own[k] = (path.replace(DONOR, GU), typ); ext.append(own[k] + (hg[k],))
        assert own[k][0] != path, path
    notes.append('carves: tools/hagi_em093.py (fields 46-50)')
    ents, mod4 = model(S, rom, notes)
    ext += ents
    own[0] = (P + 'mod\\' + GU, T['MOD'])
    for b in BANKS:
        own[4 + b] = (P + 'mot\\%s_%d' % (GU, b), T['LMT'])
        ext.append(own[4 + b] + (S[(P4 + 'mot\\%s_%d' % (EM4, b), T['LMT'])],))
    cam = [k for k in S if k[1] == T['LCM']]
    assert len(cam) == 1, cam
    own[11] = (P + 'mot\\%s_cam' % GU, T['LCM']); ext.append(own[11] + (lcm4u2gu.convert(S[cam[0]]),))
    kinds = {}
    own[37] = ('enemy\\cmd_tbl\\%s_cmdtbl' % GU, T['EMC']); ext.append(own[37] + (cmd_table(S, img, notes, kinds),))
    aat_sec = area_kinds_section(kinds)
    fx, fxf = effects(rom, notes)
    ext += fx; own.update(fxf)
    snd, sndf = sound(rom, notes)
    ext += snd; own.update(sndf)
    groups = sorted({x['group'] for x in mod4['mesh_list']})
    emd = emdata4u.load_4u(EM4)['emd']
    own[3] = (P + 'mod\\' + GU, T['XFS'])
    ext.append(own[3] + (DM.visibility_xfs(emd, D[dfield[3][1:]], groups, notes),))
    for k, (path, typ, d) in data_files(mod4, notes).items():
        own[k] = (path, typ); ext.append((path, typ, d))
    afiles = area(rom, S, {kind: D[dfield[k][1:]] for k, kind in AREA_FIELDS.items()}, notes)
    for k in RENAMED:
        _, path, typ = dfield[k]
        new = path.replace(DONOR, GU)
        assert new != path, path
        if k in AREA_FIELDS:
            own[k] = (new, typ); ext.append((new, typ, afiles[AREA_FIELDS[k]]))
            notes.append('field %d: %s = donor %s\'s with GU maps %s from 4U em015 (tools/routes_native.py)' % (
                k, new, DONOR, [routes_native_maps()[s] for s, _, _ in NATIVE_MAPS]))
            continue
        if k == 44:
            own[k] = (new, typ); ext.append((new, typ, patrol_file(D[(path, typ)], notes)))
            continue
        if k == DTBPARTS_FIELD:
            own[k] = (new, typ); ext.append((new, typ, dtbparts(D[(path, typ)], emd, notes)))
            continue
        own[k] = (new, typ); ext.append((new, typ, D[(path, typ)]))
        notes.append('field %d: placeholder %s (donor %s, renamed)' % (k, path, DONOR))
    if os.path.exists(STQR_FILE):
        extras.append(('bgm_stqr', (BGM_STQR, T_STQR), open(STQR_FILE, 'rb').read()))
    else:
        notes.append('no %s yet (tools/bgm_em093.py): no theme' % STQR_FILE)
    data = {}
    for path, typ, d in ext + [x[1] + (x[2],) for x in extras]:
        assert data.get((path, typ), d) == d, 'two different files at %s' % path
        data[(path, typ)] = d

    # ---- manifest: own fields in OWN_ORDER, then the extras; the donor's kept files and special values
    base, last = a['file_ids']
    manifest, src_of, new_files, extra_ids = [-1] * 51, {}, [], {}
    assert set(own) <= set(OWN_ORDER), sorted(set(own) - set(OWN_ORDER))
    for k in [k for k in OWN_ORDER if k in own]:
        fid = base + len(new_files)
        new_files.append((fid,) + own[k]); manifest[k] = fid; src_of[k] = 'own'
    for name, key, _ in extras:
        fid = base + len(new_files)
        new_files.append((fid,) + key); extra_ids[name] = fid
    assert base + len(new_files) - 1 <= last, 'file IDs past the range: widen file_ids (%d files)' % len(new_files)
    for k in KEPT:
        manifest[k] = dfield[k][0]; src_of[k] = 'donor %s (original path + file ID)' % DONOR
    for k, v in SPECIAL.items():
        manifest[k] = v; src_of[k] = 'donor %s value %d' % (DONOR, v)
    byid = {fid: (p, t) for fid, p, t in new_files}
    drop = {(dfield[k][1], dfield[k][2]) for k in dfield if k not in KEPT}
    drop |= {(p, t) for p, t, _ in dents if p.startswith('enemy\\em085\\em085_00\\mod\\') or
             p.startswith('enemy\\em085\\em085_00\\mot\\')}
    donor_chain = [(p, t, d) for p, t, d in dents if (p, t) not in drop]
    seen, ents = set(), []
    for key in [byid[manifest[k]] for k in range(51) if manifest[k] >= 0 and k not in KEPT] + \
            [(p, t) for p, t, _ in ext] + [x[1] for x in extras]:
        if key in seen: continue
        seen.add(key); ents.append(key + (data[key],))
    rank = {T['TEX']: 0, T['MRL']: 1, T['MOD']: 2, snd4u2gu.TG['WAVE']: 4, snd4u2gu.TG['BANK']: 5,
            snd4u2gu.TG['REQ']: 6}
    ents.sort(key=lambda e: rank.get(e[1], 3))
    have = {(p, t) for p, t, _ in ents}
    ents += [(p, t, d) for p, t, d in donor_chain if (p, t) not in have]
    notes.append('arc: %d own files + %d donor chain files' % (len(have), len(ents) - len(have)))
    # PR 89 Nachtrag 4: the frenzy aura, start and overcome effects (module/frenzy.c START_ROW(0x5d, em015), his
    # class's frenzy_class_post) in his PEL u list 2 from his 4U MEF em015_0 (tools/frenzy_arc.py add_aura, Brute's way)
    import frenzy_arc
    ents, aura_notes = frenzy_arc.add_aura(GU, 15, SRC, ents)
    notes.extend(aura_notes)

    # ---- verify before writing anything
    arc = arcpack.build(ents)
    ver, back = arcpack.read(arc)
    assert ver == 0x11 and len(back) == len(ents)
    assert len({(p, t) for p, t, _ in back}) == len(back), 'duplicate entries'
    present = {(DA.phash(p), t) for p, t, _ in back}
    for k in range(51):
        fid = manifest[k]
        if fid < 0: continue
        ht = (DA.phash(byid[fid][0]), byid[fid][1]) if fid in byid else DA.fileid_entry(img, fid)
        assert ht in present, 'field %d (0x%x) not in the arc' % (k, fid)
    for p, t, d in back:
        if t == T['MOD'] and p.startswith(P): modlib.parse(d)
        if t == T['TEX'] and p.startswith(P): tex.decode(d)

    # ---- write
    out = os.path.join(MON, 'romfs/nativeNX/arc/enemy/%s.arc' % GU)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'wb').write(arc)
    fields = []
    for k in range(51):
        fid = manifest[k]
        if fid == -1:
            fields.append(dict(field=k, kind=FIELD_KIND.get(k, ''), file_id=-1)); continue
        if fid < -1:
            fields.append(dict(field=k, kind=FIELD_KIND.get(k, ''), file_id=fid, source=src_of[k])); continue
        p, t = byid[fid] if fid in byid else dhash[DA.fileid_entry(img, fid)]
        fields.append(dict(field=k, kind=FIELD_KIND.get(k, ''), file_id='0x%x' % fid, path=p, type='0x%08x' % t,
                           source=src_of.get(k, '')))
    json.dump(dict(monster='%s (Great Jaggi)' % GU, entry=NAME, donor=DONOR, file_id_base='0x%x' % base,
                   file_count=len(new_files), manifest=fields, extra={k: '0x%x' % v for k, v in extra_ids.items()},
                   files=[dict(file_id='0x%x' % f, path=p, type='0x%08x' % t, path_hash='0x%08x' % DA.phash(p))
                          for f, p, t in new_files], notes=notes),
              open(os.path.join(HERE, '%s_manifest.json' % GU), 'w', encoding='utf-8'), indent=1)
    sec = portdata.Section('FILE')
    sec.u32(base, len(new_files), *[x & 0xFFFFFFFF for x in manifest])
    for fid, p, t in new_files:
        sec.u32(DA.phash(p), t)
    print('wrote', portdata.write_section(NAME, sec))
    print('wrote', portdata.write_section(NAME, aat_sec))
    # PR 89 Nachtrag 4: op 0x8c the 4U way (module/emc4u.c): his g2 s10 / g18 s2 / s3 `8c -> 11/38` run their body as
    # in 4U (0x953b54: W+0x203 == 0, a byte GU's spawns never set; GU's 0x8a3a8 always skipped it)
    import ai4u
    print('wrote', portdata.write_section(NAME, ai4u.op8c_section()))
    print('%s: %d entries, %.1f MB -> %s; own file IDs %d (0x%x..0x%x)' % (GU, len(ents), len(arc) / 1e6, out,
                                                                          len(new_files), base, base + len(new_files) - 1))
    for n in notes: print('  ', n)


if __name__ == '__main__':
    main()
