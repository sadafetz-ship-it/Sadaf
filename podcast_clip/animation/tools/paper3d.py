"""Render a 3D paper sheet (bend + 3D motion + motion blur) as an RGBA PNG sequence for Remotion.

blender -b -P tools/paper3d.py -- config.json

config: {
  "tex": "path/with/%03d.png" or "single.png",   texture (image sequence if it has %),
  "rect": [left, top, width, height],             rest placement in the 1080x1920 frame (px),
  "frames": N, "out": "dir/", "samples": 1,
  "keys": [[f, {"dx":px,"dy":px,"rx":deg,"ry":deg,"rz":deg,"bend":deg,"s":scale}], ...]  (missing = 0 / 1),
  "pivot": [u, v]  pivot of rotation in the sheet, 0..1 from the top-left (default centre),
  "bend_axis": "Y" (curl across the width) or "X" (curl across the height),
  "light": 1.0, "shutter": 0.5
}
Keys are interpolated with Bezier ease (Blender default), so every move eases in/out.
"""
import bpy, json, sys, math, os

cfg = json.load(open(sys.argv[sys.argv.index('--') + 1]))
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = 'BLENDER_EEVEE_NEXT'
S.render.resolution_x, S.render.resolution_y = 1080, 1920
S.render.film_transparent = True
S.render.image_settings.file_format = 'PNG'
S.render.image_settings.color_mode = 'RGBA'
S.view_settings.view_transform = 'Standard'
S.render.use_motion_blur = True
S.render.motion_blur_shutter = cfg.get('shutter', 0.5)
S.eevee.taa_render_samples = cfg.get('samples', 16)
S.frame_start, S.frame_end = 0, cfg['frames'] - 1
S.render.fps = 30

# camera: 1 px = U world units at the sheet plane (distance D)
D = 10.0
cam_data = bpy.data.cameras.new('cam'); cam_data.sensor_fit = 'VERTICAL'; cam_data.sensor_height = 36; cam_data.lens = 50
cam = bpy.data.objects.new('cam', cam_data); S.collection.objects.link(cam); S.camera = cam
cam.location = (0, -D, 0); cam.rotation_euler = (math.radians(90), 0, 0)
U = (D * 36 / 50) / 1920.0
if cfg.get('fstop'):  # depth of field focused on the rest plane: near = out of focus (like a real lens)
    cam_data.dof.use_dof = True; cam_data.dof.focus_distance = D; cam_data.dof.aperture_fstop = cfg['fstop']

L, T, Wp, Hp = cfg['rect']
w, h = Wp * U, Hp * U
cx, cz = (L + Wp / 2 - 540) * U, -(T + Hp / 2 - 960) * U
pu, pv = cfg.get('pivot', [0.5, 0.5])

# pivot empty (all motion), sheet child offset so the pivot sits at the right spot
piv = bpy.data.objects.new('pivot', None); S.collection.objects.link(piv)
px0, pz0 = cx + (pu - 0.5) * w, cz - (pv - 0.5) * h
piv.location = (px0, 0, pz0)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=96, y_subdivisions=64, size=1)
sheet = bpy.context.object
sheet.scale = (w, h, 1)
bpy.ops.object.transform_apply(scale=True)
# stand the grid up facing the camera and bake it, so the bend modifier works on the XZ plane
sheet.rotation_euler = (math.radians(90), 0, 0); bpy.ops.object.transform_apply(rotation=True)
sheet.parent = piv
sheet.location = ((0.5 - pu) * w, 0, (pv - 0.5) * h)

bend = sheet.modifiers.new('bend', 'SIMPLE_DEFORM'); bend.deform_method = 'BEND'
bend.deform_axis = {'Y': 'Z', 'X': 'X'}[cfg.get('bend_axis', 'Y')]  # 'Y' = curl around the vertical axis, edges bend away from camera; bend.angle = 0
sheet.modifiers.new('sub', 'SUBSURF').levels = 1

# material: paper texture, soft matte
mat = bpy.data.materials.new('paper'); mat.use_nodes = True
nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
img_node = nt.nodes.new('ShaderNodeTexImage')
tex = cfg['tex']
if '%' in tex:
    first = tex % 0
    im = bpy.data.images.load(first); im.source = 'SEQUENCE'
    img_node.image = im
    img_node.image_user.frame_duration = cfg['frames']; img_node.image_user.frame_start = 1; img_node.image_user.frame_offset = -1
    img_node.image_user.use_auto_refresh = True
else:
    img_node.image = bpy.data.images.load(tex)
nt.links.new(img_node.outputs['Color'], bsdf.inputs['Base Color'])
nt.links.new(img_node.outputs['Alpha'], bsdf.inputs['Alpha'])
bsdf.inputs['Roughness'].default_value = 0.85
bsdf.inputs['Specular IOR Level'].default_value = 0.2
# keep the texture's own colours readable: add a little emission of the same texture
nt.links.new(img_node.outputs['Color'], bsdf.inputs['Emission Color'])
bsdf.inputs['Emission Strength'].default_value = 0.55
mat.surface_render_method = 'DITHERED'
sheet.data.materials.append(mat)

# lights: soft key from top-left front + fill
k = cfg.get('light', 1.0)
for name, loc, energy, size in [('key', (-3, -6, 5), 900 * k, 6), ('fill', (4, -6, -1), 300 * k, 8)]:
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size
    lo = bpy.data.objects.new(name, ld); S.collection.objects.link(lo); lo.location = loc
    c = lo.constraints.new('TRACK_TO'); c.target = piv

# keyframes
for f, kv in cfg['keys']:
    piv.location = (px0 + kv.get('dx', 0) * U, kv.get('dz', 0) * U, pz0 - kv.get('dy', 0) * U)
    piv.rotation_euler = (math.radians(kv.get('rx', 0)), math.radians(kv.get('ry', 0)), math.radians(kv.get('rz', 0)))
    s = kv.get('s', 1); piv.scale = (s, s, s)
    bend.angle = math.radians(kv.get('bend', 0))
    piv.keyframe_insert('location', frame=f); piv.keyframe_insert('rotation_euler', frame=f); piv.keyframe_insert('scale', frame=f)
    bend.keyframe_insert('angle', frame=f)

# optional render crop (px box [l,t,w,h]) -- full-size frame, transparent outside
b = cfg.get('border')
if b:
    S.render.use_border = True; S.render.use_crop_to_border = False
    S.render.border_min_x = max(0, b[0] / 1080); S.render.border_max_x = min(1, (b[0] + b[2]) / 1080)
    S.render.border_max_y = min(1, 1 - b[1] / 1920); S.render.border_min_y = max(0, 1 - (b[1] + b[3]) / 1920)

# per-frame keys sampled from one smooth curve: interpolate linearly between them (no ease at every key)
if cfg.get('linear'):
    for o in (piv, sheet):
        ad = o.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

out = cfg['out']; os.makedirs(out, exist_ok=True)
S.render.filepath = os.path.join(out, 'f')
only = cfg.get('only')
if only is not None:
    for f in only:
        S.frame_set(f); S.render.filepath = os.path.join(out, f'f{f:04d}'); bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
