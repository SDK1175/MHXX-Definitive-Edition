<!--
Two parts, kept apart (CONTRIBUTING.md, Human note and AI notes):
- Human note: required, written by you, never by an AI.
- AI notes: everything an AI wrote for this PR, and nothing else. No AI text anywhere else. Delete the section if no
  AI was used.
One topic per PR. Link the issue: "Closes #N".
-->

## Human note

<!-- In your own words: what this PR does and why, how you tested it (quest, solo or online, what you checked
in-game; for output changes, what differs from the last release and why), and what you are unsure of. -->

## AI notes

<!-- An AI's description, analysis or test summary of this PR, as it wrote it. -->

## Checklist

- [ ] The Human note is mine; everything an AI wrote is under AI notes
- [ ] No game data or keys (`python3 tools/check_repo.py --all` passes; the pre-commit hook is on)
- [ ] New IDs claimed in `allocations.toml`, shipped IDs unchanged (`python3 tools/alloc.py`)
- [ ] `python3 tools/ci_compile.py` passes
- [ ] Tested in-game on Ryujinx and on MHGU Recomp (or said which one, or why not): the Recomp lets bugs through that
  crash an emulator
- [ ] No `[forge] [WARN]` line naming `subsdk1` in MHGU Recomp's `log.txt` (the mod's bad memory accesses;
  `python3 tools/logreport.py` lists them)
- [ ] Mod code changed: the module still fits MHGU Recomp (`module/build.py` passes; the interpreted-function count
  in `log.txt` leaves room for cheats; CONTRIBUTING.md, MHGU Recomp limits)
- [ ] Notes / docs updated (`monsters/<game>/<name>/notes/`, `ARCHITECTURE.md`, `CONTRIBUTING.md` if the setup changed)
