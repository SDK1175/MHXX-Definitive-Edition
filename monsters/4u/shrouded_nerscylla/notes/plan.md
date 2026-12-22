# Shrouded Nerscylla port: plan

Source: MH4U em096 (class uEm027, shared with Nerscylla em027). Target: GU Nerscylla's class uEm070_00, variant 1 (GU ID
0x146, arc `nativeNX/arc/enemy/em070_01.arc`). Process: notes/porting-guide.md, closest models: monsters/4u/tidal_najarala
(a 4U subspecies run by GU's class, the template of every tool here), monsters/4u/monoblos (the Dunes). Issue #21, one PR
(#23) with Tidal Najarala. Facts are read in code or data unless marked "inferred" (strong reading, not proven) or
"guess". Current version 0.1.15.

2026-12-14 supply box as in 4U (0.1.22, user rule; not played): 1062 / 11370 / 11371 take the 4U quest's box with its
start items and own delivery triggers (quest4u.box_4u, questData +0x58..+0x63); 1062's start Hot Drinks stay at the
start (no longer moved to delivery 1), the hubs no longer use GU's q11327 box. +0x58 stays 01 01 .. 04 04 on all three
(4U: time + subquest; 11371's group 4 now waits for GU's own mount / topple subquest that stands in for 4U's frenzy
one). Night Dunes: 4U's Hot Drinks kept (night_drinks 0 slots, Hot -> Cool not applied). 4U's Torch left out.

## Identification
- 4U emName: 27 Nerscylla, 96 Shrouded Nerscylla (no Apex). 4U class: only uEm027 (DTI 0x10b6900, size 36240, vtable
  0xe670ac; slots 39 0x79f380, 40 0x79f59c, 44 0x7a7200, 46 0x7a7944, 47 0x7a7e78, 48 0x7a7d3c, 50 0x7a848c, 51
  0x7a8540, 64 0x7a79dc, 66 0x7a946c, 77 0x7a8fe4).
- GU: Nerscylla = ID 0x46, registry index 126, arc em070_00 only (0x146 free). Class uEm070_00: DTI 0x18519d8, vptr
  0x17e92fc: slot 118 f9e3ac, 119 fa03e4, 125 fae550, 127 f9e580, 129 f9e6a0, 130 f9f158, 132 f9ee88, 133 f9f928, 170
  fa071c. Code f9e000..fb0800. Dispatchers 0 fa0988, 1 fa1c78, 2 fa44cc, 3 fa72b8, 6 fa7b08, 7 fac3cc, 10 facb70, 11
  fad564, 12 fa7988, 13 fae348.

## Assets, 4U vs GU
- em096.arc shares with em027.arc: AI table `enemy\em027\data\em027_cmd` (byte-equal), camera `e027_cam`, sound call
  `em027`, 63 waves. Own: model, textures 01 02 03 05 + 02_NM, 45 EFLs (em096_NNN = em027_NNN recoloured; 040 200 201
  204 are hers alone), MEF em096_0, bank + waves.
- Skeleton: 42 bones, same ids and parents, bind difference 0.0. Mesh groups 0-13, 50, 100 (GU's model has no 50; GU's
  parts state 4 hides it and slot 132 applies state 4 every frame, so it stays hidden).
- Motions: banks 0 / 2 / 3 / 4 hold em027's animations; GU em070_00 holds the same animations stored finer, frames equal
  in every shared slot (asserted): GU's tracks, her event blocks (`lmt.with_tracks`). Bank 4's slots 30, 31, 33, 34
  (0x41e 0x41f 0x421 0x422) are in GU's bank 4 too. Slots only GU has are filled (GU's class may ask for them).
- Attack, hit size, body data, dtbase: em096 = em027 after conversion (asserted in the arc tool), so GU's tuned files
  stay shared. dttune: 42 bytes differ (0x8e..0x11d, her hitzones), none overlaps GU's 7 retuned bytes: GU's file + her
  delta. Base HP 3900 in all.
- Arc order rule: every file must come before the EFL naming it (as in Capcom's arcs; an EFL before its own textures
  draws nothing). tools/build_em070_01_arc.py asserts it; a whole-arc check finds no effect naming a later file.

## AI table
em027_cmd has 23 groups (24, 107, 12, 1, 1, 2, 1, 0, 2, 1, 0, 0, 1, 1, 0, 0, 1, 0, 3, 0, 1, 0, 0), op-0x46 cases 27
x10, 96 x1 (g0 s2 s3 s6, g1 s106). Natives for em 96: 117 for both, none differ; closure with chains 159.
tools/build_em070_01_arc.py cmdtbl: her body of each switch; GU's language where the engine needs it (g0 s0 area move,
s1 patrol, s12 next areas through area_select, s17, g1 s83 s84, g20 s0); group 16 GU's (empty); op 0x87 (frenzy) keeps
its else body; 4U stage cases 17 / 18 -> GU 5; GU's extra scripts (g0 s24, g1 s107..126, area_act_tbl picks 107..114)
appended. Every native her table names reaches a GU handler (dispatch tables read, sn_disp2): 4U's 1/31 and 1/32 have no
GU case, but only 4U's own chains named them (no script does).

