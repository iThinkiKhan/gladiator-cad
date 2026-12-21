# Gladiator V3 deck-fit coupon R3 (2026-12-08). Plate coords = R1 STL coords:
# plate X = chassis X - 7.5, plate Y = chassis Y - 3.0 (R1 centre notches at Jim-measured M1/M2).
# Jim 12-08: "the lower hole on this picture needs to move to the left to line up with the bolt
# already there. The one that is lined up in the first picture is the highest one of the three"
# Jim 12-08 on R2 U-notches: "we want to use these to clamp to the chassis, right?" -> closed M3 clearance holes
# Jim 12-08: "lets improve the fit on our center bolts too, and get a new, thinner coupon ready"
import FreeCAD as App, Part, Mesh, json, os
from FreeCAD import Vector as V
OUT = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/deck-fit-coupon-r3-20261208"
T = 1.05            # was 1.6; = Jim first layer 0.25 + 4 x 0.20
NUT_W = 7.2         # M3 nut 5.5 AF / 6.35 AC -> 0.4 clearance on corners (R1 notch was 10.0)
pts = [(0,0),(25.5,0),(25.5,39),(64,39),(64,101.5),(59,101.5),(59,137),(40,137),(40,101.5),(0,101.5)]
w = Part.makePolygon([V(x,y,0) for x,y in pts] + [V(0,0,0)])
plate = Part.Face(w).extrude(V(0,0,T))
CLAMP_D = 3.4      # M3 clearance; plate goes over the bolt, nut tightens on it
EAR_R = 5.0        # ring round each clamp hole; ears stick 1.5 / 1.3 mm past the R1 side edges
for cx in (3.5, 60.3): plate = plate.fuse(Part.makeCylinder(EAR_R, T, V(cx,55.7,0)))
def cyl(x,y,d): return Part.makeCylinder(d/2, T+2, V(x,y,-1))
def box(x0,y0,x1,y1): return Part.makeBox(x1-x0, y1-y0, T+2, V(x0,y0,-1))
def stadium(x,y0,y1,d): return cyl(x,y0,d).fuse(cyl(x,y1,d)).fuse(box(x-d/2,y0,x+d/2,y1))
cuts = [
  cyl(1.2,7.0,7.6),                                   # R1 rear-left edge notch, unchanged
  cyl(3.5,55.7,CLAMP_D),                              # M2 centre bolt, closed clamp hole
  cyl(60.3,55.7,CLAMP_D),                             # M1 centre bolt, closed clamp hole
  cyl(53.7,108.0,4.5),                                # upper tab hole: lined up on hardware, unchanged
  stadium(41.5,126.0,130.0,NUT_W),                    # NEW lower nut, moved left from (53.7,125); photo estimate +-2
  cyl(8.0,9.0,3.2), cyl(8.0,12.8,2.4), cyl(4.05,31.0,2.8), cyl(59.95,98.5,2.8), cyl(46.0,97.0,2.8),  # R1 witnesses
]
for c in cuts: plate = plate.cut(c)
plate = plate.removeSplitter()
doc = App.newDocument("CouponR3")
o = doc.addObject("Part::Feature","FitPlate_R3"); o.Shape = plate
doc.recompute(); doc.saveAs(OUT+"/Gladiator_V3_Deck_Fit_Coupon_R3.FCStd")
m = Mesh.Mesh(); m.addFacets(plate.tessellate(0.02)); m.write(OUT+"/Gladiator_V3_Deck_Fit_Coupon_R3.stl")
m2 = Mesh.Mesh(OUT+"/Gladiator_V3_Deck_Fit_Coupon_R3.stl")
bb = plate.BoundBox
rep = {"thickness_mm":T,"bbox_mm":[round(bb.XLength,2),round(bb.YLength,2),round(bb.ZLength,2)],
  "solid_valid":plate.isValid(),"solids":len(plate.Solids),"mesh_closed":m2.isSolid(),
  "mesh_nonmanifold":m2.hasNonManifolds(),"volume_mm3":round(plate.Volume,1),
  "changes_vs_R1":["thickness 1.6 -> 1.05","centre cut-outs R5.0 open notch -> closed 3.4 M3 clamp holes in R5 ears, same centres",
   "lower tab hole 4.5 at (53.7,125) removed; 7.2-wide nut slot at X41.5 Y126-130 (opens through tab left edge)"]}
json.dump(rep, open(OUT+"/coupon-r3-check.json","w"), indent=1); print(json.dumps(rep, indent=1))
