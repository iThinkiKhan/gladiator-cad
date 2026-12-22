from cassette import *

BASE=A5_DIR.parent/"experimental-a8-styled-deck-20261221/Color_Review/Gladiator_A8_Black_Grey.FCStd"
A4=A5_DIR.parent/"experimental-a4-expansion-20261221/Gladiator_A4_Expansion_Review.FCStd"
SHIFT=V(19.5-87.9,31.75-68.6,0)
NEW_PEGS=[(x,y) for x in (20.5,58.5) for y in (29.15,94.45)]
CLAMP_LOW,CLAMP_HIGH=26.5,97.55

def original():
    return A.openDocument(str(BASE))

def parts(doc):
    source=A.openDocument(str(A4))
    plain=source.Battery_Lid.Shape.copy()
    A.closeDocument(source.Name)
    old=doc.Battery_Lid.Shape
    cover=old.copy()
    # Remove only the cassette hanging additions below the existing roof.
    for x,y in PEGS:
        cutter=cyl(4.16,4.02,(x,y,60.68)).cut(plain.copy())
        cover=cover.cut(cutter)
        # Close the old blind pilot above the former boss.
        pin=cyl(2.3,2.4,(x,y,64.5)).common(plain.copy())
        cover=cover.fuse(pin)
    frame=box(16.7,CLAMP_LOW,37.8,62.3,CLAMP_HIGH,66.1)
    clamp_rect=[box(16.5,CLAMP_LOW,37,62.5,31.48,66.3),box(16.5,92.02,37,62.5,CLAMP_HIGH,66.3)]
    uprights=[]
    for x,y in NEW_PEGS:
        fallback=clamp_rect[0 if y<60 else 1]
        b=cyl(4.15,5.4,(x,y,60.7)).common(fallback)
        cover=cover.fuse(b)
        cover=cover.cut(cyl(2.3,5.83,(x,y,60.68)))
        post=cyl(3.66,19.7,(x,y,41.0)).common(fallback)
        uprights.append(post)
    cover=cover.removeSplitter()
    plate=box(16.7,CLAMP_LOW,37.8,62.3,CLAMP_HIGH,41.15)
    supports=[]
    board_pilots=[]
    for o in doc.Objects:
        if o.Name.startswith("I_Power_board"):
            p=o.Shape.BoundBox.Center+SHIFT
            supports.append(cyl(3,2.1,(p.x,p.y,40.9)))
            board_pilots.append(cyl(1.4,4.5,(p.x,p.y,38.7)))
    tray=fuse([plate]+supports+uprights)
    old_tray=doc.Equipment_Tray.Shape
    clip=old_tray.common(box(33,39,26.5,46,85,38.07))
    tray=tray.fuse(clip)
    holes=board_pilots[:]
    for x,y in NEW_PEGS:
        holes += [cyl(1.8,25,(x,y,37.7)),cyl(2.45,3.6,(x,y,37.7))]
    tray=tray.cut(holes).cut(cover.copy()).removeSplitter()
    q=doc.Power_Board.Shape.translated(SHIFT)
    return cover,tray,q

def run_checks(d, p):
    cover,tray,board=p
    for label,s in zip(("Cover","Tray","Power board"),p):
        assert s.isValid(),label
        if label!="Power board": assert len(s.Solids)==1,label
        print(label,ft(s),len(s.Solids),flush=True)
    print("Board overlap with cradle and lid",collisions(board,[("tray",tray),("cover",cover)]),flush=True)
    fixed=[(n,s) for n,s in fixtures(d) if n not in ("Equipment_Tray","Installed_Board_Allowance","Power_Board","Signal_LiftOut_Bundle","Power_LiftOut_Bundle")
           and not n.startswith(("Battery_Lid_Accessory_Insert_","I_Power_board","S_Power_board","Battery_Lid_Gauge_","_"))]
    for nm,s in (("cover",cover),("tray",tray),("board",board),*harness_samples()):
        hits=[]
        for dy,z in extraction():
            h=collisions(s.translated(V(0,-dy,z)),fixed)
            if h: hits.append((dy,z,h))
        print(nm,"removal",hits,flush=True)

if __name__=="__main__":
    d=original()
    run_checks(d,parts(d))
