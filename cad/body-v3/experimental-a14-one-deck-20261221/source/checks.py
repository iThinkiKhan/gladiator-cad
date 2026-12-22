"""A10 checks, reused for A14. MODE = over | path | access | print. Split so they run side by side."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
import json
OUT=os.environ["OUT"]+"/"; M=os.environ["MODE"]; import glob; PP=[json.load(open(f)) for f in glob.glob(OUT+"parts_*.json")]; P={"new":sorted({n for p in PP for n in p["new"]}),"remove":sorted({n for p in PP for n in p["remove"]})}; t0=time.time()
def rd(n): s=Part.Shape(); s.importBrep(OUT+n+".brep"); return s
N={n:rd(n) for n in P["new"]}
def full():
    d=A.openDocument(os.environ["A9"]); S=allobjs(d)
    for n in P["remove"]: S.pop(n,None)
    S.update(N); return S
def say(*a): print("GG",*a,flush=True)
if M=="over":
    S=full(); done=set(); k=0
    names=sorted(N); sh=os.environ.get("SHARD","0/1").split("/"); names=names[int(sh[0])::int(sh[1])]
    for a in names:
        for b in S:
            if b in N and b<a: continue
            if a==b or (b,a) in done or ("USB_Plug_Room" in (a,b) and {a,b}&{"Port_Plate_Rear_L","S_Module_Rear_L_1","S_Module_Rear_L_2"}): continue
            done.add((a,b)); v=vol(N[a],S[b]); k+=1
            ins=(a.startswith("I_") or b.startswith("I_")) and 0<v<2.8
            if abs(v)>.3 and not ins: say("OVER %-22s %-30s %.2f"%(a,b,v))
    say("pairs",k,"%.0fs"%(time.time()-t0))
if M=="path":
    S=full(); unit=lambda n: n in("Battery_Lid","Equipment_Tray","Power_Board") or n.startswith(("S_Power_board","I_Power_board","Cassette_Insert","S_Cassette","Battery_Lid_Accessory"))
    Z=box(-5,-26,-1,84,150,130); fx={}
    for n,s in S.items():
        if unit(n) or n in("Washer_M3","Wing_nut_M3") or n.startswith(("R9_","S_Spine","Neck","Pan","SG90")): continue
        for i,q in enumerate(s.Solids):
            if q.BoundBox.intersect(Z.BoundBox): 
                if q.BoundBox.DiagonalLength>120: q=q.common(Z)
                fx[n+("#%d"%i if len(s.Solids)>1 else "")]=q
    def near(s,lim):
        r=[]
        for k,q in fx.items():
            e=A.BoundBox(s.BoundBox); e.enlarge(lim)
            if not e.intersect(q.BoundBox): continue
            dd,pt,_=s.distToShape(q)
            if dd<lim: p=pt[0][0]; r.append((round(dd,2),k,(round(p.x),round(p.y),round(p.z)),round(vol(s,q),1) if dd<1e-4 else 0))
        return sorted(r)
    which=os.environ["PART"]; s=N[which]
    say("INSTALLED",which,near(s,4)[:9])
    path=[(4*t/4,2.4*t/4) for t in range(1,5)]+[(4,h) for h in (4,6.5,10,14,18,22,26,30,34,38,44)]
    low=(9,)
    for dy,z in path:
        r=near(s.translated(V(0,-dy,z)),1.2)
        if r: say("PATH",which,"back %.1f up %.1f"%(dy,z),r[:3])
    say("done %.0fs"%(time.time()-t0))
if M=="access":
    S=full()
    def ax(s):
        c=[f for f in s.Faces if f.Surface.TypeId=="Part::GeomCylinder"]; c.sort(key=lambda f:-f.Surface.Radius); h=c[0]; q=min(c,key=lambda f:f.Surface.Radius)
        u=(h.CenterOfMass-q.CenterOfMass).normalize(); return h.CenterOfMass,u,h.Surface.Radius
    for n in N:
        if not n.startswith("S_"): continue
        hc,u,rad=ax(N[n]); top=max(v.Point.dot(u) for v in N[n].Vertexes); p=hc+u*(top-hc.dot(u)+.05)
        for tr,L,nm in (((2.4 if rad>2.5 else 1.6),90,"driver 90"),(1.5,90,"2.5 hex driver 90"),(1.5,30,"hex key 30")):
            t=Part.makeCylinder(tr,L,p,u); hit=[k for k,q in S.items() if k!=n and vol(t,q)>.3]
            if not hit or L==30: say("ACCESS",n,nm,hit or "clear"); break
            say("ACCESS",n,nm,hit)
    # C6 boards and carrier lift with main lid off
    fx=[(k,q) for k,q in S.items() if k in("Sponson_L","S3","S3_Plugs","Nose_Lid_L","Cradle_L1","Cradle_L2","Driver_L")]
    for n in ("C6_Board","IMU_Board","C6_Carrier"):
        for w in [(0,-(.4 if n=="C6_Carrier" else 1.3),z) for z in (.05,3,8,16,28,34,40)]:
            m=N[n].translated(V(*w)+(V(-.6,0,0) if n=="C6_Carrier" and w[2]>16 else V(0,0,0))); h=[(k,round(vol(m,q),1)) for k,q in fx+([("C6_Carrier",N["C6_Carrier"])] if n!="C6_Carrier" else []) if vol(m,q)>.3]
            if h: say("LIFT",n,w,h)
    lid=N["Main_Lid_L"]; fx=[(k,q) for k,q in S.items() if k in("Sponson_L","S3","S3_Plugs","Nose_Lid_L","Cradle_L2","Driver_L","Battery_Lid","C6_Board","Spine","Skirt_L","Neck","SG90_Pan_Reference","Pan_Servo_Carriage")]
    for w in ((0,0,1),(0,0,6),(0,-6,6),(0,-12,6),(0,-12,14),(-20,-12,20)):
        h=[(k,round(vol(lid.translated(V(*w)),q),1)) for k,q in fx if vol(lid.translated(V(*w)),q)>.3]; say("LID L",w,h or "free")
    say("done %.0fs"%(time.time()-t0))
if M=="print":
    import numpy as np, MeshPart
    R=lambda a,x:A.Rotation(V(*a),x); UP,FL=R((0,0,1),0),R((1,0,0),180)
    OR={"Pi_Tray":UP,"Bumper_Rear_L":UP,"Grille_Plate_Front_L":R((1,0,0),90),"Port_Plate_Rear_L":R((1,0,0),-90),"Port_Plate_Rear_R":R((1,0,0),-90),"Spine":FL,"Front_Deck_Plate":FL,"Sponson_L":UP,"Sponson_R":UP,"Battery_Lid":FL,"Main_Lid_L":FL,"Nose_Lid_L":FL,"Equipment_Tray":UP,"Cradle_L1":R((1,0,0),70),"Cradle_L2":R((1,0,0),90),"Cradle_R2":R((1,0,0),90),"C6_Carrier":UP,"C6_Clamp":FL,"Skirt_L":R((0,1,0),-90),"Front_Panel":R((1,0,0),-90),"Rear_Panel":R((1,0,0),90)}
    for n in os.environ["PART"].split(","):
        if n in N: s=N[n]
        else: d=A.openDocument(os.environ["A9"]); s=d.getObject(n).Shape.copy()
        s=s.copy(); s.Placement=A.Placement(V(0,0,0),OR[n]).multiply(s.Placement)
        m=MeshPart.meshFromShape(Shape=s,LinearDeflection=.08,AngularDeflection=.45); pts,fac=m.Topology
        P_=np.array([[p.x,p.y,p.z] for p in pts]); P_-=P_.min(0); F=np.array(fac); a,b,c=P_[F[:,0]],P_[F[:,1]],P_[F[:,2]]; e1,e2=b-a,c-a
        nn=np.cross(e1,e2); ar=.5*np.linalg.norm(nn,axis=1); nn/=np.maximum(2*ar,1e-12)[:,None]; cen=(a+b+c)/3; hi=P_.max(0)
        bed=ar[(nn[:,2]<-.99)&(cen[:,2]<.05)].sum(); hang=(nn[:,2]<-.725)&(cen[:,2]>.3)&(ar>1e-3)
        def clus(ids):
            V_={}; lab=set(); o=[]
            for f in ids:
                for v in F[f]: V_.setdefault(v,[]).append(f)
            for f in ids:
                if f in lab: continue
                st=[f]; lab.add(f); mem=[]
                while st:
                    q=st.pop(); mem.append(q)
                    for v in F[q]:
                        for h in V_[v]:
                            if h not in lab: lab.add(h); st.append(h)
                o.append(mem)
            return o
        o=[]
        for mem in clus(np.where(hang)[0]):
            q=P_[F[mem].ravel()]; dd=q.max(0)-q.min(0)
            if ar[mem].sum()>12 and min(dd[:2])>3.2: o.append((round(ar[mem].sum()),"z%.1f %.0fx%.0f at(%.0f,%.0f)"%(q[:,2].min(),dd[0],dd[1],q[:,0].mean(),q[:,1].mean())))
        th=np.full(len(F),np.inf); idx=np.where(ar>.02)[0]
        for i in range(0,len(idx),96):
            ii=idx[i:i+96]; og=cen[ii]-nn[ii]*1e-3; dr=-nn[ii]; pv=np.cross(dr[:,None],e2[None]); de=np.einsum("rtk,tk->rt",pv,e1); ok=np.abs(de)>1e-12; iv=np.where(ok,1/np.where(ok,de,1),0)
            tv=og[:,None]-a[None]; u=np.einsum("rtk,rtk->rt",tv,pv)*iv; qv=np.cross(tv,e1[None]); v=np.einsum("rk,rtk->rt",dr,qv)*iv; t=np.einsum("tk,rtk->rt",e2,qv)*iv
            t=np.where(ok&(u>=0)&(v>=0)&(u+v<=1)&(t>2e-3),t,np.inf); t[np.arange(len(ii)),ii]=np.inf; th[ii]=t.min(1)
        tl=[]
        for mem in clus(np.where(th<.8)[0]):
            if ar[mem].sum()>4: tl.append("%.2fmm %.0fmm2 at%s"%(th[mem].min(),ar[mem].sum(),tuple(np.round(P_[F[mem].ravel()].mean(0)).astype(int))))
        say("PRINT %-14s %.0fx%.0fx%.0f bed %.0f mm2 watertight %s | overhang %s | thin %s"%(n,*hi,bed,m.isSolid(),sorted(o,reverse=True)[:7] or "none",tl[:7] or "none"),"%.0fs"%(time.time()-t0))

if M=="inserts":
    H={"Battery_Lid":("Cassette_Insert","Battery_Lid_Acc"),"Equipment_Tray":("I_Power_board",),"Main_Lid_L":("Sponson_L_Mount",),"Main_Lid_R":("Sponson_R_Mount",),"Sponson_L":("I_Main_lid_L","I_Driver_bracket_L","I_C6_carrier"),"Sponson_R":("I_Main_lid_R","I_Driver_bracket_R"),"C6_Carrier":("I_C6_clamp",),"Spine":("I_Deck_plate","Mast_Front")}
    for h,pre in H.items():
        for n in N:
            if not n.startswith(pre): continue
            c=max((f for f in N[n].Faces if f.Surface.TypeId=="Part::GeomCylinder"),key=lambda f:f.Surface.Radius); ro=c.Surface.Radius; b=N[n].BoundBox; x,y=c.Surface.Center.x,c.Surface.Center.y; z0=min(v.Z for v in N[n].Vertexes); L=max(v.Z for v in N[n].Vertexes)-z0
            br=2.3 if ro>2 else 1.4; f=[]
            for w in (.8,1.2):
                ring=cyl(br+w,L-.3,(x,y,z0+.15)).cut(cyl(br+.02,L+2,(x,y,z0-1))); f.append(round(100*vol(ring,N[h])/ring.Volume))
            pl=vol(cyl(br-.05,L-.1,(x,y,z0+.05)),N[h])
            scr=[k for k in N if k.startswith("S_") and N[k].BoundBox.XMin<x<N[k].BoundBox.XMax and N[k].BoundBox.YMin<y<N[k].BoundBox.YMax and abs((N[k].BoundBox.XMin+N[k].BoundBox.XMax)/2-x)<.3]
            tip=[round(vol(N[k],N[h]),2) for k in scr]
            say("INSERT",n,"in",h,"wall .8/1.2: %d%%/%d%%"%tuple(f),"bore blocked %.1f"%pl,"screw in plastic",tip,"" if f[0]>=97 and pl<.3 and all(t<.1 for t in tip) else "<<<<")
    say("done %.0fs"%(time.time()-t0))

if M=="saved":       # reopened file: validity, battery removal, plug room
    d=A.openDocument(os.environ["ROOT"]+"/Gladiator_A14_One_Deck.FCStd"); S={o.Name:o.Shape for o in d.Objects if o.TypeId=="Part::Feature"}
    say("SAVED objects",len(d.Objects),"bad shapes",[n for n,s in S.items() if not s.isValid()])
    for n in N:
        if abs(S[n].Volume-N[n].Volume)>.01 or (S[n].BoundBox.Center-N[n].BoundBox.Center).Length>.05: say("SAVED differs",n)
    fx=[(k,S[k]) for k in ("Spine","Sponson_L","Sponson_R","Front_Deck_Plate","Rear_Panel","Stud_M3","Mast_Tube","Holder")]
    cells=sorted(S["Cells"].Solids,key=lambda q:q.BoundBox.XMin)
    for i,q in enumerate(cells):
        dx={0:14,len(cells)-1:-14}.get(i,0); bad=[]
        for w in ((0,0,4),(0,0,12),(0,0,18.6),(dx/2,0,18.7),(dx,0,18.8),(dx,0,30),(dx,0,50),(dx,0,62)):
            for k,f in fx:
                v=vol(q.translated(V(*w)),f)
                if v>1: bad.append((w,k,round(v,1)))
        say("CELL",i+1,"free" if not bad else bad[:3])
    b=S["Power_Board"]; top=[q for q in b.Solids if 9<q.BoundBox.ZLength<11]
    for h in (12,14,16,16.3): say("PLUGS %.1f mm above sockets hit:"%h,sorted({k for q in top for k in ("Battery_Lid","Equipment_Tray") for z in [q.BoundBox] if vol(box(z.XMin,z.YMin,z.ZMax,z.XMax,z.YMax,z.ZMax+h),S[k])>.1}) or "nothing")

if M=="ins2":       # any-axis insert check on the finished parts
    HO=[k for k in N if not k.startswith(("S_","I_","USB","S3","ToF")) and "Mount_" not in k and "Insert_" not in k]
    for n in N:
        if not n.startswith("I_"): continue
        cs=sorted((f for f in N[n].Faces if f.Surface.TypeId=="Part::GeomCylinder"),key=lambda f:-f.Surface.Radius); c=cs[0]; ro=c.Surface.Radius; u=c.Surface.Axis; o=c.CenterOfMass; e=[v.Point.dot(u) for v in N[n].Vertexes]; L=max(e)-min(e); br=2.3 if ro>2 else 1.4; b0=o-u*(L/2)
        def cy(r,l,off): return Part.makeCylinder(r,l,b0+u*off,u)
        ring=cy(br+1.0,L-.3,.15).cut(cy(br+.02,L+2,-1)); best=max(((vol(ring,N[h]),h) for h in HO if N[h].BoundBox.intersect(ring.BoundBox)),default=(0,"none")); pl=vol(cy(br-.05,L-.1,.05),N[best[1]]) if best[0] else -1
        ok=best[0]/ring.Volume>.95 and pl<.3
        say("INS",n,best[1],"wall 1.0: %d%% blocked %.2f"%(100*best[0]/ring.Volume,pl),"" if ok else "<<<<")
    say("done")
