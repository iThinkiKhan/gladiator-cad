"""Generate module-level KiCad connectivity from evidence, not footprint pin orders."""
import csv, json, uuid
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
OUT.mkdir(exist_ok=True)
def uid(): return str(uuid.uuid4())
def q(s): return json.dumps(str(s),ensure_ascii=False)
components=[]
def module(ref,name,cad,pins,status,source):
    components.append(dict(ref=ref,name=name,cad_object=cad,pins=[dict(pin=p,net=n) for p,n in pins],status=status,source=source))
FW='source-evidence/BoardConfig.h (canonical PC, 2026-11-10 snapshot)'
PDB='source-evidence/masthead-pdb-wiring.md (Jim 2026-11-06), DEVELOPMENT_CURRENT.md (2026-11-09)'
module('U1','ESP32-S3 + expander','Ref_S3Board',[
 ('GPIO2','LEFT_EN'),('GPIO42','LEFT_RPWM'),('GPIO41','LEFT_LPWM'),
 ('GPIO16','RIGHT_REN'),('GPIO11','RIGHT_LEN'),('GPIO17','RIGHT_RPWM'),('GPIO12','RIGHT_LPWM'),
 ('GPIO8','I2C_SDA'),('GPIO9','I2C_SCL'),('GPIO4_TX','S3_TO_C6'),('GPIO5_RX','C6_TO_S3'),
 ('GPIO10','PAN_PWM'),('GPIO13','TILT_PWM'),('GND','GND'),('3V3','3V3_S3'),
 ('SUPPLY','OPEN_S3_SUPPLY'),('GPIO7_BENCH','OPEN_BENCH_JUMPER')],
 'GPIO assignments current; power input path and bench jumper presence unverified',FW)
module('U2','XIAO ESP32-C6 gateway','Ref_Breadboard',[
 ('GPIO17_RX','S3_TO_C6'),('GPIO16_TX','C6_TO_S3'),('GND','GND'),('SUPPLY','OPEN_C6_SUPPLY')],
 'UART 460800 baud; exact placement within breadboard envelope unknown','source-evidence/GatewayConfig.h; BoardConfig.h')
for ref,side,cad,pins in [('U3','LEFT','Ref_DrvV5_Board_L',[('R_EN','LEFT_EN'),('L_EN','LEFT_EN'),('RPWM','LEFT_RPWM'),('LPWM','LEFT_LPWM')]),('U4','RIGHT','Ref_DrvV5_Board_R',[('R_EN','RIGHT_REN'),('L_EN','RIGHT_LEN'),('RPWM','RIGHT_RPWM'),('LPWM','RIGHT_LPWM')])]:
 module(ref,'BTS7960 '+side,cad,pins+[('GND','GND'),('B_MINUS','GND'),('B_PLUS','VBATT_DRIVER'),('VCC','OPEN_'+side+'_LOGIC_SUPPLY'),('M_PLUS',side+'_M_A'),('M_MINUS',side+'_M_B')],
  'GPIOs recorded; module header order, logic supply and motor polarity not physically surveyed',FW+'; source-evidence/README-firmware.md')
for ref,side in [('M1','LEFT'),('M2','RIGHT')]:
 module(ref,side+' track motor',None,[('LEAD_A',side+'_M_A'),('LEAD_B',side+'_M_B')],
  'Logical driver-to-motor connection; A/B are descriptive, physical polarity and motor location unknown',FW)
module('U5','INA226 R002 monitor','Ref_INA226_v3_envelope',[
 ('SDA','I2C_SDA'),('SCL','I2C_SCL'),('GND','GND'),('VCC','OPEN_INA_SUPPLY'),('SHUNT_IN','OPEN_SHUNT_IN'),('SHUNT_OUT','OPEN_SHUNT_OUT')],
 'I2C and R002 identity documented; high-current path and board supply not traced',FW+'; source-evidence/components.md')
module('U6','GY-BNO08X body IMU','Ref_Breadboard',[
 ('SDA','I2C_SDA'),('SCL','I2C_SCL'),('GND','GND'),('VCC','3V3_S3')],
 'Documented 3.3V I2C hookup; current pose intermittent; header order/straps not surveyed','source-evidence/SENSOR_CORE.md; DEVELOPMENT_CURRENT.md')
module('U7','SEN0628 matrix LiDAR','Dual_ToF_Envelope',[
 ('SDA_DT','I2C_SDA'),('SCL_CR','I2C_SCL'),('GND','GND'),('VIN','5V_ACCESSORY')],
 'Working 5V supply reported; SDA/SCL idle voltage unmeasured',PDB)
module('U8','ESP32-CAM masthead','ESP32_CAM_Reference',[
 ('GPIO2_DC','TFT_DC'),('GPIO13_MOSI','TFT_MOSI'),('GPIO15_CS','TFT_CS'),('GPIO14_SCLK','TFT_SCLK'),
 ('3V3','3V3_CAM'),('5V','5V_ACCESSORY'),('GND','GND')],
 'Display physically verified 2026-11-09; onboard camera/spotlight/LED internal to module','source-evidence/MASTHEAD_DISPLAY_WIRING.md; Config.h')
