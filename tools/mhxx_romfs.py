"""mhxx_romfs.py : the mod's quests and maps the way MHXX keeps them, in an installed mod's romfs folder.

  python3 tools/mhxx_romfs.py ROMFS      ROMFS = the mod's romfs folder (MHXX Recomp: build/mods/<mod>/romfs)

GU (the release) keeps a quest as nativeNX/loc/arc/quest/q<ID>.arc (its resources, questLink, 7 language GMDs,
questData of 369 B: tools/quest4u.py), plus loose loc/quest/questData/questData_<ID>.ext and <lang>/quest/questData/
questData_<ID>_<lang>.gmd. MHXX keeps it as nativeNX/arc/quest/q<ID>.arc with the paths under quest\\ (no loc\\), one
GMD (_jpn: MHXX's only language) and a 249-byte questData (MHXX's own quest arcs, e.g. q0000230: resources,
questLink at [count-3], questData_<ID>_jpn, questData at [count-1]), its loose names in quest/questData/ (MHXX main
0x155856f "quest\\questData\\questData_%07d", 0x1546d6e "..._%07d_%s").

questData: GU's layout up to its 7 GMD refs (+0xDF, 7 x {u32 type, char[16] "<ID>_<lang>"}), then 4 bytes and the
u16 flags (+0x16F); MHXX's is the same with one ref ("<ID>_jpn"): 0xDF + 20 + 4 + 2 = 249. The quest's text stays the
mod's English (no GU or MHXX text is touched). The release's files stay as they are.

A map's common arc: GU nativeNX/loc/arc/stage/map_com/m<NN>.arc, MHXX nativeNX/arc/stage/map_com/m<NN>.arc (MHXX main
0x154bf32 "stage\\map_com\\m%02d", no loc\\). Its entries' paths have no loc\\ in GU either (stage\\m18d\\..., table\\stage\\
...: tools/xx_archeads.py names, Speartip Crag's m29.arc, 2026-12-27), so its entries are kept as they are. Without it
MHXX finds none of an alias map's collision or SIS: a hunter runs through the walls and the camp's box. GU keeps the
whole map (GUI\\01_quest\\map\\m<NN>\\map<NN>dn, map_icon and three textures) apart, in each language's
nativeNX/<lang>/arc/stage/map_com/m<NN>_<lang>.arc under eng\\ ...; MHXX has no such arc and keeps those entries in the
common one without the language folder (its own m18.arc: xx_archeads.py names), so the English arc's entries go in
there with eng\\ cut off.

A map's area maps: GU nativeNX/<lang>/arc/stage/mapUI/m<NN>d/a<NN>_ui_<lang>.arc, MHXX nativeNX/arc/stage/mapUI/
m<NN>d/a<NN>_ui.arc (main 0x154bec9 "stage\\mapUI\\m%02dd\\a%02d_ui"), the English one with eng\\ cut off as above.
A GUI names its textures and its icon GUI by path in its string pool (header u32 [65]): GU's say eng\\GUI\\..., MHXX's
GUI\\... (xx_archeads.py paths on MHXX's m18d a00_ui.arc and the release's m29 ones). Each such string is rewritten in
place, shorter, its end padded with zeros, so no offset in the file moves. With GU's names MHXX finds neither the
arcs nor the textures, and the game stops when the area map is torn down (log: no function at 0, 2026-12-27).
"""
import os, re, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcpack

T_LINK, T_GMD, T_QD = 0x00e0bb1c, 0x242bb29a, 0x1bbfd18e     # tools/quest4u.py
T_GUI = 0x22948394
GU_QD, XX_QD, REFS = 369, 249, 0xDF


def xx_questdata(qd, sid):
    """GU's 369-byte questData -> MHXX's 249 bytes (module docstring)"""
    if len(qd) != GU_QD: raise SystemExit('questData %s: %d bytes, not GU v1.4\'s %d' % (sid, len(qd), GU_QD))
    t, name = struct.unpack_from('<I16s', qd, REFS)
    if t != T_GMD or name.split(b'\0')[0] != (sid + '_eng').encode():
        raise SystemExit('questData %s: its first text ref is %08x %r, not GU\'s English one' % (sid, t, name))
    out = qd[:REFS] + struct.pack('<I16s', T_GMD, (sid + '_jpn').encode()) + qd[REFS + 7 * 20:]
    assert len(out) == XX_QD
    return out


