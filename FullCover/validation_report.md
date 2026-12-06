# Mesh validation (exported STL files, re-imported)

Units: 1 STL unit = 1 mm (exported with global_scale 1.0). Orientation: print-ready, outer face on the bed.

| file | size X x Y x Z (mm) | triangles | watertight | non-manifold edges | boundary edges | flipped edges | degenerate faces | self-intersections | normals outward | shells | volume (cm^3) | PETG mass (g) | OK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FullCover_top.stl | 298.70 x 232.07 x 5.00 | 11260 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 73.1 | 93 | PASS |
| FullCover_top_testring.stl | 298.70 x 232.07 x 5.00 | 12952 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 14.0 | 18 | PASS |
| FullCover_bottom.stl | 298.83 x 219.58 x 11.15 | 34208 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 63.1 | 80 | PASS |
| FullCover_bottom_testframe.stl | 298.83 x 219.58 x 11.15 | 33064 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 20.4 | 26 | PASS |

## Bottom cover: fit against the base

Heights are from the deck top (y = 0, the base's flat bottom is y = -10.55), z from the hinge edge, mm.

| quantity | value |
|---|---|
| floor and wall thickness | 1.00 |
| gap to the base: floor and walls / 45 deg edges | 0.10 / 0.14 |
| wall tops (height from the deck top) | -0.50 |
| side-wall lean: overlap at the wall top, contact from height | 0.15, from y = -5.00 |
| wall-grip estimate: strain, push per mm of wall | 0.18 %, 0.054 N/mm |
| rear edge z / furthest z of the top cover while the lid opens | 10.50 / 10.04 (margin 0.46) |
| front foot 0: rubber at the floor top / opening (x by z) | 26.972 x 5.972 / 27.572 x 6.572 |
| front foot 1: rubber at the floor top / opening (x by z) | 26.972 x 5.972 / 27.572 x 6.572 |
| rear foot 2: rubber at the floor top / opening (x by z) | 224.972 x 5.972 / 224.772 x 5.772 |
| screw pocket at (0.0, 18.9): floor left under it | 0.73 |
| screw pocket at (131.6, 211.6): floor left under it | 0.60 |
| screw pocket at (-131.6, 211.6): floor left under it | 0.60 |

The fit check sampled 200000 points on the convex hull of the base (base_reference.json) and measured each against the cover, in the build frame before the print rotation. Of these, 97379 lie within 3 mm of the cover and 1245 inside its material, all at |x| 148.20-148.32 and y -5.00 to -0.50, at most 0.145 mm deep: the designed wall grip. Away from the leaning side walls the smallest gap is 0.100 mm.
