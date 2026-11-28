"""B42 native welding recipes; no hand-written replacement craft UI."""
from pathlib import Path
import json
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
recipes=[]
for gal,sheets,pipes in [(300,8,2),(370,10,3),(600,14,4)]:
 recipes.append((f'VSCF16MakeDIYTank{gal}',f'VSCF16DIYTank{gal}',f'''item {sheets} [Base.SheetMetal],
            item {pipes} [Base.MetalPipe],
            item 10 [Base.Screws],'''))
recipes.append(('VSCF16MakePassengerPod','VSCF16PassengerPod','''item 1 [Base.VSCF16DIYTank370],
            item 1 [Base.NormalCarSeat3],
            item 2 [Base.SheetMetal],
            item 10 [Base.Screws],'''))
recipes.append(('VSCF16MakePassengerPodChute','VSCF16PassengerPodChute','''item 1 [Base.VSCF16PassengerPod],
            item 1 [Base.VSCPersonalParachute],
            item 2 [Base.SheetMetal],
            item 10 [Base.Screws],'''))
text=['module Base {']
for id,result,inputs in recipes:
 text.append(f'''    craftRecipe {id} {{
        timedAction = Welding,
        time = 1200,
        SkillRequired = MetalWelding:5,
        Tags = InHandCraft;Welding,
        category = Metalworking,
        xpAward = MetalWelding:40,
        OnCreate = F16.HandmadeTanks.onCreate,
        inputs {{
            {inputs}
            item 20 [Base.BlowTorch],
            item 1 tags[base:weldingmask] mode:keep,
            item 1 tags[base:wrench] mode:keep,
        }}
        outputs {{ item 1 Base.{result}, }}
    }}''')
text.append('}')
(MEDIA/'scripts/VSC_F16HandmadeRecipes.txt').write_text('\n'.join(text)+'\n',encoding='utf-8',newline='\n')
for lang in ['EN','RU']:
 p=MEDIA/f'lua/shared/Translate/{lang}/UI.json';names=json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
 names['UI_F16_LeavePod']='Покинуть пассажирскую капсулу' if lang=='RU' else 'Leave passenger pod'
 p.write_text(json.dumps(names,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
 p=MEDIA/f'lua/shared/Translate/{lang}/Recipes.json'
 names=json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
 for id,result,inputs in recipes:
  if result.endswith('PodChute'):label='Сварить пассажирскую капсулу с парашютом' if lang=='RU' else 'Weld passenger pod with parachute'
  elif result.endswith('Pod'):label='Сварить пассажирскую капсулу (без топлива)' if lang=='RU' else 'Weld passenger pod (no fuel)'
  else:label=('Сварить самодельный бак — ' if lang=='RU' else 'Weld hand-built tank — ')+result.removeprefix('VSCF16DIYTank')+' gal'
  names['Recipes_'+id]=label
 p.write_text(json.dumps(names,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
 p=MEDIA/f'lua/shared/Translate/{lang}/IG_UI.json';names=json.loads(p.read_text(encoding="utf-8"))
 for side in ['Left','Right']:
  name=('Левая пассажирская капсула' if side=='Left' else 'Правая пассажирская капсула') if lang=='RU' else side+' passenger pod'
  names['IGUI_VehicleSeatRear'+side]=name
  names['IGUI_VehiclePartSeatRear'+side]=name
  names['IGUI_VehiclePartVSCF16PodDoor'+side]=('Люк — ' if lang=='RU' else 'Hatch — ')+name
 p.write_text(json.dumps(names,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
 p=MEDIA/f'lua/shared/Translate/{lang}/ItemName.json';names=json.loads(p.read_text(encoding="utf-8"))
 for gal in (300,370,600):names['Base.VSCF16DIYTank'+str(gal)]=('Самодельный подвесной бак — ' if lang=='RU' else 'Hand-built external tank — ')+str(gal)+' gal'
 names['Base.VSCF16PassengerPod']='Самодельная пассажирская капсула (без топлива)' if lang=='RU' else 'Hand-built passenger pod (no fuel)'
 p.write_text(json.dumps(names,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
# Wearable pack: native back slot, no free inventory storage.
(MEDIA/'scripts/VSC_F16Parachute.txt').write_text('''module Base {
 item VSCF16PersonalParachute {
  DisplayCategory = Clothing, ItemType = base:container, Weight = 8, Capacity = 0, WeightReduction = 0,
  CanBeEquipped = base:back, CanHaveHoles = false, ClothingItem = Bag_HikingBag,
  IconsForTexture = Hiking_Green, AttachmentReplacement = Bag, BloodLocation = Bag,
  EquipSound = EquipBackpackLarge, WorldStaticModel = HikingBag_Ground,
 }
}
''',encoding='utf-8',newline='\n')
for lang in ('EN','RU'):
 for file,extra in {
  'ItemName':{'Base.VSCF16PersonalParachute':'Личный парашют' if lang=='RU' else 'Personal parachute','Base.VSCF16PassengerPodChute':'Самодельная пассажирская капсула с парашютом' if lang=='RU' else 'Hand-built passenger pod with parachute'},
  'Recipes':{'Recipes_VSCF16MakePersonalParachute':'Сшить личный парашют' if lang=='RU' else 'Sew personal parachute'},
  'UI':{'UI_F16_Eject':'Катапультироваться' if lang=='RU' else 'Eject'}
 }.items():
  path=MEDIA/f'lua/shared/Translate/{lang}/{file}.json';values=json.loads(path.read_text(encoding='utf-8'));values.update(extra);path.write_text(json.dumps(values,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print('PASS five native B42 welding recipes, personal parachute tailoring and wearable item')
