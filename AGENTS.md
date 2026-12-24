# AGENTS.md

Instructions for AI coding assistants working in this repo (Claude Code, Codex, opencode, Cursor, ...).

## Read first
1. `CONTRIBUTING.md`: setup, inputs, workflow, rules.
2. `ARCHITECTURE.md`: what lives where, how the mod runs in the game, the build flow.
3. `notes/porting-guide.md`: how a monster port is done, with lessons from each port. Read it before touching a
   port. Its "ground rules" are the project's working rules.
4. The monster's own `monsters/<game>/<name>/notes/` before changing that monster.

## Hard rules
- **Never commit, paste or print game data**: ROM / RomFS bytes, converted assets, `monsters/*/*/gen/`, 4U / GU text
  tables, anything under `dump/`. Add files by explicit path; never `git add -A`, `git add .` or `git add -f`.
- **Never read, print or commit keys or credentials** (`prod.keys`, `title.keys`, anything in Ryujinx `system/`,
  `ryuroot/`, `*.env`).
- **IDs in `allocations.toml` never move** once shipped; new IDs only grow. Run `python3 tools/alloc.py` after editing
  it.
- **Faithful to the source game** (`game` in the package's `package.toml`): don't call a behaviour "4U" or "3U"
  without tracing it in that game's code (4U: `dump/4u/mh4u.asm`; 3U: `dump/3u/3ds/mh3u.asm`, `tools/dis4u.py [--3u]`,
  and the Wii U version's `dump/3u/wiiu/ghidra`).
  Mark findings as confirmed, strong or guess.
- **Additions only**: never replace a GU monster, quest or item.
- Don't silently change shipped output: `python3 tools/release.py` and byte comparisons against the last release
  show what a change does.

## Working
- Environment: `source .venv/bin/activate`, then `python3 tools/doctor.py` must be all "ok". GU inputs come from
  `tools/paths.py` (`GU_EXEFS`, `GU_ROMFS`, `GU_CODE`), and the GU readers are in `tools/gulib/`.
- Build one monster: `python3 monsters/<game>/<name>/build.py [STEP ...]`, then the module: `python3 module/build.py`. Step
  logs go to `dump/build_logs/<name>/`.
- The build runs on Linux and Windows: no shell scripts or Unix-only commands in it (a new step goes in the monster's
  `build.py`, through `tools/steps.py`), paths through `os.path`, and new text files opened with `encoding='utf-8'`.
- In-game tests need a human tester. After the run, read the Ryujinx log (Gogmazios:
  `monsters/4u/gogmazios/tools/gogreport.py`) and ask the tester only about what a log can't show (visuals, sound).
- Releases are the maintainer's (`CONTRIBUTING.md`, Releases): one release on this repository (the installer and the
  mod's zip), left as a draft for the maintainer.

## Code changes
Code here is maintained by hand: every line you add is a line someone maintains.
- Do what the issue asks and no more: no refactors, renames, reformatting, helpers or abstractions beyond it,
  nothing designed for later. A pre-existing bug, duplication or slowdown you notice goes in the PR's AI notes
  as a follow-up, not in the diff.
- Reuse before writing: `tools/gulib/` (GU readers), `tools/steps.py` (build steps), `tools/paths.py`, the hooks
  already in `module/`, and earlier ports' tools (`notes/porting-guide.md`). Search with `rg` first.
- Validate at the boundaries (dumped files, `package.toml`, `allocations.toml`, command-line arguments, save
  files) and fail with an error naming the file and what is wrong. No fallback or default that hides a missing or
  wrong input, and no handling for cases that cannot happen.
- Nothing half-finished ships: no stub, no TODO left in the code. Test-only behaviour goes behind an `#ifdef`
  switch that is off by default.
- Comments say why, with the evidence: the GU / 4U / 3U address, the source game's function, the measurement.
- Mod code (`module/`): read `CONTRIBUTING.md`, MHGU Recomp limits (module size, interpreted functions, speed,
  NEON) before adding a hook or growing the module.

## Quality control
- Build what you touched (the monster's `build.py` steps, `module/build.py`, `tools/ci_compile.py`) and run every
  check `CONTRIBUTING.md` (Checks) lists for the files you changed.
- A change to shipped output is compared against the last release; explain every difference. A refactor
  leaves the output byte for byte the same.
- Report what you ran and its result, with the full output when it fails; name what you did not run and why.
  Say "untested in game" when that is the case.
- Add a test only where the repo already keeps one for that area (`tools/test_*.py`, `installer/tests/`), about
  one per stated behaviour. Scratch checks stay out of the repo.
- Read your own diff before committing: no debug logging, no test switch on, no stray files.

## Commits
- Subject: `<Monster or area>: <what changed>`, lowercase after the colon, no full stop, about 50 to 72 characters,
  saying what is different now, with the issue or PR as `(#N)` at its end. Details go in the body, not the subject.
- Body, after a blank line: prose wrapped at 72 columns, in this order: the problem (the symptom, who saw it, its
  cause with the evidence: addresses, log lines, measurements), what the change does now, and how it was checked
  (quest and platform, a tool's output, or "untested in game"), with any switch that turns it off. `- ` bullets only
  for separate changes in one commit. A trivial change is a subject alone. Example: `CONTRIBUTING.md`, Workflow.

## PRs and issues
- Every PR and issue has a **Human note**: written by the person who submits it, never by an AI. Don't write, draft
  or pre-fill it; leave it to that person.
- Everything you write for a PR or an issue (description, analysis, test summary) goes under its own **AI notes**
  heading, and nowhere else.
