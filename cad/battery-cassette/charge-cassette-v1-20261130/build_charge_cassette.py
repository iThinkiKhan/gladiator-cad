"""Charging-circuit cassette under the lower deck, v1 (2026-11-30, Claude).

Jim, 2026-11-30: "we need a cassette holding the new charging circuitry between the tracks and between the motors."
The cells stay in the open 4-cell holder on TOP of the deck. This cassette holds only the AITIAO 4S BMS (60x45) and the
DWEII USB-C 4S charger (39x18x6.3). USB-C reaches the outside through a short panel-mount extension (Jim's choice).
Mount points Jim circled: A = left outer slit, B = right outer slit (both screwed from the top in the strip between
the battery-case front and the mast base), C = the 4 mm hole at the rear-left (under the left rail's rear foot, so it is
a locating peg plus an M2 screw from below into the deck's existing M2 self-tap pilot beside it).

Frame (measurements/chassis.md): X 0 robot-left .. 79 right, Y 0 rear .. 140 front (mast end), deck underside Z 0,
deck top Z 2. Everything below the deck has negative Z.

Run on cad-lab:  QT_QPA_PLATFORM=offscreen freecadcmd -c "exec(open('<this file>').read())"
"""
import json
from pathlib import Path
import FreeCAD as A, Part, MeshPart

OUT = Path("/home/buralien/projects/gladiator-cad/cad/battery-cassette/charge-cassette-v1-20261130")
(OUT / "stl").mkdir(parents=True, exist_ok=True)
(OUT / "context").mkdir(parents=True, exist_ok=True)
V = A.Vector

# ---------------------------------------------------------------- parameters
DECK_T = 2.0
SKIRT_L, SKIRT_R = 4.5, 74.5          # inner faces, 70 apart (Jim)
GAP_R, GAP_F = 37.5, 103.5            # Jim 2026-11-30: deck rear edge to rear motor front face 37.5; 66 gap
MOTOR_D = 33.0                        # Jim
MOTOR_TOP_Z = 0.0                     # Jim: cans 1 mm or less below the deck -> model them touching (worst case)
WALL, FLOOR, LID_T = 1.6, 2.0, 2.0
INNER_H = 19.0                        # charger on edge is 18 tall
Z_TOP = -LID_T                        # tray rim meets the lid underside
Z_FT = Z_TOP - INNER_H                # floor top
Z_BOT = Z_FT - FLOOR                  # cassette bottom
TX0, TX1, TY0, TY1 = 5.5, 73.5, GAP_R + 2.0, GAP_F - 2.0     # main box (1 mm to skirts, 2 mm to motors)
BX0, BX1, BY0 = 12.5, 27.0, 8.0                              # rear-left bay: C mount + USB cable run
PA, PB = (13.5, 101.5), (65.5, 101.5)                        # A/B screw centres in the outer slits (slit from Y 99.5)
C_HOLE, C_PILOT = (15.5, 12.0), (15.5, 15.8)                 # 4 mm hole and its M2 pilot (chassis.md)
NUTS = [(9.3, 63.0), (71.0, 62.0)]                           # hex nuts poking down (photo estimate)
NUT_R, NUT_DEPTH = 5.0, 6.0                                  # Jim: nuts hang about 4 mm; 6 deep clearance
BOSS_R, INS_D, INS_L, SCREW_D = 3.2, 2.8, 4.0, 2.0          # M2 heat-set insert 2.8 x 4 (settled)
CLR_D = 2.4                                                  # M2 clearance
BMS = (9.5, 69.5, TY0 + 12.0, TY0 + 57.0)                    # 60 x 45 flat on the floor
CHG = (32.6, 71.6, TY0 + WALL + 0.1, TY0 + WALL + 6.4)       # 39 x 6.3 on edge, port end at X 32.6 facing -X

def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

def cyl(x, y, r, z0, z1):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0))

def cylx(x0, x1, y, z, r):
    return Part.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))

def clean(s):
    s = s.removeSplitter()
    assert s.isValid(), "invalid solid"
    return s

# ---------------------------------------------------------------- context (deck + things below it)
deck = box(0, 79, 0, 140, 0, DECK_T)
for x0, y0, x1, y1 in [(8.5, 7.5, 12.5, 40.5), (66.5, 7.5, 70.5, 40.5), (23.5, 58.75, 27.5, 132.5),
                       (51.5, 58.75, 55.5, 132.5), (11.5, 99.5, 15.5, 132.5), (63.5, 99.5, 67.5, 132.5)]:
    deck = deck.cut(box(x0, x1, y0, y1, -1, 3))
for x, y in [(15.5, 12), (63.5, 12)]:
    deck = deck.cut(cyl(x, y, 2.0, -1, 3))
