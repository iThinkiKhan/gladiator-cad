"""Charging cassette v3 under the lower deck (2026-12-05, Claude). Resized to the parts Jim received.

Jim, 2026-12-05: "a1 - L 60mm W 45mm a2 - bare board .9mm back is flat - highest component on the top with the board
included is 3.2mm. No wiring is attached yet. a4 L - 38.5 with usb c port protrousion, 36.7 without. W 18mm - tallest
part is charger, 4.09 including board, .95 bare board thickness. Bottom side flat." Then: "Yes, rebuild the cassette
with the new BMS and charger sizes".

Changes from v2:
- Charger slot 4.6 (was 6.7). Fin 7.8 wide (was 9.9), right face unchanged, so the front motor end gets 6.0 (was 3.9).
- The charger's port overhangs its board by 1.8: a front plate backs the board end and the port passes through it.
- Wire reliefs at the charger's output end (rear of the fin) and one LED window.
- BMS solder pads are on its two 45 ends (his photos): it sits on two low ribs so solder tails clear the floor, with
  the 4.2 / - / + / 16.8 end to the RIGHT (charger side). Wires leave the pads upward and run over the board.
- The two hex nuts are now covered by closed cups under the lid, so no deck metal is open inside the BMS box.

Frame (measurements/chassis.md): X 0 left .. 79 right, Y 0 rear .. 140 front, deck underside Z 0, deck top Z 2.

Run on cad-lab:  QT_QPA_PLATFORM=offscreen freecadcmd -c "exec(open('build_charge_cassette_v3.py').read())"
"""
import json
from pathlib import Path
import FreeCAD as A, Part, MeshPart

OUT = Path("/home/buralien/projects/gladiator-cad/cad/battery-cassette/charge-cassette-v3-20261205")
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
# charger on edge, port forward, flat back to the left, parts facing the right skirt.
# Slot X 52.1-56.7: 6.0 off the front motor end, 1.9 off the mast-base screw tip at (61.2, 111).
CHG_T, CHG_W, CHG_L = 4.09, 18.0, 38.5          # Jim 2026-12-05; length includes the port
CHG_PCB, CHG_BOARD_L = 0.95, 36.7
SL_X1 = 56.7
SL_X0 = SL_X1 - 4.6
CH = (SL_X0 + 0.2, SL_X0 + 0.2 + CHG_T, TY1 + 0.3, TY1 + 0.3 + CHG_L, Z_TOP - 0.4 - CHG_W, Z_TOP - 0.4)
CH_ZC = (CH[4] + CH[5]) / 2
BOARD_Y1 = CH[2] + CHG_BOARD_L                  # board front end 138.5
PORT_Y = CH[3]                                  # port face 140.3, 0.3 past the deck front edge
PORT_W = 8.94                                   # USB-C receptacle width, standard part; centred on the board (photo)
PLATE_Y0, PLATE_T = BOARD_Y1 + 0.2, 1.2         # front plate: backs the board end, port passes through
PLATE_Y1 = PLATE_Y0 + PLATE_T
PORT_HOLE = (CH[0] + 0.55, SL_X1, CH_ZC - (PORT_W + 0.5) / 2, CH_ZC + (PORT_W + 0.5) / 2)
FIN = (SL_X0 - WALL, SL_X1 + WALL, TY1, PLATE_Y1, CH[4] - 0.3 - FLOOR, Z_TOP)   # Z -22.3 .. -2
RELIEF_Y = TY1 + 5.0                            # output end: open right side and floor for the two charger wires
BACK_RELIEF = 0.6                               # in the left wall, for solder under the output pads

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
# charger wires: notch in the tray front wall, starting beyond the board's own thickness so the wall still backs it
NOTCH = (CH[0] + CHG_PCB + 0.25, SL_X1 + 1.1, -8.0)
tray = tray.cut(box(NOTCH[0], NOTCH[1], TY1 - WALL - 1, TY1 + 1, NOTCH[2], Z_TOP + 0.1))
tray = clean(tray)

