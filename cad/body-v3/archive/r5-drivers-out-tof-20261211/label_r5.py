# Labelled sheet for V3 r5 (2026-12-11). python3 label_r5.py
import json
from PIL import Image, ImageDraw, ImageFont
D = "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/r5-drivers-out-tof-20261211/"
J = json.load(open(D + "shots.json"))
f = "/usr/share/fonts/truetype/dejavu/DejaVuSans"
F, FB, FS, FT = (ImageFont.truetype(f + ".ttf", 26), ImageFont.truetype(f + "-Bold.ttf", 40),
                 ImageFont.truetype(f + "-Bold.ttf", 24), ImageFont.truetype(f + ".ttf", 22))
COL = {1: (30, 110, 140), 2: (80, 110, 50), 3: (120, 80, 160), 4: (170, 40, 150), 5: (200, 100, 10), 6: (40, 40, 40),
       7: (20, 90, 40), 8: (200, 40, 40)}
t = J["tof"]
LEG = {1: "HULL TOP: plain full-width plate over both tracks, 179 x 152.5, one print; lid of both sponsons. Third deck GONE",
       2: f"SPONSONS over each track with sloped fender noses, 188 long (fits the bed); bay under the hull top {J['bays_cm3']['L']} cm3 each",
       3: "BTS7960 drivers moved out over the tracks: flat, fins UP in open air, held by the rear face on two end brackets each",
       4: f"VL53L1X ToF x4, one per track per end, in the nose ends 3 mm behind a window; face Z 40, tilted {t['L_rear']['tilt']} deg",
       5: f"ToF floor spots: near edge 25 mm beyond each end wheel's contact; {t['L_rear']['zone_cover_pct']} % of each track zone; beams hit nothing",
       6: "S3 at its V2 spot, now open from above (no deck over it)",
       7: "Power board on the hull top over the right track; hull top left-rear area free",
       8: "Red = floor ahead of / behind each track"}
CALL = {"r5_front_right": [(2, "spR"), (3, "drvR"), (4, "tofRF"), (5, "spotRF"), (7, "pwr")],
        "r5_rear_left": [(1, "hullR"), (2, "spL"), (4, "tofLR"), (5, "spotLR"), (6, "s3"), (3, "drvL")],
        "r5_side": [(4, "tofLR"), (4, "tofLF"), (5, "spotLR"), (2, "noseL")],
        "r5_top": [(3, "drvL"), (3, "drvR"), (6, "s3"), (7, "pwr"), (8, "spotRR")]}
TITLE = {"r5_front_right": "From the front right", "r5_rear_left": "From behind, left",
         "r5_side": "Side, right half cut away (front at right)", "r5_top": "Top (front at the top)"}
W, H = 1100, 800
sheet = Image.new("RGB", (2 * W + 60, 2 * H + 640), "white")
d = ImageDraw.Draw(sheet)
d.text((30, 20), "Gladiator V3 experimental r5 (11 Dec): tank hull, drivers out, 4 x VL53L1X", font=FB, fill=(0, 0, 0))
d.text((30, 75), "Concept massing, not for print. Built from MASTER MODEL/Experimental (read only); saved in cad/body-v3/archive/r5-drivers-out-tof-20261211/",
       font=FT, fill=(90, 90, 90))
for i, name in enumerate(("r5_front_right", "r5_rear_left", "r5_side", "r5_top")):
    s = J["shots"][name]
    im = Image.open(s["file"]).convert("RGB")
    sw, sh = s["size"]
    bb = Image.eval(im, lambda v: 255 - v).getbbox() or (0, 0, sw, sh)
    bb = (max(0, bb[0] - 60), max(0, bb[1] - 60), min(sw, bb[2] + 60), min(sh, bb[3] + 60))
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
d.text((30, y + 10), "Mast twist: low socket only (Jim) - M3 cross-bolt through the frame socket and the mast's existing hole, fitted before the "
       "sponsons", font=FT, fill=(0, 0, 0))
d.text((30, y + 42), "(see V3_r5_mast_bolt.png). Sponsons: hard points on the hull top (4 M3 each) and on the frame sides (2 tabs each). "
       "Open: VL53L1X board; I2C wiring.", font=FT, fill=(0, 0, 0))
sheet.save(D + "V3_r5_sheet.png")
print("sheet saved")

# ---- close-up of the mast cross-bolt ----
s = J["shots"]["r5_mast_bolt"]
im = Image.open(s["file"]).convert("RGB")
sw, sh = s["size"]
bb = Image.eval(im, lambda v: 255 - v).getbbox() or (0, 0, sw, sh)
crop = im.crop(bb)
k = min(1500 / crop.width, 1100 / crop.height)
crop = crop.resize((int(crop.width * k), int(crop.height * k)))
sh2 = Image.new("RGB", (max(crop.width + 60, 1700), crop.height + 380), "white")
d2 = ImageDraw.Draw(sh2)
d2.text((30, 20), "Mast twist lock, r5: low socket only", font=FB, fill=(0, 0, 0))
sh2.paste(crop, (30, 90))
for n, key in ((1, "toolL"), (2, "bolt"), (3, "mast")):
    p = s["pts"].get(key)
    if not p:
        continue
    x = 30 + (p[0] - bb[0]) * k
    y2 = 90 + ((sh - p[1]) - bb[1]) * k
    if not (0 < x < sh2.width and 90 < y2 < 90 + crop.height):
        continue
    c = COL[(1, 8, 6)[n - 1]]
    lx, ly = x - 90, y2 - 70
    d2.line([(x, y2), (lx, ly)], fill=c, width=3)
    d2.ellipse([x - 6, y2 - 6, x + 6, y2 + 6], fill=c)
    d2.ellipse([lx - 22, ly - 22, lx + 22, ly + 22], fill="white", outline=c, width=4)
    d2.text((lx - 8, ly - 15), str(n), font=FS, fill=c)
yy = 90 + crop.height + 20
for n, txt in ((1, "8 mm tool hole through each frame leg, on the bolt line (front-left view; the right side matches)"),
               (2, "M3 x 25 hidden inside: through the frame socket and the mast's existing 3.6 cross-hole, Z 13"),
               (2, "    head in a pocket on the left of the socket, nut in a pocket on the right (reached through the right leg)"),
               (3, "Mast tube unchanged. Fit the bolt before the sponsons go on; the V2 rails leave the line open (1 mm graze, check)")):
    c = COL[(1, 8, 6)[n - 1]]
    d2.ellipse([30, yy, 70, yy + 40], fill="white", outline=c, width=4)
    d2.text((43, yy + 6), str(n), font=FS, fill=c)
    d2.text((85, yy + 6), txt, font=F, fill=(0, 0, 0))
    yy += 55
d2.text((30, yy + 5), "Hull top, sponsons, drivers, tracks hidden. Concept massing.", font=FT, fill=(90, 90, 90))
sh2.save(D + "V3_r5_mast_bolt.png")
print("bolt sheet saved")
