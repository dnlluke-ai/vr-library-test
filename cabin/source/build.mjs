import {build} from '/home/claude/app/node_modules/esbuild/lib/main.js'
import fs from 'fs';import path from 'path';const C='/home/claude/cabin/'
const r=await build({entryPoints:[C+'src/main.js'],bundle:true,format:'esm',minify:true,write:false,nodePaths:['/home/claude/app/node_modules'],target:'es2022',legalComments:'none',logLevel:'warning'})
let f='';const put=(n,b,txt)=>{f+=`<script>FILES[${JSON.stringify(n)}]=${txt?JSON.stringify(b.toString()).replace(/</g,'\\u003c'):`'${b.toString('base64')}'`}</script>\n`}
for(const n of['man.json','geo.json','light.json'])put(n,fs.readFileSync(C+'out/'+n),1);for(const n of['geo.bin','probe.bin'])put(n,fs.readFileSync(C+'out/'+n));for(const n of fs.readdirSync(C+'tex'))if(/\.(webp|png)$/.test(n))put(n,fs.readFileSync(C+'tex/'+n))
const js=r.outputFiles[0].text.replace(/<\/script/g,'<\\/script');const h=fs.readFileSync(C+'src/page.html','utf8').replace('<!--FILES-->',()=>f).replace('/*MAIN*/',()=>js);fs.mkdirSync(C+'dist',{recursive:true});fs.writeFileSync(C+'dist/index.html',h);console.log((h.length/1e6).toFixed(1),'MB page,',(js.length/1e6).toFixed(1),'MB code')
