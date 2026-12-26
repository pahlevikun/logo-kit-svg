function backdrop(w,h,t,colors){
  box(0,0,w,h,0,grad(...colors,h))
  for(let j=0;j<3;j++){
    c.beginPath();c.moveTo(0,h)
    for(let x=0;x<=w;x+=6)c.lineTo(x,h*(.83+j*.052)+h*.047*wave(x/w*7+t*.65+j))
    c.lineTo(w,h);c.closePath()
    c.fillStyle=['#0e6858','#198866','#4db27a'][j];c.fill()
  }
  for(let j=0;j<11;j++)glint((j*431+31)%w,h*(.13+(j*13%70)/100),5+j%3*2,'#b3e9aa')
}
function deviceScreen(img,x,y,width,tilt=0){
  const h=width*img.height/img.width
  at(x,y,1,tilt,()=>{
    c.shadowColor='#00160e90';c.shadowBlur=42;c.shadowOffsetY=17
    box(-width/2-10,-h/2-10,width+20,h+20,29,'#173d37')
    c.shadowColor='transparent'
    panel(img,[0,0,img.width,img.height],0,0,width,h,21)
  })
}
function wristScreen(img,x,y,width,tilt){
  const h=width*img.height/img.width
  at(x,y,1,tilt,()=>{
    box(-width*.315,-h*.94,width*.63,h*1.88,36,'#318071')
    for(let j=0;j<16;j++)box(-width*.27,-h*.88+h*.11*j,width*.54,7,3,'#4a9b87')
    box(width*.5,-h*.26,25,85,12,'#657e78')
    box(-width/2-12,-h/2-12,width+24,h+24,55,'#536a63')
    box(-width/2-6,-h/2-6,width+12,h+12,48,'#132c28')
    panel(img,[0,0,img.width,img.height],0,0,width,h,39)
  })
}
function unfoldScreen(img,x,y,width,progress){
  if(progress>=.998){
    deviceScreen(img,x,y,width)
    return
  }
  const h=width*img.height/img.width
  const fold=(1-progress)*.96
  const leaf=width/2*Math.cos(fold)
  const skew=h*.13*Math.sin(fold)
  for(const side of [-1,1]){
    c.save()
    c.translate(x,y)
    c.transform(leaf/(width/2),side*skew/(width/2),0,1,0,0)
    const offset=side<0?-width/2:0
    box(offset-6,-h/2-8,width/2+12,h+16,18,'#123a34')
    const start=side<0?0:img.width/2
    c.save()
    c.beginPath();c.roundRect(offset,-h/2,width/2,h,13);c.clip()
    c.drawImage(img,start,0,img.width/2,img.height,offset,-h/2,width/2,h)
    c.globalAlpha=.23*(1-progress)
    box(offset,-h/2,width/2,h,0,'#041e19')
    c.restore()
    c.restore()
  }
}
const palettes=[['#073c35','#102e30'],['#12564b','#134e51'],['#183e42','#103433'],['#134943','#092c30']]
function featureFrame({kind,index,t,duration,w,h,lines}){
  const tall=h>w
  backdrop(w,h,t,palettes[index%palettes.length])
  const p=smooth(t/.8)
  const close=index===4
  if(close){
    c.save()
    const s=Math.max(w/1920,h/1080)
    c.translate((w-1920*s)/2,(h-1080*s)/2);c.scale(s,s);meadow(t*.7);c.restore()
    const center=tall||!A.outer?w*.5:w*.32
    const icon=tall?h*.23:h*.27
    c.drawImage(A.icon,center-icon/2,h*.29-icon/2,icon,icon)
    type('Wellness Log',center,h*.52,w*(tall?.112:.068),ink,w*.92,false,'center')
    type('Find your rhythm.',center,h*.64,w*(tall?.069:.047),jade,w*.9,true,'center')
    if(!tall && A.outer)deviceScreen(A.outer,w*.76,h*.52,h*.39,-.06)
    return
  }
  const main=A['shot'+index]||A.shot0
  const cx=tall?w/2:w*.665,cy=tall?h*.585:h*.50
  const base=tall?w*.76:Math.min(w*.59,h*.80*main.width/main.height)
  const arch=w*(tall?.095:.056)
  const textX=tall?w/2:w*.057
  const textY=tall?h*.14:h*.40
  const align=tall?'center':'left'
  type(lines[0],textX,textY+20*(1-p),arch,paper,w*(tall?.92:.30),false,align)
  type(lines[1],textX,textY+arch*.98+20*(1-p),arch*.95,lime,w*(tall?.92:.30),true,align)
  if(index===0 && A.outer){
    const u=smooth((t-1.06)/1.5)
    if(u<1){
      c.save();c.globalAlpha=1-smooth(u/.42)
      deviceScreen(A.outer,cx-(tall?0:w*.065)*u,cy-17*u,base*(.58-.36*u),-.075*(1-u))
      c.restore()
    }
    if(u>.14){
      c.save();c.globalAlpha=smooth((u-.14)/.30)
      unfoldScreen(main,cx,cy,base*(.76+.24*u),u)
      c.restore()
    }
  }else if(kind==='watch') wristScreen(main,w*.715,h*.5+9*wave(t),h*.44,-.08+.035*p)
  else deviceScreen(main,cx,cy+19*(1-p)+4*wave(t),base,.025*(1-p))
  const ax=tall?w*.83:w*.27,ay=tall?h*.31:h*.72
  if(index===0)pill(ax,ay+38*(1-p),w*.00027,-.56+p*.23)
  if(index===1)drop(ax,ay-8*wave(t*2),w*.00031,.17)
  if(index===2)chart(ax,ay,w*.00025,-.1,t)
  if(index===3)report(ax,ay,w*.00026,.15)
  const edge=Math.min(.23,t/duration,(duration-t)/duration)
  if(edge<.12){
    c.save();c.globalAlpha=.82*(1-smooth(edge/.12))
    if(index!==0||t>.05)box(0,0,w,h,0,'#083e35')
    c.restore()
  }
}
