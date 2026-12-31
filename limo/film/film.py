"""The Sunroof: shots, acting, cameras.  python film.py SHOT  (env F=frames, W, SPP, OUT)"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import world as WD; from world import *; from actor import *; from actor import R as _r
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'; bpy.context.preferences.edit.use_global_undo=False
import json
FPS=24; SHOT=sys.argv[1]; T=json.load(open(HERE+'/timing.json')); DUR=T['shots'][SHOT]['dur']; CUE=T['shots'][SHOT].get('cue',{}); NF=round(DUR*FPS)
rnd=random.Random(SHOT); mats(); sc=bpy.context.scene
LX=1.85; L,G,WH=limo(); L.location=(LX,0,0); CAB,DISCO,PL=cabin(L); W=country(tuple(T['shots'][SHOT].get('span',(-2,7)))); _,SUN,BG=sky()
GR=(0,.155,.57)       # groom root in the limo: feet dangle, belt line at the sunroof
O=bpy.data.objects; MOV=[]
def hide(o,h=True):
    for x in[o]+list(o.children_recursive): x.hide_render=h
def cutaway():
    for o in O:
        if o.name.startswith('nearside') or (o.name.split('.')[0] in('trim','belt','hdl','seam','mc','mg','ma','rail') and (o.matrix_world.translation.x if 0 else sum(v.co.x for v in o.data.vertices)/max(1,len(o.data.vertices)))<-.3 and o.parent==L): o.hide_render=True
    for x in PL: x.data.energy*=2.4
    l=bpy.data.lights.new('fill','AREA'); l.energy=55; l.size=1.6; l.color=(1,.80,.72); o=link(bpy.data.objects.new('fill',l),L); o.location=(-2.6,-.2,1.25); o.rotation_euler=(V((.4,0,1.0))-V(o.location)).to_track_quat('-Z','Y').to_euler()
# ------------------------------------------------------------------ people
class Clip:
    """absolute mocap pose of the arms and spine, as local deltas from the bind pose"""
    B=['Pelvis','Spine','Spine1','Spine2','Neck','Head','L Clavicle','L UpperArm','L Forearm','L Hand','R Clavicle','R UpperArm','R Forearm','R Hand']; C={}
    def __new__(c,n,rig):
        if n in c.C: return c.C[n]
        s=super().__new__(c); old=set(O); bpy.ops.wm.fbx_import(filepath=MOC+'/'+n+'.max.fbx'); new=[o for o in O if o not in old]; a=next(o for o in new if o.type=='ARMATURE'); rg=a.animation_data.action.frame_range; s.n=int(rg[1]-rg[0]); RT=a.matrix_world.to_quaternion(); F=Q((0,0,1),math.pi); nm={b.name.replace('Bip01 ',''):b.name for b in a.data.bones}; s.d=[]
        for i in range(0,s.n+1):
            sc.frame_set(int(rg[0])+i); D={b:(F@RT@a.pose.bones[nm[b]].matrix.to_quaternion())@rig.R0[b].inverted() for b in c.B}; s.d.append({b:(D[rig.P[b]].inverted() if rig.P[b] in D else Q())@D[b] for b in c.B})
        for o in new: bpy.data.objects.remove(o)
        c.C[n]=s; return s
    def __call__(s,b,f):
        x=f%(2*s.n); x=2*s.n-x if x>s.n else x; i=int(x); u=x-i; a,c=s.d[i][b],s.d[min(i+1,s.n)][b]; return a.slerp(c if a.dot(c)>=0 else -c,u)
class Man(Actor):
    def __init__(s,key,parent,loc,rz=0):
        super().__init__(Char(key),parent,loc,rz); s.key_=key; s.twin=None
    def key(s,k):
        s.g.write(k)
        if s.twin: s.twin.g.q=s.g.q; s.twin.g.hip=s.g.hip; s.twin.g.write(k)
def trim(ch,keep):
    me=ch.mesh.data; bm=bmesh.new(); bm.from_mesh(me); gi={g.index:g.name.replace('Bip01 ','') for g in ch.mesh.vertex_groups}; dl=bm.verts.layers.deform.verify()
    dom=lambda v:gi[max(v[dl].items(),key=lambda t:t[1])[0]] if len(v[dl]) else ''
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if not all(keep(v.co,dom(v)) for v in f.verts)],context='FACES'); bm.to_mesh(me); bm.free(); ch.K=me.shape_keys.key_blocks
FLOW=None
def flower(ch):
    global FLOW
    e=empty('flower'); m=mat('rose',(.80,.10,.22),.55); q=random.Random(1)
    for i in range(16):
        a=i*2.4; r=.004+i*.0011; vs=[(r*math.cos(a)+u*.013*math.cos(a+1.57)+w*.006*math.cos(a),r*math.sin(a)+u*.013*math.sin(a+1.57)+w*.006*math.sin(a),.016-.0008*i+w*.010) for w in(0,1) for u in(-1,-.3,.3,1)]; mesh('pt',vs,[(0,1,5,4),(1,2,6,5),(2,3,7,6)],m,e)
    mesh('lf',[(0,0,0),(.022,-.012,.002),(.034,.002,.0),(.018,.012,.002)],[(0,1,2,3)],MT['leaf'],e); bm_=BVHTree.FromPolygons([v.co for v in ch.mesh.data.vertices],[tuple(p.vertices) for p in ch.mesh.data.polygons]); h=bm_.ray_cast(V((-.095,.6,1.335)),V((0,-1,0))); e.location=h[0]+h[1]*.004; e.rotation_euler=h[1].to_track_quat('Z','Y').to_euler(); ch.child(e,'Spine2'); FLOW=e
def groomer(stripped=False,n=9000):
    m=Man('G',L,GR); h=groom(m.ch,hairmat('hairG',(.030,.019,.012)),n=n,length=.075,curl=3.0,style='messy',width=.0013); flower(m.ch)
    if stripped:
        t=Man('L',L,GR); arm=lambda b:any(k in b for k in('Arm','arm','Hand','Finger','Clavicle'))
        trim(m.ch,lambda c,b:c.z>.985 or arm(b)); trim(t.ch,lambda c,b:c.z<1.10 and not arm(b)); m.twin=t
        for v in t.ch.mesh.data.vertices:
            if v.co.z>.98: v.co.x*=.93; v.co.y=(v.co.y+.01)*.90-.01     # tuck under the jacket
        for kb in t.ch.K:
            for i,v in enumerate(t.ch.mesh.data.vertices):
                if v.co.z>.98: kb.data[i].co.x*=.93; kb.data[i].co.y=(kb.data[i].co.y+.01)*.90-.01
    return m
def fr(t,*k):
    """smooth keys: (time,value) pairs, value float or tuple"""
    if t<=k[0][0]: return k[0][1]
    if t>=k[-1][0]: return k[-1][1]
    for a,b in zip(k,k[1:]):
        if a[0]<=t<=b[0]:
            u=mj((t-a[0])/max(1e-6,b[0]-a[0])); return tuple(x+(y-x)*u for x,y in zip(a[1],b[1])) if isinstance(a[1],(tuple,list)) else a[1]+(b[1]-a[1])*u
def wob(t,s,hz=1.0): return .6*math.sin(t*hz*6.283+s*1.7)+.3*math.sin(t*hz*13.1+s*3.1)+.18*math.sin(t*hz*29+s*5.3)
lw=lambda p:V(p)+V((LX,0,0))       # limo to world
def bodyl(m,hip=(0,0,0),pel=(0,0,0),ch=(0,0,0),t=0):
    g=m.g; g.hip=V(hip); g.c={}; b=.7*wob(t,3,.35); g.set('Pelvis',eul(*pel)); 
    for n,k in(('Spine',.30),('Spine1',.35),('Spine2',.35)): g.set(n,eul((ch[0]+b)*k,ch[1]*k,ch[2]*k))
def hang(m,t,amp=1.0,hz=1.6):
    """dangling, kicking legs"""
    g=m.g
    for i,sd in enumerate('RL'): a=math.sin(t*hz*6.283+i*3.14+.4*math.sin(t*3)); b=math.sin(t*hz*6.283+i*3.14-1.1); g.set(f'{sd} Thigh',eul(-(12+30*a*amp),0,(4 if sd=='R' else -4))); g.set(f'{sd} Calf',eul(18+32*amp*(.5+.5*b))); g.set(f'{sd} Foot',eul(22))
def hand(m,sd,wrist,dirn,palm,elbow=None,curl=12,spread=0,thumb=(20,-10,8)):
    c=(curl,)*4 if not isinstance(curl,tuple) else curl; m.pose_hand(sd,V(wrist),V(dirn),V(palm),elbow=V(elbow) if elbow else None,curl=c,thumb=thumb)
def look(m,p,k=1.0,extra=(0,0,0),nz=.6,seed=1,lim=(72,48)): h=m.headang(V(p),lim); m.head(tuple(x*k for x in h),extra=extra,noise_=0); m.relock(); m.eyes(V(p))
def face(m,**k):
    F=dict(EyeBlink=0,EyeWide=0,EyeSquint=0,BrowInnerUp=0,BrowDown=0,BrowOuterUp=0,JawOpen=0,MouthSmile=0,MouthFrown=0,MouthStretch=0,MouthPress=0,CheekSquint=0,MouthFunnel=0,MouthPucker=0,NoseSneer=0,MouthLowerDown=0,MouthUpperUp=0); F.update(k); GN=dict(JawOpen=1.35,MouthStretch=1.35,BrowInnerUp=1.7,BrowDown=1.6,EyeWide=1.5,NoseSneer=1.4,MouthSmile=1.25,MouthFrown=1.5,BrowOuterUp=1.4,CheekSquint=1.3)
    if not hasattr(m,'sl'):
        m.sl=1
        for b in m.ch.K: b.slider_max=3
    m.ch.face(None,**{a:v*GN.get(a,1) for a,v in F.items()}); m.g.set('MJaw',eul(13*F['JawOpen'],0,0))
def scream(m,a,t): j=.5+.5*math.sin(t*9)+.2*math.sin(t*23); face(m,JawOpen=a*(.55+.22*j),MouthStretch=.55*a,EyeWide=.9*a,BrowInnerUp=.9*a,BrowOuterUp=.3*a,MouthFrown=.30*a,NoseSneer=.35*a,MouthLowerDown=.7*a,MouthUpperUp=.45*a)
def blinkv(t,*c): return max([0]+[1-abs((t-x)/.09) for x in c if abs(t-x)<.09])
CROWD=[]
def friends(drink=False,pants=False):
    S_=[('F1',(.44,.93,.22),92,'f_dancing_silly',0),('F2',(.44,-.74,.22),82,'f_dancing_affective',40),('F3',(.44,-1.42,.22),88,'m_dancing_cool',90),('F4',(-.30,-1.98,.22),0,'m_dancing_silly',20)]
    for k,p,rz,c,o in S_:
        m=Man(k,L,p,R(rz)); m.clip=Clip(c,m.g); m.off=o; CROWD.append(m)
def seat_dance(m,t,k=1.0,arms=True):
    """sits on the couch, upper body from the dance capture; hands stay under the ceiling"""
    f=t*30*1.0+m.off; g=m.g; g.hip=V((.02*math.sin(t*6.28*2.0),-.02-.06*(m.key_=='F4'),-.555-.075*(m.key_=='F4')-.012*(m.key_ in('F1','F3'))+.026*abs(math.sin(t*6.28*2.0)))); g.c={}
    for b in Clip.B:
        if b=='Pelvis': g.set(b,eul(-4,6*math.sin(t*6.28+m.off),4*math.sin(t*12.57+m.off))); continue
        if b in('L Hand','R Hand') or arms or 'Arm' not in b: g.set(b,Q().slerp(m.clip(b,f),k*(.55 if b.startswith('Spine') else 1)))
    base=m.w(V((0,0,0))); 
    for sd,x in(('R',.12),('L',-.12)): tap=.05*max(0,math.sin(t*12.57+(0 if sd=='R' else 3.14)+m.off)); m.leg(sd,m.w(V((x*(.55 if m.key_[0:2] in('F1','F2') else 1.15),.52+.03*math.sin(m.off),.105+tap))),m.M.to_3x3()@V((x*(.3 if m.key_[0:2] in('F1','F2') else 1.2),.4,1)),foot=eul(-8*tap/.05))
    B3=m.M.to_3x3(); st_={'F1':0,'F2':1,'F3':2,'F4':0}[m.key_]; g.set('Spine1',eul(4*math.sin(t*12.57+m.off),10*math.sin(t*6.28+m.off),9*math.sin(t*6.28+m.off))@g.q['Spine1'])
    for i_,sd in enumerate('RL'):
        s_=1 if sd=='R' else -1; b=math.sin(t*12.57+(0 if st_==2 else 3.14*i_)); c=math.sin(t*6.28+m.off)
        if st_==0: p,d_,pl,cu=V((s_*(.30+.05*b),.24,1.00+.09*b)),V((s_*.25,.25,1)),V((-s_*.2,1,0)),12       # hands up, waving
        elif st_==1: p,d_,pl,cu=V((s_*.20+.14*c,.34,.93+.07*b)),V((-s_*.3,.7,.7)),V((0,-.6,.8)) if 0 else V((-s_*1,0,.1)),(70,74,78,80)   # fist pumps
        else: p,d_,pl,cu=V((s_*.26+.10*c,.36+.05*b,.90+.10*b)),V((s_*.1,1,.35)),V((0,.2,-1)),(8,60,70,20)
        W_=m.M@p; hx=.05 if sd=='R' else .05; W_.z=min(W_.z,1.37); m.pose_hand(sd,W_,B3@d_,B3@pl,elbow=B3@V((s_*1,-.1,-.7)),curl=(cu,)*4 if isinstance(cu,int) else cu)
    face(m,MouthSmile=.8,JawOpen=.30+.22*math.sin(t*7+m.off),MouthUpperUp=.25,CheekSquint=.4,EyeSquint=.25,BrowOuterUp=.3,EyeBlink=blinkv((t+m.off*.13)%2.7,.8))
# ------------------------------------------------------------------ camera
CAM=link(bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))); sc.camera=CAM; CAM.data.sensor_fit='VERTICAL'; CAM.data.sensor_height=24; CAM.rotation_mode='QUATERNION'; CAM.data.clip_end=2500; CAM.data.clip_start=.02
def cam(p,q,fov=40,roll=0,shake=1.0,t=0,dof=None,world=False):
    p,q=V(p),V(q); 
    if not world: p,q=lw(p),lw(q)
    p=p+V((wob(t,1,.9),wob(t,2,1.1),wob(t,3,1.0)))*.006*shake; q=q+V((wob(t,4,1.3),wob(t,5,1.2),wob(t,6,1.4)))*.010*shake; CAM.location=p; CAM.rotation_quaternion=(q-p).to_track_quat('-Z','Y')@Q((0,0,1),R(roll+.25*shake*wob(t,8,.8))); CAM.data.lens=24/(2*math.tan(R(fov)/2)); CAM.data.dof.use_dof=dof is not None
    if dof: CAM.data.dof.aperture_fstop=dof[1]; CAM.data.dof.focus_distance=(V(dof[0]) + V((LX,0,0)) - p).length if not world else (V(dof[0])-p).length
SP=16.0
def drive(d,t):
    """slide the world by d metres, turn the wheels, bounce the car on its springs"""
    W.location=(0,-d,0); L.location=(LX+.004*wob(t,11,.5),0,.010*wob(t,12,1.3)); L.rotation_euler=(R(.18*wob(t,13,.9)),R(.35*wob(t,14,.7)),0)
    for w in WH: w.rotation_euler=(-d/.345,0,0)
    DISCO.rotation_euler=(0,0,t*2.2); 
    for i,x in enumerate(PL): x.data.energy=(16+10*math.sin(t*12.57+i*2.1))*(2.4 if CUT else 1)
CUT=False; MOV+=[W,L,CAM,G,DISCO]+WH
KF=[]  # extra per-half-frame hooks
def ch_glass(y): G.location=(0,y,ROOF+.030)
GOPEN,GSHUT=-.83,-.375    # glass panel positions (its front edge is .395 ahead of its origin)
exec(compile(open(HERE+'/shots.py').read(),'shots.py','exec'))
# ------------------------------------------------------------------ render
def main():
    S=SHOTS[SHOT]; pose=S(); r=sc.render; Wd=int(os.environ.get('W',1080)); r.resolution_x,r.resolution_y=Wd,round(Wd*16/9/2)*2; r.engine='CYCLES'; c=sc.cycles; c.samples=int(os.environ.get('SPP',28)); c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transparent_max_bounces=12; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False; r.use_persistent_data=True
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'; sc.view_settings.exposure=.35; r.image_settings.file_format='JPEG'; r.image_settings.quality=96; r.use_motion_blur=not os.environ.get('NOBLUR'); r.motion_blur_shutter=1.0; r.motion_blur_position='START'
    if os.environ.get('GPU'):
        P=bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type='CUDA'; P.refresh_devices(); [setattr(d,'use',d.type!='CPU') for d in P.devices]; c.device='GPU'
    out=os.environ.get('OUT',HERE+'/fr'); os.makedirs(out,exist_ok=True); F=os.environ.get('F'); a,b=0,NF; want=set(int(x) for x in F.split(',')) if F and '-' not in F else set(range(*[int(x) for x in F.split('-')])) if F else set(range(NF)); import time
    if r.use_motion_blur:
        L.rotation_mode='XYZ'
    for f in range(max(want)+1 if want else 0):
        go=f in want; p=f'{out}/{SHOT}_{f:04d}.jpg'; done=go and os.path.exists(p) and not F
        t0=time.time()
        for h in(0,1):
            t=(f+.5*h)/FPS; bpy.context.view_layer.update() if 0 else None; ACT.clear(); pose(t); 
            if go and not done:
                for m in ACT: m.key(h+1)
                for o in MOV: o.keyframe_insert('location',frame=h+1); o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=h+1); 
                for o in SC: o.keyframe_insert('scale',frame=h+1)
        if go and os.environ.get('HEADS') and CROWD:
            sc.frame_set(1); dg=bpy.context.evaluated_depsgraph_get(); bad=[]
            for m in CROWD:
                for o in [m.ch.mesh]+[x for x in m.ch.arm.children_recursive if x.type=='MESH' and x!=m.ch.mesh]:
                    e=o.evaluated_get(dg); me=e.to_mesh(); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); mw=np.array(e.matrix_world); co=co.reshape(-1,3)[[i for i,v in enumerate(o.data.vertices) if v.groups]].ravel() if o==m.ch.mesh and len(me.vertices)==len(o.data.vertices) else co; z=(co.reshape(-1,3)@mw[:3,:3].T+mw[:3,3])[:,2].max() if len(co) else 0; bad.append((round(float(z)-L.location.z,3),m.key_,o.name)); 
                    if os.environ.get('HEADS')=='2' and o==m.ch.mesh:
                        Zv=(co.reshape(-1,3)@mw[:3,:3].T+mw[:3,3])[:,2]; nn=len(o.data.vertices); idx=[i for i in np.argsort(-Zv)[:8]]; gi={g.index:g.name for g in o.vertex_groups}; print('FRAME',m.key_,len(me.vertices),nn,[(int(i),round(float(Zv[i]),2),[gi[g.group] for g in o.data.vertices[i].groups] if i<nn else None) for i in idx],np.percentile(Zv,[90,99,99.9]))
                    e.to_mesh_clear()
            print('FRAME',SHOT,f,'highest',sorted(bad)[-1],flush=True); continue
        if not go or done: continue
        sc.frame_set(1)
        if os.environ.get('DBG'):
            m=ACT[0]; pb=m.ch.arm.pose.bones; dg=bpy.context.evaluated_depsgraph_get(); ae=m.ch.arm.evaluated_get(dg)
            for n in('Pelvis','Spine2','L UpperArm','L Forearm','L Hand'): print('GRIP dbg',f,n,'scene',[round(x,3) for x in ae.matrix_world@ae.pose.bones[n].head],'solve(f+.5)',[round(x,3) for x in m.w(m.g.pos(n))])
            b=max([x for x in O['SWING'].children if x.name.startswith('bar')],key=lambda x:x.dimensions.x); e=b.evaluated_get(dg); c=sum((e.matrix_world@V(k) for k in b.bound_box),V((0,0,0)))/8; print('GRIP bar scene',[round(x,3) for x in c],'P',[round(x,3) for x in O['SWING'].evaluated_get(dg).matrix_world.translation],'d',e.parent.name)
            from rig import clip_report
            h_=m.g.H['L']; C0=m.g.palmcentre('L',.048,.0012); Dh=m.g.D('L Hand')[0]; print('GRIP wantcentre',[round(x,3) for x in m.w(m.g.pos('L Hand')+Dh@(C0-h_['w']))],'offs',[round(x,3) for x in (C0-h_['w'])],'d',[round(x,2) for x in h_['d']],'p',[round(x,2) for x in h_['p']],'a',[round(x,2) for x in h_['a']],'axis',[round(x,2) for x in m.M.to_3x3()@(Dh@h_['a'])])
            for sd in 'LR': print('GRIP contact(deepest mm, gaps mm)',sd,clip_report(m.ch,sd,c,V((1,0,0)),.048,dg))
            for n in('L Finger2','L Finger22','L Finger02'): print('GRIP',n,[round(x,3) for x in ae.matrix_world@ae.pose.bones[n].head])
            continue
        r.filepath=p[:-4]+'.part.jpg'; bpy.ops.render.render(write_still=True); os.replace(r.filepath,p); print('FRAME',SHOT,f,round(time.time()-t0,1),flush=True)
ACT=[]; SC=[]
def act(m,t):
    """start posing one person for this instant"""
    bpy.context.view_layer.update() if m not in ACT and not ACT else None
    m.begin(t*24); m.M=(M.Translation(V(L.location))@L.rotation_euler.to_matrix().to_4x4()@M.Translation(V(m.ch.arm.location))@m.ch.arm.rotation_euler.to_matrix().to_4x4()) if m.ch.arm.parent==L else (M.Translation(V(m.ch.arm.location))@m.ch.arm.rotation_euler.to_matrix().to_4x4()); m.I=m.M.inverted(); m.R=m.I.to_3x3(); ACT.append(m); return m
main()
