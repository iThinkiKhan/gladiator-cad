# V3 deck mounting plate - handoff (2026-12-09, Claude)

The [R8 plate and measured electronics assembly](../r8-measured-board-mounts-20261209/README.md) shifts A right and down 0.1414 mm each in the labelled underside view. Use the R8 coupon for the latest plate fit.

## Follow-up — R7 lower power cassette (Codex)

The [R7 cassette fit study](../power-cassette-r7-20261209/README.md) answers the board layout question below with the flat front USB-C charger, flat rear INA226, and the central BMS and insulated servo buck stack. The approved plate axes A/E/F/K are the chassis attachment points. The fit-study carrier has a 3.05 mm main web and recessed M3 nuts. Clamp K sits under the charger and should be fitted before the charger. The six-screw outer cover goes on after the boards and harness are secured.

The R7 source solid remains the 1.05 mm fit coupon. The cassette CAD passes its modeled checks. The whole-robot overlay identifies both provisional encoder envelopes as conflicting. Physical fastener projection, wire routing, actual encoder placement and carrier stiffness are open.

## Original plate handoff

Jim is handing this over to another agent. This note is where the work stopped.

## What is settled
- `Gladiator_V3_Deck_Mounting_Plate_R7` (this folder) is the agreed hole pattern.
  Jim, verbatim: "Yes, this is good. Move J .5mm to the left, commit and push. this will be our new mounting plate"
- R7 = fit coupon R6 with J moved 0.5 mm left. Coupons R2-R6 are in `../deck-fit-coupon-r*/`; each script quotes Jim's fit notes.
- Jim names holes by letter: see `Mounting_Plate_R7_hole_labels.png` (A-L). A, E, F, K are the M3 clamp bolts.
- Plate coords: plate X = chassis X - 7.5, plate Y = chassis Y - 3.0. "up" in Jim's photos = toward A (rear).
- The cad-lab Incoming copy is in `~/3D-Printer/Incoming/Gladiator_V3_Cassette_DryFit_20261208/` (old coupons in `_superseded_coupons/`).

## What is NOT settled: thickness of the real plate
R7 is still 1.05 mm, the coupon thickness. Jim: "the thinness is just for the coupon, not for the acutal mount."
Jim, verbatim, on what decides it:
"We want to securely mount our electronics with heat sinks, and we want clamping strength to support the cassette through motion. That will determine thickness"
- "heat sinks" was read as heat-set inserts (his rule: inserts or captured nuts on every service joint). Not confirmed by Jim.

Proposed to Jim (not built, not approved):
- Web about 3.05 mm (0.25 first layer + 14 x 0.20) with ribs between the clamp points.
- M2 heat-set bosses 5.05 mm tall: settled bore 2.8 x 4.0 deep plus floor.
- Clamp pads at A/E/F/K 5.05 mm thick, M3 nut pocket 2.6 mm deep in the underside, leaving 2.45 mm of plastic between the chassis and the nut.
- Needs about 6 mm bolt stick-out below the chassis. Jim, verbatim: "Currently they are only enough to hold a nut, but i will increase length as needed".
  Told him: about 4 mm longer bolts (e.g. M3x8 -> M3x12); pockets can be deepened if he goes longer.

## Open question to Jim (unanswered)
Which boards mount on this plate (BMS 60x45, USB-C charger 38.5x18, anything else) and their hole patterns?
The insert bosses and ribs cannot be placed without this. The charging cassette v4 layout was rejected on 12-06.

## Rules that apply
- Show Jim a picture before handing over a file; quote his notes verbatim; ask when a note is ambiguous.
- Deliver models (STL/FCStd) to cad-lab Incoming; Jim slices his own G-code with his presets.
- Do not commit from the main checkout (it is on masthead-v2 with other agents' uncommitted changes): use a temp worktree of `gladiator-v3-experimental`.
