"""Pose engine: every joint is a world-aligned delta rotation; arms/legs solved analytically; fingers wrapped until contact."""
import math
from mathutils import Vector as V,Matrix as M,Quaternion as Q
import numpy as np
R=math.radians
def ax(a,deg): return Q(V(a),R(deg))
def eul(p=0,y=0,r=0):   # pitch forward/down +, yaw to the character's left +, roll to his right +   (facing +Y)
    return ax((0,0,1),y)@ax((1,0,0),-p)@ax((0,1,0),r)
def frame(a,n):         # orthonormal basis from primary a and secondary n
    a=a.normalized(); n=(n-a*n.dot(a)).normalized(); b=a.cross(n); return M((a,n,b)).transposed()
def linemin(P,o,d):     # nearest approach of a point cloud to a line
    q=P-np.array(o); d=np.array(d); return float(np.sqrt(np.maximum(((q-np.outer(q@d,d))**2).sum(1),0)).min())
def segseg(a,b,c,d):
    best=9.
    for i in range(5):
        p=a.lerp(b,i/4); u=d-c; t=max(0,min(1,(p-c).dot(u)/u.length_squared)); best=min(best,(p-c-u*t).length)
    return best
def segdist(a,b,o,d):   # distance from segment ab to infinite line (o,d) and closest param
    best=(9,None)
    for k in range(7):
        p=a.lerp(b,k/6); q=o+d*(p-o).dot(d); best=min(best,((p-q).length,k/6))
    return best
