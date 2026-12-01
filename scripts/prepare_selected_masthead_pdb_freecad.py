"""Save GUI-ready native FreeCAD files for Jim's selected cut-down PCB.

Run on cad-lab: xvfb-run -a python3 scripts/prepare_selected_masthead_pdb_freecad.py
Uses a private GUI for document authoring; never closes the user's FreeCAD documents.
Only view annotations/reference lines are added; physical component shapes stay unchanged.
"""
import sys, json
from pathlib import Path
sys.path.append('/usr/lib/freecad/lib')
for directory in Path('/usr/lib/freecad/Mod').iterdir():
    if directory.is_dir():
        sys.path.append(str(directory))
from PySide2 import QtWidgets
qt = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
import FreeCAD as A, FreeCADGui as G, Part
G.showMainWindow()

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT/'cad/head/v2-mast-20261028/release/power-board-selected'
config = json.loads((OUT/'parameters.json').read_text())
V = A.Vector
NAMES = ['Perfboard_60x40','Female_GND','Female_5V','Female_SCL','Female_SDA','JST_A_Mated_Reference']
RANGES = {'GND':'B4-F4','5V':'B11-F11','SCL':'N10-Q10','SDA':'S8-S11'}
NET_COLORS = {'GND':(.20,.22,.25),'5V':(.85,.13,.11),'SCL':(.12,.42,.82),'SDA':(.92,.70,.12)}
FACE = A.Rotation(V(0,1,0),V(0,0,1),V(1,0,0),'ZXY')
ANGLE = A.Rotation(V(0,1,0),-14).multiply(A.Rotation(V(0,0,1),18)).multiply(FACE)


def process():
    qt.processEvents(); G.updateGui(); qt.processEvents()


def annotate(doc, group, name, text, u, v, size=2.0, color=(.94,.94,.94)):
    obj=doc.addObject('App::Annotation',name)
    obj.LabelText=[text]; obj.Position=V(1.06,87.1+u,227.5+v)
    obj.ViewObject.FontSize=size; obj.ViewObject.FontName='DejaVu Sans'
    obj.ViewObject.TextColor=color; obj.ViewObject.Justification='Center'
    group.addObject(obj)
    return obj


def reference_grid(doc):
    group=doc.addObject('App::DocumentObjectGroup','Pin_Grid_Reference')
    group.Label='Nominal pin grid and coordinates (view references)'
    rings=[]
    for i in range(20):
        for j in range(14):
            rings.append(Part.makeCircle(.45,V(1.025,87.1+5.87+i*2.54,227.5+3.49+j*2.54),V(1,0,0)))
    o=doc.addObject('Part::Feature','Nominal_Perf_Hole_Markers')
    o.Shape=Part.Compound(rings); group.addObject(o)
    o.ViewObject.LineColor=(.78,.69,.40);o.ViewObject.LineWidth=1.0
    o.addProperty('App::PropertyString','ReferenceOnly','Review')
    o.ReferenceOnly='Visual markers, NOT drilled holes. Nominal 0.9 diameter / 2.54 pitch; centered grid origin unmeasured.'
    for i,letter in enumerate('ABCDEFGHIJKLMNOPQRST'):
        annotate(doc,group,'Grid_Row_'+letter,letter,5.87+i*2.54,41.4,2.3,(.25,.28,.32))
    for j in range(14):
        annotate(doc,group,'Grid_Column_'+str(j+1),str(j+1),-1.7,3.49+j*2.54,2.3,(.25,.28,.32))
    return group


def finish(doc, full_context=False, plugs=False):
    G.activeDocument().activeView().setAnimationEnabled(False)
    for obj in doc.Objects:
        if obj.TypeId=='Part::Feature':
            obj.ViewObject.DisplayMode='Flat Lines';obj.ViewObject.LineWidth=1.0
            obj.ViewObject.ShapeColor=(.66,.69,.73);obj.ViewObject.LineColor=(.28,.30,.34)
            obj.ViewObject.Visibility=True
    pcb=doc.getObject('Perfboard_60x40')
    pcb.Label='PCB - 60 x 40 x 1.5 mm (grid origin nominal)'
    pcb.ViewObject.ShapeColor=(.10,.40,.24)
    pcb.ViewObject.LineColor=(.07,.22,.14)
    for net in RANGES:
        obj=doc.getObject('Female_'+net)
        obj.Label=net+' - '+str(obj.SocketCount)+' sockets - '+RANGES[net]
        obj.ViewObject.ShapeColor=(.075,.08,.095)
        obj.ViewObject.LineColor=NET_COLORS[net];obj.ViewObject.LineWidth=1.8
        if 'SelectedPinRange' not in obj.PropertiesList:obj.addProperty('App::PropertyString','SelectedPinRange','Header')
        obj.SelectedPinRange=RANGES[net]
    jst=doc.getObject('JST_A_Mated_Reference')
    jst.Label='JST-XH straight input - catalog envelope / estimated center'
    jst.ViewObject.ShapeColor=(.93,.92,.85)
    if doc.getObject('JST_A_Assumed_Wire_Exit_Space'):
        doc.getObject('JST_A_Assumed_Wire_Exit_Space').ViewObject.Visibility=False
    if doc.getObject('Power_Board'):doc.getObject('Power_Board').Label='Selected PCB and socket banks'
    if doc.getObject('Selected_JST_Input'):doc.getObject('Selected_JST_Input').Label='Selected input location (wire-space probe hidden)'
    if full_context:
        group=doc.getObject('Unchanged_Head_Context');group.Label='Existing masthead reference - expand to show other parts'
        visible={'Rear_Display_Frame','GH44_Tilt_Receiver','Tilt_Yoke','SG90_Tilt_Reference'}
        for obj in group.Group:
            obj.ViewObject.Visibility=obj.Name in visible
            obj.ViewObject.Transparency=80 if obj.Name!='Rear_Display_Frame' else 65
        doc.getObject('GH44_Tilt_Receiver').Label='Tilt receiver / horn interface (unchanged)'
    if plugs:
        for obj in doc.getObject('Inserted_Plug_Envelopes').Group:
            obj.ViewObject.ShapeColor=(.25,.57,.87)
            obj.ViewObject.Transparency=65
            obj.ViewObject.LineColor=(.15,.35,.65)
        doc.getObject('Inserted_Plug_Envelopes').Label='Potential 25 mm stacks - all ports (not actual cable selection)'
    labels=doc.addObject('App::DocumentObjectGroup','Net_Labels_View_Only')
    labels.Label='Net labels (view annotations, no engraving)'
    annotate(doc,labels,'Label_GND','GND (5)',13.49,15.2,5.0)
    annotate(doc,labels,'Label_5V','5V (5)',13.49,24.7,5.0)
    annotate(doc,labels,'Label_SCL','SCL (4)',42.70,30.0,5.0)
    annotate(doc,labels,'Label_SDA','SDA (4)',55.3,18.7,5.0)
    annotate(doc,labels,'Label_Input','4-pin IN',43.97,17.8,4.3)
    refs=reference_grid(doc)
    if full_context:
        # Keep the assembly readable; coordinate references are available in the tree.
        for obj in refs.Group:obj.ViewObject.Visibility=False
    doc.recompute();process()


