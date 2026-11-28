"""Generate detachable native vehicle parts from the audited original store catalogue."""
from pathlib import Path
import copy
import json,re,xml.etree.ElementTree as ET
from collections import defaultdict
from export_motion import lua_value
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
def canonical(key):
 key=re.sub(r'^\dx','',key)
 key=re.sub(r'^(MK|GBU|CBU)(\d)',r'\1-\2',key)
 return key

def mounted_models(key,models):
 # The pinned non-fired XML has a constant-false select for these parachutes.
 # Keep the source meshes for future release animation, but never mount them.
 if canonical(key)=='B61-7':return [m for m in models if m['model'].endswith(('_02','_03'))]
 if canonical(key)=='MK-82AIR':return [m for m in models if not m['model'].endswith('_00')]
 return models

def build():
 d=json.loads((COMMON/'block40-stores.json').read_text(encoding='utf-8'));entries=d['catalogue'];items={};parts={};stations=[];tanks={}
 source=ET.parse(COMMON/'source-flightgear/Systems/f16-payload.xml').getroot();masses={}
 for parent in source.iter():
  w=parent.findtext('weight-launch-lbs')
  if w:masses[parent.tag.upper()]=round(float(w)*.45359237,4)
 aliases={'AIM-120B':'AIM-120','AIM-7F':'AIM-7','CATM-120B':'AIM-120','CATM-9L':'AIM-9L','AN-T-17':'AIM-9L'}
 pods={'ACMIpod':(106.14,'AN/ASQ-T50 ACMI'),'AN_ALQ-131':(117.934,'AN/ALQ-131 ECM'),'AN_ALQ-184':(219.992,'AN/ALQ-184 ECM'),'AN_ALQ-188':(61.235,'AN/ALQ-188 EAT'),
 'SniperATP':(202.302,'AN/AAQ-33 Sniper ATP'),'LANTIRNtarget':(240.404,'AN/AAQ-14 LANTIRN'),'LANTIRNnav':(204.614,'AN/AAQ-13 LANTIRN'),
 'LITENINGat':(208.652,'AN/AAQ-28 LITENING'),'LegionPodirst':(226.796,'Legion Pod IRST'),'HARMts':(45.359,'AN/ASQ-213 HARM TS'),'MXU-648':(47.174,'MXU-648 cargo pod')}
 for e in entries:
  for c in e['components']:
   key=canonical(c['key']);c['key']=key;c['item']='VSCF16Store'+re.sub('[^a-zA-Z0-9]','',key)
   c['models']=mounted_models(key,c['models'])
   mass=masses.get(aliases.get(key,key),0)
   if key in pods:mass,name=pods[key]
   else:name=key
   if key.startswith('Smokewinder'):mass=84.4
   if key=='LAU-68':mass=100 # Provisional loaded launcher; never presented as audited real-world data.
   if key.startswith('Tank'):
    gal=int(re.search(r'\d+',key)[0]);capacity=round(gal*3.785411784)
    # Source pylonSets launcherMass includes 220 lb MAU; CFT is a paired hardmount.
    mass={300:(462-220)*.45359237,370:(751-220)*.45359237,600:(675-220)*.45359237,450:486*.45359237}[gal]
    tanks['Base.'+c['item']]={'capacityLitres':capacity,'gallons':gal}
    name=('CFT pair ' if 'CFT' in key else 'External tank ')+str(gal)+' US gal'
   assert mass>0,('Missing store mass',key)
   items[c['item']]={'mass':round(mass,4),'name':name,'capacity':tanks.get('Base.'+c['item'],{}).get('capacityLitres',0)}
  if e.get('rack'):
   key=e['rack'];items[key]={'mass':42.1841 if 'TER' in key else 55,'name':{'VSCF16RackTER9A':'TER-9A','VSCF16RackBRU57':'BRU-57','VSCF16Rackduorack':'Dual ejector rack','VSCF16Racktriracksmall':'Triple ejector rack'}[key]}
 # Hand-built alternatives reuse the original shells/UVs and never enter factory spawn plans.
 for e in list(entries):
  if e.get('gallons') not in (300,370,600):continue
  gal=e['gallons'];base=e['components'][0]['item'];id='VSCF16DIYTank'+str(gal)
  variant=copy.deepcopy(e);variant['key']='DIYTank'+str(gal);variant['homemade']=True
  variant['components'][0]['item']=id;entries.append(variant)
  items[id]={'mass':round(items[base]['mass']*1.25,4),'name':'Hand-built external tank '+str(gal)+' US gal shell','capacity':int(tanks['Base.'+base]['capacityLitres']*.55)}
  tanks['Base.'+id]={'capacityLitres':items[id]['capacity'],'factoryLitres':tanks['Base.'+base]['capacityLitres'],'homemade':True,'gallons':gal}
  if gal==370:
   pod=copy.deepcopy(e);pod['key']='DIYPassengerPod';pod['homemade']=True;pod.pop('gallons',None)
   pod['components'][0]['item']='VSCF16PassengerPod';entries.append(pod)
   items['VSCF16PassengerPod']={'mass':160,'name':'Hand-built passenger pod (no fuel)'}
   chute=copy.deepcopy(pod);chute['key']='DIYPassengerPodChute';chute['components'][0]['item']='VSCF16PassengerPodChute';entries.append(chute)
   items['VSCF16PassengerPodChute']={'mass':170,'name':'Hand-built passenger pod with parachute (no fuel)'}
 for n in list(range(1,10))+[10,11,12]:
  variants=[e for e in entries if e['station']==n];pylon={4:'VSCTankPylonL',6:'VSCTankPylonR'}.get(n,'VSCF16Pylon'+str(n))
  rack='VSCF16Rack'+str(n);count=max(len(e['components']) for e in variants);stores=['VSCF16Store%d_%d'%(n,i+1) for i in range(count)]
  pi='VSCF16Pylon'+str(n);items[pi]={'name':'Mount / station '+str(n),'mass':99.7903 if n in (3,4,5,6,7) else 40.8233}
  parts[pylon]={'station':n,'kind':'pylon','items':['Base.'+pi],'models':d['pylons'][str(n)]['models'],'children':stores+[rack]}
  racks=sorted(set('Base.'+e['rack'] for e in variants if e.get('rack')))
  if racks:
   models={m['model']:m for e in variants for m in e['rackModels']}
   parts[rack]={'station':n,'kind':'rack','items':racks,'models':list(models.values()),'parent':pylon,'children':stores}
  for i,id in enumerate(stores):
   choices=[e['components'][i] for e in variants if len(e['components'])>i]
   models={m['model']:m for c in choices for m in c['models']}
   parts[id]={'station':n,'kind':'store','items':sorted(set('Base.'+c['item'] for c in choices)),'models':list(models.values()),'parent':pylon,
     'fuel':any('Base.'+c['item'] in tanks for c in choices)}
  stations.append({'number':n,'pylon':pylon,'rack':rack,'stores':stores,'variants':variants})
 for id in ('VSCF16PodSeatProxy','VSCF16PodDoorProxy'):
  items[id]={'mass':0,'name':'Passenger pod internal attachment'}
 lines=['module Base {']
 for id,spec in items.items():
  lines.append(' item %s { DisplayCategory = VehicleMaintenance, Weight = %.4f, ItemType = base:normal, Icon = %s, VehicleType = 3, ConditionMax = 100, ChanceToSpawnDamaged = 0, MechanicsItem = true, %s }'%(id,spec['mass'],'CarGastank' if spec.get('capacity') else 'EngineDoor',('MaxCapacity = %d, ConditionAffectsCapacity = false,'%spec['capacity']) if spec.get('capacity') else ''))
 lines.append('}');(MEDIA/'scripts/VSC_F16StoreItems.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 block=['        /* BEGIN DETACHABLE STORES */']
 for id,spec in parts.items():
  block.append('        part %s { category = VSCF16Underwing, mechanicArea = %s, area = %s, specificItem = false, itemType = %s, durability = 5,'%(id,'Left' if spec['station'] in [1,2,3,4,11] else 'Right','VSCF16Station'+str(spec['station']),';'.join(spec['items'])))
  for m in spec['models']:block.append('            model %s { file = %s, scale = 1.0, }'%(m['model'],m['model']))
  if spec.get('fuel'):block.append('            container { contentType = Gasoline, conditionAffectsCapacity = false, test = Vehicles.ContainerAccess.GasTank, }')
  for action in ['install','uninstall']:
   block.append('            table %s { items { 1 { tags = base:wrench, count = 1, keep = true, equip = primary, } } time = 300, skills = Mechanics:4, recipes = Basic Mechanics, test = F16.Stores.%sTest, complete = F16.Stores.changed, %s }'%(action,action,'requireEmpty = true,' if spec.get('fuel') and action=='uninstall' else ''))
  block.append('            lua { create = F16.Stores.create, init = F16.Stores.init, }\n        }')
 for n in list(range(1,10))+[10,11,12]:
  x={1:4.9,2:3.7,3:2.9,4:1.65,5:0,6:-1.65,7:-2.9,8:-3.7,9:-4.9,10:-.7,11:.7,12:0}[n]
  block.append('        area VSCF16Station%d { xywh = %.3f -0.5 1.0 1.0, }'%(n,x))
 for side,station,x in [('Left',4,1.63),('Right',6,-1.63)]:
  block += [f'''        part SeatRear{side} {{ category = nodisplay, area = VSCF16Pod{side}, itemType = Base.VSCF16PodSeatProxy,
            container {{ seat = Rear{side}, capacity = 0, test = Vehicles.ContainerAccess.Seat, }}
            lua {{ init = F16.PassengerPods.init, }}
        }}
        part VSCF16PodDoor{side} {{ category = nodisplay, area = VSCF16Pod{side}, itemType = Base.VSCF16PodDoorProxy,
            door {{}} lua {{ init = F16.PassengerPods.init, }}
        }}
        passenger Rear{side} {{ showPassenger = false, hasRoof = true, door = VSCF16PodDoor{side}, area = VSCF16Pod{side},
            position inside {{ offset = {x} -1.0 0.8, rotate = 0 0 0, }}
            position outside {{ offset = {2.5 if x>0 else -2.5} -1.78 0.8, rotate = 0 0 0, }}
        }}
        area VSCF16Pod{side} {{ xywh = {2.5 if x>0 else -2.5} 0.8 0.8 1.0, }}''']
 block+=['        /* END DETACHABLE STORES */']
 p=MEDIA/'scripts/VSC_F16Block40.txt';s=p.read_text(encoding='utf-8');s=re.sub(r'        /\* BEGIN (STATIC TANK PYLONS|DETACHABLE STORES) \*/.*?        /\* END \1 \*/\n','',s,flags=re.S)
 s=s.replace('        passenger FrontLeft','\n'.join(block)+'\n        passenger FrontLeft');s=re.sub(r'seats = \d+,','seats = 3,',s)
 # Pilot must remain passenger index 0; native indices follow declaration order.
 start=s.index('        passenger FrontLeft');end=s.index('        template! = PassengerCommon,',start)
 pilot=s[start:end];s=s[:start]+s[end:];s=s.replace('        /* BEGIN DETACHABLE STORES */',pilot+'        /* BEGIN DETACHABLE STORES */')
 p.write_text(s,encoding='utf-8',newline='\n')
 cfg={'parts':parts,'stations':stations,'tanks':tanks,'items':items,'managedParts':list(parts),'externalParts':[id for id,s in parts.items() if s.get('fuel')]}
 (MEDIA/'lua/shared/F16/LoadoutDefinition.lua').write_text('F16=F16 or {}\nF16.LoadoutDefinition='+lua_value(cfg)+'\nlocal D=F16.LoadoutDefinition;D.byStation={}\nfor _,station in ipairs(D.stations) do D.byStation[tostring(station.number)]=station end\nreturn D\n',encoding='utf-8',newline='\n')
 for lang in ['EN','RU']:
  ip=MEDIA/f'lua/shared/Translate/{lang}/IG_UI.json';names=json.loads(ip.read_text(encoding='utf-8'))
  names['IGUI_VSCF16MechanicsUnderwing']='Под крылом' if lang=='RU' else 'Underwing'
  for id,spec in parts.items():
   key='IGUI_VehiclePart'+id;station=spec['station'];role=spec['kind']
   names[key]=({'pylon':'Пилон / крепление','rack':'Держатель','store':'Подвес'}[role] if lang=='RU' else {'pylon':'Pylon / mount','rack':'Ejector rack','store':'Store'}[role])+' — '+str(station)+((' / '+id.rsplit('_',1)[1]) if role=='store' else '')
  names.update({'IGUI_VehiclePartVSCF16TankCasing':'Кожух внутреннего бака' if lang=='RU' else 'Internal tank casing','IGUI_VehiclePartVSCF16Radome':'Радиопрозрачный обтекатель' if lang=='RU' else 'Radome','IGUI_VehiclePartVSCF16Radar':'Радар AN/APG-68' if lang=='RU' else 'AN/APG-68 radar'})
  ip.write_text(json.dumps(names,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
  ip=MEDIA/f'lua/shared/Translate/{lang}/ItemName.json';names=json.loads(ip.read_text(encoding='utf-8'))
  for id,spec in items.items():names['Base.'+id]=spec['name']
  for id,en,ru in [('VSCF16TankCasing','F-16 internal tank casing','Кожух внутреннего бака F-16'),('VSCF16Radome','F-16 radome','Радиопрозрачный обтекатель F-16'),('VSCF16Radar','AN/APG-68 radar','Радар AN/APG-68')]:names['Base.'+id]=ru if lang=='RU' else en
  ip.write_text(json.dumps(names,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
 print('Native parts',len(parts),'items',len(items),'reservoir slots',len(cfg['externalParts']))
 # Final presentation/service pass must follow generated item and label tables.
 from build_part_service import build as service
 from build_inventory_parts import build as inventory
 service();inventory()
if __name__=='__main__':build()
