# White Monoblos (MH4U em102) -> MHGU: plan and state

Facts: C = read in 4U / GU code or data, S = strong (follows from C by a stated rule), G = guess. Every fact says
WHERE / HOW it was found, so the next port can skip the search.

## 2026-12-15 AI audit (0.2.5, PR 89 Nachtrag 3, not played)
tools/build_em007_05_arc.py ai_audit() (C unless marked). 1) g0 s1: 4U's head (burrowed -> 6/8, his 6/216) before GU's
engine patrol. The rest of 4U's Everwood patrol uses 4U-only blocks 8a / 8b and route walks (no GU handler): GU's
patrol stays there (his 1/7 and 1/25 after those walks: no GU way). 2) GU-only actions removed (the user's rule: only
if 4U can never reach them): group 7 (2 scripts, GU Diablos' 1/11 6/3 6/10 6/11 6/47 6/50 7/95 7/103 7/106 7/112 7/116
7/200) and g1 s142 / s143 that only group 7 calls (3/2 6/34 6/35 7/15) -> GU's empty form 'a6 ff' (Black Diablos'
group 7, tested by the user). Proof, asserted at every build: 4U's em101_cmd (which em102.arc ships for him) has NO
group-7 script, so no root, stage, area move or burrow of 4U's AI can enter it; and his table numbers every 4U action
of his as KEEP / TWIN / 208 + n (MB.action_of): none of them is one of those GU numbers, but 2/211 (his turn,
GU_TO_HIS), which his other scripts still start. 7/15 and 3/2 stay where GU's area kinds start them (g1 s126 etc.:
GU's area move, kept). 3) 3/0 -> 3/3 is Monoblos' TWIN (checked, C). 4) Frenzy (audit item 8): his quests are not
frenzied (S), group 16 stays empty, no START_ROW(0x507): not built. 5) Arrival: 4U surfaces (6/1 6/2) only when
burrowed; on Everwood he walks between areas, so GU's walk-in stays. New assert: every action 4U starts on Everwood is
reached, but those listed in GAP_4U.

## State (2026-12-14, 0.2.0, not played)

2026-12-14 supply box as in 4U (0.2.1, user rule; not played): 1076 and the hub copy 11155 take 4U m01021's box
(quest4u.box_4u). It is EMPTY in 4U (C), so both have an empty box and questData +0x58..+0x63 zeros: 1076's added Map
and 11155's q11448 hub box (4 Maps, group 1 + group 4, drinks dropped by DROP_DRINKS) are gone; hub_box / DROP_DRINKS
removed. GU shows the map anyway.

0.2.0: + hub G4 copy 11155 of 1076, **nicht in 4U, Zusatz (wie bei Monoblos, Wunsch des Nutzers)** (section 6b).

Built: own package `monsters/4u/white_monoblos` (GU em 0x507 = Diablos variant 5, class uEm007_00, run by Monoblos'
C module), quest 1076 (village 10, G class) on its own Everwood chain map `maps/4u/everwood_wmonoblos` (folder 37), 3
items, breaks / carves / shiny drops, Monodevil armor (Blademaster + Gunner), 9 weapons, Hunter's Notes, zh_TW /
zh_CN texts. Monoblos' own output is byte-identical (his arc and FILE.sec rebuilt and compared by md5 with the test
folder copy). Not played.

## 1. Identity (C)

| Fact | Mark | WHERE / HOW |
|---|---|---|
| 4U em 102, no own class: em102.arc ships `enemy\em101\data\em101_cmd`, 4U runs him on Monoblos' class uEm101 | C | arc listing of dump/4u/romfs/data/em102.arc; a4u.dtis has no uEm102 |
| Motions, attack data, hit sizes, body data, EFLs, MEF, sound bank: byte-equal to Monoblos' em101 | C | md5 per arc entry (study, arcdiff) |
| Own: model em102 + em102_tail (MOD / MRL) and 7 textures | C | the same diff |
| GU em ID 0x507, registry 173, donor 114 (GU Diablos), stand-in 0x7, file IDs 0x110c0.., save "lease" | C (free, alloc.py) | allocations.toml |
| Size [2163.6, 0.97, 1.17, 1.23] | C | 4U table 0xf32008 + 16 * em (package.toml) |

