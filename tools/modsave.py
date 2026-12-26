"""modsave.py : the mod's own save files (notes/mod-save-format.md), the reference the module (module/modsave.c) and
the installer follow byte for byte.

One file per character, `mhgu_de_<slot 1..3>.bin`, next to GU's `system` in the game's own save. GU's file keeps only
vanilla data: the split takes every added thing out of a character's slot and keeps it in that file; the merge puts it
back. Offsets are relative to a character's base in GU's file (MHGU_Editor docs/11-save-map.md, the installer's
mhgu-save crate). GU's own table counts (v1.4) decide what is added; nothing depends on which packages are installed.

  python3 tools/modsave.py check SYSTEM                       added things left in each slot of a GU `system` file
  python3 tools/modsave.py split SYSTEM OUTDIR                 (on copies) GU's file cleaned + mhgu_de_N.bin per slot
  python3 tools/modsave.py merge SYSTEM DIR OUT                 the files of DIR merged back into a copy of SYSTEM
  python3 tools/modsave.py unpack FILE                          a mod file (or an equipment pair file) as text
  python3 tools/modsave.py pack TEXT OUT                        text back to a file (the check word recomputed)
  python3 tools/modsave.py test [SYSTEM]                        round trips (synthetic, and SYSTEM's slots if given)
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ------------------------------------------------------------------------------------------------ GU's file

CONTAINER = 0x24                # GU's file header {u32 0, version, 4, 0}, u32, one blob entry {key, type 0xc, size, 0}
SLOT_PTR = 0x10                 # in the blob: u32 offset of slot k at +0x10 + 4k (relative to the blob)
SLOT_USED = 0x04                # in the blob: u8 used per slot
SLOT_SIZE = 0x11E7C0            # one character's bytes (MHXX; GU 0x11F8C4)
SLOTS = 3

# a character's fields (offsets from its base)
BOX, BOX_N = 0x278, 2300        # 19-bit stacks: u12 item ID, u7 count
POUCH, POUCH_N = 0x27BF, 32
LOADOUTS, LOADOUT_N, LOADOUT_SZ, LOADOUT_ITEMS = 0x17CF, 24, 170, 42   # 24 x {name 42 B, 32 x (u16 ID, u16 count)}
OBTAINED = 0x22497              # items obtained, bit = item ID, 3008 bits
OBTAINED_BITS = 3008
EQBOX, EQBOX_N, ENTRY = 0x62EE, 2000, 36
WORN = 0x23B39                  # 7 x u16 box index: weapon, head, chest, arms, waist, legs, talisman (0xFFFF none)
WEAPON_CLASS = (0x240, 0x23B47)  # u8 the current weapon class (15 = Prowler): the slot header's, the player record's
WORN_CACHE = 0x10C              # the slot header's 7 x 44 B {u32, the worn piece's 36-B entry, u32}: the slot select
CARD_GEAR = 0xC7211             # the own Guild Card's equipment, 7 x 44 B {u16 type, u16 ID, 4 B, 3 x u16 jewels at
                                # +8, .., u16 look at +0x28}: a snapshot, shown to other players
CARD_HISTORY, HISTORY_N, HISTORY = 0xC7AD5, 10, 160   # the card's quest history: +0x06 u16 quest ID, names, highlights
REGISTER = ((0x11D05A, 2), (0x11D05E, 4))             # the Item Register touch panels: u16 item IDs
MELDING, MELDING_N, MELDING_SZ = 0x227A7, 10, 420     # Melding Pot orders: +4 3 x 36-B talisman entries
TALLIES = ((0x5EA6, 2), (0x5FB8, 2), (0x60CA, 4))     # hunts, captures, sizes (137 entries each): GU's dummy entries
DUMMIES = (105, 7)                                    # 105..111 hold the six oldest monsters' numbers (D2)
MYSETS, MYSET_N, MYSET = 0x208C8, 40, 0x88   # +0x30 7 x u16 box index, +0x3E 7 x 3 x u16 decoration copies
OT_BOX, OT_BOX_N = 0x17C2E, 1000              # the Palico box: 36-B entries, type 22 weapon, 23 head, 24 body
OT_SETS, OT_SET_N, OT_SET = 0x21E0E, 24, 68   # Palico sets: +0x2A 3 x u16 Palico box index
OT_RECS, OT_REC_N, OT_REC = 0x23BB6, 84, 324  # the Palicoes: +0x100 7 x u16 Palico box index (weapon, head, body, 4 x
                                              # none); 0xFFFF = the part's empty piece (sOtomo's loader 0x2633b4)
CARD_OT = 0xC7455               # the own card's Palicoes (Prowler, buddy 1, buddy 2): 3 x 580 B, 7 x 44-B entries each
OT_SMITHY = 0x4447              # the Palico Smithy: weapon, head, body x {listed 68 B, NEW 68 B}, bit = create row
QUEST_MAPS = (0x2C77, 0x2D77, 0x2E77)        # cleared, seen, failed: bit = quest list index, 0x100 bytes each
QUEST_MAP_BITS = 0x800
SMITHY_ARMOR = 0x3907           # 5 parts x {listed 288 B, NEW 288 B}
SMITHY_WEAPON = 0x36AF          # 15 types x {listed 20 B, NEW 20 B}
WEAPON_IDS = 0x45DF             # 15 types x 1024 bits by weapon ID (the Smithy's list builder)
RESERVED, RESERVED_N = 0x50BE, 3444          # sUserInfo +0x3684..+0x43f7: copied raw by GU, the mod's own block
LINK_N = 16                     # the link record at RESERVED: "MHDL", u32 link, u32 generation, u8 state, 3 x 0
NONE = 0xFFFF

# GU v1.4's own counts: an ID at or past them is added (allocations.toml pools for items and decorations)
GU_ITEM_FIRST_ADDED = 2977      # 2977..2990 DUMMY materials, 2991.. appended
GU_DECO_DUMMY = (2889, 2899)    # DUMMY decorations
GU_ARMOR = 1287                 # armorSeriesData records (box entry ID of armor)
GU_OT_WEAPON, GU_OT_ARMOR = 509, 527                # otWeaponData, otArmorData records (Palico box entry ID)
GU_OT_WEAPON_CREATE, GU_OT_ARMOR_CREATE = 508, 526  # otWeaponCreate, otArmorCreate rows
GU_WEAPONS = (137, 129, 132, 127, 109, 0, 110, 127, 110, 115, 108, 126, 112, 83, 81)   # weaponNNBaseData; 05 has none
GU_ARMOR_CREATE = (563, 554, 538, 517, 548)                                           # armorCreateA00..A04
GU_WEAPON_CREATE = (95, 82, 84, 86, 84, 0, 98, 82, 81, 80, 90, 86, 75, 66, 63)       # weaponCreateW00..W14
GU_DECO_CREATE = 275            # decoCreate records
GU_QUESTS = 1509                # quest_group entries; the appended quests follow
STARTER = (1, 1)                # (weapon class, ID) put in when the box has no vanilla weapon left to hold

# ------------------------------------------------------------------------------------------------ the mod's file

MAGIC, VERSION, HEADER = b'MHDE', 1, 32
VERSION_EXT = 2                 # a file with the extension record: its check word inverted (version 1 readers refuse it)
EXT_N = 2300                    # the item box's slots 2300..4599 (notes/item-box.md), past GU's BOX_N
EXT_BYTES = 4 * EXT_N           # sItemBox's layout of those slots: EXT_N x {u16 item ID, u16 count}
FILE_SIZE = 0x8000              # each file is created once at this size and never grows (the budget)
LINK_MAGIC = b'MHDL'
SPLIT, FULL = 1, 2              # link states: the slot is clean and its file holds the rest / the slot holds everything
FULL_EXT = 3                    # full, and the file of the link's generation holds the item box's slots 2300.. as packed
K_ITEM, K_GEAR, K_BYTES, K_REGION, K_BITS, K_QUESTS, K_ASIDE, K_EXT, K_OTGEAR = 1, 2, 3, 4, 5, 6, 7, 8, 9
KIND_NAMES = {K_ITEM: 'item', K_GEAR: 'gear', K_BYTES: 'bytes', K_REGION: 'region', K_BITS: 'bits',
              K_QUESTS: 'quests', K_ASIDE: 'aside', K_EXT: 'ext', K_OTGEAR: 'otgear'}
STORES = ('box', 'pouch', 'loadout')

# the equipment box's entries 2000..3999 and My Sets 40..199 (notes/equip-box.md): two alternating files per character,
# mhgu_de_<slot>_eq0.bin and _eq1.bin, each written in its own commit before GU's; the link record's bytes 13..15 name
# the one GU's slot was saved with (its sequence)
EQ_MAGIC, EQ_VERSION = b'MHEQ', 2   # version 1: no sets (still written when none is stored, as before the sets)
EQ_N = 2000                     # entries 2000..3999: no GU byte holds them
EQ_BYTES = EQ_N * ENTRY         # GU's 36-B file layout of each (the saver 0x14b1c4)
EQ_SET_N = 160                  # My Sets 40..199: GU's file keeps sets 0..39
EQ_SET = 0x88                   # sEquipBox's layout of a set (+0x3e04c + 136 k): +0x2a 7 x u16 box index, +0x38 7 x 3
                                # x u16 decoration copies (GU's file has the same bytes 6 later: MYSETS + 0x30, + 0x3E)
EQ_SET_IDX, EQ_SET_DECO = 0x2A, 0x38
EQ_SET_BYTES = EQ_SET_N * EQ_SET
EQ_DATA = EQ_BYTES + EQ_SET_BYTES   # a pair's payload: the entries, then the sets
EQ_FILE_SIZE = 0x1A000          # created at this size (the largest: 72,032 B of entries, 21,760 of sets, 10,858 of
                                # records); a smaller file from before the sets is re-created at it


def fnv(data, h=0x811C9DC5):
    for b in data:
        h = ((h ^ b) * 0x01000193) & 0xFFFFFFFF
    return h


def item_added(i):
    return i >= GU_ITEM_FIRST_ADDED or GU_DECO_DUMMY[0] <= i <= GU_DECO_DUMMY[1]


def u16(b, o):
    return struct.unpack_from('<H', b, o)[0]


def getbits(b, o, bit, n):
    v = int.from_bytes(b[o + (bit >> 3): o + ((bit + n + 7) >> 3)], 'little')
    return (v >> (bit & 7)) & ((1 << n) - 1)


def setbits(b, o, bit, n, val):
    lo, hi = o + (bit >> 3), o + ((bit + n + 7) >> 3)
    v = int.from_bytes(b[lo:hi], 'little')
    m = ((1 << n) - 1) << (bit & 7)
    v = (v & ~m) | ((val << (bit & 7)) & m)
    b[lo:hi] = v.to_bytes(hi - lo, 'little')


def kind_of(e):
    """('armor', part) / ('weapon', class) / ('talisman', 0) / ('empty', 0) / ('other', code) of a box entry"""
    c = u16(e, 0) & 0x1F
    if c == 0: return 'empty', 0
    if 1 <= c <= 5: return 'armor', c
    if c == 6: return 'talisman', 0
    if 7 <= c <= 21: return 'weapon', c - 7
    if 22 <= c <= 24: return 'palico', c - 22
    return 'other', c


def entry_added(e):
    k, c = kind_of(e)
    i = u16(e, 2)
    return (k == 'armor' and i >= GU_ARMOR) or (k == 'weapon' and i >= GU_WEAPONS[c]) or \
        (k == 'palico' and i >= (GU_OT_ARMOR if c else GU_OT_WEAPON))


def entry_clean(e):
    """a vanilla piece without its added decorations (the others stay packed from the first field) and its added
    layered look (back to its own look)"""
    e = bytearray(e)
    d = [u16(e, 6 + 2 * k) for k in range(3)]
    keep = [x for x in d if x and not item_added(x)] + [0, 0, 0]
    struct.pack_into('<3H', e, 6, *keep[:3])
    if kind_of(e)[0] == 'armor' and u16(e, 4) >= GU_ARMOR:
        struct.pack_into('<H', e, 4, 0)
        struct.pack_into('<H', e, 0, u16(e, 0) & ~(0x1F << 10))
    return bytes(e)


def starter_entry():
    e = bytearray(ENTRY)
    struct.pack_into('<HH', e, 0, 7 + STARTER[0], STARTER[1])
    return bytes(e)


def bit_ranges():
    """(offset, first added bit, bits) of every bit array keyed by an ID GU's tables end before"""
    r = [(OBTAINED, GU_ITEM_FIRST_ADDED, OBTAINED_BITS)]
    for p in range(5):
        r.append((SMITHY_ARMOR + 576 * p, 4 * GU_ARMOR_CREATE[p], 288 * 8))        # listed: 4 x create record + sub
        # NEW: gear.c traced 0x524a70 as asked by armor ID, MHGU_Editor names it by create record: only bits past
        # both bounds are taken, so no vanilla mark is ever touched
        r.append((SMITHY_ARMOR + 576 * p + 288, max(GU_ARMOR, 4 * GU_ARMOR_CREATE[p]), 288 * 8))
    for t in range(15):
        r.append((SMITHY_WEAPON + 40 * t, GU_WEAPON_CREATE[t], 160))              # listed: by create record
        r.append((SMITHY_WEAPON + 40 * t + 20, max(GU_WEAPONS[t], GU_WEAPON_CREATE[t]), 160))   # NEW (see armor)
        r.append((WEAPON_IDS + 128 * t, GU_WEAPONS[t], 1024))                     # the list builder's, by weapon ID
    r += [(0x4D5F, GU_ARMOR, 5248),                                               # the list builder's, by armor ID
          (0x31A7, GU_DECO_CREATE, 288), (0x31CB, GU_DECO_CREATE, 288),           # decorations listed / NEW
          (0x32B7, 123, 128), (0x32C7, 123, 128)]                                 # Hunter's Notes, large / NEW
    r += [(0x11CFD4 + 12 * k, 89, 96) for k in range(3)]                          # Meownster hunts per rank, by em
    r += [(OT_SMITHY + 136 * k + a, GU_OT_ARMOR_CREATE if k else GU_OT_WEAPON_CREATE, 544)    # Palico Smithy
          for k in range(3) for a in (0, 68)]
    return r


