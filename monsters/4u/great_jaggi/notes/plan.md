# Great Jaggi: port plan and state (0.2.0, unreleased, not played)

C = read in code / data, S = strong, G = guess.

## Built (2026-12-14 night)
- IDs (allocations.toml great_jaggi): em 0x5d, registry 176, donor 70 / stand-in Great Maccao 0x55, files
  0x11180..0x111bf, items 3177..3182, notes 150, name 283, quests 235 / 745 / 10136 / 10452, BGM 0x912.
- Arc em093_00 (build_em093_arc.py): 4U model, motions, AI (stage cases mapped), effects, sound, data, carves.
- Data file: name, 6 materials + break rewards, Hunter's Notes, quest gates; zh_TW / zh_CN texts (lang/).
- Theme: 4U bgm_mid01 (bgm_em093.py; registration in code still open, see below).
- Quests (build_em093_quest.py): 235 village 2 (m00208), 745 village 7 with Gendrome (m00713), 10136 hub 1 (m10110),
  10452 hub 4 two Great Jaggi (m10415). Since 2026-12-18 (placement v2, community report: GU opens the Ancestral Steppe
  in High Rank only) 235 village 7 and 10136 / 10137 hub 4, with his 4U High Rank quests' rewards (m00713 / m10415). Supply boxes 4U's. Brute Tigrex's builder runs them; it got the opt-in subquest
  kind 'slay' (Brute + Molten outputs byte-identical after it).
- Ran on GU's Great Maccao class until 0.2.0 (now his own class em093, below).

## Built (2026-12-15 night)
- Weapons (tools/gear_weapons_em093.py, build.py steps weapons + gearw): 8 lines, 21 weapons, the lines GU lacks
  (list in its docstring): GS Rugged -> Chieftain's; SnS Deadly Knife -> + -> Natch -> Acclimated -> Rebellious; LBG
  Jaggid Fire -> Bandit Fire -> Bandit's Rage -> Merciless Rage; LS Lupine Katana; SA Barbarian Axe -> Bold -> Outcast;
  GL Jaggid Gunlance -> + -> Hurricane; DB Jaggid Shotels -> Leader's; HH Hunter's Horn+. GU names checked in all five
  languages (no clash). Natch Knife, Merciless Rage and Jaggid Gunlance+ also keep their own 4U create recipe (shared
  tools/weapons4u.py opt-in `create_too`; the other 24 ports' weapon sections byte-identical after it, C).
  Models: GS 7, SnS 4 / 51, LBG 4, SA 21, GL 5, DB 13 converted with their 4U sounds; LS 24 / HH 26 = GU's own arcs.
  SUBSTITUTES (G, rule missing-materials-substitute): Tough Bird Wyv Hide -> Velocidrome Hide+ (Acclimated Knife),
  Congalala Claw -> Congalala Claw+ (Deadly Knife, Bandit Fire), Congalala Pelt -> Congalala Pelt+ (Hurricane
  Gunlance), Kecha Pelt -> Kecha Pelt+ (Chieftain's Grt Swd), Kecha Longbone -> Kecha Leadbone (Leader's Shotels).
  A.Rathalos Carapace (Rebellious Knife) = Azure Rathalos' port item. SA phial type 5 values 14 / 16 / 20 (G, GU's
  early type-5 axes). Raw / element on GU's balance (weapons4u.gu_scale). zh_TW / zh_CN names: own translations (S).
