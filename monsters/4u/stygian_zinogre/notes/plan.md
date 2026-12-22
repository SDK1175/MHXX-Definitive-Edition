# Stygian Zinogre port: plan

Source: MH4U em049 (class uEm048, shared with Zinogre em048 and em114). Target: GU Zinogre class uEm057_00, variant 1
(GU ID 0x139, arc `nativeNX/arc/enemy/em057_01.arc`). Process: notes/porting-guide.md; closest model:
monsters/4u/tigerstripe_zamtrios/ (a 4U subspecies run by GU's own class). Phase 0 raw notes:
dump/scratch/stygian-session/phase0-notes.md. Facts are read in code or data unless marked "inferred" (strong reading,
not proven) or "guess". Related notes: phase1-variant-map.md, phase1-assets.md, phase2-actions.md, b5-shells.md,
quests.md, weapons.md, heavens-mount.md.

## Design decisions
- Quest ranks: adapted to GU, because 4U's G2 is not GU's G2: compare each Stygian quest with regular Zinogre in 4U,
  then place it among GU's regular Zinogre quests accordingly (he is harder than regular Zinogre). Both High Rank and G.
  Placement: Hub HR6 -> GU Hub HR7, caravan -> Village ★10, Hub G2 / G3 and the event -> GU G4. Stat rows = 4U Stygian
  / Zinogre ratio applied to GU's Zinogre rows at the placement, never below them (quests.md 3b).
- Heaven's Mount: ported faithfully (4U stage 5; three quests: m10607, m10930, m11010).
- Charge (4U play): similar to regular Zinogre but not identical; his animation differs: a slow walk during which he
  charges; when fully charged the transition between the forms is the same as Zinogre's.
- Weapons: standalone forging (no GU weapon record patched; weapons.md 3).
- Quest slots: new quest_group entries appended in the core (quests.md 3).
- The arena quest m21003 (4U Grudge Match, preset gear, time ranks) is not ported: 11 quests.
- install.sh (gitignored): new switches go in SWITCHES, the monster in its list.

## Phase 0 facts
- 4U em049 = "Stygian Zinogre" (emName). Class uEm048 (no uEm049 DTI), vtable 0xe68464, code about 0x843000..0x859000
  (inferred). em114 is also named "Zinogre" and shares every em test with em048.
- 4U em-number tests in uEm048 (under-counted scan): 64 `cmp #48` + `cmp #114` pairs (Stygian takes the other branch)
  and 7 `cmp #49` = about 71 Stygian sites.
- 4U em049.arc: own model (+ tail), textures, materials, 29 EFL, MEF em049_1. Shared with em048: the motion banks
  em048_0/2/3, camera e048_cam, AI file em048_cmd, sound call em048, SE files (70 vs 68).
- GU: uEm057_00 ctor 0xeee870, size 0xcb20, vt 0x17d19bc, code 0xeee870..0xf09734. Arcs em057_00 and em057_04
  (Thunderlord) only. Variant byte this+0xb5f5.
- BGM: 4U has only bgm_em048; GU ships bgm_em057_Zinogre: nothing to port (inferred).
- 4U icon index 50 (board value 50 on its quests, 49 on Zinogre's; the preview shows 50 = Stygian's art).
- Quests: Hub HR6 m10603 (F. Seaway), m10607 (H. Mount), m10608 (Arena, + Brute Tigrex), m10612 (Arena, + Zinogre),
  m10616 (V. Hollow); G2 m10925 (V. Hollow, + Brachydios), m10930 (H. Mount); G3 m11010 (H. Mount); caravan m00907 (V.
  Hollow), m01029 (F. Seaway, + Seregios); arena m21003 "Grudge Match: S. Zinogre"; event m60205 "A Song of Extremes"
  (Arena, + Gypceros). GU has Frozen Seaway (GU 14), Volcanic Hollow and an Arena; Heaven's Mount is not in GU.

## IDs (allocations.toml)
| what | value | note |
|---|---|---|
| GU ID | 0x139 | em 57, variant 1 |
| registry index | 143 | after shah_dalamadur_tail (142) |
| save slot / name entry | 110 / 110 | the quest result's size record names the save slot, so the name entry must equal it (tools/alloc.py checks name entry = save slot for every monster with its own slot) |
| Notes entry | 127 | the last free Notes save bit (123..127) |
| ui_icon / icon_4u | 203 / 50 | 49 is Zinogre |
| items | 3021..3035 | appended after Dalamadur's 30 |
| armor | 4 series / 2 create / 14 process, models 169 170 438 439 | |
| stage alias | Heaven's Mount | heavens-mount.md |

## Phase 1 and 2 results (phase1-variant-map.md, phase1-assets.md, phase2-actions.md)
- 68 Stygian-specific 4U sites: matched 10, different 23, missing 33, unresolved 2; no Stygian-only actions or motions;
  no Thunderlord-only path reachable for variant 1. GU kept the charge walk (flag, timers), the charge-gain rows, the
  10/112 skip and 10/110's table; GU dropped every Stygian charged attack index (variant 1 gets the uncharged Zinogre
  index), the orb / shell / effect posts, and whole 4U move families (7/2-13, 7/15, 7/42, 7/160-220, turn 2/47-62,
  2/75-77 and some parameter sets): 26 of the actions 4U's script names end at once in GU.
