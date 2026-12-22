# Blue Yian Kut-Ku: 4U em008 -> MHGU em008_01 (0x108)

Built on v3.1.1 (core 3.2.0 follows 3.1.1). One PR with Black Diablos (monsters/4u/black_diablos). Facts are read in code
or data unless marked "inferred" (strong reading, not proven) or "guess".

## Identification
- 4U em numbers (4U emName): 7 Yian Kut-Ku, 8 Blue Yian Kut-Ku.
- 4U class (tools/a4u.py by_name): no DTI uEm008; uEm007 (DTI 0x10b5f34) runs both.
- GU (registry pairs 0x1597ea4, monsterName): Yian Kut-Ku = em 8, ID 0x8, registry index 7, arc em008_00 only, class
  uEm008_00. No Blue Yian Kut-Ku anywhere.
- GU variant (tools/variants_gu.py uEm008_00): one variant read (0xd50924) with no test; GU dropped every 4U Blue test
  in the class. 0x108 (variant 1) is free (no arc, no registry pair, no port). uEm008_00 (ctor d49ee0, vtable
  0x17a1d24, code d49ee0..d56030) has the one variant read d50920 / d50924 only. Not to confuse with d57eec, which is
  Gypceros' (uEm009_00, ctor d56030, vtable 0x17a36a8: its 1/37 for Purple Gypceros). GU's Konchu twin 0x111580c tests
  the linked Kut-Ku's variant byte (below).
- 4U species tests (tools/xref.py 4u em 8 / em 7): `em == 8` at 0x6f26dc (fn 0x6f2660) and four times in fn 0x88e310
  (0x88e6e8 / 0x88e970 / 0x88eb24 / 0x88ee58); `em == 7` at 0x6dde90 / 0x6ddec8 (fn 0x6ddbec), 0x6f0190 (fn 0x6f0090),
  0x6f0334 (fn 0x6f0234) and the shared 0x392c48. Each is resolved in the next section.

