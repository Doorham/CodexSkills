"""Blender 3.6 project entry for delivering facial shape geometry and weights."""
import argparse
import os
from pathlib import Path
import shutil
import sys
import tempfile

import bpy
import numpy as np


def coords(points):
    values = np.empty((len(points), 3), dtype=np.float32)
    points.foreach_get("co", values.ravel())
    return values


def mesh_object(name):
    obj = bpy.context.scene.objects.get(name)
    if not obj or obj.type != "MESH" or not obj.data.shape_keys:
        raise ValueError(f"找不到带形态键的网格 {name!r}")
    return obj


def export_model(path, args):
    scene = bpy.context.scene
    rig = scene.objects[args.export_rig]
    if rig.type != "ARMATURE" or not hasattr(scene, "arp_engine_type"):
        raise ValueError("需要启用 Auto-Rig Pro 的 Blender 配置和角色控制骨架")
    if args.mesh not in args.include:
        raise ValueError("导出选择须包含要验脸的网格")
    meshes = [scene.objects[name] for name in args.include]
    for obj in meshes:
        if obj.type != "MESH" or not any(m.type == "ARMATURE" and m.object == rig for m in obj.modifiers):
            raise ValueError(f"{obj.name} 与选定的控制骨架不匹配")
    ref = rig.data.bones.get("root_ref.x")
    if ref is not None and "spine_count" not in ref and "rig_spine_count" in rig:
        ref["spine_count"] = rig["rig_spine_count"]
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    for obj in [rig, *meshes]:
        obj.hide_set(False)
        obj.select_set(True)
    bpy.context.view_layer.objects.active = rig
    if set(bpy.context.selected_objects) != set([rig, *meshes]):
        raise ValueError("实际选择与指定的角色网格及骨架不符")
    settings = {
        "arp_export_format_copy": "FBX", "arp_engine_type": "UNREAL", "arp_export_rig_type": "UNIVERSAL",
        "arp_ge_sel_only": True, "arp_ge_sel_bones_only": False, "arp_export_twist": True,
        "arp_twist_fac": 1.0, "arp_ge_master_traj": False, "arp_export_noparent": False,
        "arp_export_renaming": False, "arp_export_rig_name": "root", "arp_units_x100": True,
        "arp_ue_root_motion": False, "arp_bake_anim": False, "arp_global_scale": 1.0,
        "arp_mesh_smooth_type": "FACE", "arp_use_tspace": False, "arp_apply_mods": True,
        "arp_apply_subsurf": False, "arp_export_triangulate": False, "arp_fix_fbx_rot": False,
        "arp_fix_fbx_matrix": True, "arp_init_fbx_rot": False, "arp_bone_axis_primary_export": "Y",
        "arp_bone_axis_secondary_export": "X", "arp_export_tex": True, "arp_ge_add_dummy_mesh": False,
        "arp_custom_export_script": "",
    }
    for name, value in settings.items():
        setattr(scene, name, value)
    result = bpy.ops.arp.arp_export_fbx_panel("EXEC_DEFAULT", filepath=str(path))
    if "FINISHED" not in result or not path.is_file():
        raise RuntimeError("ARP 未生成角色 FBX")


def measured_shapes(obj, names):
    keys = obj.data.shape_keys
    keys.animation_data_clear()
    obj.show_only_shape_key = False
    for key in list(keys.key_blocks)[1:]:
        key.value = 0

    def evaluated_vertices():
        bpy.context.view_layer.update()
        mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        return coords(mesh.vertices)

    neutral = evaluated_vertices()
    epsilon = max(float(np.max(np.ptp(neutral, axis=0))) * 1e-7, 1e-9)
    moved = {}
    for name in names:
        key = keys.key_blocks[name]
        key.value = 1
        offsets = np.linalg.norm(evaluated_vertices() - neutral, axis=1)
        if not np.isfinite(offsets).all():
            raise ValueError(f"{name} 顶点位移非有限数")
        moved[name] = int(np.count_nonzero(offsets > epsilon))
        key.value = 0
    print("FACE_VERTICES", moved, flush=True)
    empty = [name for name, count in moved.items() if count == 0]
    if empty:
        raise ValueError(f"回读后从 0 推到 1，以下 {len(empty)} 项没有顶点移动：{empty}")


def weights(scene, blocks, names, first, last):
    values = []
    for frame in range(first, last + 1):
        scene.frame_set(frame)
        values.append([blocks[name].value for name in names])
    return np.asarray(values, dtype=float)


