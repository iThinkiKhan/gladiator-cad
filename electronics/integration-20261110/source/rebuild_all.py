"""Rebuild on cad-lab with explicit argument lists, preserving input CAD."""
import json,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parents[1]
def run(*args):
 print('Running:', ' '.join(str(a) for a in args),flush=True)
 subprocess.run([str(a) for a in args],cwd=O,check=True)
cli=Path.home()/'bin/kicad-cli';wv=Path.home()/'bin/wireviz'
run(sys.executable,'source/build_electrical.py')
run(cli,'sch','erc','--format','json','-o','erc.json','Gladiator_Connections.kicad_sch')
run(cli,'sch','export','netlist','--format','kicadxml','-o','netlist.xml','Gladiator_Connections.kicad_sch')
run(sys.executable,'source/validate_and_harness.py')
run(sys.executable,'source/build_audit.py')
run(sys.executable,'source/power_path.py')
for f in sorted(O.glob('*_Harness.yml')):run(wv,'-f','hps','-o','harness',f.name)
run(cli,'sch','export','svg','-o','schematic-svg/','Gladiator_Connections.kicad_sch')
run('xvfb-run','-a',sys.executable,'source/render_schematic.py')
run('xvfb-run','-a',sys.executable,'source/build_freecad.py')
reports=[json.loads((O/f).read_text()) for f in ['freecad-validation.json','electrical-validation.json']]
if not all(x['passed'] for x in reports):raise SystemExit('Validation failed')
print('Native and electrical rebuild passed',flush=True)
