/* For reviewed native plans. Only creates a fresh document in Illustrator. */
import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import {randomUUID} from 'node:crypto';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
const [file,folder]=process.argv.slice(2);
if(!folder)throw Error('node render.mjs reviewed-plan.json NEW_DIRECTORY');
const text=fs.readFileSync(file,'utf8').replace(/^\uFEFF/,'');
const {create,operations,edit=[]}=JSON.parse(text);
const out=path.resolve(folder),dest=n=>path.join(out,n);
if(fs.existsSync(out))throw Error('Choose an unused directory. Check old receipts before retrying.');
if(create?.unit!=='mm'||!Array.isArray(operations)||!operations.length||operations.length>2000||
   operations.some(o=>!['ellipse','rect','text','group','arrow','line','bezier','path','clip','gradient'].includes(o.op))||
   !Array.isArray(edit)||edit.some(o=>o.op!=='update'||!o.name))throw Error('Only mm plans with new objects and optional named updates');
const cfg=JSON.parse(execFileSync('codex',['mcp','get','illustrator-local','--json'],{encoding:'utf8',windowsHide:true}));
const t=cfg.transport;
if(!cfg.enabled||t.type!=='stdio'||!path.isAbsolute(t.args[0])||!t.args[0].endsWith('server.mjs')||t.args.length!==1||cfg.enabled_tools!=null||cfg.disabled_tools?.length)throw Error('Use the configured Codex tools directly');
const req=createRequire(t.args[0]);
const sdk=async m=>import(pathToFileURL(req.resolve('@modelcontextprotocol/sdk/client/'+m+'.js')).href);
const {Client}=await sdk('index'),{StdioClientTransport}=await sdk('stdio');
const client=new Client({name:'scientific-figure',version:'2.0.0'});
const transport=new StdioClientTransport({command:t.command,args:t.args,env:{...t.env,ILLUSTRATOR_ENABLE_RAW_JSX:'0'},stderr:'inherit'});
fs.mkdirSync(out);fs.writeFileSync(dest('plan.json'),text);
let ref={};
const log=x=>fs.appendFileSync(dest('events.jsonl'),JSON.stringify(x)+'\n');
const save=(n,x)=>fs.writeFileSync(dest(n+'.json'),JSON.stringify(x,null,2));
async function call(tool,args={},write=false){
 const key=write?{requestId:randomUUID()}:{};
 log({step:'start',tool,...ref,...key});
 const r=await client.callTool({name:'illustrator_'+tool,arguments:{...ref,...args,...key}},undefined,{timeout:180000});
 if(r.isError)throw Error(JSON.stringify(r.content).slice(0,1200));
 log({step:'done',tool,...key});
 if(tool==='preview')return fs.writeFileSync(dest('preview.png'),Buffer.from(r.content.find(c=>c.type==='image').data,'base64'));
 return r.structuredContent;
}
async function inspect(){
 let arr=[],offset=0;
 for(;;){let r=await call('inspect',{unit:'mm',limit:1000,offset});arr.push(...r.items);
 if(r.items.length<1000)return arr;offset+=r.items.length;}
}
try {
 await client.connect(transport);
 const status=await call('status');save('status',status);
 await call('documents');
 for(const font of new Set([...operations,...edit].map(o=>o.fontName).filter(Boolean))){
 const f=await call('fonts',{query:font});if(!JSON.stringify(f).includes(JSON.stringify(font)))throw Error('Missing font '+font);}
 const doc=await call('create_document',create,true);
 const id=doc.documentId||doc.document?.documentId;
 if(!id)throw Error('No documentId');ref={documentId:id};save('document',doc);
 for(const name of new Set(operations.map(o=>o.layer).filter(Boolean)))await call('layers',{name,create:true},true);
 for(const group of [operations,edit]){
 if(!group.length)continue;
 const batch={unit:'mm',operations:group,chunkSize:30};
 await call('batch',{...batch,dryRun:true});
 await call('batch',batch,true);
 if(group===operations&&edit.length)save('before',await inspect());
 }
 const items=await inspect();save('after',items);
 const qa=await call('preflight');save('preflight',qa);
 console.log(id,items.length,'objects',qa.summary);

 await call('preview',{scale:260});
 for(const format of ['ai','pdf','png','svg']){
 const spec={format,path:dest('figure.'+format)};
 if(format==='ai')spec.bindDocument=true;
 if(format==='png')spec.dpi=600;
 const r=await call('export',spec,true);save(format,r);console.log(format,r.validation);
 }
}finally{await client.close()}
