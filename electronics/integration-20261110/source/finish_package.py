"""Record the current reference package and hash deliverables after successful rebuild."""
import hashlib,json
from pathlib import Path
O=Path(__file__).resolve().parents[1];R=O.parents[1]
f=json.loads((O/'freecad-validation.json').read_text());e=json.loads((O/'electrical-validation.json').read_text())
reg=json.loads((O/'connections.json').read_text())
assert f['passed'] and e['passed']
assert f['terminal_count']==e['terminals']
assert f['net_count']==e['nets']
counts=f"{e['modules']} module records / {e['nets']} nets / {e['terminals']} logical terminals"
summary=f"Revision{reg['revision']}: {counts}; {len(f['route_guides'])} unmeasured route guides, four nominal PDB net overlays, {len(json.loads((O/'audit-tables.json').read_text()))} audit spreadsheets, eight WireViz drawings, power-path drawing and13 questions with Jim's answers. Native reload/solid/source-volume checks and exact KiCad netlist comparison pass. ERC{e['erc_errors']}errors / {e['erc_warnings']}intentionally open-terminal warnings."
pointer=f'''# Gladiator electrical/mechanical integration — 2026-11-11

Current unified native reference: `electronics/integration-20261110/Gladiator_Electrical_Mechanical.FCStd`.
Guide: `electronics/integration-20261110/README.md`.
Answers: `electronics/integration-20261110/QUESTIONS_FOR_JIM.md`.
Remaining: `electronics/integration-20261110/REMAINING_QUESTIONS.md`.

{summary}

Jim confirms switch -> INA -> fuse -> distribution, VBATT motor branches and a buck path to5V. Current5V power feeds are joined; exact buck/sense-header tap positions remain unlocated. Fuse and monitoring-header functional modules are included. Reverse fault repaired, audio disconnected, LiDAR functioning, C6-only external antenna, rotor unrepaired. Current nominal old rotor/ring shown; proposed repairs hidden. Latestv4 camera tray/cover registered by exact CAM-reference vertex matching, without clips.

Buck/fuse ratings, physical contact mapping and measured cable geometry remain open. Jim explicitly clarified5V means power feeds only; SDA/SCL have not been measured. Known3V3/reset wiring retained. Passive symbols/checks do not establish physical fit or electrical ratings. CAD construction pose is not calibrated servo neutral.

November11: photos now establish relative C6/IMU location and orientation. Separate zero-thickness outline references have explicit photo-estimated XYZ/height; prior combined envelope retained hidden. Body/mast colour key: white/purple UART+driver controls (individual allocation unknown), orange/yellow5V, grey/brown/blackGND, greenSCL, blueSDA. Jim explicitly excludes local camera-to-screen signals; their verified November9 colours remain. Camera/display power/GND follow general colours. See BODY_MAST_COLOUR_KEY.md and native Body Mast Colour Key / Photo Placement sheets. Original named photo files became unavailable before archiving; conversation observations and null-hash provenance retained, no substituted originals.

Original source CAD and other working-tree changes preserved. No live robot commands, firmware changes, slicing or G-code. Prior baselines preserved under cad-lab ~/backups/gladiator-ecad-before-*.
'''
(R/'docs/ELECTRICAL_INTEGRATION.md').write_text(pointer)
status=R/'docs/ai/STATUS.md';s=status.read_text();h='## Electrical/mechanical integration — 2026-11-10'
block=h+'\n\n'+summary+' Updated2026-11-11: body/mast colour scheme confirmed, camera-to-screen signals excepted while power/GND included. C6/IMU photos received; individual outlines have explicitly estimated poses, no measured height/contacts.5V power-only clarification resolved; SDA/SCL unmeasured. See docs/ELECTRICAL_INTEGRATION.md. No live hardware commands.\n\n'
if h in s:
 start=s.index(h);stop=s.find('\n## ',start+len(h));stop=len(s) if stop<0 else stop+1;s=s[:start]+block+s[stop:]
else:s=s.replace('## Project\n',block+'## Project\n',1)
s=s.replace("Last reviewed: 2026-11-10 (Codex; electrical integration)","Last reviewed: 2026-11-11 (Codex; photos/colour integration)")
status.write_text(s)
for rel,entry in [
 ('docs/ai/SHARED.md','\n2026-11-11 — Electrical integration revision4: body/mast colour groups confirmed; camera-to-display signals excluded, power/GND included. C6/IMU photos received; separate zero-thickness outlines use estimated poses. Exact TX/RX colour allocation, contacts, height and cable dimensions remain unknown. See docs/ELECTRICAL_INTEGRATION.md.\n'),
 ('docs/ai/agents/codex.md','\n2026-11-11 — Added two conversation photo observations and Jim colour key with explicit display-signal exception; individual white/purple signal assignment not inferred. C6 catalog17.8x21 outline and measured BNO15x26 outline in estimated relative poses, no thickness/height or clearance claim. Combined envelope hidden; electrical module links and UART/IMU route anchors now target outlines. New colour-key/photo-placement sheets. Original named photo files disappeared before archive; null-hash provenance records limitation. Source CAD unchanged; no robot/printer actions.\n')]:
 if reg["revision"]>=4 and "2026-11-10" in entry:continue
 path=R/rel;s=path.read_text()
 if entry.strip() not in s:path.write_text(s+entry)
for rel,entry in [
 ('docs/ai/SHARED.md','\n2026-11-10 — Electrical integration revision3 / Jim answers: '+summary+' Series chain switch/INA/fuse/distro confirmed;VBATT motors + buck5V. Rotor unrepaired; proposed repair hidden; latest case without clips. Reverse repaired; audio disconnected; LiDAR working; C6-only antenna. Current reference: `docs/ELECTRICAL_INTEGRATION.md`.\n'),
 ('docs/ai/agents/codex.md','\n2026-11-10 — Applied Jim answers (revision3). '+summary+' Added logicalF1fuse/J7monitorheader; seriespowerchain and shared5V feeds recorded, exactbuck/sensetaps explicitly unlocated. Restored nominal oldrotor/ring fromv2Mast at identicalcoordinates, hid proposedM2splitringrepair. Replaced oldercase withv4native tray/cover via exact107solidCAMreference vertices+volume registration; no clips. Originalsources unchanged. Rotor damage not modelled. Reverse repaired/audio disconnected/LiDARworking/C6antenna userreports recorded.5V answer not interpreted asGPIO/I2C voltage; concise clarification pending. Photo offered forC6/IMU. No livehardware/printer commands.\n'),
 ('docs/ai/HISTORY.md','\n## 2026-11-10 — Applied Jim wiring/build answers (Codex)\n'+summary+' User evidence and remaining details: docs/ELECTRICAL_INTEGRATION.md.\n')]:
 if reg["revision"]>=4 and "2026-11-10" in entry:continue
 path=R/rel;s=path.read_text()
 if entry.strip() not in s:path.write_text(s+entry)
for p in [O/'Gladiator_Electrical_Mechanical.FCStd1']:
 if p.is_file():p.unlink()
for p in O.glob('*.FCBak'):
 if p.name.startswith('Gladiator_Electrical_Mechanical.'):p.unlink()
manifest={str(p.relative_to(O)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(O.rglob('*'))
 if p.is_file() and p.name not in ['SHA256SUMS.json','build-freecad.log','rebuild.log'] and '__pycache__' not in p.parts and not p.name.endswith('.tmp')}
(O/'SHA256SUMS.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(summary);print('Deliverable hashes:',len(manifest))
