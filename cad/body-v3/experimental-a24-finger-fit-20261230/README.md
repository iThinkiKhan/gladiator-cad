# Gladiator A24: sponsons that go on and off by hand (30 Dec 2026)

**Experimental master since 2026-12-30** (Jim: "Promote A24 and push it"). The [A23](../experimental-a23-middle-joint-20261228/README.md) master it replaced is in `previous_master_backup/`. `stl/` holds every body part. Not printed yet.

A23 with looser spine tabs on both sponsons (02, 03). Everything else, spine included, is A23. See `pictures/FINGER_FIT.png`.

## Why
Jim, 30 Dec, A23 left sponson into the printed spine: "The left sponson is still too tight mating with the spine. we need to to be less. This would be an adequete pressure fit, but it is too hard to put on or remove with fingers"

The sliced tab widths match the model, so slicing is not the cause. The gap was 0.14 mm per side at the tightest point. Likely used up by walls printing slightly fat, the socket mouths being the spine's first layer (they have a 0.4 mm bevel, but the preset has no elephant-foot compensation), and sharp tab corners in sharp socket corners. Not proven.

## Changes
| Tab | Gap per side, A23 | A24 | Gap behind, A23 | A24 |
|---|---|---|---|---|
| Front, rear (Y 110, 31) | 0.14 | **0.30** | 0.20 | 0.34 |
| Middle (Y 70.5) | 0.40 | **0.46** | 0.40 | 0.40 |

- Back corners of all three tabs cut 0.6 mm.
- Screw counterbore 6.2 mm on all three (front and rear were 6.6), so 0.7 mm or more of plastic stays behind the screw head.
- 45 degree seat, screw positions and the outside are unchanged. The three M3 screws hold the sponson, not friction.

The Engineer C color CAD (`../experimental-a23-engineer-c-20261229`) still shows the A23 sponsons; its print folder already has the A24 STLs.

## Fit strips
Spine edge of the left sponson with all three tabs at true spacing. `Fit_Strip_A_1_notch` = this model. `Fit_Strip_B_2_notches` = 0.40 mm per side (middle 0.56), for if A is still tight: build with `GAP=.45 TAG=B`.

## Checked
470 objects, none invalid, only the two sponsons differ from A23. 879 pairs, no overlaps. Both sponsons lift straight out. S3 tray, BNO stand and rail still come out. STLs closed, one piece. Test slices, supports off, 5 mm brim: left 8 h 47, right 8 h 29, both strips together 1 h 44; all pass the start-code guard, nothing starts in mid-air.

## Build
`source/build.py` (env `M` = A23 FCStd, `OUT`, `GAP=.35`, `STRIP`), `assemble.py` (`NEW`), `checks.py` (`OLD`, `PART`).
