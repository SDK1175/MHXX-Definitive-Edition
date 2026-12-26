"""test_savefile.py : module/savefile.c (the mod's file per character, the Item Box's slots 2300..) without the game.

Compiles savefile.c, modsave.c and util.c with the module's flags (module/build.py CFLAGS) and a stub for itembox.c
(the live box's slots 2300..), runs the hooks as ARM code under unicorn with GU modelled around them: a pack copies
the live character into its slot (0x3e75f8), a parse puts the slot (merged) into the live character and lays the
extension the loader hook would (save_parsed_ext), a save writes `system` then `system_backup` (the image as it is
after the write hook), a boot reads `system`. nn::fs is a dict that outlives the sessions and can refuse a write.
Each scenario then loads the characters again and checks the stacks past slot 2299 (notes/item-box.md, "Full" paths;
notes/mod-save-format.md, In the module). The equipment pair (notes/mod-save-format.md "The equipment pair"): the live
box's entries 2000.. and My Sets 40.. are a stub of equipbox.c (the loader hook's laying modelled: the parse puts save_parsed_eq there),
CommitSaveData is recorded, the heap block is the stub's; scenarios check the entries and worn indexes past 1999
across saves, the alternation, the unchanged save, the leftover, a blocked pair, the gate off and no heap. Exit 1 on
any failure.

  python3 tools/test_savefile.py
"""
import os, struct, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'module'))
import build  # noqa: E402  (module/build.py: CFLAGS, modsave_quests_h)
import modsave as M  # noqa: E402
from test_save import run, STACK, RET  # noqa: E402
from test_modsave import synthetic  # noqa: E402
from unicorn import Uc, UcError, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_INTR, UC_HOOK_CODE  # noqa: E402
from unicorn import arm_const as A  # noqa: E402

STUB = '''#include <stdint.h>
#include "modsave.h"
uint32_t g_main_base = 0x40000000u;
uint8_t g_live_ext[MS_EXT_BYTES];
const uint8_t *itembox_ext_live(void) { return g_live_ext; }
void itembox_loaded(void) {}
uint32_t g_trees;
uint32_t equipbox_loaded(void) { return g_trees; }
uint8_t g_live_eq[MS_EQ_DATA];
uint8_t g_heap[4u * MS_EQ_FILE_SIZE + 4u * MS_EQ_DATA];
uint32_t g_heap_fail;
void equipbox_live(uint8_t *out) { for (uint32_t i = 0; i < MS_EQ_DATA; i++) out[i] = g_live_eq[i]; }
void *equipbox_alloc(uint32_t n) { return g_heap_fail || n > sizeof g_heap ? 0 : g_heap; }
'''
MAINB = 0x40000000
FS = {0x13f04b4: 'open', 0x13f04a8: 'create', 0x13f043c: 'size', 0x13f0448: 'read', 0x13f0454: 'write',
      0x13f0460: 'flush', 0x13f046c: 'close', 0x13f0424: 'delete', 0x13f0db4: 'commit'}   # savefile.c's nn::fs imports
IMAGE_SIZE = 0x481D88   # MHXX (module/savefile.c)
IMG, MGR, ST, REGS = 0x30000000, 0x2F000000, 0x2F010000, 0x2F020000
SLOT_OFF = [0x1000 + k * 0x120000 for k in range(3)]
Z = bytes(M.EXT_BYTES)
ZE = bytes(M.EQ_DATA)


def build_elf(out):
    with open(os.path.join(out, 'modsave_quests.h'), 'w', encoding='utf-8') as f:
        f.write(build.modsave_quests_h())
    with open(os.path.join(out, 'stub.c'), 'w', encoding='utf-8') as f:
        f.write(STUB)
    with open(os.path.join(out, 'alloc.h'), 'w', encoding='utf-8') as f:     # port.h's, unused here
        f.write('#pragma once\n#define PORT_MONSTER_COUNT 10u\n#define PORT_TOUR_COUNT 0u\n#define PORT_STAGE_COUNT 0u\n')
    objs = []
    for src in (os.path.join(ROOT, 'module', 'savefile.c'), os.path.join(ROOT, 'module', 'modsave.c'),
                os.path.join(ROOT, 'module', 'util.c'), os.path.join(out, 'stub.c')):
        o = os.path.join(out, os.path.basename(src) + '.o')
        run('clang', *build.CFLAGS, '-Wno-unused-but-set-global', '-I', out, '-I', os.path.join(ROOT, 'module'),
            '-c', src, '-o', o)
        objs.append(o)
    elf = os.path.join(out, 'test_savefile.elf')
    run('ld.lld', '-static', '-e', '0', '--image-base=0x10000', '-o', elf, *objs)
    syms = {p[2]: int(p[0], 16) for p in (l.split() for l in run('llvm-nm', elf).splitlines()) if len(p) == 3}
    return open(elf, 'rb').read(), syms