# ---------------------------------------------------------------- lid + charger fin, printed lid-top down
lid = box(TX0, TX1, TY0, TY1, Z_TOP, 0).fuse(box(C_PAD[0], C_PAD[1], C_PAD[2], TY0 + 0.01, Z_TOP, 0))
lid = lid.fuse(box(FIN[0], FIN[1], TY1 - 0.01, PLATE_Y1, Z_TOP, 0))
fin = box(*FIN).cut(box(SL_X0, SL_X1, TY1 - 1, PLATE_Y0, CH[4] - 0.3, Z_TOP + 0.5))
fin = fin.cut(box(PORT_HOLE[0], PORT_HOLE[1], PLATE_Y0 - 0.1, PLATE_Y1 + 1, PORT_HOLE[2], PORT_HOLE[3]))
# output end: right wall and floor open over the first 5 mm; the left wall (board back) is relieved for solder
fin = fin.cut(box(CH[0] + CHG_PCB, FIN[1] + 1, TY1 - 1, RELIEF_Y, FIN[4] - 1, Z_TOP))
fin = fin.cut(box(SL_X0, FIN[1] + 1, TY1 - 1, RELIEF_Y, FIN[4] - 1, CH[4] - 0.29))
fin = fin.cut(box(SL_X0 - BACK_RELIEF, SL_X0 + 0.01, TY1 - 1, RELIEF_Y - 1.0, CH[4] - 0.3, Z_TOP))
WINDOWS = (108.0, 118.0, 128.0)
for y0 in WINDOWS:                                       # vent windows, both walls
    fin = fin.cut(box(FIN[0] - 1, FIN[1] + 1, y0, y0 + 7.0, -17.0, -6.0))
fin = fin.cut(box(SL_X1 - 0.1, FIN[1] + 1, 108.0, 115.0, CH[4] + 0.9, -16.9))    # LED window reaches lower; wall strip carries the floor
lid = lid.fuse(fin)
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
chg = box(CH[0], CH[0] + CHG_PCB, CH[2], BOARD_Y1, CH[4], CH[5]).fuse(
      box(CH[0] + CHG_PCB - 0.01, CH[1], CH[2] + 6.0, BOARD_Y1 - 8.0, CH[4] + 0.6, CH[5] - 0.6)).fuse(
      box(CH[0] + CHG_PCB - 0.01, CH[1], BOARD_Y1 - 6.0, PORT_Y, CH_ZC - PORT_W / 2, CH_ZC + PORT_W / 2))
PLUG_XC = CH[0] + (CHG_PCB + CHG_T) / 2
plug = box(PLUG_XC - 3.5, PLUG_XC + 3.5, PORT_Y, PORT_Y + 25.0, CH_ZC - 6.3, CH_ZC + 6.3)   # USB-C overmold 7 x 12.6 x 25 ASSUMED
screwA = cyl(*PA, SCREW_D / 2, DECK_T + 1.6 - 10.0, DECK_T + 1.6)
screwB = cyl(*PB, SCREW_D / 2, DECK_T + 1.6 - 10.0, DECK_T + 1.6)
screwC = cyl(*C_PILOT, SCREW_D / 2, C_HEAD_Z, C_HEAD_Z + 8.0)

# ---------------------------------------------------------------- checks
def vol(a, b):
    return round(a.common(b).Volume, 3)
asm = tray.fuse(lid)
rep = {"inputs": {"motor_gap_Y": [GAP_R, GAP_F], "motor_top_Z": MOTOR_TOP_Z, "bms": [BMS_L, BMS_W, BMS_H], "charger": [CHG_L, CHG_W, CHG_T]},
       "size_mm": {}, "interference_mm3": {}, "clearance_mm": {}, "fit": {}}
for n, s in (("tray", tray), ("lid_with_fin", lid)):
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
for n, s in (("bms", bms), ("bms_max_envelope", bms_max), ("solder_under_pads", solder_under), ("charger", chg), ("usb_c_plug", plug)):
    rep["fit"][n + "_vs_tray_lid_mm3"] = [vol(s, tray), vol(s, lid)]