## 2. Model and arc (tools/build_em007_05_arc.py)

His 4U model is converted with Monoblos' converter (`MB.model`), the arc entries renamed em102 -> em101 (paths and
MRL bytes), outputs em007_01 -> em007_05. Mesh groups asserted equal to Monoblos' PART_STATES groups. All other arc
files are Monoblos' (his file IDs, through Monoblos' core data file): 496 kept, 22 dropped (his model), own IDs
0x110c0..0x110c8. Effects and sand: Monoblos', except (2026-12-20, untested in game)
their colour: in his arc's copies every 4U dust file takes the stage palette per area (efl4u2gu.dust_to_palette), and his
Everwood chain's palette holds 4U's m13 soil (maps/4u/everwood). em101_018 mixes soil and fixed colours: baked with
EVERWOOD_SOIL. em101_013 / 014 / 023..025 have fixed 4U colours and stay. Monoblos' own arc is unchanged (user rule).

## 3. AI and code (C)

- Table: em101_cmd resolved for em 102 (`emc.em_only(s, 102, lens)`, Monoblos' builder with EM_CASE = 102; Monoblos'
  builder now has EM_CASE = 101, output byte-identical). Only g0 s4 differs from Monoblos' (study ai102.py).
- dttune: Monoblos' rules with his 4U etd: HP 6000 -> 6279 (x 4500 / 4300, Monoblos' rule, S); 7 bytes differ from
  Monoblos' (rage 600 / 4800 x1.4 / x1.5, word 24 bytes).
- Module: monsters/4u/monoblos/module/em007_01.h `MB_IS_PORT(self)` = Monoblos or White Monoblos ID; the parts hook
  (em007_01_mat.c), the motion hook (em007_01_mv_j.c) and act_c (em007_01_diag.c) accept both. moves.c `variant != 4`
  holds for 5 (no change). First-dispatch log line names id and variant.
- actions.toml: Monoblos' 101 pairs (the same handlers).

- Weak threshold (0.2.3, 2026-12-14 night, C): dttune obj+0xb4 = a 12-byte block {u16, 5 x (u8 weak %, u8)} = 4U
  etd word 24. GU 0x817a4 (op 0x35, weak test) -> 0xbeecc reads the weak byte at block + 2 + 2 * tbl[tier - 2]
  (tbl 1, 1, 2, 3, 4), / 100. dt_convert maps no word 24, so GU Diablos' 18 / 16 / 16 / 13 / 13 stood; now his 4U
  18 / 18 / 18 / 9 / 9 (weak_threshold, located and re-checked by GU's emulated loader; 4 bytes differ). The u16
  (0xa3828 -> rec+0x5d6c) and the second pair bytes (0xbee80) stay GU's: not traced (4U em102: 100, 23/23/23/12/12;
  GU: 150, 23/21/21/17/17). Monoblos untouched (his arc byte-identical).

## 4. Attack list (the Grundregel)

His motions, attack data and hit sizes are Monoblos' (C, byte-equal), so every attack runs through Monoblos' ported
handlers:
- every action he shares with Monoblos: wie 4U, with Monoblos' known deviations (quick turn as the maintainer wants
  it, GU's 0/2 and 3/0 handlers, GU trail) (C: monsters/4u/monoblos/notes);
- his own branches 1/31 (g1 s47 / s59), 2/13, 2/15, 2/16, 7/10 (g1 s50), 7/33 (g1 s47): wie 4U, Monoblos' handlers
  (C: handlers exist; reached only through his g0 s4; not seen in game).