## 4U differences and GU's class
Tools: `tools/xref.py 4u em 8` / `em 7` (the species tests), `tools/dis4u.py -f ADDR` (each one), `tools/xref.py 4u
calls FN` and a uEm vtable scan (a4u.vtables with zero slots allowed) for the class of a caller, `tools/xref.py gu
calls 0x9cf7c` (GU's eating cost), and the class's slot-125 dispatch for the twins.
- 0x6f26dc (fn 0x6f2660, an attack with motion window 94..114): `em == 8` -> turn at the target with offset 54614 (-60
  degrees) via 0x934ac8, em 7 with 0. GU's twin d50800 keeps it: its one variant read d50924 picks 0xd556 for variant
  1. Nothing to do.
- 0x6f0190 / 0x6f0334 (fns 0x6f0090 / 0x6f0234, two eating actions: motions 104 / 105 / 106, step byte W+0x144): step
  2 calls 0x93bac0(this, 1, cost) every frame, 45 for em 7, 30 for him. Yian Kut-Ku's GU twins: 4U 1/18 0x6f4108 ->
  0x6f0090 and 1/21 0x6f4118 -> 0x6f0234 = GU 1/18 d4aa9c and 1/21 d4abfc (slot 125 d52f50 -> category 1 d4b040,
  table d4b068; motions 0x68 / 0x6a / 0x69). They call 0x9cf7c(this, 1), which reads the cost from the
  species-shared record [this+0x75f0]+196 (Black Gravios' em005_01_fx.c). Ported: module/em008_01.c hooks before /
  after each call (d4ab08 / d4ab14 and d4ac68 / d4ac74, the only 0x9cf7c calls in uEm008_00's range) put 30.0 in for
  his calls only; log "bkport: eat cost". Pitfall: d5764c / d578b0 have the same motions and step layout but are
  Gypceros' (uEm009_00) eating actions; neighbouring classes sit back to back, so twins must be found through the
  class's slot-125 dispatch, not by motion numbers.
- 0x6dde90 / 0x6ddec8 (fn 0x6ddbec): `cmp em, #7` is the bound of a jump table over ems 0..6; 7 and 8 both take the
  default. No difference.
- 0x88e6e8 / 0x88e970 / 0x88eb24 / 0x88ee58 (fn 0x88e310 = Konchu action 7/53, 4U uEm073): a Yian Kut-Ku's motion-552
  throw (actions 7/77 / 88 / 89 / 92 / 96 / 98, follow-ups 7/84 / 90 / 93; 0x6f1f28 spawns Konchu at frame 30,
  0x6f2660 releases at frame 116) holds a Konchu at its joint 4 and throws it. The link is the Konchu's slot 39
  0x88c7d0 (W+0x34 = the Kut-Ku, DTI uEm007; W+0x38 bit 4 = the second Konchu). The throw is in both species' AI (the
  same em007_cmd scripts g1 s71 / s80 / s81). Only the flight is Blue's: slower start (16 / 1.3 = 12.3 for the first),
  no homing, a turn of 1.6 -> 3.1 degrees per frame for 170 / 180 frames (tables 0xe0da3c..), end at timer 0. GU keeps
  it: GU's Konchu uEms045_00 (0x102d) twin 0x111580c tests the linked Kut-Ku's variant byte ([work+0x40]+0xb5f5 == 1)
  at 0x1115b10 / 0x1115c6c / 0x1116164 / 0x111628c with 4U's values (tables at 0x1597cec byte-equal). `xref gu em 8`
  cannot see variant tests. The Blue port (variant 1 on GU's uEm008_00) takes them: no port needed. GU lacks only
  4U's rank-6 path (quest byte +0x8b >= 6), which m00707 (rank 2) never uses. Found via dispatcher decode, vtable slot
  39, DTI literal, GOT refs of the uEm008_00 DTI in GU -> uEms045_00 slot 118 -> 0x111580c.
- 0x392c48 (shared fn 0x392508(holder, owner, kind, case)): the per-actor loader of 4U story-cutscene motion-effect
  files (rMhMotionEffect, DTI 0x10a0230). r3 = the cutscene number (65-case table 0x392538), kind 1 = hunter (uWeapon
  slot 35 0xb68e10), 2 = monster (uEnemy slot 35 0x94e6c0); the literal 0x3932bc points at a static table of 112 paths
  effect\mef\event\dNNNN\... (0xef8e14). Case 31 (em 7) loads d1302_em007, the cutscene of 4U quest 1251 "Research:
  Yian Kut-Ku"; case 52 (em 99, Black Diablos' plan) loads d1308_em099 (quest 1024). The cutscene player casts a
  monster only when its em equals the cast list's (0x19e470..); no 4U cutscene casts em 8 or em 100, and 0x392508
  compares 57 em constants, none 8 or 100. GU has no 4U-style cutscene effect loader (no rMhMotionEffect class; its
  arc/ev arcs hold nothing of em 7 / 8). No deviation: the subspecies never had these effects. Found via jump table
  decode, path table, vtable slot 35 owners, the cutscene descriptor table 0xfb5f40 and its cast lists.
- GU's class otherwise holds his Blue support: the 4U AI table's variant branches (op 0x92 else bodies = 4U em 8),
  bank-4 motions 0x4NN in code (d500d8 plays 0x467 / 0x46a, slot 130 d53640). The arc brings his own bank 4 (field
  8), PSL4 (field 22) and PEL u merge (field 17).
- Action log: em008_01_act (log only, at slot 125 d52f50's entry) writes each new action with its AI script, as Black
  Diablos' "bdport" lines.

## G rank
Tools: uEm008_00's code range from tools/gu_enemy.py classes (ctor / vtable), a scan of it for the variant / ID fields
and the rank getter 0x3a8d68, the 4U uEm007 rank calls (tools/xref.py 4u calls 0x69ae70, bounded by the uEm007 /
uEm009 vtables), the AI tables (GU em008_00_cmdtbl against 4U em007_cmd, op 0x92 variant / op 0x6a rank switches).
- Rank values: GU 0x3a8d68 returns 5 at G, 3 at High Rank, 1 hub Low, 0 village Low; 4U 0x69ae70 = quest byte +0x8b:
  caravan HR 2, guild HR 3, G 5 (6 only in m01028 / m11037).
- Machine code: uEm008_00's G paths d4f36c / d4ffe0 equal 4U 0x6f0e94 / 0x6f1a48 (his two tracking attacks turn 655
  per frame at G, 218 below, no species test); slot 132 d53efc (break look by the G break count) has no variant test.
  Nothing to port. 4U Konchu's rank >= 6 path is never reached by a G quest (rank 5).
- AI table: at G, GU's shared table sends him from g0 s2 (variant else) through the rank switch to g0 s16, his 4U G
  selector (variant 0 / Kut-Ku: s15). GU never ran s16 (no Blue in GU), but it is byte-equal to 4U em007_cmd's and
  starts no action outside his High Rank set (62 actions), so nothing to patch; his G attack mix and weights differ
  from High Rank's s21, as in 4U. Open: what op 0x29 case 100 tests (it sends him to s20 at any rank; s20 = 4U's);
  GU's per-rank dttune / dtbase blocks at G (GU's own G Kut-Ku uses them too).
- Verified in game (11255, 91 actions, each checked against its script's variant-1 body in GU em008_00_cmdtbl and the
  em-8 body in 4U em008's table): 57 come from scripts byte-equal to 4U's (g0 s16 his G selector, g1 s1..s74); idle
  and area travel are GU's appended scripts g1 s84 / s85 / s88..s90 (engine travel, as every port); 10/7 flinch, 11/0
  death and the 7/81 / 7/99 follow-ups start outside the AI. One GU edit in a script he runs: g1 s17 (op-0x80 else
  branch, rank case 4 = G) picks 7/18 instead of 7/34 when op-0x16 condition 22 is 2 (GU's change to Kut-Ku's
  script, no variant test; 4U always 7/34). Only at G, i.e. only in the addition 11255. Left as is.
- Not yet verified in game: the eating cost (log "bkport: eat cost .. -> 30" in 737 / 10450 once he eats); the faster
  tracking turns at G.

## 4U quests
Every spawn list and the intruder list of quest00 / 01.arc:

| 4U | board | stage | monsters | intruders | GU |
|---|---|---|---|---|---|
| m00707 "Singin' the Blues" | caravan 7 (High Rank) | 1 Ancestral Steppe | Blue Yian Kut-Ku | Kecha Wacha 78 %, Deviljho (em42) 20 %, Deviljho (em43) 2 % (30 %, from minute 5, first 10 %) | village 737 |

- His only 4U quest file entry outside the Arena (quest00 / 01.arc: m00707, Research m01251 and Arena m20001 hold em 7
  / 8; the 4U DLC event quests are not checked, no extdata dump): no guild quest, no G-rank quest. In 4U his G
  materials come from the Everwood, which the port leaves out.
- Additions not in 4U (decision): a hub copy 10450 and a hub G2 quest 11255 (below).
- GU map: 4U's Ancestral Steppe = GU stage 11 (GU q721 / q11117 "Harvest Tour: Ancestral Steppe" on stage 11).
- Rank: village 7, where GU's own High Rank Yian Kut-Ku hunt q706 "Kut-Ku Misunderstood" sits (GU's village Kut-Ku
  quests 704 / 706 / 721 / 728 / 735 are star 7 tier 3). Free village-7 IDs: 731, 737..775; 737 taken.
- Intruders: Kecha Wacha and Deviljho are GU monsters in a village quest, so 737 gets a gate (Sunken Hollow's rule,
  tools/quest_gates.py: each GU monster's cutscene seen, or slain / captured once where it has none). 4U em43 is the
  second 'Deviljho' entry (which GU ID it is: to check).
- Board icon (+0xE8): 8 = cell 7. Stat rows (+0x34): 28 / 46 / 105; the intruder blocks 25 / 46 / 101 and 34 / 60 /
  108.

### Quest 737 (build_em008_01_quest.py)
- Template q707 (village 7 star, Ancestral Steppe, intruder slots); his record = q706's Yian Kut-Ku (28 / 34 / 13: 4U's
  row 28 is every 4U caravan 7-star one-boss hunt of the star's own monster, GU's village 7-star one-boss hunts are all
  28 / 34 / 13); intruders Kecha Wacha = q706 slot 2 (GU's village 7-star intruder rows 23 / 35 / 13), Deviljho and
  Savage Deviljho = q622 slot 4 (29 / 72 / 53, GU's only village High Rank Deviljho intruder below 10 star).
- Intruders +0xCC 1e 05 0a 00 00 00 4e 14 02 (4U 30 %, minute 5, first 10 %; weights 78 / 20 / 2).
- Subquest wound his head = GU type 8 code 1 (GU q318 / q10659 / q11243 "Wound Yian Kut-Ku's head"); sub money q703.
- Gate (QGAT): Kecha Wacha (registry 53) and Deviljho (34) slain or captured once; Savage Deviljho (35) left out of the
  gate (GU has him at High Rank only as a rare hub 6-star intruder). Yian Kut-Ku's own demo (5, village q304) is not a
  condition: Blue is no GU monster (and by village 7 that demo is long seen).
- Size-table byte (record byte 9) = 3, as GU's every village High Rank Kut-Ku record (species_bytes by board family
  and rank tier; 4 is the hub High Rank value).

### Quest 10450 (hub 4 copy; addition)
4U has no multiplayer quest of his; Monoblos' hub copies are the precedent. m00707 on the board of GU's own High Rank
Kut-Ku hub hunt q10409 (template, box, delivery groups); rows his 33 / 40 / 34 (q10409), Kecha Wacha 26 / 40 / 31
(q10401), Deviljho and Savage Deviljho 40 / 72 / 56 (q10409; a guess for Savage: GU has no hub 4 Savage Deviljho); sub
money q10411 (1200 / 120 / 10); no gate (hub). ID 10450: free (no file, no quest_group entry).

### Quest 11255 (hub G2; addition, no 4U quest)
- Reason: his G gear needs his G materials, which 4U gives only in the Everwood (left out). The addition is marked in
  this note, the builder / allocations comments, Changes.md, issue and PR.
- ID 11255: the lowest free hub G2 ID (11201..11250 GU's, 11251..11254 unshipped Sunken Hollow / Berserk work; no
  file, no quest_group entry, not in the catalog).
- m00707's text, map, time, intruders (weights, chance, timing) and subquest; template q11243 "Revenge from the Skies"
  (GU's only G2 Kut-Ku hunt, Ancestral Steppe). It is a Hyper quest: a deviation from the "no Hyper template" rule,
  but every Hyper byte is rewritten, its questData otherwise equals q11226's, and its money is GU's lowest non-Hyper G2
  level apart from HRP 540 against 530.
- Rows: his 67 / 86 / 85 (q11226 slot 0, GU's G2 one-target row), Kecha Wacha 56 / 86 / 85 (q11226), Deviljho 68 /
  103 / 91 (q11224), Savage Deviljho 70 / 105 / 92 (q11307, G3: GU has no G1 / G2 Savage Deviljho, a deviation as in
  10450); bytes 9 / 10 5 / 3, 37 / 3, 38 / 3, 39 / 3. Box q11243's (4 Maps, First-aid Med+). Sub money q11202 (3000 /
  300 / 50, non-Hyper G2, stage 22).
- Rewards, constructed (no 4U source): row A = m00707's row A with each High Rank item in its 4U G form (Cortex 30 %
  including the dropped Fellwing's 10 %, Shard 16, Screamer Sac x3 15, Monster Slogbone 13, Splendid Beak 8,
  Conflagrant Sac 18); row B = 4U's shared G Ancestral Steppe row (m01020; Eltalite, Hard / Heavy Armor Spheres,
  charms, bugs, honey). Only items of 4U's G tables. There is no 4U High -> G pattern to follow: 28 of 38 4U species
  change row A's shape between High Rank and G. Alternative: GU's own G Kut-Ku row rem_130080 with his items (brings
  GU-only Monster Toughbone and Kut-Ku Weave).
- Board: after q11243 (board_order: the last Kut-Ku quest; inside GU's Hyper block at the end of the G2 board; a
  board_after override, e.g. after 11214, is an alternative). Carves / breaks: rank byte 4 -> hagi s4 / BUI4.

## Materials, carves, breaks
- His own (GU has none): 4U 376 Blue Kut-Ku Scale+, 377 Blue Kut-Ku Carapace (rarity 6, High Rank), 1290 Blue Kut-Ku
  Shard, 1291 Blue Kut-Ku Cortex (rarity 8, G rank). Allocated as 3066..3069. Built by the items step (TBLA / TXTA /
  BUI2 / BUI4); Chinese names / texts itemData.6132..6139 (青怪鳥的上鱗 / 堅殼 / 厚鱗 / 重殼, GU's Kut-Ku names with
  青; proposals).
- 4U carves High: body Kut-Ku Webbing 10, Carapace 25, Scale+ 50, Giant Beak 10, Splendid Beak 5; shiny Wyvern Tear
  37, Large Wyvern Tear 37, Scale+ 16, Kut-Ku Auricle 10. G tables exist too (Kut-Ku Fellwing: no GU item); no 4U quest
  of his is G rank. The added hub G2 quest 11255 gives them (its G rank byte picks hagi s4 / BUI4, his 4U G tables).
- Breaks (rank 2): group 0 general, 1 frenzy, 2 ears (Kut-Ku Ear 50, Auricle 25, Scale+ x3 25), 3 tail?, 4 frenzy;
  groups 5..7 of the lookup are Gypceros' rows (the family table). To map onto GU Yian Kut-Ku's own bui record.

## Gear
- 4U recipes: armor "Kut-Ku U" (High Rank: Helm U 196, Mail U 197, Vambraces U 192, Tassets U 191, Greaves U 193;
  Gunner = ID + 1) and "Kut-Ku Z" (G rank, his G materials). Kirin S / X, Basarios Z and Guild Knight / Maiden's
  gloves use one of his materials each (not his sets). Weapons: Bow Blue Kut-Ku Stave I..IV (60, 61, 145, 146; III /
  IV are G), DB Dual Kut-Ku (107); others use one of his materials in another line (Qurupeco, Garuga, Basarios lines).
- Built High Rank: armor Kut-Ku U (gear_em008_01.py), 7 weapons (gear_weapons_em008_01.py). Dual Kut-Ku is model 9 =
  GU's Kut-Ku Pair model (GU kept 4U's numbers): GU's arcs, nothing converted. Name clash: GU's Kut-Ku Pair is named
  "Dual Kut-Ku" at its later levels (weapon11MsgData 290; check_names compares every level name, 6 i + 0 / 2 / 4), so
  his carries " (4U)" (LABEL_4U; Chinese 雙刃怪鳥（4U） / 怪鸟双刃（4U）).
