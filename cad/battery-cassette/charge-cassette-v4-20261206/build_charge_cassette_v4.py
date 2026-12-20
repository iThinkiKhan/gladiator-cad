"""Charging cassette v4 under the lower deck (2026-12-06, Claude). The charger fin is gone.

Jim, 2026-12-06: "lets scrap the charger fin idea. Its no problem to plug the cable in underneath the chassie".

Changes from v3:
- The charger lies FLAT (parts up, flat back on the floor) in a pod that continues the tray to the front-right,
  between the front motor's inner end and the right skirt. Same floor and wall height as the BMS box (12.6 deep),
  so nothing hangs lower than before (the fin was 22.3 deep).
- Its USB-C port faces forward, through a thin front plate, 4 mm past the deck's front edge: the cable plugs in from
  the front, under the chassis (nothing there but the open front of the frame).
- The charger's two output wires leave its rear end and go straight through a notch in the tray's front wall into the
  BMS box. The pod has side windows for air and the LED, and the lid covers it (two holes for the mast-base screw tips).
- BMS box, nut cups, mounting (A/B/C) and every BMS dimension are unchanged from v3.

Frame (measurements/chassis.md): X 0 left .. 79 right, Y 0 rear .. 140 front, deck underside Z 0, deck top Z 2.

Run on cad-lab:  QT_QPA_PLATFORM=offscreen freecadcmd -c "exec(open('build_charge_cassette_v4.py').read())"
"""
import json
from pathlib import Path
import FreeCAD as A, Part, MeshPart

OUT = Path("/home/buralien/projects/gladiator-cad/cad/battery-cassette/charge-cassette-v4-20261206")
(OUT / "stl").mkdir(parents=True, exist_ok=True)
(OUT / "context").mkdir(parents=True, exist_ok=True)
V = A.Vector

# ---------------------------------------------------------------- parameters
DECK_T = 2.0
SKIRT_L, SKIRT_R = 4.5, 74.5
GAP_R, GAP_F = 37.5, 103.5            # Jim: rear motor face 37.5 from the rear edge; 66 gap
MOTOR_D, MOTOR_TOP_Z = 33.0, 0.0      # Jim: 1 mm or less under the deck -> modelled touching
MF_X1 = 44.5                          # front (left) motor inner end; rear (right) motor inner end at 34.5
WALL, FLOOR, LID_T = 1.6, 1.6, 2.0
BMS_L, BMS_W, BMS_H = 60.0, 45.0, 3.2 # Jim 2026-12-05: 60 x 45, 3.2 total, bare board 0.9, flat back
BMS_PCB = 0.9
RIB_H = 1.0                            # BMS rests on two ribs so solder tails under the end pads clear the floor
# pad centres (v along the 60 from the 0V end, u across the 45), estimated from Jim's photo, about +-1
PADS = {"0V (B-)": (3.7, 3.6), "8.4": (2.4, 21.6), "12.6": (3.2, 41.7), "4.2": (56.7, 4.1), "- (P-)": (56.1, 19.3),
        "+": (55.7, 27.3), "16.8": (54.9, 41.9)}
