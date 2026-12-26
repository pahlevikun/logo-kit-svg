const fs=require('node:fs')
const path=require('node:path')
const sharp=require('../../Daylight/Source/AppStoreScreenshots/node_modules/sharp')
const pack=path.resolve(__dirname,'..')
const editor=path.resolve(pack,'../Daylight/Source/AppStoreScreenshots')
const store=path.resolve(pack,'../Daylight/Source/StoreShots')
const copy=(src,target)=>{
 fs.mkdirSync(path.dirname(target),{recursive:true})
 fs.copyFileSync(src,target)
}
const write=(filename,doc)=>fs.writeFileSync(filename,JSON.stringify(doc,null,2)+'\n')
async function main(){
 const appFile=path.join(editor,'app-store-screenshots.json')
 const app=JSON.parse(fs.readFileSync(appFile))
 const slots={
 iphone:['iOS/iPhone-Medium/1206x2622',1320,2868],
 ipad:['iOS/iPad-13/Illustrated',2064,2752],
 'duo-outer':['iOS/iPhone-Duo/Illustrated/Outer',1398,2034],
 'duo-inner-landscape':['iOS/iPhone-Duo/Illustrated/Inner-Landscape',2853,2007],
 'duo-inner':['iOS/iPhone-Duo/Inner',2007,2853],
 watchos:['iOS/Apple-Watch/Illustrated/Ultra-4',422,514],
 'creative-universal':['iOS/App-Store-Creatives/Universal.png',5244,2950],
 'creative-header':['iOS/App-Store-Creatives/Header.png',3840,1646],
 'creative-search':['iOS/App-Store-Creatives/Search-Results.png',3840,2560],
 'android-7':['Android/Illustrated/tablet-7',1920,1080],
 'android-10':['Android/Illustrated/tablet-10',2560,1440],
 android:['Android/Phone',1080,1920],
 'feature-graphic':['Android/Feature-Graphic.png',1024,500],
 }
 for(const [device,[rel,w,h]] of Object.entries(slots)){
  const src=path.join(pack,rel)
  if(!fs.existsSync(src))continue
  const files=fs.statSync(src).isDirectory()?fs.readdirSync(src).filter(name=>name.endsWith('.png')).map(name=>path.join(src,name)):[src]
  if(!files.length)continue
  app.slidesByDevice[device]=files.map((file,index)=>{
   const image='/screenshots/store-release/'+device+'/'+path.basename(file)
   copy(file,path.join(editor,'public',image))
   return {id:'release-'+device+'-'+index,layout:'no-device',label:{},headline:{},screenshot:'',
    imageElements:[{id:'art',src:image,fit:'contain',transform:{x:0,y:0,width:w,height:h,zIndex:200}}]}
  })
 }
 write(appFile,app)
 const storeFile=path.join(store,'storeshots.project.json')
 const doc=JSON.parse(fs.readFileSync(storeFile))
 const captureDir=path.resolve(pack,'../Daylight/Source/Android/outer')
 const shots=['01-today','02-history','05-drink','03-trends','04-report']
 const copyLines=['One day,\none log','Check your\nlast dose','Log water\nin one tap','See your\ntrends','Share a report\nwith Plus']
 doc.scenesBySurface['play-phone']=shots.map((shot,i)=>{
  const capture='/captures/google/play-phone/en/'+shot+'.png'
  copy(path.join(captureDir,shot+'.png'),path.join(store,'public',capture))
  return {id:'release-phone-'+i,composition:['beacon','canopy','plinth','beacon','canopy'][i],label:{en:'Wellness Log'},headline:{en:copyLines[i]},capture,dark:i%2===0}
 })
 doc.scenesBySurface['play-banner']=[{id:'release-banner',composition:'marquee',label:{en:'Wellness Log'},headline:{en:'Find your rhythm.'},capture:''}]
 write(storeFile,doc)
}
main().catch(error=>{console.error(error);process.exitCode=1})
