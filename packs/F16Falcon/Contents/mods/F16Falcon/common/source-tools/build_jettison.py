"""Jettison data reuse existing centred inventory meshes, without copying artwork."""
from pathlib import Path
import json,re
from export_runtime import read
from export_motion import lua_value
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'

def build():
 catalogue=json.loads((COMMON/'block40-stores.json').read_text())['catalogue']
 inventory=json.loads((COMMON/'block40-inventory.json').read_text())
 items='\n'.join(p.read_text(encoding='utf-8')for p in (MEDIA/'scripts').glob('*Items.txt'))
 masses={m[1]:float(re.search(r'Weight\s*=\s*([\d.]+)',m[2])[1])for m in re.finditer(r'item\s+(\w+)\s*\{([^{}]*)\}',items)if re.search(r'Weight\s*=',m[2])}
 profiles={};maps={};models={};carriers={}
 source=(MEDIA/'scripts/VSC_F16CargoVehicles.txt').read_text();match=re.search(r'vehicle VSCF16ReleasedMXU648\s*\{',source);end=match.end();depth=1
 while depth:depth+=(source[end]=='{')-(source[end]=='}');end+=1
 template=source[match.start():end]
 for entry in catalogue:
  if entry['station']==12:continue # Bolted conformal tanks are not flight-jettisonable.
  for i,component in enumerate(entry['components']):
   kind=component['item'];part=f'VSCF16Store{entry["station"]}_{i+1}';full='Base.'+kind
   if full in maps.get(part,{}):continue
   if kind not in inventory:continue # Existing escape profiles cover handmade capsules/tanks.
   points=[p for model in component['models']for p in read(model['model'])[0]]
   if not points:continue
   centre=tuple((min(p[j]for p in points)+max(p[j]for p in points))/2 for j in range(3))
   name='VSCF16Dropped'+kind.removeprefix('VSCF16');script='Base.'+name;key=part+':'+kind
   model='VSC_F16Dropped'+kind.removeprefix('VSCF16');mesh=inventory[kind]['model'];mass=masses[kind]
   models[model]=f' model {model} {{ mesh = {mesh}, texture = {mesh}, shader = vsc_surface, static = true, invertX = true, scale = 1.0, }}'
   profile={'script':script,'mass':mass,'clearance':.3,'drag':.4,'radius':3,'models':[model],'centre':centre,'kind':'store','recoverAsItem':True}
   profiles[key]=profile;maps.setdefault(part,{})[full]={'script':key}
   carrier=template.replace('VSCF16ReleasedMXU648',name).replace('VSC_F16DetachedMXU648',model)
   carrier=re.sub(r'mass = [\d.]+',f'mass = {mass}',carrier,count=1)
   carrier=re.sub(r'itemType = [^,\n]+,',f'itemType = {full},',carrier)
   carriers[script]=carrier
 (MEDIA/'scripts/VSC_F16DroppedModels.txt').write_text('module Base {\n'+'\n'.join(models.values())+'\n}\n',encoding='utf-8',newline='\n')
 (MEDIA/'scripts/VSC_F16DroppedVehicles.txt').write_text('module Base {\n'+'\n'.join(carriers.values())+'\n}\n',encoding='utf-8',newline='\n')
 lua='require "VSC/DetachedBodies"\nF16=F16 or {};F16.JettisonDefinition='+lua_value({'profiles':profiles,'maps':maps})+'\nfor _,profile in pairs(F16.JettisonDefinition.profiles)do VSC.DetachedBodies.register(profile)end\nreturn F16.JettisonDefinition\n'
 (MEDIA/'lua/shared/F16/JettisonDefinition.lua').write_text(lua,encoding='utf-8',newline='\n')
 for lang in ('EN','RU'):
  path=MEDIA/'lua/shared/Translate'/lang/'IG_UI.json';labels=json.loads(path.read_text(encoding='utf-8'))
  names=json.loads((path.parent/'ItemName.json').read_text(encoding='utf-8'))
  for script in carriers:
   kind='Base.VSCF16'+script.removeprefix('Base.VSCF16Dropped');labels['IGUI_VehicleName'+script.removeprefix('Base.')]=names[kind]
  path.write_text(json.dumps(labels,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
 print('Built passive jettison carriers:',len(carriers),'types;',sum(map(len,maps.values())),'mount bindings; no explosives or new geometry')
if __name__=='__main__':build()
