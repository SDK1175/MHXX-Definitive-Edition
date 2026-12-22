# Black Gravios port

Source: MH4U em041 (class uEm038, shared with Basarios em038, Ruby Basarios em039 and Gravios em040). Target: GU's
Basarios / Gravios class uEm004_00, variant 1 of Gravios (GU ID 0x105, arc `nativeNX/arc/enemy/em005_01.arc`). Same
route as Tigerstripe Zamtrios and Stygian Zinogre (their notes/plan.md). Process: notes/porting-guide.md.

Facts are read in code or data unless marked "inferred" (strong reading, not proven) or "guess".

2026-12-14 supply box as in 4U (1.0.11, user rule): the builder now calls quest4u.box_4u (4U's box and its own
delivery triggers, questData +0x58..+0x63 always written). All 8 quest arcs are byte-identical to before (his boxes
were 4U's already; +0x58 = 01 01 .. 04 04 everywhere). 4U's Torches stay left out (GU has none).

## Identification
- 4U em numbers (4U emName): 38 Basarios, 39 Ruby Basarios, 40 Gravios, 41 Black Gravios, 115 'Gravios' again.
- 4U class: no uEm040 / uEm041 DTI exists. uEm038 (DTI 0x10b70d0, vtable 0xe67ccc, slot-44 dispatch 0x807e5c) holds
  every em-38..41 test: `ldrb [.., #0x1c0]` followed by `cmp #41` at 7ffb8c 805320 805920 808fb8 80910c 8091f0 919c38
  9303bc 931e80 (scan of tests within 6 instructions of the load: under-counts, as Tigerstripe's did). 808fb8 tests
  `41 || 115 || 40` together. What em115 is stays open (guess: a quest-only Gravios variant).
- GU: Gravios = em 0x5 (em005_00), registry index 113; Basarios = 0x4, index 112. Both registry entries point at DTI
  0x18518f8, which GU's static init at 0x503d8 builds with the name "uEm004_00" (gu_pcrefs). 0x105 is free.
- Size record (4U 0xf32008 + 16 x 41): 2098.7 cm, 0.97 / 1.17 / 1.23 (package.toml [size]).

## IDs (allocations.toml)
| what | value | note |
|---|---|---|
| GU ID | 0x105 | em 5, variant 1 |
| registry index | 144 | after Stygian Zinogre 143 |
| save slot / name entry | 111 / 111 | `dummy7`, the last free slot |
| Notes entry | 128 | past the save map, no save bit (module/notes.c; core with the entries past the map, since 1.0.1) |
| UI icon | 204 | 4U icon 43 (its quests' board icon; Gravios' is 42) |
| file IDs | 0x10900..0x1093f | |
| quests | 10780 11430 10781 1025 1056 10782 10783 11451 | 4U m10611 m10923 m10601 m00911 m00902 m10606 m10615 m10927 |
| items, gear | 3036..3040; [monster.append] | materials; armor / weapon records appended (allocations.toml) |

## 4U data em040 vs em041
- em041.arc ships em040's motions, camera, AI, sound call (em038) and effects byte for byte (78 files), and em041's
  attackdata / hitsize / bodydata equal em040's. Attack / hit / body data, motions, command table, sounds, effects:
  byte-equal. His attacks differ from Gravios' by the quest attack row (ported per quest), the AI's em switches and
  the 4U code branches below.
- emd: 24 bytes differ (word-32 part colours, darker; no GU field, not ported).
- etd: 60 bytes differ: word 5 part table (2 B), words 7 / 8 per-part tables (47 B; em041 zeroes many values) -> all in
  the dttune via dt_convert; word 24 (10 B, lower values in em041) -> dttune +0x358 by unconverted_blocks (role a
  guess: durations of a repeated condition). Header word 4: em040 points to a 52-byte record list (GU em005_00 holds
  the same record at +0x4ee), em041 to an empty list (ff ff): role unknown, not ported (open).
- Every 4U em040 motion (banks 0..4, which em041 ships) is in GU em005_00's motion lists with the same frame count,
  except bank 0 motion 103 (GU 261 frames, 4U 433); none to convert.
- The em005_01 model's skeleton equals GU em005_00's (37 bones, same parents / ids / positions), so GU- and 4U-effect
  joints land where they do on GU Gravios; a misplaced effect is not a joint mismatch.

## Arc (tools/build_em005_01_arc.py)
- Own files: the models (body + tail: textures, MRL on GU templates, 'solid_sphere' with em041_03_BM as GU's own
  em005_00 binds it), the parts XFS (GU states minus group 19, group 50 hidden), the dttune, the AI table (0x10909,
  manifest field 37), effects (0x1090a..0x1090c, fields 17 20 22) and PSLs (0x1090d..f). Everything else is GU
  Gravios' (em005_00 paths and file IDs, area data including map 12). No normal maps (as Tigerstripe).
- dttune: GU em005_00's = the dt_convert of 4U em040 at all 50 bytes where em040 and em041 differ; the port takes
  em041's values there. dt_convert writes the 4U AI distance ranges (etd words 10 / 11, issue #11) at +0x18e: em040's
  and em041's are equal (2 rows, no offsets), GU keeps its own there, and past them GU's file ends with the em041
  conversion's tail.
- tools/emdata4u.py parse_xfs_states follows the object layout: a byte scan misread GU em005_00's array size 0x5e0 as a
  group object (16 more GU XFS failed the same way); the 104 GU files read before give the same states.

## AI
### 4U: em switches in the table
em041.arc ships em040_cmd, but the script branches on the em number itself. EMC op 0x46 = a switch on the em number
(cases 38 / 39 / 40 / 41 / 115; GU's em005_00 / em004_00 tables have no op 0x46 at all):
- g0 s2 (top selector): case 41 jumps (op 0x20) to selectors 0x11 0x12 0x10 0x07 0x08 0x09 0x0a, 0x14 / 0x0d / 0x0d
  where case 40 takes 0x0e 0x0f 0x10 0x07 0x08 0x09 0x0a, 0x13 / 0x0b / 0x03: his own attack weights.
- g1 s39 / s70: case 41 native 7/71 where 40 / 115 / else take 7/57 (GU: both run d2da3c, r1 = 2 vs 0).
- g1 s65..s73 (11 sites): case 41 native 7/79 where else takes 2/3 (GU: 7/79 -> d2ef2c).
em 41 differs from em 40 in g0 s2, g1 s39, s65..s73.

### GU's AI language
- GU's EMC op handlers = jump table 0x837ac (entry + table address). 0x46 and 0xa6 -> 0x8470c (no-op: a 4U 0x46 block
  would run every case body in turn).
- GU's 0x91 (0x852bc) = switch on the em number (this+0xb5f4, 5 for Gravios and Black Gravios alike); 0x92 = switch on
  the variant (this+0xb5f5); 0x83 (0x89d34) = if this+0x1068 bit 6 (0x81f90; meaning a guess), an op 4U's table
  already uses 9 times.
- GU's em005_00 table = GU's rewrite of em040_cmd: 4U's 0x46 blocks became 0x91 blocks with case 4 (Basarios) and the
  else only (g1 s0 s6 s8 s65), so every case-41 body is gone. GU emptied what its Gravios no longer uses (`a6 ff`: g0
  s20 = his G-rank selector, g1 s35 s39 s42 s44 s45 s59 s60 s61 s70 s71); dropped 4U's rest bodies (op 0x80, GU's
  handler always skips them) and 3/7 in g0 s2 / g6 s0; added 0x83 turn-away wraps (23 scripts), the selector g0 s22
  (via a 0x4b test in g0 s2), 1/2 in g4 s0, another op-0x01 value in g12 s0 (0x12 -> 0x16, meaning a guess), group 16
  removed, and its area language (g0 s0 s1 s4, g20 s0; scripts 74..82 = area_act_tbl entry 113: wait, move, sleep,
  meal, dive kinds, move types 2 / 2 / 3 / 3, group 15). Group 1: 95 scripts vs 4U's 74, about 60 of the shared 74
  differ.
- GU's uEm004_00 code (0xd25000..0xd32000) reads only the em number, never the variant (no `#0xb5f5` there).
- GU uEm004_00's attack dispatcher d2fa94 (switch on num 0..90, cat 7) has its own handlers for 7/57, 7/71, 7/79 and
  every other 4U cat-7 action of em040_cmd (only 6 numbers go to its default d2ffc0). GU's em005_00 AI never calls
  7/71 / 7/79.

### His table (cmdtbl())
4U em040_cmd with every 0x46 block reduced to its case-41 body (Stygian's rule), GU's g0 s0 s1 s4 and g20 s0, GU's
(empty) group 16, GU's g0 s22 and g1 s74..s94 appended. Asserted: no 0x46 / 4U 0x91 left, no 4U area op in a script GU
changed, the scripts GU's taken / appended group-1 scripts call equal GU's, every GU entry number present. His own
selectors (g0 s2 case 41): 0x11 0x12 0x10 0x07..0x0a, rank 5 0x14, rank 2 0x0d, else 0x0d (Gravios: 0x0e 0x0f ..,
0x13 / 0x0b / 0x03). Ruled out: keeping GU's table and adding his selectors (GU's table has no trace of them).

g0 s2 routes by op 0x79 (target relation) to the selectors he shares with Gravios (s7 s8 s9 s10 s16 s17 s18) and
otherwise by rank to his own s13 (HR) / s20 (G). 7/50 and 7/17 come from the shared s23 (also s24 s68 s69); his own
moves only from s13 / s17 / s18 (s39: 7/58, 7/71), s20 / s21 (s68..s70: 7/79).

BG-only cat-7 actions of his table vs GU em005_00's: 7/28 7/31..33 (g1 s35), 7/42..45 (g1 s44 s45), 7/57 7/58 7/71
(g1 s39 s70), 7/79 7/80 (g0 s20, g1 s60 s61 s65..s73) = 13, plus 7/75 7/76 7/82..85 (g1 s59, called by no script) and
3/7 (g0 s2, g6 s0). 7/50 is in GU's own table too (g1 s23 s24 s68 s69, called from GU's g0 s3 s7..s19 s21 s22), so
GU's Gravios has that move.

