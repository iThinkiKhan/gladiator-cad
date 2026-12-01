"""Persistent FreeCAD harness objects. Geometry is a design envelope, not an as-built survey."""
import math,json
import FreeCAD as A
import Part
V=A.Vector
SCHEMA=1

def add(o,typ,name,value,group='Harness',readonly=False):
    if name not in o.PropertiesList:o.addProperty(typ,name,group)
    setattr(o,name,value)
    if readonly:o.setEditorMode(name,1)

def value(x):return float(x.Value) if hasattr(x,'Value') else float(x)
def unit(v,fallback=None):
    return v/v.Length if v.Length>1e-9 else (fallback or V(0,0,1))

class Serializable:
    def dumps(self):return {'schema':SCHEMA}
    def loads(self,state):pass
    def __getstate__(self):return None
    def __setstate__(self,state):pass

class Port(Serializable):
    def __init__(self,o):o.Proxy=self
    def execute(self,o):
        p=o.Component.getGlobalPlacement().multVec(o.LocalPosition)
        o.WorldPosition=p;o.Shape=Part.Vertex(p)
    def onDocumentRestored(self,o):o.touch()

def make_port(doc,name,component,position,net,terminal,status,ancestors):
    o=doc.addObject('Part::FeaturePython',name)
    add(o,'App::PropertyLinkGlobal','Component',component,'Endpoint')
    add(o,'App::PropertyLinkListGlobal','AssemblyDependencies',ancestors,'Endpoint')
    add(o,'App::PropertyVector','LocalPosition',position,'Endpoint')
    add(o,'App::PropertyVector','WorldPosition',V(),'Calculated',True)
    add(o,'App::PropertyString','Net',net,'Endpoint')
    add(o,'App::PropertyString','Terminal',terminal,'Endpoint')
    add(o,'App::PropertyString','PhysicalContact','UNASSIGNED - actual header/socket/hole not traced','Endpoint')
    add(o,'App::PropertyBool','ContactVerified',False,'Evidence')
    add(o,'App::PropertyString','CoordinateStatus',status,'Evidence')
    Port(o);o.ViewObject.Proxy=0;o.Label=terminal+' : '+net
    o.ViewObject.PointSize=5;o.ViewObject.PointColor=(.9,.65,.15);o.ViewObject.Visibility=False
    return o

def spline(a,b,via,t0,t1,direction,amp):
    points=[a]+list(via)+[b]
    # Insert a controlled service bight in the longest span, preserving routed waypoints.
    lengths=[(points[i+1]-points[i]).Length for i in range(len(points)-1)]
    k=max(range(len(lengths)),key=lengths.__getitem__)
    mid=(points[k]+points[k+1])*.5+direction*amp
    points.insert(k+1,mid)
    clean=[points[0]]
    for p in points[1:]:
        if (p-clean[-1]).Length>1e-5:clean.append(p)
    # A clamped control-polygon spline stays inside the guides' convex hull.
    # Interpolating all guides can overshoot into tight loops at short deck spans.
    clean=[clean[0],clean[0]+t0*min(20,(clean[1]-clean[0]).Length/3)]+clean[1:-1]+[clean[-1]-t1*min(20,(clean[-1]-clean[-2]).Length/3),clean[-1]]
    degree=min(3,len(clean)-1);nk=len(clean)-degree+1
    c=Part.BSplineCurve();c.buildFromPolesMultsKnots(clean,[degree+1]+[1]*(nk-2)+[degree+1],list(range(nk)),False,degree)
    return c.toShape()

