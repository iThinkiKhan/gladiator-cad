"""Sponson lids, two forward mast mounts and a ribbed fascia on Gladiator A6."""
from hardpoints import *

WORK=Path(__file__).resolve().parents[1]
A6=WORK.parent/"experimental-a6-deck-hardpoints-20261221/Gladiator_A6_Deck_Hardpoints.FCStd"
TOP=67.5
SEAT=64.5
MAIN_Y=(-12.35,108.0)
NOSE_Y=(108.4,152.75)
MAIN_FIX=[(x,y) for x in (-55.8,-4.7) for y in (-4.5,98)]
NOSE_FIX=[(x,149.2) for x in (-55.8,-4.7)]
SIDE_PATTERN=dict(xs=(-49.3,-9.3),ys=(19.5,69.5),floor=64.55,surface=72.0)
MAST_PATTERN=dict(PATTERNS["Spine"],ys=(130,),surface=72.0)

def open_a6():
    return A.openDocument(str(A6))

def hand(s,side):
    return s if side=="L" else s.mirror(V(39.5,0,0),V(1,0,0))

def coord(x,y,side):
    return (x if side=="L" else 79-x,y)

def mast_deck(base):
    z=64.4
    face=Part.makeFace(base.slice(V(0,0,1),z),"Part::FaceMakerBullseye")
    top=face.extrude(V(0,0,TOP-z)).common(box(1,101.6,64.38,78,140,TOP+.01))
    return add_hardpoints(fuse([base,top]),MAST_PATTERN)

def lid_plate(bounds):
    a,b=bounds
    return prism_z([(-59.75,a+2),(-57.75,a),(-.4,a),(1.55,a+1.95),
                    (1.55,b-1.95),(-.4,b),(-57.75,b),(-59.75,b-2)],SEAT,TOP)

def screw_cuts(points):
    return [s for x,y in points for s in (cyl(1.8,9,(x,y,62)),cyl(3.2,4,(x,y,65.15)))]

def main_lid(side):
    ribs=[box(x,6,61.8,x+2,94,65) for x in (-46.5,-29.5,-12.5)]
    q=fuse([lid_plate(MAIN_Y)]+ribs).cut(screw_cuts(MAIN_FIX)).removeSplitter()
    return hand(add_hardpoints(q,SIDE_PATTERN),side)

def nose_lid(side,doc):
    q=hand(lid_plate(NOSE_Y).cut(screw_cuts(NOSE_FIX)),side)
    blockers=[doc.getObject("Cradle_"+side+i).Shape for i in ("1","2")]
    blockers.append(doc.getObject("Driver_"+side).Shape)
    for s in blockers:
        for dz in (-.35,0,.35):
            for dx,dy in ((0,0),(-.35,0),(.35,0),(0,-.35),(0,.35)):
                t=s.translated(V(dx,dy,dz))
                if t.BoundBox.intersect(q.BoundBox):
                    q=q.cut(t.copy())
    q=q.removeSplitter()
    return max(q.Solids,key=lambda s:s.Volume)

def support(x,y):
    outer=x<-25
    rim=-57.85 if outer else .8
    tip=x+3.3 if outer else x-3.3
    gusset=prism_y([(rim,53),(rim,64.5),(tip,64.5),(tip,60)],y-3.55,y+3.55)
    return fuse([cyl(3.65,8,(x,y,56.5)),gusset])

def tub(doc,side):
    base=doc.getObject("Sponson_"+side).Shape.copy()
    for x,y in MAIN_FIX+NOSE_FIX:
        base=base.fuse(hand(support(x,y),side))
    for x,y in MAIN_FIX+NOSE_FIX:
        base=base.cut(hand(cyl(2.3,5.65,(x,y,58.95)),side))
    return base.removeSplitter()

def web(a,b,w,y):
    ax,az=a
    bx,bz=b
    d=V(bx-ax,0,bz-az).normalize()
    u,v=-d.z*w/2,d.x*w/2
    return prism_y([(ax+u,az+v),(bx+u,bz+v),(bx-u,bz-v),(ax-u,az-v)],y,149.2)

def front_panel(old):
    face=old.common(box(2.2,148.42,2.8,76.8,151.2,64.5))
    speaker=old.common(box(16.9,139.9,11.5,62.1,149.25,50.6))
    mounts=((14,60.5),(65,60.5),(5.5,14),(73.5,14))
    seats=[old.common(cyl(5.05,11.2,(x,139.95,z),(0,1,0))) for x,z in mounts]
    webs=[
        web((7,8),(72,8),2.45,146),
        web((7,54.3),(72,54.3),2.5,145.6),
        web((14,58.5),(26,48.7),2.75,145),
        web((65,58.5),(53,48.7),2.75,145),
        web((6.6,14),(23.8,13),2.75,144.8),
        web((72.4,14),(55.2,13),2.75,144.8),
        web((7,8),(7,54.3),2.4,146),
        web((72,8),(72,54.3),2.4,146),
    ]
    pilots=[cyl(2.3,10,(x,141.2,z),(0,1,0)) for x,z in mounts]
    frame=box(2.4,140.05,3,76.6,151,64.3)
    lip=box(2.4,148.42,64.27,76.6,151,66.1)
    roof=box(2.4,140.4,65.7,76.6,151,67.5)
    roof_braces=[prism_x([(142,65.6),(149.6,63.8),(150,66.55),(142,66.55)],x-1.2,x+1.2)
                 for x in (14,65)]
    q=fuse([face,speaker,lip,roof]+roof_braces+seats+[w.common(frame).cut(pilots) for w in webs])
    return q.removeSplitter()

def build_parts(doc):
    a5=open_study()
    spine=a5.Spine.Shape.copy()
    A.closeDocument(a5.Name)
    out={"Spine":mast_deck(spine),"Front_Panel":front_panel(doc.Front_Panel.Shape)}
    for side in ("L","R"):
        out["Sponson_"+side]=tub(doc,side)
        out["Main_Lid_"+side]=main_lid(side)
        out["Nose_Lid_"+side]=nose_lid(side,doc)
    return out

def fixed_parts(doc,updates):
    out=list(updates.items())
    hidden=("A4_Harness","A4_Space","A4_Port_Gauges","A6_Accessory_Gauges")
    for o in doc.Objects:
        n=o.Name
        if o.TypeId!="Part::Feature" or n in updates or n.startswith(("Beam_","Tool_","Encoder_Shim","Foot_Check","Spine_Accessory_Insert_","Cassette_Insert_")):
            continue
        if any(g.Name in hidden for g in o.InList):
            continue
        out.append((n,o.Shape))
    return out

def check_geometry(doc,updates):
    items=fixed_parts(doc,updates)
    for n,s in updates.items():
        print(n,s.isValid(),len(s.Solids),ft(s),round(s.Volume/1000,3),flush=True)
        if n=="Spine":
            s=s.common(box(0,101.59,64.49,79,140.1,72.1))
        elif n.startswith("Sponson_"):
            s=s.common(box(-60,-14,53,141,154,64.51))
        print(n,"installed intersections",collisions(s,[(k,p) for k,p in items if k!=n]),flush=True)
    original=doc.Front_Panel.Shape.Volume
    print("Fascia volumes mm3 before and after",round(original,1),round(updates["Front_Panel"].Volume,1),flush=True)

if __name__=="__main__":
    doc=open_a6()
    check_geometry(doc,build_parts(doc))
