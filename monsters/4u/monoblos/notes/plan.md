# Monoblos port: plan (issue #16)

Source: MH4U em101 (class uEm101). Target: GU Diablos' class uEm007_00, variant 1 (GU ID 0x107, arc
`nativeNX/arc/enemy/em007_01.arc`). Process: notes/porting-guide.md; built on the save store core
(notes/save-store.md: `save = "lease"`). White Monoblos (4U em102) is out of scope: its only 4U quest is in the Everwood
(stage 13), a map GU does not have and another project is working on. Facts are read in code or data unless marked
"inferred" (strong reading, not proven) or "guess". Actions and effects: notes/actions.md.

## Status
Version 0.4.9 (the PR #17 review). Played solo on Ryujinx: quests 10784, 10785, 11452, two real hunts of 10784 through
the store, horn and back broken, a kill. yuzu / Eden and the PC recomp not run. Not yet seen in a log: the village quests
1057..1059, eating, a kill in a capture quest. Log lines: "mbport: em007_01 ..." (actions / motions, with the AI group /
script), "mbport: parts", "mhgu-de: monoblos leases save slot".

## Identification
- 4U em numbers (4U emName): 99 Diablos, 100 Black Diablos, 101 Monoblos, 102 White Monoblos, 119 'Diablos' again.
- 4U class (tools/a4u.py): unlike Black Gravios (no uEm041 DTI, run by uEm038), Monoblos has his own class. uEm099 = DTI
  0x10b7dd8, vtable 0xe6a438, slot-44 action dispatch 0x8d41b8. uEm101 = DTI 0x10b7e88, vtable 0xe6a5bc, slot-44
  dispatch 0x8df448. Both have the same parent DTI (0x10b8770) and size (36240 B). Among the first 99 slots, 26 differ
  (1, 4, 5, 6, 9, 16, 36, 39, 40, 44, 46, 47, 48, 50, 51, 54, 57, 60, 61, 62, 66, 76, 77, 78, 79, 98), among them 40
  (state frame), 44 (actions), 47 (action start), 50 (parts), 51 (AI conditions). Where the vtable ends is not settled
  (the slot scan ran into the following data).
- 4U arcs: dump/4u/romfs/data/em099.arc .. em102.arc.
- GU (registry pairs 0x1597ea4): Diablos = em 7 (ID 0x7, index 114), Bloodbath Diablos = 0x407 (index 115). GU arcs:
  em007_00, em007_04. The variant ID 0x107 is free (not in GU's pairs, no arc, no port claims it). GU lacks Monoblos (no
  GU name or registry entry).
- GU class (registry DTI table 0x1731e2c -> static init 0x50410 "uEm007_00" -> DTI vtable 0x17328a0 -> newInstance
  0x4e308 (size 0xcaf0) -> ctor 0xd34c50 -> vtable symbol 0x17a0594, vptr 0x17a059c): slot 125 (actions) 0xd35e58, slot
  127 (remap) 0xd35318, slot 129 (action start) 0xd3545c. Slot 125 switches on the category (this+0x73e0, 0..17), calls
  the category's dispatcher (0 d360d0, 1 d36310, 2 d368fc, 3 d36fb4, 6 d37044, 7 d37454, 10 d37f10, 11 d3884c, 13
  d389d8) and then runs a common tail at 0xd35f9c (unlike Zinogre's tail-branch switch).

## Assets, motions and the class route
- Assets (md5 per arc entry): em101.arc shares with em099.arc 15 of its EFLs, the base texture, the camera list and every
  sound (sound call em099, bank snd_em099 and its waves). Own: model (40 bones, as em099's), tail, textures, em101_cmd,
  MEF em101_0, ef_em101 and 9 EFLs (002 007 011 014 018 021 022 024, 025 = em099_024).
- Motions (frames + tracks + buffers compared, events not): banks 0..3 hold the same animations as em099's at the same
  indexes (28 / 20 / 10 / 30). Bank 4 is Monoblos' own: 13 animations (indexes 4 14 20 21 24 25 26 30 31 33 34 36 37),
  none in em099 / em100 (Black Diablos ships em099's banks) and none in GU em007_00 / em007_04; White Monoblos (em102)
  ships em101's banks. Monoblos' bank 0 lacks em099's 4, 14 and 39: his code asks for bank 4's 4 and 14 instead (0x404
  roar, 0x40e idle; their frame counts equal em099's 0x004 / 0x00e: 293 / 343).
- GU motions (frame counts per slot): GU em007_00 keeps 4U em099's numbering in banks 0..3 (every 4U animation at the
  same index with the same frame count; GU re-encoded the data, no byte match) and adds bank 0 index 21 (307 frames).
  GU's manifest field 8 (bank 4) is -1. GU's uEm007_00 still asks for bank-4 motions in some handlers (0x418 d3c128,
  0x425 d3c3c8, 0x419 / 0x41a d3d1ec, ported from 4U uEm099's 8cda90 / 8cdc60 / 8cbe90, which ask for the same motions
  while 4U's Diablos arcs have no bank 4): Monoblos' bank 4 fills them.
- Actions (tools/disp4u.py on both slot-44 dispatchers, the natives each cmd table uses): uEm101 has its own handler for
  every action (0x8d7d8c..0x8defb0); none is uEm099's function, and no handler body equals a uEm099 one with branches
  and literal loads masked. The numbering differs too (Monoblos 7/3 7/10 7/24 = one handler 0x8db41c r1 0 / 1 / 4;
  Diablos 7/3 7/4 = 0x8ce0a8 r1 0 / 1). So em101_cmd cannot run on GU's Diablos handlers as it is.
- Variant map (unicorn emulation of 4U slot 44 0x8df448 / 0x8d41b8 (two levels: the slot-44 switch calls a
  sub-dispatcher per category) and GU slot 125 0xd35e58, every (cat, num)): em101_cmd uses 80 natives. Monoblos'
  handlers differ from their Diablos twins (same motion set) in shape: instruction similarity with immediates and branch
  targets masked 0.08..0.74, except 0x8d6944 (3/0, 0.99) and 0x8dae90 (7/9 vs Diablos 7/5, 0.91). Twins by motion set
  (Monoblos -> Diablos): 1/28 1/29 1/32 1/33 -> 1/32..1/35 (0x41e 0x41f 0x424 0x425), 1/31 -> 1/30 1/31 (0x418), 2/13
  2/15 -> 2/19 2/20 (0x419 0x41a), 3/0 -> 3/3, 6/0 -> 6/0, 7/0 7/18 -> 7/0, 7/6 7/20 -> 7/6, 7/7 -> 7/7, 7/9 -> 7/5,
  7/13 7/28 7/33 -> 7/64..7/70 (0x415 0x422). Own moves with no twin: his roars 1/21 1/34 2/7 (0x404), the charge family
  7/3 7/10 7/24 7/34 (0x8db41c), 7/4 7/21 (0x8db998), 7/5 7/22 (0x8dbbbc), 7/2 7/19 (0x8dabd8, 0x204), 7/31 7/32
  (0x8dbf80) and others.
- Class route (decision): route B, his 4U handlers translated literally (one C handler per 4U handler, 4U call order
  and values), run from a hook on GU slot 125 for variant 1 (Stygian Zinogre's em057_01_moves.c pattern), with his 4U AI
  table (em101_cmd in GU's language). Reason: no Monoblos handler equals its Diablos twin, so GU's Diablos handlers would
  run Diablos' timings and attack indexes, not his. GU's class keeps the engine side (reactions, traps, death, area
  moves).

## Arc and data (tools/build_em007_01_arc.py)
- Own file IDs from 0x10940: model + tail (materials: body01 / body02 / tail 'solid_nm', wing 'tar'; 4U types m00 / m01
  / m02 / m50 = GU em007_00's numbering for the shared ones), XFS, bank 0 (GU's), bank 4 (field 8), dttune, AI table
  (field 37), attack data (fields 27 / 29), hurt / camera volumes (fields 30 / 31), effects, routes. Everything else GU
  em007_00's.
- Skeleton: em101 and GU em007_00 have the same 40 bone ids with the same parent ids; the file order differs (em101
  lists the chains 6..9 / 61 60 and 15..18 / 80 81 first); largest bind position difference 19.3 (bone 4).
- 'XfBA1__m02_angry' lists RSMeshBias5 and RSMeshCNBias8; GU has no RSMeshCNBias* record: RSMeshBias5 kept.
- 'XfBA1__m02_angry' (type 2) and 'XfBA1__m01_eye' are BSBlendAlpha in 4U: template 'blend' (GU em009_00 mat 4), 4U's
  constants (eye unlit, rage material lit), starting at alpha 0; em007_01_mat.c ports 4U's material code (0x8d9930,
  0x8e06cc): 'Angry_Start' in rage, 'Angry_End' after it.
- dtbase: 4U em099 and em101 convert to GU em007_00's bytes: shared.
- dttune on GU's balance (dttune_gu): GU em007_00 vs dt_convert of 4U em099 on it differ at exactly 10 bytes: +0x38 base
  HP (4500 / 4300), +0x370 u16 (100 / 120, role a guess), +0x5ec f32 (680 / 780, role a guess), and the (type, sub)
  bytes of the etd word-29 records 0..2 at +0x3ac / +0x3c4 / +0x3dc (4U (4, 0) -> GU (22, 2)). Rule (Black Gravios'
  unconverted_blocks): his 4U value where GU kept Diablos'; quantities x GU / 4U Diablos (HP 4186, 42, 523.08); codes =
  GU's (his 4U sub byte 4 where Diablos has 0: deviation to check). Every other GU byte is 4U Diablos' conversion, so
  his 4U values stand there.
- Distance rows: his 4U row (400, 1000, 2500, 5000) (dt_convert without --keep-ranges, `dttune_ai`; Diablos' 4U row is
  (500, 1000, 3000, 5000)), the GU retunes moved with the shifted fields (equal bytes on both sides of the range block).
- Rage (4U etd word 14): Monoblos 600 / 3600 frames, x1.3 / x1.5; Diablos 500 / 5400, x1.25 / x1.4 (GU's Diablos = 4U's).
  His values stand.
- Hitzones: dttune +0x8e = 4U etd word 7, 8 rows x 10 B, his rows are 4U em101's; GU Diablos' are 4U Diablos' (no GU
  retune to carry over); zone numbers equal.
- Hit shapes: his hit capsules use `emdata4u.hitsize` with GU's record layout (GU's record has 4 more bytes before off2,
  proof in notes/data.md). His own 4U hurt and camera volumes replace GU Diablos' (fields 30 / 31: one centre horn and a
  frill; zones and parts number the same).
- Attack retunes (gu_retunes): GU's changes of 4U Diablos records go to his records equal but for hitsize group, GU's
  code byte and the knockback bits: M16 M57 <- D5 (55 -> 70), M41 <- D6 (40 -> 55), M30 <- D7 (55 -> 65), M35 <- D9 (60
  -> 70, byte 6 3 -> 2), M42 <- D24 (40 -> 55), M48 M49 M51 <- D52 (byte 30 0 -> 5, role not traced). No such twin for
  D4, D26, D29, D44: his 4U values stay.
- Platforms (Ryujinx, yuzu / Eden, PC recomp): no platform-specific hooks; all GU addresses through MAIN / FN; the mound
  guard has no address range (the heap differs per platform).

## Parts and visibility (em007_01_mat.c)
- His texture em101_04_BM holds, by the meshes' UV ranges: amber eye = group 2, red eye = group 50, pink veins = group
  51 (all material 'm01_eye'), and a dark red plate = 'm02_angry' (group 0). His 4U rows (emd +0x88; 4U em099 has the
  same on its 50 / 51; GU's Diablos model dropped both): group 2 hidden and 50 / 51 shown under cond 10 (evaluator
  0x948378: W+0x53a or W+0x7e80 bit 5; inferred: the frenzy look, as Tigerstripe's and Stygian's group 50), all three
  hidden when dead (cond 11).
- Every group starts drawn (0xba258); only a monster's own code switches them. uEm007_00 does it in slot 132 0xd39fc8,
  whose first test returns for variants other than 0 and 4 (0xd39fe4). Nothing reads state 0 for him: GU's 0x6f5a4
  (every frame from slot 10 0xae3e8) reads only the numbers slot 118 gave it (0xd35130: closed 1, open 2, other -1; slot
  114 returns 0). GU's Gravios, Zamtrios and Najarala classes apply state 0 in their own function, which has no such
  test before it (0xd27128, 0xf66984, 0xf89c74), so a variant's hidden groups stay hidden there. Stygian's issue #8 had
  the same symptom when its slot 132 was skipped (em057_01_fix.c). Without a fix the red eye and pink veins showed from
  the start and every break stayed invisible (horn (102) with its stump (3) inside, tail (101) with its stump (4)
  inside, back (103) never gone).
- Fix: states from his rows (build_em007_01_arc.py PART_STATES: 1 / 2 eyes, 5..10 breaks), hook on slot 132: GU's eye
  rule (rec+0x5d02, as 0x6f5a4, which sits behind a flag of the enemy manager), part 6 rank >= 2, part 0 rank >= 1, tail
  severed, every frame, logged on change (`mbport: parts`). A closed eye hides group 2, as GU's hides Diablos' 5 (4U
  leaves it under the lid: no visible difference). Simulated against his rows: spawn, each break, all breaks, dead: the
  same groups. Verified in game: horn, back and tail break states switch.

## AI (details in actions.md)
- His table's selector g0 s4 picks by quest rank: op 0x79 case 0x1041, mode 0, op 0x6a (4U 0x952d04) reads the current
  quest's byte +0x8b (0x69ae70); case 5 -> g0 s14 (G), else g0 s11 (HR). GU 0x3a8d68 gives 3 for HR, 5 for G, as 4U's
  quest byte.
- g0 s0's natives: every think starts in g0 s0, and its `00 06 08` (lying burrowed, when op 0x0c = 4 at a think's start)
  and `00 01 23` (1/35, op 0x68) must be converted like the rest (only its area step is GU's). Left raw, GU's base rest
  0xd37270 ran for 6/8 and GU Diablos' dig-in 0xd3c3c8 (motion 0x425) for 1/35, with GU's fields, where his 6/216 / 1/243
  belong.
- Not in his normal table's reach: 7/10 7/33 1/31 sit only in g1 s47 / s50 / s59, called only from g0 s12 s15 s20, which
  only White Monoblos' case 102 of g0 s4 reaches. 7/8 (g1 s25 s27), 7/21 (s55), 7/24 (s58), 1/1 (s5) sit in scripts no
  script of any group calls, and no uEm101 code sets the think fields (4U setThink 0x93d584 and every W+0xb0c / 0xb0d
  writer are base code: 0x9184c0 0x936100 0x9412f0 0x944540 0x945d40 0x946130 0x950b4c 0x954460): 4U's Monoblos never
  runs them either.
- Event lists (inferred): 7/1 1/10 (g8), 1/19 (g9), 1/20 1/21 7/31 7/32 (g13), 1/4 3/x 6/2 6/7 6/15 6/20 (g2..g6, g11,
  g12, g18) run only from the engine's think lists. GU 0x8282c picks the same group numbers on the same tests as 4U
  0x945e60 (13: a timer > 0, 8: rec+0x59c / 0x5a4 > 0, 14: category 16, ...) and GU's Diablos table fills the same
  groups: not his code.
- Burrowed actions: 6/3 6/4 6/8 6/9 6/12 6/16 run only when op 0x0c (state rec+0x1ba, 4U W+0x1c8: the same handler in
  both) is 4, set by the burrowing 6/0 / 6/17 end (slot 250) through g1 s62; the selectors reach that from g0 s17 (op
  0x87), s24 (cond 4 case 3) and s10 / s11 / s14 (target class 0x4110).
- AI ops compared (4U interpreter 0x94f488 vs GU 0x837ac): 0x0b (distance row) and 0x0c (state) read the same; 0x24 =
  tired (4U 0x92e998: W+0x51c in {2, 3}; GU 0x816f0 also takes rec+0x505 = 1, not when enraged), 0x1c = enraged (4U
  0x954e48 W+0x530 = 1, GU 0x81744 rec+0x518 = 1); slot 133 (cond) = 4U slot 51 0x8e0804 case by case (2 motion 0x20f,
  3 target, 4 stage object, 11 counter; 5..10 answer 0 in both).
- Burrow rate: a pick = one script of group 1 started by the selector (g1 s41, called by s52..s56, and g1 s62, called by
  s14..s18, are not picks of their own; nor the unaware phase g4 / g5 / g1 s121 / s122). Burrowing scripts: the dig-in
  attacks g1 s48 / s49 / s57 and every script that starts with the lie-down g1 s62 (s14..s18, s21, s26, s28..s30, s37,
  s38, s61). Their share of the weights of each row (his 4U cmdtbl as built, op 0x24 = tired, op 0x1c = enraged, op 0x0b
  rows 0..3 and default):

  | state | row 0 | row 1 | row 2 | row 3 | default |
  |---|---|---|---|---|---|
  | HR (g0 s11), normal | 20 % | 16 % | 17 % | 24 % | 20 % |
  | G (g0 s14), normal | 29 % | 40 % | 44 % | 51 % | 49 % |
  | HR, enraged | 23 % | 17 % | 24 % | 19 % | 17 % |
  | G, enraged | 32 % | 39 % | 51 % | 48 % | 47 % |
  | tired (both ranks) | 24 % | 16 % | 21 % | 21 % | 33 % |

  About 20 % of the picks at HR and 45 % at G (g1 s57 only at G): 2.2 times as many. Logs match: quest 10784 (HR) 8
  burrows in 52 picks = 15 % over 405 s, 1.2 a minute (4 dig-in attacks g1 s49 and 4 lie-downs g1 s62 from s14 / s15 /
  s16); quest 11452 (G) 5 in 13 picks = 38 % over 109 s, 2.8 a minute. So he burrows as often as in 4U at each rank;
  GU's own Diablos family is not a measure for him. More burrowing at HR would be a deviation from 4U.
- Seen in logs: 37 of his 4U actions (among them 6/0 6/3 6/4 6/8 6/16 7/13 7/31 1/20 1/21 1/28), no "has no port yet"
  line.

## Turns (deviation)
4U's code gives him the slow turn: his 2/3 and 2/24 (uEm101 slot 44 0x8df448 -> 0x8dda24 cases 3 / 24) take record
0xe0e090 (motions 9 / a, 90 deg in 90 frames, 4U 0x93cbf8: 0x4000 / window, flags 1), the quick record 0xe0e0d0 (motions
b / c, 90 deg in 18 frames) only in 2/5 / 2/17 (before 7/6, the dig-ins, 2/19 / 2/20). 4U Diablos' 2/3 (0x8d1594 case
3) takes 0xe0e034 (0x0b / 0x0c, window 2..20) and GU's Diablos the same (0x16a2d50, d36ca8). GU em007_00_0's slots 9..d
are 4U em101_0's (same per-track keyframe bounds).
Decision, from 4U footage (unaware, engaged and enraged he makes the same quick turn, enraged only faster by his rage
speed): (a) 2/3 and 2/24 run record 0xe0e0d0 with flags 0, as his 2/5 (module/em007_01_moves.c), and (b) GU 2/3 in the
imported GU scripts (g1 s122, GU g7 s1) runs his 2/3 (build_em007_01_arc.py GU_TO_HIS), so every turn is his one
handler (GU's wander script g1 s122 had run GU 2/3, motions c / d). Not changed: the records inside his attacks (7/0
7/5 ..., the turn while the attack plays) and his burrowed turns (6/x, underground).

## Routes, eating and sleeping (tools/routes_em007_01.py, own fields 40 / 42 / 43)
- 4U em101 on stage 17 = 4U em099 byte for byte (hop table, stay areas, timers, routing script g0 s8 vs g0 s1), and 4U
  slot 66 (uEm101 0x8e0bd4 = uEm099 0x8d65e0): sleep 5, eat 7 on stages 17 / 18. GU em007_00's map 5 differs: its hop
  table links 1 <-> 2, its next-area shares and stay timers are its own (e.g. area 1 90 / 30 / 180 s vs 4U 120 / 90 /
  180).
- Built: area_link kinds 1 and 2 (hunger, 0xb82cc) = his 4U hop table (7: 2 / 10, 3: 1 / 4, 5: 4), kind 4 (weakened,
  reason 1, 0xb870c) his way to area 5 in GU's sparse form (each row names only the areas on that way): 7 -> 10 -> 4 ->
  5, 2 -> 7 -> 10 -> 4 -> 5, 1 / 3 -> 4 -> 5; area_select from his 4U routing (Status 2 per origin, 4 = first step toward
  sleep area 5, 0 = default); map_info block 5 = his areas / eat 7 / sleep 5 / prey 0 / his 4U timers. Other maps
  byte-identical to GU's. With GU Diablos' kinds 2 / 4 he went 7 -> 3 -> 5.
- GU replaced 4U's rest group 16 by its engine: hunger move 0xb8034 (from 0xb882c, needs word 1 or 3), weakened move by
  area_select Status 4 (his: first step toward 5), then area_act_tbl kinds 2 / 3 (entry 114, GU's scripts in his table):
  s123 `2/2 1/5`, s124 `1/37 2/2 1/3`. They run GU Diablos' handlers: 1/5 0xd3a994 motions 0x12, 0x14; 1/3 0xd3a8cc
  motion 0x10. His 4U handlers play the same ones (sub 0x8ddf24: 1/22 motion 0x12 -> 1/23 motion 0x14, 1/25 motion 0x10),
  and his banks 0..3 are Diablos' animations. Eyes: 4U 1/22 calls 0x92213c (cond 0, GU's 0xbd650); GU's 1/5 does not, GU
  sets the same flag rec+0x5d02 in its base code (0xaf124; when: not traced), and that flag also hides his eye through
  state 1. His area moves while burrowed and tired (tm 4) run GU's engine scripts g1 s126 / s127 with GU Diablos'
  handlers 6/18, 6/42, 6/45 (area_act_tbl, as s123 / s124 for sleeping and eating): these stay GU's (deviation, as 0/2
  3/0 3/7 6/14).
