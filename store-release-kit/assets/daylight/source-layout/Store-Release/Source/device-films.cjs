const fs=require('node:fs')
const os=require('node:os')
const path=require('node:path')
const {execFileSync}=require('node:child_process')
const {pathToFileURL}=require('node:url')
const pack=path.resolve(__dirname,'..')
const day=path.resolve(pack,'../Daylight')
const {chromium}=require(path.join(day,'Source/AppStoreScreenshots/node_modules/playwright'))
const sharp=require(path.join(day,'Source/AppStoreScreenshots/node_modules/sharp'))
const ios=path.join(pack,'iOS')
const android=path.join(pack,'Android')
const files=(base,items)=>items.map(f=>path.join(base,f+'.png'))
const typical=['01-today','02-water','03-trends','04-report']
const specs={
 duo:{w:1920,h:886,outer:path.join(ios,'iPhone-Duo/Outer/01-today.png'),screens:files(path.join(ios,'iPhone-Duo/Inner-Landscape'),typical),out:'iOS/iPhone-Duo/App-Preview/Wellness-Log-iPhone-Duo-Daylight-EN.mp4'},
 ipad:{w:1200,h:1600,screens:files(path.join(ios,'iPad-13/Screenshots'),typical),out:'iOS/iPad-13/App-Preview/Wellness-Log-iPad-13-Daylight-EN.mp4'},
 watch:{w:1080,h:1080,screens:files(path.join(ios,'Apple-Watch/Ultra-4'),['01-dose-water']),out:'iOS/Apple-Watch/Marketing/Wellness-Log-Apple-Watch-Daylight-EN.mp4'},
 foldable:{w:1920,h:1080,outer:path.join(android,'foldable/05-log-outer.png'),screens:files(path.join(android,'foldable'),['01-today-square','02-history-open','03-trends-square','04-report-open']),out:'Android/Video/Wellness-Log-Foldable-Daylight-EN.mp4'},
}
const defaultCopy=[['One day.','One clear view.'],['Water,','one tap away.'],['See your','week unfold.'],['Share a report','with Plus.']]
const copy={
 duo:[['At a glance.','Then open up.'],...defaultCopy.slice(1)],
 foldable:[['Open up','your daily log.'],['Check your','last dose.'],...defaultCopy.slice(2)],
 watch:[['Your next dose.','At a glance.'],['Your water goal.','On your wrist.']]
}
const fps=24
const run=(...args)=>execFileSync('ffmpeg',['-v','error','-y',...args],{stdio:'inherit'})
async function main(kind){
 const spec=specs[kind]
 if(!spec)throw Error('Unknown device '+kind)
 const folder=path.join(pack,path.dirname(spec.out))
 fs.mkdirSync(folder,{recursive:true})
 const scratch=fs.mkdtempSync(path.join(os.tmpdir(),'wellness-device-'))
 try{
  const beats=kind==='watch'?[[0,6],[1,6],[4,6]]:[[0,10.8],[1,5.4],[2,3.4],[3,5.5],[4,4.9]]
  const shots=spec.screens.map((file,i)=>['shot'+i,pathToFileURL(file).href])
  const inputs=Object.fromEntries([['icon','Art/icon-512.png'],...shots])
  if(spec.outer)inputs.outer=pathToFileURL(spec.outer).href
  const tiles=[]
  let elapsed=0,start=0
  for(const [index,duration] of beats){
   const end=Math.round((elapsed+duration)*fps)
   const browser=await chromium.launch({channel:'chrome',args:['--allow-file-access-from-files','--disable-gpu']})
   try{
    const page=await browser.newPage()
    await page.goto(pathToFileURL(path.join(day,'Source/motion.html')).href)
    await page.addScriptTag({path:path.join(__dirname,'device-film.js')})
    await page.evaluate(async ({inputs,w,h})=>{await load(inputs);canvas.width=w;canvas.height=h},{inputs,w:spec.w,h:spec.h})
    for(let f=start;f<end;f++){
     const options={kind,index,t:(f-start)/fps,duration,w:spec.w,h:spec.h,lines:(copy[kind]||defaultCopy)[index]}
     const jpeg=await page.evaluate(options=>{featureFrame(options);return canvas.toDataURL('image/jpeg',.955).split(',')[1]},options)
     const buf=Buffer.from(jpeg,'base64')
     fs.writeFileSync(path.join(scratch,String(f).padStart(4,'0')+'.jpg'),buf)
     if(f-start===Math.round(fps*Math.min(index===0?3.35:1.5,duration/2)))tiles.push(await sharp(buf).resize(240,195,{fit:'contain',background:'#073c35'}).jpeg().toBuffer())
    }
   }finally{await browser.close()}
   start=end
   elapsed+=duration
   console.log(kind,index)
  }
  const master=kind==='watch'?path.join(day,'Source/Audio/score-original.wav'):path.join(day,'App-Store/Wellness-Log-App-Preview-Daylight-EN.mp4')
  const audio=kind==='watch'?['-af','volume=-6dB,afade=t=out:st=16.7:d=1.3','-c:a','aac','-b:a','256k']:['-c:a','copy']
  const output=path.join(pack,spec.out)
  run('-framerate',String(fps),'-i',path.join(scratch,'%04d.jpg'),'-i',master,'-t',String(elapsed),
      '-map','0:v:0','-map','1:a:0','-vf','scale=out_range=tv:out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-pix_fmt','yuv420p','-profile:v','high','-level:v','4.0','-preset','veryfast',
      '-b:v','11M','-maxrate','12M','-bufsize','24M',...audio,'-movflags','+faststart',output)
  const board=output.replace(/\.mp4$/,'-Storyboard.jpg')
  await sharp({create:{width:240*tiles.length,height:195,channels:3,background:'#073c35'}})
   .composite(tiles.map((input,i)=>({input,left:i*240,top:0}))).jpeg({quality:91}).toFile(board)
 }finally{fs.rmSync(scratch,{recursive:true,force:true})}
}
main(process.argv[2]).catch(error=>{console.error(error);process.exitCode=1})
