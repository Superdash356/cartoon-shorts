import os
SHOTS={}
def shot(f): SHOTS[f.__name__]=f; return f
D=DUR
def bow(ch):
    e=empty('bow'); m=mat('satin',(.010,.010,.012),.28,0,Coat_Weight=.4)
    for s in(-1,1): vs=[];fs=[]; pr=((.004,.006,.006),(.020,.017,.010),(.044,.025,.012),(.056,.024,.008)); 
    for s in(-1,1):
        vs=[];fs=[]
        for x,h,d in pr:
            for i in range(10): a=i*math.tau/10; vs.append((s*x,.008+d*math.sin(a)-.10*x*x*3,h*math.cos(a)))
        fs=[(j*10+i,j*10+(i+1)%10,(j+1)*10+(i+1)%10,(j+1)*10+i) for j in range(3) for i in range(10)]+[tuple(range(30,40))]; mesh('bw',vs,fs,m,e)
    o=mesh('bk',*(lambda n:([(.010*math.cos(a)*math.sin(b),.012+.010*math.sin(a)*math.sin(b),.012*math.cos(b)) for b in np.linspace(.01,3.13,7) for a in np.linspace(0,math.tau,n,endpoint=False)],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(6) for i in range(n)]))(10),m,e)
    b=BVHTree.FromPolygons([v.co for v in ch.mesh.data.vertices],[tuple(p.vertices) for p in ch.mesh.data.polygons]); z=ch.rh('Neck').z-.012; h=b.ray_cast(V((0,.6,z)),V((0,-1,0))); e.location=h[0]+V((0,.002,0)); ch.child(e,'Spine2')
def shades(ch,frame_c,lens_c):
    mt=dict(gold=mat('fr'+ch.name,frame_c,.25,0,Coat_Weight=1),lens=mat('ln'+ch.name,lens_c,.05,.6,Coat_Weight=1)); aviators(ch,mt)
def partyhat(ch,c1,c2):
    m=mat('hat'+ch.name,c1,.35); k=N(m); sx=k.n('ShaderNodeSeparateXYZ'); k.l(k.tex(),sx.inputs[0]); k.l(k.mix(k.math('GREATER_THAN',k.math('FRACT',k.math('MULTIPLY',sx.outputs[2],22)),.5),c1,c2),k.b.inputs['Base Color'])
    e=empty('hat'); lathe('cone',[(.062,0),(.0615,.002),(.002,.105),(0,.106)],m,e,28); r=random.Random(2)
    for i in range(60): d=V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized()*.018; rod('pom',(0,0,.105),tuple(V((0,0,.105))+d),.0018,mat('pm',c2,.6) if i==0 else O['pom'].data.materials[0],e,4)
    zt=max(v.co.z for v in ch.mesh.data.vertices); e.location=(.025,ch.rh('Head').y+.02,zt-.030); e.rotation_euler=(R(18),R(26),0); ch.child(e)
def garland(ch,cols,z=.05):
    """flower lei round the neck and chest"""
    b=BVHTree.FromPolygons([v.co for v in ch.mesh.data.vertices],[tuple(p.vertices) for p in ch.mesh.data.polygons]); nk=ch.rh('Neck'); r=random.Random(4); e=empty('lei'); ms=[mat('lei%d'%i,c,.6) for i,c in enumerate(cols)]
    for i in range(34):
        a=i/34*math.tau; fwd=max(0,math.cos(a)); x=.105*math.sin(a)*(1+.15*fwd); zz=nk.z+.005-.24*fwd**1.5; h=b.ray_cast(V((x,.6 if math.cos(a)>=-.15 else -.6,zz)),V((0,-1 if math.cos(a)>=-.15 else 1,0)))
        if h[0] is None: continue
        p=h[0]+h[1]*.018; q=h[1].to_track_quat('Z','Y')@Q((0,0,1),r.random()*6); vs=[];fs=[]
        for k in range(6): c=k*math.tau/6; o=len(vs); vs+=[p+q@V(v) for v in((0,0,0),(.020*math.cos(c-.42),.020*math.sin(c-.42),.008),(.030*math.cos(c),.030*math.sin(c),.004),(.020*math.cos(c+.42),.020*math.sin(c+.42),.008))]; fs.append((o,o+1,o+2,o+3))
        mesh('leif',vs,fs,ms[i%len(ms)],e)
    ch.child(e,'Spine2')
def crowd():
    friends()
    for m in CROWD:
        if m.key_=='F1': shades(m.ch,(.95,.75,.05),(.02,.02,.10)); garland(m.ch,[(.95,.08,.35),(1,.75,.05),(.95,.95,.95)])
        if m.key_=='F2': partyhat(m.ch,(.05,.45,.95),(1,.85,.05))
        if m.key_=='F3': shades(m.ch,(.9,.05,.45),(.25,.02,.30)); garland(m.ch,[(.10,.75,.25),(1,.90,.1)])
        if m.key_=='F4': shades(m.ch,(.05,.85,.9),(.02,.02,.03)); garland(m.ch,[(1,.45,.05),(.95,.95,.95),(.1,.6,1)])
def cup(name='cup'):
    e=empty(name,L); lathe('cp',[(0,-.055),(.029,-.055),(.030,-.052),(.041,.055),(.043,.057),(.041,.059),(.039,.055),(.029,-.045),(0,-.045)],MT['cup'],e,28); lathe('cpw',[(0,.040),(.038,.040)],mat('drink',(.75,.35,.03),.1),e,20); MOV.append(e); return e
def slacks():
    """his empty trousers, limp, hanging out of the sunroof"""
    e=empty('SLACKS',L); m=mat('slk',(.012,.012,.015),.75); k=N(m); k.bump(k.noise(9,4),.6,.02); MOV.append(e)
    for s in(-1,1):
        vs=[];n=26;q=18
        for j in range(n):
            u=j/(n-1); z=.10-u*1.02; w=.105-.035*u; f=.040+.012*math.sin(u*9+s); cx=s*(.075+.05*u)+.02*math.sin(u*7+s*2); cy=.03*math.sin(u*5+s)
            for i in range(q): a=i*math.tau/q; r=1+.14*math.sin(a*3+u*17+s); vs.append((cx+w*r*math.cos(a),cy+f*r*math.sin(a),z+.012*math.sin(a*2+u*11)))
        mesh('leg',vs,[(j*q+i,(j+1)*q+i,(j+1)*q+(i+1)%q,j*q+(i+1)%q) for j in range(n-1) for i in range(q)],m,e).modifiers.new('s','SUBSURF').render_levels=1
    vs=[]
    for j,(z,w,f) in enumerate(((.02,.20,.075),(.10,.205,.10),(.17,.20,.11),(.185,.205,.115))):
        for i in range(28): a=i*math.tau/28; r=1+.07*math.sin(a*5+j); vs.append((w*r*math.cos(a),f*r*math.sin(a),z+.02*math.sin(a*3)))
    mesh('wst',vs,[(j*28+i,j*28+(i+1)%28,(j+1)*28+(i+1)%28,(j+1)*28+i) for j in range(3) for i in range(28)],m,e); mesh('blt',[v if i>=28*2 else v for i,v in enumerate([(x*1.015,y*1.03,z) for x,y,z in vs[56:112]])],[(i,(i+1)%28,28+(i+1)%28,28+i) for i in range(28)],mat('belt',(.05,.022,.010),.35),e); return e
