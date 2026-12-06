# Mesh validation (exported STL files, re-imported)

Units: 1 STL unit = 1 mm (exported with global_scale 1.0). Orientation: print-ready, outer face on the bed.

| file | size X x Y x Z (mm) | triangles | watertight | non-manifold edges | boundary edges | flipped edges | degenerate faces | self-intersections | normals outward | shells | volume (cm^3) | PETG mass (g) | OK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FullCover_onepiece.stl | 298.70 x 232.07 x 5.00 | 11260 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 73.1 | 93 | PASS |
| FullCover_split_left.stl | 159.35 x 232.07 x 5.00 | 7026 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 36.5 | 46 | PASS |
| FullCover_split_right.stl | 159.35 x 232.07 x 5.00 | 6886 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 36.5 | 46 | PASS |
| FullCover_testfit_front_corner.stl | 60.00 x 60.00 x 5.00 | 2008 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 4.0 | 5 | PASS |
| FullCover_testfit_hinge_corner.stl | 60.00 x 60.00 x 5.00 | 2296 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 4.0 | 5 | PASS |
| FullCover_testfit_ring.stl | 298.70 x 232.07 x 5.00 | 12952 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 14.0 | 18 | PASS |
| FullCover_testfit_ring_left.stl | 159.35 x 232.07 x 5.00 | 7144 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 7.0 | 9 | PASS |
| FullCover_testfit_ring_right.stl | 149.35 x 232.07 x 5.00 | 6852 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 6.9 | 9 | PASS |
| FullCover_latch_coupon_left.stl | 28.30 x 57.76 x 1.00 | 538 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 1.0 | 1 | PASS |
| FullCover_latch_coupon_right.stl | 28.30 x 57.76 x 1.00 | 538 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 1.0 | 1 | PASS |

## Two-piece parts: halves against the whole

Each pair is checked in the case frame, before the print rotation. The halves must not overlap, and the only material missing from the whole is the clearance round each latch tab and its slit.

| pair | latches | overlap (mm^3) | missing material (mm^3) | latch gaps by design (mm^3) | OK |
|---|---|---|---|---|---|
| split | 7 | 0.0000 | 87.379 | 87.379 | PASS |
| ring | 2 | 0.0000 | 24.965 | 24.965 | PASS |
| coupon | 2 | 0.0000 | 24.965 | 24.965 | PASS |

## Latch

| quantity | value |
|---|---|
| latches (Y positions, mm) | -110.46, -73.64, -36.82, 0.00, 36.82, 73.64, 110.46 |
| tab: neck / head / tip width (mm) | 3.80 / 4.70 / 2.00 |
| pocket: throat / chamber width, depth (mm) | 4.04 / 4.94, 10.30 |
| prong deflection to pass the throat (mm) | 0.33 (slit leaves 0.34 spare) |
| prong free length (mm) | 6.46 |
| peak prong strain (estimate) | 1.66 % |
| lead-in angle (deg) | 30 |
| push-in force per latch (estimate, N) | 3.6 |
| pull-out force per latch (estimate, N) | 14 |

Estimates: cantilever prongs, E = 2000 MPa, friction 0.30.
