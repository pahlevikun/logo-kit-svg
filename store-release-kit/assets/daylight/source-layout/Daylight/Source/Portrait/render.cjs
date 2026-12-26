const fs = require('node:fs')
const os = require('node:os')
const path = require('node:path')
const { pathToFileURL } = require('node:url')
const { execFileSync } = require('node:child_process')
const { chromium } = require('../AppStoreScreenshots/node_modules/playwright')
const sharp = require('../AppStoreScreenshots/node_modules/sharp')
const scenes = require('./scenes.cjs')
const day = path.resolve(__dirname, '../..')
const source = path.join(day, 'Source')
const renderInput = process.argv[2]
const output = process.argv[3]
if (!renderInput || !output) throw Error('Usage: node render.cjs CAPTURE.mov OUTPUT.mp4')
const audioFile = path.join(day, 'App-Store/Wellness-Log-App-Preview-Daylight-EN.mp4')
const scratch = fs.mkdtempSync(path.join(os.tmpdir(), 'wl-portrait-'))
const fps = 30
const total = 900
let prior = 0
const lengths = scenes.map((s,i) => {
  const end = i === scenes.length - 1 ? total : Math.round(scenes.slice(0,i+1).reduce((sum,v)=>sum+v.seconds,0)*fps)
  const len = end - prior
  prior = end
  return len
})
const run = (...args) => execFileSync('ffmpeg',['-v','error','-y',...args],{stdio:'inherit'})
async function main(){

 const layers = []
 let n=0
 try{
  for(const [i,scene] of scenes.entries()){
   const frames = lengths[i]
   const shots = path.join(scratch,'ios-'+i)
   if(scene.source !== undefined){
    fs.mkdirSync(shots)
    run('-i',scene.capture ? path.join(__dirname,scene.capture) : renderInput,'-an','-vf',`fps=18,trim=start=${scene.source}:end=${scene.source+scene.sourceLength},setpts=PTS-STARTPTS,scale=666:-2`,'-q:v','3',path.join(shots,'%03d.jpg'))
   }
   const shotFiles = scene.source === undefined ? [] : fs.readdirSync(shots).sort()
   if(scene.source !== undefined && !shotFiles.length) throw Error('Missing iOS footage for scene '+i)
   const outgoing = n ? pathToFileURL(path.join(scratch,String(n-1).padStart(4,'0')+'.jpg')).href : ''
   const browser = await chromium.launch({channel:'chrome',args:['--allow-file-access-from-files','--disable-gpu']})
   const p = await browser.newPage()
   try{
    await p.goto(pathToFileURL(path.join(source,'motion.html')).href)
    await p.addScriptTag({path:path.join(__dirname,'portrait.js')})
    await p.evaluate(async ({files,outgoing})=>{
     await load(files)
     canvas.width=886
     canvas.height=1920
     window.cam = new Image()
     window.prior = outgoing ? new Image() : null
     if(prior){prior.src=outgoing;await prior.decode()}
    },{files:{icon:'Art/icon-512.png'},outgoing})
    let previous
    for(let f=0;f<frames;f++){
     const shotIndex=Math.min(shotFiles.length-1,Math.floor(f/fps*18))
     const take=shotIndex>=0 && shotIndex!==previous ? pathToFileURL(path.join(shots,shotFiles[shotIndex])).href : ''
     previous=shotIndex
     const data=await p.evaluate(async ({scene,t,take,direction})=>{
      if(take){
        cam.src=take
        await cam.decode()
      }
      portraitTransition(scene,t,cam,prior,direction)
      return canvas.toDataURL('image/jpeg',.955).split(',')[1]
     },{scene,t:f/fps,take,direction:i%2?1:-1})
     const buffer=Buffer.from(data,'base64')
     fs.writeFileSync(path.join(scratch,String(n++).padStart(4,'0')+'.jpg'),buffer)
     if(f===Math.floor(Math.min(frames-1,35))){
      layers.push({input:await sharp(buffer).resize(180).jpeg().toBuffer(),left:i*180,top:0})
     }
    }
   } finally { await browser.close() }
   console.log('Scene', i+1, 'of', scenes.length)
  }
  if(n!==total) throw Error('Wrong frame count: '+n)
  await sharp({create:{width:180*scenes.length,height:390,channels:3,background:'#f2f4e9'}}).composite(layers).jpeg({quality:90}).toFile(output.replace(/\.mp4$/,'-Storyboard.jpg'))
  run('-framerate','30','-i',path.join(scratch,'%04d.jpg'),'-i',audioFile,
      '-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
      '-c:v','libx264','-profile:v','high','-level:v','4.0','-preset','veryfast',
      '-b:v','11M','-maxrate','12M','-bufsize','24M',
      '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
      '-c:a','copy','-movflags','+faststart',output)
 } finally {
  fs.rmSync(scratch,{recursive:true,force:true})
 }
}
main().catch(e=>{console.error(e);process.exitCode=1})
