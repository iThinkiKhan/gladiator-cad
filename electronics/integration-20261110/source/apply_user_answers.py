"""Apply Jim's November10 answers while preserving physical mapping/voltage unknowns."""
import json
from pathlib import Path
EVIDENCE='source-evidence/JIM_ANSWERS_20261110.md'
def apply_registry(r):
 c={x['ref']:x for x in r['components']}
 def pins(ref,items):c[ref]['pins']=[dict(pin=p,net=n) for p,n in items]
 # Collapse confirmed 5V power distribution, not the separately documented 3.3V logic rails.
 rename={'5V_ACCESSORY':'5V_REGULATED','SERVO_SUPPLY_UNTRACED':'5V_REGULATED',
  'VBATT_DRIVER':'VBATT_FUSED','OPEN_S3_SUPPLY':'5V_REGULATED','OPEN_C6_SUPPLY':'5V_REGULATED',
  'OPEN_INA_SUPPLY':'5V_REGULATED','OPEN_LEFT_LOGIC_SUPPLY':'5V_REGULATED','OPEN_RIGHT_LOGIC_SUPPLY':'5V_REGULATED'}
 for m in c.values():
  for p in m['pins']:p['net']=rename.get(p['net'],p['net'])
 pins('BT1',[('PLUS','VBATT_RAW'),('MINUS','GND')])
 pins('SW1',[('FUNCTIONAL_IN','VBATT_RAW'),('FUNCTIONAL_OUT','VBATT_SWITCHED'),('UNUSED_CONTACT_TBD','OPEN_SWITCH_UNUSED_CONTACT')])
 pins('U5',[('SDA','I2C_SDA'),('SCL','I2C_SCL'),('GND','GND'),('VCC','5V_REGULATED'),
  ('SHUNT_IN','VBATT_SWITCHED'),('SHUNT_OUT','VBATT_MONITORED'),('BUS_SENSE','VBATT_SENSE_HEADER_TAP_TBD'),('SENSE_RETURN','GND')])
 for p in c['U5']['pins']:
  if p['pin'] in ['GND','SCL','SDA','VCC']:
   p['wire_colour']={'GND':'Brown (appears)','SCL':'Green','SDA':'Blue','VCC':'Orange'}[p['pin']];p['colour_evidence']='November9 labelled-header photo; appearance only'
 pins('J6',[('INPUT','VBATT_FUSED'),('DRIVER_FEED','VBATT_FUSED'),('BUCK_FEED_TAP_TBD','VBATT_BUCK_TAP_TBD'),
  ('REGULATED_5V','5V_REGULATED'),('SERVO_5V','5V_REGULATED'),('GND','GND')])
 pins('U10',[('VIN_PLUS','VBATT_BUCK_TAP_TBD'),('VIN_RETURN','GND'),('VOUT_5V','5V_REGULATED'),('VOUT_RETURN','GND')])
 r['components'] += [
  dict(ref='F1',name='Inline fuse - rating/body TBD',cad_object=None,pins=[dict(pin='IN',net='VBATT_MONITORED'),dict(pin='OUT',net='VBATT_FUSED')],status='Jim: fuse after INA, before distro. Rating, holder dimensions and actual pin hardware unrecorded.',source=EVIDENCE),
  dict(ref='J7',name='VBATT monitoring header - tap location TBD',cad_object=None,pins=[dict(pin='VBATT',net='VBATT_SENSE_HEADER_TAP_TBD'),dict(pin='GND',net='GND')],status='Jim: monitoring leads to VBATT header/GND through ferrules and jumper leads. Exact VBATT tap position relative to fuse/shunt unassigned.',source=EVIDENCE)]
 descriptions={
  'BT1':'Jim confirms battery path through switch, INA, fuse and distribution; battery cell count remains firmware-derived.',
  'SW1':'Jim confirms switch before INA. Functional in/out recorded; actual switch common/throw cavity mapping remains unassigned.',
  'U5':'Jim confirms series power into INA then through fuse to distro. Monitoring leads to VBATT header/GND use ferrules adapted to jumper leads. Four screw-contact locations and header tap position remain unassigned.',
  'J6':'Jim confirms distro and motor branches on VBATT, plus buck path to5V. VBATT input and driver domain recorded; exact buck branch takeoff remains unlocated.',
  'U10':'Jim confirms current VBATT-to5V buck path. Electronics/servo supply distribution represented as5V; converter model, current rating and exact VBATT takeoff remain unknown.',
  'U1':'Firmware GPIOs retained.5V power feed reported by Jim; internal3.3V rail and logic-level qualifications retained.',
  'U2':'Jim: C6 is the only board with an external antenna.5V power feed and existing crossed UART retained; exact breadboard position awaits photo.',
  'U7':'Jim confirms LiDAR functioning and5V power feeds. Jim explicitly says SDA/SCL are not measured; bus voltage remains unknown.',
  'LS1':'Jim confirms no audio hooked up. Historical speaker envelope retained hidden; no active audio net is connected.',
  'AE1':'Jim confirms C6 is the only board with an external antenna; RF_C6 ownership resolved. Coax dimensions/route remain unmeasured.',
  'U3':'GPIO assignments retained. Jim reports reverse fault repaired; no new wiring change reported.5V logic supply and VBATT motor supply domains recorded; physical header positions unmeasured.',
  'U4':'GPIO assignments retained. Jim reports right-track reverse fault repaired; cause/repair details not supplied.5V logic supply and VBATT motor supply domains recorded.',
  'M1':'Driver-to-motor logical connection retained; Jim reports reverse fault repaired. Physical motor lead polarity remains unmeasured.',
  'M2':'Driver-to-motor logical connection retained; Jim reports reverse fault repaired. Physical motor lead polarity remains unmeasured.',
  'M3':'Jim confirms rotor not yet repaired. Dedicated mostly-Dupont lead represented on5V supply; no new angle/cable-travel acceptance.',
  'M4':'Dedicated mostly-Dupont servo lead represented on5V supply; saved1150/1450/1450us contract retained without angle inference.'}
 for ref,desc in descriptions.items():c[ref]['status']=desc;c[ref]['source']+='; '+EVIDENCE
 for p in c['J1']['pins']:p['colour_evidence']='Jim reconfirmed November10: yellow / black / greenSCL / blueSDA, left-to-right response to Q05'
 c['J1']['status']='Jim reconfirmed yellow5V/blackGND/greenSCL/blueSDA order. Logical V1-V4 follow that reported sequence; manufacturer cavity numbers and CAD contact locations remain unset.'
 c['J1']['source']+='; '+EVIDENCE
 r.update(revision=3,answer_evidence=EVIDENCE)
 r['open_items']=[
  'Buck model/current rating and fuse rating/body size; exact buck VBATT takeoff relative to fuse/shunt.',
  'INA four screw-contact mapping and exact monitoring VBATT-header tap; functional series/sense paths are now recorded.',
  'Jim explicitly clarified5V refers to power feeds only. SDA/SCL are unmeasured; retain known CAM3V3/reset and existing logic qualification.',
  'PDB socket occupancy and body breadboard row/hole IDs remain unanswered; a top-down photo can locate C6/IMU.',
  'Mostly Dupont connectors reported; exact lengths/gauges/OD, individual connector types and strain relief remain unmeasured.',
  'Rotor repair remains pending. Proposed M2 nut rotor/split ring are hidden planned parts; current nominal old rotor/ring shown with unmodelled damage.',
  'Radar physical installation remains unanswered. Audio confirmed disconnected; LiDAR functioning; reverse fault repaired.',
  'Latest camera holder fitted without clips; v4 tray/cover are registered using identical CAM reference geometry. No plug clips are installed.']
 from apply_photo_update import update_registry
 return update_registry(r)

