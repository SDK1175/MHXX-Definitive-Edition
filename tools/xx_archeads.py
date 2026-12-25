"""xx_archeads.py : the first 16 bytes (magic / version / counts) of each entry of the given types, arc by arc, to tell
whether a GU-made file's format is MHXX's (headers only).

  python3 tools/xx_archeads.py TYPE[,TYPE...] ARC ...      TYPE = hex DTI hash (e.g. 33a84e14 for hagi)"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcpack

if len(sys.argv) < 3: sys.exit(__doc__)
want = {int(t, 16) for t in sys.argv[1].split(',')}
for p in sys.argv[2:]:
    for path, t, d in arcpack.read(open(p, 'rb').read())[1]:
        if t in want: print('%s %08x %6d %s  %s' % (os.path.basename(p), t, len(d), d[:16].hex(' '), path))
