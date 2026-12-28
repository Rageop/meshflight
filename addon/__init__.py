# SPDX-License-Identifier: GPL-3.0-or-later
import os
import bpy


def images(tree, seen):
    if not tree or tree in seen:
        return
    seen.add(tree)
    for node in tree.nodes:
        if node.type == "GROUP":
            yield from images(node.node_tree, seen)
        elif node.type == "TEX_IMAGE":
            yield node.image


def scan(scene, limit):
    total = 0
    rows = []
    for obj in sorted(scene.objects, key=lambda item: item.name):
        if obj.type != "MESH":
            continue
        mesh = obj.data
        count = sum(len(face.vertices) - 2 for face in mesh.polygons)
        total += count
        issues = []
        if not count:
            issues.append("No faces")
        if count and not mesh.uv_layers:
            issues.append("No UV map")
        if obj.matrix_world.to_3x3().determinant() < 0:
            issues.append("Mirrored transform")
        if any(m.type == "ARMATURE" and not m.object for m in obj.modifiers):
            issues.append("Missing armature target")
        seen = set()
        for slot in obj.material_slots:
            if not slot.material:
                issues.append("Empty material slot")
                continue
            for image in images(slot.material.node_tree, seen):
                if image is None:
                    issues.append("Empty image node")
                elif image.source == "FILE" and not image.packed_file:
                    path = bpy.path.abspath(image.filepath, library=image.library)
                    if not os.path.isfile(path):
                        issues.append("Missing file · " + image.name)
        rows.extend((obj.name, issue) for issue in dict.fromkeys(issues))
    if total > limit:
        rows.append(("", f"Over budget by {total-limit:,} triangles"))
    return total, rows


class MF_OT_scan(bpy.types.Operator):
    bl_idname = "meshflight.scan"
    bl_label = "Check Scene"

    def execute(self, context):
        wm = context.window_manager
        total, rows = scan(context.scene, wm.mf_limit)
        wm.mf_rows.clear()
        for name, issue in rows:
            row = wm.mf_rows.add()
            row.target = name
            row.issue = issue
        wm.mf_summary = f"{total:,} base triangles | {len(rows)} flags"
        return {"FINISHED"}


class MF_Row(bpy.types.PropertyGroup):
    target: bpy.props.StringProperty()
    issue: bpy.props.StringProperty()


class MF_OT_select(bpy.types.Operator):
    bl_idname = "meshflight.select"
    bl_label = "Select Flagged Mesh"
    target: bpy.props.StringProperty()

    def execute(self, context):
        obj = context.view_layer.objects.get(self.target)
        if not obj or not obj.visible_get() or obj.hide_select or context.mode != "OBJECT":
            self.report({"WARNING"}, "Use Object Mode and make the mesh selectable")
            return {"CANCELLED"}
        for other in context.selected_objects:
            other.select_set(False)
        obj.select_set(True)
        context.view_layer.objects.active = obj
        return {"FINISHED"}


class MF_PT_panel(bpy.types.Panel):
    bl_label = "Meshflight"
    bl_idname = "MF_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Meshflight"

    def draw(self, context):
        layout = self.layout
        wm = context.window_manager
        layout.prop(wm, "mf_limit")
        layout.operator("meshflight.scan", icon="VIEWZOOM")
        layout.label(text=wm.mf_summary)
        for row in wm.mf_rows:
            box = layout.box()
            if row.target:
                box.operator("meshflight.select", text=row.target, icon="MESH_DATA").target = row.target
            box.label(text=row.issue, icon="ERROR")


classes = (MF_Row, MF_OT_scan, MF_OT_select, MF_PT_panel)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    wm = bpy.types.WindowManager
    wm.mf_rows = bpy.props.CollectionProperty(type=MF_Row)
    wm.mf_summary = bpy.props.StringProperty(default="Run a check after each change")
    wm.mf_limit = bpy.props.IntProperty(name="Triangle budget", default=100000, min=1)


def unregister():
    wm = bpy.types.WindowManager
    del wm.mf_limit, wm.mf_summary, wm.mf_rows
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
