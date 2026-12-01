import FreeCAD as App
import FreeCADGui as Gui
import gladiator_harness as H
from PySide2 import QtWidgets

class Refresh:
    def GetResources(self):return {'MenuText':'Recompute wiring','ToolTip':'Update wires after component, port or route edits'}
    def IsActive(self):return App.ActiveDocument is not None
    def Activated(self):
        for o in App.ActiveDocument.Objects:
            if isinstance(getattr(o,'Proxy',None),(H.Port,H.Cable)):o.touch()
        App.ActiveDocument.recompute()

class Problems:
    def GetResources(self):return {'MenuText':'Select wiring issues','ToolTip':'Select wires requiring reach, net or bend review'}
    def IsActive(self):return App.ActiveDocument is not None
    def Activated(self):
        Gui.Selection.clearSelection()
        for o in App.ActiveDocument.Objects:
            if isinstance(getattr(o,'Proxy',None),H.Cable) and not o.DesignStatus.startswith('LENGTH / NET'):Gui.Selection.addSelection(o)

class Snapshot:
    def GetResources(self):return {'MenuText':'Export design snapshot','ToolTip':'Save edited assemblies, components, contacts and routes for rebuilding'}
    def IsActive(self):return App.ActiveDocument is not None
    def Activated(self):
        p,_=QtWidgets.QFileDialog.getSaveFileName(Gui.getMainWindow(),'Export Gladiator design snapshot','design-overrides.json','JSON (*.json)')
        if p:H.export_design(App.ActiveDocument,p)

class LoadSnapshot:
    def GetResources(self):return {'MenuText':'Restore design snapshot','ToolTip':'Restore a previously exported layout and routing configuration'}
    def IsActive(self):return App.ActiveDocument is not None
    def Activated(self):
        p,_=QtWidgets.QFileDialog.getOpenFileName(Gui.getMainWindow(),'Restore Gladiator design snapshot','','JSON (*.json)')
        if p:H.restore_design(App.ActiveDocument,p)


def register_commands():
    commands=['Gladiator_Recompute','Gladiator_Issues','Gladiator_Export','Gladiator_Restore']
    for name,cmd in zip(commands,[Refresh(),Problems(),Snapshot(),LoadSnapshot()]):Gui.addCommand(name,cmd)
    return commands

