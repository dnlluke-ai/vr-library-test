# Nebula ship cabin: how it's made

1. `parts.tar.gz`: every part from the 3D Builds design as its own mesh, plus `objects.json`.
   `rework.py` then rebuilds and adds to those parts (knitted blankets, deeper bed, chamfered desk, wall gear) and writes `vr-parts2`.
2. `tex.py`: paints the skins, nebula, screens, badges and pictures.
3. `bake.py`: renders the lighting (one map per light group), the light probes and the reflections. Needs `bpy`. Run with `RES=1280 SPP=32`.
4. `pack.py`: packs the parts, collision shapes and contact shadows. `settle.json` holds the resting positions.
5. `light.py`: cleans up and compresses the lighting.
6. `build.mjs`: bundles `main.js`, `computer.js` (the star chart and its list of places) (three.js and Rapier) and everything above into one page.

## The galley and laboratory

Both rooms are in the same page, behind the cabin's back door. Run these after `pack.py`:

1. `galley.py` and `lab.py`: model the two rooms (they reuse helpers from `rework.py`; `lab.py` needs scikit-image). `rooms.py` holds each room's lights, screens, glass and camera.
2. `tex2.py`: paints the runner and the extra screens.
3. `ROOM=G python3 bake.py`, then `ROOM=G python3 light.py`, and the same with `ROOM=L`: lighting for the galley and the lab.
4. `pack2.py G`, then `pack2.py L`: parts and collision shapes. Then run `build.mjs`.

## Science and sound

- `life.py` models the sixteen creatures and photographs them in Blender. `life_pack.py` turns them into the small hologram meshes and portraits in `../life`, which load when needed. Needs `bpy`, scikit-image, scipy and fast-simplification.
- `science.js`: the species, everything a scan can find, the scanner page, the probe, and the lab computer. Progress is saved in the browser under `cabin-lab`.
- `foley.js`: impact sounds for each material and the engine hum, all made in code.

The scripts use fixed folders (`/home/claude/cabin`, `/home/claude/vr-parts`, `/home/claude/vr-parts2`), so change those paths to run them elsewhere.

## The ship from outside

- `hull.py` models the Drifter round the real rooms. The space beside the galley on the port side (x -3.4 to -1.45, z 0.1 to 3.6) is kept free for an engine room. `hull_bake.py` works out the light on it (needs `bpy`), `hull_pack.py` writes `../ship`, which loads the first time somebody steps outside.
- `outside.js` draws the hull, glass, engine flames and flickering lamps. The flight round the ship, the engines and the joystick are in `main.js`.
- `hull_audit.py` fires lines through the hull from every side to find holes.

## The galaxy

`galaxy.js` is one continuous space: sixteen named places, uncharted worlds, nebulas you can fly through, and the telescope. Nebulas are worked out a tile at a time. Planets and clouds too small to make out are drawn as simple glowing dots and only become full shapes when they look big enough. `noise3.py` writes `../ship/noise.bin`, the cloud texture it needs. The older painted skies (`cosmos*.py`) are no longer used.

## Microscope and magnifying glass

`micro.js` holds the slides and draws their moving cells. Slides of creatures appear in the rack once the creature is in the lab's database. The handling of both is in `main.js`, with the sample tube (`tube...`), saved files (drawn by `science.js`, kept in the browser under `cabin-files`) and the feel of surfaces under the controller tip (`feel`).

From outside, `lookIn` draws the cabin and galley a little nearer the hull (and the cabin slightly larger), so that the real rooms fill the windows.

## Switches and drawers

`kit.py` (run by `lab.py`) makes the light switches, the drawers and what is in them, and the deep sink. `pack.py` and `pack2.py` cut out the fixed fronts they replace.

## The clock and the jars

The sign over the window shows the real time in the ship's numerals (`NUM`, `clockTick` in `main.js`); a card on the pillar translates them. `STUFF` lists what the jars hold and `WHERE` which jar holds what. `jarFx` draws each one, `jarTick` handles the twisting lids, and `slimeTick` is the stretchy slime.

## Flying, doors and soft things

- `galaxy.js` spreads places over about 6400 by 4200 units (one unit is 200 m). Near a world a finer cap of ground replaces the sphere, with terrain, haze and an atmosphere.
- `main.js`: `handFly` is flight by stick and trigger, `doorGrab` and `doorTick` are the sliding doors, `dent` and the `Tp` uniform press dimples into cushions. Grabbing a resting blanket leaves every point where it lies until it is pulled.

## The engine room

On the port side behind the galley's sink wall, entered from the laboratory. `engine.py` models it (with `engine_kit.py` for loose things, drawers and the switch, and `engine_solid.py` for collision shapes). Then run `tex2.py`, `ROOM=E python3 bake.py`, `ROOM=E python3 light.py`, `pack2.py E` and `build.mjs`. In `main.js`, `engineRoom` adds the turning core, scopes, start button, door plate and the sign in the ship's letters (`RUNE`); `engineTick` ties them to the engines and the ship's speed. The opening in the lab wall is cut when the page loads.

## Working on the engine

`engine_svc.py` models the service points on the E-37, the tips of the wall tools, and five small mechanisms with covers that open; it writes `svc_e.json`, which `pack2.py E` puts into the page. In `main.js`, `JOBS` lists the eight jobs, `svcDrive` holds a tool on its nut, lever or loop, `drillAt` and `weldAt` are the powered tools, `HNG` is every cover a hand can move, `MK` the mechanisms, and `drawE` paints the engine computer. Progress is kept in the browser under `cabin-engine`; jobs come back after a good while with the engines running.