Reachable from his selectors: g1 0..2 6..9 11 12 21..27 31 32 34 38..42 47..51 54..57 61 68..70. Scripts no script
calls (3..5 10 13..20 ...) are picked by code (GU keeps their numbers: same numbers, his 4U content).

### Dispatch check
Unicorn emulation of 4U slot 44 0x807e5c and GU slot 125 0xd31128 for every native of both tables; handler pairs by
motion / attack sets. Every action his table uses reaches the GU handler of 4U's handler with 4U's parameters, among
them 7/57 7/58 7/71 -> d2da3c r1 0 / 1 / 2 (= 4U 0x803e6c, motion 1084; GU keeps all four r1 == 2 branches), 7/79 7/80
-> d2ef2c (= 0x805eec: motions 562 7 1042 1045, attack 72), 7/28 7/31..33 7/42..45 -> d2d3a0 (= 0x8036f0: motions
1049 1079 1082 774), 3/7 -> d29e6c (= 0x7fe678), 2/13 -> d28d18 r1 1. Differences:

| actions | 4U | GU | his table |
|---|---|---|---|
| 1/38, 1/41 | 0x8011a4 (0, 1), 0x800b24 (3, 1) | 0xca10c = END | only g16 s0 (rest): group dropped, deviation |
| 7/75 76 82..85 | 0x803230 (r1, r2 = 1 / 2): shots 33 / 50 via 0x8081b0 -> 0x661f6c | d2d194 (r1, 0): GU dropped r2 and the shots | only g1 s59, which no script calls (who picks it in 4U: open, guess none): not ported |
| 7/25, 7/30, 7/56, 2/16, 1/10 .. 1/36, 6/0 .. 6/4, 7/0, 7/8, 7/9 | 4U handlers | GU's own handlers (same motions where checked) | used by GU's Gravios table too: GU's version kept (inferred safe) |

