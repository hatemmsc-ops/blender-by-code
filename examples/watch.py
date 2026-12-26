"""A mechanical watch that puts itself together. Every part is code.

blender -b --python examples/watch.py -- preview 40 140 230 330
"""
import sys
from math import cos, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent.parent))
from kit import *  # noqa: E402,F403

LENGTH = 12.0
new_scene(seconds=LENGTH, samples=40)
backdrop("#121a5c", "#020308", size=0.62)

GOLD = material("Gold", "#e8b46a", 0.16)
BRASS = material("Brass", "#dba655", 0.26, finish="circular")
STEEL = material("Steel", "#c9ccd2", 0.14)
BRUSHED = material("Brushed", "#b9bcc4", 0.27, finish="circular")
STRIPES = material("Stripes", "#c4c6cc", 0.24, finish="stripes")
PEARL = material("Pearl", "#5d626e", 0.3, finish="pearl")
BLUED = material("Blued", "#1c2fd0", 0.18)
DIAL = material("Dial", "#1a2aa8", 0.3, finish="sunburst", Coat_Weight=0.6)
RUBY = material("Ruby", "#d3123c", 0.05, metal=0, Transmission_Weight=0.55, Coat_Weight=1.0)
ORANGE = material("Orange", "#ff5a1f", 0.35, metal=0, Coat_Weight=1.0)
WHITE = material("White", "#f4f1e8", 0.4, metal=0)

# ---------- parts that move together ----------
# name: (height when apart, seconds when it starts to move)
APART = {"case": (-2.05, 0), "plate": (-1.35, 4.7), "low": (-0.95, 4.95), "mid": (-0.62, 5.1), "high": (-0.3, 5.25),
         "bridges": (0.12, 5.45), "screws": (0.42, 5.7), "dial": (0.92, 5.95), "hour": (1.25, 6.15),
         "minute": (1.45, 6.25), "second": (1.65, 6.35), "bezel": (2.0, 6.6), "glass": (2.35, 6.8)}
G = {name: group(name) for name in APART}
for name, (z, begin) in APART.items():
    base = APART["case"][0]
    if name == "case":
        continue
    animate(G[name], "location", lambda t, z=z, b=begin: 0 if t < 2.5 else (z - base) * (1 - ease((t - b) / 1.25)),
            0, LENGTH, 2)

# ---------- case ----------
link(lathe("Body", [(1.70, -0.44), (1.94, -0.44), (2.03, -0.36), (2.06, -0.26), (2.06, 0.02), (2.03, 0.10), (1.99, 0.13),
                    (1.72, 0.13), (1.70, 0.11)]), BRUSHED, G["case"])
link(disc("Back", 1.72, 0.05), PEARL, G["case"], (0, 0, -0.41))
for sx in (-1, 1):
    for sy in (-1, 1):
        side = [(1.55, 0.08), (1.86, 0.08), (2.12, 0.01), (2.36, -0.14), (2.50, -0.34), (2.51, -0.47), (2.44, -0.50),
                (2.30, -0.40), (2.10, -0.36), (1.70, -0.36)]
        lug = link(flat("Lug", [[(sy * y, z) for y, z in side]], 0.32, 0.03), STEEL, G["case"], (sx * 1.02, 0, 0))
        lug.rotation_euler = (radians(90), 0, radians(90))
crown = link(flat("Crown", [tooth_outline(36, 0.0135)], 0.24, 0.02), STEEL, G["case"], (2.24, 0, -0.14))
crown.rotation_euler.y = radians(90)
cap = link(disc("Cap", 0.17, 0.04, 0.012), BLUED, G["case"], (2.365, 0, -0.14))
cap.rotation_euler.y = radians(90)

# ---------- movement ----------
link(disc("Plate", 1.66, 0.07, 0.012), PEARL, G["plate"], (0, 0, -0.29))
M = 0.02  # tooth size, the same for every gear so that they fit
Z = {"low": -0.20, "mid": -0.115, "high": -0.03}


def beside(p, direction, distance):
    return (p[0] + distance * cos(radians(direction)), p[1] + distance * sin(radians(direction)))


center = (0, 0)
barrel = beside(center, 125, (60 + 14) * M / 2)
third = beside(center, 15, (70 + 12) * M / 2)
fourth = beside(third, 265, (60 + 10) * M / 2)
escape = beside(fourth, 215, (50 + 8) * M / 2)
balance = (-0.56, -0.70)

# Angles follow from the centre wheel, so the teeth always meet.
drive = lambda t: 91 - 2.6 * t
a_barrel = lambda t: meshed(drive(t), 14, 125, 60)
a_third = lambda t: meshed(drive(t), 70, 15, 12)
a_fourth = lambda t: meshed(a_third(t), 60, 265, 10)
a_escape = lambda t: meshed(a_fourth(t), 50, 215, 8)
a_balance = lambda t: 150 * sin(2 * pi * 1.5 * t)


