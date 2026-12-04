"""Original cockpit controls: geometry/UV preserved; no interactive FG code imported."""
import json,math,xml.etree.ElementTree as ET
from pathlib import Path
from cockpit_static import transform,apply
from convert_f16 import to_pz
COMMON=Path(__file__).resolve().parents[1]
SPECS=[
 ('Stick','F-16-FS',None,{'controls/flight/elevator':'pitch','controls/flight/aileron':'roll'}),
 ('Throttle','Throttle',None,{'controls/engines/engine/throttle-movement':'throttle'}),
 ('PedalL','RudderPedals',['LHPedal'],{'controls/flight/rudder':'yaw','controls/gear/brake-left':'brake'}),
 ('PedalR','RudderPedals',['RHPedal'],{'controls/flight/rudder':'yaw','controls/gear/brake-right':'brake'}),
 ('GearHandle','LeftAuxConsole',['gear_lever','gear_lever_light'],{'controls/gear/gear-down':'gear'}),
 ('LandingLightSwitch','LeftAuxConsole',['light-land-switch','light-land-switch.01'],{'controls/lighting/landing-light':'lights'}),
 ('ParkingSwitch','LeftAuxConsole',['SW_PARKING_BRAKE'],{'controls/gear/brake-parking':'parking'}),
 ('SpeedBrakeDrum','LeftAuxConsole',['SPEED_BRAKE_drum'],{'surface-positions/speedbrake-pos-anim-lag':'airbrake'}),
 ('AltFlapsSwitch','LeftConsole',['SW_ALT_FLAPS_50'],{'controls/flight/alt-flaps':'landing'}),
 ('NavigationSwitch','LeftConsole',['SW_MASTER_50'],{'controls/lighting/ext-lighting-panel/master':'navigation'}),
 ('PositionSwitch','LeftConsole',['SW_WING-TAIL_50'],{'controls/lighting/ext-lighting-panel/wing-tail':'navigation'}),
 ('MasterFuelSwitch','LeftConsole',['SW_MASTER_FUEL'],{'fdm/jsbsim/elec/switches/master-fuel-cmd':'power'}),
]
def groups(parts,save,claimed,remainder):
 cfg=json.loads((COMMON/'source-tools/cockpit-static.json').read_text());out=[]
 for ident,root,names,properties in SPECS:
  m=next(m for m in cfg['models'] if m['name']==root);loc,rot=transform(m['offsets'])
  x=ET.parse(COMMON/'source-flightgear'/m['path']).getroot();anims=[a for a in x.findall('animation') if a.findtext('type') in ('rotate','translate','knob') and a.findtext('property') in properties]
  if names is None:
   if root=='Throttle':names=[p.rsplit('/',1)[-1] for p in parts if p.startswith('Instruments/Throttle/')]
   else:names=[n.text for n in anims[0].findall('object-name')]
  anims=[a for a in anims if set(names)&{n.text for n in a.findall('object-name')}]
  assert anims, (ident,names,'No selected source animation')
  def vector(v):return to_pz(apply(rot,(v[0],v[2],-v[1])))
  def point(v):
   a=apply(rot,(v[0],v[2],-v[1]));return to_pz(tuple(a[i]+loc[i] for i in range(3)))
  steps=[]
  for a in anims:
   kind='translate' if a.findtext('type')=='translate' else 'rotate'
   axis=vector(tuple(float(a.findtext('axis/'+k,'0')) for k in ('x','y','z')));length=math.sqrt(sum(v*v for v in axis));assert length>0
   factor=float(a.findtext('factor','1'))
   if ident=='SpeedBrakeDrum':factor=90.0 # Our normalized 0/1 command -> visible quarter-turn; no FG degree-valued lag channel.
   offset=float(a.findtext('offset-m' if kind=='translate' else 'offset-deg','0'))
   if kind=='rotate':factor=math.radians(factor);offset=math.radians(offset)
   step=dict(kind=kind,input=properties[a.findtext('property')],factor=factor,offset=offset,axis=dict(zip('xyz',(v/length for v in axis))))
   if kind=='rotate':step['pivot']=dict(zip('xyz',point(tuple(float(a.findtext('center/'+k+'-m','0')) for k in ('x','y','z')))))
   steps.append(step)
  assert steps
  indices=set();objects=[]
  for name in names:
   key='Instruments/'+root+'/'+name;assert key in parts,key;p=parts[key]
   indices.update(range(p['firstTriangle'],p['firstTriangle']+p['triangleCount']));objects.append(key)
  assert not indices&claimed;claimed.update(indices);remainder.difference_update(indices)
  mesh='VSC_F16Cockpit'+ident
  out.append(dict(id='Cockpit'+ident,part='VSCCockpit'+ident,model=mesh,channel='fixed',pivot=(0,0,0),axis=(0,1,0),sign=1,limit=0,rate=180,
   objects=objects,triangles=save(mesh,indices),sourceTriangles=sorted(indices),optional=True,cockpit=dict(steps=steps,source=m['path'])))
 for g in out:
  if g['id']=='CockpitSpeedBrakeDrum':g['cockpitLight']=True
 return out