- Verified in game: he slept (at 6 % in 10784 he went to area 5 and ran s123 there). Eating not seen.
- Group 12 (his 3/0 chain, `01 00 05 09 00`) keeps 4U's point number 9 (GU: the area's flags-0x10 point for his group,
  every area of his has one); GU's Diablos has 22 there (first area_patrol point). Left as 4U's: both exist.

## White Monoblos (for reference)
Model, textures, attack and body data: em101.arc only; em102.arc has its own. The AI table is one file for both
(em102.arc carries enemy\em101\data\em101_cmd): with the op-0x46 cases reduced only g0 s4 differs, and only in which
selectors it jumps to (normal g0 s22 23 24 6 7 16 14 11, White 25 26 27 18 19 20 15 12). Reached from the roots through
scripts: actions only White 1/31 2/13 2/15 2/16 7/10 7/33, only normal 7/18, 72 both. The built table reaches no
White-only selector, script or action, and no log shows those numbers. In the class the only species test is 0x8d9f94
`cmp #101` in 1/7 (his patrol, which GU's replaces). 2/13 also comes from the charge's own code (mv_a.c), shared by both
in 4U, so it is no White move as such.

## IDs (allocations.toml)
- Save slot: `save = "lease"` (save store core, notes/save-store.md): the pool [105, 111] is full, and a monster without
  a slot is not accepted (the quest-end tally and the size reads have no bound check). With a lease it borrows a free
  slot per quest and its counts go to the mod's store.
- Name entry 221 (tools/alloc.py NAME_DUMMY). 109 = 'dummy5' is also what GU reads for save slot 109 (the Dalamadur
  tails' tally slot); the second list's 'dummy1' is no save slot.
- notes_entry 129: past the save map, no save bit ("Hunter's Notes past the save map").
- Registry index 145, file IDs 0x10940..0x1097f, ui_icon 205.
- GU code: 53 calls of the id -> index lookup 0x50b64 (returns -1 when not found). The six u16 save-tally accessors
  (0x5230b8, 0x523110, 0x526da4, 0x526de0, 0x526e10, 0x526e50: hunts at +0, captures at +0x112 = 137 x 2) test `cmp
  #136` and answer 0 past it. The quest-end tally 0x3a75c8 (+1 at obj + 0x114 / 0x116 + index x 8) and its reader
  0x3a3930 test nothing (module/save.c handles the lease there).
- GU registry index 133 (ID 0x57, em087_00) is a real boss: questData of gq2.arc, q0011432 and q1011030 name it. Not a
  free slot.
- Icon: icon_4u 110. Board values from 98 up are atlas index + 1 (allocations.toml Tigerstripe, Stygian); cells 108..111
  = Diablos, Black Diablos, Monoblos, White Monoblos (rendered).

## Quests
4U quests with Monoblos (quest00 / 01.arc, every spawn list; DLC extdata not checked):

| 4U | board | rank (his materials in its rewards) | stage |
|---|---|---|---|
| m00801 | Caravan 8 | High (Carapace, Thoracic) | 17 Dunes (day) |
| m00818 | Caravan 8 | High (Carapace, Thoracic) | 18 Dunes (night) |
| m01018 | Caravan 10 | G (Cortex, Chine) | 17 Dunes (day) |

- GU has the Dunes as stage 5 (4U 17 -> 5, porting-guide 5b), no night Dunes: m00818 on the day Dunes.
- White Monoblos (em102): m01021, Caravan 10, stage 13 Everwood. Not in this port.
- No Gathering Hall quest has him in these files; his G materials come only from G carves / breaks (s4, BUI4: Cortex,
  Chine, Scarlet Stouthorn) and m01018's rewards (Cortex, Chine).

Ranks (rule: ranks that make sense in GU's single player for High and G rank, plus multiplayer copies; hub HP differs
from single player). GU's quest files: questData +0x13 tier 3 = High, 5 = G; GU's village ★10 holds both (29 High, 16 G
quests); every village ★10 single hunt uses rows 37 / 66 / 19 (High) or 51 / 97 / 85 (G); GU's hub Diablos hunts: HR7
q10768 (49 / 82 / 84, x1.57 / x4.70), G4 q11448 (107 / 108 / 97, x3.85 / x7.90).

| GU | 4U | place | template | rows | HP / attack |
|---|---|---|---|---|---|
| 1057 | m00801 hunt | village ★10 High | q1002 (stage 22 -> 5) | 37 / 64 / 19 | x1.21 / x3.20 |
| 1058 | m00818 capture | village ★10 High | q1036 | 37 / 64 / 19 | x1.21 / x3.20 |
| 1059 | m01018 hunt | village ★10 G | q1012 (stage 2 -> 5) | 51 / 95 / 85 | x1.63 / x6.00 |
| 10784 | m00801 hunt | hub HR7 | q10728 (rows and box q10768's) | 49 / 81 / 84 | x1.57 / x4.60 |
| 10785 | m00818 capture | hub HR7 | q10706 (stage 12 -> 5, as Stygian's 10779) | 49 / 81 / 84 | x1.57 / x4.60 |
| 11452 | m01018 hunt | hub G4 | q11448 (stage 22 -> 5) | 107 / 108 / 97 | x3.85 / x7.90 |

- Rows = GU's base x r, r = 4U Monoblos / Diablos at the same tier (m01018 / m01025: HP 1.00, attack 0.967; the High
  quests take it too: 4U has no High Diablos quest, a guess). Verified: HP 6572 in 10785 = 4186 x 1.57, 16116 in 11452 =
  4186 x 3.85.
- The hub quests are not 4U quests (deviation, by decision): 4U text, spawns and rewards of the same 4U quest. IDs
  10784 / 10785 / 11452 checked free.
- Emergency quest: questData +0x16F bit 0 = urgent (28 quests, one per star); q10768 is HR7's, so 10784's template is
  q10728, a plain HR7 Dunes hunt; the build asserts no template has the bit.
- Supply boxes (until 2026-12-14): every box starts with the Map(s) only (map_only_start; all GU HR / G boxes read);
  hub boxes = GU's (supp_tpl: q10768, q10706, q11448: 4 Maps, 4 players); 1058's Hot Drinks -> Cool Drinks (day Dunes,
  deviation; since 2026-12-08 on the night Dunes with Hot Drinks, quest4u.night_drinks).
- 2026-12-14 supply box as in 4U (1.0.7, not played): user rule "supply box as in 4U": all six quests take 4U's box via
  quest4u.box_4u (C: 4U's start box, Map + 2 Cool / Hot Drinks, its deliveries from 4U's trigger records at quest
  +0x0C / +0x14, questData +0x58..+0x63 always written); map_only_start is a no-op, supp_tpl is gone, night_drinks
  stays (swaps 0 slots now: 4U's night box already has Hot Drinks). Hubs 10784 / 10785 / 11452 = the 4U box of
  m00801 / m00818 / m01018 (1 Map; 4U ships these as one-player boxes). 10784 gets 4U's group 4 (after the horn
  subquest), which the GU template lacked. Torch left out (GU has none).
- 1058: capture, deliver 4U item 791 -> GU 2065. Subquest "horn" = 4U part 2 -> GU code 1 (quest texts). Village
  templates q1002 (village ★10 hunt, small monsters of q1036) and q1036 (village ★10 capture, stage 5).
- Quest rewards carry his materials (4U-only items GU lacks left out, logged).
- Capture-kill in 1058: Black Gravios' fix em005_01_objlog is his only; if killing Monoblos clears 1058, the hook needs
  a core dispatcher. Not tested.

## Content
- Materials (tools/items_em007_01.py): 4U 1545..1551 (Monoblos Carapace, Cortex, Thoracic, Chine, Scarlet Finehorn,
  Scarlet Stouthorn, Monoblos Heart) appended as GU 3041..3047 (after Black Gravios' 3036..3040). Left out: White
  Monoblos' (1552..1554), 1696 Monoblos Scrap+ (in none of his tables or gear recipes).
- Breaks: GU Diablos' bui record (em 0x7) conds 10 / 20 / 30 hold the mixes of 4U em099's groups 0 / 2 / 3 (body, horn,
  back); his groups 0 / 2 / 3 -> conds 10 / 20 / 30 (BUI2 High, BUI4 G); group 1 (frenzy) and 4..7 (White Monoblos,
  same em101 table) left out.
- Carves (tools/hagi_em007_01.py): 4U body / tail / shiny High in s2, G in s4, GU em007_00's layout (tail set at byte 8,
  shiny at 14, as GU's own s2 / s4).
- Armor (tools/gear_em007_01.py): Mono S (4U 668 672 656 656 664, models 368 / 369) and Mono X (670 674 658 658 666, 370
  / 371); templates GU Diablos 738 / 739 and Diablos X 976 / 977; defense via 4U Diablos X -> GU Diablos X (a guess) and
  4U Gravios S -> GU Gravios (HR: 4U has no Diablos S); level rows: Majestic Horn -> Scarlet Finehorn, Hyper Diablos
  Cortex -> Monoblos Cortex, Diablos Hardhorn -> Scarlet Stouthorn; FreeElemnt (Awaken) dropped (GU has no such tree).
  Defense: S 57 / 29 -> 58 / 29, X 96 / 52 -> 124 / 73.
- Weapons (tools/gear_weapons_em007_01.py): 5 lines, 14 weapons (GU IDs GS 147-148, SnS 143-145, Lance 142-145, HBG
  120-121, LS 137-139), stand-ins GU Diablos' (GS 124, SnS 115, Lance 115, HBG 97) and LS 81 Centenarian Dagger;
  substitutes B.Tigrex Hardclaw -> Tigrex Hardclaw, Brutal Horn+ -> Rajang Horn+ (a guess). Lines end where 4U continues
  with others' materials (OTHER_CHILDREN, asserted). GU's own GS "Executioner" (41) shares his 4U Executioner's name: his
  GS line carries " (4U)" after every name, all languages (gear_weapons_em007_01.py LABEL_4U).

## Shiny drops (checked, nothing built)
The mechanic is the same in both games: item drop 0x911f58 (4U) = 0xac0ec (GU), chance % as an argument, a counter of
drops left (4U W+0x7a64, GU rec+0x5d54, start = dtbase block +0x94 byte 0, 4U 0x91df20 object +0x60: Diablos / Monoblos
3, Gravios 2, Zinogre 3, Dalamadur 2, Zamtrios 100) that a lost item gives back (GU 0xa4d60), three items at a time, the
item from the monster's shiny table (hagi header byte 14 + set; 0xff = nothing). Total damage plays no part. The triggers
are single moments per monster: reaction tables with op 24 (`{24, chance}`, interpreter GU 0x9f7cc = 4U 0x931fb8) and
direct calls in the class (111 in GU, 71 in 4U). 4U uEm101: stuck horn pulled (ported, em007_01_mv_a.c), two reaction
tables at 100 % (0xff9c70, 0xff9808; inferred: falls). GU's Diablos: stuck horn, and 10/167 (start code d35930, 100 %),
no table. Shiny tables exist for Monoblos (s2, s4), Black Gravios (s2, s4), Stygian (s2, s4), Tigerstripe (s4),
Gogmazios (s4, two sets), counters as above. Hosted monsters keep GU's triggers for GU's action numbers. Dalamadur and
Shah: hagi has no shiny table and no trigger is ported (4U: em90 has two sets of 3 rows, one call at 0x76b340), so they
have none. module/port.c logs every call for a ported monster ("item drop call").

## Core changes made with this port
- Smithy order: GU's builder 0x6f9438 walks the create records in order and lists entries {u16 record, u8 sub, u8, u16}
  at this+204 (count this+98, 1280 slots); the "listed" bits in the save are keyed by record index x 4 + sub (0x5249f4 /
  0x524980, 576 records per armor part: head 575 with him, so 1 left), set in the builder's loop. module/gear.c
  smithy_list_c (hook on the exit 0x6f9644) moves ported entries to their rarity among GU's, in the list only: all
  readers go through the entry's record number, so record indexes and save bits stay, with the mod and after removing
  it. GU's entries keep their order. GU's armor and weapon lists run by ascending rarity up to the highest, then a tail of
  low event gear (all 5 armor parts and all weapon classes), so a ported entry goes before the first GU entry of a
  higher rarity outside the tail, with none before the tail, without a tail last. Rarity = the gear object's vtable slot
  7 (vt+0x1c, as GU's own call at 0x6f92ac; armor record +0x73, weapons +0xf, both mRare). Slot 3 returns 1 for
  everything (a walk over the vtable that stopped at a small PLT address). Decorations stay as they are. The 576 limit
  needs its own answer before the next monster with armor. Verified in game.
- Hunter's Notes past the save map: all 128 bits of S+0x35b0 are taken (GU 123 + 5 ports). Entries from 128 (Black
  Gravios 128, Monoblos 129) have no bit: module/notes.c shows them as soon as any quest of the monster is cleared (the
  cleared map S+0x42c) and writes nothing, so a save without the mod holds no trace. The two talk loops, the only writers
  of the map, stop at 128; the list screen, its NEW mark and 0x524728 are hooked. Checked for all code sites of 0x35b0 /
  0x35c0; his page shows in game.
- Data pool: with his data file the module's pool held 261280 of its 262144 bytes, and he loads last: any data file
  growing by 865 bytes would have left him on his donor's manifest, as a plain Diablos, with one log line. So 512 KB
  (tools/alloc.py DATA_POOL), and module/build.py refuses a build that does not fit (notes/porting-guide.md).
- Record size on the Notes page: GU's 0x67310 turns a record into its crown and cm by searching em_size_scale_data for
  the ID's registry index, and a ported index has no element (the page showed 0 and 0). Fixed by the core's hook
  size_lookup (module/save.c, notes/save-store.md), for every ported monster; verified in game.
- Black Gravios' ptr_ok has no address range any more (1.0.1).

## First-sighting scene: feasibility only (not built)
- How GU does it: one arc per scene, arc/ev/000..083.arc: GUI\01_quest\demo\boss_demo + its font + an SDL (type
  0x4c0db839, tools/sdl.py reads it), 450..565 frames, objects TestCamera (keys), MonsterUnitConductor (mGenus,
  mSpecies, mZakoFlg, mMotionNo, mFrame, mSpeed, mScale, mPos, mAngle), DemoControler (mUnitActiveFlag, stops the
  units), DemoFestaGUIScheduler (boss_demo, FlowId 3 -> 5, msgType, PosOffset), SoundControl (SE 950 / 951).
- The scene belongs to a quest, not to the monster: table 0x15a06fc (107 x 12 B: u8 kind, u8 event, u8, u8 area, u8, u8
  special, 2 x 0, u32 quest; about 20 code sites, bound 107) names quest + area -> event; 0x14c7dc plays a row of kind 1
  whose quest and area are the current ones and whose bit is clear in [0x18570d0]+0x64 (row index, set at 0x14e4f4
  afterwards, saved through 0x3df378); 0x14fcbc requests arc kinds 51 (ui\questUIDemo_lang) and 68 (ev\NNN).
- GU's Diablos has none: no event names genus 7 (genera with one: 1 2 3 8 9 11 12 14..20 22 30 32 37 45..47 56 57
  60..63 66 68 71 72 77 79..86 88), so there is no Diablos scene to clone; any other event is a template (inferred).
- For him it would take: ev/084.arc from a template (mGenus 7, mSpecies 1, his roar 0x404 as mMotionNo 1028, mPos /
  camera keys moved to his Dunes area), a table copy with his rows (as notes_list: literals + bounds, or a hook on the
  two lookups), and his name. Save: no new bit needed if "played" comes from the quest being cleared (as his Notes
  entry), else a bit past row 106 of GU's map (to check how many words that map has). All platforms: data and table
  only. Open: what msgType maps to (name text, font glyphs in all languages), whether MonsterUnitConductor finds a
  variant 1, and the camera keys need play tests.

## Deviations
GU Diablos' handlers for 0/2, 3/0, 3/7, 6/14 and his burrowed-and-tired area moves (6/18, 6/42, 6/45); the quick turn in
every state; hub copies of his quests; 1058's Cool Drinks; GU's ground effect when burrowed and GU's air on the roar
(actions.md); dttune sub byte of the word-29 records.

## Nachtrag 5 (1.0.8, 2026-12-16, not played)
Routing (routes_em007_01.py -> tools/routes4u.routing_scripts with class_const('em101')): 4U's `6f` class constants and
the em number (`46`) resolved, `35` (HP low) read as ELSE so the came-from switch (`22`) stays (C). Dunes area 4 by the
area he came from: 1: 1 10 / 3 30 / 10 60; 3: 1 30 / 3 10 / 10 60; 10: 1 60 / 3 30 / 10 10; else 1 30 / 3 40 / 10 30.

## Nachtrag 6 (1.0.9, 2026-12-16, not played)
Arrival: 4U em101's g20 s0 surfaces with 6/1 6/2 (ours 6/209 6/210); GU's kind 5 ran Diablos' 6/45 7/15. Now his
section AATO kind 5 = 4U's arrival (C). Reach assert per port (tools/ai4u.py check_reach). OPEN (GU never starts
them): 4U's think group 16 (0x946074) and g0 s1 area 5 while weakened.

## Dust on the night Dunes (2026-12-20, not played)
His own 4U dust takes 4U's night soil per area on the night Dunes (1058 / 10785), through the palette
(efl4u2gu.dust_to_palette keep=True: PEL lerp factor 0, raised by module/efx.c efx_soil_c on maps with 4U's soil). On
every other map his colours are the old ones (at most 1/255 off by rounding; user rule: his sand stays). At night he is
about 8 % brighter than 4U: a byte colour can't hold more of the day soil. em101_018 (soil + fixed colours) is not
converted; no animation of his starts it.
