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
            if sd=='R': P=P.lerp(V((.02,.36,1.98)),q); dv=V((s*1,-.12,0)).lerp(V((0,1,0)),sm(.1,.6,t)).lerp(V((-1,.1,.35)),q); pv=V((0,0,-1)).lerp(V((-.1,-1,0)),q)
            else: dv=V((s*1,-.12,0)).lerp(V((0,1,0)),sm(.1,.6,t)); pv=V((0,0,-1))
            hand(m,sd,lw(P),dv,pv,(s*1,-.3,-.2),curl=8)
        look(m,lw(V((-.1,3,2.40)).lerp(V((.55,14,2.0)),r_)),extra=(-6*sm(.7,1.2,t)*(1-r_),0,0)); h=1-r_; face(m,MouthSmile=.55*h*sm(.8,1.4,t),JawOpen=.28*(1-sm(.6,1.2,t))+.12*h+.42*r_,EyeWide=.95*r_,BrowInnerUp=.5*h+.95*r_,EyeBlink=max(blinkv(t,.95,2.0),.55*sm(.7,1.0,t)*(1-sm(1.3,1.6,t))),MouthFrown=.3*r_,MouthStretch=.3*r_)
        z=sm(0,D,t); cam((.42-.1*z,2.45-.55*z,2.36),(0,.12,2.14+.05*z),lerp(40,33,z),t=t,shake=1.0)
    return p
@shot
def s08():
    m=groomer(n=5000); bow(m.ch); ch_glass(GSHUT); hide(FLOW); lb=bridge('low',W); s0,s1=58,6.0; l=bpy.data.lights.new('und','AREA'); l.energy=34; l.size=2.2; l.color=(1,.95,.86); o=link(bpy.data.objects.new('und',l),lb); o.location=(-.6,1.6,.5); o.rotation_euler=(R(155),0,0)
    def p(t):
        u=t/D; d=lerp(0,s0-s1,u); drive(d,t); lb.location=(0,s0,0); act(m,t); bodyl(m,ch=(0,8*wob(t,2,.9),8*wob(t,5,.8)),t=t); hang(m,t)
        for sd,s in(('R',1),('L',-1)): w=math.sin(t*14+s)*.16; hand(m,sd,lw((s*(.36+w),.25,2.60)),(s*.2+w*2,.1,1),(0,1,0),(s*1,-.3,0),curl=8)
        look(m,lw((0,9,1.9))); scream(m,1,t); by=s0-d
        cam((.80,by+1.35,1.36+.02*u),(1.80,by-6,1.42+.12*u),lerp(38,44,u),t=t,shake=.5,world=True)
    return p
def reach_down(m,t,k):
    """one arm down beside him through the opening, the other braced on the roof"""
    hand(m,'R',lw((.42,.40,1.695)),(.1,1,0),(0,0,-1),(1,-.2,.3),curl=8)
