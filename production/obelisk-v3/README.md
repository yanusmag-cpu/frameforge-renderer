# Obelisk Short V3 (full rewrite)
New scene code (worlds A/B/Y, rig, FX, dressing, checks); no previous scene builders, camera rigs or chunks are used.
The shared toolkit (`lib/util.py` primitives/materials, `lib/characters.py` worker rig, `lib/world.py` sky + suns)
is kept because it is the pyramid short's look. Picture only: the voiceover, SFX and captions are mixed privately.
- Previews: edit `PREVIEW_TRIGGER.txt` -> stills per shot + verification -> `previews/<build id>/`
- Full render: edit `RENDER_TRIGGER.txt` -> 40 seam-safe chunks (20 at a time on free runners) -> joined losslessly
