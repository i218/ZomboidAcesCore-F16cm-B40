"""Rigid attitude-instrument surfaces/pivots from the unchanged FlightGear cockpit."""
import json,math,xml.etree.ElementTree as ET
from pathlib import Path
from cockpit_static import transform,apply
from convert_f16 import to_pz
COMMON=Path(__file__).resolve().parents[1]
GAUGES=[('AttitudeMain','adi','ADI_sphere'),('AttitudeBackupDrum','AI','drum'),('AttitudeBackupBackground','AI','bkg'),('AttitudeBackupBank','AI','bank-index')]

def groups(parts,save,claimed,remainder):
 config=json.loads((COMMON/'source-tools/cockpit-static.json').read_text());out=[]
 for ident,root,obj in GAUGES:
  model=next(m for m in config['models'] if m['name']==root)
  loc,rot=transform(model['offsets']);xml=ET.parse(COMMON/'source-flightgear'/model['path']).getroot()
  def vector(v):return to_pz(apply(rot,(v[0],v[2],-v[1])))
  def point(v):
   a=apply(rot,(v[0],v[2],-v[1]));return to_pz(tuple(a[i]+loc[i] for i in range(3)))
  steps=[]
  for a in xml.findall('animation'):
   prop=a.findtext('property','')
   if a.findtext('type')!='rotate' or obj not in [x.text for x in a.findall('object-name')]:continue
   if 'roll-deg' not in prop and 'pitch-deg' not in prop:continue
   axis=vector(tuple(float(a.findtext('axis/'+k,'0')) for k in ('x','y','z')));length=math.sqrt(sum(x*x for x in axis));axis=tuple(x/length for x in axis)
   pivot=point(tuple(float(a.findtext('center/'+k+'-m','0')) for k in ('x','y','z')))
   steps.append(dict(input='roll' if 'roll-deg' in prop else 'pitch',factor=float(a.findtext('factor','1')),offset=float(a.findtext('offset-deg','0')),axis=dict(zip('xyz',axis)),pivot=dict(zip('xyz',pivot))))
  assert steps
  p=parts['Instruments/'+root+'/'+obj];indices=set(range(p['firstTriangle'],p['firstTriangle']+p['triangleCount']))
  assert not indices&claimed;claimed.update(indices);remainder.difference_update(indices)
  mesh='VSC_F16Motion'+ident
  out.append(dict(id=ident,part='VSCMotion'+ident,model=mesh,channel='fixed',pivot=(0,0,0),axis=(0,1,0),sign=1,limit=0,rate=180,objects=['Instruments/'+root+'/'+obj],triangles=save(mesh,indices),sourceTriangles=sorted(indices),optional=True,attitude=dict(steps=steps,source=model['path'])))
 # Upstream main-ADI power flags are selected only while its AC bus is off.
 flags=['ADI_aux-flag','ADI_gs-flag','ADI_loc-flag','ADI_off-flag'];indices=set()
 for name in flags:
  p=parts['Instruments/adi/'+name];indices.update(range(p['firstTriangle'],p['firstTriangle']+p['triangleCount']))
 assert not indices&claimed;claimed.update(indices);remainder.difference_update(indices)
 mesh='VSC_F16MotionAttitudePowerFlags'
 out.append(dict(id='AttitudePowerFlags',part='VSCMotionAttitudePowerFlags',model=mesh,channel='fixed',pivot=(0,0,0),axis=(0,1,0),sign=1,limit=0,rate=180,objects=['Instruments/adi/'+n for n in flags],triangles=save(mesh,indices),sourceTriangles=sorted(indices),optional=True,instrumentLight=0))
 return out
