# Valet stand

A free-standing clothes stand for laying out the next day's outfit in the bedroom. It mixes light wood with matte black 3D-printed parts.

The front leg carries only the shoulders, so a buttoned shirt, a sweater or a dress drops straight over them with nothing in the way. The taller rear leg carries the trouser bars, the tray and a wire globe, open at the top, for earrings, necklaces and other small things.

![the whole stand](docs/preview.png)

| Top | Back |
|---|---|
| ![tray, globe and shoulders](docs/preview-top.png) | ![trouser bars from behind](docs/preview-back.png) |

## Status

| Step | State |
|---|---|
| Design, parametric (SolidCraft) | ✅ Done, Dec 2026 |
| No overlapping parts, all parts fit a 256 x 256 mm bed | ✅ Checked in the model |
| Balance with a 3 kg coat | ✅ Calculated, not tested |
| Buy the wood and measure the real dowels | ⬜ |
| Print `bar-bracket.stl`: tests both dowel fits | ⬜ |
| Print `joint-test.stl`: how the shoulder halves slide together | ⬜ |
| Print the other parts | ⬜ |
| Assemble and load test | ⬜ |

## Size

| | |
|---|---|
| Base | 450 x 300 mm |
| Shoulders | 410 mm wide, 1120 mm high |
| Trouser bars | 400 mm long, 800 mm high, 27 mm between them |
| Tray | 240 x 120 x 30 mm, rim at 1180 mm |
| Globe | 140 mm across, rim at 1359 mm |
| Weight | About 4.4 kg |

## Where things are

| File | What |
|---|---|
| [cad/valet-stand.sc](cad/valet-stand.sc) | The parametric source for SolidCraft |
| [cad/valet-stand.step](cad/valet-stand.step) | The whole stand, wood included, for Fusion, FreeCAD and other CAD tools |
| [stl/](stl/) | The print files: print two of `bar-end.stl` and one of each of the others. `joint-test.stl` is only a test |

## Wood

| Part | Qty | Size |
|---|---|---|
| Base, oak or ash | 1 | 450 x 300 x 27 mm, corners rounded to 30 mm |
| Front leg | 1 | 28 mm dowel, 1081 mm |
| Rear leg | 1 | 28 mm dowel, 1140 mm |
| Trouser bars | 2 | 15 mm dowel, 400 mm |
| Globe post, painted black | 1 | 10 mm dowel, 126 mm |

**Base holes:** two, centred on the 450 mm width, 80 mm in from the front and back edges. Drill 28 mm, 20 mm deep from the top, then a 5 mm screw hole through from below, countersunk.

**Rear leg:** a 10 mm hole, 30 mm deep, in the centre of the top end.

## Hardware

- 2 wood screws, 5 x 50 mm, countersunk (base to legs)
- 4 wood screws, 3.5 x 16 mm (two in the shoulders, one in the bar bracket, one in the tray collar)
- 1 wood screw, 3 x 16 mm (bracket to the front trouser bar, from below)
- 4 pan-head screws for plastic, 3 x 8 mm (tray to collar)
- 4 pieces of 1.75 mm filament, 6 mm long (pins between the globe halves)
- Wood glue, all-purpose glue for the printed parts, felt for the tray and under the base

Drill 2 mm pilot holes in the dowels.

## Printing (Bambu X2D, matte black PETG)

Measure the dowels first. If they aren't 28.0 and 15.0 mm, change `leg_d` and `bar_d` in the design and export again.

| File | Size on the bed | Walls / infill | Supports |
|---|---|---|---|
| [bar-bracket.stl](stl/bar-bracket.stl), **print this first** | 44 x 60 x 36 mm | 5 / 40 % | No |
| [joint-test.stl](stl/joint-test.stl), **print before the shoulders** | 72 x 30 x 45 mm | 5 / 30 % | No |
| [shoulder-right.stl](stl/shoulder-right.stl), 1 of each with [shoulder-left.stl](stl/shoulder-left.stl) | 219 x 90 x 45 mm | 5 / 30 % | Under the rounded lower edge |
| [bar-end.stl](stl/bar-end.stl), **print 2** | 66 x 24 x 14 mm | 4 / 30 % | No |
| [tray.stl](stl/tray.stl) | 240 x 120 x 30 mm | 3 / 20 % | No |
| [tray-collar.stl](stl/tray-collar.stl) | 70 x 70 x 40 mm | 5 / 40 % | No |
| [globe-top.stl](stl/globe-top.stl) | 140 x 140 x 49 mm | 4 / 100 % | Try without |
| [globe-bottom.stl](stl/globe-bottom.stl) | 140 x 140 x 84 mm | 4 / 100 % | Tree supports inside |

The two bar ends are the same part, turned around. The shoulders are not: the right one has a tab and the left one has the slot for it.

The tray fits the 256 mm single-nozzle bed but not the 235.5 mm dual-nozzle width.

## Assembly

1. Sand and oil the wood, but keep oil off the surfaces to be glued.
2. Slide the bar bracket onto the rear leg, with the bar hole to the back.
3. Glue and screw both legs into the base. Check that they are parallel.
4. Set the bracket so the bars are 800 mm above the floor, then screw it to the leg.
5. Push the front trouser bar through the bracket, add the rear bar and both bar ends, and glue the ends.
6. Slide the right shoulder into the left one from behind, until the backs are flush. Push the joined shoulders down onto the front leg and add the two side screws.
7. Screw the tray to its collar, fit it on the rear leg and add the screw from the back.
8. Glue the post into the rear leg and the globe onto the post. Line the tray with felt.

The globe is optional. Without it, leave out the post and both globe parts; the felt covers the hole in the tray.

## Shoulder joint

![the two shoulder halves pulled apart, seen from behind](docs/preview-joint.png)

A tab on the right half slides into a slot in the left half from behind. Its 45° hooks stop the halves from pulling apart, so there is no rod and no glue, and the stand can be taken apart again. The slot stops 4 mm before the front face, so from the front there is only a straight seam. The side screws keep the shoulders from twisting or lifting off the leg.

Try the fit with `joint-test.stl`. The halves should slide together by hand without rattling. The clearance is `dove_gap`, 0.15 mm per side: raise it if the joint is too tight, lower it if it is loose, then export both shoulders again.

## Load

With a 3 kg coat on the shoulders, the stand has to lean about 12° before it tips. A push of about 0.8 kg at shoulder height starts to tip it, so don't lean on it. A steel plate under the base makes it steadier.

The strength of the printed parts hasn't been tested. Load the shoulders gradually the first time.
