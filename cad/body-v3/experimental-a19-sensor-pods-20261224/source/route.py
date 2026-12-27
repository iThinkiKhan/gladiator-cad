import numpy as np,json,ctypes as C,time
from scipy import ndimage as nd
q=np.load("room_notch.npz"); lab=q["lab"]; out=q["out"]; names=json.load(open("names.json")); o=np.array([-64.,-30,-34]); N=np.array(lab.shape)
print("grid",lab.shape,[n for n in names if "Room" in n or "Plugs" in n])
base=(lab>0)|out
# crop: left sponson only, fast
a=np.array([-64,-30,18])-o; b=np.array([6,112,68])-o; a=a.astype(int); b=b.astype(int); O=o+a
base=base[a[0]:b[0],a[1]:b[1],a[2]:b[2]]
def bx(m,x0,y0,z0,x1,y1,z1):
    i=np.floor(np.array([x0,y0,z0])-O).astype(int).clip(0); j=np.ceil(np.array([x1,y1,z1])-O).astype(int); m[i[0]:j[0],i[1]:j[1],i[2]:j[2]]=True
from heapq import heappush,heappop
def route(D,r,s,g,tol):
    ok=D>=r; lb,_=nd.label(ok,np.ones((3,3,3))); G=np.indices(ok.shape).reshape(3,-1).T+O+.5
    f=ok.ravel(); L=lb.ravel()
    ds=np.linalg.norm(G-np.array(s),axis=1); dg=np.linalg.norm(G-np.array(g),axis=1)
    S=set(L[f&(ds<5)])&set(L[f&(dg<tol)])
    if not S: return None
    cost=np.where(ok,1+6*np.clip(r+1.5-D,0,None),np.inf)
    best=None
    for l in S:
        k=np.where(f&(L==l))[0]; si=k[ds[k].argmin()]; gi=k[dg[k].argmin()]
        idx=-np.ones(ok.size,int); kk=np.where(L==l)[0]; idx[kk]=np.arange(len(kk)); I=idx.reshape(ok.shape); cf=cost.ravel()
        import itertools; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
        R_,C_,W_=[],[],[]
        for dv in itertools.product((-1,0,1),repeat=3):
            if dv<=(0,0,0): continue
            sa=tuple(slice(max(0,-t),n-max(0,t)) for t,n in zip(dv,ok.shape)); sb=tuple(slice(max(0,t),n-max(0,-t)) for t,n in zip(dv,ok.shape))
            A_,B_=I[sa].ravel(),I[sb].ravel(); q_=(A_>=0)&(B_>=0); A_,B_=A_[q_],B_[q_]; R_.append(A_); C_.append(B_); W_.append(np.linalg.norm(dv)*(cf[kk[A_]]+cf[kk[B_]])/2)
        g_=coo_matrix((np.concatenate(W_),(np.concatenate(R_),np.concatenate(C_))),shape=(len(kk),)*2).tocsr()
        ds_,pr=dijkstra(g_,directed=False,indices=idx[si],return_predecessors=True); e=idx[gi]; c=ds_[e]; p=[]
        while e>=0: p.append(np.unravel_index(kk[e],ok.shape)); e=pr[e]
        p=p[::-1]
        if best is None or c<best[0]: best=(c,np.array(p)+O+.5)
    return best[1]
res={}
for nm,blocks in {"usb blocked":[(-38.7,-22.5,43.5,-15.1,2.5,50.1)],"usb+between S3 boards blocked":[(-38.7,-22.5,43.5,-15.1,2.5,50.1),(-51,.5,34.5,-2.9,74.5,48.5)],"+S3 plugs blocked":[(-38.7,-22.5,43.5,-15.1,2.5,50.1),(-51,.5,34.5,-2.9,74.5,48.5),(-49,10.5,46.5,-41.5,64.5,62.8),(-12,10.5,46.5,-4.5,64.5,62.8)]}.items():
    m=base.copy()
    for k in blocks: bx(m,*k)
    D=nd.distance_transform_edt(np.pad(~m,1))[1:-1,1:-1,1:-1]-.5
    for goal,g,t in (("Rail",(-37,98,45),9),("S3 pins",(-45,30,60),9)):
        for w in (6,5,4,3,2.5):
            p=route(D,w/2,(-28,-3,40),g,t)
            if p is not None: break
        if p is None: print(nm,goal,"NO WAY at 2.5"); continue
        ln=np.linalg.norm(np.diff(p,axis=0),axis=1).sum(); print(nm,"|",goal,"| widest",w,"| long %.0f"%ln,"|",[tuple(x) for x in p[::max(1,len(p)//9)]]); res[nm+">"+goal]=[w,p.tolist()]
json.dump(res,open("../pod/routes_rl.json","w"))
