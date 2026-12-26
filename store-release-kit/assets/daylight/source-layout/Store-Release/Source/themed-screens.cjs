const fs=require('node:fs')
const path=require('node:path')
const {pathToFileURL}=require('node:url')
const pack=path.resolve(__dirname,'..')
const day=path.resolve(pack,'../Daylight')
const deps=path.join(day,'Source/AppStoreScreenshots/node_modules')
const {chromium}=require(deps+'/playwright')
const sharp=require(deps+'/sharp')
const groups=[
 ['iOS/iPhone-Duo/Outer','iOS/iPhone-Duo/Illustrated/Outer','duo'],
 ['iOS/iPhone-Duo/Inner-Landscape','iOS/iPhone-Duo/Illustrated/Inner-Landscape','duo'],
 ['iOS/iPad-13/Screenshots','iOS/iPad-13/Illustrated','ipad'],
 ...['Ultra-4','Series-12','Series-9','Series-6','Series-3'].map(n=>['iOS/Apple-Watch/'+n,'iOS/Apple-Watch/Illustrated/'+n,'watch']),
 ...['foldable','tablet-7','tablet-10','desktop'].map(n=>['Android/'+n,'Android/Illustrated/'+n,'android']),
]
function textFor(name,kind){
 if(kind==='watch')return ['Next dose,','at a glance.','medicine']
 if(name.includes('today'))return ['Meds and water,','side by side.','medicine']
 if(name.includes('water'))return ['Log a glass','of water.','water']
 if(name.includes('history'))return ['Check your','last dose.','medicine']
 if(name.includes('trends'))return ['See your week','at a glance.','trends']
 if(name.includes('report'))return ['Share a report','with Plus.','report']
 return ['Choose what','to track.','sun']
}
async function main(){
 const browser=await chromium.launch({channel:'chrome',args:['--allow-file-access-from-files','--disable-gpu']})
 try{
  for(const [source,target,kind] of groups){
   const page=await browser.newPage()
   try{
    await page.goto(pathToFileURL(path.join(day,'Source/motion.html')).href)
    await page.addScriptTag({path:path.join(__dirname,'device-film.js')})
    await page.addScriptTag({path:path.join(__dirname,'themed-screen.js')})
    await page.evaluate(()=>load({icon:'Art/icon-512.png'}))
    const items=fs.readdirSync(path.join(pack,source)).filter(f=>f.endsWith('.png')).sort()
    fs.mkdirSync(path.join(pack,target),{recursive:true})
    for(const [i,file] of items.entries()){
     const full=path.join(pack,source,file)
     const {width,height}=await sharp(full).metadata()
     const data=await page.evaluate(async ({url,width,height,lines,kind,i})=>{
      const shot=new Image();shot.src=url;await shot.decode()
      themedScreen(shot,width,height,lines,kind,i)
      return canvas.toDataURL('image/png').split(',')[1]
     },{url:pathToFileURL(full).href,width,height,lines:textFor(file,kind),kind,i})
     const img=sharp(Buffer.from(data,'base64'))
     const metadata=await img.metadata()
     if(metadata.width!==width||metadata.height!==height)throw Error('Size mismatch: '+file)
     const output=await img.removeAlpha().png().toBuffer()
     if(output.length>=8000000)throw Error('File too large: '+file)
     fs.writeFileSync(path.join(pack,target,file),output)
    }
    console.log(target,items.length)
   }finally{await page.close()}
  }
 }finally{await browser.close()}
}
main().catch(error=>{console.error(error);process.exitCode=1})
