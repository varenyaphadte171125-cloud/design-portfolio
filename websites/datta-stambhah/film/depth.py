"""Depth of each frame, seen through the home's own windows and railings. The other flats' panes count as solid. Usage: python depth.py OUT WIDTH HEIGHT start stop step [glass]
With "glass" it saves the distance to the first pane instead, as 0000g.npy."""
import sys,os,time,bpy,scene,route
from render import setup
import numpy as np, OpenEXR
from mathutils import Vector
out,w,h,a,b,st=sys.argv[1],*map(int,sys.argv[2:7]); os.makedirs(out,exist_ok=True)
scene.build(); setup(w,h,1); s=bpy.context.scene; c=s.cycles
c.use_denoising=False; c.max_bounces=0; c.use_adaptive_sampling=False; c.pixel_filter_type='BOX'; c.filter_width=.01

first=sys.argv[7:]==['glass']; tail='g' if first else ''
G=(set() if first else {'glass','rail'})|{m.name for m in bpy.data.materials if m.name.startswith('fog')}
for me in bpy.data.meshes:                       # look through glass and mist
    if me.materials and all(m and m.name in G for m in me.materials):
        for o in bpy.data.objects:
            if o.data==me: o.hide_render=True
    elif any(m and m.name in G for m in me.materials): print('MIXED',me.name,[m.name for m in me.materials])
vl=s.view_layers[0]; vl.use_pass_z=True; vl.pass_alpha_threshold=0                      # any pane still showing counts, however clear
s.render.image_settings.media_type='MULTI_LAYER_IMAGE'; s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'
for f in range(a,b,st):
    p=f'{out}/{f:04d}{tail}.npy'
    if os.path.exists(p): continue
    t=time.time(); pos,tgt,lens,ev,k=route.pose(route.at(f)); cam=scene.CAM
    cam.location=pos; cam.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
    s.render.filepath=f'{out}/tmp{a}{tail}.exr'; bpy.ops.render.render(write_still=True)
    z=[q for q in OpenEXR.File(s.render.filepath).parts if 'Depth' in q.name()][0].channels['ViewLayer.Depth.Z'].pixels
    np.save(p,np.minimum(z,60000).astype('f4').reshape(h,w)); print('D',f,round(time.time()-t,1),float(z.min()),flush=True)
