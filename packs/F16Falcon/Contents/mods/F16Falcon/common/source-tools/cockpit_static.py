"""Bake selected FlightGear cockpit models at rest; no Nasal/canvas or live gauges.
Offsets follow SimGear SGReaderWriterXML: pitch(Y), roll(X), heading(Z), then translation.
Only geometry and existing diffuse maps are imported; source files remain unchanged.
"""
import json, math, os, xml.etree.ElementTree as ET
from pathlib import Path
IDENTITY=(1,0,0,0,1,0,0,0,1)
def mul(a,b):return tuple(sum(a[r*3+k]*b[k*3+c] for k in range(3)) for r in range(3) for c in range(3))
def apply(a,v):return tuple(sum(a[r*3+k]*v[k] for k in range(3)) for r in range(3))
def rotation(axis,degrees):
 c=math.cos(math.radians(degrees));s=math.sin(math.radians(degrees))
 return ((1,0,0,0,c,-s,0,s,c),(c,0,s,0,1,0,-s,0,c),(c,-s,0,s,c,0,0,0,1))[axis]
def transform(offsets):
 # AC (X,Y,Z) -> FG (X,-Z,Y), proper rotation, no mirroring.
 ac_to_fg=(1,0,0,0,0,-1,0,1,0);fg_to_ac=(1,0,0,0,0,1,0,-1,0)
 r=mul(rotation(2,offsets.get('heading-deg',0)),mul(rotation(0,offsets.get('roll-deg',0)),rotation(1,offsets.get('pitch-deg',0))))
 return apply(fg_to_ac,tuple(offsets.get(k+'-m',0) for k in ('x','y','z'))),mul(fg_to_ac,mul(r,ac_to_fg))
def collect_cockpit(source,collect):
 config=json.loads((Path(__file__).parent/'cockpit-static.json').read_text())
 objects=[];roots=[]
 def resolve(path,parent):
  if path.startswith('/Aircraft/Instruments-3d/altimeter/'):
   return source/'Generic/altimeter'/Path(path).name
  return source/path.removeprefix('Aircraft/f16/') if path.startswith('Aircraft/f16/') else parent/path
 def visit(path,loc,rot,prefix,chain):
  path=path.resolve();assert path not in chain,'Cyclic cockpit reference'
  xml=ET.parse(path).getroot()
  local_loc,local_rot=transform({n.tag:float(n.text) for n in xml.findall('offsets/*')})
  shift=apply(rot,local_loc);loc=tuple(loc[i]+shift[i] for i in range(3));rot=mul(rot,local_rot)
  own=xml.findtext('path')
  if own and own.endswith('.ac'):
   mesh=resolve(own,path.parent)
   batch=collect(mesh,set(config['excludeObjects']),parentloc=loc,parentrot=rot,prefix=prefix+'/')
   for o in batch:
    if o['texture'] and not ((source/o['source']).parent/o['texture']).exists():
     # Upstream knob references the wrong directory. Reuse its original map.
     alias={'temp.zKnob.png':'Models/Cockpit/Main/temp.zKnob.png','navFreq.png':'Models/Cockpit/Main/navFreq.png','tranbg.png':'Models/Cockpit/Avionics/MFD/tranbg.png'}
     assert Path(o['texture']).name in alias,'Missing cockpit map '+o['texture']
     o['texture']=os.path.relpath(source/alias[Path(o['texture']).name],(source/o['source']).parent).replace('\\','/')
   objects.extend(batch)
  for child in xml.findall('model'):
   ref=child.findtext('path');name=child.findtext('name') or Path(ref or '').stem
   if not ref or any(s.lower() in name.lower() for s in config['excludeModels']):continue
   local_loc,local_rot=transform({n.tag:float(n.text) for n in child.findall('offsets/*')})
   shift=apply(rot,local_loc)
   visit(resolve(ref,path.parent),tuple(loc[i]+shift[i] for i in range(3)),mul(rot,local_rot),prefix+'/'+name,chain|{path})
 for model in config['models']:
  loc,rot=transform(model['offsets'])
  before=len(objects);visit(source/model['path'],loc,rot,'Instruments/'+model['name'],set())
  roots.append(dict(name=model['name'],path=model['path'],objects=len(objects)-before,offsets=model['offsets']))
 return objects,roots
