# Gladiator electrical/mechanical model - CURRENT: revision 6, 30 November 2026

Current editable native model: `electronics/redesign-20261130-charging/Gladiator_Redesign.FCStd` (Jim made this the primary
ECAD/MCAD build on 2026-12-01). Guide: `electronics/redesign-20261130-charging/README.md`.

Revision 6 = the 23 November model plus the under-deck charging cassette v2
(`cad/battery-cassette/charge-cassette-v4-20261206/` since 6 December; v3 on 5 December, v2 before that). It adds U11 BMS, U12 USB-C charger (port forward), J8 XT30 and J9
balance plug. BT1 minus moves to CELL_NEG, and robot GND becomes the BMS P- output. It has 31 modules, 45 nets,
151 terminals and 112 conductors. KiCad ERC has 0 errors, and all six validation files pass. Wiring picture:
`electronics/redesign-20261130-charging/Charging_Wiring_rev6.png`.
The body-v3 rear pod is NOT in this build yet (Jim, 2026-12-01: hold off).

## Previous release (23 November 2026), kept unchanged in `electronics/redesign-20261123/`

Current editable native model: `electronics/redesign-20261123/Gladiator_Redesign.FCStd`.
Guide: `electronics/redesign-20261123/README.md`.
Remaining physical measurements: `electronics/redesign-20261123/QUESTIONS_FOR_JIM.md`.
Windows mirror: `X:/Projects/Gladiator/electrical-redesign-20261123/`.

Assembly revision6 / electrical registry5: 27 source modules / 40 nets / 131 canonical terminals, 29 proposed distribution contacts, 72 external conductors + 25 internal bridges, 23 logical internal bus equivalences. Component/assembly placement and contact offsets drive native wire recomputation. 117/220mm stock includes connectors;220 only top/bottom deck, mixed genders unassigned; mast custom. Source geometry, logical graph, KiCad netlist, saved-file reopening and component/mast/stock edit tests pass. Added169 native mounting coordinate systems:58 interfaces with documented roles and111 source-CAD bore axes. Six hood inserts use the current installed rail transforms and match the Oct22 bore/access audit. Rail/deck/chassis datums, peg/slot patterns, switch shelf and head bores are now directly reusable. Current-source geometry audit and rail-datum movement checks pass. See MECHANICAL_HARDPOINTS.md in the package.

Jim confirms stronger step13 neck and repaired rotor/ring FITTED. Left motor connects FRONT; RIGHT custom extended motor leads run through the power bay toward BACK. Rear head mounting-plate opening behind camera/display accepts WIRES ONLY. New routes use explicitly unmeasured guide/contact positions. Latest camera holder has no clips. Radar was never installed; audio remains disconnected.

The native graph is complete at module level. Physical headers, individual lead gender/colour allocation, custom lengths/joins, actual contact XYZ and opening dimensions still require survey. 20 candidate bends may need review against editable study thresholds; use the live DesignStatus fields and validation report. No collision/motion clearance or cut-length acceptance is claimed. Buck/sense takeoff nodes remain separate and unlocated. SDA/SCL voltage unmeasured;5V refers to power feeds. Current PC firmware snapshot records100kHz I2C and mast contractrev14, not a measured mechanical neutral.

FeaturePython harness runtime is installed on cad-lab. In a new FreeCAD session open normally; an already-running session can use the package Open_Redesign.FCMacro. Jim asked to keep desktop interaction off while using the computer; no model was opened or changed in his active FreeCAD desktop. Background model authoring/checks used a separate virtual display.

Prior November11 baseline is preserved under electronics/integration-20261110. Its unrepaired-rotor status and grouped route guides are historical. Original source CAD and other working-tree changes are preserved. No robot/firmware or printer/slicer operations.
