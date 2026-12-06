# Framework Laptop 13 Pro full-cover lid case

A snap-on case for the display lid of the Framework Laptop 13 Pro with a solid top plate in place of the HexaCover's hex holes. The edge, the clips and the fit are those of [HexaCover](../HexaCover/README.md), checked against Framework's official CAD. This design adds a solid 1.00 mm plate, a finger notch in the front edge to lever the case off, and a two-piece version whose halves clip together with snap latches, without glue. One script, [`fullcover_case.py`](fullcover_case.py), runs headless in Blender 5.2.5 LTS and writes print-ready STL files, mesh checks and preview renders. The geometry comes from the script and Framework's CAD alone, so the STL files are part of this repository.

<img src="animation/turntable.gif" width="640">

## Design

- **Edge.** The script imports the edge code of [`HexaCover/framework13pro_case.py`](../HexaCover/framework13pro_case.py) and uses the same values: 0.40 mm clearance per side, clips that reach 0.25 mm under the lid face with a 0.10 mm gap below the aluminium rim, and a plain wall along the hinge cap. The [fit check](#fit-check-against-the-pro-cad) on the exported case repeats the HexaCover results.
- **Plate.** The plate is solid and 1.00 mm thick, against 1.27 mm with 137 hex holes on HexaCover. The one-piece case weighs 93 g in PETG, against 83 g for HexaCover and 117 g for a solid plate at 1.27 mm.
- **Finger notch.** A 20 mm notch in the front skirt, centred on the lid, cuts the skirt back to 1.0 mm below the plate and exposes the lid's front edge. A fingertip in the notch lifts the front of the case, and the clips then let go one after another.
- **Two-piece version.** The halves join at X = 0 with seven snap latches. Each latch is an arrow-shaped tab on one half that clicks into a pocket in the other, and the tabs alternate between the halves. The latches lie in the plane of the plate and go straight through it, so every wall is vertical and both halves print flat without supports.
- **Matte finish.** A case printed outer face down on a textured PEI sheet takes on the sheet's matte texture across its outer face, which hides fingerprints and small scratches. Clear or translucent PETG comes out frosted.

## Files

| file | content |
|---|---|
| [`fullcover_case.py`](fullcover_case.py) | the parametric Blender script, all parameters at the top |
| [`latch_figure.py`](latch_figure.py) | draws `snapshot/latch_detail.png` from `report.json` (Python 3 with matplotlib) |
| [`stls/FullCover_onepiece.stl`](stls/FullCover_onepiece.stl) | one-piece case, 298.70 × 232.07 × 5.00 mm, 93 g |
| [`stls/FullCover_split_left.stl`](stls/FullCover_split_left.stl), [`stls/FullCover_split_right.stl`](stls/FullCover_split_right.stl) | the two halves, 159.35 × 232.07 × 5.00 mm including the tabs, 46 g each |
| [`stls/FullCover_testfit_front_corner.stl`](stls/FullCover_testfit_front_corner.stl) | 60 × 60 mm front corner with clips on both edges, 5 g |
| [`stls/FullCover_testfit_hinge_corner.stl`](stls/FullCover_testfit_hinge_corner.stl) | 60 × 60 mm right-hand hinge corner, 5 g |
| [`stls/FullCover_testfit_ring.stl`](stls/FullCover_testfit_ring.stl) | full-size perimeter ring with all clips, the notch and a 10 mm band of plate, 18 g |
| [`stls/FullCover_testfit_ring_left.stl`](stls/FullCover_testfit_ring_left.stl), [`stls/FullCover_testfit_ring_right.stl`](stls/FullCover_testfit_ring_right.stl) | the ring in two halves that latch at the front and hinge bands, 9 g each |
| [`stls/FullCover_latch_coupon_left.stl`](stls/FullCover_latch_coupon_left.stl), [`stls/FullCover_latch_coupon_right.stl`](stls/FullCover_latch_coupon_right.stl) | a 28 × 58 mm strip of the seam with one latch each way, 1 g each |
| `snapshot/preview_<part>_outer.png`, `snapshot/preview_<part>_inner.png` | Cycles renders of every part, outer face and inside |
| `snapshot/closeup_latch_apart.png`, `snapshot/closeup_latch_joined.png`, `snapshot/closeup_notch.png` | close-ups of the latches and the notch |
| [`snapshot/latch_detail.png`](snapshot/latch_detail.png) | plan drawing of one latch with its dimensions |
| [`validation_report.md`](validation_report.md) | mesh checks, the halves against the whole, latch numbers, written by the script |
| [`report.json`](report.json) | the same data in machine-readable form |
| [`animation/turntable.gif`](animation/turntable.gif), [`animation/turntable.mp4`](animation/turntable.mp4) | turntable of the one-piece case, outer face then inside |

## Running the script

```sh
# everything: STLs, reports and 23 renders (about 11 min on 4 CPU cores)
blender --background --factory-startup --python FullCover/fullcover_case.py

# STLs and reports only (a few seconds)
blender --background --factory-startup --python FullCover/fullcover_case.py -- --no-render

# latch drawing from report.json
python3 FullCover/latch_figure.py

# turntable of the one-piece case (about 8 min)
blender --background --factory-startup --python HexaCover/render_turntable.py -- \
        --stl FullCover/stls/FullCover_onepiece.stl --out FullCover/animation --roughness 0.7 --samples 12

# one-off parameter overrides
blender --background --factory-startup --python FullCover/fullcover_case.py -- \
        --set LATCH_CLEAR=0.15 --set NOTCH_WIDTH=24 --set SHRINK_COMP_XY=1.003
```

The script needs no input file, only the `HexaCover` folder next to its own, from which it imports the edge code. It writes the STLs to `stls/`, the renders to `snapshot/` and the reports next to itself (or under `--out dir`). Further options are `--samples N` (Cycles samples, default 32) and `--res WxH` (default 1600x1000). The exit status is 1 when any exported mesh or any pair of halves fails its check.

## Parameters

The edge parameters `CLEARANCE`, `WALL_X`, `WALL_Y`, `INNER_FILLET`, `OUTER_CORNER_R`, the five `CLIP_` values and the three `HINGE_` values have the same names, meanings and defaults as in [HexaCover](../HexaCover/README.md#parameters), and so do `SHRINK_COMP_XY`, `TEST_SIZE` and `RING_BAND`. The others are new or differ:

| parameter | default | meaning |
|---|---|---|
| `PLATE_T` | 1.00 | solid plate thickness |
| `NOTCH_WIDTH` | 20.0 | width of the finger notch along the front edge, 0 = no notch |
| `NOTCH_KEEP` | 1.0 | skirt left below the plate underside inside the notch, at least 0.2 |
| `NOTCH_RADIUS` | 1.5 | radius of the notch's two inner corners |
| `NOTCH_CHAMFER` | 0.6 | 45° chamfer where the notch meets the skirt's lower edge |
| `SPLIT_X` | 0.0 | X position of the seam |
| `SEAM_GAP` | 0.0 | gap between the straight seam faces, 0 = the halves butt together |
| `LATCH_COUNT` | 7 | latches along the seam, tabs alternating between the halves, 0 = plain cut |
| `LATCH_END` | None = 110.46 | distance of the first and last latch from the centre. None puts them in the middle of the test ring's plate band, so the ring halves latch too |
| `LATCH_LENGTH` | 10.0 | how far a tab reaches into the other half |
| `LATCH_HEAD` | 3.0 | length of the arrow head, tip to barb |
| `LATCH_PRONG` | 1.4 | width of each of the tab's two prongs |
| `LATCH_SLIT` | 1.0 | slit between the prongs, the room they flex into |
| `LATCH_BARB` | 0.45 | barb height on each side of the head |
| `LATCH_RETURN_DEG` | 60 | angle of the barb's back face to the tab axis. At 60 the latch holds firmly and still releases, and from about 73 it locks for good |
| `LATCH_CLEAR` | 0.12 | side clearance between tab and pocket |
| `LATCH_PLAY` | 0.05 | play along the tab once latched |
| `LATCH_TIP_CLEAR` | 0.30 | clearance in front of the tab tip |
| `COUPON_MARGIN` | 8.0 | plate kept round the two latches of the latch coupon |

All lengths are in millimetres. The script stops on impossible values, such as a slit too narrow for the prongs to flex past the barbs or latches that run into the skirt, and warns about risky ones, such as a prong strain above 3 %.

## Snap latches

![Plan drawing of one snap latch: the tab on the left half and the pocket in the right half, pulled apart and latched](snapshot/latch_detail.png)

*Plan view of one latch, in millimetres. Left: the tab on the left half (blue) and the pocket in the right half (orange), pulled apart. Right: the same latch closed, with the halves butting together at the seam. The next latch along the seam points the other way.*

Each latch is an arrow-shaped tab, 10 mm long, on one half and a matching pocket in the other. A slit divides the tab into two prongs 1.4 mm wide. When the halves are pushed together, the 30° lead-in of the arrow head squeezes the prongs 0.33 mm each into the slit, so the head passes the narrower throat of the pocket. Past the throat the prongs spring back, and the barbs catch behind the shoulders of the pocket. The back faces of the barbs stand at 60° to the tab, which holds the halves firmly and still lets them part under a strong pull. The prongs flex in the plane of the plate, along their printed lines, the strong direction of an FDM part.

| quantity | value |
|---|---|
| latches | seven, 36.8 mm apart, from Y = −110.5 to +110.5 mm |
| tab: neck, head over the barbs, slit, prongs | 3.80, 4.70, 1.00, 2 × 1.40 mm |
| pocket: throat, chamber, depth | 4.04, 4.94, 10.30 mm |
| clearance: sides, tip, play at the barbs | 0.12, 0.30, 0.05 mm |
| prong deflection on the way in | 0.33 mm each, with 0.34 mm of slit to spare |
| peak prong strain | 1.7 %, below the 3 % limit for repeated PETG snap fits |
| push-in force | about 3.6 N per latch |
| pull-out force | about 14 N per latch, about 100 N for all seven |

The forces are estimates for cantilever prongs with a modulus of 2.0 GPa and a friction coefficient of 0.3. The [latch coupon](#test-fit-before-the-full-print) shows the real feel.

**Assembly.** Lay both halves outer face down on a flat table, as they come off the printer, with the seams facing each other. Line up the front edges and press the halves together at the front latch until it clicks. Work along the seam towards the hinge, latch by latch, pressing the plates flat on the table so the tabs slide in the plane. Once the seam is closed and the front and hinge edges line up, snap the assembled case onto the lid like the one-piece case. To part the halves again, pull them apart along the seam, starting at one end.

The latches hold the halves together in the plane, keep the front and hinge edges in line within 0.12 mm and limit folding at the seam to a few degrees. They do not stop one half from sliding up or down against the other. On the laptop the plate rests on the lid, which keeps both halves flush. A drop of cyanoacrylate glue in each pocket makes the joint permanent. From outside, the seam shows as a line with seven arrow outlines, each with its 1 mm slit open through the plate.

| pulled apart | latched |
|---|---|
| <img src="snapshot/closeup_latch_apart.png" width="380"> | <img src="snapshot/closeup_latch_joined.png" width="380"> |

## Finger notch

<img src="snapshot/closeup_notch.png" width="640">

*The notch in the front skirt, centred on the lid, with the lid's aluminium rim (grey) and display bezel (black) behind it.*

The notch is 20 mm wide, with 1.5 mm radii at its inner corners and 0.6 mm chamfers where it meets the skirt's lower edge. Inside the notch the skirt ends 1.0 mm below the plate and the clip is cut away, so the lid's front edge lies open over 3 mm. To remove the case, slide a fingertip or fingernail under the case in the notch and lift: the front clips let go first, then those along the sides. The clips run right up to the notch on both sides, which keeps the front edge in place while the case is on. The notch lies on the seam, so each half of the two-piece version has one half of the notch.

## Fit check against the Pro CAD

The edge profile is the HexaCover profile, and the plate underside rests on the lid top as before. The same analysis on the exported one-piece STL reproduces the HexaCover results. With the lid closed, no part of the Pro CAD overlaps the case. The smallest gaps are 0.050 mm to the display bezel, 0.424 mm to the hinge cap, 0.799 mm to the hinge plates, 1.131 mm to the keyboard deck and 2.000 mm to the bottom cover, and the plate rests on the lid top by design. Against the Framework Laptop 13 CAD the gaps stay within 0.1 mm of these values. Swept from 0° to 180° about the hinge axis, the case clears the base at every station, by at least 0.44 mm at 180° next to the hinge corners and 0.74 mm along the hinge cap. The sections in the [HexaCover fit check](../HexaCover/README.md#fit-check-against-the-pro-cad) apply unchanged, since the thinner plate only lowers the outer face.

## Test fit before the full print

Print the test pieces in the same filament and with the same settings as the case, since the clip and latch details measure 0.05–0.50 mm.

1. **Corners** (5 g each). The edge is the HexaCover edge, so HexaCover test corners that already fit need no reprint. Otherwise fit each piece over its corner of the lid: the clip should click under the aluminium rim with moderate force, the plate should rest flat without rocking, and the clip should stay on the aluminium and off the black display bezel.
2. **Latch coupon** (two pieces of 1 g). The coupon is a 28 × 58 mm strip of the seam with one latch each way. Push the pieces together on a flat table: each latch should click, the seam should close flat, and a firm pull should part the pieces again.
3. **Ring** (18 g, or two halves of 9 g that latch together at the front and hinge bands). The ring checks the overall size, every clip and the notch at once. A ring that snaps on all round and stays put means the full print will fit. A ring that will not reach over the far side, or whose clips press on the bezel, shows shrinkage: measure its outer width (design 298.70 mm) and depth (232.07 mm) and set `SHRINK_COMP_XY` to design ÷ measured.

| observation | change |
|---|---|
| clip will not pass under the rim, plate lifted | `CLIP_GAP` 0.10 → 0.15 |
| case rattles or lifts at the edges once snapped | `CLIP_GAP` 0.10 → 0.05 |
| snap too stiff, wall whitens or cracks | `CLIP_ENGAGE` 0.25 → 0.20 |
| ring too small or too large | `SHRINK_COMP_XY` = design ÷ measured |
| tab will not enter the pocket, or the first layer jams | elephant-foot compensation 0.10 mm, then `LATCH_CLEAR` 0.12 → 0.15 |
| latch clicks but rattles | `LATCH_CLEAR` 0.12 → 0.10 |
| halves part too easily | `LATCH_BARB` 0.45 → 0.55, or `LATCH_RETURN_DEG` 60 → 75 for a permanent joint |
| prong whitens or breaks on the way in | `LATCH_BARB` 0.45 → 0.38 |
| seam stays open after the click | `LATCH_PLAY` 0.05 → 0.10 |
| notch too tight for a fingertip | `NOTCH_WIDTH` 20 → 26, `NOTCH_KEEP` 1.0 → 0.5 |

## Printing in PETG with a matte face

The STL files are already in print orientation, outer face on the bed. The clips and latches print without supports. Settings for a 0.4 mm nozzle:

| setting | value | reason |
|---|---|---|
| bed surface | textured PEI, cleaned with isopropyl alcohol | gives the matte outer face. Let the sheet cool before removing the part, as PETG releases from textured PEI once cold |
| layer height | 0.12 mm, first layer 0.20 mm | places the clip's bearing face, 4.50 mm above the bed, within ±0.06 mm of its design height. Layers of 0.08, 0.10 or 0.16 mm also work. Layers of 0.20 mm can shift the face by 0.10 mm, the whole gap under the rim |
| walls | 2 perimeters, Arachne wall generator | fills the 0.635 mm and 1.143 mm walls and the 1.40 mm prongs with perimeters only |
| top and bottom | solid throughout, monotonic lines | the 1.00 mm plate prints fully solid |
| infill | 100 %, aligned rectilinear | sparse infill shows through translucent PETG |
| nozzle temperature | 240 °C (235–245 °C within the spool's rating) | good layer bonding for the clips and prongs |
| bed temperature | 80 °C first layer, 75 °C after | |
| part cooling | off for 3 layers, then 20–30 % | raise to 40–50 % only if the clip chamfer sags |
| speeds | first layer 20 mm/s, outer wall 40 mm/s, inner wall 60 mm/s, solid infill 80 mm/s | |
| flow | calibrated value, no extra over-extrusion | extra flow eats the 0.40 mm edge clearance and the 0.12 mm latch clearance |
| elephant-foot compensation | 0.10 mm | the first layer forms the latch outlines, and an uncompensated first layer closes the 0.12 mm clearance |
| brim | brim ears at the four corners of the case, the halves and the ring, kept off the seam. No brim for the test corners and the coupon | a brim along the seam would fill the pockets |
| seam | rear (hinge edge) | |
| supports | none | the 45° gusset supports the clip, and the latch walls are vertical |
| shrinkage compensation | `SHRINK_COMP_XY` in the script or the slicer's filament shrinkage, never both | see [Assumptions to confirm](#assumptions-to-confirm) |

The one-piece case and the full ring need a bed of at least 299 × 233 mm. The halves measure 159.35 × 232.07 mm with their tabs and fit 256 × 256 mm beds, and 250 × 210 mm beds with the long side along X.

### Ordering from a print service

The one-piece case needs a printer whose bed exceeds 299 × 233 mm with a few millimetres to spare, which rules out the common 256 × 256 mm machines, so check the largest part size a service accepts. Send the STL file with these notes:

- PETG, printed as the STL is oriented: outer face down, no supports, no scaling.
- Textured PEI build plate for the matte outer face. A smooth plate or glass leaves the outer face glossy.
- Layer height 0.12 mm (0.08, 0.10 or 0.16 mm also work), not 0.20 mm.
- 100 % infill, so the plate prints solid.

A shrinkage compensation that the service has measured for its own PETG is welcome. If the case does not fit, measure its outer width and depth and set `SHRINK_COMP_XY` to design ÷ measured, with the design values 298.70 and 232.07 mm.

## Assumptions to confirm

These items cannot be measured from the CAD, so the script keeps neutral defaults until the test prints settle them.

- **PETG shrinkage.** `SHRINK_COMP_XY` stays at 1.000. The clip tips clear the bezel by 0.05 mm per side, a margin that 0.034 % of shrinkage uses up, and each 0.1 % of shrinkage removes 0.15 mm of clearance per side. The ring measures the shrinkage of the actual filament and printer.
- **Snap force of the clips.** As on HexaCover, the corners show whether the 0.25 mm snap feels right.
- **Latch feel.** The latch forces are textbook estimates, and the stiffness and friction of PETG vary between brands. The coupon settles `LATCH_CLEAR`, `LATCH_BARB` and `LATCH_RETURN_DEG`.
- **Notch size.** The 20 mm width and the 1.0 mm of skirt left in the notch are a first choice for a fingertip and keep the front clips close to the centre.
- **The individual laptop.** A skin or sticker on the lid lifts the plate by its thickness and closes the 0.10 mm clip gap, so add the skin thickness to `CLIP_GAP`.

## Mesh validation

The script re-imports every exported STL and checks each file. All ten files are watertight, with no non-manifold, boundary or flipped edges, no degenerate faces, no self-intersections, outward normals and a single shell, in millimetres (one STL unit = 1 mm).

| file | size X × Y × Z (mm) | triangles | PETG mass (g) | result |
|---|---|---|---|---|
| `FullCover_onepiece.stl` | 298.70 × 232.07 × 5.00 | 11260 | 93 | PASS |
| `FullCover_split_left.stl` | 159.35 × 232.07 × 5.00 | 7026 | 46 | PASS |
| `FullCover_split_right.stl` | 159.35 × 232.07 × 5.00 | 6886 | 46 | PASS |
| `FullCover_testfit_front_corner.stl` | 60.00 × 60.00 × 5.00 | 2008 | 5 | PASS |
| `FullCover_testfit_hinge_corner.stl` | 60.00 × 60.00 × 5.00 | 2296 | 5 | PASS |
| `FullCover_testfit_ring.stl` | 298.70 × 232.07 × 5.00 | 12952 | 18 | PASS |
| `FullCover_testfit_ring_left.stl` | 159.35 × 232.07 × 5.00 | 7144 | 9 | PASS |
| `FullCover_testfit_ring_right.stl` | 149.35 × 232.07 × 5.00 | 6852 | 9 | PASS |
| `FullCover_latch_coupon_left.stl` | 28.30 × 57.76 × 1.00 | 538 | 1 | PASS |
| `FullCover_latch_coupon_right.stl` | 28.30 × 57.76 × 1.00 | 538 | 1 | PASS |

For each two-piece part the script also checks the halves against the whole before export. The halves of the case, the ring and the coupon do not overlap, and the material missing from the whole matches the designed clearance round the latches to 0.001 mm³ (87.379 mm³ for the seven latches of the case). Full numbers are in [`validation_report.md`](validation_report.md).

## Previews

| part | outer face | inside |
|---|---|---|
| one-piece case | <img src="snapshot/preview_onepiece_outer.png" width="380"> | <img src="snapshot/preview_onepiece_inner.png" width="380"> |
| left half | <img src="snapshot/preview_split_left_outer.png" width="380"> | <img src="snapshot/preview_split_left_inner.png" width="380"> |
| right half | <img src="snapshot/preview_split_right_outer.png" width="380"> | <img src="snapshot/preview_split_right_inner.png" width="380"> |
| front test corner | <img src="snapshot/preview_testfit_front_corner_outer.png" width="380"> | <img src="snapshot/preview_testfit_front_corner_inner.png" width="380"> |
| hinge test corner | <img src="snapshot/preview_testfit_hinge_corner_outer.png" width="380"> | <img src="snapshot/preview_testfit_hinge_corner_inner.png" width="380"> |
| perimeter test ring | <img src="snapshot/preview_testfit_ring_outer.png" width="380"> | <img src="snapshot/preview_testfit_ring_inner.png" width="380"> |
| ring, left half | <img src="snapshot/preview_testfit_ring_left_outer.png" width="380"> | <img src="snapshot/preview_testfit_ring_left_inner.png" width="380"> |
| ring, right half | <img src="snapshot/preview_testfit_ring_right_outer.png" width="380"> | <img src="snapshot/preview_testfit_ring_right_inner.png" width="380"> |
| latch coupon, left | <img src="snapshot/preview_latch_coupon_left_outer.png" width="380"> | <img src="snapshot/preview_latch_coupon_left_inner.png" width="380"> |
| latch coupon, right | <img src="snapshot/preview_latch_coupon_right_outer.png" width="380"> | <img src="snapshot/preview_latch_coupon_right_inner.png" width="380"> |

## Method

The script imports `HexaCover/framework13pro_case.py` as a library, without running it, and builds the one-piece case with its edge code around a plate without holes, the plate underside at Z = 0. A prism with the notch outline in the XZ plane, extruded through the front skirt, cuts the notch. Two prisms then split the case: each prism covers one side of the seam, and their boundaries along X = 0 trace the tabs, slits and pockets, so each cut leaves one half with its tabs and pockets. Blender's Manifold solver performs every cut. For each pair of halves the script checks that the halves do not overlap and that the volume missing from the whole equals the designed latch clearances. Every STL is re-imported and checked with the HexaCover mesh checks. The interference check and the hinge sweep used the trimesh analysis of HexaCover on the exported one-piece STL and Framework's CAD.

## Sources and licences

- Fit reference: [FrameworkComputer/Framework-Laptop-13](https://github.com/FrameworkComputer/Framework-Laptop-13) (commit `9680262`), file `Framework Laptop 13 Pro CAD.stp`, with `Framework Laptop 13 CAD.stp` and the hinge assemblies for comparison. Framework Laptop 13 © Framework Computer Inc., licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The lid reference values are measurements of this CAD.
- Edge: the profile code of HexaCover. The wall thicknesses (0.635 and 1.143 mm), the inner fillet (0.254 mm) and the hinge skirt depth (3.20 mm) keep the values measured on the MakerWorld *Framework 13 Hard Shell Top Case v1*. No geometry from that model's 3MF enters this script or its STL files.
- Software: Blender 5.2.5 LTS (bpy, bmesh, Manifold boolean solver, Cycles), matplotlib for the latch drawing.
