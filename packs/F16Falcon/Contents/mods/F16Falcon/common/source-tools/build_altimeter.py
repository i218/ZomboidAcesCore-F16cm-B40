"""Original altimeter needle/drums/flags, extracted from current runtime pages.
Run last after motion/textures/radome/escape exports. Original source meshes stay intact.
"""
from pathlib import Path
from collections import defaultdict
import json,re,math,shutil,xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
from export_runtime import read,write_x
from convert_f16 import write_mesh,to_pz
from cockpit_static import transform,apply
from export_motion import lua_value
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
def save(name,v,n,u,f):
 write_mesh(MEDIA/f'models/{name}.txt',name,[a+b+c for a,b,c in zip(v,n,u)],f);write_x(name,v,n,u,f)
 x=MEDIA/f'models_X/{name}.x';x.write_text(x.read_text(encoding='ascii'),encoding='ascii',newline='\n')
def subset(name,v,n,u,f,indices):
 vs=[];ns=[];us=[];fs=[];mapping={}
 for i in indices:
  face=[]
  for j in f[i]:
   if j not in mapping:mapping[j]=len(vs);vs.append(v[j]);ns.append(n[j]);us.append(u[j])
   face.append(mapping[j])
  fs.append(tuple(face))
 save(name,vs,ns,us,fs)
