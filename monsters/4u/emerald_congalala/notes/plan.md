# Emerald Congalala port: plan (from 2026-12-05, issue #75)

C = read in code / data, S = strong, G = guess. 4U = MH4U v1.1 (em 18, class uEm017 shared with Congalala em 17),
GU = MHGU 1.4 (Congalala em021, class uEm021_00; he runs as its variant 1, ID 0x115). Details: `4u-sites.md` (every 4U
em-18 site and its GU twin, how they were found), `shells.md` (his shell family, effects, sounds).

## 2026-12-15 AI audit fixes (0.1.4, PR 89 Nachtrag 3, not played)
tools/ai_em021_01.py docstring (0.1.4) has the details, C: 4U's em-18 g1 s16 / s17 / s52 (GU stubbed them, so 4U's
g0 s4 / s17 picks did nothing), his 4U patrol g0 s1 on his maps (GU 11 / 254; weakened route walks = GU's patrol to
his sleep spot), arrival stays GU's (4U's has an action only on stage 13, no quest of his there). New assert: every
action 4U's em-18 table starts on stages 1 / 2 is reached here, but the frenzy start 1/68 / 1/72 (core) and 1/90
(GU has no such action: Deviation kept).

## 2026-12-14 supply box as in 4U (0.1.3, not played)
User rule "supply box as in 4U": every quest (village and hub) takes 4U's box via quest4u.box_4u (C: 4U's start box,
its deliveries from 4U's trigger records at quest +0x0C / +0x14, questData +0x58..+0x63 always written). The hub's GU
template boxes (supp_tpl q10543 / q11226 / q11361) are gone. Torch is left out (GU has none); 740 unchanged (4U's box
was already only a Map). Hub boxes now hold 4U's 4 Maps, Recover S, Nulberry, Deodorant, EZ items etc.

## Identification (C)
- 4U em018.arc = em017's files + his own model / materials / textures (MOD, MRL, BM, NM), MEF em018_1 (ids
  2000..2004) and two waves inside em017's bank. Attack, hit, body, camera body and visibility data = em017's;
  dttune differs (dt step).
- His 4U model is not a recolour: the crest hair is up to 65 units longer, aabb +Z 350 -> 403. The user's choice
  (2026-12-05): "4U-Form, scharf" = his 4U shape with GU Congalala's fur detail (build_em021_01_arc.py).
- `tools/xref.py 4u em 18` lists the class's em-18 tests; each has its GU twin in `4u-sites.md`.

## AI and actions (module/em021_01_moves.c, C unless marked)
- His AI table: 4U em017_cmd's em-18 arms (tools/ai_em021_01.py; 7/21 / 7/22 -> 7/10 / 7/11, the same 4U handlers).
- Remapper dd1f88: the 4U lines GU dropped (1/58, 7/62 / 7/63, 7/19 -> 7/18 / 7/64, 7/20 -> 7/7 / 7/65).
- Category-7 dispatcher dd95b0: 7/19, 7/20, 7/23, 7/62..65 run GU's twins of 4U's handlers with 4U's arguments.

## Shots (module/em021_01_shots.c, tools/shots_em021_01.py)
- His own copy of family 161 (file 0x10e89) through the core shell swap, new kinds 15..23: dung mode 2, gas 2 / 4 /
  5 / 6 (4 / 5 / 6 inflict blast, S from 4U's records), the green fart gas x0.65, the gas blobs.
- The 3-ball dung fan (sides +-45 / +-45 / +-10 / +-30 by mode), the frame-33 fan in 7/0 / 7/1, the death gas (kind 6
  = death gas when work+1 == 4, else GU's kind 11).

## Quests (tools/build_em021_01_quest.py docstring for every source)
740 (village, Sunken Hollow), 10554, 10555 (hub, Sunken Hollow), 11261, 11262 (G, frenzy partners, Ancestral Steppe).
Furious Rajang (em 112) dropped from 11261's intruders (no GU twin), the rest scaled to 100.

## Deviations
- G-rank end at frame 250 is GU's; side dung balls sound like the centre ball; blobs have no effect / sound.
- Death gas without 4U's motion-0x30f test (S: GU's death script plays 0x30f for variant 1).
- One HP row for the two bosses of 10555.
- Gas 3 / 6 spawn from GU's joint 140 (GU's change, kept).