### Gaps checked
- Group 16 (4U rest script) never runs in GU (inferred): every write of the think group byte this+0x72fc (153 sites)
  stores 0, 1, 2 or 18 or restores a saved pair (this+0x7340 / 0x7350), and the group accessors 0x825ac / 0x825d0 /
  the direct reads ask for 3..14 and 17 only; GU's own Gravios table has no group-16 entry. Taking GU's empty group is
  GU-equivalent; nothing to port.
- g1 s59 (7/75 7/76 7/82..7/85, the shots): no script calls it (no token names 59 at all); no 4U code stores 59 as a
  script number (every `mov #59` before a call in 4U is an attack / action / motion number: 0x933144 0x914dfc 0x94ef9c
  0x94d788 0x94e350, inferred); GU emptied it. Not ported; the action log would show 7/75 .. 7/85 if anything picks it.

### 4U code tests of em 41
Of the 9 `cmp #41` sites in uEm038, 7 treat em 41 exactly as Gravios em 40 (7ffb8c 808fb8 80910c 8091f0 919c38 9303bc
931e80: shared branches, rank-5 G-rank tweak, sound 213 posts, state setup). Two are his own (with em 115), both in
the beam handler 0x8050e0, every frame of its step 1 (805918 is reached from both the volley and the no-volley path):
- 805320: posts effect request 8 (0x809ae0(this, 8, 0), kind 50) at frame 10 when the state flag [+0x8c88]+0x28 bit 1
  is set and bit 2 is not; Gravios never posts it there.
- 805920: in the attack that fires shells 45 / 46 / 47 (1 or, from rank 5, 3 of them), em 41 always runs
  0x808410(this, 1, 120): frame 120 effect request 6 (em040_013, mask 1 or 1 << 8 with state bit 4) + sound 216,
  frame 140 attack 26 (57 with state bit 4) = a heat burst after every beam of 7/73 / 7/89. Gravios runs it only when
  its state bits say so. Repeated bursts in 7/89 are 4U's: every beam of a series ends with it (0x805a3c..0x805a9c
  chains 7/89 / 7/90).
- A tenth site, 0x800e60 in 1/18 (0x800d60): stamina cost 0x93bac0(1, 20) for em 39 / 41, 30 for 38 / 40 / 115.

Whole-exe variant map: every `cmp #41` of the 4U exe (118) whose register comes from an `ldrb [.., #0x1c0]` within the
10 instructions before it is one of these 10 sites (inferred complete: a test on an em number loaded earlier or
another way is not covered, nor is a table indexed by the em number). GU's uEm004_00 reads only the em number, 5 for
Gravios and him alike, so everything of his own runs through his AI table and the hooks below.

## Code (module/em005_01_*.c)
- Diagnostics (em005_01_diag.c, hook d31128): log lines "bgport: em005_01 action c/n (motion m)" per quest, with the
  script (this+0x72fc / 0x72fd). The kill test build uses GOG_DEFINES=BG_TEST_HP_PCT=10 (start at 10 % HP; it also
  logs the frame his HP reaches 0, as the death action 12/255 runs outside slot 125).
- 1/18 eating cost: GU d27c8c calls 0x9cf7c(this, 1); cost = float [this+0x75f0]+196, a per-monster data record
  shared with Gravios (30.0 for him in the log; field 36 is -1 / -2 in GU's manifests and the loader callback slots
  this+0x7698..0x7710 do not map 1:1 to fields, so its file is unknown). Hooks d27d58 / d27d64 put 20.0 in for his
  call only.
