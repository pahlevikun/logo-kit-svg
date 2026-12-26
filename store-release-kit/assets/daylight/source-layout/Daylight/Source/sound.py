from pathlib import Path
import subprocess as sp
from os import chdir
chdir(Path(__file__).resolve().parents[1])
src=Path('Source/Audio')
voice='Source/Audio/Wellness-Log-Voice-Natural-Full-EN.wav'
def tc(n):
 m,s=divmod(round(1000*n),60000)
 return f'00:{m:02}:{s//1000:02},{s%1000:03}'
for name,extra in [('Google-Play',0),('YouTube',6)]:
 length=30+extra
 cues=[(.35,.03,1.86,"Some days are full before they even begin."),(2.76,1.94,4.09,"Wellness Log gives the small things a place to land."),(5.7,4.14,8.35,"Your medicines, vitamins, water, mood, measurements stay together, so you can see what your day is telling you.")]
 if extra:
  cues+=[(11.1,8.35,10.29,"A reminder on your watch keeps the next step close.")]
 cues+=[(11.23+extra,12.8,14.62,"Log it in a tap, then get back to the moment."),(13.93+extra,14.65,17.15,"No scattered notes. No guessing what happened last week."),(17.2+extra,17.24,22.03,"Trends make the bigger picture easier to read, and Plus turns that picture into a report you can share."),(23.63+extra,22.15,23.37,"Private by design."),(25.32+extra,26.31,29.18,"Wellness Log. Find your rhythm and feel more in control.")]
 effects=[(.19,.69,2.17,-8),(2.6,2.79,5.49,-3),(4.12,4.60,7.15,-3),(6.34,6.85,8.65,-7),(2.87,3.32,12.02+extra,-3),(4.12,4.60,12.15+extra,-2),(.19,.69,13.58+extra,-9),(8.21,8.64,16.8+extra,-4),(2.60,2.79,19.8+extra,-5),(.19,.69,22.93+extra,-9),(10.09,10.8,25.2+extra,-4)]
 if extra:effects+=[(2.87,3.32,11,-4),(8.21,8.64,13.49,-6)]
 import wave,array
 def read(p):
  with wave.open(str(p)) as f:
   assert f.getsampwidth()==2 and f.getframerate()==48000 and f.getnchannels()==2
   return array.array('h',f.readframes(f.getnframes()))
 def write(p,x):
  with wave.open(p,'wb') as f:
   f.setparams((2,2,48000,0,'NONE',''));f.writeframes(x.tobytes())
 def samples(t):return 2*round(t*48000)
 music=read(src/'score-original.wav')
 pos=samples(4)
 write('Source/bed.wav',(music[:pos+samples(8+extra)]+music[pos:])[:samples(length)])
 for kind,items,data in [('speech',cues,read(voice)),('fx',effects,read(src/'effects-original.wav'))]:
  out=array.array('h',[0])*samples(length)
  for item in items:
   if kind=='speech':t,a,b,_=item;gain=1
   else:a,b,t,db=item;gain=10**(db/20)
   part=data[samples(a):samples(b)]
   if kind=='speech':
    part=array.array('h',sp.check_output(['ffmpeg','-loglevel','error','-f','s16le','-ar','48000','-ac','2','-i','pipe:0','-af','atempo=0.865','-f','s16le','pipe:1'],input=part.tobytes()))
   start=samples(t)
   for i,v in enumerate(part):
    out[start+i]=max(-32767,min(32767,round(out[start+i]+v*gain*min(1,i/480,(len(part)-i)/1000))))
  write('Source/'+kind+'.wav',out)
 graph=['[0:a]highpass=f=75,loudnorm=I=-16:TP=-2:LRA=9,aresample=48000,asplit[v][key]',f'[1:a]afade=out:st={length-1.6}:d=1.55,volume=-5dB[m]','[m][key]sidechaincompress=threshold=0.027:ratio=3:attack=16:release=330:detection=rms[bed]','[v][bed][2:a]amix=inputs=3:normalize=0,alimiter=limit=0.85:level=false:latency=true[out]']
 sp.run(['ffmpeg','-y','-loglevel','error','-i','Source/speech.wav','-i','Source/bed.wav','-i','Source/fx.wav','-filter_complex',';'.join(graph),'-map','[out]','-ar','48000','-c:a','pcm_s24le','Source/'+name+'.wav'],check=True)
 subs=[]
 for t,a,b,line in cues:
  if ', so you' in line or ', and Plus' in line:
   segment=', so ' if ', so you' in line else ', and '
   first,last=line.split(segment)
   mid=t+(2.64 if segment==', so ' else 2.45)
   subs.extend([(t,mid,first+', '),(mid,t+(b-a)/.865,segment[2:]+last)])
  else:subs.append((t,t+(b-a)/.865,line))
 Path(name+'-EN.srt').write_text('\n'.join(f'{n+1}\n{tc(t)} --> {tc(end)}\n{s.strip()}\n' for n,(t,end,s) in enumerate(subs)))
