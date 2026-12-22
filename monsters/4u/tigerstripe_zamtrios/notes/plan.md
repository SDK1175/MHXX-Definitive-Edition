# Tigerstripe Zamtrios port: plan

Source: MH4U em092 (class uEm022, shared with Zamtrios em022). Target: GU Zamtrios class uEm067_00, variant 1 (GU ID
0x143, arc `nativeNX/arc/enemy/em067_01.arc`). Arena: GU Dunes (stage 5) = 4U Dunes day (stage 17), design decision.
Phase 1 study: [phase1-variant-map.md](phase1-variant-map.md). Process: notes/porting-guide.md. Facts are read in code
or data unless marked "inferred" (strong reading, not proven) or "guess".

## IDs (allocations.toml)
| what | value | note |
|---|---|---|
| GU ID | 0x143 | em 67, variant 1 (GU ships only em067_00) |
| registry index | 138 | after Gogmazios 137 |
| save slot / name entry | 106 / 106 | `dummy2` |
| Notes entry | 124 | |
| quests | 11493 | 4U m10821 "Grand Finals Confrontation" (free: no file, no list entry). m10830 "Advanced: Tiger-sharq" not ported (frenzied spawn: GU has no frenzy) |
| quest board slots | 1011048 / 1011049 | DUMMY placeholders (group 127), chosen as for Gogmazios (notes/stage.md section 8); not in the event download catalog |
| stand-in | 0x43 | |
| materials | 2986..2990 | 4U 1357..1361: T.Zamtrios Shard, Piel, Grandfin, Sawtooth+, Tailbrand |
| file IDs | 0x10740..0x10755 | 15 + 2 own files, carves 0x10751..0x10755 |

