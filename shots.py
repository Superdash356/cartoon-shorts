def show(o,on):
    o.hide_render=not on
    for c in o.children_recursive: c.hide_render=not on
def SETV(o,v): o.default_value=v
def lids(E,op,gx=0,gz=0,low=None,sc=1):
    for e,g,(u,d) in E: e.scale=(sc,)*3; g.rotation_euler=(R(gz),0,R(gx)); u.rotation_euler.x=R(-88*op+4); d.rotation_euler.x=R(48*(op if low is None else low)-2)
def blink(f,*fr): return min([1]+[abs(f-x)/2.2 for x in fr])
def cow(f,pos=(0,0,0),rot=0,pit=0,yaw=0,hp=0,hy=0,hr=0,jaw=0,op=.8,gx=0,gz=0,bul=0,ear=0,win=0,legs=True,tail=0,sq=1,tongue=0,low=None):
    """whole-body acting; hy turns the head to camera"""
    COW.location=pos; COW.rotation_euler=(0,0,R(rot)); COW.scale=(1/math.sqrt(sq),1/math.sqrt(sq),sq); n='body' if legs else 'bodyn'; show(BD['body'],legs); show(BD['bodyn'],not legs); o=BD[n]; o.data.vertices.foreach_set('co',bend(BASE[n],pit,yaw,bul).astype(np.float32).ravel()); o.data.update()
    H=bend(np.array([HP[:]]),pit,yaw)[0]; HEAD.location=H; HEAD.rotation_mode='QUATERNION'; HEAD.rotation_quaternion=Q((0,0,1),R(yaw))@Q((0,1,0),R(pit))@Q((0,0,1),R(90+hy))@Q((1,0,0),R(hp))@Q((0,1,0),R(hr)); JAWE.rotation_euler=(R(30*jaw),0,0); JAWE.location=(0,-.05,-.20-.015*jaw); TG.scale=(.095,.20*(1+.5*tongue),.030); TG.location=(0,-.24-.10*tongue,-.02-.015*tongue); lids(EY,op,gx,gz,low)
    EAR[0].rotation_euler=(0,R(-14-ear),R(10)); EAR[1].rotation_euler=(0,R(14+ear),R(-10)); nk=bend(np.array([[.86,0,1.45],[.98,0,1.60]]),pit,yaw); d=V(nk[1]-nk[0]); BN.location=nk[0]; BN.rotation_mode='QUATERNION'; BN.rotation_quaternion=d.to_track_quat('Z','X')@Q((0,0,1),math.pi); TL.rotation_euler=(R(tail),0,0); SETV(WIN,win); ins=win>0; show(LIN,ins); bi=int(f*.5)%12; [show(b,ins and i==bi) for i,b in enumerate(BRW)]
    HB.node_tree.nodes['Principled BSDF']
def allcow(on):
    for o in COW.children_recursive: o.hide_render=not on
def guts(f,on):
    [show(o,on) for o in MIC+BUB+GRS]
    if not on: return
    for i,e in enumerate(MIC):
        a=i*2.4+f*.02*(1 if i%2 else -1); r=math.sqrt((i+.6)/18); x=-.05+.52*r*math.cos(a); z=1.02+.17*r*math.sin(a*1.0)+.045*math.sin(f*.16+i*1.7); hop=max(0,math.sin(f*.13+i*2.1))**6*.10 if i%5==0 else 0; e.location=(x,-.33-.07*h(i,2)-.0*r,min(1.23,z)+hop); e.rotation_euler=(.25*math.sin(f*.15+i),.30*math.sin(f*.19+i*2),.35*math.sin(f*.12+i)); e.scale=(1+.07*math.sin(f*.45+i),1,1-.07*math.sin(f*.45+i))
    for i,b in enumerate(BUB): per=26+20*h(i); t=((f+h(i,1)*per)%per)/per; z=L(.86,1.22,min(1,t*1.15)); s=(.012+.034*h(i,2))*(.4+.6*t)*(1 if t<.90 else 1+3*(t-.9)); b.location=(-.05+.56*(h(i,3)*2-1)*(1-.25*abs(h(i,3)*2-1))+.02*math.sin(f*.3+i),-.36+.24*h(i,4),z+(s*.5 if t>.87 else 0)); b.scale=(s,)*3; show(b,t<.97)
    for i,g in enumerate(GRS): a=i*2.4+f*.012; r=math.sqrt((i+.5)/26); g.location=(-.05+.56*r*math.cos(a),-.05-.22*abs(math.sin(a))*r-.06,1.19+.045*math.sin(f*.2+i)+.02*h(i)); g.rotation_euler=(h(i)*3,.5*math.sin(f*.1+i),a*2)
