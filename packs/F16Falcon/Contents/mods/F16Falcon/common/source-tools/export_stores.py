"""Original fixed-revision external stores. Bake XML offsets/constant rotations;
keep source files, UVs and material colours. No Nasal executes in Zomboid.
"""
from pathlib import Path
import json,re,hashlib,shutil,math,xml.etree.ElementTree as ET
from collections import defaultdict
from PIL import Image
import convert_f16 as c
from cockpit_static import transform,mul,apply,IDENTITY
from export_runtime import write_x
from export_motion import lua_value
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media';SOURCE=COMMON/'source-flightgear'
REPAIRS=json.loads((Path(__file__).parent/'loadout-ac-repairs.json').read_text(encoding='utf-8'));c.AC_ROOT_REPAIRS=REPAIRS
used=set();textures={};manifest=[]
def remember(path):
 used.add(path.relative_to(SOURCE).as_posix());return path

def resolve(s,parent):
 s=s.replace('\\','/')
 return SOURCE/s.removeprefix('Aircraft/f16/') if s.startswith('Aircraft/f16/') else parent/s

def offsets(node):return {n.tag:float(n.text) for n in node.findall('offsets/*') if n.text}
def compose(loc,rot,node):
 l,r=transform(offsets(node));v=apply(rot,l);return tuple(loc[i]+v[i] for i in range(3)),mul(rot,r)
def rotate_point(v,node,angle=None):
 # Constant XML rotations are applied in FG coordinates before XML offsets.
 p=(v[0],-v[2],v[1]);axis=tuple(float(node.findtext('axis/'+k,'0')) for k in ('x','y','z'));axis=c.unit(axis)
 centre=tuple(float(node.findtext('center/'+k+'-m','0')) for k in ('x','y','z'))
 a=math.radians(float(node.findtext('offset-deg','0')) if angle is None else angle);q=c.sub(p,centre);cross=c.cross(axis,q);dot=c.dot(axis,q)
 p=tuple(centre[i]+q[i]*math.cos(a)+cross[i]*math.sin(a)+axis[i]*dot*(1-math.cos(a)) for i in range(3))
 return p[0],p[2],-p[1]
def flatten(path,loc,rot,chain=(),sensorSide=0):
 path=remember(path.resolve());assert path not in chain,'cyclic store XML';xml=ET.parse(path).getroot();local=[]
 own=xml.findtext('path')
 if own:
  mesh=resolve(own,path.parent)
  if own.endswith('.ac'):
   remember(mesh.resolve());local=c.collect(mesh.resolve(),set())
   for o in local:o['source']=o['source'].replace('\\','/')
  elif own.endswith('.xml'):local=flatten(mesh,(0,0,0),IDENTITY,chain+(path,),sensorSide)
 for child in xml.findall('model'):
  ref=child.findtext('path')
  if not ref or '/Effects/' in ref:continue
  l,r=compose((0,0,0),IDENTITY,child)
  group=flatten(resolve(ref,path.parent),l,r,chain+(path,),sensorSide)
  for o in group:o['xmlChild']=child.findtext('name')
  local.extend(group)
 for a in reversed(xml.findall('animation')):
  kind=a.findtext('type')
  if kind not in ('rotate','scale'):continue
  names=[n.text for n in a.findall('object-name')]
  for o in local:
   if o['name'] not in names and o.get('xmlChild') not in names:continue
   if kind=='rotate':
    # Frozen control input is zero; retain non-zero neutral offsets on sensor heads.
    angle=None
    if sensorSide>0 and a.findtext('property')=='aircraft/flir/swivel/roll-deg':angle=-float(a.findtext('offset-deg','0'))
    o['vertices']=[rotate_point(v,a,angle) for v in o['vertices']]
   else:
    scales=tuple(float(a.findtext(k+'-offset','1')) for k in ('x','y','z'))
    centre=tuple(float(a.findtext('center/'+k+'-m','0')) for k in ('x','y','z'))
    output=[]
    for v in o['vertices']:
     fg=(v[0],-v[2],v[1]);fg=tuple(centre[i]+(fg[i]-centre[i])*scales[i] for i in range(3))
     output.append((fg[0],fg[2],-fg[1]))
    o['vertices']=output
 l,r=compose(loc,rot,xml)
 for o in local:o['vertices']=[tuple(apply(r,v)[i]+l[i] for i in range(3)) for v in o['vertices']]
 return local

