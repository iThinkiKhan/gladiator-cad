# Codex notes - V3 R7 power cassette - 2026-12-09

The accepted mounting plate is commit c9b499a and the incoming R7 file matched its
Git blob. The new carrier takes its contact face and A/E/F/K from that file, then
adds the board supports and cover interfaces. See
[cassette design and verification](../../../cad/body-v3/power-cassette-r7-20261209/README.md).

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
[cad](../../../cad/body-v3/r7-electronics-mounts-20261209/README.md)
uses 11 blind M2 insert seats and two adjustable buck-edge capture clips.
FreeCAD passed 123 modeled clearances, the insert checks and all eight STLs.
Check the real charger hole centers, BMS assembly height, and clear PCB
margins for the buck clips before a wired fit.
