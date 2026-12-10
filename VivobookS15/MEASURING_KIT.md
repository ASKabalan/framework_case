# Measuring kit for the Vivobook S 15 covers

The photos of [MEASURING.md](MEASURING.md) give the outline of the laptop to about 0.5 mm and its thicknesses to about 0.3 mm. The measuring kit of the first print order measures both to about 0.1 mm before the covers are printed. A lid ring and a base frame, 1.0 mm loose on every side, measure the outline in strips of paper counted at numbered stations. The 47 pieces of a gauge plate measure the thicknesses, the radii of the corners and edges, the height of the feet, and the edge of the lid where the top cover's clips will hook. Two corner pieces, one from each cover, test the hinge as the lid opens to 180°. Printed on the printer and in the PETG planned for the covers, the ring and the frame measure the laptop in the scale of the print service.

[`vivobook_covers.py`](vivobook_covers.py) builds every piece from the laptop model of [`vivobook_model.py`](vivobook_model.py) and checks each clearance and graduation against the model. [`kit_report.json`](kit_report.json) lists the position of every station with its gap on the model, the holes and windows of the frame, the graduations of every gauge, and the results of the checks.

<img src="snapshot/closeup_kit_ring.png" width="760">

*The lid ring on the closed laptop model. The rim rests on the lid's top, and the wall hangs 4 mm down round the lid's side, 1.0 mm from it. The 40 stations are slots through the rim, numbered counter-clockwise from the left end of the front edge, with LID FRONT engraved at the middle of the front.*

## Printing the kit

| print job | STL file | size (mm) | PETG | on the bed |
|---|---|---|---|---|
| lid ring | [`stls/kit_lid_ring.stl`](stls/kit_lid_ring.stl) | 358.4 × 248.6 × 5.2 | 27 g | rim down, wall up |
| base frame | [`stls/kit_base_frame.stl`](stls/kit_base_frame.stl) | 359.5 × 249.3 × 14.0 | 55 g | floor down, walls up |
| gauge plate, 47 pieces | [`stls/kit_gauge_plate.stl`](stls/kit_gauge_plate.stl) | 235.9 × 197.7 × 12.0 | 71 g | each piece flat |

The ring and the frame need a bed larger than about 370 × 260 mm, brim included, like the covers. The gauge plate fits a bed of 250 × 210 mm, with 5 mm free round its pieces for a skirt. Send the three files to the print service with these notes:

- PETG, on the printer, filament, and build plate planned for the covers, so that the kit shrinks as the covers will.
- Printed as the STL is oriented, with no supports, no scaling, and no shrinkage compensation.
- A 0.4 mm nozzle for every job. Large printers often carry a nozzle of 0.6 mm or more, too coarse for the ticks of about 0.5 mm, the engraved numbers, and the 0.4 mm teeth of the templates.
- Layer height 0.12 mm, which places the clips of the samples within ±0.06 mm of their design height. The ring and the frame also print at 0.20 mm.
- 2 perimeters with the Arachne wall generator, 100 % infill, and elephant-foot compensation of about 0.10 mm.
- Brim ears at the corners of the ring and the frame.

## What you need

- the ring, the frame, and the 47 loose pieces of the gauge plate
- about 50 strips of the white printer paper of the photos, 10 mm wide and 80 mm long
- masking tape, the soft cloth, a sheet of paper, and the desk lamp
- the phone and the ruler
- a flat table

## Rules

1. Switch the laptop off and let the laptop cool to room temperature. A warm laptop grows by about 0.1 mm across.
2. Fit every piece by hand, and press only on the back and the edges of the lid, away from the screen.
3. Count the paper strips that slide in with light friction, as three sheets did at the middle of the front in your earlier answer. Tape two stacks of ten strips together at one end, so that each stack goes in as one, and add loose strips to them.
4. Read each gauge square to its face, and photograph the reading as well as writing the number down.

## Lid ring

Put the closed laptop on its feet on the table, and lay the ring on the lid with LID FRONT at the front edge. The rim rests on the lid's top, and the wall hangs round the lid's side. Each of the 40 stations is a slot through the rim, 12 mm long, with its number engraved beside it, readable from the front. Station 1 lies at the left end of the front edge, and the numbers run counter-clockwise seen from above.

