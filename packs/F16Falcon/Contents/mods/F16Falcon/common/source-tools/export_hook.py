"""Partition the original stowed arresting hook; no articulation or arresting physics."""
from pathlib import Path
import json,re
from export_runtime import read,write_x
from convert_f16 import write_mesh
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
def key(data,face):
 v,n,u,f=data
 return tuple(sorted(tuple(round(x,6) for x in v[j]+n[j])for j in face))
def save(name,data,indices,recenter=False):
 v,n,u,f=data;vv=[];nn=[];uu=[];ff=[];mapping={}
 for i in indices:
  row=[]
  for j in f[i]:
   if j not in mapping:mapping[j]=len(vv);vv.append(v[j]);nn.append(n[j]);uu.append(u[j])
   row.append(mapping[j])
  ff.append(tuple(row))
 if recenter:
  center=[(min(p[i]for p in vv)+max(p[i]for p in vv))/2 for i in range(3)]
  vv=[tuple(p[i]-center[i]for i in range(3))for p in vv]
 write_mesh(MEDIA/f'models/{name}.txt',name,[a+b+c for a,b,c in zip(vv,nn,uu)],ff);write_x(name,vv,nn,uu,ff)
 return len(ff)
def build():
 source=json.loads((COMMON/'block40-import.json').read_text(encoding='utf-8'));hook=next(p for p in source['parts']if p['name']=='ArresterHook');reference=read('VSC_F16Block40')
 wanted={key(reference,f)for f in reference[3][hook['firstTriangle']:hook['firstTriangle']+hook['triangleCount']]};assert len(wanted)==36
 models={}
 for p in (MEDIA/'scripts').glob('*.txt'):
  for m in re.finditer(r'\bmodel\s+(\w+)\s*\{([^{}]*)\}',p.read_text(encoding='utf-8-sig')):
   fields=dict(re.findall(r'(mesh|texture|shader)\s*=\s*([^,\s]+)',m[2]))
   if 'mesh'in fields:models[m[1]]=fields
 script=MEDIA/'scripts/VSC_F16Block40.txt';text=script.read_text(encoding='utf-8');mounted=sorted({n.removesuffix('NoHook')for n in re.findall(r'file\s*=\s*(VSC_F16Airframe\w+)',text)})
 output=['module Base {'];chunks=[];hookModels=[];found=set()
 for name in mounted:
  spec=models[name];data=read(spec['mesh']);selected=[i for i,f in enumerate(data[3])if key(data,f)in wanted]
  if not selected:continue
  selectedSet=set(selected);fixed=name+'NoHook';moving=name+'Hook';assert not found&{key(data,data[3][i])for i in selected};found.update(key(data,data[3][i])for i in selected)
  fixedCount=save(fixed,data,[i for i in range(len(data[3]))if i not in selectedSet]);save(moving,data,selected)
  for mesh,shader in [(fixed,spec['shader']),(moving,spec['shader'].replace('_aircraft_','_surface_').replace('vsc_aircraft','vsc_surface'))]:
   output.append(' model %s { mesh = %s, texture = %s, shader = %s, static = true, invertX = true, scale = 1.0, }'%(mesh,mesh,spec['texture'],shader))
  text=re.sub(r'(file\s*=\s*)'+re.escape(name)+r'(?:NoHook)?([,\s])',r'\g<1>'+fixed+r'\2',text)
  hookModels.append(moving);chunks.append(dict(source=name,mesh=spec['mesh'],fixed=fixed,hook=moving,texture=spec['texture'],triangles=len(selected),fixedTriangles=fixedCount))
 assert found==wanted,'Not every original hook triangle was separated'
 output.append('}');(MEDIA/'scripts/VSC_F16HookModels.txt').write_text('\n'.join(output)+'\n',encoding='utf-8',newline='\n')
 block=['        /* BEGIN STOWED ARRESTING HOOK */','        area VSCF16Tailhook { xywh = 0 -3.8 1.6 2.0, }','        part VSCF16Tailhook { category = suspension, mechanicArea = Rear, area = VSCF16Tailhook, specificItem = false, itemType = Base.VSCF16Tailhook, durability = 5,']
 for model in hookModels:block.append('            model %s { file = %s, scale = 1.0, }'%(model,model))
 for action in ['install','uninstall']:block.append('            table %s { items { 1 { tags = base:wrench, count = 1, keep = true, equip = primary, } } time = 300, skills = Mechanics:2, recipes = Basic Mechanics, test = Vehicles.%sTest.Default, complete = F16.Stores.structure, }'%(action,action.title()))
 block+=['            lua { create = F16.Stores.structure, init = F16.Stores.structure, }','        }','        /* END STOWED ARRESTING HOOK */']
 text=re.sub(r'        /\* BEGIN STOWED ARRESTING HOOK \*/.*?        /\* END STOWED ARRESTING HOOK \*/\n','',text,flags=re.S)
 text=text.replace('        /* END STRUCTURE PARTS */','\n'.join(block)+'\n        /* END STRUCTURE PARTS */',1);script.write_text(text,encoding='utf-8',newline='\n')
 # A real removable inventory item uses the same source mesh, with its own centered atlas.
 from build_inventory_parts import material_mesh,render
 v,n,u,f,atlas=material_mesh(hookModels);name='VSC_F16ItemTailhook'
 write_mesh(MEDIA/f'models/{name}.txt',name,[a+b+c for a,b,c in zip(v,n,u)],f);write_x(name,v,n,u,f)
 atlas.save(MEDIA/'textures/Vehicles/VSC_F16ItemTailhook.png');render(v,n,u,f,atlas).save(MEDIA/'textures/Item_VSCF16Tailhook.png')
 (MEDIA/'scripts/VSC_F16HookItem.txt').write_text('module Base {\n model VSC_F16ItemTailhook { mesh = VSC_F16ItemTailhook, texture = Vehicles/VSC_F16ItemTailhook, shader = basicEffect, static = true, invertX = true, scale = 1.0, }\n item VSCF16Tailhook { DisplayCategory = VehicleMaintenance, Weight = 15, ItemType = base:normal, Icon = VSCF16Tailhook, VehicleType = 3, ConditionMax = 100, ChanceToSpawnDamaged = 0, MechanicsItem = true, WorldStaticModel = VSC_F16ItemTailhook, }\n}\n',encoding='utf-8',newline='\n')
 (COMMON/'block40-hook.json').write_text(json.dumps(dict(sourceObject='ArresterHook',stowed=True,animated=False,triangles=36,chunks=chunks,models=hookModels),indent=2)+'\n',encoding='utf-8',newline='\n')
 print('PASS original stowed hook: 36 triangles partitioned, removable part and original-mesh item/icon')
if __name__=='__main__':build()
