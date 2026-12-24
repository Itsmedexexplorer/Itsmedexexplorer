// Renders the 3D profile images.  node render.mjs [strip] [hero] [keys]   (no names = all)
// Needs Google Chrome, and Pillow for Python.
import http from 'http'; import fs from 'fs'; import path from 'path'; import {execFileSync} from 'child_process'; import {chromium} from 'playwright-core';
const dir=import.meta.dirname, want=process.argv.slice(2), on=n=>!want.length||want.includes(n);
const mime={'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json','.svg':'image/svg+xml','.ttf':'font/ttf'};
const srv=http.createServer((q,r)=>{const f=path.join(dir,path.normalize(decodeURIComponent(q.url.split('?')[0])));fs.readFile(f,(e,b)=>{r.writeHead(e?404:200,{'content-type':mime[path.extname(f)]||'text/plain'});r.end(b)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.once('listening',r)); const base=`http://127.0.0.1:${srv.address().port}/`;
// name, page, width, height, pixel scale, frames
const jobs=[['night-year','night.html?year&t=.12',834,250,2,1,'strip'],['night-year-mobile','night.html?year&m&t=.1',390,250,2.5,1,'strip'],
 ['night-keys','keys.html',834,300,2,1,'keys'],['night-keys-mobile','keys.html?cols=4',390,410,2.5,1,'keys'],
 ['night-hero','night.html',834,470,1.5,72,'hero'],['night-hero-mobile','night.html?m',390,560,2,72,'hero']].filter(j=>on(j[6]));
const tmp=fs.mkdtempSync(path.join(process.env.RUNNER_TEMP||fs.realpathSync(process.env.TMPDIR||'/tmp'),'profile-'));
const shot=async([name,url,w,h,scale,n],part,parts)=>{const b=await chromium.launch({channel:'chrome',args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:scale});await p.goto(base+url);await p.waitForFunction(()=>document.title=='ready',null,{timeout:120000});
 for(let i=part;i<n;i+=parts){if(n>1)await p.evaluate(t=>setT(t),i/n);await p.screenshot({path:path.join(tmp,`${name}-${String(i).padStart(3,'0')}.png`),omitBackground:true,timeout:120000})}await b.close()};
const parts=Math.max(1,Math.min(3,Math.floor((await import('os')).cpus().length/2)));
await Promise.all(jobs.flatMap(j=>j[5]>1?Array.from({length:parts},(_,k)=>shot(j,k,parts)):[shot(j,0,1)])); srv.close();
execFileSync('python3',[path.join(dir,'pack.py'),tmp,path.join(dir,'../assets'),...jobs.map(j=>j[0])],{stdio:'inherit'}); fs.rmSync(tmp,{recursive:true});
