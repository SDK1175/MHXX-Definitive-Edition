"""xx_query.py : questions about your own MHXX main for the MHXX build (dump/xx_main/mem.bin), answered with offsets only.

  python3 tools/xx_query.py calls LO HI     the b / bl targets of the code at MHXX offsets [LO, HI)
  python3 tools/xx_query.py callers T       the b / bl at any offset of main's code that reach T
"""
import os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xx


def branches(m, lo, hi):
    for a in range(lo, hi, 4):
        w = struct.unpack_from('<I', m, a)[0]
        if (w >> 28) != 0xF and (w & 0x0E000000) == 0x0A000000:
            off = w & 0xFFFFFF
            if off & 0x800000: off -= 0x1000000
            yield a, 'bl' if w & 0x01000000 else 'b', a + 8 + 4 * off


def main():
    m = open(os.path.join(os.path.dirname(xx.INFO), 'mem.bin'), 'rb').read()
    if sys.argv[1:2] == ['calls'] and len(sys.argv) == 4:
        for a, k, t in branches(m, int(sys.argv[2], 16), int(sys.argv[3], 16)): print('%x %s %x' % (a, k, t))
    elif sys.argv[1:2] == ['callers'] and len(sys.argv) == 3:
        t = int(sys.argv[2], 16)
        for a, k, tt in branches(m, 0, min(len(m), 0x13f0000)):
            if tt == t: print('%x %s %x' % (a, k, t))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
