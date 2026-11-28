"""Add source oleo kinematics and two independently moving throttle details.
Existing carrier IDs, source triangles, material pages and stowed poses are preserved.
"""
from pathlib import Path
import json,math,re,xml.etree.ElementTree as E
from export_runtime import read,write_x
from export_hook import save
from convert_f16 import to_pz
from cockpit_static import transform,apply
from export_motion import lua_value,fg_to_pz
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
def unit(v):
 n=math.sqrt(sum(x*x for x in v));assert n>1e-9;return tuple(x/n for x in v)
def vec(v):return dict(zip('xyz',v))
def axis(a,point,vector):
 if a.find('axis/x1-m')is not None:
  first=tuple(float(a.findtext('axis/'+k+'1-m'))for k in 'xyz');last=tuple(float(a.findtext('axis/'+k+'2-m'))for k in 'xyz');return point(first),unit(vector(tuple(last[i]-first[i]for i in range(3))))
 return point(tuple(float(a.findtext('center/'+k+'-m','0'))for k in 'xyz')),unit(vector(tuple(float(a.findtext('axis/'+k,'0'))for k in 'xyz')))
def step(a,point,vector,input=None):
 kind=a.findtext('type');pivot,direction=axis(a,point,vector);factor=float(a.findtext('factor','1'));off=float(a.findtext('offset-m'if kind=='translate'else 'offset-deg','0'))
 if kind=='rotate':factor=math.radians(factor);off=math.radians(off)
 s=dict(kind=kind,axis=vec(direction),factor=factor,offset=off)
 if kind=='rotate':s['pivot']=vec(pivot)
 if input:s['input']=input
 return s
def shifted(p,steps):
 for s in reversed(steps):
  a=list(s['axis'].values());v=s['factor']+s['offset']
  if s['kind']=='translate':p=tuple(p[i]+v*a[i]for i in range(3));continue
  o=list(s['pivot'].values());d=tuple(p[i]-o[i]for i in range(3));c=math.cos(v);sn=math.sin(v);dot=sum(a[i]*d[i]for i in range(3));cross=(a[1]*d[2]-a[2]*d[1],a[2]*d[0]-a[0]*d[2],a[0]*d[1]-a[1]*d[0]);p=tuple(o[i]+d[i]*c+cross[i]*sn+a[i]*dot*(1-c)for i in range(3))
 return p