for x, y in [(15.5, 15.8), (63.5, 15.8)]:
    deck = deck.cut(cyl(x, y, 0.8, -1, 3))
deck = deck.cut(cyl(39.5, 113, 7.0, -1, 3))
zc = MOTOR_TOP_Z - MOTOR_D / 2
motor_f = cylx(4.5, 44.5, GAP_F + MOTOR_D / 2, zc, MOTOR_D / 2)      # left motor, forward
motor_r = cylx(34.5, 74.5, GAP_R - MOTOR_D / 2, zc, MOTOR_D / 2)     # right motor, rear
skirts = box(-6, SKIRT_L, -15, 155, -40, 0).fuse(box(SKIRT_R, 85, -15, 155, -40, 0))
spigot = cyl(39.5, 113, 7.0, -5.0, 0)
nuts = Part.makeCompound([cyl(x, y, 3.5, -4.0, 0) for x, y in NUTS])
rail_nut = cyl(0.5, 10.0, 3.5, -4.0, 0).fuse(cyl(8.7, 10.0, 1.6, -6.0, 0))  # Jim: nut inner face 4 from the left edge; + rail screw tip
rail_foot_L = box(4.0, 16.2, 1.9, 20.8, DECK_T, DECK_T + 4)           # rail v4 contact patch (body-v3 rev6 CAD)
holder = box(0, 79, 21, 96.5, DECK_T, 21.5)
mast_base = box(16, 63, 99, 127, DECK_T, DECK_T + 8)

# ---------------------------------------------------------------- tray
outer = box(TX0, TX1, TY0, TY1, Z_BOT, Z_TOP).fuse(box(BX0, BX1, BY0, TY0 + WALL, Z_BOT, Z_TOP))
inner = box(TX0 + WALL, TX1 - WALL, TY0 + WALL, TY1 - WALL, Z_FT, Z_TOP + 1).fuse(
        box(BX0 + WALL, BX1 - WALL, BY0 + WALL, TY0 + WALL + 0.01, Z_FT, Z_TOP + 1))
tray = outer.cut(inner)

def ab_boss(x, y):
    inside = cyl(x, y, BOSS_R, Z_FT - 0.01, Z_TOP).common(box(x - 5, x + 5, y - 5, TY1, Z_BOT, Z_TOP))
    hang = cyl(x, y, BOSS_R, -10.0, Z_TOP).fuse(Part.makeCone(0.01, BOSS_R, BOSS_R, V(x, y, -10.0 - BOSS_R)))
    return inside.fuse(hang)

for p in (PA, PB):
    tray = tray.fuse(ab_boss(*p))
# shape the A boss to the front motor can: keep 1.5 mm off it even if the can sits 1 mm under the deck
tray = tray.cut(cylx(4.5 - 1.5, 44.5 + 1.5, GAP_F + MOTOR_D / 2, MOTOR_TOP_Z - MOTOR_D / 2, MOTOR_D / 2 + 1.5))
# C column in the bay's rear-left corner: locating peg on top + counterbored M2 from below into the deck pilot
C_COL = (BX0, BX0 + 7.0, BY0, 19.5)
tray = tray.fuse(box(C_COL[0], C_COL[1], C_COL[2], C_COL[3], Z_BOT, Z_TOP))
PEG_TOP = DECK_T - 0.4                                                  # stays 0.4 below the deck top (rail foot)
tray = tray.fuse(cyl(C_HOLE[0], C_HOLE[1], 1.8, Z_TOP - 0.01, PEG_TOP))
C_HEAD_Z = -6.5                                                         # M2 x 8: tip ends at Z 1.5, 0.5 below deck top
tray = tray.cut(cyl(*C_PILOT, CLR_D / 2, C_HEAD_Z, Z_TOP + 0.1))
tray = tray.cut(cyl(*C_PILOT, 2.3, Z_BOT - 0.1, C_HEAD_Z))
# charger cradle: front rail (rear wall is the other side), port end open toward the bay
tray = tray.fuse(box(CHG[0] + 0.5, CHG[1], CHG[3] + 0.3, CHG[3] + 1.5, Z_FT - 0.01, Z_FT + 6.0))
# BMS corner locators, 3 tall, 0.4 play
bx0, bx1, by0, by1 = BMS[0] - 0.4, BMS[1] + 0.4, BMS[2] - 0.4, BMS[3] + 0.4
for cx, cy, sx, sy in [(bx0, by0, -1, -1), (bx1, by0, 1, -1), (bx0, by1, -1, 1), (bx1, by1, 1, 1)]:
    lx0, lx1 = sorted((cx, cx + sx * 1.2)); ly0, ly1 = sorted((cy, cy + sy * 1.2))
    tray = tray.fuse(box(lx0, lx1, *sorted((cy + sy * 1.2, cy - sy * 6)), Z_FT - 0.01, Z_FT + 3))
    tray = tray.fuse(box(*sorted((cx + sx * 1.2, cx - sx * 6)), ly0, ly1, Z_FT - 0.01, Z_FT + 3))