## Species tests: 4U's 40 against GU's 1
GU reads its variant byte in one place of this class (0xf9f3ec; fb04a0 fb0594 fb0684 are tests of em 71 / 72 in code
shared with Ahtal-Ka). 4U tests em 27 / 96 here, and what each one needs:

| 4U | What | Here |
|---|---|---|
| 79c81c 79cad4 79cd58 79e73c 79ec28 (13/1 13/2 13/3 2/33 2/35 2/36 2/43 2/46 2/47 7/10 7/11) | em 27 attack (0, 23); em 96 (0, 44) + (1, 45), or (1, 46) when W+0x42c & 0x2000 (slot 64: part 1 broke 3 times) | module/em070_01.c em070_01_atk on GU's attackEx; GU's twin of the bit is rec+0x3b5 bit 5 (0xfab7e0). Records 23 / 44 differ only in their hit volume. Record 45 alone carries a status (4U's and GU's alike): +0x10 = 0x40000004, 46 has none. Value 4 is on GU Najarala's rows (paralysis) and not on Rathian's (poison, value 2), so (inferred) her bite paralyses while the spike is whole. Her bite's status icon shows in game |
| 7a144c.. 7a1cc4.. 7a32b8.. 7a3a3c.. (7/4 7/34, 7/9 7/32, 7/50, 7/52 7/53) | uShell001 subtype 11 / 93, 13 / 95, 119 / 120 by rank | her subtypes differ only in effect group 72 instead of 38 (same element numbers) and in the burst they leave (below): data, GU's kinds stay |
| 7a1810 7a18d8 7a18e8 (7/5 7/33) | uShell012 3 / 38, 29 / 39, 60 / 61 | the same |
| 7a5b84 7a5be0 7a5c14 (0x7a5af0) | uShell001 15 / 96 under frenzy, 16 / 97, 12 / 94 | effect group only; GU has no frenzy |
| 79fe80 (0x79f9f8, reached by 7a5f34.. only, no script of hers) | effect (38, 14) / (72, 14) | not reached |
| 79ed34 7a0de0 7a0eec 7a216c 7a22f4 7a2618 7a294c 7a2c18 7a2d78 7a3064 7a97ac 7a888c | W+0x797e == 100 and em 96: speeds x size | no quest on the ROM has that value (her spawn bytes): not ported (inferred: DLC only) |
| 7a7abc (0x7a7a74, 3/12 3/13 3/15.. start) | this+0xca8 \|= 128 for em != 27, else 2 (the last case of a stage lookup 0xc0b4c8) | GU's twin is the byte this+0xb5f8 (values 1, 2, 3, 5, 6, 12 in GU's class, 4U bit n = GU value n); GU sets none here. GU's direct readers of the byte are 5, all in other species' classes (f05ae8 f05e14 f663e4 f8dd3c f4d9b8), none in common code or hers; 4U shows no direct bit test either, only sets and 2 clears (that nothing else reads it is inferred). So nothing in GU acts on it: not ported |
| 7a6838 7a6950 (0x7a6804), 797234 (0x796d94) | other monsters' numbers in a switch | not her test |

