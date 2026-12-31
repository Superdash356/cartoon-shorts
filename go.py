import toon
def grp(o):
    n=o.name.split('.')[0]; p=o; 
    if n in('gnd','road','ln','ds'): return 'ground'
    if n=='tf': return 'tuft'+str(o.parent.name if o.parent else '')
    if n in('ls','trd','gb','spb','sp') and o.parent and not o.parent.name.startswith('diner'): return n+o.parent.name
    if n in('smk','gas','twg'): return n
    if n=='c' and o.parent and o.parent.name.startswith('cld'): return ''
    if n in('hl','iris') or (o.type=='FONT' and o.data.size<.2): return ''
    return None
def go(F):
    W=int(os.environ.get('W',360)); SS_=int(os.environ.get('SS',2)); spp=int(os.environ.get('SPP',3)); OUT=os.environ.get('OUT',HERE+'o'); os.makedirs(OUT,exist_ok=True); toon.flat_materials(); toon.ids(grp,None); toon.setup(S,W,SS_,spp); BG.inputs[1].default_value=0; SUN.data.angle=0; SUN.data.color=(1,1,1); SUN.data.energy=math.pi; cd.dof.use_dof=False; PL.energy=0; tmp=f'/tmp/t{os.getpid()}.exr'
    for f in F:
        p=f'{OUT}/f{f:04d}.png'
        if os.path.exists(p) and not os.environ.get('RE'): continue
        t=time.time(); pose(f,f); PL.energy=0; fl.energy=0; S.frame_set(f); bpy.context.view_layer.update(); S.render.filepath=tmp; bpy.ops.render.render(write_still=True); t1=time.time(); im=toon.ink(tmp,W,SS_,toon.skyimg(CAM,W,SS_)); toon.cv2.imwrite(p,im[...,::-1]); print('FRAME',f,round(t1-t,1),round(time.time()-t1,1),flush=True)
if __name__=='__main__':
    a=sys.argv[1]; go([int(x) for x in a.split(',') if x] if ',' in a or '-' not in a else range(int(a.split('-')[0]),int(a.split('-')[1])+1))