def wheel(name, at, layer, teeth, angle, pinion=0, pinion_layer=None, mat=BRASS, spokes=5):
    g = group(name, (*at, Z[layer]), G[layer])
    link(gear(name, teeth, M, spokes=spokes), mat, g)
    link(disc(name + " hub", teeth * M * 0.075, 0.05), STEEL, g)
    link(disc(name + " arbor", 0.022, 0.24), STEEL, g, (0, 0, 0.03))
    if pinion:
        link(gear(name + " pinion", pinion, M, 0.06, 0), STEEL, g, (0, 0, Z[pinion_layer] - Z[layer]))
    animate(g, "rotation_euler", lambda t: radians(angle(t)), 0, LENGTH, 2)
    return g


g = wheel("Barrel", barrel, "mid", 60, a_barrel, spokes=0)
link(disc("Drum", 0.47, 0.05, 0.012), BRUSHED, g, (0, 0, 0.03))
link(flat("Ratchet", [tooth_outline(40, 0.017)], 0.03, 0.005), STEEL, g, (0, 0, 0.07))
wheel("Centre", center, "low", 70, drive, 14, "mid")
wheel("Third", third, "mid", 60, a_third, 12, "low")
wheel("Fourth", fourth, "high", 50, a_fourth, 10, "mid")

g = group("Escape", (*escape, Z["mid"]), G["mid"])
teeth = []
for i in range(15):
    for r, a in ((0.20, 0), (0.205, 15), (0.265, 24), (0.27, 21), (0.215, 6)):
        teeth.append((r * cos(radians(i * 24 + a)), r * sin(radians(i * 24 + a))))
link(flat("Escape wheel", [teeth, *windows(4, 0.05, 0.165, 0.035)], 0.025, 0.003), STEEL, g)
link(gear("Escape pinion", 8, M, 0.06, 0), STEEL, g, (0, 0, Z["high"] - Z["mid"]))
animate(g, "rotation_euler", lambda t: radians(a_escape(t)), 0, LENGTH, 2)

g = group("Balance", (*balance, Z["high"]), G["high"])
link(flat("Balance wheel", [circle(0.50, 128), *windows(3, 0.07, 0.43, 0.055)], 0.05, 0.006), GOLD, g)
for i in range(12):
    s = link(disc("Weight", 0.026, 0.05, 0.006), GOLD, g, (0.515 * cos(i * pi / 6), 0.515 * sin(i * pi / 6), 0))
    s.rotation_euler = (radians(90), 0, i * pi / 6 + pi / 2)
animate(g, "rotation_euler", lambda t: radians(a_balance(t)), 0, LENGTH, 2)
spring = bpy.data.curves.new("Hairspring", "CURVE")
spring.dimensions, spring.bevel_depth, spring.bevel_resolution = "3D", 0.0045, 1
sp = spring.splines.new("POLY")
sp.points.add(720)
for i, p in enumerate(sp.points):
    a, r = i * 2 * pi / 80, 0.06 + 0.26 * i / 720
    p.co = (r * cos(a), r * sin(a), 0, 1)
hair = link(bpy.data.objects.new("Hairspring", spring), BLUED, G["high"], (*balance, Z["high"] + 0.045))
animate(hair, "scale", lambda t: 1 + 0.07 * sin(2 * pi * 1.5 * t), 0, LENGTH, 0)
animate(hair, "scale", lambda t: 1 + 0.07 * sin(2 * pi * 1.5 * t), 0, LENGTH, 1)

# ---------- bridges, jewels and screws ----------
for i, (p, turn) in enumerate(((barrel, 125), (center, 178), (third, 15), (fourth, -34), (escape, -73), (balance, -129))):
    rim = beside((0, 0), turn, 1.46)
    link(finger("Bridge", rim, 0.19, p, 0.105, 0.065), STRIPES, G["bridges"], (0, 0, 0.055))
    link(lathe("Setting", [(0.052, 0.085), (0.078, 0.085), (0.084, 0.10), (0.078, 0.108), (0.058, 0.103), (0.052, 0.098)], 64),
         GOLD, G["bridges"], (*p, 0))
    link(lathe("Jewel", [(0.0, 0.098), (0.012, 0.096), (0.03, 0.106), (0.048, 0.103), (0.053, 0.093), (0.053, 0.085), (0, 0.085)],
               48), RUBY, G["bridges"], (*p, 0))
    screw("Screw", 0.062, BLUED, G["screws"], (*beside((0, 0), turn, 1.16), 0.10), 35 * i)

