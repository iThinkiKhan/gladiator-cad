"""A21 on A20: BNO stand (32) screwed beside the BNO instead of under it, so it lifts straight out with the BNO on it and the S3 tray in place. Rail lips 0.35 above the rail (was 0.15).
Env: A14 (FCStd, clean Sponson_L), M (A20 FCStd), OUT."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
OUT=os.environ["OUT"]+"/"; say=lambda *a: print("GG",*a,flush=True); t0=time.time()
FL,BT=22.4,28.4                       # tub floor, boss tops = underside of tray and stand
PT=BT+3.0; S3Z=34.5
S3P=[(-47.0,5.5),(-6.8,5.5),(-47.0,69.5),(-6.8,69.5)]; TAB=(-47.0,80.0); THRU=(-6.8,5.5)
BNO=[(-5.6,79.0),(-5.6,105.4)]; PAD=[(-17.2,78.2),(-17.2,107.6)]   # stand screws beside the board; plain rest pads under the outer edge
RX0,RX1,RY,RT=-37.5,-28.0,55.2,31.65; G=.25; LZ=RT+.35; LT=RT+1.35; LIP=1.5
f=lambda l: fuse(l)
def boss(p,dx=0): return cyl(4.5,BT-FL+.4,(p[0]+dx,p[1],FL-.4))
def bore(p,dx=0): return cyl(M3I,5.5,(p[0]+dx,p[1],BT-5.5)).fuse(cone(M3I,M3I+.4,.4,(p[0]+dx,p[1],BT-.4)))
a14=A.openDocument(os.environ["A14"],True); S0=a14.Sponson_L.Shape.copy()
d=A.openDocument(os.environ["M"],True); old=d.Sponson_L.Shape.copy(); N={}
# ---- left tub: A14 tub, A17 cuts kept, old S3 posts taken down to the boss height
c=[box(-38.8,-21.6,48.5,-15.0,-14.4,50.4),box(RX0-G,RY+82.5-6,FL,RX1+G,RY+82.5+.9,RT+1)]
c+=[box(x-4.8,y-4.8,BT,x+4.8,y+4.8,34.0 if y>60 else 33.5) .common(cyl(4.75,9,(x,y,BT-1))).common(box(-60,-30,0,-2.2,170,80)) for x,y in S3P]
c+=[box(-45.2,74.2,FL,-44.2,76.3,33),box(-13.6,72.4,FL,-12.6,76.4,33),box(-13.6,6.2,FL,-11.1,10.7,33),box(-44.75,9.0,FL,-44.25,10.7,33)]   # paper-thin leftovers of A14 posts
S=S0.cut(c); S=S.fuse([boss(p) for p in S3P+[TAB]+BNO]+[box(-6.8,y-3,FL-.4,-1.9,y+3,BT) for y in (5.5,69.5)]+[cyl(3.2,BT-FL+.4,(x,y,FL-.4)) for x,y in PAD]+[box(-5.6,y-3,FL-.4,-1.9,y+3,27.0) for x,y in BNO]).removeSplitter().cut([bore(p) for p in S3P+[TAB]+BNO]).removeSplitter()
s,loose=solid(S); say("left tub",s.isValid(),"loose bits",loose,"volume",round(old.Volume),"->",round(s.Volume)); N["Sponson_L"]=s
lo=s.cut(old); say("new outside the old tub",[ (round(q.Volume,1),[round(v,1) for v in (q.BoundBox.XMin,q.BoundBox.XMax,q.BoundBox.YMin,q.BoundBox.YMax,q.BoundBox.ZMin,q.BoundBox.ZMax)]) for q in lo.Solids if q.Volume>.5])
gone=old.cut(s); say("removed",[ (round(q.Volume),[round(v,1) for v in (q.BoundBox.XMin,q.BoundBox.XMax,q.BoundBox.YMin,q.BoundBox.YMax,q.BoundBox.ZMin,q.BoundBox.ZMax)]) for q in gone.Solids if q.Volume>.5])
# ---- S3 tray
p=[box(-49.8,1.2,BT,-2.7,74.0,PT)]+[cyl(4.5,PT-BT,(x,y,BT)) for x,y in S3P+[TAB]]+[box(-51.5,69.5,BT,-42.5,80,PT)]+[cyl(4.5,S3Z-BT,(x,y,BT)) for x,y in S3P]
p+=[box(RX0-3.5,61,BT,RX0-G,72,LT),box(RX1+G,61,BT,RX1+3.5,72,LT),box(RX0-.5,61,LZ,RX0+LIP,72,LT),box(RX1-LIP,61,LZ,RX1+.5,72,LT)]
cut_=[box(RX0-G,RY-G,BT-1,RX1+G,90,LZ),box(-41.0,10.0,BT-1,-12.7,27.0,PT+1),box(-41.0,32.0,BT-1,-12.7,48.5,PT+1)]
cut_+=[cyl(M3I,5.6,(x,y,S3Z-5.6)) for x,y in S3P if (x,y)!=THRU]+[cyl(M3C,20,(THRU[0],THRU[1],BT-1)),cyl(M3C,20,(TAB[0],TAB[1],BT-1))]
T=f(p).cut(cut_).removeSplitter(); q=T.common(box(-51.5,.9,BT,-2.8,90,40)); T,l3=solid(q); say("S3 tray",T.isValid(),"loose",l3,"cm3",round(T.Volume/1000,2)); N["S3_Tray"]=T
# ---- BNO stand
Z0,ZT=50.0,51.3
XI=-9.3                               # inner face: clears the lid mount at y 94.5..102 on the way up
b=[box(-20.4,75.0,BT,XI,110.8,Z0),box(-20.4,75.0,Z0-.1,XI,78.55,ZT),box(-20.4,105.05,Z0-.1,XI,110.8,ZT)]
b+=[box(XI-.1,84.0,BT,-7.2,93.4,Z0),box(-8.75,84.0,Z0-.1,-7.2,93.4,ZT)]                     # edge stop for the board
b+=[box(XI-.1,75.0,BT,-2.7,83.4,PT),box(XI-.1,102.6,BT,-2.7,109.4,PT)]                      # screw tabs
b+=[box(RX1+G,105.05,BT,-20.0,110.8,LT+.2),box(RX1-LIP,105.05,LZ,RX1+1,110.8,LT+.2)]
k=[box(-21,82.8,49.0,-10.5,100.8,Z0+1),box(-18.3,80.4,PT,-11.3,103.3,Z0+1)]+[cyl(M2I,4.9,(-14.6,y,ZT-4.9)) for y in (77.25,106.6)]+[cyl(M3C,9,(x,y,BT-1)) for x,y in BNO]
B,l4=solid(f(b).cut(k).removeSplitter()); say("BNO stand",B.isValid(),"loose",l4,"cm3",round(B.Volume/1000,2)); N["BNO_Stand"]=B
# ---- hardware
ins=lambda x,y,top: cyl(2.25,5,(x,y,top-5)).cut(cyl(1.5,7,(x,y,top-6)))
def scr(x,y,seat,L): return cyl(1.5,L,(x,y,seat-L)).fuse(cyl(2.8,2.0,(x,y,seat))).removeSplitter()
for i,(x,y) in enumerate(S3P):
    t=(x,y)==THRU; N["I_S3_board_%d"%(i+1)]=ins(x,y,BT if t else S3Z); N["S_S3_board_%d"%(i+1)]=scr(x,y,S3Z+1.6,12 if t else 6)
N["I_S3_tray"]=ins(*TAB,BT); N["S_S3_tray"]=scr(*TAB,PT,8)
for i,(x,y) in enumerate(BNO): N["I_BNO_stand_%d"%(i+1)]=ins(x,y,BT); N["S_BNO_stand_%d"%(i+1)]=scr(x,y,PT,8)
for n,q in N.items(): q.exportBrep(OUT+n+".brep")
import Mesh,MeshPart
def stl(n,fn,z): 
    q=N[n].copy(); b_=q.BoundBox; q.translate(V(-b_.XMin,-b_.YMin,-b_.ZMin)); m=MeshPart.meshFromShape(Shape=q,LinearDeflection=.02,AngularDeflection=.2,Relative=False); m.write(OUT+fn); say(fn,"closed",m.isSolid(),"parts",m.countComponents(),"self-cross",m.hasSelfIntersections(),"volume off %.3f%%"%(100*(m.Volume/q.Volume-1)),[round(v,1) for v in (b_.XLength,b_.YLength,b_.ZLength)])
stl("Sponson_L","02_Sponson_Left_x1.stl",0); stl("S3_Tray","31_S3_Tray_x1.stl",0); stl("BNO_Stand","32_BNO_Stand_x1.stl",0)
say("done %.0fs"%(time.time()-t0)); os._exit(0)
