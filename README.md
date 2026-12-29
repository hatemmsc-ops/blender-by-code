# Blender by code

![A mechanical watch made only with Python](images/watch.jpg)

A Claude Code skill that builds, lights and renders 3D scenes in Blender from Python. No model files, no textures, nothing to download.

The watch above is `examples/watch.py`. It has 143 parts. The gears have matching teeth and turn at the right speed for their size. It takes itself apart, puts itself back together, and it is 199 lines of code on top of a small kit.

First time with Blender or Claude Code? Start with the one page guide: [Your first render.pdf](Your%20first%20render.pdf).

## What is inside

| File | What it is |
|---|---|
| `Your first render.pdf` | One page: from nothing to your first picture |
| `SKILL.md` | The steps Claude follows: plan the parts, preview, look, fix, render |
| `kit.py` | Metals, glass, gears, screws, studio light and camera moves |
| `examples/watch.py` | The 12 second watch animation |
| `examples/lights.py` | The same watch in 10 lights |
| `examples/dark_room.py` | The same watch in a dark, warm room, with soft lights that fade |

![The same watch in 10 lights](images/lights.jpg)

## Install

You need [Blender](https://www.blender.org) 5 and [Claude Code](https://claude.com/claude-code).

```bash
git clone https://github.com/hatemmsc-ops/blender-by-code.git ~/.claude/skills/blender-by-code
```

Start a new Claude Code session and ask, for example:

> Use blender-by-code to make a 6 second shot of a camera lens that comes apart

Do you prefer a zip file? The same pack is on Gumroad: [Blender by code: starter pack](https://byhatemisa.gumroad.com/l/blender-by-code)

## Or run it without Claude

```bash
cd ~/.claude/skills/blender-by-code
blender -b --python examples/watch.py -- preview 40 120 200 340
blender -b --python examples/watch.py -- render
blender -b --python examples/lights.py -- still 1 2 3
blender -b --python examples/dark_room.py -- still 170 330
```

Pictures go to the `build` folder. On my MacBook with an M5 chip, a full quality frame of the watch takes about 2 to 6 seconds.

If your terminal cannot find `blender` on a Mac, use `/Applications/Blender.app/Contents/MacOS/Blender`.

## Good to know

1. Tested on one computer: a Mac with Blender 5.3. The kit also looks for NVIDIA, AMD and Intel cards, but I have not tested those.
2. The watch runs faster than a real one, so that you can see the wheels turn. It has no pallet fork, so it would not keep time.
3. The look of a new object still depends on you. Look at the previews and say what is wrong.

## Who made this

Hatem, from Bahrain. I make 3D, Blender and animation with AI and code, and show how each one is made: [@byhatemisa on X](https://x.com/byhatemisa) and [hatemisa.com](https://hatemisa.com). Claude wrote the code with me.

MIT licence. Use it, change it, share it.
