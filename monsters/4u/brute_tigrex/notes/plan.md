# Brute Tigrex (MH4U em 12) -> MHGU: plan and facts

**Claim note (2026-12-14):** Scrimas asked (issue #37, and the note in the user's port prompt) to leave the Tigrex
subspecies to his bigger project. The user decided to build Brute Tigrex anyway. The upstream issue text says so.

Marks: **C** = read in 4U / GU code or data, **S** = strong guess, **G** = guess. Each fact says WHERE and HOW.
4U = MH4U v1.1 (`dump/4u/mh4u.asm`, `dump/4u/romfs/data/em012.arc`), GU = MHGU 1.4 (`dump/gu_main/main.asm`, RomFS).
State: 0.1.2, built, **not played** (0.1.2: a guest in four older quests, section 5).

## 1. Identity and carrier

| Fact | Mark | Where / how |
|---|---|---|
| 4U em 12 Brute Tigrex runs Tigrex's class uEm011; no own class | C | 4U factory cases (tools/sym.py) |
| em012.arc ships 86 of its 100 files byte for byte as em011.arc (motions, camera, effects, sounds, AI table) | C | byte compare, build_em032_01_arc.py shared_4u asserts |
| GU em 0x120 = Tigrex variant 1 on uEm032_00 (donor 27, arc em032_01) | S | GU's AI table keeps 4U's em-12 branches as variant-1 switches (op 0x92 cases, C); Oroshi Kirin's scheme |
| Speed factor 1.1: 4U 0x707e3c (W+0x40c), GU keeps it in e2352c (variant 1 -> 1.1, rec+0x394) | C | dis4u.py / main.asm |
| Quests name him by the stand-in Tigrex 0x20, or 0x420 Grimclaw where a real Tigrex is in the same quest (1078, 1079, 10681); the core swaps at spawn | C | allocations.toml standin / standin_alt, build_em032_01_quest.py |
| Normal GU Tigrex untouched: every change is keyed on 0x120 (own arc, own data rows, frenzy rows by ID) | C | module/frenzy.c rows, own files |

IDs (allocations.toml, alloc.py OK): em 0x120, registry 174, files 0x11140.., name 281, icon 225, notes 148, items
3157..3164, armor models 86 / 87 / 440 / 441, quests 651, 1077, 1078, 1079, 10680, 10681, 10682, 11152.

## 2. AI and attacks

- 4U species tests for em 12 in the class: only the speed factor (C, `cmp #12` over uEm011). Shared checks 0x27837c /
  0x27b0a0 treat 11 / 12 alike (C). 0xb09b60 flag mask 16 / 128 / 32: purpose OPEN (G).
- His 4U AI branches (g0 s0, g1 s13 / s33 / s36 / s44 / s45 / s55 / s79) are in GU's Tigrex table under variant 1,
  equal apart from GU's general edits (C, ai3.py em_only compare). So GU's em032_00 AI runs his 4U decision tree with no
  table edit (S).
- attackdata, hitsize, bodydata, cambodydata, visibility of em012 = em011 byte for byte (C, asserted). Every hit uses
  GU Tigrex's data (GU's port of the same 4U values) -> "wie 4U" with the 1.1 speed.
- Shots: no species test in any 4U shot path (C) -> Tigrex's shells (S).
- GU-only actions 2/119..2/123 (cat-2 dispatcher e2a2c4 tests variant ==0 / ==4): variant 1 takes the base path. Not
  in 4U (C for the code, S for the effect). No hook; OPEN.
- actions.toml: the 177 pairs of GU's table (tools/actions.py list 0x120).

## 3. Looks and effects

- 4U em012 mesh = em011 mesh (25 + 2 meshes, every vertex equal, C) -> recolour route: GU Tigrex model, his 4U colours
  on GU's albedo detail (recolour_em032_01.py), 4U frenzy layer for the core frenzy engine (frenzy_model).