| stations | place on the lid |
|---|---|
| 1–11 | front edge, 30 mm apart, from left to right, with 6 at the middle |
| 12 | front-right corner |
| 13–19 | right side, from front to rear |
| 20 | rear-right corner |
| 21, 22 | rear edge at the right hinge, and the S-curve where the edge steps forwards |
| 23–29 | rear edge between the hinges, from right to left |
| 30, 31 | the left S-curve, and the rear edge at the left hinge |
| 32 | rear-left corner |
| 33–39 | left side, from rear to front |
| 40 | front-left corner |

For each station, push the ring away from the station until the opposite wall touches the lid, and hold the ring there. Slide strips down through the slot into the gap beside the lid, and write down the count. Push the ring towards the hinge for stations 1–11, to the left for 13–19, towards the front for 21–31, to the right for 33–39, and diagonally away from each corner for 12, 20, 32, and 40. With the ring pushed away, the gap at every station of the model is about 2.0 mm, or 20 strips.

<img src="snapshot/closeup_kit_ring_station.png" width="760">

*Paper strips in the slot of station 6, at the middle of the lid's front edge. The slot reaches 3 mm over the lid and 0.5 mm into the wall, so the strips slide down into the gap between the wall and the lid's side.*

## Base frame

Turn the closed laptop over towards you onto the folded cloth, so that the hinge comes towards you and the left side stays on the left. Lower the frame onto the underside with BASE FRONT at the front edge, away from you, so that the feet pass through the holes: A for the long rear foot, B and C for the front feet, and D for the middle pad. The floor rests on the underside, and the walls hang round the base's side, 1.0 mm from it, and reach 3 mm past the deck. The station numbers read the right way up in this position and follow the ring's order from the left end of the front edge.

| stations | place on the base |
|---|---|
| 1–11 | front edge, 30 mm apart, from left to right, with 6 at the middle |
| 12 | front-right corner |
| 13–17 | right side, from front to rear |
| 18 | rear-right corner |
| 19–29 | rear edge, from right to left |
| 30 | rear-left corner |
| 31–35 | left side, from rear to front |
| 36 | front-left corner |

Count strips at each station as on the ring, with the frame pushed away from the station. Then check the feet, photograph the windows, and test the grip tabs.

- **Feet.** On the model, each hole leaves 1.0 mm round the rubber. Note any side where a foot touches the edge of its hole, and whether the rubber stands out past the floor.
- **Windows.** Each side of the frame has windows round the ports and lights, with embossed ticks every 1 mm along the side above each window and up the height beside each window, longer every 5 mm. Photograph each window square-on from about 15 cm with the main lens, with the ticks and the edges of the port sharp: four windows on the left side and three on the right.
- **Grip tabs.** On each side, about 7.5 cm from the front edge, two slits cut a tab 40 mm long out of the wall. The tab leans inwards and reaches 0.35 mm past the base's side, the grip planned for the bottom cover. Note the feel of each tab as the frame goes on: no contact, a light grip, a firm grip, or too stiff to press on. Then turn the laptop the right way up a few centimetres above the cloth, and note whether the frame stays on by the grip of its tabs.

<img src="snapshot/closeup_kit_frame.png" width="760">

*The base frame on the underside of the laptop model, turned over with the hinge towards the viewer. The feet stand through the holes A–D, the two large windows in the floor leave the intake vents open, and the numbers of the 36 stations lie beside their slots.*

<img src="snapshot/closeup_kit_frame_side.png" width="760">

*The windows on the left side of the frame, round the audio jack, the microSD slot, the two USB-C ports, and the HDMI port, with the laptop model upside down. The embossed ticks give the position and the height of each port to about 0.3 mm in a photo.*

<img src="snapshot/closeup_kit_frame_tab.png" width="760">

*The grip tab on the right side of the frame, between its two slits. The tab leans inwards from the floor and presses on the base's side with its free edge.*

## Gauge plate

<img src="snapshot/closeup_kit_plate.png" width="760">

*The 47 pieces of the gauge plate as printed, each lying flat: the 18 clip samples and the feet wedge at the top, the profile templates T1–T9 and the 14 radius leaves in the middle, round the slot gauge L, and along the bottom edge the corner pieces TOP (left) and BOTTOM (middle) and the slot gauges B and C (right). The names of the clip samples and of the corner pieces are engraved on the faces against the bed.*

