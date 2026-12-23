import numpy as np,json,re
from scipy import ndimage as nd
q=np.load("room.npz"); lab=q["lab"].copy(); out=q["out"]; names=json.load(open("names.json")); o=np.array([-64.,-30,-34]); I=lambda a,b,c:(int(a-o[0]),int(b-o[1]),int(c-o[2]))
def pic(tag,yy):
    print(tag); ch={0:"."}
    for z in range(12,-12,-1):
        r=""
        for x in range(2,78,1):
            n=names[lab[I(x,yy,z)]]; r+={"free":".","Rear_Panel":"P","Spine":"S","Deck":"D","R9_P01":"C","R9_P06":"c","Switch":"w","Antenna":"a"}.get(n,"o")
        print("%4d "%z,r)
pic("section y=-5",-5); pic("section y=-1",-1); pic("section y=3",3)
print("in rear panel floor area, parts:",{names[k]:int((lab[I(17,-11,-1)[0]:I(59,0,0)[0],I(17,-11,-1)[1]:I(17,1,0)[1],I(0,0,-2)[2]:I(0,0,2)[2]]==k).sum()) for k in np.unique(lab[I(17,-11,-1)[0]:I(59,0,0)[0],I(17,-11,-1)[1]:I(17,1,0)[1],I(0,0,-2)[2]:I(0,0,2)[2]])})
rp=names.index("Rear_Panel")
a=I(20,-10,-2); b=I(57,1,2); s=lab[a[0]:b[0],a[1]:b[1],a[2]:b[2]]; s[s==rp]=0
D=nd.distance_transform_edt(np.pad(~((lab>0)|out),1))[1:-1,1:-1,1:-1]-.5; np.savez_compressed("room_notch.npz",lab=lab,D=D.astype("f4"),out=out)
