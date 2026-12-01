"""Read-only current-vs-upstream geometry and mounting-feature inventory."""
import sys,json,hashlib,math
from pathlib import Path
sys.path.append('/usr/lib/freecad/lib')
sys.path.append('/usr/lib/freecad/Mod')
import FreeCAD as A,Part
from scipy.spatial import cKDTree
O=Path(__file__).resolve().parents[1];R=O.parents[1];V=A.Vector
def sig(s):
 return (round(s.Volume,4),round(s.Area,4),sorted(tuple(round(x,4) for x in v.Point) for v in s.Vertexes))
def same(a,b):
 if abs(a.Volume-b.Volume)>1e-4 or abs(a.Area-b.Area)>1e-4 or len(a.Vertexes)!=len(b.Vertexes):return False
 return bool(max(cKDTree([list(v.Point) for v in a.Vertexes]).query([list(v.Point) for v in b.Vertexes])[0])<1e-5)
base=A.openDocument(str(O/'source-evidence/BASELINE_20261111.FCStd'))
current=A.openDocument(str(O/'Gladiator_Redesign.FCStd'))
docs={};report={'source_freshness':[],'source_cylinders':{},'rail_placements':{}}
fitted=A.openDocument(str(O/'source-evidence/FITTED_HEAD_RELEASE_20261123.FCStd'))
repair_names=['Neck_Main','Pan_Rotor','Pan_Retainer_Half_A','Pan_Retainer_Half_B','Pan_M2x20_Screws','Pan_M2_Nuts']
for o in base.Objects:
 if 'SourceDocument' not in o.PropertiesList:continue
 path=R/o.SourceDocument
 if not path.is_file():continue
 if str(path) not in docs:docs[str(path)]=A.openDocument(str(path))
 src=docs[str(path)].getObject(o.SourceObject)
 if src is None:continue
 s=src.Shape.copy()
 if 'RegistrationTransform' in o.PropertiesList:
  t=json.loads(o.RegistrationTransform);s.rotate(V(*t['rotation_origin']),V(*t['rotation_axis']),t['rotation_deg']);s.translate(V(*t['translation_mm']))
 target=current.getObject(o.Name)
 if target is None:continue
 if o.Name in repair_names:s=fitted.getObject(o.Name).Shape.copy()
 w=target.Shape.copy();w.Placement=target.getGlobalPlacement()
 hashpath=path if o.Name not in repair_names else O/'source-evidence/FITTED_HEAD_RELEASE_20261123.FCStd'
 report['source_freshness'].append({'object':o.Name,'source':o.SourceDocument if o.Name not in repair_names else 'source-evidence/FITTED_HEAD_RELEASE_20261123.FCStd','source_object':o.SourceObject,'matches_current':same(s,w),'upstream_sha256':hashlib.sha256(hashpath.read_bytes()).hexdigest()})
for name in ['Ref_ArchRail_Left_v4','Ref_ArchRail_Right_v4','Ref_UpperDeck','Ref_ChassisDeck','Ref_DrvV5_Left','Ref_DrvV5_Right','Ref_MastBase']:
 o=current.getObject(name)
 if not o:continue
 s=o.Shape.copy();s.Placement=o.getGlobalPlacement();rows=[]
 for i,f in enumerate(s.Faces,1):
  sf=f.Surface
  if not isinstance(sf,Part.Cylinder):continue
  u0,u1,v0,v1=f.ParameterRange
  normal=f.normalAt((u0+u1)/2,(v0+v1)/2);p=f.valueAt((u0+u1)/2,(v0+v1)/2);delta=p-sf.Center;radial=delta-sf.Axis*delta.dot(sf.Axis)
  if normal.dot(radial)>=-.01:continue
  rows.append({'face':i,'origin':list(sf.Center),'axis':list(sf.Axis),'radius':sf.Radius,'v_range':[v0,v1],'u_span':u1-u0})
 report['source_cylinders'][name]=rows
 if 'ArchRail' in name:report['rail_placements'][name]={'base':list(o.Shape.Placement.Base),'q':list(o.Shape.Placement.Rotation.Q)}
report['fitted_head_snapshot_matches_upstream']=hashlib.sha256((O/'source-evidence/FITTED_HEAD_RELEASE_20261123.FCStd').read_bytes()).hexdigest()==hashlib.sha256((R/'cad/head/v2-mast-20261028/release/Gladiator_Head_v2_RELEASE.FCStd').read_bytes()).hexdigest()
report['passed']=all(r['matches_current'] for r in report['source_freshness']) and report['fitted_head_snapshot_matches_upstream']
(O/'mechanical-audit.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'mismatches':[r for r in report['source_freshness'] if not r['matches_current']],'counts':{n:len(v) for n,v in report['source_cylinders'].items()},'rail_placements':report['rail_placements']},indent=2))
for name in list(A.listDocuments()):A.closeDocument(name)
sys.exit(0 if report['passed'] else 1)
