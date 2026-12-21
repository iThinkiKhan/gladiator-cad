"""Beams clear of the new parts; USB path; deck plate comes off with the mast in; S3 lifts out; bumper and lid moves."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
import glob,json
OUT=os.environ["OUT"]+"/"; BR=os.environ["BR"]+"/"
def rd(p): s=Part.Shape(); s.importBrep(p); return s
S={}
for f in os.listdir(BR):
    if f.endswith(".brep") and not f.startswith(("Tool_","Foot","Encoder_Shim")): S[f[:-5]]=rd(BR+f)
new=[n for f in glob.glob(OUT+"parts_*.json") for n in json.load(open(f))["new"]]
for n in new: S[n]=rd(OUT+n+".brep")
say=lambda *a: print("GG",*a,flush=True)
def hits(q,ex=(),lim=.3): return [(k,round(vol(q,s),1)) for k,s in S.items() if not k.startswith(("Beam_","USB")+tuple(ex)) and vol(q,s)>lim]
for b in [k for k in S if k.startswith("Beam_")]: say(b,[h for h in hits(S[b]) if h[0] in new] or "clear of all A14 parts")
say("USB plugs, cover off",hits(S["USB_Plug_Room"],("Port_Plate_Rear_L","S_Module_Rear_L")) or "clear")
p=S["Front_Deck_Plate"]
for w in ((0,0,1),(0,0,4),(0,12,4),(0,25,4),(0,60,4)): say("DECK PLATE",w,hits(p.translated(V(*w)),("Front_Deck_Plate","S_Deck_plate")) or "free")
for sd in "LR":
    for w in ((0,0,1),(0,0,5),(0,-8,6),(0,-14,14),(-25 if sd=="L" else 25,-14,22)): say("MAIN LID",sd,w,hits(S["Main_Lid_"+sd].translated(V(*w)),("Main_Lid_"+sd,"S_Main_lid_"+sd,"Sponson_%s_Mount"%sd)) or "free")
for w in ((0,0,2),(0,0,12),(0,0,40)): say("S3",w,hits(S["S3"].translated(V(*w)),("S3","S_S3","Main_Lid_L","S_Main_lid_L","I_Main","Sponson_L_Mount")) or "free")
for n in ("Bumper_Rear_L","Bumper_Front_L"): 
    dy=-1 if "Rear" in n else 1; say(n,[hits(S[n].translated(V(-t,dy*t,0)),("Bumper_","S_Bumper")) for t in (.5,2,6)])