def place(o,y0): o.location=(0,y0,0); return o
# ------------------------------------------------------------------ the shots
@shot
def s01():
    m=groomer(); bow(m.ch); ch_glass(GSHUT); lb=bridge('low',W); y1=16+SP*D; lb.location=(0,y1,0)
    def p(t):
        drive(SP*t,t); act(m,t); k=sm(1.25,1.62,t)
        a=fr(t,(0,1),(1.3,1),(1.7,0)); bodyl(m,ch=(4-8*k,8*wob(t,2,.8),6*wob(t,5,.7)),t=t); hang(m,t)
        for sd,s in(('R',1),('L',-1)):
            w=math.sin(t*15+s*1.2)*.13; A=V((s*(.40+w*.8),.42,2.52+.05*math.sin(t*15))); B=V((s*.13,.06,2.42)); P=A.lerp(B,1-a); hand(m,sd,lw(P),(s*.25*a+(-s*.6)*(1-a),.1*a-.35*(1-a),1*a+.55*(1-a)),(-s*.1*a-s*.5*(1-a),1*a-.1*(1-a),-.6*(1-a)),(s*1,-.4,-.3+.9*(1-a)),curl=8+22*(1-a))
        look(m,lw((.35*a,6,2.25-.2*a)),extra=(0,5*wob(t,7,1.1)*a,3*wob(t,8,1.0))); scream(m,1,t)
        th=lerp(R(78),R(-68),k); r_=lerp(2.45,2.75,k); cam((.0+r_*math.cos(th)*lerp(.55,.30,k),.1+r_*math.sin(th)*1.02,lerp(2.42,2.95,k)-.10*t),(0,lerp(.1,9,sm(.4,1,k)),lerp(2.13,1.80,sm(.4,1,k))),lerp(38,50,k),t=t,shake=1.6)
    return p
@shot
def s02():
    m=groomer(); bow(m.ch); c=CUE['shut']
    def p(t):
        drive(SP*t+30,t); act(m,t); h=t-c; g=sm(-.10,.22,h); ch_glass(lerp(GOPEN,GSHUT,g)-(.03*math.exp(-h*9)*math.sin(h*38) if h>.22 else 0)); hit=math.exp(-max(0,h-.2)*5) if h>.2 else 0; pain=sm(.15,.32,h)
        joy=1-pain; bodyl(m,hip=(0,0,.02*joy*abs(math.sin(t*7))),ch=(lerp(-10,16,pain)+18*hit,8*joy*math.sin(t*2.4),7*joy*math.sin(t*3.5)),t=t); hang(m,t,.35+.9*pain)
        for sd,s in(('R',1),('L',-1)):
            A=V((s*(.52+.06*math.sin(t*3.5+s)),.10,2.66+.05*math.sin(t*7+s))); B=V((s*.31,.02-.02*math.sin(t*21)*pain,1.715)); P=A.lerp(B,sm(.28,.55,h)); q=sm(.28,.55,h); hand(m,sd,lw(P),V((s*.35,.05,1)).lerp(V((-s*.25,.75,-.15)),q),V((-s*.15,1,.1)).lerp(V((0,-.10,-1)),q),(s*1,-.6,-.1),curl=(6,10,14,20) if q<.5 else 4)
        look(m,lw(V((-.3*math.sin(t*1.3),5,2.9)).lerp(V((0,.55,1.75)),sm(.24,.5,h)*(1-sm(1.0,1.35,h))).lerp(V((-.4,3.0,2.35)),sm(1.0,1.35,h)))); 
        if h<.2: face(m,MouthSmile=.9,JawOpen=.38+.12*math.sin(t*6),CheekSquint=.6,EyeSquint=.3,BrowOuterUp=.5,EyeBlink=blinkv(t,.9,2.3))
        else: face(m,EyeWide=.9*sm(.9,1.2,h),EyeSquint=.8*(1-sm(.6,1,h)),EyeBlink=.75*(1-sm(.45,.8,h)),JawOpen=.35+.25*hit,MouthStretch=.7*(1-sm(.9,1.4,h)),BrowInnerUp=.8,BrowDown=.5*(1-sm(.6,1,h)),NoseSneer=.4*(1-sm(.6,1,h)))
        z=sm(-.25,.10,h)*(1-sm(.62,1.0,h)); e=sm(.62,1.0,h); a=V((-.95-.12*t,2.75-.06*t,2.38)); b=V((-.42,1.02,1.93)); d=V((-.30,1.75,2.28)); q0=V((0,.1,2.12)); q1=V((0,.06,1.68)); q2=V((0,.12,2.12)); cam(a.lerp(b,z).lerp(d,e*(1-0)) if e>0 else a.lerp(b,z),q0.lerp(q1,z).lerp(q2,e) if e>0 else q0.lerp(q1,z),lerp(lerp(40,40,z),34,e),t=t,shake=1+5*hit,roll=2.5*hit)
    return p
@shot
def s03():
    global CUT; CUT=True; m=groomer(n=7000); bow(m.ch); crowd(); cutaway(); ch_glass(GSHUT)
    def p(t):
        drive(SP*t+10,t); act(m,t); bodyl(m,ch=(16+5*math.sin(t*12),10*wob(t,2,.9),5*wob(t,4,.8)),t=t); hang(m,t,.72,2.1)
        for sd,s,ph in(('R',1,0),('L',-1,3.14)):
            u=.5+.5*math.sin(t*12.5+ph); hand(m,sd,lw((s*.36,.42,1.72+.30*u**1.5)),(0,1,-.25+.5*u),(-s*1,0,-.1),(s*1,-.2,.5),curl=(70,75,78,80),thumb=(40,-20,30))
        look(m,lw((-.6,3,1.75+.3*math.sin(t*3))),extra=(0,8*wob(t,6,.9),0)); scream(m,1,t)
        for f in CROWD: act(f,t); seat_dance(f,t); look(f,lw((.0,.15,.95)) if (t>CUE['dance']-.6 and f.key_ in('F1','F2')) else f.w(V((.6*math.sin(t*2+f.off),2,1.1))),extra=(6*math.sin(t*12.57),0,8*math.sin(t*6.28+f.off)))
        k=sm(.0,D,t); z=sm(CUE['dance']-.35,CUE['dance']+.05,t); a=V((-4.35+.25*k,.10,1.72)); b=V((-3.1,.18,1.10)); cam(a.lerp(b,z),V((0,.06,1.42)).lerp(V((.2,.10,.98)),z),lerp(39,41,z),t=t,shake=1.2)
    return p
