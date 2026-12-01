# Remaining details for an accurate physical Gladiator

Answered already: connector-inclusive 117/220 mm Dupont lengths; mixed end genders; long leads only between body decks; custom mast wires; fitted repaired rotor/ring and stronger neck; left motor connection at front; right custom extensions through the power bay to the back; rear head opening passes wires only; body/mast colour groups and camera/display signal exception. Those do not need answering again.

1. **Which actual contacts does each lead use, and what are its two end types?** The FreeCAD Wire Mapping sheet gives each design connection a W-number and functional endpoints. For each real lead, record its board/header label or breadboard hole, other endpoint, male/female/ferrule/solder ends, colour and 117/220/custom length. Matching the schedule against the real bot will also identify branches where the proposed distribution layout differs. For the soldered masthead board, a labelled photo of occupied sockets and both faces is useful; include connector handling orientation. Do not change working wiring for the survey.

2. **What are the custom mast and motor-extension lengths?** Measure each installed segment end-to-end, stating whether connector bodies are included, and mark permanent joins/extensions. The right motor needs its power-bay route and any join location; left motor contact is at the front but still needs measured XYZ. Distinguish servo's original pigtail from any extension. Loose wire loops/strain relief positions matter as much as endpoint distance.

3. **Where are the real contact tips, cable exits and rear opening?** A few measurements from deck edges/mast axis, plus ruler photographs, can set board heights/orientations and header positions. For the head opening: width/height or diameter, plate thickness, and distance from two plate edges. The current routing datum is an estimate, not the actual hole. C6 and IMU board positions are photo-estimated; their mating contact heights and exact breadboard holes are particularly useful.

4. **What are the power components and exact tap locations?** Battery operating voltage, fuse amperage/type, buck model/output-current rating, distribution-board model/layout, and where buck positive and monitoring VBATT header physically tap the switch–INA–fuse–distribution chain. These last two nodes are deliberately unresolved. Record motor-terminal polarity and power wire sizes if known.

   One specific feed to check while tracing: the older written hookup puts the body IMU VCC on the S3's 3V3 header, which is still the source-recorded connection. Does the installed IMU now use a 5V feed? Your broad 5V-feed answer did not identify that individual header contact. The display reset connection remains separately recorded to CAM3V3.

5. **What are the physical wire/connector sizes?** Insulation outside diameter for Dupont, mast, motor and battery wires; connector body length/width/height; pin protrusion and insertion overlap. The model currently uses editable study values: 1.4 mm signal OD, 2.6 mm connector width and 8 mm tip-to-wire advance at each end, plus separate nominal power/coax sizes. These values are not measurements of your leads.

6. **What is the safe physical pan/tilt travel with the fitted wires?** Record the actual head direction at the saved neutral and the cable's loose/tight positions at your already established usable limits. Current firmware revision 14 is documented, but PWM values do not supply physical joint angles. No movement is required to answer the other questions.

7. **Are any installed cables missing from the module inventory?** Check USB leads, separate camera flex/ribbon or illumination leads, additional distribution jumpers and antenna pigtail. The present graph models external module connections; internal PCB traces are not separate harness wires. Audio remains disconnected and radar is recorded as never installed.

SDA/SCL voltage remains unmeasured. If you later have a measurement of their idle levels or know the pull-up arrangements, that will resolve the I2C electrical-level entry. The confirmed 5V power feeds alone do not answer it.