rep["fit"]["plug_vs_deck_skirts_motor_mm3"] = [vol(plug, deck), vol(plug, skirts), vol(plug, motor_f)]
rep["fit"]["charger_port_face_Y"] = PORT_Y
rep["fit"]["charger_play_mm"] = {"x": round(SL_X1 - SL_X0 - CHG_T, 2), "z": round(Z_TOP - (CH[4] - 0.3) - CHG_W, 2),
                                "rear_to_tray_wall": round(CH[2] - TY1, 2), "board_front_to_plate": round(PLATE_Y0 - BOARD_Y1, 2)}
rep["fit"]["port_beyond_plate_mm"] = round(PORT_Y - PLATE_Y1, 2)
rep["fit"]["board_end_backed_by_plate_each_side_mm"] = round((CHG_W - (PORT_HOLE[3] - PORT_HOLE[2])) / 2, 2)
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
rep["depth_below_deck_mm"] = {"bms_box": -Z_BOT, "charger_fin": -FIN[4]}
rep["free_space_left_mm"] = {
    "between_rear_motor_and_box_Y": [GAP_R, round(TY0, 1)],
    "under_box_from_Z": Z_BOT,
    "front_right_pocket_X_free": [FIN[1], SKIRT_R],
    "front_motor_end_to_fin_X": round(FIN[0] - MF_X1, 2),
    "fin_width": round(FIN[1] - FIN[0], 2),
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

mesh(to_bed(tray), OUT / "stl" / "Charge_Cassette_Tray_v3.stl")
mesh(to_bed(lid, flip=True), OUT / "stl" / "Charge_Cassette_Lid_Fin_v3.stl")
mesh(to_bed(wA.fuse(wB.translated(V(-55, 14, 0))), flip=True), OUT / "stl" / "Charge_Cassette_Key_Washers_x2_v3.stl")
rep["print_bboxes_mm"] = {}
for n, s in (("tray", to_bed(tray)), ("lid_fin", to_bed(lid, True))):
    bb = s.BoundBox
    rep["print_bboxes_mm"][n] = [round(bb.XLength, 1), round(bb.YLength, 1), round(bb.ZLength, 1)]
for n, s in dict(tray=tray, lid=lid, washerA=wA, washerB=wB, bms=bms, pads=pads, charger=chg, plug=plug, screwA=screwA,
                 screwB=screwB, screwC=screwC, holder=holder, mast_base=mast_base, **ctx).items():
    mesh(s, OUT / "context" / (n + ".stl"))
doc = A.newDocument("ChargeCassetteV3")
for n, s in dict(Tray=tray, Lid_Fin=lid, WasherA=wA, WasherB=wB, Ref_Deck=deck, Ref_MotorFront=motor_f,
                 Ref_MotorRear=motor_r, Ref_BMS=bms, Ref_Charger=chg, Ref_USB_Plug=plug).items():
    doc.addObject("Part::Feature", n).Shape = s
doc.saveAs(str(OUT / "Charge_Cassette_v3.FCStd"))
geo = {"bms_envelope": [BMS[0], BMS[1], BMS[2], BMS[3], Z_FT, Z_FT + BMS_H], "charger_envelope": list(CH),
       "bms_pads_deck_XY": {k: [round(BMS[0] + v, 1), round(BMS[2] + u, 1)] for k, (v, u) in PADS.items()},
       "port_face_Y": PORT_Y, "lead_windows": [[22.5, 28.5, 92.0, TY1 - WALL], [50.5, 56.5, 92.0, TY1 - WALL]],
       "charger_lead_notch": [NOTCH[0], NOTCH[1], TY1 - WALL, TY1, NOTCH[2], Z_TOP]}
(OUT / "cassette_geometry.json").write_text(json.dumps(geo, indent=1))
(OUT / "validation.json").write_text(json.dumps(rep, indent=1))
print("CASSETTE_REPORT", json.dumps(rep), flush=True)
