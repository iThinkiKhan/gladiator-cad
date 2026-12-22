import sys, os, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import FreeCADGui as G
from asm import *
W = os.environ["SET"]; T0 = time.time(); log = open(HERE+"pics_"+W+".txt", "w")
def say(*a): log.write(" ".join(str(x) for x in a)+"\n"); log.flush()
class D:
    def __init__(s):
        s.d = A.newDocument("P"); G.getMainWindow().resize(1900, 1450); s.o = {}
    def add(s, i, shape):
        o = s.d.addObject("Part::Feature", i.name); o.Shape = shape; v = o.ViewObject
        m = A.Material(); m.DiffuseColor = tuple(i.col)+(0.,); m.AmbientColor = (.25, .25, .25, 0.); m.SpecularColor = (0., 0., 0., 0.); m.Shininess = 0.0; m.Transparency = i.tr/100.0
        v.ShapeAppearance = (m,); v.LineColor = tuple(x*.45 for x in i.col); v.Transparency = i.tr; v.DisplayMode = "Flat Lines"; v.LineWidth = 1.0; return o
BASE = {}
def shot(D_, its, name, dirv, hide=("Beam_", "Tool_", "Encoder_Shim", "Foot_Check"), only=None, focus=None, height=None, sect=None, moves=None, trans=None):
    tmp = []; tb = []
    for i in its:
        n = i.name; vis = not (any(n.startswith(h) for h in hide) or (only is not None and not any(n.startswith(h) for h in only)))
        s = i.shape; ch = False
        if vis:
            for k, m in (moves or {}).items():
                if n.startswith(k): s = s.copy(); s.translate(V(*m)); ch = True
            if sect is not None:
                if not s.BoundBox.intersect(sect.BoundBox): vis = False
                elif not sect.BoundBox.isInside(s.BoundBox):
                    try: s = comp([x.common(sect) for x in s.Solids]); ch = True
                    except Exception as e: say("sect", n, e)
        if vis and not ch and n not in BASE: BASE[n] = D_.add(i, s)
        if n in BASE: BASE[n].ViewObject.Visibility = vis and not ch
        if vis and ch: i2 = i; tmp.append(D_.add(i2, s))
        for k, q in (trans or {}).items():
            if vis and n.startswith(k): o = tmp[-1] if ch else BASE[n]; tb.append((o, o.ViewObject.Transparency)); o.ViewObject.Transparency = q
    D_.d.recompute(); vw = G.getDocument("P").activeView(); d = V(*dirv).normalize(); up = V(0, 0, 1) if abs(d.z) < .99 else V(0, 1, 0)
    r_ = d.cross(up).normalize(); u = r_.cross(d).normalize(); vw.setCameraType("Orthographic"); vw.setCameraOrientation(A.Rotation(r_, u, d*-1, "ZXY")); vw.fitAll()
    if focus:
        c = vw.getCameraNode(); c.position.setValue(focus[0]-d.x*900, focus[1]-d.y*900, focus[2]-d.z*900); c.focalDistance.setValue(900); c.height.setValue(height)
    G.updateGui(); vw.redraw(); G.updateGui(); w, h = vw.getSize(); vw.saveImage(HERE+"pics/"+name+".png", w, h, "White"); say("shot", name, "%.0fs" % (time.time()-T0))
    for o, q in tb: o.ViewObject.Transparency = q
    for o in tmp: D_.d.removeObject(o.Name)
try:
    I = items(); P = D(); X = ("Beam_", "Tool_", "Encoder_Shim", "Foot_Check"); HD = tuple(i.name for i in I if i.group in ("HEAD", "MAST")); say("items", len(I), "%.0fs" % (time.time()-T0))
    exec(open(HERE+"shots_"+W+".py").read())
except Exception: say(traceback.format_exc())
log.close(); os._exit(0)
