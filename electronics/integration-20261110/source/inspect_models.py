import sys,json
from pathlib import Path
sys.path.append('/usr/lib/freecad/lib')
import FreeCAD as A
R=Path('/home/buralien/projects/gladiator-cad')
paths=['cad/master/Gladiator_Master.FCStd','cad/head/v2-mast-20261028/release/Gladiator_Head_v2_RELEASE.FCStd','cad/head/v2-mast-20261028/release/power-board-selected/Gladiator_Masthead_PDB_BoardOnly.FCStd','cad/v2/upper-deck/v4-20261016/Gladiator_UpperDeck_v4.FCStd','cad/v2/rails/v4-20261015/Gladiator_ArchRails_v4.FCStd','cad/v2/ina-mount/v3-20261019/Gladiator_INA_Mount_v3.FCStd']
for p in paths:
 d=A.openDocument(str(R/p)); print('\nFILE',p)
 for o in d.Objects:
  if hasattr(o,'Shape') and not o.Shape.isNull() and (o.TypeId=='PartDesign::Body' or not any(x.TypeId=='PartDesign::Body' for x in o.InList)):
   b=o.Shape.BoundBox
   print(o.Name,repr(o.Label),o.TypeId,'solids',len(o.Shape.Solids),'bbox', [round(v,2) for v in [b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax]])
 A.closeDocument(d.Name)
