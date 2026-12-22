"""A12: A11 with the C6 standing on the outer wall of the left sponson. MODE=build|check. Env: A11, OUT, ROOT."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
import json
OUT=os.environ["OUT"]+"/"; d=A.openDocument(os.environ["A11"]); g=lambda n:d.getObject(n).Shape.copy()
say=lambda *a: print("GG",*a,flush=True)
xcyl=lambda r,x0,x1,y,z: cyl(r,x1-x0,(x0,y,z),(1,0,0))
GONE=["C6_Carrier","C6_Clamp","S_C6_carrier_1","S_C6_carrier_2","S_C6_clamp","I_C6_carrier_1","I_C6_carrier_2","I_C6_clamp"]
XB,XF=-49.5,-48.3; Y0,Y1=83.1,104.1; ZC=44.0; H=8.9; X0=-52.2; ZT=31.2; SA=(-42.9,105.2)
CL=[(Y1+1.75,ZC-8.2),(Y1+1.75,ZC+8.2)]
N={}
def build():
    s=g("Sponson_L"); v0=s.Volume
    s=s.cut(box(-32,86.5,22.4,-24,107.5,28.5))
    s=s.fuse([box(-57,80.8,21.5,-47.9,92.5,ZT),cyl(4.6,ZT-21.5,(SA[0],SA[1],21.5))]).removeSplitter()
    s=s.cut([box(-52.4,80.9,26.4,-50.0,91.8,ZT+1),cyl(2.3,6.2,(SA[0],SA[1],ZT-6.1))]).removeSplitter(); N["Sponson_L"]=s; say("sponson",round(v0),"->",round(s.Volume))
    z0,z1=ZC-H,ZC+H
    f=[box(X0,80.2,ZT,XB,Y0+1.4,z1+2.4),box(X0,80.2,ZC-5,XF+1.8,Y0-.25,ZC+5),box(XF+.15,Y0-.4,ZC-5,XF+1.8,Y0+1.2,ZC+5),
       box(X0,80.2,ZT,XF+1.6,Y1+4.1,z0-.3),box(X0,80.2,z1+.3,XF+1.2,Y1+4.1,z1+2.4),
       box(X0,Y1-1.4,ZT,XB,Y1+4.1,ZC-6.2),box(X0,Y1-1.4,ZC+6.2,XB,Y1+4.1,z1+2.4),
       box(X0,Y1+.25,ZT,XF-.1,Y1+4.1,ZC-6.2),box(X0,Y1+.25,ZC+6.2,XF-.1,Y1+4.1,z1+2.4),
       box(X0,Y1-1.4,ZT,-38.3,108.2,ZT+2.4),box(X0+.0,81.2,26.9,X0+2.0,91.5,ZT+.1)]
    h=f[0].fuse(f[1:]).removeSplitter()
    c=[xcyl(1.4,X0-1,XF+1,y,z) for y,z in CL]+[cyl(1.8,9,(SA[0],SA[1],ZT-2))]
    c.append(box(XF-.1,Y1-1.5,CL[0][1]-2.7,XF+3,Y1+4.5,CL[0][1]+2.8))   # room for the M2 washers
    c.append(box(XF-.1,Y1-1.5,CL[1][1]-2.8,XF+3,Y1+4.5,CL[1][1]+4))
    h=h.cut(c).removeSplitter(); N["C6_Wall_Holder"]=h
    u=XB-3.2
    N["C6_Board"]=Part.makeCompound([box(XB,Y0,ZC-8.75,XF,Y1,ZC+8.75),box(XB-2.4,Y0+4,ZC-5.7,XB,Y0+14.5,ZC+5.7),box(u,Y1-6.1,ZC-4.45,XB,Y1+1.2,ZC+4.45)]+[box(XF,Y0+1.6,ZC+q*7.62-1.27,XF+2.5,Y0+19.4,ZC+q*7.62+1.27) for q in(-1,1)])
    N["C6_Plug_Room"]=Part.makeCompound([box(XF+2.5,Y0+1.6,ZC+q*7.62-1.27,XF+16.5,Y0+19.4,ZC+q*7.62+1.27) for q in(-1,1)]+[box(XB-1.6-3.3,Y1+1.3,ZC-6,XB-1.6+3.3,Y1+26,ZC+6)])
    for i,(y,z) in enumerate(CL):
        N["S_C6_clamp_%d"%(i+1)]=xcyl(1,XF-3.4,XF+.02,y,z).fuse([xcyl(2.5,XF+.02,XF+.4,y,z),xcyl(1.9,XF+.4,XF+2,y,z)]).removeSplitter(); N["I_C6_clamp_%d"%(i+1)]=xcyl(1.4,XF-3.7,XF-.7,y,z).cut(xcyl(1,XF-9,XF+9,y,z))
    N["S_C6_holder"]=cyl(1.5,8,(SA[0],SA[1],ZT-5)).fuse(cyl(2.75,3,(SA[0],SA[1],ZT+2.4))).removeSplitter(); N["I_C6_holder"]=cyl(2.25,5,(SA[0],SA[1],ZT-5)).cut(cyl(1.5,9,(SA[0],SA[1],ZT-7)))
    for n,q in N.items(): q.exportBrep(OUT+n+".brep"); q.isValid() or say("INVALID",n)
    for n in("Sponson_L","C6_Wall_Holder"): say(n,N[n].isValid(),"solids",len(N[n].Solids),"vol %.0f"%N[n].Volume)
    json.dump({"new":sorted(N),"gone":GONE},open(OUT+"new.json","w"))
def check():
    for n in json.load(open(OUT+"new.json"))["new"]: q=Part.Shape(); q.importBrep(OUT+n+".brep"); N[n]=q
    S=allobjs(d); [S.pop(k,None) for k in GONE+["S_C6_clamp"]]; S.update(N)
    hits=[]; seen=set()
    for n in N:
        for m,s in S.items():
            if m!=n and (m,n) not in seen:
                seen.add((n,m)); v=vol(N[n],s)
                if v>.1 or v<0: hits.append((n,m,round(v,2)))
    say("PAIRS",len(seen),"OVERLAPS",[h for h in hits if not (h[0][:2]=="I_" or h[1][:2]=="I_") or h[2]>9])
    say("insert fits",[h for h in hits if (h[0][:2]=="I_" or h[1][:2]=="I_") and h[2]<=9])
    for n in("S3","Main_Lid_L","Sponson_L","Driver_L","Cradle_L1"): say("GAP",n,"holder %.2f plugs %.2f"%(N["C6_Wall_Holder"].distToShape(S[n])[0],N["C6_Plug_Room"].distToShape(S[n])[0]))
    lidoff={k:s for k,s in S.items() if not k.startswith(("Main_Lid_L","S_Main_lid_L","Sponson_L_Mount")) and s.BoundBox.XMin<0}
    cols={"C6 holder screw M3":cyl(3,90,(SA[0],SA[1],ZT+5.5))}
    for k,t in cols.items(): say("DRIVER",k,[n for n,s in lidoff.items() if vol(t,s)>.1] or "clear")
    for i,(y,z) in enumerate(CL): t=xcyl(1.9,XF+2.05,XF+42,y,z); say("DRIVER clamp on the bench",i+1,[n for n in ("C6_Wall_Holder","C6_Board") if vol(t,S[n])>.1] or "clear")
    U=("C6_Wall_Holder","C6_Board","S_C6_clamp_1","S_C6_clamp_2","I_C6_clamp_1","I_C6_clamp_2"); F={k:s for k,s in lidoff.items() if k not in U+("S_C6_holder","C6_Plug_Room")}; bad=[]
    for w in((0,0,2),(0,0,5),(3,0,6),(6,0,10),(6,0,18),(6,-6,22),(6,-12,30),(6,-20,40),(6,-20,60)):
        for u in U:
            for k,s in F.items():
                v=vol(S[u].translated(V(*w)),s)
                if v>.1: bad.append((w,u,k,round(v,1)))
    say("HOLDER lifts out",bad[:6] or "free")
    ins=[("I_C6_holder","Sponson_L",2.3,cyl,(SA[0],SA[1],ZT-4.9),4.6)]
    for r in(.8,1.2):
        k=cyl(2.3+r,4.5,(SA[0],SA[1],ZT-4.8)).cut(cyl(2.3,9,(SA[0],SA[1],ZT-7))); say("M3 insert wall",r,"%.0f%%"%(100*vol(k,N["Sponson_L"])/k.Volume))
        for i,(y,z) in enumerate(CL): k=xcyl(1.4+r,XF-3.6,XF-.8,y,z).cut(xcyl(1.4,XF-9,XF+9,y,z)); say("M2 insert wall",i+1,r,"%.0f%%"%(100*vol(k,N["C6_Wall_Holder"])/k.Volume))
    zone=box(-49.2,75,22.5,-3,113,60); say("floor used: old %.0f mm2 (43 x 29 carrier in A10), new holder + plugs reach x %.1f"%(42.4*28.8,N["C6_Plug_Room"].BoundBox.XMax))
build() if os.environ["MODE"]=="build" else check()
