# Pyramid skeptic Short: 5-second test (Blender 5.3, Eevee/GPU)

Vertical 1080x1920, 30 fps, 150 frames. Everything is built from code: no external assets except the bundled font.

## Run it (Windows, from this folder)
Set a shortcut once (adjust if Blender lives elsewhere):

    set BL="C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"

| What | Command |
|---|---|
| Open the scene in Blender to look around and scrub | `%BL% --python main.py` |
| Preview stills (half size) to `render/` | `%BL% -b --python main.py -- --preview 20,66,92,135 --scale 50` |
| Quick check of one shot | `%BL% -b --python main.py -- --render --frames 52-102 --scale 50 --samples 16` |
| **Final 5 s MP4** to `render/pyramid_test.mp4` | `%BL% -b --python main.py -- --render` |
| Also save a .blend | add `--save pyramid_test.blend` |

Eevee renders on the GPU automatically. Each shot is its own camera, switched by timeline markers. In the UI, press Numpad 0 and scrub the timeline.

## Where to tweak (config.py)
- **SHOTS**: per-shot frame range, lens and camera keys `(frame, camera_xyz, look_at_xyz)`. `whip_in`/`whip_out` keys are linear, for cut-on-motion whips. To add a shot, append a dict and raise `FRAME_END`.
- **STRIKE_FRAMES / BEND_AT**: mallet impact timing (sparks, chips, dust, flash and camera shake follow it) and when the copper tip bends.
- **OVERLAYS**: on-screen text: shot, frame, screen position, size, words with colours, and `pop` or `slam`.
- **PAL / KEY_SUN / RIM_SUN / WORLD_STRENGTH / HAZE_***: colours, sun direction and strength, sky ambient and atmospheric depth.
- **OUTLINE**: ink line thickness per object class. **EEVEE_SAMPLES / MOTION_BLUR**: quality.

## Code map (lib/)
- `util.py`: mesh primitives, stylised materials, distance haze, ink outlines (inverted hull), keyframe helper
- `world.py`: gradient sky with sun glow, key and rim suns, render and colour settings
- `environment.py`: hero granite block, quarry terraces, pyramid under construction with ramp, distant pyramids, camp, palms, canal, dunes, mesas, inked clouds, desert scatter
- `characters.py`: the modular `Worker` class (face, brows and mouth presets, headgear, kilt), plus analytic arm IK, walk cycle and pose helpers
- `cast.py`: who does what: the chiseler's strike loop, foreman, lever man, basket carrier, hauling convoy and water pourer, strike FX, dust motes
- `cameras.py` / `overlays.py`: shot cameras with markers; camera-locked bold text

## Swapping and upgrading assets
Every prop is one function call in `environment.py` or `cast.py`. To replace something with a Blender model, import your .blend or .glb object in its place and delete that call. For example, swap the code-built mallet in `cast.chiseler()` for a modelled one, parented to `w.el["L"]`. Change fonts in `FONT_CANDIDATES` (`assets/fonts`).