@shot
def s09():
    global CUT; CUT=True; m=groomer(n=5000); bow(m.ch); hide(FLOW); crowd(); cutaway(); ch_glass(GSHUT); c=CUE['drink']; C=cup(); C.rotation_mode='XYZ'; F=next(x for x in CROWD if x.key_=='F1')
    def p(t):
        drive(SP*t+20,t); act(m,t); k=sm(.15,.75,t); bodyl(m,hip=(0,0,-.0),ch=(10,6,-12*k),t=t); hang(m,t,.6); reach_down(m,t,k)
        g=sm(c-.02,c+.10,t); wv=(1-sm(c-.55,c-.2,t))*math.sin(t*17)*.05; H=V((-.285,.30+wv,lerp(1.75,1.30,k)))
        cy=V((-.30,.385,1.135)); hold=lw((-.30,.335,1.135)); 
        if g<=0: hand(m,'L',lw(H),V((0,.35,-1)),V((.15,1,.30)),(-1,-.5,.4),curl=(8+14*math.sin(t*17),)*4)
        else: m.grip('L',V((0,0,1)),.037,hold,V((.2,1,0)),elbow=V((-1,-.5,.4)),label='cup')
        look(m,lw((-.6,2.5,2.1)),extra=(-4,0,-8)); r_=sm(c+.25,c+.6,t); face(m,JawOpen=.5*(1-r_)+.08*r_,MouthStretch=.5*(1-r_),EyeWide=.8*(1-r_),BrowInnerUp=.9,EyeSquint=.5*r_,MouthPress=.6*r_)
        A=V((.05,.95,1.02)); B=V((-.295,.335,1.135)); u=sm(c-.75,c-.05,t); cp=A.lerp(B,u)+V((0,0,.05*math.sin(math.pi*u))); C.location=cp if g<=0 else V((-.30,.335,1.135)); C.rotation_euler=(R(6*math.sin(t*5)*(1-g)),0,0)
        for f in CROWD:
            act(f,t); seat_dance(f,t)
            if f is F:
                if t<c+.12: f.grip('L',V((0,0,1)),.036,lw(cp+V((0,0,-.012))),V((-.3,-1,0)) if 0 else V((0,-1,0)),elbow=V((.4,.6,-.6)),label='c')
                else: q=sm(c+.12,c+.45,t); hand(f,'L',lw(V((-.20,.50,1.13)).lerp(V((.10,.72,1.24)),q)),V((-.8,-.3,.3)).lerp(V((-.2,0,1)),q),V((0,-1,0)).lerp(V((-1,-.2,0)),q),(.4,.6,-.6),curl=(12,65,78,80) if q>.6 else 15)
                look(f,lw((-.25,.3,1.35)))
            else: look(f,lw((0,.2,1.2)),extra=(6*math.sin(t*12.57),0,8*math.sin(t*6.28+f.off)))
        z=sm(c-1.1,c-.5,t); cam(V((-3.35,.35,1.62)).lerp(V((-1.95,.42,1.30)),z),V((0,.28,1.42)).lerp(V((-.1,.40,1.16)),z),lerp(40,38,z),t=t,shake=1)
    return p
def strain(m,t,a): face(m,MouthLowerDown=.9*a,MouthUpperUp=.8*a,EyeSquint=.8*a,EyeBlink=.45*a*(.7+.3*math.sin(t*5)),BrowDown=.95*a,NoseSneer=.8*a,MouthStretch=.8*a,JawOpen=.10+.08*math.sin(t*19)*a,CheekSquint=.8*a,MouthPress=.2*a)
def frame_hands(m,t,sh=0,dz=0):
    for sd,s in(('R',1),('L',-1)): hand(m,sd,lw((s*.40+sh*.004*math.sin(t*95+s),.315+sh*.003*math.sin(t*83),1.700)),(-s*.12,1,-.05),(0,0,-1),(s*1,-.75,.25),curl=5,thumb=(-10,-30,4))
@shot
def s10():
    m=groomer(True); bow(m.ch); hide(FLOW); ch_glass(GSHUT); c=CUE['inch']; q=CUE['pants']
    def p(t):
        drive(SP*t,t); act(m,t); a=sm(.6,1.4,t); u=sm(c-.15,c+.25,t); tr=a*(1-.4*u); bodyl(m,hip=(0,0,-.035*a*(1-u)+.115*u+.004*tr*math.sin(t*88)),ch=(13*a-6*u+1.2*tr*math.sin(t*76),1.5*tr*math.sin(t*61),1.6*tr*math.sin(t*69)),t=t); hang(m,t,.5+.5*a,2.3); frame_hands(m,t,tr)
        for sd in 'RL': m.g.set(f'{sd} Clavicle',eul(0,0,(-1 if sd=='R' else 1)*(10*a)))
        w=sm(q-.15,q+.35,t); look(m,lw(V((0,5,1.95)).lerp(V((0,.7,1.75)),w)),extra=(4*a,0,2*tr*math.sin(t*70))); strain(m,t,a*(1-w))
        if w>.5: face(m,EyeWide=.8*w,BrowInnerUp=w,JawOpen=.25*w,MouthFrown=.4*w)
        z=sm(q-.45,q-.05,t); y=sm(q+.75,q+1.05,t)*0; g=t/D; cam(V((-.40+.1*g,2.55-.35*g,2.38)).lerp(V((-.22,1.08,1.86)),z),V((0,.12,2.03)).lerp(V((0,.14,1.70)),z),lerp(41,38,z),t=t,shake=1+1.5*a*(1-z))
    return p