def update_questions(qs):
 a={
 'Q01':('Answered','Nothing changed since November9 photos.',''),
 'Q02':('Answered - topology','Switch -> INA -> fuse -> distro; motor branches on VBATT; additional buck path to5V.','Exact buck takeoff/fuse coverage and fuse rating still needed.'),
 'Q03':('Partial','Buck path to5V confirmed; Jim refers to Q02.','Converter model/current rating and exact tap location were not supplied.'),
 'Q04':('Partial','Power in on VBATT, out through fuse to distro. Monitoring leads to VBATT header and GND, ferrules adapted to jumper leads.','Need only physical four-terminal mapping and location of that VBATT header tap.'),
 'Q05':('Answered - reported order','Yellow / black / green / blue; greenSCL, blueSDA.','Factory cavity numbers/physical CAD contact map remain a photo/survey detail.'),
 'Q06':('Unanswered','No socket occupancy or breadboard row answer yet.','Optional top-down/board-face photos can supply much of this.'),
 'Q07':('Clarification answered; signal measurement unknown','Jim clarified:5V power feeds; SDA/SCL not measured.','No wording clarification remains. Future SDA/SCL measurement can refine the electrical record; known CAM3V3/reset unchanged.'),
 'Q08':('Partial','Almost all connectors are Dupont.','Only lengths, wire gauges/OD and specific exceptions remain.'),
 'Q09':('Deferred until repair','Rotor has not yet been repaired.','No new motion measurements requested now.'),
 'Q10':('Photo offered','Jim is unsure how to describe the placement and can take a picture.','One straight-down photo with both C6/IMU and breadboard edges/row labels visible is sufficient to start.'),
 'Q11':('Mostly answered','Reverse fault repaired; no audio connected; LiDAR functioning.','Only radar installation/connection remains unanswered; LiDAR and radar are separate entries.'),
 'Q12':('Answered','C6 is the only board with an external antenna.','Coax length/connector dimensions can be refined later; ownership no longer open.'),
 'Q13':('Answered','Latest camera holder fitted without any clips.','No clip or plug-stop added to installed geometry; retain separately proposed repairs hidden.')}
 for q in qs:
  q['status'],q['answer'],q['remaining']=a[q['id']]
 from apply_photo_update import update_questions as update_photo_questions
 return update_photo_questions(qs)

