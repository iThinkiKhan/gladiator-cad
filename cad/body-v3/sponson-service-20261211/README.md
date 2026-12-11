# Gladiator V3 sponson support and service study

Based on the promoted r6 Experimental assembly from December 11, 2026 (`81adfb9`). Open [the FreeCAD study](Gladiator_V3_Sponson_Service.FCStd) or view the [assembled model](Sponson_Service_Installed.png), [left bay with its lid raised](Sponson_Service_Open.png), and [deck keys with the upper deck hidden](Sponson_Deck_Keys.png).

## How the sponsons are supported

Each r6 sponson uses three M2 fasteners into the rail and five vertical M2 fasteners into the upper deck. The two front deck screws on each side also clamp the corresponding driver bracket. The deck is tied to the frame by six more M2 screws. There is no direct joint from the sponson to the lower aluminum chassis plate.

The study adds two gusseted keys to each sponson at Y = 34 and 109 mm. Each nominal 5 × 11 mm key engages the existing 4 mm upper deck. It has a tapered entry and 0.35 mm nominal clearance per side. The upper deck seats down on the sponson rim. The screws provide clamp force. If the joint shifts under a side load, the keys bear against their matching slots, distributing that load into the upper deck and frame. The two keys are spaced 75 mm apart to help resist twisting in plan. The sides mount to the rails first. Lower the upper deck onto all four keys, then install the existing upper-deck screws.

## Vehicle references and the changes they informed

- Caterpillar groups regular maintenance points behind a side service door on the D3K2. On Gladiator, a separate two-screw lid lets you reach the left rear bay without pulling the driver assemblies or the common upper deck. The opening is nominally 29 × 44 mm before the two insert lugs. The right bay stays closed here because the modeled power board occupies that deck area. [Caterpillar D3K2](https://h-cpc.cat.com/cmms/v2?cid=406&f=product&gid=262&it=product&lid=en&nc=1&pid=1000005041&sc=J520)
- Bobcat designs its tracked undercarriages with debris cleanout in mind. For Gladiator, the over-track space stays open at the ends and outboard. The four outboard nose corners taper in plan to remove the square edges that a side obstacle could catch. The sensor apertures stay in their r6 positions. [Bobcat undercarriage maintenance](https://www.bobcat.com/na/en/buying-resources/parts-service/6-tips-extend-life-of-undercarriage)
- The Hägglunds BV 206 drawings show how a wide body can use the footprint above the tracks. That’s the packaging advantage of the sponson approach on Gladiator. Use the bays for light accessories and harnesses. Keep dense power storage down between the tracks, where lateral weight balance is easier to manage. [BV 206 operator manual, vehicle drawings](https://pioneerrentals.ca/wp-content/uploads/2019/04/Hagglund_BV206D6_en.pdf#page=21)

## CAD checks and open fit items

See [the fit report](sponson-fit.json). CAD tests cover part fit, key flank engagement, both M2 lid insert pockets, a vertical removal path for the lid, the approximate track and wheel geometry, and interference with the four r6 ToF sightlines. The four revised parts fit the Ender-3 Neo build volume. The narrowest modeled gap to either track or wheel is 7 mm per side, matching r6. The track references are approximate and the checks use static CAD. On the robot, check track play and debris space, fit the key and insert tolerances, then verify sponson flex and thermal behavior with the installed drivers. Final ToF module and connector dimensions, wiring routes, and the power-board mounting pattern are still open. The existing Experimental assembly remains the reference.

## Rebuild

Set `GLADIATOR_R6` to the r6 FreeCAD file and `GLADIATOR_SPONSON_OUT` to the output directory, then run `xvfb-run -a freecad build_sponson_service.py`. The [builder](build_sponson_service.py) verifies the source model hash before building the study.