- Beam heat burst (em005_01_beam.c, hook GU d2e3ec in GU's beam handler d2e0b4 = 4U 0x8050e0; same frames in both
  games): the hit (attack 26 / 57 at frame 140) and the look (records 4045 / 4046). The look is placed on joint 2
  instead of 4U's monster origin (design decision: 4U's look, on the body; placement-only deviation). GU posts no
  effect for request 6 anywhere (its bursts are attack 26 / 57 alone). Sound 216 is not posted. Ruled out: a frame-120
  post of GU message 3, which is GU's gas (d2ba30's request-8 message), not the burst.
- MEF condition gate (em005_01_fx.c, mid hook 0x70050 in uFestaEnemy's PSL post, exit 0x7016c): MEF byte 0 is a
  condition bit. 4U's motion-effect component (this+0xc78; post 0x391a18, check 0x391a7c / 0x391b18) posts a record
  only while bit b0 of its mask (this+0xca8) is set; the handlers set it per frame for their variant (r1) and the
  component clears it after the frame (0x393524). All 28 em041_1 records have one (1 2 6 7 9 10); without the gate
  both variants of every pair play at once. Action -> bit from the 4U dispatcher emulation + the handlers' stores
  (7ff4a8 801d94 / table 0x802084 80270c 802b38 8031dc 8036d8 803e24 804490 805100 805c74 805f18 807958). GU keeps the
  idea only as this+0xb5f8 = 1 / 2 in d2ef2c (7/79 7/80). The record table is asserted against the MEF by effects().
  The gate covers em040_0's conditioned records too: 31 32 bit 16 (7/26 7/29), 33 bit 17 (6/3: 0x80774c case 3,
  inferred), 500 501 bits 30 / 31 (the component's ground bits 0x3934b8 by 4U stage W+0x14b and area: GU stage 12 = 4U
  15 -> 31, GU 13 = 4U 3 -> areas 2 6 -> 30, 7 -> 31, inferred). Verified in game: the gate posts only the action's
  variant (7/7 -> 2006 / 2007, 7/10 -> 2004 / 2005, 7/17 and 7/50 -> 2030 2031 2032 2041; the bit-2 twins skipped).
- Spit 7/13 7/14 7/50 (em005_01_spit.c; same 4U path for all three): GU's shell (hit, life) and its effect stay. At
  frame 150 4U's request 8 is posted as record 4042 (em040_020 k 0) on the monster, no shell, no hit ("spit puff"
  log; verified at frame 150).
  - 4U 0x802768 (r2 1) posts a uShell016 (subtype 11, or 17 with state bit 0; life 76 / 40) via 0x6620c4. Init
    0xc69ddc case 0xc6a0f0, second switch on subtype - 9: 11 -> 0xc6a26c, 17 -> 0xc6a2ac, each two 0xc07ecc posts =
    effect-manager event 15 = uEffect015 (kind = [eff+200]; u16 {group, file} at 0xfd16ac, 20-B record at 0xfd16d0):
    kinds 3 + 4 (11) or 3 + 10 (17). Kind 3 = flat-table group 35 file 7 = em024_009 (mask 1); kinds 4 / 10 = group
    50 file 13 = em040_100 (mask 2, other parameter records). So the 4U move shows a beam from the mouth into the
    ground; the frame-150 request 8 (em040_020) is a visual only.
  - GU d2bd2c posts at d2c730 with owner this+0xcacc. Owner slots by em number (d316b0): em 5 -> 0xcac8 = 109,
    0xcacc = 110, 0xcad0 = 111; shell table 0x1763448 rows -> files 0x89bb / 0x89bc / 0x89bd = em005_00_shell01 /
    shell02 / shell13. 7/50 = shell02 entry 2 / 6, effect (ef byte 0x19d) PEL u list-2 id 130 / 131 =
    em005_00_002_s; its ef files are identical to the gas entries' (3 7 8 9), only the id 130 / 131 differs. GU's beam
    look (em005_00_000, built on em024_00_001 = 4U's em024 beam model) is on shell13 entries 1 / 2 (id 150) only: the
    heat beam d2e330 (owner 0xcad0). So GU dropped the beam from 7/50 for its own Gravios too (inferred, not seen). No
    GU code posts list-2 ids 130 / 131 / 150 directly (only shells).
  - Ruled out: posting GU's gas message at frame 150 (a full gas shell with hit record 1 = an extra hit 4U does not
    have); posting 4U's uShell016 effects as records 4040 / 4041 (em024_009 from em024.arc, em040_100) at frame 142
    (showed as a huge blue explosion at the head; GU gives that shell its own effect 130 / 131, so the GU-first rule
    applies).
