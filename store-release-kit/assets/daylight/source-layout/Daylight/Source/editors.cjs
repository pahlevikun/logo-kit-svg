const fs=require('fs'), path=require('path'), plan=require('./plan.json')
process.chdir(__dirname)
const app='AppStoreScreenshots',store='StoreShots'
const general={locales:['en'],locale:'en',orientation:'landscape'}
const appDoc={schemaVersion:3,appName:'Wellness Log',themeId:'clean-light',fontId:'template-default',connectedCanvas:true,device:'android-7',tabletOrientation:'landscape',appIcon:'/app-icon.png',...general,slidesByDevice:{}}
const studio={productName:'Wellness Log',paletteId:'lagoon',surface:'play-tablet-7',productIcon:'/app-icon.png',...general,scenesBySurface:{'ios-phone':[],'ios-tablet':[],'play-phone':[],'play-banner':[]}}
for(const folder of [app,store])fs.copyFileSync('Art/icon-512.png',folder+'/public/app-icon.png')
const titles=['Meds and\nwater','Check your\nlast dose','See your\ntrends','Share with\nPlus','Choose what\nto log']
for(const n of [7,10]){
 const w=n===7?1920:2560,h=w*9/16, surf='play-tablet-'+n,key='android-'+n
 const slides=appDoc.slidesByDevice[key]=[],scenes=studio.scenesBySurface[surf]=[]
 for(const {file,id} of plan.filter(v=>v.file.startsWith('tablet-'+n+'/'))){
  const capture='/captures/google/'+surf+'/en/'+path.basename(file),src='/screenshots/daylight/'+file
  for(const [target,source] of [[store+'/public'+capture,'../Google-Play/'+file],[app+'/public'+src,'../Gallery/'+file]]){
   fs.mkdirSync(path.dirname(target),{recursive:true})
   fs.copyFileSync(source,target)
  }
  slides.push({id:key+'-'+id,layout:'no-device',label:{},headline:{},screenshot:'',imageElements:[{id:'art-'+id,src,fit:'contain',transform:{x:0,y:0,width:w,height:h,zIndex:10}}]})
  scenes.push({id:surf+'-'+id,composition:'column',label:{en:'Wellness Log'},headline:{en:titles[id]},capture,dark:id%2===0,boxes:{screen:{x:w*(id%2?.03:.35),y:h*.19,width:w*.62,height:h*.62},copy:{x:w*(id%2?.68:.03),y:h*.31,width:w*.29,height:h*.38}}})
 }
}
for(const [file,obj] of [[app+'/app-store-screenshots.json',appDoc],[store+'/storeshots.project.json',studio]]) fs.writeFileSync(file,JSON.stringify(obj,null,2)+'\n')