INNER_H = 9.0                         # rib 1 + BMS 3.2 + 4.8 for leads crossing over the board
Z_TOP = -LID_T
Z_FT = Z_TOP - INNER_H                # tray floor top  -11.0
Z_BOT = Z_FT - FLOOR                  # tray bottom     -12.6
TX0, TX1 = 7.5, 71.5                  # BMS 60 + 0.4 play + walls
TY1 = GAP_F - 2.0                     # 101.5: 2 mm off the front motor
TY0 = TY1 - (WALL + 3.9 + BMS_W + 0.4 + WALL)   # 3.9 mm lead channel in front of the BMS
BMS = (TX0 + WALL + 0.4, TX0 + WALL + 0.4 + BMS_L, TY0 + WALL + 0.4, TY0 + WALL + 0.4 + BMS_W)
PA, PB = (13.5, 101.5), (65.5, 101.5)
C_HOLE, C_PILOT = (15.5, 12.0), (15.5, 15.8)
NUTS = [(9.3, 63.0), (71.0, 62.0)]
NUT_R, NUT_DEPTH = 5.0, 4.8            # nuts hang about 4 (Jim); 0.8 spare
CUP_WALL = 0.8                         # closed cup round each nut (inside the box walls), part of the lid
BOSS_R, INS_D, INS_L, SCREW_D, CLR_D = 3.2, 2.8, 4.0, 2.0, 2.4
# charger FLAT in a pod on the tray's front-right: parts up, flat back on the floor, port forward past the deck edge.
CHG_T, CHG_W, CHG_L = 4.09, 18.0, 38.5          # Jim 2026-12-05; length includes the port
CHG_PCB, CHG_BOARD_L = 0.95, 36.7
POD_X0 = 49.0                                   # 4.5 off the front motor's inner end (44.5), 3.9 off the right skirt
CHG_X0 = POD_X0 + WALL + 0.2
CHG_X1 = CHG_X0 + CHG_W
POD_X1 = CHG_X1 + 0.2 + WALL
CHG_XC = (CHG_X0 + CHG_X1) / 2
CH_Y0 = 105.5                                   # board rear end: clears the part of boss B that hangs out to Y 104.7
BOARD_Y1 = CH_Y0 + CHG_BOARD_L                  # 142.2
PORT_Y = CH_Y0 + CHG_L                          # 144.0: 4 mm past the deck's front edge
PORT_W = 8.94                                   # USB-C receptacle width, standard part; centred on the board (photo)
PORT_H = CHG_T - CHG_PCB                        # receptacle stands on the board top: Z +0.95 .. +4.09 (photo, not verified)
PLATE_Y0, PLATE_T = BOARD_Y1 + 0.2, 1.2         # front plate: backs the board end, port passes through
PLATE_Y1 = PLATE_Y0 + PLATE_T
PORT_HOLE = (CHG_XC - (PORT_W + 0.6) / 2, CHG_XC + (PORT_W + 0.6) / 2, Z_FT + 0.2, Z_FT + CHG_T + 0.4)
CH = (CHG_X0, CHG_X1, CH_Y0, PORT_Y, Z_FT, Z_FT + CHG_T)
NOTCH = (51.5, 61.5, -9.0)                      # wire notch in the tray's front wall (X0, X1, Z bottom); boss B starts at X 62.3
TIPS_XY = [(61.2, 111.0), (61.2, 128.0)]        # mast-base screw tips hang 4 below the deck inside the pod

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

# ---------------------------------------------------------------- context
deck = box(0, 79, 0, 140, 0, DECK_T)
for x0, y0, x1, y1 in [(8.5, 7.5, 12.5, 40.5), (66.5, 7.5, 70.5, 40.5), (23.5, 58.75, 27.5, 132.5),
                       (51.5, 58.75, 55.5, 132.5), (11.5, 99.5, 15.5, 132.5), (63.5, 99.5, 67.5, 132.5)]:
    deck = deck.cut(box(x0, x1, y0, y1, -1, 3))
for x, y in [(15.5, 12), (63.5, 12)]:
    deck = deck.cut(cyl(x, y, 2.0, -1, 3))
for x, y in [(15.5, 15.8), (63.5, 15.8), (17.8, 111), (17.8, 128), (61.2, 111), (61.2, 128)]:
    deck = deck.cut(cyl(x, y, 0.8, -1, 3))
deck = deck.cut(cyl(39.5, 113, 7.0, -1, 3))
zc = MOTOR_TOP_Z - MOTOR_D / 2
motor_f = cylx(4.5, MF_X1, GAP_F + MOTOR_D / 2, zc, MOTOR_D / 2)
motor_r = cylx(34.5, 74.5, GAP_R - MOTOR_D / 2, zc, MOTOR_D / 2)
skirts = box(-6, SKIRT_L, -15, 155, -40, 0).fuse(box(SKIRT_R, 85, -15, 155, -40, 0))
spigot = cyl(39.5, 113, 7.0, -5.0, 0)
nuts = Part.makeCompound([cyl(x, y, 3.5, -4.0, 0) for x, y in NUTS])
rail_hw = cyl(0.5, 10.0, 3.5, -4.0, 0).fuse(cyl(8.7, 10.0, 1.6, -6.0, 0))      # rail nut (Jim) + rail screw tip
tips = Part.makeCompound([cyl(x, y, 1.0, -4.0, 0) for x, y in [(17.8, 111), (61.2, 111), (17.8, 128), (61.2, 128)]])
rail_foot_L = box(4.0, 16.2, 1.9, 20.8, DECK_T, DECK_T + 4)
holder = box(0, 79, 21, 96.5, DECK_T, 21.5)
mast_base = box(16, 63, 99, 127, DECK_T, DECK_T + 8)