- Assets: 4U motions (GU re-encoded all of Zinogre's), 4U camera, own cambodydata / dttune / attackdata (GU retuned 16
  shared attack records; Stygian's own indices 48-73 unchanged), shared dtbase / bodydata / hitsize.
- 208 reachable 4U actions (the same for em 48 / 49): KEEP 89, GU-PARAMS equivalent 11 (7/21, 7/31, 7/40, orb family
  7/32-34 61-63 66 87 = GU efa930 with 4U params + the port's shell post), GU-PARAMS not equivalent 20, PORT-chain 16 (GU
  handler minus 4U's follow-up: GU ends with setActionW(2, 4) + think = a 120-frame wait, then GU's AI), PORT 55 (12 4U
  functions, ~4150 instructions: 0x845fe8, 0x84383c, 0x848310, 0x84dd44, 0x853704, 0x854088, 0x84f50c, 0x84f744,
  0x84fbe4, 0x84ff7c, 0x850714, 0x852780), n/a 17.
- 4U's remap (slot 46) is needed too: GU slot 127 lacks 2/63<->64 .. 69<->70, 7/4<->5, 7/186/187 -> 215/216 (rank >= 5).
- Decision (faithful rule): port the 4U handlers of the families GU dropped or restructured (GU's look-alikes are other
  moves: other motions), run from the slot-125 hook for variant 1; keep GU's handlers where GU's same-number case runs
  the same 4U handler, with hooks for the different sites; port the shells and effects; AI table = 4U em048_cmd in GU's
  language (area moves), 4U numbering.

## Behaviour plan
- B1: reachable 4U actions = closure of em048_cmd's native actions + the follow-ups handlers chain to.
- B2: per reachable action: GU same handler and parameters (keep) / GU handler without that parameter set / no GU case
  (port).
- B3: port the 4U handlers (literal, 4U call order and values; notes/port.md framework), dispatched for variant 1.
- B4: fixes in kept GU handlers: 13 attack-index ladders, 4 orb posts + 7 vt170 event posts, the 1/6 charge frame-loop
  posts, the charge-change effect id; GU ef45e0 (KEEP 1/9 34 37 38) drops 4U's frame-66 joint-4 effect 0xc0819c.
- B5: shells: uShell046 (orb records, homing on em 49), uShell044 subtype 3, uShell003 135 / 236 (b5-shells.md).
- B6: AI table translation (GU area-move scripts, map cases 4 -> 14, 15 -> 12, 11 -> 9, 5 -> the Heaven's Mount alias;
  GU's extra group-1 scripts its class picks by number; 4U's group 21).
- B7: AI conditions: 4U slot 51 vs GU slot 133 per sub-code; 4U base query 0x9431f4 cases 64 / 65 (Stygian =
  subspecies).
- B8: own attackdata (4U em049 + GU's records 75 / 76, GU byte 28).

## Built
### Arc and data
Arc em057_01: own model + tail, textures, materials + 4U material animations, XFS, 4U motion banks + GU 2:42, 4U camera,
translated AI table, effects, sound bank, attackdata, cambodydata, dttune, carves; NAME; materials + BUI2 / BUI4; armor
(Zinogre U / Z; ore substitutes and level-row swaps listed for review in gear_em057_01.py). Build steps dt / arc / name
/ items / gear / armor / pack.
- tools/mod4u2gu.py reads 4U vertex format 0x6180300A (rigid + tangent; other outputs unchanged by construction: that
  format used to abort).
- em049.arc ships nine em048 EFLs (004 006 008 014 018 021 030 031 102), exactly the group-48 files MEF em048_0 names;
  they are converted (dropping them as "not shipped" lost 17 motion-effect records).
- Specular mask: 4U's iMaterialStdSpecularMaskType 2 (body, head, fur, tails; Gogmazios' are type 1) takes the mask from
  the NM_MIRROR's left-half alpha (means 28..36, fur 18), not the BM alpha (255). textures() follows spec_type;
  em057_01_01 / _04 BM+A means 36 / 28 (fur 18). With the BM alpha (em089 rule) body and fur shone at a near-full mask.
  The fur's chromaticity in 4U shots equals the port's ((0.352, 0.342, 0.306) / (0.352, 0.340, 0.307)), the port ~15 %
  brighter. Dalamadur's em090 body01 / far are type 2 too (their output would change: not done).
- Volcanic Hollow area data (build_em057_01_arc.py area_files: GU Zinogre's + Brachydios em063_00's map 12); file IDs:
  40..44 after 26 in OWN_ORDER, shell def 0x108db (em057_01_shell.h).
- Armor models: pl_{m,f}_{helm,body,arm,wst,leg}{169,170,438,439} extracted from the 3DS image (tools/ctr.py x, 40 arcs)
  and converted (tools/armor4u2gu.py; every arc passes `check`); m_arm169's env material needed the same sphere-map
  fallback as the weapons (tools/armor4u2gu.py pick_template; Dalamadur's m/193/helm, f/452/body, m/349/arm reconvert
  byte-identical).
- Hunter's Notes: tools/notes_em057_01.py (entry 127 after Zinogre 93, threat 6, emExp[49], no tip), notes_text 1.
- Weapons: 37 weapons / 12 Brimstren lines, weapons.md; tools/weapons4u.py first_upgrade + the 4U DB second element
  (table 0xf588f4: Stygian's DBs thunder + dragon); tools/weapon4u2gu.py pick_template falls back to a template without a
  sphere map when the 4U material has no extend map (lan054 / lbg030; every model that converted before picks the same
  template).

### Module
- em057_01_diag.c (action / motion log with HP % and charge, TEST_HP_PCT), em057_01_moves.c (dispatch table: GU-PARAMS
  = rows, 4U remap hook on slot 127); hooks em057_01_act 0xf03620, em057_01_remap 0xeef31c (module/build.py).
- Port batches (literal 4U translations; shared 4U -> GU map in em057_01.h):
  - A (em057_01_mv_a.c, 27 rows): 2/47-52 2/61-70 turns, 2/72 73 75-77 79 80 backstep, 7/4 7/5, 7/14, 7/15.
  - B (em057_01_mv_b.c, 22 rows): 0x848310 7/2 3 6 7 16 68 69 188 189 with its G-rank lead-in to 7/217; 0x84f50c 7/186
    187; 0x84fbe4 7/215 216; 0x84b548 7/35 36 67 54 200; 0x84ab60 7/51-53 202. Inferred: 0x92e9d4 = restApply, W+0x1d2
    = this+0x73e8. lead_217 stores 0x848310's (side, r2, r3) in work+0x115..0x117 (0x848a78..0x848a8c, only entry
    0x848390, before r5 / r7 are reloaded); with wrong values 7/217 would hang at frame 62 in G rank. Batch B logs its
    (unreached) r3 4 / >= 6 case at frame 102.
  - C (em057_01_mv_c.c, 18 rows): 0x853704 7/160-175 with its own G-rank lead-in to 7/218, 0x854088 7/176 177 with its
    own G-rank gate to 7/215 / 7/216. 7/135 / 7/136 (from 7/171 / 7/175 at frame 80, G rank only) have no 4U handler,
    the 4U dispatch is a no-op and no generic timeout was found (inferred), so 4U likely holds the monster in a dead
    action until a reaction (inferred). GU ends them at once (0xca10c). Open.
  - D (em057_01_mv_d.c, 5 rows): 0x84f744 7/190 191, 0x84ff7c 7/217, 0x850714 7/218, 0x852780 7/220. 0xc094e8 is no post
    but a pure function (the ground hit's surface class), kept literal in sz_effect_c094e8 (inferred: GU's attribute
    bits mean the same; logged). Maps: ground ray 0x2bad24 = 0x183ad0, 0xaad40c = 0x2329b8, 0xd076b0 = 0x7c6914, W+0xd3a =
    rec+0xb0a.
  - E1 (em057_01_mv_e.c, 12 rows): 0x84a59c 7/205 209, 0x84bad8 7/192-197 204 with class 0x855c38, 0x84d488 7/203 206,
    0x842b44 13/3. Guess: 13/3's rest-target test, 4U class 0x852d74 (partner object in 11/8 11/9 14/1, else a type-6 map
    object), runs as GU 0xb2ddc at the same site (GU's own target; GU returns 1 with no target where 4U returns 0); log
    "szport: 13/3 rest target". Inferred: GU 0xb0eb0's scale vector {1, 1, 1} (logged once). Maps: 0x94461c = 0xb0eb0,
    0x936ac0 = 0xc43bc, 0x92d0d4 = 0xc46c8, 0x911c44 / 0x92f720 = seqStart1 / seqPoll1.
  - E2 (em057_01_mv_f.c, 7 rows): 0x847274 roar 1/39 42 43, 0x847a40 lying wait 1/40 -> 1/41, 0x847bdc stand-up 1/41 ->
    1/42, 0x84dd44 7/113 115 = the charge transition (inferred: sound 207 and uShell044 3 as the charge walk, burst
    hitbox 53 at frame 278; the charged flag is not set there, its source not traced). Logged stubs: sz_effect_c0819c
    (radial blur), sz_snd_390f9c. 4U 0xc0ca90 builds a stack descriptor nothing reads: left out. Open (a guess, matters):
    1/43's 0x939c00(32) (W+0x7e80 |= 32, W+0x7e81 &= ~32, status timers 0x91de40) and 0x94c980 (W+0x540 = 3600) are
    logged no-ops (rest state, below).
- Attack indices (em057_01_fix.c): one entry hook on GU attackEx 0x7dc2c (GU attack 0x7df94 = attackEx with flags 0
  tail-branches into it; first two instructions push / sub sp: displaceable), GU charged test 0x81790 (GU's own ladders
  use it). Table (action, slot, GU's variant-1 index -> 4U Stygian index, condition): 1/4 1/21 slot 1 25 -> 51 charged,
  none uncharged (846dc4); 1/4 1/21 slot 0 33 -> 54 always (846e5c); 2/46 0 11 -> 60 charged (843720); 7/0 7/1 7/207
  7/208 0 1 -> 59 charged (847e74 8480d4); 7/22 7/112 7/201 0 10 -> 50 always (84b0d4); 7/89 0 28 -> 69 charged
  (84dc44); 7/109 0 31 -> 66 charged (84f24c); 7/126 0 26 -> 52 always (84f38c: handler param r5 != 0). GU's flags kept
  (inferred). Ported actions pass 4U's indices themselves.
- Action start (em057_01_start.c, entry hook em057_01_start@eefed0 on GU vt129, at the action start itself): 4U vt47
  0x857060 switches on cats 1 2 3 10 11 (tables 0x857118 0x857330 0x857398 0x857510 0x8577f8), then a common tail
  0x857914 (all cats but 11) whose cat-7 part is the charge drain 0x858cec(num) (charged and work+0 >= 1; cost 1 / 3 / 5,
  at rank >= 2 -5 -> -2, -3 -> -1, -1 -> none; clamp 1..100) = GU ef0c68 with GU's own 249-row cost table. GU's cost is 0
  for 22 ported rows (7/2 3 21 31 166-169 172-177 186-189 200 215 216): sz_action_start adds 4U's. GU adds no start work
  4U lacks. Open (MP sound): 7/176 177's G-rank branch repeats sz_snd_pair every frame on non-controlling machines until
  the action arrives (4U not checked).
- Charge glow (em057_01_fix.c em057_01_glow_c, hook em057_01_glow@ef3214): GU slot 132 0xef3214 (0xb0cab0 writing
  through this+0xcac4) needs GU Zinogre's type-52 material ('normal_Loop' / 'tyoutaiden_Loop' / 'Death'); 4U's matching
  slot 50 is the empty `bx lr` and Stygian's 4U model has no such material. Slot 132 is skipped for Stygian (it crashed
  0.16 s after spawn).
- Effects (em057_01_efx.c, hook em057_01_efx@f060c4): GU posts its Zinogre effects through its own slot 116
  0xf060c4(self, id, req) (ids -> PEL list-2 records; req = this+0xb640). The hook swaps 4U Stygian's records in (3200 /
  3225 / 3250 / 3211, charge change 3202 / 3205 + 4U sound 210 / 213); the GU-only Hyper id 48 (em057_00_500) is not
  posted (logged).
