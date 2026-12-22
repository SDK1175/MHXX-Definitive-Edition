# Great Desert (4U m06) as a GU map package: state and plan

Package `maps/4u/great_desert` 0.1.5 (2026-12-15; versions: package.toml), stage alias of GU stage 26 (Fortress), own
RomFS folder m33.

## Solid floor under the painted ship shadow (map 0.1.5, 2026-12-15, not played)
- 4U area 1's floor (mesh 5, opaque) has a hole exactly where the painted ship shadow lies; only that decal (mesh 6,
  BSBlendAlpha RSMeshBias4) covers it (C, study-black-body-sand.md). In GU Dah'ren's body below the sand showed through
  as black. Now stage4u2gu convert_models(opaque_fill={6: 5}): one extra mesh after the area's meshes = mesh 6's 117
  triangles with vertex alpha 255 on all three corners, on mesh 6's own vertices, with mesh 5's material and drawMode
  0xE5C5, each triangle its own strip + 0xFFFF in drawn winding (C: all 117 face up like every floor triangle).
- Look: the decal's texture alpha is 255 under all of it (C, sampled) and its vertex alpha 255, so it covers the new
  mesh fully, as it already covers real floor (S: the sand looks as before; in-game check open). Collision, sounds, sets untouched;
  other maps byte-same (default opaque_fill=None).

## Dah'ren's area 2 (map 0.1.4, 2026-12-10 night, not played)
- 4U moves every hunter to area 2 when Dah'ren enters it (slot 55 -> 0x6c6d24 -> 0x2b16ac(sGame, 2, 0), from any
  area, C). a02d has no arrival, so 4U lands them on a02's reference point (0x2efaa8, C). GU needs an arrival in area
  2 with source = the hunter's area and variant 0: from the camp the camp exit's (0.1.2), from area 1 the new one
  (arrival_fallbacks FORCED (1, 2, 0), same reference point and angle). The request is the module's (Dah'ren 0.2.6,
  em092_area.c). Still OPEN then: area 1's wall parts per tilt, the ballistas following the roll (both built in
  Dah'ren 0.2.7, above), the pull-back from the sand (Test 4 below).
Built with `python maps/4u/great_desert/build.py` (steps stage, ui, stagename, pack); builders
`maps/4u/great_desert/tools/build_great_desert_ui.py` (in-quest maps) and
`maps/4u/great_desert/tools/build_great_desert.py`; build report `dump/converted/great_desert/great_desert_report.json`.
**Not played.** The 4U study is `notes/study-4u.md`. Marks: C = confirmed in code / data, S = strong, G = guess.

## Deck walls + ballistas (Dah'ren 0.2.7, 2026-12-10 night; no map change, map stays 0.1.4; not played)
- **Deck walls per tilt: BUILT (module, em092_ship.c dah_ship_stage).** GU's twins of 4U 0x6c675c / 0x177c5c exist:
  0x4ffdc4(stage *0x18977a0, area, id, on) -> 0xc46cfc (C; GU's own KowareObjs use them, ids 50..52). Area 1's wall
  file m06a01d-a-w00 keeps its part ids through tools/sbc.py (C), so the module switches ids 10 / 11 / 12 / 21 / 22
  per the ship's action as 4U does (before: GU enables every part, so all five were on at once, C). Where the hunter
  got off the ship is still unknown: ask the tester.
- **Ballistas ride the roll: BUILT (module).** GU's st004 shells of area 1 (stage gimmick manager +0x318) get 4U's
  type-0 position and z angle from the ship's roll each frame (4U 0x33b044, C; GU's move uses them, C/S). Area-2
  ballistas stay (4U's test is area 1).
- **Rope pull-back from the sand: NOT FOUND (third search 2026-12-11, with the user's video description; Dah'ren's
  plan lists the sites).** Map side found (C): m06a01d's two exits to the camp are at the stern (x +-110, y 250, z
  1870, r 120, h 400, the cabin doors); 4U has no rope model, motion file or camera file of its own for it. Nothing
  built.

