# Codex notes - V3 R7 power cassette - 2026-12-09

The accepted mounting plate is commit c9b499a and the incoming R7 file matched its
Git blob. The new carrier takes its contact face and A/E/F/K from that file, then
adds the board supports and cover interfaces. See
[cassette design and verification](../../../cad/body-v3/archive/power-cassette-r7-20261209/README.md).

Reopened both native models and all six STLs. The local test covers 82 checks.
The whole-robot overlay clears the metal deck and motor cans. Front and rear
encoder envelopes clash with the charger and INA regions. They are provisional.
The branch's whole-robot source and electrical registry remain the baseline for
subsequent electrical changes.

Measure the mounted lead routes and check screw ends, plug clearance, hardware
tool access and board retention before a wired fit. Validate the carrier web
and recessed M3 seats on an empty assembly.

## Electronics mounting follow-up

The R7 board-mount derivative recorded in
[cad](../../../cad/body-v3/archive/r7-electronics-mounts-20261209/README.md)
uses 11 blind M2 insert seats and two adjustable buck-edge capture clips.
FreeCAD passed 123 modeled clearances, the insert checks and all eight STLs.
Check the real charger hole centers, BMS assembly height, and clear PCB
margins for the buck clips before a wired fit.

## R8 measured-board follow-up

Jim supplied flat bottoms on charger, BMS and buck and no mounting holes on
the BMS. The INA terminal tails extend 1.6 mm and logic pins 1.0 mm from the
underside. The charger has two direct M2 mounts, and the buck holes locate it
on a round pin and a relieved pin. See
[measured board mounts](../../../cad/body-v3/archive/r8-measured-board-mounts-20261209/README.md).
The final instruction for hole A was the 0.20 mm diagonal toward bottom-right
in the labelled view. A moved +0.1414 mm on both plate axes. R8 coupon and
carrier use the same shift. All 17 screw receivers for printed parts use M2
heat sets. The R7 mounts remain as design history.
