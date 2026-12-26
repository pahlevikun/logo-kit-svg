const {chromium}=require('./AppStoreScreenshots/node_modules/playwright')
const sharp=require('./AppStoreScreenshots/node_modules/sharp')
const fs=require('fs'),{pathToFileURL}=require('url'),{resolve}=require('path')
process.chdir(__dirname)
const files={phone:'Android/outer/01-today.png',icon:'Art/icon-512.png',mark:'Art/mark.svg',sprout:'Art/tunas-mark.svg',watch:'Art/watch.png',car:'Art/car.png'}
const mode=process.argv[2]||'test'
async function main(){
 const yt=mode==='YouTube', dur=yt?36:30
 if(yt||mode==='Google-Play'){
 const dir=process.argv[3]
 if(!dir){
 const temp=fs.mkdtempSync(require('path').join(require('os').tmpdir(),'wl-render-'))
 const exec=require('child_process').execFileSync
 try{
 for(let f=0;f<dur*30;f+=270)exec(process.execPath,[__filename,mode,temp,String(f)],{stdio:'inherit'})
 const target='../Voice-Edit/Wellness-Log-'+mode+'-EN.mp4'
 exec('ffmpeg',['-hide_banner','-loglevel','error','-y','-framerate','30','-i',temp+'/%04d.jpg','-i','../Voice-Edit/Work/'+mode+'.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-preset','veryfast','-crf','15','-profile:v','high','-g','60','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart',temp+'/output.mp4'],{stdio:'inherit'})
 const frames=exec('ffprobe',['-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',temp+'/output.mp4'])
 if(parseInt(frames)!==dur*30) throw Error('frame count')
 fs.copyFileSync(temp+'/output.mp4',target)
 }finally{fs.rmSync(temp,{recursive:true,force:true})}
 return
 }
 }
 const b=await chromium.launch({channel:'chrome',args:['--allow-file-access-from-files','--disable-gpu']})
 try{
 let page=await b.newPage()
 page.on('pageerror',console.error)
 await page.goto(pathToFileURL(resolve('phone-motion.html')).href)
 if(mode==='store'){
 const plan=JSON.parse(fs.readFileSync('plan.json'))
 for(let row of plan) files[row.file]=row.src
 await page.evaluate(files=>load(files),files)
 for(let row of plan){
 const data=await page.evaluate(r=>{storeArt(r);return canvas.toDataURL().split(',')[1]},row)
 let output='../Gallery/'+row.file
 fs.mkdirSync(require('path').dirname(output),{recursive:true})
 await sharp(Buffer.from(data,'base64')).removeAlpha().png().toFile(output)
 }
 return
 }
 for(let file of fs.readdirSync('Android/film'))files[file.split('-')[0]]='Android/film/'+file
 await page.evaluate(files=>load(files),files)
 const frame=async(t,y)=>Buffer.from(await page.evaluate(([t,y])=>{film(t,y);return canvas.toDataURL('image/jpeg',.976).split(',')[1]},[t,y]),'base64')
 if(mode==='test'){
 let layers=[]
 for(const [i,t] of [0.55,2,3.8,6.4,7.7,9.5,12.4,15.6,18.6,21.4,24.8,27.8,30,32.6,35.8].entries())layers.push({input:await sharp(await frame(t,true)).resize(460).png().toBuffer(),left:i%3*460,top:Math.floor(i/3)*259})
 await sharp({create:{width:1380,height:1295,channels:3,background:'white'}}).composite(layers).jpeg({quality:95}).toFile('../Voice-Edit/Storyboard.jpg')
 return
 }
 const start=Number(process.argv[4])
 for(let f=start;f<Math.min(start+270,dur*30);f++){
 fs.writeFileSync(process.argv[3]+'/'+String(f).padStart(4,'0')+'.jpg',await frame(f/30,yt))
 if(f%90===0)console.log(mode,f)
 }
 }finally{await b.close()}
}
main().catch(e=>{console.error(e);process.exit(1)})
