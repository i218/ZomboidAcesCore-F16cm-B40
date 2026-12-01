"""Cargo conversions reuse original tank geometry and native vehicle compartments.
Inventory units are a gameplay approximation of useful litres, not fuel capacity.
Run after store/escape regeneration; idempotent and preserves other sections.
"""
from pathlib import Path
import json,re
from export_motion import lua_value
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'

def build():
    items={};lines=['module Base {'];recipes=['module Base {']
    for gal in (300,370,600):
        litres=round(gal*3.785411784)
        stock=(MEDIA/'scripts/VSC_F16StoreItems.txt').read_text(encoding='utf-8')
        mass=float(re.search(r'item VSCF16StoreTank'+str(gal)+r'\s*\{[^{}]*Weight = ([\d.]+)',stock)[1])
        for homemade in (False,True):
            name='VSCF16Cargo'+('DIY' if homemade else 'Factory')+str(gal)
            spec={'litres':litres,'capacity':int(litres*(.45 if homemade else .75)/2),'unitsPerLitre':.5,'homemade':homemade,'gallons':gal,'mass':round(mass*1.25 if homemade else mass+12,4)}
            if not homemade:spec['donor']='Base.VSCF16StoreTank'+str(gal)
            items['Base.'+name]=spec
            lines.append(f' item {name} {{ DisplayCategory = VehicleMaintenance, ItemType = base:normal, Weight = {mass*1.25 if homemade else mass+12:.4f}, Icon = VSCF16StoreTank{gal}, WorldStaticModel = VSC_F16ItemStoreTank{gal}, VehicleType = 3, MechanicsItem = true, ConditionMax = 100, ChanceToSpawnDamaged = 0, MaxCapacity = 0, ConditionAffectsCapacity = false, Tooltip = Tooltip_{name}, }}')
            plate={300:8,370:10,600:14}[gal]
            materials=(f'item {plate} [Base.SheetMetal], item {2 if gal==300 else 3 if gal==370 else 4} [Base.MetalPipe],' if homemade else f'item 1 [Base.VSCF16StoreTank{gal}], item 2 [Base.SheetMetal],')
            recipes.append(f''' craftRecipe VSCF16MakeCargo{'DIY' if homemade else 'Factory'}{gal} {{
 timedAction = Welding, time = {1200 if homemade else 600}, SkillRequired = MetalWelding:{5 if homemade else 3},
 Tags = InHandCraft;Welding, category = Metalworking, xpAward = MetalWelding:40, OnCreate = F16.Cargo.onCreate,
 inputs {{ {materials} item 10 [Base.Screws], item 20 [Base.BlowTorch], item 1 tags[base:weldingmask] mode:keep, item 1 tags[base:wrench] mode:keep, }}
 outputs {{ item 1 Base.{name}, }}
 }}''')
    # Keep existing normal-item save classes intact; recovered forms are native
    # inventory containers and remain valid fittings at the same stations.
    for kind,spec in list(items.items()):
        alias=kind+'Recovered';spec['recoveryItem']=alias
        recovered=dict(spec);recovered.pop('donor',None);items[alias]=recovered
        name=alias.removeprefix('Base.');gal=spec['gallons']
        lines.append(f' item {name} {{ DisplayCategory = VehicleMaintenance, ItemType = base:container, Weight = {spec["mass"]}, Icon = VSCF16StoreTank{gal}, WorldStaticModel = VSC_F16ItemStoreTank{gal}, VehicleType = 3, MechanicsItem = true, ConditionMax = 100, ChanceToSpawnDamaged = 0, MaxCapacity = 0, Capacity = {spec["capacity"]}, WeightReduction = 0, ConditionAffectsCapacity = false, Tooltip = Tooltip_{name}, }}')
    # Detached MXU geometry: preserve every original triangle, UV and normal.
    from export_runtime import read,write_x
    from convert_f16 import write_mesh
    catalogue=json.loads((COMMON/'block40-stores.json').read_text(encoding='utf-8'))['catalogue']
    mxus=[e for e in catalogue if e['item']=='VSCF16StoreMXU648']
    central=next(e for e in mxus if e['station']==5)['components'][0]['models'][0]
    vertices,normals,uv,faces=read(central['model'])
    centre=tuple((min(v[i] for v in vertices)+max(v[i] for v in vertices))/2 for i in range(3))
    shifted=[tuple(v[i]-centre[i] for i in range(3))for v in vertices]
    mesh='VSC_F16DetachedMXU648'
    write_mesh(MEDIA/f'models/{mesh}.txt',mesh,[v+n+u for v,n,u in zip(shifted,normals,uv)],faces)
    write_x(mesh,shifted,normals,uv,faces)
    x=MEDIA/f'models_X/{mesh}.x';x.write_text(x.read_text(encoding='utf-8'),encoding='utf-8',newline='\n')
    (MEDIA/'scripts/VSC_F16CargoModels.txt').write_text(f'module Base {{ model {mesh} {{ mesh = {mesh}, texture = Vehicles/{central["texture"]}, shader = vsc_surface, static = true, invertX = true, scale = 1.0, }} }}\n',encoding='utf-8',newline='\n')
    # Reuse the proven non-passenger carrier contract; only cargo/model/type change.
    escaped=(MEDIA/'scripts/VSC_F16EscapeVehicles.txt').read_text(encoding='utf-8')
    match=re.search(r'vehicle VSCF16ReleasedTank300\s*\{',escaped);end=match.end();depth=1
    while depth:
        depth+=(escaped[end]=='{')-(escaped[end]=='}');end+=1
    carrier=escaped[match.start():end].replace('VSCF16ReleasedTank300','VSCF16ReleasedMXU648')
    carrier=re.sub(r'mass = [\d.]+','mass = 47.174',carrier,count=1)
    carrier=re.sub(r'itemType = [^,\n]+,','itemType = Base.VSCF16StoreMXU648;Base.VSCF16StoreMXU648Recovered,',carrier)
    carrier=re.sub(r'container \{ contentType = Gasoline,[^{}]*\}','',carrier)
    carrier=carrier.replace('VSC_F16DetachedTank300',mesh)
    (MEDIA/'scripts/VSC_F16CargoVehicles.txt').write_text('module Base {\n'+carrier+'\n}\n',encoding='utf-8',newline='\n')
    profiles={}
    for entry in mxus:
        original=entry['components'][0]['models'][0]['model'];v,_,_,_=read(original)
        at=tuple((min(a[i]for a in v)+max(a[i]for a in v))/2 for i in range(3))
        profiles[str(entry['station'])]={'script':'Base.VSCF16ReleasedMXU648','mass':47.174,'clearance':.4,'drag':.6,'buoyant':True,'radius':3,'models':[mesh],'centre':at,'kind':'cargo','recoverAsItem':True}
    # One vehicle script, station-specific release centres. Profiles used by
    # separation are distinct tables; the registered carrier uses its neutral centre.
    # MXU-648: 135 useful litres, using the same inventory-unit conversion as other holds.
    mxu={'litres':135,'capacity':67,'unitsPerLitre':.5,'homemade':False,'mass':47.174,'recoveryItem':'Base.VSCF16StoreMXU648Recovered'}
    items['Base.VSCF16StoreMXU648']=mxu
    items['Base.VSCF16StoreMXU648Recovered']=dict(mxu)
    lines.append(' item VSCF16StoreMXU648Recovered { DisplayCategory = VehicleMaintenance, ItemType = base:container, Weight = 47.174, Icon = VSCF16StoreMXU648, WorldStaticModel = VSC_F16ItemStoreMXU648, VehicleType = 3, MechanicsItem = true, ConditionMax = 100, ChanceToSpawnDamaged = 0, Capacity = 67, WeightReduction = 0, ConditionAffectsCapacity = false, Tooltip = Tooltip_VSCF16StoreMXU648Recovered, }')
    (MEDIA/'scripts/VSC_F16CargoItems.txt').write_text('\n'.join(lines+['}'])+'\n',encoding='utf-8',newline='\n')
    (MEDIA/'scripts/VSC_F16CargoRecipes.txt').write_text('\n'.join(recipes+['}'])+'\n',encoding='utf-8',newline='\n')
    bindings={'VSCF16Store3_1':'VSCF16CargoOuterLeft','VSCF16Store7_1':'VSCF16CargoOuterRight','VSCF16Store4_1':'VSCF16CargoLeft','VSCF16Store5_1':'VSCF16CargoCentre','VSCF16Store6_1':'VSCF16CargoRight'}
    extension='''require "F16/LoadoutDefinition"
F16.CargoDefinition={items=ITEMS,bindings=BINDINGS}
local D=F16.LoadoutDefinition
local function clone(v)if type(v)~='table'then return v end;local r={};for k,x in pairs(v)do r[k]=clone(x)end;return r end
for kind,spec in pairs(F16.CargoDefinition.items)do
 local id=kind:sub(6);local old=D.items[id];D.items[id]={mass=spec.mass,name=old and old.name or id,cargo=true}
 for _,station in ipairs(D.stations)do
  local source
  for _,entry in ipairs(station.variants)do if spec.gallons and not entry.homemade and entry.gallons==spec.gallons then source=entry;break end end
  if source then
   local variant=clone(source);variant.key=id;variant.gallons=nil;variant.homemade=true;variant.cargo=true
   variant.components[1].item=id;station.variants[#station.variants+1]=variant
   local part=D.parts[station.stores[1]];part.items[#part.items+1]=kind
  end
 end
end
-- Original MXU geometry and station layout, including the belly station.
for _,station in ipairs(D.stations)do
 local source
 for _,variant in ipairs(station.variants)do if variant.components[1].item=='VSCF16StoreMXU648'then source=variant;break end end
 if source then
  source.cargo=true
  local variant=clone(source);variant.key='MXU648Recovered';variant.homemade=true;variant.cargo=true
  variant.components[1].item='VSCF16StoreMXU648Recovered';station.variants[#station.variants+1]=variant
  local part=D.parts[station.stores[1]];part.items[#part.items+1]='Base.VSCF16StoreMXU648Recovered'
 end
end
-- Seat provisions use the same real-item transfer/recovery as cargo tanks.
-- Add after loadout variants: a seat is not an underwing store.
for _,kind in ipairs({'Base.VSCF16EjectionSeat','Base.VSCF16EjectionSeatRecovered'})do
 F16.CargoDefinition.items[kind]={capacity=15,litres=15,mass=15,homemade=false,recoveryItem='Base.VSCF16EjectionSeatRecovered'}
end
F16.CargoDefinition.bindings.SeatFrontLeft='VSCF16SurvivalHold'
function F16.CargoDefinition.bindEscape(definition)
 local profiles=MXUPROFILES
 for station,profile in pairs(profiles)do definition.profiles['MXU648:'..station]=profile end
 VSC.DetachedBodies.register(profiles['5'])
 local spec={script='MXU648:5',left={script='MXU648:3'},right={script='MXU648:7'}}
 definition.types['Base.VSCF16StoreMXU648']=spec
 definition.types['Base.VSCF16StoreMXU648Recovered']=definition.types['Base.VSCF16StoreMXU648']
 for kind,spec in pairs(F16.CargoDefinition.items)do if spec.gallons then definition.types[kind]=definition.types['Base.VSCF16StoreTank'..spec.gallons]end end
end
return F16.CargoDefinition
'''.replace('ITEMS',lua_value(items)).replace('BINDINGS',lua_value(bindings)).replace('MXUPROFILES',lua_value(profiles))
    (MEDIA/'lua/shared/F16/CargoDefinition.lua').write_text(extension,encoding='utf-8',newline='\n')
    p=MEDIA/'scripts/VSC_F16Block40.txt';text=p.read_text(encoding='utf-8')
    # Concrete allowed item names stay synchronized with runtime variant choices.
    for gal in (300,370,600):
        donor='Base.VSCF16StoreTank'+str(gal)
        # Modify only itemType values, not model references or unrelated metadata.
        text=re.sub(r'itemType = ([^,\n]+),',lambda m:'itemType = '+m[1]+''.join(';Base.VSCF16Cargo'+kind.replace('Recovered','')+str(gal)+('Recovered' if kind.endswith('Recovered') else '') for kind in ('Factory','DIY','FactoryRecovered','DIYRecovered') if donor in m[1] and ('Base.VSCF16Cargo'+kind.replace('Recovered','')+str(gal)+('Recovered' if kind.endswith('Recovered') else '')) not in m[1])+',',text)
    text=re.sub(r'itemType = ([^,\n]+),',lambda m:'itemType = '+m[1]+(';Base.VSCF16StoreMXU648Recovered' if 'Base.VSCF16StoreMXU648' in m[1] and 'Base.VSCF16StoreMXU648Recovered' not in m[1] else '')+',',text)
    blocks=['        /* BEGIN CARGO HOLDS */']
    for host,hold in bindings.items():
        area=hold.replace('Cargo','CargoAccess')
        side=hold.removeprefix('VSCF16Cargo')
        # In particular the belly hold must be reachable beside the fuselage,
        # not only by standing inside the native central collision box.
        xywh={'Left':'2.45 -0.5 1.4 2.0','Centre':'0 -0.5 4.6 2.0','Right':'-2.45 -0.5 1.4 2.0','OuterLeft':'3.6 -0.5 1.4 2.0','OuterRight':'-3.6 -0.5 1.4 2.0'}[side]
        blocks.append(f'        part {hold} {{ category = nodisplay, area = {area}, container {{ capacity = 0, conditionAffectsCapacity = false, test = VSC.CargoStores.access, }} lua {{ init = VSC.CargoStores.init, }} }}')
        blocks.append(f'        area {area} {{ xywh = {xywh}, }}')
    block='\n'.join(blocks+['        /* END CARGO HOLDS */'])
    if '/* BEGIN CARGO HOLDS */' in text:text=re.sub(r'        /\* BEGIN CARGO HOLDS \*/.*?        /\* END CARGO HOLDS \*/',lambda m:block,text,flags=re.S)
    else:text=text.replace('        /* BEGIN DETACHABLE STORES */',block+'\n        /* BEGIN DETACHABLE STORES */')
    p.write_text(text,encoding='utf-8',newline='\n')
    p=MEDIA/'scripts/VSC_F16EscapeVehicles.txt';text=p.read_text(encoding='utf-8')
    for gal in (300,370,600):
        donor='Base.VSCF16StoreTank'+str(gal)
        text=re.sub(r'itemType = ([^,\n]+),',lambda m:'itemType = '+m[1]+''.join(';Base.VSCF16Cargo'+kind.replace('Recovered','')+str(gal)+('Recovered' if kind.endswith('Recovered') else '') for kind in ('Factory','DIY','FactoryRecovered','DIYRecovered') if donor in m[1] and ('Base.VSCF16Cargo'+kind.replace('Recovered','')+str(gal)+('Recovered' if kind.endswith('Recovered') else '')) not in m[1])+',',text)
    text=re.sub(r'itemType = ([^,\n]+),',lambda m:'itemType = '+m[1]+(';Base.VSCF16StoreMXU648Recovered' if 'Base.VSCF16StoreMXU648' in m[1] and 'Base.VSCF16StoreMXU648Recovered' not in m[1] else '')+',',text)
    # All released vehicles have an empty hold. Only cargo tank items can access it.
    text=re.sub(r'    part CargoHold \{[^\n]*\}\n','',text)
    text=text.replace('    area Cargo {', '    part CargoHold { category = nodisplay, area = Cargo, container { capacity = 0, conditionAffectsCapacity = false, test = VSC.CargoStores.detachedAccess, } lua { init = VSC.CargoStores.detachedInit, } }\n    area Cargo {')
    p.write_text(text,encoding='utf-8',newline='\n')
    for lang in ('RU','EN'):
        root=MEDIA/'lua/shared/Translate'/lang;ru=lang=='RU'
        p=root/'ItemName.json';names=json.loads(p.read_text(encoding='utf-8'))
        r=root/'Recipes.json';recipeNames=json.loads(r.read_text(encoding='utf-8'))
        for kind,spec in items.items():
            if not spec.get('gallons'):
                names[kind]='Багажный контейнер MXU-648' if ru else 'MXU-648 baggage pod'
                continue
            gal=spec['gallons'];diy=spec['homemade']
            names[kind]=(f'Самодельный грузовой бак — {gal} gal' if diy else f'Грузовой бак из заводского — {gal} gal') if ru else (f'Hand-built cargo tank — {gal} gal' if diy else f'Converted factory cargo tank — {gal} gal')
            recipeNames['Recipes_VSCF16MakeCargo'+('DIY' if diy else 'Factory')+str(gal)]=(f'Сварить грузовой бак — {gal} gal' if diy else f'Переделать заводской бак в грузовой — {gal} gal') if ru else (f'Weld cargo tank — {gal} gal' if diy else f'Convert factory tank to cargo — {gal} gal')
        p.write_text(json.dumps(names,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
        r.write_text(json.dumps(recipeNames,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
        p=root/'Tooltip.json';tips=json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
        for kind,spec in items.items():
            upper=int(spec['litres']*.65/2) if spec['homemade'] else spec['capacity']
            amount=str(spec['capacity'])+('–'+str(upper) if spec['homemade'] else '')
            tips['Tooltip_'+kind.removeprefix('Base.')]=f'Грузовой отсек: {amount} ед. Без топлива. Сброшенный бак сохраняет груз в подбираемом контейнере. При установке груз переносится в отсек самолёта.' if ru else f'Cargo capacity: {amount} units. No fuel. Released tanks retain their cargo as a pickup container. Refit it to move the cargo into the aircraft hold.'
        p.write_text(json.dumps(tips,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
        p=root/'IG_UI.json';names=json.loads(p.read_text(encoding='utf-8'))
        for side,label in [('Left','левый'),('Centre','подфюзеляжный'),('Right','правый'),('OuterLeft','внешний левый'),('OuterRight','внешний правый')]:names['IGUI_VehiclePartVSCF16Cargo'+side]=('Грузовой отсек — '+label) if ru else ('Cargo hold — '+side.lower())
        names['IGUI_VehiclePartCargoHold']='Грузовой отсек' if ru else 'Cargo hold'
        p.write_text(json.dumps(names,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    (COMMON/'block40-cargo.json').write_text(json.dumps({'items':items,'bindings':bindings,'inventoryUnitsPerUsefulLitre':.5,'nativeVehicleCapacityLimit':1000,'mxuReleaseProfiles':profiles,'mxuOriginalTriangles':len(faces)},indent=2)+'\n',encoding='utf-8',newline='\n')
    print('Built six cargo conversions, MXU-648 cargo/release, five native holds, recovered containers and labels')
if __name__=='__main__':build()
