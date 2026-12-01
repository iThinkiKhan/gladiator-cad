"""November11 photo and colour evidence; no individual TX/RX colour guessing."""
E='source-evidence/PHOTO_WIRING_20261111.md'
def update_registry(r):
 r.update(revision=4,date='2026-11-11',photo_evidence=E)
 body={'U1','U2','U3','U4','U5','U6','J6'}
 for c in r['components']:
  if c['ref']=='U2':c['cad_object']='C6_Photo_Outline';c['status']+=' November11 photos locate C6 to right of S3, USB toward rear; pose is estimated, not measured.'
  if c['ref']=='U6':c['cad_object']='IMU_Photo_Outline';c['status']+=' November11 photos show GY-BNO08X toward front/outboard of C6, header toward S3; pose estimated.'
  if c['ref'] in body:
   c['source']+='; '+E
   for p in c['pins']:
    net=p['net'];colour=None
    if net=='I2C_SCL':colour='Green'
    elif net=='I2C_SDA':colour='Blue'
    elif net=='5V_REGULATED' and p.get('wire_colour') not in ['Orange','Yellow']:colour='Orange or yellow (individual lead unassigned)'
    elif net=='GND' and not p.get('wire_colour'):colour='Grey, brown or black (individual lead unassigned)'
    elif net in ['S3_TO_C6','C6_TO_S3','LEFT_EN','LEFT_RPWM','LEFT_LPWM','RIGHT_REN','RIGHT_LEN','RIGHT_RPWM','RIGHT_LPWM']:
     colour='White or purple (individual signal allocation unassigned)'
    if colour:p.update(wire_colour=colour,colour_evidence='Jim November11 colour groups; group is confirmed, per-wire alternatives are not individual assignments')
  if c['ref'] in ['DS1','U8']:
   for p in c['pins']:
    if p['net']=='5V_REGULATED':p.update(wire_colour='Orange or yellow (individual lead unassigned)',colour_evidence=E+'; power/GND included in general scheme')
    elif p['net']=='GND':p.update(wire_colour='Grey, brown or black (individual lead unassigned)',colour_evidence=E+'; power/GND included in general scheme')
   c['status']+=' Jim November11 explicitly excludes camera-to-screen SIGNAL leads from the general colour scheme; verified November9 local SPI colours retained. Power/GND follow general scheme.'
  if c['ref']=='J1':c['status']+=' November11: same general colour scheme on mast; local display signals explicitly excluded.'
 r['open_items']=[s.replace('a top-down photo can locate C6/IMU.','November11 photos now give relative C6/IMU position; exact coordinates/height remain estimated.') for s in r['open_items']]
 r['open_items'].append('White/purple UART and driver-control colours are a confirmed group; exact whiteTX/purpleRX and individual motor signal allocation remain untraced.')
 r['body_colour_key']=[
  ['White / purple','C6 TX/RX and motor-driver controls','Signal group confirmed; individual lead mapping not inferred'],
  ['Orange / yellow','5V power feeds','Individual feed colour not assigned unless separately known'],
  ['Grey / brown / black','Common GND leads','Individual lead colour not assigned unless separately known'],
  ['Green','SCL','Shared I2C on body and mast'],
  ['Blue','SDA','Shared I2C on body and mast'],
  ['Local camera-to-screen signals','EXCEPTION to general signal colours','PurpleDC / greenMOSI / blueCS / whiteSCLK per verified November9 record; Jim reconfirmed exception November11'],
  ['Camera/screen power and GND','INCLUDED in general power/GND colours','Reset tie to CAM3V3 remains separately recorded']]
 return r

def update_questions(qs):
 for q in qs:
  if q['id']=='Q10':q.update(status='Photos received November11',answer='Two close-up upper-deck photographs show C6 adjacent to S3, USB rearward; GY-BNO08X forward and outboard with header inward.',remaining='Relative placement resolved. XYZ/height are explicitly estimated until a dimensional datum or row/hole IDs are available.')
  if q['id']=='Q08':q['answer']+=' November11: white/purple UART+driver controls; orange/yellow5V; grey/brown/blackGND; greenSCL/blueSDA. Body+mast; camera/display signals excepted, power/GND included.';q['remaining']='Lengths/gauges/OD, exact white/purple per-signal mapping and specific connector exceptions remain unrecorded.'
 return qs