@shot
def s11():
    m=groomer(True); bow(m.ch); hide(FLOW); ch_glass(GSHUT); a,b=CUE['slide'],CUE['hold']
    def p(t):
        drive(SP*t,t); act(m,t); u=sm(a-.2,a+.9,t); f=sm(b-.5,b+.05,t); slip=((t-b)*1.5)%1 if t>b else 0; sl=max(0,slip*slip) if t>b else 0
        bodyl(m,hip=(0,.02*f,.115+.13*u-.02*f),pel=(6*f,0,0),ch=(8+18*(1-u)+44*f,8*math.sin(t*9)*u*(1-f),7*math.sin(t*8)*u*(1-f)),t=t); hang(m,t,.9,2.2)
        for sd,s in(('R',1),('L',-1)):
            j=.02*math.sin(t*26+s); A=V((s*.085,.375+j,1.79+.02*math.sin(t*21+s*2))); O_=V((s*.40,.315,1.70)); T_=V((s*.24,.98-.24*sl*(1 if s>0 else .8)+.10*sm(b,b+.4,t),1.672)); P=A.lerp(O_,sm(a-.25,a+.05,t)).lerp(T_,f); q=sm(a-.25,a+.05,t); hand(m,sd,lw(P),V((-s*.75,-.15,-.6)).lerp(V((0,1,-.04)),q),V((-s*.1,-1,.1)).lerp(V((0,0,-1)),q),(s*1,-.4,.25),curl=(40 if q<.5 else 6+10*sl))
        look(m,lw(V((0,.55,1.70)).lerp(V((0,2.4,1.9)),sm(a-.2,a+.2,t)).lerp(V((.3*math.sin(t*4),1.2,1.62)),f*.8))); g=sm(a-.1,a+.2,t)*(1-f); face(m,JawOpen=.2+.25*g+.25*f,EyeWide=.6*g+.7*f,BrowDown=.7*(1-g)*(1-f),BrowInnerUp=.6*g+.9*f,MouthStretch=.5*f+.3*(1-g),MouthSmile=.35*g,EyeSquint=.4*(1-g)*(1-f))
        z=sm(b-.45,b-.05,t); cam(V((-.55,1.75,2.18)).lerp(V((.62,2.75,2.72)),z),V((0,.16,1.86)).lerp(V((0,.55,1.78)),z),lerp(38,40,z),t=t,shake=1.3)
    return p
BAR=2.07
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
    m=groomer(True); bow(m.ch); hide(FLOW); ch_glass(GSHUT); g,P_=gantry(W,BAR); lb=bridge('low',W); c=CUE['grab']; T0=c; v1=6.0; gy=.52
    dist=lambda t:(v1*t if t<c else v1*c+.10*(1-math.exp(-(t-c)*4)))
    g.location=(1.85,gy+v1*c,0); lb.location=(0,gy+v1*c+13,0)
    def p(t):
        d=dist(t); drive(d,t); by=gy+v1*c-d; act(m,t); k=sm(c-.42,c-.03,t); bodyl(m,hip=(0,0,.225),ch=(4+8*k-14*sm(c,c+.3,t),0,0),t=t); hang(m,t,.7)
        if t>=c-.015: bargrip(m,by,BAR)
        else:
            for sd,s in(('R',1),('L',-1)): hand(m,sd,lw(V((s*.42,.50,1.80)).lerp(V((s*.27,.40,BAR+.02)),k)),V((0,1,.2)).lerp(V((0,.55,1)),k),V((0,0,-1)).lerp(V((0,1,-.3)),k),(s*.9,-.4,-.8),curl=12+10*k)
        look(m,lw((0,max(1.2,by),BAR+.05))); h=t-c; im=math.exp(-abs(h)*8) if h>0 else 0
        if h<0: face(m,EyeWide=.9,BrowInnerUp=.7,MouthPress=.6*k,JawOpen=.12*(1-k))
        else: strain(m,t,1)
        z=sm(c-.10,c+.18,t); cam(V((-2.7,1.55,2.22)).lerp(V((-1.55,1.85,2.42)),z),V((0,.42,2.10)).lerp(V((0,.30,2.10)),z),lerp(40,38,z),t=t,shake=1+7*im,roll=3*im)
    return p
