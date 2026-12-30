TOOTH=['back','open']+[f'tun{i}' for i in range(10)]+[f'acc{i}' for i in range(14)]
def show(o,on):
    if o.hide_render!=(not on) or True:
        o.hide_render=not on
        for c in o.children_recursive: c.hide_render=not on
MINT=((.10,.42,.44),(.03,.17,.24)); RED=((.42,.05,.06),(.12,.01,.03)); BLU=((.12,.36,.62),(.03,.10,.26)); NIGHT=((.05,.17,.11),(.012,.03,.05))
def state(tooth='back',front=False,crown=False,core=False,gp=(),fluid=-1,pulp=True,tool=None,germs=0,upper=False,fin=False):
    for n in TOOTH: show(ST[n],n==tooth)
    show(FR,front); show(CROWN,crown); show(CORE,core)
    for s in(-1,1): show(GPs[s],s in gp)
    for i,o in enumerate(FL): show(o,i==fluid)
    for o,_ in SOFT: show(o,pulp)
    for n,o in dict(bur=BUR,file=FILE,brush=BR,nz=NZ,needle=NE).items(): show(o,n==tool)
    for i,g in enumerate(GE): show(g,i<germs)
    for q in(CH,SP,BUB,DROP,NUT,NBIT): [show(o,False) for o in q]
    [show(e,upper or fin) for e in NB]; [show(e,not(upper or fin)) for e in (NC[0],NC[2])]; [show(e,front and not(upper or fin)) for e in (NC[1],NC[3])]; show(UP,upper); [show(e,False) for e,_ in FLY]; [show(e,False) for e,_,_ in ZE]; [show(e,False) for E in NEY for e,_,_ in E]; [show(e,False) for E in NEY for e,_,_ in E]
def light(key=1,fil=1,rim=1,amb=.42,pl=0,pc=(1,.2,.2),pp=(0,-1,.5),bg=MINT,kc=(1,.93,.84)):
    KEY.data.energy=560*key; FIL.data.energy=95*fil; RIM.data.energy=520*rim; BG.inputs[1].default_value=amb*.62; PL.energy=pl*.5; PL.color=pc; PLO.location=pp; bgc(*bg); KEY.data.color=kc
def h(i,k=0): return (math.sin(i*127.1+k*311.7)*43758.5453)%1
def fly(q,f,f0,f1,src,vel,g=6,life=14,show_=True,sc=1):
    """ballistic bits, one every few frames between f0 and f1"""
    for i,o in enumerate(q):
        b=f0+(f1-f0)*i/len(q); per=life+4; n=0; t=(f-b)/24
        on=0<=t<life/24; show(o,on and show_)
        if on: s=src(b,i); v=vel(i); o.location=(s[0]+v[0]*t,s[1]+v[1]*t,s[2]+v[2]*t-g*t*t/2); o.rotation_euler=(h(i)*6+t*9,t*7,h(i,1)*6)
def swell(a,z=0): return lambda b:np.stack([b[:,0]*(1+a*np.exp(-((b[:,2]-.5)/.6)**2)),b[:,1]*(1+a*1.2),b[:,2]+a*.25*(b[:,2]-.45)*(b[:,2]>.3)],1)
def pull(L_,f):
    A={s:rz[s] for s in(-1,1)}
    def fn(b):
        z2=b[:,2]+L_; out=b.copy(); s=np.where(b[:,0]<0,-1,1); c0=np.where(s<0,np.interp(-b[:,2],-A[-1][:,2],A[-1][:,0]),np.interp(-b[:,2],-A[1][:,2],A[1][:,0])); c1=np.where(s<0,np.interp(-z2,-A[-1][:,2],A[-1][:,0]),np.interp(-z2,-A[1][:,2],A[1][:,0]))
        q=min(1,L_*2.2); t=np.clip((z2-.35)/.75,0,1); t=t*t*(3-2*t); c1=np.where(z2>.3,c1*(1-t)+s*.075*t,c1); m=np.clip((b[:,2]-.02)/.42,0,1); m=m*m*(3-2*m); xc=b[:,0]*(1-q)+b[:,0]*.40*q; xr=b[:,0]-c0+c1; xr=np.where(s*xr<.012,s*.012,xr)*q+(b[:,0]-c0+c1)*(1-q); x=xr*(1-m)+xc*m; y=b[:,1]*(1-.30*q*m)
        w=np.clip(z2-1.4,0,3); x=x+.06*np.sin(z2*5-f*.55)*w; y=y+.05*np.sin(z2*4-f*.45+1)*w; out[:,0]=x; out[:,1]=y; out[:,2]=z2; return out
    return fn
