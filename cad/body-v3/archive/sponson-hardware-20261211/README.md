# Gladiator V3 sponson service hardware

Open [the FreeCAD review assembly](Gladiator_V3_Sponson_Hardware.FCStd). The study builds on the December 11 keyed-deck model. Look under **Sponson service parts** for the removable pieces and **Sponson wiring and nominal connector envelopes** for the trial harness. [Installed](Sponson_Hardware_Installed.png) · [Bay wiring](Sponson_Bay_Wiring.png) · [Nose parts removed](Sponson_Replaceable_Nose.png)

## Bay harness and disconnects

Each bay brings its front and rear sensor leads along the inner wall to a six-way, polarized locking connection at Y = 72 mm. Four tie anchors in each bay are built into the sponson. The **deck-side half releases upward**. Its mate clips into a 1.9 mm trial panel that screws to the sponson on two M2 heat-sets. The disconnected bay connector can pass through the deck opening as the deck lifts. With the deck lifted, remove the two M2 screws to swap the little connector panel.

The trial pair is Molex Micro-Fit 3.0 **43020-0600** (panel plug) and **43025-0600** (receptacle). The CAD uses housing envelopes and a stepped trial opening. Check the clip engagement in the small connector panel with the actual housings before printing the sponsons. Use the drawing to confirm orientation before pinning the harness. [Molex panel plug](https://www.molex.com/en-us/products/part-detail/430200600) · [Molex mechanical drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/430/43020/430200601_sd.pdf?inline=)

Six ways allow supply, ground, SDA, SCL, and separate front/rear XSHUT lines in each bay. This is a conductor allocation. Confirm breakout supply and logic levels, pin order, and the control-side wiring on the bench. Label the two sides before crimping. Each CAD branch shows a nominal 2.5 mm jacket. Leave at least 25 mm of free pigtail travel before the first tie so the sensor can be pulled forward to unplug it. Driver feeds remain separate from the sensor connectors.

## Removable sensor carriers

All four noses use the same tray and retaining cap. The tray registers to the nose, the cap supports the board around its edges, and one front-access M2 screw secures the assembly. Remove that screw, draw the carrier outward, then unplug the pigtail. The protective cheeks sit ahead of the recessed carrier face. The modeled boards use the prior r6 25 × 13 × 1.6 mm envelope and the original sensor axes. Measure the real breakout, solder protrusions and plug before printing the production carrier. Test the assembled lens opening on the actual sensor. [ST optical guidelines](https://www.st.com/resource/en/application_note/dm00542648-cover-window-guidelines-for-the-vl53l1x-longdistance-ranging-timeofflight-sensor-stmicroelectronics.pdf#page=15)

## Replaceable rub blocks

The four tapered blocks use the same print. Each is 22 mm long, 10 mm high and projects 3.8 mm from the side. Two recessed M2 screws go in from outside into blind 2.8 mm heat-set pockets with local reinforcement. The blocks sit above the track path, where they can take a glancing scrape and be replaced individually.

## Model fit and use

[CAD check report](fit-checks.json) records modeled interference, the sensor and plug extraction paths, insert wall thickness, and the static track gap. Track removal was deferred. The installed preview uses placeholder electronics. Fit the real module, cable and connector before committing to a full-body print. Candidate fasteners are M2 × 8 for each sensor carrier and M2 × 6 for the rub blocks and connector panels. Check head height and screw engagement on the actual hardware.

The `fit-parts` folder holds geometry-only meshes for one carrier tray, one cap, one rub block and one connector panel. The complete editable assembly contains both sponsons and the deck. Use your normal slicing workflow for any fit prints.

## Rebuild

Point `GLADIATOR_SPONSON_BASE` at the prior keyed-deck FreeCAD study and `GLADIATOR_SPONSON_OUT` at the output directory. Run `xvfb-run -a freecad build_sponson_hardware.py`. The builder checks the source hash before changing the assembly.
