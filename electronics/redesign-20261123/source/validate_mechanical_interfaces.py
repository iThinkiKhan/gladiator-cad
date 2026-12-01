"""Check attachment datums against saved bore axes and actual parent transforms."""
import sys,json,math,traceback
from pathlib import Path
sys.path.extend(['/usr/lib/freecad/lib','/usr/lib/freecad/Mod'])
import FreeCAD as A,Part
O=Path(__file__).resolve().parents[1];V=A.Vector
sys.path.insert(0,str(Path(A.getUserAppDataDir())/'Mod/GladiatorHarness'))
import gladiator_harness as H
report={'passed':False,'checks':{},'lower_deck_access_probes':[]}
def ck(k,v):
 report['checks'][k]=bool(v)
 if not v:raise AssertionError(k)
def shape(o):
 s=o.Shape.copy();s.Placement=o.getGlobalPlacement();return s
try:
 d=A.openDocument(str(O/'Gladiator_Redesign.FCStd'));d.recompute()
 data=json.loads((O/'mechanical-interfaces.json').read_text())['interfaces']
 ck('native_coordinate_systems',all(d.getObject(r['object']).TypeId=='PartDesign::CoordinateSystem' for r in data))
 for r in data:
  p=d.getObject(r['object']).getGlobalPlacement()
  ck('datum_'+r['id'],(p.Base-V(*r['origin_mm'])).Length<1e-5 and (p.Rotation.multVec(V(0,0,1))-V(*r['axis'])).Length<1e-5)
 shell=[r for r in data if r['role']=='Shell hard point'];ck('six_shell_hardpoints',len(shell)==6)
 for r in shell:
  geom=shape(d.getObject(r['reference']));p=V(*r['origin_mm']);axis=V(*r['axis']);radial=axis.cross(V(0,0,1));radial.normalize()
  ck('bore_open_'+r['id'],not geom.isInside(p+axis*3+radial*2.1,1e-6,True))
  ck('bore_wall_'+r['id'],geom.isInside(p+axis*3+radial*2.5,1e-6,True))
  ck('blind_floor_'+r['id'],geom.isInside(p+axis*7.8,1e-6,True))
 deck=shape(d.getObject('Ref_UpperDeck'))
 for r in data:
  if r['id'].startswith(('Deck_PegSlot_','Deck_TieSlot_')):ck('slot_open_'+r['id'],not deck.isInside(V(*r['origin_mm'])+V(0,0,-2),1e-6,True))
 # Demonstrate native mounting datums follow a moved rail and survive a save.
 rail=d.getObject('Rail_Left_Assembly');p=A.Placement(rail.Placement);datum=d.getObject('Mount_Rail_L_Hood_RearLow');before=V(datum.getGlobalPlacement().Base)
 rail.Placement.Base=rail.Placement.Base+V(3,1,0);d.recompute()
 ck('native_rail_datum_follows_parent',(datum.getGlobalPlacement().Base-before-V(3,1,0)).Length<1e-5)
 rail.Placement=p;d.recompute()
 # Actual present arch geometry supersedes obstruction claims about old straight rails.
 for x in [17.8,61.2]:
  for y in [111,128]:
   probe=Part.makeCylinder(2,8,V(x,y,2.01));hits=[]
   for name in ['Ref_ArchRail_Left_v4','Ref_ArchRail_Right_v4','Ref_MastBase','Ref_BatteryBox']:
    obj=d.getObject(name)
    if obj is None:continue
    sh=shape(obj)
    if sh.BoundBox.intersect(probe.BoundBox):
     overlap=sh.common(probe).Volume
     if overlap>1e-4:hits.append({'object':name,'overlap_mm3':overlap})
   report['lower_deck_access_probes'].append({'pilot_xy':[x,y],'probe':'D4 vertical column Z2.01..10.01; limited saved-solid check, not full tool access','hits':hits})
 report['count']=len(data);report['reviewed_count']=sum(r['reviewed_interface'] for r in data);report['passed']=all(report['checks'].values())
except Exception:report['error']=traceback.format_exc()
finally:
 for n in list(A.listDocuments()):A.closeDocument(n)
 (O/'mechanical-interface-validation.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k!='checks'},indent=2))
 sys.exit(0 if report['passed'] else 1)
