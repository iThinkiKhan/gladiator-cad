#!/bin/bash
set -e
cd ~/scratch_claude/paint13; W=w
true
python3 paint_neck13.py $W/plate.3mf $W/p.3mf | tail -4
python3 fixcfg.py $W/p.3mf $W/k0.3mf keep > /dev/null; python3 add_blocker_part.py $W/k0.3mf $W/k.3mf
python3 - <<PY
import re, zipfile
def rewrite(src, dst, fn):
    z = zipfile.ZipFile(src); files = {n: z.read(n) for n in z.namelist()}; z.close(); fn(files)
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as o:
        for n, b in files.items(): o.writestr(n, b)
def place(files):
    m = files["3D/3dmodel.model"].decode()
    m, k = re.subn(r"(<item objectid=\"\d+\"[^>]*transform=\")[^\"]+(\")", r"\g<1>1 0 0 0 1 0 0 0 1 69 64 0\2", m); assert k == 1
    files["3D/3dmodel.model"] = m.encode()
rewrite("w/k.3mf", "w/final.3mf", place)
PY
python3 - <<PY
import json, zipfile
z = zipfile.ZipFile("w/final.3mf"); files = {n: z.read(n) for n in z.namelist()}; order = z.namelist(); z.close()
d = json.loads(files["Metadata/project_settings.config"])
# Jim 2026-11-14: use the settings of the neck that printed fine (plateA.2.gcode, 1 Nov): first-layer values below
for k, v in (("brim_width", "5"), ("brim_object_gap", "0.2"), ("elefant_foot_compensation", "0.3"), ("elefant_foot_compensation_layers", "3"), ("elefant_foot_layers_density", "85%")):
    d[k] = v
files["Metadata/project_settings.config"] = json.dumps(d, indent=4).encode()
with zipfile.ZipFile("w/final.3mf", "w", zipfile.ZIP_DEFLATED) as o:
    for n in order: o.writestr(n, files[n])
print("patched 5 preset values to Jim's current ones")
PY
python3 ~/bin/orca_guard/fix_diff_lists.py $W/bk $W/final.3mf | tail -1
python3 ~/bin/orca_guard/fix_diff_lists.py --check $W/final.3mf
python3 fixcfg.py $W/final.3mf $W/test.3mf strip | tail -1
python3 - <<PY
import re, json, zipfile
z = zipfile.ZipFile("w/test.3mf"); files = {n: z.read(n) for n in z.namelist()}; z.close()
s = files["Metadata/model_settings.config"].decode()
for key in ("enable_support", "support_type", "support_on_build_plate_only"):
    s, k = re.subn(r"    <metadata key=\"%s\" value=\"[^\"]*\"/>\n" % key, "", s); assert k == 1
files["Metadata/model_settings.config"] = s.encode()
d = json.loads(files["Metadata/project_settings.config"]); d["enable_support"] = "1"; d["support_type"] = "tree(auto)"; d["support_on_build_plate_only"] = "0"; d["bridge_no_support"] = "0"
files["Metadata/project_settings.config"] = json.dumps(d, indent=4).encode()
with zipfile.ZipFile("w/testauto2.3mf", "w", zipfile.ZIP_DEFLATED) as o:
    for n, b in files.items(): o.writestr(n, b)
PY
rm -rf $W/s $W/sb; mkdir -p $W/s $W/sb
timeout 900 flatpak run --filesystem=$HOME com.orcaslicer.OrcaSlicer --slice 0 --outputdir $PWD/$W/s $W/test.3mf > $W/s/log.txt 2>&1
timeout 900 flatpak run --filesystem=$HOME com.orcaslicer.OrcaSlicer --slice 0 --outputdir $PWD/$W/sb $W/testauto2.3mf > $W/sb/log.txt 2>&1
echo "=== A: painted + per-object tree(manual) (3MF opened with its object settings)"; python3 /tmp/gscan3.py $W/s/plate_1.gcode | head -2
echo "=== B: paint only, preset supports turned on as tree(auto), object settings lost"; python3 /tmp/gscan3.py $W/sb/plate_1.gcode | head -2
for d in s sb; do python3 ~/bin/check-ender3-start.py $W/$d/plate_1.gcode | tail -1; done
