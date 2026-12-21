import math
R4 = "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/deck-fit-coupon-r4-20261209/build_coupon_r4.py"
OUT = "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/deck-fit-coupon-r5-20261209/build_coupon_r5.py"
s = open(R4).read()
for a, b in [("deck-fit-coupon-r4-20261209", "deck-fit-coupon-r5-20261209"), ("Coupon_R4", "Coupon_R5"),
             ("FitPlate_R4", "FitPlate_R5"), ("CouponR4", "CouponR5"), ("coupon-r4-check", "coupon-r5-check")]:
    s = s.replace(a, b)

def sub(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)

sub("# Gladiator V3 deck-fit coupon R4 (2026-12-09).",
    "# Gladiator V3 deck-fit coupon R5 (2026-12-09), from R4. Letters = Coupon_R4_hole_labels.png.")
sub('# Jim: "the thinness', '''# Jim on R4 (12-09), verbatim: "K moves right 1mm. J moves right .1, .2 mm. L cutout can move upwards toward A, so that its
#  current upper corner is its new centerpoint. We can also deepen the L cutout by .5mm. A needs to move straight up 2mm, and the
#  holes to its right need to swap positions so the smaller one, C is on top and its centerline is .1 or .2 mm higher then A's.
#  There should be 7.5mm of space between A's centerline and Cs. Also the larger circle, B, lines up its right edge with the right
#  edge of the smaller circle c. there is a 1.5mm gap between them at the thinnest point."
# Jim: "the thinness''')
sub("REAR = (3.0, 7.6)", "REAR = (3.0, 5.6)         # A: R4 (3.0, 7.6), 'straight up 2mm'")
sub("FRONT_L = (41.5, 128.0)", "FRONT_L = (42.5, 128.0)   # K: R4 X41.5, 'right 1mm'")
sub("UPPER = (53.2, 108.85)", "UPPER = (53.35, 108.85)   # J: R4 X53.2, 'right .1, .2 mm' -> 0.15")
yc = 125.0 - math.sqrt(3.6**2 - (60.5 - 59.0)**2)       # R4 L upper corner on the tab edge X59
sub("UCUT = (60.5, 125.0, 128.0)",
    "UCUT = (60.0, %.2f, %.2f)  # L: centre Y %.2f = R4 upper corner at X59; 0.5 deeper (deepest X 56.9 -> 56.4)" % (yc - 1.5, yc + 1.5, yc))
Cx, Cy = 3.0 + 7.5, 5.6 - 0.15                           # C 2.4: 7.5 right of A, 0.15 above A
Bx = Cx + 1.2 - 1.6                                      # B 3.2: right edge = C right edge
By = Cy + math.sqrt((1.2 + 1.6 + 1.5)**2 - (Cx - Bx)**2)  # 1.5 gap at thinnest
sub("cyl(8.0,9.0,3.2), cyl(8.0,12.8,2.4),",
    "cyl(%.2f,%.2f,3.2), cyl(%.2f,%.2f,2.4),  # B/C swapped per Jim\n " % (Bx, By, Cx, Cy))
sub('"holes":{', '"B":(%.2f,%.2f),"C":(%.2f,%.2f),"holes":{' % (Bx, By, Cx, Cy))
open(OUT, "w").write(s)
print("L centre Y", round(yc, 2), "B", round(Bx, 2), round(By, 2), "C", Cx, Cy)