def save(name,objects):
 buckets=defaultdict(lambda:([],[],{}))
 for o in objects:
  texture=resolve(o['texture'],(SOURCE/o['source']).parent).resolve() if o['texture'] else None
  if texture and not texture.exists():
   alias=(SOURCE/o['source']).parent/Path(o['texture'].replace('\\','/')).name
   assert alias.exists(),('Missing original store texture',o['source'],o['texture'])
   texture=alias.resolve()
  if texture:remember(texture)
  for face in o['faces']:
   mat=o['materials'][face['mat']];key=(str(texture) if texture else '',tuple(mat['rgb']),mat['alpha']);vv,ff,lookup=buckets[key]
   refs=face['refs'];points=[o['vertices'][k] for k,u,v in refs]
   for tri in c.triangulate(points):
    normal=c.unit(c.cross(c.sub(points[tri[1]],points[tri[0]]),c.sub(points[tri[2]],points[tri[0]])));row=[]
    for j in tri:
     k,u,v=refs[j];u=u*o['texrep'][0]+o['texoff'][0];v=v*o['texrep'][1]+o['texoff'][1]
     vertex=tuple(round(x,8) for x in c.to_pz(points[j])+c.to_pz(normal)+(u,1-v))
     if vertex not in lookup:lookup[vertex]=len(vv);vv.append(vertex)
     row.append(lookup[vertex])
    ff.append(tuple(row))
 models=[]
 for index,(key,(vv,ff,lookup)) in enumerate(sorted(buckets.items())):
  tex,rgb,alpha=key;sourceKey=Path(tex).relative_to(SOURCE).as_posix() if tex else ''
  digest=hashlib.sha256((sourceKey+str(rgb)+str(alpha)).encode()).hexdigest()[:12];tn='VSC_F16StoreMap'+digest
  if tn not in textures:
   im=Image.open(tex).convert('RGBA') if tex else Image.new('RGBA',(4,4),(255,255,255,255))
   im=Image.merge('RGBA',tuple(im.getchannel(ch).point(lambda x,f=f:round(x*f)) for ch,f in zip('RGBA',(*rgb,alpha))))
   im.save(MEDIA/f'textures/Vehicles/{tn}.png');textures[tn]={'source':Path(tex).relative_to(SOURCE).as_posix() if tex else None,'rgb':rgb,'alpha':alpha}
  mn=name+'_%02d'%index;c.write_mesh(MEDIA/f'models/{mn}.txt',mn,vv,ff);write_x(mn,[v[:3] for v in vv],[v[3:6] for v in vv],[v[6:] for v in vv],ff)
  models.append({'model':mn,'texture':tn,'triangles':len(ff)})
 return models

def station(name):
 match=re.match('Station(\\d+)_',name)
 if match:return int(match[1])
 return {'LExtTank':4,'LExtTank6':4,'RExtTank':6,'RExtTank6':6,'VentralTank':5,'AN_ALQ-131':5,'AN_ALQ-184':5,'AN_ALQ-188':5,'Station_ACMIpod':1}.get(name)
def slug(s):return re.sub('[^a-zA-Z0-9]','',s)

