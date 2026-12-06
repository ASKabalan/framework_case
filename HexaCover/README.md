# Framework Laptop 13 Pro hard-shell lid case

A parametric rebuild of the MakerWorld *Framework 13 Hard Shell Top Case v1* for the Framework Laptop 13 Pro. One Python script, [`framework13pro_case.py`](framework13pro_case.py), runs headless in Blender 5.2.5 LTS. The script reads the original 3MF, keeps its top plate with all 137 hex holes, rebuilds the perimeter skirt and the snap clips around the Pro display lid as drawn in Framework's official CAD, and writes print-ready STL files, mesh checks, measurement reports and preview renders.

<img src="animation/turntable.gif" width="640">

## Findings

The Pro display lid in Framework's CAD (`Framework Laptop 13 Pro CAD.stp`) has the same outline as the Framework Laptop 13 lid, 296.63 × 228.98 mm with 7.00 mm corner radii, and the same edge profile at the rim where the shell grips. A shell that fits one lid therefore fits the other, in line with the unchanged outer dimensions of the Pro. Measured against this lid, the original shell

- stands 1.00 mm off the lid at the left and right sides, where its clips end 0.61 mm outside the lid face and never engage,
- overlaps the lid by 0.06 mm per side at the front and hinge edges,
- reaches 0.46 mm under the lid face at the front, past the outer face of the display bezel at 0.30 mm, with the clip top 0.60 mm below the aluminium rim, so the clip bears on the bezel,
- places its hinge-edge clip 0.21 mm above the rim underside, inside the aluminium and the hinge cap,
- reaches the base from 176° of opening near the hinge corners, short of the 180° the hinge allows.

The new shell has 0.40 mm clearance per side all round and clips that reach 0.25 mm under the lid face with a 0.10 mm gap below the rim. A plain wall runs along the hinge cap. Apart from the intended contact of the plate on the lid top, the shell clears every part of the Pro CAD with the lid closed and through the full 0–180° opening.

## Files

| file | content |
|---|---|
| [`framework13pro_case.py`](framework13pro_case.py) | the parametric Blender script, all parameters at the top |
| [`render_turntable.py`](render_turntable.py) | turntable animation of the one-piece shell |
| `stls/FW13Pro_shell_onepiece.stl` | one-piece shell, 298.70 × 232.07 × 5.27 mm, 83 g |
| `stls/FW13Pro_shell_split_left.stl`, `stls/FW13Pro_shell_split_right.stl` | two-piece shell cut at X = 0, 149.35 × 232.07 × 5.27 mm, 42 g each |
| `stls/FW13Pro_testfit_front_corner.stl` | 60 × 60 mm front corner with clips on both edges, 5 g |
| `stls/FW13Pro_testfit_hinge_corner.stl` | 60 × 60 mm right-hand hinge corner: end of the hinge cap, clip ramp and corner clip, 5 g |
| `stls/FW13Pro_testfit_ring.stl` | full-size perimeter ring: skirt, all clips and a 10 mm band of plate, 21 g |
| `stls/FW13Pro_testfit_ring_left.stl`, `stls/FW13Pro_testfit_ring_right.stl` | the ring cut at X = 0 for smaller beds, 11 g each |
| `snapshot/preview_<part>_outer.png`, `snapshot/preview_<part>_inner.png` | Cycles renders of every part, outer face and inside |
| [`snapshot/fit_check_pro_cad.png`](snapshot/fit_check_pro_cad.png) | sections of the new and original shells over the Pro CAD at six stations |
| [`dimensions_report.md`](dimensions_report.md) | every measured dimension, original and new, written by the script |
| [`validation_report.md`](validation_report.md) | mesh checks of the exported STL files, written by the script |
| [`report.json`](report.json) | the same data in machine-readable form |
| [`animation/turntable.gif`](animation/turntable.gif), [`animation/turntable.mp4`](animation/turntable.mp4) | turntable of the one-piece shell, outer face then inside |

