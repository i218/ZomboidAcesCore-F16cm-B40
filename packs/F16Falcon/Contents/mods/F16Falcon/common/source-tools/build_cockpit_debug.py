"""Partition shared rigid cockpit leaves by source ownership, preserving every face/UV.
Only the diagnostic layer toggles live in Core; this file supplies aircraft-owned data.
Run after texture/material exporters, before the isometric catalog builder.
"""
import json,re,collections
from export_runtime import COMMON,MEDIA,read,write_x
from convert_f16 import write_mesh
from export_motion import lua_value

def build():
 imported=json.loads((COMMON/'block40-import.json').read_text())
 motion=json.loads((COMMON/'block40-motion.json').read_text())
 textures=json.loads((COMMON/'block40-textures.json').read_text())
 source_v,source_n,_,source_f=read('VSC_F16Block40')
 def key(v,n,f):return tuple(sorted(tuple(round(x,5) for x in v[i]+n[i]) for i in f))
 owners={}
 for p in imported['parts']:
  kind={'Cockpit':'structure','Instruments':'instruments','Seat':'seat'}.get(p['name'].split('/')[0],'other')
  for i in range(p['firstTriangle'],p['firstTriangle']+p['triangleCount']):
   k=key(source_v,source_n,source_f[i]);owners.setdefault(k,set()).add(kind)
 script=MEDIA/'scripts/VSC_F16Block40.txt';text=script.read_text()
 all_models='\n'.join(p.read_text() for p in (MEDIA/'scripts').glob('*.txt') if p.name!='VSC_F16CockpitDebugModels.txt')
 groups={k:dict(id=k,label='UI_VSC_DebugLayer'+k.title(),models=[]) for k in ('structure','instruments','controls','glow','seat','hud')}
 output=['module Base {'];evidence=[]
 for leaf in textures['meshes']:
  if leaf['source']!=motion['airframe']:continue
  base=leaf['model']
  part_match=re.search(r'part (\w+) \{ category = nodisplay, model \w+ \{ file = ('+base+r'[^,\s]*),',text)
  if not part_match:continue # Root body and separately owned radome are not cockpit carriers.
  part,name=part_match.groups();name=name.split('_Debug')[0]
  definition=re.search(r'\bmodel '+name+r' \{([^{}]+)\}',all_models);assert definition,name
  mesh=re.search(r'\bmesh\s*=\s*(\w+)',definition[1])[1]
  v,n,uv,faces=read(mesh);buckets=collections.defaultdict(list)
  for i,face in enumerate(faces):
   kinds=owners.get(key(v,n,face));assert kinds and len(kinds)==1,(name,i,kinds)
   buckets[next(iter(kinds))].append(i)
  if set(buckets)=={'other'}:continue
  replacements=[]
  for kind,indices in sorted(buckets.items()):
   new=name+'_Debug'+kind.title();mapping={};vertices=[];triangles=[]
   for i in indices:
    f=[]
    for j in faces[i]:
     if j not in mapping:mapping[j]=len(vertices);vertices.append(v[j]+n[j]+uv[j])
     f.append(mapping[j])
    triangles.append(tuple(f))
   write_mesh(MEDIA/f'models/{new}.txt',new,vertices,triangles)
   write_x(new,[x[:3] for x in vertices],[x[3:6] for x in vertices],[x[6:] for x in vertices],triangles)
   body=re.sub(r'\bmesh\s*=\s*\w+', 'mesh = '+new,definition[1]);output.append(' model '+new+' {'+body+'}')
   model_id='debug'+kind.title();replacements.append(f'model {model_id} {{ file = {new}, scale = 1.0, offset = 0 0 0, rotate = 0 0 0, }}')
   if kind!='other':groups[kind]['models'].append(dict(part=part,model=model_id))
   evidence.append(dict(original=name,originalMesh=mesh,model=new,part=part,layer=kind,faces=indices))
  pattern=r'(part '+part+r' \{ category = nodisplay, ).*?( lua \{ create = F16.MotionParts.init, init = F16.MotionParts.init, \} \})'
  text,count=re.subn(pattern,lambda m:m[1]+' '.join(replacements)+m[2],text);assert count==1,part
 output.append('}');(MEDIA/'scripts/VSC_F16CockpitDebugModels.txt').write_text('\n'.join(output)+'\n',encoding='utf8',newline='\n')
 script.write_text(text,encoding='utf8',newline='\n')
 # Runtime motion definitions are serialized Lua; the source JSON plus texture mappings provides exact child part IDs.
 for group in motion['groups']:
  kind='glow' if group.get('instrumentLight') is not None else 'instruments' if group.get('attitude') or group.get('gauge') else 'controls' if group.get('cockpit') else None
  if kind:
   for match in re.finditer(r'part ('+re.escape(group['part'])+r'(?:Texture\d+|Glow\w+)?)(?= \{)',text):
    target='glow' if 'Glow' in match[1] else kind
    groups[target]['models'].append(dict(part=match[1]))
 for part in re.findall(r'\bpart (\w+)\s*\{',text):
  kind='seat' if part in ('VSCEjectionSeatVisual','VSCEjectionSafety') else 'glow' if part.startswith('VSCInstrument') or part.startswith('VSCGauge') and ('Day' in part or 'Night' in part) else 'instruments' if part.startswith('VSCGauge') else 'hud' if part.startswith('VSCHUD') else 'instruments' if part.startswith('VSCDisplay') else None
  if kind:groups[kind]['models'].append(dict(part=part))
 (MEDIA/'lua/shared/F16/CockpitDebugDefinition.lua').write_text('F16=F16 or {};F16.CockpitDebugDefinition='+lua_value(list(groups.values()))+'\nreturn F16.CockpitDebugDefinition\n',encoding='utf8',newline='\n')
 (COMMON/'block40-cockpit-debug.json').write_text(json.dumps(dict(leaves=evidence),indent=2)+'\n',encoding='utf8',newline='\n')
 print('BUILT',len(evidence),'exact source partitions and',len(groups),'local diagnostic layers; no position/normal/UV edits')

if __name__=='__main__':build()
