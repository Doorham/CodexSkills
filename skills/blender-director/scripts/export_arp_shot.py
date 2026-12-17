"""One Blender process for a repeat Endfield character shot using its last delivered FBX."""
from pathlib import Path
import argparse
import sys
import tempfile
import time
import bpy
import numpy as np
from io_scene_fbx import parse_fbx
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from check_fbx_face import measured_shapes, publish


def layout(path):
    tree, _ = parse_fbx.parse(str(path))
    sections = {entry.id: entry for entry in tree.elems}
    models = {e.props[0]: (e.props[1].split(bytes((0, 1)))[0].decode(), e.props[2])
              for e in sections[b'Objects'].elems if e.id == b'Model'}
    parents = {models[c.props[1]]: models.get(c.props[2]) for c in sections[b'Connections'].elems
               if c.props[0] == b'OO' and c.props[1] in models and (not c.props[2] or c.props[2] in models)}
    metadata = [tree]
    while metadata:
        item = metadata.pop()
        if any(isinstance(value, bytes) and len(value) < 8192 and b'aigc' in value.lower() for value in item.props):
            raise ValueError('FBX contains an AIGC metadata field')
        metadata.extend(item.elems)
    return parents


def iris_groups(obj, materials):
    groups = []
    for mat in materials:
        slot = obj.material_slots.find(mat)
        if slot < 0:
            raise ValueError(f'{obj.name}: missing iris material {mat}')
        ids = sorted({i for poly in obj.data.polygons if poly.material_index == slot for i in poly.vertices})
        if not ids:
            raise ValueError(f'{obj.name}: no iris geometry for {mat}')
        if len(materials) == 1:
            xs = [obj.data.vertices[i].co.x for i in ids]
            mid = (max(xs) + min(xs)) / 2
            groups.extend([[i for i,x in zip(ids,xs) if x < mid], [i for i,x in zip(ids,xs) if x >= mid]])
        else:
            groups.append(ids)
    return groups


def iris_centers(obj, groups):
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    points = np.empty((len(ev.data.vertices),3), dtype=np.float32)
    ev.data.vertices.foreach_get('co', points.ravel())
    return np.array([list(points[g].mean(axis=0))+[1.0] for g in groups]).T


def set_preset(s):
    s.arp_export_format_copy='FBX'
    s.arp_engine_type='UNREAL'
    s.arp_export_rig_type='UNIVERSAL'
    s.arp_ge_sel_only=True;s.arp_ge_sel_bones_only=False
    s.arp_export_twist=True;s.arp_twist_fac=1.0
    s.arp_ge_master_traj=False;s.arp_export_noparent=False;s.arp_export_renaming=False
    s.arp_export_rig_name='root';s.arp_units_x100=True;s.arp_ue_root_motion=False
    s.arp_bake_anim=True;s.arp_bake_type='NLA';s.arp_frame_range_type='SCENE'
    s.arp_export_act_name='DEFAULT';s.arp_simplify_fac=0.01;s.arp_ge_bake_sample=1.0
    s.arp_ge_startend_keying=True;s.arp_global_scale=1.0;s.arp_mesh_smooth_type='FACE'
    s.arp_use_tspace=False;s.arp_apply_mods=True;s.arp_apply_subsurf=False;s.arp_export_triangulate=False
    s.arp_fix_fbx_rot=False;s.arp_fix_fbx_matrix=True;s.arp_init_fbx_rot=False
    s.arp_bone_axis_primary_export='Y';s.arp_bone_axis_secondary_export='X';s.arp_export_tex=True
    s.arp_ge_add_dummy_mesh=False;s.arp_custom_export_script=''


