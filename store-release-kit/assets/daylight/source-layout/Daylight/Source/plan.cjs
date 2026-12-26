const fs=require('node:fs'),path=require('node:path')
process.chdir(__dirname)
const shots=['01-today','02-history','03-trends','04-report','06-log']
const views=['square','open','square','open','outer']
const plan=['foldable','tablet-7','tablet-10','desktop'].flatMap(group=>shots.map((name,id)=>{
 const view=group==='foldable'?views[id]:group
 const src='Android/'+view+'/'+name+'.png'
 const file=group+'/'+name.replace('06-','05-')+(view!==group?'-'+view:'')+'.png'
 const dest='../Google-Play/'+file
 fs.mkdirSync(path.dirname(dest),{recursive:true})
 fs.copyFileSync(src,dest)
 return {file,src,id}
}))
fs.writeFileSync('plan.json',JSON.stringify(plan,null,2))
