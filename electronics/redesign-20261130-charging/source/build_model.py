"""Author a separate movable-component / parametric-conductor redesign document."""
import sys,json,hashlib,re,csv,traceback
from pathlib import Path
sys.path.append('/usr/lib/freecad/lib')
sys.path.append('/usr/lib/freecad/Mod')
for p in Path('/usr/lib/freecad/Mod').iterdir():
 if p.is_dir():sys.path.append(str(p))
O=Path(__file__).resolve().parents[1];R=O.parents[1]
sys.path.insert(0,str(O/'runtime/GladiatorHarness'))
from PySide2 import QtWidgets
qt=QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
import FreeCAD as A,FreeCADGui as G,Part
import gladiator_harness as H
G.showMainWindow();V=A.Vector
plan=json.loads((O/'wiring-design.json').read_text())
report={'passed':False,'checks':{},'sources':{},'notes':['Design geometry uses study OD/connector dimensions and planning anchor coordinates where physical surveys are absent.','Source-recorded electrical endpoints and proposed branch/contact allocations remain separate evidence.']}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def group(name,label):
 o=d.addObject('App::DocumentObjectGroup',name);o.Label=label;return o
def part(name,label,parent=None,origin=None):
 o=d.addObject('App::Part',name);o.Label=label
 if parent:parent.addObject(o)
 if origin:o.Placement.Base=V(*origin)
 return o