def run(args, work):
    if not bpy.app.background:
        raise ValueError('Run headless in a separate Blender process')
    if args.output.exists() or args.output.suffix.lower() != '.fbx' or not args.output.parent.is_dir():
        raise ValueError(f'Choose an available output FBX path: {args.output}')
    first,last=args.frames
    old_layout=layout(args.reference)
    bone_names=[name for name,kind in old_layout if kind==b'LimbNode']
    expected_meshes={name for name,kind in old_layout if kind==b'Mesh'}
    bpy.ops.wm.open_mainfile(filepath=str(args.source.resolve()))
    scene=bpy.context.scene
    if not scene.frame_start <= first <= last <= scene.frame_end:
        raise ValueError(f'源帧段 {first}–{last} 超出镜头范围 {scene.frame_start}–{scene.frame_end}')
    fps, fps_base = scene.render.fps, scene.render.fps_base
    if args.iris and not args.face:
        raise ValueError('--iris 需要同时指定 --face 面部网格')
    # Resolve the adapter before sampling a whole shot.
    from endfield_arp_channels import install
    rig=scene.objects[args.rig]
    for frame in range(scene.frame_start, first):
        scene.frame_set(frame)
    scene.frame_start,scene.frame_end=first,last
    scene.frame_set(first)
    if bpy.context.object and bpy.context.object.mode!='OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    meshes=[o for o in scene.objects if o.type=='MESH' and o.visible_get() and not o.hide_render and
            any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers)]
    if {o.name for o in meshes}!=expected_meshes:
        raise ValueError('Character mesh selection differs from the reference')
    ref=rig.data.bones.get('root_ref.x')
    if ref is not None and 'spine_count' not in ref:
        if 'rig_spine_count' not in rig:
            raise ValueError('绑定缺少已知的脊柱段数，请用与此绑定匹配的项目预设导出')
        ref['spine_count']=rig['rig_spine_count']
    shape_objs={o.name:o for o in meshes if o.data.shape_keys and len(o.data.shape_keys.key_blocks)>1}
    shape_names={n:list(o.data.shape_keys.key_blocks.keys())[1:] for n,o in shape_objs.items()}
    face=scene.objects[args.face] if args.face else None
    if face and face not in meshes:
        raise ValueError('Requested face is outside the character')
    groups=iris_groups(face,args.iris) if args.iris else []
    roles={n:(rig.pose.bones.get(n) or rig.pose.bones['c_'+n]) for n in bone_names}
    rest={n:b.bone.matrix_local.inverted_safe() for n,b in roles.items()}
    face_parts=('eye','lid.','brow','lip','jaw','cheek','nose','chin','forehead','temple','tongue','teeth')
    sampled=[n for n in roles if n.startswith(('c_ear','c_kilt','c_tail','c_hair')) or any(k in n.lower() for k in face_parts)]
    checks=[n for n in roles if n in ('head.x','neck.x','hand.l','hand.r','foot.l','foot.r','forearm_stretch.r','shoulder.r')
            or n.startswith(('c_tail','thumb','index','middle','ring','pinky')) or any(k in n.lower() for k in ('eye.','lid.','lip'))]
    probes=np.stack([np.array([[*roles[n].bone.head_local,1.],[*roles[n].bone.tail_local,1.]]).T for n in checks])
    origin=rig.matrix_world.copy()
    anchor=Matrix.Translation(origin.translation) @ origin.to_quaternion().to_matrix().to_4x4()
    anchor_inv=anchor.inverted()
    source_shapes={}; scales={}; poses={}; expected=[]; expected_iris=[]
    for frame in range(first,last+1):
        scene.frame_set(frame)
        scales[frame]=tuple(rig.scale)
        chosen=roles if max(abs(x-1.) for x in scales[frame])>1e-6 else sampled
        captured={n:roles[n].matrix @ rest[n] for n in chosen}
        poses[frame]=captured
        source_shapes[frame]={n:{k:o.data.shape_keys.key_blocks[k].value for k in shape_names[n]} for n,o in shape_objs.items()}
        matrices=np.stack([np.asarray(captured[n] if n in captured else roles[n].matrix @ rest[n]) for n in checks])
        expected.append(np.asarray(anchor_inv @ rig.matrix_world) @ matrices @ probes)
        if groups:
            expected_iris.append(np.asarray(anchor_inv @ face.matrix_world) @ iris_centers(face,groups))
    scene.frame_set(first)
    if origin.translation.length>1e-6 or origin.to_quaternion().angle>1e-5:
        top=[o for o in scene.objects if not o.parent and not o.library]
        stage=bpy.data.objects.new('Export_LocalSpace',None)
        scene.collection.objects.link(stage)
        for o in top:
            o.parent=stage
        stage.matrix_world=anchor_inv
        bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig,*meshes]:
        o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    set_preset(scene)
    install(meshes,source_shapes,first,poses,scales)
    staged=work/args.output.name
    result=bpy.ops.arp.arp_export_fbx_panel('EXEC_DEFAULT',filepath=str(staged))
    if 'FINISHED' not in result or layout(staged)!=old_layout:
        raise ValueError('ARP export or skeleton comparison failed')
    exported=time.perf_counter()
    empty=work/'readback.blend'
    bpy.data.libraries.write(str(empty),{bpy.data.scenes.new('FBX readback')})
    bpy.ops.wm.open_mainfile(filepath=str(empty),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    scene.render.fps, scene.render.fps_base = fps, fps_base
    bpy.ops.import_scene.fbx(filepath=str(staged),anim_offset=0,use_anim=True)
    arm,=[o for o in scene.objects if o.type=='ARMATURE']
    action = arm.animation_data.action if arm.animation_data else None
    if not action or tuple(action.frame_range) != (0, last-first):
        raise ValueError(f'回读帧段不符：预期 0–{last-first}，源帧率 {fps}/{fps_base}')
    scene.frame_set(0)
    bind=arm.matrix_world.copy()
    assert bind.translation.length<1e-4
    rest_inv={n:arm.data.bones[n].matrix_local.inverted_safe() for n in checks}
    inputs=np.asarray(bind.inverted_safe()) @ probes
    face=scene.objects[args.face] if args.face else None
    groups=iris_groups(face,args.iris) if args.iris else []
    blocks={n:scene.objects[n].data.shape_keys.key_blocks for n in shape_names}
    joint_err=eye_err=weight_err=scale_err=0.
    for index,frame in enumerate(range(first,last+1)):
        scene.frame_set(index)
        matrices=np.stack([np.asarray(arm.pose.bones[n].matrix @ rest_inv[n]) for n in checks])
        actual=np.asarray(arm.matrix_world) @ matrices @ inputs
        joint_err=max(joint_err,float(np.linalg.norm((actual-expected[index])[:,:3,:],axis=1).max()))
        scale_err=max(scale_err,max(abs(v/w-k) for v,w,k in zip(arm.matrix_world.to_scale(),bind.to_scale(),scales[frame])))
        if groups:
            iris=np.asarray(face.matrix_world) @ iris_centers(face,groups)
            eye_err=max(eye_err,float(np.linalg.norm((iris-expected_iris[index])[:3],axis=0).max()))
        for n,channels in source_shapes[frame].items():
            weight_err=max(weight_err,max(abs(blocks[n][k].value-v) for k,v in channels.items()))
    if not (joint_err<.001 and eye_err<.001 and weight_err<.001 and scale_err<.0002):
        raise ValueError(f'Readback mismatch: bones {joint_err}, eyes {eye_err}, weights {weight_err}, scale {scale_err}')
    if face and face.name in shape_names:
        measured_shapes(face,shape_names[face.name])
    publish(staged,args.output.resolve())
    print('SHOT_OK',last-first+1,'frames',len(bone_names),'bones','joint_mm',round(joint_err*1000,4),
          'iris_mm',round(eye_err*1000,4),'weight_error',weight_err,'export_s',round(exported-started,2),
          'readback_and_publish_s',round(time.perf_counter()-exported,2),flush=True)


if __name__=='__main__':
    started=time.perf_counter()
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--rig',required=True)
    parser.add_argument('--frames',type=int,nargs=2,required=True)
    parser.add_argument('--reference',type=Path,required=True,help='Previous delivered FBX of the same character')
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--face',help='Face mesh to exercise on readback')
    parser.add_argument('--iris',nargs='+',default=[],help='Iris material(s) on the face mesh')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    with tempfile.TemporaryDirectory() as folder:
        run(args,Path(folder))

