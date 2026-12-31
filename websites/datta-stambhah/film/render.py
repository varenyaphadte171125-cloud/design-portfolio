"""Usage: python render.py stills|frames OUT WIDTH HEIGHT SAMPLES [start stop step]
       python render.py film OUT WIDTH HEIGHT SAMPLES PACE.json 727,728      single film frames, for spots the in-betweens cannot get right"""
import sys, os, time, bpy, scene
from math import *
from mathutils import Vector
import route

def setup(w, h, spp):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.max_bounces = 7; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transparent_max_bounces = 24; c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4; c.use_light_tree = True; c.seed = 3
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.use_persistent_data = True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 95

def shoot(pose, path):
    pos, tgt, lens, ev, k = pose
    cam = scene.CAM; cam.location = pos; cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    scene.hour(k); s = bpy.context.scene; s.view_settings.exposure = ev; s.render.filepath = path
    t = time.time(); bpy.ops.render.render(write_still=True); print('SHOT', os.path.basename(path), round(time.time() - t, 1), 's', flush=True)

if __name__ == '__main__':
    mode, out, w, h, spp = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); os.makedirs(out, exist_ok=True)
    t = time.time(); scene.build(); setup(w, h, spp); print('BUILT', round(time.time() - t, 1), len(bpy.data.objects), flush=True)
    if mode == 'stills':
        for n, p in route.STILLS.items():
            if len(sys.argv) < 7 or n in sys.argv[6].split(','): shoot(p, f'{out}/{n}.jpg')
    elif mode == 'film':
        import json; ts = json.load(open(sys.argv[6]))
        for n in map(int, sys.argv[7].split(',')):
            p = f'{out}/{n:04d}.jpg'
            if not os.path.exists(p): shoot(route.pose(ts[n]), p)
    else:
        a, b, st = map(int, sys.argv[6:9])
        for f in range(a, b, st):
            p = f'{out}/{f:04d}.jpg'
            if not os.path.exists(p): shoot(route.pose(route.at(f)), p)
