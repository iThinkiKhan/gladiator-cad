"""Blind insert hardpoints for the Gladiator A5 cover and fixed spine."""
from cassette import *

A6_DIR = Path(__file__).resolve().parents[1]
A5_MODEL = A5_DIR / "Gladiator_A5_Center_Cassette.FCStd"
PAD_R = 4.9
PILOT_R = 2.3
PILOT_DEPTH = 5.2

PATTERNS = {
    "Battery_Lid": dict(xs=(14.5, 64.5), ys=(26, 76), floor=64.55, surface=72.0),
    "Spine": dict(xs=(24.5, 54.5), ys=(110, 130), floor=58.2, surface=67.5),
}


def points(pattern):
    return [(x, y) for y in pattern["ys"] for x in pattern["xs"]]


def open_study():
    return A.openDocument(str(A5_MODEL))


def add_hardpoints(s, pattern):
    bottom, top = pattern["floor"], pattern["surface"]
    pad_points = points(pattern)
    body = s.copy()
    for x, y in pad_points:
        boss = cyl(PAD_R, top-bottom, (x,y,bottom))
        overlap = volume(s,boss)
        assert overlap > 70, (x,y,"boss attachment",overlap)
        body = body.fuse(boss)
    for x, y in pad_points:
        bore = cyl(PILOT_R, PILOT_DEPTH+.1, (x,y,top-PILOT_DEPTH))
        body = body.cut(bore)
    body = body.removeSplitter()
    assert body.isValid() and len(body.Solids)==1
    return body


def installed(doc):
    return {n:add_hardpoints(doc.getObject(n).Shape, p) for n,p in PATTERNS.items()}


def intended_access(name):
    if name == "Battery_Lid":
        p = PATTERNS[name]
        return [("Removable deck accessory",box(9.6,21.1,p["surface"],69.4,80.9,p["surface"]+16))]
    p = PATTERNS[name]
    return [(f"Fixed accessory {side}",box(x-4.9,105.1,p["surface"],x+4.9,134.9,p["surface"]+16))
            for side,x in zip(("L","R"),p["xs"])]


def test(doc):
    changed = installed(doc)
    skip = ("A4_Space","A4_Harness","A4_Port_Gauges","A4_Pi")
    fixed = []
    for o in doc.Objects:
        if o.TypeId!="Part::Feature" or o.Name in changed:
            continue
        if any(g.Name in skip for g in o.InList) or o.Name.startswith(("Beam_","Tool_","Encoder_Shim","Foot_Check","Cassette_Insert_")):
            continue
        fixed.append((o.Name,o.Shape))
    print("All pilot depths",PILOT_DEPTH, "diameter",PILOT_R*2,flush=True)
    for name,shape in changed.items():
        p = PATTERNS[name]
        top = p["surface"]
        bore_base = top-PILOT_DEPTH
        print(name,ft(shape),flush=True)
        for x,y in points(p):
            bore=cyl(PILOT_R-.03,PILOT_DEPTH-.03,(x,y,bore_base+.03))
            floor=cyl(PILOT_R,1.95,(x,y,bore_base-1.95))
            wall=cyl(PAD_R-.1,3.8,(x,y,bore_base+.2)).cut(cyl(PILOT_R,4,(x,y,bore_base+.1)))
            assert volume(shape,bore)<.02
            assert volume(shape,floor)>floor.Volume-.05
            assert volume(shape,wall)>wall.Volume-.05
            tool=cyl(3.5,38,(x,y,top+.05))
            hits=collisions(tool,fixed+list(changed.items()))
            print((x,y), "tool clearance",hits,flush=True)
            assert not hits
        others = fixed + [(n,s) for n,s in changed.items() if n!=name]
        hits = {}
        for x,y in points(p):
            boss=cyl(PAD_R,p["surface"]-p["floor"],(x,y,p["floor"]))
            hits.update(collisions(boss,others))
        print(name,"new material interference",hits,flush=True)
        assert not hits

    target = [("Lid",changed["Battery_Lid"]),
              ("Equipment tray",doc.Equipment_Tray.Shape),
              ("Payload",doc.Installed_Board_Allowance.Shape),
              ("Signal bundle",doc.Signal_LiftOut_Bundle.Shape),
              ("Power bundle",doc.Power_LiftOut_Bundle.Shape)]
    removable=intended_access("Battery_Lid")
    anchors=intended_access("Spine")
    stationary=[(n,s) for n,s in fixed if n not in (
        "Equipment_Tray","Installed_Board_Allowance","Signal_LiftOut_Bundle","Power_LiftOut_Bundle","Wing_nut_M3","Washer_M3")]
    stationary += [("Fixed deck",changed["Spine"])]
    for label,envelope in anchors:
        assert not collisions(envelope,stationary), (label,collisions(envelope,stationary))
    open_poses=[]
    for dy,z in extraction():
        for n,s in target+removable:
            hits=collisions(s.translated(V(0,-dy,z)),stationary+anchors)
            if hits:
                open_poses.append((n,round(dy,2),round(z,2),hits))
    print("Withdrawal with accessory gauges",open_poses,flush=True)
    assert not open_poses
    nut_space=cyl(15,16,(39.5,4.5,67.6))
    hits=collisions(nut_space,removable+anchors)
    print("Wing-nut hand allowance",hits,flush=True)
    assert not hits
    print("Mast tube and neck are included in the extraction checks.",flush=True)
    print("PASS",len(extraction()), "sampled withdrawal poses",flush=True)


if __name__=="__main__":
    test(open_study())

