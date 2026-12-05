"""Render Rhino-'Arctic'-style views of a Purini operation model.

Usage:
  python3 render_views.py MODEL.3dm OUT_DIR [--size 1536] [--samples 24]
         [--views all|P0_disegno,...] [--override views.json]
"""
import argparse, json, math, os, sys
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rhino_to_blend import load_3dm  # noqa: E402

DEFAULT_VIEWS = {
    'P0_disegno':                 None,
    'P0b_frontale_prospettiva':   {'twopt': True, 'azimuth': 0,   'eye': 0.3,  'lens': 35},
    'P1_frontale_basso':          {'twopt': True, 'azimuth': 30,  'eye': 0.03, 'lens': 24},
    'P2_retro_basso':             {'twopt': True, 'azimuth': 210, 'eye': 0.03, 'lens': 24},
    'P3_laterale_basso':          {'twopt': True, 'azimuth': 290, 'eye': 0.03, 'lens': 24},
    'A1_assonometria':            {'persp': False, 'dir': (-1.0, -1.0, 0.82), 'focus': (0.5, 0.5, 0.5), 'zoom': 1.0},
    'A2_assonometria_closeup':    {'persp': False, 'dir': (-1.0, -1.0, 0.82), 'focus': (0.35, 0.4, 0.75), 'zoom': 0.42},
}


def setup_scene(size, samples=24):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 3
    s.render.resolution_x = s.render.resolution_y = size
    s.view_settings.view_transform = 'Standard'
    s.view_settings.exposure = 0.0
    w = bpy.data.worlds.new('arctic')
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (1, 1, 1, 1)
    bg.inputs[1].default_value = 1.0
    s.world = w
    s.render.film_transparent = True
    mat = bpy.data.materials.new('arctic_white')
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (0.8, 0.8, 0.8, 1)
    bsdf.inputs['Roughness'].default_value = 1.0
    for ob in s.objects:
        if ob.type == 'MESH':
            ob.data.materials.clear()
            ob.data.materials.append(mat)
    s.render.use_freestyle = True
    s.render.line_thickness_mode = 'ABSOLUTE'
    s.render.line_thickness = max(0.8, size / 1600)
    vl = bpy.context.view_layer
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(140)
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new('lines')
    ls.select_by_visibility = True
    ls.select_by_edge_types = True
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = True
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new('arctic')
    ls.linestyle.color = (0.1, 0.1, 0.1)
    ls.linestyle.thickness = 1.0
    return s


