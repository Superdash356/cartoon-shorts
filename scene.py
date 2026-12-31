from lib2 import *
CAR_C=(.46,.165,.040); CREAM=(.90,.83,.70); PINK=(.92,.42,.40)
# ================================================================ hide and paint
def hide(n,car=False):
    m=mat(n,CREAM,.62,sss=0 if car else .06,sheen=0 if car else .35); k=N(m); sp=att(k,'sp'); nn=noise(k,60 if not car else 9,2); e=k.math('ADD',sp,k.math('MULTIPLY',k.math('SUBTRACT',nn,.5),.06 if not car else 0)); f=step(k,e,.004,-.004); cr=k.mix(nn,(.80,.70,.55),(.95,.90,.80)) if not car else CREAM; ca=k.mix(nn,(.30,.095,.020),(.56,.22,.060)) if not car else (.36,.105,.018)
    c=k.mix(f,cr,ca); I=k.b.inputs
    if car:
        I['Roughness'].default_value=.22; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.03; gl=step(k,att(k,'gl'),.004,-.004); c=k.mix(gl,c,(.012,.014,.020)); k.l(k.mix(gl,(.25,.25,.25),(.03,.03,.03)),I['Roughness']); vo=k.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=300; tc=k.n('ShaderNodeTexCoord'); k.l(tc.outputs['Object'],vo.inputs[0]); I['Metallic'].default_value=.25
    else:
        sx=k.n('ShaderNodeSeparateXYZ'); tc=k.n('ShaderNodeTexCoord'); k.l(tc.outputs['Object'],sx.inputs[0]); hf=step(k,sx.outputs[2],.116,.112); c=k.mix(hf,c,(.055,.035,.028)); ht=k.math('ADD',k.math('MULTIPLY',noise(k,130,2),.6),k.math('MULTIPLY',noise(k,34,3),.5)); k.bump(ht,.42,.012)
    k.l(c,I['Base Color']); return m,k,c
