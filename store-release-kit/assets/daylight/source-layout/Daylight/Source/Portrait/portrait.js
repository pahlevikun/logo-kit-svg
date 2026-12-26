// Loaded over the Daylight canvas to reuse its illustrations and typography.
function portraitWaves(t, level, step, colors){
  for (const [i,color] of colors.entries()){
    const y=level + i*step
    c.beginPath()
    c.moveTo(0,y)
    for (let x=0; x<=canvas.width; x+=2){
      c.lineTo(x,y + 47*wave(x/175+t*.8+i*.8) + 19*wave(x/71-t+i))
    }
    c.lineTo(canvas.width,canvas.height)
    c.lineTo(0,canvas.height)
    c.closePath()
    c.fillStyle=color
    c.fill()
  }
}
function tapMark(t, target, width, height){
  const age = t-target.time
  if(age < -.62 || age > .65) return
  const px = (target.x-.5)*width
  const py = (target.y-.5)*height
  const rx = target.w*width/2
  const ry = target.h*height/2
  const draw = smooth((age+.62)/.49)
  const fade = 1-smooth((age-.29)/.36)
  c.save()
  c.globalAlpha=fade
  c.translate(px,py)
  c.rotate(-.035)
  c.beginPath()
  c.ellipse(0,0,rx,ry,0,Math.PI*.79, Math.PI*.79+tau*Math.max(.002,draw))
  c.lineCap='round'
  c.lineWidth=5
  c.strokeStyle='#c6343d'
  c.stroke()
  c.restore()
  if(age<-.28) return
  const press = 1-.24*Math.exp(-((age+.018)**2)/.004)
  const arrive = smooth((age+.28)/.28)
  at(px+8+(1-arrive)*105,py+8+(1-arrive)*107,press,0,()=>{
    c.save()
    c.globalAlpha=fade*arrive
    if(age>=0){
      c.beginPath()
      c.arc(0,0,10+66*ease(age/.65),0,tau)
      c.strokeStyle='#c6343d'
      c.lineWidth=3
      c.stroke()
    }
    line('M0 0 L44 21 L24 26 L18 45 Z',paper,8)
    path('M0 0 L44 21 L24 26 L18 45 Z',ink)
    c.restore()
  })
}
function medicineLift(t, hit){
  const rise = t - hit
  for(const [i,start] of [0,.14,.29].entries()){
    const a=rise-start
    if(a<0 || a>1.55) continue
    const p=smooth(a/1.55)
    const x=370+(i-1)*32+(i===1?-247:390)*p
    const y=1070-(710-i*115)*p
    c.save()
    c.globalAlpha=smooth(a/.13)*(1-smooth((a-1.18)/.37))
    pill(x,y,.13+.27*wave(p*Math.PI/2),-.45+(i-1)*.35+5.3*p)
    glint(x+31,y+44,18, i===1?paper:lime)
    c.restore()
  }
}
function portraitTransition(scene, t, image, outgoing, direction){
  if(!outgoing || t>=.68){
    portraitFrame(scene,t,image)
    return
  }
  const p=smooth(t/.68)
  const originX=direction===1?760:126
  const originY=scene.lines?1190:1640
  c.drawImage(outgoing,-p*direction*13,-p*7,canvas.width+p*26,canvas.height+p*15)
  if(p===0) return
  const r=2360*p
  c.save()
  c.translate(originX,originY)
  c.scale(r,r)
  const shape=new Path2D('M-1 0 C-.95 -.62 -.49 -1 .03 -.96 C.59 -.95 1 -.57 1 .02 C1.02 .64 .48 1 -.07 .99 C-.68 1 -1 .6 -1 0Z')
  c.clip(shape)
  c.scale(1/r,1/r)
  c.translate(-originX,-originY)
  portraitFrame(scene,t,image)
  c.restore()
  if(p<.96){
    c.save()
    c.globalAlpha=.22*wave(Math.PI*p)
    at(originX,originY,r,0,()=>{
      c.lineWidth=6/r
      c.strokeStyle=paper
      c.stroke(shape)
    })
    c.restore()
  }
}
function portraitFrame(scene, t, image) {
  const w = canvas.width, h = canvas.height
  const enter = smooth(t / .52)
  const dark = scene.art === 'medicine' || scene.art === 'report'
  const fg = dark ? paper : ink
  const accent = dark ? lime : '#087553'
  if (!scene.lines) {
    c.save()
    c.translate(-483, 0)
    c.scale(.96, h / 1080)
    meadow(t * .78)
    c.restore()
    const p = ease(t / .82)
    at(443, 550 - 40 * wave(t * 2) + (1-p) * 180, .86 + .14*p, -.07 * wave(t * 2), () => {
      c.drawImage(A.icon, -155, -155, 310, 310)
    })
    type('Wellness Log', 443, 940 + 62 * (1-p), 102, ink, 800, false, 'center')
    type('Find your rhythm.', 443, 1060 + 44 * (1-p), 70, '#08694e', 762, true, 'center')
    return
  }

  box(0, 0, w, h, 0, grad(...scene.colors, h))
  portraitWaves(t, 1375, 147, dark ? ['#197f67', '#1da476', '#07745a'] : ['#84deba','#5dcda8','#39ad93'])

  const labelY = 113
  brand(313, labelY, .64, fg)
  type(scene.lines[0], 443, 261 + 24*(1-enter), 91, fg, 800, false, 'center')
  type(scene.lines[1], 443, 355 + 30*(1-enter), 86, accent, 800, true, 'center')

  const x = 443, y = 1117 + 3*wave(t*1.2)
  const width = 616
  const height = width / (1320 / 2868)
  c.save()
  c.translate(x, y)
  c.shadowColor = '#00382942'
  c.shadowBlur = 28
  c.shadowOffsetY = 14
  box(-width/2-13,-height/2-13,width+26,height+26,69,'#153e36')
  c.shadowColor = 'transparent'
  panel(image,[0,0,image.naturalWidth,image.naturalHeight],0,0,width,height,56)
  c.save()
  c.beginPath()
  c.roundRect(-width/2,-height/2,width,height,56)
  c.clip()
  c.imageSmoothingEnabled=false
  c.drawImage(image,Math.round(image.naturalWidth*.372),Math.round(image.naturalHeight*.042),3,Math.round(image.naturalHeight*.014),
     -width/2,-height/2+height*.0377,width*.365,height*.0146)
  c.restore()
  if(scene.tap) tapMark(t,scene.tap,width,height)
  c.restore()

  const bump = 12*wave(t*2.4)
  if(scene.art === 'medicine') {
    pill(760,451+bump,.34,-.62)
    drop(100,1470-bump,.30,-.24)
    if(scene.tap) medicineLift(t,scene.tap.time)
  } else if(scene.art === 'flower') {
    daisy(117,545+bump,2.5,t)
    pill(786,1430+bump,.31,.64)
  } else if(scene.art === 'water') {
    drop(777,493+bump,.47,.13)
    portraitWaves(t, 1775, 54, ['#6be1db','#2dbadc','#1099c2'])
  } else if(scene.art === 'sun') {
    sun(790,464+bump,.44,.14)
    daisy(104,1530,1.95,t)
  } else if(scene.art === 'trends') {
    chart(778,495+bump,.46,.09,t)
    daisy(90,1600,2.2,t)
  } else {
    report(113,530+bump,.48,-.18)
    glint(790,606,34,lime)
  }

  for(let i=0;i<9;i++) glint(i%2?51:842, 432 + i*154, 10 + 4*wave(t*2+i), dark?lime:jade)
  for(let i=0;i<7;i++) daisy(58+i*129,1873+(i%2)*19,.55+(i%3)*.11,t+i)
}
