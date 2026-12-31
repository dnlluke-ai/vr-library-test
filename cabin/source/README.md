# Nebula ship cabin: how it's made

1. `parts.tar.gz`: every part from the 3D Builds design as its own mesh, plus `objects.json`.
2. `tex.py`: paints the skins, nebula, screens, badges and pictures.
3. `bake.py`: renders the lighting (one map per light group), the light probes and the reflections. Needs `bpy`. Run with `RES=1536 SPP=32`.
4. `pack.py`: packs the parts, collision shapes and contact shadows. `settle.json` holds the resting positions.
5. `light.py`: cleans up and compresses the lighting.
6. `build.mjs`: bundles `main.js` (three.js and Rapier) and everything above into one page.

The scripts use fixed folders (`/home/claude/cabin`, `/home/claude/vr-parts`), so change those paths to run them elsewhere.
