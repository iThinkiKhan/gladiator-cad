# Labelled sheet for V3 r6 real model (2026-12-11). python3 label_r6.py
import json
from PIL import Image, ImageDraw, ImageFont
D = "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/r6-real-model-20261211/"
J = json.load(open(D + "shots.json"))
f = "/usr/share/fonts/truetype/dejavu/DejaVuSans"
F, FB, FS, FT = (ImageFont.truetype(f + ".ttf", 25), ImageFont.truetype(f + "-Bold.ttf", 40),
                 ImageFont.truetype(f + "-Bold.ttf", 24), ImageFont.truetype(f + ".ttf", 22))
COL = {1: (200, 110, 10), 2: (30, 110, 140), 3: (80, 110, 50), 4: (120, 80, 160), 5: (170, 40, 150), 6: (40, 40, 40),
       7: (200, 40, 40), 8: (20, 90, 40)}
LEG = {1: "P1 FRAME (replaces both rails + mast base): 4 x M3 at the V2 rail feet, 6 x M2 at the chassis pilots, mast cross-bolt",
       2: "P2 HULL TOP: one print 179 x 152.5 x 4; 16 x M2 down into the frame + sponsons; S3 bosses (V2 pattern); 6 wire passes",
       3: "P8 SPONSONS: fender floor down; solid noses; 5 corner/mid columns with M2 heat-sets; 3 tabs bolt into the rails",
       4: "P9 DRIVER BRACKETS x4: arm on the board strip (M3 + nyloc, slotted), foot on the hull top; front feet share the column screw",
       5: "VL53L1X x4 in nose slots, slid in from the bay; window cone; tilt 20.3 deg, beams clear (board is a placeholder)",
       6: "S3 at its V2 spot on 4 printed standoff bosses with M2 heat-sets",
       7: "Mast cross-bolt M3 x 25 through the low socket (Jim: \"Low socket only\"); 8 mm tool holes in both legs",
       8: "Rail heat-sets (M2, sideways) at the V2 shell hard-point spots: Y 21.9 / 58.9 / 100 (Jim: \"Bolt into rails\")"}
CALL = {"r6_front_right": [(2, "hullR"), (3, "spR"), (4, "brkF"), (5, "tofRF"), (6, "s3")],
        "r6_rear_left": [(2, "hullR"), (3, "spL"), (4, "brk"), (5, "tofLR")],
        "r6_frame_sponson": [(3, "colR")],
        "r6_frame_alone": [(7, "toolR")]}
TITLE = {"r6_front_right": "From the front right", "r6_rear_left": "From behind, left",
         "r6_frame_sponson": "Hull top off: sponson bays, heat-set columns (3), tab screws in the inner wall",
         "r6_frame_alone": "Frame, right side: the 3 small holes = rail heat-sets (8); bolt access (7)"}
W, H = 1100, 780
sheet = Image.new("RGB", (2 * W + 60, 2 * H + 660), "white")
d = ImageDraw.Draw(sheet)
d.text((30, 20), "Gladiator V3 experimental r6 (11 Dec): real model, master candidate", font=FB, fill=(0, 0, 0))
d.text((30, 75), "Built from MASTER MODEL/Experimental (read only, untouched). Candidate file in cad/body-v3/archive/r6-real-model-20261211/",
       font=FT, fill=(90, 90, 90))
for i, name in enumerate(CALL):
    s = J["shots"][name]
    im = Image.open(s["file"]).convert("RGB")
    sw, sh = s["size"]
    bb = Image.eval(im, lambda v: 255 - v).getbbox() or (0, 0, sw, sh)
    bb = (max(0, bb[0] - 40), max(0, bb[1] - 40), min(sw, bb[2] + 40), min(sh, bb[3] + 40))
    crop = im.crop(bb)
    k = min(W / crop.width, (H - 50) / crop.height)
    crop = crop.resize((int(crop.width * k), int(crop.height * k)))
    ox, oy = 30 + (i % 2) * (W + 20), 120 + (i // 2) * (H + 10)
    d.text((ox, oy), TITLE[name], font=FS, fill=(0, 0, 0))
    ix, iy = ox + (W - crop.width) // 2, oy + 45
    sheet.paste(crop, (ix, iy))
    used = []
    for n, key in CALL[name]:
        p = s["pts"].get(key)
        if not p:
            continue
        x = ix + (p[0] - bb[0]) * k
        y = iy + ((sh - p[1]) - bb[1]) * k
        if not (ix <= x <= ix + crop.width and iy <= y <= iy + crop.height):
            continue
        lx, ly = x + 55, y - 55
        for ux, uy in used:
            if abs(ux - lx) < 50 and abs(uy - ly) < 50:
                ly += 60
        used.append((lx, ly))
        c = COL[n]
        d.line([(x, y), (lx, ly)], fill=c, width=3)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
        d.ellipse([lx - 22, ly - 22, lx + 22, ly + 22], fill="white", outline=c, width=4)
        d.text((lx - 8, ly - 15), str(n), font=FS, fill=c)
y = 120 + 2 * (H + 10) + 10
for n, txt in LEG.items():
    c = COL[n]
    d.ellipse([30, y, 70, y + 40], fill="white", outline=c, width=4)
    d.text((43, y + 6), str(n), font=FS, fill=c)
    d.text((85, y + 6), txt, font=F, fill=(0, 0, 0))
    y += 50
d.text((30, y + 10), f"Checks: no clashes; {len(J['inserts'])} heat-sets all with 1 mm wall; every print fits 220 x 220. "
       "Placeholders: VL53L1X board, power board + hub holes, BTS7960 hole pitch (slotted).", font=FT, fill=(0, 0, 0))
sheet.save(D + "V3_r6_sheet.png")
print("sheet saved")