module('DS1','ST7789 landscape display','ST7789_Board',[
 ('DC','TFT_DC'),('SDA_MOSI','TFT_MOSI'),('CS','TFT_CS'),('SCL_SCLK','TFT_SCLK'),
 ('RES','3V3_CAM'),('VCC','5V_ACCESSORY'),('BLK','5V_ACCESSORY'),('GND','GND')],
 'Purple DC GPIO2; green MOSI13; blue CS15; white SCLK14; RES=CAM3V3','source-evidence/MASTHEAD_DISPLAY_WIRING.md')
for ref,name,cad,pwm in [('M3','Pan SG90','SG90_Pan_Reference','PAN_PWM'),('M4','Tilt SG90','SG90_Tilt_Reference','TILT_PWM')]:
 module(ref,name,cad,[('PWM',pwm),('GND','GND'),('VPLUS','SERVO_SUPPLY_UNTRACED')],
  'Dedicated servo harness; regulator/source/rating not recorded; pulse anchors are not measured angles',FW+'; source-evidence/V2_MAST_CONTROL_SCHEMA.md')
module('J1','Masthead four-way logical view','JST_A_Mated_Reference',[
 ('V1','5V_ACCESSORY'),('V2','GND'),('V3','I2C_SCL'),('V4','I2C_SDA')],
 'V1-V4 = connector facing DOWN, LEFT to RIGHT in Jim handling view. NOT manufacturer cavity numbers or CAD axes.',PDB)
module('J2','PDB GND bank B4-F4','Female_GND',[(p,'GND') for p in ['B4','C4','D4','E4','F4']], 'Five sockets commoned by solder wiring, not by plastic strip',PDB)
module('J3','PDB 5V bank B11-F11','Female_5V',[(p,'5V_ACCESSORY') for p in ['B11','C11','D11','E11','F11']], 'Five sockets; exact device-to-socket occupancy unknown',PDB)
module('J4','PDB SCL bank N10-Q10','Female_SCL',[(p,'I2C_SCL') for p in ['N10','O10','P10','Q10']], 'Four sockets; exact occupancy unknown',PDB)
module('J5','PDB SDA bank S8-S11','Female_SDA',[(p,'I2C_SDA') for p in ['S8','S9','S10','S11']], 'Four sockets; exact occupancy unknown',PDB)
module('J6','Main PDB functional boundary','Ref_BoardReference',[
 ('MASTHEAD_5V','5V_ACCESSORY'),('GND','GND'),('DRIVER_SOURCE_TBD','OPEN_PDB_DRIVER_SOURCE'),
 ('INPUT','OPEN_PDB_INPUT'),('SERVO_SOURCE','OPEN_PDB_SERVO_SOURCE')],
 'Functional terminals only; internal regulation, ratings and all connector positions unverified',PDB+'; source-evidence/components.md')
module('BT1','4S holder / battery','Ref_BatteryBox',[('PLUS','OPEN_BATTERY_PLUS'),('MINUS','GND')],
 '4S inferred in firmware; holder geometry reference. Positive path through switch/shunt untraced',FW)
module('SW1','Power slide switch','Hood_Switch_Holder_v3',[('COMMON','OPEN_SWITCH_COMMON'),('THROW_A','OPEN_SWITCH_A'),('THROW_B','OPEN_SWITCH_B')],
 'Three-pin switch reference; actual used terminals and circuit position unknown','source-evidence/components.md')
module('LS1','Speaker / audio assembly','Hood_Speaker_envelope',[('LEAD_A','OPEN_AUDIO_A'),('LEAD_B','OPEN_AUDIO_B')],
 'Mechanical envelope only; driver module, signal pins and actual wiring unknown','Round5 native mechanical reference')
module('U9','C4001 radar - OFFLINE / wiring TBD',None,[('SDA_DT','OPEN_RADAR_SDA'),('SCL_CR','OPEN_RADAR_SCL'),('VCC','OPEN_RADAR_VCC'),('GND','OPEN_RADAR_GND')],
 'Firmware supports I2C; current wiring, supply and current V2 mounting not established. Not joined to live bus.',
 'source-evidence/SENSOR_CORE.md; DEVELOPMENT_CURRENT.md')
module('AE1','External WiFi antenna / pigtail',None,[('RF','RF_C6')],
 'RF link documented; supplied connector geometry and installed route unmeasured','source-evidence/README-firmware.md')
components[1]['pins'].append(dict(pin='RF_UFL',net='RF_C6'))
module('U10','5V buck - historical report / current hookup TBD',None,[
 ('VIN_PLUS','OPEN_BUCK_IN_PLUS'),('VIN_RETURN','OPEN_BUCK_IN_RETURN'),
 ('VOUT_5V','OPEN_BUCK_OUT_5V'),('VOUT_RETURN','OPEN_BUCK_OUT_RETURN')],
 'Jim reported existing 5V buck powering electronics and servos except drive motors on 2026-10-23. Model, ratings, present installation and connections unconfirmed.',
 'source-evidence/buck-history-excerpt.md')
