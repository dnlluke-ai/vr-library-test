# Nebula ship cabin: how it's made

1. `parts.tar.gz`: every part from the 3D Builds design as its own mesh, plus `objects.json`.
   `rework.py` then rebuilds and adds to those parts (knitted blankets, deeper bed, chamfered desk, wall gear) and writes `vr-parts2`.
2. `tex.py`: paints the skins, nebula, screens, badges and pictures.
   `cosmos.py final` paints the sixteen views and a sharper close-up of every sight in `sights.json` (about 90 minutes), then `crisp.py` lifts the contrast of two nebulas. The pictures live in `../sky` and load when needed. Needs `numba`.
3. `bake.py`: renders the lighting (one map per light group), the light probes and the reflections. Needs `bpy`. Run with `RES=1280 SPP=32`.
4. `pack.py`: packs the parts, collision shapes and contact shadows. `settle.json` holds the resting positions.
5. `light.py`: cleans up and compresses the lighting.
6. `build.mjs`: bundles `main.js`, `computer.js` (the star chart and its list of places) (three.js and Rapier) and everything above into one page.

The scripts use fixed folders (`/home/claude/cabin`, `/home/claude/vr-parts`, `/home/claude/vr-parts2`), so change those paths to run them elsewhere.