def view_and_save(doc, path, image_name, rotation=ANGLE):
    A.setActiveDocument(doc.Name)
    view=G.activeDocument().activeView()
    view.setCameraType('Orthographic');view.setCameraOrientation(rotation.Q)
    view.fitAll();process()
    view.saveImage(str(OUT/image_name),1200,900,'White')
    doc.recompute();doc.saveAs(str(OUT/path));process()


assembly=A.openDocument(str(OUT/'Masthead_Accessory_PDB_PROVISIONAL.FCStd'))
assembly.Label='Gladiator - selected cut-down masthead PDB'
finish(assembly,full_context=True)
view_and_save(assembly,'Gladiator_Masthead_PDB_CutDown.FCStd','FreeCAD_Assembly.png')

board=A.newDocument('Gladiator_Masthead_PDB_BoardOnly')
board.Label='Gladiator - selected PDB - board only'
bank=board.addObject('App::DocumentObjectGroup','Power_Board')
for name in NAMES:
    original=assembly.getObject(name)
    obj=board.addObject('Part::Feature',name);obj.Shape=original.Shape.copy();bank.addObject(obj)
    for prop in ['SocketCount','BoardUVFirstPin','PhotoGridEstimate','SelectedPinRange','ReferenceOnly']:
        if prop in original.PropertiesList:
            kind='App::PropertyInteger' if prop=='SocketCount' else 'App::PropertyString'
            obj.addProperty(kind,prop,'Header');setattr(obj,prop,getattr(original,prop))
notes=board.addObject('App::FeaturePython','Build_Notes')
for key,value in {'Status':config['status'],'PinRanges':str(RANGES),'NextStep':'Board assembly; final soldered fit to verify',
                  'Measurements':'PCB 1.5 mm; PCB + female + Dupont plug total 25 mm; nominal socket widths and grid origin',
                  'ReferencesOnly':'Grid circles and net labels are view references, not drilled/engraved or printable features',
                  'Polarity':'Mechanical reference only; input pin order and solder wiring not assigned'}.items():
    notes.addProperty('App::PropertyString',key,'Review');setattr(notes,key,value)
finish(board)
G.activeDocument().activeView().setCameraOrientation(FACE.Q)
G.activeDocument().activeView().fitAll();process()
G.activeDocument().activeView().saveImage(str(OUT/'FreeCAD_Board_Face.png'),1200,900,'White')
view_and_save(board,'Gladiator_Masthead_PDB_BoardOnly.FCStd','FreeCAD_Board_3D.png')

full=A.openDocument(str(OUT/'Masthead_Accessory_PDB_ALL_PORTS_ENVELOPES.FCStd'))
full.Label='Gladiator - optional 25 mm plug clearance study'
finish(full,full_context=True,plugs=True)
view_and_save(full,'Gladiator_Masthead_PDB_PlugClearance.FCStd','FreeCAD_Plug_Clearance.png')

# Keep copied physical shapes exactly equal to the already checked source model.
validation={}
for name in NAMES:
    a=assembly.getObject(name).Shape;b=board.getObject(name).Shape
    assert a.isValid() and b.isValid() and abs(a.Volume-b.Volume)<1e-8
    validation[name]={'valid':True,'volume_mm3':a.Volume}
(OUT/'freecad_view_preparation.json').write_text(json.dumps({'physical_shapes_unchanged':validation,
 'files':['Gladiator_Masthead_PDB_CutDown.FCStd','Gladiator_Masthead_PDB_BoardOnly.FCStd','Gladiator_Masthead_PDB_PlugClearance.FCStd'],
 'gui_view_data_saved':True,'references':'Grid markers, colors and labels are view aids only; no holder/PCB physical geometry added'},indent=2)+'\n')
print('GUI-ready selected FreeCAD documents and native previews saved.',flush=True)
for doc in [assembly,board,full]:A.closeDocument(doc.Name)
G.getMainWindow().close()
