"""A18 spine checks: overlaps, wire runs, every screw over its whole range, washer and driver room, under-deck nut, walls. Env: M = A17 FCStd, OUT = scratch with the breps, PART = 1 overlaps and wires, 2 M3 feet, 3 M2 screws and washer entry, 4 nut and gaps."""
import os,sys,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
t0=time.time(); say=lambda *a: print("GG",*a,flush=True); OUT=os.environ["OUT"]+"/"
d=A.openDocument(os.environ["M"]); N={}
for f in glob.glob(OUT+"*.brep"):
    q=Part.Shape(); q.importBrep(f); N[os.path.basename(f)[:-5]]=q
S=N["Spine"]
MV={"S_Spine_to_deck_10p6_8p7_8_C":(0,0,.8),"S_Spine_to_deck_11p9_127_8_C":(0,0,.5),"S_Spine_to_deck_68p1_127_8_C":(0,0,.5),"S_Spine_to_deck_69p4_9p4_8_C":(0,2.6,.5),"I_Spine_to_deck_69p4_9p4_8_C":(0,2.6,0),"S_Spine_to_deck_M2_17p8_111_6p5_C":(0,0,-.8),"S_Spine_to_deck_M2_61p2_111_6p5_C":(0,0,-.8)}
for n,v in MV.items(): N[n]=d.getObject(n).Shape.copy().translated(V(*v)); N[n].exportBrep(OUT+n+".brep")
F=allobjs(d); OLD=F["Spine"]; runs={o.Name:o.Shape for o in d.Objects if o.Name.startswith("Run_")}
F={k:s for k,s in F.items() if not k.startswith("Run_") and not s.isNull() and k not in N}; F.update(N)
PART=os.environ.get("PART","1234"); CORN={"rl":box(0,-1,-1,22,20,66),"rr":box(57,-1,-1,80,20,66),"fl":box(0,100,-1,30,141,66),"fr":box(49,100,-1,80,141,66)}
LOC={n:S.common(q) for n,q in CORN.items()} if "2" in PART or "3" in PART else {}
def part1():
    k=0
    for a in N:
        for b in F:
            if a==b or (b in N and b<a) or not N[a].BoundBox.intersect(F[b].BoundBox): continue
            v=vol(N[a],F[b]); k+=1
            if abs(v)>.05: say("  OVERLAP",a,b,round(v,2),"| A17 spine there" if a!="Spine" else "| A17 value %.2f"%vol(OLD,F[b]))
    say("pairs",k)
    for n,s in runs.items():
        if s.isNull() or not s.Edges: continue
        a,b=s.distToShape(S)[0],s.distToShape(OLD)[0]
        if a<b-.05: say("  wire run closer to the spine:",n,round(b,2),"->",round(a,2))
FEET=[("left rear, bolt A",[(x,y) for x in(9.15,10.6,12.05) for y in(8.45,9.45,10.45)],4.5,.8),("right rear",[(x,y) for x in(67.95,69.4,70.85) for y in(11.75,12,12.25)],3.5,.5),("left front",[(x,y) for x in(9.85,11.9,13.95) for y in(126.75,127.25)],3.5,.5),("right front",[(x,y) for x in(66.45,68.1,69.75) for y in(126.75,127.25)],3.5,.5)]
def bearing(q,xy,S):       # share of the washer that rests on plastic, and whether it has plastic on both sides of the slot
    r=q.BoundBox.XLength/2; z1=q.BoundBox.ZMin; below=q.translated(V(0,0,-.15)).common(S)
    side=[below.common(box(xy[0]-9,xy[1]+(a if a>0 else -9),z1-1,xy[0]+9,xy[1]+(9 if a>0 else a),z1+1)).Volume>.02 for a in(1.6,-1.6)]
    return below.Volume/(3.1416*(r*r)*.15),all(side)