_last=[None]
def pose(f,fi):
    """f may be fractional (motion blur); fi is the whole frame that picks the shot"""
    JAW.location=(0,0,0); JAW.rotation_euler=(0,0,0); DEC.default_value if 0 else None; SETV(DEC,3); SETV(PR,0); SETV(PG,.10); NVG.default_value=.25; SETV(GUMN,0); FR.location=(0,0,0); FR.rotation_euler=(0,0,0); CROWN.location=(0,0,0); [setattr(e,'rotation_euler',(0,0,0)) for e in NB]; CORE.scale=(1,1,1); CORE.location=(0,0,0)
    sf=None; beat=math.exp(-((f*1.0)%20)/5)
    if fi<=52:      # the front of the jaw slides away like a drawer
        state(front=True); u=ss(14,42,f); FR.location=(-5.6*u**1.3,-2.3*ss(14,30,f),-.2*u); FR.rotation_euler=(0,0,R(-14*u)); light(pl=60*ss(30,44,f),pc=(1,.25,.3),pp=(0,-.9,.5)); sf=swell(.035*beat); SETV(PG,.10+.5*ss(32,44,f)*(.5+beat)); look(path([(1,(1.6,-7.4,4.2)),(20,(1.2,-7.2,3.0)),(52,(.35,-6.6,1.0))],f),path([(1,(0,0,.9)),(52,(0,0,-.05))],f),fs=12)
    elif fi<=119:   # push into the living part
        state(); u=ss(53,118,f); light(pl=45,pc=(1,.72,.66),pp=(.5,-1.1,.9)); sf=swell(.04*beat); SETV(PG,.14+.22*beat); NVG.default_value=.3+.5*ss(84,94,f); look(path([(53,(.55,-4.6,.7)),(84,(-.35,-3.1,.55)),(119,(-1.0,-2.35,.80))],f),path([(53,(0,0,-.15)),(119,(.02,0,.42))],f),roll=path([(53,0),(119,-4)],f),foc=(0,-.30,.45),fs=13)
    elif fi<=160:   # sealed in a tiny room
        state(); light(pl=30,pc=(1,.45,.45),pp=(0,-1.2,.4)); sf=swell(.04*beat); SETV(PG,.14+.2*beat); look(path([(120,(1.3,-3.2,1.7)),(160,(.75,-6.4,1.0))],f),path([(120,(0,0,.5)),(160,(0,0,-.15))],f),fs=12)
    elif fi<=208:   # germs dig in
        n=min(9,max(0,int((f-164)/38*10))); state(f'tun{n}',germs=20); z=L(1.72,.72,ss(164,206,f)); SETV(DEC,z-.10); light(pl=26,pc=(.6,1,.3),pp=(.6,-1.3,1.9)); germs_dig(f,z); look(path([(161,(-1.3,-3.0,3.0)),(208,(-.5,-2.75,1.75))],f),path([(161,(.10,0,1.72)),(208,(.10,0,.98))],f),fs=9)
    elif fi<=264:   # it swells against its walls
        state('tun9',germs=14); SETV(DEC,.45); a=ss(212,232,f); sf=swell(.05+.10*a*(.85+.15*math.sin(f*.5))); SETV(PR,.15+.75*a); SETV(PG,.15+.7*a*(.88+.12*math.sin(f*.5))); light(key=1-.35*a,pl=30+130*a*(.88+.12*math.sin(f*.5)),pc=(1,.08,.05),pp=(0,-1.0,.5),bg=tuple(tuple(L(p,q,a) for p,q in zip(x,y)) for x,y in zip(MINT,RED))); germs_in(f); look(path([(209,(.9,-3.0,.95)),(264,(.25,-3.5,.55))],f),path([(209,(.02,0,.6)),(264,(0,0,.25))],f),roll=path([(209,4),(264,0)],f),foc=(0,-.3,.5),fs=11)
    elif fi<=306:   # pain: signals race down the nerve
        state('tun9'); SETV(DEC,.45); a=ss(276,284,f)*(1-ss(299,306,f)); JAW.location=(.035*a*math.sin(f*2.7),0,.025*a*math.sin(f*3.9+1)); sf=swell(.07+.06*math.sin(f*.9)); SETV(PR,.9); SETV(PG,.75); NVG.default_value=1.8; light(key=.55,fil=.7,pl=150,pc=(1,.06,.04),pp=(0,-1.2,.4),bg=RED); pulses(f); look(path([(265,(-.8,-7.2,.9)),(306,(-.2,-6.3,-.3))],f),path([(265,(0,0,-.4)),(306,(0,0,-.65))],f),fs=9)
    elif fi<=350:   # numb
        state('tun9',tool='needle'); SETV(DEC,.45); a=ss(330,346,f); NE.location=V((-1.24,-.07,.02))+Q((0,1,0),R(-34))@V((0,0,L(1.9,0,ss(309,324,f)))); NE.rotation_euler=(R(6),R(-34),0); SETV(GUMN,a); sf=swell(.07*(1-a)+.04*(1-a)*math.sin(f*.9)); SETV(PR,.9*(1-a)); SETV(PG,.6*(1-a)+.05); NVG.default_value=1.5*(1-a); light(key=L(.7,1,a),pl=L(110,40,a),pc=(L(1,.2,a),L(.1,.55,a),L(.08,1,a)),pp=(-.6,-1.4,.3),bg=tuple(tuple(L(p,q,a) for p,q in zip(x,y)) for x,y in zip(RED,BLU))); look(path([(307,(-2.6,-6.2,2.3)),(350,(-1.2,-6.6,1.3))],f),path([(307,(-1.35,0,.55)),(326,(-1.25,0,.5)),(350,(-.45,0,.0))],f),fs=12)
    elif fi<=388:   # a door in the roof
        n=int(round(13*ss(354,382,f))); state(f'acc{n}',tool='bur'); z=L(1.68,.60,ss(354,382,f)); SETV(DEC,.45); xb=.27*math.sin(f*.62); BUR.location=(xb,-.02,L(3.4,z,ss(350,357,f))+.02); bs.rotation_euler.z=f*2.3; light(pl=20,pc=(.8,.9,1),pp=(1,-1.6,2.0)); fly(CH,f,354,386,lambda b,i:(.27*math.sin(b*.62),-.12,L(1.68,.60,ss(354,382,b))+.1),lambda i:(3.2*(h(i)-.5),-1.6*h(i,2)-.2,2.2+2.2*h(i,3)),life=15); look(path([(351,(1.5,-3.6,3.1)),(388,(.7,-4.1,2.2))],f),path([(351,(.05,0,1.55)),(388,(0,0,.95))],f),foc=(0,-.1,1.2),fs=11)
    elif fi<=426:   # out comes the nerve
        state('open',tool='file'); d=ss(388,396,f); u=ss(398,421,f)**1.15*3.6; FILE.location=(.0,-.06,L(1.8,.12,d)+u); FILE.rotation_euler=(R(4),R(2*math.sin(f*.5)),0); fs_.rotation_euler.z=-f*.6; j=.03*math.sin(f*1.9)*ss(394,399,f); sf=pull(u+j,f); SETV(PR,.25); light(pl=26,pc=(1,.7,.6),pp=(-.6,-1.6,1.4)); look(path([(389,(-1.2,-4.2,1.4)),(400,(-.9,-4.6,1.2)),(426,(.4,-6.8,1.9))],f),path([(389,(0,0,.55)),(400,(0,0,.65)),(426,(0,0,1.25))],f),fs=11)
    elif fi<=475:   # scrubbed
        s=-1 if f<451 else 1; f0=427 if s<0 else 451; state('open',pulp=False,tool='brush'); a=ss(f0,f0+5,f)*(1-ss(f0+20,f0+24,f)); dz=.30*math.sin(f*.95); zt=L(1.5,-1.35+dz,a); BR.location=(L(s*.35,cx(s,max(-1.6,zt)),a),-.03,zt); BR.rotation_euler=(0,R(s*L(0,-5.0,a)),0); bs2.rotation_euler.z=f*1.1; fly(BUB[:0]+CH,f,428,474,lambda b,i:(cx(-1 if b<451 else 1,-.6-h(i)),-.15,-.4-1.1*h(i,4)),lambda i:(.9*(h(i)-.5),-.9-.6*h(i,2),1.8*h(i,3)),g=5,life=10); light(pl=24,pc=(.8,.95,1),pp=(0,-1.6,-.3)); look(path([(427,(-1.5,-4.8,.5)),(451,(0,-5.0,.2)),(475,(1.3,-4.9,.3))],f),path([(427,(-.3,0,-.2)),(475,(.3,0,-.3))],f),fs=11)
    elif fi<=520:   # flushed
        q=max(0,min(15,int(15*ss(478,500,f)+.35*math.sin(f*.9)))); state('open',pulp=False,tool='nz',fluid=q,germs=16); NZ.location=(.18,-.05,L(2.6,.95,ss(475,481,f))+.05*math.sin(f*.5)); NZ.rotation_euler=(0,R(9),0); zf=float(np.linspace(-2.4,1.5,16)[q]); germs_flush(f,zf)
        for i,o in enumerate(BUB):
            s=-1 if i%2 else 1; per=22; t=((f+h(i)*per)%per)/per; z=L(-2.0,1.4,t); on=z<zf-.05 and f>479; show(o,on); o.location=((cx(s,z) if z<.4 else s*.40*h(i,2))+.05*math.sin(t*20+i),-.10*h(i,3)-.02,z); o.scale=(.018+.028*h(i,4),)*3
        fly(DROP,f,484,519,lambda b,i:(.6*(h(i)-.5),-.1,1.5),lambda i:(2.6*(h(i,1)-.5),-1.5*h(i,2),1.6+2.2*h(i,3)),life=15); [setattr(o,'scale',(.022+.03*h(i,5),)*3) for i,o in enumerate(DROP)]; light(pl=70,pc=(.25,.65,1),pp=(0,-1.3,.2),bg=BLU); look(path([(476,(1.2,-6.0,1.7)),(520,(.2,-6.7,.9))],f),path([(476,(0,0,.1)),(520,(0,0,.0))],f),fs=12)
    elif fi<=590:   # rubber cones, then the core
        cr=ss(566,580,f); state('open',pulp=False,gp=[s for s,t in((-1,524),(1,538)) if f>=t],core=f>=566)
        for s,t in((-1,524),(1,538)): u=1-ss(t,t+13,f); sq=1-.25*u; GPs[s].location=(-s*.25*u*1.0+(cx(s,-.9)*(1-sq)),-.03*(u>0),3.5*u); GPs[s].scale=(sq,1,1+.05*math.sin(min(1,max(0,(f-t-13)/8))*math.pi)*-1)
        CORE.scale=(1,1,max(.02,cr)); CORE.location=(0,0,.36*(1-max(.02,cr))); light(pl=24,pc=(1,.8,.6),pp=(.4,-1.6,.8)); look(path([(521,(-1.0,-6.6,2.0)),(552,(.5,-5.4,.6)),(590,(1.0,-5.6,1.7))],f),path([(521,(0,0,.35)),(552,(0,0,-.35)),(590,(0,0,.25))],f),fs=12)
    elif fi<=624:   # crown
        state('open',pulp=False,gp=(-1,1),core=True,crown=True); t=(f-596)/24; z=3.2-20*max(0,t)**2 if t>0 else 3.2; hit=596+24*math.sqrt(3.2/20); z=0 if f>=hit else z; k_=max(0,f-hit); CROWN.location=(0,0,z+(.10*abs(math.sin(k_*.55))*math.exp(-k_*.28) if f>=hit else 0)); CROWN.rotation_euler=(0,0,0); JAW.location=(0,0,-.05*math.exp(-k_*.3)*math.cos(k_*.9)*(f>=hit)); fly(SP,f,hit,hit+1.5,lambda b,i:(1.2*math.cos(i*.39),-1.1*abs(math.sin(i*.39)),.5),lambda i:(3*math.cos(i*.39),-2.4*abs(math.sin(i*.39)),1.6+h(i)),life=12); [setattr(o,'scale',(.022,)*3) for o in SP]; light(pl=30,pc=(1,.85,.5),pp=(-1,-2,2)); look(path([(591,(-1.6,-6.3,3.4)),(624,(-.6,-5.6,1.9))],f),path([(591,(0,0,1.3)),(624,(0,0,.65))],f),fs=12)
    elif fi<=654:   # chew
        state('open',front=True,crown=True,core=True,gp=(),pulp=False,upper=True); c=path([(625,2.0),(630,2.0),(634,0),(638,0),(641,1.1),(645,0),(648,.8),(652,.02),(654,.3)],f); UP.location=(.0,-.05,3.62+c); br=f>=633; show(NUT[0],not br); NUT[0].location=(0,-.45,2.05); JAW.location=(0,0,-.05*math.exp(-((f-634)/2)**2)); fly(NBIT,f,633,634.5,lambda b,i:(.5*(h(i)-.5),-.6,1.95),lambda i:(4.6*(h(i,1)-.5),-2.8*h(i,2)-.6,1.6*h(i,3)-.1),life=22); light(pl=26,pc=(1,.85,.6),pp=(-1,-2.4,2)); look(path([(625,(1.5,-6.4,2.5)),(654,(.7,-5.7,2.2))],f),(0,-.2,1.6),fs=9)
    else:           # technically dead, then very much awake
        state('open',front=True,crown=True,core=True,pulp=False,fin=True); a=ss(664,686,f); op=path([(655,0),(733,0),(737,.35),(740,.12),(744,.12),(748,1.0),(772,.88),(778,.88),(786,1.12),(794,1.12)],f); sc=ss(728,734,f); pop=spring((f-746)/24,20,.4) if f>746 else 0
        flies(f); [show(e,sc>0) for e,_,_ in ZE]; eye_set(ZE,op,gx=path([(748,0),(758,0),(764,26),(769,26),(774,-26),(784,0),(790,0)],f),gz=-3,low=op*.8,sc=sc)
        for j,E in enumerate(NEY): sd=(-1,1)[j]; n2=spring((f-750-3*j)/24,18,.45) if f>750+3*j else 0; [show(e,f>=749) for e,_,_ in E]; eye_set(E,min(1.05,n2),gx=-sd*-24*0+(24*sd*-1 if 0 else (26 if sd<0 else -26)),low=n2,sc=ss(749,752,f)); NB[1+j].rotation_euler=(0,R(sd*9*n2),0); NB[1+j].rotation_euler.y+=R(.8*math.sin(f*2.2))*ss(754,758,f)
        CROWN.scale=(1,1,1+.05*pop*math.exp(-max(0,f-748)*.12)); light(key=L(1,.38,a),fil=L(1,.45,a),rim=L(1,1.1,a),amb=L(.42,.20,a),pl=L(26,60,a)+40*ss(745,750,f),pc=(L(1,.25,a),L(.85,1,a),L(.6,.25,a)),pp=(-.2,-2.4,L(2,.6,a)),bg=tuple(tuple(L(p,q,a) for p,q in zip(x,y)) for x,y in zip(MINT,NIGHT)),kc=(L(1,.65,a),L(.93,.85,a),L(.84,1,a))); k_=f if fi<700 else f
        if fi<700: look(path([(655,(-1.6,-6.4,2.5)),(699,(1.0,-5.6,2.3))],f),path([(655,(0,0,.95)),(699,(0,0,1.0))],f),fs=11)
        else: look(path([(700,(1.5,-6.6,.95)),(744,(.15,-5.4,1.2)),(747,(.1,-5.4,1.2)),(754,(0,-11.6,1.75)),(774,(0,-11.2,1.7)),(792,(0,-4.7,1.35))],f),path([(700,(.1,0,.95)),(744,(0,0,1.0)),(747,(0,0,1.0)),(754,(0,0,1.15)),(774,(0,0,1.15)),(792,(0,0,1.02))],f),roll=path([(700,3),(744,0)],f),fs=11)
    k_=round(f*2); soft(sf)
