import numpy as np, re, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
PZ=[15.58-2.54*k for k in range(8)]; HOUS=1.3; Z0,Z1=PZ[7]-2.1,PZ[0]+2.1; ZC=(PZ[0]+PZ[7])/2; L=20.43
fig=plt.figure(figsize=(19,8.2),constrained_layout=True); fig.suptitle("Plug stop for pre-made wires (v4 case): goes on from the side AFTER the plugs are seated",fontsize=15,fontweight="bold")
# ---- panel 1: view from the tray floor (to scale). x = mm from pin axis, right = toward board centre, left = toward side wall
ax=fig.add_subplot(1,3,1); ax.set_title("1  Seen from the tray floor, row of 8 plugs (to scale)",fontsize=11)
for z in PZ:
    ax.add_patch(Rectangle((-1.27,z-1.27),2.54,2.54,fill=False,ls="--",ec="k",lw=.8))
for z0,z1,w in ((Z0,ZC-L/2,1),(ZC+L/2,Z1,1)):
    ax.add_patch(Rectangle((-1.7,z0),3.8,z1-z0,fc="#2c6fd1",ec="k",lw=.6))           # end walls
ax.add_patch(Rectangle((.75,Z0),1.35,Z1-Z0,fc="#2c6fd1",ec="k",lw=.6))               # spine
for z in PZ:
    zt=z-1.27; 
for k in range(9):                                                                  # teeth at plug boundaries
    zc=PZ[0]+1.27-2.54*k
    ax.add_patch(Rectangle((-1.7,zc-.4),2.45,.8,fc="#2c6fd1",ec="k",lw=.6)) if 0<k<8 else None
for z in PZ: ax.add_patch(Circle((0,z),.7,fc="#d63030",ec="k",lw=.5))
for x0,x1,z0,z1 in ((-1.7,2.1,-4.8,-3.7),(1.1,2.6,10.0,12.6)):
    ax.add_patch(Rectangle((x0,z0),x1-x0,z1-z0,fill=False,hatch="////",ec="#555",lw=.8))
ax.add_patch(Circle((7.4,16.0),3.0,fill=False,ls=":",ec="#777")); ax.text(7.4,16.0,"M3 driver\nhead pocket\n(floor)",ha="center",va="center",fontsize=7,color="#555")
ax.annotate("",xy=(-3.6,ZC),xytext=(5.2,ZC),arrowprops=dict(arrowstyle="-|>",lw=3,color="#e08a00"))
ax.text(2.6,ZC+.9,"stop slides in this way",ha="left",va="bottom",fontsize=9,color="#a05f00",fontweight="bold",bbox=dict(fc="w",ec="none",pad=1))
ax.text(-6.8,Z1+.3,"side\nwall",fontsize=8,ha="center"); ax.text(-7.8,-7.9,"blue = printed stop, red = wire in its lane,\ndashed = plug, hatched = tray floor pads behind it",fontsize=8)
ax.set_xlim(-8,11); ax.set_ylim(-9,20.5); ax.set_aspect("equal"); ax.set_xlabel("mm from pin axis (left = toward side wall)"); ax.set_ylabel("mm along the row")
# ---- panel 2: side section through one plug, to scale (y = mm behind the plug end, down)
ax=fig.add_subplot(1,3,2); ax.set_title("2  Side section through one plug (to scale)",fontsize=11)
ax.add_patch(Rectangle((-1.27,-14),2.54,14,fc="#2b2b2b")); ax.text(2.0,-8,"Dupont plug (pre-made, wire\nalready attached)",fontsize=8.5,va="center")
ax.add_patch(Rectangle((-5,-15.3),10,.8,fc="#2c7d50")); ax.text(5.3,-15,"PCB",fontsize=8,va="center")
ax.add_patch(Rectangle((-.5,-14.5),1.0,.01,fc="k"))
ax.add_patch(Rectangle((.75,0),1.35,1.0,fc="#2c6fd1",ec="k",lw=.6)); ax.add_patch(Rectangle((-1.7,0),2.45,1.0,fc="#2c6fd1",ec="none",alpha=.0))
ax.text(2.6,0.5,"comb: plug END rests on it",fontsize=8.5,color="#1c4f9c",va="center")
ax.add_patch(Rectangle((1.1,1.4),1.5,1.6,fc="none",hatch="////",ec="#555")); ax.text(2.9,2.3,"floor pad, 0.4 mm behind",fontsize=8.5,color="#444",va="center")
ax.add_patch(Rectangle((-8,3),16,1.2,fc="#9aa1a8")); ax.text(-7.6,3.6,"tray floor",fontsize=8.5,va="center")
ax.plot([0,0],[0,2.0],color="#d63030",lw=6,solid_capstyle="round"); ax.plot([0,-6],[2.0,2.0],color="#d63030",lw=6,solid_capstyle="round")
ax.text(-7.6,1.1,"wire leaves the plug,\nturns toward the wall",fontsize=8.5,color="#d63030",ha="left",va="bottom")
ax.text(-7.6,-13.2,"If the plug starts to back off\nits pin it pushes the stop onto\nthe pad after 0.4 mm and stops.",fontsize=8.5,color="#a05f00")
ax.text(2.0,-4.0,"the two end walls are not in this section:",fontsize=8,color="#1c4f9c"); ax.text(2.0,-3.0,"they stand 6 mm up the end plugs",fontsize=8,color="#1c4f9c")
ax.set_xlim(-8.2,12.5); ax.set_ylim(4.6,-16.2); ax.set_aspect("equal"); ax.set_xlabel("mm from pin axis (left = toward side wall)"); ax.set_ylabel("mm behind the plug end")
# ---- panel 3: 3D of the printed part as it sits on the bed
ax=fig.add_subplot(1,3,3,projection="3d"); ax.set_title("3  The printed part, as it prints (comb face down)",fontsize=11)
b=open("stl/Plug_Stop_B_as_v4.stl","rb").read()
import struct
if b[:5]==b"solid" and b"facet" in b[:400]:
    v=np.array([[float(x) for x in m.groups()] for m in re.finditer(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)",b)]).reshape(-1,3,3)
else:
    n=struct.unpack("<I",b[80:84])[0]; d=np.frombuffer(b[84:],dtype=np.dtype([("n","<3f4"),("v","<9f4"),("a","<u2")]),count=n); v=d["v"].reshape(-1,3,3)
nrm=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); nrm/=np.linalg.norm(nrm,axis=1)[:,None]+1e-12
sh=0.55+0.45*np.clip(nrm@np.array([.4,-.5,.75])/1.0,0,1)
pc=Poly3DCollection(v,facecolors=[(0.17*s+.05,.43*s+.1,.82*s+.1,1) for s in sh],edgecolors=(0,0,0,.25),linewidths=.3); ax.add_collection3d(pc)
ax.set_xlim(0,24); ax.set_ylim(-10,14); ax.set_zlim(0,24); ax.set_box_aspect((24,24,24)); ax.view_init(32,-58)
ax.set_xlabel("x"); ax.set_ylabel("y"); ax.set_zlabel("z"); ax.set_xticks([]); ax.set_yticks([]); ax.set_zticks([])
ax.text2D(.02,-.04,"%.1f x %.1f x %.1f mm. No supports, no brim."%tuple(sorted(v.reshape(-1,3).max(0)-v.reshape(-1,3).min(0),reverse=True)[:3][::-1]),transform=ax.transAxes,fontsize=7.5)
plt.savefig("plug_stop_how_it_works.png",dpi=110)
