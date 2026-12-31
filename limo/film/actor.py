import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from chars import *; from rig import *; from act import *
MOC=os.environ.get('MOC','/home/claude/rb/repo/Assets/Animations/all_animations_max_motextr_static')
_clips={}
def clip(n):
    if n not in _clips: _clips[n]=Mocap(MOC+'/m_'+n+'.max.fbx')
    return _clips[n]
def smooth(x): x=max(0,min(1,x)); return x*x*(3-2*x)
class Actor:
    def __init__(s,ch,parent,loc,rz=0):
        s.ch=ch; ch.arm.parent=parent; ch.arm.location=loc; ch.arm.rotation_mode='XYZ'; ch.arm.rotation_euler=(0,0,rz); s.g=Rig(ch); s.prev={}; s.log=[]; s.sp={}
    def begin(s,f):
        g=s.g; g.q={n:Q() for n in g.order}; g.hip=V((0,0,0)); g.c={}; s.f=f; s.held={}; s.M=s.ch.arm.matrix_world.copy(); s.I=s.M.inverted(); s.R=s.I.to_3x3()
    def a(s,p): return s.I@V(p)
    def d(s,v): return (s.R@V(v)).normalized()
    def w(s,p): return s.M@p
    def spring(s,k,x,*p):
        sc=not isinstance(x,(tuple,list)); x=(x,) if sc else tuple(x)
        if k not in s.sp: s.sp[k]=Spring(x,*p)
        r=s.sp[k](x); return r[0] if sc else r
    def body(s,hip=(0,0,0),pelvis=0,chest=(0,0,0),breath=1.0,off=0,cl='sit_chair_breathe_01',pyaw=0):
        g=s.g; g.hip=V(hip); g.c={}; b=clip(cl); c=chest; g.set('Pelvis',eul(p=pelvis,y=pyaw)); 
        g.set('Spine',eul(p=c[0]*.3,y=c[1]*.3+0,r=c[2]*.3)@b('Spine',s.f,breath,off)); g.set('Spine1',eul(p=c[0]*.35,y=c[1]*.35,r=c[2]*.35)@b('Spine1',s.f,breath,off)); g.set('Spine2',eul(p=c[0]*.35,y=c[1]*.35,r=c[2]*.35)@b('Spine2',s.f,breath,off))
    def eyepos(s): return (s.g.pos('LEye')+s.g.pos('REye'))/2
    def headang(s,tgt_w,lim=(72,48)):
        """yaw/pitch the head+neck need (relative to the chest) to face a world point"""
        g=s.g; Dn,_=g.D('Spine2'); e=g.D('Head')[1]+Dn@(((g.J['LEye']+g.J['REye'])/2)-g.J['Head']); v=Dn.inverted()@(s.a(tgt_w)-e)
        return max(-lim[1],min(lim[1],math.degrees(-math.atan2(v.z,math.hypot(v.x,v.y))))),max(-lim[0],min(lim[0],math.degrees(math.atan2(-v.x,v.y)))),0
    def head(s,h,extra=(0,0,0),noise_=.6,seed=1):
        g=s.g; h=[h[i]+extra[i]+noise_*noise(s.f,seed+i*3,.05) for i in range(3)]; g.set('Neck',eul(p=h[0]*.35,y=h[1]*.28,r=h[2]*.35)); g.set('Head',eul(p=h[0]*.65,y=h[1]*.72,r=h[2]*.65))
    def relock(s):
        """the shoulders hang off the neck bone: after a head turn put the hands back exactly where they were"""
        for sd,(W,D,el) in s.held.items(): s.g.arm(sd,W,D,elbow=s.d(el) if el is not None else None,prev=s.prev.get(sd))
    def eyes(s,tgt_w=None,ang=(0,0),k=1):
        g=s.g; y,p=ang
        if tgt_w is not None:
            d,_=g.D('Head'); v=d.inverted()@(s.a(tgt_w)-s.eyepos()); y=y*(1-k)+k*max(-32,min(32,math.degrees(math.atan2(-v.x,v.y)))); p=p*(1-k)+k*max(-24,min(22,math.degrees(math.atan2(v.z,math.hypot(v.x,v.y)))))
        y+=.5*noise(s.f,11,.09); p+=.4*noise(s.f,12,.08)
        for n in('LEye','REye'): g.set(n,eul(p=-p,y=y))
    def grip(s,sd,axis,r,c,palm,elbow=None,relax=0,k=1,slide=0,label=None):
        g=s.g; palm=s.best(sd,V(axis),r,V(c),V(palm),elbow,label or 'grip'); W,D,fq=g.grip(sd,s.d(axis),r,s.a(c),roll=s.d(palm),slide=slide,relax=0); s.prev[sd]=g.arm(sd,W,D,elbow=s.d(elbow) if elbow is not None else None,prev=s.prev.get(sd)); 
        if relax: fq={n:Q().slerp(q,1-relax) for n,q in fq.items()}
        s.held[sd]=(W,D,elbow); g.applyfingers(fq); s.log.append((s.f,sd,label or 'grip',round(g.last['err']*1000,1),round(g.last['tw']),round(g.last['sw']))); return W
    def pose_hand(s,sd,wrist,dirn,palm,elbow=None,curl=(12,12,14,16),mid=None,tip=None,thumb=(0,0,0),blend=None):
        """free hand. blend=(gripW,gripD,gripF,k) mixes from a previous grip"""
        g=s.g; h=g.H[sd]; D=(frame(s.d(dirn),s.d(palm))@frame(h['d'],h['p']).transposed()).to_quaternion(); W=s.a(wrist); fx=h['d'].cross(h['p']).normalized(); mid=mid or curl; tip=tip or [c*.7 for c in mid]; fq={}
        for i in(1,2,3,4):
            for n,a in(('',curl[i-1]),('1',mid[i-1]),('2',tip[i-1])): fq[f'{sd} Finger{i}{n}']=Q(fx,R(a))
        sg=1 if sd=='R' else -1; fq[f'{sd} Finger0']=Q(h['d'],R(thumb[0]*sg))@Q(h['a'],R(thumb[1]*sg)); fq[f'{sd} Finger01']=Q(fx,R(thumb[2])); fq[f'{sd} Finger02']=Q(fx,R(thumb[2]))
        s.arm_fq(sd,W,D,fq,elbow,free=True); return W,D,fq
    def arm_fq(s,sd,W,D,fq,elbow=None,free=False):
        g=s.g; e=s.d(elbow) if elbow is not None else None; n=g.arm(sd,W,D,elbow=e,prev=s.prev.get(sd))
        if free and g.last['sw']>42:
            f=g.D(f'{sd} Forearm')[0]; D=f.slerp(D if f.dot(D)>0 else -D,42/g.last['sw']); n=g.arm(sd,W,D,elbow=e,prev=s.prev.get(sd))
        s.prev[sd]=n; s.held[sd]=(W,D,elbow); g.applyfingers(fq)
    def mix(s,sd,g0,g1,k,elbow=None):
        """interpolate two hand states (W,D,fq) in armature space"""
        W=g0[0].lerp(g1[0],k); q1=g1[1].copy(); q1=-q1 if g0[1].dot(q1)<0 else q1; D=g0[1].slerp(q1,k); ks=set(g0[2])|set(g1[2]); fq={n:g0[2].get(n,Q()).slerp(g1[2].get(n,Q()),k) for n in ks}; s.arm_fq(sd,W,D,fq,elbow)
    def best(s,sd,axis,r,c,palm,elbow=None,tag='g'):
        """roll the hand round the object to the most comfortable human wrist angle, drifting smoothly over time"""
        ax=axis.normalized(); st=s.roll.setdefault((sd,tag),None) if hasattr(s,'roll') else None
        if not hasattr(s,'roll'): s.roll={}; st=None
        first=st is None or s.f-st[0]>2; cand=range(-100,101,10) if first and tag!='c' else (0,) if tag=='c' else [st[1]+d for d in((-7,-3.5,0,3.5,7) if tag!='noz' else (-22,-14,-7,0,7,14,22))]; b=None; keep=dict(s.g.q)
        for th in cand:
            p=Q(ax,R(th))@palm; W,D,_=s.g.grip(sd,s.d(ax),r,s.a(c),roll=s.d(p)); s.g.arm(sd,W,D,elbow=s.d(elbow) if elbow is not None else None,prev=s.prev.get(sd)); L=s.g.last; k=L['cost']+(L['err']*60)**2+.25*(th/60)**2
            if b is None or k<b[0]: b=(k,th,p)
        s.g.q=keep; s.g.c={}; s.roll[(sd,tag)]=(s.f,b[1]); return b[2]
    def gripstate(s,sd,axis,r,c,palm,slide=0,tag='gs',elbow=None):
        palm=s.best(sd,V(axis),r,V(c),V(palm),elbow,tag); return s.g.grip(sd,s.d(axis),r,s.a(c),roll=s.d(palm),slide=slide)
    def leg(s,sd,ankle,knee,foot=None): s.g.leg(sd,s.a(ankle),knee=s.d(knee),foot=foot)
    def key(s,f=None): s.g.write(s.f if f is None else f)
def _trans(s,sd,g0,g1,k,open_=.8,arc=(0,0,0),elbow=None):
    """hand travels from one hold to another: opens, arcs, closes"""
    o=math.sin(math.pi*max(0,min(1,k))); W=g0[0].lerp(g1[0],k)+s.R@V(arc)*o; q1=g1[1].copy(); q1=-q1 if g0[1].dot(q1)<0 else q1; D=g0[1].slerp(q1,k); ks=set(g0[2])|set(g1[2]); fq={n:g0[2].get(n,Q()).slerp(g1[2].get(n,Q()),k).slerp(Q(),open_*o) for n in ks}; s.arm_fq(sd,W,D,fq,elbow); s.log.append((s.f,sd,'move',round(s.g.last['err']*1000,1),round(s.g.last['tw']),round(s.g.last['sw'])))
Actor.trans=_trans
def fist_thumb(s,sd):
    """natural thumb: the pose it takes when the hand closes round something thin"""
    g=s.g; C0=g.palmcentre(sd,.014,.0012); f=g.fingers(sd,g.H[sd]['a'],.014,C0); return {k:v for k,v in f.items() if ' Finger0' in k}
Actor.fist_thumb=fist_thumb