- Built G (addition, crafted from his G materials, which only 11255 gives; 4U: the Everwood): Kut-Ku Z (4U 718 / 722 /
  706 / 706 / 714, Gunner + 1, rarity 8, models 446 / 447; GU template Kut-Ku X 809 / 810, defense anchor 4U Kut-Ku X
  716 / 717 -> 76 -> 105, 41 -> 63; series 1323 / 1324) and the G ends of his lines: Hammer 186 Mysterious Jaw, LBG
  122 Kut-Ku Barrage+, Bow 145 / 146 Blue Kut-Ku Stave III / IV (models of their lines; GU IDs Hammer 153, LBG 124,
  Bow 129 / 130).
- Substitutes in Kut-Ku Z (GU's own choices in its Kut-Ku X port): Kut-Ku Fellwing -> Kut-Ku Weave, Velocidrome
  Hardclaw -> Maccao Shard (the kind match would be Velocidrome Talon: for review).
- Stave III's own 4U create recipe: a create row of the palico package's forge4u entry (shared/4u/palico/tools/
  forge_4u.py, 2026-12-14; weapons4u forges a line at its first weapon only, so it was a deviation until then).
- Chinese: proposals (GU has none of these names): 怪鳥Z頭盔.. (護裙 for Tassets as GU, Kut-Ku U's 腰甲 changed to 護裙
  too), 神秘之顎, 怪鳥連擊改, 青怪鳥幣弓III / IV.
- Helm XFS: each helm takes its template model's XFS (build.py XFS_FROM). With GU 354's XFS (male face flags 0x01ff),
  Kut-Ku Helm Z hid the face. Hair per style: to check in game.
- Left out: the other monsters' G weapons with one of his G parts (SnS 198 Master Odyssey, SA 137 Qurupexspander+, HH
  134 Pox Shamisen, HH 138 Heavy Facemelter) and armor (Basarios Helm / Cap Z, Kirin Longarms / Gloves X).