def update_audit(powers,observations):
 for row in powers:
  key=row[0]
  if key=='Battery / 4S':row[3]='Battery -> switch -> INA -> fuse -> distro (Jim Nov10)';row[4]='Q02 answered'
  elif key=='Driver supply':row[3]='VBATT branches from distribution after reported fuse';row[4]='Physical contacts unassigned'
  elif key=='Buck converter':row[1]='Current VBATT-to5V path confirmed';row[3]='VIN return/output returnGND;5V power domain joined; exact VBATT takeoffTBD';row[4]='Model/rating/tap still needed'
  elif key=='Mast accessory':row[3]='5V power domain from buck/distribution confirmed; power feeds only';row[4]='SDA/SCL explicitly unmeasured'
  elif key=='Servo harnesses':row[1]='5V supply reported Nov10';row[3]='Dedicated leads on shared5V power domain; exact plugs unmeasured';row[4]='Rotor repair pending'
  elif key=='S3 / body IMU':row[3]='S3 supply5V reported; internal3V3/IMU record retained pending specific correction';row[4]='Do not interpret general5V as GPIO level'
  elif key=='Shared I2C':row[3]='Jim explicitly confirms SDA/SCL have not been measured;5V refers only to power feeds';row[4]='Clarification resolved; idle measurement remains unknown'
 observations += [
 ['J01','Jim November10 Q02/Q04','Switch -> INA -> fuse -> distro; motor branchesVBATT and buck-to5V path','Current user report','Buck takeoff and exact INA contacts still unlocated','Q02-Q04'],
 ['J02','Jim November10 Q05/Q08','Mast orderYE/BK/GN/BU; greenSCL blueSDA; almost allDupont','Current user report','No wire lengths/gauges or socket occupancy inferred','Q05/Q08'],
 ['J03','Jim November10 Q09/Q11','Rotor unrepaired; reverse fault repaired; audio disconnected; LiDAR working','Current user report supersedes prior fault state','No assistant motor test or physical acceptance inferred','Q09/Q11'],
 ['J04','Jim November10 Q12/Q13','C6-only external antenna; latest holder fitted without clips','Current user report','Coax route unmeasured; no clips added','Q12/Q13']]
 return powers,observations
