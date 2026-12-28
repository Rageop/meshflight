# Why does my exported mesh have more vertices?

A cube has eight corners. Each corner touches three faces with different normals. An indexed glTF primitive uses one index for all vertex attributes, so a corner can need several entries when its normals or UVs differ across faces. Counting position entries tells you how many vertex records the file stores. Counting distinct coordinates answers a different question.

## Reproduce the results

From the repository root, with Blender on PATH and the bundled glTF exporter available, run

    blender -b --factory-startup --python-exit-code 1 -P export_demo.py

The script checks the factory cube twice, exports temporary GLB files and reads the accessor counts back from disk. It removes the temporary files on exit. No downloaded model is needed.

Measured with Blender 5.2.2 on Windows, exporting normals and UVs with modifiers applied

| Cube | Blender mesh vertices | Meshflight base triangles | GLB position entries | GLB indices | GLB triangles |
| --- | ---: | ---: | ---: | ---: | ---: |
| Default | 8 | 12 | 24 | 36 | 12 |
| Simple subdivision, level 1 | 8 | 12 | 54 | 144 | 48 |

The first export has more vertex records but the same triangle count. For this indexed triangle list, 36 indices form 12 triangles. The second export applies a modifier that splits each quad into four quads. The six original faces become 24 quads, then 48 triangles.

## Which count should I use?

- Budgeting an editable base mesh? Meshflight shows the base count alongside evaluated geometry.
- Budgeting an exported asset? Inspect the result with your actual modifier and export settings. With matching viewport settings, Meshflight 0.2.0 flags the second example as 36 triangles over a budget of 12.
- Investigating frame time? Profile the scene in your engine. These file counts cannot tell you how many instances or render passes ran.

The test uses a single indexed triangle primitive. Other exporters and settings may split attributes differently. See the [glTF mesh specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#meshes).
