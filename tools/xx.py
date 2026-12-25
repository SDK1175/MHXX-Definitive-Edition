"""xx.py : MHGU 1.4 main offsets -> MHXX 1.5.1 main offsets (tools/gu2xx.tsv), for the MHXX build.

The code keeps GU's offsets (they are what the notes and the upstream mod name); the build turns each into MHXX's:
  xx(gu)            MHXX's offset of GU's main + gu, or SystemExit naming it
  header(srcs)      module/out/xx.h: XX(o) for the C side (game.h MAIN): a constant o becomes MHXX's at compile
                    time, through the ranges the sources' constants fall in; a constant with no twin stops the
                    compile at its use (xx_bad_const); a value known only at run time (a variable, or a GU offset
                    a data file carries) goes through xx_rt (xx.c), over every row
"""
import bisect, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, 'gu2xx.tsv')
GLOBAL_SLACK = 0x40   # an address up to 0x40 past a global object's last one is still that object's (gucompat.c)


def _load():
    code, glob_, hand = [], [], {}
    with open(TABLE, encoding='utf-8') as f:
        for n, line in enumerate(f, 1):
            p = line.split()
            if not p or p[0].startswith('#'): continue
            try:
                v = [int(x, 16) for x in p[1:]]
            except ValueError:
                raise SystemExit('%s:%d: not hex: %s' % (TABLE, n, line.strip()))
            if p[0] == 'C' and len(v) == 3: code.append(tuple(v))
            elif p[0] == 'G' and len(v) == 3: glob_.append(tuple(v))
            elif p[0] == 'M' and len(v) == 2: hand[v[0]] = v[1]
            else: raise SystemExit('%s:%d: not a C / G / M row: %s' % (TABLE, n, line.strip()))
    code.sort(), glob_.sort()
    return code, glob_, hand


CODE, GLOBAL, HAND = _load()
_CK, _GK = [c[0] for c in CODE], [g[0] for g in GLOBAL]

# GU's PLT stubs the module calls (the imports' order differs between the games): GU stub -> the import's mangled
# name or a part of it naming one import of MHXX's (dump/xx_main/info.json plt, tools/setup_xx.py)
GU_PLT = {
    0x13efd70: 'atan2f', 0x13efde8: 'sinf', 0x13efdf4: 'cosf',
    0x13f0424: '_ZN2nn2fs10DeleteFileE', 0x13f043c: '_ZN2nn2fs11GetFileSizeE', 0x13f0448: '_ZN2nn2fs8ReadFileEP',
    0x13f0454: '_ZN2nn2fs9WriteFileE', 0x13f0460: '_ZN2nn2fs9FlushFileE', 0x13f046c: '_ZN2nn2fs9CloseFileE',
    0x13f049c: '_ZN2nn2fs12GetEntryTypeE', 0x13f04a8: '_ZN2nn2fs10CreateFileE', 0x13f04b4: '_ZN2nn2fs8OpenFileE',
    0x13f0db4: '_ZN2nn2fs14CommitSaveDataE',
    0x13f02e0: '_ZN2nn6socket10InitializeE', 0x13f0508: '_ZN2nn6socket6SocketE', 0x13f0514: '_ZN2nn6socket12GetLastErrnoE',
    0x13f0520: '_ZN2nn6socket5FcntlE', 0x13f0574: '_ZN2nn6socket4BindE', 0x13f05a4: '_ZN2nn6socket4RecvE',
}
INFO = os.path.join(os.path.dirname(HERE), 'dump', 'xx_main', 'info.json')


def info():
    """dump/xx_main/info.json (tools/setup_xx.py)"""
    if not os.path.exists(INFO): raise SystemExit('%s: missing: python3 tools/setup_xx.py <your MHXX ExeFS>' % INFO)
    import json
    with open(INFO, encoding='utf-8') as f: return json.load(f)


def _plt():
    """{GU stub: MHXX stub} for GU_PLT: each name part must name exactly one MHXX import"""
    names = info()['plt']
    out = {}
    for gu, part in GU_PLT.items():
        hit = [n for n in names if n == part] or [n for n in names if n.startswith(part)]
        if len(hit) != 1: raise SystemExit('GU PLT stub %x (%s): MHXX imports %s' % (gu, part, hit or 'none of that name'))
        out[gu] = names[hit[0]]
    return out


