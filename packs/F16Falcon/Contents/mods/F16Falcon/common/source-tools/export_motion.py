"""Split original FlightGear rigid parts, retaining source atlas and hinge axes.
Full reference TXT/X remain for provenance, silhouette and regression checks.
No third-party implementation code is included.
"""
import json, math, numbers, re, xml.etree.ElementTree as ET
from pathlib import Path
from export_runtime import read, write_x
from convert_f16 import write_mesh
COMMON=Path(__file__).resolve().parents[1]
MEDIA=COMMON.parent/'42/media'
GROUPS=[
 ('BrakeRU',['RightUpperSpeedbrake'],'airbrake'),
 ('BrakeRL',['RightLowerSpeedbrake'],'airbrake'),
 ('BrakeLU',['LeftUpperSpeedbrake'],'airbrake'),
 ('BrakeLL',['LeftLowerSpeedbrake'],'airbrake'),
 ('Rudder',['Rudder.'+str(i).zfill(3) for i in range(1,7)],'yaw'),
 ('TailR',['RightUpperHorizonTail','RightLowerHorizonTail'],'tailRight'),
 ('TailL',['LeftUpperHorizonTail','LeftLowerHorizonTail'],'tailLeft'),
 ('FlapR',['RightUpperFlap','RightLowerFlap'],'flapRight'),
 ('FlapL',['LeftUpperFlap','LeftLowerFlap'],'flapLeft'),
 ('AileronR',['RightUpperAileron','RightLowerAileron'],'aileronRight'),
 ('AileronL',['LeftUpperAileron','LeftLowerAileron'],'aileronLeft'),
 ('LefR',['RightUpperLef','RightLowerLef'],'lef'),
 ('LefL',['LeftUpperLef','LeftLowerLef'],'lef'),
 ('Canopy',['CanopyFrame','CanopyFrameInner'],'canopy'),
 ('NoseStrut',['FrontLowerStrut'],'nose'),
]
def fg_to_pz(v): return (-v[1],v[2],-v[0])

def lua_value(value):
 if isinstance(value,dict):return '{'+','.join('['+json.dumps(str(k))+']='+lua_value(v) for k,v in value.items())+'}'
 if isinstance(value,(list,tuple)):return '{'+','.join(lua_value(v) for v in value)+'}'
 if isinstance(value,str):return json.dumps(value)
 if isinstance(value,bool):return 'true' if value else 'false'
 if value is None:return 'nil'
 if isinstance(value,numbers.Integral):return str(int(value))
 if isinstance(value,numbers.Real):
  number=float(value)
  if not math.isfinite(number):raise ValueError('Non-finite Lua number')
  return repr(number)
 raise TypeError('Unsupported Lua value: '+type(value).__name__)

