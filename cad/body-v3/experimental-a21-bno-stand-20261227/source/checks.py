"""A21 checks. Env NEW, OLD, OUT, PART: same | over | move | move2 | tools. Side by side with freecadcmd."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
t0=time.time(); p=os.environ["PART"]; say=lambda *a:print("GG",p,"%.0fs"%(time.time()-t0),*a,flush=True)
d=A.openDocument(os.environ["NEW"],True)
F={o.Name:o.Shape for o in d.Objects if o.TypeId=="Part::Feature" and not o.Shape.isNull() and not o.Name.startswith(("Beam_","Tool_"))}
ROOM=tuple(n for n in F if "Room" in n)+("S3_Plugs",); RUN=tuple(n for n in F if n.startswith("Run_"))
NEW=["Sponson_L","S3_Tray","BNO_Stand"]+[n for n in F if n.startswith(("S_S3_","I_S3_","S_BNO","I_BNO"))]
def vol(a,b):
    if not a.BoundBox.intersect(b.BoundBox): return 0
    return sum(s.common(t).Volume for s in a.Solids for t in b.Solids if s.BoundBox.intersect(t.BoundBox))
if p=="same":
    e=A.openDocument(os.environ["OLD"],True); sg=lambda s:(round(s.Volume,2),round(s.Area,1),round(s.BoundBox.XMin,2),round(s.BoundBox.YMin,2),round(s.BoundBox.ZMin,2))
    a={o.Name:o for o in e.Objects}; b={o.Name:o for o in d.Objects}; say("gone",sorted(set(a)-set(b))); say("added",sorted(set(b)-set(a)))
    say("changed",[n for n in a if n in b and a[n].TypeId=="Part::Feature" and sg(a[n].Shape)!=sg(b[n].Shape)])
if p=="over":
    k=0; H=[]
    for i,n in enumerate(NEW):
        for m in F:
            if m==n or m in NEW[:i]: continue
            v=vol(F[n],F[m]); k+=1; I=n[:2]=="I_" or m[:2]=="I_"
            if v>(5 if I else .05): H.append((n,m,round(v,2)))
    for a_,b_ in (("Sponson_L","S3_Tray"),("Sponson_L","BNO_Stand")):
        for q in F[a_].common(F[b_]).Solids: b=q.BoundBox; say("where",a_,b_,round(q.Volume,3),[round(v,2) for v in (b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)])
    say("pairs",k,"overlaps, rooms and wires listed too:",H)
g=lambda a,b: round(F[a].distToShape(F[b])[0],2)
if p in("move","move2"):
    LID=("Main_Lid","S_Main_lid","I_Main_lid","A7_","Battery_Lid")
    def hits(Q,z,ex):
        r=[]
        for q in Q:
            s=F[q].copy()
            if len(z)>3: s.rotate(V(0,.5,34.5),V(1,0,0),z[3])
            s=s.translated(V(*z[:3]))
            for m in F:
                if m in Q or m in ROOM or m in RUN or m.startswith(LID) or m in ex or "Mount_" in m: continue
                v=vol(s,F[m])
                if v>.05: r.append((q,m,round(v,2)))
        return r
    t=["S3_Tray","S3"]+["S_S3_board_%d"%i for i in(1,3,4)]+["I_S3_board_%d"%i for i in(1,3,4)]; ex=("S_S3_board_2","S_S3_tray")
    if p=="move": say("S3 tray with the S3 on it, up 6, then front end tipped up:",[(z,h) for z in((0,0,.5),(0,0,2),(0,0,6),(0,.3,8,4),(0,.6,10,8),(0,.8,16,10),(0,.8,24,10),(0,.8,34,10)) for h in hits(t,z,ex)] or "free")
    t2=["BNO_Stand","IMU_Board"]+[q+"_IMU_%d"%i for q in("S","I") for i in(1,2)]; NB=("S_BNO_stand_1","S_BNO_stand_2")
    path=[(0,0,z) for z in(.4,1,2,4,6,8,10)]+[(0,-1,10),(0,-2,10),(0,-2.8,10)]+[(0,-2.8,z) for z in(11,13,15,17,18)]+[(-2,-2.8,18),(-4,-2.8,18),(-6.5,-2.8,18)]+[(-6.5,-2.8,z) for z in(21,24,27,30,34,38,42)]
    if p=="move2": say("BNO stand with the BNO on it, S3 and nose lid in place, up 10, back 2.8, up, out 6.5, up:",[(w,h) for w in path for h in hits(t2,w,NB)] or "free")
    if p=="move2": say("rail plugs touched on the way:",[(w,round(v,1)) for w in path for v in [vol(F["BNO_Stand"].translated(V(*w)),F["Bus_Plug_Room"])] if v>.05] or "none")
    if p=="move2": say("done"); os._exit(0)
    ex3=set(t+t2+list(ex)+["S_BNO_stand_1","S_BNO_stand_2"]); say("rail out, both parts off:",[(w,h) for w in((0,0,3),(0,-10,10),(0,-30,14),(0,-34,34)) for h in hits(["Bus_Rail"],w,ex3)] or "free")
    say("gaps: rail-S3",g("Bus_Rail","S3"),"tray-S3 board edge n/a, tray-rail",g("S3_Tray","Bus_Rail"),"stand-rail",g("BNO_Stand","Bus_Rail"),"tray-stand",g("S3_Tray","BNO_Stand"),"tray-pod",g("S3_Tray","Pod_Rear_L"),"stand-BNO plugs",g("BNO_Stand","IMU_Plug_Room"),"stand-rail plugs",g("BNO_Stand","Bus_Plug_Room"),"tray-rail plugs",g("S3_Tray","Bus_Plug_Room"))
if p=="tools":
    off=lambda q,ex:[(m,round(v,2)) for m in F if m not in ROOM and m not in RUN and not m.startswith(("Main_Lid","S_Main_lid","I_Main_lid","A7_","Battery_Lid")) and "Mount_" not in m and m not in ex for v in [vol(q,F[m])] if v>.05]
    for n,ex in (("S_S3_tray",()),("S_S3_board_2",()),("S_S3_board_1",()),("S_S3_board_3",()),("S_S3_board_4",()),("S_BNO_stand_1",()),("S_BNO_stand_2",())):
        b=F[n].BoundBox; r=[L for L in (30,60,100) if not off(cyl(2.9,L,(b.Center.x,b.Center.y,b.ZMax+.05)),ex)]; say("driver 5.8 mm on",n,"longest",max(r) if r else off(cyl(2.9,30,(b.Center.x,b.Center.y,b.ZMax+.05)),ex))
    for n in [n for n in F if n.startswith(("I_S3_","I_BNO"))]:
        b=F[n].BoundBox; c=(b.Center.x,b.Center.y,b.ZMin); host=max(("Sponson_L","S3_Tray"),key=lambda h:vol(cyl(4,5,c),F[h])); w=[]
        for t in (1.0,1.6,2.0): q=cyl(2.3+t,4.4,(c[0],c[1],c[2]+.2)).cut(cyl(2.32,9,(c[0],c[1],c[2]-2))); w.append(round(100*vol(q,F[host])/q.Volume))
        say(n,"in",host,"wall 1.0/1.6/2.0 mm, % there:",w)
say("done"); os._exit(0)