@shot
def s04():
    m=groomer(); bow(m.ch); ch_glass(GSHUT); c=CUE['smack']; g,P_=gantry(W,2.215); fy=.315; g.location=(1.85,fy+SP*c,0); MOV.append(P_); P_.rotation_mode='XYZ'
    def p(t):
        drive(SP*t,t); h=t-c; rel=SP*(c-t); d=g['d']   # bar position relative to its rest under the gantry
        if h<=0: a=0
        elif h<.055: a=math.asin(min(.9,(SP*h)/d))
        else: a0=math.asin(SP*.055/d); w=2.1; a=a0*math.exp(-.35*(h-.055))*math.cos(w*(h-.055))+.62*math.exp(-.5*(h-.055))*math.sin(w*(h-.055))
        P_.rotation_euler=(a,0,.10*math.sin(9*h)*math.exp(-h) if h>0 else 0,)
        act(m,t); k=sm(-.02,.07,h)*math.exp(-max(0,h-.10)*2.2) if h>-.02 else 0; brace=sm(-.45,-.08,h)*(1-sm(.0,.1,h)); bodyl(m,ch=(4-6*brace-46*k,6*wob(t,2,.8)+12*k*0,8*k),t=t); hang(m,t,.8+k)
        q=sm(.38,.72,h); hd=m.pos_head() if 0 else None
        nose=lw((0,.40,2.23))
        for sd,s in(('R',1),('L',-1)):
            A=V((s*.42,.40,2.02+.1*wob(t,s+4,1.2))); Up=V((s*.34,.30,2.50)); Fl=V((s*.62,.10-.2*k,2.30)); F_=V((s*.085,.345,2.13)); P=A.lerp(Up,brace).lerp(Fl,k).lerp(F_,q); 
            hand(m,sd,lw(P),V((s*.2,.6,.6)).lerp(V((-s*.35,-.10,1)),q),V((-s*.2,1,-.2)).lerp(V((-s*.35,-1,0)),q),(s*1,-.1,-.5),curl=(10 if q<.5 else 24))
        look(m,lw((0,6,2.35)) if h<0 else lw((.15*math.sin(t*2),3.2,2.35)),extra=(-38*k+6*q,9*k,10*k*math.sin(h*9)))
        if h<0: face(m,JawOpen=.35*brace+.1,EyeWide=.9*brace,BrowInnerUp=.8*brace+.2,MouthStretch=.5*brace)
        else: u=sm(1.1,1.5,h); face(m,EyeBlink=max(.95*(1-sm(.5,.9,h)),blinkv(h,1.9)),EyeSquint=.6*(1-u),BrowDown=.7*(1-u),BrowInnerUp=.9*u,NoseSneer=.6*(1-u),JawOpen=.30*(1-u)+.14*u,MouthStretch=.5*(1-u),EyeWide=.7*u)
        w=sm(.10,.42,h); th=lerp(R(-74),R(72),w); r_=lerp(2.2,2.15,w); im=math.exp(-abs(h)*9) if h>-.02 else 0; cam((lerp(-.10,.20,w)+r_*math.cos(th)*lerp(.35,.75,w),.05+r_*math.sin(th),lerp(2.72,2.42,w)),(0,lerp(6 if w<.5 else 6,.15,sm(0,.5,w)),lerp(2.20,2.18,w)),lerp(46,36,w)-3*sm(1.2,3,h),t=t,shake=1.3+9*im,roll=5*im)
    return p
def lie(m,t,k,hip=(0,0,0)):
    """k=1: thrown back flat over the glass"""
    bodyl(m,hip=(0,-.02*k,.03*k),pel=(-26*k,0,0),ch=(-56*k,0,0),t=t); hang(m,t,.4,1.2)
    if k>0:
        for sd in 'RL': m.g.set(f'{sd} Thigh',eul(-(10-26*k),0,4 if sd=='R' else -4)@Q())
@shot
def s05():
    m=groomer(); bow(m.ch); ch_glass(GSHUT); b=bridge('high',W); c=CUE['flat']; b.location=(0,-1.2+SP*(D+.02),0)
    def p(t):
        drive(SP*t,t); act(m,t); k=sm(c-.10,c+.24,t); a=sm(.15,.4,t)*(1-sm(c-.15,c,t)); lie(m,t,k); 
        if k<.05: bodyl(m,ch=(2-10*a,0,0),t=t); hang(m,t)
        for sd,s in(('R',1),('L',-1)):
            A=V((s*.40,.30,1.98)); U=V((s*.52,.25,2.62)); X=V((s*.66,-.52,1.675)); P=A.lerp(U,a).lerp(X,k); hand(m,sd,lw(P),V((s*.4,.4,.8)).lerp(V((s*1,-.12,0)),k),V((-s*.2,1,0)).lerp(V((0,0,-1)),k),(s*.6,-.3,-.4+.6*k),curl=8,spread=1)
        look(m,lw((0,9,1.95+3*k)),k=1-.6*k,extra=(-14*k,0,0)); scream(m,.9,t)
        cam((.30,-3.35,lerp(2.75,2.42,sm(0,D,t))),(.02,4,1.98-.12*k),46,t=t,shake=1.5+2*k)
    return p