def check_weights(obj, names, expected, first):
    scene = bpy.context.scene
    keys = obj.data.shape_keys
    actual = weights(scene, keys.key_blocks, names, first, first + len(expected) - 1)
    delta = np.max(np.abs(actual - expected), axis=0)
    varying = np.ptp(expected, axis=0) > 1e-5
    if not np.isfinite(delta).all():
        raise ValueError("工程或回读文件的形态权重有非有限数")
    if not np.any(varying) and np.max(np.abs(expected)) < 1e-5:
        raise ValueError("源帧段的指定权重全为零，请核对实际表情驱动和范围")
    action = keys.animation_data.action if keys.animation_data else None
    for i, name in enumerate(names):
        if varying[i] and (not action or not action.fcurves.find(keys.key_blocks[name].path_from_id("value"))):
            raise ValueError(f"{name} 缺少本镜需要的动画曲线")
    wrong = {name: round(float(err), 6) for name, err in zip(names, delta) if err > 1e-3}
    if wrong:
        raise ValueError(f"回读权重与源帧段不符：{wrong}")
    print("FACE_WEIGHTS", len(actual), "frames", [n for n, changes in zip(names, varying) if changes],
          "max_error", float(delta.max()), flush=True)


def publish(checked, destination):
    if destination.suffix.lower() != ".fbx" or destination.exists():
        raise ValueError(f"请指定尚未占用的新版 FBX 路径：{destination}")
    with tempfile.TemporaryDirectory(dir=destination.parent) as folder:
        pending = Path(folder) / destination.name
        shutil.copyfile(checked, pending)
        if os.name == "nt":
            os.rename(pending, destination)
        else:
            os.link(pending, destination)
    print("DELIVERED", destination, flush=True)


def run(args, work):
    if not bpy.app.background:
        raise ValueError('请用独立 Blender 后台进程回读，避免替换正在工作的场景')
    check_model = args.mode in ("model", "both")
    check_animation = args.mode in ("animation", "both")
    bpy.ops.wm.open_mainfile(filepath=str(args.source.resolve()), use_scripts=False)
    scene = bpy.context.scene
    source = mesh_object(args.mesh)
    keys = source.data.shape_keys
    if not keys.use_relative:
        raise ValueError("此入口支持相对形态键")
    names = args.keys or [k.name for k in list(keys.key_blocks)[1:]]
    if not names or any(k not in keys.key_blocks or k == keys.reference_key.name for k in names):
        raise ValueError(f"源网格没有要求的表情目标：{names}")
    if check_model:
        for name in names:
            key = keys.key_blocks[name]
            offsets = coords(key.data) - coords(key.relative_key.data)
            if not np.isfinite(offsets).all() or not np.any(offsets):
                raise ValueError(f"源网格 {source.name} 的 {name} 相对 {key.relative_key.name} 没有有效位移")
    fps, fps_base = scene.render.fps, scene.render.fps_base
    expected = None
    if check_animation:
        if not args.frames or args.frames[0] > args.frames[1]:
            raise ValueError("请传入本镜源工程的起止帧 --frames")
        expected = weights(scene, keys.key_blocks, names, *args.frames)
    if args.export_rig:
        if args.mode != "model" or args.fbx or not args.include or not args.publish:
            raise ValueError("直接导模型请用 model、--export-rig、--include 和 --publish，省略 --fbx")
        path = work / args.publish.name
        export_model(path, args)
    else:
        if not args.fbx or not args.fbx.is_file():
            raise ValueError("请指定已导出的 --fbx")
        path = args.fbx.resolve()
        if args.publish:
            # Check exactly the bytes that the delivery step will copy.
            snapshot = work / path.name
            shutil.copyfile(path, snapshot)
            path = snapshot
    # Isolate the imported result from the source scene, rig drivers and source Actions.
    empty_path = work / "readback.blend"
    bpy.data.libraries.write(str(empty_path), {bpy.data.scenes.new("FBX readback")})
    bpy.ops.wm.open_mainfile(filepath=str(empty_path), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    scene.render.fps, scene.render.fps_base = fps, fps_base
    bpy.ops.import_scene.fbx(filepath=str(path), anim_offset=0, use_anim=check_animation)
    face = mesh_object(args.fbx_mesh or args.mesh)
    missing = [n for n in names if n not in face.data.shape_keys.key_blocks]
    if missing:
        raise ValueError(f"回读网格缺少 {len(missing)} 项：{missing}")
    if check_animation:
        check_weights(face, names, expected, args.fbx_first)
    if check_model:
        measured_shapes(face, names)
    print("FACE_OK", args.mode, face.name, len(names), flush=True)
    if args.publish:
        publish(path, args.publish.resolve())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["model", "animation", "both"])
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--mesh", required=True, help="正式表情网格对象名")
    parser.add_argument("--fbx-mesh", help="如导出改名，填回读对象名")
    parser.add_argument("--keys", nargs="+", help="合同指定的形态键，默认检查该网格全部非 Basis 键")
    parser.add_argument("--frames", type=int, nargs=2, metavar=("FIRST", "LAST"))
    parser.add_argument("--fbx-first", type=int, default=0)
    parser.add_argument("--fbx", type=Path, help="待核验的已导出 FBX")
    parser.add_argument("--export-rig", help="直接用 ARP 导模型时的控制骨架名")
    parser.add_argument("--include", nargs="+", help="直接导模型时的全部正式网格")
    parser.add_argument("--publish", type=Path, help="通过后才写入的新版 FBX 路径")
    opts = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    with tempfile.TemporaryDirectory() as work:
        run(opts, Path(work))