# ------------------------------------------------------------------------------------------------ quest bits

def quest_bits(reg=None):
    """[(list index, quest ID)] of the quest list entries that are the mod's: the appended block from index 1509
    (module/quest.c quest_group_append: every quest_append monster's quests in registry order, each followed by the map
    and shared packages' quests listed after it, alloc.pkg_quests order)"""
    sys.path.insert(0, HERE)
    import alloc
    reg = reg or alloc.load()
    ms = alloc.monsters(reg)
    out, n = [], GU_QUESTS
    tours = alloc.pkg_quests(reg)
    for mi, m in enumerate(ms):
        if not m.get('quest_append'): continue
        for q in m.get('quests', []):
            if q: out.append((n, q)); n += 1
        for t in tours:
            if t['after'] == m['name']: out.append((n, t['quest'])); n += 1
    return sorted(out)


_gu_idx = None


def gu_quest_indexes():
    """{quest ID: first list index} of GU's quest_group (RomFS village/common.arc)"""
    global _gu_idx
    if _gu_idx is None:
        sys.path.insert(0, HERE)
        import paths
        sys.path.insert(0, os.path.join(HERE, 'gulib'))
        from build_assets import RomFS, arc
        R = RomFS(paths.GU_ROMFS)
        qg = [v for k, v in arc(R.read('/nativeNX/loc/arc/village/common.arc')).items() if k.endswith('quest_group')][0]
        qg = qg[1] if isinstance(qg, tuple) else qg
        _gu_idx = {}
        for i in range(struct.unpack_from('<I', qg, 4)[0]):
            _gu_idx.setdefault(struct.unpack_from('<I', qg, 8 + 7 * i)[0], i)
    return _gu_idx


# ------------------------------------------------------------------------------------------------ split

def rec(kind, payload, flags=0):
    return struct.pack('<BBH', kind, flags, len(payload)) + payload


