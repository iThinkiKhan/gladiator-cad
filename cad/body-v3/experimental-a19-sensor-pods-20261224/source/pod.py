# Drop-off sensor pod, revision 2 (2026-12-24): seat redrawn from the photo of the real VL53L0/1XV2 board, scaled from its 2.54 pin pitch.
# Outside shape, pod screws and beam are unchanged. Only the board seat moved, so the chip looks out of the middle of the window.
from lib import *
BL,BW,T=15.4,10.3,1.6        # board body (photo). Thickness assumed; 1.0 to 1.6 works
EAR,OAL=2.57,24.7            # rounded ears: radius, overall length
HOLE,HOLED=19.6,3.2          # screw holes, on the board centerline
CHIP=2.1                     # chip center off the board centerline, away from the pins
PIN=3.65                     # pin row off the centerline
CLR=.35                      # gap around the board
Y0=CHIP                      # board centerline in the pod frame: chip lands on the beam axis (y=0)
def _body():
    ca,sa=math.cos(B_),math.sin(B_)
    w=lambda q,p:(S_.y+q*ca-p*sa,S_.z-q*sa-p*ca)
    a,b=w(-8.8,-3.6),w(8.8,-3.6)
    s=fuse([box(-25,-9.8,0,25,12.2,2.4),prism_x([(a[0]-1.5,2),(a[0]-1.5,a[1]),a,b,(b[0],2)],-15.2,15.2)])
    c=[]
    for x in (-20.5,20.5): c+=[cyl(M2C,5,(x,1,-1)),cyl(2.3,2,(x,1,-.8))]
    return s,c
INS=[(-HOLE/2,Y0),(HOLE/2,Y0)]; REC,IL,BD=.5,3.0,4.0     # insert .5 below the seat, 3 long, bore 4.0 deep from the seat
def cutters():
    h=BW/2+CLR; p=Y0+PIN
    k=[box(-OAL/2-CLR,Y0-h,0,OAL/2+CLR,Y0+h,8),           # pocket, open at the back
       box(-7.6,p-1.4,-1.6,7.6,Y0+h,.5),                  # room for the solder joints
       box(-5,0,-1.6,5,p,.5),                             # joins it to the window, no thin rib between
       cone(3.4,3.4+14*math.tan(math.radians(15)),14,(0,0,0),(0,0,-1))]   # window, same as before
    return k+[cyl(M2I,BD+.1,(x,y,.1),(0,0,-1)) for x,y in INS]
def pod():
    s,c=_body(); return cut(s,[place(q,PB) for q in cutters()]+c)
def screw(i): x,y=INS[i]; return fuse([cyl(1,5,(x,y,T),(0,0,-1)),cyl(1.9,1.5,(x,y,T))])
def insert(i): x,y=INS[i]; return cyl(1.5,IL,(x,y,-REC),(0,0,-1)).cut(cyl(1,IL+2,(x,y,1),(0,0,-1)))
def pcb():
    e=[box(-HOLE/2,-EAR,0,HOLE/2,EAR,T)]+[cyl(EAR,T,(x,0,0)) for x in (-HOLE/2,HOLE/2)]
    return cut(fuse([box(-BL/2,-BW/2,0,BL/2,BW/2,T)]+e),[cyl(HOLED/2,4,(x,0,-1)) for x in (-HOLE/2,HOLE/2)])
def board():
    q=[pcb(),box(-2.2,-CHIP-1.2,-1,2.2,-CHIP+1.2,0),box(-7.62,PIN-1.25,T,7.62,PIN+1.25,T+2.5)]
    q+=[box(-6.35+i*2.54-.32,PIN-.32,-1.4,-6.35+i*2.54+.32,PIN+.32,T+8.5) for i in range(6)]
    q=comp(q); q.translate(V(0,Y0,0)); return q
def plug(): return box(-7.7,Y0+PIN-1.3,T+2.5,7.7,Y0+PIN+1.3,T+2.5+14+4)