class Game:
    """one session of the game: the module's statics fresh, the disk shared"""
    def __init__(self, elf, syms, disk, heap_fail=0, fail=(), readfail=()):
        self.syms, self.disk, self.fail, self.log, self.handles, self.tick = syms, disk, set(fail), [], {}, 0
        self.opened = set()                                               # handles open for writing
        self.readfail, self.ops = set(readfail), []   # paths whose read fails; (op, path) of every open / write / commit
        uc = self.uc = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        uc.ctl_set_cpu_model(A.UC_CPU_ARM_MAX)
        phoff, phentsize, phnum = struct.unpack_from('<I', elf, 0x1C)[0], *struct.unpack_from('<HH', elf, 0x2A)
        for i in range(phnum):
            typ, off, vaddr, _, filesz, memsz = struct.unpack_from('<6I', elf, phoff + i * phentsize)
            if typ != 1 or not memsz: continue                            # PT_LOAD
            for page in range(vaddr & ~0xFFF, (vaddr + memsz + 0xFFF) & ~0xFFF, 0x1000):
                try: uc.mem_map(page, 0x1000)
                except UcError: pass                                      # shared with the segment before
            uc.mem_write(vaddr, elf[off:off + filesz])
        for base, size in ((STACK - 0x100000, 0x100000), (RET, 0x1000), (MAINB + 0x13f0000, 0x1000), (MGR, 0x40000),
                           (IMG, (IMAGE_SIZE + 0xFFF) & ~0xFFF)):
            uc.mem_map(base, size)
        for a in FS: uc.mem_write(MAINB + a, struct.pack('<I', 0xE12FFF1E))   # bx lr, after on_fs
        uc.reg_write(A.UC_ARM_REG_C1_C0_2, uc.reg_read(A.UC_ARM_REG_C1_C0_2) | (0xF << 20))
        uc.reg_write(A.UC_ARM_REG_FPEXC, 0x40000000)
        uc.hook_add(UC_HOOK_INTR, self.on_svc)
        uc.hook_add(UC_HOOK_CODE, self.on_fs, begin=MAINB + 0x13f0000, end=MAINB + 0x13f0FFF)
        uc.mem_write(syms['g_heap_fail'], struct.pack('<I', heap_fail))
        uc.mem_write(IMG, bytes(disk['system']) if 'system' in disk else b''.join(
            struct.pack('<I', o) for o in [0, 0, 0, 0] + SLOT_OFF))      # a new image: the slot offsets at +0x10
        self.live = None
        self.mgr('system')                                                # GU's read at boot (failed: no save)
        if 'system' not in disk: self.uc.mem_write(MGR + 0x24, struct.pack('<I', 1))
        self.hook('save_read_c', R4=MGR)

    def on_svc(self, uc, intno, _):
        imm = struct.unpack('<I', uc.mem_read(uc.reg_read(A.UC_ARM_REG_PC) - 4, 4))[0] & 0xFFFFFF
        if imm == 0x27:                                                   # logf
            p, n = uc.reg_read(A.UC_ARM_REG_R0), uc.reg_read(A.UC_ARM_REG_R1)
            self.log.append(bytes(uc.mem_read(p, n)).decode('utf-8', 'replace'))
        elif imm == 0x1E:                                                 # systick
            self.tick += 1000
            uc.reg_write(A.UC_ARM_REG_R0, self.tick); uc.reg_write(A.UC_ARM_REG_R1, 0)
        else:
            raise RuntimeError('svc %#x' % imm)

    def cstr(self, p):
        b = bytes(self.uc.mem_read(p, 64))
        return b[:b.index(0)].decode()

    def on_fs(self, uc, addr, size, _):
        r = [uc.reg_read(x) for x in (A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2, A.UC_ARM_REG_R3)]
        stk = struct.unpack('<2I', uc.mem_read(uc.reg_read(A.UC_ARM_REG_SP), 8))
        op, ret, off = FS[addr - MAINB], 0, r[2] | r[3] << 32
        if op == 'open':
            p = self.cstr(r[1])
            self.ops.append(('open', p))
            if p not in self.disk: ret = 0x202
            else:
                self.handles[len(self.handles) + 1] = p
                if r[2] & 2: self.opened.add(len(self.handles))
                uc.mem_write(r[0], struct.pack('<I', len(self.handles)))
        elif op == 'create':
            p = self.cstr(r[0])
            if p in self.fail: ret = 1
            else: self.disk[p] = bytearray(off)
        elif op == 'size':
            uc.mem_write(r[0], struct.pack('<q', len(self.disk[self.handles[r[1]]])))
        elif op == 'read' and self.handles[r[1]] in self.readfail:
            ret = 0x2EE
        elif op == 'read':
            d = self.disk[self.handles[r[1]]][off:off + stk[1]]
            uc.mem_write(stk[0], bytes(d)); uc.mem_write(r[0], struct.pack('<I', len(d)))
        elif op == 'write':
            p = self.handles[r[0]]
            self.ops.append(('write', p))
            if p in self.fail: ret = 0x1234
            elif off + stk[1] > len(self.disk[p]): ret = 0x2EE              # nn::fs never extends a file opened so
            else: self.disk[p][off:off + stk[1]] = bytes(uc.mem_read(stk[0], stk[1]))
        elif op == 'delete':
            self.disk.pop(self.cstr(r[0]), None)
        elif op == 'close':
            self.opened.discard(r[0])
        elif op == 'commit':
            self.ops.append(('commit', self.cstr(r[0])))
            if self.opened:                                               # nn::fs: 2002-6457, the game aborts
                raise RuntimeError('commit with %s still open' % sorted(self.handles[h] for h in self.opened))
        uc.reg_write(A.UC_ARM_REG_R0, ret)

    def call(self, name, *args):
        for i, a in enumerate(args): self.uc.reg_write(A.UC_ARM_REG_R0 + i, a)
        self.uc.reg_write(A.UC_ARM_REG_SP, STACK - 0x100)
        self.uc.reg_write(A.UC_ARM_REG_LR, RET)
        self.uc.emu_start(self.syms[name], RET, count=2_000_000_000)
        return self.uc.reg_read(A.UC_ARM_REG_R0)

    def hook(self, name, R1=0, R4=0):
        self.uc.mem_write(REGS, struct.pack('<8I', 0, R1, 0, 0, R4, 0, 0, 0))
        return self.call(name, REGS)

    def mgr(self, name):
        for o, v in ((0xCC4, 1), (0x4C, 0xC), (0x48, IMAGE_SIZE), (0x44, IMG), (0x24, 0)):
            self.uc.mem_write(MGR + o, struct.pack('<I', v))
        self.uc.mem_write(MGR + 0xE98, name.encode() + b'\0')

    def ext(self): return bytes(self.uc.mem_read(self.syms['g_live_ext'], M.EXT_BYTES))
    def set_ext(self, b): self.uc.mem_write(self.syms['g_live_ext'], b)
    def eq(self): return bytes(self.uc.mem_read(self.syms['g_live_eq'], M.EQ_DATA))
    def set_eq(self, b): self.uc.mem_write(self.syms['g_live_eq'], b)
    def stream(self, k): self.uc.mem_write(ST, struct.pack('<4I', 0, 0, IMG + SLOT_OFF[k], IMG))

    # GU, modelled
    def parse(self, k):
        self.stream(k)
        self.hook('save_parse_c', R1=ST)
        self.live = bytearray(self.uc.mem_read(IMG + SLOT_OFF[k], M.SLOT_SIZE))
        p = self.call('save_parsed_ext')
        self.set_ext(bytes(self.uc.mem_read(p, M.EXT_BYTES)) if p else Z)
        p = self.call('save_parsed_eq')                                   # equipbox.c equip_box_load_c lays them
        self.set_eq(bytes(self.uc.mem_read(p, M.EQ_DATA)) if p else ZE)
        self.big = self.call('save_equip_big')
        self.hook('save_parsed_c')
        return self

    def new_character(self, slot):                                       # 0x5217d0 -> itembox.c item_box_new_c
        self.call('save_box_new')
        self.set_ext(Z)
        self.set_eq(ZE)
        self.live = bytearray(slot)

    def pack(self, k):
        self.stream(k)
        self.hook('save_pack_c', R1=ST)
        self.uc.mem_write(IMG + SLOT_OFF[k], bytes(self.live))
        self.uc.mem_write(IMG + 4 + k, b'\1')

    def write(self, name):
        self.mgr(name)
        self.hook('save_write_c', R4=MGR)
        self.disk[name] = bytearray(self.uc.mem_read(IMG, IMAGE_SIZE))

    def save(self):
        self.write('system')
        self.write('system_backup')


