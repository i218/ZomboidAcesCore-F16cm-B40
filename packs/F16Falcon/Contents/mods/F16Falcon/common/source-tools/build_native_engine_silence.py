"""Original zero PCM for explicit F-16 native car-engine placeholders."""
from pathlib import Path
import wave
out=Path(__file__).resolve().parents[2]/"42/media/sound/VSC_F16NativeEngineSilence.wav"
out.parent.mkdir(parents=True,exist_ok=True)
with wave.open(str(out),"wb") as f:
 f.setnchannels(1);f.setsampwidth(2);f.setframerate(22050);f.writeframes(bytes(11024))
print("Built zero PCM for native engine placeholders")