def free_arc(a,b,la,lb,total,direction):
    """Smooth connector-inclusive circular service loop, with tangent end envelopes."""
    chord=unit(b-a);distance=(b-a).Length;free=total-la-lb
    if total<=distance+.001 or free<=.01:
        return Part.makeLine(a+chord*la,b-chord*lb),chord,chord,0
    def gap(h):
        x=(la+lb)*math.cos(h)+free*math.sin(h)/h
        y=(la-lb)*math.sin(h)
        return math.hypot(x,y)-distance
    lo=1e-7;hi=math.pi-1e-6
    # Use the first root; the arc stays on the selected side of the tip chord.
    for i in range(1,201):
        h=(math.pi-1e-6)*i/200
        if gap(h)<=0:hi=h;break
    for _ in range(45):
        h=(lo+hi)/2
        if gap(h)>0:lo=h
        else:hi=h
    h=(lo+hi)/2;x=(la+lb)*math.cos(h)+free*math.sin(h)/h;y=(la-lb)*math.sin(h)
    phi=math.atan2(y,x);u=chord*math.cos(phi)-direction*math.sin(phi);v=chord*math.sin(phi)+direction*math.cos(phi)
    t0=u*math.cos(h)+v*math.sin(h);t1=u*math.cos(h)-v*math.sin(h)
    ae=a+t0*la;be=b-t1*lb;radius=free/(2*h)
    mid=(ae+be)*.5+v*(radius*(1-math.cos(h)))
    return Part.Arc(ae,mid,be).toShape(),t0,t1,radius*(1-math.cos(h))

def connector(p,d,length,width,kind):
    if length<1e-5:return None
    if kind=='Female':
        s=Part.makeBox(width,width,length,V(-width/2,-width/2,0))
        hole=Part.makeBox(.8,.8,max(.1,length-.6),V(-.4,-.4,-.01));s=s.cut(hole)
    elif kind=='Male':
        protrude=min(2.0,length*.4)
        body=Part.makeBox(width,width,max(.1,length-protrude),V(-width/2,-width/2,protrude))
        metal=Part.makeBox(.64,.64,protrude,V(-.32,-.32,0));s=Part.Compound([body,metal])
    else:s=Part.makeBox(width,width,length,V(-width/2,-width/2,0))
    s.Placement=A.Placement(p,A.Rotation(V(0,0,1),d))
    return s

class Cable(Serializable):
    def __init__(self,o):o.Proxy=self
    def execute(self,o):
        try:self.calculate(o)
        except Exception as e:
            o.GeometryStatus='ERROR: '+str(e)
            if o.ViewObject:o.ViewObject.ShapeColor=(.95,.1,.1)
    def calculate(self,o):
        a=o.FromPort.WorldPosition;b=o.ToPort.WorldPosition
        if (a-b).Length<.01:
            o.Shape=Part.Shape();o.GeometryStatus='Coincident endpoints - edit planning anchors';return
        via=[o.RouteFrame.getGlobalPlacement().multVec(p) for p in o.Waypoints] if o.RouteFrame else list(o.Waypoints)
        pts=[a]+via+[b];t0=unit(pts[1]-a);t1=unit(b-pts[-2])
        la=value(o.EndAAdvance);lb=value(o.EndBAdvance)
        ae=a+t0*la;be=b-t1*lb
        if (ae-be).Length<.01:be=be+V(0,0,.1)
        direction=unit(o.SlackDirection)
        chord=unit(be-ae)
        direction=direction-chord*direction.dot(chord)
        if direction.Length<.01:direction=chord.cross(V(0,1,0))
        direction=unit(direction)
        edge=spline(ae,be,via,t0,t1,direction,0) if via else Part.makeLine(ae,be)
        minimum=edge.Length+la+lb
        typ=str(o.LengthClass)
        target=117.0 if typ=='Dupont117' else 220.0 if typ=='Dupont220' else value(o.CustomDesignLength)
        if target<=0:target=minimum+value(o.ServiceAllowance)
        free_target=max(.01,target-la-lb)
        amp=0.0
        if not via:
            edge,t0,t1,amp=free_arc(a,b,la,lb,max(target,minimum),direction)
            ae=a+t0*la;be=b-t1*lb
        elif minimum+0.05<target:
            lo=0.0;hi=max(10,target)
            for _ in range(10):
                if spline(ae,be,via,t0,t1,direction,hi).Length>=free_target:break
                hi*=2
            for _ in range(28):
                amp=(lo+hi)/2;trial=spline(ae,be,via,t0,t1,direction,amp)
                if trial.Length<free_target:lo=amp
                else:hi=amp
            edge=spline(ae,be,via,t0,t1,direction,amp)
        tube=None;geometry='Sweep'
        try:
            profile=Part.Wire([Part.makeCircle(value(o.InsulationOD)/2,ae,edge.tangentAt(edge.FirstParameter))])
            tube=Part.Wire([edge]).makePipeShell([profile],True,False)
            if not tube.isValid():raise ValueError('Invalid sweep')
        except Exception:
            geometry='Capsule envelope fallback'
            ps=edge.discretize(Number=25);parts=[];rad=value(o.InsulationOD)/2
            for p,q in zip(ps,ps[1:]):
                d=q-p
                if d.Length>1e-5:parts.append(Part.makeCylinder(rad,d.Length,p,unit(d)))
            parts += [Part.makeSphere(rad,p) for p in ps]
            tube=Part.Compound(parts)
        pieces=[tube]
        for p,d,l,k in [(a,t0,la,str(o.EndAType)),(b,-t1,lb,str(o.EndBType))]:
            s=connector(p,d,l,value(o.ConnectorWidth),k)
            if s is not None:pieces.append(s)
        o.Shape=Part.Compound(pieces)
        o.PathLength=edge.Length+la+lb;o.MinimumRouteLength=minimum;o.DesignAssemblyLength=target
        o.ReachMargin=target-minimum;o.LengthError=o.PathLength.Value-target;o.BightAmplitude=amp
        rads=[]
        for i in range(1,40):
            try:
                k=edge.curvatureAt(edge.FirstParameter+(edge.LastParameter-edge.FirstParameter)*i/40)
                if k>1e-7:rads.append(1/k)
            except Exception:pass
        o.SampledBendRadius=min(rads) if rads else 0
        states=[]
        if o.FromPort.Net!=o.Net or o.ToPort.Net!=o.Net:states.append('NET MISMATCH')
        if minimum>target+.05:states.append('TOO SHORT')
        if rads and min(rads)<value(o.DesignBendRadius):states.append('BEND REVIEW')
        o.DesignStatus='; '.join(states) if states else 'LENGTH / NET CHECKS PASS - physical routing unqualified'
        o.GeometryStatus=geometry+'; insulation and connector envelopes use editable nominal dimensions'
        if o.ViewObject:o.ViewObject.ShapeColor=(.95,.1,.1) if ('NET MISMATCH' in states or 'TOO SHORT' in states) else o.DisplayColour
    def onDocumentRestored(self,o):o.touch()

