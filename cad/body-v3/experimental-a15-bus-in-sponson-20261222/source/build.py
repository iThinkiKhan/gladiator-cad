"""A15 on A14: I2C data rail (SDA, SCL only) and flat BNO in the left sponson, breadboard fixings off the rear panel.
Env: BR (breps of the A14 master), OUT, EXT (rear panel depth beyond the A10 panel, A14 = 10)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
import json
OUT=os.environ["OUT"]+"/"; BR=os.environ["BR"]+"/"; EXT=float(os.environ.get("EXT","10"))
def g(n): s=Part.Shape(); s.importBrep(BR+n+".brep"); return s
say=lambda *a: print("GG",*a,flush=True)
fz=lambda l: l[0].fuse(l[1:]).removeSplitter()
def prism(p,v): return Part.Face(Part.makePolygon([V(*q) for q in p]+[V(*p[0])])).extrude(V(*v))
ycyl=lambda r,x,y0,y1,z: cyl(r,y1-y0,(x,y0,z),(0,1,0))
N={}
def m2(tag,x,y,top,seat,L=5):            # M2 x L pan head + 6 mm washer on a seat, 3 mm insert 0.2 under the post top
    N["S_"+tag]=cyl(1,L,(x,y,seat+.4-L)).fuse([cyl(3,.4,(x,y,seat)),cyl(1.9,1.5,(x,y,seat+.4))]).removeSplitter()
    N["I_"+tag]=cyl(1.4,3,(x,y,top-3.2)).cut(cyl(1,9,(x,y,top-6)))
FL=22.4
# ---- rail: 9.5 x 9.25, cut to about 41 mm. Lines run front to back
RX0,RW,RH,RL,RY=-42.0,9.5,9.25,41.0,77.0; RX1=RX0+RW; RT=FL+RH
PT=RT-.15                                # post tops 0.15 under the rail top, so the washers bite
RC=[(RX0-2.2,84.0),(RX1+2.2,106.5)]
holes=[box(RX0+RW/2+s*1.27-.45,RY+3+i*2.54+(i//5)*2.54-.45,RT-6,RX0+RW/2+s*1.27+.45,RY+3+i*2.54+(i//5)*2.54+.45,RT+1) for i in range(12) for s in(-1,1)]
N["Bus_Rail"]=box(RX0,RY,FL,RX1,RY+RL,RT).cut(holes)
N["Bus_Plug_Room"]=box(RX0+RW/2-2.54,RY+1.7,RT,RX0+RW/2+2.54,RY+39.5,FL+21.45)
a=[]
for i,(x,y) in enumerate(RC):
    s=-1 if i==0 else 1; xi=RX0-.25 if i==0 else RX1+.25
    a.append(box(min(xi,x+s*2.9),y-3.4,FL-.4,max(xi,x+s*2.9),y+3.4,PT)); m2("Bus_rail_%d"%(i+1),x,y,PT,RT)
for y in (80.0,113.0): a+=[box(RX0-1.85,y-2,FL-.4,RX0-.25,y+2,FL+4)] if y>100 else [box(RX1+.25,y-2,FL-.4,RX1+1.85,y+2,FL+4)]
a.append(box(RX0+1,RY-1.85,FL-.4,RX1-1,RY-.25,FL+4))                 # rear stop; front end open, so the cut length may vary
# ---- BNO flat, chip up, header to the robot LEFT as on the robot now (Jim, 2026-12-22). Drawn header right, then turned 180 about the board centre
BX,BY,ZB=-26.0,78.8,45.0; turn=lambda q: q.transformed(A.Placement(V(0,0,0),A.Rotation(V(0,0,1),180),V(BX+7.5,BY+13,0)).toMatrix(),True); BT=ZB+1.6; YA,YB_=77.0,106.6; XM=BX+5.6
blk=box(BX-.6,75.2,FL-.4,BX+11.4,108.4,ZB)
ends=[box(BX-.6,75.2,ZB-.1,BX+11.4,BY-.25,BT-.1),box(BX-.6,BY+26.25,ZB-.1,BX+11.4,108.4,BT-.1),box(BX-.6-1.2,BY+3,FL-.4,BX-.25,BY+23,BT-.1)]
a.append(turn(fz([blk]+ends)))
N["IMU_Board"]=Part.makeCompound([box(BX,BY,ZB,BX+15,BY+26,BT),box(BX+5,BY+9,BT,BX+10,BY+14,BT+1.2),box(BX+12.35,BY+.3,ZB-2.5,BX+14.85,BY+25.7,ZB)]+[box(BX+13.28,BY+1.57+i*2.54-.32,ZB-8.5,BX+13.92,BY+1.57+i*2.54+.32,ZB-2.5) for i in range(10)])
N["IMU_Plug_Room"]=box(BX+12.33,BY+.3,FL+.1,BX+14.87,BY+25.7,ZB-2.55)    # 14 mm housing plus the wire bend to the floor
for i,y in enumerate((YA,YB_)): m2("IMU_%d"%(i+1),XM,y,BT-.1,BT)
c=[turn(box(BX+1.5,BY+4,ZB-1.0,BX+12,BY+22,ZB+1))]                          # relief: board rests on its ends only
c+=[cyl(1.4,4.6,(x,y,PT-4.6)) for x,y in RC]+[turn(cyl(1.4,4.9,(XM,y,BT-.1-4.9))) for y in (YA,YB_)]
for n in [k for k in N if "IMU" in k]: N[n]=turn(N[n])
S0=g("Sponson_L"); S=S0.fuse(a).removeSplitter().cut(c).removeSplitter(); N["Sponson_L"]=S; say("sponson volume",round(S0.Volume),"->",round(S.Volume))
# ---- rear panel, same recipe as A13 + A14 edges, no breadboard, EXT instead of 10 mm
YO=-2.4-EXT; YB=YO+2.0; YR=-.05; Z0,Z1=-1.0,49.5; DY=-EXT; SH=10-EXT
SW=(65.5,32.0); ANT=(11.0,36.0); TOPS=((25.0,51.6),(54.0,51.6)); LOW=((5.5,14),(73.5,14))
p=box(2.4,YO,Z0,76.6,YR,Z1); p=p.makeChamfer(1.9,[q for q in p.Edges if abs(q.BoundBox.YMin-YO)<1e-6 and abs(q.BoundBox.YMax-YO)<1e-6]).cut([box(17,YB,.75,58.5,1,47.5),box(4.4,YB,2.3,74.6,1,47.5),box(0,-20,-3,17,1,.3),box(58.5,-20,-3,80,1,.3)])
a=[box(x-3.6 if x>40 else 2.4,YB-.5,z-4,x+3.1 if x>40 else x+3.6,YR,z+4) for x,z in LOW]+[box(SW[0]-5.6,YB-.5,SW[1]-13,SW[0]+5.6,6+DY,SW[1]+13)]
for x,z in TOPS:
    t=z+3.2; q=box(x-3.6,YO+1.6,Z1-1,x+3.6,YR,t); y1=YR-2.4
    a.append(q.cut(prism([(0,YO-1,Z1),(0,y1-(t-Z1),Z1),(0,y1,t),(0,y1,t+1),(0,YO-1,t+1)],(90,0,0))))
a.append(box(2.4,YO,1,76.6,YO+1.9,Z1).cut(box(4.3,YO-1,-2,74.7,YO+3,Z1-1.9)))
p=fz([p]+a); Y=YO; e=.5; SEAM,OUTER=.8,1.6
c=[box(SW[0]-3.6,-.4+DY,SW[1]-6.6,SW[0]+3.6,1,SW[1]+6.6),box(SW[0]-2.4,YO-1,SW[1]-3.5,SW[0]+2.4,YB+1,SW[1]+3.5)]
c+=[ycyl(1.4,SW[0],1.4+DY,6.2+DY,SW[1]+q) for q in(-9.8,9.8)]+[ycyl(3.375,ANT[0],YO-1,YB+1,ANT[1])]
for x,z in LOW: c+=[ycyl(1.3,x,YO-1,1,z),ycyl(2.3,x,YO-1,-1.2,z)]
for x,z in TOPS: c+=[ycyl(1.3,x,YO-1,1,z),ycyl(2.3,x,YO-3,YR-2.4,z)]
c+=[prism([(2.4-e,Y-e,-3),(2.4+SEAM+e,Y-e,-3),(2.4-e,Y+SEAM+e,-3)],(0,0,60)),prism([(76.6+e,Y-e,-3),(76.6-SEAM-e,Y-e,-3),(76.6+e,Y+SEAM+e,-3)],(0,0,60)),prism([(0,Y-e,Z1+e),(0,Y+OUTER+e,Z1+e),(0,Y-e,Z1-OUTER-e)],(80,0,0))]
N["Rear_Panel"]=p.cut(c).removeSplitter()
for n in ("Switch","Switch_Keeper","Antenna","S_Switch_keeper_56p5_8_7p7_C","S_Switch_keeper_56p5_8_27p3_C","I_Switch_keeper_56p5_8_7p7_C","I_Switch_keeper_56p5_8_27p3_C"): N[n]=g(n).translated(V(0,SH,0))
for n,s in N.items():
    m=s.Placement.toMatrix(); s=s.copy(); s.Placement=A.Placement(); s=s.transformed(m,True); s.exportBrep(OUT+n+".brep"); b=s.BoundBox
    bad=not s.isValid() or (n in("Sponson_L","Rear_Panel") and len(s.Solids)!=1)
    if bad or n[:2] not in("S_","I_"): say("%-14s valid %s solids %d x %.1f:%.1f y %.1f:%.1f z %.1f:%.1f %.1f cm3"%(n,s.isValid(),len(s.Solids),b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax,s.Volume/1000),"<<<<" if bad else "")
json.dump({"new":list(N),"remove":["Breadboard","Plug_Room","S_Breadboard_1","S_Breadboard_2","I_Breadboard_1","I_Breadboard_2"]},open(OUT+"parts_a15.json","w"))
