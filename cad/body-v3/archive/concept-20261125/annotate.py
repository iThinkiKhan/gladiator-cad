"""Crop the FreeCAD renders and add numbered callouts + a legend (body v3 concept)."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageChops

SRC = sys.argv[1]           # folder with renders + shots.json
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
J = json.load(open(os.path.join(SRC, "shots.json")))
import numpy as np
HX, HZ = 46.5, 66.5
P3 = {"hub": (HX + 20, 38, HZ + 12), "pod": (31.5, -27.5, 36), "amp": (31, -7, 30), "fuse": (27, -5, 9),
      "dropR": (32, -41, 10), "dropF": (39.5, 168, 18), "beamF": (39.5, 196, -36), "beamR": (32, -62, -36),
      "needF": (104, 179, -36), "needFL": (-25, 179, -36), "needR": (104, -39, -36), "needRL": (-25, -39, -36),
      "enc": (30, 21, -16.5), "encF": (48, 120, -16.5), "strip": (40, 10, 40), "harn": (-2, 90, 63),
      "cover": (73, 58.9, 45), "coverL": (6, 58.9, 45), "spare": (73, 28.6, 43), "spareL": (6.3, 28.6, 43),
      "cass": (40, 75, -12), "usb": (53.4, 150, -11.4), "deck3": (84, 140, 118)}
P3.update({k: tuple(v) for k, v in J.get("p3", {}).items() if k in P3 and k != "cass"})
NUM = {"hub": 1, "pod": 2, "amp": 3, "fuse": 4, "dropR": 5, "dropF": 6, "enc": 7, "encF": 7, "strip": 8, "harn": 9,
       "cover": 10, "coverL": 10, "spare": 11, "spareL": 11, "cass": 12, "usb": 13, "beamF": 14, "beamR": 14,
       "needF": 15, "needFL": 15, "needR": 15, "needRL": 15, "deck3": 16}
LEG = {1: "Sensor hub: C6 + BNO08x soldered on a 37 x 60 board (replaces the breadboard)",
       2: "Rear pod (one print): speaker, amp, fuse, rear ultrasonic",
       3: "Amp board (MAX98357A size assumed) on the pod wall",
       4: "Inline fuse holder (after the cassette's XT30), off the outside of the body",
       5: "Rear ultrasonic: ONE, tilted 30 deg back (HC-SR04 size)",
       6: "Front ultrasonic: ONE, on the third deck front edge, 156 mm up, tilted 12 deg",
       7: "Encoders: longest that fits at each motor's inner end (front %.1f mm, rear %.1f mm; model needed)" % (J["encoders"]["Front"]["max_length_mm"], J["encoders"]["Rear"]["max_length_mm"]),
       8: "Lift-off strip: unplug here, lift the upper unit off",
       9: "One keyed cable per device (routes are schematic)",
       10: "Cover screw: one hood insert per side (middle assumed)",
       11: "Rear hood inserts: spare",
       12: "Charging cassette v2: BMS tray + lid with the charger fin, between the motors",
       13: "USB-C charge port: the charger's own port, facing forward at the deck front (orange = keep the plug path clear)",
       14: "Blue = floor the ultrasonic sees (beam +-15 deg)",
       15: "Red = floor ahead of each track it would need to see",
       16: "THIRD DECK: on the driver-board top standoffs (over the boards), keys the neck against twisting; space for parts"}
COL = {1: (237, 140, 33), 2: (125, 90, 200), 3: (25, 115, 64), 4: (40, 40, 40), 5: (26, 77, 166), 6: (26, 153, 191),
       7: (217, 38, 38), 8: (217, 51, 153), 9: (90, 90, 90), 10: (38, 179, 64), 11: (220, 170, 20),
       12: (60, 140, 120), 13: (60, 60, 60), 14: (13, 120, 180), 15: (200, 40, 40), 16: (41, 138, 166)}


def font(sz, bold=False):
    for f in (("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"),
              "C:/Windows/Fonts/arial.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


F_NUM, F_LEG, F_T, F_S = font(26, True), font(24), font(34, True), font(22)


def crop_box(im, pad=40):
    bg = Image.new(im.mode, im.size, (255, 255, 255))
    bb = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 12 else 0).getbbox()
    x0, y0, x1, y1 = bb
    return max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)


def make(name, keys, title, sub, offsets=None):
    offsets = OFFS.get(name, {})
    sh = J["shots"][name]
    im = Image.open(os.path.join(SRC, name + ".png")).convert("RGB")
    W, H = im.size
    (ax, ay), (bx, by) = sh["probe"]
    flip = True  # FreeCAD getPointOnScreen: origin bottom-left
    vw, vh = sh["size"]
    sx, sy = W / vw, H / vh
    cb = crop_box(im)
    im = im.crop(cb)
    d = ImageDraw.Draw(im)
    used = []
    offsets = offsets or {}
    # orthographic camera -> exact affine map; fit it from the points FreeCAD projected
    A, B = [], []
    for k, p in sh["pts"].items():
        if p and k in P3:
            A.append(list(P3[k]) + [1.0])
            B.append([p[0] * sx, (vh - p[1] if flip else p[1]) * sy])
    M, *_ = np.linalg.lstsq(np.array(A), np.array(B), rcond=None)
    for k in keys:
        x, y = (np.array(list(P3[k]) + [1.0]) @ M)
        x, y = x - cb[0], y - cb[1]
        n = NUM[k]
        ox, oy = offsets.get(k, (55, -55))
        lx, ly = x + ox, y + oy
        c = COL[n]
        d.line([(x, y), (lx, ly)], fill=c, width=3)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
        r = 19
        d.ellipse([lx - r, ly - r, lx + r, ly + r], fill=(255, 255, 255), outline=c, width=4)
        t = str(n)
        tw = d.textlength(t, font=F_NUM)
        d.text((lx - tw / 2, ly - 18), t, fill=c, font=F_NUM)
        if n not in used:
            used.append(n)
    used.sort()
    # legend panel underneath
    lh = 36 * len(used) + 110
    out = Image.new("RGB", (max(im.width, 1500), im.height + lh), (255, 255, 255))
    out.paste(im, ((out.width - im.width) // 2, 90))
    d = ImageDraw.Draw(out)
    d.text((30, 18), title, fill=(20, 20, 20), font=F_T)
    d.text((32, 60), sub, fill=(110, 110, 110), font=F_S)
    y = im.height + 100
    for n in used:
        c = COL[n]
        d.ellipse([30, y, 60, y + 30], fill=(255, 255, 255), outline=c, width=3)
        t = str(n)
        d.text((45 - d.textlength(t, font=F_S) / 2, y + 1), t, fill=c, font=F_S)
        d.text((74, y), LEG[n], fill=(30, 30, 30), font=F_LEG)
        y += 36
    fn = os.path.join(OUT, name + "_labelled.png")
    out.save(fn)
    return fn


OFFS = {
    "concept_rear_left": {"spareL": (-70, 40), "harn": (-60, -50), "coverL": (40, -60)},
    "concept_top": {"cover": (60, 0), "coverL": (-60, 0), "pod": (60, 40), "hub": (70, 30), "needFL": (-60, -30),
                    "needF": (60, -30), "beamF": (0, -70), "beamR": (0, 70), "needR": (60, 30)},
    "concept_front_right": {"needFL": (-60, 40), "beamF": (60, 50), "usb": (70, 40)},
    "concept_under_front": {"cass": (-70, 50), "enc": (-60, -50)},
    "concept_under_rear": {"cass": (70, -50), "encF": (60, 50)},
    "concept_bottom": {"usb": (70, -20), "encF": (70, 30), "enc": (-70, 30)},
}
SUB = "DRAFT unified V3 concept on assembly rev6 + charging cassette v2 + third deck. New parts in colour, existing parts grey. Not measured, not for print."
views = {
    "concept_rear_left": (["hub", "pod", "deck3", "strip", "spareL", "coverL", "dropR", "beamR", "needRL"],
                          "Gladiator V3 concept (4 Dec) - from the rear left"),
    "concept_rear_low": (["hub", "pod", "dropR", "beamR", "needR", "needRL", "strip"], "Gladiator V3 concept (4 Dec) - from behind"),
    "concept_front_right": (["hub", "deck3", "dropF", "beamF", "needF", "needFL", "cover", "usb"], "Gladiator V3 concept (4 Dec) - from the front right"),
    "concept_top": (["hub", "pod", "deck3", "dropF", "beamF", "needF", "needFL", "beamR", "needR", "cover", "coverL"],
                    "Gladiator V3 concept (4 Dec) - top view (front at the top)"),
    "concept_shell_rear_right": (["pod", "hub", "deck3", "dropF", "dropR", "beamR"], "Gladiator V3 concept (4 Dec) - with the current shell (ghosted)"),
    "concept_side_left": (["pod", "deck3", "dropR", "dropF", "beamF", "beamR", "encF", "cass", "strip"], "Gladiator V3 concept (4 Dec) - left side"),
    "concept_bottom": (["cass", "enc", "encF", "usb", "dropF", "beamF", "dropR", "beamR", "pod", "needF", "needR"],
                       "Gladiator V3 concept (4 Dec) - from underneath (front at top, sides mirrored)"),
}
if __name__ == "__main__":
    only = sys.argv[3:] or list(views)
    for v in only:
        keys, title = views[v]
        print(make(v, keys, title, SUB))
