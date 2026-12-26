"""One watch, ten lights. Same camera and same materials, only the light changes.

blender -b --python examples/lights.py -- still 1 2 3      (light 1, 2 and 3)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent)]
import watch  # noqa: E402,F401  builds the watch
from kit import *  # noqa: E402,F403

# Each lamp: position, (width, height), power, colour. Backdrop: glow, edge, size, fill colour, fill power.
LIGHTS = {
    "Midnight": (("#141d66", "#020308", 0.6, "#0b0e1c", 0.5),
                 [((-5.5, -1.5, 3.5), (1, 6), 420, "#ffffff"), ((5.5, 1, 2.5), (0.9, 6), 520, "#5f74ff"), ((0, 2, 7), (5, 2), 380, "#fff4e6")]),
    "Golden Hour": (("#e07a2a", "#3a1206", 0.8, "#5a2410", 0.7),
                    [((-6, 3.0, 2.0), (1.2, 1.2), 950, "#ff9a3d"), ((4, -4, 5), (4, 4), 160, "#ffd2a0"), ((3, 6, 3), (5, 1), 420, "#ff6a2a")]),
    "Gallery": (("#f4f0e6", "#cfc9ba", 0.9, "#ffffff", 0.8),
                [((0, 1, 7), (7, 5), 700, "#ffffff"), ((-6, -2, 3), (2, 5), 260, "#ffffff"), ((6, -1, 3), (0.6, 5), 120, "#ffffff")]),
    "Red Room": (("#8a0d16", "#120103", 0.65, "#2a0306", 0.7),
                 [((-5, 1, 3), (1, 6), 620, "#ff2430"), ((5, 2, 4), (1, 5), 420, "#ff5a48"), ((1, -5, 6), (2, 2), 170, "#ffe0d8")]),
    "Eclipse": (("#0c0c10", "#000000", 0.5, "#050507", 0.25),
                [((0, 6.5, 2.2), (6, 0.5), 1500, "#ffffff"), ((-6, 3, 1.6), (0.5, 5), 700, "#ffffff"), ((2, -3, 7), (1.5, 1.5), 130, "#ffffff")]),
    "Neon": (("#3a0f6b", "#05010c", 0.65, "#140626", 0.6),
             [((-5, 0, 2.6), (0.7, 6), 760, "#ff1fa8"), ((5, 0, 2.6), (0.7, 6), 700, "#12d8ff"), ((0, 3, 7), (3, 1), 160, "#ffffff")]),
    "Ice": (("#b9dcec", "#4d86a6", 0.85, "#a8d4ea", 0.7),
            [((0, 4, 6), (6, 3), 620, "#dff4ff"), ((-6, -1, 3), (1, 6), 320, "#9fdcff"), ((5, -3, 4), (1, 4), 220, "#ffffff")]),
    "Emerald": (("#0b5a3c", "#010a06", 0.65, "#04170f", 0.7),
                [((-5, 1.5, 3), (1, 6), 520, "#45ffb0"), ((5, 0, 3.5), (1, 6), 420, "#ffe9b8"), ((0, 2, 7), (4, 1.5), 260, "#ffffff")]),
    "Candle": (("#3d1a08", "#060201", 0.55, "#140805", 0.5),
               [((-3.2, -3.0, 2.2), (0.5, 0.5), 900, "#ff9a45"), ((4, 5, 3), (3, 0.5), 520, "#ff7a30")]),
    "Moonrise": (("#6a63a8", "#14112b", 0.75, "#2a2550", 0.8),
                 [((3.5, 5.5, 4.5), (2.5, 2.5), 760, "#dcd8ff"), ((-5.5, -1, 3), (1, 6), 300, "#a79cff"), ((0, -5, 5), (3, 2), 110, "#ffd9ec")]),
}

s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y, s.cycles.samples = 1080, 1920, 128
s.render.image_settings.file_format = "PNG"
shot("Look", 0, 2, lambda t: orbit(-22, 44, 20.5), lambda t: (0, 0, -0.05), lens=78, fstop=5.6, focus=lambda t: (0, -0.6, 0.2))
s.frame_set(30)

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["preview"]
if args[0] == "preview":
    s.render.resolution_percentage, s.cycles.samples = 40, 32
for i, (name, (back, lamps)) in enumerate(LIGHTS.items(), 1):
    if args[1:] and str(i) not in args[1:]:
        continue
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    glow, edge, size, fill, power = back
    backdrop(glow, edge, (0.5, 0.45), size, fill, power)
    for j, (at, area, watts, color) in enumerate(lamps):
        softbox(f"{name} {j}", at, (0, 0, 0), area, watts, color)
    s.render.filepath = str(HERE.parent.parent / "build" / "lights" / args[0] / f"{i:02d} {name}.png")
    bpy.ops.render.render(write_still=True)
