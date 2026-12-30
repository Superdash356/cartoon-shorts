"""performance helpers: eased tracks, springs, additive mocap"""
import math,random
from mathutils import Vector as V,Quaternion as Q
import bpy
def mj(u): return u*u*u*(10+u*(-15+6*u))
class Track:
    """(frame,value[,ease]) keys; minimum-jerk moves with holds; value float or tuple"""
    def __init__(s,*k): s.k=[(a[0],a[1] if isinstance(a[1],(tuple,list)) else (a[1],)) for a in k]; s.sc=not isinstance(k[0][1],(tuple,list))
    def __call__(s,f):
        k=s.k
        if f<=k[0][0]: v=k[0][1]
        elif f>=k[-1][0]: v=k[-1][1]
        else:
            for a,b in zip(k,k[1:]):
                if a[0]<=f<=b[0]: u=mj((f-a[0])/(b[0]-a[0])); v=tuple(x+(y-x)*u for x,y in zip(a[1],b[1])); break
        return v[0] if s.sc else v
class Spring:
    """second-order follow-through: f=speed (Hz) z=damping r=anticipation(<0)/snap(>1)"""
    def __init__(s,x0,f=3,z=.6,r=0): s.k1=z/(math.pi*f); s.k2=1/(2*math.pi*f)**2; s.k3=r*z/(2*math.pi*f); s.xp=tuple(x0); s.y=list(x0); s.v=[0]*len(x0)
    def __call__(s,x,dt=1/24):
        x=tuple(x); n=4; h=dt/n; xd=[(a-b)/dt for a,b in zip(x,s.xp)]
        for _ in range(n):
            for i in range(len(x)): s.y[i]+=h*s.v[i]; s.v[i]+=h*(x[i]+s.k3*xd[i]-s.y[i]-s.k1*s.v[i])/s.k2
        s.xp=x; return tuple(s.y)
def noise(f,seed,sp=.05): return .6*math.sin(f*sp*6.283+seed*1.7)+.3*math.sin(f*sp*13.1+seed*3.1)+.18*math.sin(f*sp*29+seed*5.3)
class Mocap:
    """Rocketbox clip as additive layer: per-bone world-delta relative to its first frame"""
    def __init__(s,path,bones=('Spine','Spine1','Spine2','Neck','Head')):
        old=set(bpy.data.objects); bpy.ops.wm.fbx_import(filepath=path); new=[o for o in bpy.data.objects if o not in old]; a=next(o for o in new if o.type=='ARMATURE'); s.b=bones; s.d=[]
        rng=a.animation_data.action.frame_range; s.n=int(rng[1]-rng[0]); sc=bpy.context.scene; cur=sc.frame_current; RT=a.matrix_world.to_quaternion(); F=Q((0,0,1),math.pi)
        nm={b.name.replace('Bip01 ',''):b.name for b in a.data.bones}; first=None
        for i in range(s.n+1):
            sc.frame_set(int(rng[0])+i); W={}
            for b in bones:
                pb=a.pose.bones[nm[b]]; W[b]=(F@RT@pb.matrix.to_quaternion())
            if first is None: first=W
            s.d.append({b:W[b]@first[b].inverted() for b in bones})
        sc.frame_set(cur)
        for o in new: bpy.data.objects.remove(o)
    def __call__(s,b,f,k=1.0,off=0):
        """local-ish delta: remove the parent's part so layers add per joint"""
        x=(f+off)%(2*s.n); x=2*s.n-x if x>s.n else x; i=int(x); u=x-i; j=min(i+1,s.n)
        g=lambda n:s.d[i][n].slerp(s.d[j][n],u); q=g(b); i0=s.b.index(b)
        if i0>0: q=g(s.b[i0-1]).inverted()@q
        return Q().slerp(q,min(1,k))
