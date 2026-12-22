# Everwood (4U stage 13, m13) for MHGU

Marks: **C** = read in 4U / GU code or data (address or file given), **S** = strong guess, **G** = guess.
How each fact was found is given with it, so the next port can skip the search. 4U addresses are 4U v1.1
(`dump/4u/exefs_v11/mem.bin`, flat from 0x100000; `tools/dis4u.py ADDR N`).

## 1. What Everwood is in 4U

- 13 area pieces: `loc/data/m13a00.arc` (camp) .. `m13a12.arc` (models, set schedulers, filters `-f` / `-f01..f03`,
  area sounds); their collision in `data/m13a01qr.arc` .. `m13a12qr.arc` (g00 / w00 / shells / cam; a09 / a10 no
  shells), the camp's in `loc/data/m13.arc`; the area info SIS of all 13 pieces, the gathering sets and item lists
  in `m13.arc` (C: `tools/arcpack.py` listing).
- No fixed map: each quest strings pieces into a chain after the camp, so one piece is area 2 in one quest and area 4
  in another (C, below). Pieces 1..7, 11, 12 have gates 1..8 (SIS exits and arrivals with target 253 = "set at run
  time"), pieces 8 and 10 gates 2 / 4 / 6 / 8, piece 9 one gate (C: SIS dump of the 13 `-info` files).
- Gathering sets: `m13d_A` .. `_H`, `_X`, `_tuto1`, `_tuto2` (IPS + IPL each), each IPS with 13 per-piece tables
  (positions in the piece's own coordinates; piece 9 has no point) (C: `stage4u2gu.ips_sections`).

## 2. How a quest picks its chain (C)

- Quest start 0x69b6f0: the switch at 0x69b80c / 0x69b9a0 picks a 0x107-B record for each fixed stage-13 quest from
  the literal pool 0x69c40c .. 0x69c44c (1350 -> 0xfc82d8, 1550 -> 0xfc83e0, 1650 -> 0xfc84e8, 714 -> 0xfc85f0,
  906 -> 0xfc86f8, 1001 -> 0xfc8800, 1010 -> 0xfc8908, 1015 -> 0xfc8a10, 1021 -> 0xfc8b18, 1024 -> 0xfc8c20,
  1250 -> 0xfc7fc0, 1251 -> 0xfc80c8, 1450 -> 0xfc81d0). 45000 (Expedition) calls 0xc1e46c (object [0xfcf7ec],
  rank 0 / 1 / 2) instead: generated, not traced (open, section 8).
- Record +0xF3 (copied to session +0xE1CF) = the chain: up to 5 entries {kind, piece, gate in, gate out}. 0x6c2130
  builds the area list: entry 0 = camp {0, 0, 0xff, 1}, entries 1..5 from the record; kind 2 = last area, kind 1 =
  then piece 9 (next entry {0, 9, 1, 0xff}).
- Area -> piece: 0x69dbf0 (on stage 13: area 0 -> 0, area k -> piece of entry k, a kind-1 area -> 9). The monsters'
  per-area emd data on stage 13 are keyed by piece through it (0x68d85c stay timers, 0x68ef40 routes).
- Gathering set: record byte 1 = index into the suffix table 0xfb8a48 (_A _B _C _C _D _E _F _F _G _G _H _X _tuto1
  _tuto2); chooser 0x6b589c: the record's byte when 0x6ac550(session, -1) is true (it is for all 13 fixed quests) or
  session+0xAD64 bit 30; else (guild bit 16) by the level at session+0xE1F2 (<= 20 A, 30 B, 50 / 65 C, 75 D, 85 E,
  100 / 115 F, 125 / 135 G, else H); else A.
- Arrival point (0x6c4000, 0x6c2054 -> 0x2efaa8): moving forward (area k -> k + 1) uses entry k's gate out, the
  arrival in the new area its gate in (SIS record +0x10 variant = gate, +0x11 area 253 or the area).

### The 13 chains (C, `build_everwood.py chains` prints them from the records; CHAINS asserted against 4U)

| 4U quest | set | area 1 | area 2 | area 3 | area 4 | area 5 |
|---|---|---|---|---|---|---|
| m00714 Velocidrome x2 | C | 2 (2/3) | 12 (2/8) | 6 (8/2) | last 11 (3/1) | |
| m00906 Yian Garuga (+ Seregios intruder) | C | 11 (8/1) | 3 (5/1) | 12 (5/7) | last 5 (7/6) | |
| m01001 Apex Seregios | C | 4 (8/6) | 12 (6/1) | 2 (6/4) | last 11 (5/8) | |
| m01010 | C | 7 (4/6) | 2 (2/8) | 4 (7/2) | last 5 (1/6) | |
| m01015 | X | 8 (4/8) | 6 (5/7) | 11 (7/2) | last 4 (5/1) | |
| m01021 White Monoblos "The Silvery Spear" | X | 4 (4/8) | 11 (5/1) | 12 (8/5) | last 11 (8/1) | |
| m01024 Diablos | X | 11 (1/6) | 7 (3/7) | 12 (8/1) | last 8 (2/6) | |
| m01250 Velocidrome | tuto1 | 1 (1/6) | 6 (1/8) | 4 (2/4) | 5 (1/4), then 9 | |
| m01251 Yian Kut-Ku | tuto2 | 1 (4/1) | 4 (2/7) | 2 (1/8) | 5 (3/8) | 10 (6/4), then 9 |
| m01350 Basarios | A | 6 (1/8) | 3 (6/1) | 1 (5/1) | last 5 (5/7) | |
| m01450 Gore Magala | A | 6 (8/3) | 4 (6/7), then 9 | | | |
| m01550 Yian Garuga | A | 4 (2/8) | 3 (6/1) | 6 (1/8) | last 5 (5/7) | |
| m01650 Kirin | A | 5 (1/5) | 2 (1/8) | 4 (2/8) | last 3 (2/5) | |

(piece (gate in / gate out)). White Monoblos is not ported: m01021 is recorded here only (chain above, set
`m13d_X`, boss em102 in area 2, caravan quest; C from its record and quest00/01.arc).

## 3. Gate walls (C for the logic, S for the model)

0x6582d8(obj, area): from the chain entry's gate in / out: side = byte table 0xfbf00a [0,0,1,1,2,2,3,3][gate - 1];
r7 = gate bits (gate in; gate out unless the entry is kind 2), r6 = side bits (+ bit 1 when gate out's side differs
from gate in's). All ids 51..99 off, then on: 51 + side per r6 bit; 61 (side 0, r6 bit 1 clear), 62 / 63 / 64
(side 1, r6 bits 0 / 2 / 3 clear), 65 / 66 (sides 2 / 3, r6 bit 1 clear); per gate g: 91 + g - 1 if used, else
81 + g - 1. 0x6c675c switches the area's collision objects (+0x458 / +0x554, 0x177c5c) by id: the w00 parts 81..88 lie
across the gates' exits (C: part bboxes vs the SIS exits). The model mesh groups carry the same ids (C: groups
51..64, 81..88, a11 91..98, a12 40) and are taken to follow the parts (S). `build_everwood.gate_hidden` does both.

## 4. Area moves (Seregios / Apex Seregios, class uEm088)

- 4U's stage-13 hop table is built at run time: 0x68cbc4 returns the table at 0x1004b5c on stage 13, rows 1..5 =
  |a - b| (a straight line) (C). Neither em088 nor em122 has stage-13 hop rows, stay list, no-take-off ledges or route
  rows (emd words 14 / 15 / 16 / 18 / 19: no stage-13 entry, C); word 17 (stay timers) keyed by piece: pieces 2 / 3 /
  4 / 6 / 11 / 12 (C, `routes_seltas.emd_stage`), em122 = em088.
- Next area: em_cmd g0 s24 `2a CASE 13`: 50 % `03 02 06`, 50 % `03 02 01`, each followed by `49` (next = 0xff) ->
  the other (C). Op 03 kind 2 (0x9361e4 -> 0x93629c): next hop 0x947658; on stage 13 the loop stops after one hop
  (0x92b22c returns 1) and next == area gives 0xff (C). So one hop forward or back; area 1 always forward; the last
  area always back (S: a hop toward 6 from the chain's last area finds no area).
- Sleep / eat: uEm088 slot 66 (0x8b53fc) on stage 13 reads the quest record's monster entry (+0xD0, 7 B per monster,
  0x6b3c08): byte 1 = sleep (0x94c21c), byte 0 = eat (0x94865c) (C); m01001: eat area 1, sleep area 2 (S: area
  numbers, as the other stages' constants passed to the same calls).
- Built: package.toml [routes] em077_00 / [port_routes] em077_03 (`tools/routes_everwood.py`); [stage] links = the
  chain; no 4U own exit / entry points on stage 13 (no AR4U entries needed, C: no word 18 / 19 rows). No GU-way gap:
  every 4U hop is a link with an exit (no detour).
- Correction (2026-12-15, core 5.1.0 part 20, not played): stage 13 keeps its points and routes OUTSIDE the emd, in
  global per-piece tables (C): routes 0x1004b88, own points 0x1004b78 / 0x1004c38, filled by the initializer 0xd3dcbc
  (emulated by tools/leave4u.py st13_memory), step scripts group 18, route end 0x9302fc (entry 7 -> own point 7 of the
  next piece, facing 0xffec04[piece]; entry 255 -> own point v = the quest record's +0xD0 byte [area + 1], facing
  0xffec1e[piece * 4 + v]). tools/leave4u.py records13 builds AR4U / AR4W / AR4S from them for the three Everwood
  maps: Oroshi Kirin (m36: bush routes), White Monoblos (m37: walk to own point 1, no dig), Apex Seregios (m35: its
  leave has no route, it takes off in place, also when weakened). Seregios on m35 (this section) has no stage-13
  leave route either, so nothing changes for him. Spots on stage 13 (in-area routes 2..5) are not read yet (S).

## 5. What was built (0.1.0)

- GU host: stage 24, the Ruined Pinnacle (10 areas), folder m35. GU areas 0..4 = camp + m01001's pieces 4, 12, 2, 11
  (4U's own numbering in that quest); 5..9 keep GU's files, no exit leads there (S: unreachable).
- Gathering: `m13d_C` points of those pieces in chain order, its item lists for Low / High / G in GU items
  (`tools/items_everwood.py`: 6 nectars / crystal / abrasives -> the GU item of the same icon and colour, nearest
  rarity and price, C from both item tables; Cathangea x3, relics, Torch, Spalls dropped: GU has no such system, G).
  Three lists hold only dropped items (the camp's Torch list 16, the Cathangea lists 17 / sec 1 list 8, C from
  m13d_C): they stay as empty lists (indices kept) and their points are left out, so the camp has 1 point instead of
  4U's 3 (build log: dropped (area, list) [(0, 8), (0, 16)]).
- `monsters/4u/apex/package.toml` requires everwood (tools/alloc.py: every map must be required by a monster or bundle).
- Environment: 4U lights / fog of each piece's `-f` (GU structure); 4U's -col / -e0N effect schedulers not shipped
  (GU has no "Effect" controller, the earlier maps' rule); no new effect added.
- KowareObj: WRONG in 0.1.0 .. 0.1.2 ("none in this chain, table A lists piece 8 only"): 4U's state table A for
  stage 13 (0xfcf4c4[13] -> 0xfcf460) lists (8, 1..8), (11, 1..7), (12, 1), then 16 empty rows (C). Their collision
  parts shipped without a model (invisible rocks); fixed in 0.1.3 below.

### 0.1.3 (2026-12-14 night, everwood + everwood_wmonoblos; not played)
- The breakable rocks as in 4U (user: "the stones as in the MH4U original"). 4U keeps each breakable in its piece's
  collision arc m13aPPqr.arc (scheduler m13aPPd-kNN + model, C): piece 11 k01..k07 (mId 1..7, low rocks), piece 12
  k00 (mId 1: the pillar k01m00 and its fallen form k01m01). The piece collision holds parts 2 * mId - 1 (intact:
  g00 / w00 / shells) and piece 11 / 12 part 2 (broken, g00-shell), C (every part present, build check).
- GU runs the same KowareObj class: 0x4fe9c0 makes k01..k04 per area (file ID 0xbbdf + stage * 52 + area * 4 + k - 1,
  slots 1..4 unrolled, C), its action 0 swaps parts 2 * mId - 1 / 2 * mId (0x513e2c, C). build_everwood.py kobj_plan:
  4U k01..k04 -> GU k01..k04 of the area, piece 12 k00 -> k01, piece 11 k05..k07 -> the host's files of area 10..
  (m24a10d-k01.., in GU's file-ID table, never asked: stage 24 has 10 areas, 0x162bbe8, C), which the core creates
  for their area (package.toml [stage] kobj_extra, module/stage_alias.c stage_kobj_more_c at 0x4feb28, the end of
  0x4fe9c0, with GU's own 0x500bb4 as Gogmazios' cannons; slots 7..). [stage] hold_kobj_areas keeps GU's quest-start
  command 0 from breaking them (4U starts intact). Schedulers: s4.convert_kobj ("Effect" controller dropped:
  the 4U break dust is not shipped, the earlier maps' rule), mKowareSeReqArea piece -> GU area (the area's SE bank
  holds the piece's 4U bank, rock_break).
- kowareObjData: one row per KowareObj {area, mId, bit, 0, 100}, bits 0.. in plan order (GU's state word is 32 bits,
  0x501864, C). 4U keys table A by piece, so piece 11 used twice (m01021 areas 2 and 4) shares its bits in 4U (S);
  here each area has its own (deviation). Online: GU's own KowareObj sync; every machine creates them the same way (S).
- everwood_kirin's chain (pieces 7 / 2 / 4 / 5) has none: unchanged.
- White Monoblos' area data (routes_everwood: hop table, stay timers by piece, AI next-area case, sleep / eat area
  from the quest record) holds no floor or obstacle, so nothing there knows the rocks (C: the words it reads); no
  change. The relation tables keep the rock tops as floors (relation_for on the 4U g00, as before).
- Sound: area streams per piece (str_m13: one stream per piece, sequence = piece, C), bgm_map_13 jingle,
  bgm_stage_13 battle theme (0x90f).

### 0.1.1 (2026-12-14, all three chains; not played)
- Camp not leavable (user test 11154 / 11155, the log never shows an area change): 4U m13's SIS exit and arrival
  records hold the 4U gate number as f32 at +00 (camp 1.0, pieces 1.0 .. 8.0, C). GU writes 0.0 on 463 of its 478
  exits and on every arrival, 1.0 only on exits taken while climbing (S, Heaven's Mount issue 7). sis_for_chain now
  writes +00 = 0.0 on every kept exit / arrival (asserted); only the five area-info entries of each map_com change
  (compared to the 0.1.0 arcs: +00 only).
- Supply box (C for the data, S for the kind's meaning): 4U m13a00d-info has ONE point, kind 0. Every other 4U camp
  (m02 / m05 / m06 / m18 / m19) has kinds 0 / 1 / 2, the 4U arenas m07 / m08 kind 1 only, as GU's arenas (S: kind 1 =
  the supply box). 4U's only SIS -> interaction record maker 0x5b9908 (table 0xfb8ab8: SIS 0 -> record 7, 1 -> 5,
  2 -> 9) adds nothing for stage 13 (its one stage extra is m19 area 3's cart, C); the other record makers near it are
  item pops and m19's (C). So 4U's Everwood camp has no supply box, and none is added. (4U m01010 / m01021 also ship
  empty start boxes, C, audit-supply-boxes.) If a box is wanted anyway, it is not 4U: the user decides.

## 6. Per-quest layout in GU (how the map changes per quest)

GU loads one fixed layout per stage folder. The core already picks a map per quest (allocations.toml `quest_maps`,
module/port.c port_quest_stage), so a different chain = another folder: one build of `build_everwood.py` per chain,
each its own map package (or a future `variant` table of this one adding a port_stages entry after the existing
ones). The chain then comes from the quest ID alone, so every player of a multiplayer quest loads the same layout (no
local randomness). Only m01001's chain is built: it is the only Everwood quest whose monster is ported.

## 7. Quest 1073 (4U m01001)

4U m01001 "Death of a Thousand Cuts" (caravan, Apex Seregios em122, spawn area 2, state 9; C: quest00.arc) is GU
village quest **1073**, ★10 G class (5), single player, as apex_diablos' 1065 (4U m01028): the caravan -> village rule.
1073: no q%07d.arc / loose questData in the v1.4 RomFS, no quest_group entry, not a quest ID of the catalog 0x1595e98,
in no ../*/allocations.toml (C).

Where it is registered, and why: in apex_seregios' `quests` (allocations.toml, last of its list) with
`quest_maps = [[1073, "everwood"]]`, built by monsters/4u/apex/tools/build_apex_quest.py (QUESTS 1001). That is how every
Apex quest is made (owner entry = its Apex boss; stand-in Seregios 0x4d swapped to 0x34d at spawn, module/main.c
standin_swap; the map from quest_maps, module/port.c port_quest_stage, the 11393 / 11394 precedent), and it needs no
core change beyond one data row in module/frenzy.c s_quests ({1073, 0x34d, 9, 0}: its 4U Apex state, as every Apex
quest's). A shared package [[quest]] with guest_in would need the same row plus a new package; no gain.
Save safety (C): appending 1073 moves the list index of every later appended quest (tools/modsave.py quest_bits), but
the mod's save keeps the cleared / seen / failed bits **by quest ID** and puts them back at each quest's current index
(tools/modsave.py split / merge K_QUESTS; module/modsave.c ms_split "quest bits by quest ID" and ms_merge K_QUESTS;
notes/mod-save-format.md), so no saved bit moves to another quest.

Built (C from the build log unless marked): template GU q1044 (village ★10 G), stage 24 = the Everwood alias, 50
minutes (4U), hunt one Apex Seregios (objective names 0x34d), no subquest (4U has none), boss in area 2 at 4U's spot,
rewards from 4U m01001's rows (quest4u.rem_4u, GU items), money / fee from the template (the Apex builder's rule, not
4U's fee), supply box q1044's; rows 37 / 66 / 19 = the base q1001's (4U's m01001 rows are 0.54 / 0.52 of the plain
caravan 10★ m01011, floored at GU's own record: the frenzy builder's rule), small monsters 11 (4U: Kelbi, Jaggi).
Start: the camp (start byte 0, build_apex_quest.py apex_targets). GU's High / G quests use byte 1 (random start, S:
every GU Low Rank quest has 0, most High / G 1); a random start could pick one of the host's own areas 5..9, which no
Everwood exit reaches. 4U's own start rule for Everwood is not traced (G).
Gate (the user's village rule, tools/quest_gates.py): QGAT of apex_seregios: GU's Seregios intro cutscene 42 seen (it
plays in GU's village quest 606). 1065 has no gate and stays as shipped (open: the rule came after it).
Texts: 4U's English; zh_CN / zh_TW in lang/ (title 千刀万剐 / 千刀萬剮 and the description ours, G).
MP: the chain is the map package's fixed build, chosen by the quest ID (quest_maps): every player loads the same.

## 8. Open

- Quest 1073: not played; 4U's start rule for Everwood (camp vs random) not traced; 1065's missing gate (section 7).
- The apex package's full `quests` step needs 4U DLC quest data (dump/4u/extdata_4u, m60229) this worktree lacks;
  1073 was built with `--only 1073` (its QGAT too); every other Apex quest file stayed byte-identical.
- In-quest maps: BUILT in 0.1.2 (`tools/build_everwood_ui.py --map NAME`, step `ui` of all three packages; its
  docstring holds every rule and address). C: per area the piece's side pictures shown by 0x6a005c (side 1 always,
  plus the gate-in and gate-out sides), from 4U's pane lists in mem.bin (0xeec15c / 0xeec190 / 0xeec1f8 / 0xeec22c,
  pieces 11 / 12 permuted), the gate-in arrow (+180) and gate-out arrow at the angles of 0xeec260, the breakable
  marks (0x5a6e48..), no area digits, no exit labels, no box (the camp has 4U's tent only); map record per piece
  (`[stage] maprec`); the whole map is 4U's START -> GOAL diagram (ui300: fixed node slots, GOAL on the chain's last
  node, path bars), GU's area01..04 highlights on nodes 2..5, and the icons on the nodes' icon points (0xeec0f0 +
  8 * area, `[stage] wholemap_nodes`, core hook stage_wholeicon). Measured on 4U's own data: the exits lie 0.5 .. 16
  px past the pictures (corridor ends), piece 11 up to 23.5 (its record 1.2 / -7 / 0 is wider than its pictures; 4U
  reads the same record, S that 4U looks the same). Open: the arrow rotation pivot (centre used, G; the pane anchor
  sits at the exit: C); GU's icon anchor vs 4U's (G); whether GU's map mask cuts the diagram's corners (G, look in
  game); 4U reveals the nodes as they are visited (session +0x2f88, S) and the area01 (START) highlight, the GU
  picture shows the chain's 5 nodes from the start and GU has no area00 highlight (DEVIATIONS: the nodes are baked
  into one picture, the icon hook cannot hide them).
- Filters `-f01..-f03` of the pieces: their trigger (time of day / weather?) is not traced (G); only `-f` is used.
- SIS point kinds 7 / 2311 (pieces 7 / 12) and 8 (piece 9): meaning not traced, kept verbatim (G).
- What 4U's exit +00 gate number is used for (G); GU code for +00 = 1.0 (climbing exit) is S, not traced.
- The camp's kind-0 point: record 7 in 4U (C); that it is the bed is S (every camp with a bed has it, arenas not).
- Whole-map offsets / supply rocket: GU's offsets kept; rocket spots from the 4U floors (rocket_spot).
- Expedition 45000..45002: generator 0xc1e46c not traced.
- GU AI stage cases (Heaven's Mount's `ai_stage`) for 4U stage 13: not looked at.

## Nachtrag 5 (2026-12-16, not played): the piece mask of the stage-13 hop
4U's stage-13 hop 0x68eb34 (branch 0x68ec20) takes only areas whose chain piece is in the class's u16 piece mask
[0xfbf5c8 + 30 * em] (area check 0x6a6ca8; em034 / 035 {2, 3, 4, 7, 11}, em088 / 122 {2, 3, 4, 11, 12}, em099 / 101 / 102
{11, 12}); a hop to a piece outside it is 255 (no move), and `49 CASE ff` takes the other branch. tools: routes_everwood
hop13 runs 0x68eb34 in unicorn and asserts it equals a Python model; map_info's areas = the stay areas. Result (C,
emulated, EXPECT asserts): m36 (Oroshi, m01010) 3 -> 2 100 %, area 4 no stay area (4 -> 3 kept as a way out); m37 (White
Monoblos, m01021) 2 -> 3 100 %, stay [2, 3, 4]; m35 (Apex Seregios, m01001) unchanged.

## Dust colours (2026-12-20, not played)
All three chains hold 4U's soil colour of each piece in the dust palette instead of the Ruined Pinnacle's
(maps/4u/dunes_night/notes/dunes-night.md, Dust colours; the user's wish).

HUD map (2026-12-20): 4U starts on the area map here (its constructor 0xb95200 on quest bit 30, C) and the button still
shows the START -> GOAL diagram (0xb8975c, C). GU starts on the whole map, so the core sets the area map once per quest
(module/stage_alias.c stage_nearmap). Tested in game (1076, MHGU Recomp, 2026-12-22).
