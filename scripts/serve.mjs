import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
const root=path.resolve(process.argv[2]||'apps/web/out');
const types={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.json':'application/json','.pdf':'application/pdf','.ttf':'font/ttf','.png':'image/png','.ico':'image/x-icon'};
http.createServer((req,res)=>{try{let file=path.resolve(root,'.'+decodeURIComponent(new URL(req.url,'http://localhost').pathname));if(!file.startsWith(root+path.sep)&&file!==root){res.writeHead(403);res.end();return}if(fs.existsSync(file)&&fs.statSync(file).isDirectory()){const index=path.join(file,'index.html');file=fs.existsSync(index)?index:file+'.html'}if(!fs.existsSync(file)&&fs.existsSync(file+'.html'))file+='.html';if(!fs.existsSync(file)){res.writeHead(404);res.end('Not found');return}res.writeHead(200,{'Content-Type':types[path.extname(file)]||'application/octet-stream','X-Content-Type-Options':'nosniff'});fs.createReadStream(file).pipe(res)}catch{res.writeHead(400);res.end('Bad request')}}).listen(Number(process.argv[3]||3000),process.argv[4]||'127.0.0.1',()=>console.log('Static preview ready'));