# insert bores in A/B
for p in (PA, PB):
    tray = tray.cut(cyl(*p, INS_D / 2, Z_TOP - INS_L, Z_TOP + 0.1))
    tray = tray.cut(cyl(*p, SCREW_D / 2, -10.6, Z_TOP - INS_L + 0.01))
# floor vents under the BMS
for k in range(6):
    y = 56.0 + 6.5 * k
    tray = tray.cut(box(16, 63, y, y + 2.0, Z_BOT - 1, Z_FT + 0.1))
# hex-nut clearance (cuts the wall tops locally)
for x, y in NUTS:
    tray = tray.cut(cyl(x, y, NUT_R, -NUT_DEPTH, Z_TOP + 0.1))
# USB cable slot in the bay's rear wall, open from the top, closed by the lid
tray = tray.cut(box(20.0, 25.0, BY0 - 1, BY0 + WALL + 1, -12.0, Z_TOP + 0.1))
tray = clean(tray)

# ---------------------------------------------------------------- lid
lid = box(TX0, TX1, TY0, TY1, Z_TOP, 0).fuse(box(BX0, BX1, BY0, TY0 + WALL, Z_TOP, 0))
for p in (PA, PB, C_PILOT):
    lid = lid.cut(cyl(*p, CLR_D / 2, Z_TOP - 1, 1))
lid = lid.cut(cyl(*C_HOLE, 2.1, Z_TOP - 1, 1))
for x, y in NUTS:
    lid = lid.cut(cyl(x, y, NUT_R, Z_TOP - 1, 1))
for x0 in (22.5, 50.5):                                     # wire windows under the inner slits, at the top-side strip
    lid = lid.cut(box(x0, x0 + 6.0, 92.0, TY1 - WALL, Z_TOP - 1, 1))
lid = clean(lid)

# ---------------------------------------------------------------- key washers for A/B (top of deck)
def washer(p, plate_x):
    x, y = p
    w = box(plate_x[0], plate_x[1], y - 3.5, y + 4.5, DECK_T, DECK_T + 1.6)
    sx0 = 11.5 if x < 40 else 63.5
    w = w.fuse(box(sx0 + 0.25, sx0 + 3.75, 99.8, y + 4.0, DECK_T - 1.5, DECK_T))   # key in the 4 mm slit
    return clean(w.cut(cyl(x, y, CLR_D / 2, 0, 5)))
wA = washer(PA, (10.0, 16.0))
wB = washer(PB, (63.0, 69.0))

# ---------------------------------------------------------------- component and hardware envelopes
bms = box(BMS[0], BMS[1], BMS[2], BMS[3], Z_FT, Z_FT + 6.0)
chg = box(CHG[0], CHG[1], CHG[2], CHG[3], Z_FT, Z_FT + 18.0)
plug = box(21.0, CHG[0], CHG[2], CHG[2] + 8.0, -17.0, -6.0)            # 90 deg up/down USB-C male head
cable = box(20.5, 25.0, BY0 + WALL, CHG[2], -16.0, -9.0).fuse(box(20.5, 24.5, BY0 - 6, BY0 + WALL + 0.1, -10.5, -6.5))
screwA = cyl(*PA, SCREW_D / 2, DECK_T + 1.6 - 10.0, DECK_T + 1.6)
screwB = cyl(*PB, SCREW_D / 2, DECK_T + 1.6 - 10.0, DECK_T + 1.6)
screwC = cyl(*C_PILOT, SCREW_D / 2, C_HEAD_Z, C_HEAD_Z + 8.0)

# ---------------------------------------------------------------- checks
def vol(a, b):
    return round(a.common(b).Volume, 3)
parts = {"tray": tray, "lid": lid}
rep = {"inputs": {"motor_gap_Y": [GAP_R, GAP_F], "motor_top_Z": MOTOR_TOP_Z, "nut_xy": NUTS,
                   "rail_nut_inner_face_x": 4.0},
       "size_mm": {}, "interference_mm3": {}, "clearance_mm": {}, "fit": {}}
for n, s in parts.items():
    bb = s.BoundBox
    rep["size_mm"][n] = [round(bb.XLength, 1), round(bb.YLength, 1), round(bb.ZLength, 1)]
ctx = {"deck": deck, "motor_front": motor_f, "motor_rear": motor_r, "skirts": skirts, "mast_spigot": spigot,
       "hex_nuts": nuts, "rail_nut": rail_nut, "rail_foot_L": rail_foot_L}
for n, s in parts.items():
    for m, c in ctx.items():
        rep["interference_mm3"]["%s_vs_%s" % (n, m)] = vol(s, c)
