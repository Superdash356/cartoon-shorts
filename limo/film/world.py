"""Golden-hour country road, stretch limo with a jammed sunroof, two bridges, warning bars. Limo stands still at the origin facing +Y; the world slides past it."""
import bpy,bmesh,math,random,sys,os
import numpy as np
from mathutils import Vector as V,Matrix as M,Quaternion as Q
R=math.radians; S=None; HERE=os.path.dirname(os.path.abspath(__file__))
ROOF=1.60; HOLE=(-.02,.95)   # sunroof: centre y; opening half sizes below
HX,HYB,HYF=.36,-.42,.33      # opening x half, y back edge, y front edge
def link(o,p=None): bpy.context.scene.collection.objects.link(o); o.parent=p; return o
def empty(n,p=None): return link(bpy.data.objects.new(n,None),p)
class N:
    def __init__(s,m): s.t=m.node_tree; s.b=next((n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED'),None)
    def n(s,k,**a):
        x=s.t.nodes.new(k)
        for q,v in a.items(): setattr(x,q,v)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def tex(s,k='Object',scale=None):
        c=s.n('ShaderNodeTexCoord').outputs[k]
        if scale is None: return c
        m=s.n('ShaderNodeMapping'); m.inputs['Scale'].default_value=scale; s.l(c,m.inputs[0]); return m.outputs[0]
    def noise(s,scale,det=5,vec=None,rough=.55):
        x=s.n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=det; x.inputs['Roughness'].default_value=rough; s.l(vec or s.tex(),x.inputs[0]); return x.outputs[0]
    def ramp(s,f,st):
        r=s.n('ShaderNodeValToRGB'); e=r.color_ramp.elements; s.l(f,r.inputs[0])
        while len(e)<len(st): e.new(.5)
        for q,(p,c) in zip(e,st): q.position=p; q.color=(*c,1) if len(c)==3 else c
        return r.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode); I=[i for i in x.inputs if i.type=='RGBA']
        for v,i in((f,x.inputs[0]),(a,I[0]),(b,I[1])):
            if hasattr(v,'is_output') or hasattr(v,'links'): s.l(v,i)
            else: i.default_value=v if not isinstance(v,tuple) else (*v,1)[:4]
        return [o for o in x.outputs if o.type=='RGBA'][0]
    def math(s,op,a,b=0,c=None):
        x=s.n('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if hasattr(v,'links'): s.l(v,x.inputs[i])
            else: x.inputs[i].default_value=v
        return x.outputs[0]
    def bump(s,h,k=.3,d=.01): b=s.n('ShaderNodeBump'); b.inputs['Strength'].default_value=k; b.inputs['Distance'].default_value=d; s.l(h,b.inputs['Height']); s.l(b.outputs[0],s.b.inputs['Normal'])
def mat(n,c,r=.5,metal=0,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=N(m).b; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
def mesh(n,vs,fs,m,p=None,smooth=True,mi=None):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(map(float,v)) for v in vs],[],fs); me.update()
    for q in (m if isinstance(m,(list,tuple)) else [m]): me.materials.append(q)
    if mi is not None: me.polygons.foreach_set('material_index',mi)
    if smooth: me.shade_smooth()
    return link(bpy.data.objects.new(n,me),p)
def box(n,m,lo,hi,p=None,bev=.01):
    (x0,y0,z0),(x1,y1,z1)=lo,hi; o=mesh(n,[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,p,False)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; b.limit_method='ANGLE'; o.data.shade_smooth(); 
    return o
def rod(n,a,b,r,m,p=None,seg=16):
    a,b=V(a),V(b); q=(b-a).to_track_quat('Z','Y'); L=(b-a).length; vs=[a+q@V((r*math.cos(t),r*math.sin(t),z)) for z in(0,L) for t in[2*math.pi*i/seg for i in range(seg)]]; o=mesh(n,vs,[(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)]+[tuple(range(seg-1,-1,-1)),tuple(range(seg,2*seg))],m,p); o.data.set_sharp_from_angle(angle=.7); return o
def lathe(n,prof,m,p=None,seg=32,axis='Z'):
    vs=[(r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),z) for r,z in prof for i in range(seg)]; k=len(prof); fs=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for j in range(k-1) for i in range(seg)]
    if axis=='X': vs=[(z,x,y) for x,y,z in vs]
    o=mesh(n,vs,fs,m,p); o.data.set_sharp_from_angle(angle=.7); return o
def spline(n,pts,r,m,p=None,cyc=False):
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=3; s=c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=cyc
    for a,b in zip(s.points,pts): a.co=(*b,1)
    c.materials.append(m); return link(bpy.data.objects.new(n,c),p)