# ---------------------------------------------------------------- tray (BMS box + web to C), printed floor down
tray = box(TX0, TX1, TY0, TY1, Z_BOT, Z_TOP).cut(box(TX0 + WALL, TX1 - WALL, TY0 + WALL, TY1 - WALL, Z_FT, Z_TOP + 1))

def ab_boss(x, y):
    inside = cyl(x, y, BOSS_R, Z_FT - 0.01, Z_TOP).common(box(x - 5, x + 5, y - 5, TY1, Z_BOT, Z_TOP))
    hang = cyl(x, y, BOSS_R, -9.0, Z_TOP).fuse(Part.makeCone(0.01, BOSS_R, BOSS_R, V(x, y, -9.0 - BOSS_R)))
    return inside.fuse(hang)

for p in (PA, PB):
    tray = tray.fuse(ab_boss(*p))
tray = tray.cut(cylx(4.5 - 1.5, MF_X1 + 1.5, GAP_F + MOTOR_D / 2, zc, MOTOR_D / 2 + 1.5))     # 1.5 off the front motor
# web to C: full depth (prints without overhang), 4 wide, ending in a pad with the peg and the screw
C_PAD = (12.5, 19.5, 8.0, 19.5)
tray = tray.fuse(box(C_PAD[0], C_PAD[1], C_PAD[2], C_PAD[3], Z_BOT, Z_TOP))
tray = tray.fuse(box(13.5, 17.5, C_PAD[3] - 0.01, TY0 + 0.01, Z_BOT, Z_TOP))
PEG_TOP = DECK_T - 0.4
tray = tray.fuse(cyl(C_HOLE[0], C_HOLE[1], 1.8, Z_TOP - 0.01, PEG_TOP))
C_HEAD_Z = -6.5                                          # M2 x 8 self-tap: tip at Z 1.5, 0.5 below the deck top
tray = tray.cut(cyl(*C_PILOT, CLR_D / 2, C_HEAD_Z, Z_TOP + 0.1))
tray = tray.cut(cyl(*C_PILOT, 2.3, Z_BOT - 0.1, C_HEAD_Z))
# BMS corner stops, 3 tall
bx0, bx1, by0, by1 = BMS[0] - 0.4, BMS[1] + 0.4, BMS[2] - 0.4, BMS[3] + 0.4
for cx, cy, sx, sy in [(bx0, by0, -1, -1), (bx1, by0, 1, -1), (bx0, by1, -1, 1), (bx1, by1, 1, 1)]:
    lx0, lx1 = sorted((cx, cx + sx * 1.2)); ly0, ly1 = sorted((cy, cy + sy * 1.2))
    tray = tray.fuse(box(lx0, lx1, *sorted((cy + sy * 1.2, cy - sy * 6)), Z_FT - 0.01, Z_FT + 3))
    tray = tray.fuse(box(*sorted((cx + sx * 1.2, cx - sx * 6)), ly0, ly1, Z_FT - 0.01, Z_FT + 3))
for p in (PA, PB):
    tray = tray.cut(cyl(*p, INS_D / 2, Z_TOP - INS_L, Z_TOP + 0.1))
    tray = tray.cut(cyl(*p, SCREW_D / 2, -10.6, Z_TOP - INS_L + 0.01))
for k in range(5):                                       # floor vents under the BMS bleed resistors
    y = BMS[2] + 6.0 + 7.5 * k
    tray = tray.cut(box(16, 63, y, y + 2.0, Z_BOT - 1, Z_FT + 0.1))