def dangle(m,by,bz,pitch,feet,t,arm=.52,w=.27,sh=None,mixsh=None):
    """body hanging from a bar: hands locked on it, trunk at the given pitch, feet pulled to a point (or free)"""
    g=m.g; g.hip=V((0,0,0)); g.c={}; g.set('Pelvis',eul(pitch*.55,0,0)); 
    for n,k in(('Spine',.13),('Spine1',.16),('Spine2',.16)): g.set(n,eul(pitch*k,0,2*wob(t,3,.6)))
    c=m.w((g.pos('L UpperArm')+g.pos('R UpperArm'))/2); th=R(pitch); dr=V((0,math.sin(-th*.95),-math.cos(th*.95))) if 0 else (m.w(g.pos('Spine1'))-m.w(g.pos('Neck'))).normalized(); T_=lw((0,by,bz))+dr*arm; T_=T_ if mixsh is None else lw(mixsh[0]).lerp(T_,mixsh[1]); g.hip=m.R@(T_-c); g.c={}
    if feet is not None:
        for sd,s in(('R',1),('L',-1)): m.leg(sd,lw(V(feet)+V((s*.085,0,0))),V((s*.15,.4,.8)),foot=eul(pitch*.9+35))
    bargrip(m,by,bz,w)
@shot
def s15():
    m=groomer(True); bow(m.ch); hide(FLOW); ch_glass(GSHUT); g,P_=gantry(W,BAR); MOV.append(P_); S_=slacks(); q=CUE['pants']; gy=.42
    def drift(t):   # how far the bar has fallen behind the car
        return fr(t,(0,0),(.8,.75),(q-1.0,2.12),(q-.05,2.42),(q+.18,3.4),(D+.2,3.4+3.4*(D+.02-q)))
    H0=V((0,.12,1.66)); TL=.56
    def p(t):
        d=drift(t); drive(d,t); g.location=(1.85,gy+.38,0); sw=.13*sm(0,.8,t); P_.rotation_euler=(sw,0,0); by=gy+.38-d+g['d']*math.sin(sw); bz=5-g['d']*math.cos(sw); act(m,t); h=t-q; pop=sm(-.05,.14,h); shk=(1-pop)*sm(.6,1.6,d)
        B=V((0,by,bz)); far=sm(.35,1.3,.1-by); aim=B+V((0,-.20*(1-far),.02)); v=aim-H0; 
        if aim.y>H0.y-.02: v.y=-.02
        pitch=-math.degrees(math.atan2(-v.y,v.z)); L_=(B-H0).length; s_=max(TL,L_-.60); sh=H0+v.normalized()*s_; ex=s_-TL
        G_=m.g; pit=pitch+58*sm(.14,.75,h)+1.0*shk*math.sin(t*71); fz=1.60-max(.02,.82-ex); free=V((0,by+1.45-.75*sm(.15,.7,h),bz-.45-.75*sm(.15,.7,h))); ft=V((0,.15+.008*shk*math.sin(t*80),fz)).lerp(free,pop)
        dangle(m,by,bz,pit,ft,t,arm=.60,sh=sh if pop<.02 else None,mixsh=(sh,pop)); look(m,lw((-1.2,3.2,2.9)),extra=(10*far,0,0),k=.8); strain(m,t,1-pop) if pop<.5 else face(m,EyeWide=1,BrowInnerUp=1,JawOpen=.7,MouthFunnel=.3)
        e=sm(.25,.85,ex); S_.location=(0,.155-.06*e*(1-pop),lerp(1.30,1.60,e)-.32*sm(.1,.9,h)); S_.rotation_euler=(R(58*e*(1-pop)),0,0); S_.scale=(.88,.9,.95)
        z=sm(.4,1.6,d); y=sm(q-.12,q+.2,t); cam(V((-1.45,2.35,2.70)).lerp(V((-2.75,1.55,2.95)),z).lerp(V((-2.9,1.0,2.8)),y),V((0,.10,2.02)).lerp(V((0,-.62,1.86)),z).lerp(V((0,-1.45,1.80)),y),lerp(41,48,z),t=t,shake=1.2+2.5*shk+4*math.exp(-abs(h)*8))
    SC.append(S_); return p
