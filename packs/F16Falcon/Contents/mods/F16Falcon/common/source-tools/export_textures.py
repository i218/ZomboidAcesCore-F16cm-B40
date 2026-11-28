"""Lossless runtime textures: original repeating body sheet + <=2K detail atlases.
Reference meshes/8K atlas remain immutable regression inputs, never runtime skins.
No resampling, geometry edits, UV reflection or new artwork.
Run AFTER export_motion.py and export_instruments.py; this final export is idempotent.
"""
import json, re, hashlib, math
from collections import defaultdict
from pathlib import Path
from PIL import Image
from export_runtime import read, write_x
from convert_f16 import write_mesh
from export_motion import lua_value
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
SIZE=2048;PAD=4

def build():
 report=json.loads((COMMON/'block40-import.json').read_text());motion=json.loads((COMMON/'block40-motion.json').read_text())
 atlas=Image.open(MEDIA/'textures/Vehicles/VSC_F16Block40.png').convert('RGBA');tiles=report['atlasTiles'];oldsize=atlas.width
 pages=[];records=[];aliases={};texdir=MEDIA/'textures/Vehicles'
 # Unique old rectangles already include the upstream material tint. Keep their bytes.
 for i,t in enumerate(tiles):
  x,y,w,h=t['rect'];key=tuple(t['rect'])
  if key in aliases:records.append(dict(records[aliases[key]],tile=i));continue
  aliases[key]=i
  if w+2*PAD>SIZE or h+2*PAD>SIZE:
   assert t['texture']=='f16.png' and t['material'] in (4,10), 'Unexpected large detail crop'
   source=COMMON/'source-flightgear'/t['source'];original=Image.open(source.parent/t['texture']).convert('RGBA');assert original.size==(SIZE,SIZE)
   # Both large crops are the white-tinted original sheet (checked independently in tests).
   name='VSC_F16Body';original.save(texdir/(name+'.png'))
   left,bottom,right,top=t['uvBounds'];sw,sh=original.size
   records.append(dict(tile=i,texture=name,size=SIZE,scale=[oldsize/sw,oldsize/sh],offset=[left-x/sw,-top-y/sh],direct=True));continue
  records.append(dict(tile=i,rect=t['rect']))
 # Deterministic guillotine packing, four source-pixel edge guards, no rotation.
 for i in sorted(aliases.values(),key=lambda i:(-tiles[i]['rect'][3],-tiles[i]['rect'][2],i)):
  rec=records[i]
  if rec.get('direct'):continue
  x,y,w,h=tiles[i]['rect'];rw,rh=w+PAD*2,h+PAD*2;choice=None
  for pi,page in enumerate(pages):
   for fi,(fx,fy,fw,fh) in enumerate(page['free']):
    if fw>=rw and fh>=rh:
     cost=(fw*fh-rw*rh,pi,fi)
     if choice is None or cost<choice:choice=cost
  if choice is None:
   pages.append(dict(image=Image.new('RGBA',(SIZE,SIZE)),free=[(0,0,SIZE,SIZE)]));choice=(0,len(pages)-1,0)
  _,pi,fi=choice;page=pages[pi];fx,fy,fw,fh=page['free'].pop(fi);nx,ny=fx+PAD,fy+PAD
  if fw>rw:page['free'].append((fx+rw,fy,fw-rw,rh))
  if fh>rh:page['free'].append((fx,fy+rh,fw,fh-rh))
  page['image'].paste(atlas.crop((x-PAD,y-PAD,x+w+PAD,y+h+PAD)),(fx,fy))
  rec.update(texture='VSC_F16Detail%02d'%(pi+1),size=SIZE,scale=[oldsize/SIZE]*2,offset=[(nx-x)/SIZE,(ny-y)/SIZE],newRect=[nx,ny,w,h],direct=False)
 for i,t in enumerate(tiles):
  if aliases[tuple(t['rect'])]!=i:records[i]=dict(records[aliases[tuple(t['rect'])]],tile=i)
 for pi,page in enumerate(pages):page['image'].save(texdir/('VSC_F16Detail%02d.png'%(pi+1)))
 def tile_for(uvs):
  ux=[u*oldsize for u,v in uvs];vy=[v*oldsize for u,v in uvs]
  for i,t in enumerate(tiles):
   x,y,w,h=t['rect']
   if min(ux)>=x-.001 and max(ux)<=x+w+.001 and min(vy)>=y-.001 and max(vy)<=y+h+.001:return i
  raise AssertionError(('UV not in one source tile',uvs))
 mappings=[]
 def split(original,lamp=False):
  vv,nn,uu,ff=read(original);buckets=defaultdict(list)
  for fi,face in enumerate(ff):
   ti=tile_for([uu[j] for j in face]);rec=records[ti];buckets[rec['texture']].append((fi,ti))
  outputs=[]
  for texture,entries in sorted(buckets.items()):
   name=original+'_'+texture.replace('VSC_F16','');vs=[];fs=[];lookup={}
   for fi,ti in entries:
    rec=records[ti];face=[]
    for j in ff[fi]:
     key=(j,ti)
     if key not in lookup:
      uv=tuple(uu[j][k]*rec['scale'][k]+rec['offset'][k] for k in range(2));lookup[key]=len(vs);vs.append(vv[j]+nn[j]+uv)
     face.append(lookup[key])
    fs.append(tuple(face))
   write_mesh(MEDIA/f'models/{name}.txt',name,vs,fs);write_x(name,[v[:3] for v in vs],[v[3:6] for v in vs],[v[6:] for v in vs],fs)
   out=dict(source=original,model=name,texture=texture,sourceFaces=[fi for fi,ti in entries],tiles=[ti for fi,ti in entries],triangles=len(fs),lamp=lamp);mappings.append(out);outputs.append(out)
  return outputs
 runtime={}
 for original in [motion['airframe']]+[g['model'] for g in motion['groups'] if not g.get('glass')]:runtime[original]=split(original)
 lamps=split('VSC_F16InstrumentGlow',True)
 # White markings on attitude surfaces must move with their base geometry, never float in place.
 attitude_lamps={}
 for g in motion['groups']:
  if not (g.get('attitude') or g.get('cockpitLight')):continue
  vv,nn,uu,ff=read(g['model']);name=g['model']+'Glow'
  values=[tuple(v[k]+n[k]*.0008 for k in range(3))+n+u for v,n,u in zip(vv,nn,uu)]
  write_mesh(MEDIA/f'models/{name}.txt',name,values,ff)
  write_x(name,[v[:3] for v in values],[v[3:6] for v in values],[v[6:] for v in values],ff)
  attitude_lamps[g['id']]=split(name,True)
 all_lamps=lamps+[o for outputs in attitude_lamps.values() for o in outputs]
 # Glow sheets use the exact same placements and source alpha as the old instrument masks.
 for mode in ('Day','Night'):
  glow=Image.open(texdir/('VSC_F16InstrumentGlow'+mode+'.png')).convert('RGBA')
  images={n:Image.new('RGBA',(SIZE,SIZE)) for n in sorted({a['texture'] for a in all_lamps})}
  for i,rec in enumerate(records):
   if rec['texture'] not in images or rec.get('direct'):continue
   x,y,w,h=tiles[i]['rect'];nx,ny,_,_=rec['newRect'];images[rec['texture']].paste(glow.crop((x-PAD,y-PAD,x+w+PAD,y+h+PAD)),(nx-PAD,ny-PAD))
  assert all(not records[ti]['direct'] for out in all_lamps for ti in out['tiles'])
  for texture,image in images.items():image.save(texdir/('VSC_F16InstrumentGlow'+mode+'_'+texture+'.png'))
 primary=next(out for out in runtime[motion['airframe']] if out['texture']=='VSC_F16Body')
 models=['module Base {']
 for out in mappings:
  if out['lamp']:
   for mode in ('Day','Night'):models.append(' model %s%s { mesh = %s, texture = Vehicles/VSC_F16InstrumentGlow%s_%s, shader = vsc_instruments_paged, static = true, invertX = true, scale = 1.0, }'%(out['model'],mode,out['model'],mode,out['texture']))
  else:models.append(' model %s { mesh = %s, texture = Vehicles/%s, shader = %s, static = true, invertX = true, scale = 1.0, }'%(out['model'],out['model'],out['texture'],'vsc_aircraft' if out==primary else 'vsc_surface'))
 models.append('}');(MEDIA/'scripts/VSC_F16TextureModels.txt').write_text('\n'.join(models)+'\n',encoding='utf-8',newline='\n')
 script=MEDIA/'scripts/VSC_F16Block40.txt';text=script.read_text();start='        /* BEGIN GENERATED TEXTURE CARRIERS */';end='        /* END GENERATED TEXTURE CARRIERS */'
 text=re.sub(re.escape(start)+'.*?'+re.escape(end)+r'\n','',text,flags=re.S)
 roots=runtime[motion['airframe']];primary=next(out for out in roots if out['texture']=='VSC_F16Body');text=re.sub(r'model { file = VSC_F16Airframe[^,]*, scale = 1.0, offset', 'model { file = '+primary['model']+', scale = 1.0, offset',text,count=1)
 text=re.sub(r'skin { texture = Vehicles/[^,]+, textureShadow', 'skin { texture = Vehicles/'+primary['texture']+', textureShadow',text,count=1)
 extra=[];logical=[];newgroups=[]
 def part(part,model):return '        part %s { category = nodisplay, model pose { file = %s, scale = 1.0, offset = 0 0 0, rotate = 0 0 0, } lua { create = F16.MotionParts.init, init = F16.MotionParts.init, } }'%(part,model)
 for index,out in enumerate(roots):
  if out!=primary:extra.append(part('VSCTextureBody%02d'%index,out['model']))
 for g in motion['groups']:
  if g.get('glass'):logical.append(g);continue
  chunks=runtime[g['model']]
  for index,out in enumerate(chunks):
   child=dict(g,part=g['part'] if index==0 else g['part']+'Texture%02d'%index,model=out['model'])
   if index==0:
    text=re.sub(r'(part '+g['part']+r' { category = nodisplay, model pose { file = )[^,]+',r'\g<1>'+out['model'],text);logical.append(child)
   else:extra.append(part(child['part'],out['model']));newgroups.append(child)
 for g in motion['groups']:
  if not (g.get('attitude') or g.get('cockpitLight')):continue
  for mode,value in [('Day',1),('Night',2)]:
   for index,out in enumerate(attitude_lamps[g['id']]):
    child=dict(g,part=g['part']+'Glow'+mode+'%02d'%index,model=out['model']+mode,instrumentLight=value)
    extra.append(part(child['part'],child['model']));newgroups.append(child)
 for mode in ('Day','Night'):
  block='        part VSCInstrument'+mode+' { category = nodisplay, '
  block+=' '.join('model light%02d { file = %s%s, scale = 1.0, }'%(i,o['model'],mode) for i,o in enumerate(lamps))
  block+=' lua { create = F16.Instruments.init, init = F16.Instruments.init, } }'
  text=re.sub(r'        part VSCInstrument'+mode+r' {[^\n]+}',lambda _:block,text)
 # Opaque leaves precede existing instrument/glass blocks in both bridge and Lua-only modes.
 anchor='        /* BEGIN GENERATED INSTRUMENT LIGHTS */';text=text.replace(anchor,start+'\n'+'\n'.join(extra)+'\n'+end+'\n'+anchor)
 script.write_text(text,encoding='utf-8',newline='\n')
 def vec(v):return '{x=%.9f,y=%.9f,z=%.9f}'%tuple(v)
 lines=['-- Generated lossless texture leaves; logical hinges remain unchanged.','F16=F16 or {}','F16.MotionDefinition={']
 for g in logical+newgroups:
  line=' {part="%s",model="%s",channel="%s",pivot=%s,axis=%s,sign=%d,limit=%.6f,rate=%.6f'%(g['part'],g['model'],g['channel'],vec(g['pivot']),vec(g['axis']),g['sign'],g['limit'],g['rate'])
  if 'wheelPart' in g:line+=',wheelPart="%s",wheelPivot=%s,wheelRadius=%.6f,wheelAxis=%s'%(g['wheelPart'],vec(g['wheelPivot']),g['wheelRadius'],vec(g['wheelAxis']))
  if 'visibleParts' in g:line+=',visibleParts={'+','.join('"'+p+'"' for p in g['visibleParts'])+'}'
  if 'cockpit' in g:line+=',cockpit='+lua_value(g['cockpit'])
  if 'attitude' in g:line+=',attitude='+lua_value(g['attitude'])
  if g.get('engineSpin'):line+=',engineSpin=true'
  if 'optional' in g:line+=',optional='+lua_value(g['optional'])
  if 'instrumentLight' in g:line+=',instrumentLight='+str(g['instrumentLight'])
  if 'retraction' in g:line+=',retraction='+lua_value(g['retraction'])
  lines.append(line+'},')
 lines+=['}','return F16.MotionDefinition'];(MEDIA/'lua/shared/F16/MotionDefinition.lua').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 result=dict(size=SIZE,padding=PAD,sourceAtlasSha256=hashlib.sha256((texdir/'VSC_F16Block40.png').read_bytes()).hexdigest(),policy='original pixels; affine UV remap; unchanged triangles, positions and normals',tiles=records,meshes=mappings,root=primary,logicalGroups=len(motion['groups']),runtimeGroups=len(logical+newgroups))
 (COMMON/'block40-textures.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
 print('Lossless texture export:',len(pages),'detail atlases + original 2K body,',len(mappings),'meshes;',len(logical+newgroups),'motion leaves')
if __name__=='__main__':
 build()
 from export_stencils import build as export_stencils
 export_stencils()
