import FreeCADGui

class GladiatorHarnessWorkbench(FreeCADGui.Workbench):
    MenuText='Gladiator Harness'
    ToolTip='Edit individual wires, connector envelopes and movable assemblies'
    def Initialize(self):
        # InitGui startup globals are shared; keep commands in an imported module.
        import gladiator_gui
        commands=gladiator_gui.register_commands()
        self.appendToolbar('Gladiator wiring',commands)
        self.appendMenu('Gladiator wiring',commands)
    def GetClassName(self):return 'Gui::PythonWorkbench'

FreeCADGui.addWorkbench(GladiatorHarnessWorkbench())
