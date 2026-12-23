"""A17 on A16: full 82.5 mm I2C rail, uncut, rear end under the S3; BNO 5 mm higher and 2 mm inboard, its inserts sunk below the board seat with thicker walls. S3 raised 1.5 mm (UP). Env: BASE (A14 Sponson_L brep), M (A16 FCStd), OUT."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
OUT=os.environ["OUT"]+"/"; say=lambda *a: print("GG",*a,flush=True); t0=time.time()
fz=lambda l: l[0].fuse(l[1:]).removeSplitter(); N={}
def m2(tag,x,y,top,seat,L=5,deep=.2):
    N["S_"+tag]=cyl(1,L,(x,y,seat+.4-L)).fuse([cyl(3,.4,(x,y,seat)),cyl(1.9,1.5,(x,y,seat+.4))]).removeSplitter()
    N["I_"+tag]=cyl(1.4,3,(x,y,top-3-deep)).cut(cyl(1,9,(x,y,top-6)))
FL=22.4
# ---- rail, uncut. Rows assumed: 5 groups of 5 at 2.54, group pitch 15.24, centred
RX0,RW,RH,RL,RY=-37.5,9.5,9.25,82.5,55.2; RX1=RX0+RW; RT=FL+RH; PT=RT-.15; XC=RX0+RW/2
rows=[RY+(RL-71.12)/2+g*15.24+i*2.54 for g in range(5) for i in range(5)]; free=[y for y in rows if y-1.27>=74.5+.2]
N["Bus_Rail"]=box(RX0,RY,FL,RX1,RY+RL,RT).cut([box(XC+s*1.27-.45,y-.45,RT-6,XC+s*1.27+.45,y+.45,RT+1) for y in rows for s in(-1,1)])
N["Bus_Plug_Room"]=box(XC-2.54,free[0]-1.27,RT,XC+2.54,free[-1]+1.27,FL+21.45); say("rows in front of the S3",len(free),"under the open main lid (y < 108)",sum(y+1.27<108 for y in free),[round(y,1) for y in free])
RC=[(RX0-2.2,84.0),(RX1+2.2,118.0)]; a=[]
for i,(x,y) in enumerate(RC):
    s=-1 if i==0 else 1; xi=RX0-.25 if i==0 else RX1+.25
    a.append(box(min(xi,x+s*2.9),y-3.4,FL-.4,max(xi,x+s*2.9),y+3.4,PT)); m2("Bus_rail_%d"%(i+1),x,y,PT,RT)
for y in (60.0,118.0): a.append(box(RX0-1.85,y-2,FL-.4,RX0-.25,y+2,FL+4))
for y in (60.0,): a.append(box(RX1+.25,y-2,FL-.4,RX1+1.85,y+2,FL+4))
a.append(box(RX0+1,RY-1.85,FL-.4,RX1-1,RY-.25,FL+4))
# ---- BNO, as A15 but higher and 2 mm inboard
UP=1.5; BX,BY,ZB=-24.0,78.8,50.0; turn=lambda q: q.transformed(A.Placement(V(0,0,0),A.Rotation(V(0,0,1),180),V(BX+7.5,BY+13,0)).toMatrix(),True); BT=ZB+1.5; BP=BT-.2;          # board measured by Jim: 1.5 at the corners, 2.7 over the chip. Posts end 0.2 under the board top so the washers grip it
YA,YB_=77.0,106.35; XM=BX+5.6
blk=box(BX-.6,72.8,FL-.4,BX+11.4,108.6,ZB)
ends=[box(BX-.6,72.8,ZB-.1,BX+11.4,BY-.25,BP),box(BX-.6,BY+26.25,ZB-.1,BX+11.4,108.6,BP),box(BX-.6-1.2,BY+3,FL-.4,BX-.25,BY+23,BP)]
a.append(turn(fz([blk]+ends)))
N["IMU_Board"]=Part.makeCompound([box(BX,BY,ZB,BX+15,BY+26,BT),box(BX+5,BY+9,BT,BX+10,BY+14,BT+1.2),box(BX+12.35,BY+.3,ZB-2.5,BX+14.85,BY+25.7,ZB)]+[box(BX+13.28,BY+1.57+i*2.54-.32,ZB-8.5,BX+13.92,BY+1.57+i*2.54+.32,ZB-2.5) for i in range(10)])
N["IMU_Plug_Room"]=box(BX+12.33,BY+.3,ZB-16.6,BX+14.87,BY+25.7,ZB-2.55)
for i,y in enumerate((YA,YB_)): m2("IMU_%d"%(i+1),XM,y,BP,BT,5,1.8)
c=[turn(box(BX+1.5,BY+4,ZB-1.0,BX+12,BY+22,ZB+1))]+[box(RX0-.25,RY+RL-6,FL,RX1+.25,RY+RL+.9,RT+1)]+[cyl(1.4,4.6,(x,y,PT-4.6)) for x,y in RC]+[turn(cyl(1.4,4.9,(XM,y,BP-4.9))) for y in (YA,YB_)]
for n in [k for k in N if "IMU" in k]: N[n]=turn(N[n])
S0=Part.Shape(); S0.importBrep(os.environ["BASE"]); g0=lambda n: d.getObject(n).Shape.copy(); d=A.openDocument(os.environ["M"]); PS=[(-47.0,5.5),(-47.0,69.5),(-6.8,5.5),(-6.8,69.5)]
a+=[cyl(4.5,34.5-26,(x,y,26)) for x,y in PS]; c+=[box(-38.8,-21.6,48.5,-15.0,-14.4,50.4),box(-45.2,74.2,22.4,-44.2,76.3,33),box(-13.6,72.4,22.4,-12.6,74.99,33)]+[cyl(2.3,6.5,(x,y,34.5-6.5)) for x,y in PS]
for o in d.Objects:
    if o.TypeId=="Part::Feature" and o.Name.startswith(("S3","S_S3_board","I_S3_board","USB_Plug_Room")): N[o.Name]=g0(o.Name).translated(V(0,0,UP))
S=S0.fuse(a).removeSplitter().cut(c).removeSplitter(); N["Sponson_L"]=S
say("sponson",S.isValid(),len(S.Solids),"volume",round(S0.Volume),"->",round(S.Volume),"%.0fs"%(time.time()-t0))
for n in N:
    s=N[n]; m=s.Placement.toMatrix(); s=s.copy(); s.Placement=A.Placement(); N[n]=s=s.transformed(m,True); s.exportBrep(OUT+n+".brep")
if os.environ.get("CHECK","1")=="0": say("parts written"); os._exit(0)
# ---- checks against the A16 master
F=allobjs(d); F={k:s for k,s in F.items() if not k.startswith("Run_") and not s.isNull() and k not in N}; F.update(N); ROOM=("Bus_Plug_Room","IMU_Plug_Room","USB_Plug_Room","Pi_Plug_Room","S3_Plugs")
say("overlaps"); k=0
PART=os.environ.get("PART","")          # 1 = overlaps, 2 = gaps, access and inserts, empty = both
for a_ in (N if PART!="2" else []):
    for b in F:
        if a_==b or (b in N and b<a_) or a_ in ROOM or b in ROOM: continue
        if not N[a_].BoundBox.intersect(F[b].BoundBox): continue
        v=vol(N[a_],F[b]); k+=1; ins=a_[:2]=="I_" or b[:2]=="I_"
        if v<0 or v>(2.8 if ins else .1): say("  OVERLAP",a_,b,round(v,2))
say("pairs checked",k)
if PART=="1": say("done %.0fs"%(time.time()-t0)); os._exit(0)
g=lambda p,q: round(F[p].distToShape(F[q])[0],2)
say("USB plug room in the sponson, mm3",round(vol(N["USB_Plug_Room"],S),2),"| S3 plug space into the lid, mm3",round(vol(N["S3_Plugs"],F["Main_Lid_L"]),1),"of",round(N["S3_Plugs"].Volume)); say("rail to S3 board",g("Bus_Rail","S3"),"| rail plugs to S3",g("Bus_Plug_Room","S3"),"| BNO plugs to rail",g("IMU_Plug_Room","Bus_Rail"),"| BNO plugs to rail plugs",g("IMU_Plug_Room","Bus_Plug_Room"),"| BNO to lid",g("IMU_Board","Main_Lid_L"),"| BNO screws to lid",g("S_IMU_1","Main_Lid_L"),g("S_IMU_2","Main_Lid_L"),"| rail to front pod",g("Bus_Rail","Pod_Front_L"),g("Bus_Rail","ToF_Front_L"))
def hits(q,ex): return [(n,round(vol(q,s),2)) for n,s in F.items() if n not in ex and not any(n.startswith(e) for e in ex) and n not in ROOM and vol(q,s)>.1]
L=("Main_Lid_L","S_Main_lid_L","I_Main_lid_L","Sponson_L_Mount","A7_")
for n in ("S_Bus_rail_1","S_Bus_rail_2","S_IMU_1","S_IMU_2"):
    b=N[n].BoundBox; r=[l for l in (20,30,40,50,60,80) if not hits(cyl(1.6,l,(b.Center.x,b.Center.y,b.ZMax+.05)),L)]; say("driver on",n,"longest that fits, mm:",max(r) if r else "NONE")
S3=("S3","S_S3"); say("rail out with the S3 off:",[(z,h) for z in (.5,3,8,15) for h in hits(N["Bus_Rail"].translated(V(0,0,z)),L+S3+("Bus_","S_Bus"))] or "free")
say("rail out past nose lid, S3 off:",[(w,h) for w in ((0,-20,15),(0,-40,20),(0,-40,45)) for h in hits(N["Bus_Rail"].translated(V(*w)),L+S3+("Bus_","S_Bus","S_IMU","IMU"))] or "free")
say("S3 up:",[(z,h) for z in (1,5,12,40) for h in hits(F["S3"].translated(V(0,0,z)),L+S3+("USB",))] or "free"); say("BNO up:",[(z,h) for z in (.5,3,10,30) for h in hits(N["IMU_Board"].translated(V(0,0,z)),L+("IMU","S_IMU"))] or "free")
for n in [k for k in N if k.startswith(("I_Bus","I_IMU"))]:
    b=N[n].BoundBox; c0=(b.Center.x,b.Center.y,b.ZMin); r=[]
    for w in (.4,.8,1.2): q=cyl(1.4+w,2.8,(c0[0],c0[1],c0[2]+.1)).cut(cyl(1.42,9,(c0[0],c0[1],c0[2]-3))); r.append("%d%%"%(100*vol(q,S)/q.Volume))
    say(n,"wall .4/.8/1.2",*r,"| iron 7 mm, lids, driver and S3 off:",hits(cyl(3.5,50,(c0[0],c0[1],b.ZMax+2.5)),L+S3+("S_","I_","Nose_Lid_L","Cradle_L","Driver_L","Heatsink_L","IMU","Bus_")) or "clear")
say("done %.0fs"%(time.time()-t0))
