// THE SILENT ARM: Node 22, standard-library-only, reproducible static entry packaging.
// No starter file or initialized freshness data is changed. No generated text enters the repository.
import {cpSync,mkdirSync,readdirSync,lstatSync,readFileSync,writeFileSync,existsSync} from 'node:fs';
import {resolve,join,extname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';

const here=fileURLToPath(new URL('.',import.meta.url));
const out=resolve(here,process.env.MAKEFUN_OUTPUT_DIR||'/output');
if(out===resolve(here)||out.startsWith(resolve(here)+'/'))throw new Error('Output must be outside the source repository.');
const shots=readdirSync(join(here,'screenshots')).filter(x=>!x.startsWith('.')).sort();
if(shots.length<3||shots.length>4)throw new Error('Three or four actual gameplay screenshots are required.');
for(const name of shots){const path=join(here,'screenshots',name);if(!lstatSync(path).isFile()||lstatSync(path).size>262144)throw new Error('Screenshot exceeds its cap: '+name);}
mkdirSync(out,{recursive:true});cpSync(join(here,'game'),join(out,'game'),{recursive:true});cpSync(join(here,'screenshots'),join(out,'screenshots'),{recursive:true});
const files:{path:string,bytes:number,source:boolean}[]=[];let entries=0,total=0;
function walk(dir:string,rel=''){
 for(const e of readdirSync(dir,{withFileTypes:true})){
  entries++;const path=rel?rel+'/'+e.name:e.name,full=join(dir,e.name),st=lstatSync(full);
  if(Buffer.byteLength(path)>1000)throw new Error('Game path exceeds 1000 bytes.');
  if(e.isDirectory())walk(full,path);
  else if(e.isFile()){
   total+=st.size;const source=/\.(html|js|mjs|css|glsl|vert|frag|wgsl|json)$/.test(path)&&!path.split('/').includes('vendor')&&!/\.min\.(js|mjs|css)$/.test(path);
   files.push({path,bytes:st.size,source});
  }else throw new Error('Only plain files and directories may be packaged.');
 }
}
walk(join(out,'game'));files.sort((a,b)=>a.path<b.path?-1:1);
if(entries>993||total>50331648)throw new Error('Game exceeds the static delivery cap.');
if(!existsSync(join(out,'game/index.html'))||lstatSync(join(out,'game/index.html')).size>1048576)throw new Error('Missing or oversized index.html.');
const sources=files.filter(f=>f.source),assets=files.filter(f=>!f.source),sum=(a:typeof files)=>a.reduce((n,f)=>n+f.bytes,0);
// This authored formatter matches makefun/dossier/v1 for this entry's local ES-module graph.
const vendored=assets.filter(f=>f.path.split('/').includes('vendor')||/\.min\.(js|mjs|css)$/.test(f.path));
if(vendored.length)throw new Error('This entry uses its original renderer and has no vendored libraries.');
const extensions=new Map<string,{n:number,bytes:number}>();
for(const f of assets){const ext=extname(f.path).slice(1)||'(none)',v=extensions.get(ext)||{n:0,bytes:0};v.n++;v.bytes+=f.bytes;extensions.set(ext,v);}
let text='## Game\n\nSource files: '+sources.length+' ('+sum(sources)+' bytes)\nVendored files: 0 (0 bytes)\nAssets: '+[...extensions].sort(([a],[b])=>a<b?-1:1).map(([ext,v])=>ext+' '+v.n+' ('+v.bytes+' bytes)').join(', ')+'\nTotals: '+entries+' files and directories ('+total+' bytes)\n\n## Sources\n\n';
const ordered:string[]=['index.html'],seen=new Set(ordered);
function visit(path:string){if(seen.has(path))return;seen.add(path);ordered.push(path);const code=readFileSync(join(out,'game',path),'utf8');for(const match of code.matchAll(/\bimport\s+[\s\S]*?\sfrom\s+['"]([^'"]+)['"]/g)){const next=resolve(join(out,'game',path,'..'),match[1]).slice(join(out,'game').length+1).replaceAll('\\','/');if(sources.some(f=>f.path===next))visit(next);}}
visit('game.js');for(const f of sources)if(!seen.has(f.path)){seen.add(f.path);ordered.push(f.path);}
for(const path of ordered){const b=readFileSync(join(out,'game',path)),code=b.toString('utf8'),lines=code.length?code.split('\n').length-(code.endsWith('\n')?1:0):0;const longest=Math.max(0,...[...code.matchAll(/`+/g)].map(m=>m[0].length)),fence='`'.repeat(Math.max(3,longest+1)),ext=extname(path).slice(1),lang=ext==='mjs'?'js':ext;text+='### game/'+path+' ('+lines+' '+(lines===1?'line':'lines')+', '+b.length+' bytes)\n\n'+fence+lang+'\n'+code+(code.endsWith('\n')?'':'\n')+fence+'\n\n';}
text=text.replace(/\n+$/,'\n');if(Buffer.byteLength(text)>163840)throw new Error('Authored source exceeds dossier text cap.');
const images=shots.map(name=>{const bytes=readFileSync(join(out,'screenshots',name)),png=bytes.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10])),jpg=bytes[0]===255&&bytes[1]===216&&bytes[2]===255;if(!png&&!jpg)throw new Error('Invalid screenshot image: '+name);return{name,media_type:png?'image/png':'image/jpeg',sha256:createHash('sha256').update(bytes).digest('hex'),base64:bytes.toString('base64')};});
function canonical(value:any):string{return value===null||typeof value!=='object'?JSON.stringify(value):Array.isArray(value)?'['+value.map(canonical).join(',')+']':'{'+Object.keys(value).sort().map(k=>JSON.stringify(k)+':'+canonical(value[k])).join(',')+'}';}
const dossier=canonical({schema:'makefun/dossier/v1',cover:0,text,images});if(Buffer.byteLength(dossier)>2097152)throw new Error('Dossier exceeds two MiB.');
writeFileSync(join(out,'dossier.json'),dossier);console.log('THE SILENT ARM packaged: '+entries+' game entries, '+total+' bytes, '+shots.length+' gameplay screenshots.');
