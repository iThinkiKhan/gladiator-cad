import FreeCAD as A, FreeCADGui as G, Part, json, os, glob, traceback
R=os.environ["ROOT"]+"/"; OUT=os.environ["OUT"]+"/"
def say(*a): open(OUT+"assemble.txt","a").write(" ".join(map(str,a))+"\n")
DECK,DARK=(.40,.42,.44),(.13,.14,.15)
def go():
    d=A.openDocument(os.environ["A9"]); names=[n for f in glob.glob(OUT+"parts_*.json") for n in json.load(open(f))["new"]]
    for n in {n for f in glob.glob(OUT+"parts_*.json") for n in json.load(open(f))["remove"]}: d.removeObject(n)
    if d.getObject("A4_Pi") and not d.A4_Pi.Group: d.removeObject("A4_Pi")     # empty folder of the old mock-up
    d.Antenna.Label="SMA antenna for the Orange Pi Wi-Fi, short cable to the small socket on the board"
    LAB={"Bumper":"Corner bumper, same part x4 (print 4)","Grille_Plate":"Front grille plate (print 2)","Port_Plate_Rear_L":"USB cover for the S3 (print 1)","Port_Plate_Rear_R":"Charge port plate, USB-C cutout (print 1)","USB_Plug_Room":"Room for two S3 USB plugs","Pi_Board":"Orange Pi Zero 2W, detailed model","Pi_Chips":"chips and header base","Pi_Connectors":"ports and header pins","Pi_SD_Card":"microSD card","Pi_Plug_14pin":"one 2x7 plug on pins 1-14: 5V, GND, UART5 TX RX","Pi_Plug_Room":"Room for HDMI, two USB-C plugs, heatsink, antenna plug","Pi_Tray":"Pi tray, lifts out (print 1)"}
    for n in names:
        s=Part.Shape(); s.importBrep(OUT+n+".brep"); o=d.getObject(n)
        if not o:
            o=d.addObject("Part::Feature",n); d.getObject("G12_Screws" if n[:2] in("S_","I_") else "G05_Electronics" if n.startswith(("USB","Pi_")) and n!="Pi_Tray" else "G01_Body").addObject(o)
            o.ViewObject.ShapeColor=(.82,.59,.24) if n[:2]=="I_" else (.72,.75,.79) if n[:2]=="S_" else DARK
            o.ViewObject.LineWidth=1; o.Label=n.replace("_"," ")+(" | "+[v for k,v in LAB.items() if n.startswith(k)][0] if n[:2] not in("S_","I_") else "")
        o.Placement=A.Placement(); o.Shape=s
    for n in names:
        if n.startswith(("Main_Lid","Nose_Lid","Battery_Lid")) and "Insert" not in n or n=="Front_Deck_Plate": d.getObject(n).ViewObject.ShapeColor=DECK
    for n,c in (("Pi_Board",(.10,.42,.22)),("Pi_Chips",(.10,.10,.11)),("Pi_Connectors",(.75,.76,.78)),("Pi_SD_Card",(.18,.20,.55)),("Pi_Plug_14pin",(.75,.15,.12)),("Pi_Tray",(.85,.50,.15))): d.getObject(n).ViewObject.ShapeColor=c; d.getObject(n).ViewObject.Visibility=True
    d.Pi_Plug_Room.ViewObject.Transparency=65; d.Pi_Plug_Room.ViewObject.Visibility=False
    d.USB_Plug_Room.ViewObject.Transparency=65; d.USB_Plug_Room.ViewObject.Visibility=False
    d.READ_ME.Text="A14 | ONE DECK STYLING PASS\n\nBased on A13. See README.md in the A14 folder.\n"; d.Label="Gladiator A14 | One deck"; d.recompute(); d.saveAs(R+"Gladiator_A14_One_Deck.FCStd")
    say("objects",len(d.Objects),"invalid",[o.Name for o in d.Objects if not o.isValid()],"bad shapes",[o.Name for o in d.Objects if o.TypeId=="Part::Feature" and not o.Shape.isNull() and not o.Shape.isValid()])
try: go(); say("ok")
except Exception: say(traceback.format_exc())
os._exit(0)
