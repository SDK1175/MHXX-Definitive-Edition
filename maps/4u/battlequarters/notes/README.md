# Battlequarters (map package)

4U m19 as an alias of GU stage 26 (the Fortress), stage folder m28. 4U's area 2 is not on the alias; the user keeps
the map so (2026-12-06): the Apexes' 4U moves 2 <-> 3 are a DEVIATION, they stay in their start area
(monsters/4u/apex/notes/plan.md). Built by `maps/4u/battlequarters/build.py` with the
shared converters `tools/stage4u2gu.py` (alias arcs), `tools/mapui4u2gu.py` (area and whole maps), `tools/snd_bgm.py
stage` and `tools/snd_area.py` (area streams and sounds). Required by Gogmazios.

**2026-12-15: the fourth area is always built** (the user chose to ship it; not played). The build switch
`GOG_DEFINES="BQ_AREA3"` named below is gone: every build (map package and module) is what that switch built, the
map's files byte-identical to the last switch build (gen/battlequarters.bin sha 6b15af14..). The notes below keep
their history wording ("inside the switch"); the three-area build and the DEVIATION above no longer exist.

## The keep behind the north ledge: 4U breakable k03 (2026-12-18, issue 95; checked in game)
From the arena (on the north ledge, and from the floor) a thin pale "spike" crossed the sky and two pale slopes
stood in front of the wall; the maintainer's 4U screenshot from the same place shows a keep there. The arena's three
4U breakables are KowareObj schedulers m19a03d-k01..k03; GU's kod table has two area-2 slots, so k03 was dropped
(KOWARE_4U). Its mBasePos (165, 1700, 6315), mBaseRotY 0 (C, 4U m19a03d-k03). Without it: the "spike" = the top edge
of a c04 ring card (c04 mesh 6, r about 36000, with the overhang hiding the rest), the slopes = main-model mesh 93
(4U's own geometry, partly behind the keep in 4U). Found with a temporary log of the camera on pause (eye
(-1744, 1849, 3030), target (-1491, 1869, 3449), fov 50, camera manager [0x184d750] +0x54: eye +0x40, target +0x60,
fov +0x3c, C by 0x1b08c / 0x149c0) and an ID render of the shipped models from that camera, matched to the
screenshot. Now `stage4u2gu.STATIC_KOWARE` draws k03-01 (the intact model) as a uStageSet of the arena set scheduler
at that position, camera check off: k03 cannot break (as k01 / k02, which have no GU attack sphere: deviation).
Changed: a02.arc only (k03-01 MOD / MRL, texture m19a03d_gaihk03_BM, the set scheduler). Tested on MHGU Recomp
(Gogmazios quest 11491, the north ledge): the keep stands as in 4U, no spike (the maintainer).

