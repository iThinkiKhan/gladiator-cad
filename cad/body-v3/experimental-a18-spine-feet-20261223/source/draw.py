import json,sys,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as p
from matplotlib.path import Path; from matplotlib.patches import PathPatch,Circle,FancyBboxPatch
s=json.load(open("sec.json"))
def area(W): return PathPatch(Path([q for w in W for q in w],[c for w in W for c in [1]+[2]*(len(w)-1)]),fc="#c9ced6",ec="#4a5160",lw=1)
f,ax=p.subplots(1,2,figsize=(13.5,11.6))
for a,k,t in ((ax[0],"old","A17 (now)"),(ax[1],"new","A18 (proposed)")):
    a.add_patch(area(s[k+"4"])); a.set_xlim(-6,85); a.set_ylim(-9,146); a.set_aspect("equal"); a.axis("off"); a.set_title(t,fontsize=17,weight="bold")
    a.text(39.5,143,"FRONT",ha="center",fontsize=11,color="#555"); a.text(39.5,-7,"REAR",ha="center",fontsize=11,color="#555"); a.add_patch(Circle((39.5,113),7,fc="#aab1bd",ec="#4a5160",ls="--")); a.text(39.5,113,"boss\n14.0",ha="center",va="center",fontsize=10)
G,O="#1a8f3c","#e07b00"
def rng(a,x0,x1,y0,y1): a.add_patch(FancyBboxPatch((x0,y0),x1-x0,max(y1-y0,.01),boxstyle="round,pad=0.3",fc=G,ec="none",alpha=.85,zorder=5))
for x0,x1,y in ((9.4,11.8,8.7),(68.2,70.6,9.4),(10.1,13.7,127),(66.7,69.5,127)): rng(ax[0],x0,x1,y,y)
for x in (17.8,61.2): rng(ax[0],x,x,111,111)
rng(ax[1],9.4,11.8,8.7,10.2); rng(ax[1],68.2,70.6,12,12); rng(ax[1],10.1,13.7,127,127); rng(ax[1],66.7,69.5,127,127); rng(ax[1],17.3,19.5,111.1,111.5); rng(ax[1],59.5,61.7,111.1,111.5)
for x,y,r in ((10.6,9.4,4.5),(69.4,12,3.5),(18.4,111.3,3),(60.6,111.3,3),(11.9,127,3.5),(68.1,127,3.5)): ax[1].add_patch(Circle((x,y),r,fc="none",ec=O,lw=2,zorder=6))
def note(xy,t,x,y): ax[1].annotate(t,xy,(x,y),fontsize=11.5,ha="center",va="center",arrowprops=dict(arrowstyle="-",color="#222",lw=1.2),bbox=dict(boxstyle="round",fc="white",ec="#222"),zorder=9)
note((14.5,11.5),"1  Left rear bolt (shared with the\npower cassette): 2 mm of front-to-\nback room, wider washer",30,36); note((66.5,14),"2  Right rear bolt:\n2.6 mm further forward",55,57); note((19,108.5),"3  Two M2 screws: 3 mm of\nsideways room, with washers",39.5,84); note((60,108.5),"3  Two M2 screws: 3 mm of\nsideways room, with washers",39.5,84)
f.text(.5,.035,"Spine feet seen from above, cut 2 mm above the deck.   Green: where the screw center can sit.   Orange: washer.",ha="center",fontsize=12.5)
p.subplots_adjust(left=.01,right=.99,top=.95,bottom=.06,wspace=.02); p.savefig(sys.argv[1],dpi=100)
