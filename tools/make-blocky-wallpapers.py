#!/usr/bin/env python3
"""tools/make-blocky-wallpapers.py [--draft DIR] [Name...]: the "Blocky" wallpapers, modelled and rendered with Blender (pip install bpy)."""
import json, math, os, random, sys
import bpy
from mathutils import Vector


def lin(h):
    return tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))) + (1,)


def mat(name, colour, rough=.45, glow=0, metal=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = lin(colour)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if glow:
        b.inputs['Emission Color'].default_value = lin(colour)
        # seen directly it keeps its colour; only the light it throws is this strong
        t = m.node_tree
        ray, mix = t.nodes.new('ShaderNodeLightPath'), t.nodes.new('ShaderNodeMapRange')
        mix.inputs['To Min'].default_value, mix.inputs['To Max'].default_value = glow, 1
        t.links.new(ray.outputs['Is Camera Ray'], mix.inputs['Value'])
        t.links.new(mix.outputs['Result'], b.inputs['Emission Strength'])
        b.inputs['Base Color'].default_value = (0, 0, 0, 1)
        if name == 'logo':
            b.inputs['Specular IOR Level'].default_value = 0   # no reflections: they would show the balls it is made of
    return m


CUBE = [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]
FACES = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def solid(corners, m, bevel=.03):
    me = bpy.data.meshes.new('b')
    me.from_pydata(corners, [], FACES)
    me.materials.append(m)
    o = bpy.data.objects.new('b', me)
    bpy.context.collection.objects.link(o)
    if bevel:
        k = o.modifiers.new('bevel', 'BEVEL')
        k.width, k.segments = bevel, 3
    return o


def box(x0, y0, x1, y1, z0, z1, m, bevel=.03):
    return solid([(x0 if x < 0 else x1, y0 if y < 0 else y1, z0 if z < 0 else z1) for x, y, z in CUBE], m, bevel)


def lamp(where, to, colour, power, size):
    d = bpy.data.lights.new('l', 'AREA')
    d.energy, d.size, d.color = power, size, lin(colour)[:3]
    o = bpy.data.objects.new('l', d)
    o.location = where
    o.rotation_euler = (Vector(to) - Vector(where)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(o)


def camera(where, to, lens=None, ortho=None, focus=None, stop=2.8):
    d = bpy.data.cameras.new('c')
    if ortho:
        d.type, d.ortho_scale = 'ORTHO', ortho
    else:
        d.lens = lens
    if focus:
        d.dof.use_dof, d.dof.focus_distance, d.dof.aperture_fstop = True, focus, stop
    o = bpy.data.objects.new('c', d)
    o.location = where
    o.rotation_euler = (Vector(to) - Vector(where)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(o)
    bpy.context.scene.camera = o


def world(colour, k):
    w = bpy.data.worlds.new('w')
    w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    b.inputs[0].default_value, b.inputs[1].default_value = lin(colour), k
    bpy.context.scene.world = w


def strokes(body, dot):
    """the M and its dot (gen/logo.js) as a row of balls: x, y, radius, material, on its grid of 48"""
    def cubic(p, n=14):
        return [tuple(sum(c * q[k] for c, q in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), p)) for k in (0, 1)) for t in (i / n for i in range(n + 1))]
    leg = cubic(((8.4, 41.2), (3.9, 29.7), (3.9, 18.3), (8.4, 6.8)))
    way = leg + [(24, 27.3)] + [(48 - u, v) for u, v in reversed(leg)]
    balls = [(24, 40.2, 4, dot)]
    for (a, b), (c, d) in zip(way, way[1:]):   # a round brush drawn along the letter
        n = max(1, int(math.hypot(c - a, d - b) / .35))
        balls += [(a + (c - a) * i / n, b + (d - b) * i / n, 3.2, body) for i in range(n + 1)]
    return balls


def logo(x, y, z, size, body, dot):
    """lying on a plate"""
    balls, meshes = strokes(body, dot), {}
    parts = []
    for u, v, r, m in balls:
        if r not in meshes:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=64, ring_count=24)
            k = bpy.context.object
            k.data.materials.append(m)
            bpy.ops.object.shade_smooth()
            meshes[r] = k.data
            bpy.data.objects.remove(k)
        k = bpy.data.objects.new('ball', meshes[r])
        k.location = u - 24, 24 - v, 0
        bpy.context.collection.objects.link(k)
        parts.append(k)
    e = bpy.data.objects.new('logo', None)
    bpy.context.collection.objects.link(e)
    for k in parts:
        k.parent = e
    # turned to the camera, and drawn out so that it does not look flattened from there
    e.location, e.scale, e.rotation_euler = (x, y, z), (size / 48, size / 48 * 1.4, size / 48 * .4), (0, 0, math.atan2(14, 19))


