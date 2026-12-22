# Great Jaggi (4U em015): what his 4U class does (study, 2026-12-14 night)

C = read in 4U code / data, S = strong, G = guess. Tools: tools/disp4u.py (slot 44 dispatch), tools/emc.py (AI table),
tools/emdata4u.py. Nothing here is built into code yet: his own class em093 is the next phase (notes/plan.md).

## AI table (em015_cmd, C)
- 21 groups with scripts; op 0x2a stage cases 4U stage 1 / 2 / 13 / 17 (Ancestral Steppe, Sunken Hollow, Everwood,
  Dunes) -> GU 11 / 254 (the Sunken Hollow alias) / 250 (Everwood) / 5 (build_em093_arc.py STAGE_CASE).
- 4U-only ops GU's interpreter does not run: 0x03 x60, 0x06 x48, 0x5d x10 (C, the arc build's count). These are his
  area moves and checks: they need class code (Dah'ren Mohran's em092_area.c way, or core area4u.c AR4U sections via
  tools/leave4u.py). Until then the arc runs on GU's Great Maccao class (package.toml gu_class), which does not run
  them (G: he stays in his area or uses Maccao's own leave logic).
- No pack opcodes in his own table (C, the study's emcops.py run).

## Action dispatch (slot 44; disp4u 0x1ca = category, 0x1cb = number; C, scratch gjb/dsum.py)
Handler (motion / attack records as the study read them, S where marked):
- cat 0 (0x717c28): 0..2 -> the common idle 0x91672c; others none
- cat 1 (0x71a750): 3 -> 0x718ca8; 4 / 15 -> 0x718e44 (0 / 1); 16 / 17 -> 0x718f1c (0 / 1); **40 -> 0x718fec**
  (the howl that calls Jaggi, S: attackEx 11..13, camera event 0x93457c); 41..43 -> common 0x922cd8; 44 / 45 ->
  0x71917c (0 / 1); 1, 2, 5..8, 10..14 -> the common idle
- cat 2 (0x71a354, moves / turns, 32 numbers): handlers 0x717d8c (variants 0..11), 0x718020 (0 / 1), 0x7180e0 (0..2),
  0x7182f0 (0..6), 0x71860c (0..4), 0x71877c, 0x718998; 23 -> the common idle
- cat 3 (0x718b08): 0 / 6 -> 0x716d7c; 1 -> 0x7171ec; 2 -> 0x717550 (attack 14); 3 / 7 -> 0x7177dc; 4 -> common
  0x922cd8; 5 -> 0x717a34
- cat 7 (0x71aedc, attacks): 0 / 7 -> 0x719284; 1 -> 0x7195a0; 2 / 8 -> 0x7196ec; 3 / 5 / 11 -> 0x719990; 4 / 12 ->
  0x719bac; 6 -> the common idle; **20 -> 0x719d54** (multi-step, motions 37 / 38: a jump or leave, S)
- cat 10 (0x71b07c): reactions through the common 0x9197c0 with per-number tables (7, 8, 20, 21, 27, 29..32, 37, 42,
  43, 68, 69, 82, 96..104, 110, 112, 148, 155, 161, 167, 169, 171, 173, 180, 181, 187..190, 197, 210, 217, 225);
  others -> 'bx r1' (the caller's)
- cat 11: common 0x9197c0, default table + 7 / 16 / 18 / 38 / 41; cat 12: 0 -> 0x7182f0 variant 2, 1 -> common
  0x922cd8; cat 13: 0 -> 0x933e60; cat 6: none
Which attack each handler is (hip check, bite, tail spin, pounce): OPEN (S from motions only; a 4U video check first,
the maintainer trusts footage).

## Pack and the howl (C unless marked)
- 4U pack kind 6 (0x6834b4) for em 15 / 56 / 57; descriptor 0xf3de90 names leader em 15. GU kept the pack system;
  GU's Jaggi pack kind 3 names leader ID 0x35 (S: Capcom's dropped Great Jaggi ID).
- His own class calls no pack function; the Jaggi call them (slots 39 / 40). The howl 1/40 brings none: the call
  is 1/10 -> 1/12 (slot 47 0x71ba6c, its only spawner calls 0x71bc10 / 0x71bc60 -> 0x68251c).
- The call creates nothing (C, 2026-12-20): 0x68251c wakes waiting records (byte a == 3, 0x68dd20) of the quest's own
  small set in HIS area, at most 2 Jaggi + 2 Jaggia; no waiting record there = the howl brings nobody. GU 0x5ebb4 /
  0x6a4d8 / 0x6b0d8 are the same code. Both run under unicorn on the real quest files, same result per area:
    235 (m00208): area 3 two Jaggi, 4 and 8 one of each, 9 two Jaggia     10136 (m10110): area 3 two Jaggi
    745 (m00713): 1 and 5 one of each, 3 one Jaggia, 4 one Jaggi          10452 (m10415): 4 one of each, 9 one Jaggia
    236, 351, 845, 10137 (he is an intruder): none in any area. His first area 6 on the Steppe has none either.
- A called Jaggi's entrance: 4U slot 54 (0x8658cc / 0x868cac) has a point per stage and area in code; GU slot 137 ->
  0xb577c reads the map's point_pos records (flags 0x78000, group 24), which maps 11 and 5 have in every area of the
  list. GU's point differs from 4U's on Steppe area 9 (4U -1736, 110, 1954; GU 4397, -261, -3489). Untested in game.
- OPEN for the user: em_id 0x35 (GU's own pack would accept him) or our 0x5d (needs a hook at GU 0x62e24 / the
  descriptor). 0x5d is allocated; nothing in code depends on it yet.

## Data (C)
16 attack records (no shells), 9 hitsize groups, bodydata 18 / cambodydata 14, 3 materials, 20 meshes, 34 bones, 63
waves; break groups 0 (capture) / 1 (frenzy row) / 2 (head: part 0, count 3, emd word 32); quest m10110's sub "wound
the head" = 4U group 2.