- Aura (em057_01_efx_frame, every frame from slot 125): 4U's aura controller 0x322f18 (outside uEm048, `cmp #48 / #114`
  there; one looping effect per state: em049_000 masks 2 / 4 / 1 by charge stage, em049_011 when enraged; Zinogre
  em048_000 / em048_011 = GU's em057_00_000 records 30 / 31 / 32 and em057_00_011 records 1120 / 1121, same joint and
  masks). One aura (state none / enraged / charged / stage by work+0 25 / 50 / 75, 4U slot 51 query 1 0x857a5c), a new
  state kills the old one (GU 0x32a400 mode 1: mode 0 only asks it to finish), handle in GU's type-52 fields +0xcac4 /
  +0xcacc (written only for a type-52 material, read only by the skipped slot 132), dropped untouched on an area change;
  GU's aura and enraged ids answer 0. This also gives 4U's priority (enraged aura instead of the charge aura). Ruled out:
  putting 4U's looping em049_011 into GU's enraged post (uEnemy 0xa4274, every 30 s, handle discarded: GU's em057_00_011
  ends by itself): the auras stacked. GU's ctor sets +0xcac4 = 0 and +0xcacc = -1 (eee8f8 / eee950), so the first frame
  logs "255 -> 0" (harmless). Verified in game.
