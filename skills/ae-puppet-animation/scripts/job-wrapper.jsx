app.exitAfterLaunchAndEval=false;
(function () {
    var expected = new File(@@PROJECT@@), payload = new File(@@PAYLOAD@@);
    var root = new Folder(@@ROOT@@), jobId = @@JOB_ID@@;
    var sequence = 0, artifacts = [], result = null, before = null;
    var previous = $.global.AEJob, failure = null;
    function quote(s) {
        return '"' + String(s).replace(/["\\\x00-\x1f]/g, function(c) {
            var h = c.charCodeAt(0).toString(16);
            return "\\u" + ("0000" + h).slice(-4);
        }) + '"';
    }
    function json(v) {
        if (v === null || v === undefined) return "null";
        if (typeof v === "string") return quote(v);
        if (typeof v === "number") return isFinite(v) ? String(v) : "null";
        if (typeof v === "boolean") return String(v);
        var a = [], k;
        if (v instanceof Array) {
            for (k=0;k<v.length;k++) a.push(json(v[k]));
            return "[" + a.join(",") + "]";
        }
        for (k in v) if (v.hasOwnProperty(k)) a.push(quote(k)+":"+json(v[k]));
        return "{" + a.join(",") + "}";
    }
    function write(file, value) {
        file.encoding = "UTF-8";
        if (!file.open("w")) throw Error("Cannot write " + file.fsName + ": " + file.error);
        try { file.write(value); } finally { file.close(); }
    }
    function snapshot() {
        return {project:app.project && app.project.file ? app.project.file.fsName : null,
                dirty:app.project ? app.project.dirty : null,
                active_item:app.project && app.project.activeItem ? app.project.activeItem.id : null};
    }
    function event(state, phase, message, extra) {
        sequence++;
        var e = {schema_version:2,job_id:jobId,sequence:sequence,at_ms:(new Date()).getTime(),
                 state:state,phase:phase,message:String(message || ""),extra:extra || null};
        var stem = ("00000000"+sequence).slice(-8);
        var f = new File(root.fsName + "/events/" + stem + ".tmp");
        write(f,json(e));
        if (!f.rename(stem + ".json")) throw Error("Cannot publish event: " + f.error);
        // Compatibility only. Readers use immutable events, not status.txt.
        try { write(new File(root.fsName+"/status.txt"),"status="+state+"\nmessage="+String(message).replace(/[\r\n]/g," ")+"\n"); } catch(ignore) {}
    }
    var claim = new File(root.fsName + "/execution.claim");
    if (claim.exists) return;
    write(claim,jobId);
    try {
        event("started","guard","Wrapper entered AE",{ae_version:app.version});
        before=snapshot();
        if (!app.project || !app.project.file || app.project.file.fsName.toLowerCase() !== expected.fsName.toLowerCase())
            throw Error("Open project does not match expected project; payload not evaluated");
        $.global.AEJob = {
            id:jobId, json:json,
            progress:function(phase,current,total,message) {
                event("running",phase,message,{current:current,total:total});
            },
            fail:function(message) { failure=String(message); throw Error(failure); },
            result:function(value) { result=value; },
            expectArtifact:function(path) { artifacts.push(String(path)); }
        };
        event("running","payload","Evaluating payload",{before:before});
        $.evalFile(payload);
        if (failure !== null) throw Error(failure);
        for (var i=0;i<artifacts.length;i++) {
            var f = new File(artifacts[i]);
            if (!f.exists || f.length <= 0) throw Error("Declared artifact missing or empty: " + artifacts[i]);
        }
        event("completed","finished","Payload returned; declared artifacts exist; visual acceptance not implied",
              {before:before,after:snapshot(),artifacts:artifacts,result:result});
    } catch(error) {
        event("error","failed",String(error),{line:error.line || null,file:error.fileName || null,
              before:before,after:snapshot()});
    } finally {
        if (previous === undefined) delete $.global.AEJob; else $.global.AEJob=previous;
    }
}());
