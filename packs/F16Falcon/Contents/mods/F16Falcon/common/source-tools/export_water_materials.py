"""Original InternalFlame and inner canopy UVs, plus a generated emergency float cushion."""
import sys,json,math,re,hashlib
from pathlib import Path
from PIL import Image,ImageEnhance
import convert_f16 as c
from export_runtime import write_x
from export_motion import lua_value
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
def build():
 objects={o['name']:o for o in c.collect(c.SOURCE/'Models/f16.ac',set())}
 report={};models=['module Base {'];groups=[];textures=[]
 def save(name,vv,ff):
  c.write_mesh(MEDIA/f'models/{name}.txt',name,vv,ff)
  write_x(name,[v[:3] for v in vv],[v[3:6] for v in vv],[v[6:] for v in vv],ff)
 def original(name):
  obj=objects[name];vv=[];ff=[]
  for f in obj['faces']:
   refs=f['refs'];points=[obj['vertices'][r[0]] for r in refs]
   for tri in c.triangulate(points):
    n=c.unit(c.cross(c.sub(points[tri[1]],points[tri[0]]),c.sub(points[tri[2]],points[tri[0]])))
    face=[]
    for j in tri:
     k,u,v=refs[j];face.append(len(vv));vv.append(c.to_pz(obj['vertices'][k])+c.to_pz(n)+((u*obj['texrep'][0]+obj['texoff'][0])%1,1-((v*obj['texrep'][1]+obj['texoff'][1])%1)))
    ff.append(tuple(face))
  return obj,vv,ff
 obj,vv,ff=original('InternalFlame');image=Image.open(c.SOURCE/'Models/f16.png').convert('RGBA')
 x=math.floor(min(v[6] for v in vv)*image.width)-2;y=math.floor(min(v[7] for v in vv)*image.height)-2
 w=2**math.ceil(math.log2(math.ceil(max(v[6] for v in vv)*image.width)-x+2));h=2**math.ceil(math.log2(math.ceil(max(v[7] for v in vv)*image.height)-y+2))
 crop=image.crop((x,y,x+w,y+h));runtime=[v[:6]+((v[6]*image.width-x)/w,(v[7]*image.height-y)/h) for v in vv]
 save('VSC_F16InternalFire',runtime,ff+[tuple(reversed(f)) for f in ff])
 for frame in range(4):
  name=f'VSC_F16InternalFire{frame}';texture=ImageEnhance.Brightness(crop).enhance(.85+.1*math.sin(frame*math.pi/2));texture.save(MEDIA/f'textures/Vehicles/{name}.png');textures.append(name+'.png')
  models.append(f' model {name} {{ mesh = VSC_F16InternalFire, texture = Vehicles/{name}, shader = vsc_exhaust, static = true, invertX = true, scale = 1.0, }}')
  groups.append(dict(part='VSCEffectInternalFire'+str(frame),model=name,channel='fixed',pivot=dict(x=0,y=0,z=0),axis=dict(x=0,y=0,z=1),sign=1,limit=0,rate=180,optional=True,effect=dict(kind='coreFire',minimum=.01,maximum=1.01,frame=frame,frameCount=4)))
 report['fire']=dict(source='InternalFlame',texture='Models/f16.png',triangles=len(ff),crop=[x,y,w,h],sourceUVsPreserved=True)
 # Source inner shells are already inset from the outside glass: no displaced duplicate.
 hinge=next(g for g in json.loads((COMMON/'block40-motion.json').read_text())['groups'] if g['id']=='Canopy')
 for key in ('pivot','axis'): hinge[key]=dict(zip(('x','y','z'),hinge[key]))
 for source,ident,moving in [('CanopyForwardInside','ForwardWear',True),('CanopyBackInside','RearWear',False)]:
  obj,vv,ff=original(source);name='VSC_F16'+ident;save(name,vv,ff)
  for level in range(10):
   texture=f'VSC_F16CanopyWear{level}';model=name+str(level)
   models.append(f' model {model} {{ mesh = {name}, texture = Vehicles/{texture}, shader = vsc_canopy_wear, static = true, invertX = true, scale = 1.0, }}')
   g=dict(part='VSC'+ident+str(level),model=model,channel='canopy' if moving else 'fixed',pivot=hinge['pivot'] if moving else dict(x=0,y=0,z=0),axis=hinge['axis'] if moving else dict(x=0,y=1,z=0),sign=hinge['sign'] if moving else 1,limit=hinge['limit'] if moving else 0,rate=hinge['rate'],optional=True,visibleParts=['VSCF16Canopy'],wear=dict(part='VSCF16Canopy',level=level))
   groups.append(g)
 source=c.SOURCE/'Models/Effects/glass/canopy2.png';image=Image.open(source).convert('RGBA')
 for level in range(10):
  out=image.copy();out.putalpha(image.getchannel('A').point(lambda a:round(a*(.1+.1*level))));name=f'VSC_F16CanopyWear{level}.png';out.save(MEDIA/'textures/Vehicles'/name);textures.append(name)
 report['wear']=dict(source='Models/Effects/glass/canopy2.png',sha256=hashlib.sha256(source.read_bytes()).hexdigest(),objects=['CanopyForwardInside','CanopyBackInside'],strengths=[round(.1+.1*i,2) for i in range(10)],fullAtCondition=60,originalInnerShellUVs=True)
 # Rounded prototype rescue cushion, wholly below the original aircraft; no source replacement.
 # Sample an existing opaque white patch. Constant UVs keep the whole raft
 # on that patch rather than stretching the entire aircraft skin over it.
 atlas=Image.open(MEDIA/'textures/Vehicles/VSC_F16Body.png').convert('RGBA')
 assert atlas.crop((0,0,16,16)).getextrema()==((255,255),)*4,'White atlas patch changed'
 whiteUV=(8.5/atlas.width,8.5/atlas.height)
 vv=[];ff=[];nu,nv=32,12
 for j in range(nv+1):
  lat=-math.pi/2+math.pi*j/nv
  for i in range(nu+1):
   a=math.tau*i/nu;unit=(math.cos(lat)*math.cos(a),math.sin(lat),math.cos(lat)*math.sin(a))
   pos=(unit[0]*1.35,-1.17+unit[1]*.86,unit[2]*4.5)
   vv.append(pos+c.unit((unit[0]/1.35,unit[1]/.86,unit[2]/4.5))+whiteUV)
 for j in range(nv):
  for i in range(nu):
   a=j*(nu+1)+i;b=a+1;c0=a+nu+1;ff.extend([(a,c0+1,b),(a,c0,c0+1)])
 save('VSC_F16FloatCushion',vv,ff)
 report['cushion']=dict(texture='VSC_F16Body.png',whiteUV=whiteUV,literalLeafTexture=True)
 models.append(' model VSC_F16FloatCushion { mesh = VSC_F16FloatCushion, texture = Vehicles/VSC_F16Body, shader = vsc_surface, static = true, invertX = true, scale = 1.0, }')
 groups.append(dict(part='VSCFloatCushion',model='VSC_F16FloatCushion',channel='fixed',pivot=dict(x=0,y=0,z=0),axis=dict(x=0,y=1,z=0),sign=1,limit=0,rate=180,optional=True,waterFloat=True))
 (MEDIA/'scripts/VSC_F16WaterMaterials.txt').write_text('\n'.join(models+['}'])+'\n',encoding='utf-8',newline='\n')
 (MEDIA/'lua/shared/F16/WaterMaterials.lua').write_text('F16=F16 or {}\nF16.WaterMaterials='+lua_value(groups)+'\nF16.WaterMaterialTextures='+lua_value(textures)+'\nreturn F16.WaterMaterials\n',encoding='utf-8',newline='\n')
 p=MEDIA/'scripts/VSC_F16Block40.txt';s=p.read_text();start='        /* BEGIN WATER MATERIALS */';end='        /* END WATER MATERIALS */'
 block='\n'.join([start]+['        part %s { category = nodisplay, model pose { file = %s, scale = 1.0, } lua { create = F16.MotionParts.init, init = F16.MotionParts.init, } }'%(g['part'],g['model']) for g in groups]+[end])+'\n'
 if start in s:s=re.sub(re.escape(start)+'.*?'+re.escape(end)+r'\n',lambda _:block,s,flags=re.S)
 else:s=s.replace('        passenger FrontLeft',block+'        passenger FrontLeft')
 p.write_text(s,encoding='utf-8',newline='\n')
 report['groups']=groups;report['textures']=textures;(COMMON/'block40-water-materials.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
 print('Exported original internal fire, original inner-shell wear at 10..100%, rescue cushion')
if __name__=='__main__':build()
