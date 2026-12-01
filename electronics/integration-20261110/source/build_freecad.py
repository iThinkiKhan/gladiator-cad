"""Create a portable native assembly; never save over an input or touch printer output.
Run: xvfb-run -a python3 electronics/integration-20261110/source/build_freecad.py
"""
import sys,json,hashlib,traceback,math
from pathlib import Path
sys.path.append('/usr/lib/freecad/lib')
for p in Path('/usr/lib/freecad/Mod').iterdir():
 if p.is_dir():sys.path.append(str(p))
from PySide2 import QtWidgets
qt=QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
import FreeCAD as A,FreeCADGui as G,Part
G.showMainWindow()
OUT=Path(__file__).resolve().parents[1]; ROOT=OUT.parents[1]
V=A.Vector
reg=json.loads((OUT/'connections.json').read_text())
report={'scope':reg['scope'],'checks':{},'source_files':{},'mechanical_parts':[],'route_guides':[]}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def source(rel):
 p=ROOT/rel; report['source_files'][rel]=digest(p);return p
def prop(o,k,v,kind='App::PropertyString',group='Electrical'):
 if k not in o.PropertiesList:o.addProperty(kind,k,group)
 setattr(o,k,v)
def group(name,label):
 g=d.addObject('App::DocumentObjectGroup',name);g.Label=label;return g
def copy_part(s,g,name=None,color=None,visible=True):
 o=d.addObject('Part::Feature',name or s.Name);o.Label=s.Label;o.Shape=s.Shape.copy();g.addObject(o)
 try:o.ViewObject.ShapeColor=s.ViewObject.ShapeColor
 except Exception:o.ViewObject.ShapeColor=(.62,.65,.69)
 if color:o.ViewObject.ShapeColor=color
 o.ViewObject.LineColor=(.19,.21,.24);o.ViewObject.DisplayMode='Flat Lines';o.ViewObject.Visibility=visible
 prop(o,'SourceDocument',str(Path(s.Document.FileName).relative_to(ROOT)),group='Provenance')
 prop(o,'SourceObject',s.Name,group='Provenance')
 prop(o,'GeometryStatus','Copied mechanical/reference geometry, not a new physical survey',group='Provenance')
 report['mechanical_parts'].append({'name':o.Name,'source':o.SourceDocument,'source_object':s.Name,'volume_mm3':s.Shape.Volume,'valid':o.Shape.isValid()})
 return o
