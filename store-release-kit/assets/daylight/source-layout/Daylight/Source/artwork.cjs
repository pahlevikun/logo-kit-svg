const {chromium}=require('./AppStoreScreenshots/node_modules/playwright')
const {pathToFileURL}=require('url'), {resolve}=require('path'), fs=require('fs')
process.chdir(__dirname)
async function main(){
 const b=await chromium.launch({channel:'chrome',args:['--allow-file-access-from-files']})
 try{
 const page=await b.newPage()
 await page.goto(pathToFileURL(resolve('motion.html')).href+'?artwork')
 await page.evaluate(()=>load({icon:'Art/icon-512.png',sprout:'Art/tunas-mark.svg',mark:'Art/mark.svg'}))
 fs.mkdirSync('../Artwork',{recursive:true})
 for(const name of ['morning','evening','water','medicine','sun','report','trends','flower','leaves','sprout','cover','opener']){
 const data=await page.evaluate(name=>{
 const wide=['morning','evening','cover','opener'].includes(name)
 canvas.width=wide?1920:1024;canvas.height=wide?1080:1024
 const paint={
  morning:()=>meadow(1),evening:()=>meadow(1,true),
  water:()=>drop(512,512,2.86,.17),medicine:()=>pill(512,512,2.81,-.68),
  sun:()=>sun(512,512,3,0),report:()=>report(512,512,2.49,-.17),
  trends:()=>chart(512,512,2.58,-.16),flower:()=>daisy(512,512,15,0),
  leaves:()=>leaves(409,760,2.23,1),
  sprout:()=>c.drawImage(A.sprout,36,36,952,952),
  cover:()=>beat(12,2,1,false),opener:()=>beat(0,1,1,false)
 }
 paint[name]()
 return canvas.toDataURL('image/png').split(',')[1]
 },name)
 fs.writeFileSync('../Artwork/'+name+'.png',Buffer.from(data,'base64'))
 }
 }finally{await b.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