- Own motion effects: 4U MEF em012_1 records 2001..2004 on his EFLs em012_000 / em012_002 (C) -> his PEL u list 1 +
  PSL bank-2 slots at 4U's frames (effects_em032_01.py). GU's own slots on the same animations stay (user rule).
  **New effects (tell the user):** 2001 / 2002 (bank 2 anim 12, frames 37 / 120), 2003 (anims 11 / 31, frame 92),
  2004 (anim 40, frame 42). Colour: the converter's default soil (G: area colour not checked).
- Frenzy aura from 4U MEF em011_0 (frenzy_arc.add_aura).
- Ground effects (sand, dust) are GU Tigrex's (C: shared PEL c / PSL banks 0 / 1 / 3). Sounds and music: GU Tigrex's
  (4U uses Tigrex's bank and theme, C).

## 4. Tuning, parts, carves

- dt_tune / dt_base: GU em032_00's with 4U em012's values where 4U em011 and em012 differ (dt_merge, Tigerstripe's
  rule). HP 4500 vs 5000, head zone water-weak, status thresholds (C values, S column meanings). dt clash bytes and
  etd words 24 / 32: mapping S/G.
- Breaks: head, claws (4U groups 0 / 2, C), tail sever (GU's). Frenzy group 1: the core frenzy package.
- Carves / breaks / shiny (hagi_em032_01.py): 4U High tables in s2, G in s4, GU filler in s0 / s1 / s3 (C from 4U hagi).
- Items 3157..3164: the 8 B.Tigrex materials 4U has and GU lacks (C); icons / colours from 4U.

## 5. Quests (build_em032_01_quest.py, C from quest4u unless marked)

| GU | 4U | Place | Star | Stage | Content |
|---|---|---|---|---|---|
| 651 | m00611 | village (caravan) | 6 | Volcanic Hollow (12) | hunt; intruder Tetsucabra (frenzied state 1) |
| 1077 | m00905 | village G | 10 | Heaven's Mount (24 alias) | hunt; intruder Seregios (arc only); sub break head |
| 1078 | m01008 | village G | 10 | Dunes (5) | Tigrex + Brute in slots 0 / 1 (G: 4U spawn roles), deliver 2 Wyvern Eggs |
| 1079 | m01026 | village G | 10 | Dunes (5) | Tigrex (frenzied) + Brute (frenzied); sub deliver Large Wyvern Tear |
| 10680 | m10604 | hub HR | 7 | Volcanic Hollow (12) | hunt; intruders Iodrome / Deviljho / Savage Deviljho |
| 10681 | m10610 | hub HR | 7 | Primal Forest (13) | Tigrex + Brute (both frenzied state 2); sub sever tail |
| 10682 | m10614 | hub HR | 7 | Primal Forest (13) | capture; intruders Gendrome / Deviljho / Savage Deviljho; sub claws |
| 11152 | m10922 | hub G | 14 | Dunes (5) | hunt; intruders Plum Daimyo, Tigerstripe Zamtrios (state 1), Apex Diablos (state 20) as guests |

- Stars: Scrimas' README rule (GU Tigrex quests of the same rank). Village quests have GU gates (tools/quest_gates.py:
  the GU intro cutscenes of Tigrex / Seregios quests); hub quests none.
- Left out: Arena m21002, event m60113 (rule). m10606 / m10927 / m10608 / m10921 stay their owners' quests, with him
  as a guest since 0.1.2 (below).
- Guests (0.1.2, 2026-12-14, the user; not played): allocations.toml guest_in [10777, 10782, 11451, 11378]. 4U (C, the
  quests' spawn / intruder lists): m10608 (Stygian's 10777, Arena) target, area 1, +0xF 0; m10606 (Black Gravios'
  10782) wave 2, area 4, +0xF 0; m10927 (Black Gravios' 11451) target, area 5, +0xF 1; m10921 (Black Diablos' 11378,
  night Dunes) intruder weight 30 of 40 / 30 / 30, 30 % from minute 10, area 7, +0xF 1. The owners' builders name
  him by Tigrex 0x20 (the core swaps him in while he is installed, else GU's Tigrex comes), with his 4U name, board
  cell, B.Tigrex items 3157..3164; as a target the quests are GU's hunt-all (10777, 11451; a DEVIATION, Pink Rathian's
  10553 rule) and their subquests name 0x120. Frenzy rows {11451, 0x120, 1, 0}, {11378, 0x120, 1, 5}. Night Dunes:
  maps/4u/dunes_night 0.2.4 [port_routes] em032_01 (donor em032_00's stage-18 copy: em012 = em011 there, C by the tool's
  compare), his AR4U for stage 18 (tools/leave4u.py PORTS), ai_stage_maps dunes_night (GU stage 248 cases in
  em032_00's table, C: g1 s35), package requires dunes_night. Checks: GUEST_SWAP (quest4u.guest_swap_check, now with
  a 4U state + frenzy row) and GUEST_INTRUDER (quest4u.guest_intruder_check). requires cannot name the owners
  (monster packages): install him with them. OPEN: with GU's Tigrex as the fallback the two subquests on 0x120 cannot
  clear; Black Gravios' builder writes yaw 0 for all its spawns (its notes).
- Deviations: 1079 sub money from GU q1007 (village tier 3: GU has no tier-5 sub money); 10681 one HP row for both
  (4U rows 26 / 25); 4U items without GU item left out (Torch, Caravan Ticket, Stam Nectar: Water, Power+ Nectar,
  Strong Armor Sphere); m01008 Bnahabra / Konchu / Delex left out (values outside GU's). 1078's 4U text says night,
  the stage is the day Dunes (C: 4U stage 17 is the day map).
- Apex Diablos intruder uses a GU G4 Diablos record (q11403 slot 3, S).
- Guests: allocations guest_in 11152 on tigerstripe_zamtrios, plum_daimyo_hermitaur, apex_diablos.

## 6. Areas, sleep, eat (build_em032_01_arc.py, tools/routes_hm.py / routes_native.py)

- 4U uEm011 slot 66 0x716548 has no species test (C): Tigrex's sleep / eat. His 4U emd routes = em011's (C).
- area files em032_01: map 24 from 4U stage 5, map 12 from stage 15 (sleep 9, eat 4), map 13 from stage 3 (sleep 9,
  eat 2), map 5 from stage 17 (sleep 3, eat 10). No area without GU points, no invented detour (C, manifest notes).
  GU em032_00 has no map-12 records: shapes from GU Rathalos (C). leavecheck: tools/leave4u.py PORTS.
- Normal map stays GU's (G: no 4U map variant needed).

## 7. Gear and substitutes

Armor (gear_em032_01.py): Tigrex U (HR) and Tigrex Z (G), blademaster + gunner, 4U models 86 / 87 / 440 / 441
converted (--opaque-tint, --xfs-from 84 / 85 / 338 / 339, --alpha-test-4u).

| Recipe | 4U item | GU substitute | Why |
|---|---|---|---|
| Tigrex Z waist | Ioprey Piel | Ioprey Shard | GU has no Piel; Red Khezu's rule (G-rank Ioprey part) |
| Tigrex U upgrades | Hyper Tigrex Scale | B.Tigrex Scale+ | GU has no Hyper scale of his; his own HR scale |
| Tigrex Z upgrades | Hyper Tigrex Scale X | B.Tigrex Shard | same, G rank |
| skills | SpeedSetup | Speed Setup | GU's tree name |

Weapons (gear_weapons_em032_01.py): 24 weapons in 11 classes, the Accursed line and the Grave line.

| Recipe | 4U item | GU substitute | Why |
|---|---|---|---|
| Grave weapons | Yoldspar Ore | Fucium Ore | 4U G ore GU lacks; GU's top ore |
| Grave Lance | Cosmicite Ore | Meldspar Ore | same |

0.1.1 (2026-12-14, not played): the Grave weapons' M.Tigrex Fang+ / Scale+ / Carapace / Blastclaw / Tail and
Pulsating Blastheart are the real items, Molten Tigrex's GU 3165..3170 (monsters/4u/molten_tigrex/tools/items_em032_02.py,
passed in gear_weapons_em032_01.py spec(); C: 4U recipe names). 0.1.0 had B.Tigrex Hardfang / Shard / Cortex /
Hardclaw, Tigrex Lash and Tigrex Mantle in their place. The Molten port builds his pure Molten ends (OTHER_CHILDREN).

- Blast status: 4U status 4 -> GU 9 (C).
- SA phial values (Grave SA): 32 / 38 / 45 exhaust (G: Rex Slasher's final value, GU Heavy Divider 45).
- SA model 003 uses GU's unused w08/snd/003.arc as it is (C: no GU row uses it).
- **OPEN (C):** Grave Hammer (4U model 026, type-9 tEnvMap material, no GU template) and Grave Bow (model 033, mesh
  with a second bone weight) fail in weapon4u2gu -> Tussive Gravemace+ and Piercing Gravebow+ left out.
- weapon_models holds the first model per class (G).
- Kirin Z: its Argent Stouthorn substitute is still Diablos Hardhorn (other package, unchanged).

## 8. Hunter's Notes, names, zh

- Notes (notes_em032_01.py): GU Tigrex's record, his 4U emExp text, threat Tigrex + 1 (G, repo rule).
- zh_TW / zh_CN: ours (G) in GU's terms: 轟龍 / 轰龙 = GU Tigrex; 黑轟龍 / 黑轰龙 = the 4G fan name (community); weapon
  and quest texts ours.

## 2026-12-15 own AI table (0.1.4, PR 89 Nachtrag 3, not played)
tools/ai_em032_01.py (docstring: every detail, C unless marked): his own cmd_tbl in field 37 (new file ID, the 17th
of his range) = GU em032_00's variant-1 view + what GU lost of 4U's em-12 path: g8 s0's `0a CASE 0 -> 1/0` (GU's class
still plays 1/0: cat-1 dispatcher 0xe26f48) and his 4U patrol g0 s1 on his maps (route walks -> GU's engine patrol;
1/17 before a walk kept). GU-only actions (the user's rule: drop one only if 4U can never reach it): with real roots
only his area kinds' are GU-only (GU's engine area move, its language for 4U's area leave): nothing dropped. Asserted:
every action 4U's table starts on his 5 maps is reached, but 1/50 (frenzy start, core) and the area leave (2/43 2/44
3/12 3/14: GU's engine move, kept).

## 2026-12-14 supply box as in 4U (0.1.3)
Every quest takes its 4U quest's box (quest4u.box_4u: start box + deliveries by 4U's trigger records, questData
+0x58..+0x63). Village: the start items stay at the start (q651's 12, 1078 / 1079's Cool Drinks), no longer moved to
delivery 1. Hub: no GU box (q10705 / q10703 / q11445) any more; 10680 now has 4U's subquest delivery (group 4).
Torch (4U) has no GU item: left out (logged).

## 9. Open points

1. Grave Hammer / Bow models do not convert (C).
2. Molten materials: done in 0.1.1 (Molten Tigrex's real items).
3. SA phial values (G).
4. GU-only actions 2/119..123 for variant 1 (S).
5. 1079 sub money tier, 1078 slots / night text (G).
6. Effect colour default soil (G); 0xb09b60 flag purpose (G).
7. dt clash bytes, etd words 24 / 32 (S/G).

## Nachtrag 5 (0.1.6, 2026-12-16, not played)
em012 added to tools/flyin4u.py EM_CLASS (uEm011) and tools/spots4u.py ACTS ({(1, 13)} sleep, {(1, 10)} eat: the same
em011_cmd as Tigrex, C): his 4U fly-in / leap points and sleep / eating spots are in his data file now (analysis D: he
had none on any of his 5 maps). Routing with his class constants (tools/routes4u.py resolve; Primal Forest: g0 s21 of
his em-reduced scripts, routes_native).

## Dust on the night Dunes (2026-12-20, not played)
As Black Diablos's intruder there his own 4U dust takes 4U's night soil per area (efl4u2gu.dust_to_palette keep=True;
module/efx.c efx_soil_c); every other map keeps the old colours. The black smoke units of em012_000 / 002 stay
black there (level 0).
