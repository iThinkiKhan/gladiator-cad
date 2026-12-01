"""Build survey questions, power/pin inventory and functional harness documentation."""
import csv,json,re
from pathlib import Path
O=Path(__file__).resolve().parents[1]
r=json.loads((O/'connections.json').read_text())
questions=[
 ('Q01','First','Current hardware','What has changed since the November 9 assembly photos: rotor/split ring fitted, camera case, radar, audio, wiring or shell?','List changes; otherwise say photos still current.','Establishes what is installed versus a proposed/replacement part.'),
 ('Q02','First','Battery power path','In order, where does battery + go through the switch, INA226, distribution board and motor-driver branches? Where are any fuse, protection board, charging connector or disconnect in that path?','Battery+ -> ...; branch to left/right drivers at ...; fuse/protection/charge connection = ... or absent.','Closes the high-current topology without guessing or omitting protection/charging hardware.'),
 ('Q03','First','Buck and supply feeds','What is the buck/regulator model, set voltage and marked rating, and which output feeds each device today? Is it part of the main PDB or separate?','Buck model/output/rating; S3=...; C6=...; INA VCC=...; BTS logic VCC=...; pan=...; tilt=...; mast 5V=... . Same output is a valid answer.','Tests the October23 report that one 5V buck powered electronics and servos; keeps separate harnesses distinct from separate regulators.'),
 ('Q04','First','INA terminals','What is printed beside each of the four INA226 screw terminals, and where does each attached wire go? Where is the orange VCC lead sourced?','Component side facing you, header LEFT: orange upper/lower -> ...; green upper/lower -> ...; VCC orange -> ... .','Maps the actual four screw contacts; logical shunt input/output alone cannot identify factory contacts.'),
 ('Q05','First','Mast connector view','For the 4-way mast plug, which face/view did connector facing down mean? With the PCB/header mating face toward you and latch/key UP, what is left-to-right? What is the mating cable face order in the same defined view?','PCB mating face, key UP: ...; cable mating face, key UP: ...; black really is GND: yes/no.','Converts the known handling-view 5V/GND/SCL/SDA into an unambiguous mating-face map without a mirrored pinout.'),
 ('Q06','Next','Occupied sockets and body bus','Which mast PDB sockets feed CAM, TFT VCC/BLK/GND and LiDAR? Which numbered breadboard rows/holes carry SDA and SCL, and where do S3, INA and IMU join?','Use B4-F4 / B11-F11 / N10-Q10 / S8-S11 socket IDs where possible; actual breadboard row/hole IDs. Unknown is fine.','Keeps the confirmed one-empty-row spacing; removes arbitrary socket assignment and defines service disconnects.'),
 ('Q07','Next','Measured rails','Do you have measured 5V at mast/CAM/servos, 3.3V at CAM, and idle SDA/SCL voltage relative to GND? Identify the location and power condition for each reading.','Location / voltage / battery or USB / stationary or moving / date. Existing readings are enough.','Checks logic-level compatibility and supply drop without treating successful communication as a voltage measurement.'),
 ('Q08','Next','Cable dimensions','What are the wire gauges or measured insulation diameters, connector types, approximate end-to-end lengths and secured/service-loop locations for mast trunk, servo leads, motor power and UART?','Harness -> gauge or OD / length / connectors / anchored locations. Mark estimates.','Replaces zero-thickness route guides with sized cable envelopes and useful service lengths.'),
 ('Q09','Next','Mast reference and cable travel','After fitting the rotor/ring, what physical camera direction corresponds to saved pan neutral1500 and tilt1450, and what pan/tilt travel leaves the harness relaxed? Does it pull anywhere?','Describe/photos of neutral and comfortable limits; mark measured versus estimated. No new movement test is required to answer.','Relates the CAD construction pose to the physical reference while preserving the saved pulse limits and unmeasured angle status.'),
 ('Q10','Detail','C6 and IMU position','Can you give C6 and IMU positions/orientations relative to the upper deck or the numbered breadboard rows? Include underside/edge height only if known.','Photo/hole IDs, or X/Y offsets from rear-left upper deck; Z from deck top.','Separates their individual models from the current shared breadboard envelope without guessing placement.'),
 ('Q11','Detail','Radar, audio and motor state','Are radar and speaker/audio electronics physically fitted and connected now? If so, what module/pins/supply? Has the November9 right-track reverse fault been repaired, and did any motor wires change?','Radar=absent/disconnected/connected+details; audio=...; right reverse=...; wiring changes=... .','Avoids treating an offline device as physically absent, a speaker envelope as installed audio, or an old drive pin map as repaired hardware.'),
 ('Q12','Detail','Antenna endpoints','How many external antennas are installed, which board owns each, and what is each coax/pigtail connector and route?','S3 antenna=...; C6 antenna=...; coax length/type if known.','C6 external RF is documented, but photos do not prove ownership of every visible gold RF fitting.'),
 ('Q13','Detail','Camera case and mechanical changes','Which camera case/cover/clip or plug-stop version is physically fitted, and do any printed parts differ from the latest V2 release? Is the shell currently mounted or intentionally off?','Known file/version, or describe the case openings/clip; modified part -> change; shell on/off.','Resolves candidate/release/as-built geometry and the latest photographed shell-off configuration.'),
]
qs=[dict(id=a,priority=b,topic=c,question=d,answer_format=e,why=f,answer=None,status='Awaiting Jim') for a,b,c,d,e,f in questions]
from apply_user_answers import update_questions,update_audit
qs=update_questions(qs)
(O/'questions.json').write_text(json.dumps(qs,indent=2)+'\n')
md=['# Questions for a more accurate Gladiator model','',
 'Updated with Jim\'s November10 answers. Resolved answers are retained below; only the remaining column needs refinement. Rotor motion questions are deferred until repair.',
 '', 'Already recorded: mast=front; S3 SDA8/SCL9, pan10/tilt13; crossed S3-C6 UART; CAM DC2 purple/MOSI13 green/CS15 blue/SCLK14 white; RES=CAM3V3; screen/CAM/LiDAR5V; selected5/5/4/4 banks; one empty row between body bus groups; saved pan500/1500/2000 and tilt1150/1450/1450. These do not need to be re-entered unless changed.','']