- Shots / shells: none (C: the Monoblos class has none; rocks / sand come from motion EFLs).

## 5. Map: maps/4u/everwood_wmonoblos (4U m01021's chain)

- Chain (C, build_everwood CHAINS[1021] asserted against record 0xfc8b18): set X, pieces 4 / 11 / 12 / 11 (piece 11
  twice: built fine). Eat area 3, sleep area 4 (record +0xD0, C).
- Routes (maps/4u/everwood/tools/routes_everwood.py): new `[routes_4u]` key (the boss's 4U data class for a port on a GU
  stand-in's files: em007_00 <- em102); FORWARD em102 = 0.7 from em101_cmd g0 s8 case 13 `4a 0x46 03 02 06` /
  `4a 0x1e 03 02 01` (C: bytes; 70 / 30 S, the Kirin reading); NO_TIMER em102 piece 4 (stay timers only for pieces 11 /
  12, C: 4U emd word 17; 4U's lookup returns 0 and the timed move is skipped, C for Kirin, S for him). area_eat is
  listed too (GU Diablos has eating rows).
- Gathering set X (maps/4u/everwood/tools/items_everwood.py, the same icon / colour rule): Awesome Abrasive -> Alchemy
  Whetstone, ++ Nectars -> Jelly++ / Ambrosia+, Great Elder Hornfly -> King Scarab, Meteor Crystal -> Meldspar Ore,
  Distorted Fragment -> Mythical Fragment; Seasoned Weapon / Armor, Miracle Spall dropped (C: 4U item table, GU
  itemData).
- Dig (open, C / G): GU Diablos appears only on stages 5, 9, 22 (C: scan of every GU quest's boss records); his GU
  move types are all 9 (dig, C: area_act_tbl via leave4u.gu_types). 4U's stage-13 emd data for em099 / 101 / 102 holds
  no routes, own points or hops (C, study st13.py), so no 4U exit points exist to port: he leaves areas with GU
  Diablos' own dig (type 9) on the Everwood's host stage 24. Whether that dig looks and works right on the Everwood
  ground is NOT known (never on stage 24 in GU): a test point for the user. No walk detour was made. leave4u knows
  em102 as a Diablos-class digger (DIG_STEP_SCRIPTS, C: em102.arc ships em101_cmd).
- Correction (0.2.4, 2026-12-15, not played): stage 13 keeps its routes and own points outside the emd (global
  per-piece tables, maps/4u/everwood/notes/plan.md section 4, C), so the sentence above was wrong. 4U: his leave on the
  Everwood is route 1 of the piece (one step = own point 1, radius 20000) with a surface walk (g2 s3 -> 2/24 2/25;
  weak: 2/3 2/6 = his limp), no dig (C); arrival = own point v of the next piece (the quest record's bytes 1 / 0 / 1 /
  1) with 4U's facing (C). Built: tools/leave4u.py records13 (AR4U / AR4W / AR4S, one hop per weak move) and
  module/area4u.c WAY_WALK: GU's dig type 9 becomes its walk type 2. GU's type-2 handler (0x8f460) asks his
  area_act_tbl record 114 for kind 1 only (= g1 s122, his surface walk) and kind 10 (0, as GU Kirin's) (C), so the
  walk is GU Diablos' own script (S that nothing else in type 2 is species-specific). The 20000 radius covers the
  whole area: 4U counts the step reached once one walk pass ends (S); ours walks to own point 1 and arrives with
  GU's radius (S). Open (S): when burrowed at the start, s122 runs 2/211 (a burrowed move) where 4U surfaces first.

## 6. Quest 1076 (tools/build_em007_05_quest.py)

4U m01021 caravan 10 "The Silvery Spear" (the only 4U quest with em 102, C) -> village 10, G class 5; template q1012
re-staged 2 -> 24; camp start; hunt 0x507; sub: break the horn (GU code 1, Monoblos' rule); rows 51 / 95 / 85 from
q1012's boss x his 4U ratio to Diablos (m01021 vs m01025, Monoblos' rule); size 100; small monsters 15 (Gargwa,
Jaggi); one Map at the start; reward Strong Armor Sphere -> King Armor Sphere (the earlier ports' rule); gate: GU
Diablos slain or captured once (quest_gates: no intro cutscene, registry 114). Small-monster link byte: on the
Everwood it is the chain piece (C over m01001 / 1010 / 1021); piece 12 is passed through (Berserk's esl_4u); what GU
does with link 12 is open (G).

### 6b. Hub copy 11155: nicht in 4U, Zusatz (wie bei Monoblos, Wunsch des Nutzers)

NOT a 4U quest (C: m01021 is his only one): 1076 again as a hub quest (multiplayer), 2026-12-14 (0.2.0), the way
Monoblos got his hub copies; built by build_em007_05_quest.py (QUESTS k = 1, hub=True). 1076's arc, questData,
questLink and the five 4U-language GMDs stayed byte-identical; its chT / chS GMDs now carry all of lang/'s Chinese
(the 0.1.0 files still had one English line: stale build).
- Star: hub G4 (star byte 14, class 5) = Monoblos' 11452 rule for caravan 10 G (C: q11448 is GU's only hub G
  Diablos hunt; q11403 / q11406 / q11450 / q11464 are multi-monster quests).
- ID 11155: no q%07d.arc, no loose questData in the v1.4 RomFS, in no ../*/allocations.toml or package.toml, not in the
  catalog 0x1595e98 (C, scratch hubcopy\free.py); a 111NN ID on the G4 board (quest_award_star).
- Template q11448 re-staged 22 -> 24 (as 11452: re-staged to the Dunes), its money with sub money (27300 / 4800).
- Boss record: q11448's Diablos 107 / 108 / 97 x his 4U ratio (HP 1.000, attack 0.967, m01021 vs m01025) -> 107 / 108
  / 97 (the nearest GU row not below), stamina 5 / 3. q11448's record byte 2 = 1 is not taken over (C: Monoblos'
  record writes 0 there, so does 11452).
- Box: q11448's hub box (4 Maps, delivery groups) WITHOUT its 4 Cool + 4 Hot Drinks (G / our choice: the Everwood is
  no hot or cold map; GU's own hub G box on stage 24, q11316, holds no drinks, C). 11452 keeps them (Dunes).
- Same as 1076 (C, 4U m01021): Everwood chain everwood_wmonoblos (quest_maps), camp start, 50 min, hunt one, horn
  subquest, spawn, 4U's small monsters, 4U's reward rows (Strong -> King Armor Sphere), text in 5 languages + zh_TW /
  zh_CN (1076's, ours, G). No gate (a hub quest, GU's way).
- Board: after q11448 (tools/board_order.py: the last Diablos quest). Multiplayer: GU's hub quest flow, the map from
  quest_maps on every machine with the mod; nothing new per frame. Not played. Dig on the Everwood (section 5) applies.

## 7. Loot (tools/items_em007_05.py, hagi_em007_05.py)

Items 3154 W.Monoblos Cortex, 3155 W.Monoblos Chine, 3156 Argent Stouthorn (C: 4U names). Monoblos Heart = Monoblos'
3047. Breaks body / horn / back -> GU Diablos conds 10 / 20 / 30 (BUI4, G tables only, C). Carves: 4U G tables (body,
tail, shiny) -> s4 field 50.

## 8. Gear

Armor Monodevil (tools/gear_em007_05.py): 4U parts 676 / 680 / 664 / 664 / 672 (+1 Gunner), models 372 / 373, template
GU Diablos X 976 / 977, defense via Monoblos' G anchor (100 -> 129, 55 -> 77), level rows with Hyper Diablos Cortex ->
W.Monoblos Cortex, Diablos Hardhorn -> Argent Stouthorn (S), skills by 4U tree name (Constitutn -> Constitution).

Weapons (tools/gear_weapons_em007_05.py, each forged from its own 4U upgrade recipe, first_upgrade):

| 4U weapon | 4U parent | GU stand-in | substitutes (G) |
|---|---|---|---|
| GS 166 Enforcer's Axe (model 115) | 165 Executioner+ (Monoblos' port) | GS 124 Quarrel Hornsword | none |
| Hammer 170 The Great Divider (113, water) | 169 Carmine Axe (not in GU) | Hammer 36 Ceanataur Head Axe (4U grandparent) | Ceanataur Terraclaw -> Ceanataur Hardclaw |
| Lance 134 Ceramic Blos Lance -> 135 White Catastrophe (98, water) | 131 Crimson Lance+ (Monoblos') | Lance 115 Diablos Lance | none; D.S.Queen Pectus+ = Desert Seltas Queen's item |
| HBG 119 Monodevilblaster (62 = Monoblos' model) | 118 Monodevilcaster+ (Monoblos') | HBG 97 Dual Threat | none |
| LS 130 White Mantis -> 131 Weiss Crescent (98, ice) | 127 Crimson Scythe (Monoblos') | LS 81 Centenarian Dagger | none |
| GL 130 Eutaxy Whitebolt (102, thunder) | 129 Lagia Burst = GU GL 22 | GL 22 Lagia Burst | I.Lagi D-Shocker -> Deathly Shocker, I.Lagi Hardhorn -> Lagia Hardhorn |
| GL 178 Sea Abyss (34, water) | 177 Diviathan Gunlance (not in GU) | GL 103 Diablos Gunlance (G: his family) | Fine G.Plesioth Fin -> Plesioth Grandfin, G.Plesioth Shard -> Hyper Plesioth Shard |

Left out: GL 205 Bamboo Dragonsbane, Bow 189 Bamboo Kaguya, DB 211 Chum Scarecrows (GU has these names, asserted);
GS 206 Frostsword (oroshi_kirin's package). Difference to 4U: no upgrade link from Monoblos' weapons (one package per
file; 4U upgrades them from his).

## 9. Open (C / S / G)

1. Dig on the Everwood (section 5): test in game; if wrong, decide together (no detour).
2. Small-monster link 12 in quest 1076 (G).
3. FORWARD 0.7 / 30 back (S).
4. HBG model 62 is Monoblos' arc: the weapon needs the monoblos package installed (G that the mod ships both).
5. Upgrades from Monoblos' weapons (4U) not made (cross-package).
6. Threat 6 in the Notes (G); etd word 24 meaning (G).
7. Palico gear with his materials not checked.
8. Oroshi Kirin's Frostsword still uses Diablos Hardhorn for Argent Stouthorn (now an item: 3156); left for the user.

## Nachtrag 5 (0.2.7, 2026-12-16, not played)
- Everwood (m37, chain m01021): stay areas = 4U's stage-13 piece mask (em102 {11, 12}; maps/4u/everwood/tools/
  routes_everwood.py hop13, unicorn over 0x68eb34): area 2 -> 3 always, stay [2, 3, 4].
- Everwood spots (tools/spots4u.py spots13, C for the points, S for the yaw): sleep area 4 = piece 11 route 3 own
  point 5; eat area 3 = piece 12 route 2 own point 4.
- Dunes routing with the class constants (tools/routes4u.py resolve).

## Nachtrag 6 (0.2.8, 2026-12-16, not played)
- Arrival: section AATO kind 5 = 4U em102's g20 s0 surfacing (as Monoblos, C); reach assert. Think group 16: not in his quests in 4U
either (4U starts it only for a frenzy state; his boss spawns have state 0, asserted); the core starts it where 4U
does (Nachtrag 9, module/frenzy.c frenzy_think).
