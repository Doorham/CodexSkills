"""In-process adapter for the Blender 3.6 ARP FBX writer."""
import importlib, inspect
import bpy
from mathutils import Matrix
def load_writer():
    try:
        operator_id = bpy.ops.arp.arp_export_fbx_panel.get_rna_type().identifier
        operator = bpy.types.Operator.bl_rna_get_subclass_py(operator_id)
        module = operator.__module__
    except (AttributeError, KeyError, RuntimeError) as error:
        raise RuntimeError('未找到已启用的 ARP 角色 FBX 导出器，请使用项目的 Blender 与插件配置') from error
    packages = [name for name in bpy.context.preferences.addons.keys()
                if module == name or module.startswith(name + '.')]
    if not packages:
        raise RuntimeError(f'未找到注册 {operator_id} 的插件包：{module}')
    package = max(packages, key=len)
    try:
        return importlib.import_module(package + '.src.export_fbx_old.export_fbx_bin')
    except ImportError as error:
        raise RuntimeError('此项目适配器需要 ARP 的旧版 FBX writer；请使用已验证的项目版本或项目认可的导出入口') from error

writer = load_writer()
original_do=writer.fbx_animations_do
original_single=writer.save_single
# Read the already-evaluated auxiliary deformation from the source instead of re-solving its constraints on a duplicate rig.
wrapper=writer.ObjectWrapper
previous_local=wrapper.matrix_local
def enable_sampled_bones(matrices,start,scales):
    slot={'frame':None}
    factor_cache={}
    def set_frame(index):
        slot['frame']=start+index
        factor_cache.clear()
    def matrix(w):
        bn=w.bdata if w.is_bone else None
        captured=matrices.get(slot['frame'],{})
        if not bn or (bn.name not in captured and (not bn.parent or bn.parent.name not in captured)):
            return previous_local.fget(w)
        def pose(b):
            if b.name not in captured:return w._ref.pose.bones[b.name].matrix
            deform=captured[b.name].copy()
            deform.translation=deform.translation*100.
            return deform @ b.matrix_local
        if slot['frame'] is not None and max(abs(x-1.0) for x in scales[slot['frame']])>1e-6:
            # The source rig evaluates shear under non-uniform object scale. FBX local animation
            # stores TRS. Recompute each joint position relative to its representable parent.
            def factor(b):
                if b.name in factor_cache:
                    return factor_cache[b.name]
                parent=factor(b.parent)[1] if b.parent else Matrix.Identity(4)
                local=parent.inverted_safe() @ pose(b)
                lin=local.to_3x3()
                x,y,z=[col.copy() for col in lin.col]
                yn=y.normalized()
                xn=(x-yn*x.dot(yn)).normalized()
                zn=xn.cross(yn).normalized()
                if min(xn.length,yn.length,zn.length)<0.9:
                    raise ValueError(('invalid basis',b.name,slot['frame']))
                rot=Matrix((xn,yn,zn)).transposed()
                local_fit=Matrix.LocRotScale(local.translation,rot.to_quaternion(),(x.dot(xn),y.length,z.dot(zn)))
                factor_cache[b.name]=(local_fit,parent@local_fit)
                return factor_cache[b.name]
            return factor(bn)[0]
        child=pose(bn)
        return pose(bn.parent).inverted_safe() @ child if bn.parent else child
    wrapper.matrix_local=property(matrix)
    return set_frame

def install(meshes,source_frames,start,secondary,scales):
    src=inspect.getsource(original_do)
    gate=src.index('            dr = me.shape_keys.animation_data.drivers.find')
    gate_end=src.index('                acnode = AnimationCurveNodeWrapper',gate)
    src=src[:gate]+'            if read_source_shape(me, shape, None) is not None or force_sek_sk:\n'+src[gate_end:]
    at=src.index('            action = None', src.index('        for sk_name in animdata_shapes:'))
    until=src.index('            anim_shape.add_keyframe',at)
    src=src[:at]+'            fetched_value_from_dict = read_source_shape(me, shape, int(round(currframe-f_start))) or 0.0\n'+src[until:]
    names={o.data.name:o.name for o in meshes}
    lookup={}
    for label in source_frames[start]:
        for sk in source_frames[start][label]:
            lookup.setdefault(sk,[]).append(label)
    def read_source_shape(me,shape,index):
        name=shape.name
        owners=lookup.get(name,[])
        if not owners:return None
        ob=names.get(me.name)
        if ob not in owners:
            if len(owners)!=1:raise RuntimeError(f'Ambiguous shape owners: {me.name} {name} {owners}')
            ob=owners[0]
        if index is None:return 1
        return source_frames[start+index][ob][name]
    set_frame=enable_sampled_bones(secondary,start,scales)
    tick='scene.frame_set(int(currframe), subframe=currframe - int(currframe))'
    assert src.count(tick)==1
    src=src.replace(tick, tick+'\n        set_frame(int(round(currframe-f_start)))')
    scale_line='            p_rots[ob_obj] = rot'
    assert src.count(scale_line)==1
    inject="            if ob_obj.is_object and ob_obj.type=='ARMATURE':\n                scale=tuple(v*k for v,k in zip(scale,shot_scales[start+int(round(currframe-f_start))]))\n"
    src=src.replace(scale_line, inject+scale_line)
    ns={**writer.__dict__,'read_source_shape':read_source_shape,'set_frame':set_frame,'shot_scales':scales,'start':start}
    exec(compile(src,'<ARP export with evaluated shot shapes>','exec'),ns)
    writer.fbx_animations_do=ns['fbx_animations_do']
    def centered(operator,scene,depsgraph,filepath,**kwargs):
        objects=kwargs['context_objects']
        exp,=[o for o in objects if o.type=='ARMATURE']
        mat=exp.matrix_world.copy()
        place=Matrix.Translation(mat.translation) @ mat.to_quaternion().to_matrix().to_4x4()
        assert mat.translation.length<0.03, list(mat.translation)
        print('EXPORT_ANCHOR',exp.name,list(mat.translation),list(mat.to_scale()),flush=True)
        return original_single(operator,scene,depsgraph,filepath,**kwargs)
    writer.save_single=centered