- Sounds: sz_snd_312484 plays (4U sndPos 0x312484 = GU 0x4efb98, as the shells' sz_snd_at), so 7/113 115's sound 220 at
  frame 0x84e238's point sounds; the aura loop sounds 201 / 202 / 203 + 206 / 208 (4U 0x322d90, two timers in the free
  type-52 fields +0xcad0 / +0xcad4, em057_01_efx.c); vt77's lost sounds (em057_01_vt77.c: 137 / 138 toggle at joint 4,
  204 207 208 222 223 by motion and frame; GU's vt170 kept the timers, flags and move class but has no sound call).
  Batch B's sound posts (GU 0x4efd74 with 4U's request ids 209 / 225 and joints; log "szport: snd") are a guess. Still
  stubs (no GU site found): 0x390f9c (the unit event component, ids 1000..1032: not sounds but vibration / camera kinds 8
  / 13, 0x391134), 0x2fd110, 0x2fff1c, 0x310104.
- vt77 correction: vt77 reloads its frame register with 138 above motion 0x21a, so the orb events of 0x225 / 0x226 fire
  at 138.
- Shells (b5-shells.md): blasts, pillars, orbs, vt77 orbs and their effects, all built and verified in game.
- Test switches: TEST_HP_PCT; TEST_QUEST_RANK (GU's rank getter answers it in Stygian's quests, em057_01_rank hook,
  test builds only; install.sh SWITCHES).

