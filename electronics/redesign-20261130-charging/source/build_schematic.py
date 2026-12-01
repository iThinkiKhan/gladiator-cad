"""KiCad logical module schematic generator adapted from integration-20261110."""
import csv,json,uuid
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
def uid():return str(uuid.uuid4())
def q(s):return json.dumps(str(s),ensure_ascii=False)
registry=json.loads((OUT/'connections.json').read_text())
components=registry['components']
with (OUT/'connections.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f);w.writerow(['Reference','Module','Logical terminal','Net','Evidence status','CAD object','Source','Wire colour','Colour evidence'])
 for c in components:
  for p in c['pins']:w.writerow([c['ref'],c['name'],p['pin'],p['net'],c['status'],c['cad_object'] or '',c['source'],p.get('wire_colour',''),p.get('colour_evidence','')])

# Self-contained symbols: logical terminal IDs deliberately avoid invented footprint pin order.
rootid=uid(); libs=[]; placed=[]; texts=[]
for i,c in enumerate(components):
 name=c['ref']+'_Logical'; n=len(c['pins']); half=(n-1)*1.27+3.81
 props='(property "Reference" "'+c['ref']+'" (at 0 '+str(half+2.54)+' 0) (effects (font (size 1.27 1.27))))\n'
 props+='(property "Value" '+q(c['name'])+' (at 0 '+str(-half-2.54)+' 0) (effects (font (size 1.27 1.27))))'
 pins=[]
 for j,p in enumerate(c['pins']):
  yy=(n-1)*1.27-j*2.54
  pins.append(f'(pin passive line (at -25.4 {yy:.4f} 0) (length 5.08) (name {q(p["pin"])} (effects (font (size 1.0 1.0)))) (number {q(p["pin"])} (effects (font (size 0.7 0.7)) hide)))')
 libs.append(f'(symbol "Gladiator:{name}" (pin_numbers hide) (pin_names (offset 0.5)) (in_bom no) (on_board no) {props} (symbol "{name}_0_1" (rectangle (start -20.32 {half:.4f}) (end 23 { -half:.4f}) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol "{name}_1_1" '+''.join(pins)+'))')
 col=i%5;row=i//5;x=81.28+col*101.6;y=63.5+row*63.5
 sym=f'(symbol (lib_id "Gladiator:{name}") (at {x} {y} 0) (unit 1) (in_bom no) (on_board no) (dnp no) (uuid {uid()})'
 sym+=f'(property "Reference" {q(c["ref"])} (at {x} {y-half-2.54:.4f} 0) (effects (font (size 1.27 1.27))))'
 sym+=f'(property "Value" {q(c["name"])} (at {x} {y+half+2.54:.4f} 0) (effects (font (size 1.05 1.05))))'
 sym+=f'(property "Evidence" {q(c["status"])} (at {x} {y} 0) (effects (font (size 1 1)) hide))'
 sym+=''.join(f'(pin {q(p["pin"])} (uuid {uid()}))' for p in c['pins'])
 sym+=f'(instances (project "Gladiator_Connections" (path "/{rootid}" (reference {q(c["ref"])}) (unit 1)))))'
 placed.append(sym)
 for j,p in enumerate(c['pins']):
  yy=y-(n-1)*1.27+j*2.54;xx=x-30.48
  placed.append(f'(wire (pts (xy {xx:.4f} {yy:.4f}) (xy {x-25.4:.4f} {yy:.4f})) (stroke (width 0) (type default)) (uuid {uid()}))')
  placed.append(f'(label {q(p["net"])} (at {xx:.4f} {yy:.4f} 0) (effects (font (size 0.9 0.9)) (justify right bottom)) (uuid {uid()}))')
notes=['GLADIATOR - MODULE CONNECTIONS / 2026-11-30 (rev6: charging cassette U11 BMS, U12 charger, J8 XT30, J9 balance)',
       'Logical terminals only. NO footprint pin order. OPEN_* = unresolved, intentionally isolated.',
       'J1 V1..V4 = Jim: connector facing down, LEFT to RIGHT. Not factory cavities / CAD axes.',
       'No PCB fabrication data. Passive module symbols do not validate power, levels, ratings or harness fit.',
       'CAM GPIO2=purple DC; RES=CAM3V3. S3 I2C8/9; pan10 / tilt13. Radar never installed; audio disconnected.']
for j,t in enumerate(notes):texts.append(f'(text {q(t)} (at 20 {12+j*5} 0) (effects (font (size {2 if j==0 else 1.25} {2 if j==0 else 1.25})) (justify left)) (uuid {uid()}))')
sch=f'(kicad_sch (version 20250114) (generator "eeschema") (uuid {rootid}) (paper "A2") (lib_symbols '+''.join(libs)+')'+''.join(texts+placed)+')\n'
(OUT/'Gladiator_Connections.kicad_sch').write_text(sch,encoding='utf-8')
(OUT/'Gladiator.kicad_sym').write_text('(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor") '+''.join(s.replace('(symbol "Gladiator:', '(symbol "') for s in libs)+')\n',encoding='utf-8')
(OUT/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "Gladiator") (type "KiCad") (uri "${KIPRJMOD}/Gladiator.kicad_sym") (options "") (descr "Logical module ports; no physical footprint pin mapping")))\n')
(OUT/'Gladiator_Connections.kicad_pro').write_text(json.dumps({'meta':{'filename':'Gladiator_Connections.kicad_pro','version':1}},indent=2)+'\n')
print(len(components),'modules,',sum(len(c['pins']) for c in components),'logical terminals')


