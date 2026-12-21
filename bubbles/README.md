# Bubbles

A shower hose nozzle that whips bubble bath into foam. Five thin jets fan out from the top of a knob with five round lobes. One printed part, no supports.

![the knob with its five jet holes](docs/preview.png)

| Side | Cut in half |
|---|---|
| ![side view](docs/side.png) | ![the bore splitting into tapered channels](docs/section.png) |

## Status

| Step | State |
|---|---|
| Design (SolidCraft) | ✅ Done, Dec 2026 |
| Mesh watertight, overhangs and walls | ✅ Checked in the model |
| Slice and print | ⬜ |
| Thread fits the hose, no leaks | ⬜ |
| Test in the bath | ⬜ |

## Size

| | |
|---|---|
| Overall | 50 mm across, 34 mm high |
| Thread | G1/2" male (ISO 228), 10 mm long, 0.1 mm smaller in radius so it fits when printed |
| Bore | 12 mm |
| Jets | 5 holes, 1.4 mm, tilted 20° outwards |
| Thinnest wall | 3.2 mm, at the bottom of the thread |

## Where things are

| File | What |
|---|---|
| [cad/bubbles.sc](cad/bubbles.sc) | The source for SolidCraft. `jet_d` sets the hole size |
| [cad/bubbles.step](cad/bubbles.step) | For Fusion, FreeCAD and other CAD tools |
| [stl/bubbles.stl](stl/bubbles.stl) | The print file, thread down |

## Printing

| Setting | Value |
|---|---|
| Material | PETG |
| Layers | 0.16 mm or finer |
| Walls | 5 to 6, so water can't seep into the infill |
| Supports | Off |
| Brim | 5 mm, the knob is wider than its foot |

The knob flares out at 45° above the thread and the bore ends in a 45° cone, so neither needs supports. If the holes print tight, clear them with a 1.4 mm drill bit.

## Use

1. Unscrew the shower head and keep the rubber washer in the hose nut.
2. Screw the knob on by hand. Don't force it: the plastic thread can snap.
3. Test it at low flow first, pointing away from your face.
4. Add bubble bath and aim the jets straight down at the water. From 15 cm away they land in a ring about 13 cm across.

Check the water temperature, and keep an eye on children while they use it.

## How it works

The bore splits into five channels that narrow smoothly to 1.4 mm, so little pressure is lost before the water leaves. The jets can't go above the pressure in the hose. Smaller holes give faster jets but clog sooner with limescale.