@shot
def s06():
    m=groomer(); bow(m.ch); ch_glass(GSHUT); b=bridge('high',W); v=4.9/D; b.location=(0,.95,0); sc_=None; ty=.55*D; FLOW.parent=None if 0 else FLOW.parent; fl0=[None]; MOV.append(FLOW); bpy.context.view_layer.update(); LOC=FLOW.location.copy()
    if SUN: pass
    l=bpy.data.lights.new('bnc','AREA'); l.energy=85; l.size=1.0; l.color=(1,.93,.82); q=bpy.data.lights.new('rim','AREA'); q.energy=60; q.size=.8; q.color=(.75,.88,1); o=link(bpy.data.objects.new('rim',q),L); o.location=(1.5,-1.3,1.95); o.rotation_euler=(V((0,-.3,1.9))-V(o.location)).to_track_quat('-Z','Y').to_euler(); o=link(bpy.data.objects.new('bnc',l),L); o.location=(-1.7,.6,1.95); o.rotation_euler=(V((0,-.4,1.8))-V(o.location)).to_track_quat('-Z','Y').to_euler()
    def p(t):
        drive(v*t,t); act(m,t); lie(m,t,1); m.g.set('Spine2',eul(-12,0,0))
        for sd,s in(('R',1),('L',-1)): hand(m,sd,lw((s*.66,-.52,1.675)),(s*1,-.12,0),(0,0,-1),(s*.6,-.3,.2),curl=6+4*math.sin(t*20+s))
        look(m,lw((-.05,-.62,2.6)),k=0,extra=(16,0,0)); m.eyes(lw((0,-.45,2.1))); face(m,EyeWide=1,BrowInnerUp=1,MouthPress=.8,CheekSquint=.2,MouthPucker=.25,NoseSneer=.15)
        k=sm(0,D,t); f=max(0,t-ty); FLOW.location=LOC+V((.25*f,.55*f*0-.0,0))+V((0,1.6*f,-3.2*f))
        cam((-1.45,-.62+.25*k,1.90),(.02,-.36+.12*k,1.88),40,t=t,shake=2.2,dof=((0,-.55,1.85),4))
    return p
@shot
def s07():
    m=groomer(); bow(m.ch); ch_glass(GSHUT); b=bridge('high',W); b.location=(0,-7,0); hide(FLOW); c=CUE['high']
    def p(t):
        drive(SP*t,t); act(m,t); k=1-sm(.0,.55,t); lie(m,t,k*.8) if k>.02 else bodyl(m,ch=(9*sm(.5,1,t)*(1-sm(c-.1,c+.4,t))-4*math.sin(t*3.2)*(1-sm(c-.2,c,t)),4*wob(t,2,.5),3*wob(t,4,.5)),t=t); 
        if k<=.02: hang(m,t,.35)
        r_=sm(c-.05,c+.45,t); q=sm(.9,1.35,t)*(1-r_)
        for sd,s in(('R',1),('L',-1)):
            X=V((s*.62,-.40,1.70)); A=V((s*.36,.44,1.70)); P=X.lerp(A,sm(.1,.6,t)); 
            if sd=='R': P=P.lerp(V((.03,.435,1.98)),q); dv=V((s*1,-.12,0)).lerp(V((0,1,0)),sm(.1,.6,t)).lerp(V((-1,.1,.35)),q); pv=V((0,0,-1)).lerp(V((-.1,-1,0)),q)
            else: dv=V((s*1,-.12,0)).lerp(V((0,1,0)),sm(.1,.6,t)); pv=V((0,0,-1))
            hand(m,sd,lw(P),dv,pv,(s*1,-.3,-.2),curl=8)
        look(m,lw(V((-.1,3,2.40)).lerp(V((.55,14,2.0)),r_)),extra=(-6*sm(.7,1.2,t)*(1-r_),0,0)); h=1-r_; face(m,MouthSmile=.55*h*sm(.8,1.4,t),JawOpen=.28*(1-sm(.6,1.2,t))+.12*h+.42*r_,EyeWide=.95*r_,BrowInnerUp=.5*h+.95*r_,EyeBlink=max(blinkv(t,.95,2.0),.55*sm(.7,1.0,t)*(1-sm(1.3,1.6,t))),MouthFrown=.3*r_,MouthStretch=.3*r_)
        z=sm(0,D,t); cam((.42-.1*z,2.45-.55*z,2.36),(0,.12,2.14+.05*z),lerp(40,33,z),t=t,shake=1.0)
    return p
@shot
def s08():
    m=groomer(n=5000); bow(m.ch); ch_glass(GSHUT); hide(FLOW); lb=bridge('low',W); s0,s1=44,6.0; l=bpy.data.lights.new('und','AREA'); l.energy=34; l.size=2.2; l.color=(1,.95,.86); o=link(bpy.data.objects.new('und',l),lb); o.location=(-.6,1.6,.5); o.rotation_euler=(R(155),0,0)
    def p(t):
        u=t/D; d=lerp(0,s0-s1,u); drive(d,t); lb.location=(0,s0,0); act(m,t); bodyl(m,ch=(0,8*wob(t,2,.9),8*wob(t,5,.8)),t=t); hang(m,t)
        for sd,s in(('R',1),('L',-1)): w=math.sin(t*14+s)*.16; hand(m,sd,lw((s*(.36+w),.25,2.60)),(s*.2+w*2,.1,1),(0,1,0),(s*1,-.3,0),curl=8)
        look(m,lw((0,9,1.9))); scream(m,1,t); by=s0-d
        cam((.80,by+1.35,1.36+.02*u),(1.80,by-6,1.42+.12*u),lerp(38,44,u),t=t,shake=.5,world=True)
    return p
def reach_down(m,t,k):
    """one arm down beside him through the opening, the other braced on the roof"""
    hand(m,'R',lw((.42,.40,1.695)),(.1,1,0),(0,0,-1),(1,-.2,.3),curl=8)
def clear(m,*sds):
    pass
