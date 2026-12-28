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


def triangles(mesh):
    return len(mesh.loop_triangles)


def scan(scene, limit, objects=None):
    total = 0
    rows = []
    for obj in sorted(scene.objects if objects is None else objects, key=lambda item: item.name):
        if obj.type != "MESH":
            continue
        mesh = obj.data
        count = triangles(mesh)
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


def budget_report(context, limit, selected):
    source = context.selected_objects if selected else context.view_layer.objects
    meshes = [obj for obj in source if obj.type == "MESH" and obj.visible_get()]
    if not meshes:
        return "No visible meshes in scope", []
    base, rows = scan(context.scene, limit, meshes)
    if base > limit:
        rows.pop()  # Replace the base warning with the evaluated budget below.
    graph = context.evaluated_depsgraph_get()
    evaluated = 0
    changes = []
    for obj in meshes:
        evaluated_obj = obj.evaluated_get(graph)
        after = triangles(evaluated_obj.data)
        before = triangles(obj.data)
        evaluated += after
        if after != before:
            changes.append((after - before, obj.name, before, after))
    if evaluated > limit:
        rows.insert(0, ("", f"Over budget by {evaluated-limit:,} triangles"))
    for delta, name, before, after in sorted(changes, reverse=True):
        rows.append((name, f"{before:,} to {after:,} ({delta:+,})"))
    return f"Base {base:,} | Evaluated {evaluated:,}", rows


class MF_OT_scan(bpy.types.Operator):
    bl_idname = "meshflight.scan"
    bl_label = "Check Meshes"

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT"

    def execute(self, context):
        wm = context.window_manager
        summary, rows = budget_report(context, wm.mf_limit, wm.mf_selected)
        wm.mf_rows.clear()
        for name, issue in rows:
            row = wm.mf_rows.add()
            row.target = name
            row.issue = issue
        wm.mf_summary = summary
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
        layout.prop(wm, "mf_selected")
        layout.prop(wm, "mf_limit")
        layout.operator("meshflight.scan", icon="VIEWZOOM")
        layout.label(text=wm.mf_summary)
        for row in wm.mf_rows:
            box = layout.box()
            if row.target:
                box.operator("meshflight.select", text=row.target, icon="MESH_DATA").target = row.target
            box.label(text=row.issue, icon="INFO" if row.issue[:1].isdigit() else "ERROR")


classes = (MF_Row, MF_OT_scan, MF_OT_select, MF_PT_panel)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    wm = bpy.types.WindowManager
    wm.mf_rows = bpy.props.CollectionProperty(type=MF_Row)
    wm.mf_summary = bpy.props.StringProperty(default="Run a check after each change")
    wm.mf_selected = bpy.props.BoolProperty(name="Selected meshes only", default=False)
    wm.mf_limit = bpy.props.IntProperty(name="Triangle budget", default=100000, min=1)


def unregister():
    wm = bpy.types.WindowManager
    del wm.mf_selected, wm.mf_limit, wm.mf_summary, wm.mf_rows
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