def part2():
    for n,P,rw,tw in FEET:
        S=LOC[{"left rear, bolt A":"rl","right rear":"rr","left front":"fl","right front":"fr"}[n]]
        hit=[];bear=[]
        for x,y in P:
            for tag,q in (("shank",cyl(1.5,12,(x,y,-4))),("washer",cyl(rw,tw,(x,y,8.01))),("head",cyl(2.8,2.4,(x,y,8.01+tw))),("driver 5 mm",cyl(2.5,80,(x,y,9)))):
                v=vol(q,S)
                if v>.05: hit.append((x,y,tag,round(v,2)))
            w=cyl(rw,.2,(x,y,8.0)).cut(cyl(1.6,1,(x,y,7.8))); bear.append(bearing(w,(x,y),S))
        say(n,"blocked:",hit or "nothing","| washer resting on plastic, least %.0f%%"%(100*min(b[0] for b in bear)),"| plastic on both sides everywhere:",all(b[1] for b in bear))
def part3():
    for n,m in(("M2 left",lambda x:x),("M2 right",lambda x:79-x)):
        S=LOC["fl" if n=="M2 left" else "fr"]; hit=[];bear=[]
        for x in(16.95,18.4,19.85):
            for y in(110.65,111.3,111.95):
                for tag,q in(("shank",cyl(1,8,(m(x),y,-1))),("washer",cyl(3,.4,(m(x),y,5.31))),("head",cyl(1.95,1.7,(m(x),y,5.71))),("washer way in",cyl(3,8,(m(18.4),111.3,56.5))),("driver 4 mm",cyl(2,70,(m(x),y,6.5)))):
                    v=vol(q,S)
                    if v>.05: hit.append((x,y,tag,round(v,2)))
                w=cyl(3,.2,(m(x),y,5.3)).cut(cyl(1.1,1,(m(x),y,5))); bear.append(bearing(w,(m(x),y),S))
        say(n,"blocked:",hit or "nothing","| washer on plastic, least %.0f%%"%(100*min(b[0] for b in bear)),"| both sides:",all(b[1] for b in bear))
    bad=[]; S=LOC["rl"]
    for x,z in((26,17),(20,15.5),(16.5,14.5),(14.5,13),(12,11),(10.6,8.3)):
        q=cyl(4.5,.8,(0,0,-.4)); q.rotate(V(0,0,0),V(0,1,0),-40 if z>9 else 0); q.translate(V(x,9.45,z+(0 if z>9 else .4))); v=vol(q,S)
        if v>.05: bad.append((x,z,round(v,1)))
    say("9 mm washer slid in from the middle, tilted 40 deg:",bad or "free")
def part4():
    nut=N["I_Spine_to_deck_69p4_9p4_8_C"]; bolt=N["S_Spine_to_deck_69p4_9p4_8_C"]
    say("right rear nut, nearest under the deck:",sorted((round(nut.distToShape(s)[0],1),k) for k,s in F.items() if k not in("Deck","Spine",) and not k.startswith(("S_Spine_to_deck_69","I_Spine_to_deck_69","W_")) and s.BoundBox.ZMin<2 and s.BoundBox.intersect(box(55,-5,-20,85,30,2).BoundBox))[:6])
    say("at Y 9.4 it was:",sorted((round(d.getObject("I_Spine_to_deck_69p4_9p4_8_C").Shape.distToShape(s)[0],1),k) for k,s in F.items() if k not in("Deck","Spine") and not k.startswith(("S_Spine_to_deck_69","I_Spine_to_deck_69","W_")) and s.BoundBox.ZMin<2 and s.BoundBox.intersect(box(55,-5,-20,85,30,2).BoundBox))[:4])
    dk=F["Deck"]; say("bolts through the CAD deck:",[(n,round(vol(cyl(1.5,2,(x,y,0)),dk),2)) for n,x,y in(("A",10.8,8.7),("RR",69.4,12),("RR 68.5",68.5,12),("LF",13.5,127),("RF",68.1,127))])
    say("boss diameter",[round(2*f.Surface.Radius,2) for f in S.Faces if f.Surface.__class__.__name__=="Cylinder" and f.BoundBox.ZMin<.3 and f.BoundBox.ZMax<2.1])
    s0=d.Sponson_L.Shape,d.Sponson_R.Shape; say("sponson gap to the spine",[(round(S.distToShape(q)[0],2),round(OLD.distToShape(q)[0],2)) for q in s0])
try:
    for c in PART: globals()["part"+c]()
except Exception:
    import traceback; say("SCRIPT ERROR",traceback.format_exc().replace("\n"," / "))
say("part",PART,"done %.0fs"%(time.time()-t0)); os._exit(0)