### AI and quest rank
- The AI gates the paw slams by quest rank: Stygian's selectors g0 s15 / s16 open with op 0x6a (quest rank, 4U 0x69ae70 =
  GU 0x3a8d68), case 5 = rank >= 5 (type 26 in both evaluators); g1 s84's 7/14 lead-in needs rank >= 4 (em057_01_ai.c
  header). 4U ranks (quest file byte 0x8b, inferred): his HR hub quests 3, caravan 2, G 5; GU's HR quest 3. So 4U's HR
  Stygian never paw-slams; regular Zinogre's table does below G (7/194 / 195 -> 2/63-70). Slam tests need a G quest or
  TEST_QUEST_RANK=5. On m10603 (4U HR, rank 3) only 7/211 212 ([sp] == 5) home, and the vt77 orbs (rank >= 5) never
  come.
- B7 (phase1-assets.md B7 bullet): the conditions and ops 4U and GU answer alike are listed there.

### Rest state (not ported)
4U's rest state, which GU removed: flags W+0x53a (1 at the starts of 1/36 1/39, rewritten per hit 0x924b18: 1 when the
hit has flag 0x100000, else 0; cleared by 0x937664, which hands it to W+0x544), W+0x544 (starts of 1/36 1/39), W+0x545
(starts of 1/41 1/43), bit 32 of W+0x7e80 = GU rec+0x5e08 (0x939c00 at 1/41 and 1/43; GU tests it at 50 sites, never
sets it, inferred), timer W+0x540 = 3600 (1/36 1/39 1/41: 0x9482d4 / 0x94c980; while > 0 the status build-up 0x93732c
skips a branch); 0x93f6e4 clears and sets them in its spawn states. Readers: condition 11 (g16 s0: lie down 1/35 or roar
1/39), op 0x80 / 0x91 (g0 s3: a 5 % target pick, kind 5), 0x93732c, base helpers 0x90f720, 0x922e30 (category 2 / 4 / 7
branches). KEEP starts with rest work: 1/35 (W+0x790d = 1), 1/36 (W+0x53a, W+0x540, W+0x544, W+0x790d = 3), 1/37
(W+0x790d = 4, inferred). 0x937664 (52 callers, the framework's 0x903ff0 / 0x90403c, per-em cases 112..122) tests
W+0x7e80 bit 32 first, then ends W+0x53a and sets W+0x544 (0x9379f8): bit 32 reads as 4U's sleep / rest status, W+0x53a
"asleep, not yet hit awake", W+0x544 "woken". So in 4U a Stygian woken from his rest picks the roar 1/39 in g16 s0
instead of the lying wait 1/35 (a guess for the in-play reading, which does not match 4U play memory). GU dropped bit 32
and these bytes and runs its own sleep; porting means mapping GU's sleep end to these flags. Left unported. The B7 hooks
('em057_01_cond', 0xEF2FD0) and ('em057_01_op80', 0xC9B58) are written but not wired; today 4U's answers on the port's
state equal GU's (nothing sets the flags).

### Content
- Quests: all 11 built (quests.md): m10603 (10775), m10607 (10776), m10608, m10612, m10616, m10925, m60205, m00907,
  m01029, m10930 (11427), m11010 (11428). Core: the quest-list append (quests.md 3, byte +10 = the board colour row);
  allocations standin_alt [0x439, 10778] (module/port.c port_standin, main.c standin_swap / em_arc_request, items.c
  bui_record, build.py), so m10612's real Zinogre stays Zinogre. Reward rows use OTHER_4U_GU (items_em057_01.py): every
  same-name item of the 10 ROM quests' rows mapped; 9 4U items have no same-name GU item (S.Queen Concentrate, Azure
  Rathalos x3, Brute Tigrex x4, Strong Armor Sphere). Deviations: the 4U frenzy spawn
  states (m10612 m10616 m01029), m60205's Immenseness Ticket, Azure Rathalos -> Rathalos, 4U small monsters other than
  Ioprey dropped on Heaven's Mount.
