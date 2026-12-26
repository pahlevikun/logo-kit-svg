const assert=require('node:assert/strict'), fs=require('node:fs'),{execFileSync:run}=require('node:child_process')
const sharp=require('./AppStoreScreenshots/node_modules/sharp')
const rows=require('./plan.json')
process.chdir(__dirname+'/..')
async function check(){
 const groups={foldable:{square:[1600,1600],open:[1920,1440],outer:[1200,1920]},'tablet-7':[1920,1080],'tablet-10':[2560,1440],desktop:[2560,1440]}
 for(const group of Object.keys(groups)) assert.equal(rows.filter(r=>r.file.startsWith(group+'/')).length,5)
 assert.equal(new Set(rows.map(r=>r.file)).size,20)
 for(const view of Object.keys(groups.foldable))assert(rows.some(r=>r.file.endsWith('-'+view+'.png')))
 for(const [dir,name] of [['Google-Play','Screenshots'],['Gallery','Gallery']]){
 let max=0
 for(const {file,src} of rows){
 const group=file.split('/')[0],size=group==='foldable'?groups.foldable[src.split('/')[1]]:groups[group]
 const dest=dir+'/'+file, data=fs.readFileSync(dest),img=sharp(data),info=await img.metadata()
 assert.deepEqual([info.width,info.height],size)
 assert.equal(info.format,'png')
 assert(data.length<8000000)
 max=Math.max(max,data.length)
 if(dir==='Google-Play'){
 const native=sharp('Source/'+src)
 assert((await native.stats()).isOpaque)
 const pixels=await native.removeAlpha().raw().toBuffer()
 if(info.hasAlpha)await sharp(data).removeAlpha().png().toFile(dest)
 assert(pixels.equals(await sharp(dest).raw().toBuffer()))
 }
 assert.equal((await sharp(dest).metadata()).channels,3)
 }
 const zip='../Wellness-Log-'+name+'.zip'
 run('zip',['-q','-X',zip,...rows.map(r=>r.file)],{cwd:dir})
 run('unzip',['-tq',zip],{cwd:dir})
 assert.equal(run('unzip',['-Z1',zip],{cwd:dir}).toString().trim().split('\n').length,20)
 console.log(dir,rows.length,'PNG, largest input',max)
 }
 for(const [key,duration] of [['Google-Play',30],['YouTube',36]]){
 const file='Wellness-Log-'+key+'-EN.mp4'
 const [v,a]=JSON.parse(run('ffprobe',['-v','error','-of','json','-show_streams',file])).streams
 assert.deepEqual([v.codec_name,v.width,v.height,v.pix_fmt,v.r_frame_rate,+v.nb_frames,+v.duration],['h264',1920,1080,'yuv420p','30/1',duration*30,duration])
 assert.deepEqual([a.codec_name,+a.sample_rate,a.channels,+a.duration],['aac',48000,2,duration])
 run('ffmpeg',['-xerror','-v','error','-i',file,'-f','null','-'])
 console.log(file,v.nb_frames,'frames, decoded OK')
 }
}
check().catch(e=>{console.error(e);process.exitCode=1})
