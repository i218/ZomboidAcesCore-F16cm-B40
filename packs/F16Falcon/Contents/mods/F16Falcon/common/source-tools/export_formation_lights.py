"""Original F-16C formation lamps, partitioned from static surfaces."""
from pathlib import Path
import json,re,math
import convert_f16 as cv
from convert_f16 import write_mesh
from export_runtime import read,write_x
from export_hook import save
from export_motion import lua_value
from PIL import Image
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
def key(data,face):return tuple(sorted(tuple(round(x,5) for x in data[0][j])for j in face))
def build():
 objects={o['name']:o for o in cv.collect(cv.SOURCE/'Models/f16.ac',set())}
 names=['LowFormationLlight','FwdFormationLight','AftPosLight1']
 imp=json.loads((COMMON/'block40-import.json').read_text());ref=read('VSC_F16Block40');wanted=set()
 for p in imp['parts']:
  if p['name'] in names:wanted.update(key(ref,f)for f in ref[3][p['firstTriangle']:p['firstTriangle']+p['triangleCount']])
 script=MEDIA/'scripts/VSC_F16Block40.txt';text=script.read_text();models={}
 for p in (MEDIA/'scripts').glob('*.txt'):
  for m in re.finditer(r'\bmodel\s+(\w+)\s*\{([^{}]*)\}',p.read_text(encoding='utf-8-sig')):
   spec=dict(re.findall(r'(mesh|texture|shader)\s*=\s*([^,\s]+)',m[2]))
   if 'mesh' in spec:models[m[1]]=spec
 definitions=['module Base {'];found=set();chunks=[]
 for mounted in sorted(set(re.findall(r'file\s*=\s*(VSC_F16Airframe\w+)',text))):
  original=mounted.removesuffix('NoFormation');spec=models[original];data=read(spec['mesh']);selected={i for i,f in enumerate(data[3])if key(data,f)in wanted}
  if not selected:continue
  fixed=original+'NoFormation';save(fixed,data,[i for i in range(len(data[3]))if i not in selected]);found.update(key(data,data[3][i])for i in selected)
  definitions.append(f' model {fixed} {{ mesh = {fixed}, texture = {spec["texture"]}, shader = {spec["shader"]}, static = true, invertX = true, scale = 1.0, }}')
  # Cockpit diagnostic splitting can replace the original airframe chunk.
  # Its partitioned replacement needs the same Lua-only isometric material.
  aliases=MEDIA/'lua/shared/F16/IsometricModels.lua';iso=MEDIA/'scripts/VSC_IsometricModels.txt'
  if aliases.exists()and iso.exists():
   source=aliases.read_text();match=re.search(r'\["'+re.escape(original)+r'"\]=(\{[^{}]+\})',source)
   assert match,('missing isometric source alias',original)
   entry=f'F16.IsometricModels["{fixed}"]='+match[1].replace('VSCIso_'+original,'VSCIso_'+fixed)+'\n'
   source=re.sub(r'^F16\.IsometricModels\["'+re.escape(fixed)+r'"\]=[^\n]+\n','',source,flags=re.M)
   source=source.replace('return F16.IsometricModels',entry+'return F16.IsometricModels');aliases.write_text(source,encoding='utf-8',newline='\n')
   source=iso.read_text();match=re.search(r'model VSCIso_'+re.escape(original)+r'\s*\{[^{}]+\}',source);assert match
   entry=match[0].replace('VSCIso_'+original,'VSCIso_'+fixed).replace('mesh = '+spec['mesh']+',','mesh = '+fixed+',')
   source=re.sub(r'^model VSCIso_'+re.escape(fixed)+r'\s*\{[^{}]+\}\n','',source,flags=re.M)
   source=source.rstrip();assert source.endswith('}');iso.write_text(source[:-1]+entry+'\n}\n',encoding='utf-8',newline='\n')
  text=re.sub(r'(file\s*=\s*)'+re.escape(mounted)+r'([,\s])',r'\g<1>'+fixed+r'\2',text);chunks.append(dict(source=original,mesh=spec["mesh"],fixed=fixed,removed=len(selected)))
 assert wanted==found,('unpartitioned formation surfaces',len(wanted),len(found))
 config=dict(statePart='SeatFrontLeft',batteryDrainPerMinute=.000005,lights=[]);parts=['        /* BEGIN FORMATION LIGHTS */'];manifest=[]
 for index,source in enumerate(names):
  o=objects[source];verts=[];faces=[]
  for f in o['faces']:
   pts=[o['vertices'][i]for i,_,_ in f['refs']]
   for tri in cv.triangulate(pts):
    normal=cv.unit(cv.cross(cv.sub(pts[tri[1]],pts[tri[0]]),cv.sub(pts[tri[2]],pts[tri[0]])))
    for reverse in ([False,True]if f['flag']&32 else [False]):
     face=[]
     for j in (reversed(tri)if reverse else tri):
      face.append(len(verts));verts.append(cv.to_pz(pts[j])+cv.to_pz(tuple(-x for x in normal)if reverse else normal)+(.5,.5))
     faces.append(tuple(face))
  base=f'VSC_F16Formation{index}';part=f'VSCFormation{index}'
  for glow in [False,True]:
   # The source bulbs are only ~10 cm across. Their one-sided skin can vanish
   # against the body or when viewed from the reverse side. Keep source placement
   # and size, but give the luminous skin 3 mm clearance and both face directions.
   output=[tuple(v[i]+v[i+3]*.003 for i in range(3))+v[3:] for v in verts]if glow else verts
   triangles=faces+[tuple(reversed(f))for f in faces]if glow else faces
   name=base+('Glow'if glow else 'Lens');write_mesh(MEDIA/f'models/{name}.txt',name,output,triangles);write_x(name,[v[:3]for v in output],[v[3:6]for v in output],[v[6:]for v in output],triangles)
   texture='VSC_Formation'+('Glow'if glow else 'Lens');shader='vsc_instruments'if glow else 'vsc_aircraft'
   definitions.append(f' model {name} {{ mesh = {name}, texture = Vehicles/{texture}, shader = {shader}, static = true, invertX = true, scale = 1.0, }}')
  parts.append(f'        part {part} {{ category = nodisplay, model lens {{ file = {base}Lens, scale = 1.0, }} model glow {{ file = {base}Glow, scale = 1.0, }} lua {{ create = VSC.FormationLights.init, init = VSC.FormationLights.init, }} }}')
  centre={k:(min(v[i]for v in verts)+max(v[i]for v in verts))/2 for i,k in enumerate('xyz')}
  config['lights'].append(dict(part=part,replaceLens=True,glowTexture='VSC_FormationGlow.png',point=centre,colour=dict(r=.22,g=.34,b=.24),radius=2))
  manifest.append(dict(sourceObject=source,part=part,triangles=len(faces),bounds={k:[min(v[i]for v in verts),max(v[i]for v in verts)]for i,k in enumerate('xyz')}))
 for label,rgb in [('Lens',(45,47,49)),('Glow',(160,255,180))]:Image.new('RGBA',(8,8),rgb+(255,)).save(MEDIA/f'textures/Vehicles/VSC_Formation{label}.png')
 definitions.append('}');parts.append('        /* END FORMATION LIGHTS */');text=re.sub(r'        /\* BEGIN FORMATION LIGHTS \*/.*?        /\* END FORMATION LIGHTS \*/\n','',text,flags=re.S);text=text.replace('        passenger FrontLeft','\n'.join(parts)+'\n        passenger FrontLeft')
 script.write_text(text,encoding='utf-8',newline='\n');(MEDIA/'scripts/VSC_F16FormationModels.txt').write_text('\n'.join(definitions)+'\n',encoding='utf-8',newline='\n')
 (MEDIA/'lua/shared/F16/FormationLights.lua').write_text('F16=F16 or {}\nF16.FormationLights='+lua_value(config)+'\n',encoding='utf-8',newline='\n')
 (COMMON/'formation-lights-source.json').write_text(json.dumps(dict(lights=manifest,chunks=chunks,partitionedTriangles=len(found)),indent=2)+'\n',encoding='utf-8')
 print('PASS original F-16C formation lamps; static duplicates partitioned:',len(found))
if __name__=='__main__':build()