- Lasers 7/57 / 7/71 and 7/79 (em005_01_laser.c, em005_01_shell016.c):
  - 4U 0x803e6c (r1 0 / 2): frame 160 uShell016 33 / 35 (state bit 0; life 162, attack 29 / 30), joint 3, offset (0,
    0, 180), length 6400, angles 0; re-placed per frame by 0xc6b848: Q = J3 + M3 (0, 0, 180), P = Q + M3 (0, 0, 6400)
    (the head's z axis, so it sweeps as the head lifts). Init 0xc6a378: two uEffect002 id 41 (masks 1 / 2) on the
    shell; id 41 = table 0xfd0b94 0x1333 = flat group 51 file 19 = em041_101, Black Gravios' own file (no MEF record
    names it: code only). Frame 250 request 8 (gas) with bit 2 not 4, frame 390 0x808410(0) burst.
  - 4U 7/79 (0x805eec r1 0; 7/80 = r1 1 posts none) fires uShell016 43 / 44 at frame 99 of motion 0x232 (life 100,
    joint 3, offset (0, -50, 100), length 6400) whose init posts uEffect015 kinds 16 + 14 / 15 = em041_101 masks 1 / 2
    (kind -> u16 0xfd16ac, 20-B records 0xfd16d0 {flags, curve A, curve B, 1000, mask}); 0x1c4fd0 t += dt then x = y =
    A(t); after the shell, 0x1c4b84 releases kind 16 and shrinks 14 / 15 with B (3.2 / 1.6 -> 0 over 15).
  - GU d2da3c: frame 160 shell02 entry 4 | bit0 << 3 (4 / 12: life 162, ef effect 0xffff = none) at d2dfe4, message
    vector zero: GU's laser has a hit and no visual. GU d2ef2c (7/79) posts no shell (attackEx at d2f300 / d2f4ec
    only). 7/57 is BG-only (his table 2 calls, GU's 0).
  - Visual: hook em005_01_laser at d2dfe0 (before GU's frame-160 post; the bl is displaced through ip). em041_101 (a
    model-unit beam, EFL unit type 5) as list-2 world records 4043 (k 0) / 4044 (k 1) at Q along M3's z axis,
    re-placed every frame (efx_set_pos / efx_set_rot as Gogmazios), stopped (efx_stop(eff, 0)) when the 4U life minus
    the owner's motion step runs out, the motion changes or HP is 0. 7/79's is posted from em005_01_act_c at frame
    99. Scale per frame as 4U: uEffect002 41 (0x1b5aa0) x = y = curve(t), t += owner motion step: mask 1 0xfd0f3c (1
    -> 3 at 20 -> 13 at 40), mask 2 0xfd0e4c / 0xfd0f0c (subtype 33 / 35: 1 -> 6 at 22 -> 3.2 / 1.6 to 147 -> 0 at
    162); z = 1.0, both transform objects. Effect handles are validated each frame (vtable, state, transform
    pointers): efx_set_pos on a freed effect (+0x150 held a float) crashed on the 8th laser before. Logs: "laser
    em041_101 (entry 4 / 12) at ... scale x1000", "laser end (...)".
  - Hits: GU's laser shell02 entry 4 / 12 = uShellEm005_sp_02, a projectile placed once (setup 0xd33cfc, shared move
    0x3fca34), not 4U's head-following capsule. Replaced for him by a uShellEnemy class (Tigerstripe's framework)
    placing 4U's capsule every frame: 33 / 35 (Q = J3 + M3 (0, 0, 180), life 162) and 43 / 44 (Q = J3 + M3 (0, -50,
    100), life 100, 7/79 frame 99), P = Q + M3 (0, 0, 6400). Damage = GU's own shell02 HDS entries 5 / 6 / 1 / 3 =
    4U records 29 / 30 / 43 / 44 (Capcom's conversion, HTS r 360 / 240 / 180 / 110 = 4U volumes 14 / 15 / 6 / 10).
    GU's laser post is skipped (MID_EXIT d2dfe8, message freed).
  - Not ported: 4U's frame-250 gas visual of 7/57 / 7/71 (request 8 with bit 2 not 4; GU dropped it).

## Effects
- 4U: em041.arc loads MEF em040_0 (ids 0..1032) and em041_1 (28 records 2004..2062, on em040_002 013 200 201 and
  em041_002). The shared 4U motions name the 20xx ids in banks 2 (motions 3 4 19 21 24 27 30 33 46 50) and 4 (59 60),
  so only Black Gravios plays them. Group 115 files of 1027 1028 1030 are not in em041.arc. 4U ids without a record
  (1100 2008..2011 2017..2020 3002) post nothing in 4U either (0x391a18: ids < 2000 look in MEF 0 = em040_0).
- GU renumbered Gravios' motion effects (PSL kind 3 = PEL c list 1, ids 0..3000; kind 4 = PEL u list 1, ids
  230..390).
- Build (effects() / psl_merge() / psl_4u): PEL u list 1 = GU's 16 + 4U em040_0 (57 with an EFL) + em041_1 (28)
  records; GU's list 2 (class posts) unchanged. EFLs and their resources converted under 4U paths (efl4u2gu
  effect_set, Volcanic Hollow soil median). GU's motions there have 4U's frame counts (asserted).
- Rule (design decision): effects are GU's wherever GU's PSL has an effect slot for the motion; a motion GU gives no
  effect takes 4U's. 4U's slots go only to bank 0 motions 23 26 29 (4U id 7), bank 2 19 21 33 50 (em041_1; 50 = 7/79's
  motion 562) and bank 3 112 (id 6). An empty 4U slot (id 0) does not count as em040_0's record 0. Ruled out: 4U's
  slots for every motion (beams and gas looked wrong).
