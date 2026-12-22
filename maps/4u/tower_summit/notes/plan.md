# Tower Summit (4U stage 7, m07) on MHGU

State 2026-12-13: first build (map 0.1.0, Pink Rathian 0.1.3, Azure Rathalos 0.1.3), not played.
C = read in 4U / GU code or data, S = strong guess, G = guess. Each fact says where and how it was found, so the
next map port does not have to search again.

## Host and folder
- 4U m07 has 2 areas: camp a00 + the summit a01 (C: `loc/data/m07*.arc` hold m07a00 / m07a01 only; aMap07's
  whole-map call passes 2 records).
- Host: GU stage 18, the Sanctuary (2 areas in GU's area-count table 0x162bbe8, C), as Speartip Crag (4U m08,
  2 areas). Its gimmick word (u16 table 0x162bd60, 0x108) spawns a ballista per area-info kind-3 point only: 4U m07's
  area info has none (below), so none spawn (C, Speartip's check in monsters/4u/dalamadur/notes/speartip-crag.md).
- Folder m34: the next free number of allocations.toml `stage_folder` (28 BQ, 29 Speartip, 30 Heaven's Mount,
  31 Sunken Hollow, 32 night Dunes, 33 Great Desert).

## 4U stage class aMap07 (how found)
- The 4U stage init 0x6c5a74 switches on the stage (`cmp r0, #22; ldrlo pc, [pc, r0, lsl #2]`, table 0x6c5aa0);
  case 7 = 0x6c5bcc: `bl 0x656e0c` (alloc) then `blne 0x656dc0` (constructor: vtable 0xe652b4). C.
- vtable +0x1c = 0x656d78: `0x6c2ac8(obj, W, records, 2)` with the literals at 0x656dac (records 0xdedcb4) /
  0x656db0 (W 30000): area 0 (8700, 9300), area 1 (-1100, -700). C. Then +0x740 = 0xecd340 (set list).
- Set list 0xecd350: one entry, `stage\m07d\m07a01d\sdl\m07a01d-a00` (model m07a01d-a00 + a point light). C.
- vtable +0x28 = 0x656d40: `0x6c2d4c(obj, 7, 1, 1)` and `(obj, 7, 1, 2)` (not traced further, G: per-area setup).
- Search tip: list the callers of the whole-map setter 0x6c2ac8 in dump/4u/mh4u.asm; the stage's class is the one whose
  constructor the stage init's case calls.

## Map data (all from the 4U arcs, C)
- Area info (SIS, tools/sis.py): a00 = 1 point kind 1 (camp), 1 exit to area 1, 1 arrival from 0xff; a01 = one
  arrival (from area 0), NO exit back (4U's own data: the hunter does not walk back from the summit). Shipped as is.
- Breakables: m07a01d-k01 (287, 0, -1713) and -k02 (1212, 0, 1730): KowareObj mId 1 / 2, mType 0, mLevel 1,
  mAtRadius 300, mAtType 1 (hit-breakable, as Heaven's Mount area 6), reactType 1, quakeType 10. 4U state table A
  0xfcf4c4[7] = {1, 1, 0}, {1, 2, 1} (u32 per stage -> 3-byte rows until 255). GU's kowareObjData of 18 had three rows
  {1, 1..3, 0..2, 0, 200}: the first two kept (vital 200 = the Sanctuary's, G), GU's k03 dropped.
  hold_kobj_areas = [1]: both stand at quest start (4U starts with them intact, Heaven's Mount's rule, S).
- Gathering: IPS m07d = one point, area 1 at (-411, 18, -3703) (shipped verbatim). IPL m07d / _high / _g = the same
  list each: Stone 10 % x3, Whetstone 90 % x1 -> GU Stone 317 / Whetstone 56 by English name.
- Collision: g00 / w00 / cam for both areas, shells only in a01 (the camp's shells = its main files, Speartip's rule).
- Filters: a00 -f; a01 -f, -f01 (weather cycle: MhFilter blend / fog keys over 7 key frames) and -f02 (the same with
  MhBillboard-rain and the model m07d-rain00). Which one 4U plays when is NOT traced (G): -f is used, no rain.
- Effects: -col / -e01 / -e02 are 4U Effect-controller schedulers (GU lacks the class): not shipped, Speartip's rule.
  No stage effect list in 4U m07 (GU's m18_000 / m18_100 emptied).
- Area maps: 4U map records 0xeebe0c + 0x18 * 7 -> a00 (3.0, 44, -6), a01 (1.8, -8, 0); pictures m07a0N_ID left
  128x128 (pane ui287a0N_map1), the '1' glyph = pane ui287a00_1 UV (0.5, 0, 0.031, 0.125); whole map m07d_ID fully
  shown by ui257_map (UV 0..1); highlight ui257_area01 pos (-62, -62) size 44. 4U's breakable markers
  ui287a01_koware01 / 02 exist (not drawn by us: open, as on Speartip).
- Music: str_m07.stq sequences 0 -> stream 0 (m07_a00d, -2.5 dB), 1 -> 1 (m07_a01d, 1.5 dB), 20 -> 2 (rain, not
  used). bgm_st_07.stq / bgm_map_07 / bgm_stage_07 exist (the jingle and battle theme). Battle theme (0.2.0):
  bgm_stage_07 (bgm_st_07 request 11, looping) as the map's battle STQR sound\bgm\battle\bgm_m34 (sequence 0x913,
  Heaven's Mount's build_battle_theme) for every monster without a theme of its own. GU answers nothing on the
  Sanctuary (its stage switch 0x4e63c4 sends 18 to 0x4e61a4, which writes neither has nor id, C), so module/bgm.c
  map_theme gives the map's sequence where GU left it empty (core 6.1.0). Seen: Oroshi Kirin's 11297 had no battle
  music at all (test 2026-12-19: jingle, GU's spotted loop, then silence). The jingle bgm_map_07: not used.
  2026-12-22 (#100, tested in game): the Tigrex family (Molten's quests) takes it too, as 4U's stage-7 rule in
  0x30e16c (C; module/bgm.c map_theme).
- Board name: 4U mapName[7] = "T. Summit" / "Pinacle" / "Turmspitze" / "Torre supr." / "Cima Torre"
  (tools/stage_name_map.py, questMessage 125). Chinese: 塔之秘境 (ours, G: 4G's kanji 塔の秘境).

## Monsters on the map
- 4U quests on stage 7 (quest00 / 01.arc, +0xC4 = 7; scratch script over every quest): m01003, m01006, m01007,
  m10710, m10711, m10712, m10714, m10723, m10724, m11025. Ported monsters only in m10723 (Pink Rathian) and m10724
  (Azure Rathalos); the others hold Gold / Silver Rathalos / Rathian or Gogmazios (em80) only, GU natives or quests
  not ours. -> 10678 (Pink's package) and 10679 (Azure's), both guild 7 -> hub, no gate.
- Area moves: 4U's emd stage-7 data (tools/routes4u.py emd_stage / leave4u): em001 / em003 / em005 stay [1], no
  hops, no routes; em002 / em004 / em006 no stay, no hops. So no Rath leaves the summit in 4U (C): no AR4U / AR4W
  records, nothing for leavecheck (Tower is not in leave4u.MAP_ALIASES; adding it would only check zero hops).
- Sleep / eat: the Rath class's slot 66 (0x6ec464) returns 0 unless the stage (W+0x14b) is 1, 2, 3, 5, 13, 15, 17, 18
  (0x6ec610), so no weakened sleep and no hunger move on stage 7 (C); tools/spots4u.py has no stage-7 target (C).
- AI stage cases: 4U em001_cmd has a CASE 7 only in g0 s1 (ops 0x36 / 0x4d, which GU runs as no-ops, porting
  guide); GU's em001_00_cmdtbl g0 s1 has none: no `ai_stage` needed (C).
- GU's Rath area files (em001_00 / em002_00 / em001_02 / em002_02) have no map_info / area_link for any 2-area arena
  stage (9, 10, 15..21), and GU runs its Raths in arena quests on 9 / 10 / 17 without them (C); on 18 the same (S).

## Quests (details in the builders' docstrings)
- 10678 = m10723 "Advanced: Queen Slayer": Rathian (round 0), Pink Rathian (round 1), Gold Rathian (round 2, list
  1); 4U objective kind 8 = the 20 4U wave quests (all with two spawn lists), text "Hunt all large monsters" -> GU
  type 5 hunt-all, spawn type 5 (waves [2, 1]); template q10719 (hub 7, the same kind), box q10764 (GU's only hub 7
  hunt on stage 18). Pink is named by Dreadqueen 0x401 (standin_alt), as a real Rathian is in the quest.
- 10679 = m10724 "Advanced: King Slayer": the same with Rathalos, Azure Rathalos (Dreadking 0x402), Silver Rathalos.
- IDs: 106NN as Dah'ren's 10676 / 10677 (no 107NN ID is free); checked: no q%07d.arc, no loose questData, no
  quest_group entry, no u32 in main, in no worktree's allocations.toml / package.toml (C).

## Open
- 4U's jingle bgm_map_07 is not used. Whether GU's Raths on 18 answer a theme of their own (then they keep it): not
  seen (G); the battle theme is in since 0.2.0 (Music).
- Weather / rain filter variant (-f01 / -f02): when 4U uses them is not traced (G).
- 4U's breakable markers on the area-1 map are not drawn.
- The Rath's 4U HP rows differ per slot (43 / 33 / 40); GU's hub 7 record gives all three 28 (logged deviation).
- GU's clear-award counter reads the ID's star (6) for 106NN hub 7 quests (the pool's OPEN point, as Dah'ren's).

## Dust colours (2026-12-20, not played)
The stage arc kept the dust palette of the Sanctuary (C). It now holds 4U's soil colour per area
(maps/4u/dunes_night/notes/dunes-night.md, Dust colours; the user's wish).
