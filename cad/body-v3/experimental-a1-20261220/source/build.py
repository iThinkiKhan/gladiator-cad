# build.py <group>: builds one group of shapes and saves them to out/ (run several groups at once)
import sys, os, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import body as b, refs as r
G = os.environ["GRP"]; info = {}; t0 = time.time()
def save(n, s, one=True):
    extra = []
    if one and len(s.Solids) > 1: s, extra = solid(s)
    elif one and len(s.Solids) == 1: s = s.Solids[0]
    bb = s.BoundBox; s.exportBrep(OUT+n+".brep")
    info[n] = dict(valid=s.isValid(), solids=len(s.Solids), loose=extra, vol=round(s.Volume/1000, 2), box=[round(v, 2) for v in (bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax)])
    print("GG %-18s valid %s solids %d loose %s cm3 %.1f size %.1f x %.1f x %.1f  %.0fs" % (n, s.isValid(), len(s.Solids), extra, s.Volume/1000, bb.XLength, bb.YLength, bb.ZLength, time.time()-t0), flush=True)
JOBS = dict(
  sponson=[("Sponson", b.sponson)],
  spine=[("Spine", b.spine), ("Battery_Lid", b.battery_lid), ("Lid_Knob", b.lid_knob)],
  small=[("Bay_Lid", b.bay_lid), ("Grille", b.grille), ("Driver_Bar_Rear", lambda: b.driver_bar(False)), ("Driver_Bar_Front", lambda: b.driver_bar(True)), ("Skirt", b.skirt), ("Encoder_Mount", b.encoder_mount),
         ("Encoder_Shim", b.encoder_shim), ("Magnet_Plug", b.magnet_plug), ("Tool_Plate", b.tool_plate), ("Tool_Pin", b.tool_pin), ("Tool_Push", b.tool_push), ("Pod", b.pod), ("Mast_Lock", b.mast_lock), ("Lock_Shoe", b.lock_shoe),
         ("Rear_Panel", b.rear_panel), ("Switch_Keeper", b.switch_keeper), ("Front_Panel", b.front_panel), ("Speaker_Strap", b.speaker_strap), ("Speaker_Box", b.speaker_box), ("Foot_Check", b.foot_check), ("Hub_Foot", b.hub_foot), ("Hub_Top", b.hub_top), ("Power_Tray", b.power_tray)],
  refs=[])
try:
    for n, f in JOBS[G]:
        try: save(n, f())
        except Exception: print("GG FAIL", n, traceback.format_exc(), flush=True)
    if G == "refs":
        t, w, i = r.track(); d, f = r.driver(); s, pl = r.s3()
        for n, q in dict(R_Track=t, R_DriveWheel=w, R_Idler=i, R_Driver=d, R_Heatsink=f, R_S3=s, R_S3_Plugs=pl, R_PowerBoard=r.power_board(), R_Hub=r.hub(), R_Switch=r.switch(), R_Antenna=r.antenna(), R_AS5600=r.as5600(), R_Magnet=r.magnet(), R_ToF=r.tof_board(), R_Beam=r.beam(), R_Speaker=box(25.5, b.SPY, b.SPZ-15.5, 53.5, b.SPY+15, b.SPZ+15.5)).items(): save(n, q, False)
        h = box(0, 21, 2, 79, 96.5, 21.5)
        for k in range(4): h = h.cut(box(.6+19.7*k, 24, 4, 19.1+19.7*k, 93.5, 30))
        save("R_Holder", h, False); save("R_Cells", comp([cyl(9.2, 65, (9.85+19.7*k, 26.2, 13.2), (0, 1, 0)) for k in range(4)]), False)
        for n, q in r.mast_changes().items(): save("H_"+n, q)
    json.dump(info, open(OUT+"info_"+G+".json", "w"), indent=0)
except Exception: print("GG ERR", traceback.format_exc(), flush=True)
sys.stdout.flush(); os._exit(0)
