import json, os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageChops

D = sys.argv[1]
J = json.load(open(os.path.join(D, "shots.json")))
F = "C:/Windows/Fonts/"
fT = ImageFont.truetype(F + "segoeuib.ttf", 44)
fH = ImageFont.truetype(F + "segoeuib.ttf", 30)
fN = ImageFont.truetype(F + "segoeuib.ttf", 26)
fL = ImageFont.truetype(F + "segoeui.ttf", 26)
fS = ImageFont.truetype(F + "segoeui.ttf", 23)
NUM = {"frame": 1, "socklo": 1, "grille": 1, "deck": 2, "spk": 3, "amp": 3, "cradle": 4, "half": 5, "spare": 5,
       "stalk": 6, "sw": 6, "spine": 7, "duct": 7, "riser": 7, "lift": 7, "s3": 8, "pwr": 9, "ina": 9, "hub": 10,
       "usF": 11, "usR": 11, "spotF": 11, "spotR": 11, "needF": 12, "needR": 12}
C = {1: (230, 130, 25), 2: (30, 130, 160), 3: (90, 60, 160), 4: (140, 100, 190), 5: (40, 160, 100), 6: (120, 80, 200),
     7: (200, 160, 0), 8: (40, 40, 45), 9: (25, 100, 50), 10: (230, 130, 25), 11: (25, 75, 160), 12: (190, 40, 40)}
cov = J["coverage"]
LEG = {1: "FRAME (1 print): replaces both rails + the printed mast base; low mast socket; speaker grille in the rear wall",
       2: "MAIN DECK (1 print, 175 x 160): solid, no hatch. The whole top (deck + cradles + half deck) lifts off to reach the cells",
       3: "REAR BAY (replaces the big pod): speaker, amp and fuse hang under the deck in the dead space behind the battery",
       4: "DRIVER CRADLES: the v5 wedges kept, plus 4 pillars that carry the half deck; boards + fins stay in open air",
       5: "HALF DECK (front, split at the mast): cut round the neck lug = HIGH MAST LOCK; front sensor; spare area on top",
       6: "REAR SENSOR STALK: slim post + arm, kept out of the beam; v2 switch box on the frame's rear face",
       7: "WIRE SPINE + LIFT-OFF STRIP: gutters, cross duct, drop to the mast window, power riser; one strip to unplug the top",
       8: "S3 on the left wing: top access, short run to the left gutter",
       9: "Power board + INA226 on the right wing: top access, short runs to both drivers",
       10: "Sensor hub, full 37 x 60, on the deck centre (IMU near the centre of gravity; no cut-down needed now)",
       11: "Ultrasonics high at both ends: front %.1f %%, rear %.1f %% of each track zone" % (cov["Front"]["Need_Front_L"], cov["Rear"]["Need_Rear_L"]),
       12: "Red = floor ahead of / behind each track the sensors should see"}


def panel(name, keys, title, h):
    im = Image.open(os.path.join(D, name + ".png")).convert("RGB")
    s = J["shots"][name]
    sx, sy = im.width / s["size"][0], im.height / s["size"][1]
    bb = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    dr = ImageDraw.Draw(im)
    used = []
    for k in keys:
        p = s["pts"].get(k)
        if not p:
            continue
        x, y = p[0] * sx, im.height - p[1] * sy
        dx, dy = x - cx, y - cy
        L = math.hypot(dx, dy) or 1
        lx, ly = x + dx / L * 95, y + dy / L * 95
        for ux, uy in used:                       # nudge away from earlier labels
            if math.hypot(lx - ux, ly - uy) < 44:
                ly += 46
        used.append((lx, ly))
        n = NUM[k]
        col = C[n]
        dr.line([(x, y), (lx, ly)], fill=col, width=3)
        dr.ellipse([x - 6, y - 6, x + 6, y + 6], fill=col)
        r = 21
        dr.ellipse([lx - r, ly - r, lx + r, ly + r], fill="white", outline=col, width=4)
        t = str(n)
        dr.text((lx - dr.textlength(t, font=fN) / 2, ly - 17), t, fill=col, font=fN)
    pad = 130
    crop = im.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.width, bb[2] + pad), min(im.height, bb[3] + pad)))
    crop = crop.resize((int(crop.width * h / crop.height), h), Image.LANCZOS)
    out = Image.new("RGB", (crop.width, crop.height + 44), "white")
    out.paste(crop, (0, 44))
    ImageDraw.Draw(out).text((10, 4), title, fill=(10, 10, 10), font=fH)
    return out


A = panel("m_front_right", ["frame", "deck", "cradle", "half", "spare", "hub", "usF", "spotF", "needF", "pwr", "spine"], "From the front right (head hidden)", 1000)
B = panel("m_rear_low", ["stalk", "sw", "usR", "spotR", "grille", "spk", "deck", "s3", "frame"], "From behind, low (rear bay through the grille)", 1000)
Cc = panel("m_side", ["half", "cradle", "frame", "socklo", "stalk", "usF", "usR", "duct", "lift"], "Side, right half cut away (front at right)", 900)
Dd = panel("m_top", ["s3", "pwr", "ina", "hub", "spine", "duct", "cradle", "half", "stalk"], "Top (front at the top)", 900)
W = max(A.width + B.width, Cc.width + Dd.width) + 90
y0 = 140
H = y0 + A.height + 30 + Cc.height + 40 + 12 * 40 + 200
sh = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(sh)
d.text((40, 24), "Gladiator V3: ONE-BODY MASSING STUDY r2 (4 Dec): no hatch, no big rear pod", fill=(0, 0, 0), font=fT)
d.text((40, 84), "Concept blocks only: sizes and places, no detail, not for print. Grey = kept as is (chassis, tracks, motors, "
       "cassette v2, battery, mast/neck/head, driver boards). Shell ignored for now.", fill=(90, 90, 90), font=fS)
sh.paste(A, (40, y0))
sh.paste(B, (40 + A.width + 10, y0))
y = y0 + A.height + 30
sh.paste(Cc, (40, y))
sh.paste(Dd, (40 + Cc.width + 10, y))
y += Cc.height + 40
for n in range(1, 13):
    col = C[n]
    d.ellipse([40, y, 80, y + 40], outline=col, width=4, fill="white")
    t = str(n)
    d.text((60 - d.textlength(t, font=fN) / 2, y + 3), t, fill=col, font=fN)
    d.text((96, y + 4), LEG[n], fill=(25, 25, 25), font=fL)
    y += 42
bed = J["bed"]
y += 14
lines = ["Every piece fits the 220 x 220 bed (largest: main deck 175 x 160 x 4). Checked in the model: pieces clear the kept parts; "
         "both beams clear every new piece (front crosses the USB-C plug path only while charging).",
         "Behind the chassis there is now only the sensor stalk and the switch box; the pod's contents sit in space that was empty.",
         "To decide: mast low wire window faces FORWARD today (turn it to the rear?); frame as 1 print or 2 side arches; "
         "rail-foot M3 positions are from the old rails, not re-measured."]
for l in lines:
    d.text((40, y), l, fill=(20, 20, 20), font=fS)
    y += 36
out = os.path.join(D, "OneBody_Massing_Study_r2.png")
sh.save(out)
print(out, sh.size)
