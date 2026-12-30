import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from base import *; import base,geo
S=base.reset(); HERE=os.path.dirname(os.path.abspath(__file__))+'/'; rnd=random.Random(5); PER=geo.PER
def L(a,b,t): return a+(b-a)*t
def path(K,f):
    """smooth keys (f,value...)"""
    if f<=K[0][0]: return K[0][1]
    for a,b in zip(K,K[1:]):
        if f<=b[0]:
            t=ss(a[0],b[0],f); x,y=a[1],b[1]; return tuple(L(p,q,t) for p,q in zip(x,y)) if isinstance(x,tuple) else L(x,y,t)
    return K[-1][1]
def load(n,m,parent=None,loc=(0,0,0),share=None):
    if share: o=bpy.data.objects.new(n,share.data)
    else:
        d=np.load(f'{HERE}geo/{n}.npz'); v,F=d['v'],d['f']; me=bpy.data.meshes.new(n); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype=np.int32)); me.update(calc_edges=True)
        for k in d.files:
            if k in 'vf': continue
            a=me.attributes.new(k,'FLOAT','POINT'); a.data.foreach_set('value',d[k])
        me.shade_smooth(); me.materials.append(m); o=bpy.data.objects.new(n,me)
    link(o,parent); o.location=loc; return o