def load(rel):return A.openDocument(str(source(rel)))
try:
 d=A.newDocument('Gladiator_Electrical_Mechanical');d.Label='Gladiator V2 - electrical + mechanical integration'
 head=group('Current_V2_Masthead','01 - Current V2 masthead (construction pose)')
 chassis=group('Current_Chassis','02 - Chassis, electronics and measured-layout references')
 shell=group('Shell_Context','03 - Current mount-checked shell (hidden for access)')
 board=group('Masthead_PDB','04 - Selected masthead PDB - 5 / 5 / 4 / 4')
 devices=group('Electrical_Modules','05 - Electrical modules - expand for terminal maps')
 netsgroup=group('Electrical_Nets','06 - Electrical nets - select to inspect endpoints')
 routes=group('Harness_Guides','07 - Cable route GUIDES - unmeasured, no cut lengths')
 notesgroup=group('Engineering_Notes','08 - Evidence, unresolved items and saved mast contract')
 planned=group('Planned_Repairs','Planned rotor repair - NOT YET FITTED (hidden)')
 sh=load('cad/head/v2-mast-20261028/release/Gladiator_Head_v2_RELEASE.FCStd')
 excluded={'Side_Board_40x60_Placeholder','Side_Board_Outer_Envelope','Pan_Lead_Route'}
 repairs={'Pan_Rotor','Pan_Retainer_Half_A','Pan_Retainer_Half_B','Pan_M2x20_Screws','Pan_M2_Nuts'}
 for s in sh.Objects:
  if s.TypeId!='Part::Feature' or s.Name in excluded or any(p.Name=='Robot_Context' for p in s.InList):continue
  if not s.Shape.isNull() and s.Shape.Solids:
   if s.Name in repairs:
    o=copy_part(s,planned,name='Proposed_'+s.Name,visible=False);prop(o,'InstallationStatus','NOT FITTED: Jim November10 says rotor unrepaired. Proposed replacement only.')
   elif s.Name not in {'Camera_Tray','Camera_Cover'}:copy_part(s,head)
 A.closeDocument(sh.Name)
 sh=load('cad/head/v2-mast-20261028/Gladiator_Head_v2_Mast.FCStd')
 for name in ['Pan_Rotor','Pan_Retainer']:
  o=copy_part(sh.getObject(name),head);prop(o,'InstallationStatus','Current unrepaired nominal old part, Jim November10. Actual damage not measured/modelled.')
 A.closeDocument(sh.Name)
 sh=load('cad/head/camera-service-v4-20261031/Gladiator_Camera_Service_v4_REVIEW.FCStd')
 ref=sh.getObject('ESP32_CAM_measured_reference').Shape.copy();ref.rotate(V(39.5,113,0),V(0,0,1),180)
 target=d.getObject('ESP32_CAM_Reference').Shape;delta=target.BoundBox.Center-ref.BoundBox.Center;ref.translate(delta)
 def vertices(shape):return {(round(p.Point.x,4),round(p.Point.y,4),round(p.Point.z,4)) for p in shape.Vertexes}
 registered=vertices(ref)==vertices(target) and abs(ref.Volume-target.Volume)<.001
 if not registered:raise RuntimeError('Current camera reference does not rigidly register with v4; preserve rather than guess placement')
 report['checks']['camera_v4_registration']=registered
 report['camera_v4_transform']={'rotation_deg':180,'rotation_axis':[0,0,1],'rotation_origin':[39.5,113,0],'translation_mm':[delta.x,delta.y,delta.z],'verification':'All rounded0.0001mm reference vertices and volume match existing107-solid CAM reference'}
 for src,name in [('Camera_Tray_v4','Camera_Tray'),('Camera_Cover_v4','Camera_Cover')]:
  o=copy_part(sh.getObject(src),head,name=name);s=o.Shape.copy();s.rotate(V(39.5,113,0),V(0,0,1),180);s.translate(delta);o.Shape=s
  prop(o,'RegistrationTransform',json.dumps(report['camera_v4_transform']),group='Provenance');prop(o,'InstallationStatus','Jim November10: latest holder fitted without clips. v4 tray/cover; no clip/plug-stop imported.')
 A.closeDocument(sh.Name)
 sh=load('cad/v2/enclosure/round5-calibrated-28-20261022/mount-checked-release/DELIVERY/CAD/Gladiator_Round5_Print.FCStd')
 shellnames={'Rear_Hood','Front_Left','Front_Right','Lens_Plate','Tablet_L','Letters_L','Tablet_R','Letters_R','Scutum_Field_L','Scutum_Emblem_L','Scutum_Boss_L','Scutum_Field_R','Scutum_Emblem_R','Scutum_Boss_R','Aquila_Relief'}
 for s in sh.Objects:
  if s.TypeId!='Part::Feature' and s.TypeId!='Part::Box':continue
  if not hasattr(s,'Shape') or s.Shape.isNull() or not s.Shape.Solids:continue
  if s.Name.startswith('Ref_') and s.Name not in {'Ref_MastTube'}:
   copy_part(s,chassis,visible=True)
  elif s.Name in {'Hood_Switch_Holder_v3','Hood_Speaker_envelope'}:copy_part(s,chassis)
  elif s.Name.startswith(('Track_Approx','Wheel_Approx')):copy_part(s,chassis,color=(.19,.20,.22))
  elif s.Name in shellnames:
   o=copy_part(s,shell,visible=False);o.ViewObject.Transparency=80
 A.closeDocument(sh.Name)
 sh=load('cad/head/v2-mast-20261028/release/power-board-selected/Gladiator_Masthead_PDB_BoardOnly.FCStd')
 for name in ['Perfboard_60x40','Female_GND','Female_5V','Female_SCL','Female_SDA','JST_A_Mated_Reference']:
  copy_part(sh.getObject(name),board)
 A.closeDocument(sh.Name)
 # Reuse actual deck v4.1 solid, whose fit was confirmed; record exact native source.
 sh=load('cad/v2/upper-deck/v4-20261016/Gladiator_UpperDeck_v4.FCStd')
 s=sh.getObject('UpperDeck_v4');o=d.getObject('Ref_UpperDeck');o.Shape=s.Shape.copy();o.SourceDocument='cad/v2/upper-deck/v4-20261016/Gladiator_UpperDeck_v4.FCStd';o.SourceObject=s.Name
 for rec in report['mechanical_parts']:
  if rec['name']=='Ref_UpperDeck':rec.update(source=o.SourceDocument,source_object=s.Name,volume_mm3=s.Shape.Volume)
 A.closeDocument(sh.Name)
 geom={o.Name:o for o in d.Objects if hasattr(o,'Shape') and not o.Shape.isNull() and o.TypeId=='Part::Feature'}
 photo=group('Photo_Placement_References','10 - Photo-estimated C6 / IMU placement (unmeasured pose)')
 env=geom['Ref_Breadboard'].Shape.BoundBox
 geom['Ref_Breadboard'].ViewObject.Visibility=False
 base=d.addObject('Part::Feature','Breadboard_Base_Measured');photo.addObject(base)
 base.Shape=Part.makeBox(35.5,46.3,9.3,V(env.XMin,env.YMin,env.ZMin));base.ViewObject.ShapeColor=(.87,.86,.80)
 prop(base,'Evidence','Existing measurements/components.md:35.5x46.3x9.3; source base origin retained. Individual board heights remain unmeasured.')
 for name,label,w,h,centre,col in [
  ('C6_Photo_Outline','C6 catalog outline - PHOTO ESTIMATED pose',17.8,21.0,(67.4,25.5,74.0),(.13,.32,.56)),
  ('IMU_Photo_Outline','GY-BNO08X measured outline - PHOTO ESTIMATED pose',15.0,26.0,(83.6,48.3,74.0),(.58,.20,.72))]:
  o=d.addObject('Part::Feature',name);photo.addObject(o);o.Label=label
  o.Shape=Part.makePolygon([V(-w/2,-h/2,0),V(w/2,-h/2,0),V(w/2,h/2,0),V(-w/2,h/2,0),V(-w/2,-h/2,0)])
  o.Placement.Base=V(*centre);o.ViewObject.LineColor=col;o.ViewObject.LineWidth=4;geom[name]=o
  prop(o,'PlacementStatus','PHOTO ESTIMATE from November11 images; XYZ/height NOT measured; not calibrated photogrammetry or fit geometry.')
  prop(o,'OutlineDimensions',str([w,h])+'mm; zero-thickness reference. No board thickness or component height inferred.')
  prop(o,'PhotoEvidence','source-evidence/PHOTO_WIRING_20261111.md; photos/20261111_072753.jpg and072746.jpg')
  prop(o,'Orientation','USB rearward (-Y), top up (+Z)' if name.startswith('C6') else 'Long edgeY, header inward (-X), top up (+Z)')
 report['photo_references']={'C6':'Catalog17.8x21, estimated centre67.4/25.5/74','IMU':'Measured15x26, estimated centre83.6/48.3/74','qualifications':'Zero-thickness outlines; estimates not cleared for fit; previous combined envelope retained hidden'}
 for name in ['Ref_S3Board','Ref_Breadboard','Ref_BoardReference','Ref_INA226_v3_envelope','Dual_ToF_Envelope']:
  if name in geom:geom[name].ViewObject.ShapeColor=(.08,.43,.25);geom[name].ViewObject.Transparency=55
 for o in head.Group:
  o.ViewObject.ShapeColor=(.82,.84,.87)
  if o.Name.startswith(('SG90_','Pan_Bearing','Pan_Circlip','Pan_M2','Tilt_Pivot')):o.ViewObject.ShapeColor=(.24,.29,.35)
  if o.Name=='ESP32_CAM_Reference':o.ViewObject.ShapeColor=(.12,.30,.22)
  if o.Name=='ST7789_Board':o.ViewObject.ShapeColor=(.13,.18,.23)
  if o.Name=='Dual_ToF_Envelope':o.ViewObject.ShapeColor=(.08,.43,.25)
 for o in board.Group:
  o.ViewObject.ShapeColor=(.08,.42,.25) if o.Name=='Perfboard_60x40' else (.88,.87,.81) if o.Name=='JST_A_Mated_Reference' else (.17,.18,.20)
 mods={};endpointmap={}
 for c in reg['components']:
  o=d.addObject('App::FeaturePython','Module_'+c['ref']);devices.addObject(o);o.Label=c['ref']+' - '+c['name'];mods[c['ref']]=o
  prop(o,'Reference',c['ref']);prop(o,'EvidenceStatus',c['status']);prop(o,'EvidenceSource',c['source'])
  prop(o,'LogicalTerminals',[p['pin']+' = '+p['net'] for p in c['pins']],'App::PropertyStringList')
  prop(o,'WireColourEvidence',[p['pin']+': '+p.get('wire_colour','unrecorded')+'; '+p.get('colour_evidence','') for p in c['pins']],'App::PropertyStringList')
  if c.get('unused_terminals'):prop(o,'UnusedTerminals',c['unused_terminals'],'App::PropertyStringList')
  prop(o,'PhysicalPinMapping','Logical signal IDs only. Physical contact/cavity coordinates UNASSIGNED.')
  if c['cad_object'] and c['cad_object'] in geom:prop(o,'MechanicalModel',geom[c['cad_object']],'App::PropertyLink')
  else:prop(o,'GeometryGap','No separately identified/located current physical model; no invented geometry')
  for p in c['pins']:endpointmap.setdefault(p['net'],[]).append((c['ref'],p['pin']))
 for net,endpoints in endpointmap.items():
  o=d.addObject('App::FeaturePython','Net_'+net);netsgroup.addObject(o);o.Label=net
  prop(o,'NetName',net);prop(o,'Terminals',[r+'.'+p for r,p in endpoints],'App::PropertyStringList')
  prop(o,'Modules',list(dict.fromkeys(mods[r] for r,p in endpoints)),'App::PropertyLinkList')
  prop(o,'Status','UNRESOLVED - intentionally isolated terminal' if net.startswith('OPEN_') else 'UNTRACED supply domain' if net=='SERVO_SUPPLY_UNTRACED' else 'Source-recorded logical connectivity; see per-module evidence')
 table=d.addObject('Spreadsheet::Sheet','Connections');table.Label='Connections - all '+str(sum(len(c['pins']) for c in reg['components']))+' logical terminals'
 headers=['Ref','Module','Logical terminal','Net','Evidence / qualification','CAD reference','Source','Wire colour','Colour evidence']
 for i,t in enumerate(headers):table.set(chr(65+i)+'1',t)
 row=2
 for c in reg['components']:
  for p in c['pins']:
   for i,t in enumerate([c['ref'],c['name'],p['pin'],p['net'],c['status'],c['cad_object'] or 'UNLOCATED',c['source'],p.get('wire_colour','UNRECORDED'),p.get('colour_evidence','')]):table.set(chr(65+i)+str(row),t)
   row+=1
 table.setStyle('A1:I1','bold','add');table.setBackground('A1:I1',(.14,.24,.33));table.setForeground('A1:I1',(1,1,1))
 for col,width in [('A',50),('B',240),('C',160),('D',190),('E',600),('F',210),('G',400)]:table.setColumnWidth(col,width)
 notes=d.addObject('App::FeaturePython','Integration_Notes');notesgroup.addObject(notes)
 prop(notes,'Scope',reg['scope']);prop(notes,'Frame',reg['frame']);prop(notes,'OpenItems',reg['open_items'],'App::PropertyStringList')
 prop(notes,'SourceRegistry','connections.json alongside this file; source/build_electrical.py generates schematic and CSV')
 prop(notes,'EmbeddedRegistry',json.dumps(reg,sort_keys=True))
 audit=json.loads((OUT/'audit-tables.json').read_text())
 for sheetname,tab in audit.items():
  sheet=d.addObject('Spreadsheet::Sheet',sheetname);sheet.Label=sheetname.replace('_',' ')
  for ridx,values in enumerate([tab['headers']]+tab['rows'],1):
   for cidx,val in enumerate(values):sheet.set(chr(65+cidx)+str(ridx),str(val))
  end=chr(64+len(tab['headers']))+'1';sheet.setStyle('A1:'+end,'bold','add');sheet.setBackground('A1:'+end,(.14,.24,.33));sheet.setForeground('A1:'+end,(1,1,1))
  for idx in range(len(tab['headers'])):sheet.setColumnWidth(chr(65+idx),100 if idx==0 else 360)
  notesgroup.addObject(sheet)
 prop(notes,'Questionnaire','November10 answers recorded in Survey Questions; unresolved details in remaining column and REMAINING_QUESTIONS.md.')
 prop(notes,'BuckAndFuse','Jim confirms battery->switch->INA->fuse->distro, motorsVBATT, buck-to5V power path. Buck model/rating, fuse rating, exact buck takeoff and sense-header tap remain unassigned.')
 prop(notes,'CurrentBuild','Jim: no changes since November9 photos; rotor unrepaired; reverse fault repaired; no audio connected; LiDAR functioning; C6-only external antenna; latest camera holder fitted without clips.')
 prop(notes,'PhotoReview','November9 photos show installed harness and INA GND/SCL/SDA/VCC header. Wire colour observations and limitations are in Evidence Review and Connections sheets.')
 prop(notes,'November11Photos','New images locate C6/IMU relative placement; separate zero-thickness outline references are photo estimates with unmeasured XYZ/height. Body+mast colour key recorded; local camera-to-screen signals excluded, power/GND included.')
 if 'Hood_Speaker_envelope' in geom:
  geom['Hood_Speaker_envelope'].ViewObject.Visibility=False
  prop(geom['Hood_Speaker_envelope'],'InstallationStatus','Jim November10 confirms no audio connected. Historical optional envelope hidden.')
 prop(notes,'RouteGuideMeaning','Polylines are suggested harness centerlines and schematic anchors, NOT conductors, measured terminal locations, cut lengths, bend radii or collision-tested paths.')
 prop(notes,'ConstructionPose','V2 release CAD pose retained exactly. Not saved servo neutral. No pan/tilt degree conversion or motion qualification.')
 prop(notes,'LegacyGeometry','V1 head excluded; selected PDB replaces blank side-board placeholder. Shell hidden for wiring access. Chassis references retain source survey limitations.')
 prop(notes,'BusLevelOpenIssue','Jim explicitly clarified:5V power feeds; SDA/SCL not measured. Signal voltage remains unknown. Documented CAM3V3/reset retained; no5V signal-level acceptance inferred.')
 prop(notes,'SourceHashes',json.dumps(report['source_files'],sort_keys=True))
 contract=d.addObject('App::FeaturePython','Mast_Saved_Contract');notesgroup.addObject(contract)
 for k,val in {'Pan':'S3 GPIO10: right500 / neutral1500 / left2000 us','Tilt':'S3 GPIO13: down1150 / neutral1450 / up1450 us','Calibration':'NOT angularly calibrated; pan cable-safe accumulated travel unmeasured; belt/rotor issues remain','Authority':'Jim contract 2026-11-09; source-evidence/V2_MAST_CONTROL_SCHEMA.md'}.items():prop(contract,k,val)
 # Sparse route guides keep signal domains readable. Anchors are explicitly nonphysical.
 def center(name):return geom[name].Shape.BoundBox.Center
 def guide(name,label,nets,refs,points,color):
  aliases={'5V_ACCESSORY':'5V_REGULATED','SERVO_SUPPLY_UNTRACED':'5V_REGULATED','VBATT_DRIVER':'VBATT_FUSED'}
  nets=[aliases.get(n,n) for n in nets]
  pts=[V(*p) if isinstance(p,(list,tuple)) else p for p in points]
  o=d.addObject('Part::Feature','Route_'+name);routes.addObject(o);o.Label=label+' [GUIDE]';o.Shape=Part.makePolygon(pts)
  o.ViewObject.LineColor=color;o.ViewObject.LineWidth=3.0;o.ViewObject.PointColor=color
  prop(o,'Nets',nets,'App::PropertyStringList');prop(o,'Modules',[mods[r] for r in refs],'App::PropertyLinkList')
  prop(o,'PathPoints',pts,'App::PropertyVectorList');prop(o,'PhysicalStatus','Unmeasured concept centerline; ends are module/schematic anchors, not header contacts. Rebuild after editing source paths.')
  prop(o,'LengthStatus','No fabrication cut length, conductor gauge, insulation OD, connector allowance or bend radius assigned')
  report['route_guides'].append({'name':o.Name,'nets':nets,'points_mm':[[p.x,p.y,p.z] for p in pts],'status':o.PhysicalStatus})
 s3=center('Ref_S3Board');bb=center('Ref_Breadboard');pdb=center('Ref_BoardReference');jst=center('JST_A_Mated_Reference')
 guide('UART','S3 to C6 UART',['S3_TO_C6','C6_TO_S3','GND'],['U1','U2'],[s3,(44,30,96),(64,30,96),center('C6_Photo_Outline')],(.62,.25,.78))
 guide('MotorLeft','Left motor control',['LEFT_EN','LEFT_RPWM','LEFT_LPWM','GND'],['U1','U3'],[s3,(4,78,97),(-12,93,118),center('Ref_DrvV5_Board_L')],(.85,.49,.12))
 guide('MotorRight','Right motor control',['RIGHT_REN','RIGHT_LEN','RIGHT_RPWM','RIGHT_LPWM','GND'],['U1','U4'],[s3,(43,78,99),(92,90,120),center('Ref_DrvV5_Board_R')],(.85,.49,.12))
 guide('I2CBody','Body I2C trunk',['I2C_SDA','I2C_SCL','GND'],['U1','U5','U6'],[center('Ref_INA226_v3_envelope'),(22,12,44),s3,(50,25,98),bb,center('IMU_Photo_Outline')],(.12,.60,.74))
 guide('AccessoryPower','Mast accessory power - lower window',['5V_ACCESSORY','GND'],['J6','J1'],[pdb,(50,85,41),(39.5,125,30),(39.5,113,30),(39.5,113,148),(39.5,113,201),(17,131,218),jst],(.95,.68,.10))
 guide('MastI2C','Mast I2C - upper window',['I2C_SDA','I2C_SCL'],['U1','J1','U7'],[bb,(56,75,92),(39.5,125,96),(39.5,113,96),(39.5,113,148),(39.5,113,201),(20,129,216),jst],(.12,.63,.40))
 guide('Lidar','PDB to LiDAR',['5V_ACCESSORY','GND','I2C_SDA','I2C_SCL'],['J1','U7'],[jst,(17,104,235),(17,83,242),center('Dual_ToF_Envelope')],(.13,.65,.40))
 guide('CameraPower','PDB to camera',['5V_ACCESSORY','GND'],['J1','U8'],[jst,(23,100,263),(62,83,268),center('ESP32_CAM_Reference')],(.95,.68,.10))
 guide('DisplayPower','PDB to screen',['5V_ACCESSORY','GND'],['J1','DS1'],[jst,(18,149,242),center('ST7789_Board')],(.95,.68,.10))
 guide('DisplaySPI','Local CAM to screen SPI and reset',['TFT_DC','TFT_MOSI','TFT_CS','TFT_SCLK','3V3_CAM'],['U8','DS1'],[center('ESP32_CAM_Reference'),(78,88,270),(78,139,270),center('ST7789_Board')],(.65,.30,.83))
 guide('PanServo','Dedicated pan servo harness',['PAN_PWM','SERVO_SUPPLY_UNTRACED','GND'],['U1','M3'],[s3,(18,85,110),(35,126,128),(39.5,113,135),(11,85,154),center('SG90_Pan_Reference')],(.28,.47,.91))
 guide('TiltServo','Dedicated tilt servo harness',['TILT_PWM','SERVO_SUPPLY_UNTRACED','GND'],['U1','M4'],[s3,(20,84,111),(39.5,125,96),(39.5,113,96),(39.5,113,201),(58,128,220),center('SG90_Tilt_Reference')],(.28,.47,.91))
 guide('DriverPower','VBATT driver branches - fuse before distro reported',['VBATT_FUSED','GND'],['J6','U3','U4'],[center('Ref_DrvV5_Board_L'),(-12,85,44),(39.5,90,44),(92,85,44),center('Ref_DrvV5_Board_R')],(.82,.17,.16))
 # Electrical overlays follow selected nominal socket coordinates, not solder as-built shapes.
 overlays=group('PDB_Net_Overlays','09 - PDB net overlays - nominal selected grid')
 for net,ref,name,coord0,axis,count,color in [
  ('GND','J2','Female_GND',(95.51,238.61),'Y',5,(.18,.19,.22)),
  ('5V_REGULATED','J3','Female_5V',(95.51,256.39),'Y',5,(.95,.67,.08)),
  ('I2C_SCL','J4','Female_SCL',(125.99,253.85),'Y',4,(.12,.62,.39)),
  ('I2C_SDA','J5','Female_SDA',(138.69,248.77),'Z',4,(.18,.45,.94))]:
  points=[V(10,coord0[0]+(i*2.54 if axis=='Y' else 0),coord0[1]+(i*2.54 if axis=='Z' else 0)) for i in range(count)]
  o=d.addObject('Part::Feature','BusOverlay_'+ref);overlays.addObject(o);o.Shape=Part.makePolygon(points);o.ViewObject.LineColor=color;o.ViewObject.LineWidth=4
  prop(o,'Net',net);prop(o,'Bank',mods[ref],'App::PropertyLink');prop(o,'PhysicalStatus','Net overlay on selected nominal2.54mm grid; NOT an as-built solder bridge, cut, terminal coordinate survey or inlet contact map.')
 d.recompute();G.activeDocument().activeView().viewAxonometric();G.activeDocument().activeView().fitAll();G.updateGui();qt.processEvents()
 G.activeDocument().activeView().saveImage(str(OUT/'Gladiator_Connected_Assembly.png'),1600,1200,'White')
 featurevis={o.Name:o.ViewObject.Visibility for o in d.Objects if o.TypeId=='Part::Feature'}
 for name in featurevis:d.getObject(name).ViewObject.Visibility=name in {'Ref_UpperDeck','Ref_S3Board','Breadboard_Base_Measured','C6_Photo_Outline','IMU_Photo_Outline'}
 G.activeDocument().activeView().viewTop();G.activeDocument().activeView().fitAll();G.updateGui();qt.processEvents()
 G.activeDocument().activeView().saveImage(str(OUT/'Gladiator_UpperDeck_Photo_Layout.png'),1300,1000,'White')
 for name,visible in featurevis.items():d.getObject(name).ViewObject.Visibility=visible
 G.activeDocument().activeView().viewAxonometric();G.activeDocument().activeView().fitAll();G.updateGui()
 native=OUT/'Gladiator_Electrical_Mechanical.FCStd';d.saveAs(str(native));name=d.Name;A.closeDocument(name)
 d=A.openDocument(str(native));d.recompute()
 report['checks']['native_reopens']=d.getObject('Connections') is not None
 report['checks']['all_copied_solids_valid']=all(o.Shape.isValid() for o in d.Objects if hasattr(o,'Shape') and not o.Shape.isNull() and o.Shape.Solids and o.TypeId=='Part::Feature')
 report['checks']['all_logical_terminals_present']=row-2==sum(len(c['pins']) for c in reg['components'])
 report['checks']['all_modules_have_metadata']=all(d.getObject('Module_'+c['ref']) for c in reg['components'])
 report['checks']['source_files_unchanged']=all(digest(ROOT/p)==h for p,h in report['source_files'].items())
 report['checks']['no_legacy_head_or_placeholder']=d.getObject('Side_Board_40x60_Placeholder') is None and d.getObject('Head_Neck_Main') is None
 report['checks']['saved_sources_match_volumes']=all(abs(d.getObject(p['name']).Shape.Volume-p['volume_mm3'])<.0001 for p in report['mechanical_parts'])
 report['checks']['guide_paths_valid']=all(d.getObject(p['name']).Shape.isValid() for p in report['route_guides'])
 report['checks']['audit_sheets_reopen']=all(d.getObject(n) for n in audit)
 report['checks']['question_count']=len(json.loads((OUT/'questions.json').read_text()))==13
 report['checks']['embedded_registry_preserved']=json.loads(d.getObject('Integration_Notes').EmbeddedRegistry)==reg
 report['checks']['proposed_repairs_hidden']=all(not o.ViewObject.Visibility for o in d.getObject('Planned_Repairs').Group)
 report['checks']['no_camera_clips_installed']=not any(o.Name.startswith(('Plug_Clip','Plug_Stop')) for o in d.Objects)
 report['checks']['photo_modules_link_to_individual_outlines']=d.getObject('Module_U2').MechanicalModel.Name=='C6_Photo_Outline' and d.getObject('Module_U6').MechanicalModel.Name=='IMU_Photo_Outline'
 report['checks']['photo_outlines_not_fabrication_solids']=all(len(d.getObject(n).Shape.Solids)==0 for n in ['C6_Photo_Outline','IMU_Photo_Outline'])
 report['module_count']=len(mods);report['terminal_count']=row-2;report['net_count']=len(endpointmap);report['freecad_version']=A.Version()
 report['native_sha256']=digest(native);report['passed']=all(report['checks'].values())
 A.closeDocument(d.Name)
except Exception:
 report['passed']=False;report['error']=traceback.format_exc()
finally:
 (OUT/'freecad-validation.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k not in ['mechanical_parts','route_guides']},indent=2),flush=True)
 for name in list(A.listDocuments()):A.closeDocument(name)
 G.getMainWindow().close()
 if not report.get('passed'):sys.exit(1)
