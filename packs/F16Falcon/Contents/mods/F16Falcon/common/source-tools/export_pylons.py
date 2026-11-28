"""Two original static inner-wing tank pylons; no tank, fuel, mass or collision feature."""
from pathlib import Path
import json,re,hashlib,shutil
import convert_f16 as c
from export_runtime import write_x
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
def build():
 source=COMMON/'source-flightgear/Models/f16.png';texture=MEDIA/'textures/Vehicles/VSC_F16OriginalEffects.png'
 if not texture.exists():shutil.copyfile(source,texture)
 assert source.read_bytes()==texture.read_bytes()
 objects={o['name']:o for o in c.collect(c.SOURCE/'Models/f16.ac',set())};groups=[];models=['module Base {']
 for side,objname in [('L','LWStation1'),('R','RWStation1')]:
  o=objects[objname];assert o['texture']=='f16.png';values=[];faces=[]
  assert all(o['materials'][f['mat']]=={'rgb':(1.,1.,1.),'alpha':1.} for f in o['faces'])
  for f in o['faces']:
   refs=f['refs'];points=[o['vertices'][j] for j,_,_ in refs]
   for tri in c.triangulate(points):
    normal=c.unit(c.cross(c.sub(points[tri[1]],points[tri[0]]),c.sub(points[tri[2]],points[tri[0]])))
    row=[]
    for j in tri:
     k,u,v=refs[j];row.append(len(values));values.append(c.to_pz(o['vertices'][k])+c.to_pz(normal)+(u%1,1-v%1))
    faces.append(tuple(row))
  name='VSC_F16TankPylon'+side
  c.write_mesh(MEDIA/f'models/{name}.txt',name,values,faces)
  write_x(name,[v[:3] for v in values],[v[3:6] for v in values],[v[6:] for v in values],faces)
  models.append(f' model {name} {{ mesh = {name}, texture = Vehicles/VSC_F16OriginalEffects, shader = vsc_surface, static = true, invertX = true, scale = 1.0, }}')
  groups.append(dict(part='VSCTankPylon'+side,model=name,sourceObject=objname,triangles=len(faces),bounds={a:[min(v[i] for v in values),max(v[i] for v in values)] for i,a in enumerate('xyz')}))
 models.append('}');(MEDIA/'scripts/VSC_F16PylonModels.txt').write_text('\n'.join(models)+'\n',encoding='utf-8',newline='\n')
 p=MEDIA/'scripts/VSC_F16Block40.txt';s=p.read_text();start='        /* BEGIN STATIC TANK PYLONS */';end='        /* END STATIC TANK PYLONS */'
 s=re.sub(re.escape(start)+'.*?'+re.escape(end)+r'\n','',s,flags=re.S)
 block=[start]+['        part %s { category = nodisplay, model pose { file = %s, scale = 1.0, } lua { create = F16.MotionParts.init, init = F16.MotionParts.init, } }'%(g['part'],g['model']) for g in groups]+[end]
 s=s.replace('        passenger FrontLeft','\n'.join(block)+'\n        passenger FrontLeft');p.write_text(s,encoding='utf-8',newline='\n')
 (COMMON/'block40-pylons.json').write_text(json.dumps(dict(groups=groups,textureSha256=hashlib.sha256(source.read_bytes()).hexdigest(),policy='original source geometry and wrapped-equivalent UVs; static visual only'),indent=2)+'\n',encoding='utf-8',newline='\n')
 print('Exported two original static tank pylons; empty holders only')
if __name__=='__main__':build()