def build():
 catalogue=[];pylons={};allmodels=[]
 for suffix in ('','-tip','-outer','-middle','-inner'):
  p=remember(SOURCE/f'Models/Armament/loads_models{suffix}.xml');xml=ET.parse(p).getroot()
  for node in xml.findall('model'):
   name=node.findtext('name');s=station(name)
   if 'smokewinder' in name:
    s=int(name[-1]);name='Station%d_Smokewinder%s'%(s,name[-2])
   if name=='CFTTanks':s=12
   ispylon=name in ['Centerpylon','Podpylon_right','Podpylon_left']
   if ispylon:s={'Centerpylon':5,'Podpylon_right':10,'Podpylon_left':11}[name]
   if s is None:raise AssertionError(('Unknown source station',name))
   l,r=compose((0,0,0),IDENTITY,node);objects=flatten(resolve(node.findtext('path'),p.parent),l,r,sensorSide=1 if s==11 else -1 if s==10 else 0)
   rack=[o for o in objects if '/Racks/' in o['source']];payload=[o for o in objects if o not in rack]
   key=re.sub('^Station\\d+_','',name)
   if key.startswith('Smokewinder'):key=key
   if name in ('LExtTank','RExtTank'):key='Tank370'
   if name in ('LExtTank6','RExtTank6'):key='Tank600'
   if name=='VentralTank':key='Tank300'
   if name=='CFTTanks':key='TankCFT450'
   if name=='Station_ACMIpod':key='ACMIpod'
   entry={'station':s,'key':key,'sourceName':name,'item':'VSCF16Store'+slug(key),'models':save('VSC_F16Store'+slug(name),payload) if ispylon else [],'rackModels':save('VSC_F16Rack'+slug(name),rack) if rack else [],'sourceObjects':[o['name'] for o in objects]}
   if rack:entry['rack']='VSCF16Rack'+slug(Path(rack[0]['source']).stem)
   components=defaultdict(list)
   for o in ([] if ispylon else payload):components[o.get('xmlChild','single')].append(o)
   entry['components']=[]
   for index,(child,batch) in enumerate(components.items()):
    # One physical item per store on a multi-ejector rack, not an inseparable bomb bundle.
    componentKey=key if not rack else Path(batch[0]['source']).stem
    entry['components'].append({'item':'VSCF16Store'+slug(componentKey),'key':componentKey,
      'models':save('VSC_F16Store'+slug(name)+'Part'+str(index+1),batch)})
   if key.startswith('Tank'):entry['gallons']=int(re.search(r'\d+',key)[0])
   if ispylon:pylons[str(s)]=entry
   else:catalogue.append(entry)
 for s,obj in [(4,'LWStation1'),(3,'LWStation2'),(2,'LWStation3'),(6,'RWStation1'),(7,'RWStation2'),(8,'RWStation3')]:
  remember(SOURCE/'Models/f16.ac');objects=[o for o in c.collect(SOURCE/'Models/f16.ac',set()) if o['name']==obj];assert len(objects)==1
  pylons[str(s)]={'station':s,'models':save('VSC_F16Pylon'+str(s),objects),'sourceObjects':[obj]}
 # Wingtip attachment mounts have no separate upstream geometry. Never remove a wing to fake a rail.
 for s in [1,9,12]:pylons[str(s)]={'station':s,'models':[],'sourceObjects':[]}
 for e in catalogue+list(pylons.values()):
  allmodels.extend(e['models']+e.get('rackModels',[]))
  for component in e.get('components',[]):allmodels.extend(component['models'])
 lines=['module Base {']
 for m in allmodels:lines.append(' model %s { mesh = %s, texture = Vehicles/%s, shader = %s, static = true, invertX = true, scale = 1.0, }'%(m['model'],m['model'],m['texture'],'vsc_glass' if textures[m['texture']]['alpha']<1 else 'vsc_surface'))
 (MEDIA/'scripts/VSC_F16StoreModels.txt').write_text('\n'.join(lines)+'\n}\n',encoding='utf-8',newline='\n')
 result={'revision':c.REVISION,'catalogue':catalogue,'pylons':pylons,'textures':textures,'sourceFiles':{s:hashlib.sha256((SOURCE/s).read_bytes()).hexdigest() for s in sorted(used)},'policy':'original geometry/UV; XML offsets and constant rotations; racks separate; no Nasal execution; CFT optional nonstandard Block40 upgrade'}
 (COMMON/'block40-stores.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
 print('Exported',len(catalogue),'store variants;',len(allmodels),'material meshes;',len(textures),'original-colour texture maps')
if __name__=='__main__':build()
