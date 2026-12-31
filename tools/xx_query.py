"""xx_query.py : questions about your own MHXX main for the MHXX build (dump/xx_main/mem.bin), answered with offsets only.

  python3 tools/xx_query.py calls LO HI     the b / bl targets of the code at MHXX offsets [LO, HI)
  python3 tools/xx_query.py callers T       the b / bl at any offset of main's code that reach T
  python3 tools/xx_query.py words LO HI     the words at [LO, HI) (at most 0x1000 bytes: a function), for a disassembler
  python3 tools/xx_query.py strings TEXT    main's ASCII strings holding TEXT (at most 40), with their offsets
  python3 tools/xx_query.py table AT STRIDE the number of STRIDE-byte records from AT up to the first all-zero one
  python3 tools/xx_query.py value V         the movw / movt pairs and literal words of main's code making V (at most 40)
  python3 tools/xx_query.py rtti F          the vtables holding function F: slot and class name (RTTI, vtable[-1])
  python3 tools/xx_query.py refs T          the code that makes address T pc-relative (add rD, pc, rY / ldr rD, [pc, rY])
  python3 tools/xx_query.py vtables NAME    the classes whose RTTI name holds NAME: each vtable and its slots' functions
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
    elif sys.argv[1:2] == ['words'] and len(sys.argv) == 4:
        lo, hi = int(sys.argv[2], 16), int(sys.argv[3], 16)
        if not 0 < hi - lo <= 0x1000: sys.exit("words: at most 0x1000 bytes")
        for a in range(lo & ~3, hi, 16):
            print('%x: %s' % (a, ' '.join('%08x' % struct.unpack_from('<I', m, b)[0] for b in range(a, min(a + 16, hi), 4))))
    elif sys.argv[1:2] == ['strings'] and len(sys.argv) == 3:
        import re
        want, k = sys.argv[2].encode(), 0
        for mm in re.finditer(rb'[\x20-\x7e]{4,}', m):
            if want in mm.group(0) and k < 40:
                print('%x %s' % (mm.start(), mm.group(0).decode()))
                k += 1
    elif sys.argv[1:2] == ['table'] and len(sys.argv) == 4:
        at, stride, n = int(sys.argv[2], 16), int(sys.argv[3], 16), 0
        while at + stride <= len(m) and any(m[at:at + stride]): at, n = at + stride, n + 1
        print('%d (0x%x) records, the first zero one at %x' % (n, n, at))
    elif sys.argv[1:2] == ['value'] and len(sys.argv) == 3:
        v, k = int(sys.argv[2], 16), 0
        imm16 = lambda w: (w >> 4) & 0xF000 | w & 0xFFF
        for a in range(0, min(len(m), 0x13f0000) - 4, 4):
            w = struct.unpack_from('<I', m, a)[0]
            hit = w == v
            if (w & 0x0FF00000) == 0x03000000 and imm16(w) == v & 0xFFFF:      # movw rd, #lo
                if v >> 16 == 0: hit = True
                else:
                    for b in range(a + 4, a + 0x20, 4):                     # its movt rd, #hi a few words on
                        u = struct.unpack_from('<I', m, b)[0]
                        if (u & 0x0FF0F000) == (0x03400000 | (w & 0xF000)) and imm16(u) == v >> 16: hit = True
            if hit and k < 40:
                print('%x: %08x' % (a, w))
                k += 1
    elif sys.argv[1:2] == ['rtti'] and len(sys.argv) == 3:
        f, code = int(sys.argv[2], 16), lambda v: 0 < v < 0x13f0000 and not v & 3
        def name(ti):                    # typeinfo = [vptr][name pointer]
            if not 0 < ti <= len(m) - 8: return None
            n = struct.unpack_from('<I', m, ti + 4)[0]
            e = m.find(b'\0', n) if 0 < n < len(m) else -1
            s = m[n:e] if e > 0 else b''
            return s.decode() if 2 < len(s) < 200 and all(32 < c < 127 for c in s) else None
        i = m.find(struct.pack('<I', f), 0x13f0000)
        while i != -1:
            if not i & 3:                # back over the slots to the typeinfo pointer
                j = i - 4
                while j > i - 4 * 600 and code(struct.unpack_from('<I', m, j)[0]): j -= 4
                print('%x: slot %d of a vtable at %x, class %s' % (i, (i - j - 4) // 4, j + 4,
                                                                  name(struct.unpack_from('<I', m, j)[0])))
            i = m.find(struct.pack('<I', f), i + 1)
    elif sys.argv[1:2] == ['refs'] and len(sys.argv) == 3:
        # MHXX's code makes addresses pc-relative (value can't see them): `add rD, pc, rY` (the address) and
        # `ldr rD, [pc, rY]` (a word loaded from it), rY loaded a few instructions before by `ldr rY, [pc, #imm]` or a
        # movw / movt pair. Prints each instruction whose address (or loaded slot) is T
        from array import array
        t, k = int(sys.argv[2], 16), 0
        w = array('I', m[:min(len(m), 0x13f0000) & ~3])  # (little-endian words, as the Switch and a PC both are)
        for i, ins in enumerate(w):
            if (ins & 0x0FFF0FF0) != 0x008F0000 and (ins & 0x0FFF0FF0) != 0x079F0000: continue
            b = i * 4
            if ins >> 28 == 0xF: continue
            ry, lit = ins & 0xF, None
            for j in range(1, 13):           # back to what loaded rY
                a = b - 4 * j
                if a < 0: break
                u = w[a // 4]
                if (u & 0x0F7F0000) == 0x051F0000 and (u >> 12) & 0xF == ry:          # ldr rY, [pc, #imm]
                    at = a + 8 + ((u & 0xFFF) if u & 0x00800000 else -(u & 0xFFF))
                    lit = struct.unpack_from('<I', m, at)[0] if 0 <= at < len(m) - 4 else None
                    break
                if (u & 0x0FF00000) == 0x03400000 and (u >> 12) & 0xF == ry:          # movt rY, #hi: its movw before
                    for jj in range(1, 8):
                        v = w[(a - 4 * jj) // 4]
                        if (v & 0x0FF00000) == 0x03000000 and (v >> 12) & 0xF == ry:
                            lit = ((u >> 4) & 0xF000 | u & 0xFFF) << 16 | (v >> 4) & 0xF000 | v & 0xFFF
                            break
                    break
                if (u & 0x0FF00000) == 0x03000000 and (u >> 12) & 0xF == ry:          # movw rY alone
                    lit = (u >> 4) & 0xF000 | u & 0xFFF
                    break
            if lit is None: continue
            addr = (b + 8 + lit) & 0xFFFFFFFF
            if addr == t and k < 60:
                print('%x: %s %x' % (b, 'add (address)' if (ins & 0x0FFF0FF0) == 0x008F0000 else 'ldr (word from)', t))
                k += 1
    elif sys.argv[1:2] == ['vtables'] and len(sys.argv) == 3:
        # the other way round from rtti: the classes whose RTTI name holds NAME, each vtable with its slots' functions
        want, code = sys.argv[2].encode(), lambda v: 0 < v < 0x13f0000 and not v & 3
        seen, k = set(), 0
        at = m.find(want, 0x13f0000)
        while at != -1 and k < 20:
            s = m.rfind(b'\0', 0, at) + 1          # the name's first byte (a mangled name: 21cMonNyanProcResultBox)
            e = m.find(b'\0', at)
            if s not in seen and all(32 < c < 127 for c in m[s:e]):
                seen.add(s)
                p = m.find(struct.pack('<I', s), 0x13f0000)
                while p != -1:                     # typeinfo = [vptr][name pointer]: the pointer to the name is +4
                    if not p & 3:
                        ti = p - 4
                        q = m.find(struct.pack('<I', ti), 0x13f0000)
                        while q != -1:             # vtable[-1] is the typeinfo; slot 0 follows it
                            if not q & 3 and code(struct.unpack_from('<I', m, q + 4)[0]):
                                slots = []
                                for j in range(q + 4, q + 4 + 4 * 80, 4):
                                    v = struct.unpack_from('<I', m, j)[0]
                                    if not code(v): break
                                    slots.append('%x' % v)
                                print('%s: vtable at %x, %d slots: %s' % (m[s:e].decode(), q + 4, len(slots), ' '.join(slots)))
                                k += 1
                            q = m.find(struct.pack('<I', ti), q + 1)
                    p = m.find(struct.pack('<I', s), p + 1)
            at = m.find(want, at + 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