HB,kb,cb=hide('hide')
# a window that opens in her flank, with a gold rim
WIN=val(kb,0); tc=kb.n('ShaderNodeTexCoord'); sx=kb.n('ShaderNodeSeparateXYZ'); kb.l(tc.outputs['Object'],sx.inputs[0]); q=lambda o,c,r:kb.math('POWER',kb.math('ABSOLUTE',kb.math('DIVIDE',kb.math('SUBTRACT',o,c),r)),2.2); e_=kb.math('POWER',kb.math('ADD',q(sx.outputs[0],-.05,.56),q(sx.outputs[2],1.13,.335)),1/2.2); side=kb.math('LESS_THAN',sx.outputs[1],0); hole=kb.math('MULTIPLY',kb.math('LESS_THAN',e_,WIN),side); rim=kb.math('MULTIPLY',kb.math('MULTIPLY',kb.math('LESS_THAN',e_,kb.math('ADD',WIN,.10)),side),kb.math('GREATER_THAN',WIN,.02)); kb.l(kb.math('SUBTRACT',1,hole),kb.b.inputs['Alpha']); kb.l(kb.mix(rim,cb,(1,.62,.16)),kb.b.inputs['Base Color']); kb.l(kb.math('MULTIPLY',rim,.45),kb.b.inputs['Metallic']); kb.l(kb.math('SUBTRACT',.62,kb.math('MULTIPLY',rim,.45)),kb.b.inputs['Roughness'])
hd=mat('headm',CREAM,.6,sss=.08,sheen=.3); k=N(hd); nn=noise(k,60,2); c=k.mix(nn,(.30,.095,.020),(.56,.22,.060)); c=k.mix(step(k,att(k,'bl'),.004,-.004),c,k.mix(nn,(.80,.70,.55),(.95,.90,.80))); mz=step(k,k.math('ADD',att(k,'mz'),k.math('MULTIPLY',k.math('SUBTRACT',nn,.5),.012)),.006,.002); c=k.mix(mz,c,k.mix(noise(k,14,3),(.88,.40,.38),(.98,.60,.55))); c=k.mix(step(k,att(k,'no'),.008,-.004),c,(.10,.015,.02)); c=k.mix(step(k,att(k,'mo'),.004,-.006),c,(.30,.03,.04)); k.l(c,k.b.inputs['Base Color']); k.l(k.math('SUBTRACT',.6,k.math('MULTIPLY',mz,.30)),k.b.inputs['Roughness']); k.bump(k.math('MULTIPLY',noise(k,130,2),k.math('SUBTRACT',1,k.math('MULTIPLY',mz,.8))),.35,.010)
jm=mat('jawm',PINK,.35,sss=.15); k=N(jm); k.l(k.mix(step(k,att(k,'mo'),.004,-.008),(.95,.52,.48),(.32,.03,.045)),k.b.inputs['Base Color'])
lid=mat('lid',(.40,.14,.035),.55); horn=mat('horn',(.88,.78,.58),.3,coat=.3); pink=mat('pink',(.95,.50,.47),.35,sss=.2,coat=.2); tooth=mat('tth',(.97,.95,.88),.15,coat=.6); brown=mat('fur',(.36,.12,.03),.6); gold=mat('gold',(1,.66,.22),.16,1); chrome=mat('chrome',(.88,.90,.92),.07,1); steel=mat('steel',(.55,.57,.60),.25,1); wht=mat('wht',(.93,.92,.88),.25,coat=.5); red=mat('red',(.78,.025,.03),.25,coat=.7); mint=mat('mint',(.24,.74,.66),.22,coat=.8); rub=mat('rub',(.018,.018,.020),.55); dark=mat('dark',(.03,.03,.035),.4)
gasm=mat('gas',(.45,.92,.32),.8,sss=.5,alpha=.72,emit=.12); smk=mat('smk',(.86,.86,.88),.95,sss=.15); lin=mat('lin',(.90,.32,.32),.3,sss=.2,coat=.5); N(lin).bump(noise(N(lin),22,3),.6,.03)
brew=mat('brew',(.32,.55,.05),.08,coat=1,sss=.15); k=N(brew); k.l(k.mix(noise(k,7,4),(.16,.36,.02),(.55,.78,.12)),k.b.inputs['Base Color']); glass=mat('glass',(.92,1,.85),.03,coat=1,alpha=.26); ball_m=mat('balloon',(1,.22,.42),.10,sss=.35,coat=1); k=N(ball_m); k.b.inputs['Alpha'].default_value=.90
grass=mat('grass',(.20,.55,.06),.5,sss=.1); fl1=mat('fl1',(.03,.20,1),.5,emit=2.4); fl2=mat('fl2',(.20,.70,1),.5,emit=3.0); fo=mat('fo',(1,.20,.01),.5,emit=1.9); fy=mat('fy',(1,.60,.06),.5,emit=2.6); arc=mat('arc',(.75,.88,1),.5,emit=9)
for m_ in(fl1,fl2,fo,fy,arc): b_=m_.node_tree.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value=(0,0,0,1); b_.inputs['Specular IOR Level'].default_value=0
k=N(fo); sx=k.n('ShaderNodeSeparateXYZ'); tc=k.n('ShaderNodeTexCoord'); k.l(tc.outputs['Generated'],sx.inputs[0]); lw=k.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; gz_=k.math('ADD',sx.outputs[2],k.math('MULTIPLY',lw.outputs['Facing'],.45)); k.l(k.ramp(gz_,[(0,(1,.85,.30)),(.30,(1,.55,.05)),(.65,(1,.17,.01)),(1.0,(.75,.02,.0))]),k.b.inputs['Emission Color']); k.l(k.ramp(gz_,[(0,(.95,)*3),(.75,(.85,)*3),(1.0,(.25,)*3)]),k.b.inputs['Alpha'])
k=N(fl1); sx=k.n('ShaderNodeSeparateXYZ'); tc=k.n('ShaderNodeTexCoord'); k.l(tc.outputs['Generated'],sx.inputs[0]); k.l(k.ramp(sx.outputs[2],[(0,(.10,.75,1)),(.4,(.03,.22,1)),(1,(.15,.02,.9))]),k.b.inputs['Emission Color']); k.l(k.ramp(sx.outputs[2],[(0,(.95,)*3),(.6,(.85,)*3),(1.0,(.15,)*3)]),k.b.inputs['Alpha'])
# ================================================================ cow
COW=empty('cow'); BD={n:load(n,HB,COW) for n in('body','bodyn')}; BASE={n:np.array([v.co[:] for v in o.data.vertices]) for n,o in BD.items()}; LIN=load('lin',lin,COW); BRW=[load(f'brew{i}',brew,COW) for i in range(12)]
PIV=np.array([.60,0,1.26]); HP=V((1.14,0,1.80))
def nw(x,z): t=np.clip((x+.45*(z-1.2)-.50)/.72,0,1); return t*t*(3-2*t)
def bend(P,pit,yaw,bul=0):
    """neck bends smoothly along its length; the belly can swell"""
    x,y,z=P.T; w=nw(x,z); a=R(pit)*w; b=R(yaw)*w; X=x-PIV[0]; Z=z-PIV[2]; X,Z=X*np.cos(a)+Z*np.sin(a),-X*np.sin(a)+Z*np.cos(a); X,Y=X*np.cos(b)-y*np.sin(b),X*np.sin(b)+y*np.cos(b); g=1+bul*np.exp(-((x+.05)/.55)**2)*np.clip((z-.62)/.2,0,1); return np.stack([X+PIV[0],Y*g,(Z+PIV[2]-1.1)*(1+(g-1)*.7)+1.1],1)
