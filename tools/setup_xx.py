"""setup_xx.py : the MHXX build's input, from your own MHXX 1.5.1 (Japanese) ExeFS.

  python3 tools/setup_xx.py EXEFS     EXEFS = the folder holding main and subsdk0 (MHXX Recomp: build/data/exefs)

Writes dump/xx_main/ (gitignored, game data):
  mem.bin     MHXX main, flat (text|ro|data at their memory offsets), read by module/build.py in GU's place
  info.json   build_id (main's, the IPS file name), image_end (main's text + ro + data + bss, page-rounded),
              subsdk0_image (subsdk0's, page-rounded: subsdk1 loads after both), plt {imported symbol: PLT stub offset}
"""
import hashlib, json, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nso, paths

XX_MAIN_SHA256 = None   # MHXX 1.5.1 main: checked once a second dump confirms it (doctor-style), printed meanwhile
OUT = os.path.join(paths.DUMP, 'xx_main')


def image_size(d):
    """an NSO's image in memory: data offset + data size + bss, page-rounded (the loader's layout)"""
    _, segs, bss, _ = nso.parse(d)
    return (segs[2][0] + segs[2][1] + bss + 0xFFF) & ~0xFFF


def plt_stubs(m):
    """{imported symbol: PLT stub offset}: each ARM PLT stub (add ip, pc / add ip, ip / ldr pc, [ip, #n]!) jumps
    through a GOT slot whose R_ARM_JUMP_SLOT relocation names the symbol (tools/setup.py s_gu_plt, for MHXX)"""
    u32 = lambda a: struct.unpack_from('<I', m, a)[0]
    mod0 = u32(4)
    dyn, tags = mod0 + struct.unpack_from('<i', m, mod0 + 4)[0], {}
    while u32(dyn): tags[u32(dyn)] = u32(dyn + 4); dyn += 8
    sym, strt, rel, relsz = tags[6], tags[5], tags[23], tags[2]
    name = lambda i: m[strt + u32(sym + 16 * i):m.index(b'\0', strt + u32(sym + 16 * i))].decode()
    got = {u32(r): name(u32(r + 4) >> 8) for r in range(rel, rel + relsz, 8) if u32(r + 4) & 0xFF == 22}
    plt = {}
    for a in range(0, len(m) - 12, 4):
        w0, w1, w2 = u32(a), u32(a + 4), u32(a + 8)
        if w0 & 0xFFFFFF00 == 0xE28FC600 and w1 & 0xFFFFFF00 == 0xE28CCA00 and w2 & 0xFFFFF000 == 0xE5BCF000:
            slot = a + 8 + ((w0 & 0xFF) << 20) + ((w1 & 0xFF) << 12) + (w2 & 0xFFF)
            if slot in got: plt[got[slot]] = a
    return plt


def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    exefs = sys.argv[1]
    files = {}
    for n in ('main', 'subsdk0'):
        p = os.path.join(exefs, n)
        if not os.path.isfile(p): sys.exit('%s: no %s (the MHXX ExeFS folder: main, subsdk0, sdk ...)' % (exefs, n))
        files[n] = open(p, 'rb').read()
        if files[n][:4] != b'NSO0': sys.exit('%s: not an NSO' % p)
    sha = hashlib.sha256(files['main']).hexdigest()
    if XX_MAIN_SHA256 and sha != XX_MAIN_SHA256: sys.exit('%s/main: not MHXX 1.5.1 (SHA-256 %s)' % (exefs, sha))
    img, _, _ = nso.flat(files['main'])
    _, _, _, bid = nso.parse(files['main'])
    info = {'build_id': bid.hex().upper(), 'image_end': image_size(files['main']),
            'subsdk0_image': image_size(files['subsdk0']), 'plt': plt_stubs(img)}
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'mem.bin'), 'wb').write(img)
    with open(os.path.join(OUT, 'info.json'), 'w', encoding='utf-8') as f: json.dump(info, f, indent=1, sort_keys=True)
    print('MHXX main: build id %s, image 0x%x, subsdk0 image 0x%x, %d PLT stubs, SHA-256 %s' % (
        info['build_id'], info['image_end'], info['subsdk0_image'], len(info['plt']), sha))
    print('wrote', OUT)


if __name__ == '__main__':
    main()
