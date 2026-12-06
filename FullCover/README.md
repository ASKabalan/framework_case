# Framework Laptop 13 Pro full covers

Two covers for the Framework Laptop 13 Pro, each printed in one piece: a top cover that snaps onto the display lid and a bottom cover that holds the base by friction. The top cover keeps the edge, the clips and the fit of [HexaCover](../HexaCover/README.md) and replaces its hex holes with a solid 1.00 mm plate. The bottom cover is a 1.00 mm tray shaped on the base in Framework's official CAD, with openings for the feet, the air intake, the ports and the speakers. One script, [`fullcover_case.py`](fullcover_case.py), runs headless in Blender 5.2.5 LTS and writes print-ready STL files of both covers and their test pieces, the mesh and fit checks and the preview renders. The geometry comes from the scripts and Framework's CAD alone, so the STL files are part of this repository.

<img src="animation/turntable.gif" width="640">

*The closed laptop wearing both covers: the top cover, then the bottom cover half a turn later. The grey laptop is a stand-in built from the CAD measurements.*

## Design

### Top cover

- **Edge.** The script imports the edge code of [`HexaCover/framework13pro_case.py`](../HexaCover/framework13pro_case.py) and uses the same values: 0.40 mm clearance per side, clips that reach 0.25 mm under the lid face with a 0.10 mm gap below the aluminium rim, and a plain wall along the hinge cap.
- **Plate.** The plate is solid and 1.00 mm thick, against 1.27 mm with 137 hex holes on HexaCover. The cover weighs 93 g in PETG, against 83 g for HexaCover and 117 g for a solid plate at 1.27 mm.
- **Finger notch.** A 20 mm notch in the front skirt, centred on the lid, cuts the skirt back to 1.0 mm below the plate and exposes the lid's front edge. A fingertip in the notch lifts the front of the cover, and the clips then let go one after another.

### Bottom cover

- **Tray.** The floor and the walls are 1.00 mm thick and follow the base's convex hull with a gap of 0.10 mm, or 0.14 mm on 45° edges. The floor runs under the base's flat bottom and follows its rise towards the hinge. The walls end 0.50 mm below the deck top, clear of the lid when it closes. The cover stops 10.5 mm from the hinge edge, which leaves room for the top cover to swing past when the lid opens.
- **Grip.** The bottom cover has no clips and no screws and holds by friction. From 8.0 mm below the deck top the side walls lean inwards, so they meet the base's sides 5.0 mm below the deck top and reach 0.15 mm into them at the wall tops. The base pushes the walls outwards as it goes in, and each wall presses back with about 0.05 N per millimetre of its length. In addition, the long rubber foot at the rear goes through a slot 0.10 mm narrower than the rubber on each side.
- **Feet.** The three rubber feet stay on the laptop and pass through the floor. The front feet stand 0.9 mm and the rear foot 2.1 mm proud of the cover's underside, so the laptop still stands on its own feet. The holes for the front feet are 0.30 mm larger than the rubber on each side.
- **Openings.** One window, 2 mm larger than the slots on every side, leaves the air intake open. Holes of 11 × 10 mm leave the two expansion-card release buttons free. The side walls open in front of the four expansion cards, the audio jack, both speaker grilles and the two card LEDs. Under the cards the floor drops by 0.30 mm, so the cards slide in and out freely.
- **Screws.** Three pockets in the floor's inner face, 7 mm across and 0.40 mm deep, leave room for the screw heads under the cover.

### Both covers