RIBS = [(BMS[0] + 10.0, BMS[0] + 11.6), (BMS[1] - 11.6, BMS[1] - 10.0)]     # inboard of every end pad
for rx0, rx1 in RIBS:
    tray = tray.fuse(box(rx0, rx1, BMS[2] + 1.0, BMS[3] - 1.0, Z_FT - 0.01, Z_FT + RIB_H))
CUP_R = NUT_R + CUP_WALL
for x, y in NUTS:
    tray = tray.cut(cyl(x, y, CUP_R + 0.2, -(NUT_DEPTH + CUP_WALL + 0.2), Z_TOP + 0.1))
# charger pod: floor and walls continue the tray to the front-right; the lid covers it
pod = box(POD_X0, POD_X1, TY1 - 0.01, PLATE_Y1, Z_BOT, Z_TOP)
pod = pod.cut(box(POD_X0 + WALL, POD_X1 - WALL, TY1 - 0.1, PLATE_Y0, Z_FT, Z_TOP + 1))
pod = pod.cut(box(PORT_HOLE[0], PORT_HOLE[1], PLATE_Y0 - 0.1, PLATE_Y1 + 1, PORT_HOLE[2], PORT_HOLE[3]))
tray = tray.fuse(pod)
# charger wires: notch in the tray front wall, straight into the BMS box lead channel
tray = tray.cut(box(NOTCH[0], NOTCH[1], TY1 - WALL - 1, TY1 + 0.5, NOTCH[2], Z_TOP + 0.1))
for x in (CHG_X0 + 3.5, CHG_X0 + 8.0, CHG_X0 + 12.5):                 # floor vents under the charger (it rests on the strips)
    tray = tray.cut(box(x, x + 2.0, CH_Y0 + 6.0, BOARD_Y1 - 6.0, Z_BOT - 1, Z_FT + 0.1))
for wy in (108.0, 118.0, 128.0):                                       # side windows: air and the LED
    tray = tray.cut(box(POD_X0 - 1, POD_X0 + WALL + 1, wy, wy + 7.0, -10.0, -3.5))
    tray = tray.cut(box(POD_X1 - WALL - 1, POD_X1 + 1, wy, wy + 7.0, -10.0, -3.5))
for lx0, lx1 in ((POD_X0 + WALL, POD_X0 + WALL + 1.2), (POD_X1 - WALL - 1.2, POD_X1 - WALL)):   # rear stops, beside the board corners
    tray = tray.fuse(box(lx0, lx1, CH_Y0 - 1.2, CH_Y0, Z_FT - 0.01, Z_FT + 1.8))
tray = clean(tray)

# ---------------------------------------------------------------- lid (covers the pod), printed lid-top down
lid = box(TX0, TX1, TY0, TY1, Z_TOP, 0).fuse(box(C_PAD[0], C_PAD[1], C_PAD[2], TY0 + 0.01, Z_TOP, 0))
lid = lid.fuse(box(POD_X0, POD_X1, TY1 - 0.01, PLATE_Y1, Z_TOP, 0))      # covers the charger pod
for x, y in TIPS_XY:
    lid = lid.cut(cyl(x, y, 1.8, Z_TOP - 1, 1))                          # mast-base screw tips pass through
for x, y in NUTS:                                        # closed cups round the two hex nuts
    cup = cyl(x, y, CUP_R, -(NUT_DEPTH + CUP_WALL), Z_TOP + 0.01)
    lid = lid.fuse(cup.common(box(TX0, TX1, y - 10, y + 10, -20, 0)))    # outside the box walls the nut is already outside
for p in (PA, PB, C_PILOT):
    lid = lid.cut(cyl(*p, CLR_D / 2, Z_TOP - 1, 1))
lid = lid.cut(cyl(*C_HOLE, 2.1, Z_TOP - 1, 1))
for x, y in NUTS:
    lid = lid.cut(cyl(x, y, NUT_R, -NUT_DEPTH, 1))
for x0 in (22.5, 50.5):                                  # lead windows under the inner slits, at the top-side strip
    lid = lid.cut(box(x0, x0 + 6.0, 92.0, TY1 - WALL, Z_TOP - 1, 1))
lid = clean(lid)