def circuit():
    """slabs, beams and gaps of light seen from above, around a glowing logo"""
    r = random.Random(20)
    slab = [mat('s%d' % i, c, .42) for i, c in enumerate(('#4a4f92', '#3e4280', '#555a9e', '#36366a', '#5c528c', '#302f5c'))]
    dark, plum = mat('floor', '#1a1840', .6), mat('plum', '#33243f', .5)
    cyan, orange, sky = mat('cyan', '#12c4ff', glow=7), mat('orange', '#ff7a18', glow=6), mat('sky', '#46b4ff', glow=4)
    box(-40, -40, 40, 40, -1.4, -1.2, dark, 0)
    mine = []

    def at(px, py, z):   # a point of the sketch (66.7 to the unit, the middle at 672, 300) on the ground below it
        u, v = (px - 672) / 66.7, (300 - py) / 66.7 - z * .747
        return (.535 * u - .593 * v) / .664, (.394 * u + .805 * v) / .664

    def put(left, right, z, m, bevel=.03, low=-1.2):   # a block, by the left and right corner of its top
        (x0, y0), (x1, y1) = at(*left, z), at(*right, z)
        mine.append((x0, y0, x1, y1))
        box(x0, y0, x1, y1, low, z, m, bevel)
        return x0, y0, x1, y1
    # the plate of the logo
    x0, y0, x1, y1 = put((372, 262), (972, 318), .1, slab[1])
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    logo(cx - .12, cy + .16, .13, 3.9, mat('logo', '#eef7ff', glow=1.6), mat('dot', '#4aa3ff', glow=5))
    lamp((cx, cy, 1.5), (cx, cy, 0), '#2f9dff', 95, 2.6)
    # two long beams from the left, the light under the dark block, and the glowing plate where they end
    put((-442, -34), (664, 432), 1.0, slab[0])
    put((-442, 28), (608, 482), .55, slab[4])
    put((-160, 214), (262, 222), 1.25, plum)
    put((-160, 292), (292, 286), .3, cyan, 0)
    put((-130, 372), (322, 378), -.2, slab[2])
    put((212, 392), (300, 424), .1, orange, .01)
    put((560, 570), (690, 522), -.35, orange, .02)
    put((630, 592), (812, 542), -.15, slab[0])
    # above the middle
    put((398, 46), (763, 72), .6, slab[4])
    put((130, 92), (412, 96), .2, plum)
    # the bright wall on the right, between two blocks
    put((800, 196), (1024, 128), .75, slab[2])
    put((852, 188), (948, 172), .79, slab[3], .01)
    x0, y0, x1, y1 = put((911, 246), (1048, 134), .95, orange, .02)
    put((972, 120), (1330, 200), 1.0, slab[0])
    for i in range(4):
        a, b = at(916 + i * 28.5, 122 - i * 25.5, .75)
        box(a, b, a + .3, b + .3, .7, .79, sky, .01)
    put((965, 300), (1125, 240), -.1, slab[2])
    put((1050, 330), (1200, 270), -.06, slab[3], .01)
    # a big plate at the lower right, with a smaller one on it
    put((850, 452), (1210, 398), .5, slab[0])
    put((930, 450), (1130, 400), .62, slab[3])
    put((1120, 560), (1290, 480), .1, orange, .02)

    def split(x0, y0, x1, y1, n):
        w, h = x1 - x0, y1 - y0
        if n == 0 or (max(w, h) < 3.4 and r.random() < .45) or max(w, h) < 1.7:
            return fill(x0, y0, x1, y1)
        k = r.choice((.3, .38, .5, .62, .7))
        if w * r.uniform(.8, 1.25) > h:
            split(x0, y0, x0 + w * k, y1, n - 1), split(x0 + w * k, y0, x1, y1, n - 1)
        else:
            split(x0, y0, x1, y0 + h * k, n - 1), split(x0, y0 + h * k, x1, y1, n - 1)

    def fill(x0, y0, x1, y1):
        g = r.choice((.0, .03, .06))
        x0, y0, x1, y1 = x0 + g, y0 + g, x1 - g, y1 - g
        w, h, m = x1 - x0, y1 - y0, r.choice(slab)
        z = r.choice((-.75, -.5, -.3, 0, 0, .15, .3, .55))
        if any(x0 < c and a < x1 and y0 < d and b < y1 for a, b, c, d in mine):
            z = r.choice((-.95, -.8, -.6))   # stay below the blocks placed by hand
        box(x0, y0, x1, y1, -1.2, z, m)
        if z > -.4 and min(w, h) > 1.3 and r.random() < .6:   # a second, smaller plate on top
            a, b = r.uniform(.12, .3) * w, r.uniform(.12, .3) * h
            box(x0 + a, y0 + b, x1 - a * r.uniform(.4, 1), y1 - b * r.uniform(.4, 1), z, z + r.choice((.06, .12, .28)), r.choice(slab))
        elif z > -.4 and min(w, h) > 1 and r.random() < .2:   # a row of little lamps
            for i in range(4):
                box(x0 + .25 + i * .34, y0 + .25, x0 + .45 + i * .34, y0 + .45, z, z + .04, sky, .01)
    x, y = at(120, 330, .3)
    lamp((x, y, 3), (x, y, 0), '#19b8ff', 130, 3)
    split(-16, -16, 16, 16, 7)
    lamp((-14, -6, 9), (0, 0, 0), '#2a8cff', 2600, 6)
    lamp((-9, 14, 10), (0, 2, 0), '#ff6a5a', 1300, 7)
    lamp((12, -4, 14), (2, 0, 0), '#6f80ff', 2400, 9)
    world('#34387c', .45)
    camera((14, -19, 21), (0, 0, 0), ortho=17.5)


