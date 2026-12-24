# MHXX Definitive Edition

**MHGU Definitive Edition, ported to Monster Hunter XX (Nintendo Switch, Japanese version 1.5.1).**

[MHGU Definitive Edition](https://github.com/Scrimas/MHGU-Definitive-Edition) by Scrimas and contributors brings
monsters from MH4U and MH3U into Monster Hunter Generations Ultimate. Each one fights with its own moves and comes with
its arena, music, quests, gear and Hunter's Notes. This fork makes the same mod run on **Monster Hunter Double Cross
(MHXX)**, the Japanese game that MHGU was built from.

> [!IMPORTANT]
> **Work in progress: nothing is playable yet.** There is no release. The mod does not load in MHXX until the first
> monster is confirmed in game. Please don't report bugs from this fork to the upstream project.

## Why a separate port

MHGU is an update of MHXX, and most of the two games is the same code. The original mod is written against MHGU's
executable, so it can't load into MHXX as it is.

- About 98% of MHGU's code matches MHXX's instruction for instruction. The monster classes the ports are built on
  have the same layout in both games (for example, the monster base class is 0xCAC0 bytes in each).
- The mod's code keeps MHGU's addresses, as the upstream notes name them. The build turns each one into MHXX's
  (`tools/gu2xx.tsv`, `tools/xx.py`). An address with no MHXX counterpart stops the build at the line that uses it,
  so nothing is guessed.
- Upstream changes can be merged as they come.

The parts that need work by hand are the ones MHGU changed: some quest list, stage and UI code, and the save layout.

## Status

| Part | State |
|---|---|
| Address translation (MHGU → MHXX) | Done for code and data. 96% of the addresses the mod uses map automatically. |
| Build from your own MHXX executable (`tools/setup_xx.py`) | In progress |
| System calls (file, socket, math imports) | Matched by name at build time |
| MHGU code that MHXX doesn't share (quest lists, stage areas, a few UI hooks) | To do, by hand |
| First monster in game | Not yet |
| Quests, gear, items, Hunter's Notes | Not yet |
| Item Box and Equipment Box expansion | Left out for now (MHGU's save layout) |

## Requirements

- Monster Hunter XX, Nintendo Switch, **Japanese version 1.5.1**, dumped from a console you own.
- Tested target: [MHXX Recomp](https://github.com/SDK1175/MHXXRecomp), the PC port of MHXX. Other ways to run MHXX
  (emulators, Atmosphère) may work later, but they are untested.

No game files, keys or converted assets are in this repository or ever will be. Everything is built from your own
dumps.

## Building

The build follows the upstream one ([CONTRIBUTING.md](CONTRIBUTING.md)): Python 3.11+, LLVM (clang, lld) on Linux
or Windows (MSYS2 UCRT64). For MHXX, first prepare your MHXX executable:

```sh
python3 tools/setup_xx.py <your MHXX ExeFS folder>   # writes dump/xx_main/ (stays on your machine)
python3 module/build.py
```

The rest of the MHXX build is still being written. See the `mhxx` branch for the current state.

## Monsters

The goal is every monster of the upstream mod: Gogmazios, Dalamadur and Shah Dalamadur, Tigerstripe Zamtrios,
Stygian Zinogre, Black Gravios, Monoblos, Tidal Najarala, Shrouded Nerscylla, Desert Seltas Queen and Desert Seltas,
Crimson Fatalis (4U), Black Diablos, Blue Yian Kut-Ku, Red Khezu, Purple Gypceros, Pink Rathian, Azure Rathalos,
Emerald Congalala, Berserk Tetsucabra, Dah'ren Mohran, Rusted Kushala Daora, Ash Kecha Wacha, Plum Daimyo Hermitaur,
Oroshi Kirin, White Monoblos, Brute Tigrex, Molten Tigrex, Great Jaggi, and the Frenzied and Apex monsters.

None of them runs in MHXX yet.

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
