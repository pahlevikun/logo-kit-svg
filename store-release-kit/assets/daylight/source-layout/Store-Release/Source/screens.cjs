const fs=require('node:fs')
const path=require('node:path')
const sharp=require('../../Daylight/Source/AppStoreScreenshots/node_modules/sharp')
const pack=path.resolve(__dirname,'..')
const captures=path.join(__dirname,'Captures')
async function exportPng(file,folder,name,w,h){
 const dir=path.join(pack,'iOS',folder)
 fs.mkdirSync(dir,{recursive:true})
 let img=sharp(file)
 if(path.basename(file).startsWith('ipad-')){
  const patch={create:{width:440,height:39,channels:3,background:'#f6f3ef'}}
  const clean=await img.composite([{input:await sharp(patch).png().toBuffer(),left:332,top:15}]).png().toBuffer()
  img=sharp(clean)
 }
 const m=await img.metadata()
 if(Math.abs(m.width/m.height-w/h)>.045)throw Error('Aspect ratio mismatch: '+file)
 await img.resize(w,h,{fit:'contain',background:'#22221b'}).removeAlpha().png().toFile(path.join(dir,name))
}
async function main(){
 const previous=path.join(pack,'../App-Store')
 for(const file of fs.readdirSync(previous).filter(name=>/^0.*\.png$/.test(name))){
  for(const [w,h] of [[1179,2556],[1206,2622]]){
   await exportPng(path.join(previous,file),'iPhone-Medium/'+w+'x'+h,file,w,h)
  }
 }
 for(const [device,source,w,h] of [
  ['Ultra-4','watch-ultra',422,514],['Series-12','watch-series12',416,496],
  ['Series-9','watch-series12',396,484],['Series-6','watch-series12',368,448],
  ['Series-3','watch-series12',312,390]
 ]){
  // Legacy Store sizes are derived from the native Series 12 reference.
  await exportPng(path.join(captures,source+'-today.png'),'Apple-Watch/'+device,'01-dose-water.png',w,h)
 }
 const groups=[['ipad','iPad-13/Screenshots',2064,2752],['duo-outer','iPhone-Duo/Outer',1398,2034],
 ['duo-inner','iPhone-Duo/Inner',2007,2853],['duo-inner-wide','iPhone-Duo/Inner-Landscape',2853,2007]]
 for(const [prefix,folder,w,h] of groups){
  for(const [i,scene] of ['today','water','trends','report'].entries()){
   const input=path.join(captures,prefix+'-'+scene+'.png')
   if(fs.existsSync(input) && fs.existsSync(input+'.verified'))await exportPng(input,folder,String(i+1).padStart(2,'0')+'-'+scene+'.png',w,h)
  }
 }
}
main().catch(err=>{console.error(err);process.exitCode=1})
