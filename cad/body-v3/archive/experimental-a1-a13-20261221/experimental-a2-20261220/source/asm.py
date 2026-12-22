# The full robot as one ordered list. Checks, pictures and the final FreeCAD file all use this list.
from lib import *
import refs as r
OLIVE=(.43,.47,.33); OLIVE2=(.50,.54,.39); DARK=(.23,.24,.25); GREY=(.62,.64,.66); GREY2=(.74,.75,.77); ALU=(.80,.82,.85)
RUB=(.13,.13,.14); WHEEL=(.30,.31,.33); PCB=(.10,.36,.22); BLUE=(.12,.25,.50); SINK=(.72,.74,.78); PLUG=(.88,.87,.82); STEEL=(.55,.57,.60); BRASS=(.83,.65,.22); CELL=(.17,.45,.62)
ORNG=(.90,.45,.12); RED=(.75,.16,.14); TEAL=(.12,.50,.52); YEL=(.93,.78,.20); PURP=(.45,.30,.60)
class It:
    def __init__(s, name, label, shape, col, group, kind, tr=0): s.name, s.label, s.shape, s.col, s.group, s.kind, s.tr = name, label, shape, col, group, kind, tr
def items():
    # Take checks from the actual stored model. Match A1 object IDs, including the grille IDs.
    d=A.openDocument(os.path.abspath(HERE+"../Gladiator_A2.FCStd"))
    groups={o.Name:g.Name for g in d.Objects if g.TypeId=="App::DocumentObjectGroup" for o in g.Group}
    L=[]
    for o in d.Objects:
        if o.TypeId!="Part::Feature": continue
        g=groups[o.Name][1:3]
        gr={"01":"BODY","02":"BODY","03":"BODY","04":"ELEC","05":"ELEC","06":"MAST","07":"HEAD","08":"CHASSIS","09":"POWER","10":"TOOLS","11":"BEAMS","12":"SCREWS"}[g]
        k={"BODY":"print","MAST":"print","ELEC":"elec","CHASSIS":"ref","POWER":"power","BEAMS":"beam","TOOLS":"tool","HEAD":"head"}.get(gr)
        n=o.Name
        if n.startswith(("S_","I_")): k="screw" if n.startswith("S_") else "insert"; gr="SCREWS"
        if n.startswith(("Encoder_Mount","Magnet_Plug")): k="print"; gr="BODY"
        if n in ("Cells","Holder"): k="elec"
        if n in ("Mast_Tube","Neck","Pedestal","Tilt_Yoke","Tilt_Receiver","Tilt_Axle"): n="H_"+n
        L.append(It(n,o.Label,o.Shape.copy(),None,gr,k))
    return L
def vol(a, c):
    if not a.BoundBox.intersect(c.BoundBox): return 0.0
    v = 0.0
    for x in a.Solids or [a]:
        for y in c.Solids or [c]:
            if x.BoundBox.intersect(y.BoundBox): v += x.common(y).Volume
    return v
