"""Gladiator A4. All geometry is in assembled coordinates and millimetres."""
from pathlib import Path
from lib import *
from body import IN_XZ, IN_YZ

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parent / "experimental-a2-20261220/print-build/A3/Gladiator_A3_Body"
ANGLE = 70
DRIVER_Y = 126
DRIVER_Z = 92
PORTS = {"L": (("Signal", 92), ("Power", 122)), "R": (("Signal", 48), ("Power", 91))}
PORT_Y, PORT_Z, PORT_R = 24, 14, 3
PORT_BOTTOM = 27
CENTRES = {"L": -27.9, "R": 106.9}
BOSS_X = (-50, -5.8)
BOSS_Y = (84.5, 145.5)


def mirror(s):
    s = s.copy()
    return s.mirror(V(39.5, 0, 0), V(1, 0, 0))


def orient_driver(s, side):
    s = s.copy()
    if side == "R":
        s = turn(s)
    s.rotate(V(CX, CY, BT), V(1, 0, 0), -ANGLE)
    s.translate(V(CENTRES[side] - CX, DRIVER_Y - CY, DRIVER_Z - BT))
    return s


def left_to(side, s):
    return s if side == "L" else mirror(s)


def rounded_port(y, x0, x1):
    y0, y1 = y - PORT_Y / 2, y + PORT_Y / 2
    z0, z1 = PORT_BOTTOM, PORT_BOTTOM + PORT_Z
    q = [box(x0, y0 + PORT_R, z0, x1, y1 - PORT_R, z1),
         box(x0, y0, z0 + PORT_R, x1, y1, z1 - PORT_R)]
    for u in (y0 + PORT_R, y1 - PORT_R):
        for z in (z0 + PORT_R, z1 - PORT_R):
            q.append(cyl(PORT_R, x1-x0, (x0,u,z), (1,0,0)))
    return fuse(q)


def port_cutters(side):
    for _, y in PORTS[side]:
        yield left_to(side, rounded_port(y, -4, 11.5))


def clear_driver_plinths(shape, side):
    cavity = prism_x(IN_YZ, -62, 2).common(prism_y(IN_XZ, -29, 174))
    tool = []
    for x in BOSS_X:
        wall = -61 if x < -27 else 0
        for y in BOSS_Y:
            tool.append(box(min(x - 8.4, wall),y-8.4,22.39,max(x+8.4,wall),y+8.4,62).common(cavity))
    if side == "R":
        tool = [turn(t) for t in tool]
    return shape.cut(tool).removeSplitter()


def rim_seats(side):
    # Seat onto each longitudinal rim. The web tapers to the sidewall,
    # leaving the central floor clear. Insert pilots open at the top.
    seats = []
    for x in BOSS_X:
        wallward = -1 if x < -27 else 1
        for y in (118, 144):
            seat = cyl(4.6,9,(x,y,55.5))
            inward = x - wallward*4.0
            rim = -58.2 if wallward<0 else 0.8
            seat = seat.fuse(prism_y([(rim,50.0),(rim,64.5),(inward,64.5),(inward,60.5)],
                                     y-4.2,y+4.2)).removeSplitter()
            seats.append(seat.cut(cyl(2.3,5.8,(x,y,58.8))))
    return [left_to(side, s) for s in seats]


def cradle(side, left_bars, clearance):
    # Reuse the board clamp contact faces from A3. The upper grille towers
    # no longer hold a lid. The web feet sit on the four new rim seats.
    parts = []
    hardware_y = []
    for bar in left_bars:
        trim = bar.common(box(-57,75,42.89,1,156,49.4))
        parts += [orient_driver(trim, "L")]
    for x in BOSS_X:
        # The elevated rear clamp foot and front clamp foot are joined
        # by narrow gussets at the sides, leaving both fin faces open.
        for y, local in ((118, -30.5),(144, 30.5)):
            anchor = orient_driver(box(x-.1,CY+local-.1,47.4,x+.1,CY+local+.1,47.6), "L").BoundBox.Center
            joint_y = anchor.y
            joint_z = anchor.z
            foot = box(x-4.3,y-4.8,64.5,x+4.3,y+4.8,69.1)
            rise = prism_x([(y-4.6,67.0),(y+4.6,67.0),(joint_y+3.6,joint_z+2.1),
                            (joint_y-3.6,joint_z+2.1)],x-3.1,x+3.1)
            parts += [foot, rise]
            hardware_y.append((x,y))
    assembly = fuse(parts)
    holes = []
    for x,y in hardware_y:
        holes.append(cyl(1.8,7.5,(x,y,64.4)))
        holes.append(cyl(3.15,100,(x,y,69.1)))
    assembly = assembly.cut(holes).removeSplitter()
    assembly = left_to(side, assembly)
    for obstacle in clearance:
        assembly = assembly.cut(obstacle)
    return fuse([part for part in assembly.Solids if part.Volume>20]).removeSplitter()


