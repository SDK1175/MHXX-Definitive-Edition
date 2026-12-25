"""xx_questdata.py : questData fields of quest arcs side by side, to compare MHXX's own with a converted one.

  python3 tools/xx_questdata.py ARC ...     MHXX quest arcs (arc/quest/q<ID>.arc)

Prints, per arc, the questData's fields by tools/quest4u.py's offsets (GU v1.4 = MHXX up to +0xDF), and the bytes
where two arcs' questData differ in the first 0x64 (header and quest settings: no text, no rewards)."""
import os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcpack

T_QD = 0x1bbfd18e
FIELDS = [('id', 0x0C, '<I'), ('type', 0x10, 'B'), ('board', 0x11, 'B'), ('stars', 0x12, 'B'), ('tier', 0x13, 'B'),
          ('stage', 0x14, 'B'), ('start area', 0x15, 'B'), ('minutes', 0x16, 'B'), ('carts', 0x17, 'B'),
          ('bgm/flags', 0x1A, 'B'), ('objective', 0x1F, 'B'), ('target', 0x20, '<H'), ('count', 0x22, '<H'),
          ('boss0 em', 0x64, '<H'), ('flags', None, '<H')]


def questdata(p):
    for path, t, d in arcpack.read(open(p, 'rb').read())[1]:
        if t == T_QD: return d
    sys.exit('%s: no questData' % p)


qds = [(os.path.basename(p), questdata(p)) for p in sys.argv[1:]]
if not qds: sys.exit(__doc__)
for name, d in qds:
    vals = []
    for f, off, fmt in FIELDS:
        off = len(d) - 2 if off is None else off
        vals.append('%s %s' % (f, struct.unpack_from(fmt, d, off)[0]))
    print('%s (%d B): %s' % (name, len(d), ', '.join(vals)))
if len(qds) > 1:
    a, b = qds[0][1], qds[1][1]
    print('differ in +0..+0x64:', ' '.join('+%x:%02x/%02x' % (i, a[i], b[i]) for i in range(0x64) if a[i] != b[i]))