def xx_quest_arc(d, sid):
    """GU's quest arc -> MHXX's: resources and questLink under quest\\, the English GMD as _jpn, MHXX's questData"""
    _, ents = arcpack.read(d)
    if len(ents) < 9 or ents[-1][1] != T_QD or ents[-9][1] != T_LINK:
        raise SystemExit('q%s.arc: not GU v1.4\'s layout (questLink at [count-9], questData at [count-1])' % sid)
    gmds = {p: x for p, t, x in ents[-8:-1] if t == T_GMD}
    eng = gmds.get('eng\\quest\\questData\\questData_%s_eng' % sid)
    if eng is None: raise SystemExit('q%s.arc: no English GMD' % sid)
    strip = lambda p: p[4:] if p.startswith('loc\\') else p
    out = [(strip(p), t, x) for p, t, x in ents[:-9]]
    out += [(strip(ents[-9][0]), T_LINK, ents[-9][2]),
            ('quest\\questData\\questData_%s_jpn' % sid, T_GMD, eng),
            ('quest\\questData\\questData_%s' % sid, T_QD, xx_questdata(ents[-1][2], sid))]
    return arcpack.build(out), eng, out[-1][2]


def xx_entries(arc):
    """a GU English arc's entries the way MHXX names them: eng\\ cut off, a GUI's eng\\GUI\\ paths too (docstring)"""
    out = []
    for p, t, x in arcpack.read(open(arc, 'rb').read())[1]:
        if not p.startswith('eng\\'): raise SystemExit('%s: entry %s is not under eng\\' % (arc, p))
        if t == T_GUI:
            pool = struct.unpack_from('<I', x, 65 * 4)[0]
            x = x[:pool] + re.sub(rb'eng\\(GUI\\[\x21-\x7e]+)\0', lambda m: m.group(1) + b'\0' * 5, x[pool:])
        out.append((p[4:], t, x))
    return out


def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    nx = os.path.join(sys.argv[1], 'nativeNX')
    src = os.path.join(nx, 'loc', 'arc', 'quest')
    if not os.path.isdir(src): sys.exit('%s: no loc/arc/quest (not the mod\'s romfs folder?)' % nx)
    arcs, loose = os.path.join(nx, 'arc', 'quest'), os.path.join(nx, 'quest', 'questData')
    os.makedirs(arcs, exist_ok=True), os.makedirs(loose, exist_ok=True)
    n = 0
    for f in sorted(os.listdir(src)):
        m = re.fullmatch(r'q(\d{7})\.arc', f)
        if not m: continue
        sid = m.group(1)
        arc, eng, qd = xx_quest_arc(open(os.path.join(src, f), 'rb').read(), sid)
        open(os.path.join(arcs, f), 'wb').write(arc)
        open(os.path.join(loose, 'questData_%s.ext' % sid), 'wb').write(qd)
        open(os.path.join(loose, 'questData_%s_jpn.gmd' % sid), 'wb').write(eng)
        n += 1
    print('%d quest(s) into %s (arcs) and %s (loose)' % (n, arcs, loose))
    src, dst = os.path.join(nx, 'loc', 'arc', 'stage', 'map_com'), os.path.join(nx, 'arc', 'stage', 'map_com')
    maps = sorted(f for f in os.listdir(src) if re.fullmatch(r'm\d{2}\.arc', f)) if os.path.isdir(src) else []
    os.makedirs(dst, exist_ok=True)
    for f in maps:
        _, ents = arcpack.read(open(os.path.join(src, f), 'rb').read())
        eng = os.path.join(nx, 'eng', 'arc', 'stage', 'map_com', f[:-4] + '_eng.arc')
        if not os.path.isfile(eng): raise SystemExit('%s: missing (%s\'s whole map)' % (eng, f))
        open(os.path.join(dst, f), 'wb').write(arcpack.build(ents + xx_entries(eng)))
    print('%d map common arc(s) into %s, each with its English whole map' % (len(maps), dst))
    src, n = os.path.join(nx, 'eng', 'arc', 'stage', 'mapUI'), 0
    for d in sorted(os.listdir(src)) if os.path.isdir(src) else []:
        os.makedirs(os.path.join(nx, 'arc', 'stage', 'mapUI', d), exist_ok=True)
        for f in sorted(os.listdir(os.path.join(src, d))):
            if not re.fullmatch(r'a\d{2}_ui_eng\.arc', f): continue
            out = os.path.join(nx, 'arc', 'stage', 'mapUI', d, f[:-8] + '.arc')
            open(out, 'wb').write(arcpack.build(xx_entries(os.path.join(src, d, f))))
            n += 1
    print('%d area map arc(s) into %s' % (n, os.path.join(nx, 'arc', 'stage', 'mapUI')))


if __name__ == '__main__':
    main()
