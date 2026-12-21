"""Removable center electronics cassette on the Gladiator A4 body."""
from pathlib import Path

from clearance import *


A5_DIR = Path(__file__).resolve().parents[1]
A4_MODEL = A5_DIR.parent / "experimental-a4-expansion-20261221/Gladiator_A4_Expansion_Review.FCStd"
WIDTH = (16.7, 62.3)
LENGTH = (27.7, 95.7)
FLOOR_Z = 37.8
DECK_Z = 41.2
MATE_Z = 60.7
PEGS = [(x,y) for x in (20.5,58.5) for y in (34,89)]
CLIPS = (("Signal", 44, 33.5, 3.1, 2.5), ("Power", 79, 32.6, 4.0, 3.5))
payload = (24.4, 29, DECK_Z, 54.6, 94, 59.7)


def open_a4():
    return A.openDocument(str(A4_MODEL))


def slot_y(x, y0, y1, r, z0, z1):
    h = z1-z0
    return fuse([box(x-r,y0,z0,x+r,y1,z1),cyl(r,h,(x,y0,z0)),cyl(r,h,(x,y1,z0))])


def carrier(lid):
    cover = lid
    for x,y in PEGS:
        cover = cover.fuse(cyl(4.1,66.15-MATE_Z,(x,y,MATE_Z)))
    for x,y in PEGS:
        cover = cover.cut(cyl(2.3,5.86,(x,y,MATE_Z-.03)))
    cover = cover.removeSplitter()

    x0,x1 = WIDTH
    y0,y1 = LENGTH
    plate = box(x0,y0,FLOOR_Z,x1,y1,DECK_Z)
    walls = [box(x,y0+10,FLOOR_Z,x+1.8,y1-10,DECK_Z+4) for x in (x0,x1-1.8)]
    uprights = [cyl(3.7,MATE_Z-DECK_Z+.1,(x,y,DECK_Z-.1)) for x,y in PEGS]
    braces = []
    for x,y in PEGS:
        sign = 1 if y<60 else -1
        braces.append(prism_x([(y,DECK_Z-.15),(y+sign*9,DECK_Z-.15),(y,DECK_Z+9)],x-1.4,x+1.4))

    clip_bodies, clip_holes = [], []
    for _,y,z,r,_ in CLIPS:
        clip_bodies.append(box(36.5,y-r-1.4,z-r-1.4,42.5,y+r+1.4,FLOOR_Z+1))
        clip_holes.append(cyl(r,6.6,(36.2,y,z),(1,0,0)))
    tray = fuse([plate]+walls+uprights+braces+clip_bodies)
    holes = clip_holes[:]
    for x,y in PEGS:
        holes += [cyl(1.8,25,(x,y,FLOOR_Z-.1)),cyl(3.05,3.5,(x,y,FLOOR_Z-.1))]
    for x in (21.4,57.6):
        for y in (47,63,79):
            holes.append(slot_y(x,y-2.5,y+2.5,1.55,FLOOR_Z-.1,DECK_Z+.1))
    tray = tray.cut(holes).cut(cover.copy()).removeSplitter()
    return cover,tray


def fixtures(doc):
    shapes = {}
    for o in doc.Objects:
        if o.TypeId!="Part::Feature" or o.Name in ("Battery_Lid","Washer_M3","Wing_nut_M3"):
            continue
        if any(g.Name in ("A4_Space","A4_Harness","A4_Port_Gauges","A4_Pi") for g in o.InList):
            continue
        if o.Name.startswith(("Beam_","Tool_","Encoder_Shim","Foot_Check")):
            continue
        shapes[o.Name]=o.Shape
    return list(shapes.items())


def extraction():
    release=[(4*t/12,2.4*t/12) for t in range(13)]
    lift=[(4,h) for h in (3,5,8,12,16,20,24,28,32,38,44,50,60)]
    return release+lift


def harness_samples():
    return [(name,cyl(wire,43,(18,y,z),(1,0,0))) for name,y,z,_,wire in CLIPS]


def check(doc):
    cover,tray=carrier(doc.Battery_Lid.Shape)
    fixed=fixtures(doc)
    for name,s in (("Cover",cover),("Tray",tray)):
        assert s.isValid() and len(s.Solids)==1,name
        b=s.BoundBox
        print(name,ft(s),round(s.Volume/1000,2),"cm3",flush=True)
        assert max(b.XLength,b.YLength)<220 and b.ZLength<250
    assert volume(cover,tray)<.03
    testing=[("Cover",cover),("Tray",tray),("Reference payload",box(*payload))]+harness_samples()
    assert not collisions(box(*payload),[("Tray",tray),("Cover",cover)])
    failures=[]
    for dy,z in extraction():
        for label,s in testing:
            q=s.translated(V(0,-dy,z))
            hits=collisions(q,fixed)
            if hits:
                failures.append((label,round(dy,2),round(z,2),hits))
    for label,s in harness_samples():
        assert not collisions(s,[("Tray",tray),("Cover",cover)]),label
    print("Cassette withdrawal collisions",failures,flush=True)
    # Reuse the established cell service movements with the whole cassette
    # off the body and rigid portions of the old cross-body looms omitted.
    cells=doc.Cells.Shape.Solids
    cell_blockers=[(n,s) for n,s in fixed if n!="Cells"]
    cell_failures = []
    for i in range(len(cells)):
        sign=1 if i==0 else -1
        q=cells[i]
        p=[(0,8),(0,18.6),(7*sign,18.6),(14*sign,18.8),(14*sign,30),(14*sign,50),(14*sign,62)]
        if 0<i<len(cells)-1:
            p=[(0,z) for z in (4,8,16,24,32,40,48,56,64)]
        other=cell_blockers+[(f"Cell{j}",s) for j,s in enumerate(cells) if j!=i]
        for x,z in p:
            hit=collisions(q.translated(V(x,0,z)),other)
            if hit:
                cell_failures.append((i,x,z,hit))
    print("Battery removal collisions",cell_failures,flush=True)
    print(f"{len(extraction())} sampled withdrawal poses",flush=True)
    assert not failures and not cell_failures
    return failures


if __name__=="__main__":
    check(open_a4())

