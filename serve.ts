import {createServer} from 'node:http';
import {readFile,stat} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {resolve,sep,extname} from 'node:path';

const root=fileURLToPath(new URL('./game/',import.meta.url));
const types:Record<string,string>={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.png':'image/png','.jpg':'image/jpeg','.gz':'application/octet-stream'};
const port=Number(process.env.PORT||4173);
createServer(async(req,res)=>{
 try{
  if(req.method!=='GET'&&req.method!=='HEAD'){res.writeHead(405);res.end();return;}
  const name=decodeURIComponent(new URL(req.url||'/', 'http://localhost').pathname);
  const path=resolve(root,'.'+(name==='/'?'/index.html':name));
  if(!path.startsWith(root.endsWith(sep)?root:root+sep)){res.writeHead(403);res.end();return;}
  const info=await stat(path);if(!info.isFile())throw new Error('Not a file');
  res.writeHead(200,{'Content-Type':types[extname(path)]||'application/octet-stream','Cache-Control':'no-cache','Content-Length':info.size});
  res.end(req.method==='HEAD'?undefined:await readFile(path));
 }catch{res.writeHead(404);res.end('Orbital signal not found.');}
}).listen(port,'127.0.0.1',()=>console.log('THE SILENT ARM flight deck: http://127.0.0.1:'+port));