- Brute Tigrex in 10777 (1.0.13, 2026-12-14, the user; not played): 4U m10608 spawns em 12 = Brute Tigrex (area 1, +0xF
  0) with him (C, 4U spawn list). A guest (allocations.toml brute_tigrex guest_in): the record names his stand-in Tigrex
  0x20 (unchanged), the core swaps him in while his package is installed, else GU's Tigrex (module/main.c
  standin_swap). The texts keep 4U's name (NAME_SUB 12 gone), his board cell (GUEST_ICON), his items 3157..3160 for 4U's
  B.Tigrex Scale+ / Carapace / Claw+ / Fang+ (quest4u.port_items, GUEST_ITEMS; OTHER_4U_GU's Tigrex rows 578..581 no
  longer read). GU's hunt-all (questData +0x10 5, objective 3, rule 0) for 4U's two hunts (guest_all: a hunt objective
  names one ID and would never clear with the other; Pink Rathian's 10553 rule, a DEVIATION); the tail subquest on his
  spawned ID 0x120 (with GU's Tigrex it cannot clear). Brute's quest builder asserts it (GUEST_SWAP). Decoded before /
  after: only the icon byte, objective / type bytes, the subquest ID, row A's four items and the obj / sub texts (+
  zh_TW / zh_CN 10777.obj / .sub) changed.
- Heaven's Mount (heavens-mount.md): 4U m05 as an alias of GU stage 24 (Ruined Pinnacle, folder 30). Core limit: 4 map
  records per alias (port.h map_k[4], stage_alias.c s_maprec[4]); areas 4..8 use resampled GU records until it is
  raised to 9+.

## Issue #8 changes
- Heaven's Mount area data from 4U em049 stage 5 (heavens-mount.md section 3).
- Hull over the charged spikes on 'blend' with its 4U constants, DSZTest and autoplay UV scroll. Deviation: no
  vertex-alpha fade at the pane tips (individual cells visible); no GU material in the whole RomFS takes alpha from a
  second map or UV (FTransparencyMap is unused), and GU has none on monster materials.
- Body-mark lights at 4U's constant colour 1.2 (build_em057_01_arc.py model()); verified bright as in 4U.
- Deviation (design decision): when a tired Stygian goes to eat stays GU's hunger engine (Zinogre's area_eat stamina
  chances), as Monoblos. 4U decides it in 0x942358 (stamina floats W+884, timers, rest flags), which GU replaced; the
  class's own tired branches are ported (leap 0x84a59c motion 0x20d, rush 0x84b548 stop speed 0.75), and the charge gain
  while tired is 4U's (rows by HP ratio and W+0x797e, no tired test). So the hungry animation 1/22 twice in a row, the
  tired lunge and an eat after the hunger ended follow GU's timing.
- Charged bolts (em057_01_efx.c): the PSL hook applies MEF b0 (4U posts a b0 record only while its handler sets that bit
  of this+0xca8 = GU EN_MOVECLASS; 3030 b0 1 = 7/109 charged, GU efbb04 = 4U 0x84f138; without it the uncharged tail
  swipe posted the charged bolts) and posts the ground records on a joint at 4U's point every frame: joint position + the
  monster's rotation on the offset, y on the ground (0xc4838c), as world posts. Every em048_0 / em049_1 ground record on a
  joint (step / chin / tail dust 1-4 11 12 23 24, 14, 3029, 3030) takes this rule (build_em057_01_arc.py GROUND_JOINT).
  Not ported: the monster's size in that offset and on the effect (4U world-matrix scale).
- Effect rotation source: PEL record +0x38 is GU's rotation source (0x31d92c: 0 joint matrix, 1 body, 2 base) and 4U's is
  MEF flag 4 (0xc4838c). Keyed on the local flag, 3031 (em049_012 on the tail joint 140, MEF 0x221, 7/0 motion 0x20f
  frame 130) turned with his body and drew vertically. Capcom: 2031's twin (GU em057_00u 260) has +0x38 0. efl4u2gu
  effect_set mef_rotation for Stygian: 3031 / 3033 joint, 42 43 1003 1015 3026 body; records with an axis mask (roars
  0x281 etc.) unchanged.
- Verified in game: one area move 6 -> 7 without a stall; the tail lightning, the charge-run bolts at 4U's point only
  while charged, the dust through the ground placement, the back slam. Every motion post saw ground kind 0.
- Follow-ups: the first move 6 -> 7 (routes_seltas Status 4 reading); the 4U rotation rule for the other ports
  (mef_rotation).