# ---------------------------------------------------------------- materials
def att(k,n): return k.n('ShaderNodeAttribute',attribute_name=n).outputs['Fac']
def step(k,x,a,b): r=k.n('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; k.l(x,r.inputs[0]); r.inputs[1].default_value=a; r.inputs[2].default_value=b; return r.outputs[0]
def noise(k,sc,det=3,out=0): z=k.n('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=sc; z.inputs['Detail'].default_value=det; tc=k.n('ShaderNodeTexCoord'); k.l(tc.outputs['Object'],z.inputs[0]); return z.outputs[out]
def val(k,v): o=k.n('ShaderNodeValue'); o.outputs[0].default_value=v; return o.outputs[0]
tooth=mat('tooth',(1,1,1),.2,coat=.6); k=N(tooth); de,dc,dt=att(k,'de'),att(k,'dc'),att(k,'dt'); geoN=k.n('ShaderNodeNewGeometry'); sx=k.n('ShaderNodeSeparateXYZ'); tc=k.n('ShaderNodeTexCoord'); k.l(tc.outputs['Object'],sx.inputs[0]); zz=sx.outputs[2]
nz=noise(k,9,4); den=k.mix(nz,(.80,.50,.17),(.90,.64,.28)); wv=k.n('ShaderNodeTexWave'); wv.inputs['Scale'].default_value=5.5; wv.inputs['Distortion'].default_value=3; k.l(tc.outputs['Object'],wv.inputs[0]); den=k.mix(k.math('MULTIPLY',wv.outputs[1],.16),den,(.76,.47,.20)); mpn=k.n('ShaderNodeMapping'); mpn.inputs['Scale'].default_value=(48,48,5); k.l(tc.outputs['Object'],mpn.inputs[0]); fn=k.n('ShaderNodeTexNoise'); fn.inputs['Scale'].default_value=1; fn.inputs['Detail'].default_value=2; k.l(mpn.outputs[0],fn.inputs[0]); fib=step(k,fn.outputs[0],.42,.62); den=k.mix(k.math('MULTIPLY',fib,.38),den,(.62,.34,.10)); spk=step(k,noise(k,42,2),.60,.72); den=k.mix(k.math('MULTIPLY',spk,.45),den,(.98,.80,.50))
ena=k.mix(step(k,zz,.3,1.6),(.90,.83,.70),(.93,.92,.88)); col=k.mix(step(k,de,-.006,.006),den,ena); col=k.mix(k.math('MULTIPLY',step(k,k.math('ABSOLUTE',de),.022,.0),.55),col,(.62,.38,.18))
wall=step(k,dc,.040,.012); col=k.mix(wall,col,(.72,.20,.14)); DEC=val(k,3.0); DW=val(k,.13)
dk=k.math('MULTIPLY',step(k,k.math('ADD',k.math('SUBTRACT',dt,DW),k.math('MULTIPLY',k.math('SUBTRACT',noise(k,14,4),.5),.10)),.03,-.03),step(k,k.math('SUBTRACT',zz,DEC),-.02,.06)); col=k.mix(dk,col,k.mix(noise(k,30),(.020,.014,.008),(.13,.075,.03)))
k.l(col,k.b.inputs['Base Color']); k.l(k.math('ADD',.16,k.math('MULTIPLY',step(k,de,.01,-.01),.26)),k.b.inputs['Roughness']); k.b.inputs['Subsurface Weight'].default_value=.12; k.b.inputs['Subsurface Radius'].default_value=(.12,.07,.04); k.bump(k.math('ADD',nz,k.math('MULTIPLY',fib,.25)),.14,.03)
whole=mat('enamel',(.93,.90,.83),.15,sss=.12,coat=.7); k=N(whole); sx=k.n('ShaderNodeSeparateXYZ'); tc=k.n('ShaderNodeTexCoord'); k.l(tc.outputs['Object'],sx.inputs[0]); k.l(k.mix(step(k,sx.outputs[2],.25,1.5),(.90,.76,.52),(.93,.92,.88)),k.b.inputs['Base Color']); k.bump(noise(k,5,2),.06,.03)
gum=mat('gum',(1,.4,.4),.3,sss=.18,coat=.5); k=N(gum); dg,do=att(k,'dg'),att(k,'do'); n1=noise(k,3.2,4); flesh=k.mix(n1,(.66,.085,.10),(.84,.20,.19)); bone=k.mix(noise(k,5,4),(.90,.74,.50),(.97,.87,.68)); vo=k.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=6.5; tc=k.n('ShaderNodeTexCoord'); mp=k.n('ShaderNodeVectorMath',operation='ADD'); k.l(tc.outputs['Object'],mp.inputs[0]); k.l(k.n('ShaderNodeTexNoise').outputs[1],mp.inputs[1]); k.l(mp.outputs[0],vo.inputs[0]); pore=step(k,vo.outputs[0],.36,.12); bone=k.mix(k.math('MULTIPLY',pore,.75),bone,(.62,.25,.14))
dgn=k.math('ADD',dg,k.math('MULTIPLY',k.math('SUBTRACT',n1,.5),.22)); B=step(k,dgn,.70,.80); lig=step(k,do,.13,.09); inn=k.n('ShaderNodeSeparateXYZ'); g2=k.n('ShaderNodeNewGeometry'); c2=k.mix(B,flesh,bone); c2=k.mix(k.math('MULTIPLY',step(k,k.math('ABSOLUTE',k.math('SUBTRACT',dgn,.75)),.06,.0),.8),c2,(.70,.10,.10)); c2=k.mix(lig,c2,(.80,.13,.13)); GUMN=val(k,0); c2=k.mix(k.math('MULTIPLY',GUMN,.55),c2,(.25,.50,.85)); k.l(c2,k.b.inputs['Base Color']); k.l(k.math('ADD',.26,k.math('MULTIPLY',B,.35)),k.b.inputs['Roughness']); k.bump(k.math('SUBTRACT',k.math('MULTIPLY',noise(k,16,3),.35),k.math('MULTIPLY',k.math('MULTIPLY',pore,B),1.0)),.55,.05)
pm=mat('pulp',(.95,.24,.30),.26,sss=.4,coat=.6); k=N(pm); PR=val(k,0); PG=val(k,.12); pc=k.mix(noise(k,7,4),(.80,.10,.15),(.92,.28,.27)); pc=k.mix(PR,pc,(.75,.02,.03)); k.l(pc,k.b.inputs['Base Color']); k.l(pc,k.b.inputs['Emission Color']); k.l(PG,k.b.inputs['Emission Strength']); k.bump(noise(k,13,3),.3,.03)
art=mat('art',(.62,.02,.04),.22,coat=.6,emit=.05); vein=mat('vein',(.10,.16,.62),.24,coat=.6,emit=.05); nerve=mat('nerve',(1,.78,.22),.3,coat=.5,emit=.25); NVG=nerve.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
steel=mat('steel',(.72,.75,.78),.18,1); dia=mat('dia',(.55,.60,.66),.38,1); k=N(dia); v2=k.n('ShaderNodeTexVoronoi'); v2.inputs['Scale'].default_value=34; tc=k.n('ShaderNodeTexCoord'); k.l(tc.outputs['Object'],v2.inputs[0]); k.bump(v2.outputs[0],1,.03)
teal=mat('teal',(.02,.42,.45),.25,coat=.6); wht=mat('wht',(.93,.94,.95),.2,coat=.6); org=mat('org',(1,.36,.04),.3,coat=.4); gold=mat('gold',(1,.70,.24),.17,1); gut=mat('gut',(1,.36,.16),.35,sss=.2,coat=.3); comp=mat('comp',(.93,.92,.88),.28,coat=.4)
flu=mat('flu',(.10,.55,.95),.05,coat=1,alpha=.46,emit=.10); germ=mat('germ',(.26,.72,.08),.28,sss=.25,coat=.5,emit=.05); k=N(germ); k.l(k.mix(noise(k,12),(.12,.50,.03),(.55,.90,.15)),k.b.inputs['Base Color']); blk=mat('blk',(.01,.01,.012),.1,coat=1); eyew=mat('eyew',(.96,.96,.94),.08,coat=1); iris=mat('iris',(.20,1,.10),.3,emit=2.2); brown=mat('brown',(.25,.11,.04),.2,coat=1); spark=mat('spark',(1,.62,.10),.3,emit=2.6); chipm=mat('chip',(.95,.93,.86),.4); glass=mat('glass',(.75,.92,1),.03,coat=1,alpha=.28); nut=mat('nut',(.62,.33,.10),.5); k=N(nut); k.bump(noise(k,20,4),.7,.05)
# ---------------------------------------------------------------- anatomy
JAW=empty('jaw'); FR=empty('front',parent=JAW); ST={n:load(n,tooth,JAW) for n in ['back','open']+[f'tun{i}' for i in range(10)]+[f'acc{i}' for i in range(14)]}; whole_o=load('whole',whole); whole_o.hide_render=True
GB=load('gumb',gum,JAW); GF=load('gumf',gum,FR); FT=load('front',tooth,FR); NB=[]
for i in(-2,-1,1,2): e=empty('nb',(i*PER,0,0),JAW); o=load('n',whole,e,share=whole_o); o.rotation_euler.z=(math.pi if i%2 else .05); o.scale=(1-.04*abs(i),1,1-.03*abs(i)); NB.append(e)
NC=[]
for i in(-1,1):
    e=empty('nc',(i*PER,0,0),JAW); load('ncb',tooth,e,share=ST['back']); NC.append(e); e2=empty('ncf',(i*PER,0,0),FR); load('ncf',tooth,e2,share=FT); NC.append(e2)
CROWN=load('crown',gold,JAW); CORE=load('core',comp,JAW); GPs={s:load(f'gp{s}',gut,JAW) for s in(-1,1)}; FL=[load(f'fl{i}',flu,JAW) for i in range(16)]; PULP=load('pulp',pm,JAW)
bvh=BVHTree.FromPolygons([v.co[:] for v in PULP.data.vertices],[p.vertices[:] for p in PULP.data.polygons])
rz={s:np.array(geo.crv(geo.ROOT[s],40)) for s in(-1,1)}
def cx(s,z): a=rz[s]; return float(np.interp(-z,-a[:,2],a[:,0]))
def surf(x,z,r):
    h=bvh.ray_cast(V((x,-2,z)),V((0,1,0)))[0]; return V((x,(h.y if h else 0)-r*.35,z))
VS=[]
def ves(pts,r,m,taper=True):
    P=[surf(x,z,r) for x,z in pts]; o=tube('ves',P,r,m,JAW,res=4); sp=o.data.splines[0]
    if taper:
        for i_,p_ in enumerate(sp.points): p_.radius=max(.10,1-.95*(i_/(len(P)-1))**1.3)
    VS.append(o); return P
NP=[]; TR={}
for s in(-1,1):
    for i,(m,off,r) in enumerate(((art,-.035,.020),(nerve,.0,.024),(vein,.035,.018))):
        P=[(cx(s,z)+off*min(1,(z+2.6)/1.2)+.012*math.sin(z*9+i*2),z) for z in np.linspace(-2.32,.36,14)]; top=[(s*(.36-.03*i),.44+.045*i),(s*(.20-.02*i),.53+.045*i),(s*(.04+.01*i),.50+.05*i)]
        TR.setdefault(i,{})[s]=(P+top,r,m)
        for j in range(7):
            x0,z0=[(.44,.30),(.40,.40),(.33,.47),(.25,.52),(.16,.54),(.09,.53),(.48,.24)][j]; x0=s*(x0-.02*i); z0+=.03*i; a=R([96,80,100,75,112,60,118][j]+14*(i-1)); cv_=R(rnd.choice((-1,1))*rnd.uniform(7,16)); pts=[(x0,z0)]
            for t in range(9):
                a+=cv_; x0+=s*.032*math.cos(a); z0+=.032*math.sin(a)
                if bvh.ray_cast(V((x0+s*.03,-2,z0+.035)),V((0,1,0)))[0] is None: break
                pts.append((x0,z0))
                if t==3:
                    b_=a-3*cv_; q2=[(x0,z0)]
                    for u_ in range(4): b_-=cv_*1.3; q2.append((q2[-1][0]+s*.026*math.cos(b_),q2[-1][1]+.026*math.sin(b_)))
                    if all(bvh.ray_cast(V((p[0]+s*.02,-2,p[1]+.02)),V((0,1,0)))[0] for p in q2): ves(q2,r*.26,m)
            if len(pts)>3: ves(pts,r*.42,m)
for i,d_ in TR.items():     # each trunk is one unbroken line from root to root
    A_,r_,m_=d_[-1]; B_=d_[1][0]; q=ves(A_+[(0,(A_[-1][1]+B_[-1][1])/2+.015)]+B_[::-1],r_,m_,False)
    if m_ is nerve: n_=len(q)//2; NP=[q[:n_+1],q[::-1][:n_+1]]
for e in (NC[0],NC[2]): load('ncp',pm,e,share=PULP)
dg_=bpy.context.evaluated_depsgraph_get(); VM=[]
for o in VS:
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg_)); q=link(bpy.data.objects.new('vm',me),JAW); me.shade_smooth(); VM.append(q); bpy.data.objects.remove(o)
SOFT=[(o,np.array([v.co[:] for v in o.data.vertices])) for o in [PULP]+VM]
def soft(fn):
    for o,b in SOFT: o.data.vertices.foreach_set('co',(fn(b) if fn else b).astype(np.float32).ravel()); o.data.update()
