const path=require('node:path')
const root=path.resolve(__dirname,'../..')
const sharp=require(path.join(root,'Daylight/Source/AppStoreScreenshots/node_modules/sharp'))
const art=path.join(root,'Daylight/Artwork')
const targets=[
 ['iOS/App-Store-Creatives/Universal.png',5244,2950,1921,660,1402,962],
 ['iOS/App-Store-Creatives/Header.png',3840,1646,1097,493,1646,661],
 ['iOS/App-Store-Creatives/Search-Results.png',3840,2560,836,765,2168,1030],
]
async function main(){
 for(const [file,w,h,x,y,safeW,safeH] of targets){
  const size=Math.round(safeH*.84)
  const sprout=await sharp(path.join(art,'sprout.png')).resize(size).png().toBuffer()
  await sharp(await sharp(path.join(art,'morning.png')).resize(w,h,{fit:'cover'}).toBuffer())
   .composite([{input:sprout,left:Math.round(x+(safeW-size)/2),top:Math.round(y+(safeH-size)/2)}])
   .removeAlpha().png().toFile(path.join(__dirname,'..',file))
  console.log(file)
 }
 await sharp(path.join(art,'cover.png')).resize(1024,500,{fit:'cover',position:'north'}).removeAlpha().png()
  .toFile(path.join(__dirname,'../Android/Feature-Graphic.png'))
}
main().catch(error=>{console.error(error);process.exitCode=1})
