"""The same watch in a dark, warm room. Soft panels that fade make the metal look real.

blender -b --python examples/dark_room.py -- still 170 330
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent)]
import watch  # noqa: E402,F401  builds the watch
from kit import *  # noqa: E402,F403
from mathutils import Vector  # noqa: E402

def panel(name, at, look, size, power, color, ramp="side", parent=None, seen=False):
    """A glowing panel that fades from bright to nothing. Metal shows this fade as shape."""
    x, y = size[0] / 2, size[1] / 2
    o = link(flat(name, [[(-x, -y), (x, -y), (x, y), (-x, y)]], 0.01, 0), None, parent, at)
    o.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out, em, c, r, mul = (n.new("ShaderNode" + k) for k in ("OutputMaterial", "Emission", "TexCoord", "ValToRGB", "Math"))
    if ramp == "side":
        xyz = n.new("ShaderNodeSeparateXYZ")
        l.new(c.outputs["Generated"], xyz.inputs[0])
        l.new(xyz.outputs[0], r.inputs[0])
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.10, 0.95
    else:
        d = n.new("ShaderNodeVectorMath")
        d.operation, d.inputs[1].default_value = "DISTANCE", (0.5, 0.5, 0.5)
        l.new(c.outputs["Generated"], d.inputs[0])
        l.new(d.outputs["Value"], r.inputs[0])
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.0, 0.48
    r.color_ramp.interpolation = "EASE"
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (1, 1, 1, 1), (0, 0, 0, 1)
    mul.operation, mul.inputs[1].default_value = "MULTIPLY", power
    l.new(r.outputs[0], mul.inputs[0])
    l.new(mul.outputs[0], em.inputs[1])
    em.inputs[0].default_value = rgb(color)
    l.new(em.outputs[0], out.inputs[0])
    o.data.materials.append(m)
    o.visible_camera, o.visible_shadow = seen, False
    return o


backdrop("#0a0909", "#010101", size=0.8, fill="#0a0b10", power=0.25)
stand = group("Stand")
glow = panel("Glow", (0, 0, 0), (0, 0, -1), (15.5, 17), 0.075, "#e8b48a", "round", seen=True)
panel("Key", (-5.2, -4.6, 3.0), (0, 0, 1.0), (4.2, 12), 3.4, "#fff1e0", parent=stand)
panel("Edge", (5.6, 1.2, 2.5), (0, 0, 1.0), (1.3, 12), 13, "#d5e2ff", parent=stand)
panel("Top", (0.8, 3.0, 10), (0, 0, 0), (12, 9), 4.6, "#fff6ea", "round")
s = bpy.context.scene
s.timeline_markers.clear()
s.cycles.samples = 96
middle = lambda t: (0, 0, 2.15 - 2.1 * ease(t * 1.9 - 0.9))
shot("Apart", 2.5, 8.5, lambda t: orbit(-34 + 62 * ease(t), 21 + 21 * ease(t * 1.4 - 0.4), 18.6 - 2.6 * ease(t * 1.9 - 0.9), middle(t)), middle, lens=80, fstop=1.6)
# the glow stays straight behind the watch, whatever the camera does
glow.parent = next(o for o in bpy.data.objects if o.type == "CAMERA" and o.name.startswith("Apart"))
glow.location, glow.rotation_euler = (0, 0.6, -33), (0, 0, 0)
s.frame_start, s.frame_end = 151, 510
run(HERE.parent.parent / "build" / "dark_room")