HEAD=empty('head',parent=COW); load('head',hd,HEAD); JAWE=empty('jawe',(0,-.05,-.20),HEAD); j_=load('jaw',jm,JAWE,(0,.05,.20)); TG=ball('tongue',mat('tng',(.90,.22,.26),.25,sss=.2,coat=.6),(0,-.24,-.02),(.095,.20,.030),JAWE)
for i in range(6): t=(i-2.5)/2.5; prim('cube','to',tooth,(t*.088,-.405+.05*t*t,.012),(.0165,.011,.026),(R(8),0,R(18*t)),JAWE,bevel=.007)
EY=eyes(HEAD,0,-.215,.155,.112,lid,iris)
lash=mat('lash',(.02,.012,.01),.5)
for e,g,(u,d) in EY:
    for i in range(5): a=math.pi*(.18+.16*i); p=V((-.120*math.cos(a),-.120*math.sin(a),0)); tube('ls',[p,p*1.22+V((0,0,.012)),p*1.40+V((0,0,.05))],.0055,lash,u,res=4)
EAR=[]
def earhorn(P,s,sc=1):
    e=empty('ear',(s*.225*sc,.04*sc,.10*sc),P); o=ball('eo',brown,(s*.165*sc,0,0),(.175*sc,.040*sc,.088*sc),e); ball('ei',pink,(s*.170*sc,-.026*sc,0),(.135*sc,.024*sc,.058*sc),e); n=22; vs=[];fs=[]
    for j in range(n+1): t=j/n; a=R(10+88*t); c=V((s*(.13+.17*math.sin(a))*sc,.02*sc,(.24+.17*(1-math.cos(a))+.05*t)*sc)); r=.050*sc*(1-t)**.75+.004*sc; tn=V((s*math.cos(a),0,math.sin(a))).normalized(); nn=V((0,1,0)); bb=tn.cross(nn); [vs.append(c+nn*r*math.cos(q)+bb*r*math.sin(q)) for q in np.linspace(0,2*math.pi,20,endpoint=False)]
    for j in range(n): fs+=[(j*20+i,j*20+(i+1)%20,(j+1)*20+(i+1)%20,(j+1)*20+i) for i in range(20)]
    mesh('horn',vs,fs,horn,P); return e
EAR=[earhorn(HEAD,s) for s in(-1,1)]
def tuft(P,c,n=46,sc=1,m=brown,down=.0):
    for i in range(n): a=h(i)*6.28; r=.055*math.sqrt(h(i,1))*sc; p=V(c)+V((r*math.cos(a),r*math.sin(a),0)); d=V((.6*math.cos(a)*h(i,2),-.55+.5*math.sin(a)*h(i,3),.9)); ln=(.10+.08*h(i,4))*sc; tube('tf',[p,p+d*ln*.5,p+d*ln*.8+V((0,-.35*ln,-.02*sc)),p+d*ln*.85+V((0,-.75*ln,-.45*ln))],.0085*sc,m,P,res=4)
tuft(HEAD,(0,-.02,.30))
tg=empty('tag',(-.30,-.055,.03),EAR[0]); prim('cube','tg',mat('tagm',(1,.72,.05),.35,coat=.4),(0,0,0),(.045,.007,.055),(0,0,0),tg,bevel=.01)
FONT=bpy.data.fonts.load(HERE+'fredoka.ttf')
def text(t,sz,m,loc,rot,parent=None,ex=.01,bev=.003,off=0):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=FONT; c.size=sz; c.extrude=ex; c.bevel_depth=bev; c.bevel_resolution=2; c.offset=off; c.align_x='CENTER'; c.align_y='CENTER'; c.materials.append(m); o=link(bpy.data.objects.new('t',c),parent); o.location=loc; o.rotation_euler=rot; return o
text('WOW',.040,dark,(0,-.008,0),(R(90),0,0),tg,.001,0)
# bandana and bell ride on the neck
BN=empty('bandana',parent=COW); prim('torus','bd',red,(0,0,0),(1,1.0,1),(0,0,0),BN,major_radius=.300,minor_radius=.042,major_segments=64,minor_segments=16); tube('bl0',[(.33,0,-.03),(.36,0,-.08)],.012,gold,BN); lathe('bell',[(0,.0),(.045,-.005),(.060,-.05),(.072,-.13),(.090,-.155),(.080,-.158),(0,-.12)],gold,BN,40).location=(.365,0,-.07); ball('clp',gold,(.365,0,-.225),.024,BN); BELL=empty('bell_',(.345,0,-.06),BN); [(setattr(q_,'parent',BELL),setattr(q_,'location',q_.location-V((.345,0,-.06)))) for q_ in list(BN.children) if q_.name.split('.')[0] in('bell','clp')]
UD=empty('ud',(-.42,0,.70),COW); ball('ub',pink,(0,0,0),(.24,.20,.14),UD); [lathe('tt',[(0,-.115),(.016,-.11),(.022,-.08),(.024,-.03),(.045,.02)],pink,UD,20).__setattr__('location',(x,y,-.10)) for x in(-.09,.09) for y in(-.075,.075)]
TL=empty('tail',(-1.02,0,1.36),COW); tube('tl',[(0,0,0),(-.10,0,.05),(-.19,0,-.12),(-.19,0,-.42),(-.21,0,-.58)],.024,brown,TL); tt=empty('tt',(-.21,0,-.56),TL); tt.rotation_euler=(R(180),0,0); tuft(tt,(0,0,0),30,1.25)
# microbes: round, friendly, busy
MC=[mat(f'mc{i}',c,.25,sss=.25,coat=.7) for i,c in enumerate(((.62,.18,.85),(1,.45,.10),(.10,.62,.85),(.98,.25,.50)))]; MIC=[]
for i in range(18):
    e=empty('mic',parent=COW); m=MC[i%4]; r=.052*(1+.35*h(i)); ball('mb',m,(0,0,0),(r*1.15,r,r),e,seg=24); 
    for j in range(12): a=j*2.399; z=1-2*(j+.5)/12; q_=math.sqrt(1-z*z); d=V((math.cos(a)*q_,math.sin(a)*q_,z)); tube('sp',[d*r*.9,d*r*1.32],.0055,m,e,res=2); ball('spb',m,d*r*1.36,.0095,e,seg=10)
    for s in(-1,1): ball('ew',eyew,(s*r*.40,-r*.80,r*.18),r*.36,e,seg=18); ball('ep',blk,(s*r*.38,-r*1.09,r*.18),r*.18,e,seg=12)
    ball('mo',dark,(0,-r*.98,-r*.32),(r*.22,r*.08,r*.12),e,seg=12); MIC.append(e)
