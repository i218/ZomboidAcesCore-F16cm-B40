"""Detached stores/seat/canopy: original triangles, normals and UVs; native vehicles.
The parachute and its suspension lines are explicitly new procedural geometry.
"""
from pathlib import Path
from collections import Counter
import json,math,re
from PIL import Image,ImageDraw
from export_runtime import read,write_x
from convert_f16 import write_mesh
from export_motion import lua_value
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
models=[];report={'seat':[],'carriers':{}}
def save(name,v,n,u,f):
 write_mesh(MEDIA/f'models/{name}.txt',name,[a+b+c for a,b,c in zip(v,n,u)],f);write_x(name,v,n,u,f)
 x=MEDIA/f'models_X/{name}.x';x.write_text(x.read_text(encoding='utf-8'),encoding='utf-8',newline='\n')
def model(name,texture,shader='vsc_surface'):
 models.append(f' model {name} {{ mesh = {name}, texture = Vehicles/{texture}, shader = {shader}, static = true, invertX = true, scale = 1.0, }}')
def subset(name,v,n,u,f,indices,shift=(0,0,0)):
 vv=[];nn=[];uu=[];ff=[];mapping={}
 for i in indices:
  face=[]
  for j in f[i]:
   if j not in mapping:
    mapping[j]=len(vv);vv.append(tuple(v[j][k]-shift[k] for k in range(3)));nn.append(n[j]);uu.append(u[j])
   face.append(mapping[j])
  ff.append(tuple(face))
 save(name,vv,nn,uu,ff)
