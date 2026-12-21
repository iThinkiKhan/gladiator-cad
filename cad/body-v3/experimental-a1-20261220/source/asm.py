# The full robot as one ordered list. Checks, pictures and the final FreeCAD file all use this list.
from lib import *
import refs as r
OLIVE=(.43,.47,.33); OLIVE2=(.50,.54,.39); DARK=(.23,.24,.25); GREY=(.62,.64,.66); GREY2=(.74,.75,.77); ALU=(.80,.82,.85)
RUB=(.13,.13,.14); WHEEL=(.30,.31,.33); PCB=(.10,.36,.22); BLUE=(.12,.25,.50); SINK=(.72,.74,.78); PLUG=(.88,.87,.82); STEEL=(.55,.57,.60); BRASS=(.83,.65,.22); CELL=(.17,.45,.62)
ORNG=(.90,.45,.12); RED=(.75,.16,.14); TEAL=(.12,.50,.52); YEL=(.93,.78,.20); PURP=(.45,.30,.60)
class It:
    def __init__(s, name, label, shape, col, group, kind, tr=0): s.name, s.label, s.shape, s.col, s.group, s.kind, s.tr = name, label, shape, col, group, kind, tr
def items():
    L = []; C = {}
    def g(n):
        if n not in C: C[n] = load(n)
        return C[n]
    def add(name, label, shape, col, group, kind="print", tr=0): L.append(It(name, label, shape, col, group, kind, tr))
    def both(name, label, src, col, group, kind="print", tr=0, sides="LR", pl=None, two=False):
        s = g(src)
        if pl is not None: s = place(s, pl)
        for q in sides:
            lab = ("Left " if q == "L" else "Right ")+label
            add(name+"_"+q, lab, s if q == "L" else turn(s), col, group, kind, tr)
    B, M = "BODY", "MAST"
    add("Spine", "Spine frame (print 1)", g("Spine"), DARK, B)
    both("Sponson", "sponson box (same print, print 2)", "Sponson", OLIVE, B)
    both("Skirt", "track skirt (same print, print 2)", "Skirt", OLIVE2, B)
    both("Bay_Lid", "electronics lid (print 2)", "Bay_Lid", OLIVE2, B)
    both("Grille", "driver grille (print 2)", "Grille", DARK, B)
    add("Battery_Lid", "Battery lid (print 1)", g("Battery_Lid"), OLIVE2, B); add("Lid_Knob", "Battery lid thumb knob (print 1)", g("Lid_Knob"), ORNG, B)
    both("Driver_Bar_Front", "driver clamp bar, front (print 2)", "Driver_Bar_Front", GREY, B); both("Driver_Bar_Rear", "driver clamp bar, rear (print 2)", "Driver_Bar_Rear", GREY, B)
    both("Encoder_Mount", "encoder mount (print 2)", "Encoder_Mount", ORNG, B); both("Magnet_Plug", "wheel magnet plug (print 2)", "Magnet_Plug", YEL, B)
    for n, pl in (("Front", PF), ("Rear", PR)): both("Pod_"+n, n.lower()+" floor sensor pod (same print, print 4)", "Pod", DARK, B, pl=pl)
    add("Power_Tray", "Power board tray (print 1)", turn(g("Power_Tray")), GREY, B)
    add("Front_Panel", "Front panel with speaker grille (print 1)", g("Front_Panel"), OLIVE2, B); add("Speaker_Box", "Speaker box (print 1)", g("Speaker_Box"), DARK, B); add("Speaker_Strap", "Speaker strap (print 1)", g("Speaker_Strap"), GREY, B)
    add("Rear_Panel", "Rear panel with switch and antenna (print 1)", g("Rear_Panel"), OLIVE2, B); add("Switch_Keeper", "Switch keeper (print 1)", g("Switch_Keeper"), GREY, B)
    add("Hub_Foot", "Hub board foot (print 1)", g("Hub_Foot"), GREY, B); add("Hub_Top", "Hub board top bracket (print 1)", g("Hub_Top"), GREY, B)
    add("Mast_Lock", "Mast twist lock (print 1)", g("Mast_Lock"), ORNG, M); add("Lock_Shoe", "Mast lock V shoe (print 1)", g("Lock_Shoe"), YEL, M)
    for n, l in (("Mast_Tube", "Mast tube: lock groove + pan wire window"), ("Neck", "Neck: pan wire gutter"), ("Pedestal", "Pan pedestal: 10 mm screwdriver holes"), ("Tilt_Yoke", "Tilt yoke: axle seat"), ("Tilt_Receiver", "Tilt receiver: axle bore"), ("Tilt_Axle", "Tilt axle")):
        add("H_"+n, l+" (CHANGED)", g("H_"+n), ORNG if n == "Tilt_Axle" else GREY2, M)
    U = "HEAD"
    for n in ("Pan_Servo_Carriage", "Pan_Rotor", "Pan_Retainer_Half_A", "Pan_Retainer_Half_B", "Pan_Drive_Pulley", "Pan_Inner_Spacer", "GH44_Dual_Carrier", "ToF_Sensor_Frame", "Rear_Display_Frame", "Camera_Tray", "Camera_Cover"): add(n, n.replace("_", " "), brep(n), GREY2, U, "head")
    for n, c in (("Pan_Bearing_Lower", STEEL), ("Pan_Bearing_Upper", STEEL), ("Pan_Belt_Reference", RUB), ("Pan_Circlip_Envelope", STEEL), ("Pan_Horn_Reference", PLUG), ("Pan_M2_Nuts", BRASS), ("Pan_M2x20_Screws", STEEL), ("SG90_Pan_Reference", BLUE), ("SG90_Tilt_Reference", BLUE), ("Tilt_Horn_Reference", PLUG),
                 ("Dual_ToF_Envelope", PURP), ("ST7789_Board", PCB), ("ESP32_CAM_Reference", DARK), ("Perfboard_60x40", PCB), ("Tensioner_M3x20_Envelope", STEEL), ("Tensioner_Nut_Envelope", BRASS), ("Female_5V", RED), ("Female_GND", RUB), ("Female_SCL", YEL), ("Female_SDA", TEAL), ("JST_A_Mated_Reference", PLUG)): add(n, n.replace("_", " "), brep(n), c, U, "head")
    K = "CHASSIS"
    add("Deck", "Aluminium deck (measured)", brep("Ref_ChassisDeck"), ALU, K, "ref"); add("Brackets", "Chassis brackets (envelopes)", brep("R9_Skirts"), ALU, K, "ref", 40); add("Axles", "Idler axle ends", brep("R9_IdlerAxles"), STEEL, K, "ref")
    add("Motor_L", "Left drive motor (front)", brep("R9_LeftMotor"), STEEL, K, "ref"); add("Motor_R", "Right drive motor (rear)", brep("R9_RightMotor"), STEEL, K, "ref")
    both("Track", "track (width estimated)", "R_Track", RUB, K, "track"); both("DriveWheel", "drive wheel (hub measured)", "R_DriveWheel", WHEEL, K, "track"); both("Idler", "idler wheel", "R_Idler", WHEEL, K, "track")
    add("Holder", "Battery holder", g("R_Holder"), RUB, K, "elec"); add("Cells", "Four 18650 cells", g("R_Cells"), CELL, K, "elec")
    P = "POWER"; lab = json.load(open(BREP+"labels.json"))
    for n in sorted(lab):
        if not n.startswith("R9_") or n in ("R9_Skirts", "R9_IdlerAxles", "R9_LeftMotor", "R9_RightMotor") or "Trial" in n: continue
        c = DARK if n in ("R9_P01", "R9_P02", "R9_P05", "R9_P06") else BRASS if "_I_" in n else STEEL if "_S_" in n or "_W_" in n else GREY if "Clamp" in n else RED if n == "R9_FrontLead" or n == "R9_RearLead" else PCB
        add(n, lab[n], brep(n), c, P, "power")
    E = "ELEC"
    both("Driver", "motor driver BTS7960", "R_Driver", BLUE, E, "elec"); both("Heatsink", "driver heatsink", "R_Heatsink", SINK, E, "elec")
    add("S3", "Main board: ESP32-S3 on expander", g("R_S3"), PCB, E, "elec"); add("S3_Plugs", "Space for S3 dupont plugs", g("R_S3_Plugs"), PLUG, E, "space", 60)
    add("Power_Board", "Power distribution board 40 x 60", turn(g("R_PowerBoard")), PCB, E, "elec"); add("Hub", "Hub board: C6 radio + IMU", g("R_Hub"), TEAL, E, "elec")
    add("Switch", "Main slide switch", g("R_Switch"), RUB, E, "elec"); add("Antenna", "SMA antenna", g("R_Antenna"), RUB, E, "elec"); add("Speaker", "Speaker 28 x 31 x 15", g("R_Speaker"), DARK, E, "elec")
    both("AS5600", "AS5600 encoder board", "R_AS5600", PURP, E, "elec"); both("Magnet", "encoder magnet 4 x 2", "R_Magnet", RED, E, "elec")
    for n, pl in (("Front", PF), ("Rear", PR)):
        both("ToF_"+n, n.lower()+" floor sensor board (size assumed)", "R_ToF", PURP, E, "elec", pl=pl.multiply(PB))
        both("Beam_"+n, n.lower()+" sensor view cone", "R_Beam", YEL, "BEAMS", "beam", 80, pl=pl.multiply(PB))
    for n, host, k, seat, d, ln, off, side in r.joints():
        s = r.screw(k, seat, d, ln); i = r.insert(k, seat, d, off) if off is not None else None
        nm = "%s_%s" % (n, "_".join(("%g" % round(v, 1)).replace("-", "m").replace(".", "p") for v in seat[:]))
        for q in ("LR" if side == "LR" else side):
            f = (lambda t: turn(t)) if q == "R" else (lambda t: t); t = {"L": " L", "R": " R", "C": ""}[q]
            add("S_"+nm+"_"+q, "%s M%s x %g%s" % (n.replace("_", " "), k[1], ln, t), f(s), STEEL, "SCREWS", "screw"); L[-1].joint, L[-1].host, L[-1].dirv, L[-1].side = n, host, d, q
            if i: add("I_"+nm+"_"+q, "%s %s%s" % (n.replace("_", " "), "M3 nut" if k == "M3N" else "M%s heat-set insert" % k[1], t), f(i), BRASS, "SCREWS", "insert"); L[-1].joint, L[-1].host, L[-1].dirv, L[-1].side = n, host, d, q
    for n, l, c in (("Tool_Plate", "Encoder setup plate", YEL), ("Tool_Pin", "Encoder centering pin", ORNG), ("Tool_Push", "Magnet depth pusher", ORNG), ("Encoder_Shim", "0.5 mm encoder shim (only if needed)", GREY)): add(n, l, g(n).translated(V(-40, 0, 0)), c, "TOOLS", "tool")
    add("Foot_Check", "Spine foot check plate (print this FIRST, 1 mm thick)", g("Foot_Check").translated(V(0, -170, -2)), YEL, "TOOLS", "tool")
    return L
def vol(a, c):
    if not a.BoundBox.intersect(c.BoundBox): return 0.0
    v = 0.0
    for x in a.Solids or [a]:
        for y in c.Solids or [c]:
            if x.BoundBox.intersect(y.BoundBox): v += x.common(y).Volume
    return v
