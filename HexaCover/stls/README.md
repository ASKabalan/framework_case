# HexaCover STL files

`framework13pro_case.py` writes the print-ready STL files here (millimetres, outer face on the bed). The hex plate comes from the original MakerWorld model, which is under the MakerWorld Exclusive License, so these files stay out of the public repository. Put the original 3MF in the repository's `input/` folder and run

```sh
blender --background --factory-startup --python HexaCover/framework13pro_case.py -- --no-render
```

to regenerate all eight files in a few seconds. See [`../README.md`](../README.md) for the list of parts.