def SETV(o,v): o.default_value=v
def germs_dig(f,z):
    for i,g in enumerate(GE[:20]):
        lag=.10*(i%10)+.05*h(i); zz=z+lag+.05*math.sin(f*.3+i*2); inside=zz<1.62; xx=float(np.interp(zz,[.6,.95,1.2,1.45,1.75],[.08,.16,.06,.20,.12])); k_=i//10
        if inside: g.location=(xx+.07*(h(i,2)-.5)*2,-.03-.07*k_,zz)
        else: a=i*2.4+f*.03; r_=.28+.22*h(i,3); g.location=(.12+r_*math.cos(a),-.25+.4*r_*math.sin(a)-.06*k_,1.72+.14*h(i,5)+.03*math.sin(f*.35+i))
        g.rotation_euler=(  .2*math.sin(f*.3+i),R(60 if inside else 10)+.30*math.sin(f*.34+i*1.7),.4*math.sin(f*.5+i)); g.scale=(.92+.08*math.sin(f*1.1+i),)*3
def germs_in(f):
    for i,g in enumerate(GE[:14]):
        a=i*2.4; r_=.12+.42*math.sqrt(h(i)); u=ss(206,226,f+4*h(i,3)); p=V((math.cos(a)*r_*1.05,-.52-.05*h(i,2),.60+.20*math.sin(a)*r_/.5)); q=V((.10,-.1,1.1+.5*h(i,4))); g.location=q.lerp(p,u)+V((.02*math.sin(f*.7+i),0,.02*math.sin(f*.9+i*2))); g.rotation_euler=(.2*math.sin(f*.6+i),.6*math.sin(f*.35+i),.3*math.sin(f*.5+i)); g.scale=(.8,)*3
