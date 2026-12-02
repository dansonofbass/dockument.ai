// Next's segment-prefetch URLs flatten nested segment names with dots.
// Materialize aliases so a plain static host can serve those exact URLs.
import {readdirSync,readFileSync,writeFileSync,existsSync} from 'node:fs';
import {join,relative,sep,resolve} from 'node:path';
const root=resolve('out');
function visit(folder){
 for(const entry of readdirSync(folder,{withFileTypes:true})){
  const path=join(folder,entry.name);
  if(entry.isDirectory())visit(path);
  else if(entry.name.endsWith('.txt')){
   const parts=relative(root,path).split(sep);
   const index=parts.findIndex(part=>part.startsWith('__next.'));
   if(index<0 || index===parts.length-1)continue;
   const alias=join(root,...parts.slice(0,index),parts.slice(index).join('.'));
   const content=readFileSync(path);
   if(existsSync(alias)&&!readFileSync(alias).equals(content))throw Error('Conflicting static segment alias');
   writeFileSync(alias,content);
  }
 }
}
visit(root);
console.log('Prepared static segment-prefetch aliases');
