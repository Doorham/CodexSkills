app.exitAfterLaunchAndEval=false;
(function(){
    var root=new Folder(@@ROOT@@), folder=new Folder(root.fsName+"/bridge");
    if ($.global.AEPuppetBridge) throw Error("A queue bridge already exists. Stop it before changing queues.");
    function text(name,value){var f=new File(folder.fsName+"/"+name);f.encoding="UTF-8";
        if(!f.open("w"))throw Error(f.error);try{f.write(value);}finally{f.close();}}
    var b={task:null,root:root.fsName,stop:false};
    b.tick=function(){
        try{
            if(b.stop || new File(folder.fsName+"/stop.request").exists){
                text("heartbeat.txt","stopped\n"+(new Date()).getTime());
                delete $.global.AEPuppetBridge;return;
            }
            text("heartbeat.txt","ready\n"+(new Date()).getTime());
            var requests=folder.getFiles("*.request");requests.sort(function(a,c){return a.name<c.name?-1:1;});
            for(var i=0;i<requests.length;i++){
                var id=requests[i].name.replace(/\.request$/,"");
                if(!/^\d{8}T\d{12}Z-[0-9a-f]{32}$/.test(id))continue;
                // Request contents are never evaluated; only a prepared job in this root is reachable.
                if(!requests[i].rename(id+".claimed"))continue;
                text("heartbeat.txt","executing\n"+(new Date()).getTime()+"\n"+id);
                try { $.evalFile(new File(root.fsName+"/"+id+"/wrapper.jsx")); }
                catch(e) { text(id+".bridge-error.txt",String(e)); }
                break;
            }
        }catch(e){try{text("bridge-error.txt",String(e));}catch(ignore){}}
        b.task=app.scheduleTask("$.global.AEPuppetBridge.tick()",500,false);
    };
    $.global.AEPuppetBridge=b;
    b.tick();
}());