# feeding vessels under the roots
for m,dy,z0 in((art,0,-3.25),(vein,.03,-3.42),(nerve,.05,-3.58)):
    tube('main',[(x,-.02,z0+.06*math.sin(x*1.4)) for x in np.linspace(-5.2,5.2,16)],.055,m,JAW)
    for s in(-1,1): xe,ze=rz[s][-1][0],rz[s][-1][2]; d_=(z0+3.4)*.35; tube('feed',[(xe+s*.25+d_,-.02,z0+.03),(xe+s*.14+d_,-.03,z0+.35),(xe+d_*.5,-.03,ze-.12),(xe+d_*.2,-.01,ze+.05)],.024,m,JAW)
T2=tooth.copy()
for e in NC:
    for o in e.children:
        if o.name.startswith(('ncb','ncf')): o.material_slots[0].link='OBJECT'; o.material_slots[0].material=T2
# ---------------------------------------------------------------- tools
def chips(n,m,r): 
    q=[]
    for i in range(n): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); o=bpy.context.object; o.data.materials.append(m); o.scale=(r*rnd.uniform(.5,1.4),r*rnd.uniform(.5,1.4),r*rnd.uniform(.3,.9)); o.parent=JAW; q.append(o)
    return q
CH=chips(70,chipm,.020); SP=chips(16,spark,.05); BUB=[ball('bub',glass,(0,0,0),1,JAW,seg=12) for _ in range(44)]; DROP=[ball('drop',flu,(0,0,0),1,JAW,seg=12) for _ in range(40)]
BUR=empty('bur',parent=JAW); bs=empty('bs',parent=BUR); lathe('tip',[(0,0),(.05,.01),(.10,.05),(.135,.13),(.15,.30),(.145,.62),(.10,.74),(.055,.80)],dia,bs,40); lathe('shk',[(.055,.78),(.055,1.7)],steel,bs,24)
for i in range(3): tube('mark',[(.151*math.cos(a+i*2.09),.151*math.sin(a+i*2.09),.18+.40*a/2) for a in np.linspace(0,2,9)],.012,steel,bs)
lathe('hd',[(0,1.55),(.20,1.55),(.27,1.62),(.30,1.75),(.30,2.25),(.26,2.34),(0,2.36)],wht,BUR,48); lathe('ring',[(.305,1.80),(.32,1.82),(.32,1.90),(.305,1.92)],teal,BUR,48); tube('hn',[(0,.1,2.0),(.3,.7,2.1),(.7,1.5,2.35),(1.2,2.6,2.8)],.23,wht,BUR); tube('hn2',[(.62,1.34,2.30),(.72,1.54,2.37)],.245,teal,BUR)
FILE=empty('file',parent=JAW); fs_=empty('fs',parent=FILE); tube('core',[(0,0,0),(0,0,1.2),(0,0,3.3)],.022,steel,fs_)
for i in range(26):
    z=.06+i*.09; a=i*2.4; r_=.03+.0022*i; prim('cone','barb',steel,(math.cos(a)*r_,math.sin(a)*r_,z),(1,1,1),(0,R(62),a),fs_,radius1=.016,depth=.085,vertices=8)
