---
name: blender-by-code
description: Build, light, animate and render product style 3D scenes in Blender from Python only, with real looking metal, gears, studio light and camera moves. Use when the user asks for a Blender render, a 3D product shot, an exploded view, a mechanical object, or a 3D animation, and does not want to open Blender.
---

# Blender by code

You write the scene, run Blender in the background, look at the frames and fix them. The user does not need to open Blender.

## Work in this order

1. **Agree the shot.** Object, length, frame size, mood. Pick a light from `examples/lights.py`.
2. **List the parts before you model.** Real objects look real because of small parts: screws, rims, gaps, edges. Look up how the object is built.
3. **Write one scene file** that imports `kit`. Copy the structure of `examples/watch.py`: materials, groups, parts, light, camera, `run`.
4. **Preview and look.** Render 4 to 8 small frames across the video, open every one, and fix what is wrong. A script that ran without errors can still give an empty frame.

   ```bash
   blender -b --python-exit-code 1 --python my_scene.py -- preview 1 60 120 240
   ```

5. **Time one full frame** with `still`, tell the user how long the video will take, then render. If it stops, run it again and it carries on from the first missing frame.

   ```bash
   blender -b --python-exit-code 1 --python my_scene.py -- render
   ffmpeg -framerate 30 -i build/my_scene/frames/%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p my_scene.mp4
   ```

## What is in kit.py

| Need | Use |
|---|---|
| Set up Cycles and the graphics card | `new_scene(size, seconds, samples)` |
| Metals and lacquer | `material(name, color, rough, metal, finish)` with finish `polished`, `brushed`, `circular`, `sunburst`, `stripes` or `pearl` |
| Glass that renders without noise | `clear_glass(strength=0.25)` |
| Flat machined part with holes and clean edges | `flat(name, outlines, thick, bevel)`, `disc`, `finger` |
| Round part | `lathe(name, profile)` |
| Gears that fit | `gear(name, teeth, module)` and `meshed(...)` |
| Screws | `screw(...)` |
| Parts that move together | `group(name)` and `animate(obj, path, value, start, end)` |
| Studio light | `softbox(...)` and `backdrop(...)` |
| Camera | `shot(name, start, end, position, look, lens, fstop, focus)` with `orbit(turn, height, distance)` |

## What makes it look real

1. **Bevel every edge.** Sharp edges catch no light. `flat` does this for you.
2. **Light the reflections, not the object.** Metal shows what is around it. Use long, narrow softboxes at the sides and one from behind.
3. **Mix finishes.** Polished next to brushed reads as metal. One finish everywhere reads as plastic.
4. **Long lens, small camera moves.** 80 to 100 mm. Ease in and out.
5. **Gears:** use the same `module` for all of them, put centres `(teeth_a + teeth_b) * module / 2` apart, and get each angle from `meshed`.
6. **Dark object on a dark background:** add a rim light before you add brightness.

## Rules

1. Look at the frames before you say it works.
2. Do not copy a real brand's logo or a design that belongs to someone.
3. Tell the user what you did not check.