class Belt:
    """trouser waistband jammed in the sunroof, with a belt whose two ends can be pulled apart"""
    def __init__(b,m):
        t=m.twin.ch.mesh.data.vertices; P=[(v.co.x,v.co.y) for v in t if .80<v.co.z<1.0]; b.ax=max(abs(x) for x,y in P)+.012; ys=[y for x,y in P]; b.y0=min(ys)+GR[1]-.010; b.y1=max(ys)+GR[1]+.012; b.cy=(b.y0+b.y1)/2; b.ry=(b.y1-b.y0)/2; n=48
        e=empty('BAND',L); b.e=e; MOV.append(e); cl=mat('slk2',(.012,.012,.015),.75); vs=[]
        for z,k in((1.50,.97),(1.585,1.0),(1.660,1.0),(1.668,.985),(1.655,.955)):
            for i in range(n): a=i*math.tau/n; r=k*(1+.010*math.sin(a*9)*(z<1.6)); vs.append((b.ax*r*math.cos(a),b.cy+b.ry*r*math.sin(a),z))
        mesh('bnd',vs,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(4) for i in range(n)],cl,e)
        lm=mat('beltl',(.085,.030,.012),.32,0,Coat_Weight=.5); vs=[]; aa=[math.radians(x) for x in np.linspace(140,400,40)]
        for z,k in((1.622,1.0),(1.622,1.045),(1.656,1.045),(1.656,1.0)):
            for a in aa: vs.append((b.ax*k*math.cos(a),b.cy+b.ry*k*math.sin(a),z))
        mesh('bltb',vs,[(j*40+i,j*40+i+1,((j+1)%4)*40+i+1,((j+1)%4)*40+i) for j in range(4) for i in range(39)],lm,e)
        b.N=13; b.seg={}; b.Lg=.0265
        for sd,sg in(('R',1),('L',-1)):
            b.seg[sd]=[]
            for i in range(b.N):
                q=empty('st'+sd,L); q.rotation_mode='QUATERNION'; box('sg',lm,(-.002,-.0035,-.017),(b.Lg+.005,.0035,.017),q,0); MOV.append(q); b.seg[sd].append(q)
        bk=empty('bkl',b.seg['L'][-1]); gd=MT.get('gold') or mat('goldb',(.95,.66,.22),.2,1); bk.location=(b.Lg,.007,0)
        for lo,hi in(((-.026,-.004,.016),(.026,.004,.023)),((-.026,-.004,-.023),(.026,.004,-.016)),((-.026,-.004,-.023),(-.019,.004,.023)),((.019,-.004,-.023),(.026,.004,.023))): box('bk',gd,lo,hi,bk,.002)
        for o in bk.children: o.location.y+=0
    def anchor(b,sg): a=math.radians(40 if sg>0 else 140); return V((b.ax*1.045*math.cos(a),b.cy+b.ry*1.045*math.sin(a),1.639))
    def pose(b,sd,fist,k,drop):
        """k 0 buckled .. 1 pulled out to the fist; drop 1 = let go, lying over the sunroof frame"""
        sg=1 if sd=='R' else -1; n=b.N; A=b.anchor(sg); pts=[]
        for i in range(n+1):
            u=i/n; a=math.radians((40+50*u) if sg>0 else (140-50*u)); C=V((b.ax*1.05*math.cos(a),b.cy+b.ry*1.05*math.sin(a),1.639))
            ln=n*b.Lg; d=V(fist)-A; dl=d.length; O_=A+d.normalized()*min(ln*u,dl)+V((0,0,-.02*math.sin(math.pi*min(1,ln*u/max(dl,.01))))); ov=max(0,ln*u-dl); O_+=V((sg*.45*ov,.25*ov,-.85*ov))
            Dn=A+V((sg*(.02+.30*u),.05*u,.030*math.sin(math.pi*min(1,u*1.3))+.012)); pts.append(C.lerp(O_,k).lerp(Dn,drop))
        for i,q in enumerate(b.seg[sd]):
            x=(pts[i+1]-pts[i]).normalized(); y=V((x.y,-x.x,0)) if abs(x.z)<.98 else V((0,1,0)); y=-y if y.y<0 else y; y.normalize(); q.location=pts[i]; q.rotation_quaternion=M((x,y,x.cross(y))).transposed().to_quaternion()
def strain(m,t,a): face(m,MouthLowerDown=.9*a,MouthUpperUp=.8*a,EyeSquint=.8*a,EyeBlink=.45*a*(.7+.3*math.sin(t*5)),BrowDown=.95*a,NoseSneer=.8*a,MouthStretch=.8*a,JawOpen=.10+.08*math.sin(t*19)*a,CheekSquint=.8*a,MouthPress=.2*a)
def frame_hands(m,t,sh=0,dz=0):
    for sd,s in(('R',1),('L',-1)): hand(m,sd,lw((s*.40+sh*.004*math.sin(t*95+s),.315+sh*.003*math.sin(t*83),1.700)),(-s*.12,1,-.05),(0,0,-1),(s*1,-.75,.25),curl=5,thumb=(-10,-30,4))
@shot
def s09():
    global CUT; CUT=True; m=groomer(n=5000); bow(m.ch); hide(FLOW); crowd(); cutaway(); ch_glass(GSHUT); c=CUE['drink']; C=cup(); C.rotation_mode='XYZ'; F=next(x for x in CROWD if x.key_=='F1')
    HC=V((-.285,.40,1.395)); A=V((-.02,.67,1.00)); ga,gb=[{} for _ in range(2)]
    def p(t):
        drive(SP*t+20,t); act(m,t); k=sm(.15,.75,t); bodyl(m,hip=(0,0,-.0),ch=(10,6,-12*k),t=t); hang(m,t,.6*(1-.65*sm(c-1.5,c-.8,t))); reach_down(m,t,k)
        wv=1-sm(c-.95,c-.45,t); H=V((-.285,.315+wv*math.sin(t*15)*.045,lerp(1.75,1.345,k))); nod=.018*math.exp(-max(0,t-c-.05)*3)*math.sin(max(0,t-c-.05)*16)
        u=mj(max(0,min(1,(t-(c-1.10))/1.05))); cp=A.lerp(HC,u)+V((-.06*math.sin(math.pi*u),0,.02*math.sin(math.pi*u)))+V((0,0,-nod if t>c else 0)); tp=.035*sm(c+.30,c+.55,t)*math.sin((t-c)*7); cp=cp+V((0,tp*.3,.25*tp)); C.location=cp; C.rotation_euler=(R(5*math.sin(t*5)*(1-u)),0,0)
        # his open hand waits, then closes round the cup while she is still holding it
        op=m.pose_hand('L',lw(H),V((0,.42,-1)),V((.25,1,.25)),elbow=V((-1,-.5,.4)),curl=(8+16*wv*(.5+.5*math.sin(t*15)),)*4,thumb=(20,-10,8)); q=sm(c-.42,c+.02,t)
        if q>0:
            pr=m.prev.get('L'); gs=m.gripstate('L',V((0,0,1)),.038,lw(cp+V((0,0,.018))),V((.25,1,0)),tag='cup',elbow=V((-1,-.5,.4))); m.trans('L',op,gs,q,open_=.35*(1-q),elbow=V((-1,-.5,.4)))
        look(m,lw((-.6,2.5,2.1)),extra=(-4,0,-8)); r_=sm(c+.25,c+.6,t); face(m,JawOpen=.5*(1-r_)+.08*r_,MouthStretch=.5*(1-r_),EyeWide=.8*(1-r_),BrowInnerUp=.9,EyeSquint=.5*r_,MouthPress=.6*r_)
        ln=sm(c-1.5,c-.35,t)*(1-.8*sm(c+.30,c+1.0,t))   # she turns to him and leans in
        for f in CROWD:
            if f is F: f.ch.arm.location=V((.44-.26*ln,.95-.13*ln,.22))
            act(f,t); seat_dance(f,t)
            if f is F:
                for b_ in('Spine','Spine1'): f.g.set(b_,eul(17*ln,-13*ln,0)@Q().slerp(f.g.q[b_],1-.6*ln))
                for sd_,x_ in(('R',.066),('L',-.066)): f.leg(sd_,f.w(V((x_,.52-.18*ln,.105))),f.M.to_3x3()@V((x_*.5,.4,1)))
                el=V((-.45,.25,-1)); fr_=lw(cp+V((0,.0,-.034))); 
                if t<c+.62:
                    gs=f.gripstate('L',V((0,0,1)),.0345,fr_ if t<c+.10 else lw(HC+V((0,0,-.034))),V((-.35,-1,0)),tag='c',elbow=el); q=sm(c+.08,c+.60,t); wv_=V((-.02,.56,1.17)); op=f.pose_hand('L',lw(wv_),V((-.2,0,1)),V((-1,-.3,.1)),elbow=V((-.2,.6,-1)),curl=(10,12,14,18)); f.trans('L',gs,op,q,open_=.6,arc=(0,.10,-.05),elbow=el)
                else: hand(f,'L',lw((-.02,.56+.05*math.sin(t*12),1.17+.02*math.sin(t*6))),(-.2,.25*math.sin(t*12),1),(-1,-.3,.1),(-.2,.6,-1),curl=(10,12,14,18))
                look(f,lw(V((-.6,.1,1.2)).lerp(V((-.25,.2,1.55)),ln)))
            else: look(f,lw((0,.2,1.2)),extra=(6*math.sin(t*12.57),0,8*math.sin(t*6.28+f.off)))
        if os.environ.get('GERR') and t>c-1.6: print('GRIP',round(t-c,2),'groom',m.log[-1][2:] if m.log else '',round(m.g.last['err']*1000),'girl',F.log[-1][2:] if F.log else '')
        z=sm(c-1.9,c-1.2,t); cam(V((-3.35,.35,1.62)).lerp(V((-2.05,.50,1.34)),z),V((0,.28,1.42)).lerp(V((-.1,.44,1.20)),z),lerp(40,38,z),t=t,shake=1)
    return p