lathe('hnd',[(0,3.2),(.10,3.22),(.17,3.32),(.13,3.46),(.18,3.62),(.13,3.78),(.18,3.94),(.15,4.10),(0,4.14)],org,FILE,40); lathe('stop',[(0,2.72),(.14,2.72),(.14,2.80),(0,2.80)],teal,FILE,32)
BR=empty('brush',parent=JAW); bs2=empty('b2',parent=BR); tube('bc',[(0,0,0),(0,0,1.5),(0,0,3.3)],.020,steel,bs2)
for i in range(120): z=.05+i*.0125; a=i*2.399; r_=.05+.075*(z/1.6); tube('bris',[(0,0,z),(math.cos(a)*r_,math.sin(a)*r_,z+.02)],.0065,teal if i%3 else wht,bs2)
lathe('bh',[(0,3.0),(.12,3.02),(.16,3.14),(.12,3.5),(.15,3.8),(0,3.86)],wht,BR,40)
NZ=empty('nz',parent=JAW); lathe('nz1',[(.030,0),(.048,0),(.055,1.6),(.13,1.75),(.15,2.2),(.30,2.35),(.30,4.2)],steel,NZ,40); lathe('nz2',[(.31,2.4),(.33,2.42),(.33,2.6),(.31,2.62)],teal,NZ,40)
NE=empty('needle',parent=JAW); lathe('n1',[(0,0),(.012,.06),(.022,.10),(.022,1.5),(.07,1.58),(.10,1.9)],steel,NE,24); lathe('n2',[(.10,1.85),(.22,2.0),(.22,3.9),(0,3.9)],glass,NE,40); lathe('n3',[(0,2.02),(.20,2.02),(.20,3.3),(0,3.3)],flu,NE,40)
UP=empty('upper'); 
for i in(-2,-1,0,1,2): o=load('u',whole,UP,(i*PER+.0,0,0),share=whole_o); o.rotation_euler=(R(180),0,.03*i)
ug=load('gumf',gum,UP); ug.rotation_euler=(R(180),0,0); ug2=load('gumb',gum,UP); ug2.rotation_euler=(R(180),0,0)
NUT=[ball('nut',nut,(0,0,0),(.40,.33,.30),JAW,seg=24)]; NBIT=chips(46,nut,.085)
# ---------------------------------------------------------------- germs and eyes
gb=[]
def germ_o():
    e=empty('g',parent=JAW); b=ball('gb',germ,(0,0,0),(.115,.085,.085),e,seg=24)
    for i in range(9): a=i*2.4; x=-.08+.02*i; r_=.07; tube('hair',[(x,math.cos(a)*r_,math.sin(a)*r_),(x*1.2,math.cos(a)*(r_+.035),math.sin(a)*(r_+.035)),(x*1.3+.01,math.cos(a+.4)*(r_+.06),math.sin(a+.4)*(r_+.06))],.005,germ,e,res=3)
    for s in(-1,1): ball('ge',eyew,(.035*s+.03,-.072,.03),.027,e,seg=16); ball('gp',blk,(.035*s+.03,-.094,.027),.013,e,seg=12)
    return e
