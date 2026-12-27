# MHXX Definitive Edition

<p><b>English</b> · <a href="README.ko.md">한국어</a></p>

**MHGU Definitive Edition, ported to Monster Hunter XX (Nintendo Switch, Japanese version 1.5.1).**

[MHGU Definitive Edition](https://github.com/Scrimas/MHGU-Definitive-Edition) by Scrimas and contributors brings
monsters from MH4U and MH3U into Monster Hunter Generations Ultimate. Each one fights with its own moves and comes with
its arena, music, quests, gear and Hunter's Notes. This fork makes the same mod run on **Monster Hunter Double Cross
(MHXX)**, the Japanese game that MHGU was built from, through [MHXX Recomp](https://github.com/SDK1175/MHXXRecomp),
the PC port of MHXX.

> [!IMPORTANT]
> Please don't report bugs from this fork to the upstream project. Report them here, in
> [Issues](https://github.com/SDK1175/MHXX-Definitive-Edition/issues), or on MHXX Recomp's
> [report site](https://mhxx-port-report.duckdns.org).

## Download and install

Releases: [MHXX Definitive Edition](https://github.com/SDK1175/MHXX-Definitive-Edition/releases) (tags ending in
`-mhxx`). **MHXX Recomp 0.11.3 or later is required.**

1. Download `MHXX-DE-<version>.zip`.
2. Extract it into the `mods` folder of your MHXX Recomp folder. `mods\MHXX-DE\` should hold `exefs`, `romfs` and
   `mod.json`.
3. If you had put the English-version (MHGU) Definitive Edition folder in by hand, remove it: the MHGU build does not
   run on MHXX.

**The first launch can show a black screen for about a minute** while MHXX Recomp fits the mod's 10,000-odd textures
to MHXX's files. Later launches start right away.

## What's in it

The 6.0.1 release carries the whole upstream 6.0.1 mod:

- **36 4U monsters**: Gogmazios, Dalamadur, Shah Dalamadur, Stygian Zinogre, Black Gravios, Monoblos, White Monoblos,
  Rusted Kushala Daora, Dah'ren Mohran, Crimson Fatalis, 8 Apex monsters (Rajang, Deviljho, Zinogre, Gravios, Diablos,
  Tidal Najarala, Tigrex, Seregios), subspecies and variants
- **10 4U maps**: Speartip Crag, Battlequarters (with its 4th area), Heaven's Mount, Great Desert, Everwood, Sunken
  Hollow, Tower Summit and more, with their minimaps and full maps
- **The Apex system**: the red aura, hard parts that deflect, weakening, the Frenzy virus, 4U music
- **Wystones**: Item Box → Manage Equipment → Manage Wystones; pick two and use them in quests
- **Apex Deviants tab** at the Gathering Hall quest counter
- **Item Box of 46 pages**, larger Equipment Box, 200 My Set slots
- 4U monster gear, materials and size records (crowns)

Good to know:

- **Quest, gear and item names are in English**, as the mod has no Japanese or Korean text. Monsters that MHXX already
  has keep the game's own names.
- **G Rank quests** (Gogmazios and others) are taken, as everywhere in MHXX, at the **Wyverian ship tavern**.
- **Saves**: what the mod adds (items, gear, quest records) is kept in its own files in the save folder
  (`mhgu_de_1.bin` and others). Back them up with your save. Removing the mod leaves the game's own save as it was.
- **Multiplayer**: everyone in the lobby needs the same versions of the mod and MHXX Recomp.
- **MHGU Utility-based plugins** (Hunter's Compendium and others) can crash on the Item Box sort button. Remove that
  plugin if it happens.
- Not checked yet: some event quests.

## Why a separate port

MHGU is an update of MHXX, and most of the two games is the same code. The original mod is written against MHGU's
executable, so it can't load into MHXX as it is.

- About 98% of MHGU's code matches MHXX's instruction for instruction. The monster classes the ports are built on
  have the same layout in both games (for example, the monster base class is 0xCAC0 bytes in each).
- The mod's code keeps MHGU's addresses, as the upstream notes name them. The build turns each one into MHXX's
  (`tools/gu2xx.tsv`, `tools/xx.py`). An address with no MHXX counterpart stops the build at the line that uses it,
  so nothing is guessed.
- MHGU and MHXX keep some files in different places (quest and map files, map UI); `tools/mhxx_romfs.py` adds them
  where MHXX looks for them.
- Upstream changes can be merged as they come.

## Requirements

- [MHXX Recomp](https://github.com/SDK1175/MHXXRecomp) 0.11.3 or later, with Monster Hunter XX, Nintendo Switch,
  **Japanese version 1.5.1**, dumped from a console you own. Other ways to run MHXX (emulators, Atmosphère) are
  untested.

No game files, keys or converted assets are in this repository or ever will be.

## Building

The build follows the upstream one ([CONTRIBUTING.md](CONTRIBUTING.md)): Python 3.11+, LLVM (clang, lld) on Linux
or Windows (MSYS2 UCRT64). For MHXX, first prepare your MHXX executable, then build the module and package it with an
extracted upstream release:

```sh
python3 tools/setup_xx.py <your MHXX ExeFS folder>   # writes dump/xx_main/ (stays on your machine)
python3 module/build.py
python3 tools/mhxx_package.py <upstream release's "MHGU Definitive Edition" folder> <output folder>
```

The Apex (Frenzy) tables are built from your own MH4U files when they are in `dump/4u/`; without them the build says
so and leaves the tables empty.

## Credits

All the monster ports, the engine of the mod and its tools are the work of **Scrimas and the contributors of
[MHGU Definitive Edition](https://github.com/Scrimas/MHGU-Definitive-Edition)**. See [CREDITS.md](CREDITS.md).
This fork only adapts it to MHXX.

- [@Rukasu1609](https://github.com/Rukasu1609): 24 monster ports, from Black Gravios to Great Jaggi
- [@jM5557](https://github.com/jM5557): support for yuzu, Eden and other yuzu-based emulators
- [Jeremiah V10](https://fanonmonsterhunter.fandom.com/wiki/User:Jeremiah_V10): the Crimson Fatalis icon

## License

GNU General Public License v3.0 or later (GPL-3.0-or-later), as the upstream project. You can redistribute and modify
this project under version 3 of the License or, at your option, any later version. See [LICENSE](LICENSE). Game data
and assets stay their owners' and are not covered by this license.
