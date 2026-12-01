#!/usr/bin/env python3
"""Render current user-reported loom mapping and relative bus grouping."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"cad/head/v2-mast-20261028/release/power-board-selected/wiring"
J=json.loads((OUT/"WIRING_PLAN.json").read_text())
BG="#f4f7fa"; INK="#173044"; C={c["net"]:c["color_hex"] for c in J["contacts_user_view"]}
def text(ax,x,y,t,size=12,**kw): ax.text(x,y,t,fontsize=size,color=INK,va="center",**kw)
def card(ax,x,y,w,h): ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.02",fc="white",ec="#ced9e2"))
def setup(h):
 f,a=plt.subplots(figsize=(13,h),dpi=150); f.patch.set_facecolor(BG);a.set(xlim=(0,13),ylim=(0,h));a.axis("off");f.subplots_adjust(left=0,right=1,bottom=0,top=1);return f,a
f,a=setup(7.6)
text(a,.5,7.15,"Masthead JST — current wiring",24,weight="bold")
text(a,.5,6.67,"Jim's reported order and colours • supersedes the earlier proposal",12)
card(a,.45,4.42,12.1,1.85)
text(a,.75,5.87,'VIEW: "connector facing down", read LEFT → RIGHT',16,weight="bold")
for i,c in enumerate(J["contacts_user_view"]):
 x=.8+i*3
 a.add_patch(FancyBboxPatch((x,4.67),2.45,.83,boxstyle="round,pad=0.02",fc=c["color_hex"],ec="none"))
 a.text(x+1.225,5.18,c["net"],fontsize=20,color="white",ha="center",va="center",weight="bold")
 a.text(x+1.225,4.86,c["colour"] if c["net"]!="GND" else "ground lead",fontsize=12,color="white",ha="center",va="center")
text(a,.65,4.05,"Red is reserved for VBATT. No VBATT position is assigned on this four-pin connector.",12,weight="bold")
card(a,.45,1.82,5.9,1.85);card(a,6.65,1.82,5.9,1.85)
text(a,.75,3.28,"LOWER WINDOW — POWER",14,weight="bold")
text(a,.75,2.78,"Yellow +5V and GND",13)
text(a,.75,2.32,"To the prepared primary PDB hookup",11)
text(a,6.95,3.28,"UPPER WINDOW — I²C",14,weight="bold")
text(a,6.95,2.78,"Green SCL and blue SDA",13)
text(a,6.95,2.32,"To assembled top-deck breadboard buses",11)
text(a,.5,1.35,"This handling view is not yet mapped to a specific mating face or the CAD axes.",12,weight="bold")
text(a,.5,.93,"Verify contacts through the mated pair by continuity. Earlier P1–P4 and opposite-face order are superseded.",10)
text(a,.5,.55,"Board and primary PDB hookup reported finished; cable completion and electrical tests unreported.",10)
text(a,.5,.22,"GND black remains the earlier plan; its colour was not explicitly reconfirmed. No physical CAD changes.",10)
f.savefig(OUT/"JST_and_Bus_Wiring_PROPOSED.png",facecolor=BG);plt.close(f)
f,a=setup(8.8)
text(a,.5,8.35,"Top-deck I²C buses — assembly report",23,weight="bold")
text(a,.5,7.88,"ONE empty buffer row between groups; C6 blocks access to the other planned row",12)
card(a,.45,1.8,6.0,5.65);card(a,6.75,1.8,5.8,5.65)
text(a,.8,7.05,"RELATIVE GROUPING ONLY",12,weight="bold")
xs=[1.7+i*.8 for i in range(5)]
for row in range(1,10):
 y=6.48-(row-1)*.49;net="SDA" if row<5 else "SCL" if row>5 else "EMPTY";col=C.get(net,"#bac5ce")
 text(a,.8,y,"R"+str(row),10)
 a.plot([xs[0]-.13,xs[-1]+.13],[y,y],c=col,lw=7,alpha=.15)
 for x in xs:a.add_patch(Circle((x,y),.075,fc="white",ec=col,lw=1.4))
 text(a,5.2,y,net,10,weight="bold")
# Commoning is a schematic concept, not an inspection of the soldered combs.
for rows,net in [([1,4],"SDA"),([6,9],"SCL")]:
 ys=[6.48-(row-1)*.49 for row in rows];a.plot([xs[-1],xs[-1]],ys,c=C[net],lw=3)
text(a,7.1,6.93,"SDA — BLUE",16,color_override=True) if False else None
text(a,7.1,6.93,"SDA — BLUE",16,weight="bold")
text(a,7.1,6.49,"Controller feed: GPIO8",12)
text(a,7.1,5.83,"SCL — GREEN",16,weight="bold")
text(a,7.1,5.39,"Controller feed: GPIO9",12)
text(a,7.1,4.7,"Buses assembled, per Jim.",13,weight="bold")
text(a,7.1,4.24,"Four rows per group follow the prior plan.",10)
text(a,7.1,3.8,"Physical row numbers, occupied holes and",10)
text(a,7.1,3.45,"remaining capacity have not been supplied.",10)
text(a,7.1,2.8,"Use a free hole in each matching group.",11)
text(a,7.1,2.37,"Keep the commoning bridges insulated.",11)
text(a,.5,1.35,"R1–R9 are illustrative labels, not actual breadboard numbers or an as-built hole map.",12,weight="bold")
text(a,.5,.93,"Power off: verify each group is common and the SDA and SCL groups remain electrically separate.",11)
text(a,.5,.53,"Signal colour/order changed from the earlier drawing. Shared ground and existing module supplies retained.",10)
text(a,.5,.22,"No powered operation or voltage test claimed. No extra pull-ups or firmware changes made.",10)
f.savefig(OUT/"Second_Deck_I2C_Bus_PROPOSED.png",facecolor=BG);plt.close(f)
print("Rendered current user-report diagrams")