def make_cable(doc,name,a,b,net,lengthclass,colour,category,evidence):
    o=doc.addObject('Part::FeaturePython',name)
    for key,val in [('FromPort',a),('ToPort',b)]:add(o,'App::PropertyLink',key,val,'Connection')
    add(o,'App::PropertyString','Net',net,'Connection')
    add(o,'App::PropertyString','MappingStatus',evidence,'Evidence')
    add(o,'App::PropertyString','WireFamily',category,'Connection')
    add(o,'App::PropertyEnumeration','LengthClass',['Dupont117','Dupont220','CustomMast','CustomPower','CustomInternal','Coax','CustomDesign'])
    o.LengthClass=lengthclass
    for key in ['EndAType','EndBType']:
        add(o,'App::PropertyEnumeration',key,['Unknown','Female','Male','Ferrule','Solder','Terminal','Coax'])
    for key,default in [('EndAAdvance',8.0),('EndBAdvance',8.0),('ConnectorWidth',2.6),('InsulationOD',1.4),('DesignBendRadius',7.0),('ServiceAllowance',20.0),('CustomDesignLength',0.0),('InstalledMeasuredLength',0.0)]:
        add(o,'App::PropertyLength',key,default,'Dimensions')
    add(o,'App::PropertyString','DimensionEvidence','117/220mm INCLUDE both connectors, Jim2026-11-23. Individual end genders, OD, connector spans and bend limits are unmeasured study parameters. InstalledMeasuredLength=0 means unknown.','Evidence')
    add(o,'App::PropertyVectorList','Waypoints',[],'Routing')
    add(o,'App::PropertyLinkGlobal','RouteFrame',None,'Routing')
    add(o,'App::PropertyVector','SlackDirection',V(0,0,1),'Routing')
    add(o,'App::PropertyColor','DisplayColour',colour,'Display')
    for key in ['PathLength','MinimumRouteLength','DesignAssemblyLength','ReachMargin','LengthError','SampledBendRadius','BightAmplitude']:
        add(o,'App::PropertyDistance' if key in ['ReachMargin','LengthError'] else 'App::PropertyLength',key,0.0,'Calculated',True)
    for key in ['DesignStatus','GeometryStatus']:add(o,'App::PropertyString',key,'Awaiting recompute','Calculated',True)
    Cable(o);o.ViewObject.Proxy=0;o.ViewObject.LineColor=(.15,.15,.15);o.ViewObject.DisplayMode='Flat Lines'
    o.Label=name+' : '+net
    return o