def cloud(pool,f,f0,n,src,vel,life=26,grow=(.05,.22),drag=2.2,rate=.6,rise=.25,off=0):
    """puffs that shoot out, slow down, swell and shrink away"""
    for i in range(n):
        o=pool[i+off]; t=(f-f0-i*rate)/24; on=0<=t<life/24; show(o,on)
        if not on: continue
        s0=V(src(f0+i*rate,i)); v=V(vel(i)); u=t/(life/24); d=(1-math.exp(-drag*t))/drag; o.location=s0+v*d+V((0,0,rise*t*t)); r=L(grow[0],grow[1],ss(0,.45,u))*(1-ss(.60,1,u))*(.75+.5*h(i,9)); o.scale=(max(.001,r),)*3
def mouth(k=.60,z=-.20): return HEAD.matrix_world
def headM(): return COW.matrix_basis@M.LocRotScale(HEAD.location,HEAD.rotation_quaternion,None)
def mp(x=0,y=-.56,z=-.21): return headM()@V((x,y,z))
def base_state(cowon=True,car=False,stove=False,cw=False,plug=False,bal=False):
    allcow(cowon); guts(0,False); show(CARR,car); show(STV,stove); [show(e,False) for e in FLM+BIG] ; [show(e,cw) for e,_ in CW]; show(PLUG,plug); show(BAL,bal); [show(o,False) for o in GAS+SMK+ARC]; show(TT,False); PL.energy=0; fl.energy=0; SETV(WIN,0); [show(e,False) for e in XF]; show(DN,True); WORLD.location=(0,0,0)
