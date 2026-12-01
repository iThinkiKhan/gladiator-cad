"""Fresh-process persistence, graph coverage and actual edit/recompute regression checks."""
import sys,json,hashlib,traceback,tempfile,collections
from pathlib import Path
sys.path.append('/usr/lib/freecad/lib')
sys.path.append('/usr/lib/freecad/Mod')
import FreeCAD as A,Part
O=Path(__file__).resolve().parents[1]
# Use the INSTALLED module: this deliberately tests reopen without the builder's sys.path setup.
sys.path.insert(0,str(Path(A.getUserAppDataDir())/'Mod/GladiatorHarness'))
import gladiator_harness as H
V=A.Vector
result={'passed':False,'checks':{},'qualification':'Logical membership, editable geometry and data persistence verified; physical contacts, clearance and travel require survey.'}
checks=result['checks']
def check(name,condition):
 checks[name]=bool(condition)
 if not condition:raise AssertionError(name)
def bbox(shape):
 b=shape.BoundBox;return [b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax]
def near(a,b,tol=1e-5):return all(abs(x-y)<tol for x,y in zip(a,b))
def world(o):
 s=o.Shape.copy();s.Placement=o.getGlobalPlacement();return s
def q(x):return H.value(x)
try:
 plan=json.loads((O/'wiring-design.json').read_text());nodes=plan['ports'];edges=plan['connections']
 baseline=json.loads((O/'source-evidence/connections-baseline.json').read_text())
 source_nodes={c['ref']+'.'+p['pin']:p['net'] for c in baseline['components'] for p in c['pins']}
 REV6={'BT1.MINUS':'CELL_NEG'}
 check('all_131_source_terminals_preserved_rev6_changes_explicit',len(source_nodes)==131 and all(n in nodes and nodes[n]['net']==REV6.get(n,net) for n,net in source_nodes.items()))
 check('all_connections_same_net',all(nodes[e['from_port']]['net']==nodes[e['to_port']]['net']==e['net'] for e in edges))
 adjacency={n:set() for n in nodes}
 for e in edges:
  adjacency[e['from_port']].add(e['to_port']);adjacency[e['to_port']].add(e['from_port'])
 by_net=collections.defaultdict(set)
 for n,p in nodes.items():by_net[p['net']].add(n)
 for net,ns in by_net.items():
  if net.startswith('OPEN_'):check('isolated_'+net,len(ns)==1 and not adjacency[next(iter(ns))]);continue
  seen=set();todo=[next(iter(ns))]
  while todo:
   n=todo.pop()
   if n in seen:continue
   seen.add(n);todo.extend(adjacency[n]-seen)
  check('connected_'+net,seen==ns)
 check('only_top_bottom_dupont220',all({plan['decks'][nodes[e[k]]['module']] for k in ['from_port','to_port']}=={'Top','Bottom'} for e in edges if e['length_class']=='Dupont220'))
 check('same_deck_dupont117',all(len({plan['decks'][nodes[e[k]]['module']] for k in ['from_port','to_port']})==1 for e in edges if e['length_class']=='Dupont117'))
 check('no_guessed_installed_lengths',all(e['installed_length_mm'] is None for e in edges))
 d=A.openDocument(str(O/'Gladiator_Redesign.FCStd'));d.recompute()
 wires=[o for o in d.Objects if 'LengthClass' in o.PropertiesList]
 ports=[o for o in d.Objects if 'Terminal' in o.PropertiesList]
 check('restored_runtime_proxies',len(wires)==sum(e['kind']!='LogicalBus' for e in edges) and all(isinstance(o.Proxy,H.Cable) for o in wires) and len(ports)==len(nodes) and all(isinstance(o.Proxy,H.Port) for o in ports))
 check('reopened_shapes_valid',all(not o.Shape.isNull() and o.Shape.isValid() for o in wires))
 check('reopened_stock_lengths',all(abs(q(o.PathLength)-q(o.DesignAssemblyLength))<.1 for o in wires))
 # Confirm global placement and volumes after rebuilding as movable part hierarchies.
 base=A.openDocument(str(O/'source-evidence/BASELINE_20261111.FCStd'))
 fitted=A.openDocument(str(O/'source-evidence/FITTED_HEAD_RELEASE_20261123.FCStd'))
 cas=A.openDocument(str(O/'source-evidence/CHARGE_CASSETTE_V2_20261130.FCStd'))
 CASMAP={'Cassette_Tray':'Tray','Cassette_Lid_Fin':'Lid_Fin','Ref_BMS_U11':'Ref_BMS','Ref_Charger_U12':'Ref_Charger'}
 repair_names=['Neck_Main','Pan_Rotor','Pan_Retainer_Half_A','Pan_Retainer_Half_B','Pan_M2x20_Screws','Pan_M2_Nuts']
 count=0
 for o in d.Objects:
  if 'SourceReference' not in o.PropertiesList:continue
  src=cas.getObject(CASMAP[o.Name]) if o.Name in CASMAP else (fitted if o.Name in repair_names else base).getObject(o.Name)
  if src is None:raise AssertionError('Missing source object '+o.Name)
  check('shape_'+o.Name,near(bbox(world(o)),bbox(src.Shape)) and abs(o.Shape.Volume-src.Shape.Volume)<1e-4)
  count+=1
 result['preserved_or_updated_source_shapes']=count
 A.closeDocument(base.Name);A.closeDocument(fitted.Name);A.closeDocument(cas.Name)
 c=d.getObject('Component_U2');p=d.getObject('Port_U2_GPIO17_RX');w=d.getObject('W001');oldpos=V(p.WorldPosition);placement=A.Placement(c.Placement)
 c.Placement.Base=c.Placement.Base+V(10,0,0);d.recompute()
 check('moving_component_updates_terminal',(p.WorldPosition-oldpos-V(10,0,0)).Length<1e-5)
 check('moving_component_updates_wire',abs(q(w.PathLength)-117)<.01 and w.Shape.isValid())
 c.Placement=placement;d.recompute()
 check('restored_component_position',(p.WorldPosition-oldpos).Length<1e-5)
 w.EndAType='Female';w.EndBType='Male';d.recompute()
 check('mixed_gender_envelopes_valid',w.Shape.isValid())
 w.EndAType='Unknown';w.EndBType='Unknown';w.LengthClass='Dupont220';d.recompute()
 check('editable_stock_class',abs(q(w.PathLength)-220)<.01)
 w.LengthClass='Dupont117';d.recompute()
 c.Placement.Base=c.Placement.Base+V(400,0,0);d.recompute()
 result['short_lead_observation']={'status':w.DesignStatus,'geometry':w.GeometryStatus,'stock':q(w.DesignAssemblyLength),'margin':q(w.ReachMargin),'port':list(p.WorldPosition),'minimum':q(w.MinimumRouteLength)}
 check('short_lead_flagged_without_stretching_stock','TOO SHORT' in w.DesignStatus and abs(q(w.DesignAssemblyLength)-117)<.01 and q(w.ReachMargin)<0)
 c.Placement=placement;d.recompute()
 mast=d.getObject('Mast_Fixed');mp=d.getObject('Port_U7_VIN');saved=A.Placement(mast.Placement);before=V(mp.WorldPosition)
 with tempfile.TemporaryDirectory() as td:
  snapshot=Path(td)/'design.json';H.export_design(d,snapshot)
  mast.Placement.Base=mast.Placement.Base+V(12,0,0);d.recompute()
  check('moving_mast_updates_descendant_ports',(mp.WorldPosition-before-V(12,0,0)).Length<1e-5)
  H.restore_design(d,snapshot)
  check('snapshot_restores_assemblies',(mp.WorldPosition-before).Length<1e-5)
  root=d.getObject('Mechanical');rp=A.Placement(root.Placement);pos=V(p.WorldPosition)
  root.Placement.Base=root.Placement.Base+V(0,4,0);d.recompute()
  check('moving_whole_assembly_updates_ports',(p.WorldPosition-pos-V(0,4,0)).Length<1e-5)
  root.Placement=rp;d.recompute()
  testpath=Path(td)/'EditPersistence.FCStd';c.Placement.Base=c.Placement.Base+V(3,0,0);d.recompute();expected=V(p.WorldPosition);d.saveAs(str(testpath));A.closeDocument(d.Name)
  d=A.openDocument(str(testpath));d.recompute()
  check('save_reopen_preserves_edits',(d.getObject('Port_U2_GPIO17_RX').WorldPosition-expected).Length<1e-5)
  check('save_reopen_recomputes_stock',abs(q(d.getObject('W001').PathLength)-117)<.01)
 result['stock_design_counts']=dict(collections.Counter(e['length_class'] for e in edges))
 result['intentionally_open_terminals']=[n for n,p in nodes.items() if p['net'].startswith('OPEN_')]
 result['passed']=all(checks.values())
except Exception:result['error']=traceback.format_exc()
finally:
 for name in list(A.listDocuments()):A.closeDocument(name)
 (O/'redesign-validation.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k!='checks'},indent=2),flush=True)
 sys.exit(0 if result['passed'] else 1)