def main():
    with tempfile.TemporaryDirectory() as t:
        elf, syms = build_elf(t)
    quests = M.quest_bits()
    bad = 0

    def ext(*stacks):
        b = bytearray(M.EXT_BYTES)
        for i, iid, c in stacks: struct.pack_into('<HH', b, 4 * i, iid, c)
        return bytes(b)

    def char(seed):
        s = synthetic(quests)
        M.setbits(s, M.BOX, 19 * 6 + 12, 7, seed)                       # which character
        return s

    def bump(g, n):                                                       # an added stack's count: the body changes
        M.setbits(g.live, M.BOX, 19 * 5 + 12, 7, n)

    def bumped(g): return M.getbits(g.live, M.BOX, 19 * 5 + 12, 7)

    def check(what, ok, g):
        nonlocal bad
        print('%s %s' % ('ok' if ok else 'FAIL', what))
        if not ok:
            bad += 1
            print('\n'.join('    ' + l for l in g.log[-10:]))

    E = [ext((0, 100 + k, 99), (5, 2981, 3 + k)) for k in range(3)]

    def world():
        """three characters, each saved on its own: character k's slots 2300.. = E[k]"""
        disk = {}
        g = Game(elf, syms, disk)
        for k in range(3):
            g.new_character(char(10 + k)); g.set_ext(E[k]); g.pack(k); g.save()
        return disk

    def load(disk, k): return Game(elf, syms, disk).parse(k)

    disk = world()
    g = load(disk, 1); g.parse(0); g.pack(0); g.save()
    check('another character loaded, then saved: its own', [load(disk, k).ext() for k in range(3)] == E, g)

    disk = world()
    g = load(disk, 0); g.pack(1); g.save()
    check("a slot packed while the live box is another's keeps its own file's", load(disk, 1).ext() == E[1] and
          load(disk, 0).ext() == E[0], g)

    disk = world()
    g = Game(elf, syms, disk)
    g.uc.mem_write(IMG + 4 + 2, b'\0'); g.save()                         # slot 3 deleted, its file left
    g = load(disk, 0)
    g.new_character(char(77)); g.set_ext(ext((3, 200, 5))); g.pack(2); g.save()
    check("a new character over a deleted one's file: its own, slot 1's untouched", load(disk, 2).ext() ==
          ext((3, 200, 5)) and load(disk, 0).ext() == E[0], g)
    g = Game(elf, syms, disk); g.new_character(char(78)); g.pack(2); g.save()
    check('a new character with nothing past 2299: none', load(disk, 2).ext() == Z, g)

    disk = world()
    g = load(disk, 0); g.pack(0); g.save()
    for k in range(3): g.parse(k); g.pack(k)                              # the title's Game Settings: 0x3e7f90
    g.save()
    check('back to the title, every slot parsed and packed, saved', [load(disk, k).ext() for k in range(3)] == E, g)

    disk = world()                                                        # a second file in one commit
    g = Game(elf, syms, disk)
    g.parse(0); bump(g, 50); g.pack(0)
    g.parse(1); bump(g, 51); g.pack(1)
    g.save()
    h = load(disk, 0)
    check('full (second file), extension as on disk: laid from that file, the slot as saved',
          h.ext() == E[0] and bumped(h) == 50, g)
    h.pack(0); h.save()
    h = load(disk, 0)
    check('... and split at its next save', h.ext() == E[0] and bumped(h) == 50, g)

    disk = world()
    g = Game(elf, syms, disk)
    g.parse(0); bump(g, 50); g.set_ext(ext((9, 300, 1))); g.pack(0)
    g.parse(1); bump(g, 51); g.pack(1)
    g.save()
    check('full (second file), extension changed: its file at the system_backup write',
          load(disk, 0).ext() == ext((9, 300, 1)) and load(disk, 1).ext() == E[1], g)

    for second in (True, False):
        disk = world()
        g = load(disk, 0); bump(g, 60); g.set_ext(ext((7, 123, 4))); g.pack(0)
        g.fail = {'savedata:\\mhgu_de_1.bin'}
        g.write('system')
        if second: g.fail = set()
        g.write('system_backup')
        h = load(disk, 0)
        check('file write failed, the system_backup write %s: %s' % (
              ('wrote it', 'the extension saved') if second else ('failed too', 'none (lost, logged), nothing stale')),
              h.ext() == (ext((7, 123, 4)) if second else Z) and bumped(h) == 60, g)
    disk = world()
    g = load(disk, 0); bump(g, 61); g.pack(0); g.fail = {'savedata:\\mhgu_de_1.bin'}; g.save()
    check('file write failed, extension as on disk: laid from that file', load(disk, 0).ext() == E[0], g)

    # the equipment pair: entries 2000.. and a worn index past 1999 (the head: GU's slot gets none)
    HEAD, PROBE = M.WORN + 2, 'savedata:\\mhgu_de_gate'

    def eqs(k, *more):
        b = bytearray(M.EQ_DATA)
        b[M.ENTRY * 600: M.ENTRY * 601] = M.eq_entry(1, 40 + k)          # entry 2600: a head piece, worn
        for i, e in more: b[M.ENTRY * i: M.ENTRY * (i + 1)] = e
        return bytes(b)
    Q = [eqs(k) for k in range(3)]

    def head(b): return struct.unpack_from('<H', b, HEAD)[0]
    def pair(k, n): return 'savedata:\\mhgu_de_%d_eq%d.bin' % (k + 1, n)
    def files(disk): return {p: bytes(v) for p, v in disk.items() if '_eq' in p}

    def gu_slot(disk, k):
        off = struct.unpack_from('<I', disk['system'], 0x10 + 4 * k)[0]
        return disk['system'][off:off + M.SLOT_SIZE]

    def eq_char(seed):
        c = char(seed)
        struct.pack_into('<H', c, HEAD, 2600)
        return c

    def eq_world():
        disk = {}
        g = Game(elf, syms, disk)
        for k in range(3):
            g.new_character(eq_char(20 + k)); g.set_eq(Q[k]); g.pack(k); g.ops.clear(); g.save()
        return disk, g

    disk, g = eq_world()
    hs = [load(disk, k) for k in range(3)]
    o = [x for x in g.ops if x[0] != 'open']
    check('pair: entries past 1999 and the worn head 2600 back at the load, none in GU\'s slot; the pair written and '
          'committed before the main file', all(hs[k].eq() == Q[k] and head(hs[k].live) == 2600 and
                                                 head(gu_slot(disk, k)) == 0xFFFF and hs[k].big for k in range(3)) and
          set(files(disk)) == {pair(k, 0) for k in range(3)} and
          o[:3] == [('write', pair(2, 0)), ('commit', 'savedata'), ('write', 'savedata:\\mhgu_de_3.bin')], g)
    g = load(disk, 0); g.set_eq(eqs(0, (5, M.eq_entry(2, 77)))); g.pack(0); g.save()
    h = load(disk, 0)
    check('pair: a change goes to the other file, the load takes it', pair(0, 1) in disk and
          h.eq() == eqs(0, (5, M.eq_entry(2, 77))) and head(h.live) == 2600, g)
    before = files(disk)
    h.ops.clear(); h.pack(0); h.save()
    check('pair: an unchanged save writes no pair file', files(disk) == before and
          not any(x[0] == 'write' and '_eq' in x[1] for x in h.ops), h)
    g = load(disk, 0); g.set_eq(eqs(0, (6, M.eq_entry(3, 9)))); g.pack(0)
    g.mgr('system'); g.hook('save_write_c', R4=MGR)                      # the game stops before GU's write
    h = load(disk, 0)
    left = files(disk)[pair(0, 0)]
    h.ops.clear(); h.pack(0); h.save()
    check('pair: stopped between its commit and GU\'s write: the named file at the load, the leftover overwritten at '
          'the next save', h.eq() == eqs(0, (5, M.eq_entry(2, 77))) and ('write', pair(0, 0)) in h.ops and
          files(disk)[pair(0, 0)] != left and load(disk, 0).eq() == eqs(0, (5, M.eq_entry(2, 77))), h)

    # weapons of the loaded box became tree levels (#108): the slot's files as read are kept once, before the write
    def converted(disk, seed):
        g = Game(elf, syms, disk)
        g.uc.mem_write(syms['g_trees'], struct.pack('<I', 1))
        g.parse(0); bump(g, seed); g.set_eq(eqs(0, (7, M.eq_entry(1, seed)))); g.pack(0); g.save()
        return g
    disk, _ = eq_world()
    old = [bytes(disk[p]) for p in ('savedata:\\mhgu_de_1.bin', pair(0, 0))]
    kept = lambda: [bytes(disk.get('savedata:\\mhgu_de_1%s_before_trees.bin' % e, b'')) for e in ('', '_eq')]
    load(disk, 0).save()
    none = kept() == [b'', b'']
    g = converted(disk, 60)
    first = kept() == old and bytes(disk['savedata:\\mhgu_de_1.bin']) != old[0]
    g = converted(disk, 61)
    check('weapons became tree levels: the files as read copied before the first write, kept at the next',
          none and first and kept() == old, g)

    # My Sets 40..199 (#91): in the pair as they are; a pair file from before them (96 KiB) is created again at the
    # new size when the file to write outgrows it (every entry, every set and 40 sets of GU's past 1999: 103,872 B)
    big = bytearray(M.EQ_DATA)
    for i in range(M.EQ_N): big[M.ENTRY * i: M.ENTRY * (i + 1)] = M.eq_entry(1, 1 + i % 50)
    for k in range(M.EQ_SET_N):
        big[M.EQ_BYTES + M.EQ_SET * k: M.EQ_BYTES + M.EQ_SET * (k + 1)] = M.eq_set(b'Set %d' % (41 + k), (k, 2000 + k))
    c = eq_char(40)
    for m in range(M.MYSET_N):
        struct.pack_into('<7H', c, M.MYSETS + M.MYSET * m + 0x30, *[2001 + j for j in range(7)])
        struct.pack_into('<21H', c, M.MYSETS + M.MYSET * m + 0x3E, *[2890] * 21)
    disk = {pair(0, 0): bytearray(0x18000)}
    g = Game(elf, syms, disk)
    g.new_character(c); g.set_eq(bytes(big)); g.pack(0); g.save()
    h = load(disk, 0)
    check('pair: My Sets 40..199 back at the load; a 96 KiB file from before them created again at %d B' %
          M.EQ_FILE_SIZE, h.eq() == bytes(big) and len(disk[pair(0, 0)]) == M.EQ_FILE_SIZE and
          struct.unpack_from('<H', disk[pair(0, 0)], 26)[0] == M.EQ_SET_N and h.big, g)

    disk, _ = eq_world()
    g = load(disk, 0); g.pack(1); g.save()
    check("pair: a slot packed while the live box is another's keeps its taken file's entries",
          load(disk, 1).eq() == Q[1] and load(disk, 0).eq() == Q[0], g)

    disk, _ = eq_world()
    before = files(disk)
    g = Game(elf, syms, disk, readfail={pair(0, 0)}).parse(0)
    big0, eq0 = g.big, g.eq()
    g.set_eq(eqs(0, (7, M.eq_entry(1, 1)))); g.pack(0); g.save()
    check('pair: a file that cannot be read blocks that character (2000 entries, nothing merged nor written), not the '
          'others', not big0 and eq0 == ZE and files(disk) == before and g.parse(1).big and g.eq() == Q[1], g)

    for what, kw in (('the gate off (the probe refused)', dict(fail={PROBE})), ('no heap for the buffers', dict(heap_fail=1))):
        disk, _ = eq_world()
        before = files(disk)
        g = Game(elf, syms, disk, **kw).parse(0)
        big0, eq0, head0 = g.big, g.eq(), head(g.live)
        g.pack(0); g.save()
        check('pair: %s: 2000 entries, the pair files never opened nor written, GU\'s slot keeps none' % what,
              not big0 and eq0 == ZE and head0 == 0xFFFF and files(disk) == before and
              not any('_eq' in x[1] for x in g.ops) and head(gu_slot(disk, 0)) == 0xFFFF, g)

    disk = {}
    g = Game(elf, syms, disk)
    g.new_character(eq_char(30)); g.pack(0)
    disk['system'] = bytearray(g.uc.mem_read(IMG, IMAGE_SIZE))              # saved before 3.0.0: no link, no file
    disk['savedata:\\system'] = disk['system']                             # GU's file as the module opens it
    g = Game(elf, syms, disk).parse(0); g.set_eq(Q[0]); g.pack(0); g.save()
    check('pair: a character from before 3.0.0 with entries past 1999: system_premigration copied (D10) though the '
          'pair links the slot first', 'savedata:\\system_premigration' in disk and load(disk, 0).eq() == Q[0], g)

    print('all ok' if not bad else '%d check(s) failed' % bad)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