Outside the class, species 27 / 96 loads (3239c4 39232c 9431f4 998ba8 999008 8c2784 902010 9197c0 93188c 949634 91f754
9ed934 2171dc 6a2458 92c6b8 93d630): not read one by one; they are shared code with long species lists (inferred).

## Shells
GU's families: `em070_00_shell00` (kinds 0..14 by rank, 15..17, 18..35) = 4U uShell001, `shell00_02` (0, 1) = uShell001
16 / 97, `shell13` = uShell012, `shell01` = uShell003, the bursts. Her records equal Nerscylla's (uShell001 and 012 rows:
same life, scale, sound; uShell003 165 = 34, 166 = 37, 167 = 25, 214 = 213) but 216 against 215 at G rank: byte +6 56
instead of 61. So shell_data changes that byte, and all 4 family defs name her PEL. The families stay under GU's paths:
no quest has both monsters.
PEL list 2 by record id -> her EFLs (SHELL_FX): GU's em070_00_NNN = 4U em027_NNN (sizes and structure; 004 / 005 =
uShell001 16, 010 = uShell003 216), so her em096_NNN; id 1 (the shot's impact) = em096_202, 4U's G rank impact.
em070_00_500 and cm202_* stay GU's.

## Effects
- effect_set with intensity and SOLID_FILL as Tidal's, colour = the Dunes' (4U day map; GU has only that).
  gu_common_effects: GU's cm* effects where her motions are GU's, her em096_* stay. On the Dunes GU's common records are
  the same as Diablos', so they draw as there. Slot mode 1 -> end mode 1.
- Ground: 5 MEF records carry the ground flag; module/em070_01_fx.c places the remaining ones as Tidal's records and
  names the ground set: 501 (0x304, her fall dust qe006_001), 503 (0x422), 504 (0x421).
- Removed from her motions:
  - GU_FOREST: GU Nerscylla's own cm200_067 (PEL c records 150 / 151: 8 model units cm200_101, colour ff3a4f41 dark green,
    element ground word 0x20), which gu_common_effects had put into her walk 0/6 (151) and 2/25 2/26 4/8 4/9 4/12 (150):
    leaves on the sand. Her PEL c posts draw every set (em070_01_fx.c names a set only for her PEL u records). GU
    Nerscylla lives in forests; GU's Diablos on the Dunes has no such record (his walk: cm202_001 / 002). Where GU's
    motion has nothing else, her 4U effects stay (4/9 4/12: qe006_010).
  - GU_DROP: cm202_006 (250) out of 0x421 / 0x422; GU's commons cm202_021 (31, frame 2) and cm202_020 (30, frame 51) out
    of the discovery motions 0x3d / 0x3e (bank 0 slots 61 / 62; posted with no ground set, every ground's elements at
    once: a glitter on the ground; discovery = script 5/0, action 2/0, then 1/2 motion 5); her 4U turn dust em096_040
    (record 50, motions 6 / 8, posted from frame 7 / 20 on her ground at every turn, cream after the x2 bake) out of both
    turns.
- Dig-in 0x421 (bank 4 slot 33): 4U posts qe006_010 (record 504, ground flag) at frames 47, 76, 106 (em096_4 events):
  three bursts of sand on her ground (set 3 = elements 0x22: the soil-coloured dust). KEEP_4U keeps 504 (deviation
  from the rule "GU's effects on the same animation", by design decision). Burst 0x422: 4U's 502 (frame 0) / 503 (86)
  (em096_200) and em096_008 / em096_036 at 41 (purple / dark red: her miasma).
- Travel under the ground (3/37, 3/39): neither game posts anything there (motion 1 has no events in em096 or em070_00;
  4U 0x915da0 and GU 0xfa6b74 read through, no effect call; 4U's burrow effects are on the dig-in and the burst,
  motions 0x421 and 0x422). So nothing plays while she travels, as in 4U (decision).
