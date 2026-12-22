"""First test prints from the A14 model, cut down to the fits that matter: spine joint, bumper corner, bumper, sensor pod.
Env: ROOT = A14 folder, DEST = output folder. Nothing in the A14 model is changed."""
import FreeCAD as A, Part, Mesh, MeshPart, os, json
V=A.Vector; ROOT,DEST=os.environ["ROOT"],os.environ["DEST"]
d=A.openDocument(ROOT+"/Gladiator_A14_One_Deck.FCStd",True); g=lambda n:d.getObject(n).Shape
def box(a,b,c,x,y,z): return Part.makeBox(x-a,y-b,z-c,V(a,b,c))
# only the surfaces that touch
tab=g("Sponson_L").common(box(-2.4,20,46.6,20,42,80)).removeSplitter()          # dovetail tab with a strip of wall
spine=g("Spine").common(box(0,20,43,28,42,80)).removeSplitter()                 # dovetail socket
corner=g("Sponson_L").common(box(-70,-40,40.65,-43.0,-8.0,53.4)).removeSplitter()  # bumper seat
FL=(1,0,0,180)
P=[("A_Joint_tab",tab,FL),("B_Joint_socket",spine,FL),("C_Bumper_corner",corner,None)]
W=[("D_Corner_bumper","24_Corner_Bumper_x4"),("E_Sensor_pod","22_Sensor_Pod_VL53L0X_x4")]
pod=[o.Name for o in d.Objects if "pod" in o.Name.lower() and o.Name[:2] not in ("I_","S_")]; print("GG pods",pod)
fit={"tab":tab,"spine":spine,"corner":corner,"bumper":g("Bumper_Rear_L")}
for n in pod:
    if n.endswith("Rear_L"): fit["pod"]=g(n)
k=list(fit)
for i in range(len(k)):
    for j in range(i+1,len(k)):
        if fit[k[i]].BoundBox.intersect(fit[k[j]].BoundBox):
            v=fit[k[i]].common(fit[k[j]]).Volume
            if v>.01 and not (k[i][:2]=="S3" and k[j][:2]=="S3"): print("GG OVERLAP",k[i],k[j],round(v,2))
for a,b in (("tab","spine"),("corner","bumper")):
    if b in fit: print("GG gap",a,b,round(fit[a].distToShape(fit[b])[0],3))
os.makedirs(DEST+"/parts",exist_ok=True); M={}
for n,s,r in P:
    q=s.copy()
    if r: q.rotate(V(0,0,0),V(*r[:3]),r[3])
    m=MeshPart.meshFromShape(Shape=q,LinearDeflection=.02,AngularDeflection=.25); M[n]=m
    ok=len(s.Solids)==1 and s.isValid() and abs(m.Volume-s.Volume)<max(.004*s.Volume,3) and m.isSolid() and not m.hasNonManifolds() and not m.hasSelfIntersections() and m.countComponents()==1
    print("GG mesh",n,round(s.Volume),round(m.Volume),"OK" if ok else "<<<< FAIL")
for n,f in W: M[n]=Mesh.Mesh(ROOT+"/stl/"+f+".stl"); print("GG mesh",n,round(M[n].Volume),M[n].isSolid(),M[n].countComponents())
at={"A_Joint_tab":(80,85),"B_Joint_socket":(102,85),"C_Bumper_corner":(80,115),"D_Corner_bumper":(110,115),"E_Sensor_pod":(80,145)}
plate=Mesh.Mesh(); R=[]
for n,m in M.items():
    b=m.BoundBox; m.translate(-b.XMin,-b.YMin,-b.ZMin); m.write(DEST+"/parts/"+n+".stl"); b=m.BoundBox
    x,y=at[n]; q=m.copy(); q.translate(x,y,0); plate.addMesh(q); R.append((n,x,y,x+b.XMax,y+b.YMax)); print("GG size",n,round(b.XMax,1),round(b.YMax,1),round(b.ZMax,1),round(m.Volume/1000,1),"cm3")
gaps=[(max(r[1]-q[3],q[1]-r[3],r[2]-q[4],q[2]-r[4]),r[0],q[0]) for i,r in enumerate(R) for q in R[:i]]
plate.write(DEST+"/A14_Test_Set_PLATE.stl"); b=plate.BoundBox
print("GG plate",[round(k,1) for k in (b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)],"cm3",round(plate.Volume/1000,1),"bodies",plate.countComponents(),"solid",plate.isSolid(),"closest",round(min(gaps)[0],1),min(gaps)[1:])
A.closeDocument(d.Name)
n=A.newDocument("t")
for k,s in fit.items():
    n.addObject("Part::Feature",k).Shape=s
n.saveAs(DEST+"/fit.FCStd")
