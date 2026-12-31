"""xx_twin.py : where GU code is in your MHXX main when tools/gu2xx.tsv has no twin for it (or one to check).

  python3 tools/xx_twin.py GU [LEN]     MHXX offsets whose code looks most like GU main's [GU, GU + LEN)
                                        (LEN default 0xc0), best first, with the share of words that match

Both mains are your own dumps (dump/gu_main/mem.bin: tools/setup.py gu_code; dump/xx_main/mem.bin:
tools/setup_xx.py); only offsets and scores are printed. The words are compared with what differs between the two
games left out: branch distances, pc-relative load distances and movw / movt immediates. Windows of 4 such words
from GU's code are looked up in MHXX's, each hit votes for the start it implies, and the starts with the most votes
are scored word by word. A score near 100% is the same code; around 60-80% the same function changed a little (the
reward box's screens, issue #8 of the report site); below that, check by hand.
"""
import os, struct, sys
from array import array

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths, xx

CODE_END = 0x13f0000   # main's .text ends before this in both games (xx_query.py)


def masked(words):
    out = array('I', words)
    for i, w in enumerate(out):
        if w >> 28 == 0xF: continue
        if (w & 0x0E000000) == 0x0A000000: out[i] = w & 0xFF000000                       # b / bl: the distance
        elif (w & 0x0E0F0000) == 0x040F0000: out[i] = w & 0xFFFFF000                     # ldr / str [pc, #imm]
        elif (w & 0x0FF00000) in (0x03000000, 0x03400000): out[i] = w & 0xFFF0F000       # movw / movt #imm
    return out


def load(path, what):
    if not os.path.exists(path): raise SystemExit('%s: missing (%s)' % (path, what))
    m = open(path, 'rb').read()
    return array('I', m[:min(len(m), CODE_END) & ~3])


def main():
    if len(sys.argv) not in (2, 3): sys.exit(__doc__)
    gu, n = int(sys.argv[1], 16), int(sys.argv[2], 16) if len(sys.argv) == 3 else 0xc0
    if gu & 3 or not 0x10 <= n <= 0x1000: sys.exit('GU must be a word offset, LEN 0x10 to 0x1000')
    g = load(paths.GU_MAIN, 'tools/setup.py gu_code')
    x = load(os.path.join(os.path.dirname(xx.INFO), 'mem.bin'), 'tools/setup_xx.py <your MHXX ExeFS>')
    want = masked(g[gu // 4: gu // 4 + n // 4])
    xm = masked(x).tobytes()
    votes = {}
    for i in range(len(want) - 3):
        key = want[i:i + 4].tobytes()
        if key == bytes(16): continue
        at = xm.find(key)
        hits = 0
        while at != -1 and hits < 200:                  # (a common 4-word run says little: at most 200 hits)
            if not at & 3:
                s = at - 4 * i
                votes[s] = votes.get(s, 0) + 1
                hits += 1
            at = xm.find(key, at + 4)
    if not votes: return print('no MHXX code shares a 4-word run with GU %x' % gu)
    best = sorted(votes, key=lambda s: -votes[s])[:8]
    scored = []
    for s in best:
        if s < 0: continue
        have = array('I', xm[s:s + len(want) * 4])
        same = sum(1 for a, b in zip(want, have) if a == b)
        scored.append((same / len(want), votes[s], s))
    for share, v, s in sorted(scored, reverse=True):
        print('MHXX %x: %3.0f%% of %d words, %d votes' % (s, 100 * share, len(want), v))


if __name__ == '__main__':
    main()