## Test 4 (user, 2026-12-10 20:47 log, map 0.1.3; no map change in this round)
- **Deck back to level:** module side (Dah'ren 0.2.5, em092_ship.c ship_level): 4U's KowareObj plays the return
  actions 23..28 itself at a tilt's end (0x1ce9d0, C); GU's update does not, so the module does. Not played.
- **Hunter on the sand (OPEN, traced C):** 4U's area-1 wall file m06a01d-a-w00 has parts id 0 (outer bound) and 10 /
  11 / 12 / 21 / 22 (walls around the ship, one per tilt state); 4U's mType-2 KowareObj enables one of them per frame
  (0x1d0624 -> 0x6c675c -> 0x177c5c: part record +0x44 = id; 15 / 16 / 23..28 -> 10, 19 -> 11, 18 / 21 -> 12, 20 ->
  21, 17 / 22 -> 22). This map converts all 6 parts and nothing toggles them in GU (GU twin of 0x177c5c not found;
  wrong: 0xc46cfc, toggle built in Dah'ren 0.2.7, above).
  The sand plane -a-g00 carries the deck floor's attribute word (0x2000000): 4U has no kill plane / warp for it
  (none found). Where the hunter got off the ship in GU: ask the tester. User's 4U memory: a rope pulls the hunter
  from the sand back into the cabin (camp): 4U code for it NOT FOUND in the time box (searched sites and the ones
  left: monsters/4u/dahren_mohran/notes/plan.md, Test 4).
- **Delex (OPEN, C):** 4U's 6 Dah'ren quests each put 2 Delex spawn points (count 255) in area 1's sand beside the
  ship; GU has no Delex, so the quests leave them out. Port size: a new small-monster class (see Dah'ren's plan).
- **Deck ballistas (OPEN, traced C/S):** 4U's stage gimmick type 0 (0x33b044) turns its position and angles with the
  ship's roll on stage 6 area 1 (0x33b1a4..0x33b208), like the gong's bachi (type 1); S: type 0 = the ballistas. GU's
  st004 ballistas on m33 do not follow the deck. Needs a hook in GU's st004 update; not built. (Built in Dah'ren
  0.2.7 without a hook, above.)

## Test 2 (user, 2026-12-10 19:16 log, map 0.1.2) and its fixes (not played)
- **No cannonballs + a mining icon on each ship** (one cause, C): 4U m06's cannonball point (one per ship) has IPS point
  kind (+0x1e) 18, used by no other 4U or GU map; GU's gather start 0x3007c4 jumps by kind (32-entry table) and kind
  18 lands in kind 2's mining case (0x30089c) -> mining prompt, no gathering. build_great_desert.py ammo_points: kind
  18 -> 0 (GU's Fortress ammo piles are kind 0, all 13, C); icon 0 / flags 0 stay 4U's. 4U's own meaning of 18 not
  traced (its switch 0xb0fda4 has no case 18, G). Map 0.1.3.
- **Area-1 Dragonator spear not seen** (Gogmazios 1.1.14, module/stage_gimmick.c gd_spear_area): GU's spawner gives every
  stage-26 spear area byte 2 (r10 at 0x5025c4 -> request +0x14 -> shell +0x1054 in the init the spawn 0x48c4f0 runs at
  once, C); on m33 spear 0 now gets area 1, spear 1 area 2 (4U 0x656a88, C). Hidden because of the area: S.
- Floating "lever" right of the ship = the area-2 gong bachi (Dah'ren 0.2.3, em092_gong.c bachi_draw).

## User decisions this package follows (2026-12-10)
1. The ship deck tilts as in 4U (floor and walls move with the ship). A flat deck is not allowed.
2. The gong is rebuilt as in 4U. This package does the data side; the code is module work (spec below).
3. No look changes beyond 4U's own. Environment effects (sand, dust) come from GU where GU has them.
4. No invented detours or substitutes. Anything not possible is listed as a deviation with its reason.

## Tilting deck: verdict
**Possible with GU's own code (C). Untested in game (S).** The data is converted and shipped. The tilt still needs
the module to play the ship's actions (Dah'ren's attacks do that in 4U).

How it was found:
- 4U: the ship is the KowareObj scheduler `m06a01d-s00` (stage arc m06.arc, a copy in m06a01.arc): mType 2, mId 1,
  14 actions (Id 15..28, start frames 0..3640). Its model object `m06a01d-s00` (index 113) keys mRot about z only:
  -15..+14 deg over the actions (C, the converted keys; the study's "10 deg" was one action). Three
  ScrollCollisionSbc objects have Owner = 113: the deck floor `m06a01d-a-g00-s00` (SbcType 17), the deck walls
  `-a-w00-s00` (34) and the camera plane `-a-cam` (256), all SbcGroup 2 (C).
- GU: `uScrollCollisionSbc` exists with the same class hash 0x24e6fdaf and the same four properties Owner,
  Resource(rCollision), SbcType, SbcGroup (registered at 0x9c2200, C). Its transform update 0x9c3fac reads the
  owner's position and rotation quaternion every frame. 0xc4754c builds a full 3x4 matrix (rotation + translation)
  for the moving collision (C). So rotation is supported in code.
- GU's SbcType bits are its own area collision kinds (0x4ff9dc: g00 = 1, w00 = 2, shells 0x10 / 0x20, cam = 0x100),
  so 4U's 17 / 34 / 256 mean the same in GU (C).
- GU data uses ScrollCollisionSbc in 10 schedulers. Every owner there only moves, none rotates (C). So no GU stage
  exercises the rotation. That is why it stays S until a test. Heaven's Mount already ships a 4U KowareObj with
  ScrollCollisionSbc objects (precedent for the format).
- Conversion: tools/sdl.py convert_4u + stage4u2gu convert_kobj. The SbcGroup property type 4 (4U, u8) becomes 6
  (u32: GU's own type for it; every GU scroll object carries 6, C). The three collision files are converted with
  tools/sbc.py and shipped at their 4U paths in the stage arc.
- GU slot: `m26a01d-k01` (area 1). GU's KowareObj creator 0x4fe9c0 asks k01..k04 per area by file ID 0xbbdf +
  stage*52 + area*4 + k-1 (C), and the Fortress ships that slot, so it is in GU's file table.
- GU KowareObj mType special cases are only 4, 5, 6, 12, 17, 18, 19. Type 2 is plain (C), so GU runs it as 4U does.
- kowareObjData (kod) for the map is empty: 4U has no state table A for stage 6 (0xfcf4c4[6] = 0, C). GU's lookup
  0x5011c0 returns 255 (no row) on an empty table, its normal "no state" path (C). So the ship is not saved or
  restored between area visits (as 4U).
- package.toml hold_kobj_areas = [1] keeps GU's quest-start command 0 off the ship (it has no action 0 anyway).

## What the build converts
| Part | Source | State |
|---|---|---|
| Area models a00..a02 | 4U m06aNNd (a00 main model empty in 4U too, C) | done (C) |
| Set schedulers | 4U -a00 (areas 0, 1), -a00 / -a01 (area 2: static ship c00..c08) | done |
| Filters / lights | 4U -f via port_filter, filter_4u_only, gu_corrector, mhfilter_gradient | done |
| Area SE | full 4U bank / request / waves per area; area 0 has no 4U call file (C) -> empty call | done |
| Area streams | 4U str_m06 a00d..a02d -> sequences 0..2; GU seq 3 / 0x14 (rain) kept | done |
| Dragonship | KowareObj + model s00 + pieces c00..c08 + 3 scroll collisions -> m26a01d-k01 | done |
| GU Fortress KowareObjs | a01 k01..k03, a02 k01..k02 + models | dropped |
| Area collision | 4U m06 (5 kinds x 3 areas; missing shell -> main file) | done |
| Area info SIS | 4U m06 verbatim (1 climb-type exit -> walking, hm.exits_walkable) | done |
| Gathering | 4U m06d points verbatim; Low / High / G lists -> GU item IDs (items_dunes_night) | done |
| kod | empty (see above) | done |
| Whole-map record | 4U offsets (aMap06 0x656b74: records 0xdedc6c, W 30000, C); rocket points 4U's (0,0,0) | done |
| Camp camera | 4U m06a00d-cam: its only zone is type 1 (rail), not converted -> GU default record only (reasons below) | DEVIATION |
| In-quest maps | 4U m06_map.arc ship pictures (ui256 layers 01 / 02) -> area maps 0..2 + whole map (build_great_desert_ui.py) | done (0.1.1) |
| Relation tables | regenerated from the 4U floors | done |
| Patrol / stage effect lists | Fortress patrol and m26_000 / m26_100 effects emptied | done |
| Siege models | GU paths m26d-ballista1 / -ballista2 / -gekiryusou <- 4U m06d's (other models than GU's, C) | done |
| Gimmick models without a GU path | m06d-ballista, -ballista3, -bachi (gong stick) at their 4U paths | shipped, unused |
| Dragonator positions | st003 FUP vec 3 / 4 <- 4U area 1 (0,119,-1593) / area 2 (9686,41,-913) (C, 0x656a88) | done |
| Dragonator angle | st003_sh001 (pitch, yaw) <- 4U area 1 rot (-9.5, 180) deg (G: GU's pitch sign) | done |
| Area-2 Dragonator angle | st003_{ef,snd,hit,sh}002 <- copies of 001, sh002 at 4U area 2 rot (-0.1623, -1.2392) rad; module hook stage_spear_kind: spear 1 = sub-type 2 | done (0.1.2) |
| Arrivals from the camp | a01 / a02: + arrival (source 0, variant 0) at the area's reference point + angle = 4U's fallback 0x2efaa8 | done (0.1.2) |
| Arrival for Dah'ren's move | a02: + arrival (source 1, variant 0) at its reference point (4U 0x6c6d24 -> 0x2efaa8) | done (0.1.4) |
| Board name | TXTA "Great Desert" (4U mapName[6]), zh 大沙漠 by hand | done |

## Deviations (with reasons)
- **In-quest maps (kinds 49 / 55): BUILT 2026-12-10 (0.1.1, not played)**, tools/build_great_desert_ui.py (step `ui`,
  its docstring has the full trace). What 4U shows (C unless marked): no area maps at all on m06: the stage loader
  0xbc3688 skips the area-map arc for stages 6 / 14 / 21 (0xbc3830), no m06aNN_map.arc exists, and the map table
  0xeebe0c + 0x18 * 6 is all zero; the area / whole toggle 0xb8975c forces whole-map mode (map+0x129 = 0) on stages
  6 / 14 / 21, so 4U always shows its whole map, placed by the whole-map transform 0xb832ac (W 30000, aMap06 offsets
  area 0 (12700, 400), 1 / 2 (0, 0)). That whole map is m06_map.arc layout ui256: two layers l_map01 / l_map02, each a
  128 x 128 pane on the same spot holding m06d_a01_ID / m06d_a02_ID, the ship pictures; no area highlight panes, no
  exit labels. S: layer 01 in area 1, layer 02 in area 2 (the layer switch is not traced; found: table 0xed16c0 has
  (0, 0) for stage 6, the names ui256_l_map01 / 02 sit in a second list at 0xed1760 whose user was not found).
  GU: each area map = 4U's picture at 2x with the 4U whole-map transform as its record (package.toml maprec
  [k = 20000 / W = 0.6667, off = off4U * 128 / W]: area 0 (54, 2), areas 1 / 2 (0, 0)), so the icons sit where 4U
  draws them. Area 0 (camp, no picture of its own): layer 01's picture, because all six camp info points land on it
  with the camp offset and none on layer 02's (checked by the builder; S that 4U shows layer 01 there). GU's Fortress
  exit highlights, fort / gimmick icon players and gimmick icons are moved off-screen / blanked (4U shows none).
  Whole map (GU has one picture per stage): layer 01's ship, wholemap_k = 60000 / 30000 = 2.0, GU's area01 / area02
  highlights and fort icons off-screen. DEVIATION: in area 2 GU's whole map still shows layer 01's picture (4U shows
  layer 02 there, S); since 2026-12-22 (#98, tested in game) Dah'ren's module shows area 2's area map there instead
  (em092_area.c hud_map). Visible new: the ship pictures replace the Fortress map pictures on the HUD map and the whole
  map. Release check passes.
- **Camp camera: NOT converted (DEVIATION), reasons traced 2026-12-10.** 4U m06a00d-cam: one zone (id 10, type 1 =
  rail, corners x -1000..1000, z -1000..1500, one connection) and one rail block of two keys, each {camPos, f32,
  target, f32, fov 40, roll 0} (C, file layout; the meaning of the two f32 and of the block head (150, 0, 0, 150, 0)
  is not read in 4U code). GU's camera code has a rail type: 0x159a4 case camType 1 (0x15a50) reads the record's
  railPtArray (+0xa8 count, +0xb4 points: fov +4, camPos +0x10, target +0x20) and interpolates along it at 0x15c10 for
  more than one point (C). But no GU data uses it: all 97 records of every GU map_com camera file are types 0 / 3 / 4
  (C, scan), so the XFS class of a rail point (GU string `cRailPoint` with fields fov / roll / camPos / target at
  0x155184f..) is in no GU file: its DTI hash and field types would be guesses (S: crc of `cRailPoint`, types as
  panParam's), tools/xfs.py build cannot add a class to a file's table, and the 4U -> GU key mapping (railType,
  railParam.target, GU's 0x15c10 interpolation vs 4U's keys) is not traced. Building it would be an untraced guess in a
  GU code path no GU stage ever runs. GU's default camp record stays (as before).
- **Sand / dust effects:** CHECKED 2026-12-10, nothing to build (C). 4U's -col schedulers place no effect: their only
  tracks are the area colours (area_color_soil / water / tuta / poison / lens_flare, MhEffect controller) that tint
  4U's dust. aMap06's per-area list 0x6569f8 loads only the -a00 / -a01 sets; 4U m06 has no PEL of its own, and its
  one stage EFL m06com_000 (4U effect group 40, table 0xef8a48; common cm000 / qe001 textures) has no traced poster
  (G: a ship gimmick, not ambience). 4U's sand haze on this map = the mist cards kiri* in the area models (shipped,
  alpha kept). GU's Dunes sand (correction 2026-12-14: this said "m05_100 = st100_000", wrong: that list is
  GU's day SUN, C: its EFL is LensFlare + sun polygons; GU's sand falls / dust puffs are m05_000's) is played by GU's own Dunes code at Dunes places (no data link
  found: no scheduler, no SIS field); putting it on m33 would be an invented placement. Not built: GU's area colour
  for m33's dust (GU takes Fortress m26's; its source not traced). How found: sdl.py on the three -col files,
  4U 0x656834, the 4U effect-file table by pointer search.
- **GU-only area SE ids dropped:** area 1: 10, 300..323, 333..337, 500, 510; area 2: 0, 2, 3, 10, 304..320, 336, 337,
  500, 510. These are Fortress-only sounds (big cannon, tram, cart, gate). The siege weapons both games share use
  ids 40..51 (4U's waves now). GU's Dragonator sound id(s) vs 4U's ship_pilebunker_* (4U ids 56..59): OPEN.
- **Supply rocket:** 4U's per-area points are (0, 0, 0) = none (C). No spot was searched (S).
- **Item points:** icon 0 everywhere (4U, C): no pile mesh shows.
- **4U SIS kind 4** (two per ship, at (+-257, 250, 415)): traced 2026-12-10, NOT changed (the map keeps SIS kind 4
  verbatim). 4U: kind 4 -> interaction 10 (table 0xfb8ab8, C) -> 0xd059d8 case 3; the prompt needs Cannon Ammo (4U
  item 783 = 0x30f) found by 0xb248cc in the hunter's pouch (0xb0e598, C). GU has the same kind: table 0x1629d0c[4] =
  10 (u32 list [7, 5, 9, 8, 10, 11, 30, 12], read at 0x31af50, C); GU 0x31aee8 builds interaction records from the
  SIS points for kinds 8 / 10 in its stage-init call (0x31a4dc -> 0x31a8e8(.., 1), C), and the player code 0x2eb660
  shows the button (flag 0x1000) when 0x3000c8(player) == 0x843 (GU item 2115 "Cannon Ammo") and 0x2fad3c(player,
  10) finds a record (C). GU stages with SIS kind 4: m25a01d / m27a01d (2 points each). So the 4U cannons should get
  GU's own cannon prompt on m33 without a change (S). OPEN (not traced, time box): how the hunter gets Cannon Ammo on
  m33. 4U: from item points (m06d IPL lists hold Cannon Ammo; this map converts them to GU 2115, C) into the pouch.
  GU: 0x3000c8 is not a pouch scan like 4U's (it reads a global through 0x19cf50 for the local player), and GU's
  action 0x2c461c hands 0x843 over itself (vt+0x360, C), so GU's ammo may be a carried pick-up: whether a gathered 2115
  satisfies 0x3000c8, and what GU's fire action does on m33 (shot, aim, sound), needs reading those two functions or
  a test. Found by: SIS dump of all GU stages for kind 4, the u32 table found by its pc-relative user, 0x843 compares.

## Fortress gimmicks that GU still spawns on this alias (module work, BEFORE any test)
GU's stage-gimmick spawner 0x50249c (stage 26 flags 0x3ec) runs for every alias of stage 26. Battlequarters' fixes
(monsters/4u/gogmazios/module/stage*.c) are tied to folder 28 only (C: `stage_alias_active`), so on m33 GU spawns:
- st003 Dragonator spears: 4 (FUP vec 3..6). 4U has 1 per area. vec 5 / 6 still hold Fortress positions -> 2 extra
  spears. Needs a count / area hook like BQ's `stage_spear_count` (C: 0x502694).
- st004 ballistas per SIS kind 3 (4U's points: correct), st008 cannons per SIS kind 6 (4U's points: correct).
- st006 rail-cannon cart (path m26d-etc-a00 in areas 1 / 2) and st007 gate (vec 0, area 1): NOT in 4U m06. They
  must not spawn on m33 (a gimmick-flag hook for folder 33).
- The siege phase / Dragonator checks (BQ's `stage_siege_phase`, `stage_dragonator_*`) need m33 cases.

Built 2026-12-10 (module pass; monsters/4u/gogmazios/module/stage_gimmick.c, `gd_alias_active` = running alias folder 33;
not played):
- Spears: `stage_spear_count` (0x502694) now also ends the loop after 2 spears on m33 -> vec 3 / 4 only = 4U's two
  Dragonators (C: aMap06 0x656a88, study). The area-2 spear's own angle: BUILT later 2026-12-10 (list item 4).
- Cart and gate: new mid hook `stage_gimmick_flags` (0x502610, `ldrh r1, [r1]; tst r1, #4`, r1 = &flags u16[stage]
  at 0x162bd60): on m33 the spawner reads a copy without bits 0x20 (st006 cart, shell 0x197 at 0x502894) and 0x40
  (st007 gate, shell 408 at 0x50294c) (C, GU disassembly 0x50249c..0x502994); GU's own word is not written. Spears
  (bit 4), ballistas / cannons (bits 0x88, SIS kinds 3 / 6) stay. Log line `gdport: stage gimmicks on m33`.
- Built in the second pass (2026-12-10, not played): `stage_siege_phase` answers 3 on m33 too, so GU's Dragonator
  controller (*0x18977a0, state 2 waits for phase 3 through 0x3a5ec4, C) arms it; `stage_dragonator_camera` uses 4U's
  own records 0 / 1 of 0xf2d440 (4U fire 0x6bc9dc picks them by stage / area: 6/1 -> 0, 6/2 -> 1, C), read by
  running 4U's static initializer 0xd49000 in an emulator (records 5 / 6 matched the code's own values = check):
  area 1 eye (-1033.8, 1430.9, -824.6) -> target (-306.1, 920.5, -2148.2), fov 78.4; area 2 eye (6319.4, 1631.4,
  -3130.8) -> target (8304.8, 737.0, 754.9), fov 65; 300 frames both. Other areas: no camera (GU's default skipped).
  Note: the siege phase answer is only BQ's hook value; GU's own sQuest+0x1776 stays 1 on m33 (ship damage, item 5).
  VISIBLE NEW: the Dragonator works on m33 and fires with 4U's camera shots.

## Module work list
1. **Tilt driver:** 4U em046 calls helper 0x832d00 -> 0x6c5e28(stage, mType 2, idx, 0) to play ship actions 15..28.
   In GU: play the KowareObj of area 1, mId 1 (GU KowareObj play 0x515328 / command path 0x514f9c, as BQ's
   stage_doors.c does). Dah'ren package work. DONE (em092_ship.c dah_ship_act, re-checked 2026-12-10: 0x515328
   special-cases only actions 29..39, C); in-game check of the moving deck still needed (item 2).
2. **Deck collision:** data done. Check in game that the deck floor / walls follow the roll (log the collision
   matrix from 0xc4754c for id at scroll object +0x38).
3. **Gong (4U, C from 0x656a04 / 0x6bc954):**
   - Gimmick type 1 created by 0x6c53d4(stage, area, &pos): area 1 (-88, 470, 1409), area 2 (9872, 463, 1409).
     Model `stage\m06d\m06d-etc\m06d-bachi` (shipped). Its update 0x33b968 reads the ship roll through
     0x6c4064(stage, 2) -> +0x30 (so the gong rides the tilt).
   - Strike 0x6bc954(sQuest, hunter): returns if sQuest+0xdd2a is set; sets +0xdd2a = 1; stores the quest timer
     (+0x803c) at **sQuest+0xdc94** (C: 0xdc00 + 0x94; the study wrote +0xdd94); then calls 0x663474 (hunter, 1,
     hunter byte +0x473). +0xdd2b: second flag (study; not seen in this function).
   - SE: 4U "dora" waves are in the shipped area banks: area 1 bank 12 (request id 50) and 13 (id 55); area 2 bank
     10 (id 50) and 16 (id 63) (C, request words). The strike plays request 55 (uShell022 kind 1 = 0xc76304, C) in
     both areas.
   - Effect of the strike: group 99 element 0 every 6 units at (26, 797, 1323) / (9931, 791, 1323): BUILT
     2026-12-10 (not played) = 4U m06's own m06com_000, converted from 4U m06.arc into Dah'ren's arc (not the map
     package: the map ships no PEL code could post; deviation noted in Dah'ren's plan "Gong").
   - 2026-12-10: BUILT (not played) in monsters/4u/dahren_mohran/module/em092_gong.c (its header has the full 4U trace);
     the 4U switch point is SIS kind 6 (4U interaction 12 -> action 144), which in GU is the st008 cannon: the build
     now writes kind 11 there (gong_points: no GU cannon, no record; the module makes a kind-11 record). Map change =
     the GU cannon that stood at mid-deck (area 1 and area 2) is gone. 4U's kind 4 (cannons, "taihou" SE): GU has
     the same kind (interaction 10, Cannon Ammo), see "4U SIS kind 4" above; the ammo source on m33 is OPEN. Details: monsters/4u/dahren_mohran/notes/plan.md "Gong (item 2)".
4. **Siege weapons:** ballista (SIS 3), SIS 6 = the GONG in 4U (not a cannon: item 3; the cannons below were GU st008
   on the gong point until 2026-12-10), Dragonator switch (SIS 5; 4U 0x6bc9dc sets +0xdd29 bit 0,
   reuse 600 s), 4U kind 4 (OPEN). Dragonator area 2 angle (-0.1623, -1.2392) rad and its own spear: module.
   2026-12-10: Dragonator start + 4U cameras BUILT (section above); ballistas / cannons are GU's st004 / st008 on 4U's
   SIS points (their hits are GU's, S). Area-2 spear angle BUILT 2026-12-10 (0.1.2, not played): the spawner's
   request +8 (sub-type, 1 on stage 26) picks st003_sh00<k> (pitch / yaw) and its ef / snd / hit; hook
   stage_spear_kind (0x502674, gogmazios stage_gimmick.c) gives spear index 1 (vec 4 = area 2) sub-type 2; the map's
   sub-type-2 files = sub-type 1's, sh002 at 4U's area-2 rot (-9.3, -71.0) deg (S: that the per-sub-type lists are
   these four files). Still OPEN: 4U SIS kind 4's ammo source (above), the 4U reuse 600 s vs GU's timer.
5. **Ship damage, gauge and fail:** BUILT 2026-12-10 (not played). 4U: integrity sQuest+0xad4c = 1000 for every
   quest (0x69c3ac / 0x69c3d0, C), lowered by 0x6b36d0. GU: the six quests' FortHp S / L = 1000 (questPlus); GU's
   quest setup 0x3acbb8 sets siege phase 1 on stage byte 26 (the alias keeps it, C), so 0x3aec00 lowers FortHpS for
   Dah'ren's ship hits (em092_act7a.c, 4U damage 30 / 60 / 120 / 20); gauge 0x3ae904 (stage 26, phase != 0); GU's HUD
   0x3aeab8 lines 98 at 50 / 30 / 10 % and 99 at 0 (4U QDialog 17 at the same 500 / 300 / 100: GU's texts say
   "Fortress"); fail 0x3a027c at FortHpS 0 in phase 1 / 2 (C). SE 62 on each hit through GU's stage request 0x4ef334
   (twin of 4U 0x3127f4, S). OPEN: 4U skips the loss while sQuest+0xad50 == 100 (not mapped).
6. **Fortress gimmick filter for m33** (section above): spear count + no cart / gate BUILT 2026-12-10 (not played);
   the Dragonator's m33 controller cases built with item 4.
7. **Camp exit choice:** BUILT 2026-12-10 (not played). 4U (C): m06a00d has two exits on one spot ((0, 200, 930), r
   300): id 1 -> area 1, id 2 -> area 2. 4U's hunter exit check 0x6c6160 skips an exit whose id bit is clear in
   sStage+0x14; aMap06's area-0 code 0x656974 sets bit 1 while sStage+0x1c bit 0 is clear, else bit 2. Bit 0 is set
   by 0x6c6d24 (stage 6), called from Dah'ren's slot 55 0x8338d4 after each of his area transfers (4U 0x918a30 tail
   call): once he has moved, the camp leads to area 2 for the rest of the quest. GU's exit loop 0x50005c takes the
   first exit it stands in, no mask (C). Built: hook dah_camp_exit (0x50012c, MID_EXIT 0x500198 = the loop's own
   "not this exit"): on m33's camp the exit to the other section is skipped; flag set by em092's slot 261 (GU twin of
   4U slot 55, S), cleared at his spawn. Also found (C): GU changes the area only if the target area has an arrival
   from the current area; m06's a01 has none from 0 and a02 none at all (4U uses the area's reference point then,
   0x2efaa8), so in GU the camp exits led nowhere: arrivals added (map 0.1.2, arrival_fallbacks). 4U's 0x6c6d24 also
   moves the hunters to area 2 (0xb3d390(hunter, 4) + next area 2, variant 0) unless an area change is pending or
   area_change_wait_flag is set: BUILT 2026-12-10 night (Dah'ren 0.2.6, module em092_area.c: GU's own area-change
   request behind GU's own exit gates, which stand in for the wait flag, S; 0xb3d390's GU twin still not found). The
   map side (0.1.4): area 2's arrival from area 1, variant 0, on a02's reference point (arrival_fallbacks FORCED).
8. **Back mining points, uShell020 / 023 / 058:** mining points: all 6 BUILT 2026-12-10 (Dah'ren 0.2.2, its plan).

## Registration
- allocations.toml: `[[map]] great_desert`, `append = {stage_name = 1}` (board name index 124 = 120 + 4). No tours,
  no bgm_ids (4U bgm_st_06 = Dah'ren's own tracks em046 / em046_2 / Eiyu, C).
- `tools/alloc.py` reports one error until Dah'ren's package requires the map: "map great_desert is required by no
  monster and no bundle". This is expected; it goes away with `monsters/4u/dahren_mohran/package.toml`. With that one
  error filtered in memory, `module/build.py` builds (data files 945,232 of 1,572,864 B).
- lang/zh_CN.toml / zh_TW.toml: `[maps] great_desert` and `questMessage.124` = 大沙漠 (ours, G: 4G 大砂漠 with GU's
  沙漠), by hand.

## Dust colours (2026-12-20, not played)
The hunter's sand was black (user, falling off the ship): m33d.arc kept the Fortress' dust palette pec_m26d (1a3121 ...,
C). It now holds 4U's m06 soil per area (maps/4u/dunes_night/notes/dunes-night.md, Dust colours); area 1's red is 5 %
under 4U's (clamped at 255).
