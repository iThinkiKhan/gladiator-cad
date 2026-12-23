import FreeCAD as A, Part, json, os
d=A.openDocument(os.environ["M"]); n=Part.Shape(); n.importBrep(os.environ["OUT"]+"/Spine.brep"); o={}
for k,s in (("old",d.Spine.Shape),("new",n)):
    for z in (4,9,7):
        o["%s%d"%(k,z)]=[[(p.x,p.y) for p in w.discretize(Deflection=.02)] for w in s.slice(A.Vector(0,0,1),z)]
json.dump(o,open("sec.json","w")); os._exit(0)
