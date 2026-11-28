"""Generate the pack-owned short stall-warning tone (original PCM, no sample sources)."""
from pathlib import Path
import math,struct,wave
out=Path(__file__).resolve().parents[2]/"42/media/sound/VSC_F16StallWarning.wav"
out.parent.mkdir(parents=True,exist_ok=True)
with wave.open(str(out),"wb") as f:
 f.setnchannels(1);f.setsampwidth(2);f.setframerate(22050)
 samples=[]
 for i in range(15435):
  t=i/22050;phase=t%.35
  envelope=min(1,phase/.01,max(0,(.22-phase)/.02)) if phase<.22 else 0
  samples.append(struct.pack("<h",round(8000*envelope*math.sin(2*math.pi*900*t))))
 f.writeframes(b"".join(samples))
print("Built original stall warning PCM")
