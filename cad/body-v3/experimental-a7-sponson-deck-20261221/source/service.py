"""Sample cover, electronics and front fascia withdrawal on A7."""
from deck import *

def excluding(items,*names):
    return [(n,s) for n,s in items if n not in names]

def motion(shape,poses,items):
    hits=[]
    for pose in poses:
        clash=collisions(shape.translated(V(*pose)),items)
        if clash:
            hits.append((pose,clash))
    return hits

def checks(doc,g):
    report=0
    all_items=[(n,s) for n,s in fixed_parts(doc,g)
               if "_Fastener_" not in n and "_Mount_" not in n]
    lifted_bay=[]
    for side in ("L","R"):
        own="Main_Lid_"+side
        poses=[(0,0,z) for z in (1,2,3,4,5,6)]
        poses += [(0,-y,6) for y in (2,4,6,8,10,12)]
        poses += [(0,-12,z) for z in (8,10,12,14)]
        direction=-1 if side=="L" else 1
        poses += [(direction*x,-12,14) for x in (4,8,12,20,30,40,55,65)]
        area=hand(box(-53.9,14,72,-4.7,74,88),side)
        items=excluding(all_items,own)
        for name,shape in ((own,g[own]),("Side accessory envelope "+side,area)):
            hits=motion(shape,poses,items)
            print(name,"removal",hits,flush=True); report+=bool(hits)
        lifted_bay+=poses
    cover_group=["Battery_Lid","Equipment_Tray","Installed_Board_Allowance","Signal_LiftOut_Bundle","Power_LiftOut_Bundle","Stud_M3","Wing_nut_M3","Washer_M3"]
    items=excluding(all_items,*cover_group)
    items=[(n,s) for n,s in items if not n.startswith("Battery_Lid_Accessory_Insert_")]
    # The stud can touch the slotted lid only at the normal retained position.
    items.append(("Fixed M3 stud",doc.Stud_M3.Shape))
    poses=[(0,-d,z) for d,z in extraction()]
    for n in cover_group[:5]:
        hits=motion(doc.getObject(n).Shape,poses,items)
        print(n,"cassette removal",hits,flush=True); report+=bool(hits)
    items=excluding(all_items,"Main_Lid_R","Power_Board")
    items=[(n,s) for n,s in items if not n.startswith(("Pi_","I_Power_board","S_Power_board"))]
    q=doc.Power_Board.Shape
    poses=[(0,0,z) for z in (1,2,3,4)] + [(0,-y,4) for y in (3,6,9,12,15,18,21,24,27,30,33)]
    poses += [(0,-33,z) for z in (6,8,12,18,24,30,38,46)]
    hits=motion(q,poses,items)
    print("Power-board removal after Pi and lid",hits,flush=True); report+=bool(hits)
    items=excluding(all_items,"Main_Lid_R")
    items=[(n,s) for n,s in items if not n.startswith("Pi_")]
    q=box(88,-7,40,131,68,61)
    hits=motion(q,[(0,0,z) for z in (0,3,5,10,15,20,25,30,35)],items)
    print("Pi-envelope lift",hits,flush=True); report+=bool(hits)
    removable=[(n,s) for n,s in all_items if n in ("Front_Panel","Speaker","Speaker_Strap") or n.startswith("I_Speaker_")]
    items=[(n,s) for n,s in all_items if n not in {k for k,_ in removable}
           and not n.startswith(("S_Front_panel_","S_Speaker_"))]
    for n,q in removable:
        if n not in ("Front_Panel","Speaker","Speaker_Strap"):
            continue
        hits=motion(q,[(0,y,0) for y in (0,2,4,8,12,20,30,42,55)],items)
        print(n,"front withdrawal",hits,flush=True); report+=bool(hits)
    print("Remaining sampled path failures",report,flush=True)
    return report

if __name__=="__main__":
    path=WORK/"Gladiator_A7_Closed_Deck.FCStd"
    if path.exists():
        d=A.openDocument(str(path))
        names=["Spine","Front_Panel"]+[prefix+side for side in ("L","R")
                                         for prefix in ("Sponson_","Main_Lid_","Nose_Lid_")]
        geometry={n:d.getObject(n).Shape for n in names}
    else:
        d=open_a6()
        geometry=build_parts(d)
    raise SystemExit(bool(checks(d,geometry)))
