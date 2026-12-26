const fs=require('node:fs')
const path=require('node:path')
const assert=require('node:assert/strict')
const {execFileSync:run}=require('node:child_process')
const root=path.resolve(__dirname,'..')
const files=[
 ['iOS/iPhone-Duo/App-Preview/Wellness-Log-iPhone-Duo-Daylight-EN.mp4',1920,886,30],
 ['iOS/iPad-13/App-Preview/Wellness-Log-iPad-13-Daylight-EN.mp4',1200,1600,30],
 ['iOS/Apple-Watch/Marketing/Wellness-Log-Apple-Watch-Daylight-EN.mp4',1080,1080,18],
 ['Android/Video/Wellness-Log-Foldable-Daylight-EN.mp4',1920,1080,30]
]
const reference=path.resolve(root,'../Daylight/App-Store/Wellness-Log-App-Preview-Daylight-EN.mp4')
const hash=file=>run('ffmpeg',['-v','error','-i',file,'-map','0:a:0','-c:a','copy','-f','md5','-']).toString()
const original=hash(reference)
for(const [file,w,h,duration] of files){
 const full=path.join(root,file)
 const [v,a]=JSON.parse(run('ffprobe',['-v','error','-show_streams','-of','json',full])).streams
 assert.deepEqual([v.width,v.height,v.r_frame_rate,+v.nb_frames,+v.duration,v.pix_fmt],[w,h,'24/1',duration*24,duration,'yuv420p'])
 assert(a.codec_name==='aac'&&a.channels===2&&Math.abs(+a.duration-duration)<.04)
 if(duration===30)assert.equal(hash(full),original,file)
 run('ffmpeg',['-v','error','-xerror','-i',full,'-f','null','-'])
 if(duration===30)fs.copyFileSync(reference.replace(/\.mp4$/,'.srt'),full.replace(/\.mp4$/,'.srt'))
 console.log(file,w,h,duration)
}
