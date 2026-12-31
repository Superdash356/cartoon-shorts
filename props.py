silver=mat('silver',(.80,.83,.88),.2,coat=1); mred=mat('mred',(.90,.035,.05),.2,coat=1); org=mat('org',(1,.30,.03),.3,coat=.5); blue=mat('blue',(.04,.30,.85),.25,coat=1); grey=mat('grey',(.36,.38,.44),.3,coat=1); dgrey=mat('dgrey',(.13,.14,.18),.3,coat=1); wirem=mat('wirem',(.42,.40,.42),.4)
def sweep(n,pts,w,d,m,parent=None,rnd=.35):
    """rounded bar along a flat path (x,z); w across the path, d through it"""
    P_=[V((x,0,z)) for x,z in pts]; vs=[];fs=[]; q=[(math.copysign(abs(math.cos(a))**rnd,math.cos(a)),math.copysign(abs(math.sin(a))**rnd,math.sin(a))) for a in np.linspace(0,2*math.pi,20,endpoint=False)]; k=len(q)
    for i,p in enumerate(P_):
        t=(P_[min(i+1,len(P_)-1)]-P_[max(i-1,0)]).normalized(); nn=V((-t.z,0,t.x)); vs+=[p+nn*u*w+V((0,v*d,0)) for u,v in q]
    for i in range(len(P_)-1): fs+=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for j in range(k)]
    fs+=[tuple(range(k)),tuple(range((len(P_)-1)*k,len(P_)*k))]; return mesh(n,vs,fs,m,parent)
# the magnet: a horseshoe with a face, arms pointing up
MAG=empty('mag'); arc_=[(-.26,.34),(-.26,.10)]+[(-.26*math.cos(a),-.26*math.sin(a)+.02) for a in np.linspace(0,math.pi,22)]+[(.26,.10),(.26,.34)]; sweep('mg',arc_,.115,.11,mred,MAG); [sweep('mt',[(s*.26,.335),(s*.26,.42),(s*.26,.50)],.118,.113,silver,MAG) for s in(-1,1)]
MEY=eyes(MAG,0,-.075,-.215,.092,mat('mlid',(.62,.02,.03),.4),mat('miris',(.05,.35,.75),.3)); MMO=ball('mmo',dark,(0,-.105,-.345),(.055,.03,.030),MAG,seg=20)
ROPE=tube('rope',[(0,0,0),(0,0,7)],.022,mat('rope',(.62,.42,.18),.8)); 
NL=[]; SC=[]
for i in range(14):
    e=empty('nl'); lathe('nq',[(0,-.21),(.018,-.16),(.018,.13),(.052,.135),(.052,.16),(0,.165)],silver,e,14); NL.append(e)
    e=empty('scr'); lathe('sq',[(0,-.20)]+[(.020+.016*(j%2),-.17+.022*j) for j in range(11)]+[(.028,.085),(.062,.12),(.062,.145),(0,.15)],gold,e,14); prim('cube','sl',dark,(0,0,.148),(.045,.010,.006),(0,0,0),e); SC.append(e)
def barb(m,P): e=empty('barb',parent=P); [tube('bb',[V(d)*-.085,V(d)*.085],.011,m,e,res=2) for d in((1,.3,1),(-1,.3,1))]; return e
WR=tube('wire',[(i*.1,0,0) for i in range(46)],.017,wirem); WR.data.splines[0].order_u=4; WBR=[barb(wirem,None) for _ in range(14)]
COIL=empty('coil'); cp_=[(.20*math.cos(a)*(1+.10*math.sin(a*3.1)),.05*math.sin(a*1.3),.20*math.sin(a)*(1+.10*math.cos(a*2.3))) for a in np.linspace(0,6.283*3.4,90)]; tube('wire2',cp_,.013,wirem,COIL,res=2)
for i in range(4,90,7): b_=barb(wirem,COIL); b_.location=cp_[i]; b_.scale=(.7,)*3; b_.rotation_euler=(i,i*2,0)
CAN=empty('can'); lathe('cn1',[(0,-.17),(.12,-.17),(.12,.17),(.105,.17),(.10,.15),(0,.15)],silver,CAN,32); lathe('cn2',[(.123,-.11),(.123,.11)],blue,CAN,32); tcan=text('MOTOR',.075,wht,(0,-.128,0),(R(90),0,0),CAN,.002,0)
CONE=empty('cone'); prim('cube','c0',org,(0,0,-.24),(.20,.20,.022),(0,0,0),CONE,bevel=.012); lathe('c1',[(.155,-.22),(.105,-.05)],org,CONE,32); lathe('c2',[(.105,-.05),(.070,.07)],wht,CONE,32); lathe('c3',[(.070,.07),(.028,.22),(0,.225)],org,CONE,32)
# the engine: a big silly V8
ENG=empty('eng'); prim('cube','e0',grey,(0,0,-.05),(.40,.24,.20),(0,0,0),ENG,bevel=.05); prim('cube','e1',dgrey,(0,0,-.30),(.34,.18,.09),(0,0,0),ENG,bevel=.04)
for s in(-1,1):
    prim('cube','e2',grey,(0,s*.20,.17),(.40,.10,.13),(R(-32*s),0,0),ENG,bevel=.03); prim('cube','e3',mred,(0,s*.275,.295),(.38,.085,.045),(R(-32*s),0,0),ENG,bevel=.03)
    for i in range(4): x=-.29+.19*i; tube('hd',[(x,s*.27,.08),(x,s*.42,.05),(x-.03,s*.44,-.12),(x-.16,s*.42,-.24)],.040,gold,ENG); prim('cylinder','plg',wht,(x,s*.36,.33),(.018,.018,.05),(R(-55*s),0,0),ENG,vertices=12)
