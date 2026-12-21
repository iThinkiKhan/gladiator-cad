from expansion import *

RESERVES = {
    "L": (-51,84,33, -8,140,55),
    "R": (88,-7,40, 131,68,61),
}

# Routing centerlines at the body openings. Bundles and connector heads
# use distinct checks so a connector need only pass through the wall.
LANES = {
    "Signal": [(-13,92,34),(17,92,34),(22,87,34),(22,53,34),(27,48,34),(94,48,34)],
    "Power": [(-13,122,34),(16,122,34),(21,117,34),(21,95,34),(26,90,34),(65,90,34),(70,91,34),(94,91,34)],
}

def solids(d,g):
    revised = set(g)
    old = [o for o in d.Objects if o.TypeId == "Part::Feature" and o.Visibility
           and o.Name not in revised and not o.Name.startswith((
               "Driver_Bar_","Grille_","Bay_Lid_","S_Grille","I_Grille",
               "I_Driver_bar","S_Driver_bar","S_Bay_lid","I_Bay_lid",
               "I_Driver_board","S_Driver_board"))]
    return list(g.items()) + [(o.Name,o.Shape) for o in old]


def segments(nodes, radius):
    edges=[]
    for a,b in zip(nodes,nodes[1:]):
        p,q=V(*a),V(*b)
        delta=q-p
        edges.append(Part.makeCylinder(radius, delta.Length,p,delta.normalize()))
    return edges


def collisions(q, others):
    return {n:round(v,3) for n,s in others if (v:=volume(s,q))>.03}


if __name__=="__main__":
    d=open_base()
    g=geometry(d)
    all_solids=solids(d,g)
    for side,dim in RESERVES.items():
        q=box(*dim)
        print("Expansion space",side,ft(q),collisions(q,all_solids),flush=True)
        if side=="R":
            # Stop once the bottom of the module is above the tub rim.
            print("Right tray withdrawal",[(i,collisions(q.translated(V(0,0,i)),all_solids)) for i in (0,5,10,15,20,25,30)],flush=True)
    for name, nodes in LANES.items():
        print(name,"routing",flush=True)
        for (p,q), s in zip(zip(nodes,nodes[1:]), segments(nodes, 2.5 if name=="Signal" else 3.5)):
            print(p,q,collisions(s,all_solids),flush=True)

    # Full pan of the low neck geometry. All head geometry above Z 150
    # already clears the front brackets in Z.
    for angle in range(0,360,15):
        neck=d.Neck.Shape.copy()
        neck.rotate(V(39.5,113,0),V(0,0,1),angle)
        for name,shape in g.items():
            if name.startswith(("Cradle","Driver","Heatsink")):
                hit=volume(shape,neck)
                if hit>.03:
                    print("neck sweep",angle,name,round(hit,2),flush=True)