- Ruled out for the travel: GU Diablos' ground trail (0xa4a58(this, 2), element 1400 of list 2). Facts found: GU's
  setAction bookkeeping 0x755b4 ends this trail on every action set (0x757fc calls 0xa4a14), and her travel re-sets its
  own action when it re-aims (3/37 -> 3/37, 3/39 -> 3/39); GU's per-frame trail code (0xa4878) otherwise ends a trail
  only on arrival (rec+0x1f0 below 1.2e-7), on its 3600-frame timer, or in categories 11 / 14 / 12-255 (0x7ff90). Her
  travel plays motion 1 (her standing idle, joint 0 at +357..372 over the model origin) with joint 0 about 740 below
  her origin, so GU lowers her whole model by about 1100 in the travel; anything on her model sits that deep (inferred).
  GU's post: 0xa3e98 -> 0x6ff74(this, 2, 1400, req), req+0xd0 = vt+0x130(this) = this+0xfd0 (0x6be88), the same slots
  in her vtable and Diablos' (116 / 76 / 253). Also ruled out: GU Diablos' dig-in sand (record 370 em007_00_000) and
  eruption (em007_00_004 as 1402 / 1403) in place of 4U's.
- Brightness: 4U's Intensity 1 baked x2 into the soil-multiplied grey gives qe006_010 (255, 230, 162), em096_200 (252,
  198, 140): yellow in game. DUST_1X draws qe006_010, em096_200 and her fall dust qe006_001 at 1x ((147, 115, 82) /
  (126, 99, 70), close to GU's Dunes sand elements of cm202_002 (159, 127, 95)) through efl4u2gu's opt-in spec key
  intensity_skip (default unchanged: Tidal's and Monoblos' outputs are not touched). Their units are alpha-blended at 1x;
  4U draws them at 2x / 4x.
- Night Dunes (2026-12-20, the user's screenshots on 6.1.0-pre.2): the dig-in cloud glowed white, the burst's was light
  tan: their units carry intensity 2.0 (+0x20; GU's own dust 1.0). A dark tint was rejected; the user wants 4U's colours.
  Her five dust files (em096_040 / 200 / 201, qe006_001 / 010) now take GU's stage palette per area
  (efl4u2gu.dust_to_palette), which holds 4U's night soil (maps/4u/dunes_night). Shapes unchanged. Untested in game.
- Grey chunks: hide_grey_models 'chunks' hides the grey chunk model units of qe006_010 (dig-in, entry 2) and em096_200
  (burst, entries 8 9 11 21 22), and by the same rule those of em096_102 (entry 1; 4U code posts 1031 / 1032),
  em096_201 (entry 3), qe000_000 (6 entries; code post 1012) and qe000_001 (5 entries; code post 1004). GU draws them
  near white (issue #6).
- GU's web line sound (0xf9f2ec, slot 130): variant 0 only in GU; two mid hooks let it run for her. 4U has no reader of
  its state byte in the class (inferred: GU's own addition); deviation from 4U, by the rule "GU effects on the same
  animation".
- Verified in game: dig-in dust sand-coloured, no white left; no discovery glitter; nothing during travel.

## Routes
4U stage 18 (night Dunes) = stage 17's data. Areas 4, 5, 7, 10; 4-5, 4-10, 7-10; stay timers 120 / 120 / 240, 120 / 120
/ 300, 120 / 120 / 360, 30 / 30 / 60 s; sleep 5, eat 4 (slot 66 0x7a946c). GU's map 5 points name her group 16 and have
an exit for every 4U hop, so all her steps exist on GU's stage (asserted). GU Nerscylla has no map 5: records built from
GU Diablos' shapes, her values (routes_em070_01.py). Eating row: GU Nerscylla's own (eating verified in game). No
area_patrol for map 5 (GU's has none for its map 7 either).

## Quests
Only her 4U quests, at 4U's places: caravan quests -> village, guild quests -> hub.

| ID | 4U | Placement | Template | Rows HP / attack / other | Subquest |
|---|---|---|---|---|---|
| 1062 | m01014 | village ★10 G | q1012 re-staged 2 -> 5 | 51 / 97 / 85 | slay 8 Bnahabra |
| 11370 | m10902 | hub G3 | q11327 (a plain G3 hunt on the Dunes), base q11332's Nerscylla | 102 / 110 / 96 | wound hide (code 3) |
| 11371 | m10914, two of her, one after the other | hub G3 | same | 81 / 110 / 96 | mount and topple twice (GU q927) |

- Small monsters q605 (GU's Dunes set of Apceros + Bnahabra = 4U's list).
- Start box, village: one Map (q1002, q1012, q1036 hold one, while 4U's hub quests m10902 / m10914 hold 4, so the extra
  3 go), the rest in the first delivery. Hub: q11327's box, 4 Maps for 4 players and nothing else at the start.
- Not ported: m22003 (Arena Grudge Match, fixed gear). No DLC extdata read: her event quests, if any, are unread.
- Removed copies: village 1063 / 1064 and hub 11369 (copies of m01014) are gone; the internal setEmMain names in 11370 /
  11371 changed with the renumbering.

## Hitzones, parts
dttune rows at file +0x8c (normal) and +0xdc (second table), 10 B: cut, impact, shot, fire, water, thunder, ice, dragon,
stun, exhaust. 4U em096's bytes through her delta on GU's file; GU's retune of row 3 (cut 65 -> 60, 4U em027's and
em096's 65) stays. Names by the bones' places in the bind pose:

| Zone | Bones, part | Cut / impact / shot | Elements, table 1 -> table 2 |
|---|---|---|---|
| 0 head and fangs | 1, 130-133, part 0 | 50 / 65 / 45 | fire 10 -> thunder 15, ice 5 |
| 1 back with the spike | 145, 142-143, part 1 | 28 / 35 / 35 | fire 15 -> thunder 25, ice 5 |
| 2 middle of the body | 0-1, part 2 | 36 / 36 / 35 | fire 15 -> thunder 25, ice 5 |
| 3 abdomen | 141-144, part 3 | 60 / 45 / 35 | fire 15, thunder 15 -> thunder 15, ice 5 |
| 4 front arm tips | 4, 5, 8, 9, part 4 | 20 / 30 / 20 | thunder 5 -> thunder 5, ice 5 |
| 5 upper legs | 2, 3, 6, 7, 10-12, 14-16, 18-20, 22-24, parts 2, 4, 5, 6 | 35 / 30 / 25 | fire 10 -> thunder 20, ice 5 |
| 6 lower legs | 12-13, 16-17, 20-21, 24-25, 40, 50, 80, 90, parts 5, 6 | 28 / 30 / 20 | fire 10 -> thunder 10, ice 5 |

The second table comes when part 2's counter (GU 0x9d428) reaches a value of the data block, by rank (0xf9f200, all 7
rows; shared with Nerscylla, whose second table raises ice instead). Part 2 is the worn hide (inferred: slot 132 shows
parts 1, 2, 4 as broken, and 4U's rows for part 2 change mesh groups 2..5). So with the hide on she is weak to fire,
without it to thunder. Body volumes are GU's file.

## Armor, weapons
- Armor: 4U Nerscylla Z (models 434 / 435), template GU Nerscylla X, defense 92 / 50 -> 123 / 75 by the X sets' ratio.
  Skills as 4U. Colour 4U's 0x13 (6a648e), on every piece in full: tools/armor4u2gu.py --opaque-tint (build.py) gives
  the tinted (symenv, type 3) material of her chest and arms GU's plain FTransparency.
  - Cause: every piece's tinted material is the same byte for byte (states, constants, slots; texture indices aside)
    except its FTransparency function: FTransparency on helm, waist and legs, FTransparencyAlpha on chest and arms (both
    sexes, both classes), from the templates of Capcom's conversions (GU's own Nerscylla X 330 / 331 has the same split;
    its dye 0x29 is near white, so it never shows). The series colour reaches all five pieces alike (GU's per-part armor
    classes share the getter 0xcf428 / 0xcf44c: series +0x80 / +0x83 = file +116 / +119, ArmorColorData only when +0x7e
    / +0x81 is set). With FTransparencyAlpha GU weights the colour by the albedo alpha, which in a converted 4U texture is
    4U's specular mask (about 0.1 under her tinted material; inferred), so chest and arms came out cream.
    --opaque-tint (opt-in, tools/mrl_build.py set_function) selects FTransparency on tinted materials whose 4U source is
    BSSolid. Other packages: the default path is unchanged (Tidal's f/432 body rebuilt byte-equal; Tidal's armor stays as
    it is). Verified in the smithy: all five pieces match.
- Weapons: 9 lines, each first weapon forged from its 4U upgrade recipe (first_upgrade; IG added to it). Raw and element
  scaled to GU's level per class (weapons4u.gu_scale; the earlier ports keep 4U's): her 4U 180..260 stood against GU's
  about 310. Sharpness: mKireType holds GU's nearest rows (KIRE_NEAR, the fallback), and her 14 weapons on them read
  their own 4U row through the core (KIRX, the hook on 0xf4724; notes/gear-weapons.md section 6). Silent Eye (4U 38,
  ends at 400) keeps GU row 38, GU's copy of that entry, equal up to 400.

## Limits (notes/porting-guide.md)
- Armor "listed" bits: her head record is 576, past the save's bits: module/gear.c keeps it in the mod's store (keys
  0xf001.. by part, 80 bits per part, i.e. 20 records; tools/test_save.py test_bits). GU's arrays are not touched.
  Weapons have 160 records per class, the most is 105.
- Hub quests loaded: 814 GU + 33 of the ports against the loader's cap 864 (inferred,
  monsters/4u/stygian_zinogre/notes/quests.md); the list is 1509 + 36 appended, cleared map 4096 bits.
- monsterName second list: 222..225 left (Monoblos took 221). Sharpness: full (KIRX past it). Data pool 308 KB of 512
  (the build's own line says 260 KB when a worktree has no build of Stygian's data). Notes 132 (even: bound 132, padding
  record kept).
- Per-unit module state: N_UNITS 4, a gone unit's slot reused (two units of hers can run at once, e.g. 11371).

## Deviations
1. m10914's frenzy (spawn byte +0xF 1) and its subquest "suppress the frenzy": GU has no frenzy; GU's mount subquest
   instead.
2. Night Dunes -> GU's day Dunes (Cool Drinks in the box).
3. Group 5 / 7 break rewards and carve point 1 (the worn skin's Gore Magala parts): GU's Nerscylla dropped them, GU's
   record has no cond; so has she.
4. Her skin's normal map: the 'blend' / 'solid_at' templates have no slot for it.
5. Weapons scaled. Sharpness: none left (KIRX); with a core without that hook, the nearest GU rows.
6. GU's web line sound; GU's common effects (not GU Nerscylla's forest debris cm200_067, not the discovery commons);
   4U's dig-in dust kept beside GU's; her turn dust removed.
7. Ground records do not ride the joint.
8. The grey rock chunks of her dig-in and burst dust are hidden (GU draws them near white), as on Black Gravios,
   Dalamadur and Stygian Zinogre (issue #6); her dig-in, burst and fall dust are drawn at 1x brightness.

## Open
- Spawn positions on GU's Dunes: 4U's floats, area 7 (2650, -275, 597), area 4 (-74, 119, 1743): the geometry is
  inferred to be equal (Monoblos' quests stand on it); no wrong spawn seen in the tests so far.
- Logs: prefix `snport:` (per-unit diag lines).

## Nachtrag 5 (0.1.23, 2026-12-16, not played)
Routing through tools/routes4u.routing_scripts with class_const('em096') (C): Dunes area 4 from 10 -> 5, from 5 -> 10,
else 5 95 / 10 5, as 4U's came-from switch.

## Nachtrag 6 (0.1.24, 2026-12-16, not played)
Arrival: g20 s0 = GU's walk-in ops, then 4U em096's g20 body (call s21 kept). Corrected in Nachtrag 10 (0.1.27, C):
the own points 1 4 5 7 9 17 of g1 s44 are only in its stage-2 / stage-3 cases (Sunken Hollow, Primal Forest); her
Dunes case (stages 17 / 18) is `14 15` alone, so her data file carries no OP4U (tools/leave4u.py OWN_POINTS_FOR, which
had her by mistake: her arc build failed in ai4u.check_own_points from Nachtrag 6 to 10). Reach assert; 1/31, 1/40 only from think group 16 (GU never starts it): BUILT in the core
(Nachtrag 9, 0.1.26, not played: module/frenzy.c frenzy_think, 4U's 0x94b848 at GU's think choice 0x82a9c).
