# Labelled sheet for the V3 third deck r3 (2026-12-10). python3 label_r3.py
import json
from PIL import Image, ImageDraw, ImageFont
D = "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/third-deck-rear-sensor-20261210/"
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
LEG = {1: "THIRD DECK, now one deck: front sensor to the main deck's back edge (Z114-118), linked by a half-lap at the mast",
       2: "S3 back on the main deck at its V2 spot (fit-confirmed). 21 mm under the third deck; window above its connectors",
       3: "MAIN DECK: left wing dropped, rear tongue gone. Right wing kept for the power board (open question)",
       4: "Rear pillars on the main deck's back corners (82 mm span to the cradle pillars)",
       5: "Lap joint each side of the neck: 2 x M3 into heat-sets each side (4 total). Goes on round the neck, head on",
       6: "REAR ULTRASONIC in a pocket in the deck's rear end, face 6 mm under the plate, tilted 27 deg rearward",
       7: "Red = floor behind the tracks. Beam sees the 79 mm strip between them; ~0 % behind the tracks themselves",
       8: "Beam: first floor echo 25 mm behind the rear-wheel contact; clears every solid part",
       9: "Sensor hub 37 x 60 back beside the S3 (25 Nov spot)"}
CALL = {"r3_front_right": [(1, "deckF"), (3, "pwr"), (9, "hub")],
        "r3_rear_left": [(1, "tdR"), (2, "s3"), (4, "pil"), (6, "usR"), (7, "needR"), (8, "spotR")],
        "r3_side": [(1, "tdR"), (2, "s3"), (6, "usR"), (8, "spotR"), (5, "lap")],
        "r3_top": [(1, "deckT"), (3, "pwr"), (6, "usR"), (7, "needR"), (5, "lap")]}
TITLE = {"r3_front_right": "From the front right (head hidden)", "r3_rear_left": "From behind, left",
         "r3_side": "Side, right half cut away (front at right)", "r3_top": "Top (front at the top)"}
W, H = 1100, 800
sheet = Image.new("RGB", (2 * W + 60, 2 * H + 720), "white")
d = ImageDraw.Draw(sheet)
d.text((30, 20), "Gladiator V3 experimental: THIRD DECK r3 (10 Dec)",
       font=FB, fill=(0, 0, 0))
d.text((30, 75), "Concept massing, not for print. Started from MASTER MODEL/Experimental (read only); saved in cad/body-v3/archive/third-deck-rear-sensor-20261210/",
       font=FT, fill=(90, 90, 90))
for i, name in enumerate(("r3_front_right", "r3_rear_left", "r3_side", "r3_top")):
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
cv = J["coverage"]
d.text((30, y + 10), "Answer: the third deck has to reach the main deck's back edge, 119 mm behind the mast centre (shorter and the S3 / deck edge "
       "block the beam; 113 mm is the bare minimum).", font=FT, fill=(0, 0, 0))
d.text((30, y + 42), f"Rear floor spot Y {cv['Rear_floor_spot_Y']}  |  between the tracks {cv['Rear']['Need_Rear_between']} %  |  behind each track "
       f"{cv['Rear']['Need_Rear_L']} / {cv['Rear']['Need_Rear_R']} %  |  front unchanged {cv['Front']['Need_Front_L']} % per track zone",
       font=FT, fill=(0, 0, 0))
sheet.save(D + "V3_ThirdDeck_r3_sheet.png")
print("sheet saved")
