import numpy as np,json
from scipy import ndimage as nd
q=np.load("room.npz"); lab=q["lab"]; D=q["D"]; names=json.load(open("names.json")); o=np.array([-64.,-30,-34]); free=lab==0
def slab(ax,a,b,lim,tag,minA=20):
    i0,i1=int(a-o[ax]),int(b-o[ax]); s=[slice(None)]*3; s[ax]=slice(i0,i1); f=free[tuple(s)].all(ax); oth=[k for k in range(3) if k!=ax]
    m=np.zeros_like(f); (u0,u1),(v0,v1)=lim; m[int(u0-o[oth[0]]):int(u1-o[oth[0]]),int(v0-o[oth[1]]):int(v1-o[oth[1]])]=1; l,n=nd.label(f&m)
    print("==",tag)
    for k in range(1,n+1):
        g=np.argwhere(l==k)
        if len(g)<minA: continue
        e=nd.distance_transform_edt(np.pad(l==k,1)).max()*2-1; lo=g.min(0)+[o[oth[0]],o[oth[1]]]; hi=g.max(0)+1+[o[oth[0]],o[oth[1]]]
        print("   %s %6.0f..%-5.0f %s %6.0f..%-5.0f area %5d mm2, round bundle up to %.0f mm"%("xyz"[oth[0]],lo[0],hi[0],"xyz"[oth[1]],lo[1],hi[1],len(g),e))
slab(0,-2,12,((-12,151),(20,64)),"straight through left side, sponson wall + spine wall (x -2..12)")
slab(0,67,81,((-12,151),(20,64)),"straight through right side (x 67..81)")
slab(2,-1,4,((-1,80),(-12,151)),"through the deck level (z -1..4)")
slab(2,1,23,((-1,80),(-12,151)),"deck level up past the battery holder (z 1..23)")
slab(2,18,24,((-58,-52),(100,140)),"left encoder slot into sponson (z 18..24)",4)
slab(2,18,24,((131,138),(0,42)),"right encoder slot into sponson (z 18..24)",4)
