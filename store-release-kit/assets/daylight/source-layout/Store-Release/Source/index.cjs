const fs=require('node:fs')
const path=require('node:path')
const pack=path.resolve(__dirname,'..')
const view=(root)=>{
 const items=fs.readdirSync(path.join(pack,root),{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name))
 const files=items.filter(x=>x.isFile()&&/\.(png|jpg|mp4)$/i.test(x.name))
 const dirs=items.filter(x=>x.isDirectory())
 const assets=files.map(({name})=>{
  const url=encodeURI(root+'/'+name)
  return name.endsWith('.mp4')
   ? '<figure><video controls playsinline preload="metadata" src="'+url+'"></video><figcaption><a href="'+url+'" download>'+name+'</a></figcaption></figure>'
   : '<figure><a href="'+url+'"><img loading="lazy" src="'+url+'" alt="'+name+'"></a><figcaption>'+name+'</figcaption></figure>'
 }).join('')
 return '<section><h2>'+root.replaceAll('/',' · ')+'</h2>'+(assets?'<div class="grid">'+assets+'</div>':'')+dirs.map(x=>view(root+'/'+x.name)).join('')+'</section>'
}
fs.writeFileSync(path.join(pack,'index.html'),`<!doctype html><html lang="id"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Wellness Log · Store Release</title><style>
*{box-sizing:border-box}body{margin:0;background:#f5faf6;color:#063f34;font:16px/1.5 system-ui,sans-serif}main{width:min(1400px,92vw);margin:3rem auto}h1{font-size:clamp(32px,6vw,66px);line-height:1;letter-spacing:-.055em;margin:0 0 1rem}h2{font-size:clamp(19px,3vw,26px);line-height:1.15;margin:1rem 0}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px}section{padding:8px 0 16px;border-top:1px solid #bbd7c9;margin-top:12px}figure{margin:0;min-width:0}img,video{display:block;width:100%;height:188px;object-fit:contain;background:#e5eee6;border-radius:9px}figcaption{font-size:12px;overflow-wrap:anywhere;margin:.4rem 0}a{color:inherit}nav{display:flex;gap:1rem;flex-wrap:wrap}
@media(max-width:420px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
</style><main><h1>Wellness Log</h1><p>Paket aset App Store dan Google Play · Inggris</p><nav><a href="#ios">iOS</a><a href="#android">Android</a><a href="README.md">Panduan upload</a><a href="http://127.0.0.1:3417">App Store Screenshots</a><a href="http://127.0.0.1:3418">StoreShots</a></nav><div id="ios">${view('iOS')}</div><div id="android">${view('Android')}</div></main></html>`)