GE=[germ_o() for _ in range(26)]
def eyes(parent,x,y,z,r,lidm,irm):
    q=[]
    for s in(-1,1):
        e=empty('eye',(x+s*r*1.12,y,z),parent); ball('ew',eyew,(0,0,0),r,e); g=empty('gz',parent=e); prim('cylinder','ir',irm,(0,-r*.965,0),(r*.50,r*.50,r*.05),(R(90),0,0),g,vertices=48); prim('cylinder','pu',blk,(0,-r*1.0,0),(r*.24,r*.24,r*.05),(R(90),0,0),g,vertices=32); ball('hl',mat('hl',(1,1,1),.2,emit=3),(-r*.2,-r*1.03,r*.2),r*.09,g,seg=12)
        lids=[]
        for up in(1,-1):
            vs=[];n=24;m_=10
            for j in range(m_+1):
                for i in range(n+1): a=math.pi*i/n; b=math.pi/2*j/m_; rr=r*1.07; vs.append((-rr*math.cos(a),-rr*math.sin(a)*math.cos(b),up*rr*math.sin(a)*math.sin(b)))
            o=mesh('lid',vs,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m_) for i in range(n)],lidm,e); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=r*.09; lids.append(o)
        q.append((e,g,lids))
    return q
def eye_set(E,op,gx=0,gz=0,low=None,sc=1):
    for e,g,(u,d) in E: e.scale=(max(.001,sc),)*3; g.rotation_euler=(R(gz),0,R(gx)); u.rotation_euler.x=R(-85*op); d.rotation_euler.x=R(45*(op if low is None else low))
