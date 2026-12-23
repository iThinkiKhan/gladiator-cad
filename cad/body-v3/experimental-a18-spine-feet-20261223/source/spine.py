"""A18 spine on the A17 master. Right rear foot 2.6 mm further forward (Y 12), left rear foot (cassette bolt A) with 1.5 mm of
front-to-back slot and room for a 9 mm M3 washer, the two M2 deck screws in short sideways slots under 6 mm washers.
The 14.0 mm boss stays: the printed 14.0 peg was the best fit in the real deck hole (measurements/printer-calibration.md).
Corners come from the A1 recipe, which matches the master there. Env: M = A17 FCStd, OUT = scratch folder."""
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.dont_write_bytecode=True
from lib10 import *
t0=time.time(); say=lambda *a: print("GG",*a,flush=True); OUT=os.environ["OUT"]+"/"
A1=H+"/../../archive/experimental-a1-a13-20261221/experimental-a1-20261220/source"; sys.path.insert(0,A1)
S0=A.openDocument(os.environ["M"]).Spine.Shape.copy()
src=open(A1+"/body.py").read()
for a,b in (("box(2, 109, 2, 77, 117, 9)","box(2, 109, 2, 77, 117, 8.7)"),("(69.4, 9.4, 1.2)","(69.4, 12, 1.2)")): assert src.count(a)==1; src=src.replace(a,b)
g={"__name__":"a1body"}; exec(compile(src,"body","exec"),g); R=g["spine"]()
def rr(x0,x1,y0,y1,r,z0,z1):          # rounded rectangle: every place a round r can sit with its centre in x0..x1, y0..y1
    q=[cyl(r,z1-z0,(x,y,z0)) for x in (x0,x1) for y in sorted({y0,y1})]+[box(x0,y0-r,z0,x1,y1+r,z1)]+([box(x0-r,y0,z0,x1+r,y1,z1)] if y1>y0 else [])
    return q[0].fuse(q[1:]).removeSplitter()
mir=lambda q:q.mirror(V(39.5,0,0),V(1,0,0))
# ---- right rear: take the corner below the top beam from the new recipe; in the beam, fill the old driver notch and cut the new one
z=box(59.5,-1,-1,80,19,44); beam=box(64,.0,44,75,9,64.5)
S=S0.cut(z).fuse(R.common(z)).removeSplitter()
S=S.fuse(box(64.2,5,44,74.6,9,64.5)).removeSplitter().cut(rr(68.2,70.6,12,12,3.8,8,88)).removeSplitter()
# ---- left rear, cassette bolt A: bolt centre anywhere in X 9.1-12.1, Y 8.4-10.5
X0,X1,Y0,Y1=9.4,11.8,8.7,10.2; W,P=4.7,6.0; e=X1+P
foot=lambda z0,z1: rr(X0,X1,Y0,Y1,P,z0,z1).common(box(8,-1,z0,30,20,z1))
face=Part.Face(Part.makePolygon([V(8,0,7.9),V(e,0,7.9),V(9,0,7.9+e-9),V(8,0,7.9+e-9),V(8,0,7.9)]))
S=S.fuse([foot(2,8),face.extrude(V(0,19,0)).common(foot(4,24))]).removeSplitter()
S=S.cut([rr(X0,X1,Y0,Y1,1.8,-1,13),rr(X0,X1,Y0,Y1,3.8,8,88),rr(X0,X1,Y0,Y1,W,8,11.5),rr(X0,X1,Y0,Y1,W,8,24).common(box(8.2,-1,8,30,20,24)),box(X0-W+.2,Y0-1.8,7.75,X1+W-.2,Y1+1.8,8.1)]).removeSplitter()
# ---- M2 beside the mast: screw centre anywhere in X 16.9-19.9 (mirrored right), Y 110.6-112.0; washer seat Z 5.3
YM,XA,XB,ZS=111.3,17.6,19.2,5.3
S=S.fuse([f(box(8.5,105.4,2,26,109.5,8.7)) for f in (lambda q:q,mir)]).removeSplitter()
c=[rr(XA,XB,YM,YM,1.7,0,12),rr(XA,XB,YM,YM,3.8,ZS,22),box(XA-3.7,YM-1.7,ZS-.25,XB+3.7,YM+1.7,ZS+.1),rr(XA,XB,YM,YM,3.4,55,70)]
S=S.cut(c+[mir(q) for q in c]).removeSplitter()
S=S.cut(box(29.3,102.8,5.4,49.7,123.2,8.7).common(cyl(10.2,3.3,(39.5,113,5.4)))).removeSplitter()
say("spine valid",S.isValid(),"solids",len(S.Solids),"volume %.0f -> %.0f"%(S0.Volume,S.Volume),S.BoundBox)
ad,rm=S.cut(S0),S0.cut(S); say("added %.0f removed %.0f balance %.2f"%(ad.Volume,rm.Volume,S0.Volume+ad.Volume-rm.Volume-S.Volume))
zones=[box(1,0,0,19,17,65),box(59.5,0,0,78,18,65),box(8,105,0,27,117,65),box(52,105,0,71,117,65)]
say("change outside the four spots, mm3",round(ad.cut(zones).Volume+rm.cut(zones).Volume,3))
N={"Spine":S}
def washer(r,t,ri,x,y,z): return cyl(r,t,(x,y,z)).cut(cyl(ri,t+2,(x,y,z-1)))
N["W_Spine_bolt_A"]=washer(4.5,.8,1.6,10.6,8.7,8)
for n,x,y in (("W_Spine_rear_right",69.4,12),("W_Spine_front_left",11.9,127),("W_Spine_front_right",68.1,127)): N[n]=washer(3.5,.5,1.6,x,y,8)
for n,x in (("W_Spine_M2_left",17.8),("W_Spine_M2_right",61.2)): N[n]=washer(3,.4,1.1,x,111,ZS)
for n,s in N.items(): s.exportBrep(OUT+n+".brep")
say("done %.0fs"%(time.time()-t0))
