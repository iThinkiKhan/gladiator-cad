import numpy as np,ctypes as C,glob,os,time,json
from scipy import ndimage as nd
t0=time.time(); L=C.CDLL("./vox.so"); o=np.array([-64.,-30,-34]); N=np.array([207,201,184],"i4"); lab=np.zeros(N,"u2")
P=lambda a,t:a.ctypes.data_as(C.POINTER(t)); skip=("Pi_Plug_Room","Bus_Plug_Room","IMU_Plug_Room","USB_Plug_Room","S3_Plugs"); names=["free"]
for f in sorted(glob.glob("tess/*.npy")):
    n=os.path.basename(f)[:-4]
    if n in skip: continue
    t=np.ascontiguousarray(np.load(f).reshape(-1,9)); names.append(n); L.vox(P(t,C.c_float),len(t),P(o,C.c_double),P(N,C.c_int),P(lab,C.c_ushort),C.c_ushort(len(names)-1))
X,Y,Z=[np.arange(N[i])+.5+o[i] for i in range(3)]; x=X[:,None,None]; y=Y[None,:,None]; z=Z[None,None,:]
out=(x<-61)|(x>140)|(y<-25)|(y>166); mast=(x-39.5)**2+(y-113)**2<9.5**2
out=out|((z>66)&~mast)|((z<20)&(((x<0)&(x>-53.5))|((x>79)&(x<132.5))))|((x>2)&(x<77)&((y<-12.4)|(y>151)))|(z<-31)
occ=(lab>0)|out; print("vox %.0fs"%(time.time()-t0),{n:int((lab==names.index(n)).sum()) for n in ("Spine","Sponson_L","Sponson_R","Deck","Mast_Tube")},flush=True)
D=nd.distance_transform_edt(np.pad(~occ,1))[1:-1,1:-1,1:-1]-.5; np.savez_compressed("room.npz",lab=lab,D=D.astype("f4"),out=out); json.dump(names,open("names.json","w"))
T={"S3":(-27,37,56),"Rail":(-37,98,45),"Drop front left":(-28,150,50),"Drop rear left":(-28,-8,45),"Drop rear right":(107,-10,50),"Drop front right":(107,150,50),"INA I2C":(21,-3,-8),"Cassette rear lead":(29,6,-16),"Cassette front lead":(56,112,-16),"Switch":(65,1,32),"Power board":(40,58,57),"Mast inside":(39.5,113,90),"Mast foot":(39.5,113,8),"Driver L under":(-28,127,60),"Driver R under":(107,127,60),"Motor L end":(47,120,-16),"Motor R end":(32,21,-16),"Encoder L":(-56.5,120,-2),"Encoder R":(135.5,21,-2),"Pi plug":(129,54,61),"Pi antenna end":(117,3,45),"Antenna":(11,-2,36),"Speaker":(39,131,24),"Charger port":(56,144,-7),"Charge plate rear right":(106,-19,46),"Front right opening":(106,160,46)}
E2=[("Drop front left","Rail"),("Drop rear left","Rail"),("Drop rear right","Rail"),("Drop front right","Rail"),("INA I2C","Rail"),("Mast inside","Rail"),("Mast inside","S3"),("Mast inside","Power board"),("Mast foot","Rail"),("Cassette rear lead","Switch"),("Cassette rear lead","Power board"),("Cassette front lead","Power board"),("Power board","Driver L under"),("Power board","Driver R under"),("Power board","S3"),("Power board","Pi plug"),("Pi plug","S3"),("S3","Driver L under"),("S3","Driver R under"),("Motor L end","Driver L under"),("Motor R end","Driver R under"),("Encoder L","S3"),("Encoder R","S3"),("Pi antenna end","Antenna"),("Speaker","S3"),("Speaker","Pi plug"),("Charger port","Charge plate rear right"),("Charger port","Front right opening")]
Rr=[.5,1,1.5,2,2.5,3,3.5,4,5,6,7,8,10]; best={}; SN={}
def snap(p,r,R=12):
    c=np.round(np.array(p)-o-.5).astype(int); a=np.maximum(c-R,0); b=np.minimum(c+R+1,N); s=D[a[0]:b[0],a[1]:b[1],a[2]:b[2]]>=r; i=np.argwhere(s)
    if not len(i): return None
    d=((i+a-c)**2).sum(1); k=i[d.argmin()]+a; return tuple(k)
for r in Rr:
    lb,_=nd.label(D>=r,np.ones((3,3,3)))
    for e in E2:
        # any start cell within 12 mm that joins any goal cell within 12 mm
        S=[]
        for p in e:
            c=np.round(np.array(T[p])-o-.5).astype(int); a=np.maximum(c-9,0); b=np.minimum(c+10,N); q=lb[a[0]:b[0],a[1]:b[1],a[2]:b[2]]; S.append(set(np.unique(q))-{0})
        m=S[0]&S[1]
        if m: best[e]=(r,sorted(m)[0])
print("labels %.0fs"%(time.time()-t0)); res={}
for e in E2:
    if e not in best: print("NO WAY  %-22s -> %s"%e); continue
    r=best[e][0]; lb,_=nd.label(D>=r,np.ones((3,3,3))); ends=[]
    for p in e:
        c=np.round(np.array(T[p])-o-.5).astype(int); a=np.maximum(c-9,0); b=np.minimum(c+10,N); q=lb[a[0]:b[0],a[1]:b[1],a[2]:b[2]]; ends.append((a,q))
    m=(set(np.unique(ends[0][1]))&set(np.unique(ends[1][1])))-{0}; id_=max(m,key=lambda k:(lb==k).sum()); ix=[]
    for (a,q),p in zip(ends,e):
        i=np.argwhere(q==id_)+a; ix.append(int(np.ravel_multi_index(i[((i+o+.5-np.array(T[p]))**2).sum(1).argmin()],N)))
    ok=np.ascontiguousarray((lb==id_).astype("u1")); buf=np.zeros(4000,"i4"); n=L.bfs(P(ok,C.c_ubyte),P(N,C.c_int),ix[0],ix[1],P(buf,C.c_int),4000)
    w=np.array(np.unravel_index(buf[:n][::-1],N)).T; pts=w+o+.5; ln=np.linalg.norm(np.diff(pts,axis=0),axis=1).sum(); d=D[tuple(w.T)]; j=int(d.argmin()); c=w[j]; s=lab[max(c[0]-9,0):c[0]+10,max(c[1]-9,0):c[1]+10,max(c[2]-9,0):c[2]+10]; g=np.argwhere(s>0); near=[]
    for v in g[np.argsort(((g-9)**2).sum(1))][:400]:
        q=names[s[tuple(v)]]
        if q not in near: near.append(q)
    res["%s>%s"%e]=[r,pts[::3].round(1).tolist()]; print("room dia %4.0f mm len %4.0f  %-22s -> %-22s tight at %s between %s"%(2*r,ln,*e,tuple(pts[j].round()),near[:3]),flush=True)
json.dump(res,open("routes.json","w")); print("total %.0fs"%(time.time()-t0))
