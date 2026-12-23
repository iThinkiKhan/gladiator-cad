import numpy as np,ctypes as C,json,time
from scipy import ndimage as nd
exec(open("room.py").read().split("Rr=[")[0].split("t0=time.time();")[0]); L=C.CDLL("./vox.so"); q=np.load("room_notch.npz"); lab=q["lab"]; D=q["D"]; names=json.load(open("names.json")); o=np.array([-64.,-30,-34]); N=np.array([207,201,184],"i4"); P=lambda a,t:a.ctypes.data_as(C.POINTER(t))
src=open("room.py").read(); exec(src[src.index("T={"):src.index("Rr=[")])
W={"Drop front left":4,"Drop rear left":4,"Drop rear right":4,"Drop front right":4,"INA I2C":4,"Pi antenna end":3,"Encoder L":3,"Encoder R":3,"Speaker":3,"S3":5,"Charger port":4}
W2={("Mast inside","Power board"):5,("Mast inside","Rail"):4,("Mast inside","S3"):4,("Pi plug","S3"):4,("Power board","S3"):4,("Power board","Pi plug"):4}
cache={}; out={}
for e in E2:
    w=W2.get(e,W.get(e[0],5)); r=w/2
    for rr in (r+1,r+.5,r):
        if rr not in cache: cache[rr]=nd.label(D>=rr,np.ones((3,3,3)))[0]
        lb=cache[rr]; S=[]
        for p in e:
            c=np.round(np.array(T[p])-o-.5).astype(int); a=np.maximum(c-6,0); b=np.minimum(c+7,N); S.append(set(np.unique(lb[a[0]:b[0],a[1]:b[1],a[2]:b[2]]))-{0})
        if S[0]&S[1]: break
    ends=[]
    for p in e:
        c=np.round(np.array(T[p])-o-.5).astype(int); a=np.maximum(c-9,0); b=np.minimum(c+10,N); ends.append((a,lb[a[0]:b[0],a[1]:b[1],a[2]:b[2]]))
    m=(set(np.unique(ends[0][1]))&set(np.unique(ends[1][1])))-{0}
    if not m: print("NO ROOM at %g mm  %s -> %s"%(w,*e)); continue
    id_=max(m,key=lambda k:(lb==k).sum()); ix=[]
    for (a,s),p in zip(ends,e):
        i=np.argwhere(s==id_)+a; ix.append(int(np.ravel_multi_index(i[((i+o+.5-np.array(T[p]))**2).sum(1).argmin()],N)))
    ok=np.ascontiguousarray((lb==id_).astype("u1")); buf=np.zeros(4000,"i4"); n=L.bfs(P(ok,C.c_ubyte),P(N,C.c_int),ix[0],ix[1],P(buf,C.c_int),4000)
    v=np.array(np.unravel_index(buf[:n][::-1],N)).T; pt=v+o+.5
    s=pt.copy()
    for _ in range(12):
        m=s.copy(); m[1:-1]=(s[:-2]+s[1:-1]+s[2:])/3; i=np.floor(m-o).astype(int); good=D[tuple(i.T)]>=rr-.05; s[good]=m[good]
    ln=np.linalg.norm(np.diff(s,axis=0),axis=1).sum(); cr=[]
    for ax,val,t in ((0,5,"left wall"),(0,74,"right wall"),(2,1,"deck")):
        k=np.where((pt[:-1,ax]-val)*(pt[1:,ax]-val)<=0)[0]
        if len(k): cr.append(t+" x%.0f y%.0f z%.0f"%tuple(pt[k[0]]))
    out["%s>%s"%e]=[w,s.round(1).tolist()]; print("%g mm, %4.0f long  %-22s -> %-22s %s"%(w,ln,*e,"; ".join(cr)))
json.dump(out,open("short_notch.json","w"))
