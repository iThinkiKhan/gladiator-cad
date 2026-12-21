# Gladiator V3 deck MOUNTING PLATE R7 (2026-12-09), from coupon R6. Letters = Coupon_R6_hole_labels.png.
# Jim on R6 (12-09), verbatim: "Yes, this is good. Move J .5mm to the left, commit and push. this will be our new mounting plate"
#  -> J X 53.05 -> 52.55. Nothing else changed. Thickness still the coupon's 1.05 mm.
# (R6 header follows)
# Jim on R5 fit (12-09), verbatim: "okay, c and b can move .2m to the right and .5 mm down. k needs 1mm diagonally to the
#  bottom right. L slot can move down 1mm and deepen and additional 1mm."
#  -> B,C +0.2 X, +0.5 Y; K +0.707 X, +0.707 Y (1 mm at 45 deg); L Y +1, mouth X 60->59 (deepest 56.4 -> 55.4)
# (R5 header follows) Plate coords as R1-R3: plate X = chassis X - 7.5, plate Y = chassis Y - 3.0.
# Jim on R3 fit (12-09, photos 3+4), verbatim:
# "the middle nut hole on the left can move left .7mm, we can even out that left edge, the rear bolt at the top of the
#  first photo needs to envelope that bolt for mounting, on the second photo we need to make that cutout envelop the bolt
#  on bottom left, which is about center of that cut out. The hole above that one, you can see the bolt is slightly offset
#  to the bottom left. It needs to move about 1mm in that direction. It is hard to see, but directly under the protruding
#  bolt we need to include a u shaped cutout to accomodate that bolt"
# Jim on R4 (12-09), verbatim: "K moves right 1mm. J moves right .1, .2 mm. L cutout can move upwards toward A, so that its
#  current upper corner is its new centerpoint. We can also deepen the L cutout by .5mm. A needs to move straight up 2mm, and the
#  holes to its right need to swap positions so the smaller one, C is on top and its centerline is .1 or .2 mm higher then A's.
#  There should be 7.5mm of space between A's centerline and Cs. Also the larger circle, B, lines up its right edge with the right
#  edge of the smaller circle c. there is a 1.5mm gap between them at the thinnest point."
# Jim (12-09): "also G moves up 1mm" -> G witness (46,97) -> (46,96)
# Jim: "the thinness is just for the coupon, not for the acutal mount."
import FreeCAD as App, Part, Mesh, json
from FreeCAD import Vector as V
OUT = "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/deck-mounting-plate-r7-20261209"
T = 1.05; CLAMP_D = 3.4; NUT_W = 7.2
LEFT = -1.5                         # straight left edge (R3: X0 + ear to -1.5); "even out that left edge"
M2 = (2.8, 55.7)                    # was 3.5: "move left .7mm"
M1 = (60.3, 55.7)                   # unchanged
REAR = (3.0, 5.6)         # A: R4 (3.0, 7.6), 'straight up 2mm'                   # NEW closed hole round the rear-corner bolt (was R3.8 open notch at 1.2,7.0); photo estimate +-1
FRONT_L = (43.207, 128.707)   # R6: K 1 mm diag bottom-right; R5 (42.5, 128.0)
#   # K: R4 X41.5, 'right 1mm'             # slot X41.5 Y126-130 -> closed hole at its centre ("about center of that cut out")
UPPER = (52.55, 108.85)   # R7: J left 0.5 (R6 53.05)
#   # J: R4 X53.2, Jim: right .1-.2 then "sry, j moves left, not right" -> left 0.15              # was 53.7,108: 1 mm toward photo bottom-left = plate (-0.52,+0.85)
UCUT = (59.0, 121.23, 124.23)   # R6: L down 1 (centre Y 122.73), 1 deeper (deepest X 55.4); R5 (60.0,120.23,123.23)
#  # L: centre Y 121.73 = R4 upper corner at X59; 0.5 deeper (deepest X 56.9 -> 56.4)         # NEW U-notch from tab right edge (X59) for the F-slot nut under the tensioner bolt; photo estimate
pts = [(LEFT,0),(25.5,0),(25.5,39),(64,39),(64,101.5),(59,101.5),(59,137),(40,137),(40,101.5),(LEFT,101.5)]
plate = Part.Face(Part.makePolygon([V(x,y,0) for x,y in pts]+[V(LEFT,0,0)])).extrude(V(0,0,T))
plate = plate.fuse(Part.makeCylinder(5.0, T, V(M1[0],M1[1],0)))          # right ear as R3
plate = plate.fuse(Part.makeCylinder(4.0, T, V(FRONT_L[0],FRONT_L[1],0))) # ring round front-left bolt (sticks 1.5 past tab edge)
def cyl(x,y,d): return Part.makeCylinder(d/2, T+2, V(x,y,-1))
def box(x0,y0,x1,y1): return Part.makeBox(x1-x0, y1-y0, T+2, V(x0,y0,-1))
cuts = [cyl(*M2,CLAMP_D), cyl(*M1,CLAMP_D), cyl(*REAR,CLAMP_D), cyl(*FRONT_L,CLAMP_D), cyl(*UPPER,4.5),
  cyl(UCUT[0],UCUT[1],NUT_W).fuse(cyl(UCUT[0],UCUT[2],NUT_W)).fuse(box(UCUT[0]-NUT_W/2,UCUT[1],70,UCUT[2])).fuse(box(UCUT[0],UCUT[1]-NUT_W/2,70,UCUT[2]+NUT_W/2)),
  cyl(10.30,10.23,3.2), cyl(10.70,5.95,2.4),  # R6 B/C +0.2 right +0.5 down;  # B/C swapped per Jim
  cyl(4.05,31.0,2.8), cyl(59.95,98.5,2.8), cyl(46.0,96.0,2.8)]   # witnesses as R1
for c in cuts: plate = plate.cut(c)
plate = plate.removeSplitter()
doc = App.newDocument("MountPlateR7"); o = doc.addObject("Part::Feature","MountPlate_R7"); o.Shape = plate
doc.recompute(); doc.saveAs(OUT+"/Gladiator_V3_Deck_Mounting_Plate_R7.FCStd")
m = Mesh.Mesh(); m.addFacets(plate.tessellate(0.02)); m.write(OUT+"/Gladiator_V3_Deck_Mounting_Plate_R7.stl")
m2 = Mesh.Mesh(OUT+"/Gladiator_V3_Deck_Mounting_Plate_R7.stl"); bb = plate.BoundBox
def ring(c,d): # min material from hole edge to outer boundary
    return round(plate.Faces[0].Surface and Part.Vertex(V(c[0],c[1],T/2)).distToShape(plate.Shells[0])[0] - d/2, 2)
rep = {"thickness_mm":T,"bbox_mm":[round(bb.XMin,2),round(bb.XMax,2),round(bb.YLength,2)],"solid_valid":plate.isValid(),
  "solids":len(plate.Solids),"mesh_closed":m2.isSolid(),"mesh_nonmanifold":m2.hasNonManifolds(),
  "B":(10.30,10.23),"C":(10.70,5.95),"holes":{"M2":M2,"M1":M1,"REAR":REAR,"FRONT_L":FRONT_L,"UPPER":UPPER,"UCUT_X_Y0_Y1":UCUT}}
json.dump(rep, open(OUT+"/mounting-plate-r7-check.json","w"), indent=1); print(json.dumps(rep))
