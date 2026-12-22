"""Pi bay checks: tray lifts out, card comes out, plugs fit, nothing touches."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
import json,glob
OUT=os.environ["OUT"]+"/"; BR=os.environ["BR"]+"/"
def rd(p): s=Part.Shape(); s.importBrep(p); return s
P=[json.load(open(f)) for f in glob.glob(OUT+"parts_*.json")]; new={n for p in P for n in p["new"]}; rem={n for p in P for n in p["remove"]}
S={f[:-5]:rd(BR+f) for f in os.listdir(BR) if f.endswith(".brep") and not f.startswith(("Tool_","Foot","Encoder_Shim","Beam","A4","G0","A5","A6","A7")) and f[:-5] not in rem}
S.update({n:rd(OUT+n+".brep") for n in new})
BAY=box(68,-27,18,142,112,72)
def slim(n,s):                           # only what is near the bay; board parts as their outer boxes (safe side)
    if n in ("Pi_Chips","Pi_Connectors"): return Part.makeCompound([box(q.BoundBox.XMin,q.BoundBox.YMin,q.BoundBox.ZMin,q.BoundBox.XMax,q.BoundBox.YMax,q.BoundBox.ZMax) for q in s.Solids if q.Volume>3 or n=="Pi_Connectors"])
    return s.common(BAY) if s.BoundBox.DiagonalLength>90 else s
S={n:slim(n,s) for n,s in S.items() if n.startswith("Pi_") or s.BoundBox.intersect(BAY.BoundBox)}; S={n:s for n,s in S.items() if s.Solids}
PART=os.environ.get("PART","fit,out,use").split(",")
say=lambda *a: print("GG",*a,flush=True)
unit=[n for n in S if n.startswith(("Pi_","I_Pi_board","S_Pi_board")) and n!="Pi_Plug_Room"]; lid=("Main_Lid_R","S_Main_lid_R","Sponson_R_Mount"); own=("I_","S_")
fx={n:s for n,s in S.items() if n not in unit and n!="Pi_Plug_Room" and not n.startswith("USB")}
def hits(q,ex=()): return [(n,round(vol(q,s),2)) for n,s in fx.items() if not n.startswith(ex) and vol(q,s)>.05]
if "fit" in PART:
    say("LID ON, plug and tall parts under the lid: gap",round(S["Pi_Plug_14pin"].distToShape(S["Main_Lid_R"])[0],2))
    for n in ("Pi_Tray","Pi_Board","Pi_Connectors","Pi_Chips","Pi_SD_Card","Pi_Plug_14pin"): say("in place",n,hits(S[n],("S_Pi","I_Pi")) or "clear", "| nearest sponson %.2f"%S[n].distToShape(S["Sponson_R"])[0])
    say("belly to tray %.2f"%min(q.distToShape(S["Pi_Tray"])[0] for q in S["Pi_Chips"].Solids if q.BoundBox.ZMax<41.5)); say("tray against board parts",[(n,round(vol(S["Pi_Tray"],S[n]),2)) for n in ("Pi_Board","Pi_Connectors","Pi_Chips","Pi_SD_Card") if vol(S["Pi_Tray"],S[n])>.01] or "clear")
    for i,q in enumerate(S["Pi_Plug_Room"].Solids): say("room",("HDMI plug","USB-C plug 1","USB-C plug 2","heatsink","antenna plug")[i],hits(q) or "clear", [n for n in ("Pi_Tray","Pi_Connectors","Pi_Board") if vol(q,S[n])>.3] or "")
    hat=box(102.5,5,42+11,132.5,70,42+11+1.6); say("pHAT 11 mm up + 5 mm parts",hits(hat.fuse(box(104,7,54.6,131,68,59.6))) or "clear")
if "out" in PART:
    fxp={n:s for n,s in S.items() if n in unit}
    for w in ((0,.5,0),(0,2,0),(0,4.5,0),(0,4.5,2),(0,4.5,8),(0,4.5,16),(0,4.5,26),(0,4.5,40)):
        b=[]
        for n in unit: b+=hits(S[n].translated(V(*w)),lid+("S_Pi_tray","I_Main_lid_R"))
        say("tray out",w,b or "free")
    up=[]
    for n in ("Pi_Tray",): up=hits(S[n].translated(V(0,0,.6)),lid+("S_Pi_tray",))
    say("lifted straight up 0.6 without sliding (hook must stop it):",up or "NOT HELD")
if "use" in PART:
    for dy in (2,8,16): say("card forward",dy,[(n,round(vol(S["Pi_SD_Card"].translated(V(0,dy,0)),s),2)) for n,s in S.items() if n not in ("Pi_SD_Card","Pi_Plug_Room","Pi_Connectors","Pi_Chips") and vol(S["Pi_SD_Card"].translated(V(0,dy,0)),s)>.05] or "free")
    fing=box(111,72.5,40.5,128,92,64); say("finger room for the card",hits(fing,lid) or "clear")
    for i in (1,2):
        b=S["S_Pi_tray_%d"%i].BoundBox; t=cyl(2.4,90,(b.Center.x,b.Center.y,b.ZMax+.05)); say("driver on tray screw",i,[(n,round(vol(t,s),1)) for n,s in S.items() if not n.startswith(lid) and n!="Pi_Plug_Room" and vol(t,s)>.3] or "clear")
say("done",PART)
