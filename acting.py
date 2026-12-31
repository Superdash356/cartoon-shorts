def show(o,on):
    o.hide_render=not on
    for c in o.children_recursive: c.hide_render=not on
def SETV(o,v): o.default_value=v
def lids(E,op,gx=0,gz=0,low=None,sc=1):
    for e,g,(u,d) in E: e.scale=(sc,)*3; g.rotation_euler=(R(gz),0,R(gx)); u.rotation_euler.x=R(-88*op+4); d.rotation_euler.x=R(48*(op if low is None else low)-2)
def blink(f,*fr): return min([1]+[abs(f-x)/2.2 for x in fr])
def cow(f,pos=(0,0,0),rot=0,pit=0,yaw=0,hp=0,hy=0,hr=0,jaw=0,op=.8,gx=0,gz=0,bul=0,ear=0,win=0,legs=True,tail=0,sq=1,tongue=0,low=None,bl=(),hs=1,bell=0):
    """whole-body acting; hy turns the head to camera"""
    COW.location=pos; COW.rotation_euler=(0,0,R(rot)); COW.scale=(1/math.sqrt(sq),1/math.sqrt(sq),sq); n='body' if legs else 'bodyn'; show(BD['body'],legs); show(BD['bodyn'],not legs); o=BD[n]; o.data.vertices.foreach_set('co',swell(bend(BASE[n],pit,yaw,bul),bl).astype(np.float32).ravel()); o.data.update()
    H=bend(np.array([HP[:]]),pit,yaw)[0]; HEAD.location=H; HEAD.rotation_mode='QUATERNION'; HEAD.rotation_quaternion=Q((0,0,1),R(yaw))@Q((0,1,0),R(pit))@Q((0,0,1),R(90+hy))@Q((1,0,0),R(hp))@Q((0,1,0),R(hr)); JAWE.rotation_euler=(R(30*jaw),0,0); JAWE.location=(0,-.05,-.20-.015*jaw); TG.scale=(.095,.20*(1+.5*tongue),.030); TG.location=(0,-.24-.10*tongue,-.02-.015*tongue); lids(EY,op,gx,gz,low)
    HEAD.scale=(hs,)*3; BELL.rotation_euler=(0,R(-bell),0)
    EAR[0].rotation_euler=(0,R(-14-ear),R(10)); EAR[1].rotation_euler=(0,R(14+ear),R(-10)); nk=bend(np.array([[.86,0,1.45],[.98,0,1.60]]),pit,yaw); d=V(nk[1]-nk[0]); BN.location=nk[0]; BN.rotation_mode='QUATERNION'; BN.rotation_quaternion=d.to_track_quat('Z','X')@Q((0,0,1),math.pi); TL.rotation_euler=(R(tail),0,0); SETV(WIN,win); ins=win>0; show(LIN,ins); bi=int(f*.5)%12; [show(b,ins and i==bi) for i,b in enumerate(BRW)]
    HB.node_tree.nodes['Principled BSDF']
def swell(P,bl):
    for c,r,a in bl:
        d=P-np.array(c); q=np.linalg.norm(d,axis=1,keepdims=True)+1e-6; P=P+d/q*a*np.exp(-(q/r)**2)*np.clip(q/(r*.35),0,1)
    return P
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
def headM(): return COW.matrix_basis@M.LocRotScale(HEAD.location,HEAD.rotation_quaternion,HEAD.scale)
def mp(x=0,y=-.56,z=-.21): return headM()@V((x,y,z))
def base_state(cowon=True,car=False,stove=False,cw=False,plug=False,bal=False):
    allcow(cowon); guts(0,False); show(CARR,car); show(STV,stove); [show(e,False) for e in FLM+BIG] ; [show(e,cw) for e,_ in CW]; show(PLUG,plug); show(BAL,bal); [show(o,False) for o in GAS+SMK+ARC]; show(TT,False); PL.energy=0; fl.energy=0; SETV(WIN,0); [show(e,False) for e in XF]; show(DN,True); WORLD.location=(0,0,0)