## Lights: the other maps' issue 7 rules (2026-12-18, issue 95; area 3 checked in game)
Area 3's darkest corner drew the hunters' shadows LIGHTER than the floor, in a cyan hue (the tester's screenshot:
floor about 8.7 / 9.0 / 8.0 %, shadow 12.2 / 15.8 / 15.5 % RGB). Until then the alias was the only map build without
`stage4u2gu.VCOL_FLOOR` / `STAGE_LIGHTS`: every area kept the Fortress's AmbientLight (area 2 / 3: 0.55, 0.73, 0.73,
the shadow's hue ratio within 3 %, S) and 4U's vertex RGB untouched. 4U m19a02 (area 3) has the most near-black
vertices of the four (mean RGB < 16: a00 3.4 %, a01 3.5 %, a02 6.2 %, a03 2.6 %, C). G: the lit floor is the vertex
colour x all lights (GU's FDiffuseVertexColor), a shadowed pixel keeps an ambient term the vertex colour does not
scale. `alias()` now sets both (floor 0.15, AmbientLight = 0.75 x 4U's hemisphere average: a00 0.30, a01 / a02 0.26,
a03 0.18 grey; type-1 fog linear in a00 / a01). Changed: every area's models and `-f`, 18 models of m28d.arc; map_com
identical. Tested on MHGU Recomp (Gogmazios quest 11491): area 3's dark corner has normal shadows (the maintainer).

## The monsters' moves 2 <-> 3 (2026-12-13; inside the switch BQ_AREA3; built, not played)
C = confirmed in 4U / GU data or code, S = strong, G = guess. Nothing here was tested in game.

**Who moves in 4U (C).** Every monster of the mod's Battlequarters quests but Gogmazios changes between m19 a02 and
a03 in 4U. Area numbers in this block are 4U's.

| quest (4U) | monster (4U em, GU ID) | 4U start | 4U areas / routing | how it leaves in 4U | arrives at |
|---|---|---|---|---|---|
| 11149 (m11024) | Rusted Kushala Daora (em082, 0x118) | area 3 | 2, 3; 2 -> 3, 3 -> 2 at 100 % (g0 s19) | where it stands, walk-over armed by action 3/8 | fly-in own point 0 (area 2) / 9 (area 3) |
| 11385 (m11032) | Apex Rajang (em112, 0x317) | area 3 | 2, 3; 100 % (g0 s8) | walks its in-area route 0 (5 steps in area 2, 3 in area 3), then leaps (3/1 or 3/58) | own point 0 / 0 |
| 11392 (m11019) | Apex Tigrex (em121, 0x320) | area 3 | 2, 3; 100 % (g0 s21) | walks its route (2 steps), then 3/14 | own point 0 / 0 |
| 11383 (m11028) | Apex Seregios (em122, 0x34d) | area 3 | 2, 3; 100 % (g0 s24) | where it stands (3/9) | own point 0 / 0 |
| 11491 / 11492 (m11014 / m11035) | Gogmazios (em089) | arena | no stage-19 area data at all | never leaves | - |

How found:
- Quests: `build_seltas_quest.quest_4u / spawns_4u` on the four 4U quest files: stage 19, one boss, spawn area 3 at
  about (1133, 0, -2519).
- Areas, hops, stay lists, timers, own points, routes: `python tools/routes4u.py emNNN 19`, `leave4u.emd_routes /
  own_points` (emd words 14 / 15 / 17 / 18 / 19). Rows only for areas 2 and 3, one hop apart; stay [2, 3]; timers
  (frames) em082 / em121 / em122 area 2 3600 / 3600 / 10800, area 3 7200 / 7200 / 18000, em112 area 2 5400 / 3600 /
  21600, area 3 3600 / 7200 / 25200. The parents' stage-19 data are the same (em031 = em082, em019 = em112, em011 =
  em121, em088 = em122). Every route has head 252 (an in-area walk; no route to an exit point).
