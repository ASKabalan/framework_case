# ASUS Vivobook S 15 covers (in progress)

A one-piece top cover for the display lid and a one-piece bottom cover for the base of the ASUS Vivobook S 15 OLED (S5506WA), printed in PETG with a matte face and designed like [FullCover](../FullCover/README.md). ASUS publishes no CAD for this laptop, so the covers are built from measurements of a real one, in four steps.

1. **Photos.** [MEASURING.md](MEASURING.md) lists the photos and answers needed. [`measuring_figure.py`](measuring_figure.py) draws its figure, and the sheets in [`measuring/`](measuring) show every shot on a stand-in laptop of the published size, rendered in Blender by [`measuring_shots.py`](measuring_shots.py) and laid out by [`measuring_sheets.py`](measuring_sheets.py). The renders go to a temporary folder, which `measuring_sheets.py` reads by default.
2. **Measurements.** [`read_photos.py`](read_photos.py) refines the points of [`photo_points.json`](photo_points.json) to sub-pixel edges and writes [`measurements.json`](measurements.json), each value with its sd, its evidence, and its status. The photos stay out of this public repository.
3. **Model of the laptop.** [`vivobook_model.py`](vivobook_model.py) builds the lid and the base as solids from the measurements, and writes `stls/vivobook_lid.stl`, `vivobook_base.stl`, and `vivobook_closed.stl`, the reference file [`vivobook_reference.json`](vivobook_reference.json), and the renders `snapshot/closeup_model_*.png`.
4. **Measuring kit.** [MEASURING_KIT.md](MEASURING_KIT.md) describes the first print order: a lid ring, a base frame, and a plate of 31 gauges, built on the model by [`vivobook_covers.py`](vivobook_covers.py). The script writes `stls/kit_lid_ring.stl`, `kit_base_frame.stl`, and `kit_gauge_plate.stl`, the renders `snapshot/closeup_kit_*.png`, and [`kit_report.json`](kit_report.json) with every station, graduation, and check.

```
python3 VivobookS15/measuring_figure.py
blender --background --factory-startup --python VivobookS15/measuring_shots.py
python3 VivobookS15/measuring_sheets.py
python3 VivobookS15/read_photos.py --photos DIR
blender --background --factory-startup --python VivobookS15/vivobook_model.py
blender --background --factory-startup --python VivobookS15/vivobook_covers.py -- --stage kit
```

The readings of the kit refine the model, and `vivobook_covers.py --stage final` will then build the covers for the second print order. The covers, like the ring and the frame of the kit, are about 357 mm wide, so each one needs a print bed larger than about 370 × 260 mm, brim included.