## Open (a test tells)
- Nothing played. Log lines `ecport:` show remaps, category-7 actions and every shell post.
- Whether GU's tied SE numbers 207 / 210 reach GU entries 143 / 146 (S): gas 4 / 5 / 6 should sound like a blast.
- The look of the converted 4U gas effect model; the r182 hit size of kinds 20 / 21 (G).
- The pink shimmer on his fur the user saw (test 2026-12-06): the albedo per group equals 4U em018's, the GU hair /
  body materials have no colour animation and grey specular; 4U em017 / em018 hair and body DO have a 15-frame
  albedo flash to 0.752 0.72 0.88 (lilac) that GU's Congalala dropped. Which moment shows it in our game needs the
  tester (when: after the crest break, enraged, in light?).
- Hard colour edges on flank / hip (user test 2026-12-12, pictures 6 / 7 = port, 8 = 4U: 4U blends softly). Round 2
  (2026-12-13, time box used, cause NOT found, nothing built). Checked, all C: the built albedo's colours = 4U
  em018_01_BM (low-pass difference at most 5.9 of 255, mean 0.95); its cut-out alpha = GU em021_00's (IoU 0.997;
  4U em018's alpha = em017's, byte-equal); normal map and specular map ARE GU em021_00's files (byte-equal); the
  materials = GU's four + the virus layer; the model = 4U em018's meshes, normals / tangents as GU's own conversion
  of the shared meshes (GU em021_00 hair meshes vs our conversion of em017: 0 normal / tangent differences); the
  low-detail copies (groups 100 / 101, drawMode 0xe4c0) sit as in GU (same distances to the drawn body). One
  difference: body mesh group 102 (9 vertices, at the crest) is 4U drawMode 0xe6d8 -> drawn here; GU's twin (5
  vertices) is 0xe4c0. It is at the head, not the flank: not the cause (S), not changed.
  What is left (G): the edges are the fur cards over flank and thigh (material hair, 476 + 90 vertices), lit
  differently from the body under them by GU's lighting; if so GU's own Congalala shows the same edges. Asked the
  user to compare with GU's Congalala in the same light before anything is changed (a look change).
  How found: scratch emalpha.py (albedo / alpha sheets), emspec.py (normal / specular files), vtxcmp.py (vertex
  data vs GU), portmesh.py / hull.py / grp.py (mesh groups and where they sit).
- Red eyes on the calm monster (user, 2026-12-20): the frenzy eye + veins of group 50 (C, the texel it samples is the red
  eye). They were hidden in parts state 0 alone; now in all 27, as tools/frenzy_arc.py. Seen in game by the user: gone.

## History
- 0.0.1 (2026-12-05): IDs only (issue #75).
- 0.1.0 (2026-12-05, core 4.0.1, not played): first build (model, tuning, AI, actions, shells, effects, aura, sounds,
  gear, items, Notes, five quests, Chinese texts).
- 0.1.1 (2026-12-06): 4U's exit / entry points of his area moves (AR4U), his Ancestral Steppe area data, 4U's icon.
- 0.1.2 (2026-12-06, not played): the nose. GU Congalala's nose material animates fAlbedoColor exactly as 4U em017's
  nose does (rest 0.597 0.5 0.449 <-> enraged red 0.82 0.28 0.28; C, both MRLs read). 4U em018 has the same three
  entries with its own rest colour 0.476 0.577 0.577 (its static CBMaterialStd differs only there and in
  fMaterialStdPreLightScale, which GU's nose already has at 0.5). Our nose took GU's block, so it rested in
  Congalala's skin colour on Emerald's pale nose texture: the user's "too white" nose. Now the two rest-colour keys
  are em018's (nose_anim). Their 4th value stays GU's 1.0 (em018's first key has 0.0; S). The body albedo was
  checked per model group against 4U em018 (sampled at each group's UVs): it matches; no pink in the fur texture
  (the pink shimmer the user saw is not explained yet: see Open).