# ---------------------------------------------------------------- key washers (top of deck)
def washer(p, plate_x):
    x, y = p
    w = box(plate_x[0], plate_x[1], y - 3.5, y + 4.5, DECK_T, DECK_T + 1.6)
    sx0 = 11.5 if x < 40 else 63.5
    w = w.fuse(box(sx0 + 0.25, sx0 + 3.75, 99.8, y + 4.0, DECK_T - 1.5, DECK_T))
    return clean(w.cut(cyl(x, y, CLR_D / 2, 0, 5)))
wA, wB = washer(PA, (10.0, 16.0)), washer(PB, (63.0, 69.0))

# ---------------------------------------------------------------- envelopes
BZ = Z_FT + RIB_H
bms = box(BMS[0], BMS[1], BMS[2], BMS[3], BZ, BZ + BMS_PCB).fuse(
      box(BMS[0] + 8.5, BMS[1] - 8.5, BMS[2] + 1.0, BMS[3] - 1.0, BZ + BMS_PCB - 0.01, BZ + BMS_H))
bms_max = box(BMS[0], BMS[1], BMS[2], BMS[3], BZ, BZ + BMS_H)     # whole board at the tallest part's height
pads = Part.makeCompound([cyl(BMS[0] + v, BMS[2] + u, 2.6, BZ + BMS_PCB, BZ + BMS_PCB + 0.5) for v, u in PADS.values()])
solder_under = Part.makeCompound([cyl(BMS[0] + v, BMS[2] + u, 2.6, BZ - 0.9, BZ) for v, u in PADS.values()])
chg = box(CHG_X0, CHG_X1, CH_Y0, BOARD_Y1, Z_FT, Z_FT + CHG_PCB).fuse(
      box(CHG_X0 + 0.5, CHG_X1 - 0.5, CH_Y0 + 3.0, BOARD_Y1 - 2.0, Z_FT + CHG_PCB - 0.01, Z_FT + CHG_T)).fuse(
      box(CHG_XC - PORT_W / 2, CHG_XC + PORT_W / 2, BOARD_Y1 - 6.0, PORT_Y, Z_FT + CHG_PCB - 0.01, Z_FT + CHG_T))
chg_max = box(CHG_X0, CHG_X1, CH_Y0, BOARD_Y1, Z_FT, Z_FT + CHG_T)         # whole footprint at the tallest height
PLUG_ZC = Z_FT + CHG_PCB + PORT_H / 2
plug = box(CHG_XC - 6.3, CHG_XC + 6.3, PORT_Y, PORT_Y + 25.0, PLUG_ZC - 3.5, PLUG_ZC + 3.5)   # USB-C overmold 12.6 x 7 x 25 ASSUMED
screwA = cyl(*PA, SCREW_D / 2, DECK_T + 1.6 - 10.0, DECK_T + 1.6)
screwB = cyl(*PB, SCREW_D / 2, DECK_T + 1.6 - 10.0, DECK_T + 1.6)
screwC = cyl(*C_PILOT, SCREW_D / 2, C_HEAD_Z, C_HEAD_Z + 8.0)

# ---------------------------------------------------------------- checks
def vol(a, b):
    return round(a.common(b).Volume, 3)
asm = tray.fuse(lid)
rep = {"inputs": {"motor_gap_Y": [GAP_R, GAP_F], "motor_top_Z": MOTOR_TOP_Z, "bms": [BMS_L, BMS_W, BMS_H], "charger": [CHG_L, CHG_W, CHG_T]},
       "size_mm": {}, "interference_mm3": {}, "clearance_mm": {}, "fit": {}}
for n, s in (("tray", tray), ("lid", lid)):
    bb = s.BoundBox
    rep["size_mm"][n] = [round(bb.XLength, 1), round(bb.YLength, 1), round(bb.ZLength, 1)]
    rep["solids_" + n] = len(s.Solids)
ctx = {"deck": deck, "motor_front": motor_f, "motor_rear": motor_r, "skirts": skirts, "mast_spigot": spigot,
       "hex_nuts": nuts, "rail_nut_and_screw": rail_hw, "mast_base_screw_tips": tips, "rail_foot_L": rail_foot_L}
for n, s in (("tray", tray), ("lid", lid)):
    for m, c in ctx.items():
        rep["interference_mm3"]["%s_vs_%s" % (n, m)] = vol(s, c)