- Palico gear (4U Ot*Name): none named after him (4U's F Kut-Ku Mask / Cutter and their S forms, Kut-Ku Cackle are
  Yian Kut-Ku's), at any rank. Whether a 4U Palico recipe uses his materials is not checked (no 4U Palico recipe
  reader).
- Music (the 4U RomFS bgm_em*.mca): no bgm_em007 / em008, no theme of his own.
- Board / map icon: icon_4u 8 (allocations.toml); 7 showed Yian Kut-Ku's.

## MHGU level
Found by byte diffs of GU em008_00, the dt_convert outputs of 4U em007 / em008 and the port's arc (labelled by GU's
loader map, tools/gu_schema.py), then a raw diff of the 4U etd files until every differing byte was explained.
- Already right: HP 4000 (GU kept 4U Kut-Ku's 3800), hitzones (his 4U rows, GU's retuned row 7), part table, poison /
  sleep / para / KO (his 4U, GU kept Kut-Ku's), exhaust / mount / blast, rage block, attack power (GU's attackdata:
  4U em008's equals em007's), quest rows (737 = q706's, 10450 = q10409's).
- Fixed in build_em008_01_arc.py unconverted_blocks (blocks dt_convert leaves as GU's, so dt_merge saw no
  difference): etd word 16 = dttune +0x1e0 tired time 3600 -> his 3000 (GU kept Kut-Ku's; GU 0xbd1ec, role inferred);
  word 26 = +0x340 trap times (4 kinds x normal / enraged / tired, GU 0xc0654) -> his 720 / 600 / 1200, 1200 / 900 /
  1500, 600 / 480 / 720, 300 x 3; word 24 = +0x326 -> 96 00 14 19 14 19 11 14 0f 14 0f 14 (his bytes where GU kept
  Kut-Ku's, GU's retune x his / Kut-Ku's elsewhere; role a guess).
- Open, not balance: etd word 32 (-5 -> 0, a sub-block 116 -> 108) has no GU counterpart found.

## Look on GU's model (0.2.3)
- 4U em008's 13 meshes equal em007's (positions, UVs); em008's MRL animations equal em007's (white and a (0.63, 0.58,
  0.82) tint per material; GU em008_00's MRL has none). GU em008_00's model kept 4U's UV layout at 4x (median UV error
  < 6e-4 on every textured mesh; uv offsets d877801b 16, 64593025 20, b3921020 20; edge formats 0cb68015 / db7da014
  skipped).
- Built as Black Diablos (tools/recolour_gu.py): GU em008_00's MOD / MRL / XFS / NM / BM+A under em008_01 paths in GU's
  entry order; the albedo = his own 4U em008_01_BM (TORN_EAR fix first) carried per triangle (5792 twins, 88 nearest;
  134 places with two twins = intact / torn ears: the twin with UVs nearest GU's own) x GU's luminance detail. His
  pattern is all 4U's; only fine light / dark detail is GU Kut-Ku's. Torn-ear bar after the build: tan (= intact ear).
- Torn ear: 4U's own texture shows it red; it is recoloured (TORN_EAR in build_em008_01_arc.py, design decision,
  deviation).
- Lost (inferred): his 4U material animations (GU dropped Kut-Ku's too), the frenzy look (groups 50 / 51, hidden
  anyway). Deviation from his 4U textures by design decision.

## Bank-4 attacks (0.2.5)
Reported in game (11255): 7/70 (motions 0x465 -> 0x466 -> 0x467, the beak in the ground; 7/71 plays 0x467..0x469) had
no sound, white effects, no smoke.
- Sound: GU em008_00's sound call (manifest field 12, 137 records) has no bank-4 record; 4U's (em007's, 146) has 4000
  and 4101..4107. His own sound call sound\call\em\em008_01 (file ID 0x10d0c) = GU's records + 4U's bank-4 ones
  (build_em008_01_arc.py sound_call): every request they name is in GU's request file with 4U's entry; record +6 = the
  motion's last frame, GU's rule (120 of 120).
- White: em008_000 (3001, 0x467 frame 6) draws two grey rock-chunk models (qe001_000 aaaaaa, qe000_001 9e9e9e), which
  GU washes out to near white (issue #6): hidden (hide_grey_models 'chunks', as every other port). Its smoke and
  qe006_000's (3000, 0x466 frame 3) stay 4U's at 1x (soil files: Desert Seltas' DUST_1X rule).
- Not verified in game. If the smoke still does not show: his em008_000 at 4U's x2 (Intensity 1).

## 2026-12-14 supply box as in 4U (0.2.9)
All three quests take 4U m00707's box (quest4u.box_4u: start box + deliveries by 4U's trigger records, questData
+0x58..+0x63); the hub quests 10450 / 11255 no longer take GU's q10409 / q11243 boxes. m00707 is a caravan quest,
so the hub copies now carry its one-hunter box (one Map, 4U's counts). Torch has no GU item: left out (logged).

## Open questions (for the issue / PR)
- Name entry: 222 (the last dummy) went to Black Diablos; proposal: entry 249, empty in every language (second-list
  twin of the nameless registry 133); tools/alloc.py NAME_EMPTY, tools/portdata.py name_section and module/items.c
  accept it.
- The additions 10450 / 11255 and his G gear: acceptance pending review. Also open: reward row A of 11255 (constructed
  vs GU's rem_130080), the Hardclaw substitute, the board place of 11255.

## Ground set of his motion effects (2026-12-20, not played)
Record 3000 (qe006_000; 3001 / 3002 em008_000: plain and wet sets) drew their plain, wet and lava sets at once (C: record mask -1, no request set). Tidal Najarala's
PSL hook (em068_01_fx.c ground_set_only) now gives them 4U's set for the ground under the monster; on plain and wet
ground none is left without an element (C, data).