- Not in: em041_101 as a motion effect (no record names it; code only, see the lasers).
- Roar (bank 0 motion 104 = action 1/17; inferred to be the roar): GU's was one slot, kind 3 = PEL c list-1 id 90 =
  cm202_050, joint -1 (not on a joint), frames 109..128 (20 of 498). 4U's: id 16 at 112 and id 17 every ~16 frames
  118..389 on joint 3 (em040_0 group 13 files 3 / 4), id 10 at 23 on joint 80. GU's own monsters that put the same
  air (cm202_050) on the head use GU Gravios' record with only the joint changed (Tigrex em007_00 id 90: joint 3, 43
  frames; others joint 3 / 4 up to 200 frames; GU RomFS survey). roar_head(): PEL u list-1 id 3900 = GU em005_00c id
  90 with joint 3 (4U's qe013 joint), in bank 0 motion 104 frames 109..389 and motion 4 frames 116..227 (GU's first
  frame to 4U's last em040_0 id-17 pulse; GU had no joint, 109..128 / 116..133); motion 4's other GU slots stay.
  Design decision: GU's look on the head for 4U's length, not 4U's qe013 rings. Verified in game: looks right.

## Capture quest objective
A kill in the capture quest 10783 cleared it instead of failing it.
- 10783's objective is GU type 2 = capture (as GU's q918 "Take it captive", q734, q612). GU's objective flags come from
  table 0x162a760 by type (1 hunt 0x1, 2 capture 0x81, 3 all 0x1000, ...; | 8 at setup 0x3abf98). The tally 0x3a75c8
  (kind 0 slain, 1 captured: +0x114 / +0x116) loops the 3 objectives (stride 12 from quest+0xec, target +0xf0): slain
  with 0x80 sets 0x40 and quest+0x5e = 1 (0x3a798c), so a slain capture target fails it in GU. GU's loop
  (0x3a7940..0x3a7ed4) fails a capture objective (flags 0x80, | 9 at setup) on a slain target with its ID.
- Why it did not for him is not in a log. The objlog hook (em005_01_objlog at 0x3a7ed8, before the completion check
  0x3a400c) applies that rule itself for his ID (kind != 1: flag 0x40, 0x20 cleared, quest+0x5e = 1) and logs "bgport:
  capture objective .. quest failed". A tally of another ID in his quest is logged too (a stand-in ID would explain
  it). Not verified in game.

## Quests
4U quests with Black Gravios (dump/4u/romfs/loc/data/quest00 / 01.arc, spawn list +0x28):

| 4U | title | stage | spawns (em, area, byte +0xF) | fee / reward / sub |
|---|---|---|---|---|
| m00902 | Black Rock Down | 15 V. Hollow | 41 (a8, 0) | 900 / 8100 / 2700 |
| m00911 | Advanced: Whale of a Hammer | 15 V. Hollow | 41 (a8, 1) + 41 (a7, 1) | 2100 / 20400 / 6800 |
| m10601 | Ore D'oeuvre | 3 Primal Forest | 41 (a5, 0) | 1300 / 12000 / 4000 |
| m10606 | Advanced: Dance with Dragons | 15 V. Hollow | 41 (a8); wave 2: 12 (a4); wave 3: 44 (a2) | 2300 / 22200 / 7400 |
| m10611 | Advanced: Armor Amore | 15 V. Hollow | 40 Gravios (a8, 2) + 41 (a9, 3) | 2000 / 19800 / 6600 |
| m10615 | Advanced: Gravios Fortunes | 3 Primal Forest | 41 (a5, 2) | 1600 / 15900 / 5300 |
| m10923 | Hollow Promise | 15 V. Hollow | 41 (a8, 0) | 1700 / 16800 / 5600 |
| m10927 | Advanced: A Black Day | 3 Primal Forest | 41 (a5, 1) + 12 (a5, 1) | 2900 / 28200 / 9400 |
| m21006 | Grudge Match: Dos Gravi | 12 Arena | 40 + 41 (a1, 2) | 0 / 2700 / 300 (Grudge Match: not ported) |

- Both stages exist in GU (Volcanic Hollow 12, Primal Forest 13): no stage alias needed.
- Spawn byte +0xF 1 / 2 / 3 = frenzy / Apex states (GU has neither): dropped.
- 4U ranks moved to GU's (Hub HR6 -> HR7, G2 -> G4, caravan ★9 -> village ★10, as Stygian's).
- Supply box (quest4u.supp_4u): 4U list entry byte +1 = slot count; box = kind 0 + kind 1 slots (12 + 20 or 8 + 24 in
  every Black Gravios quest), delivery = kind 3 (8), kind 2 always 0 slots (inferred). Gogmazios' boxes stay
  byte-identical. SUPP_GU_NAME Water S. Reward slots 3 / 4 = GU's empty rem_000000 (Stygian's issue #8 fix).

