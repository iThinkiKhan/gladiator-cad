# Gladiator V3 deck-fit coupon R4 (2026-12-09). Plate coords as R1-R3: plate X = chassis X - 7.5, plate Y = chassis Y - 3.0.
# Jim on R3 fit (12-09, photos 3+4), verbatim:
# "the middle nut hole on the left can move left .7mm, we can even out that left edge, the rear bolt at the top of the
#  first photo needs to envelope that bolt for mounting, on the second photo we need to make that cutout envelop the bolt
#  on bottom left, which is about center of that cut out. The hole above that one, you can see the bolt is slightly offset
#  to the bottom left. It needs to move about 1mm in that direction. It is hard to see, but directly under the protruding
#  bolt we need to include a u shaped cutout to accomodate that bolt"
# Jim: "the thinness is just for the coupon, not for the acutal mount."
import FreeCAD as App, Part, Mesh, json
from FreeCAD import Vector as V
OUT = "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/deck-fit-coupon-r4-20261209"
T = 1.05; CLAMP_D = 3.4; NUT_W = 7.2
LEFT = -1.5                         # straight left edge (R3: X0 + ear to -1.5); "even out that left edge"
M2 = (2.8, 55.7)                    # was 3.5: "move left .7mm"
M1 = (60.3, 55.7)                   # unchanged
REAR = (3.0, 7.6)                   # NEW closed hole round the rear-corner bolt (was R3.8 open notch at 1.2,7.0); photo estimate +-1
FRONT_L = (41.5, 128.0)             # slot X41.5 Y126-130 -> closed hole at its centre ("about center of that cut out")
UPPER = (53.2, 108.85)              # was 53.7,108: 1 mm toward photo bottom-left = plate (-0.52,+0.85)
UCUT = (60.5, 125.0, 128.0)         # NEW U-notch from tab right edge (X59) for the F-slot nut under the tensioner bolt; photo estimate
pts = [(LEFT,0),(25.5,0),(25.5,39),(64,39),(64,101.5),(59,101.5),(59,137),(40,137),(40,101.5),(LEFT,101.5)]
plate = Part.Face(Part.makePolygon([V(x,y,0) for x,y in pts]+[V(LEFT,0,0)])).extrude(V(0,0,T))
plate = plate.fuse(Part.makeCylinder(5.0, T, V(M1[0],M1[1],0)))          # right ear as R3
plate = plate.fuse(Part.makeCylinder(4.0, T, V(FRONT_L[0],FRONT_L[1],0))) # ring round front-left bolt (sticks 1.5 past tab edge)
def cyl(x,y,d): return Part.makeCylinder(d/2, T+2, V(x,y,-1))
def box(x0,y0,x1,y1): return Part.makeBox(x1-x0, y1-y0, T+2, V(x0,y0,-1))
cuts = [cyl(*M2,CLAMP_D), cyl(*M1,CLAMP_D), cyl(*REAR,CLAMP_D), cyl(*FRONT_L,CLAMP_D), cyl(*UPPER,4.5),
  cyl(UCUT[0],UCUT[1],NUT_W).fuse(cyl(UCUT[0],UCUT[2],NUT_W)).fuse(box(UCUT[0]-NUT_W/2,UCUT[1],70,UCUT[2])).fuse(box(UCUT[0],UCUT[1]-NUT_W/2,70,UCUT[2]+NUT_W/2)),
  cyl(8.0,9.0,3.2), cyl(8.0,12.8,2.4), cyl(4.05,31.0,2.8), cyl(59.95,98.5,2.8), cyl(46.0,97.0,2.8)]   # witnesses as R1
for c in cuts: plate = plate.cut(c)
plate = plate.removeSplitter()
doc = App.newDocument("CouponR4"); o = doc.addObject("Part::Feature","FitPlate_R4"); o.Shape = plate
doc.recompute(); doc.saveAs(OUT+"/Gladiator_V3_Deck_Fit_Coupon_R4.FCStd")
m = Mesh.Mesh(); m.addFacets(plate.tessellate(0.02)); m.write(OUT+"/Gladiator_V3_Deck_Fit_Coupon_R4.stl")
m2 = Mesh.Mesh(OUT+"/Gladiator_V3_Deck_Fit_Coupon_R4.stl"); bb = plate.BoundBox
def ring(c,d): # min material from hole edge to outer boundary
    return round(plate.Faces[0].Surface and Part.Vertex(V(c[0],c[1],T/2)).distToShape(plate.Shells[0])[0] - d/2, 2)
rep = {"thickness_mm":T,"bbox_mm":[round(bb.XMin,2),round(bb.XMax,2),round(bb.YLength,2)],"solid_valid":plate.isValid(),
  "solids":len(plate.Solids),"mesh_closed":m2.isSolid(),"mesh_nonmanifold":m2.hasNonManifolds(),
  "holes":{"M2":M2,"M1":M1,"REAR":REAR,"FRONT_L":FRONT_L,"UPPER":UPPER,"UCUT_X_Y0_Y1":UCUT}}
json.dump(rep, open(OUT+"/coupon-r4-check.json","w"), indent=1); print(json.dumps(rep))
