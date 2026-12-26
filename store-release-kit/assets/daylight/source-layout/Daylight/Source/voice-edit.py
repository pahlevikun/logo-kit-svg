"""Space out complete phrases and remix the existing Daylight stems."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
output = root / "Voice-Edit"
output.mkdir(exist_ok=True)
source = (root / "Source/sound.py").read_text().replace(
    "chdir(Path(__file__).resolve().parents[1])",
    "chdir(Path(__file__).resolve().parents[1] / 'Voice-Edit')",
).replace("Path('Source/Audio')", "Path('../Source/Audio')").replace(
    "voice='Source/Audio/", "voice='../Source/Audio/",
).replace("'Source/", "'Work/").replace("0.865", "0.70").replace("/.865", "/.70").replace(
    "volume=-5dB", "volume=-9dB",
).replace(
    "threshold=0.027:ratio=3", "threshold=0.020:ratio=5",
)
(output / "Work").mkdir(exist_ok=True)
source = source.replace("else 2.45", "else 3.03")
cues = """ cues = [
  (.48, .03, 1.86, "Some days are full before they even begin."),
  (3.75, 1.94, 4.09, "Wellness Log gives the small things a place to land."),
 ]
 if extra:
  cues.append((11.02, 8.35, 10.29, "A reminder on your watch keeps the next step close."))
 cues.extend([
  (10.95 + extra, 12.8, 14.62, "Log it in a tap, then get back to the moment."),

  (16.45 + extra, 17.24, 22.03, "Trends make the bigger picture easier to read, and Plus turns that picture into a report you can share."),
  (23.43 + extra, 22.15, 23.37, "Private by design."),
  (25.50 + extra, 26.31, 29.18, "Wellness Log. Find your rhythm and feel more in control."),
 ])
"""
source, count = re.subn(r"(?ms)^ cues=.*?(?=^ effects=)", cues, source)
assert count == 1
exec(compile(source, str(root / "Source/sound.py"), "exec"), {"__file__": str(root / "Source/sound.py")})
