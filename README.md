# KLP Lame keycaps resized for moNa2 (17 mm pitch)

moNa2 uses a 17 mm key pitch. The original KLP Lame keycaps are 17.5 x 16.5 mm, made for 18 x 17 mm Choc spacing, so neighbouring caps collide. These files narrow the caps for Kailh Choc v1 switches without changing the stem.

## Output

| Folder | Size | Gap at 17 mm pitch |
|---|---|---|
| `out/16.5x16.5/` | 16.5 x 16.5 mm | 0.5 mm (same as the original design on Choc spacing) |
| `out/16x16/` | 16.0 x 16.0 mm | 1.0 mm |

Try `16.5x16.5` first. Use `16x16` if the printed caps still rub.

`preview.png` compares the original with both sizes.

Ready-to-order JLC3DP files (a fit-test kit and the full moNa2 set, joined by runners) are in `jlc/`; see `jlc/ORDER.md`.

`out/test_variants/` holds the extra parts of the fit-test kit, made by `tools/make_test_variants.py` from the 16.5 mm Normal cap:

- Two homing caps with stronger bumps: three dots 1.0 mm across and 0.3 mm tall, or one bar 5.0 x 0.8 mm and 0.5 mm tall. The original dots are 0.7 mm across and 0.1 mm tall.
- Five stem-fit coupons: the cap's own Choc v1 legs under a small tab, with the leg width and length changed by -0.10, -0.05, 0, +0.05 and +0.10 mm. Grooves on the tab top give the coupon number.

## How it works

`tools/resize_keycap.py` moves points inward with a smooth warp instead of a uniform scale:

- The stem legs never move.
- The top surface between the stem and the skirt absorbs the change, so it stays smooth.
- The skirt moves as a whole, so its wall keeps the original thickness.
- The shift fades out toward the rounded corners. The original corners already fit inside the smaller outline, and they sit very close to the Choc v1 housing corners. Moving them inward made the skirt hit the housing near bottom-out, so they stay where the original design has them.
- Before the warp, the cap shell is split into triangles with edges of at most 0.25 mm. Some flat faces of the original are long, thin triangle strips, and warping only their corners flipped a few triangles over. The split adds points without moving any, and the stem insert is not split. The files are about twice as large as the originals because of this.

`KLP_Lame_Saddle_Tilted.stl` ships with a crack across the front of its top surface, about 8 mm wide and 7.1 mm in front of the centre. Its two sides follow the same line, but some vertices differ by a few micrometres and others sit part way along the opposite edge. The tool zips it shut along that line before resizing: it welds the near-duplicate vertices and splits the open edges at the vertices of the other side, so the surface is unchanged. (An earlier version filled the crack with MeshFix instead, which left thin triangles that 3D viewers showed as a zigzag smudge.) MeshFix stays as a fallback for cracks that do not zip.

```bash
.venv/bin/python keycaps/tools/resize_keycap.py /path/to/KLP_Lame_*.stl --width 16.5 --depth 16.5 --out keycaps/out/16.5x16.5
```

Python packages are listed in `requirements.txt`.

## Verification

All 16 files were checked against the originals:

- **Stem:** the Choc v1 legs are identical to the original, vertex for vertex. Each leg is 1.2 x 3.0 mm at the root, tapering to 1.0 x 2.8 mm at the tip, 5.7 mm apart and 3.8 mm long.
- **Size:** 16.5 x 16.5 mm or 16.0 x 16.0 mm, as targeted.
- **Wall:** the thinnest skirt wall matches the original (0.63 to 0.69 mm at the bottom edge chamfer, 0.9 to 1.1 mm elsewhere).
- **Mesh:** every file is one closed, watertight solid. The original files are two overlapping solids: the cap, and a stem insert (the legs plus a plate buried inside the cap). The output fuses them with an exact boolean union, so print services do not flag intersecting shells. The fused surface matches the unfused one to within 0.0002 mm. No triangle is flipped over, apart from slivers under 0.0003 mm² (most of them already in the original files).
- **Switch fit:** each cap was placed on a Kailh Choc v1 3D model, in both 180° orientations, and pressed through its travel. The resized caps first touch the switch housing within 0.04 mm of the travel where the original caps do, with about the same small overlap.
- **Layout:** cap outlines were placed on the switch holes of the moNa2 top plate (`model/case/topplate-2.3mf` in sayu-hub/zmk-config-moNa2). The 16.5 mm caps leave at least 0.55 mm between neighbours, and 1.32 mm around the angled thumb keys; the 16 mm caps leave 1.05 mm. The original caps overlap their neighbours in 28 places. The moNa2 designer's own keycap model in the same repository is also 16.5 x 16.5 mm.

The switch model is `SW_Kailh_Choc_V1.wrl` from the [kiswitch](https://github.com/kiswitch/kiswitch) KiCad library. It is not included here. To rerun the fit check, download it and split it with `tools/wrl_to_parts.py`:

```bash
.venv/bin/python keycaps/tools/wrl_to_parts.py SW_Kailh_Choc_V1.wrl switch_parts
.venv/bin/python keycaps/tools/fit_check.py switch_parts ORIGINAL.stl RESIZED.stl
.venv/bin/python keycaps/tools/final_check.py ORIGINAL.stl RESIZED.stl
```

`tools/review_choc.py FILE...` checks each cap against the Choc v1 stem spec used by [KeyV2](https://github.com/rsheldiii/KeyV2) (two 1.2 x 3.0 mm legs, 5.7 mm apart). It also checks that nothing else sits below the cap underside, that the underside fully covers the slider top, and that the stem insert is anchored inside the cap.

`tools/preview.py ORIGINAL RESIZED_16.5 RESIZED_16 OUT.png` renders the comparison image.

## License and credit

The original model is "KLP Lame. Kailh Low Profile Choc keycaps." by braindefender, published on Printables under CC BY-SA 4.0. These resized files are a derivative work under the same license. If you share them, credit braindefender and keep the CC BY-SA 4.0 license.
