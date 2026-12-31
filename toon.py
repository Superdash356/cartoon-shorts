# cel shading: Cycles only supplies flat colour, sun shadow, normals, depth and object ids; the ink and paint happen here
import cv2,numpy as np,OpenEXR,bpy,os,time,math
def flat_materials():
    for m in bpy.data.materials:
        if not m.node_tree: continue
        b=m.node_tree.nodes.get('Principled BSDF')
        if not b: continue
        I=b.inputs; shiny=I['Coat Weight'].default_value>0 or I['Metallic'].default_value>.5; m['shiny']=shiny
        for k in('Coat Weight','Sheen Weight','Subsurface Weight','Metallic','Transmission Weight'):
            for l in list(I[k].links): m.node_tree.links.remove(l)
            I[k].default_value=0
        for l in list(I['Roughness'].links): m.node_tree.links.remove(l)
        I['Roughness'].default_value=.22 if shiny else 1; 
        for l in list(I['Specular IOR Level'].links): m.node_tree.links.remove(l)
        I['Specular IOR Level'].default_value=.5 if shiny else 0
def ids(groups,noline):
    """one id per object, shared inside fuzzy groups"""
    n=1; g={}
    for o in bpy.data.objects:
        if o.type not in('MESH','CURVE','FONT'): continue
        k=groups(o)
        if k is None: n+=1; o.pass_index=n+100
        elif k=='': o.pass_index=0
        else:
            if k not in g: g[k]=20000 if k=='ground' else (30000 if k.startswith('tuft') else 20001)+len(g)
            o.pass_index=g[k]
def setup(S,W,ss,spp):
    r=S.render; r.engine='CYCLES'; c=S.cycles; c.samples=spp; c.use_adaptive_sampling=False; c.use_denoising=False; c.max_bounces=0; c.diffuse_bounces=0; c.glossy_bounces=0; c.transmission_bounces=0; c.transparent_max_bounces=8; c.pixel_filter_type='BOX' if hasattr(c,'pixel_filter_type') else c.pixel_filter_type
    r.resolution_x,r.resolution_y=W*ss,W*16//9*ss; r.resolution_percentage=100; r.film_transparent=True; r.use_motion_blur=False; r.use_persistent_data=False
    v=S.view_layers[0]; v.use_pass_z=v.use_pass_normal=v.use_pass_object_index=v.use_pass_diffuse_color=v.use_pass_diffuse_direct=v.use_pass_emit=v.use_pass_glossy_direct=True; v.pass_alpha_threshold=.4
    im=r.image_settings
    if hasattr(im,'media_type'): im.media_type='MULTI_LAYER_IMAGE'
    im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='ZIPS'
def passes(p):
    with OpenEXR.File(p) as f: P={k.split('ViewLayer.')[-1]:v.pixels for q in f.parts for k,v in q.channels.items()}
    def g(n):
        if n in P: return P[n].astype(np.float32)
        ch=[P[n+'.'+s] for s in 'XYZ' if n+'.'+s in P]; return (ch[0] if len(ch)==1 else np.stack(ch,-1)).astype(np.float32)
    return P,g
def ink(p,W,ss,sky,th=1.0,tint=(.47,.50,.72)):
    P,g=passes(p); alb=g('Diffuse Color'); dd=g('Diffuse Direct').mean(-1); em=g('Emission'); gd=g('Glossy Direct').mean(-1); nm=g('Normal'); z=g('Depth'); ix=g('Object Index'); al=np.clip(P['Combined'][...,3].astype(np.float32),0,1)
    k=W*ss/1080; lit=np.clip((cv2.GaussianBlur(dd,(0,0),.8*ss)-.16)/.05,0,1)[...,None]; T=np.array(tint,np.float32); c=alb*(T+(1-T)*lit); sp=np.clip((cv2.GaussianBlur(gd,(0,0),.7*ss)-.55)/.12,0,1)[...,None]*lit; c=c+(1-c)*sp*.85; c=c+em
    z=np.where(al>.4,np.minimum(z,400),400.); ix=np.round(ix)
    def dil(m,r): r=max(1,int(round(r))); return cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))>0
    e1=np.zeros(z.shape,bool); e2=e1.copy(); zl=np.log(z)
    for ax in(0,1):
        a=[slice(None)]*2; b=[slice(None)]*2; a[ax]=slice(0,-1); b[ax]=slice(1,None); a,b=tuple(a),tuple(b); za,zb=z[a],z[b]; near=np.minimum(za,zb); jump=np.abs(zl[a]-zl[b]); on=near<60; nd=(nm[a]*nm[b]).sum(-1); diff=(ix[a]!=ix[b])&(ix[a]>0)&(ix[b]>0); d2=np.abs(zl[a]-zl[b])
        s=(jump>.045)&on&((ix[a]>0)|(ix[b]>0))&~((ix[a]==ix[b])&(ix[a]>=30000))&~(((ix[a]==20000)&(zb>=399))|((ix[b]==20000)&(za>=399))); i=(diff|((nd<.30)&(ix[a]<30000)))&(near<30)&(ix[a]>0)&(ix[b]>0); e1[a]|=s; e2[a]|=i
    near=cv2.erode(z.astype(np.float32),np.ones((5,5)))
    ln=(dil(e1&(near<11),3.0*k*th)|dil(e1&(near>=11),1.3*k)|dil(e2&(near<11),1.5*k*th)|dil(e2&(near>=11),.6*k)).astype(np.float32)[...,None]
    c=sky*(1-al[...,None])+c*(1 if True else 0)*np.minimum(1,al[...,None]*1); INK=np.array((.012,.010,.022),np.float32); c=c*(1-ln)+INK*ln
    c=cv2.resize(c,(W,W*16//9),interpolation=cv2.INTER_AREA); c=np.clip(c,0,1); c=np.where(c<=.0031308,12.92*c,1.055*c**(1/2.4)-.055); return (c*255+.5).astype(np.uint8)
def skyimg(cam,W,ss,flash=0):
    H=W*16//9; h,w=H*ss//4,W*ss//4; f=cam.data.lens/cam.data.sensor_height; y,x=np.mgrid[0:h,0:w]; X=(x/w-.5)*(w/h); Y=.5-y/h; R=np.array(cam.matrix_world.to_3x3()); D=np.stack([X,Y,-np.full_like(X,f)],-1)@R.T; D/=np.linalg.norm(D,axis=-1,keepdims=True); u=D[...,2]
    K=[-.1,.03,.16,.45]; C=np.array([(1.0,.80,.62),(1,.86,.70),(.46,.80,.93),(.10,.50,.88)]); return cv2.resize(np.stack([np.interp(u,K,C[:,i]) for i in range(3)],-1).astype(np.float32),(W*ss,H*ss),interpolation=cv2.INTER_LINEAR)
