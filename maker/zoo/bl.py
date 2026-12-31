"""Blender (bpy) side: scene, materials, meshes that move every frame, camera, render."""
import bpy, numpy as np, math
from .sdf import unit


def hexc(h, a=1.):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (a,)


def reset(res=(540, 960), samples=8, fps=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    c = s.cycles
    c.device = 'CPU'
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = .08
    c.adaptive_min_samples = 2
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_quality = 'FAST'
    c.denoising_prefilter = 'FAST'
    c.max_bounces = 3
    c.diffuse_bounces = 1
    c.glossy_bounces = 1
    c.transmission_bounces = 2
    c.transparent_max_bounces = 6
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 3
    c.use_light_tree = False
    s.render.use_persistent_data = True
    import os
    if os.environ.get('ONE_THREAD'):
        s.render.threads_mode = 'FIXED'
        s.render.threads = 1
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    s.render.fps = fps
    s.render.film_transparent = False
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    s.render.image_settings.compression = 15
    s.view_settings.view_transform = 'Standard'
    s.view_settings.look = 'None'
    w = bpy.data.worlds.new('w')
    s.world = w
    w.use_nodes = True
    return s


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------- node helpers ----------
def nodes(m):
    m.use_nodes = True
    return m.node_tree.nodes, m.node_tree.links.new


def attr(N, name, kind='GEOMETRY'):
    a = N.new('ShaderNodeAttribute')
    a.attribute_type = kind
    a.attribute_name = name
    return a


def math_(N, L, op, a, b=None, clamp=False):
    n = N.new('ShaderNodeMath')
    n.operation = op
    n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None:
            continue
        if isinstance(x, (int, float)):
            n.inputs[i].default_value = x
        else:
            L(x, n.inputs[i])
    return n.outputs[0]


def mapr(N, L, x, a, b, c=0., d=1.):
    n = N.new('ShaderNodeMapRange')
    n.clamp = True
    n.interpolation_type = 'SMOOTHSTEP'
    L(x, n.inputs['Value'])
    n.inputs['From Min'].default_value = a
    n.inputs['From Max'].default_value = b
    n.inputs['To Min'].default_value = c
    n.inputs['To Max'].default_value = d
    return n.outputs['Result']


def mixc(N, L, k, a, b):
    n = N.new('ShaderNodeMix')
    n.data_type = 'RGBA'
    for sock, x in ((n.inputs[0], k), (n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(x, (int, float)):
            sock.default_value = x
        elif isinstance(x, str):
            sock.default_value = hexc(x)
        elif isinstance(x, tuple):
            sock.default_value = x
        else:
            L(x, sock)
    return n.outputs[2]


def simple(name, col, rough=.4, spec=.5, coat=0., emit=0., metal=0.):
    m = bpy.data.materials.new(name)
    N, L = nodes(m)
    b = N['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Metallic'].default_value = metal
    if coat:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = .08
    if emit:
        b.inputs['Emission Color'].default_value = hexc(col)
        b.inputs['Emission Strength'].default_value = emit
    return m


def glow(name, col, k=3.):
    m = bpy.data.materials.new(name)
    N, L = nodes(m)
    out = N['Material Output']
    N.remove(N['Principled BSDF'])
    e = N.new('ShaderNodeEmission')
    e.inputs[0].default_value = hexc(col)
    e.inputs[1].default_value = k
    L(e.outputs[0], out.inputs[0])
    return m


def add_xray(m, N, L, shader_out, ghost='#59d8ff'):
    """mix the surface with a see-through glow by the object's 'xr' value"""
    out = N['Material Output']
    lw = N.new('ShaderNodeLayerWeight')
    lw.inputs[0].default_value = .35
    fr = math_(N, L, 'POWER', lw.outputs['Facing'], 1.6)
    e = N.new('ShaderNodeEmission')
    e.inputs[0].default_value = hexc(ghost)
    L(math_(N, L, 'MULTIPLY_ADD', fr, 1.2), e.inputs[1])
    tr = N.new('ShaderNodeBsdfTransparent')
    ad = N.new('ShaderNodeAddShader')
    L(e.outputs[0], ad.inputs[0])
    L(tr.outputs[0], ad.inputs[1])
    mx = N.new('ShaderNodeMixShader')
    L(attr(N, 'xr', 'OBJECT').outputs['Fac'], mx.inputs[0])
    L(shader_out, mx.inputs[1])
    L(ad.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs[0])


def pattern(N, L, rest, kind, scale):
    """0..1 mask of the coat pattern on the rest shape"""
    if kind in (None, 'none'):
        return None
    mp = N.new('ShaderNodeMapping')
    L(rest, mp.inputs[0])
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.
    L(rest, nz.inputs['Vector'])
    w = N.new('ShaderNodeVectorMath')
    w.operation = 'MULTIPLY_ADD'
    L(nz.outputs['Color'], w.inputs[0])
    w.inputs[1].default_value = (.3, .3, .3)
    if kind in ('spots', 'rosettes', 'patches'):
        s = {'spots': 7., 'rosettes': 6., 'patches': 5.}[kind] / max(scale, .2)
        mp.inputs['Scale'].default_value = (s, s, s * .8)
        L(mp.outputs[0], w.inputs[2])
        vo = N.new('ShaderNodeTexVoronoi')
        vo.inputs['Randomness'].default_value = .9
        L(w.outputs[0], vo.inputs['Vector'])
        if kind == 'patches':
            vo.feature = 'DISTANCE_TO_EDGE'
            return mapr(N, L, vo.outputs['Distance'], .035, .085)
        d = vo.outputs['Distance']
        if kind == 'spots':
            return mapr(N, L, d, .30, .24)
        ring = math_(N, L, 'ABSOLUTE', math_(N, L, 'SUBTRACT', d, .27))
        return mapr(N, L, ring, .09, .05)
    if kind == 'blotch':
        mp.inputs['Scale'].default_value = (1.3 / max(scale, .2),) * 3
        L(mp.outputs[0], w.inputs[2])
        n2 = N.new('ShaderNodeTexNoise')
        n2.inputs['Scale'].default_value = 1.0
        n2.inputs['Detail'].default_value = 2.
        L(w.outputs[0], n2.inputs['Vector'])
        return mapr(N, L, n2.outputs[0], .56, .60)
    if kind in ('stripes', 'bands'):
        s = (9. if kind == 'stripes' else 4.) / max(scale, .2)
        mp.inputs['Scale'].default_value = (1, s, 1) if kind == 'bands' else (1.2, s, .6)
        L(mp.outputs[0], w.inputs[2])
        sp = N.new('ShaderNodeSeparateXYZ')
        L(w.outputs[0] if kind == 'stripes' else mp.outputs[0], sp.inputs[0])
        y = sp.outputs['Y']
        if kind == 'stripes':
            y = math_(N, L, 'ADD', y, math_(N, L, 'MULTIPLY', sp.outputs['Z'], 1.4))
        sn = math_(N, L, 'SINE', math_(N, L, 'MULTIPLY', y, 6.283))
        return mapr(N, L, sn, .55, .75) if kind == 'stripes' else mapr(N, L, sn, .7, .8)
    return None


def body_mat(name, pat_kind, pat_col, pat_scale):
    """toy colour 'tcol' -> real colour 'rcol' + pattern, by the object's 'paint' value sweeping along 'wd'.
    Object values: paint (-1 toy .. 2 real), cold, hot, xr, glo"""
    m = bpy.data.materials.new(name)
    N, L = nodes(m)
    b = N['Principled BSDF']
    rest = attr(N, 'rest').outputs['Vector']
    toy = attr(N, 'tcol').outputs['Color']
    real = attr(N, 'rcol').outputs['Color']
    pk = pattern(N, L, rest, pat_kind, pat_scale)
    if pk is not None:
        pat = math_(N, L, 'MULTIPLY', pk, attr(N, 'pat').outputs['Fac'])
        real = mixc(N, L, pat, real, pat_col)
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 4.
    L(rest, nz.inputs['Vector'])
    e = math_(N, L, 'SUBTRACT', attr(N, 'paint', 'OBJECT').outputs['Fac'],
              math_(N, L, 'ADD', attr(N, 'wd').outputs['Fac'], math_(N, L, 'MULTIPLY', nz.outputs[0], .25)))
    k = mapr(N, L, e, 0., .07)
    c = mixc(N, L, k, toy, real)
    c = mixc(N, L, attr(N, 'cold', 'OBJECT').outputs['Fac'], c, '#9fdcff')
    c = mixc(N, L, attr(N, 'hot', 'OBJECT').outputs['Fac'], c, '#ff5a3a')
    L(c, b.inputs['Base Color'])
    L(mapr(N, L, k, 0, 1, .30, .62), b.inputs['Roughness'])
    L(mapr(N, L, k, 0, 1, .55, .0), b.inputs['Coat Weight'])
    b.inputs['Coat Roughness'].default_value = .1
    b.inputs['Specular IOR Level'].default_value = .45
    band = math_(N, L, 'MULTIPLY', mapr(N, L, e, -.10, .0), mapr(N, L, e, .0, .16, 1., 0.))
    on = mapr(N, L, attr(N, 'paint', 'OBJECT').outputs['Fac'], -.9, -.85)
    em = math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', math_(N, L, 'MULTIPLY', band, on), 2.5),
               math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', attr(N, 'hot', 'OBJECT').outputs['Fac'], .6), attr(N, 'glo', 'OBJECT').outputs['Fac']))
    L(mixc(N, L, attr(N, 'hot', 'OBJECT').outputs['Fac'], '#ffe39a', '#ff3a2a'), b.inputs['Emission Color'])
    L(em, b.inputs['Emission Strength'])
    add_xray(m, N, L, b.outputs[0])
    return m


def part_mat(name, col, rough=.45, coat=.35):
    m = simple(name, col, rough, .45, coat)
    N, L = m.node_tree.nodes, m.node_tree.links.new
    b = N['Principled BSDF']
    c = mixc(N, L, attr(N, 'cold', 'OBJECT').outputs['Fac'], col, '#9fdcff')
    c = mixc(N, L, attr(N, 'hot', 'OBJECT').outputs['Fac'], c, '#ff5a3a')
    L(c, b.inputs['Base Color'])
    add_xray(m, N, L, b.outputs[0])
    return m


# ---------- meshes that move ----------
class Live:
    def __init__(s, name, V, F, mat, attrs=None, cols=None, smooth=True, rest=None):
        V = np.asarray(V, np.float32)
        me = bpy.data.meshes.new(name)
        me.from_pydata(V.tolist(), [], np.asarray(F).tolist())
        me.update()
        if smooth:
            me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        me.materials.append(mat)
        o = s.o = link(bpy.data.objects.new(name, me))
        a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT')
        a.data.foreach_set('vector', (V if rest is None else np.asarray(rest, np.float32)).ravel())
        for k, x in (attrs or {}).items():
            a = me.attributes.new(k, 'FLOAT', 'POINT')
            a.data.foreach_set('value', np.asarray(x, np.float32))
        for k, x in (cols or {}).items():
            a = me.attributes.new(k, 'FLOAT_COLOR', 'POINT')
            a.data.foreach_set('color', np.concatenate([np.clip(x, 0, 1), np.ones((len(x), 1))], 1).astype(np.float32).ravel())
        for k in ('paint', 'cold', 'hot', 'xr', 'glo'):
            o[k] = 0.
        s.n = len(V)

    def set(s, V=None, M=None, vis=True):
        o = s.o
        o.hide_render = not vis
        if not vis:
            return
        if V is not None:
            o.data.vertices.foreach_set('co', np.asarray(V, np.float32).ravel())
            o.data.update()
        if M is not None:
            from mathutils import Matrix
            o.matrix_world = Matrix(np.asarray(M, float).tolist())

    def props(s, **k):
        for a, x in k.items():
            s.o[a] = float(x)


# ---------- world ----------
def sky(top, mid, bot, strength=1.):
    nt = bpy.context.scene.world.node_tree
    N, L = nt.nodes, nt.links.new
    bg = N['Background']
    tc = N.new('ShaderNodeTexCoord')
    sp = N.new('ShaderNodeSeparateXYZ')
    L(tc.outputs['Generated'], sp.inputs[0])
    z = sp.outputs['Z']
    c = mixc(N, L, mapr(N, L, z, -.05, .25), bot, mid)
    c = mixc(N, L, mapr(N, L, z, .15, .8), c, top)
    L(c, bg.inputs[0])
    bg.inputs[1].default_value = strength


def look_at(o, eye, target, roll=0.):
    from mathutils import Vector
    o.location = Vector(eye)
    d = Vector(target) - Vector(eye)
    q = d.to_track_quat('-Z', 'Y')
    o.rotation_euler = q.to_euler()
    if roll:
        o.rotation_euler.rotate_axis('Z', roll)


def camera(lens=35):
    c = bpy.data.cameras.new('cam')
    c.lens = lens
    c.clip_start = .05
    c.clip_end = 200
    o = link(bpy.data.objects.new('cam', c))
    bpy.context.scene.camera = o
    return o


def area(name, loc, target, size, power, col='#ffffff'):
    l = bpy.data.lights.new(name, 'AREA')
    l.size = size
    l.energy = power
    l.color = hexc(col)[:3]
    o = link(bpy.data.objects.new(name, l))
    look_at(o, loc, target)
    return o


def sun(name, rot, power, col='#fff4e0', angle=.08):
    l = bpy.data.lights.new(name, 'SUN')
    l.energy = power
    l.angle = angle
    l.color = hexc(col)[:3]
    o = link(bpy.data.objects.new(name, l))
    o.rotation_euler = rot
    return o


def render_to(path):
    s = bpy.context.scene
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
