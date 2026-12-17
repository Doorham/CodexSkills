// Only the helper's own stdio child is stopped. Never touch AE or existing MCP processes.
import fs from 'node:fs';
import {spawn} from 'node:child_process';
import {createInterface} from 'node:readline';
import {randomUUID} from 'node:crypto';
const [action,server,file]=process.argv.slice(2);
const name='surehand-ae';
function register() {
  const exists=fs.existsSync(file);
  if(exists && !fs.lstatSync(file).isFile()) throw Error('Profile is not a regular file');
  const old=exists?fs.readFileSync(file):Buffer.from('{}');
  const raw=new TextDecoder('utf-8',{fatal:true}).decode(old);
  const data=JSON.parse(raw);
  const obj=x=>!!x && typeof x==='object' && !Array.isArray(x);
  const has=Object.hasOwn(data,'mcpServers');
  if(!obj(data) || (has && !obj(data.mcpServers))) throw Error('Invalid configuration shape');
  if(has && Object.hasOwn(data.mcpServers,name)) throw Error('Entry already present. Recheck without overwriting.');
  // Insert into the root or its direct mcpServers object. Preserve unrelated bytes and numeric precision.
  const value={command:process.execPath,args:[server]};
  if(action==='ClaudeCode') value.type='stdio';
  let offset=raw.indexOf('{')+1,depth=0,found=0;
  if(has) {
    for(const m of raw.matchAll(/"(?:\\.|[^"\\])*"|[{}\[\]]/g)){
      const t=m[0];
      if(t[0]==='"'){
        if(depth===1 && JSON.parse(t)==='mcpServers'){
          const start=m.index+t.length;
          const key=/^\s*:\s*\{/.exec(raw.slice(start));
          if(key){offset=start+key[0].length;found++}
        }
      } else depth+='[{'.includes(t)?1:-1;
    }
    if(found!==1) throw Error('Ambiguous mcpServers object');
  }
  const addition=has?{[name]:value}:{mcpServers:{[name]:value}};
  const result=raw.slice(0,offset)+'\n  '+JSON.stringify(addition).slice(1,-1)+(Object.keys(has?data.mcpServers:data).length?',':'')+raw.slice(offset);
  const parsed=JSON.parse(result);
  if(JSON.stringify(parsed.mcpServers[name])!==JSON.stringify(value)) throw Error('Entry validation failed');
  if(has) delete parsed.mcpServers[name]; else delete parsed.mcpServers;
  if(JSON.stringify(parsed)!==JSON.stringify(data)) throw Error('Unrelated configuration changed');
  const temp=file+'.'+randomUUID()+'.tmp';
  try{
    fs.writeFileSync(temp,result,{flag:'wx',mode:0o600});
    if(exists){
      const bak=file+'.before-surehand-'+randomUUID()+'.bak';
      fs.copyFileSync(file,bak,fs.constants.COPYFILE_EXCL);
      console.log('BACKUP '+bak);
      if(!old.equals(fs.readFileSync(bak)) || !old.equals(fs.readFileSync(file))) throw Error('Profile changed while registering');
      fs.renameSync(temp,file);
    }else fs.copyFileSync(temp,file,fs.constants.COPYFILE_EXCL);
    if(fs.readFileSync(file,'utf8')!==result) throw Error('Profile changed, inspect registration');
  }finally{if(fs.existsSync(temp)) fs.unlinkSync(temp)}
  console.log('REGISTERED '+action+' '+file);
}
async function probe(){
  const env={...process.env,SUREHAND_AE_NO_UPDATE_CHECK:'1'};
  if(file==='True')env.SUREHAND_AE_NO_AUTOSETUP='1';
  const child=spawn(process.execPath,[server],{env,stdio:['pipe','pipe','inherit'],windowsHide:true});
  const lines=createInterface({input:child.stdout});
  let next=0,pending;
  const fail=e=>pending?.reject(e);
  child.once('error',fail);
  child.stdin.on('error',fail);
  child.once('exit',()=>fail(Error('Service exited')));
  lines.on('line',line=>{
    let m;try{m=JSON.parse(line)}catch{return}
    if(pending && m.id===pending.id){
      if(m.error) pending.reject(Error('MCP '+m.error.code));
      else pending.resolve(m.result);
    }
  });
  function send(m){child.stdin.write(JSON.stringify({jsonrpc:'2.0',...m})+'\n')}
  async function call(method,params={}){
    const id=++next;
    const timer=setTimeout(()=>fail(Error(method+' timed out')),method==='tools/call'?45000:15000);
    try{return await new Promise((resolve,reject)=>{pending={id,resolve,reject};send({id,method,params})})}
    finally{clearTimeout(timer);pending=null}
  }
  try{
    await call('initialize',{protocolVersion:'2024-11-05',capabilities:{},clientInfo:{name:'ae-setup',version:'1'}});
    send({method:'notifications/initialized'});
    const list=await call('tools/list');
    if(!list.tools.some(t=>t.name==='ae_status')) throw Error('ae_status missing');
    console.log('TOOLS ae_status available');
    if(action==='tools')return;
    const result=await call('tools/call',{name:'ae_status',arguments:{}});
    let status;
    for(const entry of result.content||[]){
      if(entry.type!=='text')continue;
      try{const v=JSON.parse(entry.text); if(v?.appVersion)status=v}catch{}
    }
    if(result.isError || status?.isRenderEngine!==false || !status.project || !Object.hasOwn(status.project,'file')){
      throw Error('Desktop AE unconfirmed. '+String(result.content?.[0]?.text||'').slice(0,320));
    }
    console.log('AE_STATUS '+JSON.stringify({appVersion:status.appVersion,isRenderEngine:status.isRenderEngine,
      file:status.project.file,name:status.project.name,activeItem:status.project.activeItem,canWriteFiles:status.canWriteFiles}));
  }finally{
    lines.close();child.stdin.end();
    if(child.exitCode===null && child.signalCode===null)child.kill();
  }
}
try{
  if(action==='ClaudeCode'||action==='ClaudeDesktop')register();
  else if(action==='status'||action==='tools')await probe();
  else throw Error('Invalid action');
}catch(e){console.error(e.message);process.exitCode=1}