ZE=eyes(JAW,0,-.98,1.02,.37,gold,iris); NEY=[eyes(NB[1],.34,-.96,1.04,.31,whole,brown),eyes(NB[2],-.34,-.96,1.04,.31,whole,brown)]
FLY=[]
for i in range(5):
    e=empty('fly',parent=JAW); ball('fb',blk,(0,0,0),(.075,.048,.046),e,seg=20); ball('fh',blk,(.085,0,.006),.036,e,seg=16); W2=[]
    for s_ in(-1,1):
        ball('fe',mat('fe',(.45,.02,.02),.2,coat=1),(.10,s_*.024,.016),.020,e,seg=12); g_=empty('fw',(-.005,s_*.025,.036),e); ball('wing',glass,(-.035,s_*.060,0),(.040,.068,.004),g_,seg=16); W2.append((g_,s_))
        for q_ in(-1,0,1): tube('leg',[(q_*.03,s_*.03,-.02),(q_*.045,s_*.075,-.015),(q_*.055,s_*.085,-.065)],.0045,blk,e,res=3)
    FLY.append((e,W2))
# ---------------------------------------------------------------- light, camera
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; T_=w.node_tree; BG=T_.nodes['Background']; BG.inputs[1].default_value=.42; BG.inputs[0].default_value=(.80,.90,1,1); b2=T_.nodes.new('ShaderNodeBackground'); mx=T_.nodes.new('ShaderNodeMixShader'); lp=T_.nodes.new('ShaderNodeLightPath'); T_.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); T_.links.new(BG.outputs[0],mx.inputs[1]); T_.links.new(b2.outputs[0],mx.inputs[2]); T_.links.new(mx.outputs[0],T_.nodes['World Output'].inputs[0])
en=T_.nodes.new('ShaderNodeTexCoord'); es=T_.nodes.new('ShaderNodeSeparateXYZ'); er_=T_.nodes.new('ShaderNodeValToRGB'); T_.links.new(en.outputs['Generated'],es.inputs[0]); mr=T_.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; T_.links.new(es.outputs[2],mr.inputs[0]); T_.links.new(mr.outputs[0],er_.inputs[0]); T_.links.new(er_.outputs[0],BG.inputs[0]); e_=er_.color_ramp.elements
while len(e_)<5: e_.new(.5)
for q_,(p_,c_) in zip(e_,((0,(.42,.30,.26)),(.46,(.50,.38,.32)),(.54,(1.5,1.35,1.2)),(.68,(.45,.60,.75)),(1,(1.1,1.2,1.35)))): q_.position=p_; q_.color=(*c_,1)
tcw=T_.nodes.new('ShaderNodeTexCoord'); sw=T_.nodes.new('ShaderNodeSeparateXYZ'); T_.links.new(tcw.outputs['Window'],sw.inputs[0]); rp=T_.nodes.new('ShaderNodeValToRGB'); T_.links.new(sw.outputs[1],rp.inputs[0]); T_.links.new(rp.outputs[0],b2.inputs[0]); RP=rp.color_ramp.elements
def bgc(a,b): RP[0].position=.25; RP[1].position=1; RP[0].color=(*a,1); RP[1].color=(*b,1)
def area(loc,to,e,sz,c): l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=sz; l.color=c; o=link(bpy.data.objects.new('a',l)); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); return o
KEY=area((-3.6,-5.2,5.2),(0,0,.4),620,2.4,(1,.93,.84)); FIL=area((4.6,-5.2,1.4),(0,0,0),230,3.5,(.78,.90,1)); RIM=area((1.5,4.2,5.0),(0,0,1),480,2.6,(1,.86,.92)); PL=bpy.data.lights.new('pl','POINT'); PL.shadow_soft_size=.25; PLO=link(bpy.data.objects.new('pl',PL)); PLO.visible_glossy=False
cd=bpy.data.cameras.new('c'); CAM=link(bpy.data.objects.new('c',cd)); S.camera=CAM; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.lens=50; cd.clip_start=.05; cd.dof.use_dof=True; CAM.rotation_mode='QUATERNION'
def look(p,t,roll=0,foc=None,fs=5.6): p,t=V(p),V(t); CAM.location=p; CAM.rotation_quaternion=(t-p).to_track_quat('-Z','Y')@Q((0,0,1),R(roll)); cd.dof.focus_distance=((V(foc) if foc else t)-p).length; cd.dof.aperture_fstop=fs
exec(open(HERE+'shots.py').read())
# ---------------------------------------------------------------- render
def go(F):
    W=int(os.environ.get('W',360)); spp=int(os.environ.get('SPP',8)); OUT=os.environ.get('OUT',HERE+'o'); os.makedirs(OUT,exist_ok=True); r=S.render; r.engine='CYCLES'; c=S.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.06; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_quality=os.environ.get('DQ','FAST'); c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=6; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=3; r.use_persistent_data=False
    r.resolution_x,r.resolution_y=W,W*16//9; r.resolution_percentage=100; r.image_settings.file_format='JPEG'; r.image_settings.quality=95; S.view_settings.view_transform='Khronos PBR Neutral'; mb=W>=700; r.use_motion_blur=mb; r.motion_blur_shutter=.45
    MBO=[CAM,FR,BUR,bs,FILE,fs_,BR,bs2,NZ,NE,UP,CROWN,JAW]+CH+SP+NBIT+GE+DROP+[e for e,_ in FLY]
    for f in F:
        p=f'{OUT}/f{f:04d}.jpg'
        if os.path.exists(p) and os.path.getsize(p)>9000 and not os.environ.get('RE'): continue
        t=time.time()
        if mb:
            for o in MBO: o.animation_data_clear()
            X={}
            for d in(-.5,.5):
                pose(f+d,f)
                for o in MBO:
                    if o.hide_render: continue
                    for a in('location','scale','rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler'): o.keyframe_insert(a,frame=f+d)
            pose(f,f); S.frame_set(f)
        else: pose(f,f); S.frame_set(f)
        r.filepath=p+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.jpg',p); print('FRAME',f,round(time.time()-t,1),flush=True)
if __name__=='__main__':
    a=sys.argv[1]; go([int(x) for x in a.split(',')] if ',' in a or '-' not in a else range(int(a.split('-')[0]),int(a.split('-')[1])+1))
