# Meshflight

**[Download the Blender extension](https://github.com/Rageop/meshflight/releases/download/v0.1.0/meshflight-0.1.0.zip)** · [Release notes](https://github.com/Rageop/meshflight/releases/tag/v0.1.0) · [Report an issue](https://github.com/Rageop/meshflight/issues/new)

Keep the downloaded ZIP intact. The green Code button downloads the entire repository, which Blender cannot install directly.

Check a Blender scene before exporting a game asset. Click a flagged object to select it. Checks run locally and leave geometry, materials and files untouched.

## Try it

1. In Blender Preferences, choose Add-ons → menu → Install from Disk. Select **meshflight-0.1.0.zip** and enable Meshflight.
2. In the 3D Viewport press N, open Meshflight, set the triangle budget and click Check Scene.
3. Try a budget of 10 on the default cube. Its six quads count as 12 triangles. Set the budget to 12 and check again to clear the warning.

## What gets flagged

| Flag | What to inspect |
| --- | --- |
| Missing file or empty image node | Reconnect external textures or remove unused nodes. |
| No UV map | Check whether the target shader needs UV coordinates. |
| Mirrored transform | Inspect winding and normals in the target engine. |
| Missing armature target | Check the object field on the Armature modifier. |
| No faces or empty material slot | Check whether the object or slot belongs in the export. |

The count covers every mesh object in the active scene, including hidden objects and linked duplicates. It excludes modifier results and generated instances. Texture checks cover regular external files, including nested node groups and unused nodes. Packed images, UDIM tiles and sequences are skipped. Run again after changes or switching scenes. Selection needs a visible, selectable object in Object Mode.

## Build and test

Tested on Windows with Blender 5.2.2. From the repository root with Blender on PATH, run

    blender -b --factory-startup --python-exit-code 1 -P test.py
    blender -b --factory-startup --command extension build --source-dir addon

## Contribute

To report a false positive, include your Blender version, reproduction steps using a default scene, the expected result and the actual flag. Please omit private assets. For a new check, add a failing example and a clean example to test.py and run both commands above. Useful next steps include a selected-only scan and a test for packed textures.

GPL-3.0-or-later. See LICENSE.
