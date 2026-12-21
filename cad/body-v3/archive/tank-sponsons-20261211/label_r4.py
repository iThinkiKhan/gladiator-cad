# Labelled sheet for the V3 third deck r3 (2026-12-10). python3 label_r3.py
import json
from PIL import Image, ImageDraw, ImageFont
D = "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/tank-sponsons-20261211/"
J = json.load(open(D + "shots.json"))
try:
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
    FB = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40)
    FS = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
    FT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
except Exception:
    F = FB = FS = FT = ImageFont.load_default()
COL = {1: (40, 120, 80), 2: (40, 40, 40), 3: (30, 110, 140), 4: (120, 80, 160), 5: (200, 40, 40), 6: (30, 70, 160),
       7: (180, 40, 40), 8: (20, 110, 170), 9: (150, 110, 20)}
LEG = {1: "THIRD DECK (from r3): one deck, front sensor to the hull's back edge, linked by a half-lap at the mast",
       2: "S3 on the deck at its V2 spot, 21 mm under the third deck",
       3: "HULL TOP: full width over both tracks (179 x 152, one print); it is the lid of both sponsons",
       4: "SPONSON bays over each track: 45 x 148 x 38 mm inside, ~254 cm3 a side; fender floor 7 mm over the track top",
       5: "Driver wedges: hull top and sponson ceilings are cut round them (they dip to Z 50.1)",
       6: "Rear ultrasonic as r3 (27 deg, 119 mm behind the mast); beam clears the sponsons",
       7: "Red = floor behind the tracks (centre sensor: 0 %; a sensor in each sponson's rear end could see ~54 %)",
       8: "Power board on the hull top over the right track (where the wing was); left side over the track now free"}
CALL = {"r4_front_right": [(4, "spR"), (8, "pwr"), (1, "deckT")],
        "r4_rear_left": [(1, "tdR"), (3, "hullL"), (4, "spL"), (6, "usR"), (7, "needR")],
        "r4_bays_open": [(4, "spL"), (4, "spR"), (5, "drv")],
        "r4_top": [(3, "hullL"), (8, "pwr"), (6, "usR"), (7, "needR")]}
TITLE = {"r4_front_right": "From the front right (head hidden)", "r4_rear_left": "From behind, left",
         "r4_bays_open": "Hull top and decks lifted off: both sponson bays", "r4_top": "Top (front at the top)"}
W, H = 1100, 800
sheet = Image.new("RGB", (2 * W + 60, 2 * H + 720), "white")
d = ImageDraw.Draw(sheet)
d.text((30, 20), "Gladiator V3 experimental r4: TANK SPONSONS (11 Dec)",
       font=FB, fill=(0, 0, 0))
d.text((30, 75), "Concept massing, not for print. Built on third deck r3 (master opened read only); saved in cad/body-v3/archive/tank-sponsons-20261211/",
       font=FT, fill=(90, 90, 90))
for i, name in enumerate(("r4_front_right", "r4_rear_left", "r4_bays_open", "r4_top")):
    s = J["shots"][name]
    im = Image.open(s["file"]).convert("RGB")
    sw, sh = s["size"]
    bb = Image.eval(im, lambda v: 255 - v).getbbox() or (0, 0, sw, sh)
    pad = 60
    bb = (max(0, bb[0] - pad), max(0, bb[1] - pad), min(sw, bb[2] + pad), min(sh, bb[3] + pad))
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
        # screen coords from FreeCAD have origin bottom-left
        x = ix + (p[0] - bb[0]) * k
        y = iy + ((sh - p[1]) - bb[1]) * k
        lx, ly = x + 55, y - 55
        for ux, uy in used:
            if abs(ux - lx) < 50 and abs(uy - ly) < 50:
                ly += 60
        used.append((lx, ly))
        c = COL[n]
        d.line([(x, y), (lx, ly)], fill=c, width=3)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
        d.ellipse([lx - 22, ly - 22, lx + 22, ly + 22], fill="white", outline=c, width=4)
        d.text((lx - 8 if n < 10 else lx - 15, ly - 15), str(n), font=FS, fill=c)
y = 120 + 2 * (H + 10) + 10
for n, t in LEG.items():
    c = COL[n]
    d.ellipse([30, y, 70, y + 40], fill="white", outline=c, width=4)
    d.text((43, y + 6), str(n), font=FS, fill=c)
    d.text((85, y + 6), t, font=F, fill=(0, 0, 0))
    y += 50
bays = J["bays_cm3"]
d.text((30, y + 10), f"Space gained: two sponson bays, {bays['L']} + {bays['R']} cm3, plus the hull top over each track. Every piece fits the 220 x 220 bed and clears the solid parts;",
       font=FT, fill=(0, 0, 0))
d.text((30, y + 42), "only the R9 trial driver-feed wires D01-D04 cross the bay walls (they would route through the bays anyway).", font=FT, fill=(0, 0, 0))
sheet.save(D + "V3_Sponsons_r4_sheet.png")
print("sheet saved")
