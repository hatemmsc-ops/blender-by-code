"""Small kit for product shots in Blender, written only in code.

Units are centimetres, Z is up, angles are degrees and times are seconds.
"""
import math
import sys
from math import asin, atan2, cos, pi, radians, sin

import bpy
from mathutils import Vector

FPS = 30


# ---------- setup ----------
def new_scene(size=(1080, 1350), seconds=10, samples=96):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            s.cycles.device = "GPU"
            break
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.05
    s.cycles.use_denoising = True
    s.cycles.denoising_use_gpu = True
    s.cycles.max_bounces = 8
    s.cycles.sample_clamp_indirect = 4
    s.render.use_persistent_data = True
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = 0.4
    s.render.resolution_x, s.render.resolution_y = size
    s.render.fps = FPS
    s.frame_start, s.frame_end = 1, round(seconds * FPS)
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.world = bpy.data.worlds.new("World")
    return s


def link(obj, mat=None, parent=None, at=(0, 0, 0), rot=0):
    bpy.context.collection.objects.link(obj)
    obj.location = at
    obj.rotation_euler.z = radians(rot)
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def group(name, at=(0, 0, 0), parent=None):
    return link(bpy.data.objects.new(name, None), parent=parent, at=at)


# ---------- materials ----------
def rgb(value):
    c = [int(value[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]


def material(name, color, rough=0.25, metal=1.0, finish="polished", **extra):
    """finish: polished, brushed, circular, sunburst, stripes or pearl."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Base Color"].default_value = rgb(color)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    for key, val in extra.items():
        p.inputs[key.replace("_", " ")].default_value = val
    if finish == "polished":
        return m

    coord = n.new("ShaderNodeTexCoord").outputs["Object"]

    def maths(op, a, b=0.0):
        node = n.new("ShaderNodeMath")
        node.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                node.inputs[i].default_value = v
            else:
                l.new(v, node.inputs[i])
        return node.outputs[0]

    def bump(height, strength, distance=0.01, normal=None):
        node = n.new("ShaderNodeBump")
        node.inputs["Strength"].default_value = strength
        node.inputs["Distance"].default_value = distance
        l.new(height, node.inputs["Height"])
        if normal:
            l.new(normal, node.inputs["Normal"])
        return node.outputs[0]

    def noise(scale):
        mapping = n.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = scale
        l.new(coord, mapping.inputs["Vector"])
        tex = n.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 1
        tex.inputs["Detail"].default_value = 3
        l.new(mapping.outputs[0], tex.inputs["Vector"])
        return tex.outputs[0]

    xyz = n.new("ShaderNodeSeparateXYZ")
    l.new(coord, xyz.inputs[0])
    if finish in ("circular", "sunburst"):
        tangent = n.new("ShaderNodeTangent")
        tangent.direction_type, tangent.axis = "RADIAL", "Z"
        l.new(tangent.outputs[0], p.inputs["Tangent"])
        p.inputs["Anisotropic"].default_value = 0.85
        p.inputs["Anisotropic Rotation"].default_value = 0.25 if finish == "sunburst" else 0
        radius = maths("SQRT", maths("ADD", maths("POWER", xyz.outputs[0], 2), maths("POWER", xyz.outputs[1], 2)))
        lines = radius if finish == "circular" else maths("ARCTAN2", xyz.outputs[1], xyz.outputs[0])
        tex = n.new("ShaderNodeTexNoise")
        tex.noise_dimensions = "1D"
        tex.inputs["Scale"].default_value = 90
        l.new(lines, tex.inputs["W"])
        l.new(bump(tex.outputs[0], 0.12, 0.004), p.inputs["Normal"])
    elif finish == "brushed":
        l.new(bump(noise((3, 160, 160)), 0.18, 0.004), p.inputs["Normal"])
    elif finish == "stripes":
        saw = maths("FRACT", maths("MULTIPLY", xyz.outputs[0], 7.5))
        fine = bump(noise((220, 3, 3)), 0.12, 0.003)
        l.new(bump(maths("POWER", saw, 2), 0.55, 0.012, fine), p.inputs["Normal"])
    elif finish == "pearl":
        cells = [maths("SUBTRACT", maths("FRACT", maths("MULTIPLY", xyz.outputs[i], 8)), 0.5) for i in (0, 1)]
        radius = maths("SQRT", maths("ADD", maths("POWER", cells[0], 2), maths("POWER", cells[1], 2)))
        rings = maths("SINE", maths("MULTIPLY", radius, 75))
        dome = bump(radius, 0.5, 0.02)
        l.new(bump(rings, 0.25, 0.003, dome), p.inputs["Normal"])
    return m


def clear_glass(name="Glass", strength=1.0):
    """Reflects like glass but lets light straight through, so it renders without noise."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out, mix = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeMixShader")
    clear, shine, edge = n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeBsdfGlossy"), n.new("ShaderNodeFresnel")
    shine.inputs["Roughness"].default_value = 0.01
    edge.inputs["IOR"].default_value = 1 + 0.35 * strength
    l.new(edge.outputs[0], mix.inputs[0])
    l.new(clear.outputs[0], mix.inputs[1])
    l.new(shine.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs[0])
    return m


# ---------- shapes ----------
def finish_mesh(mesh, angle=32):
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=radians(angle))
    return mesh


