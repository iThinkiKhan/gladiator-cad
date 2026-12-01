"""Publish current-model pointers and a manifest after successful validation."""
import json,hashlib
from pathlib import Path
O=Path(__file__).resolve().parents[1];R=O.parents[1]
for name in ['build-validation.json','redesign-validation.json','electrical-validation.json','workbench-validation.json','mechanical-interface-validation.json','mechanical-audit.json']:
 assert json.loads((O/name).read_text())['passed'],name
build=json.loads((O/'build-validation.json').read_text())
assert build['native_sha256']==hashlib.sha256((O/'Gladiator_Redesign.FCStd').read_bytes()).hexdigest()
summary='Revision5: 27 source modules / 40 nets / 131 canonical terminals, 29 proposed distribution contacts, 72 external conductors + 25 internal bridges, 23 logical internal bus equivalences. Component/assembly placement and contact offsets drive native wire recomputation. 117/220mm stock includes connectors;220 only top/bottom deck, mixed genders unassigned; mast custom. Source geometry, logical graph, KiCad netlist, saved-file reopening and component/mast/stock edit tests pass.'
summary=summary.replace('Revision5:','Assembly revision6 / electrical registry5:')+' Added169 native mounting coordinate systems:58 interfaces with documented roles and111 source-CAD bore axes. Six hood inserts use the current installed rail transforms and match the Oct22 bore/access audit. Rail/deck/chassis datums, peg/slot patterns, switch shelf and head bores are now directly reusable. Current-source geometry audit and rail-datum movement checks pass. See MECHANICAL_HARDPOINTS.md in the package.'
pointer='''# Gladiator electrical/mechanical redesign - 23 November 2026

Current editable native model: `electronics/redesign-20261123/Gladiator_Redesign.FCStd`.
Guide: `electronics/redesign-20261123/README.md`.
Remaining physical measurements: `electronics/redesign-20261123/QUESTIONS_FOR_JIM.md`.
Windows mirror: `X:/Projects/Gladiator/electrical-redesign-20261123/`.

'''+summary+'''

Jim confirms stronger step13 neck and repaired rotor/ring FITTED. Left motor connects FRONT; RIGHT custom extended motor leads run through the power bay toward BACK. Rear head mounting-plate opening behind camera/display accepts WIRES ONLY. New routes use explicitly unmeasured guide/contact positions. Latest camera holder has no clips. Radar was never installed; audio remains disconnected.

The native graph is complete at module level. Physical headers, individual lead gender/colour allocation, custom lengths/joins, actual contact XYZ and opening dimensions still require survey. 11 or more candidate bends may need review against editable study thresholds; use the live DesignStatus fields and validation report. No collision/motion clearance or cut-length acceptance is claimed. Buck/sense takeoff nodes remain separate and unlocated. SDA/SCL voltage unmeasured;5V refers to power feeds. Current PC firmware snapshot records100kHz I2C and mast contractrev14, not a measured mechanical neutral.

FeaturePython harness runtime is installed on cad-lab. In a new FreeCAD session open normally; an already-running session can use the package Open_Redesign.FCMacro. Jim asked to keep desktop interaction off while using the computer; no model was opened or changed in his active FreeCAD desktop. Background model authoring/checks used a separate virtual display.

Prior November11 baseline is preserved under electronics/integration-20261110. Its unrepaired-rotor status and grouped route guides are historical. Original source CAD and other working-tree changes are preserved. No robot/firmware or printer/slicer operations.
'''
pointer=pointer.replace('11 or more candidate bends',str(len(build['design_issues']))+' candidate bends')
(R/'docs/ELECTRICAL_INTEGRATION.md').write_text(pointer)
status=R/'docs/ai/STATUS.md';s=status.read_text()
h='## Electrical/mechanical redesign - 2026-11-23'
block=h+'\n\n'+summary+' Jim confirms stronger neck and repaired rotor/ring FITTED, left motor front, right custom extensions rear through power bay, rear head opening wires only. See docs/ELECTRICAL_INTEGRATION.md. Proposed physical allocations remain explicit. No robot/printer commands.\n\n'
if h not in s:s=s.replace('## Electrical/mechanical integration',block+'## Electrical/mechanical integration',1)
else:
 start=s.index(h);end=s.find('\n## ',start+len(h));end=len(s) if end<0 else end+1;s=s[:start]+block+s[end:]
s=s.replace('NOT printed or fitted.','At the November13 report it was not printed/fitted; Jim confirmed the stronger neck and repaired rotor/ring FITTED on November23.')
status.write_text(s)
shared=R/'docs/ai/SHARED.md';s=shared.read_text();entry='\n2026-11-23 - '+summary+' Current reference: docs/ELECTRICAL_INTEGRATION.md. Jim confirms neck/rotor fitted; motor and rear-head pass-through routing corrections included. Contact survey/custom lengths still open.\n'
if entry.strip() not in s:shared.write_text(s+entry)
agent=R/'docs/ai/agents/codex.md';s=agent.read_text();entry='\n2026-11-23 - Created electronics/redesign-20261123 native FeaturePython wire/connector assembly with movable component/parent assemblies, connector-inclusive stock constraints and JSON edit round-trip.131 source terminals preserved;72 external conductors+25 internal bridges;23 internal logical equivalences. Fresh-process save/reopen/component/mast/stock/too-short tests pass. Current PC firmware metadata100kHz/rev14; no live hardware commands. Jim requested no computer use during work; desktop input stopped; delivery remains on disk.\n'
if entry.strip() not in s:agent.write_text(s+entry)
entry='\n2026-11-23 - Mechanical completeness update:169 native LCS datums (58 reviewed-role interfaces/111 unclassified CAD bore axes), independent movable rails/decks, current source freshness audit. Pocket mouths separated from external tool-cylinder origins; sixhood4.6x7.5 inserts preserve actual±0.643746deg splay and M3x20 mounting audit. Legacy straight-rail Y128 obstruction disproved by current limited D4 access probe; full access remains unverified. Source solids unchanged; wire topology unchanged; no desktop control or hardware commands.\n'
s=agent.read_text()
if entry.strip() not in s:agent.write_text(s+entry)
manifest={str(p.relative_to(O)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(O.rglob('*')) if p.is_file() and p.name!='SHA256SUMS.json' and '__pycache__' not in p.parts and not p.name.endswith(('.log','.FCBak','.FCStd1'))}
(O/'SHA256SUMS.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(summary);print('Manifest entries',len(manifest))
