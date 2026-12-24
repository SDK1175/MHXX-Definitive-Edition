# Contributing

Thanks for helping. Read this file first. `ARCHITECTURE.md` maps the repo, and `notes/porting-guide.md` explains how a
monster port is done.

**No game data ever goes into this repo** (not in commits, issues or PRs): every asset is rebuilt locally from your
own dumps. The project is GPL-3.0-or-later. By contributing, you agree to license your work under the same terms as
this entire project (GPLv3 or later).

Questions while you build? Ask in #dev-chat on the [Discord server](https://discord.gg/9J4H4x8Fzc) (pick *Helping build the
mod* in Channels & Roles to see it).

## Ways to help

| You want to | You need |
|---|---|
| **Report a bug** | The game and the mod, nothing else. Open an issue, or post in #bug-reports on the [Discord server](https://discord.gg/9J4H4x8Fzc) (see below). |
| **Fix something** | The full setup below. |
| **Port a new monster** | The full setup, then `notes/porting-guide.md`. Open an issue first, so nobody else starts the same monster. |
| **Work on the installer** | Rust only, no game files: [The installer](#the-installer) below. |

### Report a bug

On GitHub or in #bug-reports on the [Discord server](https://discord.gg/9J4H4x8Fzc), the same three things:

1. Say which release you run and how you installed it: with the installer (it shows the release at the top, e.g.
   2.0.0) or by hand (`core-x.y.z` and every zip, all from the same release). Then on which emulator or console, and
   solo or online. On MHGU PC Recomp, first update it to the latest version (v0.22.4 or later), clear its `cache/`
   folder and relaunch the game, and say whether the issue is still there.
2. Give the steps: quest, monster, what you did, and what happened versus what you expected (4U behaviour if you
   know it).
3. Attach the **log** of the session. In Ryujinx: File > Open Logs Folder, then the newest file. A screenshot or
   clip helps with anything visual.

On GitHub, the form also asks for a **Human note**: a few lines written by you, never by an AI. Anything an AI wrote
goes in **AI notes**, the form's last field ([Human note and AI notes](#human-note-and-ai-notes)).

## Requirements

- **Linux or Windows** (macOS is untested). Every build script is Python, so no shell is needed.
- Python 3.11 or newer, plus `clang`, `lld`, `llvm` (llvm-objdump, llvm-nm), `ffmpeg` built with libsoxr, and `opus`.
  - **Linux:** from your package manager. Arch: `clang lld llvm ffmpeg opus`. Debian / Ubuntu: `clang lld llvm ffmpeg
    libopus0`.
  - **Windows:** Python from [python.org](https://www.python.org/downloads/) (tick "Add python.exe to PATH"). The
    other tools come from [MSYS2](https://www.msys2.org): install it, open the **MSYS2 UCRT64** terminal and run
    `pacman -S mingw-w64-ucrt-x86_64-{clang,lld,llvm-tools,ffmpeg,opus}`, then add `C:\msys64\ucrt64\bin` to your
    PATH (Windows search: "Edit the system environment variables" > Environment Variables > Path > New). Run the
    commands below in a normal PowerShell, not in the MSYS2 terminal.
- About **30 GB** of free disk: about 12 GB for the GU RomFS, 3 GB for the 4U ROM, 4 GB for the 3U ROM and its
  RomFS, and room for the converted files; 6 GB more for the optional Wii U 3U.
- [Ryujinx](https://ryujinx.app) with your own keys and your own MHGU, to extract the game files and to test.

`python3 tools/doctor.py` (Windows: `python tools/doctor.py`) checks all of this, and prints the fix for anything
missing.

## What to dump, and how

Everything comes from games you own. The tools check versions by SHA-256 (`tools/doctor.py`).

| Put this | Here | How |
|---|---|---|
| MH4U **EUR**, decrypted `.3ds` | `dump/4u/base/` | GodMode9 on your 3DS: dump the cartridge (or the installed eShop title) as a decrypted `.3ds`. |
| MH4U **v1.1 update (EUR)**, decrypted `.cia` | `dump/4u/update/` | GodMode9: build a decrypted CIA of the installed update. |
| MHGU **v1.4 ExeFS** | `dump/gu_exefs/` | Ryujinx: right-click MHGU > Manage Title Updates > **1.4.0**, then right-click > Extract Data > **ExeFS**. |
| MHGU **v1.4 RomFS** | `dump/gu_romfs/` | Ryujinx, with 1.4.0 still selected: right-click > Extract Data > **RomFS** (12 GB). |
| *(optional)* 4U DLC extdata | `dump/4u/extdata_4u/` | Your 3DS extdata. Only the event-quest builders use it. |
| *(optional)* 3U DLC extdata | `dump/3u/extdata/` | Your 3DS extdata of MH3U (Checkpoint): `quest1`..`quest4` hold the downloaded event quests. |
| *(optional for now)* MH3U **EUR**, decrypted `.3ds` | `dump/3u/3ds/base/` | GodMode9, as MH4U (3U never got an update). Needed once a 3U monster ships; until then `doctor.py` only warns. |
| *(optional for now)* MH3U **Wii U EUR** game and **v32 update**, decrypted | `dump/3u/wiiu/base/`, `dump/3u/wiiu/update/` | [dumpling](https://github.com/emiyl/dumpling) on your Wii U: the game's and the update's `code/ content/ meta/` folders. 3U ports take their textures and sounds from it (larger than the 3DS ones). |

Only the EUR 4U and 3U are supported: the tools read fixed code addresses of EUR 4U v1.1, EUR 3U and the EUR Wii U
3U v32. Both MHGU extractions must be **v1.4**, the version the mod targets (`doctor.py` tells you if the update was
not applied).

Your keys come from your own Switch (Lockpick_RCM) and live in Ryujinx's `system/` folder. Never copy them into the
repo.

## Quick start

**Linux:**

```sh
git clone https://github.com/Scrimas/MHGU-Definitive-Edition.git && cd MHGU-Definitive-Edition
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
source .venv/bin/activate          # fish: source .venv/bin/activate.fish
# put your dumps in dump/ (table above), then:
python3 tools/setup.py             # makes the rest of dump/ (a few minutes; safe to re-run)
python3 tools/doctor.py            # every line must be "ok"; each failure prints its fix
python3 monsters/4u/gogmazios/build.py   # one monster (each one has its own build.py), about a minute
python3 module/build.py            # the code module (all monsters) -> module/out/
GOG_MOD_ROOT=~/.config/Ryujinx/mods python3 module/build.py install   # into your Ryujinx mods folder
```

**Windows** (PowerShell):

```powershell
git clone https://github.com/Scrimas/MHGU-Definitive-Edition.git; cd MHGU-Definitive-Edition
py -m venv .venv; .venv\Scripts\pip install -r requirements.txt
.venv\Scripts\Activate.ps1         # if refused: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
setx PYTHONUTF8 1                  # once, then open a new PowerShell (the tools read and write UTF-8 text)
# put your dumps in dump\ (table above), then:
python tools\setup.py
python tools\doctor.py
python monsters\gogmazios\build.py
python module\build.py
$env:GOG_MOD_ROOT = "$env:APPDATA\Ryujinx\mods"; python module\build.py install
```

Then start MHGU in Ryujinx and play the monster's quest. To remove the mod, delete the `MHGU Definitive Edition`
folder in `<Ryujinx mods>/contents/0100770008dd8000/` (Linux: `~/.config/Ryujinx/mods`, Windows:
`%APPDATA%\Ryujinx\mods`), and unequip that monster's gear before removing it. `module/build.py install` also removes
`MH4U Port`, the mod's folder before 2.0.0. Without `GOG_MOD_ROOT` it installs into `ryuroot/`, the maintainer's
isolated test setup (`tools/ryutest.sh`, Linux only).

A monster's `build.py` runs its steps in order, one line each, with the step's own output in
`dump/build_logs/<monster>/<step>.log`. `build.py STEP ...` re-runs only those steps; `build.py --list` lists them.
A ported arena is a map package of its own (`maps/<game>/<map>/build.py`, same runner): build the map a monster
`requires` (its `package.toml`) too; `module/build.py install` installs the required maps with the monster. A new
arena = a new map package (`notes/porting-guide.md`, Phase 5).

Feature and test switches are C `#ifdef`s: `GOG_DEFINES="NAME1 NAME2" python3 module/build.py` (PowerShell:
`$env:GOG_DEFINES = "NAME1 NAME2"` first). Release builds use none. `python3 tools/release.py all` builds and packages a
full release into `dump/release/` ([Releases](#releases-maintainer) below); it builds several packages at once, one per
CPU (`-j N` for another number, `-j 1` for one at a time).

## The installer

`installer/` is the MHGU Definitive Edition Installer (Rust + Slint), the app players use. It needs no game files and
none of the setup above: only [Rust](https://rustup.rs) (stable), and on Linux the xkbcommon development package
(Debian / Ubuntu: `libxkbcommon-dev`; fontconfig is loaded at start, not linked). `installer/README.md` maps its code;
`notes/installer.md` is its design.

```sh
cargo test --manifest-path installer/Cargo.toml --workspace          # unit tests (synthetic saves, no game data)
cargo build --manifest-path installer/Cargo.toml -p mhgu-de-core --bin mhgu-de-cli
python3 installer/tests/cli_test.py                                 # end to end: a fake release, every place kind
cargo run --manifest-path installer/Cargo.toml -p mhgu-de-installer  # the window, on the real releases
python3 installer/tools/i18n.py                                     # after changing a shown string: the catalogs
python3 installer/tools/window_matrix.py OUT new=installer/target/release/mhgu-de-installer  # window size, Linux
```

It reads the releases of this repository (its own files and the mod's zip in each);
`MHGU_DE_RELEASES=<folder>` points it at a local release instead (a `releases.json` in the GitHub API's shape, see
`installer/README.md`), to test a release before it is published.

## Ghidra projects (optional)

To read 4U, 3U (3DS and Wii U) and GU code as C, `tools/ghidra_names.py` builds headless
[Ghidra](https://ghidra-sre.org) projects of the games' code (after `tools/setup.py`) and puts every name the repo
knows into them. It needs Ghidra 12.1 or newer
and the JDK Ghidra asks for: `ghidra-analyzeHeadless` on PATH (NixOS), otherwise set `GHIDRA_HEADLESS` to Ghidra's
`support/analyzeHeadless` (Windows: `support\analyzeHeadless.bat`).

```sh
python3 tools/ghidra_names.py project   # once: GU, 4U, 3U 3DS and Wii U projects (about 50 minutes)
python3 tools/match4u.py build          # optional: the 4U <-> GU function pairs apply puts in (about a minute)
python3 tools/ghidra_names.py apply     # after new names land in the code or notes (about a minute)
```

- `project` seeds the function starts Ghidra's auto-analysis misses in these stripped C++ binaries (vtable and
  table-only functions): GU from `tools/gulib` (`asm.starts()`) plus the functions only a jump table reaches
  (`tools/sym.py` table_only_starts), 4U and 3U from every `push {.., lr}` of `dump/4u/mh4u.asm` /
  `dump/3u/3ds/mh3u.asm`, the Wii U 3U from every `stwu r1,-n(r1)` prologue of `dump/3u/wiiu/mh3u_wiiu.elf`. That
  gives about 71,000 GU, 33,000 4U, 26,000 3U and 72,000 Wii U 3U functions, against about 40,000 and 26,000 (GU,
  4U) without seeds. The 3U projects get no names yet: `apply` covers GU and 4U. `apply` adds the jump-table ones to an
  older project too.
- `apply` names what is confirmed: the `FN(...)` / `MAIN(...)` defines of `module/game.h` not marked S / W / guess,
  other files' defines rated (C) on their line, their 4U counterparts where `notes/api-map.md` rates the pair C, and
  the engine's class vtables. Every MtDTI class whose getDTI sits at slot 5 of exactly one vtable gets
  `<Class>_vtable` (about 3,200 GU and 970 4U classes), each slot function the class that introduces it
  (`uEm057_00_vt125`, `cUnit_vt5`; about 24,000 GU and 6,400 4U functions), GU classes also `_ctor`,
  `_newInstance`, `_dti_vtable` where that pattern checks out. Everything else it knows becomes a comment:
  unconfirmed defines ("mhgu-de code calls this NAME"), the mod's hook sites, slot functions without one owner. It
  renames only functions that still have Ghidra's own names, and lists every skip in
  `dump/ghidra_names/*.applied.txt` (the refused classes and functions, by reason, in `report.txt`). Rate a define
  (C) once it is checked, then re-run.
- Once `python3 tools/match4u.py build` has written `dump/match4u/pairs.tsv`, `apply` also puts its 4U <-> GU
  function pairs in: a comment on both functions naming the counterpart and its rating (C / S / W), and for a C pair
  (a same-named class's getDTI, newInstance, own MtObject slots) the counterpart's name on a function that has none.
  Re-run the build after new names land, then `apply`: it removes the counterpart comments the new list dropped.
- `apply` then gives the monster object its layout (`tools/ghidra_types.py`): structures of both games' monster
  classes and enemy record (GU `uEnemyBase` / `uEnemy` / `uFestaEnemy` / `uEmXXX_YY`, `EnemyRec`, `EnemyWork`; 4U
  `uEnemy` / `uEmNNN`, `EnemyW`), from the `EN_*` / `REC_*` / `MOT_*` offset defines and the notes' `| 4U | GU |`
  offset tables. A field gets its name when its define is confirmed as above, the rest a field comment. `this` gets
  its structure only where that is certain (a class namespace + `__thiscall`: names stay, the qualified name gains
  `uEm001_00::` / `uEnemy::`): the monster classes' and the enemy base classes' own slot functions, and every
  function all of whose references are calls or tail branches that pass the monster in r0 from already typed code,
  with no pointer to it (the action handlers, the shared helpers only monster code calls). The class says what the
  object always is in the game's code, not which class declares the function. Slots that return a struct through r0
  (GU 54, 203, 229) are never typed. Conflicts and what was left out: `dump/ghidra_types/report.txt`.

## Analysis tools (optional)

Read-only scripts over what `tools/setup.py` makes in `dump/`. None changes the build or what ships; only fxsheet
writes files (PNGs, by default into `dump/fxsheet/`). Each file's docstring gives its options and what it cannot see.

```sh
# ports
python3 tools/fncheck.py                         # FN() typedefs vs the argument registers the GU callee reads
python3 tools/xref.py {4u|gu} field OFF          # every load / store of a field offset, by function
python3 tools/xref.py {4u|gu} em N               # compares of em number N with the em-ID field (4U W+0x1c0)
python3 tools/xref.py {4u|gu} calls ADDR         # every bl / b to ADDR, with the constant arguments set before it
python3 tools/variants_gu.py CLASS               # a GU class's variant / ID reads, variant returns, shell posts
python3 tools/aiclosure.py TABLE TABLE ...       # native actions each AI table starts (TABLE: arc path or gu:NAME)
# effects
python3 tools/fxaudit.py --ports                 # every port's motion effects (PEL list 1) vs their 4U MEF records
python3 tools/fxsheet.py ARC EFL_PATH [--4u ARC4U EFL_PATH4U]   # one EFL's textures and colours, 4U beside GU
python3 tools/arcdiff.py A B                     # two arcs (files or GU RomFS paths), PEL records field by field
python3 tools/gate4u.py ENTRY|all [--actions]    # the 4U actions that let each MEF b0 record play, per port
# bugs
python3 tools/logreport.py [LOG] [--port PREFIX] # any port's Ryujinx log (default: the newest)
python3 tools/hookcheck.py                       # every hook / patch site vs GU main
python3 tools/sym.py {gu|4u} ADDR ...            # name an address: function, offset, repo names, vtable slots
python3 tools/match4u.py {4u|gu} ADDR ...        # its counterpart in the other game, rating, evidence (`build` first)
```

fncheck (MISSING) and hookcheck (PROBLEM) exit 1 on a finding; `fxaudit.py 4U_ARC GU_ARC` audits one arc.

These tools find the code and data shapes they know. A hit is solid; an empty result means "none found this way",
not "absent". Count a clean scan as one clue, never as proof, before calling something "4U behaviour" or "not there":
a stage survey once called Gogmazios' pile bunker unreachable because it never looked in the class that holds it
(`notes/porting-guide.md`, "Monster gimmicks hide in generic classes").

## Workflow

1. Open or pick an **issue** for the change, and say you are on it.
2. Branch from `main`: `wip/<topic>` (e.g. `wip/issue-6-effects`), one topic per branch.
3. Commit messages: a short subject, `<Monster or area>: <what changed>` (lowercase after the colon, no full stop,
   about 50 to 72 characters, the issue as `(#N)` at its end), then a blank line and a body wrapped at 72 columns:
   the problem and its cause, what the change does now, and how it was checked. A trivial change is a subject
   alone. For example:

   ```
   Wystones: gui_patch moved off Switch Axe Amped's checked bytes (#70)

   Switch Axe Amped 2.0.4 checks the first 0x10 bytes of rGUI_vt16
   (0xb7f988) and stays off on a mismatch. 4.0.0 hooked that function's
   entry (gui_patch, the Item Box's tenth row), so the plugin stayed off.

   gui_patch now sits at 0xb7f998, past the fixup's load of the raw
   file: the plugin's entry hook and ours chain. PLUGIN_CHECKED lists
   the functions the plugins check, so no hook lands there again.

   Tested on MHGU Recomp 0.21.4 with Switch Axe Amped: the plugin
   active, the Item Box's tenth row and the Wystone UI as before.
   ```
4. Test in-game before asking for review, and say how you tested (quest, solo or online, what you checked).
5. Open a PR to `main`, with its Human note ([Human note and AI notes](#human-note-and-ai-notes)). Keep it
   reviewable: one topic, no unrelated reformatting.

### Before a PR

The PR template has this list too:

- [ ] The Human note is yours; everything an AI wrote is under AI notes.
- [ ] No game data or keys: `python3 tools/check_repo.py --all` passes, the pre-commit hook is on.
- [ ] New IDs claimed in `allocations.toml`, shipped IDs unchanged: `python3 tools/alloc.py` passes.
- [ ] `python3 tools/ci_compile.py` passes.
- [ ] Tested in-game on **Ryujinx and on MHGU Recomp**. The Recomp lets some bugs through that crash an emulator or
  a Switch: a read of a null or unmapped address gives 0 there, and a bad write is dropped. If you can't test on
  both, say which one you used.
- [ ] MHGU Recomp's `log.txt` has no `[forge] [WARN]` line naming `subsdk1`. The Recomp logs each such bad access by
  the mod's code there, even though the mod is no Forge plugin; `python3 tools/logreport.py` lists them.
- [ ] Mod code changed: the module still fits MHGU Recomp ([MHGU Recomp limits](#mhgu-recomp-limits)): `module/build.py`
  passes, and `log.txt`'s count of functions run in the interpreter leaves room for cheats.
- [ ] Notes and docs updated: `monsters/<game>/<name>/notes/`, `ARCHITECTURE.md`, `CONTRIBUTING.md` if the setup
  changed.

## Rules

- **No game data in git.** That covers ROMs, RomFS files, converted assets (`monsters/*/*/romfs/`), generated tables
  (`monsters/*/*/gen/`) and anything else holding 4U / GU bytes or text. `.gitignore` covers the usual places. Add files
  by explicit path, check `git status` before every commit, and never use `git add -f` on ignored paths.
- **No keys or secrets**, anywhere.
- **IDs are claimed in `allocations.toml`.** Every game-wide ID a port takes (registry index, em number, file IDs, save
  slots, text / icon / Notes entries, quest IDs) lives there; `python3 tools/alloc.py` checks it. Starting a port?
  Open a **draft PR early** that only adds your `allocations.toml` entry, so two ports never take the same IDs. Once a
  monster has shipped, its IDs never change, because saves and quests keep them.
- **Faithful to its source game** (4U or 3U, `game` in its `package.toml`): a port is finished when its looks,
  arena, behaviour, music, SFX, quest ranks, drops and gathering match that game. Stand-ins are known deviations,
  listed as such.
- Everything is **added** to GU: never replace a GU monster, quest or item.
- Releases are matched sets: core and monster zips from different releases are never mixed.

## Code changes

Code here is maintained by hand: every line you add is a line someone maintains.

- Do what the issue asks and no more: no refactors, renames, reformatting, helpers or abstractions beyond it, nothing
  designed for later. A pre-existing bug, duplication or slowdown you notice goes in the PR as a follow-up, not in
  the diff.
- Reuse before writing: `tools/gulib/` (GU readers), `tools/steps.py` (build steps), `tools/paths.py`, the hooks
  already in `module/`, and earlier ports' tools (`notes/porting-guide.md`). Search the repo first.
- Validate at the boundaries (dumped files, `package.toml`, `allocations.toml`, command-line arguments, save files)
  and fail with an error naming the file and what is wrong. No fallback or default that hides a missing or wrong
  input, and no handling for cases that cannot happen.
- Nothing half-finished ships: no stub, no TODO left in the code. Test-only behaviour goes behind an `#ifdef` switch
  that is off by default ([Quick start](#quick-start)).
- Comments say why, with the evidence: the GU / 4U / 3U address, the source game's function, the measurement.
- Mod code (`module/`) has limits on MHGU Recomp that Ryujinx does not show ([MHGU Recomp limits](#mhgu-recomp-limits)).

### Quality control

- Build what you touched (the monster's `build.py` steps, `module/build.py`, `tools/ci_compile.py`) and run every
  check [Checks](#checks) lists for the files you changed.
- A change to shipped output is compared against the last release (`tools/release.py`); explain every difference.
  A refactor leaves the output byte for byte the same.
- Say what you ran and its result, and what you did not run and why; "untested in game" when that is the case.
- Add a test only where the repo already keeps one for that area (`tools/test_*.py`, `installer/tests/`), about one
  per stated behaviour. Scratch checks stay out of the repo.
- Read your own diff before committing: no debug logging, no test switch on, no stray files.

## Checks

- **Pre-commit hook** (`tools/hooks/pre-commit`, switched on by `tools/setup.py`): runs `tools/check_repo.py`, which
  refuses files in game-data folders, game file types (`.arc`, `.3ds`, `.nsp`, ...), binaries over 256 KB and key
  material. If it refuses a file, unstage it (`git restore --staged <file>`); never bypass it with `--no-verify`.
- **CI** (`.github/workflows/ci.yml`, every PR and push to `main`, no game files needed): the same check on every
  tracked file, `tools/alloc.py` (IDs), every Python file compiles, and every C file of the module compiles
  (`tools/ci_compile.py`; it cannot link, which needs GU's `main`). Run them locally before a PR: on a PR from a
  fork, CI and Installer CI start only once the maintainer approves the run.
- **Save code**: a change to `module/save.c` (the mod's save store and slot leases) runs `python3 tools/test_save.py`
  too: it runs that file as ARM code under unicorn on a fake character, no game files needed.
- **Save files**: a change to `module/modsave.c`, `installer/core/src/modsave.rs` or `tools/modsave.py` (the mod's own
  save files, notes/mod-save-format.md) runs `python3 tools/test_modsave.py [system ...]` and `python3 tools/modsave.py
  test [system]`: C and Rust against the Python reference, byte for byte, on a synthetic slot and on copies of your
  own saves. A change to `module/savefile.c` runs `python3 tools/test_savefile.py` too (its hooks under unicorn with
  GU's pack, parse and writes modelled around them).
- **Boxes**: a change to the Item Box's or the Equipment Box's words in `module/build.py`, `module/itembox.c` or
  `module/equipbox.c` runs `python3 tools/test_itembox.py` / `python3 tools/test_equipbox.py` (GU's own box methods
  with the patched words under unicorn, against models of GU's rules).
- **Installer CI** (`.github/workflows/installer.yml`, every push and PR touching `installer/`): `cargo fmt --check`,
  the unit tests, the catalogs (`installer/tools/i18n.py --check`) and `installer/tests/cli_test.py`, on Linux and
  Windows.

## MHGU Recomp limits

MHGU Recomp runs GU recompiled, but the mod's own code and every GU function the mod patches run in its interpreter.
That brings limits Ryujinx does not have; check them after a change to `module/`:

- **Module size.** The module must end by guest 0x3000000, after the room Recomp keeps for GU's own subsdk0: its
  image (data offset + data size + bss, page-rounded) stays at or below 0x2ab000 bytes, or Recomp exits with code 23
  ("no room for exefs/subsdk1 ... in the code region"). `module/build.py` refuses a bigger module, and only warns
  when built with switches (`GOG_DEFINES`), whose test builds may be Ryujinx only. A hook whose site + 8 has the same
  remainder mod 0x40000 as another hook's needs a second 256 KiB entry window; move one of them by an instruction
  (`flyin4u_plane` in `module/build.py`, `notes/equip-box.md`, Playtest).
- **Interpreted functions.** Each GU function a hook sits in or an IPS word patches takes a slot in a table of 1024
  (512 before Recomp 0.22.4), shared with the player's cheats. `log.txt` gives the mod's count ("[mods] ...: N
  function(s) run in the interpreter now"); a cheat left without room logs "cannot take effect". A new hook in an
  already-hooked function costs nothing.
- **Speed.** The whole GU function around a hook runs interpreted, so a hook in a hot or long one (list loaders, box
  methods, GUI fixups) slows the game on Recomp; that was the cause of every Recomp slowdown so far. Put the hook
  in the caller, a vtable copy or a C replacement instead, and measure before and after with `MHGU_INTERP_STATS=1`
  (add `MHGU_JIT=0` for the worst case).
- **NEON.** The interpreter lacks NEON widening ops (`vaddw`, `vaddl`, `vmull`, ...), which clang's auto-vectorizer
  emits by itself; Recomp stops with "unsupported neon 3diff". `module/build.py` refuses them and names the function:
  put `#pragma clang loop vectorize(disable) interleave(disable)` on the loop.

## Releases (maintainer)

A release is one GitHub release on this repository: the installer's files and the mod's all-in-one zip (what the
installer installs, and what players extract by hand; past GitHub's 2 GiB per file, its parts `.part1.zip`,
`.part2.zip`..., each a zip of its own) and its update zips (the files changed since the previous release, the newest
X.Y.0 and the newest X.0.0 from 4.1.0 and 5.0.0 on: the installer's alone, never extracted by hand), drafted, published
by hand. (Releases 2.0.0 to 3.1.1 put the
mod's zips on [MHGU-Definitive-Edition-Packages](https://github.com/Scrimas/MHGU-Definitive-Edition-Packages), one per
package.)

1. Write the release's section in `notes/release-news.md` (`## v<version>`: **New** / **Fixed**, one short line each
   for players).
2. Bump the versions: `module/core.toml` (core), the `package.toml` of each changed package (`requires_core` too when
   it needs the new core), and `installer/Cargo.toml` to the same version (the workflow refuses a tag that does not
   match it). Build the installer once so `installer/Cargo.lock` follows (CI builds `--locked`), and commit all of it.
3. `python3 tools/release.py all --hd <pack>`: builds everything without test switches, checks it and packages
   `dump/release/v<version>/` (the all-in-one zip or its parts, the update zips, the HD zip, the icons zip,
   `manifest.json`, `NOTES.md`: the release's text). The update zips are made against the `manifest.json` of each earlier release in
   `dump/release/`.
   Test that folder in game through the installer (`MHGU_DE_RELEASES`, above), on MHGU Recomp and on Ryujinx, with
   no `[forge] [WARN]` line naming `subsdk1` in the Recomp's `log.txt` ([Before a PR](#before-a-pr)).
   It also puts the release first in the bug report form's release list
   (`.github/ISSUE_TEMPLATE/bug_report.yml`): commit that file before the tag.
   The HD texture pack comes first: `tools/hdtex.py pack <upscaled> <pack>` (from the maintainer's upscaled textures,
   see `tools/hdtex.py`). It becomes `Zip-MHGU-Definitive-Edition-HD-<version>.zip`: a mod folder of its own for
   players who extract by hand, files of the mod's folder for the installer.
4. Tag `main`: `git tag v<version> && git push origin v<version>`. The Installer workflow builds the .exe and the
   AppImage for x86_64 and arm64, starts each on its system (Windows, Windows 11 on ARM, Linux, Linux on ARM) and
   drafts the release "MHGU Definitive Edition <version>" here.
5. `python3 tools/release.py publish`: adds the all-in-one zip (or its parts), the update zips, the icons zip,
   the HD zip and `manifest.json` to
   the draft and gives it `NOTES.md` as its text. The release stays a draft: until it has them, the installer has
   nothing to install from it.
6. Check the draft, then publish it: it becomes this repository's Latest release, which the installer installs.

Pre-releases: `release.py all --hd <pack> --pre N` (version `<core>-pre.N`), published as GitHub pre-releases; the installer
offers them only when its Settings switch is on.

## Human note and AI notes

AI tools are welcome for code, PRs, PR descriptions and issues, but a person stays in the loop. Every PR and every
issue has a **Human note**, under a heading of that name, written by the person who submits it and never by an AI:
what they want, what they checked themselves (in game, in the code) and what they are unsure of. Everything an AI
wrote or found for it (a description, an analysis, a test summary) goes under its own **AI notes** heading, and
nowhere else; leave that section out when no AI was used. Code an AI wrote comes in through a PR, whose Human note
covers it. The PR template and the issue forms have both sections.

## Using an AI coding assistant

`AGENTS.md` gives AI tools the hard rules and where to start. You are responsible for what you submit: check its
claims against the code, and never paste game data into a chat.