for q in qs:
 md += [f'## {q["id"]} — {q["topic"]} ({q["status"]})','',q['question'],'','Answer: '+q['answer'],'','Remaining: '+(q['remaining'] or 'Resolved for the present model.'),'']
(O/'QUESTIONS_FOR_JIM.md').write_text('\n'.join(md)+'\n')
powers=[
 ['Battery / 4S','4S inferred in firmware; 15.84V historical snapshot','BT1','Battery leads / switch / shunt order OPEN','Q02','Not a current measurement or cell-capacity specification'],
 ['Driver supply','VBATT per firmware/project record','U3/U4 B_PLUS','Source branch and switch/shunt relationship OPEN','Q02','B_MINUS and logic GND common per record'],
 ['Buck converter','5V reported Oct23; model/rating/current output unconfirmed','U10','All four functional terminals left OPEN','Q03','Historical equipment reference; no invented box dimensions'],
 ['Mast accessory','5V supply reported Nov6/9','J6/J1/J3,U7,U8,DS1','Main PDB hookup reported; internal regulation untraced','Q03/Q07','Dedicated accessory feed carries no VBATT or servo PWM'],
 ['Servo harnesses','5V from existing buck reported Oct23; current hookup unverified','M3/M4','SERVO_SUPPLY_UNTRACED; dedicated leads, source not merged','Q03/Q08','Separate harness does not prove separate regulator'],
 ['S3 / body IMU','3.3V documented IMU feed; exact S3 input untraced','U1/U6','3V3_S3 recorded; OPEN_S3_SUPPLY','Q03/Q07','Header order and fitted IMU strap state not surveyed'],
 ['CAM logic / TFT reset','About3.3V CAM reading Nov9','U8/DS1 RES','3V3_CAM recorded; reset not tied to5V','Q07','Working display does not establish breakout input ratings'],
 ['Shared I2C','3.3V logic required; actual SDA/SCL idle unmeasured','U1/U5/U6/U7/J1/J4/J5','Supply5V does not define I2C pull-up voltage','Q07','No level-shifter or new pull-ups invented'],
]
pins=[]
for c in r['components']:
 if c['ref'] not in ['U1','U2','U8']:continue
 for p in c['pins']:
  if p['pin'].startswith('GPIO'):pins.append([c['ref'],p['pin'],p['net'],'External logical assignment',c['source']])