prim('cube','e4',silver,(0,0,.36),(.26,.13,.07),(0,0,0),ENG,bevel=.02); prim('cube','e5',silver,(.03,0,.53),(.20,.15,.10),(0,0,0),ENG,bevel=.05); prim('cube','e6',dark,(.215,0,.54),(.03,.12,.065),(0,0,0),ENG,bevel=.015)
FAN=empty('fan',(.46,0,.02),ENG); prim('cylinder','fh',silver,(0,0,0),(.06,.06,.04),(0,R(90),0),FAN,vertices=24); [prim('cube','fb',org,(0,.15*math.cos(a),.15*math.sin(a)),(.012,.13,.045),(a,R(0),0),FAN,bevel=.008) for a in np.arange(5)*1.2566]
for y_,z_,r_ in((.0,-.20,.10),(.15,.16,.055),(-.15,.16,.055)): prim('cylinder','pl',dgrey,(.43,y_,z_),(r_,r_,.025),(0,R(90),0),ENG,vertices=32,bevel=.008)
CHN=[prim('torus','ch',dgrey,(0,0,.62+.11*i),(1,.6,1.5),(R(90),0,R(90*(i%2))),ENG,major_radius=.045,minor_radius=.013,major_segments=16,minor_segments=8) for i in range(40)]
FW=[wheel(.36,.24) for _ in range(4)]
CAC=empty('cac2'); 
for p_,r_ in(([(0,0,-.5),(0,0,0),(0,0,.5)],.15),([(.12,0,-.1),(.33,0,-.06),(.38,0,.25)],.10),([(-.12,0,.05),(-.32,0,.08),(-.36,0,.36)],.09)): tube('cq',p_,r_,cac,CAC); ball('ct',cac,p_[-1],r_*1.0,CAC); ball('ct',cac,p_[0],r_,CAC)
ball('fw',hot,(0,-.05,.66),(.09,.09,.06),CAC)
TWD=empty('twd'); twm=mat('twm',(.80,.52,.24),.9)
for i in range(10): a_=V((h(i)-.5,h(i,1)-.5,h(i,2)-.5)).normalized(); b_=a_.orthogonal().normalized(); c_=a_.cross(b_); tube('twg',[(b_*math.cos(t)+c_*math.sin(t))*(.27*(.75+.3*h(i,3)))+a_*.06*math.sin(3*t) for t in np.linspace(0,6.1,22)],.020,twm,TWD,res=2)
PROPS=[MAG,TWD,ROPE,WR,COIL,CAN,CONE,ENG,CAC]+NL+SC+WBR+[e for e,_ in FW]

# a real mouth for the car: dark inside, tongue, and the number plate rides on the chin
CMO=ball('cmo',mat('cmom',(.16,.012,.03),.5),(0,-.235,-.33),(.40,.235,.10),FC); CTG=ball('ctg',mat('ctgm',(.95,.25,.30),.4),(0,-.10,.045),(.26,.20,.05),CJ)
for o in list(FC.children):
    if o.name.split('.')[0] in('plate','t') and o.type in('MESH','FONT'): l_=o.location.copy(); o.parent=CJ; o.location=l_-V((0,-.30,-.31))+V((0,.02,-.025))
gasm.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=1
b_=glass.node_tree.nodes['Principled BSDF'].inputs; b_['Alpha'].default_value=1; b_['Base Color'].default_value=(.62,.88,.25,1)
