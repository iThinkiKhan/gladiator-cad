# BALANCE ESTIMATE. Masses are typical values or volume x density, NOT weighed. Printed PLA 1.24 g/cm3.
Mz=[]
def lump(n,m,c): Mz.append((n,m,c[0],c[1],c[2]))
def com(s):
    S=s.Solids; v=sum(x.Volume for x in S); return [sum(getattr(x.CenterOfMass,a)*x.Volume for x in S)/v for a in "xyz"],v/1000
fill=dict(Frame=.6,BatteryLid=.95)
for k,it in D.items.items():
    if it["kind"]=="piece": c,v=com(it["s"]); lump(k,v*1.24*fill.get(k,.95),c)
for k in range(4): lump("cell",47,(9.9+19.73*k,58.7,13.2))
lump("holder",35,(39.5,58.8,8)); lump("deck+brackets",90,(39.5,70,-6))
lump("motor L",130,(24.5,120,-16.5)); lump("motor R",130,(54.5,21,-16.5))
for s,x in (("L",-28.5),("R",107.5)): lump("track+wheels "+s,110,(x,70.5,-16.5))
lump("power cassette",95,(41,77,-15)); lump("driver L",65,(-28,116,52)); lump("driver R",65,(107,25,52))
lump("S3 board",45,(-27.5,49,38)); lump("power board",45,(108,86,32)); lump("hub board",15,(39.8,10,42)); lump("speaker",25,(111.5,132,38)); lump("wiring, screws",80,(39.5,70,30))

for r in [('mast', 33.976, 39.5, 112.7, 77.8), ('neck', 32.0416, 29.5, 105, 146.2), ('pan carriage', 5.332, -7.1, 66.4, 165.7), ('pan bearings', 44, 39.5, 113, 162.5), ('pan pulley', 7.725199999999999, 8.4, 81.9, 186.2), ('pedestal', 16.368000000000002, 39.5, 112.1, 190.5), ('rotor', 14.880000000000003, 39.5, 113, 162.4), ('pan servo', 10, 5, 78.5, 163.5), ('tilt servo', 10, 40.9, 113, 252.3), ('yoke', 16.070400000000003, 46.8, 111.2, 223), ('receiver', 11.904, 37.1, 98.3, 247.5), ('carrier', 19.096, 39.4, 86.2, 247.4), ('display frame', 21.328000000000003, 39.8, 130, 247.5), ('display', 12, 39.5, 143, 247.5), ('camera+cover', 31.096, 67.5, 64, 248), ('head ToF+frame', 11.844, 24, 70, 248), ('perfboard', 8, 0.2, 117, 247.5)]: lump(r[0],r[1],r[2:])
M=sum(r[1] for r in Mz); cg=[sum(r[1]*r[i] for r in Mz)/M for i in (2,3,4)]
front=(DRIVE["L"]+IDLER["R"])/2; rear=(IDLER["L"]+DRIVE["R"])/2; hh=cg[2]-FLOOR
deg=lambda a: math.degrees(math.atan(a/hh))
BAL=dict(total_g=round(M),cg=[round(c,1) for c in cg],cg_above_floor=round(hh,1),front_margin=round(front-cg[1],1),rear_margin=round(cg[1]-rear,1),tip_front_deg=round(deg(front-cg[1]),1),tip_rear_deg=round(deg(cg[1]-rear),1),tip_side_deg=round(deg(68),1),brake_g=round((front-cg[1])/hh,2),accel_g=round((cg[1]-rear)/hh,2),head_g=round(sum(r[1] for r in Mz if r[4]>140)))
D.P("BALANCE estimate",BAL)