## Registration and arc
- allocations.toml entry; build.py `gu_class` (registry DTI = the donor's, checked against MHGU_Editor dti.pkl: index
  56 = uEm067_00), optional ui_icon (donor's), no class registration: the registry entry reuses GU's class, the module
  only holds hooks gated on `variant == 1`. Notes bound 0x55FF3C = count - count % 2 (odd counts fine); data-file header
  name compared on its 16 bytes (port.c); TEST_SWAP_PORT (test swap to any ported monster). Gogmazios' build output
  byte-identical.
- Arc (tools/build_em067_01_arc.py, build steps dt / arc / pack): own model / textures / materials, XFS (GU states
  filtered), 4U motions, camera, EMC, effects (tools/efl4u2gu.py effect_set), sound (tools/snd4u2gu.py
  monster_entries), bodydata (GU - 2 records), dttune (GU + 42 bytes of 4U deltas); the rest shared from em067_00
  under its paths / IDs. Gogmazios outputs byte-identical after the converter refactors (arc, manifest, FILE section).
- Diagnostics: module em067_01_diag.c (hook 0xf78f98, "tzport:" action / motion log), tools/tzreport.py.
- Materials: body / fat body = 4U E0 materials with their sphere maps (GU em019 E0 template; with the plain template
  the puffed belly drew black).
- Findings from the build:
  - LMT events of 19 em092 motions name MEF id 1100, which em092's MEF lacks (4U's resolution not traced).
  - em092_200 EFL is in no MEF record (4U code posts it): Phase 3.
  - 4U tExtendMap (body / fat body) has no slot in the plain GU templates (the E0 template above has sphere maps).
  - group 50 (eye + m03_virs) shown by 4U under condition 10 (not traced), hidden here as in GU.
  - 4U material animations (2 x 15 frames on body and fat body) not ported: GU's class asks for none.
  - fat body material type 1 (GU's rename) is inferred.
  - GU's own-bank requests 212 / 220 / 221 / 230 have no em092 wave group: silent if GU's code posts them.
  - qe006 / qe013 effects ship under the same 4U paths in Gogmazios' arc (Battlequarters soil) and here (Dunes soil):
    in a quest with both, the first arc loaded wins.
- Area data (a guess at first): GU uses Zamtrios only on stages 9, 14 and 20 (questData scan); its area_link /
  area_select / area_patrol / map_info may not cover stage 5. Resolved in area-move.md.

## Phase 3: behaviour gaps (only where GU's variant-1 code differs from 4U)
1. Exact walk of em092's EMC (not the heuristic tokenizer): which gap actions are reachable (missing-actions.md).
2. Shells: uShell012 subtypes 40..43 (+ the 2100 range rule), uShell016 subtypes 40 / 48 (shells.md, blast.md).
3. Gate the CAT2/7 tremor (GU f6e5c8) to variant 0: done, module em067_01_gaps.c, hook 0x48c4f0 skips the 2/7 tremor
   post (return to 0xf6e5cc) for variant 1, as 4U.
4. The reachable missing actions (7/77, 7/78, 7/200, 7/201, category-3 ledge chain) and effects (effect-manager id 8,
   uMhEftCtrl000 (13, 68), 0xc0aa20 skip).
5. Multiplayer: hooks only adjust GU's own code paths; damage stays on the controlling machine; check each shell.

## Phase 4: content
- Shared tools (Gogmazios outputs byte-identical: every gen/*.sec, gear_hooks.txt, 16 quest files): tools/items4u.py
  (materials, break rewards, 4U text readers msg4u / gu_text), tools/notes4u.py (Notes entry, text base from
  [monster.append] notes_text), tools/quest4u.py (4U quest text / rewards, GMD writer, v1.4 arc layout).
- NAME (4U emName[92], 5 languages), Notes entry 124 (4U emExp[92], no tips page, type 6, threat 6, after Zamtrios,
  unlocked by 11493).
- 4U content data: content-data.md.
- Quest stat rows (also fixed Gogmazios' quests): 4U +0x34 = {u16 size, u8, HP, attack, other, u8, u8} (spawn copy
  0x68aa30 -> work +0x414..+0x416; HP 0x934084, attack 0x922d48, defense 0x922d78); +0xE8 = board icons.
- items_em067_01.py (ITEM: 5 materials, 4U prices, GU Zamtrios categories; BUI: 4U groups 0/2/3/4/5 -> GU conds
  10/20/30/40/50, 4U group 1 = frenzy crystals left out), hagi_em067_01.py (own carve files s0..s4 in the arc, IDs
  0x10751..0x10755: 4U body table, 4U shiny table in both GU shiny sets).
- build_em067_01_quest.py (11493: template q0011111 G1 Dunes; 4U spawn area 4 (-996, 57, 2142) = GU m05a04d floor y
  57.2; rows 60/100/82 = GU rows with the same values; subquest code 2 = top fin; rows A / B from 4U, row B's 0x8003
  list as condition 2 (monsters/4u/g_crimson_fatalis/notes/plan.md section 10); slots 2 / 3 the template's G1 coin tables;
  board icon = Zamtrios'). Clear rule +0x1d = 0 (one hunt): the two-hunt template's 1 made the clear check wait for
  objective 1 too. Ruled out: quest type 1 (no effect).
- Open: no small monsters (4U spawns Bnahabra and Hermitaur, the text names them; GU has no Hermitaur); boss byte 8 = 2
  and size table 5 copied from GU's G Zamtrios hunts (meaning not traced); capture rewards not looked at.
- Gear (tools/gear_em067_01.py on the shared tools/gear4u.py + tools/weapons4u.py; Gogmazios' gear sections and
  gear_hooks.txt byte-identical after the move):
  - armor Zamtrios Z (series 1289 / 1290, template GU Zamtrios X 851 / 852): defense 86 / 46 scaled like Zamtrios X ->
    104 / 62; FreeElemnt (no GU tree) dropped; Meaty Piel -> Meaty Hide+; level-row Hyper Zamtrios Piel -> T.Zamtrios
    Piel; scraps Heavy T.Zamtrios Scrap (GU's rule, tools/gear4u.py; was the template's Heavy Zamtrios Scrap); models
    436 / 437 (tools/armor4u2gu.py). Armor dye = 4U record +19 (gold 0x36; the Zamtrios X template's icy 0x0b made
    it silver; Gogma -> 4U's 0x29).
  - 19 weapons (Kiranico's 17 + Carnelian Lance -> Crystalis), own lines (create, then upgrades); Paralysis (Lance's
    hidden 4U value made visible); bows from Kiranico's page data (Blast arc shot, Spread/Rapid charges, coatings Power
    / Poison / Para / Paint); IG Culldrone; recipe substitutes: Rhenoplos Bone -> Large Herbivore Bone, B.Tigrex
    Hardfang -> Tigrex Hardfang, Dire Blastheart -> Tigrex Mantle (Black Diablos' and the Desert Seltas Queen's
    materials are theirs since 2026-12-14: gear_em067_01.py OTHER_PORTS); 13 4U sharpness bars appended.
  - sounds: each 4U weapon arc holds its line's parent set (Lance 90: lan049), GU ships them all: mSrqrNo = that set (44
    / 55 / 49 / 35 / 43 / 30 / 38 / 21 / 12), no sound arc written (GU's unused snd/090.arc left alone).
  - motion sets (pl_wNN at the 9 model numbers) all point at existing gNN arcs: no PWLF fix.
  - converters extended (Gogmazios' arcs byte-identical): armor4u2gu ships 4U env textures GU dropped (env_p052 /
    env_p076) and has the weapon converter's relaxed template match; weapon4u2gu ignores MRL params whose texture index
    is past the list (a float misread as a slot); mod4u2gu reads 4U vertex format 0x43FB3015 (2 weights + tangent, 32
    B; 600 4U weapon arcs use it).
- Not ported: the four other-line weapons whose recipes use a TS material (SA Vermilion Bloodaxe, HH Crabby Castanet,
  Parahazard Call+, event Hunter Master): their lines are not in GU.
- Music: 4U has no battle theme for em 22 or em 92 (ROM sound/bgm/battle: no bgm_em022 / em092), so 4U plays the area's
  battle music; GU's theme selector 0x4e60d4 sends em 67 to its default branch (stage theme, jump-table entry 55 =
  0x4e63c4) as well: Tigerstripe on the Dunes plays the Dunes battle theme in both games.
- Gogmazios' board slots 1011009 / 1011003 are in the event download catalog 0x1595e98, so a save holding those
  downloaded events may clash with the renamed entries (not verified; not changed).

## Verified in game
Spawn through the stand-in, own files served (including carves), carves, break rewards, gear in the smithy (models),
Notes entry, the kill completing objective 0 (9/143 -> 29).

## Open
- Quest 11493 must be built at full HP (row 60); a test build used HP row 0 (5 %).
- Remove the tally diagnostics (module/main.c stats_add / stats_exit) before a release.
- Board icon (needs the HD UI files).
- Tests still to run: the two-instance multiplayer test.

## Nachtrag 5 (1.1.12, 2026-12-16, not played)
As 11370's intruder on the night Dunes (m32) he moved on his own arc's day records (4U stage 17), whose hops differ
there (stage 18: 5 -> 3 = 2, 7 -> 3 = 1). Now maps/4u/dunes_night [port_routes] em067_01 (own, donor em067_00 = GU
Zamtrios' move types and donor_index, files GU Diablos' as in his arc, sleep 3 / eat 4: uEm022 slot 66 0x75a800 ->
0x75d294 for em 92, stage 18 0x75d2f0 / 0x75d328, C) and tools/leave4u.py PORTS (0x143, 32, em092, 18): 4U's exit /
entry points and spots there.

## Nachtrag 6 (build check only, no data change)
Arrival: Capcom's GU kinds already carry 4U em092's arrival (kind 5 s186 -> s102, kind 17 s187 = 13/9; asserted in
build_em067_01_arc.py arrival_check, C). 1/69, 1/77 (think group 16): BUILT in the core (Nachtrag 9,
1.1.13, not played: module/frenzy.c frenzy_think, 4U's 0x94b848 with his class's able test at GU's think choice
0x82a9c). OPEN: 2/32 (4U's leave script g1 s140).

## Ground set of his motion effects (2026-12-20, not played)
User, 6.1.0-pre.2: orange slime at his front paws as he walks. Steps 507 / 508 (qe006_020) drew their plain, wet and lava
sets at once (C: record mask -1, no request set). Tidal Najarala's PSL hook (em068_01_fx.c em068_01_psl_c) now gives his
records 4U's set for the ground under him; on sand no posted record is left without an element (C, data).

## Dust on the night Dunes (2026-12-20, not played)
As Shrouded Nerscylla's intruder there his own 4U dust takes 4U's night soil per area (efl4u2gu.dust_to_palette keep=True;
module/efx.c efx_soil_c); every other map keeps the old colours. em092_010 (soil and grey mixed) is not converted.
