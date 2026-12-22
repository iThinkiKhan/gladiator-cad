import os,traceback
import FreeCAD as A, FreeCADGui as Gui
V=A.Vector
try:
    w=Gui.getMainWindow();w.resize(1600,1150)
    d=A.openDocument(os.path.abspath('Gladiator_A2_Print_20261220/Reference/Gladiator_A2_M3.FCStd'))
    v=Gui.getDocument(d.Name).activeView()
    dd=V(-.64,1.2,-1.2).normalize();r=dd.cross(V(0,0,1)).normalize()
    v.setCameraType('Orthographic');v.setCameraOrientation(A.Rotation(r,r.cross(dd).normalize(),dd*-1,'ZXY'))
    v.fitAll();Gui.updateGui()
    c=v.getCameraNode();c.position.setValue(*tuple(V(39.5,7,66)-dd*900));c.focalDistance.setValue(900);c.height.setValue(71)
    v.redraw();Gui.updateGui()
    v.saveImage(os.path.abspath('diagnostics/Detail.png'),*v.getSize(),'White')
except Exception:open('diagnostics/detail.log','w').write(traceback.format_exc())
os._exit(0)
