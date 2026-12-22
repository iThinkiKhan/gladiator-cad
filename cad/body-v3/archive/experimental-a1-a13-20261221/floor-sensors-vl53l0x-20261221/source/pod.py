# Floor sensor pod for the ordered VL53L0X boards (DiGiYes GY-VL53L0XV2, listed 0.43 x 0.98 in = 10.9 x 24.9 mm).
# Outside shape, screws and beam angle are the A1 pod. Only the board seat changes.
from lib import *
L,W,T=25.0,10.9,1.6          # board: listing size, thickness assumed
HOLE=19.3                    # hole spacing of the generic GY-530, not measured; M2 in a 3 mm hole accepts 18.3 to 20.3
HS=int(os.environ.get("HS","1"))   # which long edge carries the 6-pin header (board y sign)
SW,LIP,CLR=11.3,1.2,.35
def ybox(x0,a,z0,x1,b,z1): return box(x0,min(a*HS,b*HS),z0,x1,max(a*HS,b*HS),z1)   # a,b positive = header side
def old_pod():
    s,b=_body(); c=[box(-12.8,-6.7,0,20,6.7,1.95),box(-12.8,-5.5,1.5,20,5.5,6),box(-9,-5.5,-1.6,9,5.5,.5),cone(3.2,3.2+14*math.tan(math.radians(18)),14,(0,0,0),(0,0,-1))]
    return fuse([cut(s,[place(q,PB) for q in c]+b),place(box(13.2,-6.6,1.35,14.2,-3,2.1),PB)])
def _body():
    ca,sa=math.cos(B_),math.sin(B_)
    w=lambda q,p:(S_.y+q*ca-p*sa,S_.z-q*sa-p*ca)
    a,b=w(-8.8,-3.6),w(8.8,-3.6)
    s=fuse([box(-25,-9.8,0,25,12.2,2.4),prism_x([(a[0]-1.5,2),(a[0]-1.5,a[1]),a,b,(b[0],2)],-15.2,15.2)])
    c=[]
    for x in (-20.5,20.5): c+=[cyl(M2C,5,(x,1,-1)),cyl(2.3,2,(x,1,-.8))]
    return s,c
INS=[(-HOLE/2,0),(HOLE/2,0)]; REC,IL,BD=.5,3.0,4.5   # insert sits .5 below the seat, 3 long, bore 4.5 deep from the seat
def pod():                       # board drops in from the back; two M2x5 through its holes into heat-set inserts
    s,c=_body(); h=SW/2
    k=[box(-12.8,-h,0,12.8,h,8),                   # open pocket
       ybox(-6.9,h,-1.6,6.9,-(h-1.3),.5),          # front recess: sensor and parts
       ybox(-8.4,h,-1.6,8.4,2.8,.5),               # front recess: header solder joints
       cone(3.4,3.4+14*math.tan(math.radians(15)),14,(0,0,0),(0,0,-1))]   # window, takes a lens up to 1 mm off center
    k+=[cyl(M2I,BD+.1,(x,y,.1),(0,0,-1)) for x,y in INS]
    return cut(s,[place(q,PB) for q in k]+c)
def screw(i): x,y=INS[i]; return fuse([cyl(1,5,(x,y,T),(0,0,-1)),cyl(1.9,1.5,(x,y,T))])
def insert(i): x,y=INS[i]; return cyl(1.5,IL,(x,y,-REC),(0,0,-1)).cut(cyl(1,IL+2,(x,y,1),(0,0,-1)))
def board():
    p=cut(box(-L/2,-W/2,0,L/2,W/2,T),[cyl(1.5,4,(x,0,-1)) for x in (-HOLE/2,HOLE/2)])
    y=W/2-1.35
    return comp([p,box(-2.2,-1.2,-1,2.2,1.2,0),ybox(-7.62,y-1.25,T,7.62,y+1.25,T+2.5)]+[ybox(-6.35+i*2.54-.32,y-.32,-1.4,-6.35+i*2.54+.32,y+.32,T+8.5) for i in range(6)])
def plug():                  # 6 Dupont shells on the header + wire bend
    y=W/2-1.35; return ybox(-7.7,y-1.3,T+2.5,7.7,y+1.3,T+2.5+14+4)