The STL files stay out of the git repository, see [Sources and licences](#sources-and-licences). With the original 3MF in `input/`, a run of the script regenerates them in a few seconds.

## Running the script

```sh
# everything: STLs, reports and 16 preview renders (about 4 min on 4 CPU cores)
blender --background --factory-startup --python HexaCover/framework13pro_case.py

# STLs and reports only (a few seconds)
blender --background --factory-startup --python HexaCover/framework13pro_case.py -- --no-render

# turntable animation of the exported one-piece shell (about 15 min)
blender --background --factory-startup --python HexaCover/render_turntable.py

# one-off parameter overrides
blender --background --factory-startup --python HexaCover/framework13pro_case.py -- \
        --set CLEARANCE=0.35 --set CLIP_GAP=0.05 --set SHRINK_COMP_XY=1.003
```

The script reads the first `*.3mf` in the repository's `input/` folder (or `--input path`). It writes the STLs to `stls/`, the previews to `snapshot/` and the reports next to itself (or under `--out dir`). Further options are `--samples N` (Cycles samples, default 32) and `--res WxH` (default 1600x1000). The exit status is 1 when any exported mesh fails validation.

## Parameters

| parameter | default | meaning |
|---|---|---|
| `CLEARANCE` | 0.40 | gap per side between the lid's outer face and the shell's inner wall |
| `WALL_X` | 0.635 | left and right skirt wall (original value) |
| `WALL_Y` | 1.143 | front and hinge skirt wall (original value) |
| `PLATE_T` | None = 1.27 | top plate thickness, None keeps the original |
| `INNER_FILLET` | 0.254 | fillet between wall and plate underside (original value) |
| `OUTER_CORNER_R` | None = 8.29 | plan-view outer corner radius, None follows the cavity corner so the wall keeps its thickness round the corner |
| `CLIP_ENGAGE` | 0.25 | clip reach under the lid, from the lid's outer face, kept below the display bezel at 0.30 |
| `CLIP_GAP` | 0.10 | vertical gap between the clip's top face and the underside of the aluminium rim |
| `CLIP_HEIGHT` | 0.50 | vertical thickness of the clip |
| `CLIP_LEADIN` | 0.25 | 45° snap-on chamfer on the clip's lower inner edge |
| `CLIP_GUSSET` | 0.40 | 45° support under the clip inside the clearance gap, so the clip prints without supports |
| `HINGE_SKIRT_DEPTH` | 3.20 | skirt depth along the hinge cap (original value) |
| `HINGE_LIP_MARGIN` | 0.50 | distance from the end of the hinge cap to the start of the hinge-corner clip |
| `HINGE_LIP_RAMP` | 1.50 | length over which that clip fades in |
| `SHRINK_COMP_XY` | 1.000 | XY scale of every exported part, see [Assumptions to confirm](#assumptions-to-confirm) |
| `SPLIT_X` | 0.0 | X position of the two-piece cut (original: centre hex column) |
| `TEST_SIZE` | 60.0 | edge length of the test corners |
| `RING_BAND` | 10.0 | width of the plate band of the perimeter test ring, 0 disables the ring |

All lengths are in millimetres. The `LID REFERENCE` block below the parameters holds the lid dimensions measured in the Pro CAD (rim depth 3.40 mm at the sides and front and 2.90 mm at the hinge, bezel inset 0.30 mm, hinge cap over X = ±129.3 mm). Those values describe the laptop and change only for a different laptop. The script stops on impossible values and writes warnings for risky ones, such as a clip reaching the bezel.

## Original shell against the Pro lid

Cavity sizes are taken 1.5 mm below the lid top. Depths are measured downwards from the lid's top face, and reach is measured inwards from the lid's outer face. The target column combines the Pro CAD with the 0.3–0.5 mm clearance per side asked for a PETG snap fit.

| quantity | Pro lid (CAD) | target | original shell | new shell |
|---|---|---|---|---|
| cavity width | lid 296.63 | 297.23–297.63 | 298.64 | 297.43 |
| cavity depth, front to hinge | lid 228.98 | 229.58–229.98 | 228.85 | 229.78 |
| clearance per side, left and right | | 0.30–0.50 | 1.00 | 0.40 |
| clearance per side, front and hinge | | 0.30–0.50 | −0.06 (overlap) | 0.40 |
| cavity corner radius | lid 7.00 | 7.30–7.50 | 7.00 | 7.40 |
| clearance at 45° in the corners | | 0.30–0.50 | 0.62 | 0.40 |
| clip top below the lid top, sides and front | rim underside 3.40 | at or below 3.40 | 4.00 | 3.50 |
| clip top below the lid top, hinge beside the cap | rim underside 2.90 | at or below 2.90 | 2.69 (inside the rim) | 3.00 |
| clip reach under the lid face, sides | bezel at 0.30 | 0–0.30 | −0.61 (misses the lid) | 0.25 |
| clip reach under the lid face, front | bezel at 0.30 | 0–0.30 | 0.46 (on the bezel) | 0.25 |
| clip height | | | 0.49 (0.505 at the hinge) | 0.50 |
| skirt depth below the lid top, sides and front | | | 4.49 | 4.00 |

## Changed dimensions

All values in mm, original → new. Horizontal probe rays at 0.005 mm depth steps give these values, so a measured depth can differ from its design value by 0.005 mm.

| dimension | original | new |
|---|---|---|
| outer size, width × depth | 299.91 × 231.14 | 298.70 × 232.07 |
| outer corner radius | 7.00 | 8.29 |
| cavity, width × depth | 298.64 × 228.85 | 297.43 × 229.78 |
| cavity corner radius | 7.00 | 7.40 |
| clip height | 0.49 (0.505 at the hinge) | 0.50 |
| volume, mass in PETG (1.27 g/cm³) | 65.9 cm³, 84 g | 65.6 cm³, 83 g |

Edge profile at six stations (the rim depth comes from the Pro CAD and blends between side and hinge values round the hinge corners):

| station | rim underside below lid top | clearance | clip reach under the lid face | clip top below lid top | clip top to rim underside | skirt depth below lid top | wall |
|---|---|---|---|---|---|---|---|
| left and right sides | 3.40 | 1.00 → 0.40 | −0.61 → 0.25 | 4.00 → 3.50 | 0.60 → 0.10 | 4.49 → 4.00 | 0.635 (same) |
| front edge | 3.40 | −0.06 → 0.40 | 0.46 → 0.25 | 4.00 → 3.50 | 0.60 → 0.10 | 4.49 → 4.00 | 1.143 (same) |
| front corners, 45° | 3.40 | 0.62 → 0.40 | −0.47 → 0.25 | 4.00 → 3.50 | 0.60 → 0.10 | 4.49 → 4.00 | 1.287 → 0.881 |
| hinge edge along the cap | 2.90 | −0.06 → 0.40 | 0.46 → no clip | 2.69 → no clip | −0.21 → no clip | 3.20 (same) | 1.143 (same) |
| hinge edge beside the cap | 2.90 | −0.06 → 0.40 | 0.46 → 0.25 | 2.69 → 3.00 | −0.21 → 0.10 | 3.20 → 3.50 | 1.143 (same) |
| hinge corners, 45° | 3.15 | 0.62 → 0.40 | −0.47 → 0.25 | 4.00 → 3.25 | 0.85 → 0.10 | 4.49 → 3.75 | 1.287 → 0.881 |

Added to the clip: a 0.25 mm 45° lead-in chamfer, a 0.40 mm 45° gusset under the clip inside the clearance gap, and a 1.5 mm ramp that starts 0.5 mm beyond each end of the hinge cap (X = ±129.8 mm). Unchanged: plate thickness 1.27 mm, all 137 hex holes (the outlines of the new one-piece match the original to 0.001 mm² in total area), inner fillet 0.254 mm, wall thicknesses 0.635 and 1.143 mm, hinge-cap skirt depth 3.20 mm, and the split position X = 0.

## Cut-outs

The shell covers the back of the display lid (the aluminium A-cover) and wraps 0.25 mm under its rim, so every feature of the base stays clear of the shell.

| feature | position on the laptop | shell |
|---|---|---|
| expansion card slots (4) | left and right sides of the base | clear: the skirt ends 1.13 mm above the keyboard deck with the lid closed and clears the base at every opening angle |
| expansion card latches, rubber feet | underside of the base | clear: 2.0 mm or more to the bottom cover |
| vents | base | the shell covers only the lid. Along the hinge the shell keeps the original 3.20 mm skirt depth and 1.143 mm wall, so the air path near the hinge matches the original shell |
| hinge | hinge edge of the lid, hinge cap over X = ±129.3 mm | the cap face is flush with the lid face, so a plain wall runs along the cap. The clip resumes beside the cap |
| webcam, light sensor, privacy switches, camera LED | display bezel near the front edge, the closest (camera LED window) 1.13 mm inside the lid face | clear: the clip tip stops 0.25 mm inside the lid face and 0.05 mm outside the bezel |

## Fit check against the Pro CAD

![Sections of the new and original shells over the Framework Laptop 13 Pro CAD at six stations](snapshot/fit_check_pro_cad.png)

*Sections normal to the lid edge at six stations with the lid closed. Blue is the new shell, orange the original shell, dark grey the aluminium A-cover of the Pro lid, green the display bezel and hinge cap, and light grey the base and hinge parts. The horizontal axis u runs outwards from the lid's outer face (negative values lie under the lid), and the vertical axis gives the height above the base top, with the lid top at 5.10 mm. Each panel title states the station and the clip position against the rim.*

With the lid closed, section planes all around the perimeter show no overlap between the new shell and any part of the Pro CAD. The smallest gaps are 0.050 mm to the display bezel, 0.424 mm to the hinge cap, 0.799 mm to the hinge plates, 1.131 mm to the keyboard deck and 2.000 mm to the bottom cover, and the plate rests on the lid top by design. The same check against the Framework Laptop 13 CAD gives gaps within 0.1 mm of these values, so the new shell fits the earlier 13 as well.

Swept with the lid from 0° to 180° about the hinge-pin axis of Framework's hinge CAD, the shell clears the base at every station. The smallest clearance is 0.44 mm, at 180° next to the hinge corners, and 0.74 mm along the hinge cap. The original shell reaches the base near the hinge corners from 176° onwards.

## Split version and centre puck

The two-piece version keeps the original straight cut at X = 0 through the centre hex column. The hex holes are identical to the original, so the original centre puck still bridges the seam and aligns the halves, with the walls at their original thickness. Print the puck and its attachment piece from the original MakerWorld file. In that file the hex plugs (`PuckFill`) measure 13.20 mm across flats, the same as the holes, so the plugs need light sanding or a slicer XY contour compensation of about −0.05 mm.

## Test fit before the full print

Print the test pieces in the same filament and with the same settings as the full print, since the clip details measure 0.10–0.50 mm.

1. **Corners** (5 g each). The front corner fits either front corner of the lid. The hinge corner fits the right-hand hinge corner, seen from above with the front edge towards the viewer. Fit each piece over its corner: the clip should click under the aluminium rim with moderate force, the plate should rest flat on the lid without rocking, and the clip should stay on the aluminium and off the black display bezel. With the hinge corner fitted, open the lid fully and check that nothing touches the base.
2. **Ring** (21 g, or two halves of 11 g). The ring is the complete perimeter of the shell with a 10 mm band of plate, and checks the overall size and every clip at once. A ring that snaps on all round and stays put means the full print will fit. A ring that will not reach over the far side, or whose clips press on the bezel, shows shrinkage: measure its outer width (design 298.70 mm) and depth (232.07 mm) and set `SHRINK_COMP_XY` to design ÷ measured. For the split version, snap both ring halves on: the gap between their cut ends divided by 298.7 gives the shrinkage fraction.

| observation | change |
|---|---|
| clip will not pass under the rim, plate lifted | `CLIP_GAP` 0.10 → 0.15 |
| shell rattles or lifts at the edges once snapped | `CLIP_GAP` 0.10 → 0.05 |
| snap too stiff, wall whitens or cracks | `CLIP_ENGAGE` 0.25 → 0.20 |
| snap too weak | `CLIP_GAP` → 0.05 first, then `CLIP_ENGAGE` up to 0.27 |
| wall rubs the lid edge | `CLEARANCE` 0.40 → 0.45 |
| ring too small or too large | `SHRINK_COMP_XY` = design ÷ measured |

## Printing in translucent PETG

The STL files are already in print orientation, outer face on the bed, which gives a single smooth outer surface and lets the clips print without supports. Settings for a 0.4 mm nozzle:

| setting | value | reason |
|---|---|---|
| layer height | 0.12 mm, first layer 0.20 mm | the clip is 0.50 mm tall with a 0.10 mm gap to the rim, and 0.12 mm layers place its bearing face within ±0.06 mm of the design height. Layers of 0.16–0.20 mm print faster and move that face by up to ±0.10 mm |
| walls | 2 perimeters, Arachne wall generator | fills the 0.635 mm side walls and 1.143 mm front and hinge walls with perimeters only |
| top and bottom | solid throughout: bottom shell ≥ 1.3 mm, top 5 layers, monotonic lines | the 1.27 mm plate prints fully solid, which gives the most even translucency |
| infill | 100 %, aligned rectilinear | sparse infill shows through translucent PETG |
| nozzle temperature | 240 °C (235–245 °C within the spool's rating) | a hotter melt fuses layers better and prints clearer |
| bed temperature | 80 °C first layer, 75 °C after | |
| part cooling | off for 3 layers, then 20–30 % | low cooling improves clarity and layer bonding. Raise to 40–50 % only if the clip chamfer sags |
| speeds | first layer 20 mm/s, outer wall 40 mm/s, inner wall 60 mm/s, solid infill 80 mm/s, maximum volumetric flow 8 mm³/s | slow, low-flow printing keeps translucent PETG clear |
| flow | calibrated value, no extra over-extrusion | extra flow thickens the walls inwards and eats the 0.40 mm clearance |
| bed surface | smooth PEI with a thin glue-stick layer as release agent, or textured PEI for a matte face | PETG can bond to bare smooth PEI strongly enough to damage the sheet |
| seam | rear (hinge edge) | |
| brim | 5 mm outer brim for the shell, halves and ring, none for the corners | holds the long thin edges flat |
| elephant-foot compensation | 0.10 mm | acts on the visible outer edge only |
| supports | none | the 45° gusset supports the clip |
| shrinkage compensation | `SHRINK_COMP_XY` in the script or the slicer's filament shrinkage, never both | see [Assumptions to confirm](#assumptions-to-confirm) |

The one-piece shell and the full ring need a bed of at least 299 × 233 mm, or 309 × 243 mm with the 5 mm brim. The halves (149.35 × 232.07 mm, 160 × 243 mm with brim) fit 256 × 256 mm beds, and 250 × 210 mm beds with the long side along X.

## Assumptions to confirm

These items cannot be measured from the 3MF or the CAD, so the script keeps neutral defaults until the test prints settle them.

- **PETG shrinkage.** `SHRINK_COMP_XY` stays at 1.000 (no compensation). The clip tips clear the bezel by 0.05 mm per side, a margin that 0.034 % of shrinkage uses up, and PETG commonly shrinks by a few tenths of a per cent. Each 0.1 % of shrinkage removes 0.15 mm of clearance per side and moves each clip tip 0.15 mm further under the lid. The ring test measures the shrinkage of the actual filament and printer.
- **Snap force.** The clip geometry gives a 0.25 mm snap with a 0.10 mm vertical gap. The right firmness depends on preference and on the stiffness of the filament, and the corner pieces show whether the snap feels right.
- **The individual laptop.** The shell follows Framework's published CAD. A skin or sticker on the lid lifts the plate by the thickness of the skin and closes the 0.10 mm clip gap, so add the skin thickness to `CLIP_GAP`.

## Mesh validation

The script re-imports every exported STL and checks each file. All eight files are watertight, with no non-manifold, boundary or flipped edges, no degenerate faces, no self-intersections, outward normals and a single shell, in millimetres (one STL unit = 1 mm). Full numbers are in [`validation_report.md`](validation_report.md).

| file | size X × Y × Z (mm) | triangles | PETG mass (g) | result |
|---|---|---|---|---|
| `FW13Pro_shell_onepiece.stl` | 298.70 × 232.07 × 5.27 | 14904 | 83 | PASS |
| `FW13Pro_shell_split_left.stl` | 149.35 × 232.07 × 5.27 | 7676 | 42 | PASS |
| `FW13Pro_shell_split_right.stl` | 149.35 × 232.07 × 5.27 | 7660 | 42 | PASS |
| `FW13Pro_testfit_front_corner.stl` | 60.00 × 60.00 × 5.27 | 2072 | 5 | PASS |
| `FW13Pro_testfit_hinge_corner.stl` | 60.00 × 60.00 × 5.27 | 2360 | 5 | PASS |
| `FW13Pro_testfit_ring.stl` | 298.70 × 232.07 × 5.27 | 12440 | 21 | PASS |
| `FW13Pro_testfit_ring_left.stl` | 149.35 × 232.07 × 5.27 | 6360 | 11 | PASS |
| `FW13Pro_testfit_ring_right.stl` | 149.35 × 232.07 × 5.27 | 6360 | 11 | PASS |

## Previews

| part | outer face | inside |
|---|---|---|
| one-piece shell | <img src="snapshot/preview_onepiece_outer.png" width="380"> | <img src="snapshot/preview_onepiece_inner.png" width="380"> |
| left half | <img src="snapshot/preview_split_left_outer.png" width="380"> | <img src="snapshot/preview_split_left_inner.png" width="380"> |
| right half | <img src="snapshot/preview_split_right_outer.png" width="380"> | <img src="snapshot/preview_split_right_inner.png" width="380"> |
| front test corner | <img src="snapshot/preview_testfit_front_corner_outer.png" width="380"> | <img src="snapshot/preview_testfit_front_corner_inner.png" width="380"> |
| hinge test corner | <img src="snapshot/preview_testfit_hinge_corner_outer.png" width="380"> | <img src="snapshot/preview_testfit_hinge_corner_inner.png" width="380"> |
| perimeter test ring | <img src="snapshot/preview_testfit_ring_outer.png" width="380"> | <img src="snapshot/preview_testfit_ring_inner.png" width="380"> |
| ring, left half | <img src="snapshot/preview_testfit_ring_left_outer.png" width="380"> | <img src="snapshot/preview_testfit_ring_left_inner.png" width="380"> |
| ring, right half | <img src="snapshot/preview_testfit_ring_right_outer.png" width="380"> | <img src="snapshot/preview_testfit_ring_right_inner.png" width="380"> |

## Method

The script reads the one-piece object of the 3MF and slices the top plate to recover its thickness and the outlines of the 137 hex holes. The new shell is one closed mesh: a planar edge profile swept around the Pro lid outline, joined to the plate's top and bottom faces (a constrained Delaunay triangulation with the hex holes as constraints) and to the walls of the holes. At each station the clip top lies `CLIP_GAP` below the local rim underside, and along the hinge cap the clip blends into a plain wall. Boolean operations with Blender's Manifold solver cut the halves, the test corners and the ring. Horizontal ray probes at six stations measure the original and the new mesh before export and produce [`dimensions_report.md`](dimensions_report.md). Separate analysis scripts based on trimesh, shapely and matplotlib produced the fit figure, the interference check and the hinge sweep from the exported STL and Framework's CAD.

## Sources and licences

- Original model: *Framework 13 Hard Shell Top Case v1* on MakerWorld, under the MakerWorld Exclusive License. The input 3MF and the STL files derived from it stay out of this public repository (see `.gitignore`). The script reads the plate geometry from the 3MF at run time and contains only its own profile code and the CAD measurements.
- Fit reference: [FrameworkComputer/Framework-Laptop-13](https://github.com/FrameworkComputer/Framework-Laptop-13) (commit `9680262`), file `Framework Laptop 13 Pro CAD.stp`, with `Framework Laptop 13 CAD.stp` and the hinge assemblies for comparison. Framework Laptop 13 © Framework Computer Inc., licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The lid reference values in the script are measurements of this CAD.
- Software: Blender 5.2.5 LTS (bpy, bmesh, Manifold boolean solver, Cycles).
