# ASUS Vivobook S 15 covers (in progress)

A one-piece top cover for the display lid and a one-piece bottom cover for the base of the ASUS Vivobook S 15 OLED (S5506WA), printed in PETG with a matte face and designed like [FullCover](../FullCover/README.md). ASUS publishes no CAD for this laptop, so the covers are built from measurements of a real one. [MEASURING.md](MEASURING.md) lists the photos and answers needed. [`measuring_figure.py`](measuring_figure.py) draws its figure, and the sheets in [`measuring/`](measuring) show every shot on a stand-in laptop of the published size, rendered in Blender by [`measuring_shots.py`](measuring_shots.py) and laid out by [`measuring_sheets.py`](measuring_sheets.py):

```
python3 VivobookS15/measuring_figure.py
blender --background --factory-startup --python VivobookS15/measuring_shots.py
python3 VivobookS15/measuring_sheets.py
```

The renders go to a temporary folder, which `measuring_sheets.py` reads by default.

The scripts, the STL files, and the fit checks follow once the measurements are in. The covers are about 357 mm wide, so each one needs a print bed larger than about 370 × 260 mm, brim included.
