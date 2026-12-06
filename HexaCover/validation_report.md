# Mesh validation (exported STL files, re-imported)

Units: 1 STL unit = 1 mm (exported with global_scale 1.0). Orientation: print-ready, outer face on the bed.

| file | size X x Y x Z (mm) | triangles | watertight | non-manifold edges | boundary edges | flipped edges | degenerate faces | self-intersections | normals outward | shells | volume (cm^3) | PETG mass (g) | OK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FW13Pro_shell_onepiece.stl | 298.70 x 232.07 x 5.27 | 14904 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 65.6 | 83 | PASS |
| FW13Pro_shell_split_left.stl | 149.35 x 232.07 x 5.27 | 7676 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 32.8 | 42 | PASS |
| FW13Pro_shell_split_right.stl | 149.35 x 232.07 x 5.27 | 7660 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 32.8 | 42 | PASS |
| FW13Pro_testfit_front_corner.stl | 60.00 x 60.00 x 5.27 | 2072 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 3.9 | 5 | PASS |
| FW13Pro_testfit_hinge_corner.stl | 60.00 x 60.00 x 5.27 | 2360 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 3.9 | 5 | PASS |
| FW13Pro_testfit_ring.stl | 298.70 x 232.07 x 5.27 | 12440 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 16.8 | 21 | PASS |
| FW13Pro_testfit_ring_left.stl | 149.35 x 232.07 x 5.27 | 6360 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 8.4 | 11 | PASS |
| FW13Pro_testfit_ring_right.stl | 149.35 x 232.07 x 5.27 | 6360 | yes | 0 | 0 | 0 | 0 | 0 | yes | 1 | 8.4 | 11 | PASS |
