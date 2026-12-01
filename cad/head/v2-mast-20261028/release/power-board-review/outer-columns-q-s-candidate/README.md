# Outer columns / Q-S proposal — collision study, not cleared

2026-11-06 latest user proposal: original layout with 5V at column12, GND at3, SCL atQ, SDA atS one position up from SCL. With GND nearest ground and JST on right, up is interpreted toward5V: SCL Q8-Q11; SDA S9-S12. Previously counted power strips11/10 retained in this study, not an instruction to retain all sockets.

## Findings against unchanged holder

Nominal 2.54-wide socket bodies in column3 (center v8.57) span v7.30..9.84, while lower opening starts v8.00: about0.70 rail overlap. Column12 bodies span v30.16..32.70 while upper opening ends32.00: about0.70 overlap. Thus GND,5V and the last SDA socket reach frame rails. Actual widths/grid datum still need fitting.

Full 25 mm potential plug stacks also touch receiver at some power positions and SCL Q. The static CAD placement mask shows rowR clear at columns8-11; R8-R11 is a better SCL trial. SDA S9-S12 still needs an upper-rail accommodation, or keep its sockets at/below column11. No frame relief was cut in this review, and no printable holder geometry changed.

These findings do not establish physical clearance with nominal-sized stand-ins or prove all ports will be occupied. See per-socket results in review.json. Native and primary STEP reopen valid; model validity does NOT imply collision clearance.

Compare ../cut-down-clearance-candidate: five sockets per power bank at B4-F4/B11-F11, SCL N10-Q10 and SDA S8-S11; all18 nominal25mm plug envelopes cleared the checked CAD. That is an alternative, not Jim's accepted final board.

Source diagram orientation: carrier left, screen/JST right, GND lower. Primary file Option_A_in_head.step excludes hypothetical Dupont plugs; ALL_PORTS files are optional occupancy studies. Red shading marks hardware projection at full plug depth. No G-code or slicer files; electronic references only, do not print. Electrical wiring/pin order not specified.