- Routing and the leave: `python tools/leave4u.py emNNN 19` (the AI table's stage-19 case; hop_states), the fly-in
  point `flyin4u.point_id` (emd word 19 table [2]).
- Kushala Daora's walk-over arming, new: `python tools/dis4u.py -f 0x7d3654` = uEm031 vtable 0xe67538 slot 47
  (0x7d3170): `cmp r1, #3 .. cmp r7, #8; ldreq r0, [r4, #0xe28]; strbeq r10, [r0, #0x1f0]` at 0x7d32ec..0x7d32f4 ->
  action 3/8 arms W+0x1f0 (tools/flyin4u.py ARM / EM_CLASS).
- No sleep area and no eating area on stage 19, any of the four classes: vtable slot 66 (uEm011 0x716548, uEm019
  0x7392cc, uEm031 0x7d41c0, uEm088 0x8b53fc; addresses per class in package.toml [stage_area3.behaviour]). C, but
  Seregios' hunger call gets area 255 for stage 19 (0x8b55bc `mov r1, #255`): read as "none", S.
- 4U also has (C, the pack log): a weakened move (reason 1) that ends at the first stay area (op 03 kind 2) for
  Rajang / Tigrex / Seregios, and a hunger move (reason 3) straight to the destination (op 03 kind 6) for Rajang.
  Without a sleep / eating area GU has no destination for either (below, G).

**The "more than 6000 traces" abort.** Not a limit problem: Kushala Daora's root script g0 s0 is a switch on the em
number (op 0x46: `CASE 31` its own flow, ELSE `20 01` = Rusted's root g0 s1). leave4u's runner did not know the
switch and followed both species, so em082's start phase produced traces 4U never runs for it. Fix: for the species in
`leave4u.EM_SWITCH` (em031, em082) op 0x46 takes its own case; em082 then has 2 start traces per hop-state.
MAX_TRACES is unchanged. The set is kept to these two on purpose: the other species keep the old reading (both
branches, flyin4u drops the other species' traces afterwards), so no shipped section changes. Making it general is
right in principle (C: the op reads the em number) but needs a before / after comparison of every entry's sections
first; a full comparison run did not finish in the time box (it was still on Heaven's Mount after 20 minutes).

**The swapped numbers, one place.** `package.toml [stage_area3] areas_4u = [0, 1, 3, 2]` (alias area -> 4U area) and
`tools/leave4u.py gu_area(where)`. All 4U data, scripts and traces stay in 4U's numbers; `leave4u.write_for` turns
the finished records (AR4U from / to, AR4W heads, AR4S / AR4D area lists), `spots4u.records` the SP4U areas, and
`maps/4u/battlequarters/tools/routes_battlequarters.py` the area files' plan. `tools/stage4u2gu.py` asserts its own SIS
table against the same table. From here on the numbers are the ALIAS's: arena = 2, new area = 3.

**Built (all only with GOG_DEFINES="BQ_AREA3").**
- Area files (`routes_battlequarters.py`, [stage_area3.routes] / .port_routes): map-26 records in area_link,
  area_select and map_info for GU's Rajang / Kushala Daora / Tigrex / Seregios, shipped in map_com m28.arc and served
  by the core's route lookup while a quest on the alias runs; the three Apexes take their parent's copy (their 4U
  data give byte-equal files, compared by the tool), Rusted Kushala Daora runs on GU Kushala's file IDs anyway (C,
  its data file's manifest). Values: hop table 2 <-> 3 = 1 in every kind, routing 2 -> 3 / 3 -> 2 at 100 %, stay
  timers 4U's frames / 60, eat and sleep masks 0, no area_eat record. G: GU has no map-26 record in any of these
  files, so the record SHAPES are the species' own first-map records (as the Sunken Hollow's route_file does); GU
  never ran them on this map.
- `[stage_area3] links` (4U m19's SIS exits, asserted) and `ceiling_areas = []`: REQUIRED. GU's resident area_link has
  no record for map 26 (C: resident.arc enemy\area_link\enemy lists no map 26), so enemy+0x762c is 0 and GU's
  direct-exit test 0xb317c and the ceiling read 0x8f39c..0x8f3a4 would read through a null pointer the moment a move
  is set up. The alias's existing hooks stage_direct (at the function's entry) and stage_ceiling (at 0x8f3a4, replaces
  the read) answer in the record's place. No new hook, no C change.
- The moves themselves: sections AR4U / AR4W / AR4S / AR4D in the MAP's data file (gen/battlequarters.bin, 6
  sections, 2344 bytes) for the four GU species and the four ports (`leave4u.places('battlequarters')` reads
  [stage_area3.monsters_4u] and .port_routes). The ports' own packages are not touched or rebuilt. 24 AR4U entries:
  Rajang / Apex Rajang walk 4U's route step by step and leap, flying in over 4U's half-way plane (way 3); Tigrex /
  Apex Tigrex the same with their 2-step route; Kushala / Rusted and Seregios / Apex Seregios leave where they stand
  over the half-way plane (way 5 + walk-over flag); every entry lands at 4U's own point. The route step scripts (em019
  / em112 g2 s1, em011 / em121 g2 s3) run only category-2 (walk) actions (checked with leavecheck's reader; the
  leave check itself skips in-area routes).
- Checked by the tool at every build: links = 4U's exits, every routing step over the built hop rows = 4U's
  (routes4u.step_4u / step_gu), every hop-state has its 4U entry point and, for a take-off type, a 4U exit or 4U's
  leave where it stands (the Fortress has no monster point at all: without them the hop would be BLOCKED and the
  build fails, no invented point), every boss spawn on stage 26 lies inside its monster's areas, the entries on the
  map = the port_routes list. Dry run: `GOG_DEFINES="BQ_AREA3" python maps/4u/battlequarters/tools/routes_battlequarters.py`.

**Not built / open.**
- Weakened and hungry moves: map_info has no sleep / eating area (4U names none), so GU's decision has no
  destination. What GU's move decision does with an empty sleep mask when the monster is weakened (the path at
  0xb87a8) is NOT read: G. 4U's own weakened / hunger selectors for stage 19 (AR4S / AR4D are in the file) act only
  on a move GU starts.