# ---------- dial and hands ----------
link(flat("Dial", [circle(1.665, 192), circle(1.27, 192)], 0.03, 0.006), DIAL, G["dial"], (0, 0, 0.145))
link(lathe("Dial rim", [(1.25, 0.12), (1.29, 0.12), (1.29, 0.165), (1.275, 0.178), (1.262, 0.178), (1.25, 0.165)]), GOLD, G["dial"])
for i in range(60):
    a = 90 - i * 6
    p = beside((0, 0), a, 1.625 if i % 5 else 1.455)
    if i % 5:
        link(flat("Minute", [[(-0.018, -0.005), (0.018, -0.005), (0.018, 0.005), (-0.018, 0.005)]], 0.006, 0.001), WHITE, G["dial"],
             (*p, 0.163), a)
        continue
    for side in ((-0.036, 0.036) if i == 0 else (0,)):
        q = beside(p, a + 90, side)
        link(flat("Index", [[(-0.125, -0.024), (0.125, -0.024), (0.125, 0.024), (-0.125, 0.024)]], 0.05, 0.013), GOLD, G["dial"],
             (*q, 0.182), a)


def hand(name, length, width, z, angle, tail=0.2):
    g = group(name + " hand", (0, 0, z), G[name])
    shape = [(-tail, 0), (-0.05, -width * 0.55), (length * 0.3, -width), (length, -0.004), (length, 0.004),
             (length * 0.3, width), (-0.05, width * 0.55)]
    hole = [(length * 0.17, 0), (length * 0.32, -width * 0.55), (length * 0.72, 0), (length * 0.32, width * 0.55)]
    link(flat(name, [shape, hole], 0.026, 0.008), GOLD, g)
    link(disc(name + " hub", 0.085, 0.03, 0.008), GOLD, g)
    animate(g, "rotation_euler", lambda t: radians(angle(t)), 0, LENGTH, 2)


hand("hour", 0.92, 0.075, 0.205, lambda t: 150 - 4 - 0.2 * t)
hand("minute", 1.40, 0.062, 0.245, lambda t: 40 - 2.6 * (t - LENGTH) * 0.4)
g = group("second hand", (0, 0, 0.28), G["second"])
link(flat("Second", [[(-0.42, -0.02), (-0.12, -0.012), (1.52, -0.005), (1.52, 0.005), (-0.12, 0.012), (-0.42, 0.02)]], 0.014, 0.003),
     ORANGE, g)
link(disc("Second hub", 0.05, 0.03, 0.008), ORANGE, g)
animate(g, "rotation_euler", lambda t: radians(-60 - 12 * t), 0, LENGTH, 2)

# ---------- bezel and glass ----------
link(lathe("Bezel", [(1.66, 0.14), (2.0, 0.14), (2.01, 0.17), (1.95, 0.25), (1.80, 0.345), (1.72, 0.355), (1.68, 0.33), (1.66, 0.20)]),
     STEEL, G["bezel"])
R = 1.70
dome = [(R * i / 24, 0.36 + 0.10 * (1 - (i / 24) ** 2)) for i in range(24, -1, -1)]
link(lathe("Glass", dome, closed=False), clear_glass(strength=0.25), G["glass"])

if __name__ == "__main__":
    # ---------- light ----------
    softbox("Top", (0.5, 1.5, 7), (0, 0, 1), (5, 2.2), 520, "#fff4e6")
    softbox("Left strip", (-5.5, -1.5, 3.5), (0, 0, 0.8), (1.0, 6), 380, "#ffffff")
    softbox("Right strip", (5.5, 1.0, 2.5), (0, 0, 0.8), (0.9, 6), 420, "#6f82ff")
    softbox("Back rim", (0, 6, 3.5), (0, 0, 0.6), (6, 0.8), 420, "#ffd9b0")
    softbox("Front fill", (1.5, -7, 2.0), (0, 0, 0.6), (5, 3), 260, "#dfe6ff")

    # ---------- camera ----------
    mix = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b))
    # 1. close to the balance and the gears
    shot("Macro", 0, 2.5, lambda t: orbit(-30 + 20 * t, 50 - 5 * t, 4.7, (0, -0.2, 0)),
         lambda t: mix((-0.45, -0.42, 0), (0.25, -0.18, 0), t), lens=90, fstop=2.0)
    # 2. everything apart, then it closes
    middle = lambda t: (0, 0, 2.15 - 2.1 * ease(t * 1.9 - 0.9))
    shot("Apart", 2.5, 8.5, lambda t: orbit(-34 + 62 * ease(t), 21 + 21 * ease(t * 1.4 - 0.4), 16.6 - 3.2 * ease(t * 1.9 - 0.9), middle(t)),
         middle, lens=80, fstop=5.6)
    # 3. the finished watch
    shot("Hero", 8.5, 12, lambda t: orbit(24 - 26 * t, 52 + 10 * t, 13 - 1.0 * t), lambda t: (0, 0, 0), lens=88, fstop=4.0,
         focus=lambda t: (0, -0.5, 0.2))

    run(HERE.parent.parent / "build" / "watch")
