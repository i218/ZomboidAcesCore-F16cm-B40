"""Restore source specular response without changing geometry, RGB or UVs.

Pack-owned shader descriptors select source response by existing atlas rectangles.
Common lighting lives in Core includes. All image bytes remain unchanged.
Run after other aircraft exporters. Refreshes material IDs in the isometric
catalog and its overlay model scripts without regenerating their geometry.
"""
from pathlib import Path
from collections import defaultdict
import hashlib,json,re
from PIL import Image

COMMON=Path(__file__).resolve().parents[1]; MEDIA=COMMON.parent/'42/media'
SOURCE=COMMON/'source-flightgear'; TEX=MEDIA/'textures/Vehicles'
PREFIX='VSC_F16Material_'

def materials(path):
    result=[]
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        if not line.startswith('MATERIAL '):continue
        rgb=tuple(map(float,re.search(r' rgb (.*?) amb ',line)[1].split()))
        spec=tuple(map(float,re.search(r' spec (.*?) shi ',line)[1].split()))
        power=float(re.search(r' shi\s+(\S+)',line)[1])
        strength=sum(a*b for a,b in zip(spec,(.2126,.7152,.0722)))
        result.append(dict(rgb=rgb,alpha=1-float(line.split(' trans ')[1]),strength=strength,power=power))
    return result

def response(m):return [round(max(0,min(1,m['strength'])),8),round(max(2,min(256,m['power'])),8)]

def conservative(values):
    # The old RGB atlas deduplicated equal-colour crops across source materials.
    # Where that lost distinctions, retain the weaker response, not a chrome patch.
    return min(values,key=lambda m:(m['strength'],-m['power']))