BUB=[ball('bub',glass,(0,0,0),1,COW,seg=20) for _ in range(34)]; GRS=[]
for i in range(26): e=empty('gr',parent=COW); tube('gb',[(-.07,0,0),(0,.012,.012),(.07,0,0)],.008,grass,e,res=3); GRS.append(e)
# ================================================================ clouds of gas and smoke, balloon, sparks
GAS=[ball('gas',gasm,(0,0,0),1,seg=20) for _ in range(46)]; SMK=[ball('smk',smk,(0,0,0),1,seg=20) for _ in range(70)]
BAL=empty('bal'); lathe('bl',[(0,0),(.030,.01),(.045,.05),(.12,.14),(.33,.40),(.47,.72),(.50,.95),(.46,1.18),(.33,1.38),(.15,1.48),(0,1.50)],ball_m,BAL,64); prim('torus','bk',ball_m,(0,0,.0),(1,1,1),(0,0,0),BAL,major_radius=.036,minor_radius=.014)
btx=empty('btx',parent=BAL); T1=text('100',.34,wht,(0,0,0),(0,0,0),btx,.004,.002); T2=text('GALLONS',.125,wht,(0,-.21,0),(0,0,0),btx,.004,.002)
ARC=[]
for i in range(18):
    a=h(i)*6.28; p=V((0,0,0)); pts=[p]; d=V((math.cos(a),math.sin(a)*.7,.35+h(i,1)*.5))
    for j in range(6): p=p+d*.13+V((h(i,j+5)-.5,h(i,j+15)-.5,h(i,j+25)-.7))*.20; pts.append(p)
    c=bpy.data.curves.new('arc','CURVE'); c.dimensions='3D'; c.bevel_depth=.0085; sp=c.splines.new('POLY'); sp.points.add(len(pts)-1); [setattr(q_,'co',(*p_,1)) for q_,p_ in zip(sp.points,pts)]; c.materials.append(arc); ARC.append(link(bpy.data.objects.new('arc',c)))
