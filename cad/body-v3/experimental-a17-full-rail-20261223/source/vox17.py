import numpy as np,ctypes as C,json,glob,os
from scipy import ndimage as nd
L=C.CDLL("./vox.so"); q=np.load("../ready_20261223/room_notch.npz"); lab=q["lab"].copy(); out=q["out"]; names=json.load(open("names.json")); o=np.array([-64.,-30,-34]); N=np.array(lab.shape,"i4"); P=lambda a,t:a.ctypes.data_as(C.POINTER(t))
new=[os.path.basename(f)[:-4] for f in sorted(glob.glob("tess/*.npy"))]
for i,n in enumerate(names):
    if n in new: lab[lab==i]=0
for n in sorted(new,key=lambda n:n!="Sponson_L"):
    if n not in names: continue
    t=np.ascontiguousarray(np.load("tess/"+n+".npy").reshape(-1,9)); L.vox(P(t,C.c_float),len(t),P(o,C.c_double),P(N,C.c_int),P(lab,C.c_ushort),C.c_ushort(names.index(n)))
D=nd.distance_transform_edt(np.pad(~((lab>0)|out),1))[1:-1,1:-1,1:-1]-.5; np.savez_compressed("room_notch.npz",lab=lab,D=D.astype("f4"),out=out)