- Area moves: tools/leave4u.py PORTS great_jaggi (Steppe 11, Sunken Hollow 31, Dunes 5): AR4U / AR4W / AR4S from his
  4U data; tools/spots4u.py ACTS em015 (sleep 1/3, eat 1/4, C) -> SP4U: Steppe area 9 sleep point 1 / eat point 2
  (prog 1: sleep point 0), Sunken Hollow area 7 sleep / area 4 eat, Dunes area 5 sleep / area 4 eat. Arc fields
  40..43: Great Maccao's files with maps 11 / 5 from his 4U data (tools/routes_native.py). leave4u opt-in
  OTHER_HEAD_NONE: under his class condition `6f 00` = 1 (uEm015 slot 51 case 0: W+0x1c9 == 1, meaning not read, S: a
  move toward the sleep area) 4U's run script names the route to another area (Steppe: to 4, Dunes: to 5); that
  branch gives no target (GU's way for it).
- Steppe 3 -> 9 / 8 -> 9 (corrected 2026-12-15, side-session audit-missing-moves.md, C): not a 4U move. 4U's
  em015 selector never picks area 9 from 3 or 8 (its start branches set 2 / 8 / 4); the one-way hops of 4U's hop
  table (emd word 14) were over-read by the tools. Weakened he goes 3 -> 4 -> 9 / 8 -> 4 -> 9 (area 3 route 2,
  area 4 route 7 / 2), as in 4U: built (AR4U). Nothing of 4U is missing there.
- Phase 3 started: module/em093.c / em093.h = class skeleton (ctor, delete, DTI, slot 125 logs the 4U handler, slot
  133 conditions 0 / 4 read, 2 / 5 return 0 with a log) and the full 4U slot 44 dispatch table (tools/disp4u.py
  emulation over every category / number, C). Not registered: package.toml keeps gu_class until the handlers exist.
- Phase 3 handlers (2026-12-15, C unless the file says S): cat 0 / 2 / 3 em093_move.c, cat 1 / 12 / 13 em093_cat1.c,
  cat 7 em093_atk.c, cat 10 / 11 em093_react.c + em093_react.inc (tools/react_jaggi.py, 4U data unchanged),
  dispatcher em093_act.c (no 4U handler -> end, cat 17 -> GU base). Slots: 129 (4U 47, incl. the pack call 2 x Jaggi
  0x1022 + 2 x Jaggia 0x1023 through GU's spawner 0x6a4d8, controlling machine only), 143 (60), 171 / 172 (78 / 79),
  4U 77 snore from 119. em_id stays 0x5d (S: 0x35 would enter GU's pack descriptor of Capcom's class).

## Built (2026-12-15 day, 0.2.0: his own class runs him)
- package.toml `code = "em093"`: module/build.py registers uEm093_00 (em093_register_class) for registry 176.
- module/em093_slots.c (C unless marked): GU 130 = 4U 48 (camera quakes on 4U motion frames 7 / 14 / 32 / 35 / 38 /
  517 / 524 / 531 / 773); GU 137 = 4U 54 (a later spawn's entry 12/1 at his 4U own points: Steppe area 4 points 2 -> 3,
  Dunes area 4 points 3 -> 15, Sunken Hollow area 4 19 -> 20, Everwood 7 -> 8, else the origin; pairs S); GU 144 = 4U
  61 (sum of the 8 part ranks % 3 == 0 or == 1; pairs S); 4U 66's mode byte at GU's move start (REC_MODE = 1 on the
  weakened move to the sleep area 9 / 7 / 5, else 0; S for the moment, the writes C); condition 2 (wall 400 ahead,
  GU 0x1835b8, attribute bits 0x10400), condition 5 (frenzy field 0x544, core frenzy.c); his battle theme (module/bgm.c
  port_bgm_register, sequence 0x912, STQR file 0x1119f). 1/14's 0x939090 = GU 0xc2660 (C).
- 4U slot 36 is not ported: event 2 places him at (926, -61, 1293) in 13/0 (a scripted event); GU has no slot for 4U 36
  (Dah'ren: GU 243's base is `bx lr`) and none of his quests has that event (S).
- Area moves in GU's language (build_em093_arc.py area_scripts, Desert Seltas' pattern): g0 s0 `61` -> `9e 00 00`, `54`
  body empty; g0 s5 patrol 0x36 / 0x4d -> 0x96 / 0x97; g0 s6 -> `94 00 00 95 00 00`; g20 s0 -> GU's `88 a0 00 00 a1
  00`. His own area-move kinds (section AATO, types kept = Maccao's walkers 2): wait g1 s81 `1/1` (S), move g1 s82 = 4U
  g2 s0 (0x5d dropped, its 0x40 reason switch -> his condition 0x40 = this+0x73f5), sleep g1 s83 `6b, 1/3`, meat g1
  s84 = 4U g1 s41 without its route switch; Maccao's kinds 11 / 18 / 19 -> s81 (not reached by him, S).
- Field 44: Maccao's records + his 4U own points as key-127 records on maps 11 (4U stage 1) / 5 (4U stage 17).
- 4U-only ops left only in scripts no GU root reaches (4U's routing g1 s6 / s32 / s33 / s42 / s53 / s55 / s63, groups
  2 / 18) and Everwood's 0x8a / 0x8b in g0 s5's stage-250 case (no quest of his there).

## Open
00. PR 89 Nachtrag 4 (0.4.1, 2026-12-15, the user's "bau alles wie in MH4U"; supersedes items 0 / 1 for the frenzy):
   - BUILT: frenzy start 1/42..45 by the core (module/frenzy.c START_ROW(0x5d, em015): pose W+0x790d, frenzy on as
     0x9482d4, MEF 1016 / 1019 / 1026 at 4U's frames, the sting 0x2fd110; tools/frenzy4u.py 0x5d: (15, 0) with the
     class reaction for overcome 10/217 / 10/225), his aura in the arc (tools/frenzy_arc.py add_aura); op 0x8c the 4U
     way (module/emc4u.c, section OP8C: his g2 s10 / g18 s2 / s3 `8c -> 11/38`). Still no quest of his is frenzied.
   - NOT BUILT, the fixed-place event (4U slot 36 kind 2): C, the caller is 4U's event / demo object 0x1a0354 (started
     at 0x19eb78 in its state machine 0x19dfb8): it walks its 8 actors (+0xac / +0xb0, 16-byte stride) and calls each
     actor's vt+0x90 with r1 = the event's byte +0x1c, the event number. So kind 2 is a 4U in-engine event (demo) number,
     not a quest record byte (item 0's S is wrong). GU has no such actor loop (no `ldrb r1, [rX, #0x1c]` + blx twin
     found) and GU's slot 243 base is `bx lr`: it needs 4U's event player and event data.
0. 2026-12-15 audit (PR 89 Nachtrag 3): build_em093_arc.py now asserts that every action 4U's em015_cmd starts on
   his maps (Steppe 11, Sunken Hollow alias 254, Dunes 5) is started by a reachable script of his table: true, none
   missing (C). Frenzy start 1/42..45 / overcome and the fixed-place event 13/0 stay logged stubs (item 1 below): none
   of his 4U quests spawns him frenzied (spawn byte, C) and no caller of 4U slot 36 with kind 2 was found (S: a quest
   record byte); a frenzy start row (module/frenzy.c START_ROW(0x5d)) would be code no quest of his reaches. Not
   built; to decide with the user if a frenzied Jaggi quest is wanted.
1. Logged stubs left (all reached only outside his four quests): frenzy actions 1/42..45 (W+0x790d pose, W+0x53a,
   0x9482d4, sound events 0x402 / 1016 / 1019, 0x2fd110) and frenzy-overcome 10/217 / 10/225 (0x937664 + sound 0x407 /
   0x408): his quests have no frenzy state; 13/0's 0x933e60 + W+0x78b3: only 4U slot 36's event starts 13/0; W+0x76e8
   (no GU field, kept in the class, nothing reads it).
2. Area moves: Sunken Hollow's area files DONE 2026-12-15 (0.3.0; maps/4u/sunken_hollow 0.4.12 [port_routes] em093_00:
   own copies from Great Maccao's GU files with his 4U stage-2 plan, areas 1 2 4 6 7, sleep 7 / eat 4, his own walk
   points in area_patrol; Gendrome's move types = Maccao's, every link's points there, C) for his quests 236 / 351;
   Everwood (4U 13) not done.
   His 4U patrol routes (emd word 19) have no GU form: GU's patrol op 0x96 (0x8a7fc) works from his map_info (this+
   0x7624, maps 11 / 5 built by routes_native) and GU's route follower, not from 4U's routes (S; which area_patrol
   records it reads, if any, not traced). Kind 1's `3f` is 4U's: GU clears this+0x73f3 at op 0x95, so the weakened-move case
   reason 6 (2/0x2b) is not taken during GU's walk (S). The sleep / eat calls of g0 s5 (g1 s14 / s41) run without
   4U's route walk to the spot (route op 0x06 = GU no-op): GU's own spot walk (spots4u) brings him there on its moves.
   Area-Move-Checklist.md: open.
