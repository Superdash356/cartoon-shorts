import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from base import *; import base
S=base.reset(); HERE=os.path.dirname(os.path.abspath(__file__))+'/'; rnd=random.Random(5)
def L(a,b,t): return a+(b-a)*t
def h(i,k=0): return (math.sin(i*127.1+k*311.7)*43758.5453)%1
def path(K,f):
    """smooth keys (f,value...)"""
    if f<=K[0][0]: return K[0][1]
    for a,b in zip(K,K[1:]):
        if f<=b[0]:
            t=ss(a[0],b[0],f); x,y=a[1],b[1]; return tuple(L(p,q,t) for p,q in zip(x,y)) if isinstance(x,tuple) else L(x,y,t)
    return K[-1][1]
def load(n,m,parent=None,loc=(0,0,0),share=None):
    if share: o=bpy.data.objects.new(n,share.data)
    else:
        d=np.load(f'{HERE}geo/{n}.npz'); v,F=d['v'],d['f']; me=bpy.data.meshes.new(n); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype=np.int32)); me.update(calc_edges=True)
        for k in d.files:
            if k in 'vf': continue
            a=me.attributes.new(k,'FLOAT','POINT'); a.data.foreach_set('value',d[k])
        me.shade_smooth(); me.materials.append(m); o=bpy.data.objects.new(n,me)
    link(o,parent); o.location=loc; return o
def att(k,n): return k.n('ShaderNodeAttribute',attribute_name=n).outputs['Fac']
def step(k,x,a,b): r=k.n('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; k.l(x,r.inputs[0]); r.inputs[1].default_value=a; r.inputs[2].default_value=b; return r.outputs[0]
def noise(k,sc,det=3,out=0): return val(k,.5)
def noise_(k,sc,det=3,out=0): z=k.n('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=sc; z.inputs['Detail'].default_value=det; tc=k.n('ShaderNodeTexCoord'); k.l(tc.outputs['Object'],z.inputs[0]); return z.outputs[out]
def val(k,v): o=k.n('ShaderNodeValue'); o.outputs[0].default_value=v; return o.outputs[0]
blk=mat('blk',(.01,.01,.012),.1,coat=1); eyew=mat('eyew',(.96,.96,.94),.08,coat=1); iris=mat('iris',(.10,.045,.015),.25,coat=1)
def eyes(parent,x,y,z,r,lidm,irm):
    q=[]
    for s in(-1,1):
        e=empty('eye',(x+s*r*1.12,y,z),parent); ball('ew',eyew,(0,0,0),r,e); g=empty('gz',parent=e); prim('cylinder','ir',irm,(0,-r*.965,0),(r*.50,r*.50,r*.05),(R(90),0,0),g,vertices=48); prim('cylinder','pu',blk,(0,-r*1.0,0),(r*.24,r*.24,r*.05),(R(90),0,0),g,vertices=32); ball('hl',mat('hl',(1,1,1),.2,emit=3),(-r*.2,-r*1.03,r*.2),r*.09,g,seg=12)
        lids=[]
        for up in(1,-1):
            vs=[];n=24;m_=10
            for j in range(m_+1):
                for i in range(n+1): a=math.pi*i/n; b=math.pi/2*j/m_; rr=r*1.07; vs.append((-rr*math.cos(a),-rr*math.sin(a)*math.cos(b),up*rr*math.sin(a)*math.sin(b)))
            o=mesh('lid',vs,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m_) for i in range(n)],lidm,e); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=r*.09; lids.append(o)
        q.append((e,g,lids))
    return q