def key(v,n,face):return tuple(tuple(round(x,6) for x in v[j]+n[j]) for j in face)
def build():
 global models,report
 models=[];report={'seat':[],'carriers':{}}
 source=json.loads((COMMON/'block40-import.json').read_text(encoding='utf-8'));v,n,u,f=read('VSC_F16Block40')
 wanted=Counter(key(v,n,f[i]) for part in source['parts'] if part['name'].startswith('Seat/') for i in range(part['firstTriangle'],part['firstTriangle']+part['triangleCount']))
 found=Counter();info=json.loads((COMMON/'block40-textures.json').read_text(encoding='utf-8'))
 split={x['source'] for x in json.loads((COMMON/'block40-radome.json').read_text())['chunks']}
 vehicle=MEDIA/'scripts/VSC_F16Block40.txt';text=vehicle.read_text(encoding='utf-8');seat=[];attached=[]
 for chunk in info['meshes']:
  if chunk['source']!='VSC_F16Airframe':continue
  name=chunk['model']+('Fixed' if chunk['model'] in split else '');vv,nn,uu,ff=read(name)
  indices=[i for i,face in enumerate(ff) if key(vv,nn,face) in wanted]
  if not indices:continue
  found.update(key(vv,nn,ff[i]) for i in indices);index=set(indices)
  for ident,subset_indices,shift in [(name+'NoSeat',[i for i in range(len(ff)) if i not in index],(0,0,0)),
      (name+'SeatAttached',indices,(0,0,0)),(name+'SeatDetached',indices,(0,.18,4.3))]:
   subset(ident,vv,nn,uu,ff,subset_indices,shift);model(ident,chunk['texture'])
  text=re.sub(r'(file = )'+re.escape(name)+r'(?:NoSeat)?([,\s])',r'\g<1>'+name+'NoSeat'+r'\2',text)
  attached.append(name+'SeatAttached');seat.append(name+'SeatDetached')
  report['seat'].append({'source':name,'triangles':len(indices),'attached':name+'SeatAttached','detached':name+'SeatDetached','fixed':name+'NoSeat'})
 assert wanted==found,('Original seat conservation',sum(wanted.values()),sum(found.values()))
 block='        /* BEGIN EJECTION SEAT VISUAL */\n        part VSCEjectionSeatVisual { category = nodisplay,\n'
 for i,name in enumerate(attached):block+=f'            model seat{i} {{ file = {name}, scale = 1.0, }}\n'
 block+='            lua { create = F16.EscapeVisual.init, init = F16.EscapeVisual.init, }\n        }\n        /* END EJECTION SEAT VISUAL */\n'
 text=re.sub(r'        /\* BEGIN EJECTION SEAT VISUAL \*/.*?        /\* END EJECTION SEAT VISUAL \*/\n','',text,flags=re.S)
 text=text.replace('        /* BEGIN DETACHABLE STORES */',block+'        /* BEGIN DETACHABLE STORES */')
 # Native replacement remains possible after firing the seat; reload never manufactures another.
 text=text.replace('            lua { create = F16.PilotSeat.ensure, init = F16.PilotSeat.ensure, }',
 '''            table install { items { 1 { tags = base:wrench, count = 1, keep = true, } } time = 600, skills = Mechanics:5, test = Vehicles.InstallTest.Default, complete = F16.EscapeVisual.seatChanged, }
            table uninstall { items { 1 { tags = base:wrench, count = 1, keep = true, } } time = 600, skills = Mechanics:5, requireEmpty = true, test = F16.EscapeVisual.seatUninstall, complete = F16.EscapeVisual.seatChanged, }
            lua { create = F16.PilotSeat.ensure, init = F16.PilotSeat.ensure, }''') if 'test = F16.EscapeVisual.seatUninstall' not in text else text
 vehicle.write_text(text,encoding='utf-8',newline='\n')
 def recenter(source,name,texture,shader='vsc_surface',centre=None):
  v,n,u,f=read(source)
  centre=centre or tuple((min(a[i] for a in v)+max(a[i] for a in v))/2 for i in range(3))
  subset(name,v,n,u,f,range(len(f)),centre);model(name,texture,shader);return centre
 catalogue=json.loads((COMMON/'block40-stores.json').read_text(encoding='utf-8'))['catalogue'];profiles={};types={}
 for gal,station in [(300,5),(370,4),(370,6),(600,4),(600,6)]:
  entry=next(x for x in catalogue if x.get('gallons')==gal and x['station']==station);m=entry['components'][0]['models'][0]
  suffix=str(gal)+('R' if station==6 else '')
  name='VSC_F16DetachedTank'+suffix;centre=recenter(m['model'],name,m['texture']);script='Base.VSCF16ReleasedTank'+suffix
  profiles[script]={'script':script,'mass':120 if gal==300 else 250,'clearance':.4,'drag':.6,'buoyant':True,'radius':3,'models':[name],'centre':centre,'kind':'tank','fuel':True,'eye':{'x':0,'y':.65,'z':0}}
  for id in ['Base.VSCF16StoreTank'+str(gal),'Base.VSCF16DIYTank'+str(gal)]:
   spec=types.setdefault(id,{'script':script,'centre':centre})
   if station==6:spec['right']={'script':script,'centre':centre}
 for side in ('','R'):
  base=profiles['Base.VSCF16ReleasedTank370'+side]
  for chute in (False,True):
   id='Base.VSCF16PassengerPod'+('Chute' if chute else '');pod='Base.VSCF16ReleasedPod'+('Chute' if chute else '')+side
   profiles[pod]={**base,'script':pod,'mass':250 if chute else 240,'radius':8 if chute else 3,'kind':'pod','fuel':False,'passenger':True,'hiddenPassenger':True,'inside':(0,-.4,0),'seatItem':'Base.VSCF16PodSeatProxy'}
   if chute:profiles[pod].update(parachute=True,chuteDelay=.8,chuteSpeed=5)
   spec=types.setdefault(id,{'script':pod,'centre':base['centre']})
   if side:spec['right']={'script':pod,'centre':base['centre']}
 canopy=[];centre=(0,.6,4.3)
 for src,texture,shader in [('VSC_F16MotionCanopy_Detail05','VSC_F16Detail05','vsc_surface'),('VSC_F16MotionCanopy_Detail06','VSC_F16Detail06','vsc_surface'),('VSC_F16MotionCanopyGlass','VSC_F16CanopyGlass','vsc_glass')]:
  name=src+'Detached';recenter(src,name,texture,shader,centre);canopy.append(name)
 profiles['Base.VSCF16ReleasedCanopy']={'script':'Base.VSCF16ReleasedCanopy','mass':80,'clearance':.2,'drag':3,'radius':3,'models':canopy,'centre':centre,'kind':'canopy','recoverAsItem':True,'eye':{'x':0,'y':.5,'z':0},'spin':{'x':.8,'y':.1,'z':.4}}
 profiles['Base.VSCF16EscapeSeat']={'script':'Base.VSCF16EscapeSeat','mass':170,'clearance':.6,'drag':.3,'radius':8,'models':seat,'centre':(0,.18,4.3),'kind':'seat','recoverAsItem':True,'seatItem':'Base.VSCF16PodSeatProxy','passenger':True,'inside':(0,0,0),'eye':{'x':0,'y':.65,'z':0},'rocket':75,'rocketSeconds':.35,'parachute':True,'chuteDelay':1.2,'chuteSpeed':5}
 profiles['Base.VSCF16PersonalChute']={'script':'Base.VSCF16PersonalChute','mass':90,'clearance':.7,'drag':1,'radius':8,'models':[],'kind':'personal','personalItem':'Base.VSCF16PersonalParachute','passenger':True,'seatItem':'Base.VSCF16PodSeatProxy','inside':(0,0,0),'eye':{'x':0,'y':.65,'z':0},'parachute':True,'manual':True,'chuteDelay':0,'chuteSpeed':5}
 # Generic procedural parachute/root/materials are supplied by Core.
 root='VSC_DetachedRoot'
 lines=['module Base {']
 for script,p in profiles.items():
  id=script.removeprefix('Base.');passenger=p.get('passenger');capacity='container { contentType = Gasoline, conditionAffectsCapacity = false, test = Vehicles.ContainerAccess.GasTank, }' if p.get('fuel') else ''
  lines.append(f''' vehicle {id} {{
    mechanicType = 3, mass = {p['mass']}, engineForce = 0, engineQuality = 0, maxSpeed = 0, engineLoudness = 0, seats = {1 if passenger else 0},
    sound {{ engine = VSCF16EngineSilent, engineStart = VSCF16EngineTransitionSilent, engineTurnOff = VSCF16EngineTransitionSilent, }}
    model {{ file = {root}, scale = 1.0, }}
    skin {{ texture = Vehicles/VSC_DetachedInvisible, textureShadow = Vehicles/VSC_DetachedShadow, }}
    textureMask = Vehicles/VSC_F16Block40_mask, textureRust = Vehicles/VSC_F16Block40_neutral,
    textureLights = Vehicles/VSC_F16Block40_neutral, textureDamage1Overlay = Vehicles/VSC_F16Block40_neutral, textureDamage1Shell = Vehicles/VSC_F16Block40_neutral,
    textureDamage2Overlay = Vehicles/VSC_F16Block40_neutral, textureDamage2Shell = Vehicles/VSC_F16Block40_neutral,
    extents = 0.6 1.0 3.0, shadowExtents = 0.8 3.0, centerOfMassOffset = 0 0 0,
    physicsChassisShape = 0.01 0.01 0.01, useChassisPhysicsCollision = false,
    physics box {{ offset = 0 0 0, extents = 0.01 0.01 0.01, rotate = 0 0 0, }}
    part Engine {{ category = nodisplay, lua {{ checkEngine = VSC.DetachedAdapter.noEngine, }} }}
    part VSCBody {{ category = nodisplay, lua {{ create = VSC.DetachedAdapter.init, init = VSC.DetachedAdapter.init, }} }}
    part Cargo {{ category = other, area = Cargo, specificItem = false, itemType = {(';'.join(k for k,v in types.items() if v['script']==script or v.get('right',{}).get('script')==script) if p['kind'] in ('tank','pod') else 'Base.VSCF16EjectionSeat;Base.VSCF16EjectionSeatRecovered;Base.NormalCarSeat3' if p['kind']=='seat' else 'Base.VSCF16PersonalParachute' if p['kind']=='personal' else 'Base.VSCF16Canopy')},
      {capacity}
      table uninstall {{ items {{ 1 {{ tags = base:wrench, count = 1, keep = true, }} }} time = 300, skills = Mechanics:4, test = VSC.DetachedAdapter.uninstallTest, requireEmpty = true, }}
''')
  for i,m in enumerate(p['models']):lines.append(f'      model body{i} {{ file = {m}, scale = 1.0, }}')
  lines.append('    }\n    area Cargo { xywh = 0 0 1 3, }')
  if passenger:
   inside=' '.join(str(x) for x in p['inside']);show='false' if p.get('hiddenPassenger') else 'true'
   lines.append(f'''    part SeatFrontLeft {{ category = nodisplay, itemType = Base.VSCF16PodSeatProxy, area = Cargo, container {{ seat = FrontLeft, capacity = 0, test = Vehicles.ContainerAccess.Seat, }} }}
    passenger FrontLeft {{ showPassenger = {show}, hasRoof = false, area = Cargo, position inside {{ offset = {inside}, rotate = 0 0 0, }} position outside {{ offset = 1 0 0, rotate = 0 0 0, }} }}
    template! = PassengerCommon,''')
  if p.get('parachute'):lines.append('    part VSCParachute { category = nodisplay, model cloth { file = VSC_Parachute, scale = 1.0, } }')
  lines.append(' }')
 lines.append('}')
 (MEDIA/'scripts/VSC_F16EscapeVehicles.txt').write_text('\n'.join(line.rstrip() for line in '\n'.join(lines).splitlines())+'\n',encoding='utf-8',newline='\n')
 (MEDIA/'scripts/VSC_F16EscapeModels.txt').write_text('module Base {\n'+'\n'.join(models)+'\n}\n',encoding='utf-8',newline='\n')
 for profile in profiles.values():profile['recoverAsItem']=True
 cfg={'profiles':profiles,'types':types}
 (MEDIA/'lua/shared/F16/EscapeDefinition.lua').write_text('require "VSC/DetachedBodies"\nF16=F16 or {};F16.EscapeDefinition='+lua_value(cfg)+'\nfor _,profile in pairs(F16.EscapeDefinition.profiles) do VSC.DetachedBodies.register(profile) end\nreturn F16.EscapeDefinition\n',encoding='utf-8',newline='\n')
 report['carriers']=profiles;report['originalSeatTriangles']=sum(wanted.values());report['newArt']='shared Core procedural parachute/root/materials; no new airframe art'
 (COMMON/'block40-escape.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
 print('PASS',sum(wanted.values()),'original seat triangles separated exactly;',len(profiles),'native carrier scripts; original stores/canopy and procedural chute')
if __name__=='__main__':
 import sys
 # Seat mesh regeneration must not roll back later cargo/seat script extensions.
 preserved={}
 if '--geometry-only' in sys.argv:
  for path in (MEDIA/'scripts/VSC_F16EscapeVehicles.txt',MEDIA/'lua/shared/F16/EscapeDefinition.lua'):
   preserved[path]=path.read_bytes()
 build()
 for path,data in preserved.items():path.write_bytes(data)

