"""xx_archeads.py : the first 16 bytes (magic / version / counts) of each entry of the given types, arc by arc, to tell
whether a GU-made file's format is MHXX's (headers only).

  python3 tools/xx_archeads.py TYPE[,TYPE...] ARC ...      TYPE = hex DTI hash (e.g. 33a84e14 for hagi)
  python3 tools/xx_archeads.py types ARC ...               each type once per arc: count, first 8 bytes of one entry
                                                           (`*` in front: the type is in only some of the arcs)
  python3 tools/xx_archeads.py names ARC ...               each entry's path and type, arc by arc
  python3 tools/xx_archeads.py paths TYPE ARC ...          the path strings (holding a backslash) inside each entry
                                                           of type TYPE: what it names (a GUI's textures, say)"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcpack

if len(sys.argv) < 3: sys.exit(__doc__)
if sys.argv[1] == 'types':
    seen = []
    for p in sys.argv[2:]:
        kinds = {}
        for path, t, d in arcpack.read(open(p, 'rb').read())[1]:
            kinds.setdefault(t, [0, d[:8].hex(' ')])[0] += 1
        seen.append((os.path.basename(p), kinds))
    for name, kinds in seen:
        for t in sorted(kinds):
            mark = ' ' if all(t in k for _, k in seen) else '*'
            print('%s%s %08x %3d  %s' % (mark, name, t, kinds[t][0], kinds[t][1]))
    sys.exit()
if sys.argv[1] == 'names':
    for p in sys.argv[2:]:
        for path, t, d in arcpack.read(open(p, 'rb').read())[1]: print('%s %08x %s' % (os.path.basename(p), t, path))
    sys.exit()
if sys.argv[1] == 'paths':
    import re
    want = int(sys.argv[2], 16)
    for p in sys.argv[3:]:
        for path, t, d in arcpack.read(open(p, 'rb').read())[1]:
            if t != want: continue
            for m in re.finditer(rb'[\x21-\x7e]*\\[\x21-\x7e]+', d):
                print('%s %s @%x %s' % (os.path.basename(p), path, m.start(), m.group(0).decode()))
    sys.exit()
want = {int(t, 16) for t in sys.argv[1].split(',')}
for p in sys.argv[2:]:
    for path, t, d in arcpack.read(open(p, 'rb').read())[1]:
        if t in want: print('%s %08x %6d %s  %s' % (os.path.basename(p), t, len(d), d[:16].hex(' '), path))