def flat(name, outlines, thick, bevel=0.006):
    """A flat machined part. Outlines are lists of 2D points; inner ones become holes."""
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.fill_mode = "2D", "BOTH"
    c.extrude = thick / 2 - bevel
    c.bevel_depth, c.bevel_resolution, c.offset = bevel, 2, -bevel
    for points in outlines:
        sp = c.splines.new("POLY")
        sp.points.add(len(points) - 1)
        for p, (x, y) in zip(sp.points, points):
            p.co = (x, y, 0, 1)
        sp.use_cyclic_u = True
    tmp = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(tmp)
    mesh = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    return bpy.data.objects.new(name, finish_mesh(mesh))


def lathe(name, profile, steps=192, closed=True):
    """Spin a list of (radius, height) points around Z."""
    verts = [(r * cos(2 * pi * i / steps), r * sin(2 * pi * i / steps), z) for i in range(steps) for r, z in profile]
    k = len(profile)
    faces = [(i * k + j, (i + 1) % steps * k + j, (i + 1) % steps * k + (j + 1) % k, i * k + (j + 1) % k)
             for i in range(steps) for j in range(k if closed else k - 1)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    return bpy.data.objects.new(name, finish_mesh(mesh))


def circle(r, steps=96, at=(0, 0)):
    return [(at[0] + r * cos(2 * pi * i / steps), at[1] + r * sin(2 * pi * i / steps)) for i in range(steps)]


def disc(name, r, thick, bevel=0.006, holes=()):
    return flat(name, [circle(r, 160), *holes], thick, bevel)


def tooth_outline(teeth, module):
    r, pitch = teeth * module / 2, 2 * pi / teeth
    shape = [(r - 1.25 * module, 0.33), (r, 0.235), (r + 0.7 * module, 0.13), (r + module, 0.06)]
    shape = [(rad, -a) for rad, a in shape] + [(rad, a) for rad, a in reversed(shape)]
    return [(rad * cos((i + a) * pitch), rad * sin((i + a) * pitch)) for i in range(teeth) for rad, a in shape]


def windows(count, r_in, r_out, spoke):
    """Cut outs between the spokes of a wheel."""
    out = []
    for i in range(count):
        mid, half = 2 * pi * i / count, lambda r: pi / count - asin(min(0.99, spoke / 2 / r))
        arc = lambda r, d: [(r * cos(mid + d * half(r) * (2 * j / 24 - 1)), r * sin(mid + d * half(r) * (2 * j / 24 - 1)))
                            for j in range(25)]
        out.append(arc(r_out, 1) + arc(r_in, -1))
    return out


def gear(name, teeth, module, thick=0.035, spokes=5, spoke=0.05):
    r = teeth * module / 2
    holes = windows(spokes, r * 0.24, r * 0.84, spoke) if spokes else []
    return flat(name, [tooth_outline(teeth, module), *holes], thick, min(0.005, thick / 5))


def finger(name, a, ra, b, rb, thick, bevel=0.012):
    """A tapered arm with round ends, from point a to point b."""
    d = atan2(b[1] - a[1], b[0] - a[0])
    turn = asin((ra - rb) / math.dist(a, b))
    end = lambda c, r, s, e: [(c[0] + r * cos(s + (e - s) * i / 24), c[1] + r * sin(s + (e - s) * i / 24)) for i in range(25)]
    return flat(name, [end(b, rb, d - pi / 2 + turn, d + pi / 2 - turn) + end(a, ra, d + pi / 2 - turn, d + 1.5 * pi + turn)],
                thick, bevel)


def screw(name, r, mat, parent, at, turn=0):
    g = group(name, at, parent)
    half = [(r * cos(a), r * sin(a)) for a in [radians(10 + 160 * i / 30) for i in range(31)]]
    link(flat(name, [half, [(-x, -y) for x, y in half]], 0.03, 0.005), mat, g, (0, 0, 0.015))
    link(disc(name, r * 0.98, 0.02, 0.003), mat, g, (0, 0, -0.008))
    g.rotation_euler.z = radians(turn)
    return g


def meshed(angle, teeth, direction, other_teeth):
    """Angle of the second gear so that its teeth sit in the gaps of the first. All in degrees."""
    return direction + 180 + 180 / other_teeth - (angle - direction) * teeth / other_teeth


# ---------- light and camera ----------
def softbox(name, at, look, size, power, color="#ffffff"):
    lamp = bpy.data.lights.new(name, "AREA")
    lamp.shape, lamp.size, lamp.size_y = "RECTANGLE", *size
    lamp.energy, lamp.color = power, rgb(color)[:3]
    o = link(bpy.data.objects.new(name, lamp), at=at)
    o.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return o


def backdrop(center="#26309a", edge="#04050c", at=(0.5, 0.52), size=0.75, fill="#0b0e1c", power=0.5):
    """A soft glow behind the subject that stays fixed to the frame."""
    w = bpy.context.scene.world
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    n.clear()
    out, mix = n.new("ShaderNodeOutputWorld"), n.new("ShaderNodeMixShader")
    seen, unseen = n.new("ShaderNodeBackground"), n.new("ShaderNodeBackground")
    unseen.inputs[0].default_value, unseen.inputs[1].default_value = rgb(fill), power
    coord, dist, ramp, path = (n.new("ShaderNode" + k) for k in ("TexCoord", "VectorMath", "ValToRGB", "LightPath"))
    dist.operation = "DISTANCE"
    dist.inputs[1].default_value = (*at, 0)
    ramp.color_ramp.interpolation = "EASE"
    ramp.color_ramp.elements[0].color = rgb(center)
    ramp.color_ramp.elements[1].color = rgb(edge)
    ramp.color_ramp.elements[1].position = size
    l.new(coord.outputs["Window"], dist.inputs[0])
    l.new(dist.outputs["Value"], ramp.inputs[0])
    l.new(ramp.outputs[0], seen.inputs[0])
    l.new(path.outputs["Is Camera Ray"], mix.inputs[0])
    l.new(unseen.outputs[0], mix.inputs[1])
    l.new(seen.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs[0])


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * x * (x * (x * 6 - 15) + 10)


def animate(obj, path, value, start, end, index=-1):
    """Key obj.path on every frame from value(seconds)."""
    for f in range(round(start * FPS) + 1, round(end * FPS) + 2):
        v = value((f - 1) / FPS)
        if index >= 0:
            getattr(obj, path)[index] = v
        else:
            setattr(obj, path, v)
        obj.keyframe_insert(path, index=index, frame=f)


def shot(name, start, end, position, look, lens=85, fstop=4.0, focus=None):
    """A camera from start to end. position(t), look(t) and focus(t) get 0 to 1 and return points."""
    cam = bpy.data.cameras.new(name)
    cam.lens, cam.sensor_width = lens, 36
    cam.dof.use_dof, cam.dof.aperture_fstop = True, fstop
    o = link(bpy.data.objects.new(name, cam))
    last = None
    for f in range(round(start * FPS) + 1, round(end * FPS) + 1):
        t = ((f - 1) / FPS - start) / (end - start)
        p, q = Vector(position(t)), Vector(look(t))
        turn = (q - p).to_track_quat("-Z", "Y")
        last = turn.to_euler("XYZ", last) if last else turn.to_euler()     # never flips by a full turn, which motion blur would smear
        o.location, o.rotation_euler = p, last
        cam.dof.focus_distance = (Vector((focus or look)(t)) - p).length
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
        cam.dof.keyframe_insert("focus_distance", frame=f)
    s = bpy.context.scene
    s.timeline_markers.new(name, frame=round(start * FPS) + 1).camera = o
    s.camera = s.camera or o
    return o


def orbit(turn, height, distance, around=(0, 0, 0)):
    """A point on a sphere around a target. turn 0 is in front, height is the angle above the table."""
    a, e = radians(turn - 90), radians(height)
    return (around[0] + distance * cos(e) * cos(a), around[1] + distance * cos(e) * sin(a), around[2] + distance * sin(e))


# ---------- output ----------
def run(folder):
    """After --: preview 1 60 120, still 90, or render. Preview is half size with fewer samples."""
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["preview"]
    s = bpy.context.scene
    s.render.image_settings.file_format = "PNG"
    if args[0] == "render":
        s.render.use_overwrite, s.render.use_placeholder = False, False
        if len(args) == 3:
            s.frame_start, s.frame_end = int(args[1]), int(args[2])
        s.render.filepath = f"{folder}/frames/"
        bpy.ops.render.render(animation=True)
        return
    if args[0] == "preview":
        s.render.resolution_percentage, s.cycles.samples = 50, 32
    for f in map(int, args[1:] or [1, s.frame_end // 2, s.frame_end]):
        s.frame_set(f)
        s.camera = [m.camera for m in sorted(s.timeline_markers, key=lambda m: m.frame) if m.frame <= f][-1]
        s.render.filepath = f"{folder}/{args[0]}/{f:04d}.png"
        bpy.ops.render.render(write_still=True)
