import bpy,math,random,os,numpy as np
from mathutils import Vector as V,Matrix as M,Quaternion as Q,Euler
from mathutils.bvhtree import BVHTree
import warnings; warnings.filterwarnings('ignore')
R=math.radians; S=None
def reset():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.fps=24; random.seed(4); return S
def ss(a,b,x): t=max(0,min(1,(x-a)/(b-a))) if a!=b else float(x>=a); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def spring(t,w=14,z=.35): return 0 if t<=0 else 1-math.exp(-z*w*t)*math.cos(w*math.sqrt(1-z*z)*t)
def link(o,parent=None):
    S.collection.objects.link(o)
    if parent: o.parent=parent
    return o
def empty(n,loc=(0,0,0),parent=None): o=link(bpy.data.objects.new(n,None),parent); o.location=loc; return o
def mat(n,col=(.8,.8,.8),rough=.5,metal=0,sss=0,trans=0,emit=0,coat=0,ior=1.45,sheen=0,alpha=1):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=(*col,1); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['IOR'].default_value=ior
    I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(.1,.05,.03); I['Transmission Weight'].default_value=trans; I['Coat Weight'].default_value=coat; I['Sheen Weight'].default_value=sheen; I['Alpha'].default_value=alpha
    if emit: I['Emission Color'].default_value=(*col,1); I['Emission Strength'].default_value=emit
    return m
class N:
    """tiny node helper"""
    def __init__(s,m): s.t=m.node_tree; s.b=s.t.nodes.get('Principled BSDF')
    def n(s,k,**p):
        o=s.t.nodes.new(k)
        for a,v in p.items(): setattr(o,a,v)
        return o
    def l(s,a,b): s.t.links.new(a,b)
    def ramp(s,fac,stops,interp='LINEAR'):
        r=s.n('ShaderNodeValToRGB'); r.color_ramp.interpolation=interp; e=r.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for x,(p,c) in zip(e,stops): x.position=p; x.color=(*c,1) if len(c)==3 else c
        s.l(fac,r.inputs[0]); return r.outputs[0]
    def mix(s,f,a,b):
        m=s.n('ShaderNodeMix',data_type='RGBA')
        for i,v in((0,f),(6,a),(7,b)):
            if hasattr(v,'links'): s.l(v,m.inputs[i])
            else: m.inputs[i].default_value=v if i==0 else (*v,1)
        return m.outputs[2]
    def math(s,op,a,b=0):
        m=s.n('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b)):
            if hasattr(v,'links'): s.l(v,m.inputs[i])
            else: m.inputs[i].default_value=v
        return m.outputs[0]
    def bump(s,h,st=.3,d=.02): return
    def bump_(s,h,st=.3,d=.02): b=s.n('ShaderNodeBump'); b.inputs['Strength'].default_value=st; b.inputs['Distance'].default_value=d; s.l(h,b.inputs['Height']); s.l(b.outputs[0],s.b.inputs['Normal'])
def mesh(n,vs,fs,m=None,parent=None,smooth=True):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in vs],[],fs); me.update()
    if smooth: me.shade_smooth()
    if m: me.materials.append(m)
    return link(bpy.data.objects.new(n,me),parent)
def prim(kind,n,m,loc=(0,0,0),scale=(1,1,1),rot=(0,0,0),parent=None,bevel=0,**k):
    getattr(bpy.ops.mesh,'primitive_'+kind+'_add')(**k); o=bpy.context.object; o.name=n; o.location=loc; o.scale=scale; o.rotation_euler=rot; o.data.materials.append(m)
    if parent: o.parent=parent
    if bevel:
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3
    o.data.shade_smooth()
    if bevel: o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def ball(n,m,loc=(0,0,0),r=(1,1,1),parent=None,rot=(0,0,0),seg=32): return prim('uv_sphere',n,m,loc,r if hasattr(r,'__len__') else (r,)*3,rot,parent,segments=seg,ring_count=seg//2)
def lathe(n,prof,m,parent=None,seg=48,cap=False):
    vs=[];fs=[]
    for r,z in prof:
        for i in range(seg): a=2*math.pi*i/seg; vs.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(seg): a=j*seg+i; b=j*seg+(i+1)%seg; fs.append((a,b,b+seg,a+seg))
    return mesh(n,vs,fs,m,parent)
def tube(n,pts,r,m,parent=None,res=12):
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=3; c.use_fill_caps=True; sp=c.splines.new('POLY' if len(pts)<3 else 'NURBS'); sp.points.add(len(pts)-1); sp.use_endpoint_u=True if len(pts)>2 else False
    for p,q in zip(sp.points,pts): p.co=(*q,1)
    if len(pts)>2: sp.order_u=min(4,len(pts)); sp.resolution_u=res
    c.materials.append(m); return link(bpy.data.objects.new(n,c),parent)