def export_design(doc,path):
    r={'schema_version':1,'scope':'Editable design snapshot; proposed physical routes/contact allocations are not as-built verification','assemblies':{},'components':{},'ports':{},'wires':{}}
    for o in doc.Objects:
        if o.TypeId=='App::Part' and o.Name in ['Mechanical','Frame_Assembly','Mast_Fixed','Pan_Assembly','Tilt_Assembly','Head_Rear_PassThrough','Rail_Left_Assembly','Rail_Right_Assembly','Upper_Deck_Assembly','Lower_Deck_Assembly']:
            p=o.Placement;r['assemblies'][o.Name]={'placement_base':list(p.Base),'rotation_quaternion':list(p.Rotation.Q)}
        if 'ComponentRef' in o.PropertiesList:
            p=o.Placement;r['components'][o.Name]={'reference':o.ComponentRef,'placement_base':list(p.Base),'rotation_quaternion':list(p.Rotation.Q)}
        if isinstance(getattr(o,'Proxy',None),Port):r['ports'][o.Name]={'component':o.Component.Name,'offset':list(o.LocalPosition),'net':o.Net,'coordinate_status':o.CoordinateStatus,'physical_contact':o.PhysicalContact,'contact_verified':o.ContactVerified}
        if isinstance(getattr(o,'Proxy',None),Cable):
            r['wires'][o.Name]={k:(value(getattr(o,k)) if k in ['EndAAdvance','EndBAdvance','ConnectorWidth','InsulationOD','DesignBendRadius','ServiceAllowance','CustomDesignLength','InstalledMeasuredLength'] else str(getattr(o,k))) for k in ['Net','LengthClass','EndAType','EndBType','EndAAdvance','EndBAdvance','ConnectorWidth','InsulationOD','DesignBendRadius','ServiceAllowance','CustomDesignLength','InstalledMeasuredLength','MappingStatus']}
            r['wires'][o.Name].update(from_port=o.FromPort.Name,to_port=o.ToPort.Name,waypoints=[list(p) for p in o.Waypoints],slack_direction=list(o.SlackDirection),route_frame=o.RouteFrame.Name if o.RouteFrame else None)
    from pathlib import Path
    Path(path).write_text(json.dumps(r,indent=2)+'\n');return r

def restore_design(doc,path):
    from pathlib import Path
    r=json.loads(Path(path).read_text())
    for name,v in dict(r.get('assemblies',{}),**r.get('components',{})).items():
        o=doc.getObject(name)
        if o:o.Placement=A.Placement(V(*v['placement_base']),A.Rotation(*v['rotation_quaternion']))
    for name,v in r.get('ports',{}).items():
        o=doc.getObject(name)
        if o:
            o.LocalPosition=V(*v['offset'])
            if 'physical_contact' in v:o.PhysicalContact=v['physical_contact']
            if 'contact_verified' in v:o.ContactVerified=v['contact_verified']
            if 'coordinate_status' in v:o.CoordinateStatus=v['coordinate_status']
    for name,v in r.get('wires',{}).items():
        o=doc.getObject(name)
        if not o:continue
        for k,val in v.items():
            if k in o.PropertiesList and k not in ['Waypoints','SlackDirection','RouteFrame']:setattr(o,k,val)
        o.FromPort=doc.getObject(v['from_port']);o.ToPort=doc.getObject(v['to_port'])
        o.RouteFrame=doc.getObject(v['route_frame']) if v.get('route_frame') else None
        o.Waypoints=[V(*p) for p in v['waypoints']];o.SlackDirection=V(*v['slack_direction'])
    doc.recompute()