def build():
 report=json.loads((COMMON/'block40-import.json').read_text(encoding='utf-8'))
 vertices,normals,uvs,faces=read('VSC_F16Block40')
 parts={p['name']:p for p in report['parts']}
 xml=ET.parse(COMMON/'source-flightgear/Models/F-16.xml',parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))).getroot()
 animations=xml.findall('animation')
 # These two legacy hinges are commented upstream, not live FlightGear animations.
 # Preserve their actual coordinates instead of inventing a new hinge or mirroring UVs.
 aileronAnimations=[]
 for node in xml.iter():
  if node.tag is ET.Comment and (node.text or '').strip().startswith('animation>'):
   a=ET.fromstring('<'+node.text.strip()+'>')
   if any('Aileron' in (x.text or '') for x in a.findall('object-name')):aileronAnimations.append(a)
 from cockpit_selection import selection
 cockpitSelection=selection();hidden=set(cockpitSelection['excludedParts']);excluded=set(cockpitSelection['excludedTriangles'])
 parts={name:p for name,p in parts.items() if name not in hidden}
 claimed=set(); groups=[]; remainder=set(range(len(faces)))-excluded
 def save(name,indices):
  mapping={}; vv=[]; ff=[]
  for i in sorted(indices):
   f=[]
   for old in faces[i]:
    if old not in mapping: mapping[old]=len(vv);vv.append(vertices[old]+normals[old]+uvs[old])
    f.append(mapping[old])
   ff.append(tuple(f))
  write_mesh(MEDIA/f'models/{name}.txt',name,vv,ff)
  write_x(name,[v[:3] for v in vv],[v[3:6] for v in vv],[v[6:8] for v in vv],ff)
  return len(ff)
 for id,names,channel in GROUPS:
  indices=set()
  for name in names:
   assert name in parts, 'Missing source object '+name
   p=parts[name];indices.update(range(p['firstTriangle'],p['firstTriangle']+p['triangleCount']))
  assert not indices & claimed,'Overlapping animated parts'
  claimed.update(indices);remainder.difference_update(indices)
  candidates=aileronAnimations if channel.startswith('aileron') else animations
  a=next(a for a in candidates if a.findtext('type')=='rotate' and names[0] in [n.text for n in a.findall('object-name')])
  pivot=fg_to_pz(tuple(float(a.findtext('center/'+k+'-m','0')) for k in ('x','y','z')))
  axis=fg_to_pz(tuple(float(a.findtext('axis/'+k,'0')) for k in ('x','y','z')))
  if channel.startswith('aileron') and a.find('axis/x1-m') is not None:
   pivot=fg_to_pz(tuple(float(a.findtext('axis/'+k+'1-m')) for k in ('x','y','z')))
   axis=fg_to_pz(tuple(float(a.findtext('axis/'+k+'2-m'))-float(a.findtext('axis/'+k+'1-m')) for k in ('x','y','z')))
  length=math.sqrt(sum(v*v for v in axis));axis=tuple(v/length for v in axis)
  limit=abs(float(a.findtext('factor','1')))
  if channel=='lef': limit=25.0 # Source property carries degrees; our channel is normalized.
  if channel in ('flapRight','flapLeft'): limit=25.0 # pack automatic flaperon down travel
  if channel.startswith('tail'): limit=25.0 # source factor 57.3 converts radians, not travel limit
  factor=float(a.findtext('factor','1'))
  g=dict(id=id,part='VSCMotion'+id,model='VSC_F16Motion'+id,channel=channel,pivot=pivot,axis=axis,
         sign=1 if channel=='nose' else (1 if factor>=0 else -1),limit=limit,objects=names,triangles=save('VSC_F16Motion'+id,indices),sourceTriangles=sorted(indices))
  if channel=='lef' or channel.startswith('aileron'):g['optional']=True
  if channel.startswith('aileron'):g['hingeSource']='commented-source-animation'
  g['rate']=80 if channel.startswith('aileron') else 25 if channel=='lef' else 40 if channel=='canopy' else 120 if channel=='airbrake' else 180
  groups.append(g)
 # Original nose tire is exported separately from the airframe reference.
 wheel=next(w for w in report['wheelMeshes'] if w['object']=='FrontTire')
 wv,wn,wu,wf=read(wheel['mesh']);centre=wheel['centre']
 absolute=[tuple(v[i]+centre[i] for i in range(3)) for v in wv]
 name='VSC_F16MotionNoseWheel'
 write_mesh(MEDIA/f'models/{name}.txt',name,[v+n+u for v,n,u in zip(absolute,wn,wu)],wf)
 write_x(name,absolute,wn,wu,wf)
 strut=next(g for g in groups if g['id']=='NoseStrut')
 groups.append(dict(id='NoseWheel',part='VSCMotionNoseWheel',model=name,channel='nose',pivot=strut['pivot'],axis=strut['axis'],sign=strut['sign'],limit=strut['limit'],rate=strut['rate'],objects=['FrontTire'],triangles=len(wf),sourceTriangles=[],wheelPart='TireFrontLeft',wheelPivot=centre,wheelRadius=0.23,wheelAxis=(1,0,0)))
 for objectName,id,part in [('LeftMainTire','MainWheelL','TireRearLeft'),('RightMainTire','MainWheelR','TireRearRight')]:
  wheel=next(w for w in report['wheelMeshes'] if w['object']==objectName)
  vv,nn,uu,ff=read(wheel['mesh']);centre=wheel['centre'];absolute=[tuple(v[i]+centre[i] for i in range(3)) for v in vv]
  name='VSC_F16Motion'+id
  a=next(a for a in animations if a.findtext('type')=='spin' and objectName in [n.text for n in a.findall('object-name')])
  axis=fg_to_pz(tuple(float(a.findtext('axis/'+k+'2-m'))-float(a.findtext('axis/'+k+'1-m')) for k in ('x','y','z')))
  length=math.sqrt(sum(v*v for v in axis));axis=tuple(v/length for v in axis)
  # Keep +X axle convention so signed longitudinal travel produces the same rolling direction.
  if axis[0]<0:axis=tuple(-v for v in axis)
  # Source unloaded tires lean top-out/bottom-in. Set the deployed wheels bottom-out.
  # Rotate geometry, normals and rolling axle together; never reflect UVs or move the hub.
  correction=-2*math.atan2(axis[1],axis[0]);c,s=math.cos(correction),math.sin(correction)
  def roll(v):return (c*v[0]-s*v[1],s*v[0]+c*v[1],v[2])
  absolute=[tuple(a+b for a,b in zip(roll(v),centre)) for v in vv]
  nn=[roll(n) for n in nn];axis=roll(axis)
  write_mesh(MEDIA/f'models/{name}.txt',name,[v+n+u for v,n,u in zip(absolute,nn,uu)],ff);write_x(name,absolute,nn,uu,ff)
  groups.append(dict(id=id,part='VSCMotion'+id,model=name,channel='wheel',pivot=centre,axis=(0,1,0),sign=1,limit=0,rate=180,objects=[objectName],triangles=len(ff),sourceTriangles=[],wheelPart=part,wheelPivot=centre,wheelRadius=0.30345,wheelAxis=axis,deployedCamberCorrectionDegrees=math.degrees(correction)))
 # Glass is an independent draw/material; the opaque frame retains its own motion.
 for id,names,channel in [('CanopyGlass',['CanopyForwardOutside'],'canopy')]:
  indices=set()
  for objectName in names:
   p=parts[objectName];indices.update(range(p['firstTriangle'],p['firstTriangle']+p['triangleCount']))
  assert not indices & claimed
  claimed.update(indices);remainder.difference_update(indices)
  hinge=next(g for g in groups if g['id']=='Canopy')
  g={k:hinge[k] for k in ('pivot','axis','sign','limit','rate')}
  g.update(id=id,part='VSCMotion'+id,model='VSC_F16Motion'+id,channel=channel,objects=names,
           triangles=save('VSC_F16Motion'+id,indices),sourceTriangles=sorted(indices),glass=True)
  groups.append(g)
 # Separate scissor links so each receives its own upstream folding hierarchy.
 for id,names,required in [
   ('NoseSupport',['FrontAftStrut','FrontUpperStrut'],'SuspensionFrontLeft'),
   ('MainStrutL',['LeftLowerMainStrut','LeftInnerStrut','LeftOuterLowerStrut','LeftOuterUpperStrut','LeftUpperMainStrut'],'SuspensionRearLeft'),
   ('MainStrutR',['RightLowerMainStrut','RightInnerStrut','RightOuterLowerStrut','RightOuterUpperStrut','RightUpperMainStrut'],'SuspensionRearRight')]:
  for index,objectName in enumerate(names):
   child=id if index==0 else id+'Link%02d'%index;p=parts[objectName]
   indices=set(range(p['firstTriangle'],p['firstTriangle']+p['triangleCount']))
   assert not indices & claimed;claimed.update(indices);remainder.difference_update(indices)
   groups.append(dict(id=child,part='VSCMotion'+child,model='VSC_F16Motion'+child,channel='fixed',pivot=(0,0,0),axis=(0,1,0),sign=1,limit=0,rate=180,objects=[objectName],triangles=save('VSC_F16Motion'+child,indices),sourceTriangles=sorted(indices),visibleParts=[required]))
 for id,names in [('GearDoorNose',['ExternalFrontGearDoor']),('GearDoorNoseInner',['InternalFrontGearDoor']),('GearDoorL',['ExternalLeftMainDoor']),('GearDoorR',['ExternalRightMainDoor'])]:
  indices=set()
  for objectName in names:
   p=parts[objectName];indices.update(range(p['firstTriangle'],p['firstTriangle']+p['triangleCount']))
  assert not indices & claimed;claimed.update(indices);remainder.difference_update(indices)
  groups.append(dict(id=id,part='VSCMotion'+id,model='VSC_F16Motion'+id,channel='fixed',pivot=(0,0,0),axis=(0,1,0),sign=1,limit=0,rate=180,objects=names,triangles=save('VSC_F16Motion'+id,indices),sourceTriangles=sorted(indices)))
 # Preserve the original nose-gear select, independently of its rotation hierarchy.
 noseSelect=next(a for a in animations if a.findtext('type')=='select'
    and a.findtext('condition/not/equals/property')=='gear/gear[0]/position-norm'
    and float(a.findtext('condition/not/equals/value'))==0)
 noseHidden={n.text for n in noseSelect.findall('object-name')}
 # XML order is a transform hierarchy: root folding wraps downstream twists/spin.
 for g in groups:
  if g['id']=='NoseStrut':g['visibleParts']=['SuspensionFrontLeft']
  if g.get('wheelPart'):g['visibleParts']=[g['wheelPart'],g['wheelPart'].replace('Tire','Suspension')]
  objectName=g['objects'][0]
  selected=[a for a in animations if a.findtext('type')=='rotate' and 'gear/gear[' in a.findtext('property','') and 'position-norm' in a.findtext('property','') and objectName in [x.text for x in a.findall('object-name')]]
  if not selected and ('Strut' in objectName):
   parent='LeftLowerMainStrut' if objectName.startswith('Left') else 'RightLowerMainStrut' if objectName.startswith('Right') else None
   selected=[a for a in animations if a.findtext('type')=='rotate' and 'position-norm' in a.findtext('property','') and parent in [x.text for x in a.findall('object-name')]][:1]
  if not selected:continue
  steps=[]
  for a in selected:
   pivot=fg_to_pz(tuple(float(a.findtext('center/'+k+'-m','0')) for k in ('x','y','z')))
   axis=fg_to_pz(tuple(float(a.findtext('axis/'+k,'0')) for k in ('x','y','z')));length=math.sqrt(sum(v*v for v in axis));axis=tuple(v/length for v in axis)
   step=dict(pivot=dict(zip('xyz',pivot)),axis=dict(zip('xyz',axis)),factor=float(a.findtext('factor','1')),offset=float(a.findtext('offset-deg','0')))
   for xml,key in [('min-deg','minimum'),('max-deg','maximum')]:
    if a.findtext(xml) is not None:step[key]=float(a.findtext(xml))
   steps.append(step)
  g['retraction']=dict(steps=steps)
  if set(g['objects']) & noseHidden:
   assert set(g['objects'])<=noseHidden,'mixed select visibility in one rigid carrier'
   g['retraction']['hideWhenStowed']=True
  if g['id']=='GearDoorNoseInner':
   # Before the split, this exact inner surface occupied the second texture leaf.
   # Reuse its persisted part ID so saved aircraft have no orphan visible inner door.
   g['part']='VSCMotionGearDoorNoseTexture01';g['optional']=True
  if g['id'].startswith('GearDoor'):g['retraction']['door']='nose' if g['id'].startswith('GearDoorNose') else 'main'
 # The GE petal XML lives in the child nozzle model, under its static parent transform.
 # Keep original triangles/UVs; attach each original liner sector to its matching petal.
 nozzleXml=ET.parse(COMMON/'source-flightgear/Models/nozzle-GE.xml').getroot()
 def nozzle_point(point):
  # FG -> AC3D, model offset, then the same reversed static parent hierarchy as import.
  ac=(point[0]+4.61285,point[2],-point[1])
  for a in reversed(animations):
   if 'GE_nozzle' not in [n.text for n in a.findall('object-name')]:continue
   if a.findtext('type')=='translate':
    delta=tuple(float(a.findtext('axis/'+k,'0'))*float(a.findtext('offset-m','0')) for k in ('x','y','z'))
    delta=(delta[0],delta[2],-delta[1]);ac=tuple(ac[i]+delta[i] for i in range(3))
   elif a.findtext('type')=='scale':
    center=tuple(float(a.findtext('center/'+k+'-m','0')) for k in ('x','y','z'))
    scale=tuple(float(a.findtext(k+'-offset','1')) for k in ('x','y','z'))
    ac=tuple((ac[i]-center[i])*scale[i]+center[i] for i in range(3))
  from convert_f16 import to_pz
  return to_pz(ac)
 nozzleGroups=[]
 for number in range(24,36):
  obj='NozzlePetal.%03d'%number;name='GE/'+obj;source=parts[name]
  indices=set(range(source['firstTriangle'],source['firstTriangle']+source['triangleCount']))
  a=next(a for a in nozzleXml.findall('animation') if a.findtext('type')=='rotate' and obj in [n.text for n in a.findall('object-name')])
  fg=tuple(float(a.findtext('center/'+k+'-m')) for k in ('x','y','z'));pivot=nozzle_point(fg)
  tip=nozzle_point(tuple(fg[i]+float(a.findtext('axis/'+k,'0')) for i,k in enumerate(('x','y','z'))))
  axis=tuple(tip[i]-pivot[i] for i in range(3));length=math.sqrt(sum(x*x for x in axis));axis=tuple(x/length for x in axis)
  factor=float(a.findtext('factor'));id='NozzlePetal%02d'%(number-23)
  verticesInPetal={j for i in indices for j in faces[i]}
  sectorAngle=math.atan2(sum(vertices[j][1] for j in verticesInPetal),sum(vertices[j][0] for j in verticesInPetal))
  nozzleGroups.append(dict(sectorAngle=sectorAngle,id=id,part='VSCMotion'+id,model='VSC_F16Motion'+id,channel='nozzle',pivot=pivot,axis=axis,
     sign=1 if factor>=0 else -1,limit=abs(factor),rate=18,objects=[name],sourceTriangles=sorted(indices)))
 # The original liner is a 24-segment cone. Rigid sectors follow the outer leaves;
 # this deliberately replaces the original game's whole-liner radial-scale animation.
 inner=parts['GE/InNozzleR'];innerIndices=range(inner['firstTriangle'],inner['firstTriangle']+inner['triangleCount'])
 for i in innerIndices:
  # Angular interval midpoint keeps both triangles of each original quad together.
  angles=[math.atan2(vertices[j][1],vertices[j][0]) for j in faces[i]]
  differences=[math.atan2(math.sin(a-angles[0]),math.cos(a-angles[0])) for a in angles]
  angle=angles[0]+(min(differences)+max(differences))/2
  g=min(nozzleGroups,key=lambda g:abs(math.atan2(math.sin(angle-g['sectorAngle']),math.cos(angle-g['sectorAngle']))))
  g['sourceTriangles'].append(i)
 for g in nozzleGroups:
  indices=set(g['sourceTriangles']);assert not indices & claimed
  claimed.update(indices);remainder.difference_update(indices)
  g['objects'].append('GE/InNozzleR [sector]');g['triangles']=save(g['model'],indices);g['sourceTriangles']=sorted(indices)
  groups.append(g)
 from export_attitude import groups as attitude_groups
 groups.extend(attitude_groups(parts,save,claimed,remainder))
 from export_cockpit import groups as cockpit_groups
 groups.extend(cockpit_groups(parts,save,claimed,remainder))
 # Append new LEF carriers after established logical groups; preserve existing render/order identities.
 groups.sort(key=lambda g:g['channel']=='lef' or g['channel'].startswith('aileron'))
 # Append the original compressor rotor after established carriers, preserving saved IDs/order.
 names=['FanR','FanRCentre'];indices=set()
 for name in names:
  part=parts[name];indices.update(range(part['firstTriangle'],part['firstTriangle']+part['triangleCount']))
 assert not indices & claimed
 claimed.update(indices);remainder.difference_update(indices)
 spin=next(a for a in animations if a.findtext('type')=='spin' and names[0] in [n.text for n in a.findall('object-name')])
 pivot=fg_to_pz(tuple(float(spin.findtext('center/'+k+'-m','0')) for k in ('x','y','z')))
 axis=fg_to_pz(tuple(float(spin.findtext('axis/'+k,'0')) for k in ('x','y','z')))
 groups.append(dict(id='EngineFan',part='VSCMotionEngineFan',model='VSC_F16MotionEngineFan',channel='engineFan',pivot=pivot,axis=axis,
   sign=1,limit=0,rate=0,objects=names,triangles=save('VSC_F16MotionEngineFan',indices),sourceTriangles=sorted(indices),engineSpin=True,optional=True))
 rear=parts['CanopyBackOutside'];rearIndices=set(range(rear['firstTriangle'],rear['firstTriangle']+rear['triangleCount']))
 assert not rearIndices & claimed
 remainder.difference_update(rearIndices)
 staticGlass=[dict(id='RearGlass',part='VSCFixedRearGlass',model='VSC_F16RearGlass',objects=['CanopyBackOutside'],
                   triangles=save('VSC_F16RearGlass',rearIndices),sourceTriangles=sorted(rearIndices))]
 # The material is deliberately clearer than the upstream 45%-opaque gold canopy.
 from PIL import Image
 rgba=(235,211,155,36)
 Image.new('RGBA',(8,8),rgba).save(MEDIA/'textures/Vehicles/VSC_F16CanopyGlass.png')
 (COMMON/'block40-glass.json').write_text(json.dumps(dict(shader='vsc_glass',texture='Vehicles/VSC_F16CanopyGlass',
    rgba=rgba,sourceOpacity=0.45,sourceObjects=['CanopyForwardOutside','CanopyBackOutside'],
    nativeFresnelGain=0.25,nativeShininess=96,viewpoint='native ModelDraws GLASS pass',refraction=False),indent=2)+'\n',encoding='utf-8',newline='\n')
 save('VSC_F16Airframe',remainder)
 output=dict(reference='VSC_F16Block40',airframe='VSC_F16Airframe',referenceTriangles=len(faces),airframeTriangles=len(remainder),groups=groups,staticGlass=staticGlass,cockpitSelection=cockpitSelection)
 (COMMON/'block40-motion.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8',newline='\n')
 def vec(v):return '{x=%.9f,y=%.9f,z=%.9f}'%tuple(v)
 lua=['-- Generated source hinges; regenerate with common/source-tools/export_motion.py.', 'F16=F16 or {}','F16.MotionDefinition={']
 for g in groups:
  lua.append(' {part="%s",model="%s",channel="%s",pivot=%s,axis=%s,sign=%d,limit=%.6f,rate=%.6f},'%(g['part'],g['model'],g['channel'],vec(g['pivot']),vec(g['axis']),g['sign'],g['limit'],g['rate']))
  if 'wheelPart' in g:
   lua[-1]=lua[-1][:-2]+',wheelPart="%s",wheelPivot=%s,wheelRadius=%.6f,wheelAxis=%s},'%(g['wheelPart'],vec(g['wheelPivot']),g['wheelRadius'],vec(g['wheelAxis']))
  if 'visibleParts' in g:lua[-1]=lua[-1][:-2]+',visibleParts={'+','.join('"'+p+'"' for p in g['visibleParts'])+'}},'
  if 'retraction' in g:lua[-1]=lua[-1][:-2]+',retraction='+lua_value(g['retraction'])+'},'
  if g.get('optional'):lua[-1]=lua[-1][:-2]+',optional=true},'
  if 'attitude' in g:lua[-1]=lua[-1][:-2]+',attitude='+lua_value(g['attitude'])+',optional=true},'
  if 'cockpit' in g:lua[-1]=lua[-1][:-2]+',cockpit='+lua_value(g['cockpit'])+',optional=true},'
  if g.get('engineSpin'):lua[-1]=lua[-1][:-2]+',engineSpin=true},'
  if 'instrumentLight' in g:lua[-1]=lua[-1][:-2]+',instrumentLight='+str(g['instrumentLight'])+',optional=true},'
 lua+=['}','return F16.MotionDefinition']
 (MEDIA/'lua/shared/F16/MotionDefinition.lua').write_text('\n'.join(lua)+'\n',encoding='utf-8',newline='\n')
 models=['module Base {']
 for name in ['VSC_F16Airframe']+[g['model'] for g in groups]+[g['model'] for g in staticGlass]:
  glass=name in {g['model'] for g in groups if g.get('glass')} | {g['model'] for g in staticGlass}
  material='texture = Vehicles/VSC_F16CanopyGlass, shader = vsc_glass' if glass else 'shader = vsc_aircraft'
  models.append(' model %s { mesh = %s, %s, static = true, invertX = true, scale = 1.0, }'%(name,name,material))
 models.append('}')
 (MEDIA/'scripts/VSC_F16MotionModels.txt').write_text('\n'.join(models)+'\n',encoding='utf-8',newline='\n')
 script=MEDIA/'scripts/VSC_F16Block40.txt';text=script.read_text(encoding='utf-8')
 text=text.replace('file = VSC_F16Block40, scale = 1.0, offset','file = VSC_F16Airframe, scale = 1.0, offset')
 start='        /* BEGIN GENERATED MOTION CARRIERS */';end='        /* END GENERATED MOTION CARRIERS */'
 text=re.sub(re.escape(start)+'.*?'+re.escape(end)+r'\n', '', text, flags=re.S)
 blocks=[start]
 for g in groups:
  if g.get('glass'):continue
  blocks.append('        part %s { category = nodisplay, model pose { file = %s, scale = 1.0, offset = 0 0 0, rotate = 0 0 0, } lua { create = F16.MotionParts.init, init = F16.MotionParts.init, } }'%(g['part'],g['model']))
 blocks.append(end)
 text=text.replace('part TireFrontLeft { model InflatedTirePlusWheel { file = VSC_F16NoseWheel, scale = 1.0, } }','part TireFrontLeft { model InflatedTirePlusWheel { file = Vehicles_Wheel, scale = 0.001, } }')
 for part in ('TireRearLeft','TireRearRight'):
  text=re.sub(r'part '+part+r' { model InflatedTirePlusWheel { file = [^,]+, scale = [^,]+, } }', 'part '+part+' { model InflatedTirePlusWheel { file = Vehicles_Wheel, scale = 0.001, } }',text)
 anchor='        /* BEGIN GENERATED INSTRUMENT LIGHTS */' if '        /* BEGIN GENERATED INSTRUMENT LIGHTS */' in text else '        passenger FrontLeft'
 text=text.replace(anchor,'\n'.join(blocks)+'\n'+anchor)
 glassStart='        /* BEGIN GENERATED GLASS CARRIERS */';glassEnd='        /* END GENERATED GLASS CARRIERS */'
 text=re.sub(re.escape(glassStart)+'.*?'+re.escape(glassEnd)+r'\n','',text,flags=re.S)
 glassBlocks=[glassStart]
 for g in staticGlass+[g for g in groups if g.get('glass')]:
  glassBlocks.append('        part %s { category = nodisplay, model pose { file = %s, scale = 1.0, offset = 0 0 0, rotate = 0 0 0, } lua { create = F16.MotionParts.init, init = F16.MotionParts.init, } }'%(g['part'],g['model']))
 glassBlocks.append(glassEnd)
 glassAnchor='        /* BEGIN SERVICE STENCILS */' if '        /* BEGIN SERVICE STENCILS */' in text else '        passenger FrontLeft'
 text=text.replace(glassAnchor,'\n'.join(glassBlocks)+'\n'+glassAnchor,1)
 script.write_text(text,encoding='utf-8',newline='\n')
 print('Split motion: %d rigid groups, %d static + %d moving/glass + %d excluded = %d source triangles'%(len(groups),len(remainder),len(claimed)+len(rearIndices),len(excluded),len(faces)))
if __name__=='__main__':build()