### Slot gauges C, L, and B

Each slot gauge has a tapered slot, with graduations every 0.1 mm of width on both jaws, labelled every 1 mm on C and B and every 0.5 mm on L. Slide the slot onto the edge of the laptop, square to the edge, until the gauge stops without pressing. Read the graduation level with the tip of the edge, the point of the laptop deepest in the slot. The tip lies a little past the point where the jaws touch, and each reading is corrected for the rounding of the edge with the model of the laptop.

| gauge | range (mm) | measures | where |
|---|---|---|---|
| C CLOSED | 13.0–16.6 | the closed laptop | the front edge 8 cm from each corner, and each side 5, 10, and 15 cm from the front edge |
| L LID | 5.2–6.6 | the lid, open at 90° | the lid's front edge, at the top when open, 8 cm from each corner, and each side at mid-height |
| B BASE | 7.2–10.8 | the base, with the lid open | the front edge 8 cm from each corner, and each side 5 cm from the front edge |

At these places, the jaws stay clear of the feet and of the keyboard. On L, the inner jaw rests on the border of the screen, so slide the gauge on gently.

### Feet wedge

The wedge rises from 0.6 to 2.6 mm over 60 mm, with graduations every 0.1 mm from 0.8 mm and labels at 1.0, 1.5, 2.0, and 2.5 mm. With the closed laptop on its feet on the table, slide the wedge under the side, thin end first and graduations up, until the wedge touches the underside without lifting the laptop. Read the graduation level with the base's side. Measure each side 4 cm from the front edge, just behind the front foot, and 3 cm from the rear edge, just in front of the long rear foot.

### Radius leaves

Each of the 14 leaves has a concave quarter circle at its inner corner, with radii from 0.5 to 7.0 mm in steps of 0.5 mm, engraved on the leaf. Hold a leaf against a rounded corner or edge with the lamp behind: the right radius touches all along the arc. A leaf with too large a radius shows light at the middle of the arc, and a leaf with too small a radius at both ends. Note the best leaf, or two neighbours when the corner lies between them.

- **Corners in plan.** Lay the leaf flat on the table and push the leaf into the corner, at all four corners of the base and of the lid. For the base, the laptop stands on its feet. For the lid, the closed laptop lies upside down on the sheet of paper.
- **Edges.** Hold the leaf upright and square to the edge, at the front and at the middle of the left side: the edge of the lid's back with the lid open at 90°, the top edge of the base with the lid open, and the bottom edge of the base with the closed laptop upside down.

### Profile templates T1–T9

On the model, the lid's back panel ends 4.50 mm below the lid's top, where the frame of the screen starts, set in by about 0.5 mm. The clips of the top cover hook under this panel edge. Each template has a lip that rests on the lid's top, a face along the lid's side, and a tooth 0.4 mm deep. The top face of the tooth lies 3.50 mm (T1) to 5.50 mm (T9) below the lip, in steps of 0.25 mm, as engraved, with T5 at the model's 4.50 mm.

With the laptop closed, hook the tooth under the panel edge and turn the template until the lip lies on the lid's top. Start with T1 and go up: the first template whose lip lies flat, with its face against the side, gives the depth of the panel edge. Hold that template against the lamp and note the light above its tooth: none, a thin line, or a clear gap. Try the templates at the middle of the front and at the middle of each side.

### Clip samples S1–S18

Each sample is a 40 mm section of the top cover's edge: the 1.0 mm plate on the lid's back, the wall 0.4 mm outside the lid's side, and a clip under the panel edge. Each template has a pair of samples, with the clip's top face 0.10 mm deeper than the template's tooth, and a reach under the panel edge of 0.25 mm (S1–S9) or 0.40 mm (S10–S18). On the model, S5 and S14 leave a gap of 0.10 mm between the panel edge and the clip.

| template | panel edge below the lid's top (mm) | top of the clip below the lid's top (mm) | clip reaching 0.25 mm | clip reaching 0.40 mm |
|---|---|---|---|---|
| T1 | 3.50 | 3.60 | S1 | S10 |
| T2 | 3.75 | 3.85 | S2 | S11 |
| T3 | 4.00 | 4.10 | S3 | S12 |
| T4 | 4.25 | 4.35 | S4 | S13 |
| T5 | 4.50 | 4.60 | S5 | S14 |
| T6 | 4.75 | 4.85 | S6 | S15 |
| T7 | 5.00 | 5.10 | S7 | S16 |
| T8 | 5.25 | 5.35 | S8 | S17 |
| T9 | 5.50 | 5.60 | S9 | S18 |