for c in components:
 if c['ref']=='U5':
  c['status']+='; November9 photo identifies header order GND/SCL/SDA/VCC; colours appear brown/green/blue/orange, respectively. Header view is photo-specific.'
  c['source']+='; source-evidence/ina-photo-detail.png'
 if c['ref']=='J1':c['status']+=' Harness visible in November9 assembly photos; continuity and cavity mapping still unverified.'
 if c['ref']=='AE1':c['status']+=' C6 connection is documented design intent; photo does not establish RF ownership of every visible antenna.'
 if c['ref'] in ['U3','U4']:c['unused_terminals']=['R_IS (unused in source)','L_IS (unused in source)']
 for p in c['pins']:
  mapping={
   'DS1':{'DC':'Purple','SDA_MOSI':'Green','CS':'Blue','SCL_SCLK':'White'},
   'U8':{'GPIO2_DC':'Purple','GPIO13_MOSI':'Green','GPIO15_CS':'Blue','GPIO14_SCLK':'White'},
   'J1':{'V1':'Yellow','V2':'Black','V3':'Green','V4':'Blue'},
   'U5':{'GND':'Brown (appears)','SCL':'Green','SDA':'Blue','VCC':'Orange'}}
  if p['pin'] in mapping.get(c['ref'],{}):
   p['wire_colour']=mapping[c['ref']][p['pin']]
   p['colour_evidence']='November9 photo observation; colour appearance not continuity' if c['ref']=='U5' else 'Jim reported; ground black retained from earlier plan / visible solder loop' if c['ref']=='J1' else 'Physically verified display wiring record November9'
gaps=[
 'Trace battery positive, switch terminals, INA226 shunt input/output and main PDB input; never bridge OPEN_* nets by assumption.',
 'Identify main PDB regulator outputs/ratings and actual S3, C6, INA226, BTS7960 logic and dedicated servo supply feeds.',
 'Map J1 V1-V4 handling view to both real mating faces by continuity. CAD JST pad/cavity mapping remains unset.',
 'Measure powered I2C idle voltage; installed SEN0628 has 5V supply and pull-up compatibility remains unverified.',
 'Record physical header positions, socket occupancy, breadboard hole numbers, connector bodies, wire gauges, cable lengths, bend radii and service slack.',
 'Measure cable-safe pan/tilt travel after rotor/ring repair. CAD construction pose is not saved servo neutral or calibration.',
 'Identify audio electronics and radar wiring/mount; motor lead polarity and locations remain unmeasured.',
 'Resolve camera-case revision against the physical build. Current assembly uses camera reference from V2 release.',
]
registry=dict(schema_version=2,revision=2,date='2026-11-10',scope='Module-level connectivity reconstruction; no fabrication or electrical safety approval',
 frame='+X right, +Y mast/front, +Z up; rear-left lower-deck origin; mm',
 components=components,open_items=gaps,physical_connector_pin_numbers_assigned=False)
from apply_user_answers import apply_registry
registry=apply_registry(registry)
components=registry['components']
(OUT/'connections.json').write_text(json.dumps(registry,indent=2)+'\n',encoding='utf-8')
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
notes=['GLADIATOR - MODULE CONNECTIONS / 2026-11-10',
       'Logical terminals only. NO footprint pin order. OPEN_* = unresolved, intentionally isolated.',
       'J1 V1..V4 = Jim: connector facing down, LEFT to RIGHT. Not factory cavities / CAD axes.',
       'No PCB fabrication data. Passive module symbols do not validate power, levels, ratings or harness fit.',
       'CAM GPIO2=purple DC; RES=CAM3V3. S3 I2C8/9; pan10 / tilt13. Radar stays disconnected in this reconstruction.']
for j,t in enumerate(notes):texts.append(f'(text {q(t)} (at 20 {12+j*5} 0) (effects (font (size {2 if j==0 else 1.25} {2 if j==0 else 1.25})) (justify left)) (uuid {uid()}))')
sch=f'(kicad_sch (version 20250114) (generator "eeschema") (uuid {rootid}) (paper "A2") (lib_symbols '+''.join(libs)+')'+''.join(texts+placed)+')\n'
(OUT/'Gladiator_Connections.kicad_sch').write_text(sch,encoding='utf-8')
(OUT/'Gladiator.kicad_sym').write_text('(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor") '+''.join(s.replace('(symbol "Gladiator:', '(symbol "') for s in libs)+')\n',encoding='utf-8')
(OUT/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "Gladiator") (type "KiCad") (uri "${KIPRJMOD}/Gladiator.kicad_sym") (options "") (descr "Logical module ports; no physical footprint pin mapping")))\n')
(OUT/'Gladiator_Connections.kicad_pro').write_text(json.dumps({'meta':{'filename':'Gladiator_Connections.kicad_pro','version':1}},indent=2)+'\n')
print(len(components),'modules,',sum(len(c['pins']) for c in components),'logical terminals')

