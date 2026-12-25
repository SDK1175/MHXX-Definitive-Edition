"""xx_vtable.py : a GU vtable's slots against your MHXX's twin of it, for the MHXX build (offsets only).

  python3 tools/xx_vtable.py VT N    GU vtable address point VT with N slots (uFestaEnemy: 1734d44 286)

Each MHXX slot word is turned back into GU's offset through the C rows of tools/gu2xx.tsv. With GU's main
(dump/gu_main/mem.bin, tools/paths.py GU_MAIN) every slot is compared with GU's own word; without it, the slots
with no GU twin are listed. A class built from GU slot numbers (em093.c and the other own classes) is right on
MHXX only if every slot it overrides holds the same function in both games.
"""
import os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths, xx


def back(o):
    """GU's offset of MHXX's code offset o, None when no C row holds it"""
    for g, x, n in xx.CODE:
        if x <= o < x + n: return g + o - x
    return None


def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    vt, n = int(sys.argv[1], 16), int(sys.argv[2])
    m = open(os.path.join(os.path.dirname(xx.INFO), 'mem.bin'), 'rb').read()
    at = xx.xx(vt, 'vtable')
    words = struct.unpack_from('<%dI' % (n + 4), m, at)
    gu = None
    if os.path.exists(paths.GU_MAIN):
        with open(paths.GU_MAIN, 'rb') as f:
            g = f.read()
        gu = struct.unpack_from('<%dI' % (n + 4), g, vt)
    print('vtable GU %x -> MHXX %x, %d slots; GU main %s' % (vt, at, n, 'found' if gu else 'missing'))
    bad = 0
    for i in range(n + 4):
        w, b = words[i], back(words[i])
        tail = ' (past the slot count)' if i >= n else ''
        if gu:
            if xx.twin(gu[i]) != w:
                bad += 1
                print('slot %d: MHXX %x (GU %s) != GU %x%s' % (i, w, '%x' % b if b is not None else '-', gu[i], tail))
        elif b is None:
            bad += 1
            print('slot %d: MHXX %x has no GU twin%s' % (i, w, tail))
    print('%d slot(s) differ' % bad)


if __name__ == '__main__':
    main()
