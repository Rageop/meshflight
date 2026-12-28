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
cube.data.uv_layers.clear() if hasattr(cube.data.uv_layers, "clear") else cube.data.uv_layers.remove(cube.data.uv_layers.active)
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
