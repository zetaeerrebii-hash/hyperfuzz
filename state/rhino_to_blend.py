"""Load a Rhino .3dm (or .3dmbak) into the current Blender scene.

- Uses the render meshes cached in the file (no re-meshing needed).
- Skips the 2D reference image (any object whose material has a bitmap texture,
  or whose name is an image path), hidden objects/layers and curves.
- Returns (mesh_objects, bbox_min, bbox_max, reference_planes, saved_cameras).
"""
import bpy
import rhino3dm as r

IMG_EXT = ('.jpg', '.jpeg', '.png', '.tif', '.tiff', '.bmp')


def _t(p):
    return (p.X, p.Y, p.Z)


def _is_reference(obj, model):
    a = obj.Attributes
    if (a.Name or '').lower().endswith(IMG_EXT):
        return True
    mi = a.MaterialIndex
    if 0 <= mi < len(model.Materials):
        tex = model.Materials[mi].GetBitmapTexture()
        if tex and tex.FileName:
            return True
    return False


def _cap_holes(ob):
    """Close open solids (e.g. a slab missing a face): with full sky lighting their
    inside is pitch black. Holes are found on a welded copy, filled, and only the
    new cap faces are added to the original (unwelded) mesh."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)
    before = set(bm.faces)
    bmesh.ops.holes_fill(bm, edges=bm.edges, sides=0)
    caps = [f for f in bm.faces if f not in before]
    if caps:
        me = ob.data
        nv = len(me.vertices)
        coords = []
        polys = []
        for f in caps:
            idx = []
            for v in f.verts:
                idx.append(nv + len(coords))
                coords.append(v.co.copy())
            polys.append(idx)
        me.vertices.add(len(coords))
        for k, c in enumerate(coords):
            me.vertices[nv + k].co = c
        nl = len(me.loops)
        npoly = len(me.polygons)
        me.loops.add(sum(len(p) for p in polys))
        me.polygons.add(len(polys))
        li = nl
        for k, pv in enumerate(polys):
            poly = me.polygons[npoly + k]
            poly.loop_start = li
            for vi in pv:
                me.loops[li].vertex_index = vi
                li += 1
        me.update(calc_edges=True)
        me.validate()
    bm.free()
    return len(caps)


def _separate_coplanar(objs):
    """Fix the black-line glitch. Purini models contain interpenetrating solids
    whose faces are exactly coplanar (e.g. two slabs sharing the same top). Path
    tracing then traps light in the zero-width gap and the face renders black.
    Each object is 'inflated' by a tiny, different amount: every face is pushed
    outward along its normal by eps_i (0.05-0.35 model units, sub-pixel), so
    coincident faces of different objects no longer coincide."""
    from mathutils import Vector
    golden = 0.6180339887
    for idx, ob in enumerate(objs):
        me = ob.data
        if not len(me.vertices):
            continue
        eps = 0.05 + 0.30 * ((idx * golden) % 1.0)
        c = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
        move = {}
        for poly in me.polygons:
            n = poly.normal.copy()
            if (poly.center - c).dot(n) < 0:
                n = -n  # make it point away from the object's centre
            for vi in poly.vertices:
                move.setdefault(vi, Vector())
                move[vi] += n
        for vi, n in move.items():
            if n.length > 0:
                me.vertices[vi].co += n.normalized() * eps
        me.update()


def load_3dm(path, mesh_type=r.MeshType.Any):
    model = r.File3dm.Read(path)
    hidden_layers = {l.Index for l in model.Layers if not l.Visible}
    objs, refs = [], []
    mn = [1e18] * 3
    mx = [-1e18] * 3
    for i, o in enumerate(model.Objects):
        g = o.Geometry
        t = type(g).__name__
        if _is_reference(o, model):
            bb = g.GetBoundingBox()
            refs.append({'name': o.Attributes.Name, 'visible': o.Attributes.Visible,
                         'min': (bb.Min.X, bb.Min.Y, bb.Min.Z), 'max': (bb.Max.X, bb.Max.Y, bb.Max.Z)})
            continue
        if not o.Attributes.Visible or o.Attributes.LayerIndex in hidden_layers:
            continue
        meshes = []
        if t == 'Brep':
            for k in range(len(g.Faces)):
                m = g.Faces[k].GetMesh(mesh_type)
                if m:
                    meshes.append(m)
        elif t == 'Extrusion':
            m = g.GetMesh(mesh_type)
            if m:
                meshes.append(m)
        elif t == 'Mesh':
            meshes.append(g)
        else:
            continue  # curves, points, annotations
        verts, faces = [], []
        for m in meshes:
            off = len(verts)
            for v in range(len(m.Vertices)):
                p = m.Vertices[v]
                verts.append((p.X, p.Y, p.Z))
                for d in range(3):
                    mn[d] = min(mn[d], (p.X, p.Y, p.Z)[d])
                    mx[d] = max(mx[d], (p.X, p.Y, p.Z)[d])
            for f in range(len(m.Faces)):
                fa = m.Faces[f]
                if fa[2] == fa[3]:
                    faces.append((fa[0] + off, fa[1] + off, fa[2] + off))
                else:
                    faces.append((fa[0] + off, fa[1] + off, fa[2] + off, fa[3] + off))
        if not faces:
            continue
        me = bpy.data.meshes.new(f'obj_{i}')
        me.from_pydata(verts, [], faces)
        me.validate()
        ob = bpy.data.objects.new(f'obj_{i}', me)
        bpy.context.scene.collection.objects.link(ob)
        # keep each Brep face as a separate mesh island: Freestyle 'border' edges
        # then reproduce exactly the Rhino Brep edges (like the Arctic display mode)
        _cap_holes(ob)
        objs.append(ob)
    _separate_coplanar(objs)
    saved_cams = []
    for v in model.Views:
        vp = v.Viewport
        saved_cams.append({'name': v.Name, 'persp': vp.IsPerspectiveProjection,
                           'loc': _t(vp.CameraLocation), 'dir': _t(vp.CameraDirection),
                           'up': _t(vp.CameraUp), 'lens': vp.Camera35mmLensLength})
    return objs, mn, mx, refs, saved_cams
