import FreeCAD as A,os,numpy as np
H=os.path.expanduser("~/scratch_claude/ready_20261223/"); d=A.openDocument(H+"A15_before_label.FCStd")
skip=("Beam_","Tool_","Encoder_Shim","Foot_Check","Brackets"); n=0
for o in d.Objects:
    if o.TypeId!="Part::Feature" or o.Name.startswith(skip) or o.Shape.isNull(): continue
    v,f=o.Shape.tessellate(.25)
    if not f: continue
    V=np.array([(p.x,p.y,p.z) for p in v]); np.save(H+"tess/"+o.Name+".npy",V[np.array(f)].astype("f4")); n+=1
print("TESS",n)
for nm in ("Mast_Tube","Motor_L","Motor_R","Driver_L"):
    for s in d.getObject(nm).Shape.Solids: b=s.BoundBox; print("SOL",nm,[round(q,1) for q in (b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)])