def volume(sh, other):
    if not sh.BoundBox.intersect(other.BoundBox):
        return 0
    return sh.common(other).Volume


def ft(s):
    b = s.BoundBox
    return tuple(round(v,2) for v in (b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax))


def geometry(doc):
    shape = lambda n: doc.getObject(n).Shape
    left_bars = [shape("Driver_Bar_" + e + "_L") for e in ("Front","Rear")]
    solid = {}
    solid["Spine"] = shape("Spine").cut(list(port_cutters("L"))+list(port_cutters("R"))).removeSplitter()
    for side in ("L","R"):
        tub = clear_driver_plinths(shape("Sponson_" + side), side)
        tub = fuse([tub]+rim_seats(side))
        solid["Sponson_"+side] = tub.cut(list(port_cutters(side))).removeSplitter()
        for k in ("Driver_","Heatsink_"):
            solid[k+side] = orient_driver(shape(k+side),side)
        exclusions = [solid["Sponson_"+side]]
        # Keep clearance around the PCB components and all exposed fins.
        for k in ("Driver_", "Heatsink_"):
            q = shape(k+side)
            if side == "R":
                q = turn(q)
            b = q.BoundBox
            cover = box(b.XMin-.4,b.YMin-.4,b.ZMin-1,b.XMax+.4,b.YMax+.4,b.ZMax+.45)
            exclusions.append(orient_driver(cover, "L") if side == "L" else left_to("R", orient_driver(cover,"L")))
        exclusions += [solid["Driver_"+side], solid["Heatsink_"+side]]
        solid["Cradle_"+side] = cradle(side,left_bars,exclusions)
    return solid


def port_gauge(side, y):
    # Rectangular pigtail head swept through the wall. A 1 mm radial
    # allowance leaves a place for edge trim on the 24 x 14 mm opening.
    test = box(-12,y-9.5,28.5,12,y+9.5,39.5)
    return left_to(side, test)


def open_base():
    return A.openDocument(str(BASE / "Gladiator_A3_27.FCStd"))


if __name__ == "__main__":
    doc = open_base()
    solid = geometry(doc)
    print("Shape bounds, validity and solid volumes", flush=True)
    for n,s in solid.items():
        print(n, len(s.Solids), s.isValid(), ft(s), [round(z.Volume,1) for z in s.Solids],flush=True)
    print("Port interference in the 19 x 11 mm connector sweep",flush=True)
    for side in ("L","R"):
        for label,y in PORTS[side]:
            gauge = port_gauge(side,y)
            hits={n:round(volume(gauge,s),2) for n,s in solid.items()}
            for n in ("Battery_Lid","Cells","S3","Power_Board","S3_Plugs","Hub"):
                hits[n]=round(volume(gauge,doc.getObject(n).Shape),2)
            print(side,label,{n:v for n,v in hits.items() if v>.1},flush=True)
    for side in ("L","R"):
        for n in ("Cradle_","Driver_","Heatsink_"):
            name=n+side
            sh=solid[name]
            hits={}
            for k,s in solid.items():
                if k!=name and volume(sh,s)>.05: hits[k]=round(volume(sh,s),1)
            for k in ("Mast_Tube","Neck","Battery_Lid","Power_Board","S3","Pod_Front_L","Pod_Rear_R"):
                v=volume(sh,doc.getObject(k).Shape)
                if v>.05: hits[k]=round(v,1)
            print(name,"intersections",hits,flush=True)