class Rig:
    def __init__(s,ch):
        s.ch=ch; a=ch.arm.data.bones; s.J={b.name:b.head_local.copy() for b in a}; s.T={b.name:b.tail_local.copy() for b in a}; s.P={b.name:(b.parent.name if b.parent else None) for b in a}
        s.R0={b.name:b.matrix_local.to_quaternion() for b in a}; s.order=[b.name for b in a]
        me=ch.mesh.data; gi={g.index:g.name for g in ch.mesh.vertex_groups}; by={}
        for v in me.vertices:
            for g in v.groups:
                if g.weight>.75: by.setdefault(gi[g.group].replace('Bip01 ',''),[]).append(v.co.copy())
        s.H={}; dom={}
        for v in me.vertices:
            if v.groups:
                g=max(v.groups,key=lambda g:g.weight); dom.setdefault(gi[g.group].replace('Bip01 ',''),[]).append(v.co.copy())
        s.sk={k:np.array([tuple(p) for p in q]) for k,q in dom.items() if ' Finger' in k or k.endswith(' Hand')}
        for sd in 'LR':
            f=lambda i,k='':s.J[f'{sd} Finger{i}{k}']; w=s.J[f'{sd} Hand']; d=(f(2)+f(3))/2-w; d.normalize(); a_=(f(1)-f(4)); a_=(a_-d*a_.dot(d)).normalized()
            p=d.cross(a_).normalized(); tip=s.T[f'{sd} Finger22']-f(2)
            if (tip.normalized()-d).dot(p)<0: p=-p
            kn=(f(1)+f(2)+f(3)+f(4))/4
            pts=by.get(f'{sd} Hand',[]); th=max([ (q-kn).dot(p) for q in pts if abs((q-kn).dot(d)+.02)<.03 and abs((q-kn).dot(a_))<.03] or [.018])
            rad={}
            for i in range(5):
                for k in('','1','2'):
                    n=f'{sd} Finger{i}{k}'; o=s.J[n]; e=s.end(n); u=(e-o).normalized(); ds=sorted(((q-o)-u*(q-o).dot(u)).length for q in by.get(n,[]) if 0<=(q-o).dot(u)<=(e-o).length); rad[n]=ds[int(len(ds)*.6)] if ds else .008
            s.H[sd]=dict(w=w,d=d,a=a_,p=p,kn=kn,palm=th,rad=rad)
        s.reset()
    def end(s,n):
        nx=n+'1' if n[-2]=='r' else n[:-1]+'2'
        if n[-2]!='r' and n[-1]=='2': return s.J[n]+(s.J[n]-s.J[n[:-1]+'1']).normalized()*(s.J[n]-s.J[n[:-1]+'1']).length*.92
        return s.J[nx]
    def reset(s): s.q={n:Q() for n in s.order}; s.hip=V((0,0,0)); s.root=M.Identity(4); s.dirty()
    def dirty(s): s.c={}
    def set(s,n,q): s.q[n]=q; s.c={}
    def D(s,n):
        if n not in s.c:
            p=s.P[n]
            if p is None: s.c[n]=(s.q[n].copy(),s.J[n]+s.hip)
            else: d,j=s.D(p); s.c[n]=(d@s.q[n],j+d@(s.J[n]-s.J[p]))
        return s.c[n]
    def pos(s,n,rest=None): d,j=s.D(n); return j if rest is None else j+d@(rest-s.J[n])
    def setD(s,n,d): p=s.P[n]; s.set(n,(s.D(p)[0].inverted() if p else Q())@d)
    # --- limbs (all targets in character/armature space)
    def limb(s,a,b,c,tgt,nrm,maxr=.992):
        A=s.D(a)[1]; u0=s.J[b]-s.J[a]; f0=s.J[c]-s.J[b]; l1,l2=u0.length,f0.length; v=tgt-A; L=min(v.length,(l1+l2)*maxr); v=v.normalized()
        ca=max(-1,min(1,(l1*l1+L*L-l2*l2)/(2*l1*L))); n=(nrm-v*nrm.dot(v)).normalized(); n0=u0.cross(f0).normalized()
        u=Q(n,-math.acos(ca))@v; el=A+u*l1; f=(A+v*L-el).normalized()
        Da=(frame(u,n)@frame(u0,n0).transposed()).to_quaternion(); Db=(frame(f,n)@frame(f0,n0).transposed()).to_quaternion(); return Da,Db,el,A+v*L,f
    def arm(s,sd,W,Dh,elbow=None,prev=None):
        """wrist to W with hand delta-rotation Dh. swivel chosen for a relaxed wrist and natural elbow"""
        a,b,c=f'{sd} UpperArm',f'{sd} Forearm',f'{sd} Hand'; sg=1 if sd=='R' else -1; A=s.D(a)[1]; v=(W-A).normalized(); side=V((sg,0,0)); pref=(elbow or V((sg*.45,-.25,-1))).normalized()
        f0=(s.J[c]-s.J[b]).normalized(); best=None
        base=v.orthogonal().normalized()
        for k in range(72):
            n=Q(v,k*math.tau/72)@base; Da,Db,el,w,f=s.limb(a,b,c,W,n); rel=Db.inverted()@Dh
            t=rel.x*f0.x+rel.y*f0.y+rel.z*f0.z; tw=2*math.atan2(t,rel.w); tw=(tw+math.pi)%math.tau-math.pi
            sw=(rel@Q(f0,-tw)).angle; sw=min(sw,math.tau-sw); ed=((el-A)-v*(el-A).dot(v)); ed=ed.normalized().dot(pref) if ed.length>1e-4 else 0
            cost=(max(0,abs(tw)-.6)*2.0)**2+(max(0,sw-.42)*3.0)**2+(1-ed)*getattr(s,'ew',.9)
            if prev is not None: cost+=.6*(1-n.dot(prev))
            if best is None or cost<best[0]: best=(cost,n,Da,Db,tw,sw,el)
        cost,n,Da,Db,tw,sw,el=best; u0=(s.J[b]-s.J[a]).normalized(); cl=s.D(s.P[a])[0]; ra=cl.inverted()@Da; tu=2*math.atan2(ra.x*u0.x+ra.y*u0.y+ra.z*u0.z,ra.w); tu=(tu+math.pi)%math.tau-math.pi; s.setD(a,Da@Q(u0,-tu*.55)); s.setD(b,Db@Q(f0,tw*.5)); s.setD(c,Dh); s.last=dict(cost=cost,tu=math.degrees(tu),n=n,tw=math.degrees(tw),sw=math.degrees(sw),el=el,err=(s.D(c)[1]-W).length); return n
    def leg(s,sd,ankle,knee=V((0,1,.25)),foot=None):
        a,b,c=f'{sd} Thigh',f'{sd} Calf',f'{sd} Foot'; A=s.D(a)[1]; v=(ankle-A).normalized(); k=(knee-v*knee.dot(v)).normalized(); n0=None
        for sg in(1,-1):
            n=v.cross(k)*sg; Da,Db,el,w,f=s.limb(a,b,c,ankle,n)
            if (el-(A+ankle)/2).dot(k)>0: break
        s.setD(a,Da); s.setD(b,Db); s.setD(c,foot or Q())
    # --- grips
    def grip(s,sd,axis,r,center,roll=0,slide=0.0,relax=0.0,thumb=True,tight=.0012):
        """wrap the hand round a cylinder (axis,r,center in armature space, axis = towards the index finger).
        returns wrist position, hand delta-rotation and the finger rotations; contact solved joint by joint"""
        h=s.H[sd]; axis=axis.normalized(); C0=s.palmcentre(sd,r,tight)+h['a']*slide
        F0=frame(h['a'],h['p']); 
        ref=roll if isinstance(roll,V) else None
        if ref is None: ref=Q(axis,R(roll))@axis.orthogonal()
        Dh=(frame(axis,ref)@F0.transposed()).to_quaternion(); W=center-Dh@(C0-h['w'])
        fq=s.fingers(sd,h['a'],r,C0,relax,thumb,tight); return W,Dh,fq
    def palmcentre(s,sd,r,tight):
        k=('pc',sd,round(r,4))
        if k in s.ch.fingers_cached: return s.ch.fingers_cached[k]
        h=s.H[sd]; P=s.sk[f'{sd} Hand']; kn=np.array(h['kn']); P=np.vstack([P[((P-kn)@np.array(h['d']))>-.062]]+[s.sk[f'{sd} Finger{i}'] for i in(1,2,3,4)]); b=h['kn']-h['d']*(.010+min(r,.02)*.35); o=0
        while linemin(P,b+h['p']*o,h['a'])<r+tight and o<.12: o+=.0005
        s.ch.fingers_cached[k]=b+h['p']*o; return s.ch.fingers_cached[k]
    def fingers(s,sd,axis,r,C0,relax=0,thumb=True,tight=.0012):
        key=(sd,round(r,4),round(relax,2),tuple(round(x,4) for x in C0))
        if key in s.ch.fingers_cached: return s.ch.fingers_cached[key]
        h=s.H[sd]; out={}; fpts={}; fx=h['d'].cross(h['p']).normalized()
        def chain(i,angs,pre=Q()):
            D=pre; pts=[s.J[f'{sd} Finger{i}']]; qs=[]
            for k,n in enumerate(('','1','2')):
                nm=f'{sd} Finger{i}{n}'; qk=(pre if k==0 else Q())@Q(F,angs[k]); D=qk if k==0 else D@qk; qs.append((nm,qk)); pts.append(pts[-1]+D@(s.end(nm)-s.J[nm]))
            return pts,qs
        for i in(1,2,3,4):
            seg0=(s.J[f'{sd} Finger{i}1']-s.J[f'{sd} Finger{i}']).normalized(); F=fx; angs=[0,0,0]; lim=[92,108,72]
            for k,n in enumerate(('','1','2')):
                rad=h['rad'][f'{sd} Finger{i}{n}']+tight; A=R((-14,-22,-18)[k]); good=A
                for st in range(0,241):
                    a_=A+R(lim[k]+12)*st/240; t=angs[:]; t[k]=a_
                    for z in range(k+1,3): t[z]=R((-14,-24,-20)[z])      # keep room for the joints still to close
                    pts,qq=chain(i,t); lim_in=False; D=Q()
                    for z in range(3):
                        D=D@qq[z][1]
                        if z<k: continue
                        nm=f"{sd} Finger{i}{('','1','2')[z]}"; mt=np.array(D.to_matrix()); PP=(s.sk[nm]-np.array(s.J[nm]))@mt.T+np.array(pts[z]); lim_in|=linemin(PP,C0,axis)<r+tight
                    if lim_in: break
                    good=a_
                angs[k]=good*(1-relax)
            pts,qs=chain(i,angs); out.update(qs); fpts[i]=pts
        if thumb:   # opposed thumb: search base swing, then close the two distal joints
            J0=s.J[f'{sd} Finger0']; rads=[h['rad'][f'{sd} Finger0{n}']+tight for n in('','1','2')]; best=None
            idx=[]
            D=Q(); 
            sgn=1 if sd=='R' else -1; u=(s.end(f'{sd} Finger0')-J0).normalized(); toC=(C0-J0); toC-=axis*toC.dot(axis); toC.normalize(); TP=[s.sk[f'{sd} Finger0{n}'] for n in('','1','2')]; TJ=[np.array(s.J[f'{sd} Finger0{n}']) for n in('','1','2')]
            def cost(p,fine=False,cap=9e9):
                a1,a2,a3,b1,b2=p; pre=Q(h['d'],R(a1*sgn))@Q(h['a'],R(a2*sgn))@Q(h['p'],R(a3)); F=(pre@u).cross(toC)
                if F.length<.05: return 1e9,None
                F.normalize(); F=pre.inverted()@F
                q=[pre,Q(F,R(b1)),Q(F,R(b2))]; qs=[(f'{sd} Finger0{n}',q[k]) for k,n in enumerate(('','1','2'))]; D=Q(); pts=[J0]; Ds=[]
                for k,(nm,qk) in enumerate(qs): D=D@qk; Ds.append(D); pts.append(pts[-1]+D@(s.end(nm)-s.J[nm]))
                c=0
                for k in range(3):
                    if fine: e=linemin((TP[k]-TJ[k])@np.array(Ds[k].to_matrix()).T+np.array(pts[k]),C0,axis)-r-tight
                    else: e=segdist(pts[k],pts[k+1],C0,axis)[0]-(r+rads[k])
                    c+=(500*max(0,-e))**2+(0,40,130)[k]**2*max(0,e)**2
                t=pts[3]-C0; t-=axis*t.dot(axis); c+=.5*(1-t.normalized().dot(h['p'])) if t.length>1e-5 else 0
                c+=(12*max(0,abs((pts[3]-h['kn']).dot(axis))-.052))**2+.10*(abs(a1)+abs(a2)+abs(a3))/60+.25*max(0,a1-65)/20+.25*max(0,abs(a2)-50)/20+.25*max(0,abs(a3)-30)/20
                if c<cap:
                    for fi in(1,2):
                        for z in range(3):
                            for tk in(1,2):
                                e=rads[tk]+h['rad'][f"{sd} Finger{fi}{('','1','2')[z]}"]-segseg(pts[tk],pts[tk+1],fpts[fi][z],fpts[fi][z+1]); c+=(330*max(0,e))**2
                return c,qs
            bc,bp=1e9,None
            for a1 in range(-30,75,12):
                for a2 in range(-50,60,12):
                    for a3 in(-25,0,25):
                        for b1 in(0,25,50):
                            for b2 in(0,30):
                                c,_=cost((a1,a2,a3,b1,b2),cap=bc)
                                if c<bc: bc,bp=c,(a1,a2,a3,b1,b2)
            rr=np.random.RandomState(4); bc,qs=cost(bp,True); best=(bc,qs); st=9.
            for it in range(900):
                if it%150==149: st*=.62
                q=list(np.array(bp)+rr.randn(5)*st); q[3]=min(70,max(-8,q[3])); q[4]=min(75,max(-8,q[4])); c,qs=cost(q,True,best[0])
                if c<best[0]: best=(c,qs); bp=q
            out.update(best[1])
        s.ch.fingers_cached[key]=out; return out
    def applyfingers(s,fq,k=1.0):
        for n,q in fq.items(): s.q[n]=Q().slerp(q,k) if k<1 else q
        s.c={}
    def write(s,f=None):
        """push pose to the armature (root matrix = object matrix)"""
        a=s.ch.arm
        for n in s.order:
            pb=a.pose.bones[n]; r=s.R0[n]; q=r.inverted()@s.q[n]@r; 
            if f is not None and pb.rotation_quaternion.dot(q)<0: q=-q
            pb.rotation_quaternion=q
            if f is not None and not n.endswith(('Lip','Brow','brow')): pb.keyframe_insert('rotation_quaternion',frame=f)
        p=a.pose.bones['Pelvis']; p.location=s.R0['Pelvis'].inverted()@s.hip
        if f is not None: p.keyframe_insert('location',frame=f)
def clip_report(ch,sd,axis_o,axis_d,r,dg=None):
    """true mesh test: how deep does the evaluated, skinned hand go into the cylinder (mm), and how many fingers touch it"""
    import bpy
    dg=dg or bpy.context.evaluated_depsgraph_get(); ev=ch.mesh.evaluated_get(dg); me=ev.to_mesh(); mw=ev.matrix_world; gi={g.index:g.name.replace('Bip01 ','') for g in ch.mesh.vertex_groups}; deep=0; near={}
    d=axis_d.normalized()
    for v,sv in zip(me.vertices,ch.mesh.data.vertices):
        g=max(sv.groups,key=lambda g:g.weight,default=None)
        if g is None: continue
        n=gi[g.group]
        if not(n.startswith(sd+' Finger') or n==sd+' Hand'): continue
        p=mw@v.co-axis_o; ds=(p-d*p.dot(d)).length-r; deep=max(deep,-ds); k=n.replace(sd+' ','')[:7]; near[k]=min(near.get(k,9),ds)
    ev.to_mesh_clear(); return round(deep*1000,1),{k:round(v*1000,1) for k,v in sorted(near.items())}