rep["interference_mm3"]["tray_vs_lid"] = vol(tray, lid)
for m in ("motor_front", "motor_rear", "skirts", "rail_nut_and_screw", "mast_spigot", "mast_base_screw_tips"):
    rep["clearance_mm"]["cassette_to_" + m] = round(asm.distToShape(ctx[m])[0], 2)
for n, w in (("washerA", wA), ("washerB", wB)):
    for m, c in (("deck", deck), ("holder", holder), ("mast_base_bbox", mast_base)):
        rep["interference_mm3"]["%s_vs_%s" % (n, m)] = vol(w, c)
for n, s in (("bms", bms), ("bms_max_envelope", bms_max), ("solder_under_pads", solder_under), ("charger", chg), ("charger_max_envelope", chg_max), ("usb_c_plug", plug)):
    rep["fit"][n + "_vs_tray_lid_mm3"] = [vol(s, tray), vol(s, lid)]
rep["fit"]["plug_vs_deck_skirts_motor_mm3"] = [vol(plug, deck), vol(plug, skirts), vol(plug, motor_f)]
rep["fit"]["plug_vs_tips_spigot_mm3"] = [vol(plug, tips), vol(plug, spigot)]
rep["fit"]["charger_port_face_Y"] = PORT_Y
rep["fit"]["charger_play_mm"] = {"x_each_side": 0.2, "headroom_charger_top_to_lid": round(Z_TOP - (Z_FT + CHG_T), 2),
                                 "board_front_to_plate": round(PLATE_Y0 - BOARD_Y1, 2)}
rep["fit"]["port_beyond_plate_mm"] = round(PORT_Y - PLATE_Y1, 2)
rep["fit"]["port_beyond_deck_front_edge_mm"] = round(PORT_Y - 140.0, 2)
rep["fit"]["board_end_backed_by_plate_each_side_mm"] = round((CHG_W - (PORT_HOLE[1] - PORT_HOLE[0])) / 2, 2)
rep["fit"]["plug_clearance_mm"] = {"front_motor": round(plug.distToShape(motor_f)[0], 2), "skirts": round(plug.distToShape(skirts)[0], 2),
                                   "mast_tips": round(plug.distToShape(tips)[0], 2), "spigot": round(plug.distToShape(spigot)[0], 2)}
rep["fit"]["charger_max_envelope_to_mast_tips_mm"] = round(chg_max.distToShape(tips)[0], 2)
rep["fit"]["pod_to_front_motor_end_X_mm"] = round(POD_X0 - MF_X1, 2)
rep["fit"]["pod_to_right_skirt_X_mm"] = round(SKIRT_R - POD_X1, 2)
rep["fit"]["boss_B_to_charger_rear_end_mm"] = round(CH_Y0 - (PB[1] + BOSS_R), 2)
nut_models = [cyl(x, y, 3.5, -4.0, 0) for x, y in NUTS]
rep["fit"]["nut_to_cup_clearance_mm"] = [round(n.distToShape(lid)[0], 2) for n in nut_models]
rep["fit"]["cup_bottom_to_tallest_BMS_part_mm"] = round(-(NUT_DEPTH + CUP_WALL) - (BZ + BMS_H), 2)
rep["fit"]["lid_underside_to_tallest_BMS_part_mm"] = round(Z_TOP - (BZ + BMS_H), 2)
cups = [cyl(x, y, CUP_R, -(NUT_DEPTH + CUP_WALL), Z_TOP) for x, y in NUTS]
rep["fit"]["cup_to_pad_gap_in_plan_mm"] = {k: round(min(((BMS[0] + v - x) ** 2 + (BMS[2] + u - y) ** 2) ** 0.5 - CUP_R - 2.6
                                                        for x, y in NUTS), 2) for k, (v, u) in PADS.items()}
for n, s in (("screwA", screwA), ("screwB", screwB)):
    rep["fit"][n + "_vs_deck_lid_washer_tray"] = [vol(s, deck), vol(s, lid), vol(s, wA.fuse(wB)), vol(s, tray)]