GU quests:
- 10780 = m10611 Advanced: Armor Amore (GU Hub HR7; template q10707, stat base q10767): Gravios 0x5 rows 54 / 90 / 86,
  Black Gravios named by Basarios 0x4 (standin_alt, as Stygian's m10612: a real Gravios is in the quest) rows 54 / 92
  / 86, subquest sever the tail (8, 0x105, 7), board icons Gravios 121 / his 208.
- 11430 = m10923 Hollow Promise (Hub G2 -> GU Hub G4): template q11443, ratio over 4U m10904 (G2 Gravios, same stage),
  base GU q11438 (G4 Gravios): rows 107 / 109 / 97; subquest wound the chest -> GU code 3 (inferred).
- 10781 = m10601 Ore D'oeuvre (Hub HR6 urgent -> GU Hub HR7, regular: an appended quest gates nothing): Primal Forest =
  GU stage 13 (inferred, as Stygian's), template q10739, ratio over m10524 (HR5: 4U has no HR6 single Gravios, a
  guess) -> rows 57 / 98 / 86; wound the back -> GU code 2 (inferred).
- 1025 = m00911 Advanced: Whale of a Hammer (caravan ★9 -> GU village ★10): two Black Gravios (frenzy byte dropped),
  template and base q1035 (village ★10 "hunt 2 Gravios", stage 12), ratio 1 over m00903; deliver 2 Coal.
- 1056 = m00902 Black Rock Down (village ★10, template / base q1003, r = 1, wound back -> 2).
- 10782 = m10606 Advanced: Dance with Dragons (HR7, 3 waves, hunt all: template q10742 re-staged 104 -> 12, small
  monsters of q10707, base its 0x39 record, r = 1; Brute Tigrex a guest since 1.0.9, below).
- 10783 = m10615 Advanced: Gravios Fortunes (HR7, capture, as m10601, wound head -> 1).
- 11451 = m10927 Advanced: A Black Day (G4, + Brute Tigrex, template / base q11487, r = 1, his claws -> 2, per q11405).
- Brute Tigrex (1.0.9, 2026-12-14, the user; not played): 4U m10606 (wave 2, area 4, +0xF 0) and m10927 (target, area
  5, +0xF 1) spawn em 12 = Brute Tigrex (C, 4U spawn lists). He is a guest (allocations.toml brute_tigrex guest_in
  10782 / 11451): the records name his stand-in Tigrex 0x20 (unchanged), the core swaps him in while his package is
  installed, else GU's Tigrex comes (module/main.c standin_swap). The texts keep 4U's name (NAME_SUB gone), his board
  cell 225, his own items 3157..3164 where 4U gives B.Tigrex items (quest4u.port_items; they ship with the core). 11451:
  GU's hunt-all (questData +0x10 5, objective 3, rule 0; C: all 80 of GU's objective-3 quests have type 5) for 4U's two
  hunts (Pink Rathian's 10553 rule, a DEVIATION: a hunt objective names one ID, the hunt-all tally counts the swapped
  one), its claw subquest on his spawned ID 0x120 (with GU's Tigrex it cannot clear), his 4U frenzy (+0xF 1) =
  module/frenzy.c {11451, 0x120, 1, 0}. Brute's quest builder asserts both (GUEST_SWAP). Decoded before / after: 10782
  changed only the board icon byte and the reward items; 11451 the icon, objective, type, subquest ID, reward items and
  the obj / sub texts (+ zh_TW / zh_CN 11451.obj / .sub). Found here: this builder wrote 4U's spawn float +0x1C
  (0.0) as the setEmMain yaw, not the u16 angle at +0x20 that Stygian's builder reads: every boss of his quests faced 0
  degrees (m10606's Brute: 4U 133 degrees). FIXED in 1.0.10 below.
- Spawn yaw (1.0.10, 2026-12-14, the user; not played): spawns_4u takes the u16 angle at 4U record +0x20 in degrees
  (quest4u.degrees; C: the record layout in tools/quest4u.py intruders and tour4u.boss_angles_4u, the same read as
  Stygian's / Brute's / Seltas' / Berserk's builders) and asserts +0x1C is 0.0. Decoded before / after (all 8 quests):
  only the setEmMain yaw float (+0x10) of the 13 boss sets changed (e.g. 10782 Brute 0 -> 133.42, its Brachydios
  -122.28, Black Gravios -135 / 90 / 157.5), questData / questLink / texts / rewards identical. Brute's builder checks the
  yaw again (guest_swap_check, yaw=False removed).
- Partner board icon (issue #53): 11451's Tigrex (4U's Brute Tigrex, spawned as GU's Tigrex, not Hyper) showed GU's
  Hyper Tigrex icon 160, copied from q10724, a Hyper quest (questData +0x67 = 1); 10782's too. The icon comes from
  q10602 (regular Tigrex, icon 28), and partner_icon refuses a Hyper source (Stygian Zinogre's builder had the same
  trap, monsters/4u/stygian_zinogre/notes/quests.md).

## Content
- Materials: 4U 565 566 1469 1470 1471 (B.Gravios Carapace / Scalp / Cortex / Crown / Pallium) -> GU 3036..3040
  appended (tools/items_em005_01.py); the quest rewards use them.
- Break rewards: GU Gravios' conds 10 / 20 / 30 / 40 / 50 = 4U em040 groups 0 / 2 / 3 / 4 / 5 (same item mixes);
  em041's own groups there -> BUI2 / BUI4. 4U groups 1 / 7 (frenzy) and 6 (Deviljho items) left out.
- Carves: 4U em041 body / tail / shiny, High in hagi s2, G in s4, GU em005_00's layout (tools/hagi_em005_01.py).
- Armor: 4U Gravios U (HR) and Gravios Z (G), the 4U sets crafted from Black Gravios (no "Black Gravios" set exists in
  4U): models 185 / 186 / 394 / 395 (free in GU), templates GU Gravios / Gravios X, defense scaled by the plain Gravios
  S -> GU Gravios and Gravios X -> GU Gravios X ratios. Smithy preview verified in game.
- Weapons: the 6 4U lines of his materials (18 weapons, tools/gear_weapons_em005_01.py docstring): SnS Red Demonic /
  Efreet's Flame (4U's Black Doom / Red Divine Flame before them are GU weapon 114), Hammer Venom Crater line, Lance
  Black Gravios Spear line, HBG Gravios Roar line, GL Black Gunlance line, DB Melting Wail line. 4U weapons of other
  lines that only add one Black Gravios part are not ported. Dalamadur's recipes still substitute B.Gravios -> Gravios
  (gear_weapons_em090.py); they could name this port's item (Dalamadur's side, not changed here).

## Known deviations from 4U
- Effects: GU Gravios' wherever GU's PSL has one for the motion; 4U's only where GU has none.
- Roar: GU's air effect (cm202_050) on joint 3 for 4U's length instead of 4U's qe013 rings.
- 7/50's 4U ground beam: GU's shell effect plus the 4U frame-150 puff only.
- Lasers: 4U's frame-250 gas visual not ported.
- Beam heat burst: look on joint 2 instead of the monster origin; sound 216 not posted.
- Rest group 16 (1/38, 1/41) and g1 s59 (7/75 7/76 7/82..7/85): not ported, no GU or 4U path reaches them (inferred).
- etd header word-4 record list (empty in em041) and emd word-32 part colours: not ported (role unknown / no GU field).
- em041's own sound posts not ported.
- Quests: frenzy spawn bytes dropped (GU has no frenzy); Brute Tigrex in m10606 / m10927 a guest since 1.0.9 (GU's
  Tigrex only when he is not installed; 11451 GU's hunt-all); Grudge Match m21006 not ported.
- Rewards: 4U Gravios Shell has no same-name GU item (its 10 % went to row A's top item); break groups 1 / 7 (frenzy)
  and 6 (Deviljho items) left out.
- Armor: 4U Flame Aura (torch effect) has no GU skill tree (dropped).

## Open
1. His own 7/58 7/71 7/79 7/80 and 7/28 7/31..33 7/42..45 have not shown in a log yet (7/57 has, g1 s39, twice in one
   HR hunt).
2. Lasers: an earlier build showed no visual; a later one showed 7/71 condensed (not full height / width) and 7/79
   absent. The scale curves and the 7/79 post were added after that: not verified in game. Laser hits were reported
   inconsistent before the capsule class replaced GU's shell: not verified since.
3. A move reported as "walks forward and fires a series of small projectiles (instead of lasers)" is not identified
   in a log. His 4U-only 7/28 7/31..33 7/42..45 (4U 0x8036f0: motion 0x419, N shots via 0x806c94 -> 0x661f6c type 14
   / 16) never ran in three logs; best candidate 7/73 -> 7/89 (4U 0x8050e0 fires projectile shells via 0x661f6c /
   0x661bec; GU d2e0b4 posts at d2e330 d2e3d0, more at d2ed44 d2ee00 d2eebc). Next: compare GU's shells with 4U's per
   move.
4. MEF 2061 / 2062 (frame 100 of motion 0x232) never reached the PSL gate in one log while 2051 / 2052 did: not
   explained.
5. The capture-quest kill: needs a capture-kill objlog line.

## Nachtrag 5 (1.0.12, 2026-12-16, not played)
Volcanic Hollow (map 12) area records from 4U em041 stage 15 (build_em005_01_arc.py NATIVE_MAPS (15, [9], [2]):
uEm038 slot 66 0x809914, stage 15 sleep 0x8099c4 `mov r1, #9`, eat 0x8099fc `moveq r1, #2`, C; the stage-list test at
0x809930 read as covering 15: S). Before: GU's records of the map.

## Nachtrag 6 (1.0.13, 2026-12-16, not played)
Arrival: g20 s0 = GU's walk-in ops `a0 00 00 a1 00` (G: an AR4U arrival does not arm them otherwise), then 4U em041's
g20 body with its `88`s (stages 3 -> 13, 15 -> 12; call s54 kept, tools/ai4u.py arrival_g20). Own point 13 -> 13 |
0x80, answered by module/area4u.c area4u_point from section OP4U (4U's emd word 18 read as 0x689f7c reads it, C).
Reach assert; 1/38, 1/41 only from think group 16, which GU never starts: BUILT in the core (Nachtrag 9, 1.0.15,
not played): module/frenzy.c frenzy_think asks 4U's 0x94b848 at GU's think choice 0x82a9c, the next pick becomes the
frenzy start (1, ACT_START) = g16 s0's actions.

## Ground set of his motion effects (2026-12-20, not played)
Records 6 and 7 (qe006_001 / 000) drew their plain, wet and lava sets at once (C: record mask -1, no request set). Tidal Najarala's
PSL hook (em068_01_fx.c ground_set_only) now gives them 4U's set for the ground under the monster; on plain and wet
ground none is left without an element (C, data).