PLUG=empty('plug'); lathe('p1',[(0,-.30),(.012,-.30),(.014,-.24),(.050,-.235),(.055,-.10),(.050,-.095),(.085,-.09),(.085,-.03),(.065,-.02)],steel,PLUG,32); prim('cylinder','hex',chrome,(0,0,.02),(.12,.12,.045),(0,0,0),PLUG,vertices=6,bevel=.008); lathe('p2',[(.075,.06),(.078,.10),(.060,.16),(.056,.40),(.045,.42),(.030,.425)],wht,PLUG,40); [prim('torus','rb',wht,(0,0,.20+.05*i),(1,1,1),(0,0,0),PLUG,major_radius=.056,minor_radius=.010) for i in range(4)]; lathe('p3',[(.022,.42),(.024,.47),(.036,.48),(.036,.53),(.020,.55),(0,.55)],chrome,PLUG,24); [tube('thr',[(.056*math.cos(a),.056*math.sin(a),-.225+.0115*a/6.28*1.6) for a in np.linspace(0,6.28*6,60)],.0045,steel,PLUG,res=2)]
# ================================================================ wheels
def wheel(r,w,P=None):
    e=empty('wh',parent=P); s_=empty('spin',parent=e); t=lathe('ty',[(r*.70,-w*.42),(r*.80,-w*.5),(r*.95,-w*.47),(r,-w*.34),(r,w*.34),(r*.95,w*.47),(r*.80,w*.5),(r*.70,w*.42)],rub,s_,80); t.rotation_euler=(R(90),0,0)
    for i in range(36): a=i/36*6.2832; prim('cube','trd',dark,(math.cos(a)*r*.998,0,math.sin(a)*r*.998),(.012,w*.30,.004),(0,-a+R(90),0),s_)
    for sd in(-1,1):
        q=lathe('rim',[(r*.72,0),(r*.70,.02),(r*.64,.0),(r*.62,-.05)],gold,s_,72); q.rotation_euler=(R(90*sd),0,0); q.location=(0,-sd*w*.44,0)
        for i in range(5):
            for d_ in(-.13,.13): a=i/5*6.2832; p0=V((math.cos(a+d_*.35)*r*.12,-sd*w*.47,math.sin(a+d_*.35)*r*.12)); p1=V((math.cos(a+d_)*r*.66,-sd*w*.43,math.sin(a+d_)*r*.66)); tube('spk',[p0,(p0+p1)/2+V((0,-sd*.012,0)),p1],.020*r/.4,gold,s_,res=4)
        ball('hub',gold,(0,-sd*w*.46,0),(r*.17,.035,r*.17),s_); 
    dsk=prim('cylinder','dsk',steel,(0,0,0),(r*.58,r*.58,.03),(R(90),0,0),s_,vertices=64); return e,s_
CW=[wheel(.36,.24) for _ in range(4)]; CWP=[(.56,-.40),(.56,.40),(-.66,-.40),(-.66,.40)]
# ================================================================ the Moogatti
CARR=empty('carr'); CB=empty('cb',parent=CARR); PT,_,_=hide('paint',True); load('car',PT,CB); VW=[]
for x,y,r,w in((1.42,-.76,.375,.30),(1.42,.76,.375,.30),(-1.42,-.76,.39,.36),(-1.42,.76,.39,.36)): e,s_=wheel(r,w,CARR); e.location=(x,y,r); VW.append((e,s_))
prim('cube','under',dark,(.10,0,.24),(2.0,.66,.10),(0,0,0),CB,bevel=.04)
FC=empty('face',(1.86,0,.66),CB); FC.rotation_euler=(0,0,R(90)); mzc=empty('mz',(0,-.36,-.20),FC); o=ball('cmz',pink,(0,0,0),(.56,.22,.195),mzc); [ball('cn',mat('nst',(.12,.015,.02),.4),(s*.215,-.192,.045),(.062,.032,.046),mzc) for s in(-1,1)]
CJ=empty('cj',(0,-.30,-.31),FC); ball('cja',pink,(0,-.02,-.035),(.44,.21,.070),CJ); [prim('cube','ct',tooth,((i-4.5)*.066,-.178+.0026*(i-4.5)**2,.040),(.029,.013,.040),(0,0,R(3*(i-4.5))),CJ,bevel=.010) for i in range(10)]
CEY=eyes(FC,0,.10,.215,.195,lid,iris)
for e,g,(u,d) in CEY:
    e.location.x*=1.55
    for i in range(5): a=math.pi*(.18+.16*i); p=V((-.209*math.cos(a),-.209*math.sin(a),0)); tube('ls',[p,p*1.20+V((0,0,.02)),p*1.36+V((0,0,.085))],.009,lash,u,res=4)
