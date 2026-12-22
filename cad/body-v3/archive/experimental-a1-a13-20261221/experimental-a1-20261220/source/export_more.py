import FreeCAD as A, Part, os, re, json
d=A.openDocument("/home/buralien/projects/gladiator-cad/MASTER MODEL/Experimental/Gladiator_Experimental.FCStd",True)
O="/home/buralien/scratch_claude/ground_up/brep/"; idx={}
for o in d.Objects:
    if not o.isDerivedFrom("Part::Feature"): continue
    n=o.Name
    if not re.match(r"^(R9_(?!Route|Jacket|LeadSweep|USBInsertion|INATurned|ServoReturn|ChargerOutput)|Female_|JST_A|Camera_|Dual_ToF|Pan_|Tilt_)",n): continue
    s=o.Shape.copy()
    if s.isNull(): continue
    s.Placement=o.getGlobalPlacement(); s.exportBrep(O+n+".brep"); idx[n]=o.Label
json.dump(idx,open(O+"labels.json","w"),indent=0); print("GG exported",len(idx)); import sys; sys.stdout.flush(); os._exit(0)