def sm(a,b,x): t=min(1,max(0,(x-a)/(b-a))) if b!=a else float(x>=a); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
MT={}
def mats():
    m=MT; p=mat('paint',(.004,.010,.030),.20,0,Coat_Weight=1.0,Coat_Roughness=.015); k=N(p); lw=k.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; k.l(k.mix(lw.outputs['Facing'],(.006,.018,.065),(.0015,.004,.014)),k.b.inputs['Base Color']); k.b.inputs['Metallic'].default_value=.35; m['paint']=p
    m['chrome']=mat('chrome',(.78,.77,.75),.10,1); m['black']=mat('blk',(.012,.012,.013),.42); m['rubber']=mat('rub',(.014,.014,.015),.75); m['glass']=mat('gls',(.010,.012,.014),.03,0,Coat_Weight=1.0); m['frame']=mat('frm',(.02,.02,.022),.30,.6,Coat_Weight=.5)
    c=mat('clear',(.92,.97,1),.02,0,IOR=1.3); k=N(c); tr=k.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.80,.88,.90,1); gl=k.n('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.02; f=k.n('ShaderNodeFresnel'); mx=k.n('ShaderNodeMixShader'); k.l(f.outputs[0],mx.inputs[0]); k.l(tr.outputs[0],mx.inputs[1]); k.l(gl.outputs[0],mx.inputs[2]); k.l(mx.outputs[0],next(n for n in k.t.nodes if n.type=='OUTPUT_MATERIAL').inputs[0]); m['clear']=c
    a=mat('asph',(.055,.053,.052),.82); k=N(a); g=k.tex(); n1=k.noise(1.3,6,g); n2=k.noise(160,3,g); cr=k.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); cr.inputs['Scale'].default_value=.55; wr=k.n('ShaderNodeVectorMath',operation='ADD'); nn=k.n('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=2.2; k.l(g,nn.inputs[0]); k.l(g,wr.inputs[0]); k.l(nn.outputs['Color'],wr.inputs[1]); k.l(wr.outputs[0],cr.inputs['Vector']); ck=k.ramp(cr.outputs[0],[(0,(0,0,0)),(.010,(1,1,1))]); base=k.ramp(n1,[(.3,(.040,.039,.040)),(.7,(.098,.092,.086))]); sp=k.mix(k.ramp(n2,[(.35,(0,0,0)),(.7,(1,1,1))]),base,(.16,.15,.14)); sp2=k.mix(.45,base,sp); k.l(k.mix(ck,(.018,.017,.017),sp2),k.b.inputs['Base Color']); k.bump(n2,.5,.006); m['asph']=a
    m['line_y']=mat('ly',(.80,.42,.035),.6); m['line_w']=mat('lw',(.72,.70,.66),.6)
    for q in('line_y','line_w'): k=N(m[q]); c0=tuple(k.b.inputs['Base Color'].default_value)[:3]; k.l(k.mix(k.ramp(k.noise(14,6),[(.40,(0,0,0)),(.52,(1,1,1))]),(.09,.085,.08),c0),k.b.inputs['Base Color'])
    g=mat('grass',(.08,.16,.03),.9); k=N(g); t=k.tex(); a1=k.noise(.09,6,t); a2=k.noise(5,5,t); c1=k.ramp(a1,[(.32,(.070,.130,.022)),(.55,(.150,.195,.035)),(.75,(.30,.265,.075))]); k.l(k.mix(k.ramp(a2,[(.3,(.45,.45,.45)),(.7,(1.25,1.25,1.25))]),(0,0,0),c1,'MIX'),k.b.inputs['Base Color']); k.bump(a2,.9,.08); m['grass']=g
    b=mat('blade',(.14,.23,.035),.55,0,Transmission_Weight=0); k=N(b); oi=k.n('ShaderNodeObjectInfo'); k.l(k.ramp(oi.outputs['Random'],[(0,(.085,.17,.022)),(.6,(.20,.27,.045)),(1,(.40,.34,.10))]),k.b.inputs['Base Color']); m['blade']=b
    lf=mat('leaf',(.09,.19,.025),.45); k=N(lf); oi=k.n('ShaderNodeNewGeometry'); ob=k.n('ShaderNodeObjectInfo'); c=k.ramp(oi.outputs['Random Per Island'],[(0,(.055,.125,.016)),(.6,(.13,.215,.03)),(1,(.27,.27,.045))]); c=k.mix(k.math('MULTIPLY',ob.outputs['Random'],.45),c,(.27,.19,.03)); k.l(c,k.b.inputs['Base Color']); tl=k.n('ShaderNodeBsdfTranslucent'); k.l(c,tl.inputs[0]); mx=k.n('ShaderNodeMixShader'); mx.inputs[0].default_value=.38; k.l(k.b.outputs[0],mx.inputs[1]); k.l(tl.outputs[0],mx.inputs[2]); k.l(mx.outputs[0],next(n for n in k.t.nodes if n.type=='OUTPUT_MATERIAL').inputs[0]); m['leaf']=lf
    bk=mat('bark',(.10,.07,.045),.9); k=N(bk); k.bump(k.noise(6,6,k.tex(scale=(4,4,.6))),1,.05); m['bark']=bk
    st=mat('stone',(.30,.24,.18),.88); k=N(st); t=k.tex('Object'); br=k.n('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=1.0; br.inputs['Brick Width'].default_value=.72; br.inputs['Row Height'].default_value=.34; br.inputs['Mortar Size'].default_value=.018; br.inputs['Color1'].default_value=(.34,.26,.18,1); br.inputs['Color2'].default_value=(.22,.175,.135,1); br.inputs['Mortar'].default_value=(.09,.08,.07,1); sx=k.n('ShaderNodeSeparateXYZ'); k.l(t,sx.inputs[0]); cb=k.n('ShaderNodeCombineXYZ'); k.l(k.math('ADD',sx.outputs[0],sx.outputs[1]),cb.inputs[0]); k.l(sx.outputs[2],cb.inputs[1]); k.l(cb.outputs[0],br.inputs[0]); n0=k.noise(3,7,t); k.l(k.mix(k.ramp(n0,[(.35,(.45,.42,.40)),(.65,(1,1,1))]),(0,0,0),br.outputs[0]),k.b.inputs['Base Color']); k.bump(k.math('SUBTRACT',k.math('MULTIPLY',n0,.5),br.outputs['Fac']),.9,.04); m['stone']=st
    s=mat('steelp',(.10,.13,.115),.55,.3); k=N(s); n1=k.noise(1.7,8); k.l(k.ramp(n1,[(.42,(.075,.105,.095)),(.54,(.115,.135,.115)),(.62,(.26,.095,.030)),(.75,(.13,.045,.018))]),k.b.inputs['Base Color']); k.bump(k.noise(22,5),.35,.008); m['steel']=s
    y=mat('yel',(.86,.46,.012),.38,0,Coat_Weight=.4); k=N(y); g=k.tex(); sx=k.n('ShaderNodeSeparateXYZ'); k.l(g,sx.inputs[0]); f=k.math('GREATER_THAN',k.math('FRACT',k.math('MULTIPLY',sx.outputs[0],.95)),.72); ch=k.ramp(k.noise(9,7,g),[(.62,(0,0,0)),(.68,(1,1,1))]); c=k.mix(f,(.86,.44,.012),(.018,.017,.016)); k.l(k.mix(ch,c,(.16,.07,.03)),k.b.inputs['Base Color']); m['yellow']=y
    w=mat('warn',(.7,.05,.02),.5); k=N(w); g=k.tex(); sx=k.n('ShaderNodeSeparateXYZ'); k.l(g,sx.inputs[0]); f=k.math('GREATER_THAN',k.math('FRACT',k.math('MULTIPLY',k.math('ADD',sx.outputs[0],sx.outputs[2]),1.6)),.5); c=k.mix(f,(.72,.045,.018),(.74,.70,.62)); k.l(k.mix(k.ramp(k.noise(5,8,g),[(.55,(0,0,0)),(.66,(1,1,1))]),c,(.20,.09,.04)),k.b.inputs['Base Color']); k.bump(k.noise(20,5,g),.4,.006); m['warn']=w
    wd=mat('fence',(.62,.58,.52),.75); k=N(wd); k.l(k.ramp(k.noise(3,7,k.tex(scale=(1,1,1))),[(.35,(.40,.36,.31)),(.6,(.70,.66,.60))]),k.b.inputs['Base Color']); m['fence']=wd
    m['wood']=mat('pole',(.13,.085,.055),.85); m['wire']=mat('wire',(.02,.02,.02),.5); m['leather']=mat('lea',(.46,.012,.022),.42,0,Coat_Weight=.15); k=N(m['leather']); k.bump(k.noise(90,3),.12,.002); m['carpet']=mat('crp',(.16,.022,.16),.95); k=N(m['carpet']); k.bump(k.noise(300,2),.6,.004)
    m['wall']=mat('hdl',(.12,.045,.05),.6); m['led']=mat('led',(0,0,0),.5,0,Emission_Color=(1,.12,.62,1),Emission_Strength=9); m['led2']=mat('led2',(0,0,0),.5,0,Emission_Color=(.10,.55,1,1),Emission_Strength=9); m['walnut']=mat('wal',(.11,.045,.018),.18,0,Coat_Weight=1); m['mirror']=mat('mir',(.9,.9,.9),.05,1); m['cup']=mat('cup',(.60,.012,.02),.35); m['silver']=mat('sil',(.8,.8,.82),.18,1); m['lamp_r']=mat('lr',(.5,.01,.01),.15,0,Emission_Color=(1,.03,.01,1),Emission_Strength=1.6); m['lamp_w']=mat('lwz',(.9,.9,.85),.1,0,Emission_Color=(1,.85,.6,1),Emission_Strength=3); m['barnred']=mat('br',(.35,.045,.03),.8); m['white']=mat('wh',(.72,.70,.66),.6); m['roofz']=mat('rz',(.20,.20,.21),.5,.4); m['sign']=mat('sgn',(.85,.52,.02),.45)
    return m
# ------------------------------------------------------------------ limo
def limo():
    """8.6 m stretch body lofted from section curves; roof is a separate skin so that the sunroof is a real hole"""
    L=empty('LIMO'); L['z']=0
    # length profile: y, half width, bottom z, belt z, belt half width, top z, top half width
    P=[(-4.35,.78,.44,.80,.80,.82,.70),(-4.30,.88,.36,.92,.88,.95,.80),(-4.05,.93,.30,.98,.925,1.02,.84),(-3.55,.95,.28,1.00,.94,1.06,.82),(-3.25,.95,.28,1.00,.945,1.18,.78),(-2.75,.95,.28,1.00,.95,1.545,.70),(-2.55,.95,.28,1.0,.95,1.585,.70),(-2.2,.95,.28,1.0,.95,1.60,.70),(1.75,.95,.28,1.0,.95,1.60,.70),(2.05,.95,.28,1.0,.95,1.585,.70),(2.25,.95,.28,1.0,.95,1.54,.70),(2.95,.95,.28,1.0,.945,1.10,.76),(3.15,.95,.28,.985,.94,1.03,.80),(3.9,.94,.30,.95,.92,.985,.80),(4.55,.92,.34,.90,.89,.93,.78),(4.78,.88,.40,.84,.86,.86,.74),(4.84,.80,.48,.76,.78,.78,.68)]
    ys=[]; A=np.array(P,float); Y=np.concatenate([np.linspace(a,b,max(2,int((b-a)/.09)),endpoint=False) for a,b in zip(A[:-1,0],A[1:,0])]+[[A[-1,0]]]); C=[np.interp(Y,A[:,0],A[:,i]) for i in range(1,7)]
    def smooth(c):
        for _ in range(2): c=np.concatenate([[c[0]],(c[:-2]+2*c[1:-1]+c[2:])/4,[c[-1]]])
        return c
    C=[smooth(c) for c in C]; wh=[(-3.12,.47),(3.62,.47)]
    side=[];mi=[];vs=[];n=17
    for j,y in enumerate(Y):
        w,b,bz,bw,tz,tw=[c[j] for c in C]
        for d,r in wh:
            q=r**2-(y-d)**2
            if q>0: b=max(b,.35+math.sqrt(q)-.02)
        b=min(b,bz-.06); row=[(w-.05,b),(w-.005,b+.025),(w+.010,lerp(b,bz,.28)),(w+.012,lerp(b,bz,.55)),(bw+.004,lerp(b,bz,.80)),(bw+.012,bz-.035),(bw,bz-.004),(bw-.022,bz+.012)]
        row+=[(lerp(bw-.03,tw+.035,t),lerp(bz+.018,tz-.055,t)) for t in(.03,.35,.65,.97)]+[(tw+.022,tz-.034),(tw,tz-.012),(tw-.05,tz-.002),(tw-.13,tz+.004),(0,tz+.012 if tz>1.5 else tz+.028)]
        for s in(1,-1):
            vs+=[(s*x,y,z) for x,z in row]
    m=len(row); roof_cut=lambda y0,y1:y1>-1.55 and y0<1.35
    fs=[]
    WIN=[(-2.42,-1.62),(-1.52,-.62),(-.52,.38),(.48,1.18),(1.30,2.12)]
    for j in range(len(Y)-1):
        y=(Y[j]+Y[j+1])/2; topz=C[4][j]
        for si in(0,1):
            for i in range(m-1):
                a=j*2*m+si*m+i; b=a+1; c=a+2*m+1; d=a+2*m; g=0
                if 8<=i<=10 and any(p<y<q for p,q in WIN) and topz>1.5: g=1
                if i>=11 and (-3.30<y<-2.72 or 2.22<y<2.98) : g=1
                if 8<=i<=10 and topz<=1.5 and (-3.05<y<-2.5 or 2.12<y<2.72): g=1
                if i>=15 and roof_cut(Y[j],Y[j+1]): continue
                fs.append((a,d,c,b) if si==0 else (a,b,c,d)); mi.append(g)
    e=len(Y)-1
    for j,fl in((0,1),(e,0)):
        ring=[j*2*m+i for i in range(m)]+[j*2*m+m+i for i in range(m-1,-1,-1)]; fs.append(tuple(ring if fl else ring[::-1])); mi.append(0)
    cut=[k for k,f in enumerate(fs) if len(f)==4 and all(vs[i][0]<-.5 and -2.42<vs[i][1]<1.72 and vs[i][2]>.27 for i in f)]; cs=set(cut)
    o=mesh('body',vs,[f for k,f in enumerate(fs) if k not in cs],[MT['paint'],MT['glass']],L,mi=[g for k,g in enumerate(mi) if k not in cs]); o.data.set_sharp_from_angle(angle=.9)
    o=mesh('nearside',vs,[fs[k] for k in cut],[MT['paint'],MT['glass']],L,mi=[mi[k] for k in cut]); o.data.set_sharp_from_angle(angle=.9)
    # roof panel with the sunroof opening
    x1=.572; y0,y1=-1.60,1.42; hx,hb,hf=HX,HYB,HYF
    def rz(x): return ROOF+.012-.010*(x/.57)**2
    xs=sorted(set(list(np.linspace(-x1,-hx,5))+list(np.linspace(-hx,hx,9))+list(np.linspace(hx,x1,5)))); yy=sorted(set(list(np.linspace(y0,hb,18))+list(np.linspace(hb,hf,10))+list(np.linspace(hf,y1,14)))); vs=[(x,y,rz(x)) for y in yy for x in xs]; k=len(xs); fs=[(j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i) for j in range(len(yy)-1) for i in range(k-1) if not(-hx<(xs[i]+xs[i+1])/2<hx and hb<(yy[j]+yy[j+1])/2<hf)]
    r=mesh('roofskin',vs,fs,MT['paint'],L); q=r.modifiers.new('s','SOLIDIFY'); q.thickness=.05; q.offset=-1
    # frame round the hole, rails, sliding glass panel
    for n_,a,b in(('fr1',(-hx-.035,hb-.035,ROOF-.05),(hx+.035,hb,ROOF+.030)),('fr2',(-hx-.035,hf,ROOF-.05),(hx+.035,hf+.035,ROOF+.030)),('fr3',(-hx-.035,hb,ROOF-.05),(-hx,hf,ROOF+.030)),('fr4',(hx,hb,ROOF-.05),(hx+.035,hf,ROOF+.030))): box(n_,MT['frame'],a,b,L,.010)
    for s in(-1,1): box('rail',MT['chrome'],(s*(hx+.055)-.010,-1.25,ROOF+.008),(s*(hx+.055)+.010,hf+.05,ROOF+.030),L,.006)
    G=empty('GLASS',L); box('gl',MT['glass'],(-hx+.0,-.40,0),(hx-.0,.36,.014),G,.005); box('glf',MT['frame'],(-hx-.012,.345,-.016),(hx+.012,.395,.032),G,.010); box('glb',MT['frame'],(-hx-.012,-.42,-.010),(hx+.012,-.385,.026),G,.008)
    for s in(-1,1): box('gls',MT['frame'],(s*hx-.014,-.40,-.010),(s*hx+.014,.36,.026),G,.008); 
    L['glass']=G.name
    # brightwork, lights, wheels
    for s in(-1,1):
        box('trim',MT['chrome'],(s*.957-.006,-3.0+.52,.565),(s*.957+.010,3.1,.585),L,.004); box('belt',MT['chrome'],(s*.945-.006,-2.7,1.002),(s*.945+.008,2.7,1.018),L,.004)
        for q0,q1 in zip(WIN[:-1],WIN[1:]): box('hdl',MT['chrome'],(s*.955,q0[1]-.10,.895),(s*.985,q0[1]+.06,.915),L,.008)
        for q in(-1.57,-.57,.43,1.24): box('seam',MT['black'],(s*.9625-.003,q-.004,.33),(s*.9625+.0015,q+.004,.97),L,0)
        mm=empty('mir',L); mm.location=(s*1.03,2.28,1.05); o=mesh('mc',[(0,0,0)],[],MT['paint'],mm); bpy.data.objects.remove(o); box('mc',MT['paint'],(-.09,-.06,-.055),(.09,.05,.075),mm,.035); box('mg',MT['mirror'],(-.075,-.065,-.042),(.075,-.058,.060),mm,.01); rod('ma',(s*.955,2.30,1.0),(s*1.0,2.29,1.03),.014,MT['paint'],L)
        box('hl',MT['lamp_w'],(s*.70-.13,4.80,.60),(s*.70+.10,4.865,.74),L,.02); box('hlr',MT['chrome'],(s*.70-.15,4.78,.58),(s*.70+.12,4.850,.76),L,.02); box('tl',MT['lamp_r'],(s*.68-.16,-4.385,.66),(s*.68+.10,-4.32,.78),L,.02)
    box('grl',MT['chrome'],(-.42,4.80,.52),(.42,4.875,.78),L,.02)
    for i in range(17): box('gb',MT['black'],(-.385+i*.0465,4.87,.54),(-.385+i*.0465+.022,4.885,.76),L,.003)
    for y,d in((4.93,1),(-4.46,-1)): box('bump',MT['chrome'],(-.90,min(y,y-.10*d),.36),(.90,max(y,y-.10*d),.50),L,.04)
    box('plate',MT['white'],(-.17,-4.475,.62),(.17,-4.40,.74),L,.006); box('under',MT['black'],(-.86,-4.1,.13),(.86,4.5,.19),L,.02)
    L['wheels']=[]
    WH=[]
    for y,_ in wh:
        for s in(-1,1):
            e=empty('wheel',L); e.location=(s*.80,y,.345); WH.append(e); lathe('ty',[(.23,-.105),(.31,-.112),(.338,-.09),(.345,-.05),(.345,.05),(.338,.09),(.31,.112),(.23,.105)],MT['rubber'],e,48,'X'); lathe('ww',[(.245,s*.1125),(.292,s*.1145)],MT['white'],e,48,'X'); lathe('rm',[(.0,s*.098),(.05,s*.102),(.06,s*.080),(.15,s*.065),(.21,s*.085),(.235,s*.108),(.243,s*.110)],MT['chrome'],e,48,'X')
            for a in range(8): t=a*math.pi/4; box('sp',MT['chrome'],(s*.075-.008,-.013,.055),(s*.075+.016,.013,.205),e,.005).rotation_euler=(t,0,0)
            lathe('arch',[(.47,-.16),(.47,.13)],MT['black'],L,36,'X').location=(s*.80,y,.345)
    return L,G,WH
def cabin(L):
    """lit party room under the sunroof (used for the cut-away shots: the near side of the car is removed)"""
    C=empty('CABIN',L); z0=.22; box('floor',MT['carpet'],(-.88,-2.45,z0-.05),(.88,1.75,z0),C,.005)
    box('ceil',MT['wall'],(-.70,-2.3,1.535),(.70,HYB-.036,1.548),C,.003); box('ceil2',MT['wall'],(-.70,HYF+.036,1.535),(.70,1.7,1.548),C,.003); box('ceil3',MT['wall'],(-.70,HYB-.04,1.535),(-HX-.036,HYF+.04,1.548),C,.003); box('ceil4',MT['wall'],(HX+.036,HYB-.04,1.535),(.70,HYF+.04,1.548),C,.003)
    def seat(x0,x1,y0,y1,back):
        n=max(1,round((max(x1-x0,y1-y0))/.52)); 
        for i in range(n):
            if y1-y0>x1-x0: a,b=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n; box('cush',MT['leather'],(x0,a+.006,z0+.05),(x1,b-.006,z0+.27),C,.07)
            else: a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n; box('cush',MT['leather'],(a+.006,y0,z0+.05),(b-.006,y1,z0+.27),C,.07)
        for i in range(n*2):
            if y1-y0>x1-x0: a,b=y0+(y1-y0)*i/n/2,y0+(y1-y0)*(i+1)/n/2; box('bk',MT['leather'],(back-.06,a+.004,z0+.22),(back+.075,b-.004,z0+.72),C,.05)
            else: a,b=x0+(x1-x0)*i/n/2,x0+(x1-x0)*(i+1)/n/2; box('bk',MT['leather'],(a*.80+.004,back-.07,z0+.22),(b*.92-.004,back+.07,z0+.74),C,.05)
        box('sb',MT['walnut'],(x0+.03,y0+.03,z0),(x1-.03,y1-.03,z0+.07),C,.01)
    seat(.34,.84,-1.9,1.35,.775); seat(-.86,.86,-2.45,-1.95,-2.42)
    box('fw',MT['walnut'],(-.84,1.62,z0),(.84,1.70,.98),C,.01); box('fw2',MT['wall'],(-.62,1.62,.98),(.62,1.70,1.50),C,.01); box('bar',MT['walnut'],(-.82,1.36,z0),(.82,1.62,z0+.60),C,.02)
    r=random.Random(3)
    for i in range(9): lathe('btl',[(0,0),(.034,.004),(.036,.13),(.030,.17),(.012,.21),(.012,.27),(0,.272)],mat('bt%d'%i,r.choice([(.02,.10,.03),(.18,.07,.01),(.35,.35,.32)]),.08,0,Coat_Weight=1),C,16).location=(-.62+i*.155,1.50,z0+.60)
    for s,mm in((-1,'led'),(1,'led2')): box('strip',MT[mm],(s*.66-.012,-2.2,1.520),(s*.66+.012,1.55,1.532),C,0)
    box('strip2',MT['led'],(.345,-1.9,z0+.035),(.355,1.35,z0+.050),C,0); box('strip3',MT['led2'],(-.7,1.355,z0+.52),(.7,1.36,z0+.535),C,0)
    D=empty('DISCO',C); D.location=(-.10,.98,1.36); b=mesh('db',*(lambda n1,n2:([(.095*math.sin(math.pi*j/n1)*math.cos(2*math.pi*i/n2),.095*math.sin(math.pi*j/n1)*math.sin(2*math.pi*i/n2),.095*math.cos(math.pi*j/n1)) for j in range(n1+1) for i in range(n2)],[(j*n2+i,(j+1)*n2+i,(j+1)*n2+(i+1)%n2,j*n2+(i+1)%n2) for j in range(n1) for i in range(n2)]))(14,24),MT['mirror'],D,False); rod('dr',(0,0,.09),(0,0,.17),.004,MT['chrome'],D)
    W=[]
    for i,(c,y) in enumerate((((1,.12,.55),-1.3),((.15,.45,1),.2),((1,.35,.08),1.1))): l=bpy.data.lights.new('pl','AREA'); l.energy=16; l.size=.5; l.color=c; o=link(bpy.data.objects.new('pl',l),C); o.location=(.15,y,1.50); W.append(o)
    q=random.Random(5)
    for i in range(170): o=mesh('conf',[(-.008,-.005,0),(.008,-.005,.001),(.008,.005,0),(-.008,.005,.002)],[(0,1,2,3)],MT[q.choice(('led','led2','silver','sign','white'))] if i%3 else MT['silver'],C,False); o.location=(q.uniform(-.84,.32),q.uniform(-1.9,1.3),z0+.003); o.rotation_euler=(q.uniform(-.2,.2),0,q.random()*6)
    return C,D,W
# ------------------------------------------------------------------ outside
def trees(k=4):
    T=[]; rn=random.Random(7)
    for t in range(k):
        vs=[];fs=[]; blobs=[]; h=rn.uniform(5.5,8.5); w=h*rn.uniform(.34,.46)
        for i in range(26): a=rn.uniform(0,6.28); u=rn.uniform(.0,1); r=w*(1-abs(u-.35)**1.6)*rn.uniform(.35,1); blobs.append((r*math.cos(a),r*math.sin(a),h*(.34+.62*u),w*rn.uniform(.24,.40)))
        for i in range(9000):
            x,y,z,r=rn.choice(blobs); d=V((rn.gauss(0,1),rn.gauss(0,1),rn.gauss(0,1))).normalized(); c=V((x,y,z))+d*r*rn.uniform(.75,1.05); s=rn.uniform(.075,.135); nrm=(d+V((rn.gauss(0,.6),rn.gauss(0,.6),rn.gauss(0,.6)))).normalized(); a=nrm.orthogonal().normalized(); a=Q(nrm,rn.random()*6.28)@a; b=nrm.cross(a); o=len(vs); vs+=[c+a*s*1.5,c+b*s*.62,c-a*s*1.3,c-b*s*.62]; fs.append((o,o+1,o+2,o+3))
        nl=len(fs)
        def limb(a,b,r0,r1):
            a,b=V(a),V(b); q=(b-a).to_track_quat('Z','Y'); o=len(vs)
            for e,r in((a,r0),(b,r1)):
                for i in range(8): vs.append(e+q@V((r*math.cos(i*math.pi/4),r*math.sin(i*math.pi/4),0)))
            fs.extend([(o+i,o+(i+1)%8,o+8+(i+1)%8,o+8+i) for i in range(8)])
        limb((0,0,-.2),(0,.05,h*.42),.20,.13); limb((0,.05,h*.42),(.1,0,h*.8),.13,.05)
        for x,y,z,r in blobs[::2]: limb((0,.03,h*rn.uniform(.25,.5)),(x*.8,y*.8,z),.06,.02)
        me=bpy.data.meshes.new('tree%d'%t); me.from_pydata([tuple(v) for v in vs],[],fs); me.materials.append(MT['leaf']); me.materials.append(MT['bark']); me.polygons.foreach_set('material_index',[0]*nl+[1]*(len(fs)-nl)); me.shade_smooth(); T.append(me)
    return T
def tuft(seed):
    rn=random.Random(seed); vs=[];fs=[]
    for i in range(46):
        a=rn.random()*6.28; r=rn.random()**.5*.30; x,y=r*math.cos(a),r*math.sin(a); h=rn.uniform(.14,.42); l=rn.uniform(0,6.28); b=rn.uniform(.05,.22); w=.006; o=len(vs); c,s=math.cos(l+1.57)*w,math.sin(l+1.57)*w
        for u,k in((0,1),(.5,.8),(1,.05)): X,Y=x+math.cos(l)*b*u*u,y+math.sin(l)*b*u*u; vs+=[(X-c*k,Y-s*k,h*u),(X+c*k,Y+s*k,h*u)]
        fs+=[(o,o+1,o+3,o+2),(o+2,o+3,o+5,o+4)]
    me=bpy.data.meshes.new('tuft'); me.from_pydata(vs,[],fs); me.materials.append(MT['blade']); return me
TILE=48.0
def country(span=(-3,7)):
    """one 48 m tile of road, verge, fence and poles, repeated; plus trees and hills that move with it. returns the empty that slides"""
    W=empty('WORLD'); rn=random.Random(11); T=trees(); TF=[tuft(i) for i in range(4)]; a,b=span; y0,y1=a*TILE,b*TILE
    box('road',MT['asph'],(-4.0,y0,-.10),(4.0,y1,0),W,0); lim=lambda n,m,x,w: mesh(n,[(x-w,y0,.004),(x+w,y0,.004),(x+w,y1,.004),(x-w,y1,.004)],[(0,1,2,3)],m,W,False)
    CX=1.85   # the limo drives in the right lane: road centre is to its left
    lim('l1',MT['line_y'],-.10,.055); lim('l2',MT['line_y'],.10,.055); lim('l3',MT['line_w'],-3.62,.06); lim('l4',MT['line_w'],3.62,.06)
    gx=np.concatenate([np.linspace(4,12,9),np.linspace(14,60,16),np.linspace(70,260,12)]); gy=np.linspace(y0-120,y1+260,130)
    for s in(-1,1):
        hv=lambda x,y:-.05-.22*math.exp(-((x-5.6)/.9)**2)+(.012*(x-9)*(1+math.sin(y*.013+s)) if x>9 else 0)+max(0,(x-30))*.055*(1+.8*math.sin(y*.011+2.1*s+x*.02))
        vs=[(s*x,y,hv(x,y)) for y in gy for x in gx]; k=len(gx); mesh('land',vs,[(j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i) if s>0 else (j*k+i,(j+1)*k+i,(j+1)*k+i+1,j*k+i+1) for j in range(len(gy)-1) for i in range(k-1)],MT['grass'],W)
        for i in range(int((y1-y0)*2.6)):
            x=4.15+abs(rn.gauss(0,1.6)); y=rn.uniform(y0,y1); o=link(bpy.data.objects.new('tf',rn.choice(TF)),W); o.location=(s*x,y,hv(x,y)-.02); o.scale=(rn.uniform(.8,1.5),)*3; o.rotation_euler.z=rn.random()*6
        for i in range(int((y1-y0)/3.2)):
            x=rn.choice([rn.uniform(9.5,15),rn.uniform(12,45),rn.uniform(40,150)]); y=rn.uniform(y0,y1+120); o=link(bpy.data.objects.new('tr',rn.choice(T)),W); o.location=(s*x,y,hv(x,y)-.1); q=rn.uniform(.75,1.35)*(1+x/160); o.scale=(q,q,q*rn.uniform(.9,1.15)); o.rotation_euler.z=rn.random()*6
        # white rail fence
        for y in np.arange(y0,y1,2.4): box('fp',MT['fence'],(s*7.4-.05,y-.05,-.1),(s*7.4+.05,y+.05,1.12),W,.008)
        for z in(.32,.66,1.0): box('fr',MT['fence'],(s*7.4-.075,y0,z-.055),(s*7.4-.045,y1,z+.055),W,.006)
    for y in np.arange(y0+9,y1,32): 
        rod('up',(6.2,y,-.2),(6.2,y,8.2),.12,MT['wood'],W,12); box('ua',MT['wood'],(5.2,y-.05,7.5),(7.2,y+.05,7.62),W,.01)
        for x in(5.3,6.2,7.1): spline('uw',[(x,y+32*t,7.7-1.0*4*t*(1-t)) for t in np.linspace(0,1,14)],.012,MT['wire'],W)
    B=empty('barn',W); B.location=(-46,70,1.2); box('bb',MT['barnred'],(-7,-5,0),(7,5,6),B,.05); mesh('brf',[(-7.6,-5.6,5.8),(-7.6,5.6,5.8),(7.6,5.6,5.8),(7.6,-5.6,5.8),(-7.6,0,10),(7.6,0,10)],[(0,3,5,4),(1,4,5,2)],MT['roofz'],B,False); mesh('bg',[(7,-5,6),(7,5,6),(7,0,9.6),(-7,-5,6),(-7,5,6),(-7,0,9.6)],[(0,1,2),(3,5,4)],MT['barnred'],B,False); lathe('silo',[(2.2,0),(2.2,11),(1.6,12.2),(.0,12.9)],MT['roofz'],B,28).location=(-11,3,0)
    return W
def bridge(kind,W):
    """kind 'high': riveted green girder, underside 2.03 m. kind 'low': red-white beam, underside 1.70 m, freight wagons on top. origin = its near face"""
    B=empty('BRIDGE_'+kind,W); u=2.05 if kind=='high' else 1.70; D=3.6 if kind=='high' else 4.4; H=1.35 if kind=='high' else 1.0; g=MT['steel']
    for s in(-1,1):
        box('ab',MT['stone'],(s*4.25 if s>0 else -8.4,-.4,-.3),(8.4 if s>0 else -4.25,D+.4,u+.02),B,.04); box('cap',MT['stone'],(s*4.15 if s>0 else -8.6,-.55,u-.32),(8.6 if s>0 else -4.15,D+.55,u),B,.03)
        for j in range(3): box('wing',MT['stone'],(min(s*8.4,s*(11.5+j*2.4)),-.2,-.4),(max(s*8.4,s*(11.5+j*2.4)),D+.2,u+H-.2-j*.5),B,.05)
    for y in(0,D-.22):
        box('web',g if kind=='high' else MT['warn'],(-8.6,y+.09,u+.03),(8.6,y+.13,u+H),B,0); box('fb',g,(-8.6,y,u),(8.6,y+.22,u+.035),B,.004); box('ft',g,(-8.6,y,u+H),(8.6,y+.22,u+H+.035),B,.004)
        for x in np.arange(-8.4,8.5,.95): box('stf',g,(x-.012,y+.01,u+.03),(x+.012,y+.21,u+H),B,0)
        for x in np.arange(-4.2,4.21,.19): 
            for z in(u+.075,u+H-.05): o=lathe('rv',[(0,.014),(.012,.011),(.018,0)],g if kind=='high' else MT['warn'],B,8); o.location=(x,y+.09 if y==0 else y+.13,z); o.rotation_euler=(R(90) if y==0 else R(-90),0,0)
    for y in np.arange(.5,D-.3,.75): box('cr',g,(-4.4,y-.05,u+.05),(4.4,y+.05,u+.42),B,.004)
    box('deck',MT['wood'],(-8.6,-.1,u+.45),(8.6,D+.1,u+.60),B,.01)
    for x in(-2.6,0,2.4): box('lg',g,(x-.09,.2,u+.02),(x+.09,D-.2,u+.05),B,.004)
    if kind=='high':
        for y in(.1,D-.1):
            for x in np.arange(-8.4,8.5,1.4): rod('rl',(x,y,u+H),(x,y,u+H+1.0),.03,g,B,8); rod('rd',(x,y,u+H),(x+1.4,y,u+H+1.0),.014,g,B,6)
            rod('rt',(-8.6,y,u+H+1.0),(8.6,y,u+H+1.0),.035,g,B,8)
    else:
        for i,c in enumerate(((.30,.05,.03),(.05,.12,.17),(.22,.13,.04))):
            m=mat('wag%d'%i,c,.6,.3); k=N(m); k.l(k.mix(k.ramp(k.noise(1.2,8),[(.5,(0,0,0)),(.68,(1,1,1))]),c,(.17,.07,.03)),k.b.inputs['Base Color']); x=-8+i*7.4-3.3; box('wg',m,(x-3.5,.6,u+1.25),(x+3.5,D-.4,u+4.0),B,.03)
            for q in np.arange(x-3.4,x+3.5,.42): box('wr',m,(q-.03,.55,u+1.3),(q+.03,.62,u+3.95),B,.004)
        o=box('sgp',MT['sign'],(-.62,-.055,u+.20),(.62,-.02,u+.80),B,.01); t=bpy.data.curves.new('t','FONT'); t.body="LOW BRIDGE\n5'-7\""; t.align_x='CENTER'; t.size=.20; t.extrude=.004; t.space_line=.95; t.materials.append(MT['black']); q=link(bpy.data.objects.new('sg',t),B); q.location=(0,-.062,u+.53); q.rotation_euler=(R(90),0,0)
    return B
def gantry(W,z):
    """warning bar on two chains under a lattice gantry; origin on the road. returns (root, swinging bar empty with its origin at the bar's centre)"""
    G=empty('GANTRY',W); g=MT['silver']; top=5.0
    for s in(-1,1):
        rod('gp',(s*4.9,0,-.2),(s*4.9,0,top+.3),.075,MT['roofz'],G,12)
    for zz in(top,top+.34): rod('gb',(-4.9,0,zz),(4.9,0,zz),.035,MT['roofz'],G,10)
    for i in range(14): x=-4.9+i*.7; rod('gd',(x,0,top if i%2 else top+.34),(x+.7,0,top+.34 if i%2 else top),.016,MT['roofz'],G,6)
    P=empty('SWING',G); P.location=(0,0,top); d=top-z; rod('bar',(-2.75,0,-d),(2.75,0,-d),.048,MT['yellow'],P,20)
    for s in(-1,1): lathe('cap',[(0,0),(.052,.002),(.056,.02),(.056,.09),(.052,.095),(.049,.095)],MT['black'],P,20,'X').location=(s*2.75-(.0 if s<0 else .09),0,-d)
    for x in(-2.15,2.15):
        n=int(d/.062)
        for i in range(n):
            pts=[(x+.0,0,0)]; c=-.06-i*.062; k=[( .019*math.cos(t),.030*math.sin(t)+(.014 if math.sin(t)>0 else -.014)) for t in np.linspace(0,2*math.pi,12,endpoint=False)]
            if i==0: LK=[]
            if i<2: 
                cu=spline('lk',[(a,0,b) if i%2 else (0,a,b) for a,b in k],.0065,g,P,True); cu.location=(x,0,c)
                if x<0: LK.append(cu.data)
                else: LK.append(cu.data)
            else: o=link(bpy.data.objects.new('lk',LK[i%2]),P); o.location=(x,0,c)
    G['d']=d; return G,P
def sky(sun_el=47,sun_az=-55,strength=.9):
    """warm low sun with painted cloud banks"""
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; k=N(w); bg=w.node_tree.nodes['Background']; st=k.n('ShaderNodeTexSky'); 
    try: st.sky_type='MULTIPLE_SCATTERING'
    except Exception: pass
    st.sun_disc=False; st.sun_elevation=R(sun_el); st.sun_rotation=R(-sun_az if 0 else sun_az)
    g=k.tex('Generated'); sx=k.n('ShaderNodeSeparateXYZ'); k.l(g,sx.inputs[0]); z=k.math('MAXIMUM',sx.outputs[2],.03); dv=k.n('ShaderNodeCombineXYZ'); k.l(k.math('DIVIDE',sx.outputs[0],z),dv.inputs[0]); k.l(k.math('DIVIDE',sx.outputs[1],z),dv.inputs[1])
    n1=k.noise(.42,9,dv.outputs[0],.56); n2=k.noise(1.1,7,dv.outputs[0],.6); cl=k.ramp(n1,[(.515,(0,0,0)),(.575,(1,1,1))]); hz=k.math('MULTIPLY',cl,k.ramp(sx.outputs[2],[(.03,(0,0,0)),(.13,(1,1,1))])); shade=k.ramp(n1,[(.54,(1,1,1)),(.64,(.95,.96,.98)),(.78,(.62,.68,.78))])
    sk=k.n('ShaderNodeVectorMath',operation='SCALE'); sk.inputs['Scale'].default_value=.135; k.l(st.outputs[0],sk.inputs[0]); sc=k.n('ShaderNodeVectorMath',operation='SCALE'); sc.inputs['Scale'].default_value=1.9; k.l(shade,sc.inputs[0]); k.l(k.mix(k.math('MULTIPLY',hz,.95),k.mix(.75,sk.outputs[0],(.34,.62,1.0),'MULTIPLY'),sc.outputs[0]),bg.inputs[0]); bg.inputs[1].default_value=strength
    l=bpy.data.lights.new('sun','SUN'); l.energy=6.0; l.color=(1,.95,.86); l.angle=R(1.0); o=link(bpy.data.objects.new('sun',l)); az=R(sun_az); d=V((math.sin(az)*math.cos(R(sun_el)),math.cos(az)*math.cos(R(sun_el)),math.sin(R(sun_el)))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return w,o,bg
