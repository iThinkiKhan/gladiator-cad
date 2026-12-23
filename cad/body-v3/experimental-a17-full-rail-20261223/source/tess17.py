import Part,glob,os,numpy as np
H=os.path.expanduser("~/scratch_claude/a17/"); os.makedirs(H+"tess",exist_ok=True)
for f in glob.glob(H+"out/*.brep"):
    s=Part.Shape(); s.importBrep(f); v,q=s.tessellate(.2); np.save(H+"tess/"+os.path.basename(f)[:-5]+".npy",np.array([(p.x,p.y,p.z) for p in v])[np.array(q)].astype("f4"))
