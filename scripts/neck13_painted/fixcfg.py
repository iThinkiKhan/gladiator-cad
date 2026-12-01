import json, sys, zipfile
src, dst, strip = sys.argv[1], sys.argv[2], sys.argv[3] == "strip"
z = zipfile.ZipFile(src); out = zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED)
for n in z.namelist():
    b = z.read(n)
    if n == "Metadata/project_settings.config":
        d = json.loads(b); d["curr_bed_type"] = "High Temp Plate"
        if strip: d["post_process"] = []
        print("bed", d["curr_bed_type"], "hot_plate_temp", d.get("hot_plate_temp"), d.get("hot_plate_temp_initial_layer"), "post_process", d["post_process"])
        b = json.dumps(d, indent=4).encode()
    out.writestr(n, b)
out.close()
