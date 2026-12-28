# SPDX-License-Identifier: GPL-3.0-or-later
"""Run with blender -b --factory-startup --python-exit-code 1 -P export_demo.py"""
import json
import struct
import sys
import tempfile
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import addon


def measure(cube, path):
    base, flags = addon.scan(bpy.context.scene, 12)
    assert base == 12 and not flags, (base, flags)
    result = bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True,
        export_apply=True, export_normals=True, export_texcoords=True,
    )
    assert result == {"FINISHED"}
    with path.open("rb") as stream:
        magic, version, size, length, kind = struct.unpack("<4sIII4s", stream.read(20))
        assert (magic, version, size, kind) == (b"glTF", 2, path.stat().st_size, b"JSON")
        gltf = json.loads(stream.read(length))
    prim, = gltf["meshes"][0]["primitives"]
    assert prim.get("mode", 4) == 4
    positions = gltf["accessors"][prim["attributes"]["POSITION"]]["count"]
    indices = gltf["accessors"][prim["indices"]]["count"]
    assert indices % 3 == 0
    print(f"{path.stem}: mesh vertices={len(cube.data.vertices)}, "
          f"base triangles={base}, GLB positions={positions}, "
          f"GLB indices={indices}, GLB triangles={indices // 3}")
    return positions, indices // 3


def main():
    scene = bpy.context.scene
    if bpy.data.filepath or len(scene.objects) != 3 or "Cube" not in scene.objects:
        raise RuntimeError("Run from a fresh factory startup in background mode.")
    cube = scene.objects["Cube"]
    assert bpy.context.selected_objects == [cube]
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        positions, triangles = measure(cube, root / "cube.glb")
        assert positions > len(cube.data.vertices) and triangles == 12
        modifier = cube.modifiers.new("Simple subdivision", "SUBSURF")
        try:
            modifier.subdivision_type = "SIMPLE"
            modifier.levels = modifier.render_levels = 1
            _, triangles = measure(cube, root / "subdivided.glb")
            assert triangles == 48
        finally:
            cube.modifiers.remove(modifier)


if __name__ == "__main__":
    main()