rep["fit"]["screwC_vs_tray_lid_mm3"] = [vol(screwC, tray), vol(screwC, lid)]
rep["fit"]["screwC_tip_below_deck_top_mm"] = round(DECK_T - (C_HEAD_Z + 8.0), 2)
rep["depth_below_deck_mm"] = {"bms_box": -Z_BOT, "charger_pod": -Z_BOT}
rep["free_space_left_mm"] = {
    "between_rear_motor_and_box_Y": [GAP_R, round(TY0, 1)],
    "under_box_from_Z": Z_BOT,
    "pod_X": [POD_X0, round(POD_X1, 1)],
    "rear_left_pocket": "only the 4 mm web + C pad (X 12.5-19.5)"}
sweep = {}
for mt in (0.0, -1.0):
    z = mt - MOTOR_D / 2
    mf = cylx(4.5, MF_X1, GAP_F + MOTOR_D / 2, z, MOTOR_D / 2)
    mr = cylx(34.5, 74.5, GAP_R - MOTOR_D / 2, z, MOTOR_D / 2)
    sweep[str(mt)] = [round(asm.distToShape(mf)[0], 2), round(asm.distToShape(mr)[0], 2)]
rep["motor_top_sweep_clear_front_rear_mm"] = sweep

# ---------------------------------------------------------------- export
def mesh(s, fn):
    MeshPart.meshFromShape(Shape=s, LinearDeflection=0.02, AngularDeflection=0.2).write(str(fn))

def to_bed(s, flip=False):
    c = s.copy()
    if flip:
        c.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    bb = c.BoundBox
    c.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
    return c

mesh(to_bed(tray), OUT / "stl" / "Charge_Cassette_Tray_v4.stl")
mesh(to_bed(lid, flip=True), OUT / "stl" / "Charge_Cassette_Lid_v4.stl")
mesh(to_bed(wA.fuse(wB.translated(V(-55, 14, 0))), flip=True), OUT / "stl" / "Charge_Cassette_Key_Washers_x2_v4.stl")
rep["print_bboxes_mm"] = {}
for n, s in (("tray", to_bed(tray)), ("lid", to_bed(lid, True))):
    bb = s.BoundBox
    rep["print_bboxes_mm"][n] = [round(bb.XLength, 1), round(bb.YLength, 1), round(bb.ZLength, 1)]
for n, s in dict(tray=tray, lid=lid, washerA=wA, washerB=wB, bms=bms, pads=pads, charger=chg, plug=plug, screwA=screwA,
                 screwB=screwB, screwC=screwC, holder=holder, mast_base=mast_base, **ctx).items():
    mesh(s, OUT / "context" / (n + ".stl"))
doc = A.newDocument("ChargeCassetteV4")
for n, s in dict(Tray=tray, Lid=lid, WasherA=wA, WasherB=wB, Ref_Deck=deck, Ref_MotorFront=motor_f,
                 Ref_MotorRear=motor_r, Ref_BMS=bms, Ref_Charger=chg, Ref_USB_Plug=plug).items():
    doc.addObject("Part::Feature", n).Shape = s
doc.saveAs(str(OUT / "Charge_Cassette_v4.FCStd"))
geo = {"bms_envelope": [BMS[0], BMS[1], BMS[2], BMS[3], Z_FT, Z_FT + BMS_H], "charger_envelope": list(CH),
       "bms_pads_deck_XY": {k: [round(BMS[0] + v, 1), round(BMS[2] + u, 1)] for k, (v, u) in PADS.items()},
       "port_face_Y": PORT_Y, "lead_windows": [[22.5, 28.5, 92.0, TY1 - WALL], [50.5, 56.5, 92.0, TY1 - WALL]],
       "charger_lead_notch": [NOTCH[0], NOTCH[1], TY1 - WALL, TY1, NOTCH[2], Z_TOP],
       "pod": [POD_X0, POD_X1, TY1, PLATE_Y1], "charger_board_Y": [CH_Y0, BOARD_Y1], "mast_tips": TIPS_XY}
(OUT / "cassette_geometry.json").write_text(json.dumps(geo, indent=1))
(OUT / "validation.json").write_text(json.dumps(rep, indent=1))
print("CASSETTE_REPORT", json.dumps(rep), flush=True)
