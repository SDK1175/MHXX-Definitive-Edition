"""xx_guidump.py : the instances of a .gui in an arc (names and links only), to compare a layout with GU's.

  python3 tools/xx_guidump.py ARC NAME      NAME = the end of the entry's path (e.g. menu_left)

Prints the header's counts, then per instance: index, ID, sibling, child, parameter count, name and its PosY
(module/wystone_ui.c's layout; gui_patch takes menu_left only with GU's: 32 instances, the last Anm_mesM_08, and
the names of its s_layout).
"""
import os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcpack

PARAMS, INSTS, STRINGS, FLOATS = 0xb4, 0xbc, 0x104, 0x110       # module/wystone_ui.c GUI_*
N_PARAM, N_INST, N_TRACK, N_KEY, N_ITRACK, IDX_TRACK = 0x38, 0x44, 0x3c, 0x40, 0x8c, 0x11c


def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    hits = [(p, d) for p, t, d in arcpack.read(open(sys.argv[1], 'rb').read())[1] if p.replace('/', '\\').endswith(sys.argv[2])]
    if len(hits) != 1: sys.exit('%s: %d entries end with %s: %s' % (sys.argv[1], len(hits), sys.argv[2], [p for p, _ in hits]))
    path, f = hits[0]
    u = lambda o: struct.unpack_from('<I', f, o)[0]
    if f[:3] != b'GUI': sys.exit('%s: not a GUI file (%r)' % (path, f[:4]))
    name = lambda o: f[u(STRINGS) + o:f.index(b'\0', u(STRINGS) + o)].decode('ascii', 'replace')
    n = u(N_INST)
    print('%s: %d instances, %d params, %d tracks (instance tracks %d from %d), %d keys, size %d'
          % (path, n, u(N_PARAM), u(N_TRACK), u(N_ITRACK), u(IDX_TRACK), u(N_KEY), u(8)))
    for i in range(n):
        a = u(INSTS) + 36 * i
        iid, _, sib, child, np, nm, cls, first = struct.unpack_from('<8I', f, a)
        posy = ''
        for p in range(first, first + np):
            q = u(PARAMS) + 20 * p
            if f[q + 4] == 2 and name(u(q + 12)) == 'PosY':
                posy = 'PosY %.1f' % struct.unpack_from('<f', f, u(FLOATS) + u(q + 16))[0]
        s = lambda v: '-' if v == 0xffffffff else str(v)
        print('%2d: id %3d sibling %3s child %3s params %2d  %-14s %s' % (i, iid, s(sib), s(child), np, name(nm), posy))


if __name__ == '__main__':
    main()