HH=empty('hh',(1.00,0,.80),CB); HH.rotation_euler=(R(0),0,R(90)); CE=[]
for s in(-1,1): q=empty('eh',(s*.40,0,0),HH); CE.append(earhorn(q,s,1.15))
WG=empty('wing',(-2.12,0,.86),CB); prim('cube','w1',mat('wgm',(.36,.105,.018),.2,coat=1),(0,0,.30),(.19,.92,.020),(0,R(7),0),WG,bevel=.015); [prim('cube','w2',dark,(.02,s*.55,.14),(.05,.02,.16),(0,R(-15),0),WG,bevel=.008) for s in(-1,1)]; [prim('cube','w3',mat('wgp',CREAM,.2,coat=1),(0,s*.92,.27),(.22,.016,.085),(0,R(7),0),WG,bevel=.01) for s in(-1,1)]
CUD=empty('cud',(-2.30,0,.46),CB); ball('cu',pink,(.03,0,0),(.14,.36,.15),CUD); EXH=[]
for y,z in((-.20,.05),(.20,.05),(-.10,-.06),(.10,-.06)): q=lathe('ex',[(.050,0),(.050,.10),(.042,.19),(.034,.20),(.030,.12)],pink,CUD,28); q.location=(-.06,y,z); q.rotation_euler=(0,R(-90),0); EXH.append((-.27,y,z))
tl2=mat('tl2',(1,.02,.02),.3,emit=5); tube('tlb',[(-2.30,-.74,.70),(-2.37,-.4,.71),(-2.385,0,.71),(-2.37,.4,.71),(-2.30,.74,.70)],.020,tl2,CB)
CT=empty('ct',(-2.20,.0,.82),CB); tube('ctl',[(0,0,0),(-.18,0,.25),(-.30,0,.10),(-.45,0,.35)],.022,brown,CT); q=empty('ctt',(-.45,0,.34),CT); tuft(q,(0,0,0),26,1.3)
prim('cube','plate',wht,(0,-.545,-.36+.02),(.20,.008,.045),(0,0,0),FC,bevel=.006); text('MOO 1',.085,dark,(0,-.556,-.34),(R(90),0,0),FC,.001,0); prim('cube','split',dark,(1.95,0,.185),(.26,.70,.012),(0,0,0),CB,bevel=.008)
CBL=empty('cbl',(0,-.40,-.41),FC)
XF=[]    # exhaust flames
for p in EXH:
    e=empty('xf',(CUD.location.x+p[0],p[1],CUD.location.z+p[2]),CB); a=lathe('xf1',[(0,0),(.045,.03),(.060,.12),(.040,.34),(0,.62)],fl1,e,20); b=lathe('xf2',[(0,0),(.026,.03),(.034,.09),(.020,.22),(0,.36)],fl2,e,20); [setattr(q,'rotation_euler',(0,R(-90),0)) for q in(a,b)]; XF.append(e)
# ================================================================ stove
STV=empty('stv',(2.55,.05,0)); prim('cube','bx',mint,(0,0,.46),(.46,.40,.44),(0,0,0),STV,bevel=.06); prim('cube','tp',wht,(0,0,.915),(.49,.43,.025),(0,0,0),STV,bevel=.02); prim('cube','dr',wht,(0,-.405,.42),(.34,.015,.22),(0,0,0),STV,bevel=.03); prim('cube','gls',dark,(0,-.424,.44),(.23,.006,.11),(0,0,0),STV,bevel=.02); tube('hdl',[(-.24,-.42,.60),(-.24,-.47,.61),(.24,-.47,.61),(.24,-.42,.60)],.014,chrome,STV); prim('cube','bk',mint,(0,.40,1.08),(.46,.03,.16),(0,0,0),STV,bevel=.03); KN=[]
for i in range(4): e=empty('kn',(-.30+.20*i,-.41,.80),STV); prim('cylinder','kb',chrome,(0,0,0),(.050,.050,.03),(R(90),0,0),e,vertices=40,bevel=.008); prim('cube','kl',red,(0,-.034,.018),(.008,.008,.028),(0,0,0),e); KN.append(e)
for x in(-.38,.38):
    for y in(-.32,.32): lathe('ft',[(0,0),(.03,0),(.035,.06)],chrome,STV,20).location=(x,y,0)
lathe('br',[(0,.965),(.13,.965),(.15,.955),(.15,.935)],dark,STV,48); [tube('gr',[(.27*math.cos(a),.27*math.sin(a),.94),(.27*math.cos(a),.27*math.sin(a),1.025),(.07*math.cos(a),.07*math.sin(a),1.03)],.012,dark,STV) for a in np.arange(4)*math.pi/2+.78]
FLM=[]
for i in range(20): a=i/20*6.2832; e=empty('fl',(.165*math.cos(a),.165*math.sin(a),.955),STV); lathe('f1',[(0,0),(.020,.012),(.024,.035),(.013,.075),(0,.115)],fl1,e,14); lathe('f2',[(0,0),(.011,.01),(.013,.022),(.006,.046),(0,.066)],fl2,e,12); FLM.append(e)
BIG=[]
for i in range(16): e=empty('bf',(.24*math.sqrt(h(i))*math.cos(i*2.4),.24*math.sqrt(h(i))*math.sin(i*2.4),1.0),STV); lathe('b1',[(0,0),(.075,.05),(.09,.14),(.05,.32),(0,.52)],fo,e,16); lathe('b2',[(0,0),(.04,.04),(.05,.10),(.026,.20),(0,.33)],fy,e,14); BIG.append(e)
PAN=empty('pan',(0,0,1.045),STV); lathe('pn',[(0,0),(.27,0),(.33,.07),(.345,.07),(.28,-.015),(0,-.015)],dark,PAN,64); tube('ph',[(.33,-.03,.05),(.50,-.06,.09),(.72,-.10,.12)],.022,dark,PAN); EGG=empty('egg',(0,0,.012),PAN); n=48; pr=[(0,.022),(.6,.022),(.88,.016),(1,.004)]; vs=[];fs=[]
for r_,z in pr[1:]:
    for i in range(n): a=2*math.pi*i/n; q=(.185+.022*math.sin(3*a+1)+.014*math.sin(5*a)); vs.append((q*r_*math.cos(a),q*r_*math.sin(a),z))
