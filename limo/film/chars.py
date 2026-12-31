import bpy,bmesh,math,random,os
from mathutils import Vector as V,Matrix as M,Quaternion as Q
from mathutils.bvhtree import BVHTree
RB=os.environ.get('RB','/home/claude/rb/repo/Assets/Avatars/'); TEX=os.environ.get('CHTEX',os.path.dirname(os.path.abspath(__file__))+'/tex/')
CAST=dict(
 G=dict(fbx='Professions/Business_Male_02/Export/Business_Male_02_facial.fbx',body='G_body',head='G_head',opacity='m008_opacity_color',id='m008'),
 L=dict(fbx='Professions/Sports_Male_04/Export/Sports_Male_04_facial.fbx',body='L_body',head='m026_head_color',id='m026'),
 F1=dict(fbx='Adults/Female_Party_02/Export/Female_Party_02_facial.fbx',body='F1_body',head='f022_head_color',opacity='f022_opacity_color',id='f022'),
 F2=dict(fbx='Adults/Female_Party_01/Export/Female_Party_01_facial.fbx',body='F2_body',head='f010_head_color',opacity='f010_opacity_color',id='f010'),
 F3=dict(fbx='Professions/Business_Male_05/Export/Business_Male_05_facial.fbx',body='F3_body',head='m016_head_color',id='m016'),
 F4=dict(fbx='Adults/Male_Adult_04/Export/Male_Adult_04_facial.fbx',body='F4_body',head='m006_head_color',opacity='m006_opacity_color',id='m006'))
def img(n,cs='sRGB'):
    i=bpy.data.images.load(TEX+n+('.jpg' if os.path.exists(TEX+n+'.jpg') else '.png'),check_existing=True); i.colorspace_settings.name=cs; return i