## Issue #86 changes (1.0.14, 2026-12-14, not played)
C = read in code / data, S = strong, G = guess.
- Intensity bake (build_em057_01_arc.py INTENSITY_1X, efl4u2gu spec intensity=True, Tidal's switch). 4U EFL particle
  units carry Intensity (unit +0x18 bits 12-15, PICA RGB x2 / x4, C); the converter cleared it, so every Intensity-1 /
  -2 unit drew at 1/2 / 1/4 of 4U (C). True = clamp(2^I x colour) x texel against 4U's clamp(2^I x colour x texel):
  never brighter than 4U (C, the converter's math), paler than 4U only where 4U's own core goes white. Kept at 1x: the
  common qe000 / 006 / 008 / 013 families (DUST_1X lesson) and the own soil files em048_006 008 014, em049_003 018 (all
  their Intensity-1 units are soil units, C). Baked although mixed (intensity audit, C): em048_021 (2 blue electric
  units, 4U (158, 255, 255), were (79, 163, 202); its 3 soil units x2 with them) and em049_007 (record 3008, motion
  0x218: 5 orange units; its 2 soil units x2 with them). Changed files (arc compare, C): em049_000 aura (3 of its 4 I1
  units; the fourth is white, a no-op), em049_011 enraged aura (3), em049_010 last howl (1), em049_013, em049_019 (4 of
  5), em049_020, em049_022 (1 of 2), em049_023, em048_030 frenzy aura start (3), em048_031 (2), em048_102 (2). Unchanged
  (white or models only): em049_002 / 004 / 005 charge bursts, em049_012 / 021 (I0). Brightest-channel factors x1.00 ..
  x2.00 (em049_000 x1.05 / 1.25 / 1.05, em049_011 x1.06 / 1.00 / 1.45, em048_030 x1.96 / 1.89 / 1.96); the other channels
  double, so saturated colours become paler. The back slam's em049_018 is soil dust (kept 1x): its "missing lightning"
  is not explained by Intensity (C: its lightning units are I0) and may remain.
- GU dust on GU maps (build_em057_01_arc.py GU_DUST / gu_dust_records / gu_dust_first, em057_01_efx.c k_gjoint column
  gu, gjoint_post). 4U picks the plain ground set on snow too (C, ground kinds of every 4U stage) and tints it by the
  stage's soil at run time (C); the arc bakes the Arena's soil into every map, so his dust was brown on the Frozen Seaway.
  Now his 4U common ground dust on a joint (qe006: tail swirl 0 / 4, chin 3, steps 1 / 2 / 11 / 12, 23 / 24) plays GU
  Zinogre's own common dust of the same role on stages 14 / 12 / 9: PEL u list-1 records 4000 + id = GU em057_00c
  records 6 (cm202_021), 5 (cm202_020), 0 (cm202_001), 2 (cm202_002) with GU's mask and stage-tint bytes, world tail,
  4U's scale (Tidal Najarala's snow way). Role = the GU common in the same frame-equal motions (C data; "same role" from
  the majority, S); the steps are the clearest case (1 / 2 -> cm202_001 in all five motions, on the same joints 13 / 9,
  C). On the Frozen Seaway the plain set (3) is named as GU's white set 0x100 (Tidal's gu_set; how GU picks a set for its
  own -1 records is not found, G); Volcanic Hollow / Arena take 4U's rule on GU's ground word. cm202_001 / 002 / 020 /
  021 and the 33 files they name are moved before PEL u in the arc (S: a record finds what the arc has loaded).
  Heaven's Mount (24, 4U m05 geometry) keeps 4U's dust. DEVIATION (GU's look on GU's maps). Log: "szport: em057_01 GU
  dust ..." (12 lines). A kind-3 guard in em057_01_psl_c leaves GU PEL c posts alone (his PSLs hold kind 4 only, C).
- 2026-12-20 (user: brown sand on the ice at his tail attacks): on the Frozen Seaway his own soil dust below gives way to
  GU Zinogre's records of the same motions (em057_01_efx.c k_ice, the slam hits 3203 / 3253 in sz_efx_world), his bolts
  in the same files stay (BOLT_MASKS). Other maps unchanged. Untested in game.