vs.append((0,0,.022)); mesh('ew',vs,[(i,(i+1)%n,len(vs)-1) for i in range(n)]+[(j*n+(i+1)%n,j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n) for j in range(2) for i in range(n)],mat('eggw',(.97,.96,.92),.25,sss=.15,coat=.6),EGG); ball('yk',mat('yolk',(1,.55,.02),.12,sss=.3,coat=1),(0,0,.028),(.075,.075,.050),EGG)
# ================================================================ desert, road, diner, sky
WORLD=empty('world'); sand=mat('sand',(.80,.46,.24),.9); k=N(sand); n1=noise(k,.25,4); k.l(k.mix(n1,(.72,.36,.17),(.93,.62,.36)),k.b.inputs['Base Color']); k.bump(k.math('ADD',noise(k,14,4),k.math('MULTIPLY',noise(k,1.6,3),2)),.35,.05); prim('plane','gnd',sand,(0,40,-.01),(400,400,1),(0,0,0),WORLD)
asp=mat('asp',(.10,.10,.115),.75); k=N(asp); k.l(k.mix(noise(k,40,3),(.085,.085,.10),(.17,.165,.175)),k.b.inputs['Base Color']); k.bump(noise(k,90,2),.4,.01); prim('plane','road',asp,(0,-.35,.0),(400,2.75,1),(0,0,0),WORLD); lw=mat('lw',(.93,.90,.82),.6); ly=mat('ly',(1,.66,.06),.6)
for y in(-2.95,2.25): prim('plane','ln',lw,(0,y,.004),(400,.055,1),(0,0,0),WORLD)
for i in range(-20,60): prim('plane','ds',ly,(i*3.2,-1.55,.004),(.85,.06,1),(0,0,0),WORLD)
ms=mat('mesa',(.8,.3,.12),.9); k=N(ms); sx=k.n('ShaderNodeSeparateXYZ'); tc=k.n('ShaderNodeTexCoord'); k.l(tc.outputs['Object'],sx.inputs[0]); zz=k.math('ADD',sx.outputs[2],k.math('MULTIPLY',noise(k,.35,2),1.6)); ba=k.math('ADD',.5,k.math('MULTIPLY',k.math('SINE',k.math('MULTIPLY',zz,2.6)),.5)); cc=k.mix(ba,(.62,.20,.09),(.90,.44,.22)); hz=k.n('ShaderNodeCameraData'); cc=k.mix(k.math('MULTIPLY',step(k,hz.outputs[2],25,190),.62),cc,(.88,.66,.62)); k.l(cc,k.b.inputs['Base Color']); m0=load('mesa',ms,WORLD,(-15,64,-.2)); m0.data.shade_smooth()
for x,y,sx_,sz,r in((17,78,1.2,1.25,40),(38,60,.8,.8,100),(-42,85,1.5,1.1,10),(62,95,1.7,1.4,70),(90,80,1.3,1,20),(-72,75,1.1,.9,150),(3,120,2.4,.75,0),(125,90,1.6,1.3,60)): o=load('mesa',ms,WORLD,(x,y,-.2),share=m0); o.scale=(sx_,sx_,sz); o.rotation_euler=(0,0,R(r))
cac=mat('cac',(.12,.42,.18),.55,sss=.05); k=N(cac)
def cactus(x,y,s,r=0):
    e=empty('cac',(x,y,0),WORLD); e.scale=(s,)*3; e.rotation_euler=(0,0,r)
    def col(p,rr):
        for i in range(8): a=i/8*6.2832; tube('cc',[V(q)+V((math.cos(a)*rr*.62,math.sin(a)*rr*.62,0)) for q in p],rr*.46,cac,e,res=5)
        ball('ct',cac,p[-1],rr*1.0,e); ball('cb',cac,p[0],rr*1.0,e)
    col([(0,0,0),(0,0,1.0),(0,0,2.1)],.20); col([(.18,0,.85),(.50,0,.92),(.58,0,1.2),(.58,0,1.6)],.13); col([(-.18,0,1.15),(-.46,0,1.2),(-.54,0,1.42),(-.54,0,1.85)],.12); ball('flw',mat('flw',(1,.25,.5),.4),(0,-.05,2.32),(.10,.10,.07),e)