def key(data,f):return tuple(sorted(tuple(round(x,5)for x in data[0][j]+data[1][j])for j in f))
def build():
 motion=json.loads((COMMON/'block40-motion.json').read_text());parts={x['name']:x for x in json.loads((COMMON/'block40-import.json').read_text())['parts']};reference=read('VSC_F16Block40');root=E.parse(COMMON/'source-flightgear/Models/F-16.xml').getroot();patches=[]
 comp=[a for a in root.findall('animation')if 'compression-norm'in a.findtext('property','')];wheels={1:'NoseWheel',2:'MainWheelL',3:'MainWheelR'};travel={}
 for i,wheel in wheels.items():
  g=next(g for g in motion['groups']if g['id']==wheel);steps=[step(a,fg_to_pz,fg_to_pz)for a in comp if g['objects'][0]in [x.text for x in a.findall('object-name')]];travel[i]=shifted(tuple(g['wheelPivot']),steps)[1]-g['wheelPivot'][1];assert .01<travel[i]<1,(i,travel[i])
 for g in motion['groups']:
  selected=[a for a in comp if set(g['objects'])&{n.text for n in a.findall('object-name')}]
  if not selected:continue
  for a in selected:assert set(g['objects'])<={n.text for n in a.findall('object-name')},('mixed rigid compression group',g['id'])
  i=1 if 'Front'in g['objects'][0]else 2 if 'Left'in g['objects'][0]else 3
  patches.append(dict(part=g['part'],compression=dict(probe=i,travel=travel[i],rate=6,steps=[step(a,fg_to_pz,fg_to_pz)for a in selected])))
 # Partition the already material-correct throttle leaves, with no rebaking or UV changes.
 source=E.parse(COMMON/'source-flightgear/Models/Cockpit/throttle.xml').getroot();cfg=json.loads((COMMON/'source-tools/cockpit-static.json').read_text());mount=next(m for m in cfg['models']if m['name']=='Throttle');loc,rot=transform(mount['offsets'])
 def vector(v):return to_pz(apply(rot,(v[0],v[2],-v[1])))
 def point(v):
  a=apply(rot,(v[0],v[2],-v[1]));return to_pz(tuple(a[i]+loc[i]for i in range(3)))
 wanted={}
 for label,obj in [('Base','BASE'),('Cutoff','PINKY_SWITCH_HANDLE')]:
  p=parts['Instruments/Throttle/'+obj];wanted[label]={key(reference,f)for f in reference[3][p['firstTriangle']:p['firstTriangle']+p['triangleCount']]}
 fields={}
 for p in (MEDIA/'scripts').glob('*.txt'):
  for m in re.finditer(r'\bmodel\s+(\w+)\s*\{([^{}]*)\}',p.read_text(encoding='utf-8-sig')):
   spec=dict(re.findall(r'(mesh|texture|shader)\s*=\s*([^,\s]+)',m[2]))
   if 'mesh'in spec:fields[m[1]]=spec
 script=MEDIA/'scripts/VSC_F16Block40.txt';text=script.read_text();definitions=['module Base {'];children=[];records=[];counts=dict.fromkeys(wanted,0)
 # Use stable original texture mapping rather than already partitioned output on rebuild.
 tex=json.loads((COMMON/'block40-textures.json').read_text());leaves=[m for m in tex['meshes']if m.get('source')=='VSC_F16CockpitThrottle']
 if not leaves:leaves=[m for m in tex['meshes']if m['model'].startswith('VSC_F16CockpitThrottle_')and not m.get('lamp')]
 assert leaves,'no original throttle texture leaves'
 for idx,leaf in enumerate(leaves):
  name=leaf['model'];spec=fields[name];data=read(spec['mesh']);sets={label:{i for i,f in enumerate(data[3])if key(data,f)in keys}for label,keys in wanted.items()};removed=set().union(*sets.values());part='VSCCockpitThrottle'+(''if idx==0 else 'Texture%02d'%idx)
  if not removed:continue
  main=name+'Controls';save(main,data,[i for i in range(len(data[3]))if i not in removed]);definitions.append(f' model {main} {{ mesh = {main}, texture = {spec["texture"]}, shader = {spec["shader"]}, static = true, invertX = true, scale = 1.0, }}');patches.append(dict(part=part,model=main))
  # One existing vehicle part can carry independent source surfaces; old saves need no new parts.
  block=re.search(r'(        part '+part+r' \{[^\n]+)',text);assert block,part
  row=re.sub(r'(model pose \{ file = )[^,]+',r'\g<1>'+main,block[1]);row=re.sub(r' model detail(?:Base|Cutoff) \{[^{}]*\}','',row)
  for label,indices in sets.items():
   if not indices:continue
   counts[label]+=len(indices);out=name+label;save(out,data,sorted(indices));definitions.append(f' model {out} {{ mesh = {out}, texture = {spec["texture"]}, shader = {spec["shader"]}, static = true, invertX = true, scale = 1.0, }}')
   obj='BASE'if label=='Base'else 'PINKY_SWITCH_HANDLE';props={'controls/engines/engine/throttle-movement':'throttle','controls/engines/engine/augmentation':'afterburner','f16/engine/cutoff-release-lever':'cutoffRelease'}
   steps=[step(a,point,vector,props[a.findtext('property')])for a in source.findall('animation')if a.findtext('type')in('rotate','translate')and obj in [n.text for n in a.findall('object-name')]and a.findtext('property')in props]
   children.append(dict(part=part,model=out,modelId='detail'+label,channel='fixed',pivot=vec((0,0,0)),axis=vec((0,1,0)),sign=1,limit=0,rate=180,optional=True,cockpit=dict(steps=steps,source='Models/Cockpit/throttle.xml')))
   row=row.replace(' lua {',f' model detail{label} {{ file = {out}, scale = 1.0, offset = 0 0 0, rotate = 0 0 0, }} lua {{');records.append(dict(part=part,model=out,label=label,triangles=len(indices),original=name))
  text=text[:block.start()]+row+text[block.end():]
 assert all(counts[k]==len(wanted[k])for k in wanted),(counts,{k:len(v)for k,v in wanted.items()})
 definitions.append('}');script.write_text(text,encoding='utf-8',newline='\n');(MEDIA/'scripts/VSC_F16GearThrottleModels.txt').write_text('\n'.join(definitions)+'\n',encoding='utf-8',newline='\n')
 (MEDIA/'lua/shared/F16/GearThrottleMotion.lua').write_text('F16=F16 or {}\nF16.GearThrottleMotion={patches='+lua_value(patches)+',children='+lua_value(children)+'}\n',encoding='utf-8',newline='\n')
 (COMMON/'block40-gear-throttle.json').write_text(json.dumps(dict(compressionPatches=patches,children=children,throttlePartitions=records,travel=travel,triangles=counts),indent=2)+'\n',encoding='utf-8')
 print('PASS source oleo descriptors:',len(patches)-len(leaves),'throttle partitions:',counts,'wheel travel:',travel)
if __name__=='__main__':build()
