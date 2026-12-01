"""Native attachment coordinate systems derived from frozen CAD and engineering records."""
import json,math,csv
from pathlib import Path
import FreeCAD as A,Part
V=A.Vector
def add(o,t,k,v):
 if k not in o.PropertiesList:o.addProperty(t,k,'Mechanical interface')
 setattr(o,k,v)
def install(d,O,frame):
 rows=[];parts={}
 # Movable rail/deck groups retain all original world geometry. Native LCS datums
 # inherit these groups, allowing normal FreeCAD attachments without custom proxies.
 for name,label,geom in [('Rail_Left_Assembly','LEFT arch rail - installed-layout reference','Ref_ArchRail_Left_v4'),('Rail_Right_Assembly','RIGHT arch rail and switch shelf - installed-layout reference','Ref_ArchRail_Right_v4'),('Upper_Deck_Assembly','Fit-confirmed upper deck v4.1','Ref_UpperDeck'),('Lower_Deck_Assembly','Measured aluminium chassis - existing openings','Ref_ChassisDeck')]:
  obj=d.getObject(geom)
  if not obj:continue
  before=obj.getGlobalPlacement();parent=d.addObject('App::Part',name);parent.Label=label;frame.addObject(parent)
  for oldparent in list(obj.InList):
   if oldparent.TypeId=='App::Part':oldparent.removeObject(obj)
  parent.addObject(obj);obj.Placement=parent.getGlobalPlacement().inverse().multiply(before);parts[geom]=parent
 def worldshape(obj):
  s=obj.Shape.copy();s.Placement=obj.getGlobalPlacement();return s
 def datum(key,geom,point,axis,role,diam=0,depth=0,fastener='',evidence='',dims='',meaning='Mating datum; Z axis points into the reference feature',checked=False):
  obj=d.getObject(geom);parent=parts.get(geom)
  if parent is None:parent=next(p for p in obj.InList if p.TypeId=='App::Part')
  o=d.addObject('PartDesign::CoordinateSystem','Mount_'+key);parent.addObject(o);o.Label=key+' - '+role
  w=A.Placement(point,A.Rotation(V(0,0,1),axis));o.Placement=parent.getGlobalPlacement().inverse().multiply(w)
  for t,k,v in [('App::PropertyLinkGlobal','ReferenceGeometry',obj),('App::PropertyString','InterfaceId',key),('App::PropertyString','Role',role),('App::PropertyString','OriginMeaning',meaning),('App::PropertyString','Fastener',fastener),('App::PropertyLength','CADFeatureDiameter',diam),('App::PropertyLength','CADFeatureDepth',depth),('App::PropertyString','Dimensions',dims),('App::PropertyString','Evidence',evidence),('App::PropertyBool','ReviewedInterface',checked)]:add(o,t,k,v)
  o.ViewObject.Visibility=False
  rows.append(dict(id=key,object=o.Name,reference=geom,role=role,origin_mm=list(point),axis=list(axis),cad_diameter_mm=diam,cad_depth_mm=depth,fastener=fastener,dimensions=dims,origin_meaning=meaning,evidence=evidence,reviewed_interface=checked))
  return o
 # Saved installed-rail transforms encode Jim's Oct16 spacing and symmetric splay.
 # Verify exact bore positions against the Oct22 mount audit, not rounded Y labels.
 audit=json.loads((O/'source-evidence/mechanical/mount-access-audit-20261022.json').read_text())
 labels={(22,40):'RearLow',(35.5,46):'RearHigh',(59,45):'Middle'}
 for side,geom in [('L','Ref_ArchRail_Left_v4'),('R','Ref_ArchRail_Right_v4')]:
  obj=d.getObject(geom);T=worldshape(obj).Placement
  for (y,z),label in labels.items():
   p=T.multVec(V(9.5 if side=='L' else 69.5,y,z));axis=T.Rotation.multVec(V(1 if side=='L' else -1,0,0))
   record=next(r for r in audit['rail_mounts'] if r['side']==side and tuple(r['hole_yz'])==(y,z))
   line=V(*record['actual_rail_bore']['center']);ax=V(*record['actual_rail_bore']['axis'])
   assert ((p-line).cross(ax)).Length<1e-5,'Rail mount audit mismatch '+side+label
   datum('Rail_'+side+'_Hood_'+label,geom,p,axis,'Shell hard point',4.6,7.5,'M3; existing hood uses M3x20; M3x25 bottoms out','Oct15 rail construction; Oct16 spacing/symmetric splay from Jim, fit-confirmed deck; Oct22 saved-solid axis/access audit. Surface entry derived from saved rail transform. CAD bore diameter is insert-pocket geometry, not measured thread diameter.',checked=True)
  datum('Rail_'+side+'_Deck_Retention',geom,T.multVec(V(14 if side=='L' else 65,83.5,54.5)),V(0,0,-1),'Upper-deck hold-down insert',4.6,7.5,'M3x12 + washer','One insert per rail per JimOct15; actual transformed axis from installed-layout CAD. Deck slot center deliberately differs from rail insert center.',checked=True)
  for label,x,y in [('Rear',10.5,10),('Front',13.5,127)]:
   datum('Rail_'+side+'_Foot_'+label,geom,T.multVec(V(x if side=='L' else 79-x,y,6)),V(0,0,-1),'Rail foot through-hole',3.6,4,'M3 with nut beneath; see source assumptions','Existing printed rail CAD. Nuts securing the feet confirmed; transformed coordinates are modelled installed layout, not independent caliper XYZ.',checked=True)
  for i,y in enumerate([23.85,68.35,112.85],1):
   datum('Rail_'+side+'_Peg_'+str(i),geom,T.multVec(V(14 if side=='L' else 65,y,54.5)),V(0,0,1),'Deck seating peg',dims='3.0 X x 8.1 Y x 3.7 Z; 0.7 tip chamfer; seat plane Z54.5',evidence='Oct15 CAD peg dimensions; Oct16 installed-spacing model and successful v4.1 deck fit. These are peg centers, not deck-slot centers.',checked=True)
  if side=='R':
   for i,y in enumerate([-10,-1],1):datum('Rail_R_Switch_'+str(i),geom,T.multVec(V(71,y,12)),V(0,0,-1),'Frame switch shelf insert',4.6,7.5,'M3','Later Oct15 shelf update: insert X71, not obsolete X68. Installed rail transform applies to shelf too.',checked=True)
 # Explicit rectangular interfaces: cylindrical-face extraction cannot discover slots.
 for i,(y,lx,rx) in enumerate([(23.85,12.5,67),(68.35,11.75,67.75),(112.85,11,68.5)],1):
  for side,x in [('L',lx),('R',rx)]:datum('Deck_PegSlot_'+side+'_'+str(i),'Ref_UpperDeck',V(x,y,58.5),V(0,0,-1),'Loose rail-peg through-slot',depth=4,dims='6.0 X x 12.6 Y; underside chamfer0.8',evidence='v4.1 source parameters; JimOct16 perfect-fit report. Slots provide clearance; mast and two tie-down screws locate/hold deck.',checked=True)
 for side,x in [('L',11.8),('R',68)]:datum('Deck_TieSlot_'+side,'Ref_UpperDeck',V(x,83.5,58.5),V(0,0,-1),'Deck hold-down clearance slot',depth=4,fastener='M3x12 + washer',dims='6.8 X x 5.4 Y; underside chamfer0.8',evidence='Fit-confirmed v4.1 source; do not replace with original six deck screw positions.',checked=True)
 for side,x in [('L',10.5),('R',68.5)]:datum('Chassis_RearSlot_'+side,'Ref_ChassisDeck',V(x,24,2),V(0,0,-1),'Existing aluminium rear slot',depth=2,dims='4 X x33 Y; X8.5..12.5 or66.5..70.5; Y7.5..40.5',evidence='measurements/chassis.md dated legacy front slot; now REAR. Right slot termination physical-fit discrepancy remains unmeasured.',checked=True)
 for side,xin,xout in [('L',25.5,13.5),('R',53.5,65.5)]:
  for lab,x,y,length in [('Inner',xin,95.625,73.75),('Outer',xout,116,33)]:datum('Chassis_FrontSlot_'+side+'_'+lab,'Ref_ChassisDeck',V(x,y,2),V(0,0,-1),'Existing aluminium front slit',depth=2,dims='4 X x'+str(length)+' Y; modeled square ends',evidence='measurements/chassis.md legacy rear slits; now FRONT. Inner startY58.75 approximate; exact end profiles unmeasured.',checked=True)
 # Bore geometry from the actual assembly; named interfaces have established roles.
 selected=['Ref_UpperDeck','Ref_ChassisDeck','Ref_MastBase','Neck_Main','Pan_Servo_Carriage','Pan_Rotor','Pan_Retainer_Half_A','Pan_Retainer_Half_B','Pan_Raised_Pedestal','Pan_Drive_Pulley','Tilt_Yoke','GH44_Tilt_Receiver','GH44_Dual_Carrier','ToF_Sensor_Frame','Rear_Display_Frame','Camera_Tray','Camera_Cover','Perfboard_60x40']
 for name in selected:
  obj=d.getObject(name)
  if not obj:continue
  s=worldshape(obj);seen=set();n=0
  for face in s.Faces:
   sf=face.Surface
   if not isinstance(sf,Part.Cylinder):continue
   u0,u1,v0,v1=face.ParameterRange
   if u1-u0<6.0:continue
   p=face.valueAt((u0+u1)/2,(v0+v1)/2);r=p-sf.Center;r=r-sf.Axis*r.dot(sf.Axis)
   if face.normalAt((u0+u1)/2,(v0+v1)/2).dot(r)>=-.01:continue
   center=sf.Center+sf.Axis*((v0+v1)/2);key=tuple(round(x,5) for x in center)+tuple(round(x,5) for x in sf.Axis)+(round(sf.Radius,5),)
   if key in seen:continue
   seen.add(key);n+=1;role='CAD bore axis - function not classified';ev='Derived from saved current reference CAD cylindrical surface; physical diameter/fastener/fit not inferred.';fastener='';checked=False
   if name=='Ref_UpperDeck':
    xy=(round(center.x,2),round(center.y,2));checked=True
    if xy in [(14.5,95),(14.5,135),(64.5,95),(64.5,135)]:role='Driver-mount deck insert';fastener='M3';ev='Preserved v4.1 deck insert geometry. JimOct15 reports20mm driver standoffs; board references include later5mm outward offset.'
    elif xy in [(1.5,8),(41.6,8),(1.5,72.1),(41.6,72.1)]:role='S3 expander deck insert';fastener='M3';ev='CAD40.10x64.10 pattern; written S3 hole-diameter readings have a documented conflict. Saved deck fit does not independently measure board holes.'
    elif xy in [(60,10),(76,10)]:role='Legacy antenna-pylon deck insert';fastener='M3';ev='Existing deck feature; current RF antenna belongs to C6. Feature presence does not establish pylon occupancy.'
    elif abs(sf.Radius-5)<1e-4:role='Deck wire passage';ev='D10 source CAD opening; chosen wire-hole placement, not separately measured routing.'
    elif abs(sf.Radius-10.2)<1e-4:role='Mast bearing / locating bore';ev='CAD D20.4; tube D20.0; fit-confirmed v4.1 deck.'
   if name=='Ref_ChassisDeck':
    checked=True;ev='Existing aluminium deck CAD / measurements/chassis.md, preserved current frame. Physical-fit corrections recorded separately.'
    if abs(sf.Radius-.8)<1e-4:role='Chassis M2 self-tap pilot';fastener='M2 self-tap';ev+=' Legacy straight-rail Y128 obstruction is not automatically valid for current outboard arch rails; see current access probe report.'
    elif abs(sf.Radius-2)<1e-4:role='Existing chassis clearance hole'
    elif abs(sf.Radius-7)<1e-4:role='Original chassis mast opening'
   datum(name+'_Bore_'+str(n),name,center,sf.Axis,role,sf.Radius*2,v1-v0,fastener,ev,meaning='Center of cylindrical face segment; Z along analytic cylinder axis. Not necessarily a mating entry plane.',checked=checked)
 # Explicit reference planes/axes for the redesign datum chain.
 datum('Chassis_Origin','Ref_ChassisDeck',V(0,0,0),V(0,0,1),'Robot frame origin',evidence='ORIENTATION.md: rear-left lower-deck origin; +X right,+Y front/mast,+Z up.',checked=True)
 datum('Deck_SeatPlane','Ref_UpperDeck',V(39.5,68.35,54.5),V(0,0,1),'Upper deck seating plane',evidence='Current arch rails and v4.1 deck CAD; undersideZ54.5/topZ58.5.',checked=True)
 d.recompute()
 sheet=d.addObject('Spreadsheet::Sheet','Mechanical_Interfaces');sheet.Label='Delivered hard-point coordinates - live native datums in assemblies'
 headers=['ID','Reference','Role','Global X mm','Global Y mm','Global Z mm','Global axis XYZ','CAD diameter mm','CAD depth mm','Fastener','Dimensions','Evidence / limits','Datum origin meaning']
 for c,h in enumerate(headers):sheet.set(chr(65+c)+'1',h)
 for row,r in enumerate(rows,2):
  vals=[r['id'],r['reference'],r['role'],*r['origin_mm'],str(r['axis']),r['cad_diameter_mm'],r['cad_depth_mm'],r['fastener'],r['dimensions'],r['evidence'],r['origin_meaning']]
  for c,v in enumerate(vals):sheet.set(chr(65+c)+str(row),str(v))
 for c in range(len(headers)):sheet.setColumnWidth(chr(65+c),180 if c<11 else 600)
 sheet.setStyle('A1:M1','bold','add')
 data={'frame':'+X right,+Y front(mast),+Z up; rear-left lower-deck origin; mm','scope':'Reviewed rail/deck/chassis interfaces plus unclassified source-CAD bore axes. Native coordinate systems move with their parent assemblies; origin semantics and evidence are per row.','interfaces':rows}
 (O/'mechanical-interfaces.json').write_text(json.dumps(data,indent=2)+'\n')
 with (O/'mechanical-interfaces.csv').open('w',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
 return data
