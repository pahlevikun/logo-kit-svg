function themedScreen(shot,w,h,lines,kind,index){
  canvas.width=w;canvas.height=h
  const scale=Math.min(w,h)/886
  const W=w/scale,H=h/scale
  const wide=W/H>1.2
  const small=kind==='watch'
  const [first,second,art]=lines
  const dark=art==='medicine'||art==='report'
  const base={
    medicine:['#0c5447','#083c34'],
    water:['#c9f3ef','#7dd7ea'],
    trends:['#c5f3cd','#74dcb3'],
    report:['#0d5849','#073b34'],
    sun:['#ffdf9e','#fff1c2']
  }[art]
  const fg=dark?paper:ink
  const accent=dark?lime:jade
  c.save();c.scale(scale,scale)
  box(0,0,W,H,0,grad(...base,H))
  let trace='M0 '+H*.56
  for(let x=0;x<W+30;x+=17){
    const a=x/W*30
    const y=H*.56+(wave(a)*12+wave(a*1.75)*13)*(1+2*Math.exp(-((x/W-.27)**2)/.009))
    trace+=' L'+x+' '+y
  }
  c.save();c.globalAlpha=.19
  line(trace,accent,13)
  c.restore()
  const label=small?H*.097:H*.090
  const name=small?41:46
  c.drawImage(A.icon,W*.5-145,label-38,43,43)
  type('Wellness Log',W*.5-90,label-5,name,fg,410)
  const heading=small?76:wide?72:91
  const firstY=small?H*.18:wide?H*.173:H*.173
  type(first,W/2,firstY,heading,fg,W*.92,false,'center')
  type(second,W/2,firstY+heading*.99,heading*.94,accent,W*.92,true,'center')

  const start=firstY+heading*1.65
  const bottom=H*.942
  const avail=bottom-start
  const aspect=shot.width/shot.height
  const sw=Math.min(W*(wide?.72:small?.70:.84),avail*aspect)
  const sh=sw/aspect
  const cy=start+(avail-sh)/2+sh/2
  if(small)deviceScreen(shot,W/2,cy,sw,-.035)
  else if(kind==='android')panel(shot,[0,0,shot.width,shot.height],W/2,cy,sw,sh,23)
  else deviceScreen(shot,W/2,cy,sw)
  const ix=W/2-sw/2-18
  const iy=cy-sh/2+36
  if(art==='medicine')pill(Math.max(48,ix),iy,.31,-.55)
  if(art==='water')drop(W-Math.max(48,ix),iy,.32,.16)
  if(art==='trends')chart(W-Math.max(54,ix),iy,.28,.13)
  if(art==='report')report(Math.max(52,ix),iy,.32,-.18)
  if(art==='sun')sun(W-Math.max(50,ix),iy,.37,.12)
  for(let j=0;j<5;j++){
    const x=40+j*W*.21
    glint(x,H*(.965+(j%2)*.014),10+(j%3)*3,accent)
  }
  c.restore()
}