def ident(s):return re.sub('[^A-Za-z0-9_]','_',s)
def quantity(x):return float(x.Value) if hasattr(x,'Value') else float(x)
try:
 basepath=O/'source-evidence/BASELINE_20261111.FCStd';report['sources'][str(basepath)]=sha(basepath)
 source=A.openDocument(str(basepath))
 shapes={o.Name:(o.Shape.copy(),o.Label) for o in source.Objects if o.TypeId=='Part::Feature' and not o.Shape.isNull() and ('SourceDocument' in o.PropertiesList or o.Name in ['C6_Photo_Outline','IMU_Photo_Outline','Breadboard_Base_Measured'])}
 A.closeDocument(source.Name)
 latest=O/'source-evidence/FITTED_HEAD_RELEASE_20261123.FCStd';report['sources'][str(latest)]=sha(latest)
 src=A.openDocument(str(latest))
 fitted=['Neck_Main','Pan_Rotor','Pan_Retainer_Half_A','Pan_Retainer_Half_B','Pan_M2x20_Screws','Pan_M2_Nuts']
 for name in list(shapes):
  if name.startswith('Proposed_') or name=='Pan_Retainer':del shapes[name]
 for name in fitted:shapes[name]=(src.getObject(name).Shape.copy(),name+' - fitted per Jim2026-11-23')
 A.closeDocument(src.Name)
 cas=O/'source-evidence/CHARGE_CASSETTE_V4_20261206.FCStd';report['sources'][str(cas)]=sha(cas)
 cs=A.openDocument(str(cas))
 for sn,name,label in [('Tray','Cassette_Tray','Charging cassette v4 tray + charger pod - Claude 2026-12-06'),('Lid','Cassette_Lid','Charging cassette v4 lid (covers box and pod)'),('Ref_BMS','Ref_BMS_U11','BMS envelope 60x45x3.2 (measured by Jim 2026-12-05)'),('Ref_Charger','Ref_Charger_U12','USB-C charger 38.5x18x4.09, flat in the pod, port forward')]:
  shapes[name]=(cs.getObject(sn).Shape.copy(),label)
 A.closeDocument(cs.Name)
 d=A.newDocument('Gladiator_Redesign');d.Label='Gladiator - editable electrical/mechanical redesign'
 mechanical=part('Mechanical','01 - Movable mechanical/component assemblies')
 frame=part('Frame_Assembly','Chassis / deck layout',mechanical)
 fixed=part('Mast_Fixed','Mast fixed assembly - adjustable placement',mechanical,(39.5,113,0))
 pan=part('Pan_Assembly','Pan assembly - construction pose, not measured neutral',fixed,(0,0,177))
 tilt=part('Tilt_Assembly','Tilt assembly - construction pose, not measured neutral',pan,(0,0,70.5))
 geo_groups={key:part('Structure_'+key,key,parent) for key,parent in [('Frame',frame),('FixedMast',fixed),('PanHardware',pan),('TiltHardware',tilt)]}
 modules={c['ref']:c for c in plan['components']};modules.update({c['ref']:c for c in plan['virtual_components']})
 component={};compparent={};origins={}
 sourceowner={}
 for c in plan['components']:
  if c.get('cad_object'):sourceowner.setdefault(c['cad_object'],c['ref'])
 bodyparts={'PWR5':(60,70,38),'RETURN':(21,70,38),'BB_SDA':(50,38.81,74),'BB_SCL':(50,51.51,74),
  'F1':(67,8,24),'J7':(45,18,31),'U10':(39.5,60,38),'M1':(-15,110,-18),'M2':(94,10,-18),
  'AE1':(43,25,98),'J8':(25.5,98,8),'J9':(53.5,98,8),'SW1':(71,-22,39),'U9':(103,65,82),'LS1':(67,-5,98)}
 for ref,c in modules.items():
  model=c.get('cad_object');shape=shapes.get(model,(None,None))[0]
  if ref in bodyparts:centre=V(*bodyparts[ref])
  elif shape is not None:centre=shape.BoundBox.Center
  else:centre=V(39.5,59,38)
  parent=tilt if plan['decks'].get(ref)=='Mast' and ref!='M3' else fixed if ref=='M3' else frame
  if ref in ['J1','J2','J3','J4','J5']:parent=tilt
  o=part('Component_'+ref,ref+' - '+c['name'],parent)
  o.Placement.Base=parent.getGlobalPlacement().inverse().multVec(centre)
  H.add(o,'App::PropertyString','ComponentRef',ref,'Mapping')
  H.add(o,'App::PropertyString','Deck',plan['decks'].get(ref,'Top'),'Mapping')
  H.add(o,'App::PropertyString','Evidence',c.get('status','Virtual design junction; actual contacts/row IDs unknown'),'Evidence')
  H.add(o,'App::PropertyString','GeometryQualification','Source reference or unlocated layout datum; physical contact coordinates unmeasured','Evidence')
  component[ref]=o;compparent[ref]=parent;origins[ref]=centre
 shellnames={'Rear_Hood','Front_Left','Front_Right','Lens_Plate','Tablet_L','Letters_L','Tablet_R','Letters_R','Scutum_Field_L','Scutum_Emblem_L','Scutum_Boss_L','Scutum_Field_R','Scutum_Emblem_R','Scutum_Boss_R','Aquila_Relief'}
 shell=part('Shell_Assembly','Shell context - hidden for wiring access',frame)
 for name,(shape,label) in shapes.items():
  if name=='Ref_Breadboard':continue
  if name in sourceowner:parent=component[sourceowner[name]]
  elif name in shellnames:parent=shell
  elif name in ['Neck_Main','Pan_Servo_Carriage','SG90_Pan_Reference','Tensioner_M3x20_Envelope','Tensioner_Nut_Envelope','Mast_Tube_v2']:parent=geo_groups['FixedMast']
  elif name.startswith(('Pan_','SG90_Tilt')) or name=='Tilt_Yoke':parent=geo_groups['PanHardware']
  elif name in ['Rear_Display_Frame','GH44_Tilt_Receiver','GH44_Dual_Carrier','ToF_Sensor_Frame','Camera_Tray','Camera_Cover','Tilt_Pivot_Bolt']:parent=geo_groups['TiltHardware']
  else:parent=geo_groups['Frame']
  obj=d.addObject('Part::Feature',name);parent.addObject(obj);obj.Label=label
  s=shape.copy();s.Placement=parent.getGlobalPlacement().inverse().multiply(s.Placement);obj.Shape=s
  obj.ViewObject.ShapeColor=(.73,.76,.80);obj.ViewObject.LineColor=(.16,.18,.21);obj.ViewObject.DisplayMode='Flat Lines'
  if name in sourceowner:obj.ViewObject.ShapeColor=(.12,.43,.26);obj.ViewObject.Transparency=60
  if name.startswith(('Track_','Wheel_')):obj.ViewObject.ShapeColor=(.15,.16,.18)
  if name in shellnames or name=='Hood_Speaker_envelope':obj.ViewObject.Visibility=False
  H.add(obj,'App::PropertyString','SourceReference','Current fitted release20261123' if name in fitted else 'Frozen native reference20261111; original source provenance preserved in baseline FCStd','Evidence')
 shell.ViewObject.Visibility=False
 from mechanical_interfaces import install as install_mechanical_interfaces
 mechanical_data=install_mechanical_interfaces(d,O,frame)
 report['mechanical_interface_count']=len(mechanical_data['interfaces'])
 report['reviewed_interface_count']=sum(r['reviewed_interface'] for r in mechanical_data['interfaces'])
 portgroup=group('Ports','02 - Editable local mating-tip planning anchors (hidden markers)')
 portal=part('Head_Rear_PassThrough','Rear head opening - WIRES ONLY, planning datum',tilt)
 portal.Placement.Base=tilt.getGlobalPlacement().inverse().multVec(V(39.5,135,247.5))
 H.add(portal,'App::PropertyString','Evidence','Jim2026-11-23 confirms wires can pass through the rear mounting-plate opening behind camera/display; boards and connector bodies do NOT pass. Exact aperture position/dimensions need survey.','Evidence')
 H.add(portal,'App::PropertyBool','WiresOnly',True,'Routing')
 H.add(portal,'App::PropertyString','CoordinateQualification','Chosen interior rear-head routing datum, NOT measured hole center or aperture clearance.','Evidence')
 # Every canonical terminal exists. Proxy anchors are distributed to avoid coincident plugs.
 portobjects={};percomponent={}
 for name,p in plan['ports'].items():percomponent.setdefault(p['module'],[]).append(name)
 bankcoords={'J2':[(10,95.51+i*2.54,238.61) for i in range(5)],'J3':[(10,95.51+i*2.54,256.39) for i in range(5)],'J4':[(10,125.99+i*2.54,253.85) for i in range(4)],'J5':[(10,138.69,248.77+i*2.54) for i in range(4)]}
 for ref,names in percomponent.items():
  comp=component[ref];n=len(names)
  for i,key in enumerate(names):
   p=plan['ports'][key]
   if ref in bankcoords:
    pos=comp.getGlobalPlacement().inverse().multVec(V(*bankcoords[ref][i]));status='Selected nominal PDB grid; tip plane and mating insertion unmeasured'
   elif ref in ['BB_SDA','BB_SCL']:
    pos=V(0,(i-1.5)*2.54,0);status='PROPOSED body bus row anchor; nominal2.54mm grid, actual row/hole IDs unknown'
   elif ref=='U1':
    right=i>=9;j=i-9 if right else i;pos=V((25.5 if right else -25.5),24-j*5.08,5);status='SYMBOLIC fan-out anchor beside S3 envelope, NOT surveyed GPIO contact position'
   elif ref=='U2':pos=V(-10.2,7.62-i*2.54,0);status='C6 photo-estimated pose; layout anchor, not factory pin number/position'
   elif ref=='U6':pos=V(-9,4-i*2.54,0);status='IMU photo-estimated pose; header-side planning anchors, not surveyed contacts'
   elif ref in ['PWR5','RETURN']:pos=V(0,(i-(n-1)/2)*3.3,0);status='PROPOSED separate distribution outlet; no actual header/hole number assigned'
   elif ref in ['U3','U4']:pos=V((i-(n-1)/2)*2.54,-28,0);status='Driver-side symbolic fan-out; factory contacts not surveyed'
   elif ref=='J1':pos=V(0,(i-1.5)*2.5,0);status='Logical V1-V4 view labels; offsets only design anchors, NOT factory cavity mapping'
   else:pos=V((i-(n-1)/2)*3.3,-3,0);status='Unsurveyed functional port layout anchor'
   ancestors=[];a=comp
   while True:
    parent=next((q for q in a.InList if q.TypeId=='App::Part'),None)
    if parent is None:break
    ancestors.append(parent);a=parent
   o=H.make_port(d,'Port_'+ident(key),comp,pos,p['net'],key,status,ancestors);portgroup.addObject(o);portobjects[key]=o
 d.recompute()
 cables=group('Conductors','03 - Individual parametric conductors and connector envelopes')
 logical=group('Logical_Bus','04 - Logical internal equivalences (physical realization unresolved)')
 connections={};mapping=[]
 def color(edge):
  if edge['net']=='I2C_SDA':return (.10,.34,.91)
  if edge['net']=='I2C_SCL':return (.08,.64,.30)
  if edge['net']=='5V_REGULATED':return (.98,.66,.08)
  if edge['net']=='GND':return (.32,.28,.24)
  if edge['net'].startswith(('VBATT','LEFT_M','RIGHT_M')):return (.82,.12,.10)
  if edge['net'].startswith('TFT_'):return {'TFT_DC':(.58,.18,.75),'TFT_MOSI':(.1,.65,.3),'TFT_CS':(.1,.35,.9),'TFT_SCLK':(.90,.90,.90)}[edge['net']]
  return (.65,.49,.77)
 for edge in plan['connections']:
  a=portobjects[edge['from_port']];b=portobjects[edge['to_port']]
  if edge['kind']=='LogicalBus':
   o=d.addObject('App::FeaturePython',edge['id']);logical.addObject(o)
   for k,v in [('FromPort',a),('ToPort',b)]:H.add(o,'App::PropertyLink',k,v,'Connection')
   for k,v in [('Net',edge['net']),('Evidence',edge['mapping_status'])]:H.add(o,'App::PropertyString',k,v,'Connection')
   o.Label=edge['id']+' : '+edge['net']+' [logical bus only]';connections[edge['id']]=o;continue
  o=H.make_cable(d,edge['id'],a,b,edge['net'],edge['length_class'],color(edge),edge['length_class'],edge['mapping_status']);cables.addObject(o)
  o.EndAType=edge['end_a_type'];o.EndBType=edge['end_b_type']
  if edge['length_class']=='CustomInternal':
   o.EndAAdvance=0;o.EndBAdvance=0;o.ConnectorWidth=1;o.InsulationOD=.6;o.DesignBendRadius=0;o.ServiceAllowance=0
   o.EndAType='Solder';o.EndBType='Solder'
  elif edge['length_class']=='CustomPower':o.InsulationOD=3.0;o.DesignBendRadius=15;o.ServiceAllowance=35
  elif edge['length_class']=='Coax':o.InsulationOD=1.2;o.DesignBendRadius=10;o.EndAType='Coax';o.EndBType='Coax'
  for key,end in [('from_port','A'),('to_port','B')]:
   if edge[key].startswith('J1.') or (edge[key].startswith('J6.') and edge['length_class']=='CustomMast'):setattr(o,'End'+end+'Advance',0)
  ma=plan['ports'][edge['from_port']]['module'];mb=plan['ports'][edge['to_port']]['module']
  da=plan['decks'][ma];db=plan['decks'][mb]
  if edge['length_class']=='Dupont220':
   # A routing plane beside the rear deck; exact strain relief remains editable.
   o.SlackDirection=V(-1,0,0)
  if ma=='U4' and mb=='M2':
   # User confirms extension via power bay to rear; these are editable guide coordinates.
   o.RouteFrame=frame;o.Waypoints=[V(72,66,32),V(72,32,22),V(90,12,4)]
   o.SlackDirection=V(1,0,0)
   H.add(o,'App::PropertyString','RouteEvidence','Jim2026-11-23 confirms custom extended RIGHT motor leads through power bay toward BACK (-Y). Guide coordinates/extension join positions are unmeasured.','Evidence')
  if ma=='U3' and mb=='M1':
   o.RouteFrame=frame;o.Waypoints=[V(0,86,22),V(-12,107,4)]
   o.SlackDirection=V(-1,0,0)
   H.add(o,'App::PropertyString','RouteEvidence','Jim2026-11-23 confirms LEFT motor connection FRONT (+Y). Selected guide/contact coordinates remain unmeasured.','Evidence')
  if ma=='U8' and mb=='DS1':
   o.RouteFrame=portal;o.Waypoints=[V(-6,-6,0),V(0,0,0),V(6,6,0)];o.SlackDirection=V(0,0,1)
   H.add(o,'App::PropertyString','RouteEvidence','Rear head opening available to WIRES ONLY per JimNov23. Guides use unmeasured aperture datum; boards/connectors remain at endpoints. Passage and bend clearance require survey.','Evidence')
  if edge['length_class']=='CustomMast' and da!=db:
   src=a.WorldPosition;dst=b.WorldPosition
   zentry=30 if edge['net'] in ['5V_REGULATED','GND'] else 96
   if da=='Mast':points=[V(39.5,113,201),V(39.5,113,148),V(39.5,113,zentry)]
   else:points=[V(39.5,113,zentry),V(39.5,113,148),V(39.5,113,201)]
   o.RouteFrame=fixed;o.Waypoints=[fixed.getGlobalPlacement().inverse().multVec(p) for p in points];o.SlackDirection=V(1,0,0);o.ServiceAllowance=35
  if edge['length_class']=='CustomInternal':o.ViewObject.Transparency=20
  H.add(o,'App::PropertyString','LengthRuleEvidence',edge['length_evidence'],'Evidence')
  H.add(o,'App::PropertyString','ColourEvidence','Confirmed group: '+str(plan['ports'][edge['from_port']].get('wire_colour') or plan['ports'][edge['to_port']].get('wire_colour') or 'unrecorded')+'. Display uses a representative group colour; individual white/purple, orange/yellow and ground shades remain untraced.','Evidence')
  connections[edge['id']]=o
 for o in cables.Group:o.touch()
 d.recompute()
 info=d.addObject('App::FeaturePython','Redesign_Notes')
 H.add(info,'App::PropertyString','ProjectRoot',str(O),'Project')
 H.add(info,'App::PropertyString','Purpose','Movable components, editable port offsets, individual conductor/connector envelopes, stock-length reach checks. Complete logical graph; as-built contacts/branch routes remain unverified.','Project')
 H.add(info,'App::PropertyString','StockRule','JimNov23:117mm/220mm INCLUDE connectors; mixed end genders.220 only body top/bottom-deck; other bodyDupont117; mast custom. Power/coax not classified Dupont.','Project')
 H.add(info,'App::PropertyString','InstalledMechanics','JimNov23 confirms repaired rotor/ring and stronger step13 neck fitted. Current release geometry imported.','Project')
 H.add(info,'App::PropertyString','NominalEnvelopeDimensions','Study OD1.4mm, connectors2.6mm square x8mm advance per end. Power3mmOD/coax1.2mmOD; all editable/unmeasured, NOT current-rating or fit qualification.','Project')
 H.add(info,'App::PropertyString','CoordinateMeaning','Port LocalPosition is editable mating-tip PLANNING datum. Most are symbolic fan-out points; no invented factory pin/cavity assignment.','Project')
 H.add(info,'App::PropertyString','FirmwareCurrent','Snapshot20261123: I2C100kHz,25ms timeout; GPIO8/9. Mast revision14 profile recorded separately; no outputs enabled, no runtime/hardware commands.','Project')
 H.add(info,'App::PropertyString','CurrentMastContractJSON',(O/'source-evidence/v2-mast-control.json').read_text(),'Project')
 H.add(info,'App::PropertyString','MechanicalInterfaceRegistry',json.dumps(mechanical_data),'Project')
 H.add(info,'App::PropertyString','EmbeddedWiringPlan',json.dumps(plan),'Project')
 sheet=d.addObject('Spreadsheet::Sheet','Wire_Mapping');sheet.Label='Wire mapping - every graph connection'
 head=['ID','Net','From terminal','To terminal','Kind','Length class','Overall stock mm','Route length mm','Reach margin mm','Status','Evidence']
 for i,x in enumerate(head):sheet.set(chr(65+i)+'1',x)
 for row,edge in enumerate(plan['connections'],2):
  o=connections[edge['id']];real=edge['kind']!='LogicalBus'
  vals=[edge['id'],edge['net'],edge['from_port'],edge['to_port'],edge['kind'],edge['length_class'],quantity(o.DesignAssemblyLength) if real else '',quantity(o.PathLength) if real else '',quantity(o.ReachMargin) if real else '',o.DesignStatus if real else 'Logical equivalence; no fabricated wire',edge['mapping_status']]
  mapping.append(dict(zip(head,vals)))
  for i,x in enumerate(vals):sheet.set(chr(65+i)+str(row),str(x))
  if real:
   for col,prop in [('G','DesignAssemblyLength'),('H','PathLength'),('I','ReachMargin'),('J','DesignStatus')]:sheet.set(col+str(row),'='+o.Name+'.'+prop)
 for i in range(len(head)):sheet.setColumnWidth(chr(65+i),100 if i<2 else 230)
 sheet.setStyle('A1:K1','bold','add')
 with (O/'wire-mapping.csv').open('w',newline='') as fcsv:
  w=csv.DictWriter(fcsv,fieldnames=head);w.writeheader();w.writerows(mapping)
 (O/'wire-mapping.json').write_text(json.dumps(mapping,indent=2)+'\n')
 unknowns=[]
 for key,p in plan['ports'].items():
  if p['canonical']:unknowns.append({'terminal':key,'net':p['net'],'coordinate_status':portobjects[key].CoordinateStatus,'factory_cavity':None})
 (O/'physical-contact-survey.json').write_text(json.dumps(unknowns,indent=2)+'\n')
 contact_sheet=d.addObject('Spreadsheet::Sheet','Contact_Survey');contact_sheet.Label='Physical contact survey - all '+str(sum(p['canonical'] for p in plan['ports'].values()))+' terminals'
 headers=['Terminal','Net','Planning anchor object','Coordinate evidence','Factory contact / cavity']
 for i,x in enumerate(headers):contact_sheet.set(chr(65+i)+'1',x)
 for row,item in enumerate(unknowns,2):
  vals=[item['terminal'],item['net'],portobjects[item['terminal']].Name,item['coordinate_status'],'UNASSIGNED - measure / trace']
  for i,x in enumerate(vals):contact_sheet.set(chr(65+i)+str(row),x)
  contact_sheet.set('E'+str(row),'='+portobjects[item['terminal']].Name+'.PhysicalContact')
 contact_sheet.setStyle('A1:E1','bold','add')
 for col in ['A','B','C','D','E']:contact_sheet.setColumnWidth(col,280 if col!='D' else 650)
 question_sheet=d.addObject('Spreadsheet::Sheet','Remaining_Questions');question_sheet.Label='Remaining measurements and questions'
 question_sheet.set('A1','Remaining physical survey - see QUESTIONS_FOR_JIM.md for details')
 questions=['Actual header/socket/hole contacts and both end types for each W-number','Custom mast lengths and motor-extension lengths / splice positions','Metric board/contact positions and rear head aperture dimensions','Battery voltage, fuse/buck models and ratings; exact buck/sense taps','Wire OD and connector body / insertion dimensions','Physical pan/tilt neutral and cable-safe travel with fitted harness','Any unlisted installed cables: USB, separate camera flex, illumination, antenna pigtail']
 for row,question in enumerate(questions,3):question_sheet.set('A'+str(row),str(row-2));question_sheet.set('B'+str(row),question)
 question_sheet.setColumnWidth('A',150);question_sheet.setColumnWidth('B',950)
 if (O/'design-overrides.json').is_file():H.restore_design(d,O/'design-overrides.json')
 G.activeDocument().activeView().viewAxonometric();G.activeDocument().activeView().fitAll();G.updateGui();qt.processEvents()
 G.activeDocument().activeView().saveImage(str(O/'Gladiator_Redesign_Wiring.png'),1600,1200,'White')
 path=O/'Gladiator_Redesign.FCStd';d.recompute();d.saveAs(str(path))
 H.export_design(d,O/'design-snapshot.json')
 report.update(module_count=len(component),canonical_port_count=sum(p['canonical'] for p in plan['ports'].values()),total_port_count=len(portobjects),connection_count=len(plan['connections']),conductor_count=len(cables.Group),logical_equivalence_count=len(logical.Group))
 report['checks']['source_files_unchanged']=all(sha(Path(p))==h for p,h in report['sources'].items())
 report['checks']['all_geometry_valid']=all(o.Shape.isValid() for o in cables.Group if not o.Shape.isNull())
 report['checks']['no_geometry_errors']=all(not o.GeometryStatus.startswith('ERROR') for o in cables.Group)
 report['checks']['wire_nets_match_ports']=all(o.FromPort.Net==o.ToPort.Net==o.Net for o in cables.Group)
 report['checks']['stock_lengths_include_connectors']=all(abs(quantity(o.PathLength)-quantity(o.DesignAssemblyLength))<.1 for o in cables.Group if quantity(o.ReachMargin)>=0)
 report['design_issues']=[{'wire':o.Name,'status':o.DesignStatus,'reach_margin_mm':quantity(o.ReachMargin),'bend_radius_mm':quantity(o.SampledBendRadius)} for o in cables.Group if not o.DesignStatus.startswith('LENGTH / NET')]
 report['geometry_fallbacks']=[o.Name for o in cables.Group if o.GeometryStatus.startswith('Capsule')]
 report['native_sha256']=sha(path);report['passed']=all(report['checks'].values())
except Exception:
 report['error']=traceback.format_exc()
finally:
 (O/'build-validation.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k!='design_issues'},indent=2),flush=True)
 for name in list(A.listDocuments()):A.closeDocument(name)
 G.getMainWindow().close()
 if not report.get('passed'):sys.exit(1)
