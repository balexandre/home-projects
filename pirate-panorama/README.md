# Pirate panorama

An original wall print, 120 × 30 cm: a pirate crew, elemental creatures and block-world friends packed into one long scene. All the characters are our own.

![The panorama](docs/preview.png)

| Step | Status |
|---|---|
| Artwork | Done |
| Print files | Done, checked on screen |
| Small test print | To do |
| Print and frame | To do |

**Find them:** 7 smiling cubes and 2 axolotls.

## Print files

| File | Use |
|---|---|
| [panorama-120x30cm.pdf](print/panorama-120x30cm.pdf) | One long print, vector: the best one for a print shop |
| [three-panels-40x30cm-each.pdf](print/three-panels-40x30cm-each.pdf) | Three pages that join into one picture |
| [panorama-120x30cm-300dpi.png](print/panorama-120x30cm-300dpi.png) | The long print as an image |

Print at 100% scale on matte fine-art paper. There is no bleed, so let the mat overlap the edge by only 2–3 mm. Make a small test print first: the bright blues and purples may come out duller on paper.

## Changing the picture

The picture is drawn by code in `art/`:

```
lib.js      drawing tools: outlines, shading, faces, hands, blocks
cast.js     the characters
scene.js    the background, the giants and where everyone stands
build.sh    rebuilds everything in print/ and the preview (needs Node and Chrome)
```