for a in((4.6,4.6,1.0,.3),(-3.6,3.7,.85,1.2),(9.5,8,1.3,.7),(16,7,1.2,.1),(24,9,1.4,.9),(-9,10,1.2,2),(34,6.5,1.1,1.4)): cactus(*a)
rk=mat('rk',(.66,.32,.18),.9); k=N(rk); k.bump(noise(k,4,4),.8,.08)
for i in range(46): x=-14+h(i)*60; y=2.9+h(i,1)*9; s_=.07+.24*h(i,2)**2; o=prim('ico_sphere','rk',rk,(x,y,s_*.3),(s_*1.3,s_,s_*.7),(h(i,3),h(i,4),h(i,5)*6),WORLD,subdivisions=2)
DN=empty('diner',(-2.6,8.6,0),WORLD); hot=mat('hot',(1,.20,.42),.3,coat=.6); prim('cube','b0',wht,(0,0,1.35),(3.6,1.5,1.35),(0,0,0),DN,bevel=.35); [prim('cube','st',chrome if i%2 else hot,(0,0,z),(3.63,1.53,.07),(0,0,0),DN,bevel=.05) for i,z in enumerate((.35,.55,.75,2.35,2.55))]; win=mat('win',(1,.80,.45),.1,emit=1.1); [prim('cube','wn',win,(-2.6+1.3*i,-1.5,1.55),(.55,.03,.46),(0,0,0),DN,bevel=.05) for i in range(5)]; prim('cube','rf',mint,(0,-.1,2.82),(3.8,1.75,.10),(0,0,0),DN,bevel=.08); nm=mat('neon',(1,.04,.25),.3,emit=1.3); text('MILK BAR',1.15,nm,(0,-1.2,3.55),(R(90),0,0),DN,.05,.010); [tube('sp',[(x,-1.15,2.9),(x,-1.15,3.2)],.05,chrome,DN) for x in(-2,2)]
cl=mat('cloud',(1,1,1),1,emit=.35); CLD=[]
for i in range(13):
    e=empty('cld',(-80+h(i)*200,125+30*h(i,1),30+34*h(i,2)),WORLD); s_=5+6*h(i,3)
    for j in range(9): x=(j-4)*.52; ball('c',cl,(x*s_,0,.35*s_*math.exp(-(x*.7)**2)*(h(i,j+9)+.4)),(s_*(.62-.09*abs(x))*(.8+.4*h(i,j+20)),s_*.35,s_*(.46-.08*abs(x))),e,seg=20)
    CLD.append(e)
# ================================================================ light, camera, title
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; T_=w.node_tree; BG=T_.nodes['Background']; tcw=T_.nodes.new('ShaderNodeTexCoord'); sw=T_.nodes.new('ShaderNodeSeparateXYZ'); T_.links.new(tcw.outputs['Generated'],sw.inputs[0]); rp=T_.nodes.new('ShaderNodeValToRGB'); T_.links.new(sw.outputs[2],rp.inputs[0]); T_.links.new(rp.outputs[0],BG.inputs[0]); e=rp.color_ramp.elements; e.new(.5)
for q,(p,c) in zip(e,((0,(1.0,.76,.56)),(.13,(.45,.72,.92)),(.55,(.03,.24,.72)))): q.position=p; q.color=(*c,1)
BG.inputs[1].default_value=.62
sl=bpy.data.lights.new('sun','SUN'); sl.energy=3.5; sl.angle=R(3); sl.color=(1,.87,.70); SUN=link(bpy.data.objects.new('sun',sl)); SUN.rotation_euler=(V((0,0,0))-V((2.2,-3.6,3.6))).to_track_quat('-Z','Y').to_euler()
PL=bpy.data.lights.new('pl','POINT'); PL.shadow_soft_size=.2; PLO=link(bpy.data.objects.new('pl',PL)); PLO.visible_glossy=False
fl=bpy.data.lights.new('f','AREA'); fl.size=2; FILL=link(bpy.data.objects.new('f',fl)); FILL.visible_glossy=False
cd=bpy.data.cameras.new('c'); CAM=link(bpy.data.objects.new('c',cd)); S.camera=CAM; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.lens=42; cd.clip_start=.05; cd.clip_end=900; cd.dof.use_dof=True; CAM.rotation_mode='QUATERNION'
def look(p,t,roll=0,foc=None,fs=5.6,lens=42): p,t=V(p),V(t); cd.lens=lens; CAM.location=p; CAM.rotation_quaternion=(t-p).to_track_quat('-Z','Y')@Q((0,0,1),R(roll)); cd.dof.focus_distance=((V(foc) if foc else t)-p).length; cd.dof.aperture_fstop=fs
TT=empty('title',parent=CAM); tb=mat('tb',(.03,.02,.06),.4,emit=.0); tf=mat('tf',(1,.80,.10),.25,coat=1,emit=.55); t0=text('MOOGATTI',.245,tf,(0,0,0),(0,0,0),TT,.018,.005); t1=text('MOOGATTI',.245,tb,(0,0,-.024),(0,0,0),TT,.010,.003,.014); t2=text('MOOGATTI',.245,wht,(0,0,-.042),(0,0,0),TT,.006,.003,.022)
for t_ in(t0,t1,t2): t_.data.space_character=1.12; t_.visible_shadow=False
exec(open(HERE+'acting.py').read())
exec(open(HERE+'props.py').read())
exec(open(HERE+'shots.py').read())
exec(open(HERE+'go.py').read())
