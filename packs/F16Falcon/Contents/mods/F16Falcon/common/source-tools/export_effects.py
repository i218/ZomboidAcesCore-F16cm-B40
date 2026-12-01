"""Preserve source flame reference; export soft flowing exhaust and root-vortex ribbons."""
import json,math,re,shutil,hashlib
from PIL import Image
from pathlib import Path
import convert_f16 as c
from export_runtime import write_x
from export_motion import lua_value
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
def build():
 groups=[];models=['module Base {'];source=COMMON/'source-flightgear/Models/f16.png'
 shutil.copyfile(source,MEDIA/'textures/Vehicles/VSC_F16OriginalEffects.png')
 obj=next(o for o in c.collect(c.SOURCE/'Models/f16.ac',set()) if o['name']=='ExternalFlame')
 vv=[];ff=[]
 for f in obj['faces']:
  refs=f['refs'];points=[obj['vertices'][r[0]] for r in refs]
  for tri in c.triangulate(points):
   n=c.unit(c.cross(c.sub(points[tri[1]],points[tri[0]]),c.sub(points[tri[2]],points[tri[0]])))
   face=[]
   for j in tri:
    k,u,v=refs[j];face.append(len(vv));vv.append(c.to_pz(obj['vertices'][k])+c.to_pz(n)+((u*obj['texrep'][0]+obj['texoff'][0])%1,1-((v*obj['texrep'][1]+obj['texoff'][1])%1)))
   ff.append(tuple(face))
 def save(name,values,faces):
  c.write_mesh(MEDIA/f'models/{name}.txt',name,values,faces)
  write_x(name,[v[:3] for v in values],[v[3:6] for v in values],[v[6:] for v in values],faces)
 name='VSC_F16OriginalJet';save(name,vv,ff)
 # Lossless source crop: keep reference UV/mesh untouched, export one affine runtime UV mapping.
 image=Image.open(source).convert('RGBA');size=image.width;pad=4
 x=math.floor(min(v[6] for v in vv)*size)-pad;y=math.floor(min(v[7] for v in vv)*size)-pad
 w=2**math.ceil(math.log2(math.ceil(max(v[6] for v in vv)*size)-x+pad));h=2**math.ceil(math.log2(math.ceil(max(v[7] for v in vv)*size)-y+pad))
 crop=image.crop((x,y,x+w,y+h));runtime=[v[:6]+((v[6]*size-x)/w,(v[7]*size-y)/h) for v in vv]
 # The original faceted shell is reference only. Three crossed, double-sided
 # ribbons have identical UVs on both triangles of every quad: no polygon mask.
 # End/side alpha is zero in the texture, including the legacy one-frame path.
 runtime=[];rfaces=[];length=1.65;radius=.43;anchor=-4.7
 for sheet in range(3):
  angle=sheet*math.pi/3
  normal=(-math.sin(angle),math.cos(angle),0)
  for seg in range(16):
   for t,edge in [(seg/16,-1),(seg/16,1),((seg+1)/16,1),((seg+1)/16,-1)]:
    width=radius*(1-.68*t)
    runtime.append((math.cos(angle)*edge*width,math.sin(angle)*edge*width,anchor-length*t)+normal+((edge+1)/2,t))
   a=len(runtime)-4
   # Reversed duplicates keep the fallback visible with native back-face culling.
   rfaces.extend([(a,a+1,a+2),(a,a+2,a+3),(a+2,a+1,a),(a+3,a+2,a)])
 save('VSC_F16JetAlpha',runtime,rfaces);frames=[]
 # Retain the source colour ramp; transparency is independent of RGB brightness.
 # Runtime pixels are a new effect texture, never a replacement aircraft atlas.
 palette=[crop.getpixel((crop.width//2,min(crop.height-1,round(t*(crop.height-1)))))[:3] for t in [i/255 for i in range(256)]]
 tw,th=128,256
 def smooth(a,b,v):
  q=max(0,min(1,(v-a)/(b-a)));return q*q*(3-2*q)
 for frame in range(6):
  tex='VSC_F16JetFrame'+str(frame);pixels=[];phase=frame/6
  for py in range(th):
   t=py/(th-1)
   for px in range(tw):
    side=abs(2*px/(tw-1)-1)
    edge=(1-smooth(.12,1,side))**2
    ends=smooth(0,.055,t)*(1-smooth(.22,1,t))
    # f(t-phase) travels away from the nozzle; a six-frame periodic loop.
    flow=.78+.16*math.cos(math.tau*(3*t-phase))+.06*math.cos(math.tau*(7*t-phase))
    alpha=round(76*edge*ends*flow)
    rgb=palette[round(t*255)]
    pixels.append((*rgb,alpha))
  out=Image.new('RGBA',(tw,th));out.putdata(pixels);out.save(MEDIA/f'textures/Vehicles/{tex}.png')
  models.append(f' model {tex} {{ mesh = VSC_F16JetAlpha, texture = Vehicles/{tex}, shader = vsc_exhaust, static = true, invertX = true, scale = 1.0, }}')
  frames.append(tex+'.png')
  groups.append(dict(part='VSCEffectJet' if frame==0 else 'VSCEffectJetFrame'+str(frame),model=tex,channel='fixed',pivot=dict(x=0,y=0,z=anchor),axis=dict(x=0,y=0,z=1),sign=1,limit=0,rate=180,optional=True,effect=dict(kind='exhaust',dryOnly=True,minimum=.05,maximum=1.01,frame=frame,frameCount=6,travel=dict(x=0,y=0,z=.95))))
 jetMaterial=dict(mesh='VSC_F16JetAlpha',crop=[x,y,w,h],frames=frames,sourceTextureSize=size,maximumAlpha=76,runtimeSize=[tw,th],ribbons=3,segments=16,anchor=anchor,length=length,radius=radius,animation='downstream-source-palette')
 # A distinct longer carrier, anchored at the original nozzle. No opaque shell.
 ablength=3.4
 abruntime=[v[:2]+(anchor+(v[2]-anchor)*ablength/length,)+v[3:] for v in runtime]
 save('VSC_F16AfterburnerAlpha',abruntime,rfaces)
 abframes=[]
 for frame in range(6):
  tex='VSC_F16AfterburnerFrame'+str(frame);pixels=[];phase=frame/6
  for py in range(th):
   t=py/(th-1)
   for px in range(tw):
    side=abs(2*px/(tw-1)-1)
    edge=(1-smooth(.12,1,side))**2
    ends=smooth(0,.035,t)*(1-smooth(.6,1,t))
    diamonds=.65+.35*(.5+.5*math.cos(math.tau*(5*t-phase*.25)))**4
    flow=.9+.1*math.cos(math.tau*(4*t-phase))
    alpha=round(145*edge*ends*diamonds*flow)
    # Blue core and warmer tail; bitmap alpha remains zero at every boundary.
    pixels.append((round(105+140*t),round(145+40*t),255,alpha))
  out=Image.new('RGBA',(tw,th));out.putdata(pixels);out.save(MEDIA/f'textures/Vehicles/{tex}.png')
  models.append(f' model {tex} {{ mesh = VSC_F16AfterburnerAlpha, texture = Vehicles/{tex}, shader = vsc_exhaust, static = true, invertX = true, scale = 1.0, }}')
  abframes.append(tex+'.png')
  groups.append(dict(part='VSCEffectAfterburnerFrame'+str(frame),model=tex,channel='fixed',pivot=dict(x=0,y=0,z=anchor),axis=dict(x=0,y=0,z=1),sign=1,limit=0,rate=180,optional=True,effect=dict(kind='afterburner',minimum=.01,maximum=1.01,frame=frame,frameCount=6,travel=dict(x=0,y=0,z=1.6))))
 afterburnerMaterial=dict(mesh='VSC_F16AfterburnerAlpha',frames=abframes,maximumAlpha=145,runtimeSize=[tw,th],ribbons=3,segments=16,anchor=anchor,length=ablength,radius=radius)
 for side,sign in [('L',1),('R',-1)]:
  for level,(length,width,minimum,maximum) in enumerate([(1.6,.045,.08,.4),(3,.075,.4,.75),(4.6,.12,.75,1.01)],1):
   name=f'VSC_F16Vortex{side}{level}';values=[];faces=[]
   for sheet in range(3):
    angle=sheet*math.pi/3
    for seg in range(12):
     for t,edge in [(seg/12,-1),(seg/12,1),((seg+1)/12,1),((seg+1)/12,-1)]:
      w=width*math.sin(math.pi*(.08+.9*t))
      x=sign*(.86+.45*t)+math.cos(angle)*edge*w;y=.3+.10*math.sin(t*math.pi)+math.sin(angle)*edge*w;z=2.0-length*t
      values.append((x,y,z,0,1,0,(edge+1)/2,t))
     a=len(values)-4;faces.extend([(a,a+1,a+2),(a,a+2,a+3),(a+2,a+1,a),(a+3,a+2,a)])
   save(name,values,faces)
   models.append(f' model {name} {{ mesh = {name}, texture = Vehicles/VSC_F16OriginalEffects, shader = vsc_vortex, static = true, invertX = true, scale = 1.0, }}')
   groups.append(dict(part=f'VSCEffectVortex{side}{level}',model=name,channel='fixed',pivot=dict(x=sign*.86,y=.3,z=2),axis=dict(x=0,y=0,z=1),sign=1,limit=.8,rate=180,optional=True,effect=dict(kind='vortex',minimum=minimum,maximum=maximum)))
 models.append('}');(MEDIA/'scripts/VSC_F16EffectModels.txt').write_text('\n'.join(models)+'\n',encoding='utf-8',newline='\n')
 lines=['F16=F16 or {}','F16.EffectMotion={']+[lua_value(g)+',' for g in groups]+['}','return F16.EffectMotion']
 (MEDIA/'lua/shared/F16/EffectMotion.lua').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 p=MEDIA/'scripts/VSC_F16Block40.txt';s=p.read_text();start='        /* BEGIN EFFECT CARRIERS */';end='        /* END EFFECT CARRIERS */'
 block=[start]+['        part %s { category = nodisplay, model pose { file = %s, scale = 1.0, } lua { create = F16.MotionParts.init, init = F16.MotionParts.init, } }'%(g['part'],g['model']) for g in groups]+[end]
 replacement='\n'.join(block)+'\n'
 if start in s:s=re.sub(re.escape(start)+'.*?'+re.escape(end)+r'\n',lambda _:replacement,s,flags=re.S)
 else:s=s.replace('        passenger FrontLeft',replacement+'        passenger FrontLeft')
 p.write_text(s,encoding='utf-8',newline='\n')
 (COMMON/'block40-effects.json').write_text(json.dumps(dict(sourceObject='ExternalFlame',sourceTexture='Models/f16.png',textureSha256=hashlib.sha256(source.read_bytes()).hexdigest(),jetVertices=len(vv),jetTriangles=len(ff),jetMaterial=jetMaterial,afterburnerMaterial=afterburnerMaterial,groups=groups),indent=2)+'\n',encoding='utf-8',newline='\n')
 print('Exported original jet reference, six soft flowing RGBA flame frames and six root-vortex ribbons')
if __name__=='__main__':build()