def pose(f,fi):
    if fi<=78:       # a hundred gallons, one balloon
        base_state(bal=True); g=ss(20,56,f)**.8; det=f>=64; sh=ss(14,20,f)*(1-ss(58,64,f)); wb=.02*math.sin(f*1.1)*sh
        cow(f,pit=path([(1,8),(12,14),(19,-14),(58,-10),(66,2),(78,4)],f),hy=-38,hp=path([(1,4),(12,10),(20,-8),(58,-6),(66,3)],f),hr=path([(1,-3),(40,4),(78,-4)],f),jaw=path([(1,.05),(6,.22),(10,.02),(14,.18),(18,.05),(21,.10),(56,.13),(62,.05),(66,.05),(70,.6),(78,.45)],f),op=min(blink(f,9,68),path([(1,.72),(17,.72),(22,1.12),(57,1.18),(66,.85)],f)),gx=path([(1,10),(20,10),(26,-14),(60,-14),(66,0),(78,-22)],f),gz=path([(1,0),(60,2),(68,16),(78,26)],f),bul=.10*(1-g)*ss(8,20,f)+wb,ear=path([(1,0),(20,-14),(56,-22),(66,6)],f),tail=26*math.sin(f*.28),sq=1+.02*math.sin(f*.9)*sh)
        m=mp(0,-.500,-.262); fw=(headM().to_3x3()@V((0,-1,-.10))).normalized(); s=.06+.70*g
        if det: t=(f-64)/24; m=m+V((1.6*t+.35*math.sin(t*15),-.5*t+.35*math.cos(t*13)-.35,3.0*t+.3*math.sin(t*11))); s*=max(.30,1-.75*t); fw=(fw+V((math.sin(t*14),0,math.cos(t*12)))*min(1,t*3)).normalized()
        BAL.location=m; BAL.rotation_mode='QUATERNION'; BAL.rotation_quaternion=fw.to_track_quat('Z','Y'); wv=1+.03*math.sin(f*1.3)*sh; BAL.scale=(s*wv,s*wv,s/wv)
        # the label always faces the lens
        cp=V((2.2,-5.0,1.7)); lc=V((0,0,.92)); B=BAL.rotation_quaternion.inverted(); dr=(B@(cp-m)).normalized(); dr=V((dr.x,dr.y,dr.z*.25)).normalized(); btx.rotation_mode='QUATERNION'; upv=B@V((0,0,1)); z_=dr; x_=upv.cross(z_).normalized(); y_=z_.cross(x_); btx.location=lc+dr*.535; btx.rotation_quaternion=M((x_,y_,z_)).transposed().to_quaternion(); show(btx,g>.25 and not det)
        if det: cloud(GAS,f,64,26,lambda b,i:BAL.location,lambda i:(-fw*2.5+V((h(i)-.5,h(i,1)-.5,h(i,2)-.5))*1.4),life=20,grow=(.03,.17),rate=.45)
        look(path([(1,(2.9,-4.6,1.55)),(20,(2.7,-4.4,1.5)),(56,(2.35,-5.3,1.75)),(78,(2.3,-5.5,1.7))],f),path([(1,(.80,0,1.42)),(20,(.95,0,1.42)),(56,(1.25,0,1.62)),(78,(1.20,0,1.85))],f),fs=7,foc=(1.2,-.3,1.6))
    elif fi<=186:    # the brewery
        base_state(); wn=1.0*spring((f-88)/24,12,.55) if f>88 else 0; cow(f,pit=path([(79,2),(96,12),(186,12)],f),hy=path([(79,-40),(96,-74),(186,-74)],f),hp=path([(79,0),(96,14)],f),op=min(blink(f,100),.95),gx=-10,gz=-16,ear=6*math.sin(f*.2),win=max(0,wn),tail=18*math.sin(f*.22),bul=.015*math.sin(f*.35)); guts(f,wn>.05)
        PL.energy=16*ss(88,100,f); PL.color=(1,.95,.70); PLO.location=(.1,-.42,1.42); look(path([(79,(1.9,-4.9,1.55)),(110,(.75,-3.5,1.42)),(134,(.18,-2.35,1.26)),(186,(-.16,-1.80,1.17))],f),path([(79,(.35,0,1.25)),(110,(.0,0,1.18)),(186,(-.05,0,1.10))],f),roll=path([(110,0),(186,-3)],f),fs=path([(79,7),(134,11)],f),foc=(0,-.40,1.1))
    elif fi<=291:    # the gas meets a stove
        base_state(stove=True); on=ss(244,248,f); bp=ss(196,200,f)*(1-ss(236,242,f)); wow=ss(250,254,f)
        cow(f,pos=(-.05,.02,0),pit=path([(187,2),(194,-6),(199,16),(236,15),(252,-14),(291,-10)],f),hy=path([(187,-30),(199,-16),(240,-18),(254,-34),(291,-30)],f),hp=path([(187,0),(194,-8),(199,8),(252,-6)],f),jaw=path([(187,.05),(195,.10),(199,.75),(236,.65),(244,.1),(252,.75),(270,.35),(291,.3)],f),op=min(blink(f,193,262,280),path([(187,.7),(198,.42),(238,.5),(249,.7),(253,1.25),(291,1.0)],f)),gx=path([(187,0),(200,6),(250,8),(291,2)],f),gz=path([(187,0),(200,-14),(291,-10)],f),ear=path([(187,0),(199,14),(250,14),(254,-20)],f),bul=.05*bp*math.sin(f*1.4),tail=20*math.sin(f*.3),tongue=.0)
        b0=V((2.55,.05,.99)); m=mp(0,-.50,-.22)
        if f>=197:
            for i in range(46):
                o=GAS[i]; b=197+i*.95; t=(f-b)/24; lim=.62; on_=0<=t<lim and f<250; show(o,on_)
                if on_: u=t/lim; p=m.lerp(b0+V(((h(i)-.5)*.32,(h(i,1)-.5)*.32,.05*h(i,2))),ss(0,1,u)**.8); p+=V((0,(h(i,3)-.5)*.30,.16+(h(i,4)-.5)*.25))*math.sin(u*math.pi); o.location=p; r=L(.035,.125,ss(0,.6,u))*(1-ss(.78,1,u))*(.7+.6*h(i,6)); o.scale=(max(.001,r),)*3
        for i,e in enumerate(FLM): show(e,on>0); s=on*(1+.22*math.sin(f*1.7+i*2.3)); e.scale=(1.1,1.1,max(.01,1.15*s)); e.rotation_euler=(.10*math.sin(f*.9+i),.10*math.cos(f*1.1+i),0)
        bg_=ss(245,249,f)*(1-ss(256,268,f))
        for i,e in enumerate(BIG): show(e,bg_>.02); s=bg_*(1.1+.5*h(i,3)+.3*math.sin(f*1.5+i*1.9)); a=i*2.4; e.location=((.24+.14*bg_)*math.cos(a),(.24+.14*bg_)*math.sin(a),1.0); e.scale=(max(.01,s),max(.01,s),max(.01,s*1.05)); e.rotation_euler=(.2*math.sin(f+i),.2*math.cos(f*1.2+i),0)
        KN[1].rotation_euler=(0,R(90*ss(238,246,f)),0); t=max(0,(f-247)/24); jz=max(0,2.6*t-5.2*t*t); PAN.location=(0,0,1.045+.25*jz); EGG.location=(0,0,.012+1.35*jz+.004*math.sin(f*1.9)*on); EGG.rotation_euler=(2*math.pi*ss(247,259,f),0,0)
        PL.energy=on*18+bg_*260; PL.color=(L(.25,1,bg_),L(.5,.55,bg_),L(1,.2,bg_)); PLO.location=(2.5,-.45,1.30); look(path([(187,(2.3,-5.6,1.75)),(230,(2.35,-5.0,1.70)),(248,(2.4,-5.0,1.65)),(291,(2.35,-4.5,1.62))],f),path([(187,(1.35,0,1.30)),(230,(1.55,0,1.32)),(252,(1.66,0,1.40)),(291,(1.78,0,1.32))],f),fs=8)
    elif fi<=326:    # spark plug
        base_state(plug=True); hit=308; k_=(f-hit)/24; zp=1.60; en=ss(hit,hit+2,f); sh=en*(1-ss(320,326,f)*.4)
        cow(f,pit=path([(292,0),(304,-4),(309,12),(312,-10),(326,-8)],f),hy=path([(292,-52),(303,-60),(326,-44)],f),hp=path([(292,0),(303,-6),(309,8),(313,-8)],f),hr=sh*5*math.sin(f*2.3),jaw=path([(292,.05),(306,.05),(309,.9),(326,.7)],f),op=path([(292,.8),(305,.95),(309,1.3),(326,1.25)],f),gx=path([(292,-16),(303,-22),(309,0)],f),gz=path([(292,8),(303,22),(309,0)],f),ear=path([(292,0),(307,0),(310,-34)],f)+sh*8*math.sin(f*2.9),bul=.04*sh*math.sin(f*2.2),sq=1-.10*math.exp(-max(0,k_)*9)*(k_>=0),tail=sh*40*math.sin(f*1.7),pos=(.012*sh*math.sin(f*2.6),0,0),low=1)
        PLUG.location=(-.18,0,zp+(L(2.4,0,min(1,(f-292)/(hit-292)))**1.0 if f<hit else -.02)); PLUG.rotation_euler=(R(4),0,f*.7 if f<hit else hit*.7+ss(hit,hit+10,f)*6); PLUG.scale=(1.25,)*3
        for i,o in enumerate(ARC): on=en>0 and h(int(f/1.0)*3+i,2)>.52; show(o,on); o.location=(-.18,0,zp+.18) if i<9 else (-.18+.9*(h(i,7)-.5)*1.6,-.30,1.25+.3*h(i,8)); o.rotation_euler=(0,0,h(int(f)+i,3)*6.28); o.scale=(1.1,1.1,.9)
        PL.energy=en*(160+150*h(int(f),4)); PL.color=(.65,.82,1); PLO.location=(-.1,-.7,2.1); look(path([(292,(2.1,-4.9,2.5)),(307,(1.8,-4.8,2.25)),(326,(1.9,-4.9,2.0))],f),path([(292,(.40,0,1.65)),(326,(.50,0,1.45))],f),roll=sh*1.2*math.sin(f*2.1),fs=8)
    elif fi<=394:    # four wheels, then the shaking starts
        sm=f>=364; base_state(cw=True,plug=True); lg=f<336; hop=0; dz=0
        if f>=336: t=(f-336)/24; dz=-.30+ (.30+.16)*math.exp(-t*7)*abs(math.cos(t*11)); 
        A=ss(358,392,f); sh=.045*A; jx,jy=sh*math.sin(f*2.7),.6*sh*math.sin(f*3.3); 
        cow(f,pos=(jx,jy,dz+sh*.4*abs(math.sin(f*2.2))),pit=path([(327,0),(334,-8),(340,12),(348,-2),(362,-2),(376,-14),(394,-20)],f),hy=path([(327,-46),(342,-62),(356,-58),(368,-46)],f),hp=path([(327,0),(340,16),(352,14),(362,0),(380,-10)],f),hr=6*A*math.sin(f*2.1),jaw=path([(327,.2),(336,.8),(344,.3),(356,.3),(366,.8),(394,1)],f),op=min(blink(f,350),path([(327,.9),(336,1.2),(352,.9),(362,1.25)],f)),gx=-8,gz=path([(327,0),(338,-24),(354,-24),(362,4)],f),ear=path([(327,0),(337,-26),(346,4),(364,-20)],f),legs=lg,bul=.22*A*(.6+.4*math.sin(f*1.1)),sq=1+.05*A*math.sin(f*1.9),tail=A*50*math.sin(f*1.9),low=1)
        for i,((e,s_),(x,y)) in enumerate(zip(CW,CWP)):
            t=min(1,max(0,(f-327-1.6*i)/7.5)); sd=-1 if y<0 else 1; fr=1 if x>0 else -1; p=V((x+fr*3.2*(1-t),y*1.0+sd*1.2*(1-t),.36+1.5*math.sin(t*math.pi)*.8)); e.location=p+(V((jx,jy,0)) if f>=336 else V((0,0,0))); s_.rotation_euler=(0,-(f*.8 if t<1 else 0)-3.2*max(0,f-360)*.35,0)
        PLUG.location=(-.18+jx,jy,1.58+dz); PLUG.scale=(1.25,)*3; PLUG.rotation_euler=(R(4),0,1)
        if f>=335 and f<352: cloud(SMK,f,335,40,lambda b,i:((.56,-.66)[i%2]+(h(i)-.5)*.3,(-.42,.42)[(i//2)%2],.25),lambda i:((h(i,1)-.5)*3.6,-1.6*h(i,2)*(1 if (i//2)%2==0 else -1),1.2*h(i,3)),life=15,grow=(.06,.17),rate=.05)
        if sm:
            u=ss(364,394,f)
            for i,o in enumerate(SMK): a=i*2.4; z=.15+1.5*((i*.618)%1); r=.95*math.sqrt(h(i,3))+.25; show(o,True); st=ss(0,1,(f-364-14*h(i,5))/14); o.location=(-.05+1.25*r*math.cos(a+.05*f),-.15+.75*r*math.sin(a+.05*f),z*(.5+.5*u)); o.scale=(max(.001,(.16+.32*u)*st*(.7+.6*h(i,6))),)*3
        [show(o,A>.1 and h(int(f)*3+i,2)>.70) for i,o in enumerate(ARC)]; [setattr(o,'location',(-.05+1.3*(h(i,7)-.5),-.45,1.0+.7*h(i,8))) for i,o in enumerate(ARC)]; PL.energy=A*120*h(int(f),4); PL.color=(.65,.82,1); PLO.location=(0,-1.1,1.9)
        look(path([(327,(2.5,-5.2,1.35)),(356,(2.2,-4.9,1.30)),(394,(2.9,-5.6,1.15))],f),path([(327,(.25,0,1.05)),(356,(.35,0,1.05)),(394,(.25,0,1.05))],f),roll=A*1.6*math.sin(f*1.9),fs=9)
    else:            # MOOGATTI
        base_state(cowon=False,car=True); t=(f-395)/24; la=448; tl=max(0,(f-la)/24); x=.5*25*tl*tl; sq=ss(438,447,f)*(1-ss(448,453,f)); po=spring(t,16,.33); rv=ss(432,438,f)*(1-ss(448,452,f)); CARR.location=(-.35+x,0,0); CARR.rotation_euler=(0,0,0); s=max(.05,po); CARR.scale=(s,s,s*(1+.0*t)); lift=3.8*ss(447,450,f)*(1-ss(456,466,f)); CB.location=(-.07*sq,0,.05*math.exp(-t*5)*math.cos(t*20)-.035*sq+rv*.008*math.sin(f*2.6)); CB.rotation_euler=(rv*R(.5)*math.sin(f*2.1),R(-lift*.7-1.4*sq),0)
        for i,(e,s_) in enumerate(VW): s_.rotation_euler=(0,(x/.38 if i<2 else x/.39)+(6*max(0,f-436)*.35*(1 if i>1 else 0) if f<la else 0),0); 
        FC.rotation_euler=(0,0,R(90)); lids(CEY,min(blink(f,418),path([(395,1.2),(410,1.15),(424,.95),(436,.52),(447,.48),(450,1.2),(473,1.2)],f)),gx=path([(395,-26),(424,-26),(432,-12),(440,0)],f),gz=path([(395,2),(440,0)],f)); mzc.scale=(1,1,1+.03*rv*math.sin(f*2)); CJ.location=(0,-.30,-.31-.035*path([(395,1.0),(412,.9),(424,.2),(438,.1),(449,1.3),(473,1.3)],f)); CE[0].rotation_euler=(0,R(-12+30*ss(448,456,f)+8*math.sin(f*.5)),R(24+40*ss(448,456,f))); CE[1].rotation_euler=(0,R(12-30*ss(448,456,f)-8*math.sin(f*.5)),R(-24-40*ss(448,456,f))); CT.rotation_euler=(R(22*math.sin(f*.6)),R(30*ss(448,456,f)),0)
        bl=max(rv*(1 if int(f/2.5)%2 else .35),ss(447,449,f)*1.7)
        for i,e in enumerate(XF): show(e,bl>.05); q=bl*(1+.25*math.sin(f*1.9+i*2)); e.scale=(max(.01,1.35*q),1.15,1.15)
        # smoke that was hiding her blows outwards
        if f<432:
            for i,o in enumerate(SMK): a=i*2.4; r=.95*math.sqrt(h(i,3))+.25; u=t; d=1+2.0*(1-math.exp(-3.2*u)); show(o,u<1.0); z=.15+1.5*((i*.618)%1); o.location=(-.05+1.35*r*d*math.cos(a),-.15+.95*r*d*math.sin(a),z*(1+.5*u)); o.scale=(max(.001,(.48)*(.7+.6*h(i,6))*(1-ss(.10,1.05+.3*h(i,2),u))),)*3
        else:
            cloud(SMK,f,434,34,lambda b,i:(-1.95+(.5*25*(max(0,(b-la)/24))**2),(-.76,.76)[i%2],.10),lambda i:(-2.6-1.8*h(i),(h(i,1)-.5)*1.4,.7*h(i,2)),life=26,grow=(.10,.42),rate=.55); cloud(GAS,f,447,36,lambda b,i:(-2.95+(.5*25*(max(0,(b-la)/24))**2),(h(i,4)-.5)*.5,.45),lambda i:(-1.5*h(i),(h(i,1)-.5)*1.1,.5*h(i,2)),life=26,grow=(.06,.30),rate=.42)
        cx=CARR.location.x; trk=path([(448,.55),(456,.55+.35)],f); T0=path([(395,(.75,0,.95)),(446,(.95,0,.80))],f); tgt=V(T0)+V((x*(.97),0,0)); look(path([(395,(5.0,-3.6,1.15)),(406,(6.1,-4.2,1.20)),(446,(5.5,-3.7,.72)),(484,(5.9,-3.5,1.35))],f),tgt,roll=path([(395,-4),(410,0),(446,2),(473,-3)],f)+rv*.5*math.sin(f*2.3),fs=11,lens=path([(395,34),(446,37),(462,34),(468,36),(485,78)],f)); PL.energy=60*(1-ss(395,402,f)); PL.color=(.8,.9,1); PLO.location=(1,-2,2)
        show(TT,f<474); tp=spring((f-396)/24,15,.42) if f>396 else 0; TT.location=(0,.52,-2.62*cd.lens/37); TT.scale=(max(.001,tp*(1-ss(466,473,f))),)*3; TT.rotation_euler=(R(-6),R(5*math.sin(f*.16)),R(3+2*math.sin(f*.2)))
MB_=[CAM,COW,HEAD,JAWE,BAL,PLUG,CARR,CB,TT]+[e for e,_ in CW]+[s for _,s in CW]+[s for _,s in VW]+GAS+SMK+EAR+[TL,BN]