@shot
def s10():
    m=groomer(True); bow(m.ch); hide(FLOW); ch_glass(GSHUT); c=CUE['inch']; q=CUE['pants']; BT=Belt(m)
    def p(t):
        drive(SP*t,t); act(m,t); a=sm(.6,1.4,t); u=sm(c-.15,c+.25,t); tr=a*(1-.4*u); bodyl(m,hip=(0,0,-.035*a*(1-u)+.115*u+.004*tr*math.sin(t*88)),ch=(13*a-6*u+1.2*tr*math.sin(t*76),1.5*tr*math.sin(t*61),1.6*tr*math.sin(t*69)),t=t); hang(m,t,.5+.5*a,2.3); frame_hands(m,t,tr)
        for sd in 'RL': m.g.set(f'{sd} Clavicle',eul(0,0,(-1 if sd=='R' else 1)*(10*a)))
        w=sm(q-.15,q+.35,t); look(m,lw(V((0,5,1.95)).lerp(V((0,.7,1.75)),w)),extra=(4*a,0,2*tr*math.sin(t*70))); strain(m,t,a*(1-w))
        if w>.5: face(m,EyeWide=.8*w,BrowInnerUp=w,JawOpen=.25*w,MouthFrown=.4*w)
        BT.pose('R',(0,0,0),0,0); BT.pose('L',(0,0,0),0,0)
        z=sm(q-.45,q-.05,t); y=sm(q+.75,q+1.05,t)*0; g=t/D; cam(V((-.40+.1*g,2.55-.35*g,2.38)).lerp(V((-.26,1.16,1.95)),z),V((0,.12,2.03)).lerp(V((0,.14,1.70)),z),lerp(41,38,z),t=t,shake=1+1.5*a*(1-z))
    return p
@shot
def s11():
    m=groomer(True); bow(m.ch); hide(FLOW); ch_glass(GSHUT); a,b=CUE['slide'],CUE['hold']; BT=Belt(m); rp=1.22
    def p(t):
        drive(SP*t,t); act(m,t); u=sm(a-.2,a+.9,t); f=sm(b-.5,b+.05,t); slip=((t-b)*1.5)%1 if t>b else 0; sl=max(0,slip*slip) if t>b else 0
        r_=sm(rp-.05,rp+.16,t); rel=sm(a-.38,a+.02,t); tug=(1-r_)*max(0,math.sin(t*10.5))**2; ant=sm(rp-.30,rp-.06,t)*(1-r_)
        bodyl(m,hip=(0,-.055*(1-rel)+.02*f,.115+.02*tug+.13*u-.02*f),pel=(6*f,0,0),ch=(9*(1-rel)-3*ant+8+44*f,8*math.sin(t*9)*u*(1-f)+3*math.sin(t*10.5)*(1-rel),7*math.sin(t*8)*u*(1-f)),t=t); hang(m,t,.9,2.2)
        for sd,s in(('R',1),('L',-1)):
            K0=V((s*.052,b_y+.012,1.668+.022*tug)); K1=V((s*.335,b_y+.13,1.86)); K=K0.lerp(K1,r_)+V((0,0,.05*math.sin(math.pi*r_)))           # where the fist closes on the strap
            dv=V((-s*.80,-.42,-.42)).lerp(V((-s*.20,.35,.85)),r_).normalized(); pv=V((s*.05,-.62,-.78)).lerp(V((-s*.95,-.1,-.1)),r_); pv=(pv-dv*pv.dot(dv)).normalized(); W0=K-dv*.086-pv*.030
            O_=V((s*.40,.315,1.70)); T_=V((s*.24,.98-.24*sl*(1 if s>0 else .8)+.10*sm(b,b+.4,t),1.672)); P=W0.lerp(O_,rel)+V((0,.03,.07))*math.sin(math.pi*rel); P=P.lerp(T_,f); h1=V((0,1,-.04)); h2=V((0,0,-1)); cu=lerp(lerp(58,74,r_),6+10*sl,sm(.15,.7,rel))
            hand(m,sd,lw(P),dv.lerp(h1,rel) if (dv.lerp(h1,rel)).length>.1 else h1,pv.lerp(h2,rel),(s*1,-.35,.10),curl=(cu*.85,cu,cu,cu),thumb=(lerp(34,20,rel),-16,lerp(26,8,rel)))
            BT.pose(sd,K,r_,sm(a-.36,a-.05,t))
        look(m,lw(V((0,.52,1.66)).lerp(V((0,2.4,1.9)),sm(a-.35,a+.1,t)).lerp(V((.3*math.sin(t*4),1.2,1.62)),f*.8)),k=.85); g=sm(a-.1,a+.2,t)*(1-f); face(m,JawOpen=.12+.2*r_*(1-rel)+.25*g+.25*f,EyeWide=.6*g+.7*f,BrowDown=.7*(1-g)*(1-f),BrowInnerUp=.6*g+.9*f,MouthStretch=.5*f+.3*(1-g),MouthSmile=.35*g,EyeSquint=.4*(1-g)*(1-f))
        z=sm(b-.45,b-.05,t); w=sm(a-.35,a+.45,t); cam(V((-.58,1.72,2.20)).lerp(V((-.66,2.15,2.30)),w).lerp(V((.62,2.75,2.72)),z),V((0,.16,1.90)).lerp(V((0,.14,2.05)),w).lerp(V((0,.55,1.78)),z),lerp(38,40,z),t=t,shake=1.3)
    b_y=BT.y1+.012
    return p
