# Gladiator CAD

> **Looking to build or study Gladiator?** Go to **[Gladiator-V1-Skeletal](https://github.com/iThinkiKhan/Gladiator-V1-Skeletal)**, the finished first robot: printable parts, firmware and docs for other makers. The story of the early build is in [Gladiator-V0.5](https://github.com/iThinkiKhan/Gladiator-V0.5).
>
> **This repository is the working CAD and agent workspace** for the next robot. It is deliberately a development tree and is not organised for builders.

CAD, firmware and documentation for Gladiator, a tracked robot with a camera mast head. Owner: Jim. Shared by Jim and several AI agents (Claude, Codex, Micro).

**Agents: read [AGENTS.md](AGENTS.md) first.** Printer safety rules are in [docs/safety/PRINTER.md](docs/safety/PRINTER.md) and are mandatory before touching any print file.

## Branches

| Branch | Use |
|---|---|
| `gladiator-v3-experimental` | Active work: the V3 body (A-series). Start here. |
| `main` | Older V2 baseline, updated less often. |
| `masthead-v2`, `v2-frame-shell`, `codex/*` | Old topic branches, kept for history. Do not build on them. |

## Where things are

| Path | What |
|---|---|
| `MASTER MODEL/Experimental/Gladiator_Experimental.FCStd` | Jim's one-file overview of the current experimental body (A9). Read-only for agents: replace only when Jim says so. |
| `MASTER MODEL/Gladiator_V3.FCStd` | V3 master. |
| `cad/body-v3/` | V3 body work. See [cad/body-v3/INDEX.md](cad/body-v3/INDEX.md) for which folder is current. |
| `cad/v2/`, `cad/head/`, `cad/master/` | V2 chassis, mast head and V2 master (built and in use). |
| `cad/battery-cassette/`, `cad/power-board/`, `cad/drivers/` | Subsystem CAD. |
| `firmware/` | PC-side firmware mirror (public repo: never commit secrets). |
| `docs/` | Engineering docs. `docs/ORIENTATION.md` first (axes, which end is front). |
| `docs/ai/` | Agent coordination: STATUS (newest first), SHARED, DECISIONS, HANDOFF, HISTORY, `agents/<name>.md`. |
| `docs/archive/` | Stale top-level notes kept for reference. |
| `measurements/` | Measured values with provenance. These beat anything in CAD. |
| `scripts/` | Build, verify and slicing helper scripts. |

## Current state in four lines

1. **A9** is the current Experimental master. The center cover carries the power board, and the body has a black center and skirts with grey sponsons.
2. **A1–A8** record the earlier stages of the V3 body. See [the body index](cad/body-v3/INDEX.md).
3. A9 still needs harness, thermal and physical fit checks before print preparation.
4. `docs/ai/STATUS.md` has the newest entries at the top of the file.

## Rules that bite

- No G-code in this repo. Jim slices his own, with his own presets.
- Any print-bound file must satisfy the limits in `docs/safety/PRINTER.md` (retract, bed and Z limits).
- Keep one file in `MASTER MODEL/Experimental/`.
- Archived folders had their internal paths rewritten after the move and were not re-run.