pins += [['U1','GPIO19','Native USB D-','Reserved USB; not general I2C','BoardConfig.h'],['U1','GPIO20','Native USB D+','Reserved USB; not general I2C','BoardConfig.h'],['U1','GPIO48','Onboard WS2812','Firmware-configured status LED; physical revision may differ','BoardConfig.h'],
 ['U2','GPIO3','RF enable active low','Internal RF switch control','GatewayConfig.h'],['U2','GPIO14','RF select external high','Internal RF switch control','GatewayConfig.h'],
 ['U8','GPIO4','Spotlight LED','Onboard PWM, LEDC2; not mast servo','Config.h'],['U8','GPIO33','Status LED active low','Onboard indicator','Config.h'],
 ['U8','LEDC0 / timer0','Camera XCLK resource','20MHz camera clock in source; not an external harness','camera-pin-excerpt.cpp']]
for g,f in [(5,'D0'),(18,'D1'),(19,'D2'),(21,'D3'),(36,'D4'),(39,'D5'),(34,'D6'),(35,'D7'),(0,'XCLK'),(22,'PCLK'),(25,'VSYNC'),(23,'HREF'),(26,'SCCB SDA'),(27,'SCCB SCL'),(32,'PWDN')]:
 pins.append(['U8',f'GPIO{g}','Camera '+f,'Internal ribbon/module connection; no factory FPC cavity map assigned','camera-pin-excerpt.cpp'])
observations=[
 ['PH01','Nov9 assembled photos','Masthead distribution board and multicolour harness visible','Photo observed','Presence does not prove continuity, contact numbering or cable-safe travel','Q05/Q08'],
 ['PH02','20261109_113254.jpg / ina-photo-detail.png','INA header LEFT in component-side view; top->bottom GND/SCL/SDA/VCC. Apparent colours brown/green/blue/orange.','Labels visible; colour appearance provisional','No origin inferred by following hidden wires; four screw terminal roles unassigned','Q04'],
 ['PH03','20261109_113234.jpg','C6 and purple IMU module visible on upper-deck breadboard area','Photo observed','No calibrated scale or exact XYZ contact coordinates extracted','Q10'],
 ['PH04','Nov9 assembled photos','Outer shell off; mast camera case present; drive motors visible below deck','Photo observed','Does not establish shell preference, case revision, motor polarity or exact envelopes','Q01/Q11/Q13'],
 ['H01','codex-manual-calibration-20261023.md excerpt','Existing5V buck reported powering electronics/servos except drive motors','Historical user report','Current installation, ratings and branch mapping need confirmation','Q03'],
 ['F01','Nov9 HANDOFF excerpt','Right reverse failure was reported; GPIO17/RPWM implicated as a possible path','Historical fault report, cause unproven','No drive test or rewiring performed during this task','Q11'],
]
inventory=[]
powers,observations=update_audit(powers,observations)
for c in r['components']:
 inventory.append([c['ref'],c['name'],1,c['cad_object'] or 'UNLOCATED / logical-only',c['status'],c['source']])
