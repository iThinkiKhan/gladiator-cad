import FreeCAD as A, Part, os, json
d=A.openDocument("/home/buralien/projects/gladiator-cad-v3-wt/MASTER MODEL/Experimental/Gladiator_Experimental.FCStd",True)
OUT="/home/buralien/scratch_claude/ground_up/brep/"; os.makedirs(OUT,exist_ok=True)
import re
want=re.compile(r"^(P1_|P2_|P8_|P9_|Mast_Tube_v2|Neck_Main|Pan_|SG90_|Tilt_|GH44_|ToF_Sensor|Dual_ToF|Rear_Display|ST7789|ESP32_CAM_R|Camera_|Ref_S3Board|Ref_BatteryBox|Ref_BatteryCells|Ref_ChassisDeck|R9_LeftMotor|R9_RightMotor|R9_P0|R9_USBPort|Motor_|E_|Tensioner|Perfboard|Ref_ArchRail|Hub_)")
idx={}
for o in d.Objects:
    if not o.isDerivedFrom("Part::Feature") : continue
    try:
        s=o.Shape.copy()
        if s.isNull() : continue
        s.Placement=o.getGlobalPlacement(); b=s.BoundBox
        if b.XLength>1000: continue
        idx[o.Name]=[o.Label,len(s.Faces)]+[round(v,1) for v in (b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)]
        if want.match(o.Name): s.exportBrep(OUT+o.Name+".brep")
    except Exception as e: print("ERR",o.Name,e)
json.dump(idx,open(OUT+"index.json","w"))
for k,v in idx.items():
    if re.match(r"^(P\d|F_|V3|Spons|SP|Nose|Deck|Body)",k) or "frame" in v[0].lower() or "sponson" in v[0].lower() or "hull" in v[0].lower(): print("GG",k,v)
for n in ("P1_Frame_V3",):
    if n in idx:
        s=Part.Shape(); s.importBrep(OUT+n+".brep")
        for y in (12,40,60,90,113,125):
            c=s.common(Part.makeBox(300,0.5,300,A.Vector(-100,y,-100)))
            print("GG sec",n,y,[ "X%.1f..%.1f Z%.1f..%.1f"%(w.BoundBox.XMin,w.BoundBox.XMax,w.BoundBox.ZMin,w.BoundBox.ZMax) for w in c.Solids])
import sys; sys.stdout.flush(); os._exit(0)
