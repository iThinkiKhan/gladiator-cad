# A2 build on cad-lab

Run in a fresh copy of this folder's parent with source/ and the supplied A1.FCStd input (the original December 20 A1, SHA-256 starting 4d93756c). FreeCAD 1.0 GUI writes the two named A2 files and views. The numerical checks read back the saved assembly.

```sh
export PYTHONPATH=/usr/lib/freecad/lib OPENBLAS_NUM_THREADS=1
mkdir -p pictures checks models source/out
xvfb-run -a -s "-screen 0 2200x1600x24" freecad "$PWD/source/finish.py"
grep -x OK checks/build.txt
python3 source/verify.py
python3 source/export.py
python3 source/fit.py
PART=0/1 python3 source/check.py
MODE=fit ONLY=screws python3 source/check2.py
MODE=Sponson,Bay_Lid,Grille,Driver_Bar_Front python3 source/check2.py
for side in center L R; do python3 source/paths.py "$side"; done
```

Read the printed checks for any failures. The general access check uses shared left-side geometry as in A1. paths.py checks individual sides, tool envelopes and motion samples. check.py excludes pairs entirely within legacy reference hardware and uses A1's allowances for intended interferences, including press fits and the approximate deck and motor envelopes. The changed printed geometry uses a 0.001 mm³ overlap reporting threshold.

A1 helper code and hardware data are adapted from experimental-a1-20261220/source. service.py defines the new profiles, webs and assembly updates. body.py defines the common driver clamp. Dimensions use the left-hand frame and turn about (39.5,70.5) for the right side.