def emit(name,head,rows):
 with (O/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow(head);w.writerows(rows)
 return {'headers':head,'rows':rows}
tables={
 'Power_Domains':emit('power-domains',['Domain','Recorded voltage / status','Modules','Connection qualification','Question','Notes'],powers),
 'Firmware_Pins':emit('firmware-pins',['Module','GPIO / resource','Function / net','Scope','Evidence'],pins),
 'Evidence_Review':emit('evidence-review',['ID','Source','Observation','Evidence class','Limit','Question'],observations),
 'Component_Inventory':emit('component-inventory',['Ref','Module / assembly','Qty','CAD object','Evidence status','Source'],inventory),
 'Survey_Questions':emit('questions',['ID','Priority','Topic','Original question','Answer','Status','Remaining'],[[q['id'],q['priority'],q['topic'],q['question'],q['answer'],q['status'],q['remaining']] for q in qs])}
tables['Known_Dimensions']=emit('known-dimensions',['Item','Recorded envelope / dimensions mm','Evidence','Geometry qualification','Still needed'],[
 ['S3 expander','48 x74; tallest header envelope28.3','Jim September20 correction in components.md','42mm width is explicitly superseded; native envelope uses48','Actual connector/pin contact coordinates'],
 ['Body breadboard','35.5 x46.3; base9.3 high, assembly21.5','measurements/components.md','Combined envelope includes C6/IMU; not individual boards','Rows, device poses, pin/plug positions'],
 ['BNO breakout','26 x15; overhang9.5, only5.5 over breadboard','measurements/components.md','Width/length known; thickness and current pose unknown','Thickness, orientation, body position'],
 ['INA board','26 x22 x1.6; header7, terminal total14','Jim October1 measurements','Hole locations inferred; exact4terminal labels not traced','Terminal-to-wire map, loaded supply'],
 ['BTS7960 each','49.5 x51 board; total fin/component depth41','measurements/components.md','Current detailed board/fins references included','Contact/plug positions and actual logic rail'],
 ['Mast PDB','60 x40 x1.5; mount54.5 x36; nominal grid2.54','Selected board model; Jim November4/6','Lattice origin, hole diameters and header bodies partly nominal','As-built socket registration / feed/contact map'],
 ['Mated PDB plug stack','25 total including PCB; inward23.5','Jim November6','Existing optional all-port study; no actual port occupancy assumed','Selected occupied ports, actual plugs/wire bends'],
 ['Main PDB','40 x60 x1.6 PCB reference','Existing native tray model','Bare board reference is not regulator/component envelope','PDB/buck identity, component heights, terminals'],
 ['ST7789','Native reference62.5 x29 x3.2; earlier user length62','Head release and mast-head dimensions','0.5mm nominal/reference discrepancy retained, not silently rounded','Exact breakout identity / active window / ratings'],
 ['C6, buck, motors, antenna','No separate currently surveyed XYZ envelopes','Existing records/photos','No guessed solids introduced','Device identity, placement, dimensions where absent']])
# Read the existing route schedule after initial native build; every size stays explicitly unknown.
fr=json.loads((O/'freecad-validation.json').read_text());hrows=[]
for h in fr['route_guides']:
 aliases={'5V_ACCESSORY':'5V_REGULATED','SERVO_SUPPLY_UNTRACED':'5V_REGULATED','VBATT_DRIVER':'VBATT_FUSED'}
 hrows.append([h['name'].removeprefix('Route_'),', '.join(aliases.get(n,n) for n in h['nets']),'See linked module properties','UNMEASURED','UNKNOWN','Mostly Dupont per Jim; exact exceptions TBD','UNKNOWN','Concept only; not a cut length or motion/clearance result'])
tables['Harness_Schedule']=emit('harness-schedule',['Harness','Nets','Endpoints','Cut length','Gauge / OD','Connector / cavity map','Strain relief / slack','Qualification'],hrows)
tables['Body_Mast_Colour_Key']=emit('body-mast-colour-key',['Colours / exception','Function','Qualification'],r['body_colour_key'])
tables['Photo_Placement']=emit('photo-placement',['Module','Nominal outline mm (X xY)','Estimated centre XYZ mm','Orientation from photos','Metric status','Evidence'],[
 ['C6','17.8 x21 (Seeed catalog)','67.4,25.5,74.0','USB rearward (-Y), top up (+Z)','PHOTO ESTIMATE: position/height not measured; no PCB thickness inferred','20261111_072753/072746; official Seeed page'],
 ['GY-BNO08X','15 x26 (Jim prior measurements)','83.6,48.3,74.0','Long axisY; header inward (-X), top up (+Z)','PHOTO ESTIMATE: uses prior9.5mm overhang; current height/row IDs unmeasured','20261111_072753/072746; measurements/components.md']])
(O/'BODY_MAST_COLOUR_KEY.md').write_text('# Body and mast wiring colours — Jim, November11\n\n'+ '\n'.join('| '+' | '.join(row)+' |' for row in [['Colours','Function','Qualification'],['---','---','---']]+r['body_colour_key'])+'\n\nWhite/purple are a confirmed signal group; no individual TX/RX or driver GPIO colour is guessed. Camera-to-screen signals are explicitly excluded; their power/GND leads follow the general scheme.\n')
(O/'audit-tables.json').write_text(json.dumps(tables,indent=2)+'\n')

def harness(name,title,a,b,pina,pinb,labels,colors=None,notes=''):
 h={'metadata':{'title':title,'description':'Functional terminal view; no physical header order, length or wire size assigned.'},'connectors':{
 'A':{'type':a,'pins':pina,'pinlabels':labels,'notes':'Logical terminals only; diagram order is NOT physical contact order.'},
 'B':{'type':b,'pins':pinb,'pinlabels':labels,'notes':'Logical terminals only; diagram order is NOT physical contact order.'}},
 'cables':{'W':{'wirecount':len(pina),'notes':notes or 'Colours, gauge, length and physical mating arrangement unrecorded.'}},
 'connections':[[{'A':pina},{'W':list(range(1,len(pina)+1))},{'B':pinb}]]}
 if colors:h['cables']['W']['colors']=colors
 (O/(name+'.yml')).write_text(json.dumps(h,indent=2)+'\n')
harness('UART_Harness','S3 to C6 - crossed UART','S3 module','C6 module',['GPIO4_TX','GPIO5_RX','GND'],['GPIO17_RX','GPIO16_TX','GND'],['S3 to C6','C6 to S3','Common ground'],notes='Jim Nov11: white/purple UART signal group, exact TX/RX colour allocation untraced. GND grey/brown/black. Gauge/length/contact order unmeasured.')
harness('Display_SPI_Harness','CAM to TFT - local SPI','ESP32-CAM','ST7789',['GPIO2','GPIO13','GPIO15','GPIO14'],['DC','SDA_MOSI','CS','SCL_SCLK'],['DC','MOSI','CS','SCLK'],['VT','GN','BU','WH'],'Purple DC moved from IO12 to IO2, physically verified Nov9. These colours apply to local SPI, not the shared I2C bus.')
harness('Display_Reset_Harness','CAM3V3 to TFT reset','ESP32-CAM','ST7789',['3V3'],['RES'],['3.3V reset tie'],notes='Existing lead colour unknown; RES is recorded on CAM3V3.')
for name,servo,pin in [('Pan_Servo_Harness','Pan SG90','GPIO10'),('Tilt_Servo_Harness','Tilt SG90','GPIO13')]:
 harness(name,'Dedicated '+servo+' harness','Functional body endpoints, NOT one connector',servo,[pin,'GND','5V_REGULATED'],['PWM','GND','VPLUS'],['PWM','Common ground','5V regulated'],notes='Jim confirms buck-to5V path and5V feeds. MostlyDupont; no physical three-pin order assigned. Rotor repair still pending.')
for name,side,pinsA,pinsB in [('Left_Driver_Harness','Left',['GPIO2_REN','GPIO2_LEN','GPIO42','GPIO41','GND'],['R_EN','L_EN','RPWM','LPWM','GND']),('Right_Driver_Harness','Right',['GPIO16','GPIO11','GPIO17','GPIO12','GND'],['R_EN','L_EN','RPWM','LPWM','GND'])]:
 harness(name,side+' BTS7960 control','S3 logical terminals',side+' BTS7960',pinsA,pinsB,['R_EN','L_EN','RPWM','LPWM','Common ground'],notes='Jim Nov11: white/purple driver-control group; individual signal colours untraced. GND grey/brown/black. Left enables SAME GPIO2 net; right enables separate.5V logic source recorded; IS unused.')
print('Audit tables:',len(tables),'questions:',len(qs),'extra harness drawings:7')