for m in ("motor_front", "motor_rear", "skirts", "rail_nut"):
    rep["clearance_mm"]["cassette_to_" + m] = round(tray.fuse(lid).distToShape(ctx[m])[0], 2)
for n, w in (("washerA", wA), ("washerB", wB)):
    for m, c in (("deck", deck), ("holder", holder), ("mast_base_bbox", mast_base)):
        rep["interference_mm3"]["%s_vs_%s" % (n, m)] = vol(w, c)
for n, s in (("bms", bms), ("charger", chg), ("usb_plug_90deg", plug), ("usb_cable", cable)):
    rep["fit"][n + "_vs_tray_mm3"] = vol(s, tray)
    rep["fit"][n + "_vs_lid_mm3"] = vol(s, lid)
for n, s in (("screwA", screwA), ("screwB", screwB)):
    rep["fit"][n + "_vs_deck_lid_washer_tray"] = [vol(s, deck), vol(s, lid), vol(s, wA.fuse(wB)), vol(s, tray)]
    rep["fit"][n + "_thread_in_insert_mm"] = round(Z_TOP - (DECK_T + 1.6 - 10.0), 2)
rep["fit"]["screwC_vs_tray_lid_mm3"] = [vol(screwC, tray), vol(screwC, lid)]
rep["fit"]["screwC_tip_below_deck_top_mm"] = round(DECK_T - (C_HEAD_Z + 8.0), 2)
rep["fit"]["screwC_thread_in_alu_mm"] = round(C_HEAD_Z + 8.0, 2)
rep["fit"]["pegC_vs_deck_mm3"] = vol(cyl(C_HOLE[0], C_HOLE[1], 1.8, 0, PEG_TOP), deck)
rep["fit"]["pegC_vs_rail_foot_mm3"] = vol(tray, rail_foot_L)
rep["fit"]["charger_to_lid_gap_mm"] = round(Z_TOP - (Z_FT + 18.0), 2)
rep["depth_below_deck_mm"] = -Z_BOT
# motor-height sweep: how low can the motor tops sit before... (they only get further away), and how high is safe
sweep = {}
for mt in (0.0, -1.0, -3.0, -6.0):
    z = mt - MOTOR_D / 2
    mf = cylx(4.5, 44.5, GAP_F + MOTOR_D / 2, z, MOTOR_D / 2)
    mr = cylx(34.5, 74.5, GAP_R - MOTOR_D / 2, z, MOTOR_D / 2)
    sweep[str(mt)] = [round(tray.distToShape(mf)[0], 2), round(tray.distToShape(mr)[0], 2)]
rep["motor_top_sweep_clear_front_rear_mm"] = sweep
for n, s in parts.items():
    rep["solids_" + n] = len(s.Solids)

# ---------------------------------------------------------------- export
def mesh(s, fn):
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.02, AngularDeflection=0.2)
    m.write(str(fn))

def to_bed(s, flip=False):
    c = s.copy()
    if flip:
        c.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    bb = c.BoundBox
    c.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
    return c

mesh(to_bed(tray), OUT / "stl" / "Charge_Cassette_Tray_v1.stl")
mesh(to_bed(lid), OUT / "stl" / "Charge_Cassette_Lid_v1.stl")
mesh(to_bed(wA.fuse(wB.translated(V(-55, 14, 0))), flip=True), OUT / "stl" / "Charge_Cassette_Key_Washers_x2_v1.stl")
for n, s in dict(tray=tray, lid=lid, washerA=wA, washerB=wB, bms=bms, charger=chg, plug=plug, cable=cable,
                 screwA=screwA, screwB=screwB, screwC=screwC, holder=holder, mast_base=mast_base,
                 **ctx).items():
    mesh(s, OUT / "context" / (n + ".stl"))
rep["print_bboxes_mm"] = {}
for n, s in (("tray", to_bed(tray)), ("lid", to_bed(lid))):
    rep["print_bboxes_mm"][n] = [round(s.BoundBox.XLength, 1), round(s.BoundBox.YLength, 1), round(s.BoundBox.ZLength, 1)]
doc = A.newDocument("ChargeCassette")
for n, s in dict(Tray=tray, Lid=lid, WasherA=wA, WasherB=wB, Ref_Deck=deck, Ref_MotorFront=motor_f,
                 Ref_MotorRear=motor_r, Ref_BMS=bms, Ref_Charger=chg, Ref_USB_Plug=plug).items():
    doc.addObject("Part::Feature", n).Shape = s
doc.saveAs(str(OUT / "Charge_Cassette_v1.FCStd"))
(OUT / "validation.json").write_text(json.dumps(rep, indent=1))
print("CASSETTE_REPORT", json.dumps(rep), flush=True)