After the templates, try four samples. Start with the pair of the template that seated first, then try the pair one row up the table, with clips 0.25 mm higher. After T5, for instance, try S5 and S14, then S4 and S13, and after T1 only S1 and S10. Open the lid, and press a sample onto the middle of the lid's left side, plate on the lid's back, until the clip snaps under the panel edge. Note whether the sample snaps on, and its play on the lid: none, slight, or loose. Close the lid, and note whether the lid closes fully, with no gap beside the sample. Repeat on the front edge, 8 cm from the left corner. The best sample holds without play and lets the lid close.

<img src="snapshot/closeup_kit_in_use.png" width="760">

*Three gauges on the left side of the closed laptop model: the slot gauge C on the edge, the profile template T5 with its tooth under the panel edge of the lid, and the feet wedge under the side.*

### Corner pieces TOP and BOTTOM

TOP is the rear-left corner of the top cover, about 70 mm square, with the clip of S5 along the left side and a stop 2.5 mm deep round the rear corner. BOTTOM is the rear-left corner of the bottom cover, with a floor 0.15 mm below the underside, a side wall leaning in to grip the base's side by 0.35 mm, and openings round the rear foot and the ports within its length. The names are engraved on the outer faces.

With the laptop closed on its feet, press TOP onto the lid's rear-left corner until the clip snaps on, and press BOTTOM onto the base's rear-left corner from below until the wall grips the side. Open the lid slowly to 180° and close the lid again, watching the corner from the left. Note any contact between the two pieces, or between a piece and the table, with the angle where the contact starts, whether each piece stays on, and whether the rear of the base lifts at 180° as without the pieces. Then plug a cable into the HDMI port, and note whether the plug goes in fully.

<img src="snapshot/closeup_kit_corners.png" width="760">

*The corner pieces on the rear-left corner of the closed laptop model: TOP on the lid, with its rear stop following the lid's rear edge, and BOTTOM on the base, with its wall up the left side and an opening round the HDMI port.*

## Readings to send back

Copy this list into a message, fill in the blanks, and attach the photos of the seven windows and of every gauge reading.

```
paper: thickness of 100 sheets           mm

lid ring, strips at stations
  1-10   __ __ __ __ __ __ __ __ __ __
 11-20   __ __ __ __ __ __ __ __ __ __
 21-30   __ __ __ __ __ __ __ __ __ __
 31-40   __ __ __ __ __ __ __ __ __ __

base frame, strips at stations
  1-10   __ __ __ __ __ __ __ __ __ __
 11-20   __ __ __ __ __ __ __ __ __ __
 21-30   __ __ __ __ __ __ __ __ __ __
 31-36   __ __ __ __ __ __

feet A B C D: side touching the hole, rubber past the floor (yes/no)
grip tabs: left __  right __  frame stays on: __

gauge C: front, 8 cm from the left corner __  from the right corner __
         left side, 5/10/15 cm from the front __ __ __
         right side, 5/10/15 cm from the front __ __ __
gauge L: front __ __  left side __  right side __
gauge B: front __ __  left side __  right side __
wedge:   left side, front __  rear __    right side, front __  rear __

leaves, corners: lid FL __ FR __ RL __ RR __   base FL __ FR __ RL __ RR __
leaves, edges (front, left side): lid back __ __  base top __ __  base bottom __ __
templates, first that seats and the light above its tooth:
         front __  left side __  right side __
clip samples, on the left side and on the front: snaps on, play, lid closes
  S__   left __ __ __   front __ __ __
  S__   left __ __ __   front __ __ __
  S__   left __ __ __   front __ __ __
  S__   left __ __ __   front __ __ __
corner pieces: contact and its angle, pieces stay on, base lifts at 180°, HDMI plug
```

## What happens next

The readings replace the photo values in `measurements.json`, with the status `fitted`, and the model of the laptop is rebuilt as version 2, with a figure comparing the two versions. `vivobook_covers.py --stage final` then builds the two covers on the fitted model, with the clip of the best sample and the grip tested by the tabs and by BOTTOM, for the second print order.