- **Matte finish.** Both covers print with their outer face on the bed: the top cover's plate and the bottom cover's floor. A textured PEI sheet gives that face its matte texture, which hides fingerprints and small scratches. Clear or translucent PETG comes out frosted.
- **Test pieces.** Each cover has a light test piece that checks the fit before the full print: a perimeter ring for the top cover and a frame for the bottom cover (see [Test fit before the full print](#test-fit-before-the-full-print)).

## Files

| file | content |
|---|---|
| [`fullcover_case.py`](fullcover_case.py) | the parametric Blender script for both covers, all parameters at the top |
| [`render_turntable.py`](render_turntable.py) | the turntable animation of the laptop wearing both covers (Blender) |
| [`measure_base.py`](measure_base.py) | measures the base on Framework's CAD and writes `base_reference.json` (Python 3 with numpy, scipy, pillow and OCP) |
| [`base_reference.json`](base_reference.json) | the base's convex hull (3728 vertices, 7452 triangles), feet, release buttons, intake, screws, card bays and side openings |
| [`stls/FullCover_top.stl`](stls/FullCover_top.stl) | top cover, 298.70 × 232.07 × 5.00 mm, 93 g |
| [`stls/FullCover_top_testring.stl`](stls/FullCover_top_testring.stl) | its perimeter ring with all clips, the notch and a 10 mm band of plate, 18 g |
| [`stls/FullCover_bottom.stl`](stls/FullCover_bottom.stl) | bottom cover, 298.83 × 219.58 × 11.15 mm, 80 g |
| [`stls/FullCover_bottom_testframe.stl`](stls/FullCover_bottom_testframe.stl) | its frame: the walls, a 12 mm band of floor and the rear-foot slot, 26 g |
| `snapshot/preview_<part>_outer.png`, `snapshot/preview_<part>_inner.png` | Cycles renders of every part, outer face and inside |
| `snapshot/closeup_notch.png`, `snapshot/closeup_bottom_side.png` | close-ups of the notch and of the bottom cover's left side on the base |
| [`validation_report.md`](validation_report.md) | mesh checks of every STL and the bottom cover's fit against the base, written by the script |
| [`report.json`](report.json) | the same data in machine-readable form, with the transforms that place each STL on the laptop |
| [`animation/turntable.gif`](animation/turntable.gif), [`animation/turntable.mp4`](animation/turntable.mp4) | turntable of the laptop wearing both covers |

## Running the scripts

```sh
# everything: STLs, reports and 10 renders (about 5 min on 4 CPU cores)
blender --background --factory-startup --python FullCover/fullcover_case.py

# STLs and reports only (about 20 s)
blender --background --factory-startup --python FullCover/fullcover_case.py -- --no-render

# turntable from the STLs and report.json (about 10 min)
blender --background --factory-startup --python FullCover/render_turntable.py

# one-off parameter overrides
blender --background --factory-startup --python FullCover/fullcover_case.py -- \
        --set WALL_GRIP=0.20 --set NOTCH_WIDTH=24 --set SHRINK_COMP_XY=1.003

# base_reference.json from the CAD again (about 40 s)
python3 FullCover/measure_base.py "Framework Laptop 13 Pro CAD.stp"
```

The script reads `base_reference.json` next to itself and imports the edge code from the `HexaCover` folder next to its own, so it needs neither the CAD nor any other input. It writes the STLs to `stls/`, the renders to `snapshot/` and the reports next to itself (or under `--out dir`). Further options are `--samples N` (Cycles samples, default 32) and `--res WxH` (default 1600x1000). The exit status is 1 when any exported mesh fails its check, or when the bottom cover reaches into the base anywhere but at the leaning side walls or comes closer to it than `BOT_CLEAR`.

## Parameters

### Top cover

The edge parameters `CLEARANCE`, `WALL_X`, `WALL_Y`, `INNER_FILLET`, `OUTER_CORNER_R`, the five `CLIP_` values and the three `HINGE_` values have the same names, meanings and defaults as in [HexaCover](../HexaCover/README.md#parameters), and so do `RING_BAND` and `SHRINK_COMP_XY`. The latter scales every part of both covers. The others are new:

| parameter | default | meaning |
|---|---|---|
| `PLATE_T` | 1.00 | solid plate thickness |
| `NOTCH_WIDTH` | 20.0 | width of the finger notch along the front edge, 0 = no notch |
| `NOTCH_KEEP` | 1.0 | skirt left below the plate underside inside the notch, at least 0.2 |
| `NOTCH_RADIUS` | 1.5 | radius of the notch's two inner corners |
| `NOTCH_CHAMFER` | 0.6 | 45° chamfer where the notch meets the skirt's lower edge |

### Bottom cover

Heights count from the deck top, the keyboard side of the base, with the base's flat bottom 10.55 mm below it. Distances along the laptop count from the hinge edge.

| parameter | default | meaning |
|---|---|---|
| `BOT_T` | 1.00 | floor and wall thickness |
| `BOT_CLEAR` | 0.10 | gap between the base and the floor and walls, 1.41 times as much on 45° edges |
| `WALL_TOP` | −0.50 | height of the wall tops |
| `WALL_GRIP` | 0.15 | how far each side wall reaches into the base at the wall top |
| `WALL_GRIP_FROM` | −8.0 | height where the side walls start to lean in |
| `REAR_Z` | 10.5 | rear edge of the cover |
| `FOOT_GRIP` | 0.10 | the rear-foot slot is this much narrower than the rubber, per side |
| `FOOT_CLEAR` | 0.30 | the front-foot holes are this much larger than the rubber, per side |
| `CARD_CLEAR` | 0.30 | the floor under the expansion cards drops by this much |
| `CARD_MARGIN` | 0.50 | the side openings for the cards run this far past each card bay |
| `PORT_INSET` | 0.30 | at the card and jack openings the floor stops this far inside the base's side |
| `JACK_OPENING` | 12.0 | width of the side opening at the audio jack |
| `SPEAKER_MARGIN` | 1.0 | the speaker openings run this far past the grilles, at both ends and below |
| `LED_HOLE_D` | 2.5 | holes in front of the card LEDs |
| `BUTTON_HOLE_X`, `BUTTON_HOLE_Z` | 11.0, 10.0 | holes under the card-release buttons, across and along the laptop |
| `INTAKE_MARGIN` | 2.0 | the intake window runs this far past the slots |
| `SCREW_POCKET_D`, `SCREW_POCKET_DEPTH` | 7.0, 0.40 | pockets in the floor's inner face over the three screws under the cover |
| `FRAME_BAND` | 12.0 | test frame: floor kept along the sides and the front, 0 = no frame |
| `FRAME_REAR` | 37.0 | test frame: the whole floor is kept from the rear edge to this distance, round the rear-foot slot |

All lengths are in millimetres. The script stops on impossible values, such as screw pockets that leave less than 0.4 mm of floor, and warns about risky ones, such as a wall grip outside 0–0.4 mm.

## Finger notch

<img src="snapshot/closeup_notch.png" width="640">

*The notch in the front skirt, centred on the lid, with the lid's aluminium rim (grey) and display bezel (black) behind it.*

The notch is 20 mm wide, with 1.5 mm radii at its inner corners and 0.6 mm chamfers where it meets the skirt's lower edge. Inside the notch the skirt ends 1.0 mm below the plate and the clip is cut away, so the lid's front edge lies open over 3 mm. To remove the cover, slide a fingertip or fingernail under the cover in the notch and lift: the front clips let go first, then those along the sides. The clips run right up to the notch on both sides, which keeps the front edge in place while the cover is on.

## Bottom cover on the base

<img src="snapshot/closeup_bottom_side.png" width="640">

*The bottom cover's left side on the base (grey), from the rear edge on the left: the openings for the two expansion cards on this side with the card LED's hole between them, then the audio jack. The walls between the openings grip the base.*

| quantity | value |
|---|---|
| gap to the base: floor and walls, 45° edges | 0.10, 0.14 mm |
| wall tops | 0.50 mm below the deck top |
| side walls: contact from, reach into the base at the wall top | 5.0 mm below the deck top, 0.15 mm |
| wall grip: bending strain, push per mm of wall | 0.18 %, 0.054 N/mm |
| gripping wall length: left, right | 97 mm, 109 mm |
| rear-foot slot, against the rubber at the floor | 224.77 × 5.77 mm, against 224.97 × 5.97 mm |
| front-foot holes, against the rubber at the floor | 27.57 × 6.57 mm, against 26.97 × 5.97 mm |
| feet below the cover's underside: front, rear | 0.9 mm, 2.1 mm |
| floor left under the screw pockets: rear screw, front screws | 0.73 mm, 0.60 mm |
| rear edge, furthest reach of the top cover while the lid opens | 10.50 mm, 10.04 mm from the hinge edge |

The push of the walls is an estimate for a 1.00 mm PETG wall that bends as a cantilever from the floor, with a modulus of 2.0 GPa. Over the gripping length it comes to about 5 N on each side, and with a friction coefficient of 0.3 to a hold of about 3 N, four times the weight of the cover. The rubber in the rear-foot slot adds to that.

**Fitting.** Close the lid and lay the laptop upside down. Place the cover on the base with its open end at the hinge and the holes over the feet, then press it down evenly, starting at the rear foot, until the floor rests on the base. The side walls spread by up to 0.15 mm as they pass the base's sides. To take the cover off, lay the laptop upside down again, hold it down and lift the cover at its front edge: the side walls let go from the front, and the rear foot leaves its slot last.

## Fit check against the Pro CAD

**Top cover.** The edge profile is the HexaCover profile, and the plate underside rests on the lid top as before. The same analysis on the exported STL reproduces the HexaCover results. With the lid closed, no part of the Pro CAD overlaps the cover. The smallest gaps are 0.050 mm to the display bezel, 0.424 mm to the hinge cap, 0.799 mm to the hinge plates and 1.131 mm to the keyboard deck, and the plate rests on the lid top by design. Against the Framework Laptop 13 CAD the gaps stay within 0.1 mm of these values. Swept from 0° to 180° about the hinge axis, the cover clears the base at every station, by at least 0.44 mm at 180° next to the hinge corners and 0.74 mm along the hinge cap. The sections in the [HexaCover fit check](../HexaCover/README.md#fit-check-against-the-pro-cad) apply unchanged, since the thinner plate only lowers the outer face.

**Bottom cover.** The script samples 200 000 points on the base's convex hull and measures each against the finished cover before export. The cover reaches into the base only at the leaning side walls, between 5.00 and 0.50 mm below the deck top and at most 0.145 mm deep, and everywhere else the gap is at least 0.100 mm. A check of the exported STL against the parts of the Pro CAD gives the same picture. The base's aluminium bottom (Framework's D cover) and the keyboard deck (C cover) meet the cover only at the side walls, 0.137 mm and 0.145 mm deep. The rear foot presses up to 0.091 mm into the sides of its slot, the front feet keep 0.29 mm of clearance and the release buttons more than 0.8 mm. With the lid closed the hinge cap reaches 10.18 mm from the hinge edge, 0.32 mm short of the cover's rear edge. Swept from 0° to 180° about the hinge axis, the top cover reaches 10.04 mm, 0.46 mm short of it.

## Test fit before the full print

Print the test pieces in the same filament and with the same settings as the covers, since the clips and the grip measure 0.05–0.50 mm.

1. **Ring of the top cover** (18 g). The ring checks the overall size, every clip and the notch at once. A ring that snaps on all round and stays put means the full print will fit. A ring that will not reach over the far side, or whose clips press on the bezel, shows shrinkage: measure its outer width (design 298.70 mm) and depth (232.07 mm) and set `SHRINK_COMP_XY` to design ÷ measured.
2. **Frame of the bottom cover** (26 g). The frame keeps the walls, a 12 mm band of floor along the sides and the front, and the floor round the rear-foot slot. Press it onto the base like the full cover. The side walls should grip the base firmly over the top 4.5 mm of their height, the rear foot should enter its slot under light pressure and hold, and the side openings should line up with the ports, the card LEDs and the speakers. The frame's outer width is 298.83 mm and its length 219.58 mm by design.

| observation | change |
|---|---|
| clip will not pass under the rim, plate lifted | `CLIP_GAP` 0.10 → 0.15 |
| top cover rattles or lifts at the edges once snapped | `CLIP_GAP` 0.10 → 0.05 |
| snap too stiff, wall whitens or cracks | `CLIP_ENGAGE` 0.25 → 0.20 |
| notch too tight for a fingertip | `NOTCH_WIDTH` 20 → 26, `NOTCH_KEEP` 1.0 → 0.5 |
| ring or frame too small or too large | `SHRINK_COMP_XY` = design ÷ measured |
| frame hard to press on, walls whiten | `WALL_GRIP` 0.15 → 0.10 |
| frame slides off the base too easily | `WALL_GRIP` 0.15 → 0.20, or `FOOT_GRIP` 0.10 → 0.15 |
| rear foot will not enter its slot | elephant-foot compensation 0.10 mm, then `FOOT_GRIP` 0.10 → 0.05 |
| a port or speaker opening overlaps the cover's edge | `CARD_MARGIN`, `JACK_OPENING` or `SPEAKER_MARGIN` up by 0.5–1 mm |

## Printing in PETG with a matte face

The STL files are already in print orientation, outer face on the bed. Neither cover needs supports. Settings for a 0.4 mm nozzle:

| setting | value | reason |
|---|---|---|
| bed surface | textured PEI, cleaned with isopropyl alcohol | gives the matte outer face. Let the sheet cool before removing the part, as PETG releases from textured PEI once cold |
| layer height | 0.12 mm, first layer 0.20 mm | places the top cover's clip bearing face, 4.50 mm above the bed, within ±0.06 mm of its design height. Layers of 0.08, 0.10 or 0.16 mm also work. Layers of 0.20 mm can shift the face by 0.10 mm, the whole gap under the rim. The bottom cover has no height-critical detail and also prints at 0.20 mm |
| walls | 2 perimeters, Arachne wall generator | fills the walls of 0.635, 1.00 and 1.143 mm with perimeters only |
| top and bottom | solid throughout, monotonic lines | the 1.00 mm plate and floor print fully solid |
| infill | 100 %, aligned rectilinear | sparse infill shows through translucent PETG |
| nozzle temperature | 240 °C (235–245 °C within the spool's rating) | good layer bonding for the clips and the gripping walls |
| bed temperature | 80 °C first layer, 75 °C after | |
| part cooling | off for 3 layers, then 20–30 % | raise to 40–50 % only if the clip chamfer sags |
| speeds | first layer 20 mm/s, outer wall 40 mm/s, inner wall 60 mm/s, solid infill 80 mm/s | |
| flow | calibrated value, no extra over-extrusion | extra flow eats the 0.40 mm edge clearance of the top cover and the 0.10 mm gap of the bottom cover |
| elephant-foot compensation | 0.10 mm | a wide first layer narrows the holes in the floor, and the rear-foot slot grips the rubber by only 0.10 mm per side |
| brim | brim ears at the four corners of each part | |
| seam | rear (hinge edge) | |
| supports | none | a 45° gusset supports each clip of the top cover. The outer edges of the bottom cover slope at 45°, and its openings are open at the top, apart from the 2.5 mm LED holes, which bridge |
| shrinkage compensation | `SHRINK_COMP_XY` in the script or the slicer's filament shrinkage, never both | see [Assumptions to confirm](#assumptions-to-confirm) |

Both covers need a bed larger than about 300 × 235 mm: the top cover measures 298.70 × 232.07 mm and the bottom cover 298.83 × 219.58 mm, both with a few millimetres to spare for the brim ears.

### Ordering from a print service

Both covers need a printer whose bed exceeds about 300 × 235 mm, which rules out the common 256 × 256 mm machines, so check the largest part size a service accepts. Send the STL files with these notes:

- PETG, printed as the STL is oriented: outer face down, no supports, no scaling.
- Textured PEI build plate for the matte outer face. A smooth plate or glass leaves the outer face glossy.
- Layer height 0.12 mm (0.08, 0.10 or 0.16 mm also work), not 0.20 mm, for the top cover.
- 100 % infill, so the plate and the floor print solid.
- Elephant-foot compensation of about 0.10 mm.

A shrinkage compensation that the service has measured for its own PETG is welcome. If a cover does not fit, measure its outer width and depth and set `SHRINK_COMP_XY` to design ÷ measured, with the design values in [Files](#files).

## Assumptions to confirm

These items cannot be measured from the CAD, so the script keeps neutral defaults until the test prints settle them.

- **PETG shrinkage.** `SHRINK_COMP_XY` stays at 1.000. The clip tips of the top cover clear the bezel by 0.05 mm per side, a margin that 0.034 % of shrinkage uses up, and each 0.1 % of shrinkage removes 0.15 mm of clearance per side. On the bottom cover each 0.1 % of shrinkage adds 0.15 mm to the wall grip on each side, which doubles it. The test pieces measure the shrinkage of the actual filament and printer.
- **Snap force of the clips.** As on HexaCover, the ring shows whether the 0.25 mm snap feels right.
- **Grip of the bottom cover.** The wall push and the hold are textbook estimates, and the stiffness of PETG and its friction on anodised aluminium vary. The frame settles `WALL_GRIP` and `FOOT_GRIP`.
- **Rubber of the rear foot.** The slot relies on the rubber giving way by 0.10 mm on each side. The CAD does not state the rubber's hardness.
- **Notch size.** The 20 mm width and the 1.0 mm of skirt left in the notch are a first choice for a fingertip and keep the front clips close to the centre.
- **The individual laptop.** A skin or sticker on the lid lifts the plate by its thickness and closes the 0.10 mm clip gap, so add the skin thickness to `CLIP_GAP`. A skin on the base's underside closes the 0.10 mm gap under the floor, so add its thickness to `BOT_CLEAR`.

## Mesh validation

The script re-imports every exported STL and checks each file. All four files are watertight, with no non-manifold, boundary or flipped edges, no degenerate faces, no self-intersections, outward normals and a single shell, in millimetres (one STL unit = 1 mm).

| file | size X × Y × Z (mm) | triangles | PETG mass (g) | result |
|---|---|---|---|---|
| `FullCover_top.stl` | 298.70 × 232.07 × 5.00 | 11260 | 93 | PASS |
| `FullCover_top_testring.stl` | 298.70 × 232.07 × 5.00 | 12952 | 18 | PASS |
| `FullCover_bottom.stl` | 298.83 × 219.58 × 11.15 | 34208 | 80 | PASS |
| `FullCover_bottom_testframe.stl` | 298.83 × 219.58 × 11.15 | 33064 | 26 | PASS |

Full numbers, with the bottom cover's fit against the base, are in [`validation_report.md`](validation_report.md).

## Previews

| part | outer face | inside |
|---|---|---|
| top cover | <img src="snapshot/preview_top_outer.png" width="380"> | <img src="snapshot/preview_top_inner.png" width="380"> |
| ring of the top cover | <img src="snapshot/preview_top_testring_outer.png" width="380"> | <img src="snapshot/preview_top_testring_inner.png" width="380"> |
| bottom cover | <img src="snapshot/preview_bottom_outer.png" width="380"> | <img src="snapshot/preview_bottom_inner.png" width="380"> |
| frame of the bottom cover | <img src="snapshot/preview_bottom_testframe_outer.png" width="380"> | <img src="snapshot/preview_bottom_testframe_inner.png" width="380"> |

## Method

**Top cover.** The script imports `HexaCover/framework13pro_case.py` as a library, without running it, and builds the cover with its edge code around a plate without holes. A prism with the notch outline, extruded through the front skirt, cuts the notch, and a box cut leaves the ring.

**Base reference.** [`measure_base.py`](measure_base.py) reads the Pro CAD with OCP (Open CASCADE), meshes the base's aluminium bottom, the keyboard deck, the rubber feet and the release buttons with a chord tolerance of 0.02 mm and writes [`base_reference.json`](base_reference.json). The file holds the convex hull of the base's outer skin from 9.5 mm in front of the hinge edge to the front edge, without the foot bosses, and the features the openings follow: plan sections of the feet every 0.1 mm of height, the buttons, the intake slots, the screws, the card bays and the openings in the side walls.

**Bottom cover.** The cavity is the intersection of about 25 000 half-spaces: one plane per face direction of the base's hull and per direction of a 1.5° grid on the sphere, each at the hull's support distance plus the clearance, and the two leaning planes of the side walls. The outer surface is the cavity grown by 1.00 mm in every direction up to 45° below the horizontal, cut by the floor's underside, the wall tops and the rear edge. Both solids are cut out plane by plane in double precision. Measured against the exact hull of the base grown by the clearance, the cavity is never smaller and at most 0.002 mm larger. Blender's Manifold solver then subtracts the cavity and the openings. The script samples the base's hull and measures every sample against the finished cover, and every STL is re-imported and checked with the HexaCover mesh checks. The checks against the CAD parts and the hinge sweep used trimesh on the exported STLs and Framework's CAD.

## Sources and licences

- Fit reference: [FrameworkComputer/Framework-Laptop-13](https://github.com/FrameworkComputer/Framework-Laptop-13) (commit `9680262`), file `Framework Laptop 13 Pro CAD.stp`, with `Framework Laptop 13 CAD.stp` and the hinge assemblies for comparison. Framework Laptop 13 © Framework Computer Inc., licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The lid reference values are measurements of this CAD, and `base_reference.json` holds measurements of it under the same licence and attribution.
- Edge: the profile code of HexaCover. The wall thicknesses (0.635 and 1.143 mm), the inner fillet (0.254 mm) and the hinge skirt depth (3.20 mm) keep the values measured on the MakerWorld *Framework 13 Hard Shell Top Case v1*. No geometry from that model's 3MF enters these scripts or their STL files.
- Software: Blender 5.2.5 LTS (bpy, bmesh, Manifold boolean solver, Cycles), OCP with numpy, SciPy and Pillow for `measure_base.py`, ffmpeg for the turntable.
