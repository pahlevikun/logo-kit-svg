const fs=require('node:fs')
const path=require('node:path')
const assert=require('node:assert/strict')
const {execFileSync}=require('node:child_process')
const sharp=require('../../Daylight/Source/AppStoreScreenshots/node_modules/sharp')
const pack=path.resolve(__dirname,'..')
const sizes={
 'iOS/iPhone-Medium/1179x2556':[[1179,2556]],
 'iOS/iPhone-Medium/1206x2622':[[1206,2622]],
 'iOS/iPhone-Duo/Outer':[[1398,2034]],'iOS/iPhone-Duo/Inner':[[2007,2853]],
 'iOS/iPhone-Duo/Inner-Landscape':[[2853,2007]],'iOS/iPad-13/Screenshots':[[2064,2752]],
 'iOS/Apple-Watch/Ultra-4':[[422,514]],'iOS/Apple-Watch/Series-12':[[416,496]],
 'iOS/Apple-Watch/Series-9':[[396,484]],'iOS/Apple-Watch/Series-6':[[368,448]],'iOS/Apple-Watch/Series-3':[[312,390]],
 'Android/Phone':[[1080,1920]],'Android/tablet-7':[[1920,1080]],'Android/tablet-10':[[2560,1440]],
 'Android/foldable':[[1600,1600],[1920,1440],[1200,1920]],'Android/desktop':[[2560,1440]],
}
const fixed={
 'iOS/App-Store-Creatives/Universal.png':[5244,2950],
 'iOS/App-Store-Creatives/Header.png':[3840,1646],
 'iOS/App-Store-Creatives/Search-Results.png':[3840,2560],
 'Android/Feature-Graphic.png':[1024,500],
}
const report=[]
async function image(file,accepted){
 const full=path.join(pack,file)
 const m=await sharp(full).metadata()
 assert(accepted.some(([w,h])=>w===m.width&&h===m.height),file)
 assert(!m.hasAlpha,file)
 const bytes=fs.statSync(full).size
 if(file.startsWith('Android'))assert(bytes<8000000,file)
 report.push({file,w:m.width,h:m.height,bytes})
 return m.width+'x'+m.height
}
;(async()=>{
 for(const [dir,accepted] of Object.entries(sizes)){
  const local=path.join(pack,dir)
  if(!fs.existsSync(local))continue
  const files=fs.readdirSync(local).filter(f=>f.endsWith('.png'))
  const found=new Set()
  for(const name of files)found.add(await image(dir+'/'+name,accepted))
  if(dir.startsWith('Android')){
   assert(files.length>= (dir.endsWith('desktop')?4:dir.endsWith('foldable')?3:2)&&files.length<=8,dir)
   assert.equal(found.size,accepted.length)
  }
 }
 for(const [dir,accepted] of Object.entries(sizes)){
  const themed=dir.startsWith('Android')?dir.replace('Android/','Android/Illustrated/'):
    dir.includes('/Screenshots')?dir.replace('/Screenshots','/Illustrated'):
    dir.replace(/\/(Outer|Inner-Landscape|Ultra-4|Series-[0-9]+)$/,'/Illustrated/$1')
  if(themed===dir||!fs.existsSync(path.join(pack,themed)))continue
  for(const file of fs.readdirSync(path.join(pack,themed)).filter(name=>name.endsWith('.png')))await image(themed+'/'+file,accepted)
 }
 for(const [file,size] of Object.entries(fixed))await image(file,[size])
 for(const folder of ['iOS','Android']){
  for(const file of fs.readdirSync(path.join(pack,folder),{recursive:true}).filter(f=>f.endsWith('.mp4'))){
   const relative=folder+'/'+file,full=path.join(pack,relative)
   const info=JSON.parse(execFileSync('ffprobe',['-v','error','-show_streams','-of','json',full]))
   const v=info.streams.find(s=>s.codec_type==='video')
   const a=info.streams.find(s=>s.codec_type==='audio')
   assert(v.codec_name==='h264'&&a.channels===2)
   const valid=folder==='Android'?[1920,1080]:relative.includes('/iPad-13/')?[1200,1600]:relative.includes('/Apple-Watch/Marketing/')?[1080,1080]:relative.includes('iPhone-Duo-Daylight')?[1920,886]:[886,1920]
   assert.deepEqual([v.width,v.height],valid,relative)
   execFileSync('ffmpeg',['-v','error','-xerror','-i',full,'-f','null','-'])
   report.push({file:relative,w:v.width,h:v.height,duration:+v.duration})
  }
 }
 fs.writeFileSync(path.join(pack,'manifest.json'),JSON.stringify(report,null,2)+'\n')
 console.log(report.length,'verified assets')
})().catch(err=>{console.error(err);process.exitCode=1})