- A passing move's repeat leap for Rajang ("whether 4U leaps again is not read") stays GU's way; with two areas no
  move passes an area.
- The walk-over's half-way plane uses GU's area origins (0x4974c -> 0x50089c, the stage's area records): that the
  fourth record (alias area 3) holds 4U a02's origin is the earlier switch work's, S, not seen in game.
- Gogmazios: no AR4U entry, its own area files (file IDs 0x10711..), no map-26 route applies to it (C by its
  manifest): it must stay in the arena. Its quests load Kushala as the loader's stand-in, swapped at spawn (S: no
  GU Kushala object lives in the quest).
- Without the switch nothing changes: the map's 41 files are byte-identical to the earlier baseline (sha1), and a
  switch-off build removes the AR4* section files of a switch-on build (checked both ways; switch on again = the
  same bytes). The module without the switch could not be compared by hash (other work changed the module since the
  baseline); the two edits in module/build.py are inside `if BQ_AREA3` / `if area3[mp]`.
- Multiplayer: no new hook and no new decision. The area files are data every machine loads; the AR4U machinery runs
  inside GU's move setup on every machine and the choice travels by GU's own area-move shipping, as on the other
  maps. Not tested online.

**Log lines for a test** (quest 11385, 11392, 11383 or 11149, switch build; alias numbers):
- `mhgu-de: battlequarters route file 7a43 -> hash ... -> <non-zero>` (and 7a71 / 7aec / 7efc, or the Apex's own
  10ac5.. IDs): the map's area files are served. `-> 0` = not loaded.
- `port: battlequarters area move 2 -> 3: direct exit`
- `area4u: em 317 area 2 -> 3 (reason ...): 4U walks its route, enters at its own point, flies in over 4U's half-way
  plane, type 6 -> 5`, then `area4u: em 317 area 2 -> 3 walks 4U's route: 3 steps, ...` and `route step N reached`.
- `area4u: em 118 area 2 -> 3 (reason ...): 4U leaves where it stands, enters at its own point, leaves where it
  stands over 4U's half-way plane, type ...` (the same for 34d).
- `flyin4u: em ... area 2 -> 3 crosses 4U's half-way plane: it flies in`
- In a Gogmazios quest: no `area4u: em 59` line and no area move at all.
- No move at all after the stay time (the timers above; which of the three values applies when is not read here):
  look for the route file lines first.

## Area 3 = 4U area 2 (2026-12-13; a build switch, not played; monsters' moves: the section above)
C = confirmed in data / code, S = strong, G = guess. Nothing here was tested in game.