def records_of(slot, quests):
    """every record of a slot, in the budget's order, each with the change it makes to the slot:
    [(record bytes, [(offset, vanilla bytes)])]"""
    s = slot
    out = []
    # gear first decides what the worn gear and My Sets lose
    added = [entry_added(s[EQBOX + ENTRY * i: EQBOX + ENTRY * (i + 1)]) for i in range(EQBOX_N)]
    ot_added = [entry_added(s[OT_BOX + ENTRY * i: OT_BOX + ENTRY * (i + 1)]) for i in range(OT_BOX_N)]
    empty0 = [not any(s[EQBOX + ENTRY * i: EQBOX + ENTRY * (i + 1)]) for i in range(EQBOX_N)]
    # worn
    worn = [u16(s, WORN + 2 * k) for k in range(7)]
    if any(w != NONE and w < EQBOX_N and added[w] for w in worn):
        van = list(worn)
        for k in range(1, 7):
            if van[k] != NONE and van[k] < EQBOX_N and added[van[k]]: van[k] = NONE
        extra = []
        if worn[0] != NONE and worn[0] < EQBOX_N and added[worn[0]]:
            cls = kind_of(s[EQBOX + ENTRY * worn[0]: EQBOX + ENTRY * (worn[0] + 1)])[1]
            def vanilla_weapon(same):
                for j in range(EQBOX_N):
                    e = s[EQBOX + ENTRY * j: EQBOX + ENTRY * (j + 1)]
                    k, c = kind_of(e)
                    if k == 'weapon' and not added[j] and (not same or c == cls): return j, c
                return None
            got = vanilla_weapon(True) or vanilla_weapon(False)
            if got is None:                                     # a starter weapon in the first entry empty before
                j = empty0.index(True) if True in empty0 else None
                if j is None: return None                       # nothing to hold: the slot can't be split
                o = EQBOX + ENTRY * j
                extra.append((rec(K_BYTES, struct.pack('<IH', o, ENTRY) + bytes(s[o:o + ENTRY]) + starter_entry()),
                              [(o, starter_entry())]))
                got = (j, STARTER[0])
            van[0] = got[0]
            for o in WEAPON_CLASS:
                if s[o] != got[1]:
                    extra.append((rec(K_BYTES, struct.pack('<IH', o, 1) + bytes([s[o], got[1]])), [(o, bytes([got[1]]))]))
        o, vb = WORN, struct.pack('<7H', *van)
        out.append((rec(K_BYTES, struct.pack('<IH', o, 14) + bytes(s[o:o + 14]) + vb), [(o, vb)]))
        out += extra
        placeholder = None if van[0] == worn[0] else van[0]
    else:
        placeholder = None
    # the slot header's copies of the worn pieces (the slot select shows them before any character loads)
    for k in range(7):
        o = WORN_CACHE + 44 * k + 4
        e = bytes(s[o:o + ENTRY])
        if not any(e): continue
        if entry_added(e):
            if kind_of(e)[0] == 'palico':       # a Prowler's piece: the part's empty piece, as GU's loader makes it
                v = struct.pack('<H', u16(e, 0) & 0x1F) + bytes(ENTRY - 2)
            elif k == 0 and placeholder is not None:
                p = EQBOX + ENTRY * placeholder
                v = starter_entry() if not any(s[p:p + ENTRY]) else entry_clean(bytes(s[p:p + ENTRY]))
            else:   # GU's own empty piece of the part (0x2756cc): a zero copy left the slot select's hunter unfinished
                v = struct.pack('<H', k) + bytes(ENTRY - 2) if k else bytes(ENTRY)
        else:
            v = entry_clean(e)
        if v != e:
            out.append((rec(K_BYTES, struct.pack('<IH', o, ENTRY) + e + v), [(o, v)]))
    # the own Guild Card's equipment snapshot (44-B entries: type, ID, jewels at +8, look at +0x28)
    for k in range(7):
        o = CARD_GEAR + 44 * k
        c = bytearray(s[o:o + 44])
        if not any(c): continue
        e36 = bytearray(ENTRY)
        e36[0:4] = c[0:4]
        if entry_added(e36):
            v = bytes(44)
        else:
            d = [u16(c, 8 + 2 * x) for x in range(3)]
            keep = [x for x in d if x and not item_added(x)] + [0, 0, 0]
            struct.pack_into('<3H', c, 8, *keep[:3])
            if kind_of(e36)[0] == 'armor' and u16(c, 0x28) >= GU_ARMOR: struct.pack_into('<H', c, 0x28, 0)
            v = bytes(c)
        if v != bytes(s[o:o + 44]):
            out.append((rec(K_BYTES, struct.pack('<IH', o, 44) + bytes(s[o:o + 44]) + v), [(o, v)]))
    # the card's Palicoes' equipment: an added piece zeroed, as the hunter's
    for k in range(21):
        o = CARD_OT + 580 * (k // 7) + 44 * (k % 7)
        if entry_added(bytes(s[o:o + 4]) + bytes(ENTRY - 4)):
            out.append((rec(K_BYTES, struct.pack('<IH', o, 44) + bytes(s[o:o + 44]) + bytes(44)), [(o, bytes(44))]))
    # the card's quest history: a record of one of the mod's quests goes whole
    mine = {q for _, q in quests}
    for k in range(HISTORY_N):
        o = CARD_HISTORY + HISTORY * k
        if u16(s, o + 6) in mine:
            out.append((rec(K_BYTES, struct.pack('<IH', o, HISTORY) + bytes(s[o:o + HISTORY]) + bytes(HISTORY)),
                        [(o, bytes(HISTORY))]))
    # the Item Register touch panels
    for o0, n in REGISTER:
        for x in range(n):
            o = o0 + 2 * x
            if u16(s, o) and item_added(u16(s, o)):
                out.append((rec(K_BYTES, struct.pack('<IH', o, 2) + bytes(s[o:o + 2]) + bytes(2)), [(o, bytes(2))]))
    # the Melding Pot's talismans (their jewels)
    for k in range(MELDING_N):
        for j in range(3):
            o = MELDING + MELDING_SZ * k + 4 + ENTRY * j
            e = bytes(s[o:o + ENTRY])
            v = entry_clean(e) if any(e) else e
            if v != e:
                out.append((rec(K_BYTES, struct.pack('<IH', o, ENTRY) + e + v), [(o, v)]))
    # the dummy entries' hunts, captures and sizes (D2)
    for o0, w in TALLIES:
        o, n = o0 + w * DUMMIES[0], w * DUMMIES[1]
        if any(s[o:o + n]):
            out.append((rec(K_REGION, struct.pack('<IH', o, n) + bytes(s[o:o + n])), [(o, bytes(n))]))
    # My Sets
    for k in range(MYSET_N):
        o = MYSETS + MYSET * k
        v = bytearray(s[o:o + MYSET])
        for j in range(7):
            i = u16(v, 0x30 + 2 * j)
            if i != NONE and i < EQBOX_N and added[i]:
                struct.pack_into('<H', v, 0x30 + 2 * j, NONE)
                struct.pack_into('<3H', v, 0x3E + 6 * j, 0, 0, 0)
            d = [u16(v, 0x3E + 6 * j + 2 * x) for x in range(3)]
            keep = [x for x in d if x and not item_added(x)] + [0, 0, 0]
            struct.pack_into('<3H', v, 0x3E + 6 * j, *keep[:3])
        if bytes(v) != bytes(s[o:o + MYSET]):
            out.append((rec(K_BYTES, struct.pack('<IH', o, MYSET) + bytes(s[o:o + MYSET]) + bytes(v)), [(o, bytes(v))]))
    # the Palicoes' gear and the Palico sets: an added piece's index none
    for o0, n_, sz, at, n in ((OT_RECS, OT_REC_N, OT_REC, 0x100, 7), (OT_SETS, OT_SET_N, OT_SET, 0x2A, 3)):
        for k in range(n_):
            o = o0 + sz * k + at
            refs = [u16(s, o + 2 * j) for j in range(n)]
            van = [NONE if i != NONE and i < OT_BOX_N and ot_added[i] else i for i in refs]
            if van != refs:
                vb = struct.pack('<%dH' % n, *van)
                out.append((rec(K_BYTES, struct.pack('<IH', o, 2 * n) + bytes(s[o:o + 2 * n]) + vb), [(o, vb)]))
    # the reserved block past the link record: runs of non-zero bytes (gaps under 8 zero bytes stay inside a run)
    lo, hi = RESERVED + LINK_N, RESERVED + RESERVED_N
    i = lo
    while i < hi:
        if not s[i]: i += 1; continue
        j, z = i, 0
        while j < hi and z < 8:
            z = z + 1 if not s[j] else 0
            j += 1
        j -= z
        out.append((rec(K_REGION, struct.pack('<IH', i, j - i) + bytes(s[i:j])), [(i, bytes(j - i))]))
        i = j
    # bit arrays keyed by an added ID: runs of set bits
    for o, first, n in bit_ranges():
        b = first
        while b < n:
            if not getbits(s, o, b, 1): b += 1; continue
            e = b
            while e < n and e - b < 0xFFFF and getbits(s, o, e, 1): e += 1
            cnt = e - b
            out.append((rec(K_BITS, struct.pack('<IHH', o, b, cnt)),
                        [('bits', o, b, cnt)]))
            b = e
    # quest bits by quest ID
    for m, o in enumerate(QUEST_MAPS):
        ids = [q for idx, q in quests if idx < QUEST_MAP_BITS and getbits(s, o, idx, 1)]
        if ids:
            out.append((rec(K_QUESTS, struct.pack('<BH', m, len(ids)) + b''.join(struct.pack('<I', q) for q in ids)),
                        [('qbits', o, [idx for idx, q in quests if idx < QUEST_MAP_BITS and getbits(s, o, idx, 1)])]))
    # gear: added pieces whole, vanilla pieces with added decorations or looks patched
    for i in range(EQBOX_N):
        o = EQBOX + ENTRY * i
        e = bytes(s[o:o + ENTRY])
        if added[i]:
            out.append((rec(K_GEAR, struct.pack('<H', i) + e), [(o, bytes(ENTRY))]))
        elif kind_of(e)[0] != 'empty':
            c = entry_clean(e)
            if c != e:
                out.append((rec(K_BYTES, struct.pack('<IH', o, ENTRY) + e + c), [(o, c)]))
    # the Palico box: added pieces whole
    for i in range(OT_BOX_N):
        o = OT_BOX + ENTRY * i
        if ot_added[i]:
            out.append((rec(K_OTGEAR, struct.pack('<H', i) + bytes(s[o:o + ENTRY])), [(o, bytes(ENTRY))]))
    # items: box, pouch, loadouts
    for st, (o, n) in enumerate(((BOX, BOX_N), (POUCH, POUCH_N))):
        for i in range(n):
            iid, cnt = getbits(s, o, 19 * i, 12), getbits(s, o, 19 * i + 12, 7)
            if iid and item_added(iid):
                out.append((rec(K_ITEM, struct.pack('<BHHB', st, i, iid, cnt)), [('stack', o, i)]))
    for k in range(LOADOUT_N):
        for j in range(32):
            o = LOADOUTS + LOADOUT_SZ * k + LOADOUT_ITEMS + 4 * j
            iid, cnt = u16(s, o), u16(s, o + 2)
            if iid and item_added(iid):
                out.append((rec(K_ITEM, struct.pack('<BHHB', 2, 32 * k + j, iid, cnt & 0xFF)), [(o, bytes(4))]))
    return out


def apply_change(s, ch):
    if ch[0] == 'bits':
        _, o, b, n = ch
        for x in range(b, b + n): setbits(s, o, x, 1, 0)
    elif ch[0] == 'qbits':
        _, o, idxs = ch
        for x in idxs: setbits(s, o, x, 1, 0)
    elif ch[0] == 'stack':
        _, o, i = ch
        setbits(s, o, 19 * i, 19, 0)
    else:
        o, b = ch
        s[o:o + len(b)] = b


def ext_payload(ext):
    """the extension record's payload, or None when the item box's slots 2300.. are empty: u16 N (the last stack
    holding anything + 1), N stacks as GU's own 19-bit stream (u12 ID, u7 count, LSB first), padded to a byte"""
    sts = [struct.unpack_from('<HH', ext, 4 * i) for i in range(EXT_N)] if ext else []
    n = max((i + 1 for i, st in enumerate(sts) if st != (0, 0)), default=0)
    if not n: return None
    p = bytearray(2 + (19 * n + 7) // 8)
    struct.pack_into('<H', p, 0, n)
    for i in range(n):
        setbits(p, 2, 19 * i, 12, sts[i][0]); setbits(p, 2, 19 * i + 12, 7, sts[i][1])
    return bytes(p)


def ext_valid(p):
    return len(p) >= 2 and u16(p, 0) <= EXT_N and len(p) >= 2 + (19 * u16(p, 0) + 7) // 8


def split(slot, quests, link, generation, aside=(), budget=FILE_SIZE, clean=True, ext=None):
    """(mod file bytes, number of records left in the slot by the budget). With clean, the slot (a bytearray) loses
    what the file holds and gets the link record "split"; aside = records a merge could not place, carried over;
    ext = the item box's slots 2300..4599 (EXT_BYTES; None: empty). The extension comes first, so the budget never
    cuts it. A slot that can't be split (the hunter holds an added weapon and nothing can replace it) still gets a
    file when the extension holds anything: that record and the asides, everything else stays in GU's slot."""
    rs = records_of(slot, quests)
    xp, body, left = ext_payload(ext), bytearray(), 0
    if xp is not None:
        if HEADER + 4 + len(xp) <= budget: body += rec(K_EXT, xp)
        else: left, xp = 1, None
    if rs is None and xp is None:
        return None, 0
    for r, chs in rs or ():
        if HEADER + len(body) + len(r) > budget:
            left += 1
            continue
        body += r
        if clean:
            for ch in chs: apply_change(slot, ch)
    for r in aside:
        a = rec(K_ASIDE, r)
        if HEADER + len(body) + len(a) <= budget: body += a
        else: left += 1
    if clean:
        set_link(slot, link, generation, SPLIT)
    h = fnv(bytes(slot)) if clean else 0
    return finish(body, link, generation, h, VERSION if xp is None else VERSION_EXT), left


def check_word(head, tail, version):
    c = fnv(tail, fnv(head))
    return c ^ 0xFFFFFFFF if version == VERSION_EXT else c


def finish(body, link, generation, slot_hash, version=VERSION):
    used = HEADER + len(body)
    head = MAGIC + struct.pack('<HHI', version, 0, used)
    tail = struct.pack('<IIII', link, generation, slot_hash, 0) + bytes(body)
    return head + struct.pack('<I', check_word(head, tail, version)) + tail


def link_of(slot):
    """(link, generation, state) of a slot's link record, or None"""
    b = bytes(slot[RESERVED:RESERVED + LINK_N])
    if b[:4] != LINK_MAGIC: return None
    return struct.unpack_from('<IIB', b, 4)


def set_link(slot, link, generation, state):
    """the link record; bytes 13..15 (the equipment pair's name, eq_name) kept when the slot is linked already"""
    name = bytes(slot[RESERVED + 13:RESERVED + 16]) if link_of(slot) else bytes(3)
    slot[RESERVED:RESERVED + LINK_N] = LINK_MAGIC + struct.pack('<IIB', link, generation, state) + name


def eq_name(slot):
    """the sequence of the equipment pair file GU's slot was saved with, 0 = none (also after a core from before the
    pair saved the slot: it writes zeros there)"""
    return int.from_bytes(slot[RESERVED + 13:RESERVED + 16], 'little') if link_of(slot) else 0


# ------------------------------------------------------------------------------------------------ read a file

def parse(f):
    """(header dict, [(kind, flags, payload)]) or raises ValueError"""
    if len(f) < HEADER or f[:4] != MAGIC: raise ValueError('not a mod file')
    ver, flags, used, word = struct.unpack_from('<HHII', f, 4)
    if ver not in (VERSION, VERSION_EXT): raise ValueError('version %d' % ver)
    if used < HEADER or used > len(f): raise ValueError('bad size %d' % used)
    if word != check_word(f[:12], f[16:used], ver): raise ValueError('check word')
    link, gen, h, _ = struct.unpack_from('<IIII', f, 16)
    out, o = [], HEADER
    while o < used:
        if o + 4 > used: raise ValueError('truncated record')
        k, fl, n = struct.unpack_from('<BBH', f, o)
        if o + 4 + n > used: raise ValueError('truncated record')
        out.append((k, fl, bytes(f[o + 4:o + 4 + n])))
        o += 4 + n
    return dict(version=ver, flags=flags, used=used, link=link, generation=gen, slot_hash=h), out


# ------------------------------------------------------------------------------------------------ merge

def merge(slot, f, quests):
    """put a mod file back into a slot (a bytearray). Each record goes where the split took it if GU's slot still
    holds what the split left there, else to a free place of its kind; one that finds none is returned (aside), to
    be kept in the next file. Returns dict(exact, placed, moved, kept, aside=[record payloads], ext=EXT_BYTES: the
    item box's slots 2300..4599, from the extension record, else empty). GU never changes those slots, so the record's
    stacks go back to their own index."""
    hd, rs = parse(f)
    rs = [(k, fl, p) if k != K_ASIDE else (p[0], p[1], p[4:4 + struct.unpack_from('<H', p, 2)[0]]) for k, fl, p in rs]
    exact = fnv(bytes(slot)) == hd['slot_hash']
    moved = {K_GEAR: {}, K_OTGEAR: {}}
    st = dict(exact=exact, placed=0, moved=0, kept=0, aside=[], ext=bytes(EXT_BYTES), gear_moved=moved[K_GEAR])
    for k, fl, p in rs:                                           # gear first: the references follow it
        if k not in moved: continue
        box, n = (EQBOX, EQBOX_N) if k == K_GEAR else (OT_BOX, OT_BOX_N)
        def entry(i): return bytes(slot[box + ENTRY * i: box + ENTRY * (i + 1)])
        i, e = struct.unpack_from('<H', p, 0)[0], p[2:2 + ENTRY]
        if i >= n: st['aside'].append(rec(k, p, fl)); continue
        if entry(i) == e: moved[k][i] = i; continue
        j = i if not any(entry(i)) else next((x for x in range(n) if not any(entry(x))), None)
        if j is None: st['aside'].append(rec(k, p, fl)); continue
        slot[box + ENTRY * j: box + ENTRY * (j + 1)] = e
        moved[k][i] = j
        st['placed'] += 1
        st['moved'] += j != i
    for k, fl, p in rs:
        if k == K_BYTES:
            o, n = struct.unpack_from('<IH', p, 0)
            orig, van = bytearray(p[6:6 + n]), p[6 + n:6 + 2 * n]
            cur = bytes(slot[o:o + n])
            if cur == bytes(orig): continue
            if cur != van: st['kept'] += 1; continue            # GU's slot changed there: GU's wins
            if o == WORN:
                for x in range(7):
                    i = u16(orig, 2 * x)
                    if i in moved[K_GEAR]: struct.pack_into('<H', orig, 2 * x, moved[K_GEAR][i])
            elif MYSETS <= o < MYSETS + MYSET * MYSET_N:
                for x in range(7):
                    i = u16(orig, 0x30 + 2 * x)
                    if i in moved[K_GEAR]: struct.pack_into('<H', orig, 0x30 + 2 * x, moved[K_GEAR][i])
            elif (OT_RECS <= o < OT_RECS + OT_REC * OT_REC_N and (o - OT_RECS) % OT_REC == 0x100 and n == 14) or \
                    (OT_SETS <= o < OT_SETS + OT_SET * OT_SET_N and (o - OT_SETS) % OT_SET == 0x2A and n == 6):
                for x in range(n // 2):
                    i = u16(orig, 2 * x)
                    if i in moved[K_OTGEAR]: struct.pack_into('<H', orig, 2 * x, moved[K_OTGEAR][i])
            slot[o:o + n] = orig
            st['placed'] += 1
        elif k == K_REGION:
            o, n = struct.unpack_from('<IH', p, 0)
            cur = bytes(slot[o:o + n])
            if cur == p[6:6 + n]: continue
            if any(cur): st['kept'] += 1; continue
            slot[o:o + n] = p[6:6 + n]
            st['placed'] += 1
        elif k == K_BITS:
            o, b, n = struct.unpack_from('<IHH', p, 0)
            for x in range(b, b + n): setbits(slot, o, x, 1, 1)
            st['placed'] += 1
        elif k == K_QUESTS:
            m, n = struct.unpack_from('<BH', p, 0)
            idx = {q: i for i, q in quests}
            for x in range(n):
                q = struct.unpack_from('<I', p, 3 + 4 * x)[0]
                if q in idx: setbits(slot, QUEST_MAPS[m], idx[q], 1, 1)
                else: st['aside'].append(rec(K_QUESTS, struct.pack('<BHI', m, 1, q)))
            st['placed'] += 1
        elif k == K_ITEM:
            s_, i, iid, cnt = struct.unpack_from('<BHHB', p, 0)
            if s_ < 2:
                o, n = ((BOX, BOX_N), (POUCH, POUCH_N))[s_]
                at = lambda x: (getbits(slot, o, 19 * x, 12), getbits(slot, o, 19 * x + 12, 7))
                if at(i) == (iid, cnt): continue
                j = i if at(i)[0] == 0 else next((x for x in range(n) if at(x)[0] == 0), None)
                if j is None: st['aside'].append(rec(k, p, fl)); continue
                setbits(slot, o, 19 * j, 12, iid); setbits(slot, o, 19 * j + 12, 7, cnt)
            else:
                lk, lj = divmod(i, 32)
                o = LOADOUTS + LOADOUT_SZ * lk + LOADOUT_ITEMS + 4 * lj
                if (u16(slot, o), u16(slot, o + 2)) == (iid, cnt): continue
                if u16(slot, o): st['aside'].append(rec(k, p, fl)); continue
                struct.pack_into('<HH', slot, o, iid, cnt)
                j = i
            st['placed'] += 1
            st['moved'] += j != i
        elif k == K_EXT and ext_valid(p) and 'ext_seen' not in st:
            ext = bytearray(EXT_BYTES)
            for i in range(u16(p, 0)):
                struct.pack_into('<HH', ext, 4 * i, getbits(p, 2, 19 * i, 12), getbits(p, 2, 19 * i + 12, 7))
            st['ext'], st['ext_seen'] = bytes(ext), True
            st['placed'] += 1
        elif k not in moved:
            st['aside'].append(rec(k, p, fl))                     # a kind this version doesn't know: kept
    return st


# ------------------------------------------------------------------------------------------------ the equipment pair

def eq_split(slot, entries, link, seq, clean=True):
    """the pair file of a slot (a bytearray, as packed) and its payload: the equipment box's entries 2000..3999
    (EQ_BYTES), then My Sets 40..199 (EQ_SET_BYTES, all zero = not stored; a payload of EQ_BYTES has none; None:
    empty). The sets go into the file as they are (GU's slot never holds them). Every box index past 1999 in GU's slot is replaced, the original kept in the file as a bytes record (offset,
    n, original, what GU's slot got): vanilla GU's player loader takes an index past its box as a null entry (0x2755f0
    -> 0x143894 returns 0, C), and a core from before the pair never reads this file. Worn armor and talisman: none.
    The worn weapon: as an added one in the main split, a vanilla weapon below 2000 of its class, else of any class,
    else a starter weapon in the first empty entry, and the weapon class bytes follow; with none of those, none (the
    loader takes 0xFFFF as an empty entry, C). The slot header's copy of the replaced weapon: its replacement's; armor
    and talisman keep their copies (GU's pieces, drawn by the slot select before any merge). My Sets: the index none, its decoration copies zero. With clean the slot gets these, and the link record
    (made "full" with generation 0 when the slot has none: no main file yet) names seq. Runs before the main split, so
    it never sees an index past 1999; the main split never touches indexes past 1999."""
    s, recs = slot, []
    ents = bytes(entries or b'') + bytes(EQ_DATA - len(entries or b''))

    def put(o, v):
        recs.append(rec(K_BYTES, struct.pack('<IH', o, len(v)) + bytes(s[o:o + len(v)]) + bytes(v)))
        if clean: s[o:o + len(v)] = v

    def past(b): return b != NONE and b >= EQBOX_N
    def entry(j): return bytes(s[EQBOX + ENTRY * j: EQBOX + ENTRY * (j + 1)])
    worn = [u16(s, WORN + 2 * k) for k in range(7)]
    got, starter = NONE, False
    if past(worn[0]):
        i = worn[0] - EQBOX_N
        cls = kind_of(ents[ENTRY * i: ENTRY * (i + 1)] if i < EQ_N else bytes(ENTRY))[1]
        for same in (True, False):
            got = next((j for j in range(EQBOX_N) if kind_of(entry(j))[0] == 'weapon' and not entry_added(entry(j))
                        and (not same or kind_of(entry(j))[1] == cls)), NONE)
            if got != NONE: break
        if got == NONE:
            got = next((j for j in range(EQBOX_N) if not any(entry(j))), NONE)
            starter = got != NONE
        put(WORN, struct.pack('<H', got))
    for k in range(1, 7):
        if past(worn[k]): put(WORN + 2 * k, struct.pack('<H', NONE))
    if starter: put(EQBOX + ENTRY * got, starter_entry())
    if got != NONE:
        c = STARTER[0] if starter else kind_of(entry(got))[1]
        for o in WEAPON_CLASS:
            if s[o] != c: put(o, bytes([c]))
    # the slot header's copy of the replaced weapon; armor and talisman keep theirs: GU's own pieces, which the slot
    # select draws before any merge (the main split cleans added ones)
    if past(worn[0]):
        o = WORN_CACHE + 4
        v = bytes(ENTRY) if got == NONE else starter_entry() if starter else entry_clean(entry(got))
        if v != bytes(s[o:o + ENTRY]): put(o, v)
    for m in range(MYSET_N):
        for j in range(7):
            o, d = MYSETS + MYSET * m + 0x30 + 2 * j, MYSETS + MYSET * m + 0x3E + 6 * j
            if not past(u16(s, o)): continue
            put(o, struct.pack('<H', NONE))
            if any(s[d:d + 6]): put(d, bytes(6))
    n = max((i + 1 for i in range(EQ_N) if any(ents[ENTRY * i: ENTRY * (i + 1)])), default=0)
    if clean:
        if not link_of(s): set_link(s, link, 0, FULL)
        s[RESERVED + 13:RESERVED + 16] = (seq & 0xFFFFFF).to_bytes(3, 'little')
    return eq_finish(link, seq, n, ents, b''.join(recs))


def eq_sets(ents):
    """the sets a payload stores: up to the last one not all zero"""
    sets = ents[EQ_BYTES:EQ_DATA]
    return max((k + 1 for k in range(EQ_SET_N) if any(sets[EQ_SET * k: EQ_SET * (k + 1)])), default=0)


def eq_finish(link, seq, n, ents, recs):
    sn = eq_sets(ents)
    body = bytes(ents[:ENTRY * n]) + bytes(ents[EQ_BYTES:EQ_BYTES + EQ_SET * sn]) + recs
    head = EQ_MAGIC + struct.pack('<HHI', EQ_VERSION if sn else 1, 0, HEADER + len(body))
    tail = struct.pack('<IIHHI', link, seq, n, sn, 0) + body
    return head + struct.pack('<I', fnv(tail, fnv(head))) + tail


def eq_parse(f):
    """(header dict, payload EQ_DATA, [(offset, original, GU's)]) or raises ValueError. Only bytes records exist in
    versions 1 and 2 (2 adds the sets): anything else is refused, as a newer version is (never merged, never
    overwritten: eq_pick)"""
    if len(f) < HEADER or f[:4] != EQ_MAGIC: raise ValueError('not a pair file')
    ver, _, used, word = struct.unpack_from('<HHII', f, 4)
    if ver not in (1, EQ_VERSION): raise ValueError('version %d' % ver)
    if used < HEADER or used > len(f): raise ValueError('bad size %d' % used)
    if word != fnv(f[16:used], fnv(f[:12])): raise ValueError('check word')
    link, seq, n, sn = struct.unpack_from('<IIHH', f, 16)
    if n > EQ_N or HEADER + ENTRY * n > used: raise ValueError('entries %d' % n)
    sets = HEADER + ENTRY * n
    if (sn and ver == 1) or sn > EQ_SET_N or sets + EQ_SET * sn > used: raise ValueError('sets %d' % sn)
    recs, o = [], sets + EQ_SET * sn
    while o < used:
        if o + 10 > used: raise ValueError('truncated record')
        k, _, ln, at, m = struct.unpack_from('<BBHIH', f, o)
        if k != K_BYTES or ln != 6 + 2 * m or o + 4 + ln > used or at + m > SLOT_SIZE: raise ValueError('bad record')
        recs.append((at, bytes(f[o + 10:o + 10 + m]), bytes(f[o + 10 + m:o + 10 + 2 * m])))
        o += 4 + ln
    ents = (bytes(f[HEADER:sets]) + bytes(ENTRY * (EQ_N - n)) + bytes(f[sets:sets + EQ_SET * sn]) +
            bytes(EQ_SET * (EQ_SET_N - sn)))
    return dict(version=ver, used=used, link=link, seq=seq, n=n, sets=sn), ents, recs


def eq_merge(slot, f, moved=None):
    """a pair file back: (payload EQ_DATA, placed, kept). Run after the main merge; moved = its gear_moved (a piece
    of the main file put back at another entry), applied to the sets' indexes as the main merge applies it to sets
    0..39. Each record goes back where GU's slot still holds what the split gave it (else GU's wins: the player
    changed it without the pair, e.g. on a Switch or without the mod); the entries and sets are the box's own 2000..
    and 40.., which GU never sees"""
    _, ents, recs = eq_parse(f)
    ents = bytearray(ents)
    for k in range(EQ_SET_N):
        if not any(ents[EQ_BYTES + EQ_SET * k: EQ_BYTES + EQ_SET * (k + 1)]): continue   # not stored: zeros, no index 0
        for x in range(7):
            o = EQ_BYTES + EQ_SET * k + EQ_SET_IDX + 2 * x
            if moved and u16(ents, o) < EQBOX_N and u16(ents, o) in moved:
                struct.pack_into('<H', ents, o, moved[u16(ents, o)])
    ents = bytes(ents)
    placed = kept = 0
    for o, orig, van in recs:
        cur = bytes(slot[o:o + len(orig)])
        if cur == orig: continue
        if cur != van: kept += 1; continue
        slot[o:o + len(orig)] = orig
        placed += 1
    return ents, placed, kept


def eq_pick(slot, files):
    """which pair file a load takes, and where the next write goes. files = [_eq0 bytes or None, _eq1 bytes or None].
    The candidates are the valid files of the slot's link: the one whose sequence GU's slot names, else (no name: a core
    from before the pair saved the slot; or a name no file has: an older GU save restored) the newest. A name that no
    valid file has while some file can't be read (damaged, or a newer version) blocks: nothing merged, nothing
    written this session. The next write goes to the file not picked, with a sequence past every one seen; leftover =
    that file is newer than the one picked (a write whose GU save never committed): overwrite it at the next save even
    when nothing changed, so that the newest is always a committed one"""
    l, name = link_of(slot), eq_name(slot)
    hd, bad = [None, None], False
    for i, f in enumerate(files):
        if f is None: continue
        try: hd[i] = eq_parse(f)[0]
        except ValueError: bad = True
    cand = [i for i in (0, 1) if l and hd[i] and hd[i]['link'] == l[0]]
    exact = [i for i in cand if name and hd[i]['seq'] == name]
    pick = exact[0] if exact else max(cand, key=lambda i: hd[i]['seq'], default=None)
    blocked = not exact and name != 0 and bad
    if blocked: pick = None
    to = 0 if pick is None else 1 - pick
    seq = max([hd[i]['seq'] for i in cand] + [name]) + 1
    leftover = pick is not None and to in cand and hd[to]['seq'] > hd[pick]['seq']
    return dict(pick=pick, to=to, seq=seq, leftover=leftover, blocked=blocked)


def eq_unpack(f):
    hd, ents, recs = eq_parse(f)
    lines = ['mhgu_de_eq v%d link %08x seq %d entries %d sets %d' % (hd['version'], hd['link'], hd['seq'], hd['n'],
                                                                      hd['sets'])]
    lines += ['entry %d: %s' % (EQBOX_N + i, ents[ENTRY * i: ENTRY * (i + 1)].hex()) for i in range(hd['n'])
              if any(ents[ENTRY * i: ENTRY * (i + 1)])]
    lines += ['set %d: %s' % (MYSET_N + k, ents[EQ_BYTES + EQ_SET * k: EQ_BYTES + EQ_SET * (k + 1)].hex())
              for k in range(hd['sets']) if any(ents[EQ_BYTES + EQ_SET * k: EQ_BYTES + EQ_SET * (k + 1)])]
    lines += [describe(K_BYTES, 0, struct.pack('<IH', o, len(a)) + a + b) for o, a, b in recs]
    lines.append('# %d of %d bytes used' % (hd['used'], EQ_FILE_SIZE))
    return '\n'.join(lines) + '\n'


def eq_pack(text):
    lines = [l for l in text.splitlines() if l.strip() and not l.startswith('#')]
    w = lines[0].split()
    link, seq, n = int(w[3], 16), int(w[5]), int(w[7])
    ents, recs = bytearray(EQ_DATA), []
    for l in lines[1:]:
        if l.startswith('entry '):
            i = int(l.split()[1].rstrip(':')) - EQBOX_N
            ents[ENTRY * i: ENTRY * (i + 1)] = bytes.fromhex(l.split()[2])
        elif l.startswith('set '):
            k = EQ_BYTES + EQ_SET * (int(l.split()[1].rstrip(':')) - MYSET_N)
            ents[k: k + EQ_SET] = bytes.fromhex(l.split()[2])
        else:
            recs.append(rec(*undescribe(l)[::2]))
    return eq_finish(link, seq, n, ents, b''.join(recs))


# ------------------------------------------------------------------------------------------------ check

def check(slot, quests):
    """[text] of every added thing a slot still holds (the link record aside)"""
    rs = records_of(slot, quests)
    if rs is None: return ['the hunter holds an added weapon and the box has no free entry']
    out = []
    for r, _ in rs:
        out.append(describe(r[0], r[1], r[4:]))
    return out


def describe(k, fl, p):
    if k == K_ITEM:
        s_, i, iid, cnt = struct.unpack_from('<BHHB', p, 0)
        return 'item %s %d: %d x %d' % (STORES[s_] if s_ < 3 else s_, i, iid, cnt)
    if k in (K_GEAR, K_OTGEAR):
        i = struct.unpack_from('<H', p, 0)[0]
        kd, c = kind_of(p[2:])
        return '%s %d: %s %d id %d raw %s' % (KIND_NAMES[k], i, kd, c, u16(p, 4), p[2:].hex())
    if k == K_BYTES:
        o, n = struct.unpack_from('<IH', p, 0)
        return 'bytes %#x %d: %s -> %s' % (o, n, p[6:6 + n].hex(), p[6 + n:6 + 2 * n].hex())
    if k == K_REGION:
        o, n = struct.unpack_from('<IH', p, 0)
        return 'region %#x %d: %s' % (o, n, p[6:].hex())
    if k == K_BITS:
        o, b, n = struct.unpack_from('<IHH', p, 0)
        return 'bits %#x %d %d' % (o, b, n)
    if k == K_QUESTS:
        m, n = struct.unpack_from('<BH', p, 0)
        return 'quests %s %s' % (('cleared', 'seen', 'failed')[m], ' '.join(str(struct.unpack_from('<I', p, 3 + 4 * x)[0])
                                                                             for x in range(n)))
    if k == K_ASIDE:
        return 'aside ' + describe(p[0], p[1], p[4:])
    return 'kind %d flags %d %s' % (k, fl, p.hex())


def undescribe(line):
    """one unpack line back to (kind, flags, payload)"""
    w = line.split()
    if w[0] == 'aside':
        k, fl, p = undescribe(line[len('aside '):])
        return K_ASIDE, 0, rec(k, p, fl)
    if w[0] == 'item':
        cnt = int(w[5])
        return K_ITEM, 0, struct.pack('<BHHB', STORES.index(w[1]), int(w[2].rstrip(':')), int(w[3]), cnt)
    if w[0] in ('gear', 'otgear'):
        return (K_GEAR if w[0] == 'gear' else K_OTGEAR), 0, struct.pack('<H', int(w[1].rstrip(':'))) + \
            bytes.fromhex(w[-1])
    if w[0] == 'bytes':
        o, n = int(w[1], 16), int(w[2].rstrip(':'))
        return K_BYTES, 0, struct.pack('<IH', o, n) + bytes.fromhex(w[3]) + bytes.fromhex(w[5])
    if w[0] == 'region':
        o, n = int(w[1], 16), int(w[2].rstrip(':'))
        return K_REGION, 0, struct.pack('<IH', o, n) + bytes.fromhex(w[3])
    if w[0] == 'bits':
        return K_BITS, 0, struct.pack('<IHH', int(w[1], 16), int(w[2]), int(w[3]))
    if w[0] == 'quests':
        ids = [int(x) for x in w[2:]]
        return K_QUESTS, 0, struct.pack('<BH', ('cleared', 'seen', 'failed').index(w[1]), len(ids)) + \
            b''.join(struct.pack('<I', q) for q in ids)
    if w[0] == 'kind':
        return int(w[1]), int(w[3]), bytes.fromhex(w[4]) if len(w) > 4 else b''
    raise ValueError('unknown line: ' + line)


def unpack(f):
    hd, rs = parse(f)
    lines = ['mhgu_de v%d link %08x generation %d slot_hash %08x' % (hd['version'], hd['link'], hd['generation'],
                                                                      hd['slot_hash'])]
    lines += [describe(k, fl, p) for k, fl, p in rs]
    lines.append('# %d of %d bytes used' % (hd['used'], FILE_SIZE))
    return '\n'.join(lines) + '\n'


def pack(text):
    lines = [l for l in text.splitlines() if l.strip() and not l.startswith('#')]
    w = lines[0].split()
    link, gen, h = int(w[3], 16), int(w[5]), int(w[7], 16)
    rs = [undescribe(l) for l in lines[1:]]
    body = b''.join(rec(k, p, fl) for k, fl, p in rs)
    return finish(body, link, gen, h, VERSION_EXT if any(k == K_EXT for k, _, _ in rs) else VERSION)


# ------------------------------------------------------------------------------------------------ GU's file

def slots(data):
    """[(k, char base in the file)] of the used slots of a GU `system` file"""
    blob = CONTAINER
    out = []
    for k in range(SLOTS):
        if data[blob + SLOT_USED + k]:
            out.append((k, blob + struct.unpack_from('<I', data, blob + SLOT_PTR + 4 * k)[0]))
    return out


def test(path=None):
    quests = quest_bits()
    bad = 0
    def roundtrip(name, slot):
        nonlocal bad
        orig = bytes(slot)
        s = bytearray(slot)
        f, left = split(s, quests, 0x1234, 1)
        if f is None: print('FAIL %s: no split' % name); bad += 1; return
        left_over = check(s, quests)
        if left_over and not left: print('FAIL %s: left in the slot: %s' % (name, left_over[:3])); bad += 1
        st = merge(s, f, quests)
        if bytes(s[:RESERVED]) + bytes(s[RESERVED + LINK_N:]) != orig[:RESERVED] + orig[RESERVED + LINK_N:]:
            diff = [i for i in range(len(orig)) if s[i] != orig[i] and not RESERVED <= i < RESERVED + LINK_N]
            print('FAIL %s: merge(split) differs at %d bytes, first %#x' % (name, len(diff), diff[0])); bad += 1
        elif not st['exact'] or st['aside']:
            print('FAIL %s: not exact (%s)' % (name, st)); bad += 1
        else:
            print('ok %s: %d bytes, %d records, %d placed' % (name, len(f), len(parse(f)[1]), st['placed']))
        if pack(unpack(f)) != f: print('FAIL %s: pack(unpack) differs' % name); bad += 1
    if path:
        data = open(path, 'rb').read()
        for k, base in slots(data):
            roundtrip('%s slot %d' % (os.path.basename(path), k + 1), bytearray(data[base:base + SLOT_SIZE]))
    syn = bytearray(SLOT_SIZE)                      # synthetic: one of each kind
    setbits(syn, BOX, 19 * 5, 12, 2980); setbits(syn, BOX, 19 * 5 + 12, 7, 7)
    setbits(syn, BOX, 19 * 6, 12, 100); setbits(syn, BOX, 19 * 6 + 12, 7, 3)
    struct.pack_into('<HH', syn, LOADOUTS + LOADOUT_SZ * 2 + LOADOUT_ITEMS + 4 * 3, 2995, 2)
    struct.pack_into('<HH', syn, EQBOX + ENTRY * 0, 7 + 2, 140)                      # an added hammer
    struct.pack_into('<HHH3H', syn, EQBOX + ENTRY * 1, 1, 10, 0, 2890, 300, 0)        # vanilla helm, an added jewel
    struct.pack_into('<HHH', syn, EQBOX + ENTRY * 2, 2 | (3 << 10), 20, 1290)        # vanilla mail, an added look
    struct.pack_into('<HH', syn, EQBOX + ENTRY * 3, 1, 1300)                         # an added helm
    struct.pack_into('<7H', syn, WORN, 0, 3, 2, NONE, NONE, NONE, NONE)
    for o in WEAPON_CLASS: syn[o] = 2
    struct.pack_into('<7H', syn, MYSETS + MYSET * 4 + 0x30, 0, 3, NONE, NONE, NONE, NONE, NONE)
    setbits(syn, OBTAINED, 2980, 1, 1)
    syn[RESERVED + 0x27C:RESERVED + 0x280] = b'MH4S'
    if quests: setbits(syn, QUEST_MAPS[0], quests[0][0], 1, 1)
    roundtrip('synthetic', syn)
    hc = bytearray(syn)                             # the worn added helm in the slot header's copy too
    hc[WORN_CACHE + 48: WORN_CACHE + 48 + ENTRY] = syn[EQBOX + ENTRY * 3: EQBOX + ENTRY * 4]
    roundtrip('synthetic, an added helm in the header copy', hc)
    split(hc, quests, 0x1234, 1)
    if hc[WORN_CACHE + 48: WORN_CACHE + 48 + ENTRY] != struct.pack('<H', 1) + bytes(ENTRY - 2):
        print('FAIL the header copy of an added helm is not an empty helm'); bad += 1
    ot = palico_case(syn)
    roundtrip('synthetic + Palico gear', ot)
    s = bytearray(ot)
    f, _ = split(s, quests, 0x1234, 1)
    if s[WORN_CACHE + 4: WORN_CACHE + 4 + ENTRY] != struct.pack('<H', 22) + bytes(ENTRY - 2) or \
            u16(s, OT_RECS + OT_REC * 2 + 0x100) != NONE or any(s[CARD_OT + 580 + 44: CARD_OT + 580 + 88]):
        print('FAIL Palico gear: the Prowler copy, the Palico\'s reference or the card entry not cleaned'); bad += 1
    struct.pack_into('<HH', s, OT_BOX + ENTRY * 1, 22, 2)       # GU's slot took the added weapon's entry meanwhile
    merge(s, f, quests)
    j = next(x for x in range(OT_BOX_N) if u16(s, OT_BOX + ENTRY * x + 2) == GU_OT_WEAPON)
    if u16(s, OT_RECS + OT_REC * 2 + 0x100) != j or u16(s, OT_SETS + OT_SET + 0x2A) != j:
        print('FAIL Palico gear: the references did not follow the weapon to entry %d' % j); bad += 1
    else:
        print('ok Palico gear: the moved weapon (entry 1 -> %d) is still worn and in its set' % j)
    bad += test_ext(syn, quests)
    bad += test_eq(quests)
    return bad


def palico_case(syn):
    """syn + Palico gear: an added weapon and helm worn by Palico 2 and in Palico set 1, buddy 1's card helm, a
    Prowler's header copy of the weapon, Palico Smithy bits"""
    ot = bytearray(syn)
    for i, (t, x) in enumerate(((22, 1), (22, GU_OT_WEAPON), (23, GU_OT_ARMOR + 1), (24, 100))):
        struct.pack_into('<HH', ot, OT_BOX + ENTRY * i, t, x)
    struct.pack_into('<7H', ot, OT_RECS + OT_REC * 2 + 0x100, 1, 2, 3, NONE, NONE, NONE, NONE)
    struct.pack_into('<3H', ot, OT_SETS + OT_SET + 0x2A, 1, NONE, 3)
    struct.pack_into('<HH', ot, CARD_OT + 580 + 44, 23, GU_OT_ARMOR + 1)
    struct.pack_into('<HH', ot, WORN_CACHE + 4, 22, GU_OT_WEAPON)
    setbits(ot, OT_SMITHY, GU_OT_WEAPON_CREATE, 2, 3)
    setbits(ot, OT_SMITHY + 136 + 68, GU_OT_ARMOR_CREATE + 1, 1, 1)
    return ot


# split(slot, OLD_QUESTS, 7, 1) of the slots old_cases() makes, by the release before the extension record (file +
# cleaned slot, sha256, 16 digits): an empty extension must not change a byte
OLD_QUESTS = [(40, 10501), (1509, 10542)]
OLD_HASHES = {'synthetic': 'f4e78a8096278073', 'added IDs in the box': '1af5ee4234548c2d'}


def old_cases(syn, quests):
    """[(name, slot)] that don't depend on the registry: the synthetic slot with its quest bit at OLD_QUESTS', and a
    box of added IDs"""
    s = bytearray(syn)
    if quests: setbits(s, QUEST_MAPS[0], quests[0][0], 1, 0)
    setbits(s, QUEST_MAPS[0], OLD_QUESTS[0][0], 1, 1)
    added = bytearray(SLOT_SIZE)
    for i, (iid, c) in ((0, (2991, 99)), (1, (100, 99)), (10, (2889, 5)), (2299, (2980, 1))):
        setbits(added, BOX, 19 * i, 12, iid); setbits(added, BOX, 19 * i + 12, 7, c)
    setbits(added, POUCH, 0, 12, 2991); setbits(added, POUCH, 12, 7, 3)
    return [('synthetic', s), ('added IDs in the box', added)]


def old_hash(slot, ext):
    import hashlib
    s = bytearray(slot)
    f, _ = split(s, OLD_QUESTS, 7, 1, ext=ext)
    return hashlib.sha256(f + bytes(s)).hexdigest()[:16]


def test_ext(syn, quests):
    """the extension record (the item box's slots 2300..4599): an empty extension splits as the release before the
    record did (OLD_HASHES), a full one round-trips, comes first past the budget, an old file merges without it, a
    release before it refuses the file (its check word is version 1's inverted), and a slot that can't be split still
    keeps it"""
    bad = 0
    def fail(msg):
        nonlocal bad
        print('FAIL ext: ' + msg); bad += 1
    for name, slot in old_cases(syn, quests):
        for e in (None, bytes(EXT_BYTES)):
            h = old_hash(slot, e)
            if h != OLD_HASHES[name]: fail('%s: an empty extension does not split as before the record (%s)' % (name, h))
    ext = bytearray(EXT_BYTES)
    for i in range(0, EXT_N, 7): struct.pack_into('<HH', ext, 4 * i, 1 + i % 2900, 1 + i % 99)
    struct.pack_into('<HH', ext, 4 * (EXT_N - 1), 2981, 99)                         # an added ID, the last slot
    a = bytearray(syn)
    f, left = split(a, quests, 7, 1, ext=ext)
    hd, rs = parse(f)
    if hd['version'] != VERSION_EXT or rs[0][0] != K_EXT or left: fail('not version 2 with the record first')
    if len(rs[0][2]) != 2 + (19 * EXT_N + 7) // 8: fail('a full extension takes %d bytes' % len(rs[0][2]))
    st = merge(a, f, quests)
    if st['ext'] != bytes(ext) or not st['exact'] or st['aside']: fail('round trip: %s' % {k: v for k, v in st.items() if k != 'ext'})
    if bytes(a[:RESERVED]) + bytes(a[RESERVED + LINK_N:]) != bytes(syn[:RESERVED]) + bytes(syn[RESERVED + LINK_N:]):
        fail('round trip: the slot differs')
    if fnv(f[16:hd['used']], fnv(f[:12])) == struct.unpack_from('<I', f, 12)[0]:
        fail('a reader before the record (version 1 check word, no version test) takes a version 2 file')
    a = bytearray(syn)
    f, left = split(a, quests, 7, 1, budget=HEADER + 4 + len(rs[0][2]) + 10, ext=ext)
    if parse(f)[1][0][0] != K_EXT or not left: fail('past the budget: the record not first, or nothing left')
    f1, _ = split(bytearray(syn), quests, 7, 1)
    if parse(f1)[0]['version'] != VERSION or merge(bytearray(syn), f1, quests)['ext'] != bytes(EXT_BYTES):
        fail('a file without the record')
    w = bytearray(syn)                               # worn added hammer, no vanilla weapon, no empty entry
    for j in range(1, EQBOX_N): struct.pack_into('<HH', w, EQBOX + ENTRY * j, 1, 10 + j % 50)
    if split(bytearray(w), quests, 7, 1)[0] is not None: fail('the weapon case splits without an extension')
    a = bytearray(w)
    f, _ = split(a, quests, 7, 1, aside=[rec(K_ITEM, struct.pack('<BHHB', 0, 3, 2981, 4))], ext=ext)
    kinds = [k for k, _, _ in parse(f)[1]] if f else []
    if kinds != [K_EXT, K_ASIDE] or link_of(a)[2] != SPLIT: fail('the weapon case with an extension: %s' % kinds)
    if bytes(a[:RESERVED]) + bytes(a[RESERVED + LINK_N:]) != bytes(w[:RESERVED]) + bytes(w[RESERVED + LINK_N:]):
        fail('the weapon case changed more than the link record')
    if f and merge(a, f, quests)['ext'] != bytes(ext): fail('the weapon case: the extension does not come back')
    if not bad: print('ok extension record')
    return bad


def eq_entry(t, i, jewels=(0, 0, 0)):
    e = bytearray(ENTRY)
    struct.pack_into('<HHH3H', e, 0, t, i, 0, *jewels)
    return bytes(e)


def eq_set(name, idx, decos=()):
    """a set in sEquipBox's layout: its name, 7 box indexes (NONE past those given), decoration copies"""
    v = bytearray(EQ_SET)
    v[:len(name)] = name
    struct.pack_into('<7H', v, EQ_SET_IDX, *(list(idx) + [NONE] * (7 - len(idx))))
    struct.pack_into('<%dH' % len(decos), v, EQ_SET_DECO, *decos)
    return bytes(v)


def eq_cases():
    """[(name, slot, payload, (worn weapon, weapon class) after the split)]: indexes past 1999 in the worn gear and My
    Sets, with each worn weapon fallback; sets 40.. in the payload (the last case: none, a version-1 file)"""
    out = []
    ents = bytearray(EQ_DATA)
    for i, e in ((500, eq_entry(7 + 4, 30)), (600, eq_entry(1, 40)), (700, eq_entry(2, 1300, (2890, 5, 0))),
                 (0, eq_entry(3, 12)), (1999, eq_entry(7 + 4, 140))):
        ents[ENTRY * i: ENTRY * (i + 1)] = e
    for k, v in ((5, eq_set(b'Set 46', (2500, 3, 2700), (2890, 5, 0))), (EQ_SET_N - 1, eq_set(b'Set 200', (1,)))):
        ents[EQ_BYTES + EQ_SET * k: EQ_BYTES + EQ_SET * (k + 1)] = v
    s = bytearray(SLOT_SIZE)
    s[EQBOX + ENTRY: EQBOX + 2 * ENTRY] = eq_entry(7 + 2, 5)                   # a vanilla hammer (another class)
    s[EQBOX + 3 * ENTRY: EQBOX + 4 * ENTRY] = eq_entry(2, 1300)                # an added chest, worn
    struct.pack_into('<7H', s, WORN, 2500, 2600, 3, NONE, NONE, NONE, 2000)
    for o in WEAPON_CLASS: s[o] = 4
    s[WORN_CACHE + 4: WORN_CACHE + 4 + ENTRY] = ents[ENTRY * 500: ENTRY * 501]
    s[WORN_CACHE + 48: WORN_CACHE + 48 + ENTRY] = ents[ENTRY * 600: ENTRY * 601]
    struct.pack_into('<7H', s, MYSETS + MYSET * 4 + 0x30, 2700, 1, NONE, NONE, NONE, NONE, 3999)
    struct.pack_into('<3H', s, MYSETS + MYSET * 4 + 0x3E, 2890, 5, 0)
    struct.pack_into('<H', s, MYSETS + MYSET * 39 + 0x30 + 12, 2000)
    out.append(('past 1999, a weapon of another class', bytes(s), bytes(ents), (1, 2)))
    t = bytearray(s)
    t[EQBOX + 9 * ENTRY: EQBOX + 10 * ENTRY] = eq_entry(7 + 4, 3)              # a vanilla weapon of the class
    out.append(('past 1999, a weapon of the class', bytes(t), bytes(ents), (9, 4)))
    t = bytearray(s)
    t[EQBOX + ENTRY: EQBOX + 2 * ENTRY] = bytes(ENTRY)
    for j in range(5, EQBOX_N, 3): t[EQBOX + ENTRY * j: EQBOX + ENTRY * j + 4] = eq_entry(1, 10)[:4]
    out.append(('past 1999, a starter weapon', bytes(t), bytes(ents), (0, STARTER[0])))
    for j in range(EQBOX_N):
        if not any(t[EQBOX + ENTRY * j: EQBOX + ENTRY * (j + 1)]):
            t[EQBOX + ENTRY * j: EQBOX + ENTRY * j + 4] = eq_entry(5, 9)[:4]
    out.append(('past 1999, the first 2000 full, no vanilla weapon', bytes(t), bytes(ents), (NONE, 4)))
    v = bytearray(SLOT_SIZE)                                                    # a vanilla character, entries only
    out.append(('entries past 1999 only, no link', bytes(v), bytes(ents), (0, 0)))
    out.append(('entries past 1999 only, no set (version 1)', bytes(v), bytes(ents[:EQ_BYTES]), (0, 0)))
    return out


def eq_pick_cases():
    """[(name, slot, [file0, file1], (pick, to, seq, leftover, blocked))]: every crash point of a save ((a) the pair
    file written and committed, (b) `system` and the main file, (c) `system_backup`) and the odd saves around them"""
    L, M_ = 0x1234, 0x5678
    def slot(name, link=L):
        s = bytearray(SLOT_SIZE)
        if link: set_link(s, link, 9, SPLIT); s[RESERVED + 13:RESERVED + 16] = name.to_bytes(3, 'little')
        return bytes(s)
    def mk(seq, link=L): return eq_finish(link, seq, 1, eq_entry(1, 10), b'')
    torn = mk(6)[:40]
    v2 = bytearray(mk(5)); v2[4] = EQ_VERSION + 1
    struct.pack_into('<I', v2, 12, fnv(v2[16:], fnv(v2[:12])))
    return [
        ('saved, the other file older', slot(5), [mk(5), mk(4)], (0, 1, 6, False, False)),
        ('crash during (a)', slot(5), [torn, mk(5)], (1, 0, 6, False, False)),
        ('crash between (a) and (b)', slot(5), [mk(6), mk(5)], (1, 0, 7, True, False)),
        ('crash between (b) and (c), system read', slot(6), [mk(6), mk(5)], (0, 1, 7, False, False)),
        ('crash between (b) and (c), system_backup read', slot(5), [mk(6), mk(5)], (1, 0, 7, True, False)),
        ('saved since without writing the pair (unchanged, Switch, vanilla GU)', slot(5), [mk(4), mk(5)],
         (1, 0, 6, False, False)),
        ('a core from before the pair saved the slot', slot(0), [mk(4), mk(5)], (1, 0, 6, False, False)),
        ('an older GU save restored', slot(2), [mk(4), mk(5)], (1, 0, 6, False, False)),
        ('first pair of a linked slot', slot(0), [None, None], (None, 0, 1, False, False)),
        ('crash during the first (a)', slot(0), [torn, None], (None, 0, 1, False, False)),
        ('a new character over a deleted one\'s files', slot(0, 0), [mk(3, M_), mk(4, M_)], (None, 0, 1, False, False)),
        ('another character\'s files', slot(5), [mk(3, M_), mk(4, M_)], (None, 0, 6, False, False)),
        ('the named file damaged', slot(5), [torn, mk(4)], (None, 0, 6, False, True)),
        ('the named file of a newer version', slot(5), [bytes(v2), None], (None, 0, 6, False, True)),
    ]


def eq_pick_tuple(slot, files):
    p = eq_pick(slot, files)
    return p['pick'], p['to'], p['seq'], p['leftover'], p['blocked']


def test_eq(quests):
    """the equipment pair: no index past 1999 left in GU's slot, the main split on top unchanged, merge(split) gives the
    slot and the entries back, a compute-only split writes the same file, pack(unpack), GU's change wins, the pick"""
    bad = 0
    def fail(msg):
        nonlocal bad
        print('FAIL eq: ' + msg); bad += 1
    for name, orig, ents, wpn in eq_cases():
        s = bytearray(orig)
        f = eq_split(s, ents, 0xC0FFEE, 3)
        if (u16(s, WORN), s[WEAPON_CLASS[0]], s[WEAPON_CLASS[1]]) != wpn + wpn[1:]: fail('%s: the worn weapon' % name)
        if eq_split(bytearray(orig), ents, 0xC0FFEE, 3, clean=False) != f: fail('%s: compute-only differs' % name)
        idx = [u16(s, WORN + 2 * k) for k in range(7)] + [u16(s, MYSETS + MYSET * m + 0x30 + 2 * j)
                                                          for m in range(MYSET_N) for j in range(7)]
        if any(i != NONE and i >= EQBOX_N for i in idx): fail('%s: an index past 1999 left in the slot' % name)
        if any(s[WORN_CACHE + 44 * k + 4: WORN_CACHE + 44 * k + 4 + ENTRY] !=
               orig[WORN_CACHE + 44 * k + 4: WORN_CACHE + 44 * k + 4 + ENTRY] for k in range(1, 7)):
            fail('%s: the pair split changed a header copy of armor or talisman' % name)
        if eq_name(s) != 3 or link_of(s)[0] != (link_of(orig) or (0xC0FFEE,))[0]: fail('%s: link' % name)
        mf, _ = split(s, quests, 0xC0FFEE, 1)
        if eq_name(s) != 3: fail('%s: the main split lost the name' % name)
        if pack(unpack(mf)) != mf or eq_pack(eq_unpack(f)) != f: fail('%s: pack(unpack) differs' % name)
        st = merge(s, mf, quests)
        back, placed, kept = eq_merge(s, f)
        if not st['exact'] or kept or back != ents + bytes(EQ_DATA - len(ents)):
            fail('%s: not exact (%s, kept %d)' % (name, st, kept))
        if eq_parse(f)[0]['version'] != (2 if any(ents[EQ_BYTES:]) else 1): fail('%s: the version' % name)
        if bytes(s[:RESERVED]) + bytes(s[RESERVED + LINK_N:]) != orig[:RESERVED] + orig[RESERVED + LINK_N:]:
            fail('%s: merge(split) differs at %#x' % (name, next(i for i in range(SLOT_SIZE) if s[i] != orig[i])))
        print('ok eq %s: %d bytes, %d record(s) placed, main file %d bytes' % (name, len(f), placed, len(mf)))
    name, orig, ents, _ = eq_cases()[0]              # GU's slot changed where the pair left a replacement: GU's wins
    s = bytearray(orig)
    f = eq_split(s, ents, 7, 1)
    struct.pack_into('<H', s, WORN, NONE)
    if eq_merge(s, f)[2] != 1 or u16(s, WORN) != NONE or u16(s, WORN + 2) != 2600: fail('a changed worn weapon')
    back = eq_merge(bytearray(orig), f, {0: 4, 3: 9, 2700: 1})[0]   # the main merge moved entries 0, 3 (2700: none)
    if any(back[EQ_BYTES + EQ_SET * 6: EQ_BYTES + EQ_SET * 7]): fail('a set not stored got an index')
    if u16(back, EQ_BYTES + EQ_SET * 5 + EQ_SET_IDX + 2) != 9 or u16(back, EQ_BYTES + EQ_SET * 5 + EQ_SET_IDX + 4) != 2700:
        fail('a moved piece in a set past 39')
    for name, slot_, files, want in eq_pick_cases():
        got = eq_pick_tuple(slot_, files)
        if got != want: fail('pick, %s: %s, expected %s' % (name, got, want))
    if not bad: print('ok equipment pair (%d pick cases)' % len(eq_pick_cases()))
    return bad


def main(a):
    if not a or a[0] not in ('check', 'split', 'merge', 'unpack', 'pack', 'test'):
        sys.exit(__doc__)
    cmd = a[0]
    if cmd == 'unpack':
        f = open(a[1], 'rb').read()
        sys.stdout.write(eq_unpack(f) if f[:4] == EQ_MAGIC else unpack(f)); return
    if cmd == 'pack':
        t = open(a[1], encoding='utf-8').read()
        open(a[2], 'wb').write(eq_pack(t) if t.startswith('mhgu_de_eq') else pack(t)); return
    if cmd == 'test':
        sys.exit(1 if test(a[1] if len(a) > 1 else None) else 0)
    quests = quest_bits()
    data = bytearray(open(a[1], 'rb').read())
    if cmd == 'check':
        for k, base in slots(data):
            s = data[base:base + SLOT_SIZE]
            l = check(s, quests)
            print('slot %d: %s, %d added thing(s)' % (k + 1, 'link %s' % (link_of(s),) if link_of(s) else 'no link', len(l)))
            for x in l[:40]: print('  ' + x)
        return
    if cmd == 'split':
        os.makedirs(a[2], exist_ok=True)
        for k, base in slots(data):
            s = bytearray(data[base:base + SLOT_SIZE])
            f, left = split(s, quests, int.from_bytes(os.urandom(4), 'little') | 1, 1)
            if f is None: print('slot %d: not split (nothing for the hunter to hold)' % (k + 1)); continue
            data[base:base + SLOT_SIZE] = s
            # padded to the size the game creates it at: its write fails past the end of the file
            open(os.path.join(a[2], 'mhgu_de_%d.bin' % (k + 1)), 'wb').write(bytes(f) + bytes(max(0, FILE_SIZE - len(f))))
            print('slot %d: %d bytes, %d record(s) left in the slot by the budget' % (k + 1, len(f), left))
        open(os.path.join(a[2], 'system'), 'wb').write(data)
        return
    if cmd == 'merge':
        for k, base in slots(data):
            p = os.path.join(a[2], 'mhgu_de_%d.bin' % (k + 1))
            if not os.path.exists(p): continue
            s = bytearray(data[base:base + SLOT_SIZE])
            st = merge(s, open(p, 'rb').read(), quests)
            data[base:base + SLOT_SIZE] = s
            print('slot %d: %s' % (k + 1, st))
        open(a[3], 'wb').write(data)


if __name__ == '__main__':
    main(sys.argv[1:])