BAR=2.14
@shot
def s12():
    m=groomer(True,5000); bow(m.ch); hide(FLOW); ch_glass(GSHUT); g,P_=gantry(W,BAR); y=20+SP*D; g.location=(1.85,y,0); lb=bridge('low',W); lb.location=(0,y+48,0)
    def p(t):
        drive(SP*t,t); act(m,t); bodyl(m,hip=(0,0,.225),ch=(6,0,0),t=t); hang(m,t)
        for sd,s in(('R',1),('L',-1)): hand(m,sd,lw((s*.42,.55,1.80)),(0,1,.3),(0,0,-1),(s*1,-.4,0),curl=12)
        look(m,lw((0,12,2.1))); face(m); k=t/D; cam((-.40,-.66+.2*k,2.62-.03*k),(.02,14,1.72),lerp(46,33,k*k),t=t,shake=1.2)
    return p
@shot
def s13():
    m=groomer(True); bow(m.ch); hide(FLOW); ch_glass(GSHUT)
    def p(t):
        drive(SP*t+20,t); act(m,t); bodyl(m,hip=(0,0,.225),ch=(4,0,0),t=t); hang(m,t)
        for sd,s in(('R',1),('L',-1)): hand(m,sd,lw((s*.42,.55,1.80)),(0,1,.3),(0,0,-1),(s*1,-.4,0),curl=12)
        look(m,lw((0,9,2.35))); k=sm(.2,.55,t); face(m,EyeWide=.5+.5*k,BrowInnerUp=.9-.5*k,BrowDown=.7*k,JawOpen=.16*(1-k)+.03,MouthPress=.7*k); q=t/D; cam((.10,1.02-.14*q,2.485),(.0,.20,2.475),25,t=t,shake=.8,dof=((0,.30,2.47),2.8))
    return p
def bargrip(m,by,bz,w=.27,el=(0,-.4,-1)):
    for sd,s in(('R',1),('L',-1)): m.grip(sd,V((-s,0,0)),.048,lw((s*w,by,bz)),V((0,1,.25)),elbow=V((s*.9+el[0],el[1],el[2])),label='bar')
@shot
def s14():
    m=groomer(True); bow(m.ch); hide(FLOW); ch_glass(GSHUT); g,P_=gantry(W,BAR); BT=Belt(m); lb=bridge('low',W); c=CUE['grab']; T0=c; v1=6.0; gy=.52
    dist=lambda t:(v1*t if t<c else v1*c+.10*(1-math.exp(-(t-c)*4)))
    g.location=(1.85,gy+v1*c,0); lb.location=(0,gy+v1*c+13,0)
    def p(t):
        d=dist(t); drive(d,t); BT.pose('R',(0,0,0),0,1); BT.pose('L',(0,0,0),0,1); by=gy+v1*c-d; act(m,t); k=sm(c-.42,c-.03,t); bodyl(m,hip=(0,0,.225),ch=(4+8*k-14*sm(c,c+.3,t),0,0),t=t); hang(m,t,.7)
        if t>=c-.015: bargrip(m,by,BAR)
        else:
            for sd,s in(('R',1),('L',-1)): hand(m,sd,lw(V((s*.42,.50,1.80)).lerp(V((s*.27,.40,BAR+.02)),k)),V((0,1,.2)).lerp(V((0,.55,1)),k),V((0,0,-1)).lerp(V((0,1,-.3)),k),(s*.9,-.4,-.8),curl=12+10*k)
        look(m,lw((0,max(1.2,by),BAR+.05))); h=t-c; im=math.exp(-abs(h)*8) if h>0 else 0
        if h<0: face(m,EyeWide=.9,BrowInnerUp=.7,MouthPress=.6*k,JawOpen=.12*(1-k))
        else: strain(m,t,1)
        z=sm(c-.10,c+.18,t); cam(V((-2.7,1.55,2.86)).lerp(V((-1.55,1.85,2.42)),z),V((0,.42,2.10)).lerp(V((0,.30,2.10)),z),lerp(40,38,z),t=t,shake=1+7*im,roll=3*im)
    return p
def hold_on(m,by,bz,lean,sh,t,w=.25,feet=None,bend=(0,0)):
    """hands locked on the bar, shoulders at sh, whole body leaning back by `lean` degrees; feet pulled to a point or free"""
    g=m.g; g.hip=V((0,0,0)); g.c={}; g.set('Pelvis',eul(-lean*.80,0,0))
    for n,k in(('Spine',.06),('Spine1',.07),('Spine2',.07)): g.set(n,eul(-lean*k,0,2*wob(t,3,.6)))
    c=m.w((g.pos('L UpperArm')+g.pos('R UpperArm'))/2); g.hip=m.R@(lw(sh)-c); g.c={}
    th=R(lean); up=V((0,math.cos(th),math.sin(th)))
    for i,(sd,s) in enumerate((('R',1),('L',-1))):
        if feet is not None: m.leg(sd,lw(V(feet)+V((s*.075,0,0))),V((s*.12,math.cos(th*.6),math.sin(th*.6))),foot=eul(-lean*.5+30))
        else: g.set(f'{sd} Thigh',eul(-bend[i][0],0,s*3)); g.set(f'{sd} Calf',eul(bend[i][1])); g.set(f'{sd} Foot',eul(26))
    pm=up+V((0,-math.sin(th),math.cos(th)))*.25
    for sd,s in(('R',1),('L',-1)): m.grip(sd,V((-s,0,0)),.048,lw((s*w,by,bz)),pm,elbow=V((s*1.0,-.15*math.cos(th),-.5+.45*math.sin(th))),label='bar')
    if os.environ.get('GERR'): print('GRIP bar',round(t,2),[x[3] for x in m.log[-2:]],'lean',round(lean),'by',round(by,2))