def pbr(name,color,ident,part,sss=0.0,alpha=False,rough=(.75,.42),leather=None,eye=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); n=t.nodes.new; L=t.links.new
    c=n('ShaderNodeTexImage'); c.image=img(color); L(c.outputs[0],b.inputs['Base Color'])
    np_=f'{ident}_{part}_normal'; sp=f'{ident}_{part}_specular'
    if (os.path.exists(TEX+np_+'.png') or os.path.exists(TEX+np_+'.jpg')) and not eye:
        k=n('ShaderNodeTexImage'); k.image=img(np_,'Non-Color'); nm=n('ShaderNodeNormalMap'); nm.inputs[0].default_value=.9 if part=='head' else 1.0; L(k.outputs[0],nm.inputs[1]); L(nm.outputs[0],b.inputs['Normal'])
        if part=='head':   # pores
            nz=n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=900; tc=n('ShaderNodeTexCoord'); L(tc.outputs['UV'],nz.inputs['Vector']); bp=n('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.001; L(nz.outputs[0],bp.inputs['Height']); L(nm.outputs[0],bp.inputs['Normal']); L(bp.outputs[0],b.inputs['Normal'])
    if (os.path.exists(TEX+sp+'.png') or os.path.exists(TEX+sp+'.jpg')) and not eye:
        k=n('ShaderNodeTexImage'); k.image=img(sp,'Non-Color'); mr=n('ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=.55; mr.inputs[3].default_value=rough[0]; mr.inputs[4].default_value=rough[1]; L(k.outputs[0],mr.inputs[0]); src=mr.outputs[0]
        if leather:
            q=n('ShaderNodeTexImage'); q.image=img(leather,'Non-Color'); mx=n('ShaderNodeMix'); L(q.outputs[0],mx.inputs[0]); L(src,mx.inputs[2]); mx.inputs[3].default_value=.38; src=mx.outputs[0]
        L(src,b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value=rough[1]
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(1,.32,.16); b.inputs['Subsurface Scale'].default_value=.006
    if eye: b.inputs['Roughness'].default_value=.12; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.02; b.inputs['Subsurface Weight'].default_value=.0
    if alpha: L(c.outputs[1],b.inputs['Alpha']); m.surface_render_method='DITHERED'; b.inputs['Roughness'].default_value=.55
    return m
def flat(n,c,r=.5,metal=0,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal
    for a,v in k.items(): b.inputs[a].default_value=v
    m.diffuse_color=(*c,1); return m
FINGERS={i:[f'Finger{i}',f'Finger{i}1',f'Finger{i}2'] for i in range(5)}
class Char:
    def __init__(s,key,name=None,scale=1.0):
        c=CAST[key]; s.key=key; s.name=name or key; old=set(bpy.data.objects)
        bpy.ops.wm.fbx_import(filepath=RB+c['fbx']); new=[o for o in bpy.data.objects if o not in old]
        s.arm=next(o for o in new if o.type=='ARMATURE'); s.mesh=next(o for o in new if o.type=='MESH')
        for o in new:
            o.animation_data_clear()
        s.arm.name=s.name+'_rig'; s.mesh.name=s.name+'_body'; a=s.arm
        a.rotation_mode='XYZ'
        for o in bpy.context.selected_objects: o.select_set(False)
        # face +Y, metres, applied scale
        a.matrix_world=M.Rotation(math.pi,4,'Z')@a.matrix_world
        a.select_set(True); s.mesh.select_set(True); bpy.context.view_layer.objects.active=a
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        a.select_set(False); s.mesh.select_set(False)
        s.pre='Bip01 '
        for b in a.data.bones: b.name=b.name.replace('Bip01 ','')
        for p in a.pose.bones: p.rotation_mode='QUATERNION'
        s.rest={b.name:b.matrix_local.copy() for b in a.data.bones}
        me=s.mesh.data; ident=c['id']; ms=[]
        for m in list(me.materials):
            n=m.name.split('.')[0]
            if 'head' in n: ms.append(pbr(s.name+'_skin',c['head'],ident,'head',sss=.18,rough=(.62,.40)))
            elif 'opacity' in n: ms.append(pbr(s.name+'_haircards',c['opacity'],ident,'opacity',alpha=True))
            elif 'helmet' in n: ms.append(pbr(s.name+'_helmet',c['helmet'],ident,'helmet',rough=(.4,.22)))
            else: ms.append(pbr(s.name+'_cloth',c['body'],ident,'body',sss=.0,leather=c.get('leather')))
        for i,m in enumerate(ms): me.materials[i]=m
        # wet eyes: polygons fully weighted to the eye bones
        eye=pbr(s.name+'_eye',c['head'],ident,'head',eye=True); me.materials.append(eye); ei=len(me.materials)-1
        gi={g.index:g.name for g in s.mesh.vertex_groups}; isE=[any(gi[g.group].endswith('Eye') and g.weight>.6 for g in v.groups) for v in me.vertices]
        s.eyev=[i for i,x in enumerate(isE) if x]
        for p in me.polygons:
            p.use_smooth=True
            if all(isE[i] for i in p.vertices): p.material_index=ei
        # mouth cavity and teeth get a little light of their own, so an open mouth is not a black hole
        hi=[i for i,m in enumerate(ms) if m.name.startswith(s.name+'_skin')][0]; mm=ms[hi].copy(); mm.name=s.name+'_mouth'; b=next(x for x in mm.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); ti=[x for x in mm.node_tree.nodes if x.type=='TEX_IMAGE' and 'normal' not in x.image.name and 'specular' not in x.image.name][0]; mm.node_tree.links.new(ti.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.55; b.inputs['Roughness'].default_value=.25; me.materials.append(mm); mi_=len(me.materials)-1; uv=me.uv_layers.active.data
        for p in me.polygons:
            if p.material_index==hi:
                u=sum((uv[l].uv for l in p.loop_indices),V((0,0)))/len(p.loop_indices)
                if u.x<.20 and u.y<.42: p.material_index=mi_
        s.K=me.shape_keys.key_blocks
        for k in s.K: k.value=0
        sd=s.mesh.modifiers.new('sub','SUBSURF'); sd.levels=0; sd.render_levels=1
        s.L_=a.data.bones
        s.fingers_cached={}
    def bone(s,n): return s.arm.pose.bones[n]
    def rh(s,n): return s.arm.data.bones[n].head_local.copy()
    def face(s,f=None,**kw):
        """ARKit names without prefix, Left/Right pairs when the side is omitted"""
        for k,v in kw.items():
            hit=[b for b in s.K if b.name.startswith('AK_') and (b.name[6:]==k or b.name[6:] in(k+'Left',k+'Right'))] or [b for b in s.K if b.name.startswith('AA_VI') and b.name.endswith('_'+k)] or [b for b in s.K if b.name==k]
            assert hit,k
            for b in hit:
                b.value=v
                if f is not None: b.keyframe_insert('value',frame=f)
    def child(s,o,bone='Head'):
        o.parent=s.arm; o.parent_type='BONE'; o.parent_bone=bone; b=s.arm.data.bones[bone]
        m=b.matrix_local.copy(); m.translation=b.tail_local; o.matrix_parent_inverse=m.inverted()
    def moustache(s,mat,n=520,seed=3,droop=.006,length=.021):
        """hair strands grafted into the face mesh, so they follow every lip shape and the skin weights"""
        rnd=random.Random(seed); me=s.mesh.data; up=[s.rh('LUpperlip'),s.rh('RUpperlip'),s.rh('MUpperLip'),s.rh('MNose')]
        zl=s.rh('MUpperLip').z; zn=s.rh('MNose').z
        basis=[v.co.copy() for v in me.vertices]
        bvh=BVHTree.FromPolygons(basis,[tuple(p.vertices) for p in me.polygons])
        me.materials.append(mat); mi=len(me.materials)-1
        bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); dl=bm.verts.layers.deform.verify(); sh=[bm.verts.layers.shape[k.name] for k in s.K]; BV=list(bm.verts)
        for i in range(n):
            u=rnd.uniform(-1,1); x=u*.031; band=.0085*(1-.45*abs(u)); z=zl+.0095+rnd.uniform(-.2,1)*band-.004*abs(u)**2
            hit=bvh.ray_cast(V((x,.3,z)),V((0,-1,0)))
            if not hit[0]: continue
            p,nr,fi,_=hit; near=min(me.polygons[fi].vertices,key=lambda q:(basis[q]-p).length); sv=BV[near]
            sx=1 if x>0 else -1; ln=length*rnd.uniform(.7,1.15)*(1-.25*abs(u)); w=.00055
            d1=(nr*.75+V((sx*(.35+.5*abs(u)),0,-.55))).normalized(); d2=(nr*.18+V((sx*(.55+.5*abs(u)),0,-1.0-droop*20*abs(u)))).normalized()
            pts=[p-nr*.0006,p+d1*ln*.30,p+d1*ln*.30+d2*ln*.40,p+d1*ln*.30+d2*ln*.75+V((sx*.001,-.0008,0))]; prev=None
            for k,q in enumerate(pts):
                ww=w*(1-k/3.4); side=V((0,0,1)).cross(nr).normalized(); ring=[]
                for a in range(3):
                    off=(side*math.cos(a*2.094)+nr*math.sin(a*2.094))*ww; v=bm.verts.new(q+off); v[dl].clear()
                    for g,wt in sv[dl].items(): v[dl][g]=wt
                    for li in range(len(sh)): v[sh[li]]=q+off+(sv[sh[li]]-sv[sh[0]])
                    ring.append(v)
                if prev:
                    for a in range(3): f=bm.faces.new((prev[a],prev[(a+1)%3],ring[(a+1)%3],ring[a])); f.material_index=mi; f.smooth=True
                prev=ring
        vals={k.name:k.value for k in s.K}; bm.to_mesh(me); bm.free(); s.K=me.shape_keys.key_blocks
def lib_mats():
    return dict(hair=flat('moustache_hair',(.022,.013,.009),.42),lens=flat('aviator_lens',(.012,.016,.012),.06,0,**{'Coat Weight':1.0}),gold=flat('gold_wire',(.78,.55,.25),.22,1),rubber=flat('goggle_rubber',(.02,.02,.022),.6),strap=flat('strap',(.05,.04,.035),.7),clear=flat('goggle_glass',(.75,.85,.9),.05,0,**{'Alpha':.18}))
def tube(name,pts,r,m,cyc=False,res=5):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; sp=c.splines.new('NURBS' if len(pts)>3 else 'POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=cyc
    if len(pts)>3: sp.order_u=3; sp.use_endpoint_u=not cyc
    for p,q in zip(sp.points,pts): p.co=(*q,1)
    c.materials.append(m); o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); return o
def aviators(ch,mt):
    e=(ch.rh('LEye')+ch.rh('REye'))/2; g=bpy.data.objects.new(ch.name+'_aviators',None); bpy.context.collection.objects.link(g); y=max(ch.mesh.data.vertices[i].co.y for i in ch.eyev)+.012; g.location=(e.x,y,e.z)
    for s in(-1,1):
        pts=[]
        for k in range(20):
            a=k*math.tau/20; r=1+.30*max(0,math.cos(a-math.radians(-62 if s>0 else -118)))**2
            pts.append(V((s*.0325+.0265*math.cos(a)*(.5+.5*r),-.10*(abs(s*.0325+.0265*math.cos(a)))**1.6,.0225*math.sin(a)*r-.004)))
        o=tube('rim',pts,.0009,mt['gold'],True); o.parent=g
        bm=bmesh.new(); ctr=bm.verts.new(sum(pts,V())/20+V((0,.0025,0))); vs=[bm.verts.new(p) for p in pts]
        for k in range(20): bm.faces.new((ctr,vs[k],vs[(k+1)%20])).smooth=True
        me=bpy.data.meshes.new('lens'); bm.to_mesh(me); bm.free(); me.materials.append(mt['lens']); q=bpy.data.objects.new('lens',me); bpy.context.collection.objects.link(q); q.parent=g
        t=tube('temple',[(s*.060,-.003,.006),(s*.0735,-.012,.007),(s*.078,-.05,.006),(s*.0785,-.092,.004),(s*.077,-.108,-.012)],.0011,mt['gold']); t.parent=g
    for z in(.007,.0145): t=tube('bridge',[(-.008,0,z),(-.003,.001,z+.001),(.003,.001,z+.001),(.008,0,z)],.0009,mt['gold']); t.parent=g
    ch.child(g); g['rest']=tuple(g.location); return g

def groom(ch,mat,n=5200,length=.045,curl=0,style='side',width=.0011,seed=1,thr=95):
    """real strand hair grown from the scalp area of the head texture; rides on the Head bone"""
    import numpy as np
    me=ch.mesh.data; rnd=random.Random(seed); im=[m for m in me.materials if m.name.startswith(ch.name+'_skin')][0].node_tree
    im=[x for x in im.nodes if x.type=='TEX_IMAGE' and 'normal' not in x.image.name and 'specular' not in x.image.name][0].image
    Wd,Ht=im.size; px=np.empty(Wd*Ht*4,np.float32); im.pixels.foreach_get(px); px=px.reshape(Ht,Wd,4); lum=(px[...,:3].mean(-1)*255)
    uv=me.uv_layers.active.data; skin=[i for i,m in enumerate(me.materials) if m.name.startswith(ch.name+'_skin')][0]
    me.calc_loop_triangles(); tris=[t for t in me.loop_triangles if t.material_index==skin]
    co=[v.co for v in me.vertices]; eye=(ch.rh('LEye')+ch.rh('REye'))/2; cen=V((0,ch.rh('Head').y+.015,eye.z+.02))
    good=[];ar=[]
    for t in tris:
        c=sum((co[i] for i in t.vertices),V())/3
        if c.z<eye.z-.075: continue
        good.append(t); ar.append(t.area)
    ar=np.cumsum(ar); bvh=BVHTree.FromPolygons(co,[tuple(t.vertices) for t in tris]); bm=bmesh.new(); made=0; tries=0
    CS=[]
    while made<n and tries<n*12:
        tries+=1; t=good[int(np.searchsorted(ar,rnd.random()*ar[-1]))]; a,b=rnd.random(),rnd.random()
        if a+b>1:a,b=1-a,1-b
        w=(1-a-b,a,b); p=sum((co[i]*k for i,k in zip(t.vertices,w)),V()); u=sum((uv[l].uv*k for l,k in zip(t.loops,w)),V((0,0)))
        if lum[int(u.y*Ht)%Ht,int(u.x*Wd)%Wd]>thr: continue
        if not(p.z>eye.z+.052 or (p.y<eye.y-.072 and abs(p.x)>.045) or p.y<eye.y-.12): continue
        nr=(p-cen).normalized(); top=max(0,min(1,(nr.z-.15)/.6)); cx=None
        if style!='side':
            near=[x for x in CS if (x[0]-p).length<.013]
            cx=min(near,key=lambda x:(x[0]-p).length) if near else None
            if cx is None: cx=(p.copy(),rnd.uniform(0,6.28),rnd.uniform(-.8,.8),rnd.uniform(.8,1.2)); CS.append(cx)
        side=V((0,-.55,-1)); side.x=.15*(1 if p.x>0 else -1)
        if style=='side': part=-.028; tp=V((1.0 if p.x>part else -1.0,.15,.05)); flow=tp.lerp(side,1-top)
        else: tp=V((p.x*7+cx[2],.50,.0)); flow=tp.lerp(side,1-top)
        flow=(flow-nr*flow.dot(nr)).normalized(); ln=length*rnd.uniform(.65,1.15)*(.42+.58*top if style=='side' else .75+.25*top); lift=(.42 if style=='side' else .55)*(.5+.5*top)
        q=p-nr*.001; ph=rnd.uniform(0,6.28) if cx is None else cx[1]+rnd.uniform(-.25,.25); seg=7 if cx is None else 10; pts=[q]; d=(nr*lift+flow*(1-lift*.4)).normalized()
        cl=flow.cross(nr); 
        for k in range(1,seg):
            x=k/(seg-1); d=(d*.72+flow*.40-V((0,0,1))*(.05 if style=='side' else .10)*x).normalized(); q=q+d*ln/(seg-1)
            if cx is not None: q=q.lerp(q-(p-cx[0])*.16*x,1)
            r=q+(cl*math.cos(ph+x*curl)+nr*math.sin(ph+x*curl))*(.0062 if curl else .0006)*min(1,x*1.6)
            h=bvh.find_nearest(r)
            if h[0] is not None:
                dn=(r-h[0]).dot(nr); mind=.0025+.004*top*min(1,x*2)*rnd.uniform(.4,1.3)
                if dn<mind: q=q+nr*(mind-dn); r=r+nr*(mind-dn)
            pts.append(r)
        prev=None
        for k,r in enumerate(pts):
            ww=width*(1-.85*(k/(seg-1))**2.2)*.5; tn=(pts[min(k+1,seg-1)]-pts[max(k-1,0)]).normalized(); sd=tn.cross(nr).normalized(); up=sd.cross(tn).normalized()
            rg=[bm.verts.new(r+sd*ww),bm.verts.new(r+up*ww*.6),bm.verts.new(r-sd*ww)]
            if prev:
                for a_ in range(2): bm.faces.new((prev[a_],prev[a_+1],rg[a_+1],rg[a_])).smooth=True
            prev=rg
        made+=1
    m=bpy.data.meshes.new(ch.name+'_hair'); bm.to_mesh(m); bm.free(); m.materials.append(mat); o=bpy.data.objects.new(ch.name+'_hair',m); bpy.context.collection.objects.link(o); ch.child(o)
    # drop the old alpha hair cards
    oi=[i for i,x in enumerate(ch.mesh.data.materials) if 'haircards' in x.name]
    if oi: 
        mm=ch.mesh.data.materials[oi[0]]; nt=mm.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
        for l in list(b.inputs['Alpha'].links): nt.links.remove(l)
        b.inputs['Alpha'].default_value=0
    return o
def hairmat(name,c,rough=.38):
    m=flat(name,c,rough); nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); g=nt.nodes.new('ShaderNodeNewGeometry'); mr=nt.nodes.new('ShaderNodeMix'); mr.data_type='RGBA'; ci=[i for i in mr.inputs if i.type=='RGBA']; ci[0].default_value=(*[x*.55 for x in c],1); ci[1].default_value=(*[min(1,x*1.6) for x in c],1); nt.links.new(g.outputs['Random Per Island'],mr.inputs[0]); nt.links.new([o for o in mr.outputs if o.type=='RGBA'][0],b.inputs['Base Color']); b.inputs['Anisotropic'].default_value=.6; return m