def check_plt():
    """GU_PLT's M rows against your MHXX's imports (dump/xx_main/info.json)"""
    for gu, x in _plt().items():
        if HAND.get(gu) != x: raise SystemExit('tools/gu2xx.tsv: GU PLT stub %x is MHXX %x (%s), the M row says %s' % (
            gu, x, GU_PLT[gu], hex(HAND[gu]) if gu in HAND else 'nothing'))


def range_of(gu):
    """the row gu falls in: ('C', gu0, xx0, len) / ('G', gu0, len, xx0) / ('M', gu, 1, xx), or None"""
    if gu in HAND: return ('M', gu, 1, HAND[gu])
    i = bisect.bisect_right(_CK, gu)
    if i and gu - CODE[i - 1][0] < CODE[i - 1][2]: return ('C', CODE[i - 1][0], CODE[i - 1][2], CODE[i - 1][1])
    i = bisect.bisect_right(_GK, gu)
    if i and gu <= GLOBAL[i - 1][1] + GLOBAL_SLACK:
        g = GLOBAL[i - 1]
        return ('G', g[0], g[1] + GLOBAL_SLACK + 1 - g[0], g[2])
    return None


def twin(gu):
    """MHXX's offset of GU's main + gu, None when MHXX has none"""
    r = range_of(gu)
    return None if r is None else r[3] + gu - r[1]


def xx(gu, what=''):
    t = twin(gu)
    if t is None: raise SystemExit('GU main+%x%s: no MHXX twin (tools/gu2xx.tsv: add an M row once found)' %
                                   (gu, ' (%s)' % what if what else ''))
    return t


_HEX = re.compile(r'\b0x([0-9a-fA-F]{4,8})[uU]?\b')


def header(srcs):
    """xx.h for the C files srcs: the ranges their hex constants fall in"""
    rows = set()
    for p in srcs:
        with open(p, encoding='utf-8', errors='replace') as f:
            for m in _HEX.finditer(f.read()):
                r = range_of(int(m.group(1), 16))
                if r: rows.add(r[1:])
    rows = sorted(rows)
    out = ['/* generated by tools/xx.py from tools/gu2xx.tsv: GU main offsets -> MHXX main offsets */',
           '#pragma once', '#include <stdint.h>',
           'uint32_t xx_bad_const(uint32_t) __attribute__((error("a GU main offset with no MHXX twin '
           '(tools/gu2xx.tsv)")));',
           'uint32_t xx_rt(uint32_t gu);   /* xx.c: the same rows, at run time; 0 when none */',
           '#define XX_IN_(o, g, n) ((uint32_t)(o) - (g) < (n))',
           '#define XX_HIT_(o) (0 \\']
    out += ['    | XX_IN_(o, 0x%xu, 0x%xu) \\' % (g, n) for g, n, x in rows]
    out += ['    )', '#define XX_SUM_(o) (0 \\']
    out += ['    + (XX_IN_(o, 0x%xu, 0x%xu) ? (uint32_t)(o) - 0x%xu + 0x%xu : 0) \\' % (g, n, g, x) for g, n, x in rows]
    out += ['    )',
            '#define XX(o) (__builtin_constant_p(o) ? (XX_HIT_(o) ? XX_SUM_(o) : xx_bad_const(o)) : xx_rt(o))',
            '#ifdef XX_TABLE   /* xx.c: every row, for GU offsets the data files carry (gear tables\' element ctors) */']
    every = sorted({(g, n, x) for g, x, n in CODE} | {(g, l + GLOBAL_SLACK + 1 - g, x) for g, l, x in GLOBAL} |
                   {(g, 1, x) for g, x in HAND.items()})
    out += ['#define XX_ROWS %d' % len(every), 'static const uint32_t xx_rows[XX_ROWS][3] = {']
    out += ['    {0x%x, 0x%x, 0x%x},' % r for r in every]
    out += ['};', '#endif', '']
    return '\n'.join(out)
