# SPDX-License-Identifier: GPL-3.0-or-later
import sys
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import addon

addon.register()
scene = bpy.context.scene
cube = scene.objects["Cube"]
assert addon.scan(scene, 12) == (12, [])
wm = bpy.context.window_manager
wm.mf_limit = 12
sub = cube.modifiers.new("Subdivision", "SUBSURF")
sub.subdivision_type = "SIMPLE"
sub.levels = 1
bpy.context.view_layer.update()
assert bpy.ops.meshflight.scan() == {"FINISHED"}
assert wm.mf_summary == "Base 12 | Evaluated 48"
assert wm.mf_rows[0].issue == "Over budget by 36 triangles"
assert wm.mf_rows[1].target == "Cube"
other = bpy.data.objects.new("Linked", cube.data)
scene.collection.objects.link(other)
bpy.context.view_layer.update()
assert addon.budget_report(bpy.context, 60, False)[0] == "Base 24 | Evaluated 60"
assert addon.budget_report(bpy.context, 48, True)[0] == "Base 12 | Evaluated 48"
other.hide_set(True)
assert addon.budget_report(bpy.context, 48, False)[0] == "Base 12 | Evaluated 48"
cube.select_set(False)
assert addon.budget_report(bpy.context, 48, True) == ("No visible meshes in scope", [])
cube.select_set(True)
bpy.data.objects.remove(other, do_unlink=True)
cube.modifiers.remove(sub)
bpy.context.view_layer.update()
cube.data.uv_layers.remove(cube.data.uv_layers.active)
cube.scale.x = -1
cube.modifiers.new("Rig", "ARMATURE")
mat = bpy.data.materials.new("Test")
mat.use_nodes = True
cube.data.materials.append(mat)
node = mat.node_tree.nodes.new("ShaderNodeTexImage")
bpy.context.view_layer.update()
assert ("Cube", "Empty image node") in addon.scan(scene, 12)[1]
pic = bpy.data.images.new("Missing", 4, 4)
pic.source = "FILE"
pic.filepath = "//does-not-exist-1234.png"
node.image = pic
wm = bpy.context.window_manager
wm.mf_limit = 10
assert bpy.ops.meshflight.scan() == {"FINISHED"}
assert {r.issue for r in wm.mf_rows} == {
    "No UV map", "Mirrored transform", "Missing armature target",
    "Missing file · Missing", "Over budget by 2 triangles"}
assert bpy.ops.meshflight.select(target="Cube") == {"FINISHED"}
assert bpy.context.active_object == cube
bpy.ops.meshflight.scan()
assert len(wm.mf_rows) == 5
addon.unregister()
print("Meshflight tests passed")
