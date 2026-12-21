# Palácio da Pena, 1:400

A multicolour 3D print of the Palácio da Pena in Sintra, Portugal, on its wooded hill. It measures 310 × 212.5 × 134.5 mm and is set up for the Bambu Lab H3C, in eight PLA colours and without supports.

![the palace from the entrance side](docs/preview.png)

| Courtyard side | North side |
|---|---|
| ![courtyard side](docs/preview-courtyard.png) | ![north side](docs/preview-north.png) |

## Status

| Step | State |
|---|---|
| Model | Done, windows counted per floor from photos ([table](docs/windows.md)) |
| Mesh checks | Every part watertight, nothing floating, only small ledges overhang |
| Bambu Studio | The project loads for the H3C; test-sliced with H2S settings only |
| Slice for the H3C | To do in the Bambu Studio window (the command line can't slice for the H3C) |
| Print | Not printed yet; print one broadleaf tree with some ground first to judge the mixed green |

## Print

Open [stl/pena-palace.3mf](stl/pena-palace.3mf) in Bambu Studio: one object with nine named parts, 0.12 mm layers. With H2S settings one colour takes about 44 hours and 586 g.

| Filament | Colour | Used for |
|---|---|---|
| 1 | grey `#8D8B86` | rock, walls, stone corners |
| 2 | ochre yellow `#F0AE1B` | yellow wings, great tower, gold domes |
| 3 | red `#B3262B` | monastery, clock tower |
| 4 | violet grey `#8C86A6` | tiled wing |
| 5 | bone white `#E9E4D8` | battlements, window frames |
| 6 | terracotta `#C9683C` | roofs |
| 7 | slate `#3F4A54` | great dome, glass |
| 8 | dark green `#2F5D3A` | conifers and shaded ground |
| 9 (mix) | yellow 2 + green 8, half each, about `#758C29` | broadleaf trees and light ground |

- Slot 9 is a mixed filament, so it needs no ninth spool: whole layers alternate between yellow and green.
- Leave "Mixed color sublayer" off. It would cut the 0.12 mm layers into 0.06 mm, under the nozzle's 0.08 mm minimum.
- The H3C profile sets its eighth tool up for TPU (2.85 mm), which leaves eight heads for PLA.

## Change and rebuild

The model is a Python script, [cad/build.py](cad/build.py). `SCALE` is millimetres per metre.

```bash
cd cad
pip install numpy scipy shapely manifold3d pyvista
python build.py          # the model, into out/
python check.py 0 1      # floating parts, overhangs, mesh
python export.py         # out/pena-palace.3mf and one STL per colour
python render.py         # pictures
```

`h3c-project-settings.json` must stay: Bambu Studio crashes on a Bambu 3MF without project settings. `profiles.py` and `mix.py` are the helpers it was made with.

## Sources and accuracy

![photo above, model below](docs/compare.jpg)

- Photo in the comparison: [Sintra - Palacio da Pena](https://commons.wikimedia.org/wiki/File:Sintra_-_Palacio_da_Pena_(20332995770).jpg) by Singa Hitam, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), cropped and placed above a render.
- Footprints: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.
- Heights, windows and details were estimated from photos, not surveyed. The hill, the trees, the inner courtyards and some façades are simplified.
- Renders of Daniel Rodrigues' own Pena model helped with the layout of the less photographed sides. None of that model's geometry is used.