def key(v,n,face,shift=0):return tuple(tuple(round(x,5) for x in tuple(v[j][k]-n[j][k]*shift for k in range(3))+n[j])for j in face)
def build():
 data=json.loads((COMMON/'block40-import.json').read_text(encoding='utf-8'));v,n,u,f=read('VSC_F16Block40')
 names=['needle-w','needle-b','drum-1','drum-2','drum-3','negativ-flag','below-1000-flag','below-10000-flag'];parts={name:next(x for x in data['parts']if x['name']=='Instruments/altitude/'+name)for name in names}
 keys={}
 for name,p in parts.items():
  for i in range(p['firstTriangle'],p['firstTriangle']+p['triangleCount']):keys[key(v,n,f[i])]=name
 definitions={};script_paths=[]
 for path in sorted((MEDIA/'scripts').glob('*.txt')):
  if path.name=='VSC_F16AltimeterModels.txt':continue
  text=path.read_text(encoding='utf-8');script_paths.append(path)
  for match in re.finditer(r'\bmodel\s+(\w+)\s*\{([^{}]*)\}',text):
   mesh=re.search(r'\bmesh\s*=\s*([^,\s]+)',match[2]);texture=re.search(r'\btexture\s*=\s*([^,\s]+)',match[2]);shader=re.search(r'\bshader\s*=\s*([^,\s]+)',match[2])
   if mesh and texture:definitions[match[1]]=(mesh[1].removesuffix('NoAlt'),texture[1],shader[1]if shader else 'vsc_surface')
 vehicle=MEDIA/'scripts/VSC_F16Block40.txt';text=vehicle.read_text(encoding='utf-8');text=re.sub(r'        /\* BEGIN ALTIMETER \*/.*?        /\* END ALTIMETER \*/\n','',text,flags=re.S)
 referenced=set(re.findall(r'\bfile\s*=\s*(\w+)',text));meshes={definitions[name][0]for name in referenced if name in definitions}
 newmodels=[];groups=[];outparts=[];report={'partitions':[],'originalParts':parts,'units':'feet','reference':'Avionics.altitudeM / 0.3048','drumStepsFt':[100,1000,10000]}
 # Full original gauge texture, repeated vertically without resampling for UV scrolling.
 source=COMMON/'source-flightgear/Generic/altimeter/altimeter-gauge.png';original=Image.open(source).convert('RGBA');extended=Image.new('RGBA',(original.width,original.height*4))
 for i in range(4):extended.paste(original,(0,i*original.height))
 extended.save(MEDIA/'textures/Vehicles/VSC_F16AltimeterGauge.png')
 rgb=np.asarray(extended.convert('RGB'),dtype=np.float32);white=rgb.min(axis=2);alpha=np.clip((white-125)/100,0,1);alpha=(alpha*alpha*(3-2*alpha)*140).astype(np.uint8)
 for mode,colour in [('Day',(48,165,72)),('Night',(41,142,61))]:
  out=np.empty((*alpha.shape,4),dtype=np.uint8);out[:,:,:3]=colour;out[:,:,3]=alpha;Image.fromarray(out).save(MEDIA/f'textures/Vehicles/VSC_F16AltimeterGauge{mode}.png')
 config=json.loads((COMMON/'source-tools/cockpit-static.json').read_text(encoding='utf-8'));loc,rot=transform(next(m for m in config['models']if m['name']=='altitude')['offsets'])
 axis=to_pz(apply(rot,(-1,0,0)));axis=dict(zip('xyz',axis));pivot=to_pz(loc);pivot=dict(zip('xyz',pivot))
 def add(name,mesh,texture,shader,desc,mode=None):
  newmodels.append(f' model {name} {{ mesh = {mesh}, texture = {texture}, shader = {shader}, static = true, invertX = true, scale = 1.0, }}')
  part='VSCGauge'+name.removeprefix('VSC_F16')
  g=dict(id=name,part=part,model=name,channel='fixed',pivot={'x':0,'y':0,'z':0},axis={'x':0,'y':1,'z':0},sign=1,limit=0,rate=180,optional=True,gauge=desc)
  if mode is not None:g['instrumentLight']=mode
  groups.append(g);outparts.append(f'        part {part} {{ category = nodisplay, model pose {{ file = {name}, scale = 1.0, }} lua {{ create = F16.MotionParts.init, init = F16.MotionParts.init, }} }}')
 opaque=defaultdict(int);glows=defaultdict(int)
 for mesh in sorted(meshes):
  if not (mesh.startswith('VSC_F16Airframe') or mesh.startswith('VSC_F16InstrumentGlow')):continue
  vv,nn,uu,ff=read(mesh);matches={};shift=.0008 if 'InstrumentGlow' in mesh else 0
  for i,face in enumerate(ff):
   name=keys.get(key(vv,nn,face,shift))
   if name:matches[i]=name
  if not matches:continue
  subset(mesh+'NoAlt',vv,nn,uu,ff,[i for i in range(len(ff))if i not in matches])
  for path in script_paths:
   original_text=path.read_text(encoding='utf-8');changed=re.sub(r'(\bmesh\s*=\s*)'+re.escape(mesh)+r'(?:NoAlt)?([,\s])',r'\g<1>'+mesh+'NoAlt'+r'\2',original_text)
   if changed!=original_text:path.write_text(changed,encoding='utf-8',newline='\n')
  source_models=[(name,texture,shader)for name,(m,texture,shader)in definitions.items()if m==mesh and name in referenced]
  for name in names:
   indices=[i for i,x in matches.items()if x==name]
   if not indices:continue
   (glows if shift else opaque)[name]+=len(indices)
   desc={'needle':True,'axis':axis,'pivot':pivot}if name.startswith('needle')else {'digit':int(name[-1])}if name.startswith('drum')else {'flag':{'negativ-flag':'negative','below-1000-flag':'below1000','below-10000-flag':'below10000'}[name]}
   frames=range(10)if 'digit'in desc else [None]
   for frame in frames:
    new=mesh+'_Alt_'+name.replace('-','')+(str(frame)if frame is not None else '')
    # Original drum rectangles use their original gauge sheet; recover AC UV from the immutable source atlas tile.
    uv=uu
    if frame is not None:
     tile=next(t for t in data['atlasTiles']if 'altimeter' in t['source']and t['texture']=='altimeter-gauge.png'and t['material']==3)
     tx,ty,tw,th=tile['rect'];u0,v0,u1,v1=tile['uvBounds'];uv=list(uu)
     for i in indices:
      # Paged runtime UVs have a known affine mapping back into the immutable reference atlas.
      mappings=json.loads((COMMON/'block40-textures.json').read_text(encoding='utf-8'))['tiles']
      index=data['atlasTiles'].index(tile);mapping=mappings[index]
      for j in ff[i]:
       au=(uu[j][0]-mapping['offset'][0])/mapping['scale'][0];av=(uu[j][1]-mapping['offset'][1])/mapping['scale'][1]
       su=u0+(au*data['atlasSize']-tx)/tw*(u1-u0);sv=v0+(1-(av*data['atlasSize']-ty)/th)*(v1-v0)
       uv[j]=(su,(1-sv+frame*.1+1)/4)
    subset(new,vv,nn,uv,ff,indices)
    for model,texture,shader in source_models:
     descriptor=dict(desc)
     if frame is not None:descriptor['frame']=frame
     mode=1 if model.endswith('Day')else 2 if model.endswith('Night')else None
     if frame is not None:texture='Vehicles/VSC_F16AltimeterGauge'+('Day'if mode==1 else 'Night'if mode==2 else '')
     add(new+('Day'if mode==1 else 'Night'if mode==2 else ''),new,texture,'vsc_instruments'if frame is not None and mode else shader,descriptor,mode)
  report['partitions'].append({'source':mesh,'fixed':mesh+'NoAlt','removedTriangles':len(matches),'glow':bool(shift)})
 for name,p in parts.items():assert opaque[name]==p['triangleCount'],(name,opaque[name],p['triangleCount'])
 # Preserve all existing vehicle edits while adding only gauge carriers.
 current=vehicle.read_text(encoding='utf-8');current=re.sub(r'        /\* BEGIN ALTIMETER \*/.*?        /\* END ALTIMETER \*/\n','',current,flags=re.S)
 current=current.replace('        template! = PassengerCommon,','        /* BEGIN ALTIMETER */\n'+'\n'.join(outparts)+'\n        /* END ALTIMETER */\n        template! = PassengerCommon,',1);vehicle.write_text(current,encoding='utf-8',newline='\n')
 (MEDIA/'scripts/VSC_F16AltimeterModels.txt').write_text('module Base {\n'+'\n'.join(newmodels)+'\n}\n',encoding='utf-8',newline='\n')
 (MEDIA/'lua/shared/F16/AltimeterDefinition.lua').write_text('F16=F16 or {};F16.AltimeterDefinition='+lua_value(groups)+'\nreturn F16.AltimeterDefinition\n',encoding='utf-8',newline='\n')
 motion=MEDIA/'lua/shared/F16/MotionDefinition.lua';s=motion.read_text(encoding='utf-8');marker='require "F16/AltimeterDefinition"\nfor _,g in ipairs(F16.AltimeterDefinition)do F16.MotionDefinition[#F16.MotionDefinition+1]=g end\n'
 if marker not in s:s=s.replace('return F16.MotionDefinition',marker+'return F16.MotionDefinition');motion.write_text(s,encoding='utf-8',newline='\n')
 report['groups']=len(groups);report['opaqueTriangles']=dict(opaque);report['glowTriangles']=dict(glows);(COMMON/'block40-altimeter.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
 print('PASS original altimeter extracted:',dict(opaque),'groups',len(groups))
if __name__=='__main__':build()
