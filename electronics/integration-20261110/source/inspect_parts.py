import sys
from pathlib import Path
sys.path.append('/usr/lib/freecad/lib')
import FreeCAD as A
R=Path('/home/buralien/projects/gladiator-cad')
for p in ['cad/power-board/v5-tray/PowerBoardTray_v5.FCStd','cad/v2/switch-enclosure/v3-20261016/Gladiator_SwitchHolder_v3.FCStd','cad/v2/enclosure/round5-calibrated-28-20261022/mount-checked-release/DELIVERY/CAD/Gladiator_Round5_Print.FCStd','cad/master/Gladiator_Master.FCStd']:
 d=A.openDocument(str(R/p)); print('FILE',p)
 for o in d.Objects:
  if hasattr(o,'Shape') and not o.Shape.isNull() and len(o.Shape.Solids) and (o.TypeId=='PartDesign::Body' or o.TypeId in ['Part::Feature','Part::Box']):
   if p.endswith('Gladiator_Master.FCStd') and o.TypeId!='PartDesign::Body':continue
   b=o.Shape.BoundBox;print(o.Name, [round(v,1) for v in [b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax]])
 A.closeDocument(d.Name)
