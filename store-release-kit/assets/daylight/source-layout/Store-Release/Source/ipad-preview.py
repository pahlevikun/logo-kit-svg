"""Export the native iPad footage at App Store Connect's 4:3 portrait dimensions."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

source = Path(__file__).resolve().parent
pack = source.parent
out = pack / 'iOS/iPad-13/App-Preview'
out.mkdir(parents=True, exist_ok=True)
ffmpeg = ['ffmpeg', '-v', 'error', '-y']
with TemporaryDirectory(prefix='wellness-ipad-preview-') as temp:
    temp = Path(temp)
    clips = []
    for index, scene in enumerate(('today', 'water', 'trends', 'report')):
        target = temp / f'{index}.mp4'
        run(ffmpeg + [
            '-sseof', '-0.7', '-i', source / 'Captures' / f'ipad-{scene}.mov', '-an',
            '-vf', 'drawbox=x=332:y=15:w=440:h=39:color=0xf6f3ef:t=fill,scale=1200:1600:flags=lanczos,setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=6',
            '-t', '5', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
            '-level:v', '4.0', '-b:v', '11M', '-maxrate', '12M', '-bufsize', '24M', target
        ], check=True)
        clips.append(f"file '{target.name}'\n")
    listing = temp / 'clips.txt'
    listing.write_text(''.join(clips))
    run(ffmpeg + [
        '-f', 'concat', '-safe', '0', '-i', listing,
        '-i', pack.parent / 'Daylight/Source/Audio/score-original.wav',
        '-map', '0:v:0', '-map', '1:a:0', '-af', 'volume=-7dB,afade=t=in:d=0.2,afade=t=out:st=18.5:d=1.5',
        '-t', '20', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-ac', '2',
        '-movflags', '+faststart', out / 'Wellness-Log-iPad-13-Preview-EN.mp4'
    ], check=True)
