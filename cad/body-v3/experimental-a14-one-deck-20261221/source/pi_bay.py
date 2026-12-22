"""Pi Zero 2 W bay in the right sponson: real board model, lift-out tray, hook and two posts. Run after build.py (STAGE=end), before assemble.py.
Env: OUT (parts folder), PI = brep of the Pi Zero 2 W STEP (AndrewK0val/CAD-Models on GitHub, "free to use and modify"; matches Raspberry Pi drawing RP-008358)."""
import sys, os, json, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
OUT=os.environ["OUT"]+"/"
def rd(p): s=Part.Shape(); s.importBrep(p); return s
fz=lambda l: l[0].fuse(l[1:]).removeSplitter()
def prism(p,v): return Part.Face(Part.makePolygon([V(*q) for q in p]+[V(*p[0])])).extrude(V(*v))
base=OUT+"base_Sponson_R.brep"
if not os.path.exists(base): shutil.copy(OUT+"Sponson_R.brep",base)      # sponson from build.py, before this step
S=rd(base); N={}
XC,YC,ZT=117.5,37.5,42.0                 # board center, top face of the board
P0,P1=35.0,37.4; SO=3.0                  # tray plate, standoff height (board underside 40.4)
M=A.Matrix(0,0,-1,XC, -1,0,0,YC, 0,1,0,ZT-.8, 0,0,0,1)      # STEP: x length, y up, z towards the ports
W=lambda x,z: (XC-z,YC-x)                # STEP plan position to robot X, Y
raw=[q.transformGeometry(M) if False else q.transformed(M) for q in rd(os.environ["PI"]).Solids]
raw.sort(key=lambda q:-q.BoundBox.DiagonalLength); board=raw[0]; rest=[q for q in raw[1:] if q.Volume>.35]
metal=[q for q in rest if q.BoundBox.ZLength>1.95 or (q.BoundBox.ZMax>ZT+1.4 and q.Volume>30)]; chips=[q for q in rest if not any(q is m for m in metal)]
hx,hy=W(0,-11.5); pins=[box(hx+sx*1.27-.32,hy+(i-9.5)*2.54-.32,ZT-3,hx+sx*1.27+.32,hy+(i-9.5)*2.54+.32,ZT+8.5) for i in range(20) for sx in (-1,1)]
head=box(hx-2.54,hy-25.4,ZT,hx+2.54,hy+25.4,ZT+2.54)
sx0,sy0=W(-34.9,3.6); card=box(sx0,W(-20.5,0)[1],ZT+.45,sx0+11,sy0,ZT+1.2)
N["Pi_Zero_2_W"]=board.cut([box(p.BoundBox.XMin-.05,p.BoundBox.YMin-.05,30,p.BoundBox.XMax+.05,p.BoundBox.YMax+.05,50) for p in pins])
N["Pi_Chips"]=Part.makeCompound(chips+[head]); N["Pi_Connectors"]=Part.makeCompound(metal+pins); N["Pi_SD_Card"]=card
# pins 2 4 6 8 10 = 5V 5V GND TXD RXD, outer row at the microSD end: one 1 x 5 plug carries power and serial
px,py=W(-24.13,-12.77); N["Pi_Plug_5pin"]=box(px-1.27,py-4*2.54-1.27,ZT+2.6,px+1.27,py+1.27,ZT+2.6+14)
# room, not parts: two straight plugs (body 20 long), a 10 mm heatsink, a pHAT
ux=XC-15.6
N["Pi_Plug_Room"]=Part.makeCompound([box(ux-20,W(x,0)[1]-w/2,ZT+1.7-h/2,ux,W(x,0)[1]+w/2,ZT+1.7+h/2) for x,w,h in ((-20.1,14.5,9),(8.9,11,7.5),(21.5,11,7.5))]+[box(*W(2.5,9)[:1],W(2.5,0)[1],ZT+1.05,W(0,-7)[0],W(-13.5,0)[1],ZT+11.05)])
# tray
H=[W(x,z) for x in (-29,29) for z in (-11.5,11.5)]; F=[(104.5,77.5),(123.0,77.5)]; X0,X1,Y0,Y1=101.5,132.2,4.0,83.0
t=prism([(X0,Y0,P0),(X0,Y1,P0),(X0,Y1,P1),(X0,Y0+2.4,P1)],(X1-X0,0,0))
t=fz([t]+[cyl(3.0,SO+.4,(x,y,P1-.4)) for x,y in H])
e=[k for k in t.Edges if abs(k.tangentAt(k.FirstParameter).z)>.99 and k.BoundBox.YMin>Y1-.1 and k.BoundBox.ZLength<3]; t=t.makeFillet(4,e)
t=t.cut([cyl(1.4,4.2,(x,y,P1+SO-4.2)) for x,y in H]+[cyl(1.8,9,(x,y,30)) for x,y in F])
win=[box(112.0,19,30,123.5,36,45),box(112.0,41,30,123.5,58,45)]; win=[w.makeFillet(3,[k for k in w.Edges if abs(k.tangentAt(k.FirstParameter).z)>.99]) for w in win]
ties=[box(x-1.7,y,30,x+1.7,y+1.6,45) for x,y in ((113.7,79.6),(113.7,74.4),(129.2,77.6),(129.2,73.6))]+[box(x,y-1.7,30,x+1.6,y+1.7,45) for x,y in ((102.9,30),(107.3,30))]
t=t.cut(win+ties).removeSplitter(); N["Pi_Tray"]=t
# sponson: old power board posts out, new hook and two posts in
v0=S.Volume; old=[box(82.5,63.5,22.4,96,75,43.2),box(82.5,75,28.05,96,76,43.2),box(89.6,75,22.4,96,76,28.1),box(119.5,63.5,22.4,132.45,75,43.2),box(119.5,75,28.05,132.45,76,43.2),box(119.5,75,22.4,128.4,76,28.1),box(82.5,119.5,22.4,96,137,43.2),box(119.5,119.5,22.4,132.45,137,43.2)]   # floor tie anchors at Y 75-81 stay
gone=S.common(old[0].fuse(old[1:])); print("GG old posts",round(gone.Volume),[(round(q.Volume),[round(k,1) for k in (q.BoundBox.XMin,q.BoundBox.XMax,q.BoundBox.YMin,q.BoundBox.YMax,q.BoundBox.ZMin,q.BoundBox.ZMax)]) for q in gone.Solids])
S=S.cut(old).removeSplitter(); print("GG after old posts",round(v0-S.Volume),len(S.Solids),S.isValid())
g=.2*2**.5                               # 0.2 mm gap on the 45 degree hook face
hook=prism([(112,0.4,22.0),(112,Y0+5.0,22.0),(112,Y0+5.0,P0-.0),(112,Y0-g,P0),(112,Y0-g+3.6,P0+3.6),(112,0.4,P0+3.6)],(11,0,0))
post=[cyl(4.5,P0-22.0,(x,y,22.0)) for x,y in F]
S=S.fuse([hook]+post).removeSplitter().cut([cyl(2.3,6.5,(x,y,P0-6.5)) for x,y in F]).removeSplitter(); N["Sponson_R"]=S
for i,(x,y) in enumerate(F):
    N["I_Pi_tray_%d"%(i+1)]=cyl(2.25,5,(x,y,P0-5.2)).cut(cyl(1.5,9,(x,y,P0-7))); N["S_Pi_tray_%d"%(i+1)]=cyl(1.5,6,(x,y,P1-6)).fuse(cyl(2.75,2,(x,y,P1))).removeSplitter()
for i,(x,y) in enumerate(H):
    N["I_Pi_board_%d"%(i+1)]=cyl(1.5,3,(x,y,P1+SO-3.2)).cut(cyl(1,9,(x,y,P1+SO-6))); N["S_Pi_board_%d"%(i+1)]=cyl(1,5,(x,y,ZT-5)).fuse(cyl(1.9,1.5,(x,y,ZT))).removeSplitter()
for n,s in N.items():
    b=s.BoundBox; print("GG %-16s %s solids %d  %.1f:%.1f %.1f:%.1f %.1f:%.1f  %.2f cm3"%(n,s.isValid(),len(s.Solids),b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax,s.Volume/1000)); s.exportBrep(OUT+n+".brep")
json.dump({"new":list(N),"remove":["Pi_Port_1","Pi_Port_2","Pi_Port_3","Pi_SD","Pi_Tray_Trial"]},open(OUT+"parts_pi.json","w"))
