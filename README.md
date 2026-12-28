# Meshflight

[Download Meshflight 0.2.0](https://github.com/Rageop/meshflight/releases/download/v0.2.0/meshflight-0.2.0.zip) · [Export demo](EXPORTS.md) · [Report a problem](https://github.com/Rageop/meshflight/issues/new)

Check a Blender scene before exporting a game asset. Click a flagged object to select it. Checks run locally and leave geometry, materials and files untouched.

## Try it

1. In Blender Preferences, choose Add-ons → menu → Install from Disk. Select **meshflight-0.2.0.zip** without extracting it and enable Meshflight.
2. In Object Mode press N in the 3D Viewport, open Meshflight and choose all visible meshes or selected meshes only. Set the triangle budget and click **Check Meshes**.
3. Try a budget of 10 on the default cube. Its six quads count as 12 triangles. Set the budget to 12 and check again to clear the warning. Add a Simple subdivision modifier at viewport level 1. Run again to see 12 base triangles, 48 evaluated and 36 over budget.

## What gets flagged

| Flag | What to inspect |
| --- | --- |
| Missing file or empty image node | Reconnect external textures or remove unused nodes. |
| No UV map | Check whether the target shader needs UV coordinates. |
| Mirrored transform | Inspect winding and normals in the target engine. |
| Missing armature target | Check the object field on the Armature modifier. |
| No faces or empty material slot | Check whether the object or slot belongs in the export. |

The budget uses evaluated triangles for visible mesh objects in the active view layer. Linked objects count separately. Each changed mesh shows its before and after counts. Export settings, render levels and generated instances can produce different totals. Texture checks cover regular external files, including nested node groups and unused nodes. Packed images, UDIM tiles and sequences are skipped. Run again after changes or switching scenes. Selection needs a visible, selectable object in Object Mode.

## Build and test

Tested on Windows with Blender 5.2.2. From the repository root with Blender on PATH, run

    blender -b --factory-startup --python-exit-code 1 -P test.py
    blender -b --factory-startup --command extension build --source-dir addon

## Contribute

To report a false positive, include your Blender version, reproduction steps using a default scene, the expected result and the actual flag. Please omit private assets. For a new check, add a failing example and a clean example to test.py and run both commands above. Useful next steps include a test for packed textures and support for instances.

GPL-3.0-or-later. See LICENSE.
