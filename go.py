def go(F):
    W=int(os.environ.get('W',360)); spp=int(os.environ.get('SPP',8)); OUT=os.environ.get('OUT',HERE+'o'); os.makedirs(OUT,exist_ok=True); r=S.render; r.engine='CYCLES'; c=S.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.06; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_quality=os.environ.get('DQ','FAST'); c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=6; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=3; r.use_persistent_data=False
    r.resolution_x,r.resolution_y=W,W*16//9; r.resolution_percentage=100; r.image_settings.file_format='JPEG'; r.image_settings.quality=95; S.view_settings.view_transform='Khronos PBR Neutral'; mb=W>=700; r.use_motion_blur=mb; r.motion_blur_shutter=.45
    MBO=MB_
    for f in F:
        p=f'{OUT}/f{f:04d}.jpg'
        if os.path.exists(p) and os.path.getsize(p)>9000 and not os.environ.get('RE'): continue
        t=time.time()
        if mb:
            for o in MBO: o.animation_data_clear()
            X={}
            for d in(-.5,.5):
                pose(f+d,f)
                for o in MBO:
                    if o.hide_render: continue
                    for a in('location','scale','rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler'): o.keyframe_insert(a,frame=f+d)
            pose(f,f); S.frame_set(f)
        else: pose(f,f); S.frame_set(f)
        r.filepath=p+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.jpg',p); print('FRAME',f,round(time.time()-t,1),flush=True)
if __name__=='__main__':
    a=sys.argv[1]; go([int(x) for x in a.split(',')] if ',' in a or '-' not in a else range(int(a.split('-')[0]),int(a.split('-')[1])+1))
