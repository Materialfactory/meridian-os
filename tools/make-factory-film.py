#!/usr/bin/env python3
"""tools/make-factory-film.py [--frames 0,40,..] [--size WxH] OUTDIR: the pictures of the "Factory" boot screen, modelled and rendered with Blender (pip install bpy).
A ball of light wobbles between two machines, brighter and brighter. tools/make-factory-film.py --pack OUTDIR puts the pictures together (numpy, Pillow)."""
import math, os, random, sys
COUNT, W, H = 56, 400, 250
SECONDS = 3.6   # what happens in it; it is played in 2.2


def smooth(q):
    q = max(0.0, min(1.0, q))
    return q * q * (3 - 2 * q)


def lin(h):
    return tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def render(out, frames, w, h):
    import bpy
    from mathutils import Vector, noise
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene

    def mat(name, colour, rough, metal, glow=0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value = lin(colour) + (1,)
        b.inputs['Roughness'].default_value, b.inputs['Metallic'].default_value = rough, metal
        b.inputs['Emission Color'].default_value = lin(colour) + (1,)
        b.inputs['Emission Strength'].default_value = glow
        return m, b

    steel, _ = mat('steel', '#5c7ea6', .32, .9)
    dark, _ = mat('dark', '#33475f', .45, .8)
    stud, studs = mat('stud', '#8fd0ff', .3, 0, 1)
    core, cores = mat('core', '#4aa8ff', .5, 0, 1)
    cores.inputs['Base Color'].default_value, cores.inputs['Specular IOR Level'].default_value = (0, 0, 0, 1), 0
    t = core.node_tree   # deeper blue at its edge, so that it looks round
    edge, mix = t.nodes.new('ShaderNodeLayerWeight'), t.nodes.new('ShaderNodeMix')
    edge.inputs['Blend'].default_value, mix.data_type = .35, 'RGBA'
    inner, outer = [i for i in mix.inputs if i.type == 'RGBA'][:2]
    t.links.new(edge.outputs['Facing'], mix.inputs[0])
    t.links.new([o for o in mix.outputs if o.type == 'RGBA'][0], cores.inputs['Emission Color'])

    def use(o, m, parent=None):
        o.data.materials.append(m)
        if o.type == 'MESH':
            for f in o.data.polygons:
                f.use_smooth = True
            e = o.modifiers.new('e', 'EDGE_SPLIT')
            e.split_angle = math.radians(35)
        if parent:
            o.parent = parent
        return o

    def ring(r, thick, z, m, parent=None):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=72, minor_segments=14, location=(0, 0, z))
        return use(bpy.context.object, m, parent)

    def rod(a, b, r, m, parent=None):
        a, b = Vector(a), Vector(b)
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(b - a).length, vertices=28, location=(a + b) / 2, rotation=(b - a).to_track_quat('Z', 'Y').to_euler())
        return use(bpy.context.object, m, parent)

    def hose(points, r, m, parent=None):
        c = bpy.data.curves.new('hose', 'CURVE')
        c.dimensions, c.bevel_depth, c.bevel_resolution, c.resolution_u = '3D', r, 5, 14
        s = c.splines.new('BEZIER')
        s.bezier_points.add(len(points) - 1)
        for p, q in zip(s.bezier_points, points):
            p.co, p.handle_left_type, p.handle_right_type = q, 'AUTO', 'AUTO'
        o = bpy.data.objects.new('hose', c)
        bpy.context.collection.objects.link(o)
        return use(o, m, parent)

    def gear(r, teeth, thick, m, hole=.45):
        """a cogwheel around the z axis"""
        vs, fs, n = [], [], teeth * 4
        for z in (-thick / 2, thick / 2):
            for i in range(n):
                a = 2 * math.pi * (i + (.18 if i % 4 in (0, 3) else -.18) * (1 if i % 4 < 2 else -1)) / n
                far = r * (1.0 if i % 4 in (1, 2) else .86)
                vs.append((far * math.cos(a), far * math.sin(a), z))
            for i in range(n):
                a = 2 * math.pi * i / n
                vs.append((r * hole * math.cos(a), r * hole * math.sin(a), z))
        for i in range(n):
            j = (i + 1) % n
            fs += [(i, i + n, j + n, j), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i), (i, j, 2 * n + j, 2 * n + i), (n + i, 3 * n + i, 3 * n + j, n + j)]
        me = bpy.data.meshes.new('gear')
        me.from_pydata(vs, [], fs)
        o = bpy.data.objects.new('gear', me)
        bpy.context.collection.objects.link(o)
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments = r * .025, 2
        return use(o, m)

    wheels = []
    for side in (-1, 1):   # the machine below and the one above, looking at each other
        e = bpy.data.objects.new('machine', None)
        bpy.context.collection.objects.link(e)
        e.location, e.scale = (0, 0, side * 2.25), (1, 1, -side)
        ring(1.32, .13, 0, steel, e)
        ring(1.05, .07, .12, dark, e)
        ring(.78, .05, .16, steel, e)
        ring(1.62, .10, -.30, dark, e)
        bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=.24, vertices=64, location=(0, 0, 0))
        use(bpy.context.object, dark, e)
        for i in range(3):   # lights in the plate
            for j in range((1, 6, 12)[i]):
                a = 2 * math.pi * j / (1, 6, 12)[i]
                bpy.ops.mesh.primitive_uv_sphere_add(radius=(.12, .07, .045)[i], segments=20, ring_count=12, location=((0, .42, .68)[i] * math.cos(a), (0, .42, .68)[i] * math.sin(a), .13))
                use(bpy.context.object, stud, e)
        g = gear(1.95, 28, .22, steel, .72)
        g.parent, g.location = e, (0, 0, -.62)
        wheels.append((g, side * .5))
        for i in range(6):   # claws that hold the light
            a = 2 * math.pi * i / 6
            at = lambda r, z, t=0: (r * math.cos(a + t), r * math.sin(a + t), z)
            hose([at(1.45, -.2), at(1.95, .25, .06), at(1.72, .85, .12), at(1.18, 1.05, .16)], .085, steel, e)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.13, segments=20, ring_count=12, location=at(1.18, 1.05, .16))
            use(bpy.context.object, dark, e)
            rod(at(1.62, -.3), at(1.62, -3.2), .10, dark, e)
        rod((0, 0, -.2), (0, 0, -3.4), .8, dark, e)
        for z in (-1.1, -1.6, -2.1, -2.6):
            ring(.86, .10, z, steel, e)
    rnd = random.Random(4)
    for x in (-3.3, 3.3):   # pillars
        for y in (.6, 2.2):
            rod((x, y, -7), (x, y, 7), .16, steel)
            for z in range(-6, 7, 2):
                rod((x, y, z + rnd.random() - .2), (x, y, z + rnd.random() * .3 + .75), .25, dark)
        for i in range(4):
            z = (-2.6, -1.4, 1.2, 2.5)[i]
            hose([(x, .6, z), (x * .82, -.1, z + .5), (x * .60, .3, z + .1 * (-1) ** i), (x * .45, .4, z * .95)], .06, dark)
    for x, y, z, r, n, way in ((-5.9, 4.4, 1.5, 2.7, 22, 1), (-6.4, 4.3, -3.2, 2.2, 18, -1.22), (6.0, 4.4, -1.4, 2.9, 24, -1), (6.3, 4.3, 3.3, 2.0, 16, 1.4), (0, 6.2, 0, 3.6, 30, .7)):   # cogwheels behind it
        g = gear(r, n, .5, steel if n % 4 else dark, .62)
        g.rotation_mode = 'ZYX'   # they turn around their own axis
        g.location, g.rotation_euler = (x, y, z), (math.pi / 2, 0, 0)
        for i in range(5):
            a = 2 * math.pi * i / 5
            rod((0, 0, 0), (r * .66 * math.cos(a), r * .66 * math.sin(a), 0), r * .07, dark, g)
        if x:
            rod((0, 0, -.3), (0, 0, .3), r * .2, steel, g)
        wheels.append((g, way))
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 9, 0), rotation=(math.pi / 2, 0, 0))
    wall, _ = mat('wall', '#22354d', .8, .2)
    use(bpy.context.object, wall)

    # the ball of light: one soft skin that is pushed in and out
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1)
    lump = use(bpy.context.object, core)
    lump.modifiers.clear()
    round_ = [v.co.normalized() for v in lump.data.vertices]
    bolt, _ = mat('bolt', '#d5efff', .5, 0, 3.5)
    tips = [Vector((1.18 * math.cos(2 * math.pi * i / 6 + .16), 1.18 * math.sin(2 * math.pi * i / 6 + .16), z)) for i in range(6) for z in (-1.2, 1.2)]
    wires = []   # lightning from the claws to the ball
    for i in range(7):
        c = bpy.data.curves.new('bolt', 'CURVE')
        c.dimensions, c.bevel_depth, c.bevel_resolution = '3D', .015, 2
        l = c.splines.new('POLY')
        l.points.add(9)
        o = bpy.data.objects.new('bolt', c)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        bpy.context.collection.objects.link(o)
        wires.append(use(o, bolt))
    sparks = []   # they fly off the ball; when, which way, how fast
    for i in range(110):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
        o = use(bpy.context.object, bolt)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        way = Vector([rnd.gauss(0, 1) for _ in range(3)]).normalized()
        sparks.append((o, SECONDS * (.30 + .70 * rnd.random() ** .6), way, rnd.uniform(3.5, 8), rnd.uniform(.016, .038)))
    lamp = bpy.data.lights.new('lamp', 'POINT')
    lamp.shadow_soft_size, lamp.color = .5, lin('#7cc4ff')
    o = bpy.data.objects.new('lamp', lamp)
    bpy.context.collection.objects.link(o)
    lump.visible_shadow = lump.visible_diffuse = lump.visible_glossy = False   # the lamp in its middle does the lighting
    back = bpy.data.lights.new('back', 'AREA')
    back.size, back.color = 6, lin('#3b82f6')
    b = bpy.data.objects.new('back', back)
    b.location, b.rotation_euler = (0, 7.6, 0), (-math.pi / 2, 0, 0)
    bpy.context.collection.objects.link(b)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    bpy.context.collection.objects.link(cam)
    sc.camera = cam
    sc.world = bpy.data.worlds.new('w')
    sc.world.color = (0, 0, 0)
    sc.render.engine = 'CYCLES'
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = 40, True, 3
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.threads_mode, sc.render.threads = 'FIXED', 2
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode, sc.render.film_transparent = 'PNG', 'RGBA', True
    sc.render.use_persistent_data = True
    for n in frames:
        q = n / (COUNT - 1)
        t = q * SECONDS
        rush = smooth((q - .70) / .30) ** 1.6   # at the end it dives into the light
        up = math.radians(38 - 62 * smooth(q * 1.15) + 24 * rush)
        far = 5.2 + 4.4 * smooth(q / .42) - 6.9 * rush
        side = math.radians(-62 + 74 * smooth(q * 1.1) + 14 * q)
        cam.location = (far * math.cos(up) * math.sin(side), -far * math.cos(up) * math.cos(side), far * math.sin(up))
        shake = .05 * smooth((q - .45) / .5)
        cam.location += Vector([shake * noise.noise(Vector((t * 9, i * 7.3, 1))) * 2 for i in range(3)])
        cam.rotation_euler = (-Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
        cam.rotation_euler.rotate_axis('Z', math.radians(-14 + 14 * smooth(q * 1.3) + 9 * rush))
        cam.data.lens = 40 - 12 * rush
        for g, way in wheels:
            g.rotation_euler.z = way * (.5 * t + .42 * t * t)
        wild, move = .28 + .54 * smooth(q * 1.3), Vector((.6 * t, -1.0 * t, 1.7 * t + .30 * t * t))
        axis = Vector((math.sin(3.4 * t), .4 * math.sin(2.1 * t + 1), math.cos(2.8 * t))).normalized()
        pull = .12 + .24 * smooth(q * 1.3) * math.sin(7 * t)   # it stretches one way and gets thinner the other
        size = .78 * (1 + .09 * math.sin(t * 11)) * (1 + .25 * rush)
        for v, d in zip(lump.data.vertices, round_):
            far = 1 + wild * (1.15 * noise.noise(d * .78 + move) + .10 * noise.noise(d * 1.5 - move * 1.3))
            p = d * max(.45, far)
            v.co = size * (p + axis * p.dot(axis) * pull - (p - axis * p.dot(axis)) * pull * .5)
        lump.data.update()
        now = random.Random(n // 2)   # each flash of lightning lasts two pictures
        for i, o in enumerate(wires):
            o.hide_render = now.random() > 1.25 * smooth((q - .28) / .55)
            a = now.choice(tips)
            b = a * .42
            for j, w in enumerate(o.data.splines[0].points):
                k = j / 9
                off = Vector([now.gauss(0, .10) for _ in range(3)]) * math.sin(math.pi * k)
                w.co = list(a.lerp(b, k) + off) + [1]
        for o, start, way, fast, big in sparks:
            age = t - start
            o.hide_render = not 0 < age < .55
            if not o.hide_render:
                v = way * fast * math.exp(-1.6 * age) + Vector((0, 0, -5 * age))
                o.location = way * (.7 + fast * (1 - math.exp(-1.6 * age)) / 1.6) + Vector((0, 0, -2.5 * age * age))
                o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
                o.scale = [big * (1 - age / .6)] * 2 + [big * (1 - age / .6) * (1 + v.length * .9)]
        beat = 1 + .16 * math.sin(t * 11) * (1 - q)
        lamp.energy = 1500 * smooth((q - .02) / .90) ** 1.5 * beat
        back.energy = 460 * smooth((q - .10) / .80) ** 1.4
        studs.inputs['Emission Strength'].default_value = 1.6 * smooth((q - .05) / .5)
        shade = lambda x, y: [a + (b - a) * smooth((q - .05) / .6) for a, b in zip(lin(x), lin(y))] + [1]
        inner.default_value, outer.default_value = shade('#4fa6f2', '#f4fbff'), shade('#0f4fb8', '#6fc0ff')
        cores.inputs['Emission Strength'].default_value = smooth(q / .06 + .1) * (.75 + .55 * q)
        sc.render.filepath = '%s/f%03d.png' % (out, n)
        bpy.ops.render.render(write_still=True)


def pack(out):
    """light around what is bright, soft edges, the flash at the end; then 28 pictures on a sheet"""
    import numpy as np
    from PIL import Image, ImageFilter
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../files/usr/share/meridian/factory')
    os.makedirs(here, exist_ok=True)
    y, x = np.mgrid[0:H, 0:W]
    far = np.sqrt(((x + .5 - W / 2) / (W / 2)) ** 2 + ((y + .5 - H / 2) / (H / 2)) ** 2)
    edge = np.clip((1 - far) / .42, 0, 1)   # a round picture with a wide soft edge
    edge = edge * edge * (3 - 2 * edge)
    middle = np.exp(-(((x - W / 2) / W * 1.6) ** 2 + ((y - H / 2) / H) ** 2) * 7)[..., None]
    sheets = [np.zeros((4 * H, 7 * W, 4), np.uint8) for _ in range(2)]
    for n in range(COUNT):
        q = n / (COUNT - 1)
        im = Image.open('%s/f%03d.png' % (out, n)).convert('RGBA')
        im = Image.alpha_composite(Image.new('RGBA', im.size, (0, 0, 0, 255)), im).convert('RGB')
        a = (np.asarray(im, float) / 255) ** 2.2
        hot = Image.fromarray((np.clip((a - .25) / .75, 0, 1) * 255).astype(np.uint8))
        for r, much in ((4, .25), (13, .55), (34, .75)):
            a = a + (np.asarray(hot.filter(ImageFilter.GaussianBlur(r)), float) / 255) * much * (.5 + .9 * q)
        flood = smooth((q - .80) / .19) ** 1.6
        a = a * (1 + 3 * flood) + np.array(lin('#8fcbff')) * middle * 1.5 * smooth((q - .70) / .28) ** 1.5
        a = a + (1 - np.minimum(a, 1)) * flood
        a = np.maximum(np.clip(a, 0, 1) ** (1 / 2.2) * 255, (11, 15, 22))   # never darker than the screen around it
        cell = np.dstack([a, edge * 255 * smooth((n + 1) / 5)]).round().astype(int)
        cell[..., :3] = np.minimum(255, (cell[..., :3] + 2) // 4 * 4)   # few colours: a smaller file
        cell[cell[..., 3] == 0] = 0
        i = n % 28
        sheets[n // 28][i // 7 * H:i // 7 * H + H, i % 7 * W:i % 7 * W + W] = cell
    for i, s in enumerate(sheets):
        name = '%s/film%d.png' % (here, i)
        Image.fromarray(s).save(name, optimize=True)
        print(name, os.path.getsize(name) // 1024, 'KB')


if __name__ == '__main__':
    a = sys.argv[1:]
    get = lambda k, d: a.pop(a.index(k) + 1) if k in a else d
    todo = [int(v) for v in get('--frames', ','.join(map(str, range(COUNT)))).split(',')]
    w, h = map(int, get('--size', '%dx%d' % (W, H)).split('x'))
    out = os.path.abspath([v for v in a if not v.startswith('--')][0])
    os.makedirs(out, exist_ok=True)
    pack(out) if '--pack' in a else render(out, todo, w, h)
