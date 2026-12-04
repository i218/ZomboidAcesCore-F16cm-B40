"""Static instrument lettering overlays, derived from the approved diffuse atlas.
No instrument values/warnings are fabricated. Source assets are not modified.
"""
import json,re,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from export_runtime import read,write_x
from convert_f16 import write_mesh
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
ROOTS={'AI','ASI','COMPASS','ENGINE','FUELFLOW','HSI','ICP','altitude','aoa-gauge','vsi','adi','LeftConsole','RightConsole','LeftAuxConsole','RightAuxConsole','MFD1','MFD2'}
EXCLUDE=('knob','switch','mount','housing','cylinder','bolt','ring','cover','plug','handle','lever','tube','cable')
# The ASI adjuster cheeks use a solid white material, not a lit dial marking.
UNLIT={'Instruments/ASI/ASI_bug-left','Instruments/ASI/ASI_bug-right'}
def build():
 report=json.loads((COMMON/'block40-import.json').read_text());v,n,uv,f=read('VSC_F16Block40')
 chosen=[p for p in report['parts'] if p['name'].startswith('Instruments/') and p['name'].split('/')[1] in ROOTS and not any(t in p['name'].split('/')[-1].lower() for t in EXCLUDE)]
 from export_attitude import GAUGES
 moving={'Instruments/'+root+'/'+obj for _,root,obj in GAUGES}
 from export_cockpit import SPECS
 import xml.etree.ElementTree as ET
 config=json.loads((COMMON/'source-tools/cockpit-static.json').read_text())
 for _,root,names,props in SPECS:
  if names is None:
   names=[p['name'].rsplit('/',1)[-1] for p in report['parts'] if p['name'].startswith('Instruments/'+root+'/')]
  moving.update('Instruments/'+root+'/'+name for name in names)
 moving.update('Instruments/adi/'+name for name in ['ADI_aux-flag','ADI_gs-flag','ADI_loc-flag','ADI_off-flag'])
 from cockpit_selection import selection
 hidden=selection()['excludedParts']
 chosen=[p for p in chosen if p['name'] not in moving and p['name'] not in hidden and p['name'] not in UNLIT]
 indices=sorted({i for p in chosen for i in range(p['firstTriangle'],p['firstTriangle']+p['triangleCount'])})
 assert indices
 verts=[];faces=[];lookup={}
 for i in indices:
  face=[]
  for j in f[i]:
   if j not in lookup:
    lookup[j]=len(verts);verts.append(tuple(v[j][k]+n[j][k]*.0008 for k in range(3))+n[j]+uv[j])
   face.append(lookup[j])
  faces.append(tuple(face))
 name='VSC_F16InstrumentGlow'
 write_mesh(MEDIA/f'models/{name}.txt',name,verts,faces)
 write_x(name,[a[:3] for a in verts],[a[3:6] for a in verts],[a[6:8] for a in verts],faces)
 atlas=Image.open(MEDIA/'textures/Vehicles/VSC_F16Block40.png').convert('RGB')
 for mode,colour in [('Day',(48,165,72)),('Night',(41,142,61))]:
  image=Image.new('RGBA',atlas.size)
  for y in range(0,atlas.height,128):
   box=(0,y,atlas.width,min(y+128,atlas.height));rgb=np.asarray(atlas.crop(box),dtype=np.float32)
   # Only neutral bright lettering; leave coloured warnings and dark panels unlit.
   white=rgb.min(axis=2);alpha=np.clip((white-125)/100,0,1)
   alpha=(alpha*alpha*(3-2*alpha)*140).astype(np.uint8)
   out=np.empty((*alpha.shape,4),dtype=np.uint8);out[:,:,:3]=colour;out[:,:,3]=alpha
   image.paste(Image.fromarray(out),box[:2])
  image.save(MEDIA/f'textures/Vehicles/{name}{mode}.png')
 models=['module Base {']
 for mode in ('Day','Night'):
  models.append(f' model {name}{mode} {{ mesh = {name}, texture = Vehicles/{name}{mode}, shader = vsc_instruments, static = true, invertX = true, scale = 1.0, }}')
 models.append('}')
 (MEDIA/'scripts/VSC_F16InstrumentModels.txt').write_text('\n'.join(models)+'\n',encoding='utf-8',newline='\n')
 script=MEDIA/'scripts/VSC_F16Block40.txt';text=script.read_text()
 start='        /* BEGIN GENERATED INSTRUMENT LIGHTS */';end='        /* END GENERATED INSTRUMENT LIGHTS */'
 text=re.sub(re.escape(start)+'.*?'+re.escape(end)+r'\n?','',text,flags=re.S)
 block=[start]
 for mode in ('Day','Night'):
  block.append(f'        part VSCInstrument{mode} {{ category = nodisplay, model light {{ file = {name}{mode}, scale = 1.0, }} lua {{ create = F16.Instruments.init, init = F16.Instruments.init, }} }}')
 block.append(end)
 text=text.replace('        passenger FrontLeft','\n'.join(block)+'\n        passenger FrontLeft')
 script.write_text(text,encoding='utf-8',newline='\n')
 result={'sourceAtlasSha256':hashlib.sha256((MEDIA/'textures/Vehicles/VSC_F16Block40.png').read_bytes()).hexdigest(),'mesh':name,'triangles':len(faces),'offsetMetres':.0008,'parts':[p['name'] for p in chosen],'sourceTriangles':indices,'dayRgb':[48,165,72],'nightRgb':[41,142,61],'maximumAlpha':140}
 (COMMON/'block40-instruments.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
 print('Generated instrument glow:',len(chosen),'surfaces,',len(faces),'triangles')
if __name__=='__main__':build()