def add_ground(objs):
    gz = min(min((ob.matrix_world @ v.co).z for v in ob.data.vertices) for ob in objs)
    pts = [(ob.matrix_world @ v.co) for ob in objs for v in list(ob.data.vertices)[::7]]
    cx = sum(p.x for p in pts) / len(pts)
    cy = sum(p.y for p in pts) / len(pts)
    span = max(max(abs(p.x - cx), abs(p.y - cy)) for p in pts)
    R = span * 12
    me = bpy.data.meshes.new('ground')
    me.from_pydata([(cx - R, cy - R, gz), (cx + R, cy - R, gz), (cx + R, cy + R, gz), (cx - R, cy + R, gz)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new('ground', me)
    col = bpy.data.collections.new('ground_col')
    bpy.context.scene.collection.children.link(col)
    col.objects.link(g)
    g.is_shadow_catcher = True
    ls = bpy.context.view_layer.freestyle_settings.linesets[0]
    ls.select_by_collection = True
    ls.collection = col
    ls.collection_negation = 'EXCLUSIVE'
    g.data.materials.append(bpy.data.materials['arctic_white'])
    return g


def split_base(objs):
    info = []
    gz = min(min((ob.matrix_world @ v.co).z for v in ob.data.vertices) for ob in objs)
    for ob in objs:
        cs = [ob.matrix_world @ v.co for v in ob.data.vertices]
        mn = [min(c[i] for c in cs) for i in range(3)]
        mx = [max(c[i] for c in cs) for i in range(3)]
        info.append((ob, mn, mx))
    allx = max(i[2][0] for i in info) - min(i[1][0] for i in info)
    base, bld = [], []
    for ob, mn, mx in info:
        h = mx[2] - mn[2]
        foot = max(mx[0] - mn[0], mx[1] - mn[1])
        if h < 0.2 * foot and mn[2] - gz < 0.1 * allx and foot > 0.4 * allx:
            base.append(ob)
        else:
            bld.append(ob)
    return (bld or objs), base


def all_points(objs, step=3):
    pts = []
    for ob in objs:
        mw = ob.matrix_world
        vs = ob.data.vertices
        for k in range(0, len(vs), step):
            pts.append(mw @ vs[k].co)
    return pts


def fit(cam_ob, pts, target, persp, margin=0.06):
    bpy.context.view_layer.update()
    inv = cam_ob.matrix_world.inverted()
    cam = cam_ob.data
    if persp:
        half = math.tan(cam.angle / 2)
        d0 = (cam_ob.location - target).length
        fwd = (target - cam_ob.location).normalized()
        lo, hi = d0 * 0.05, d0 * 20
        for _ in range(40):
            mid = (lo + hi) / 2
            cam_ob.location = target - fwd * mid
            bpy.context.view_layer.update()
            inv = cam_ob.matrix_world.inverted()
            ok = True
            for p in pts:
                c = inv @ p
                if -c.z <= 1e-3:
                    ok = False; break
                if abs(c.x / -c.z) > half * (1 - margin) or abs(c.y / -c.z) > half * (1 - margin):
                    ok = False; break
            if ok:
                hi = mid
            else:
                lo = mid
        cam_ob.location = target - fwd * hi
    else:
        ext = 0
        for p in pts:
            c = inv @ p
            ext = max(ext, abs(c.x), abs(c.y))
        cam.ortho_scale = 2 * ext / (1 - margin)


def make_camera(name, persp, lens=50):
    cam = bpy.data.cameras.new(name)
    cam.type = 'PERSP' if persp else 'ORTHO'
    cam.lens = lens
    cam.clip_start = 1
    cam.clip_end = 1e6
    ob = bpy.data.objects.new(name, cam)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def bbox_point(mn, mx, f):
    return Vector([mn[i] + (mx[i] - mn[i]) * f[i] for i in range(3)])


def _ref_centre(rf):
    return Vector([(rf['min'][i] + rf['max'][i]) / 2 for i in range(3)])


def render_view(s, name, spec, objs, mn, mx, refs, saved, out_dir):
    pts_all = all_points(objs)
    centre = bbox_point(mn, mx, (0.5, 0.5, 0.5))
    diag = (Vector(mx) - Vector(mn)).length
    if name == 'P0_disegno':
        if refs:
            ref = min(refs, key=lambda rf: (_ref_centre(rf) - centre).length)
            size = [ref['max'][i] - ref['min'][i] for i in range(3)]
            ax = size.index(min(size))
            normal = Vector([1 if i == ax else 0 for i in range(3)])
            if (centre - _ref_centre(ref)).dot(normal) < 0:
                normal = -normal
            width = max(size[i] for i in range(3) if i != ax)
            lens = 400
            ob = make_camera(name, True, lens=lens)
            d = (width / 2) / (18 / lens)
            ob.location = _ref_centre(ref) + normal * d
            ob.data.clip_end = 1e8
            ob.rotation_euler = (-normal).to_track_quat('-Z', 'Y').to_euler()
            s.camera = ob
            return _shoot(s, out_dir, name)
        ob = make_camera(name, True, lens=50)
        fwd = Vector((0, 1, 0))
        ob.location = centre - fwd * diag * 2
        ob.rotation_euler = fwd.to_track_quat('-Z', 'Y').to_euler()
        fit(ob, pts_all, centre, True)
        s.camera = ob
        return _shoot(s, out_dir, name)

    persp = spec['persp']
    ob = make_camera(name, persp, lens=spec.get('lens', 35 if persp else 50))
    focus = bbox_point(mn, mx, spec.get('focus', (0.5, 0.5, 0.5)))
    d = Vector(spec['dir']).normalized()
    ob.location = focus + d * diag * 2
    ob.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    fit(ob, pts_all, focus, persp)
    z = spec.get('zoom', 1.0)
    if z != 1.0:
        if persp:
            ob.location = focus + (ob.location - focus) * z
        else:
            ob.data.ortho_scale *= z
    s.camera = ob
    return _shoot(s, out_dir, name)


def front_dir(saved, refs, centre):
    if refs:
        ref = min(refs, key=lambda rf: (_ref_centre(rf) - centre).length)
        size = [ref['max'][i] - ref['min'][i] for i in range(3)]
        ax = size.index(min(size))
        if ax != 2:
            n = Vector([1 if i == ax else 0 for i in range(3)])
            if (centre - _ref_centre(ref)).dot(n) < 0:
                n = -n
            return n
    cam = next((c for c in saved if c['name'] == 'Perspective' and c['persp']), None)
    if cam:
        d = Vector(cam['dir'])
        d.z = 0
        if d.length > 1e-6:
            return -d.normalized()
    return Vector((0, -1, 0))


def render_twopt(s, name, spec, objs, mn, mx, base_top, saved, refs, out_dir):
    pts = all_points(objs)
    centre = bbox_point(mn, mx, (0.5, 0.5, 0.5))
    H = mx[2] - mn[2]
    f = front_dir(saved, refs, centre)
    a = math.radians(spec.get('azimuth', 30))
    d = Vector((f.x * math.cos(a) - f.y * math.sin(a), f.x * math.sin(a) + f.y * math.cos(a), 0)).normalized()
    eye_z = max(mn[2], base_top if base_top is not None else mn[2]) + spec.get('eye', 0.03) * H
    ob = make_camera(name, True, lens=spec.get('lens', 24))
    ob.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam = ob.data
    half = math.tan(cam.angle / 2)
    margin = spec.get('margin', 0.05)
    target = Vector((centre.x, centre.y, eye_z))

    def extents(dist):
        ob.location = target + d * dist
        bpy.context.view_layer.update()
        inv = ob.matrix_world.inverted()
        us, vs = [], []
        for p in pts:
            c = inv @ p
            if -c.z <= 1e-3:
                return None
            us.append(c.x / -c.z)
            vs.append(c.y / -c.z)
        return min(us), max(us), min(vs), max(vs)

    diag = (Vector(mx) - Vector(mn)).length
    lo, hi = diag * 0.05, diag * 30
    for _ in range(40):
        mid = (lo + hi) / 2
        e = extents(mid)
        ok = e is not None and (e[1] - e[0]) <= 2 * half * (1 - margin) and (e[3] - e[2]) <= 2 * half * (1 - margin)
        if ok:
            hi = mid
        else:
            lo = mid
    e = extents(hi)
    cam.shift_x = (e[0] + e[1]) / 2 / (2 * half)
    cam.shift_y = (e[2] + e[3]) / 2 / (2 * half)
    s.camera = ob
    return _shoot(s, out_dir, name)


def _shoot(s, out_dir, name):
    path = os.path.join(out_dir, f'{name}.png')
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    import numpy as np
    img = bpy.data.images.load(path, check_existing=False)
    px = np.empty(len(img.pixels), dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    catcher = px[:, :3].max(1) < 0.06
    px[catcher, 3] *= 0.55
    a = px[:, 3:4]
    px[:, :3] = px[:, :3] * a + (1 - a)
    px[:, 3] = 1
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)
    return path


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument('model')
    ap.add_argument('out_dir')
    ap.add_argument('--size', type=int, default=1536)
    ap.add_argument('--views', default='all')
    ap.add_argument('--override')
    ap.add_argument('--samples', type=int, default=24)
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objs, mn, mx, refs, saved = load_3dm(a.model)
    bld, base = split_base(objs)
    pts = [ob.matrix_world @ v.co for ob in bld for v in ob.data.vertices]
    mn = [min(p[i] for p in pts) for i in range(3)]
    mx = [max(p[i] for p in pts) for i in range(3)]
    print('base objects excluded from framing:', [o.name for o in base])
    print(f'loaded {len(objs)} objects, hidden {len(refs)} reference picture(s)')
    s = setup_scene(a.size, a.samples)
    add_ground(objs)
    views = dict(DEFAULT_VIEWS)
    if a.override:
        for k, v in json.load(open(a.override)).items():
            vv = dict(views.get(k) or {'persp': True})
            vv.update(v)
            views[k] = vv
    names = list(views) if a.views == 'all' else a.views.split(',')
    out = {}
    base_top = max((max((o.matrix_world @ v.co).z for v in o.data.vertices) for o in base), default=None)
    for n in names[:7]:
        spec = views[n]
        if spec and spec.get('twopt'):
            out[n] = render_twopt(s, n, spec, bld, mn, mx, base_top, saved, refs, a.out_dir)
        else:
            out[n] = render_view(s, n, spec, bld, mn, mx, refs, saved, a.out_dir)
        print('rendered', out[n], flush=True)
    json.dump({'views': out, 'bbox': [mn, mx], 'refs': refs}, open(os.path.join(a.out_dir, 'views.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
