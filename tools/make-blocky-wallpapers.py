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


def circuit():
    """a city of flat slabs seen from above, with light running in the gaps"""
    r = random.Random(20)
    slab = [mat('s%d' % i, c, .42) for i, c in enumerate(('#4a4f92', '#3e4280', '#555a9e', '#36366a', '#5c528c', '#302f5c'))]
    dark = mat('floor', '#1a1840', .6)
    cyan, orange, sky = mat('cyan', '#12c4ff', glow=7), mat('orange', '#ff7a18', glow=6), mat('sky', '#46b4ff', glow=4)
    box(-40, -40, 40, 40, -1.2, -1, dark, 0)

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
        g = r.choice((.0, .03, .06, .16))
        x0, y0, x1, y1 = x0 + g, y0 + g, x1 - g, y1 - g
        w, h, m = x1 - x0, y1 - y0, r.choice(slab)
        z = r.choice((-.75, -.5, -.3, 0, 0, .15, .3, .55, .9))
        box(x0, y0, x1, y1, -1, z, m)
        if min(w, h) > 1.3 and r.random() < .5:   # a second, smaller plate on top
            a, b = r.uniform(.12, .3) * w, r.uniform(.12, .3) * h
            box(x0 + a, y0 + b, x1 - a * r.uniform(.4, 1), y1 - b * r.uniform(.4, 1), z, z + r.choice((.06, .12, .28)), r.choice(slab))
        elif min(w, h) > 1 and r.random() < .16:   # a row of little lamps
            for i in range(4):
                box(x0 + .25 + i * .34, y0 + .25, x0 + .45 + i * .34, y0 + .45, z, z + .04, sky, .01)
    split(-15, -15, 15, 15, 7)
    # long beams across, and the lights beside them
    for y, z, w in ((3.1, 1.25, .75), (-2.2, 1.05, 1.5)):
        box(-20, y, 2.6 if y > 0 else 1.2, y + w, -1, z, slab[0 if y > 0 else 4])
    box(-20, -2.72, -3.4, -2.3, -1, .62, cyan, 0)
    box(1.35, -2.1, 2.5, -.8, -1, .95, orange, .02)
    box(5.6, 1.4, 5.95, 5.6, -1, .85, orange, .02)
    box(-1.6, -5.6, -1.35, -3.2, -1, .8, orange, .02)
    box(7.6, -5.2, 7.85, -1.4, -1, .7, cyan, .02)
    lamp((-14, -6, 9), (0, 0, 0), '#2a8cff', 2600, 6)
    lamp((-9, 14, 10), (0, 2, 0), '#ff6a5a', 1300, 7)
    lamp((12, -4, 14), (2, 0, 0), '#6f80ff', 2600, 9)
    world('#34387c', .5)
    camera((14, -19, 21), (.6, -.4, 0), ortho=17.5)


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
        s.cycles.samples = 24 if draft else 90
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