@shot
def s15():
    m=groomer(True); bow(m.ch); hide(FLOW); ch_glass(GSHUT); g,P_=gantry(W,BAR); MOV.append(P_); S_=slacks(); BT=Belt(m); q=CUE['pants']; g.location=(1.85,.42,0)
    drift=lambda t: fr(t,(0,0),(.75,.10),(1.5,.46),(2.2,.95),(2.9,1.42),(q-.04,2.16)) if t<q-.04 else 2.16+1.2*(t-q+.04)+9.5*max(0,t-q)**1.35
    H0=V((0,.12,1.70)); TL=.56
    def p(t):
        h=t-q; d=drift(t); drive(d,t); ten=sm(1.8,q-.1,t); sw=.075*ten if h<0 else .075*math.exp(-h*1.5)*math.cos(h*2.6); P_.rotation_euler=(sw,0,0); by=.42-d+g['d']*math.sin(sw); bz=5-g['d']*math.cos(sw); act(m,t); pop=sm(-.03,.10,h); shk=(1-pop)*sm(1.4,q-.4,t)
        lean=float(np.interp(-by,[-.45,-.36,-.20,0,.25,.45,.65,1.1,2.0],[1,7,27,49,66,73,76,78,80]))+.8*shk*math.sin(t*71); th=R(lean); ax_=V((0,-math.sin(th),math.cos(th))); B=V((0,by,bz))
        # slide out of the hole along the body line only as far as the arms force it
        S0=H0+ax_*TL; v=B-S0; al=v.dot(ax_); pr=(v-ax_*al).length; rc=.605; ex=max(0,al-math.sqrt(max(0,rc*rc-pr*pr))) if al>0 else 0; sh=S0+ax_*ex
        if h<=0:
            leg=R(lean*.52); lg=V((0,math.sin(leg),-math.cos(leg))); hp=H0+ax_*ex; ft=hp+lg*(.80)+V((0,.006*shk*math.sin(t*80),0)); hold_on(m,by,bz,lean,sh,t,feet=ft); st['x']=ex
        else:   # free: he trails out flat behind the bar, then swings down once the car has gone
            dn=sm(.42,1.0,h); ln_=80-62*dn; th=R(ln_); ax_=V((0,-math.sin(th),math.cos(th))); sh2=B-ax_*.635-V((0,0,.05*(1-dn))); w_=math.sin(h*17)*math.exp(-h*1.2); hold_on(m,by,bz,ln_,sh.lerp(sh2,sm(0,.12,h)),t,bend=((6+16*w_,14+16*max(0,-w_)),(6-16*w_,14+16*max(0,w_))))
        look(m,lw(B+V((0,.0,.12))) if h<0 else lw((-1.5,by+2.5,2.0)),extra=(0,0,0),k=.75); strain(m,t,.35+.65*sm(.8,2.4,t)) if pop<.5 else face(m,EyeWide=1,BrowInnerUp=1,JawOpen=.7,MouthFunnel=.3)
        e=sm(.02,.45,ex) if h<=0 else 1; sn=sm(0,.22,h); S_.location=(0,.13,1.30-.30*sn); S_.rotation_euler=(0,0,0); BT.e.location=(0,.030*e*(1-sn),.035*e*(1-sn)-.32*sn); BT.e.rotation_euler=(R(9*e*(1-sn)),0,0)
        for sd in 'RL': BT.pose(sd,(0,0,0),0,1)
        for sd in 'RL':
            for o in BT.seg[sd]: o.location=o.location+V((0,0,-.45*sn))
        S_.scale=(.88,.88,.95)
        z=sm(.7,2.2,t); f=sm(-.05,.45,h); im=math.exp(-abs(h)*8); cam(V((-1.75,2.15,2.62)).lerp(V((-3.05,by+1.75,2.60)),z).lerp(V((-3.6,by+1.75,2.10)),f),V((0,.10,2.05)).lerp(V((0,by+.50,1.88)),z).lerp(V((0,by+.55,1.70)),f),lerp(lerp(41,45,z),48,f),t=t,shake=1.1+2.0*shk+4*im)
    st={'x':0}; SC.append(S_); return p
@shot
def s16():
    global CUT; CUT=True; crowd(); cutaway(); ch_glass(GSHUT); S_=slacks(); F=next(x for x in CROWD if x.key_=='F1')
    def p(t):
        drive(SP*t+15,t); S_.location=(.0,.10,1.47); S_.rotation_euler=(R(9*math.sin(t*6.28)),0,R(6*math.sin(t*3.1)))
        for f in CROWD: act(f,t); seat_dance(f,t,1.0); look(f,lw((0,.1,1.05)) if f.key_ in('F1','F2') and t>.8 else f.w(V((.6*math.sin(t*2+f.off),2,1.1))),extra=(6*math.sin(t*12.57),0,8*math.sin(t*6.28+f.off)))
        k=sm(0,D,t); cam((-3.75+.75*k,.12,1.34),(.1,.08,1.06),41,t=t,shake=1)
    return p
@shot
def s17():
    m=groomer(True); bow(m.ch); hide(FLOW); hide(L); 
    for x in[m.ch.mesh,m.twin.ch.mesh]+[o for o in O if o.name.startswith(('G_hair','bow'))]+list(O['bow'].children): x.hide_render=False
    bz=2.95; g,P_=gantry(W,bz); g.location=(1.85,0,0); MOV.append(P_); lb=bridge('low',W); lb.location=(0,-9.5 if 0 else 16,0)
    def p(t):
        W.location=(0,0,0); L.location=(LX,0,0); L.rotation_euler=(0,0,0); a=.15*math.cos(t*2.1+.2)*math.exp(-t*.25); P_.rotation_euler=(a,0,0); by=g['d']*math.sin(a); bz_=5-g['d']*math.cos(a); act(m,t); ln_=4-60*a*math.sin(1)*.35; th_=R(ln_); hold_on(m,by,bz_,ln_,V((0,by,bz_))-V((0,-math.sin(th_),math.cos(th_)))*.65,t,w=.205,bend=((0,0),(0,0))); 
        for i,sd in enumerate('RL'): s=1 if sd=='R' else -1; m.g.set(f'{sd} Thigh',eul(-(16+16*math.sin(t*5+i*3.1)),0,s*3)); m.g.set(f'{sd} Calf',eul(30+16*math.sin(t*5+i*3.1-1))); m.g.set(f'{sd} Foot',eul(24))
        k=sm(.55,.95,t); look(m,lw(V((.4,-6,2.2)) if 0 else V((.5,5,1.0)).lerp(V((-.35,3.4,1.95)),k))); face(m,EyeBlink=blinkv(t,.62,1.35),BrowInnerUp=.7,MouthPress=.7*k,JawOpen=.25*(1-k),EyeSquint=.2*k,MouthFrown=.35*k)
        cam((-.42,3.55-.25*t/D,1.72),(0,0,1.92),41,t=t,shake=.7)
    return p
