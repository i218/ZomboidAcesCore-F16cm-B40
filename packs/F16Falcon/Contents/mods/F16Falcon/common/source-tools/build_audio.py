"""Rebuild aircraft audio from pinned GPL source WAVs; deterministic procedural airflow."""
from pathlib import Path
import hashlib,json,wave
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/'42/media/sound';RATE=44100
def read(name):
    with wave.open(str(ROOT/'source-flightgear/Sounds'/name)) as w:
        assert w.getsampwidth()==2
        a=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float64).reshape(-1,w.getnchannels())/32768
        if w.getframerate()!=RATE:
            old=np.arange(len(a))/w.getframerate();new=np.arange(int(len(a)*RATE/w.getframerate()))/RATE
            a=np.column_stack([np.interp(new,old,a[:,c]) for c in range(a.shape[1])])
        return a
def save(name,a,loop=False):
    a=np.asarray(a);a=a[:,None] if a.ndim==1 else a
    if loop:
        n=min(int(RATE*.08),len(a)//10);t=np.linspace(0,1,n)[:,None]
        a=np.concatenate([a[n:-n],a[-n:]*(1-t)+a[:n]*t])
    else:
        n=min(int(RATE*.015),len(a)//4);a[:n]*=np.linspace(0,1,n)[:,None];a[-n:]*=np.linspace(1,0,n)[:,None]
    a-=a.mean(axis=0);peak=np.max(np.abs(a));a*=.85/max(.85,peak)
    p=OUT/('VSC_F16'+name+'.wav')
    with wave.open(str(p),'wb') as w:w.setnchannels(a.shape[1]);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(np.clip(a*32767,-32768,32767).astype('<i2').tobytes())
    return p
def main():
    OUT.mkdir(parents=True,exist_ok=True);files=[]
    for name,source in {
      'IdleExt':'GEED/exterior_ground_idle_loop_mono.wav','MilitaryExt':'GEED/mil_exterior.wav','AfterburnerExt':'GEED/afterburner_exterior.wav',
      'IdleInt':'GEED/interior_ground_stereo.wav','MilitaryInt':'GEED/interior_full_mil_stereo.wav','AfterburnerInt':'GEED/afterburner_interior.wav',
      'Whine':'GEED/interior_whine_60perc_3400hz_mono.wav','Buffet':'stall-buffet.wav','GearTransit':'gear-transit.wav'}.items():
        files.append(save(name,read(source),True))
    files.append(save('Canopy',read('f16_canopy.wav')[RATE:RATE+int(RATE*.24)],True))
    for name,source in {'CanopyLock':'f16_canopy_lock.wav','GearOpen':'gear-open.wav','GearLock':'gear-lock.wav','Touchdown':'touchdown.wav'}.items():files.append(save(name,read(source)[:int(RATE*.12)] if name=='CanopyLock' else read(source)))
    files.append(save('Start',read('Timi/F-16_In_JFS_Start-left.wav')[:RATE*8]))
    whine=read('GEED/interior_whine_60perc_3400hz_mono.wav');a=np.tile(whine,(2,1))[:RATE*5].copy();a*=np.linspace(1,0,len(a))[:,None]**1.5
    files.append(save('Shutdown',a))
    # Circular filtered noise avoids a periodic seam; no third-party generic wind sample.
    n=RATE*8;rng=np.random.default_rng(117);freq=np.fft.rfftfreq(n,1/RATE)
    spectrum=np.fft.rfft(rng.normal(size=n));shape=(1-np.exp(-(freq/90)**2))*np.exp(-(freq/6000)**2)/(1+(freq/800)**.65)
    noise=np.fft.irfft(spectrum*shape,n);noise=noise/np.max(np.abs(noise))*.65
    files.append(save('Airflow',noise,True))
    manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    (ROOT/'audio-build.json').write_text(json.dumps({'sampleRate':RATE,'sha256':manifest},indent=2)+'\n',encoding='utf-8',newline='\n')
    loops={'IdleExt','MilitaryExt','AfterburnerExt','IdleInt','MilitaryInt','AfterburnerInt','Whine','Airflow','Buffet','GearTransit','Canopy'}
    lines=['module Base {']
    for p in files:
        name=p.stem.removeprefix('VSC_F16');engine=name in {'IdleExt','MilitaryExt','AfterburnerExt','IdleInt','MilitaryInt','AfterburnerInt','Whine','Start','Shutdown'}
        canopy=name in {'Canopy','CanopyLock'}
        volume={'IdleExt':.45,'MilitaryExt':.55,'AfterburnerExt':.65,'IdleInt':.5,'MilitaryInt':.5,'AfterburnerInt':.55,'Whine':.25,'Airflow':.4,'Buffet':.45,'Canopy':.12,'CanopyLock':.12}.get(name,.55)
        if engine and name not in {'Start','Shutdown'}: volume=round(volume*.9,6)
        lines.append(f' sound VSCF16{name} {{ category = Vehicle, master = {"VehicleEngine" if engine else "Primary"}, loop = {str(name in loops).lower()}, is3D = true, maxInstancesPerEmitter = 1, clip {{ file = media/sound/{p.name}, volume = {volume}, distanceMin = {1 if canopy else 8}, distanceMax = {20 if canopy else 350 if engine else 120}, }} }}')
    lines.append('}')
    (ROOT.parent/'42/media/scripts/VSC_F16AircraftAudio.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    print('Built',len(files),'aircraft sounds')
if __name__=='__main__':main()
