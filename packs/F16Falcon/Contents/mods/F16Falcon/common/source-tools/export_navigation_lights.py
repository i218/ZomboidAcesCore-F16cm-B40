"""Export original FlightGear wing lights without moving, scaling or replacing geometry.
No source aircraft geometry or existing textures are modified.
"""
import json,math,re,hashlib
import xml.etree.ElementTree as ET
import convert_f16 as cv
from pathlib import Path
from PIL import Image
from export_runtime import write_x
from convert_f16 import write_mesh
from export_motion import lua_value
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
def build():
 data=json.loads((COMMON/'navigation-lights.json').read_text())
 models=['module Base {'];parts=['        /* BEGIN GENERATED NAVIGATION LIGHTS */'];manifest=[]
 objects={o['name']:o for o in cv.collect(cv.SOURCE/'Models/f16.ac',set())}
 xml=ET.parse(cv.SOURCE/'Models/F-16.xml').getroot()
 for light in data['lights']:
  # Model vertices already include the original parent transforms. Do not
  # recenter them on the separate XML point-light offset or mirror one side.
  o=objects[light['sourceObject']];label=light['colourName'];base='VSC_F16'+light['part'][3:]
  marker=next(e for e in xml.findall('model') if e.findtext('name')==light['sourcePosition'])
  off=marker.find('offsets');fg=[float(off.findtext(k+'-m')) for k in ('x','y','z')]
  light['point']=dict(zip(('x','y','z'),(-fg[1],fg[2],-fg[0])))
  materials={f['mat'] for f in o['faces']};assert len(materials)==1 and o['texture'] is None
  material=o['materials'][next(iter(materials))]
  sourcefaces=[];adjacent={}
  for f in o['faces']:
   pts=[o['vertices'][i] for i,_,_ in f['refs']];ts=cv.triangulate(pts)
   n=cv.unit(cv.cross(cv.sub(pts[ts[0][1]],pts[ts[0][0]]),cv.sub(pts[ts[0][2]],pts[ts[0][0]])))
   sourcefaces.append((f,ts,n))
   for i in {ref[0] for ref in f['refs']}:adjacent.setdefault(i,[]).append(n)
  verts=[];faces=[]
  for f,ts,n in sourcefaces:
   for tri in ts:
    for reverse in ([False,True] if f['flag']&32 else [False]):
     face=[]
     for j in (reversed(tri) if reverse else tri):
      i,u,v=f['refs'][j];normal=n
      if f['flag']&16:
       normals=[a for a in adjacent[i] if cv.dot(a,n)>=math.cos(math.radians(o['crease']))-1e-8]
       normal=cv.unit(tuple(sum(a[k] for a in normals) for k in range(3)))
      if reverse:normal=tuple(-a for a in normal)
      face.append(len(verts));verts.append(cv.to_pz(o['vertices'][i])+cv.to_pz(normal)+(u,1-v))
     faces.append(tuple(face))
  manifest.append(dict(part=light['part'],object=o['name'],source=o['source'],sha256=hashlib.sha256((cv.SOURCE/o['source']).read_bytes()).hexdigest(),pointSource=light['sourcePosition'],point=light['point'],material=material,triangles=len(faces),bounds={k:[min(v[i] for v in verts),max(v[i] for v in verts)] for i,k in enumerate(('x','y','z'))}))
  for glow in [False,True]:
   name=base+('Glow' if glow else 'Lens')
   write_mesh(MEDIA/f'models/{name}.txt',name,verts,faces)
   write_x(name,[v[:3] for v in verts],[v[3:6] for v in verts],[v[6:] for v in verts],faces)
   texture='VSC_Navigation'+('Glow_' if glow else 'Lens_')+label
   colour=(tuple(round(light['colour'][k]*255) for k in ('r','g','b'))+(255,)) if glow else tuple(round(v*255) for v in material['rgb'])+(round(material['alpha']*255),)
   Image.new('RGBA',(8,8),colour).save(MEDIA/f'textures/Vehicles/{texture}.png')
   shader='vsc_instruments' if glow else 'vsc_aircraft'
   models.append(f' model {name} {{ mesh = {name}, texture = Vehicles/{texture}, shader = {shader}, static = true, invertX = true, scale = 1.0, }}')
  parts.append(f'        part {light["part"]} {{ category = nodisplay, model lens {{ file = {base}Lens, scale = 1.0, }} model glow {{ file = {base}Glow, scale = 1.0, }} lua {{ create = VSC.NavigationLights.init, init = VSC.NavigationLights.init, }} }}')
 models.append('}');parts.append('        /* END GENERATED NAVIGATION LIGHTS */')
 (MEDIA/'scripts/VSC_F16NavigationModels.txt').write_text('\n'.join(models)+'\n',encoding='utf-8',newline='\n')
 script=MEDIA/'scripts/VSC_F16Block40.txt';text=script.read_text()
 text=re.sub(r'        /\* BEGIN GENERATED NAVIGATION LIGHTS \*/.*?        /\* END GENERATED NAVIGATION LIGHTS \*/\n?','',text,flags=re.S)
 text=text.replace('        passenger FrontLeft','\n'.join(parts)+'\n        passenger FrontLeft')
 script.write_text(text,encoding='utf-8',newline='\n')
 (COMMON/'navigation-lights-source.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8',newline='\n')
 (COMMON/'navigation-lights.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8',newline='\n')
 runtime={k:v for k,v in data.items() if k!='source'}
 for light in runtime['lights']:
  for k in ('colourName','sourceObject','sourcePosition'):light.pop(k,None)
 (MEDIA/'lua/shared/F16/NavigationLights.lua').write_text('-- Generated from common/navigation-lights.json; full local model coordinates.\nF16=F16 or {}\nF16.NavigationLights='+lua_value(runtime)+'\n',encoding='utf-8',newline='\n')
 print('Exported original wing-light geometry/material/placement and XML light-source offsets')
if __name__=='__main__':build()