def build():
    source=json.loads((COMMON/'block40-import.json').read_text())
    pages=json.loads((COMMON/'block40-textures.json').read_text())
    profiles=defaultdict(list); evidence=defaultdict(list); cache={}; conflicts=[]
    def source_material(tile):
        key=tile['source'].replace('\\','/')
        if key not in cache:cache[key]=materials(SOURCE/key)
        return cache[key][tile['material']]
    regions=defaultdict(list)
    for page in pages['tiles']:
        tile=source['atlasTiles'][page['tile']]; material=source_material(tile)
        rect=(0,0,page['size'],page['size']) if page['direct'] else tuple(page['newRect'])
        regions[(page['texture'],rect)].append(material)
        evidence[page['texture']].append(dict(source=tile['source'],material=tile['material'],**material))
    for (name,rect),values in sorted(regions.items()):
        chosen=conservative(values)
        x,y,w,h=rect;p=0 if rect[:2]==(0,0) else pages['padding']
        width,height=Image.open(TEX/(name+'.png')).size
        profiles[name].append(dict(rect=[max(0,x-p)/width,max(0,y-p)/height,min(width,x+w+p)/width,min(height,y+h+p)/height],response=response(chosen)))
        if len({tuple(response(v)) for v in values})>1:
            conflicts.append(dict(texture=name,rect=rect,selected=response(chosen)))
    # External store sheets were deduplicated by RGB too. Recover the source
    # material from actual referenced AC3D faces, with the existing root repairs.
    import convert_f16 as c
    c.AC_ROOT_REPAIRS=json.loads((Path(__file__).parent/'loadout-ac-repairs.json').read_text())
    stores=json.loads((COMMON/'block40-stores.json').read_text())
    candidates=defaultdict(list)
    for rel in sorted(stores['sourceFiles']):
        if not rel.endswith('.ac'):continue
        path=SOURCE/rel; mats=materials(path)
        for obj in c.collect(path,set()):
            texture=(path.parent/obj['texture'].replace('\\','/')).resolve() if obj['texture'] else None
            if texture and not texture.exists():texture=path.parent/Path(obj['texture'].replace('\\','/')).name
            key=texture.relative_to(SOURCE.resolve()).as_posix() if texture else None
            for index in {f['mat'] for f in obj['faces']}:
                mat=mats[index];candidates[(key,tuple(mat['rgb']),mat['alpha'])].append(mat)
    for name,info in stores['textures'].items():
        if info['alpha']<1:continue
        values=candidates[(info['source'],tuple(info['rgb']),info['alpha'])]
        if not values:raise ValueError('Missing source surface '+name)
        mat=conservative(values)
        profiles[name]=[dict(rect=[0,0,1,1],response=response(mat))]
        evidence[name].append(dict(source=info['source'],**mat))
        if len({tuple(response(v)) for v in values})>1:
            conflicts.append(dict(texture=name,selected=response(mat)))
    # Original tank pylons use the same body sheet, separate from effect users.
    profiles['VSC_F16OriginalEffects']=profiles['VSC_F16Body'][:]
    evidence['VSC_F16OriginalEffects']=evidence['VSC_F16Body']
    output={}
    for name,regions in sorted(profiles.items()):
        original=TEX/(name+'.png');image=Image.open(original).convert('RGBA')
        # A uniform sheet needs no region searches, including repeating body UVs.
        if len({tuple(r['response']) for r in regions})==1:regions=[dict(rect=[0,0,1,1],response=regions[0]['response'])]
        output[name]=dict(sourceSha256=hashlib.sha256(original.read_bytes()).hexdigest(),size=image.size,sources=evidence[name],regions=regions)
    catalog_path=MEDIA/'lua/shared/F16/IsometricModels.lua'
    catalog=catalog_path.read_text(encoding='utf-8')
    catalog_row=re.compile(r'\["(\w+)"\]\s*=\s*\{alias="(\w+)",material="(\w+)"[^{}]*\}')
    aliases={row[1]:row[2] for row in catalog_row.finditer(catalog) if 'overlayOnly=true' not in row[0]}
    overlay_only={row[2] for row in catalog_row.finditer(catalog) if 'overlayOnly=true' in row[0]}
    selected={}
    count=0;descriptors={};shaderdir=MEDIA/'shaders';shaderdir.mkdir(exist_ok=True)
    def descriptor(name,kind):
        regions=output[name]['regions'];data=json.dumps(regions,sort_keys=True)
        shader='vsc_f16_'+kind+'_'+hashlib.sha256(data.encode()).hexdigest()[:12]
        if shader in descriptors:return shader
        lines=['#version 330','// Generated source material data. Shared lighting is owned by Core.']
        if kind=='aircraft':lines.append('#define VSC_VEHICLE 1')
        lines.append('vec2 materialResponse(vec2 uv) {')
        if len(regions)>1:
            lines.append('    uv=fract(uv);')
            for r in regions:
                a,b,c,d=r['rect'];s,p=r['response']
                lines.append(f'    if(uv.x>={a:.9f} && uv.y>={b:.9f} && uv.x<={c:.9f} && uv.y<={d:.9f})return vec2({s:.8f},{p:.8f});')
            lines.append('    return vec2(0.0,2.0);')
        else:
            s,p=regions[0]['response'];lines.append(f'    return vec2({s:.8f},{p:.8f});')
        lines+=['}','#include "vsc_surface_fragment"']
        (shaderdir/(shader+'.frag')).write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
        (shaderdir/(shader+'_static.vert')).write_text('#version 330\n#include "vsc_surface_vertex"\n',encoding='utf-8',newline='\n')
        (shaderdir/('vsc_iso_'+shader+'.frag')).write_text(
            '\n'.join(lines).replace('"vsc_surface_fragment"', '"vsc_iso_surface_fragment"')+'\n',
            encoding='utf-8',newline='\n')
        (shaderdir/('vsc_iso_'+shader+'_static.vert')).write_text(
            '#version 330\n#include "vsc_iso_surface_vertex"\n',encoding='utf-8',newline='\n')
        descriptors[shader]=dict(kind=kind,regions=regions)
        return shader
    def replace_model(match):
        nonlocal count
        text=match[0]
        # Rescue cushion uses a constant white texel, not the surrounding airframe coating.
        if re.match(r'model\s+VSC_F16FloatCushion\s*\{',text):
            return re.sub(r'\bshader\s*=\s*\w+', 'shader = vsc_surface',text)
        shader=re.search(r'\bshader\s*=\s*(vsc_(?:(?:coated_)?(?:aircraft|surface)|f16_(?:aircraft|surface)_\w+))\b',text)
        texture=re.search(r'\btexture\s*=\s*Vehicles/([^,\s]+)',text)
        if not shader or not texture:return text
        name=texture[1].removeprefix(PREFIX)
        alias=aliases.get(match[1])
        if name not in output or not alias:return text
        count+=1
        kind='aircraft' if 'aircraft' in shader[1] else 'surface'
        selected[alias]=descriptor(name,kind)
        text=text[:shader.start(1)]+'vsc_'+kind+text[shader.end(1):]
        return text.replace(PREFIX+name,name)
    model_block=re.compile(r'\bmodel\s+(\w+)\s*\{[^{}]*\}')
    for path in sorted((MEDIA/'scripts').glob('*.txt')):
        if path.name=='VSC_IsometricModels.txt':continue
        text=path.read_text(encoding='utf-8-sig');new=model_block.sub(replace_model,text)
        # Root vehicle texture overrides the model's own texture.
        new=new.replace('Vehicles/'+PREFIX+'VSC_F16Body','Vehicles/VSC_F16Body')
        if new!=text:path.write_text(new,encoding='utf-8',newline='\n')
    def replace_overlay(match):
        alias=match[1]
        if alias in overlay_only:
            shader=re.search(r'\bshader\s*=\s*vsc_iso_vsc_f16_(aircraft|surface)_\w+',match[0])
            texture=re.search(r'\btexture\s*=\s*Vehicles/([^,\s]+)',match[0])
            if shader and texture and texture[1] in output:
                selected[alias]=descriptor(texture[1],shader[1])
        material=selected.get(alias)
        if not material:return match[0]
        return re.sub(r'(\bshader\s*=\s*)\w+',lambda shader:shader[1]+'vsc_iso_'+material,match[0])
    overlay_path=MEDIA/'scripts/VSC_IsometricModels.txt'
    overlay=overlay_path.read_text(encoding='utf-8')
    updated=model_block.sub(replace_overlay,overlay)
    if updated!=overlay:overlay_path.write_text(updated,encoding='utf-8',newline='\n')
    def replace_catalog(row):
        material=selected.get(row[2])
        if not material:return row[0]
        start,end=row.span(3)
        return row[0][:start-row.start()]+material+row[0][end-row.start():]
    updated=catalog_row.sub(replace_catalog,catalog)
    if updated!=catalog:catalog_path.write_text(updated,encoding='utf-8',newline='\n')
    report=dict(policy='original textures/geometry/UV unchanged; source specular luminance and shininess in opt-in shader descriptors; conservative response for deduplicated source materials; no environment reflection or normal mapping',models=count,textures=output,descriptors=descriptors,conflicts=conflicts)
    (COMMON/'block40-surface-materials.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    for path in shaderdir.iterdir():
        match=re.fullmatch(r'(?:vsc_iso_)?(vsc_f16_(?:aircraft|surface)_[0-9a-f]{12})(?:\.frag|_static\.vert)',path.name)
        if match and match[1] not in descriptors and match[1] not in updated:
            assert path.resolve().parent==shaderdir.resolve()
            path.unlink()
    print('BUILT',len(descriptors),'shared-code material descriptors;',count,'models;',len(conflicts),'conservative deduplication conflicts; no image changes')

if __name__=='__main__':build()
