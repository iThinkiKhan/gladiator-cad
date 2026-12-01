"""Install only this project's FeaturePython runtime in FreeCAD's user Mod directory."""
import sys,hashlib,shutil,datetime
from pathlib import Path
sys.path.append('/usr/lib/freecad/lib')
import FreeCAD as A
from datetime import datetime as TaskClock
O=Path(__file__).resolve().parents[1]
target=Path(A.getUserAppDataDir())/'Mod/GladiatorHarness'
target.mkdir(parents=True,exist_ok=True)
for src in (O/'runtime/GladiatorHarness').glob('*.py'):
 dst=target/src.name
 if dst.exists() and dst.read_bytes()!=src.read_bytes():
  backup=target/'backups'/TaskClock.now().strftime('%Y%m%dT%H%M%S');backup.mkdir(parents=True,exist_ok=True);shutil.copy2(dst,backup/src.name)
 shutil.copy2(src,dst)
print('Installed persistent harness runtime:',target)
