import json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch
o=json.load(open("outlines.json"))["new"]
fig=plt.figure(figsize=(11.5,13),dpi=130); ax=fig.add_axes([0.04,0.04,0.6,0.9])
v=[];c=[]
for w in o: v+=w+[w[0]]; c+=[Path.MOVETO]+[Path.LINETO]*(len(w)-1)+[Path.CLOSEPOLY]
ax.add_patch(PathPatch(Path(v,c),fc="#a3161a",ec="k",lw=0.8))
H=[("A",3.0,7.6,"rear corner bolt (clamp)",-10,3),("B",8,9,"small hole",17,5),("C",8,12.8,"small hole",17,16),
   ("D",4.05,31,"small hole (rear slot)",-10,31),("E",2.8,55.7,"left centre bolt (clamp)",-10,55.7),("F",60.3,55.7,"right centre bolt (clamp)",74,48),
   ("G",46,97,"small hole",36,91),("H",59.95,98.5,"small hole (front slot)",74,93),("J",53.2,108.85,"upper tab hole",32,110),
   ("K",41.5,128,"bottom-left bolt (clamp)",31,130),("L",60.5,126.5,"U-cut, nut under tensioner bolt",74,128)]
for k,x,y,_,lx,ly in H:
    ax.plot([x,lx],[y,ly],"-",color="black",lw=1.0,zorder=3)
    ax.plot(x,y,"o",color="yellow",ms=3.5,mec="k",mew=0.6,zorder=4)
    ax.text(lx,ly,k,fontsize=15,fontweight="bold",ha="center",va="center",zorder=5,bbox=dict(boxstyle="circle,pad=0.22",fc="#ffe066",ec="k"))
ax.set_xticks(range(0,66,5)); ax.set_yticks(range(0,141,5)); ax.tick_params(labelsize=7)
ax.grid(alpha=0.35,lw=0.6); ax.set_xlim(-15,80); ax.set_ylim(141,-5); ax.set_aspect("equal")
ax.set_title("Deck-fit coupon R4 - hole letters\nsame way round as your photos (5 mm grid)",fontsize=12)
t=fig.add_axes([0.66,0.04,0.33,0.9]); t.axis("off"); t.set_xlim(0,1); t.set_ylim(0,1)
t.text(0,0.97,"Letter  What it is",fontsize=11,fontweight="bold",family="monospace")
for i,(k,x,y,d,_,__) in enumerate(H): t.text(0,0.93-i*0.045,f"  {k}    {d}",fontsize=9.5,family="monospace")
y0=0.93-len(H)*0.045-0.04
t.text(0,y0,"Directions (as in your photos)",fontsize=11,fontweight="bold")
for i,s in enumerate(["up    = toward the rear (A end)","down  = toward the front (K, L)","left  = the A / E side","right = the F / L side","",
  "e.g. \"K 0.5 right\" or","\"A 1 up, 0.5 left\""]):
    t.text(0,y0-0.04-i*0.035,s,fontsize=9.5,family="monospace" if i<4 else None)
fig.savefig("Coupon_R4_hole_labels.png")
