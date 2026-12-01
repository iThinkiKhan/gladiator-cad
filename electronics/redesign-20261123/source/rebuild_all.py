"""Rebuild from frozen source geometry and explicit wiring plan. No hardware operations."""
import subprocess,sys,json,hashlib
from pathlib import Path
O=Path(__file__).resolve().parents[1]
def run(*args):subprocess.run([str(a) for a in args],cwd=O,check=True)
cli=Path.home()/'bin/kicad-cli'
for s in ['install_runtime.py','build_plan.py','build_schematic.py']:run(sys.executable,'source/'+s)
run(cli,'sch','export','netlist','--format','kicadxml','-o','netlist.xml','Gladiator_Connections.kicad_sch')
run(cli,'sch','erc','--format','json','-o','erc.json','Gladiator_Connections.kicad_sch')
run(sys.executable,'source/validate_electrical.py')
run('xvfb-run','-a',sys.executable,'source/build_model.py')
run(sys.executable,'source/validate_mechanical_interfaces.py')
run(sys.executable,'source/audit_mechanical.py')
run(sys.executable,'source/hardpoint_guide.py')
run(sys.executable,'source/validate_redesign.py')
run('timeout','50s','xvfb-run','-a','/usr/bin/freecad','--user-cfg','/tmp/gladiator-harness-test-20261123.cfg','source/check_workbench.FCMacro')
run(sys.executable,'source/finish_package.py')
print('Build, exact-netlist validation, fresh-process reopen and edit tests passed.')
