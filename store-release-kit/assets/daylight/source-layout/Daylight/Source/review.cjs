const {chromium}=require('./AppStoreScreenshots/node_modules/playwright')
const assert=require('node:assert/strict'),fs=require('node:fs'),{pathToFileURL,fileURLToPath}=require('url')
process.chdir(__dirname+'/..')
;(async()=>{
 const b=await chromium.launch({channel:'chrome'})
 try{
 const p=await b.newPage(),errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 await p.goto(pathToFileURL(process.cwd()+'/index.html').href)
 await p.waitForFunction(()=>Array.from(document.querySelectorAll('video')).every(v=>v.readyState>0))
 assert.deepEqual(await p.locator('video').evaluateAll(vs=>vs.map(v=>Math.round(v.duration))),[36,30])
 for(const width of [1360,390]){
 await p.setViewportSize({width,height:860})
 for(const dir of ['Gallery','Google-Play']){
 await p.locator('button[data-dir="'+dir+'"]').click()
 await p.evaluate(async()=>await Promise.all(Array.from(document.images,i=>{i.loading='eager';return i.decode()})))
 assert.equal(await p.locator('#sets img').count(),20)
 assert.equal(await p.locator('img').count(),33)
 assert(await p.evaluate(()=>document.documentElement.scrollWidth===innerWidth))
 for(const link of await p.locator('a').evaluateAll(as=>as.map(a=>a.href)))assert(fs.existsSync(fileURLToPath(link)),link)
 console.log(width,dir,'OK')
 }
 }
 assert.deepEqual(errors,[])
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