3. (DONE 2026-12-15, kept for the scan) Weapons (the lines GU lacks: DB Jaggid Shotels, GL Jaggid Gunlance, SA Barbarian Axe line, GS Rugged / Chieftain's,
   LBG Jaggid Fire line, HBG Cahoe line check, LS Lupine Katana, SnS Deadly / Natch / Acclimated / Rebellious Knife).
   4U item 328 Tough Bird Wyv Hide is not in GU: needs a GU substitute in recipes (note it where used).
   Scan (C, 2026-12-14, scratch gjb/wscan.py: every 4U weapon whose create / upgrade recipe holds 4U 328..334; GU
   names checked in GU's English weapon texts, gjb/wgu.py), lines GU lacks, with their 4U parent:
     GS   21 Rugged Great Sword (create; parent 2 Iron Sword+) -> 22 Chieftain's Grt Swd (model 7)
     SnS  5 Deadly Knife -> 6 Deadly Knife+ (model 4; parent 4 Commander's Dagger = GU's); 7 Natch Knife (create) -> 8
          Acclimated Knife -> 9 Rebellious Knife (model 51)
     LBG  12 Jaggid Fire -> 13 Bandit Fire -> 14 Bandit's Rage -> 100 Merciless Rage (create too) (model 4)
     LS   34 Lupine Katana (create; parent 33 Canine Katana = GU's) (model 24)
     SA   35 Barbarian Axe (create; parent 2 Bone Axe+) -> 36 Bold Barbarian Axe -> 37 Barbarian Outcast (model 21)
     GL   36 Jaggid Gunlance (parent 35 Great Bone Gunlance) -> 37 Jaggid Gunlance+ (create) -> 38 Hurricane Gunlance
          (model 5)
     DB   25 Jaggid Shotels (create; parent 2 Matched Slicers+) -> 26 Leader's Shotels (model 13)
     HH   33 Hunter's Horn+ (create; parent 32 Hunter's Horn = GU's) (model 26)
   Rows that are other classes' rows read past a table's end (S, Molten's note on the same effect): GS 231..237, HBG
   154..156 (Cahoe / Giant Pan / Romea Crossbow), GL 209, LBG 175. Not his (another monster's line with one Great Jaggi
   part, S): Chrome Razor, Velocidrome Fang+, Arzuros Gun, Shotgun (Azure), Rouge Shooter / +, Royal Inundation, Iron
   Gospel, Canine Katana, Hunter's Bow III, War Drum (GU has it).
4. Armor: no 4U Jaggi set (user default); GU's Jaggi set stays. Comparison: notes/armor.md.
5. Questions for the user: the Harvest Tours, a 4U Jaggi armor set, em ID 0x35 vs 0x5d. Intruder-only quests DONE
   2026-12-15 (user: build them; tools/build_em093_quest.py docstring "Intruder quests"): 236 village 2 + 351 village
   3 (Sunken Hollow), 845 village 8 (Dunes, with Gendrome + Pink Rathian), 10137 hub 1 (Steppe). m00210 (deliver 4
   Sulfur Crystals) NOT built: no GU item, and the Sunken Hollow drops it (C). Open (S): Seltas in a Low Rank quest
   (GU has him only in High Rank; its carve file has a Low Rank table); 10137's Gargwa Eggs come only from the Gargwa
   (GU has no egg gathering point on the Steppe).
6. Rewards: 4U 328 Tough Bird Wyv Hide has no GU item; the quest builder gives its 10 % to the most likely item
   (Brute's rule, logged) in his quests' rows 0x1c / 0x20.
7. Small things: MEF slot-mode-2 records 1013 / 1014 / 1015 / 1018 not mapped; PSL anim 7 slot 0 MEF 1100 has no PEL
   record; action names in actions.toml empty.

## Nachtrag 5 (0.4.2, 2026-12-16, not played)
Weakened destination (C, the script): 4U em015 g0 s6 `40 CASE 1` -> `03 02 fd`, then g1 s33 `2a CASE 1` `07 CASE 2 / 3 /
8 / 9` -> `03 01 04`: on the Steppe he goes to area 4, not to his sleep area 9; from 4 `03 02 fd` stays (sleep area, stop
at the first stay area: AR4S). Section AR4R (tools/leave4u.py dests, module/area4u.c area4u_direct_c). On the Dunes
1 / 3 / 4 -> 5 = his sleep area (no change). S: that the weakened move 0x93e0ac runs this selector; G: what GU does when
the weakened move ends in area 4 (sleep there or the next weakened move): in-game test.

## Nachtrag 7 (0.4.3, 2026-12-16, not played): he leads 4U's Jaggi pack
module/em093_pack.c (12 hooks, list and evidence in its header; core module/build.py HOOKS gj_pk_*).
- C: 4U pack kind 6 (em 15 / 56 / 57, descriptor 0xf3de90 {9, 15, 1}, callbacks 0x686020 / 0x6864b4 / 0x68c5ec) =
  GU kind 3 ({9, 0x35, 1}, 0x60e20 / 0x618c8 / 0x60c10, 1:1 ports). GU's Great Jaggi (0x35) was dropped, so GU's
  Jaggi packs never had a leader. Now his ID 0x5d is the kind-3 leader at every GU site that compares the leader ID
  (leader search 0x64cdc, create 0x60ff8, large-monster test 0x655fc, rank loops 0x64314 / 0x64680) and has kind 3
  at every kind switch (0x62e24 and its inline copies 0x6347c / 0x63afc / 0x63d84 / 0x61a10). The members then get
  GU's (= 4U's) leader behaviour: his position as home (radius 1200), his target, the step byte from his state.
- C: 4U's step 5 (tired leader em 15 -> step 5, radius 500, timer 0) is missing in GU's frame: rebuilt at the step
  store 0x61fd8 (r0 == 0 = 4U's last branch). The members' AI already reads it (`3e 01 05` in em056 / em057 and in
  GU's ems034 / ems035, C).
- C: GU's leaderless member loop has an extra target test (0x61bfc..0x61c18) that 4U's loop lacks: skipped in his
  own quests only (gj_pk_free); GU quests keep GU's test.
- C: the path to the call 1/10 -> 1/12 is kept in the built arc (g0 s0 tired branch `24 00 14 09`, g6 s0 `14 09`,
  g1 s9 `00 01 0a`, same as 4U's em015, checked with the scratch tool path12.py).
- Unreachable in his quests (C): 4U's em-15 branches 0x80c8c8, 0x9172bc, 0x919bfc / 0x919cb4 all need spawn variant
  W+0x797e == 5; every boss of his 8 quests has subtype 0. 0x3926a8: 4U story-cutscene effect loader, no cutscene in
  his quests, GU has no such loader.
- BUILT (Nachtrag 9, 2026-12-16, the user's "Ja einbauen"; C): 4U's sound-call conditions 104 (0x943728: em 15 and
  action number W+0x1cb 10..13 -> 1) and 96 (0x9438c0: W+0x790d 1 or 6 -> 1 = his frenzy fake sleep 1/42; every store
  of the byte for em 15 read) used by his call table; GU's getter 0xb1d1c answered 0 for both. em093.c em093_sndvar,
  called first from Stygian's em057_01_sndvar hook (one hook per site; Stygian unchanged: other IDs fall through).
  No new sound: only 4U's choice among his own call table's branches. Not played.
- Open, not pack code: 4U 0xb41d04 (hunter side: em 10 / 15 -> 4, callers 0xb427a8 / 0xca5cbc, not traced further);
  W+0x78b8 (think-list timer, GU this+0x758c; its only writer for him is 0x933e60 in 13/0, the event stub above).
- Multiplayer (S): see em093_pack.c's header (records filled from the leader's synced fields on every machine).
- Spawn table (S): a WAITING spawn entry carries the quest's stand-in 0x55 (Great Maccao), not 0x5d; the called Jaggi
  (1/12) are small and unaffected.

## Ground set of his motion effects (2026-12-20, not played)
His step and dust records (qe006_*) drew their plain, wet and lava sets at once (C: record mask -1, no request set). Tidal Najarala's
PSL hook (em068_01_fx.c ground_set_only) now gives them 4U's set for the ground under the monster; on plain and wet
ground no dust record is left without an element (C, data).
The leaves 100..105 (qe006_050 / 053, ground word 0x20 only) now show on grass alone, as in 4U. They are pairs, one per leaf
colour, by 4U's ground bits 30 / 31 (MEF byte 0, 0x3934b8, C): em093_slots.c em093_00_b0port posts 100 / 102 / 104 on the
Steppe and the Everwood, 101 / 103 / 105 on the Sunken Hollow, none on the Dunes.

## Dust on the Sunken Hollow (2026-12-20, not played)
The own 4U dust takes 4U's soil of each area there (maps/4u/dunes_night/notes/dunes-night.md, Dust colours) and
stays as it was on every other map.

## Head break (2026-12-22, #110, tested in game)
- Report (6.1.0-pre.2, Recomp): the head never breaks, no King's Frill. Cause (C): his arc's dtbparts was Great Maccao's
  file, so GU 0x99f98 broke his head on Maccao's record (part 0, count 2, group 1 = reward cond 20), and BUI cond 20 held
  4U group 0, his capture row; group 2 (King's Frill) sat on cond 40, which nothing sets; captures (cond 10, 0x3a6bc4;
  S) gave nothing. The frill never changed: every parts state of his XFS holds the spawn look, and no code switched it.
- 4U (C): emd word 32 = part 0, count 3, group 2 (and group 8 = no reward); emd +0x88 rows: mesh group 2 hidden, 3 shown
  from part 0's count 3 on. Now: dtbparts = {0, 3, 3, 1} (build_em093_arc.py dtbparts()), BUI conds 10 = capture, 20 =
  head, the mesh swap in em093_slots.c head_break_look (logs "head broken"). The wound subquest (code 1 = GU group 1)
  answered on count 2, now 3.
- Open: the reporter's blue "?" that vanishes after about a second. S: a shiny drop's pickup point (GU 0xac0ec, icon 31),
  not the break, which spawns no item; why it vanishes is not known. A test log names each one ("item drop call").
- Not ported: 4U's break effect on joint 3 (0x944e80 posts it from the record; GU's records have no effect fields).
