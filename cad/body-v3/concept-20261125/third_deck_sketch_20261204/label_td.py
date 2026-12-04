import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageChops

D = sys.argv[1]
J = json.load(open(os.path.join(D, "shots.json")))
R = J["result"]
F = "C:/Windows/Fonts/"
f_t = ImageFont.truetype(F + "segoeuib.ttf", 40)
f_b = ImageFont.truetype(F + "segoeuib.ttf", 27)
f_n = ImageFont.truetype(F + "segoeui.ttf", 25)
f_s = ImageFont.truetype(F + "segoeui.ttf", 22)


def load(name):
    im = Image.open(os.path.join(D, name + ".png")).convert("RGB")
    s = J["shots"][name]
    w, h = s["size"]
    sx, sy = im.width / w, im.height / h
    pts = {}
    for k, p in s["pts"].items():
        if p:
            pts[k] = (p[0] * sx, im.height - p[1] * sy)  # FreeCAD screen y is from the bottom
    bg = Image.new("RGB", im.size, (255, 255, 255))
    bb = ImageChops.difference(im, bg).getbbox()
    return im, pts, bb


def callout(dr, p, txt, at, col=(20, 20, 20), font=f_n):
    dr.line([at, p], fill=col, width=3)
    r = 7
    dr.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=col, width=3)
    lines = txt.split("\n")
    w = max(dr.textlength(l, font=font) for l in lines)
    h = len(lines) * (font.size + 6)
    x, y = at
    x0 = x - w - 12 if x < p[0] else x
    y0 = y - h / 2
    dr.rectangle([x0 - 6, y0 - 4, x0 + w + 6, y0 + h], fill=(255, 255, 255), outline=col, width=2)
    for i, l in enumerate(lines):
        dr.text((x0, y0 + i * (font.size + 6)), l, fill=col, font=font)


def panel(name, title, labels, pad=40):
    im, pts, bb = load(name)
    dr = ImageDraw.Draw(im)
    for key, txt, dx, dy, col in labels:
        if key in pts:
            p = pts[key]
            callout(dr, p, txt, (p[0] + dx, p[1] + dy), col)
    x0, y0, x1, y1 = bb
    ex = 470
    crop = im.crop((max(0, x0 - ex), max(0, y0 - 60), min(im.width, x1 + ex), min(im.height, y1 + 60)))
    out = Image.new("RGB", (crop.width, crop.height + 56), "white")
    out.paste(crop, (0, 56))
    d2 = ImageDraw.Draw(out)
    d2.text((pad, 10), title, fill=(10, 10, 10), font=f_b)
    return out


BLUE = (10, 70, 150)
ORANGE = (200, 100, 0)
RED = (150, 25, 25)
TEAL = (0, 100, 120)
w_new, l_new, h_new = R["spot_w"], R["spot_l"], R["height_above_floor"]
w_old, l_old = R["old_spot"]
A = panel("td_close_up", "3D, from front right", [
    ("sensor", "HC-SR04 on the deck front: face %.0f mm above floor,\ntilted %d deg down" % (h_new, R["tilt"]), 260, -130, TEAL),
    ("bracket", "THIRD DECK plate (Z114-118), about 99 x 60 mm,\nnotched round the driver fins", 300, 40, TEAL),
    ("newspot", "Spot %.0f x %.0f mm, X %.1f to %.1f" % (w_new, l_new, R["spot_x"][0], R["spot_x"][1]), 300, 120, BLUE),
    ("needL", "Track zones: %.1f%% of each\n(was 0.2%% on the bridge)" % R["track_zone_seen"]["Need_Front_L"], -160, 110, RED),
])
B = panel("td_deck_detail", "Deck detail (head hidden)", [
    ("socket", "Plate fits round the neck column\nAND its foot lug: keys the neck\nagainst twisting (no mast-base bolt)", 330, -260, TEAL),
    ("standoff", "Top standoff pair of each driver\nboard, stacked M3 through the board", -120, 200, TEAL),
])
C = panel("td_top", "Top, looking down", [
    ("newspot_edge", "Spot %.0f mm wide" % w_new, 200, -170, BLUE),
    ("needR", "Track zone", 150, 60, RED),
    ("needL", "Track zone", -120, -150, RED),
])
scale = lambda im, h: im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
B2, C2 = scale(B, 900), scale(C, 900)
A2 = scale(A, 1150)
W = max(A2.width, B2.width + C2.width + 30) + 80
H = 130 + A2.height + 30 + 900 + 150
sheet = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(sheet)
d.text((40, 24), "Gladiator V3 experimental: THIRD DECK on the driver-board standoffs (concept, 4 Dec)", fill=(0, 0, 0), font=f_t)
d.text((40, 80), "CONCEPT ONLY, not designed, not for print. Same HC-SR04, beam drawn at +/-15 deg.", fill=(90, 90, 90), font=f_n)
sheet.paste(A2, ((W - A2.width) // 2, 130))
y = 130 + A2.height + 30
sheet.paste(B2, (40, y))
sheet.paste(C2, (40 + B2.width + 30, y))
y += 900 + 20
notes = ("Sensor face %.0f mm above floor, tilt %d deg: %.1f%% of each track zone (bridge concept: 0.2%%). "
         "Free deck area for parts, beside and ahead of the neck.\n"
         "Clear in the model: plate, standoffs, sensor and beam touch nothing. The beam crosses the USB-C plug path only while charging."
         % (h_new, R["tilt"], R["track_zone_seen"]["Need_Front_L"]))
for i, line in enumerate(notes.split("\n")):
    d.text((40, y + i * 40), line, fill=(20, 20, 20), font=f_s)
out = os.path.join(D, "Third_Deck_Concept.png")
sheet.save(out)
print(out, sheet.size)
