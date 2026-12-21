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
| Tray | 240 x 120 x 30 mm, rim at 1180 mm, ramp edge 13 mm high |
| Globe | 140 mm across, rim at 1359 mm |
| Weight | About 4.4 kg |

## Where things are

| File | What |
|---|---|
| [cad/valet-stand.sc](cad/valet-stand.sc) | The parametric source for SolidCraft |
| [cad/valet-stand.step](cad/valet-stand.step) | The whole stand, wood included, for Fusion, FreeCAD and other CAD tools |
| [stl/](stl/) | The print files: print two of `bar-end.stl`, the tray you prefer (or both) and one of each of the others. `joint-test.stl` is only a test |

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
- 8 round magnets, 8 x 3 mm, N52 (4 in the collar, 4 in the tray), plus 4 more for a second tray
- 4 pieces of 1.75 mm filament, 6 mm long (pins between the globe halves)
- Wood glue, all-purpose glue for the printed parts, felt under the base

Drill 2 mm pilot holes in the dowels.

## Printing (Bambu X2D, matte black PETG)

Measure the dowels first. If they aren't 28.0 and 15.0 mm, change `leg_d` and `bar_d` in the design and export again.

| File | Size on the bed | Walls / infill | Supports |
|---|---|---|---|
| [bar-bracket.stl](stl/bar-bracket.stl), **print this first** | 44 x 60 x 36 mm | 5 / 40 % | No |
| [joint-test.stl](stl/joint-test.stl), **print before the shoulders** | 72 x 30 x 45 mm | 5 / 30 % | No |
| [shoulder-right.stl](stl/shoulder-right.stl), 1 of each with [shoulder-left.stl](stl/shoulder-left.stl) | 219 x 90 x 45 mm | 5 / 30 % | Under the rounded lower edge |
| [bar-end.stl](stl/bar-end.stl), **print 2** | 66 x 24 x 14 mm | 4 / 30 % | No |
| [tray-ramp-side.stl](stl/tray-ramp-side.stl) or [tray-ramp-front.stl](stl/tray-ramp-front.stl) | 240 x 120 x 30 mm | 3 / 20 % | No |
| [tray-collar.stl](stl/tray-collar.stl) | 100 x 100 x 40 mm | 5 / 40 % | No |
| [globe-top.stl](stl/globe-top.stl) | 140 x 140 x 49 mm | 4 / 100 % | Try without |
| [globe-bottom.stl](stl/globe-bottom.stl) | 140 x 140 x 84 mm | 4 / 100 % | Tree supports inside |

The two bar ends are the same part, turned around. The shoulders are not: the right one has a tab and the left one has the slot for it.

Both trays fit the 256 mm single-nozzle bed but not the 235.5 mm dual-nozzle width.

## Assembly

1. Sand and oil the wood, but keep oil off the surfaces to be glued.
2. Slide the bar bracket onto the rear leg, with the bar hole to the back.
3. Glue and screw both legs into the base. Check that they are parallel.
4. Set the bracket so the bars are 800 mm above the floor, then screw it to the leg.
5. Push the front trouser bar through the bracket, add the rear bar and both bar ends, and glue the ends.
6. Slide the right shoulder into the left one from behind, until the backs are flush. Push the joined shoulders down onto the front leg and add the two side screws.
7. Glue the magnets into the collar and the tray (see [Tray](#tray)) and let them dry. Push the collar onto the rear leg, square to the base, and add its screw from the back.
8. Glue the globe halves together over the four filament pins, and glue the post into the globe's foot. Don't glue the post into the leg: it lifts out, so the tray can come off.
9. Set the tray on the collar and push the post down through it into the leg.

The globe is optional. Without it, leave out both globe parts and cut the post to 39 mm. Glue it into the leg, so it fills the hole level with the tray floor.

## Tray

| Ramp on the side (left or right) | Ramp in front |
|---|---|
| ![tray with the ramp on one side](docs/preview-tray-side.png) | ![tray with the ramp along the front](docs/preview-tray-front.png) |

One side has no wall. The floor curves up to it over the last 40 mm, so you can hold one hand under the edge and drag rings or coins into it with the other. Things don't roll out by themselves, because they have to go up the ramp first. The floor also curves up into the other three walls with a 10 mm radius, so small things don't get stuck in corners. Leave the floor bare: felt grips coins and rings.

Both trays fit the same collar and can be swapped. The side ramp works on the left or the right: it is the same print, turned around.

### Magnets

![the collar with its four magnet pockets](docs/preview-collar.png)

The tray sits on four pairs of 8 x 3 mm magnets. The pockets in the collar are 2 mm deep, so those magnets stick out 1 mm. The pockets in the tray are 4.1 mm deep, so the collar magnets reach 1 mm into them. That holds the tray in place sideways and stops it from turning. Lift it straight up to take it off.

- **Polarity:** glue all four collar magnets with the same pole up. Then let each tray magnet snap onto a collar magnet, mark its outer face, and glue it into the tray with the marked face against the bottom of the pocket. Every tray then fits every way round.
- **Glue:** use epoxy or superglue, push the magnets to the bottom of the pockets and wipe off any excess. The magnets pull hard enough to come out of a dry pocket.
- **Mechanical watches** and cards with a magnetic stripe should stay away from the middle of the tray, because the magnets are 2 mm under the floor.
- **Children:** keep loose magnets away from small children. Swallowed magnets are dangerous.

## Shoulder joint

![the two shoulder halves pulled apart, seen from behind](docs/preview-joint.png)

A tab on the right half slides into a slot in the left half from behind. Its 45° hooks stop the halves from pulling apart, so there is no rod and no glue, and the stand can be taken apart again. The slot stops 4 mm before the front face, so from the front there is only a straight seam. The side screws keep the shoulders from twisting or lifting off the leg.

Try the fit with `joint-test.stl`. The halves should slide together by hand without rattling. The clearance is `dove_gap`, 0.15 mm per side: raise it if the joint is too tight, lower it if it is loose, then export both shoulders again.

## Load

With a 3 kg coat on the shoulders, the stand has to lean about 12° before it tips. A push of about 0.8 kg at shoulder height starts to tip it, so don't lean on it. A steel plate under the base makes it steadier.

The strength of the printed parts hasn't been tested. Load the shoulders gradually the first time.