@shot
def s16():
    global CUT; CUT=True; crowd(); cutaway(); ch_glass(GSHUT); S_=slacks(); F=next(x for x in CROWD if x.key_=='F1'); C=cup()
    def p(t):
        drive(SP*t+15,t); S_.location=(.0,.10,1.47); S_.rotation_euler=(R(9*math.sin(t*6.28)),0,R(6*math.sin(t*3.1))); C.location=(.60,.33,1.02)
        for f in CROWD: act(f,t); seat_dance(f,t,1.0); look(f,lw((0,.1,1.05)) if f.key_ in('F1','F2') and t>.8 else f.w(V((.6*math.sin(t*2+f.off),2,1.1))),extra=(6*math.sin(t*12.57),0,8*math.sin(t*6.28+f.off)))
        k=sm(0,D,t); cam((-3.75+.75*k,.12,1.34),(.1,.08,1.06),41,t=t,shake=1)
    return p
@shot
def s17():
    m=groomer(True); bow(m.ch); hide(FLOW); hide(L); 
    for x in[m.ch.mesh,m.twin.ch.mesh]+[o for o in O if o.name.startswith(('G_hair','bow'))]+list(O['bow'].children): x.hide_render=False
    bz=2.95; g,P_=gantry(W,bz); g.location=(1.85,0,0); MOV.append(P_); lb=bridge('low',W); lb.location=(0,-9.5 if 0 else 16,0)
    def p(t):
        W.location=(0,0,0); L.location=(LX,0,0); L.rotation_euler=(0,0,0); a=.17*math.cos(t*2.0+.3)*math.exp(-t*.25); P_.rotation_euler=(a,0,0); by=g['d']*math.sin(a); bz_=5-g['d']*math.cos(a); act(m,t); dangle(m,by,bz_,-6+20*a,None,t,arm=.60); 
        for i,sd in enumerate('RL'): s=1 if sd=='R' else -1; m.g.set(f'{sd} Thigh',eul(-(16+16*math.sin(t*5+i*3.1)),0,s*3)); m.g.set(f'{sd} Calf',eul(30+16*math.sin(t*5+i*3.1-1))); m.g.set(f'{sd} Foot',eul(24))
        k=sm(.55,.95,t); look(m,lw(V((.4,-6,2.2)) if 0 else V((.5,5,1.0)).lerp(V((-.35,3.4,1.95)),k))); face(m,EyeBlink=blinkv(t,.62,1.35),BrowInnerUp=.7,MouthPress=.7*k,JawOpen=.25*(1-k),EyeSquint=.2*k,MouthFrown=.35*k)
        cam((-.42,3.55-.25*t/D,1.72),(0,0,1.92),41,t=t,shake=.7)
    return p