- Not changed: his own em048 / em049 soil dust (14, 9 10 15 16 20 25, 18, 3000 3001 3008: still the Arena soil on every
  map; 18 = em048_021 and 3008 = em049_007 now with 4U's Intensity, see above), qe006_005 13 / 19 (no ground flag), his lightning and bolt records, models and materials.
- Open (study-stygian-86): which move E1 is, E2 (4U shows the upward-sweep bolt only charged, C), A1 / A2 logs, G1 hull
  tips, G2 material, A3-A5 hunger engine (design decision).

## Issue #86, second round (1.0.16, 2026-12-14, not played)
- G1 hull tips: 4U's hull 'XfBAN__IW_0__m00_effect_' is one mesh (443 vertices, one bone weight each, bones 1 / 2 /
  18) whose N.w is 0 or 127 (191 / 252 vertices) = alpha 0 / 1, interpolated per pixel = the soft tips (C). GU monster
  models carry vertex colour in 0xCBF6C01A (Brachydios em063 / em071_05, C). The hull is now written in that format
  with RGBA (255, 255, 255, N.w / 127 x 255) in its own stream (mod4u2gu vcolour_alpha; drawMode 0xEFFF as Capcom's
  monster colour meshes; material 'blend' unchanged). Checked: only the em057_01 MOD changed in the arc (43 meshes,
  same materials, the hull now 0xCBF6C01A, alphas {0, 255}, local indices 0..442); Tidal Najarala's monster, armor
  and weapon arcs rebuilt byte-identical (the option is off by default). That GU's blend shader multiplies the vertex
  alpha: S (Capcom's weapons with FAlbedoMapColorOnly can only get their alpha from it). If the tips stay hard in
  game: fallback the IA state IASkinTBC2wt (em080_04 mat 2), then effect models per spike (prep-stygian-86-rest.md).
  2026-12-20 (user's screenshot of 6.1.0-pre.2): they stayed hard, the hull was a red comb. Now cut into 7 stripes of
  constant alpha (mod4u2gu vfade; 13 materials). A CPU render of the shipped mesh against 4U's per-pixel alpha: mean
  colour error 5.6 -> 0.5 of 255. Untested in game.
- G2 body sheen: ON HOLD until a GU day screenshot is compared (the five materials stay as they are; the tint values
  in the prep are estimates, not 4U data).
- A2 janky exit 9 -> 3: module/area4u.c STRAIGHT_LEGS, gated to his em id: a route leg whose step he sees by 4U's own
  ray (step_sees) is planned and followed with GU's way-point-graph bit (bit 30 of +0xba44) cleared, so GU walks
  straight to the step as 4U does (C: 0xb4b10 / 0xb50f0 / 0x97624 read the bit; S: 4U walks straight between steps);
  the exit leg too when he sees 4U's exit step. A straight leg without progress for STEP_STALL frames falls back to
  GU's graph once. Log lines: "area4u: em 139 area A -> B: leg to step K: straight | GU path" and his position every
  60 frames on a leg ("step K straight at x y z"). Other ports unchanged (gate). Sync: GU's follower runs on the
  controlling machine and GU syncs the position (S).

## Verified in game
- No crash over several G-rank-forced and HR runs; charged actions, clear write "list index 1509 of 1520", quest shown
  cleared; name entry 110 = Stygian Zinogre on the result screen.
- Auras 0 -> 1 -> 2 -> 3 -> 4 -> 3 -> 0 in one area, one kill per change.
- Blasts, vt77 ground hits (three charged with sound 205), pillars (burst at age 50, end at 60), orbs (volleys and vt77
  events, impacts); everything visually as in 4U.
- Pillars come one step after the audio cue, and orbs aim at the target: both are 4U behaviour, confirmed against 4U
  footage. 4U init 0xc88090 plays 217 at the spawn, the burst + 218 wait for the record's start delay 50 (4U 0xb70024
  counts by dt, as GU 0x169260); the charge-walk rows are 50 frames apart, so the strike lands on the next step.
  Requests 217 / 218 = bank group 20 entries 17 / 18 = em049_se_fx_lbug_bomb1 / bomb2 (inferred: w6 >> 16 = group, w0
  byte 2 = entry; 215 = lbug_fly_lp, 216 = lbug_disappear, 224 = lbug_start2 fit their uses). 4U 0xc89cb8..0xc8a06c:
  subtype 2 takes the target's position once, at the end of leg A; subtype 4 flies to the position taken at the spawn;
  no steering in flight.

## Process steps
1. Phase 1, static study: phase1-variant-map.md, phase1-assets.md.
2. Register and build the arc: allocations.toml entry, package.toml (gu_class uEm057_00), arc em057_01 with the
   existing converters; other monsters byte-identical.
3. Behaviour: hooks gated on variant 1 for every different / missing site, shells, effects; owner-only parts gated on
   enemy+0x7420 (multiplayer).
4. install.sh: the monster and every new switch.
5. In-game tests; read the log.
6. Content: save slot, materials, carves / breaks / rewards per rank, Hunter's Notes, names (5 languages), icon, size
   records, quests (rank rule above), armor (every piece, BM / G, M / F, every 4U rank), weapons (every class and path,
   models, sounds), skills and decorations.
7. Heaven's Mount: stage alias of a GU field, then its three quests.
8. Release (by the maintainer).

## Nachtrag 5 (1.0.17, 2026-12-16, not played)
- Deserted Island (map 14 = 4U stage 4): area records from em049's own stage 4 (build_em057_01_arc.py NATIVE_MAPS
  (4, [4], [7]): uEm048 slot 66 0x8589c8, stage 4 sleep 0x858a60 `moveq r1, #4`, eat 0x858ad0 -> 0x858b30 `mov r1, #7`, C).
  Before: GU's Zinogre records there.
- Heaven's Mount: weakened from 5 -> 6 (AR4R, tools/leave4u.py dests), then on to his sleep area 7.

## Nachtrag 6 (1.0.18, 2026-12-16, not played)
- Arrival: g20 s0 = GU's walk-in ops, then 4U em063's g20 body (stages 4 -> 14, 5 -> 182, 15 -> 12; call s89 kept),
  own points from section OP4U (module/area4u.c area4u_point, C). Stage 15 area 1 names point 13 of an 11-point list:
  4U reads the bytes after it (no count test, 0x689f7c, C); OP4U holds those bytes (routes4u.emd_points_4u).
- OPEN: 2/1 and 0/255 only from 4U's patrol g1 s61 (via g0 s2, GU's patrol here), 2/78 only from 4U's area script
  s88 (GU's here).

## PR 89 update (1.0.21, 2026-12-16, not played)
- User report: on Heaven's Mount he stood still at the quest start. Cause (C): his g0 s2 was GU's `4e 96 97`; his
  PT4U place (Nachtrag 8) has 4U routes on Heaven's Mount only in areas 1 / 5 / 7, so elsewhere op 0x96 was 4U's "no
  route" and the think ended with nothing.
- Built: g0 s2 = 4U em048 g0 s2 for em 49 (build_em057_01_arc.py g0s2_4u, tools/ai4u.patrol_4u keep_routes): the
  route patrol where word 7 has a route, `41 00 14` -> g1 s62, weakened `35` own point + `06 n 00` (module/route4u.c,
  tools/route4u.py WALKS) then 1/14, else g1 s61 (his random walk). 2/1 and 0/255 are reached now (GAP_4U shorter).
- Core part 34 (module/patrol4u.c) also runs GU's patrol in any area without a 4U route, for every monster.

## Dust on the Heaven's Mount (2026-12-20, not played)
The own 4U dust takes 4U's soil of each area there (maps/4u/dunes_night/notes/dunes-night.md, Dust colours) and
stays as it was on every other map.