def bend():
    """tiles on the inside of a curling wall, some pushed in, some standing out"""
    r = random.Random(5)
    tiles = [mat('t%d' % i, c, .38) for i, c in enumerate(('#0a6fa6', '#08649a', '#0b7ab2', '#075a8c'))]
    gap = mat('gap', '#021420', .8)

    def at(u, v, lift):   # a waist, wide above and below, turning as it rises
        z = v
        rad = 3.0 + .20 * v * v + .012 * v ** 3
        slope = .40 * v + .036 * v * v
        t = u + .13 * v
        n = Vector((math.cos(t), math.sin(t), -slope)).normalized()
        return Vector((rad * math.cos(t), rad * math.sin(t), z)) + n * lift
    nu, nv, lo, hi = 26, 15, -5.6, 5.8
    du, dv = 2 * math.pi / nu, (hi - lo) / nv
    for i in range(nu):
        for j in range(nv):
            u0, v0, e = i * du, lo + j * dv, .010
            out = r.choice((0, 0, 0, 0, .05, .10, -.14, -.2, .22))
            k = 7   # points along each edge, so that a tile bends with the wall
            pt = lambda a, b, d: at(u0 + e + (du - 2 * e) * a / (k - 1), v0 + .018 + (dv - .036) * b / (k - 1), d)
            vs = [pt(a, b, out) for a in range(k) for b in range(k)] + [pt(a, b, -.55) for a in range(k) for b in range(k)]
            fs = [(a * k + b, (a + 1) * k + b, (a + 1) * k + b + 1, a * k + b + 1) for a in range(k - 1) for b in range(k - 1)]
            rim = [a * k for a in range(k)] + [(k - 1) * k + b for b in range(1, k)] + [a * k + k - 1 for a in range(k - 2, -1, -1)] + list(range(k - 2, 0, -1))
            fs += [(q, p, p + k * k, q + k * k) for p, q in zip(rim, rim[1:] + rim[:1])]
            me = bpy.data.meshes.new('tile')
            me.from_pydata(vs, [], fs)
            me.materials.append(r.choice(tiles))
            me.polygons.foreach_set('use_smooth', [True] * len(fs))
            o = bpy.data.objects.new('tile', me)
            bpy.context.collection.objects.link(o)
            q = o.modifiers.new('bevel', 'BEVEL')
            q.width, q.segments, q.limit_method, q.harden_normals = .02, 3, 'ANGLE', True
    vs, fs = [], []   # the dark wall behind the gaps
    for i in range(nu * 3):
        for j in range(nv * 3 + 1):
            vs.append(at(i * du / 3, lo + j * dv / 3, -.34))
    n = nv * 3 + 1
    for i in range(nu * 3):
        for j in range(n - 1):
            a, b = i * n + j, (i + 1) % (nu * 3) * n + j
            fs.append((a, b, b + 1, a + 1))
    me = bpy.data.meshes.new('wall')
    me.from_pydata(vs, [], fs)
    me.materials.append(gap)
    bpy.context.collection.objects.link(bpy.data.objects.new('wall', me))
    # the logo in the middle of the picture, bent with the wall
    eye, aim = Vector((-1.5, -8.6, 1.5)), Vector((1.35, 0, .25))
    ray = (aim - eye).normalized()

    def off(p):   # how far a point is from the line of sight
        return ((p - eye) - ray * (p - eye).dot(ray)).length
    u, v = min(((i * .01, j * .02) for i in range(-260, -40) for j in range(-100, 100)), key=lambda q: off(at(q[0], q[1], .3)))
    k, here = 1.55 / 48, at(u, v, .3)
    rad = math.hypot(here.x, here.y)
    glow, blue = mat('logo', '#eef7ff', glow=1.6), mat('dot', '#4aa3ff', glow=5)
    for px, py, pr, m in strokes(glow, blue):
        dz = (24 - py) * k
        q = at(u + (px - 24) * k / rad - .13 * dz, v + dz, .3)   # upright, though the rows of tiles lean
        bpy.ops.mesh.primitive_uv_sphere_add(radius=pr * k, segments=32, ring_count=16, location=q)
        bpy.context.object.data.materials.append(m)
        bpy.ops.object.shade_smooth()
    n = (here - Vector((0, 0, here.z))).normalized()
    lamp(here + n * 1.2, here, '#2f9dff', 24, 1.3)
    b = mat('back', '#5fb6c4', .9)
    solid([(x * 90, 26 + y * .2, z * 60) for x, y, z in CUBE], b, 0)
    lamp((16, 12, 5), (15, 26, 1), '#a8dfe8', 4200, 9)
    lamp((-10, -8, 6), (0, 0, 0), '#8fe0ff', 3300, 4)
    lamp((9, -9, 7), (1, 0, 0), '#58c4f0', 1500, 5)
    world('#0a5a78', .35)
    camera((-1.5, -8.6, 1.5), (1.35, 0, .25), lens=36, focus=5.4, stop=1.1)


