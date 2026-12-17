// Generated configuration, not an arbitrary JSON script evaluated from disk.
(function(){
    var cfg=@@CONFIG@@, out=new Folder(cfg.output), c=null, i;
    for(i=1;i<=app.project.numItems;i++) if(app.project.item(i).id===cfg.comp_id)c=app.project.item(i);
    if(!(c instanceof CompItem))throw Error("Capture comp ID not found");
    var oldTime=c.time,oldResolution=c.resolutionFactor,oldDirty=app.project.dirty;
    var r={schema_version:1,job_id:AEJob.id,project:app.project.file.fsName,dirty_before:oldDirty,
        comp:{id:c.id,name:c.name,width:c.width,height:c.height,frame_rate:c.frameRate,
              frame_duration:c.frameDuration,display_start_time:c.displayStartTime,duration:c.duration},
        config:cfg,tracks:[],samples:[],errors:[],restored:false};
    function write(name,obj){var f=new File(out.fsName+"/"+name);f.encoding="UTF-8";
        if(!f.open("w"))throw Error(f.error);try{f.write(AEJob.json(obj));}finally{f.close();}}
    function layer(comp,id){for(var j=1;j<=comp.numLayers;j++)if(comp.layer(j).id===id)return comp.layer(j);throw Error("Layer ID not found: "+id);}
    function resolve(comp,path){var p=comp;
        for(var j=0;j<path.length;j++){
            var token=path[j];p=p.property(typeof token==="object"?token.index:token);
            if(!p)throw Error("Property missing at segment "+j);
            if(typeof token==="object" && token.match_name && p.matchName!==token.match_name)throw Error("Property index/matchName mismatch");
        }
        if(p.propertyType!==PropertyType.PROPERTY)throw Error("Track must resolve to a leaf property");return p;
    }
    function numeric(v){if(typeof v==="number")return isFinite(v);if(v instanceof Array){for(var k=0;k<v.length;k++)if(!numeric(v[k]))return false;return true;}return false;}
    function mapping(route,t){var comp=c,chain=[],active=true;
        for(var j=0;j<route.length;j++){
            var l=layer(comp,route[j]);if(!(l.source instanceof CompItem))throw Error("Route must use precomp layers");
            active=active && l.enabled && t>=l.inPoint && t<l.outPoint;
            var st=l.timeRemapEnabled?l.property("ADBE Time Remapping").valueAtTime(t,false):(t-l.startTime)*100/l.stretch;
            chain.push({comp_id:comp.id,layer_id:l.id,parent_seconds:t,source_seconds:st,
                method:l.timeRemapEnabled?"timeRemap evaluated":"(time-startTime)*100/stretch",stretch:l.stretch,start_time:l.startTime});
            comp=l.source;t=st;
        }return {comp:comp,time:t,chain:chain,active:active};
    }
    function ease(a){var b=[];for(var j=0;j<a.length;j++)b.push({speed:a[j].speed,influence:a[j].influence});return b;}
    var tracks=[];
    try{
        if(!cfg.frames.length || cfg.frames[cfg.frames.length-1]*c.frameDuration>=c.duration-1e-8)throw Error("Frame outside comp duration");
        for(i=0;i<cfg.tracks.length;i++){
            var spec=cfg.tracks[i],m=mapping(spec.route || [],cfg.frames[0]*c.frameDuration),l=layer(m.comp,spec.layer_id),p=resolve(l,spec.path);
            var meta={id:spec.id,label:spec.label,route:spec.route || [],comp_id:m.comp.id,layer_id:l.id,layer_name:l.name,
                parent_layer_id:l.parent?l.parent.id:null,source_id:l.source?l.source.id:null,
                property_name:p.name,match_name:p.matchName,path:spec.path,coordinate_space:spec.coordinate_space || "native property coordinates; not screen projected",
                expression:p.canSetExpression?p.expression:null,expression_enabled:p.canSetExpression?p.expressionEnabled:false,
                keys:[],key_count:p.numKeys};
            // Save only keys in the sampled interval and the nearest keys on each side.
            var low=1e100,high=-1e100;
            for(var fi=0;fi<cfg.frames.length;fi++){var mt=mapping(spec.route || [],cfg.frames[fi]*c.frameDuration).time;low=Math.min(low,mt);high=Math.max(high,mt);}
            var prev=0,next=0;
            for(var k=1;k<=p.numKeys;k++){if(p.keyTime(k)<low)prev=k;if(!next&&p.keyTime(k)>high)next=k;}
            for(k=1;k<=p.numKeys;k++)if((p.keyTime(k)>=low&&p.keyTime(k)<=high)||k===prev||k===next){
                var kv=p.keyValue(k);if(!numeric(kv))throw Error("Only numeric tracks supported");
                var key={index:k,time:p.keyTime(k),value:kv};
                try{key.in_type=String(p.keyInInterpolationType(k));key.out_type=String(p.keyOutInterpolationType(k));key.in_ease=ease(p.keyInTemporalEase(k));key.out_ease=ease(p.keyOutTemporalEase(k));}catch(e){key.interpolation_error=String(e);}
                if(p.isSpatial){try{key.in_tangent=p.keyInSpatialTangent(k);key.out_tangent=p.keyOutSpatialTangent(k);key.roving=p.keyRoving(k);}catch(e){key.spatial_error=String(e);}}
                meta.keys.push(key);
            }
            r.tracks.push(meta);tracks.push({spec:spec,p:p});
        }
        c.resolutionFactor=[cfg.downsample,cfg.downsample];
        for(i=0;i<cfg.frames.length;i++){
            var frame=cfg.frames[i],t=frame*c.frameDuration,row={frame:frame,time_seconds:t,display_time_seconds:t+c.displayStartTime,
                image:"frames/f"+("00000000"+frame).slice(-8)+".png",tracks:{}};
            AEJob.progress("sample",i,cfg.frames.length,"Frame "+frame);
            for(var j=0;j<tracks.length;j++){
                var tr=tracks[j];
                try{
                    var map=mapping(tr.spec.route || [],t),tl=layer(map.comp,tr.spec.layer_id),v=tr.p.valueAtTime(map.time,false);
                    if(!numeric(v))throw Error("Non-numeric or non-finite value");
                    var error=tr.p.canSetExpression?tr.p.expressionError:"";
                    if(error)throw Error("Expression: "+error);
                    row.tracks[tr.spec.id]={value:v,source_time_seconds:map.time,mapping:map.chain,
                        enabled_in_time_range:map.active && tl.enabled && map.time>=tl.inPoint && map.time<tl.outPoint};
                }catch(e){row.tracks[tr.spec.id]={error:String(e)};r.errors.push({frame:frame,track:tr.spec.id,error:String(e)});}
            }
            var png=new File(out.fsName+"/"+row.image);c.saveFrameToPng(t,png);
            // AE may finish writing PNGs after this call returns. Host-side verify
            // checks actual files/decoding with a bounded wait, never re-renders.
            r.samples.push(row);write("observation.partial.json",r);
        }
    }catch(e){r.errors.push({error:String(e),line:e.line||null});}
    finally{
        try{c.time=oldTime;c.resolutionFactor=oldResolution;r.restored=c.time===oldTime && c.resolutionFactor[0]===oldResolution[0] && c.resolutionFactor[1]===oldResolution[1];}
        catch(e){r.errors.push({error:"Restore: "+String(e)});}
        r.dirty_after=app.project.dirty;r.original_time=oldTime;r.original_resolution=oldResolution;
        r.status=r.errors.length||!r.restored||r.samples.length!==cfg.frames.length?"partial":"capture_requested";
        write("observation.json",r);
    }
    AEJob.expectArtifact(out.fsName+"/observation.json");
    AEJob.result({status:r.status,frames:r.samples.length,tracks:r.tracks.length,errors:r.errors.length,restored:r.restored});
    if(r.status!=="capture_requested")AEJob.fail("Observation incomplete; inspect observation.json and partial frames");
    AEJob.progress("sample",cfg.frames.length,cfg.frames.length,"Frame requests submitted; host must verify PNG completion");
}());
