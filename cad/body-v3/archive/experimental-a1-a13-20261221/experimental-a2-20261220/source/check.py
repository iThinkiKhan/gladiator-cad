# check.py PART k/n: overlap volume of every pair of parts; expected contacts are listed apart with the reason
import sys, os, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asm import *
OK = [("Magnet_Plug", "DriveWheel", 40, "press fit, slotted plug"), ("H_Neck", "Pan_Bearing", 12, "same in the old master"), ("Deck", "S_Spine_to_deck", 15, "deck slot positions in the CAD are approximate"), ("Deck", "S_Hub_foot", 5, "M2 thread in the 1.6 mm deck hole"),
      ("Motor_L", "S_Spine", 30, "motor envelope reaches the deck, same bolt as V2"), ("Motor_L", "I_Spine", 60, "motor envelope reaches the deck, same nut as V2"), ("Motor_R", "S_Spine", 30, "motor envelope"), ("Motor_R", "I_Spine", 60, "motor envelope"),
      ("R9_ClampA", "S_Spine", 60, "same bolt: frame foot and cassette share bolt A"), ("R9_P01", "S_Spine", 5, "bolt A"), ("Lock_Shoe", "H_Mast_Tube", 1, "V shoe seated in the groove")]
try:
    k, n = [int(x) for x in os.environ["PART"].split("/")]; t0 = time.time()
    AL = items(); L = [i for i in AL if i.kind not in ("beam", "tool")]; m = 0; np = 0; bad = []; exp = {}
    fam = lambda i: "old" if i.kind in ("head", "power", "ref", "track") else "new"
    for a in range(len(L)):
        for c in range(a+1, len(L)):
            p, q = L[a], L[c]
            if fam(p) == fam(q) == "old" or not p.shape.BoundBox.intersect(q.shape.BoundBox): continue
            m += 1
            if m % n != k: continue
            np += 1
            try: v = vol(p.shape, q.shape)
            except Exception as e: v = -1; print("GG ERR", p.name, q.name, e)
            if abs(v) <= (.001 if (p.name.startswith(("Sponson_", "Grille_", "Driver_Bar", "Bay_Lid")) or q.name.startswith(("Sponson_", "Grille_", "Driver_Bar", "Bay_Lid"))) else .4): continue
            if "insert" in (p.kind, q.kind) and 0 < v < 3: exp["M2 inserts melt into a 2.8 mm bore"] = exp.get("M2 inserts melt into a 2.8 mm bore", 0)+1; continue
            w = [o for o in OK if ((p.name.startswith(o[0]) and q.name.startswith(o[1])) or (q.name.startswith(o[0]) and p.name.startswith(o[1]))) and v <= o[2]]
            if w: exp[w[0][3]] = exp.get(w[0][3], 0)+1
            else: bad.append((round(v, 1), p.name, q.name))
    for x in sorted(bad, reverse=True): print("GG CLASH", *x)
    if k == 0:
        pr = [i for i in L if i.kind in ("print", "elec", "ref", "track", "screw", "head", "power")]
        for b_ in [i for i in AL if i.kind == "beam"]:
            h = [(i.name, round(vol(i.shape, b_.shape))) for i in pr]; print("GG beam", b_.name, [x for x in h if x[1] > 1 and not x[0].startswith("ToF_")] or "clear")
    print("GG part", k, "pairs", np, "clashes", len(bad), "expected", exp, "%.0fs" % (time.time()-t0))
except Exception: print("GG", traceback.format_exc())
sys.stdout.flush(); os._exit(0)