def germs_flush(f,zf):
    for i,g in enumerate(GE[:16]):
        s=-1 if i%2 else 1; z0=-1.7+2.1*h(i); t=max(0,(f-482-14*h(i,2))/24); z=max(z0,min(zf-.05-.30*h(i,6),z0+3.4*t)) if zf>z0 else z0; x=cx(s,z) if z<.4 else L(cx(s,.4),.5*(h(i,3)-.5),min(1,(z-.4)/.5)); ex=max(0,f-501-10*h(i,4))/24 if z>1.25 else 0; g.location=(x+2.2*(h(i,1)-.5)*ex,-.15-1.7*ex,z+3.0*ex-4*ex*ex); g.rotation_euler=(t*6*h(i),t*9,t*5); g.scale=(max(.001,(.72 if z>.2 else .60)*(1-.4*ss(0,.7,ex))),)*3; 
def pulses(f):
    for i,o in enumerate(SP):
        P=NP[i%2]; t=((f-262)/16+(i//2)/8)%1; x=(1-t)*(len(P)-1); j=min(int(x),len(P)-2); o.location=P[j].lerp(P[j+1],x-j)+V((0,-.03,0)); o.scale=(.040,.040,.075); o.rotation_euler=(0,0,0); show(o,True)

def flies(f):
    for i,(e,Wg) in enumerate(FLY):
        b=672+7*i; on=f>=b; show(e,on)
        if not on: continue
        t=(f-b)/24; lv=1-.0*t; a=i*1.9+t*(2.3+.5*h(i))*(1 if i%2 else -1); q=ss(0,1.1,t); land=(i==0) and 712<f<746
        P=lambda a_,tt:V((1.35*math.cos(a_)+.12*math.sin(tt*7+i),-.55+.85*math.sin(a_),1.75+.28*i/4+.16*math.sin(tt*5.1+i*2)))
        p=P(a,t); d=P(a+.05*(1 if i%2 else -1),t)-p; out=V((3.5*(1 if i%2 else -1),-1,3.4)); p=out.lerp(p,q); d=(-out if q<.6 else d)
        if i==0: u=ss(700,712,f)*(1-ss(745,749,f)); p=p.lerp(V((-.30,-.62,1.83)),u); d=d.normalized().lerp(V((1,-.35,0)),u)
        e.location=p; e.rotation_euler=(0,-.2*(0 if land else 1),math.atan2(d.y,d.x)); fl=.12 if land else .75
        for g_,s_ in Wg: g_.rotation_euler=(s_*fl*math.sin(f*2.6+i),0,s_*(.9 if land else 0))