**Which area.** The alias holds 4U m19 a00 -> a00 (camp), a01 -> a01, a03 (the Dragonator arena, 4U's "3") -> a02.
The missing one is 4U **a02** (4U's "2"; the player of the mod sees 1 and 2 and misses a third). It was dropped because
the Fortress has 3 areas and Gogmazios never leaves the arena (monsters/4u/gogmazios/notes/stage.md section 5). The arena
keeps alias area 2 (Gogmazios' stage code, kobj slots, quests name it); 4U area 2 becomes alias area 3, so 4U's
numbers 2 and 3 are swapped on the alias.

**4U (C).** How found: `python tools/sis.py dump dump/4u/m19_unpacked/m19/stage/m19d/m19aNNd/m19aNNd-info.065375d5`,
`python tools/routes4u.py emNNN 19`, `python tools/leave4u.py emNNN 19`, routes4u.emd_points / leave4u.emd_routes.
- Graph 0-1, 0-3, 1-2, 1-3, 2-3. Area 2: two ballistae (SIS kind 3) at (-2210, 650, -2155) / (-713, 650, -2155), exits
  (1040, 640, -6630) r 1000 -> 1 and (-3280, 640, -6220) r 1000 -> 3, arrivals (760, 707, -4880) from 1 and (-2310, 717,
  -5058) from 3; no gathering point (stage4u2gu.py convert_ips asserts it), no breakable; files in
  dump/4u/m19_unpacked/m19a02 (model + c00 + sky00, schedulers a00 / f / f02 / f03 (rain) / col, area sound) and
  m19/stage/m19d/m19a02d (5 collision files, info).
- Monsters with stage-19 data among the mod's Battlequarters quests: em082 Rusted Kushala Daora (GU 0x118, quest
  11149), em112 Apex Rajang (0x317, 11385), em121 Apex Tigrex (0x320, 11392), em122 Apex Seregios (0x34d, 11383);
  Gogmazios has none. All four: areas 2 and 3 only, both stay areas, routing 2 -> 3 and 3 -> 2 at 100 %, no
  no-take-off ledge. Stay timers (s): em082 / em121 / em122 area 2 60 / 60 / 180, area 3 120 / 120 / 300; em112 area 2
  90 / 60 / 360, area 3 60 / 120 / 420. Own points in area 2 (emd word 18): em082 / em121 / em122 (-1660, 150, 74),
  (168, 150, -209), (-1755, 150, -1445); em112 eight (0: (-2307, 652, -3644) ... 4: (-1245, 150, -340)).
- Their leave (leave4u hop states): em112 walks a route in both directions (area 2 route to 3: steps 0..4; area 3
  route to 2: steps 0..2; exit kind 2 = the route's last step); em121 walks its route (area 2 steps 0, 1; area 3 steps
  0, 1) both ways; em122 has no route: it leaves where it stands; em082 has routes (area 2 steps 0, 1; area 3 steps 9,
  10), but leave4u stops on it ("more than 6000 traces"): its hop states are NOT read yet.

**GU side (C unless marked).** How found: dump/gu_pcrefs.pkl (references to a table), the file table 0x15a0ce0
({~crc32(path), type} per file ID), dump/gu_main/main.asm.
- Area count: byte table 0x162bbe8[stage] (26 -> 3), read at 0x4fde30 (SIS), 0x4fded4 (relation), 0x4fe0d8 (way
  points), 0x4fe1a0 (points), 0x4fe9f0 (KowareObj files), 0x4ffa20 (collision), 0x5026bc (stage points).
- 13-slot file kinds have IDs for stage 26 area 3 (collision 0xa37e / 0xa4ea / 0xa656 / 0xa7c2 / 0xa92e, SIS 0xaa9a,
  relation 0xd3c5, model 0xc894, filter 0xac22, set scheduler 0xb450, sound request 0xcf49, call 0xcc71): files under
  stage\m26d\m26a03d\... resolve. Per-stage runs do not: point_pos 0xd4f0 + area, way_point 0xd5b2 + area and the
  area-map GUIs 55543 + area (+197 per language) give stage 27's first IDs for area 3.
- The Fortress's point_pos files are empty in every area: no monster exit / entry record exists on map 26.
- Area-map record pointer table 0x1774dec[stage][area] is 0 for (26, 3) and both readers dereference it (0x61c39c,
  0x61c2f8): a crash without a record.
- The Fortress STQR has a stream slot 3 (m26a03d) and its a03.arc holds an area bank / request / call.

**Built, behind the switch `GOG_DEFINES="BQ_AREA3"`** (give it to `maps/4u/battlequarters/build.py` AND
`module/build.py`; without it both builds are the three-area ones, the map's files byte-identical to before):
- tools/stage4u2gu.py (AREA3): a03.arc = Fortress a02's filter scheduler as m26a03d-f with 4U m19a02d-f's light / fog
  values (no gradient filter: 4U has none there), 4U model, 19 textures, c00 and the sky dome in the converted set
  scheduler, 4U area sound; map_com: the 5 collision files, area info (every 4U exit / arrival, 2 <-> 3 renumbered; the
  old variant-1 passages a01 <-> arena are gone), relation table, empty point_pos / way_point copies, a 4th stage
  record (4U whole-map offset, supply rocket point (1260, 652, -4880)), item set with 4 areas (area 3 empty).
- tools/snd_area.py / snd_bgm.py: area 3's bank (13 waves, 4 emitters) and stream m28a03d (4U m19_a02d) in slot 3.
- tools/mapui4u2gu.py: a03_ui_<lang>.arc (area 1's GUI renamed m26a03dn, 4U a02's picture with the big "3", record
  1.8 / 12 / 37), exit labels from the new SIS, whole map with the "3" on 4U a02's piece.
- Core (module/stage_alias.c "More areas than the host", module/build.py, port.h areas / maprec_from; package.toml
  [stage_area3]): hooks stage_areas_a..f on six count readers (not the KowareObj one: Gogmazios creates m26a03d-k01 /
  -k02 itself for area 2), extra_files rows that map stage 27's first point / way-point / map-GUI IDs to the alias's
  files (port.c route_c), and the area-map record for area 3 (stage_maprec_c, stage_maprec_load @0x61c2e4).

**Not built / open.**
- The monsters' moves 2 <-> 3 (alias 3 <-> 2): still the DEVIATION above. Needed: (1) the area played first; (2)
  their map-26 area files (area_link / map_info / area_select with 4U's timers and routing) as [routes] /
  [port_routes]-style copies; (3) point_pos records for their point groups in alias areas 2 and 3 (GU has none on map
  26) and way-point graphs; (4) AR4U / AR4W entries from leave4u; (5) [stage] links. tools/routes4u.py, leave4u.py and
  routes_native.py assume 4U area N = GU area N: the alias swaps 2 and 3, so each needs an area map first. em082's
  leave4u overflow must be solved too. No stand-in move was built (no invented detour).
- G: who requests the map-UI arc of an area (kind 49) and whether it asks for area 3; GU's ballista code against the
  4U area-2 bank (its request IDs); other readers of "3 areas" not reached through the count table; the whole-map
  highlight of area 3 (the Fortress GUI has area01 / area02 instances only); 4U's rain schedulers f02 / f03 are not
  ported (as in the arena); the area's camera collision is 4U's, no GU camera file.
- Test (switch on, both builds): walk camp -> 1 -> 3 -> 2 and back, map and labels in area 3, music / ambience there,
  both ballistae, supply rocket in area 3, cart from area 3; log lines "port: battlequarters: 4 areas for GU's ..."
  and "point list of area 3".

Its study stays with the port that made it: `monsters/4u/gogmazios/notes/stage.md` (and the "Arena"
sections of `monsters/4u/gogmazios/notes/port-checklist.md`). Its gimmicks (doors, cannons, Dragonator, cart, Demolisher)
are core code: `monsters/4u/gogmazios/module/stage*.c`, `module/stage_alias.c`.

## Dust colours (2026-12-20, not played)
The stage arc kept the dust palette of the Fortress (C). It now holds 4U's soil colour per area
(maps/4u/dunes_night/notes/dunes-night.md, Dust colours; the user's wish). GU's palette has three entries; the fourth area got its own (efl4u2gu.soil_palette).
