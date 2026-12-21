# Gladiator CAD

> **Looking to build or study Gladiator?** Go to **[Gladiator-V1-Skeletal](https://github.com/iThinkiKhan/Gladiator-V1-Skeletal)**, the finished first robot: printable parts, firmware and docs for other makers. The story of the early build is in [Gladiator-V0.5](https://github.com/iThinkiKhan/Gladiator-V0.5).
>
> **This repository is the working CAD and agent workspace** for the next robot. It is deliberately a development tree and is not organised for builders.

CAD, firmware and documentation for Gladiator, a tracked robot with a camera mast head. Owner: Jim. Shared by Jim and several AI agents (Claude, Codex, Micro).

**Agents: read [AGENTS.md](AGENTS.md) first.**

## This branch is the V2 baseline

`main` holds the built V2 robot (chassis, rails, deck, mast head). It is updated less often.

**All current V3 work is on the `gladiator-v3-experimental` branch**, including the experimental master model, the V3 body (A-series) and the printer safety notes (`docs/safety/PRINTER.md`). Start there for anything new.

| Branch | Use |
|---|---|
| `gladiator-v3-experimental` | Active work. Start here. |
| `main` | V2 baseline (this branch). |
| `masthead-v2`, `v2-frame-shell`, `codex/*` | Old topic branches, kept for history. Do not build on them. |

## Where things are on this branch

| Path | What |
|---|---|
| `cad/v2/`, `cad/head/`, `cad/master/` | V2 chassis, mast head, V2 master model. |
| `cad/drivers/`, `cad/power-board/`, `cad/power-switch/` | Subsystem CAD. |
| `cad/print-ready/` | Older print files (check `_superseded/` before use). |
| `firmware/` | PC-side firmware mirror. This repo is public: never commit secrets. |
| `docs/` | Engineering docs. `docs/ORIENTATION.md` first (axes, which end is front). |
| `docs/ai/` | Agent coordination: SHARED, DECISIONS, HANDOFF, `agents/<name>.md`. |
| `measurements/` | Measured values with provenance. These beat anything in CAD. |
| `scripts/` | Build, verify and slicing helper scripts. |

## Rules that bite

- No G-code in this repo. Jim slices his own, with his own presets.
- Printer limits (retract, bed size, Z) are mandatory for any print-bound file. The full text is in `docs/safety/PRINTER.md` on the experimental branch.
