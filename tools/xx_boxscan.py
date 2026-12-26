"""xx_boxscan.py : MHXX code outside the GU-shared ranges that reaches the Item Box or the Equipment Box (offsets only).

  python3 tools/xx_boxscan.py

The box expansion (module/build.py ITEM_BOX_*, EQUIP_BOX_*, MYSET_*) was checked against every GU function that
reaches the boxes (notes/item-box.md, notes/equip-box.md). MHXX code in the C rows of tools/gu2xx.tsv is GU's
instruction for instruction; only the gaps between them (MHXX's own code) were never looked at. This lists, in
those gaps: bl calls into the boxes' methods and the box-upgrade count 0x525878 (GU addresses, as their MHXX
twins), and mov / movw / add / sub / cmp immediates equal to the boxes' sizes and offsets. Only these shapes are
found: an offset built by arithmetic or held in a literal pool, or a call through a pointer, is not.
"""
import os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xx

ITEMBOX = (0x198da8, 0x19b394)          # GU sItemBox's methods (tools/study/item_box_scan.py)
EQUIPBOX = (0x140af0, 0x14b900)         # GU sEquipBox's (tools/study/equip_box_scan.py)
UPGRADES = 0x525878                     # GU: box upgrades of sUserInfo
ITEM_OFFSETS = {0x240a, 0x47fa, 0x59f2, 0x59d8, 0x62f0, 0x62f4, 0x23f0, 0x47e0, 0x72e4, 0x8fc, 0x8fb, 0x8fd}
EQUIP_OFFSETS = {0x3fbf4, 0x157dc, 0x35b7c, 0x3e04c, 2000, 1999, 16000}


def imm_of(w):
    """(kind, value) of a mov / movw / add / sub / cmp with an immediate, else None"""
    if (w & 0x0FF00000) == 0x03000000:
        return 'movw', (w >> 4) & 0xF000 | w & 0xFFF
    if (w & 0x0E000000) == 0x02000000:
        op = (w >> 21) & 15
        if op in (2, 4, 10, 13):
            r, v = (w >> 8) & 15, w & 0xFF
            return {2: 'sub', 4: 'add', 10: 'cmp', 13: 'mov'}[op], ((v >> 2 * r) | (v << (32 - 2 * r))) & 0xFFFFFFFF
    return None


def main():
    if len(sys.argv) != 1: sys.exit(__doc__)
    m = open(os.path.join(os.path.dirname(xx.INFO), 'mem.bin'), 'rb').read()
    rows = sorted((x, x + n) for _, x, n in xx.CODE)
    gaps, at = [], rows[0][0]
    for lo, hi in rows:
        if lo > at: gaps.append((at, lo))
        at = max(at, hi)
    t = lambda a: xx.twin(a)
    ibox = (t(ITEMBOX[0]), t(ITEMBOX[1] - 4) + 4)
    ebox = (t(EQUIPBOX[0] + 0xc), t(EQUIPBOX[1] - 4) + 4)     # (0x140af0..0x140afc: no twin, newInstance starts after)
    upg = t(UPGRADES)
    print('MHXX: item box methods %x..%x, equipment box %x..%x, upgrades %x; %d gaps, %d bytes'
          % (ibox + ebox + (upg, len(gaps), sum(b - a for a, b in gaps))))
    hits = 0
    for lo, hi in gaps:
        for a in range(lo, hi, 4):
            w = struct.unpack_from('<I', m, a)[0]
            what = None
            if (w & 0x0F000000) == 0x0B000000 and w >> 28 != 15:
                off = w & 0xFFFFFF
                d = a + 8 + 4 * (off - ((off & 0x800000) << 1))
                if ibox[0] <= d < ibox[1]: what = 'bl item box %x' % d
                elif ebox[0] <= d < ebox[1]: what = 'bl equipment box %x' % d
                elif d == upg: what = 'bl upgrades %x' % d
            else:
                k = imm_of(w)
                if k and k[1] in ITEM_OFFSETS: what = '%s #%#x (item box)' % k
                elif k and k[1] in EQUIP_OFFSETS: what = '%s #%#x (equipment box)' % k
            if what:
                hits += 1
                print('%x: %08x %s   (gap %x..%x)' % (a, w, what, lo, hi))
    print('%d hit(s)' % hits)


if __name__ == '__main__':
    main()