SCENES = {'Circuit': circuit, 'Curl': bend}

if __name__ == '__main__':
    a = sys.argv[1:]
    draft = a[1] if a[:1] == ['--draft'] else None
    for name in (a[2:] if draft else a) or SCENES:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        SCENES[name]()
        s = bpy.context.scene
        s.render.engine = 'CYCLES'
        s.cycles.device = 'CPU'
        s.cycles.samples = 24 if draft else 56
        s.cycles.use_denoising = True
        s.cycles.denoiser = 'OPENIMAGEDENOISE'
        s.view_settings.view_transform = 'Standard'
        s.render.resolution_x, s.render.resolution_y = (960, 600) if draft else (2560, 1600)
        s.render.image_settings.file_format = 'PNG'
        top = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../files/usr/share/wallpapers/Meridian' + name)
        out = draft + '/%s.png' % name if draft else '/tmp/meridian-blocky.png'
        s.render.filepath = out
        bpy.ops.render.render(write_still=True)
        if draft:
            continue
        from PIL import Image
        os.makedirs(top + '/contents/images', exist_ok=True)
        im = Image.open(out).convert('RGB')
        im.save(top + '/contents/images/2560x1600.jpg', quality=92, subsampling=0)
        im.resize((400, 250), Image.LANCZOS).save(top + '/contents/screenshot.png')
        with open(top + '/metadata.json', 'w') as f:
            json.dump({'KPlugin': {'Id': 'Meridian' + name, 'Name': name, 'Authors': [{'Name': 'Meridian OS'}], 'License': 'CC-BY-SA-4.0'}}, f)
