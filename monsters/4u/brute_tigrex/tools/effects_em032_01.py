"""effects_em032_01.py : Brute Tigrex's own motion effects for build_em032_01_arc.py: his PEL u (manifest field 17) =
GU em032_00u + his 4U MEF em012_1 records in list 1, and his PSL of motion bank 2 (field 20) = GU's bank-2 PSL + the
slots that play them. The frenzy aura goes in afterwards (build_em032_01_arc.py: tools/frenzy_arc.py add_aura, MEF
family em011_0, which em012.arc ships). C = read in code / data, S = strong, G = guess. 4U = MH4U v1.1, GU = MHGU 1.4.
Emerald Congalala's effects_em021_01.py is the template (his_psl, psl_entries, psl_build).

His motion effects (C, 2026-12-14, scratch mef.py): 4U em012.arc's own MEF em012_1 has four records, kind 5, group 12
(effect\\efl\\em\\em012\\em012_%03d, his own EFLs: em012.arc ships em012_000 and em012_002), flags 545:
  2001  file 0, element k 0, joint -1, offset (0, 0, 800)
  2002  file 0, element k 1, joint -1, offset (0, 0, 800)
  2003  file 2, joint 3
  2004  file 0, element k 0, joint -1, offset (0, 0, 900)
Tigrex's motions (4U em011_2, shipped in em012.arc byte for byte) name them in their effect event slots (lmt_events):
bank 2 anim 11 (0x20b) 2003 from frame 92, anim 12 (0x20c) 2001 from frame 37 and 2002 from frame 120, anim 31 (0x21f)
2003 from frame 92, anim 40 (0x228) 2004 from frame 42 (asserted in his_psl). Tigrex's own MEF em011_x has none of
those ids (asserted), so in 4U only Brute plays them. GU em032_00's PSL bank 2 has 31 entries (no 31 / 40) and no slot
for them, GU's PEL u no record with those ids (asserted). So his PEL u list 1 gets the four records on his converted
EFLs (4U paths: no GU file uses effect\\efl\\em\\em012), and his bank-2 PSL is GU's with those slots added at 4U's
frames (PSL kind 4 = PEL u list 1, Red Khezu's KIND_U1); GU's own slots on the same animations stay (the user's rule:
where GU has the animation, GU's effects and tracks stay, the monster's own effects come on top). Effect colour: the
converter's default soil (G: whether em012_000 / 002 take the area colour is not checked; Kut-Ku's steppe_soil rule not
applied, his quests are on four maps). hide_grey_models 'chunks' (issue #6) as every port.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths   # noqa: E402
sys.path.insert(0, paths.GU_PY)
import arcpack, efl4u2gu   # noqa: E402

SRC_4U = os.path.join(ROOT, 'dump', '4u', 'romfs', 'data', 'em012.arc')
SRC_4U_TIGREX = os.path.join(ROOT, 'dump', '4u', 'romfs', 'data', 'em011.arc')
BS = '\\'
T_PEL, T_PSL, T_LMT, T_MEF = 0x5A525C16, 0x254309C9, 0x76820D81, efl4u2gu.T['MEF']
PEL_GU, PEL_U = BS.join(['effect', 'pel', 'em', 'em032_00u']), BS.join(['effect', 'pel', 'em', 'em032_01u'])
PEL_FIELD = 17
PSL_FIELD = {2: 20}                              # manifest fields 18..23 = PSLs of banks 0..5
LMT_FIELD = {2: 6}                               # fields 4..9 = motion lists 0..5
PSL_GU = BS.join(['effect', 'psl', 'enemy', 'em032', 'em032_00', 'mot', 'em032_00_%d'])
PSL_OURS = BS.join(['effect', 'psl', 'enemy', 'em032', 'em032_01', 'mot', 'em032_01_%d'])
LMT_4U = BS.join(['enemy', 'em011', 'mot', 'em011_%d'])
MEF_HIS = BS.join(['effect', 'mef', 'em', 'em012_1'])
EM_EFL = BS.join(['effect', 'efl', 'em', 'em012', ''])
EFX_GROUPS = {12: EM_EFL + 'em012_%03d'}
MEF_IDS = (2001, 2002, 2003, 2004)
# 4U event slots of em012_1 ids (C, lmt_events of em011_2): (bank, anim) -> {id: first frame}
MEF_SLOTS = {(2, 11): {2003: 92}, (2, 12): {2001: 37, 2002: 120}, (2, 31): {2003: 92}, (2, 40): {2004: 42}}
KIND_U1 = 4                                      # PSL kind: PEL u list 1 (Red Khezu's effects_em003_01.py, C)
ENTRY_DATA = 0x144
REC_ID = 2 + 0x30


def records(n, body):
    """[[path, bytearray 162 B]] of a PEL list"""
    out, i = [], 0
    for _ in range(n):
        L = body[i]
        out.append([body[i + 1:i + 1 + L].decode('ascii'), bytearray(body[i + 1 + L:i + 1 + L + 162])])
        i += 1 + L + 162
    assert i == len(body), 'PEL list layout'
    return out


def body(recs): return b''.join(bytes([len(p)]) + p.encode('ascii') + bytes(r) for p, r in recs)
def rid(r): return struct.unpack_from('<H', r, REC_ID)[0]


def psl_entries(d):
    """[(header 16 B, data 0x144 B, runs [(bits, frames)]) or None] of a PSL v2 (Red Khezu's effects_em003_01.py)"""
    assert d[:4] == b'PSL\0' and struct.unpack_from('<H', d, 4)[0] == 2, 'not a PSL v2'
    n = struct.unpack_from('<H', d, 6)[0]
    out = []
    for o in struct.unpack_from('<%dI' % n, d, 8):
        if not o:
            out.append(None); continue
        head = bytearray(d[o:o + 16])
        da = struct.unpack_from('<I', head, 8)[0]
        head[8:12] = bytes(4)
        nr, ra = struct.unpack_from('<II', d, da + ENTRY_DATA)
        out.append((bytes(head), d[da:da + ENTRY_DATA], [struct.unpack_from('<II', d, ra + 8 * k) for k in range(nr)]))
    return out


def psl_build(entries):
    """a PSL v2 from psl_entries' form (efl4u2gu.build_psl's layout)"""
    n = len(entries)
    pos = (8 + 4 * n + 15) & ~15
    offs, blob = [], bytearray()
    for e in entries:
        if not e:
            offs.append(0); continue
        head, data, runs = e
        ent_at = pos + len(blob)
        data_at = ent_at + 16
        ev_at = data_at + len(data) + 8
        h = bytearray(head)
        struct.pack_into('<I', h, 8, data_at)
        blob += h + data + struct.pack('<II', len(runs), ev_at) + b''.join(struct.pack('<II', b, f) for b, f in runs)
        while len(blob) % 16: blob += b'\0'
        offs.append(ent_at)
    head = b'PSL\0' + struct.pack('<HH', 2, n) + struct.pack('<%dI' % n, *offs)
    return head + b'\0' * (pos - len(head)) + bytes(blob)


def expand(runs):
    out = []
    for b, f in runs: out += [b] * f
    return out


def compress(bits):
    runs = []
    for b in bits:
        if runs and runs[-1][0] == b: runs[-1][1] += 1
        else: runs.append([b, 1])
    return [tuple(r) for r in runs]


def lmt_frames(d, i):
    import lmt
    o = lmt.anims(d)[i]
    assert o, ('no animation', i)
    return struct.unpack_from('<I', d, o + 8)[0]


def his_psl(bank, gu_psl, gu_lmt, S, notes):
    """GU's PSL of a bank with his em012_1 slots added where 4U's motions play them (docstring); entries past GU's
    count are added (GU's bank 2 has 31)"""
    ev4 = efl4u2gu.lmt_events(S[(LMT_4U % bank, T_LMT)])
    ents = psl_entries(gu_psl)
    n_gu = len(ents)
    template = next(e for e in ents if e)[0]
    for (b, a), want in sorted(MEF_SLOTS.items()):
        if b != bank: continue
        i, frames, remap, evs = ev4[a]
        assert frames == lmt_frames(gu_lmt, a), ('GU\'s animation length differs from 4U\'s', bank, a)
        on4 = expand(evs)
        mine = [(k, r) for k, r in enumerate(remap) if r in MEF_IDS]
        first = {}
        for k, r in mine:
            first[r] = next(f for f, bits in enumerate(on4) if bits >> k & 1)
        assert first == want, ('4U em011_%d anim %d plays other em012_1 slots now' % (bank, a), first)
        while len(ents) <= a: ents.append(None)
        had = ents[a] is not None
        if had:
            head, data, runs = ents[a]
            gbits = expand(runs)
        else:
            head = bytearray(template)
            struct.pack_into('<I', head, 0, frames)
            head, data, gbits = bytes(head), bytes(ENTRY_DATA), [0] * (frames - 1)   # GU's runs total frames - 1
        assert struct.unpack_from('<I', head, 0)[0] == frames
        mask = struct.unpack_from('<I', data, 0)[0]
        ids = list(struct.unpack_from('<32H', data, 4))
        kinds = list(struct.unpack_from('<32I', data, 68))
        free = [k for k in range(32) if not mask >> k & 1]
        assert len(free) >= len(mine), ('no free PSL slots', bank, a)
        added = []
        for (k4, r), kg in zip(mine, free):
            mask |= 1 << kg
            ids[kg], kinds[kg] = r, KIND_U1
            for f in range(len(gbits)):
                if f < len(on4) and on4[f] >> k4 & 1: gbits[f] |= 1 << kg
            added.append((r, kg))
        d = bytearray(data)
        struct.pack_into('<I', d, 0, mask)
        struct.pack_into('<32H', d, 4, *ids)
        struct.pack_into('<32I', d, 68, *kinds)
        ents[a] = (head, bytes(d), compress(gbits))
        notes.append('  PSL bank %d anim %d (%#x): %s entry + em012_1 slots %s (4U frames %s)' % (
            bank, a, 0x100 * bank + a, 'GU\'s' if had else 'new', added, want))
    out = psl_build(ents)
    assert psl_entries(out) == ents, 'PSL round trip'
    notes.append('  PSL bank %d: %d entries (GU %d)' % (bank, len(ents), n_gu))
    return out


def check_4u(S):
    recs = efl4u2gu.mef_records(S[(MEF_HIS, T_MEF)])
    assert [r['id'] for r in recs] == list(MEF_IDS) and all(r['kind'] == 5 and r['grp'] == 12 for r in recs), \
        'em012_1 records changed'
    _, s11 = arcpack.read(open(SRC_4U_TIGREX, 'rb').read())
    for p, t, d in s11:
        if t == T_MEF:
            assert not {r['id'] for r in efl4u2gu.mef_records(d)} & set(MEF_IDS), ('Tigrex\'s MEF %s has an em012_1 id' % p)
    return recs


def effects(gfile, gman_path, notes):
    """([(path, type, data)] of his converted files (before the PEL u in the arc), [his PEL u and PSL] (after the GU
    files they name), {manifest field: (path, type)}). gman_path(k) = GU em032_00's (path, type) of field k."""
    S = dict(efl4u2gu.sources(SRC_4U, []))
    check_4u(S)
    assert gman_path(PEL_FIELD) == (PEL_GU, T_PEL), 'manifest field 17 is no longer GU em032_00u'
    gu_lists = efl4u2gu.pel_lists(gfile(PEL_FIELD))
    have = {rid(r) for k in (0, 1, 2) for _, r in records(*gu_lists[k])}
    assert not set(MEF_IDS) & have, 'GU\'s PEL u has one of his ids'
    spec = dict(arc=SRC_4U, stage_unpacked=[], mef=MEF_HIS, em_efl=EM_EFL, groups=EFX_GROUPS, extra=[], lmts=[],
                pel=PEL_U, soil=efl4u2gu.M19A03_AREA_SOIL, list2=gu_lists[2], hide_grey_models='chunks',
                mef_rotation=True)
    log = []
    out = efl4u2gu.effect_set(spec, log)
    # 4U's night soil on the night Dunes (Black Diablos' 11378; the user, 2026-12-20), unchanged elsewhere
    notes.append('4U dust on the night Dunes\' palette: %s' % ', '.join(
        efl4u2gu.dust_to_palette(out, efl4u2gu.sources(SRC_4U, []), keep=True)))
    mine = efl4u2gu.pel_lists(out.pop((PEL_U, T_PEL)))
    assert mine[2] == gu_lists[2] and mine[1][0] == len(MEF_IDS), 'his PEL records'
    l1 = records(*gu_lists[1]) + records(*mine[1])
    pel = gfile(PEL_FIELD)[:8] + struct.pack('<I', gu_lists[0][0]) + gu_lists[0][1] + \
        struct.pack('<I', len(l1)) + body(l1) + struct.pack('<I', gu_lists[2][0]) + gu_lists[2][1]
    back = efl4u2gu.pel_lists(pel)
    assert back[0] == gu_lists[0] and back[2] == gu_lists[2] and \
        [rid(r) for _, r in records(*back[1])] == [rid(r) for _, r in records(*gu_lists[1])] + list(MEF_IDS)
    files = [(p, t, d) for (p, t), d in out.items()]
    late = [(PEL_U, T_PEL, pel)]
    fields = {PEL_FIELD: (PEL_U, T_PEL)}
    for bank, k in PSL_FIELD.items():
        assert gman_path(k) == (PSL_GU % bank, T_PSL), ('field %d is no longer GU\'s bank-%d PSL' % (k, bank))
        assert gman_path(LMT_FIELD[bank])[1] == T_LMT
        late.append((PSL_OURS % bank, T_PSL, his_psl(bank, gfile(k), gfile(LMT_FIELD[bank]), S, notes)))
        fields[k] = (PSL_OURS % bank, T_PSL)
    notes.append('effects: PEL u %s = GU em032_00u (lists %d / %d / %d) + em012_1 %s in list 1; PSL bank 2 = GU\'s + '
                 'his slots; %d converted 4U files %s' % (PEL_U, gu_lists[0][0], gu_lists[1][0], gu_lists[2][0],
                                                          list(MEF_IDS), len(files),
                                                          sorted(p.split(BS)[-1] for p, _, _ in files)))
    notes += ['  ' + l for l in log]
    return files, late, fields
