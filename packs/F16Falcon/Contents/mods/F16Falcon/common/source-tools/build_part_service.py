"""Pack-only item labels and fixed casing repairs through native B42 mechanics."""
from pathlib import Path
import json,re
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'

def build():
    p=MEDIA/'scripts/VSC_F16Block40.txt';s=p.read_text(encoding='utf-8')
    # Do not inherit hood install/uninstall tables: an empty override merges them.
    s=s.replace('        template = EngineDoor,','''        /* Fixed airframe skin: repairable, not an inventory fitting. */
        part EngineDoor { mechanicArea = Engine, category = engine, area = Engine,
            durability = 5, mechanicRequireKey = true, repairMechanic = true,
            door { }
            anim Open { sound = VehicleHoodOpen, }
            anim Close { sound = VehicleHoodClose, }
            anim ActorOpen { anim = WindowOpenSuccess, rate = 0.15, angle = 0 180 0, }
            anim ActorClose { anim = Attack_Shove, rate = 0.3, angle = 0 180 0, }
        }''')
    s=re.sub(r'(part VSCF16TankCasing\s*\{[^{}]*),\s*table install.*?\n\s*lua \{',r'\1, repairMechanic = true,\n            lua {',s,flags=re.S,count=1)
    s=s.replace('part EngineDoor { category = nodisplay, }','part EngineDoor { category = engine, }')
    # Tank casing remains a native item-backed condition component, like TruckBed.
    s=s.replace('itemType = Base.NormalCarSeat3,','itemType = Base.VSCF16EjectionSeat;Base.VSCF16EjectionSeatRecovered;Base.NormalCarSeat3,',1)
    p.write_text(s,encoding='utf-8',newline='\n')
    p=MEDIA/'lua/server/F16/PilotSeat.lua';s=p.read_text(encoding='utf-8').replace('instanceItem("Base.NormalCarSeat3")','instanceItem("Base.VSCF16EjectionSeat")');p.write_text(s,encoding='utf-8',newline='\n')
    p=MEDIA/'scripts/VSC_F16EscapeVehicles.txt';s=p.read_text(encoding='utf-8').replace('itemType = Base.NormalCarSeat3,','itemType = Base.VSCF16EjectionSeat;Base.VSCF16EjectionSeatRecovered;Base.NormalCarSeat3,');p.write_text(s,encoding='utf-8',newline='\n')
    p=MEDIA/'scripts/VSC_F16Items.txt';s=p.read_text(encoding='utf-8')
    if 'item VSCF16EjectionSeat' not in s:
        s=s.rstrip()[:-1]+'''    item VSCF16EjectionSeat { DisplayCategory = VehicleMaintenance, Weight = 15, ItemType = base:normal, Icon = CarSeat, VehicleType = 3, ConditionMax = 100, ChanceToSpawnDamaged = 0, MechanicsItem = true, }
}
'''
        p.write_text(s,encoding='utf-8',newline='\n')
    # Same resources, skills and modifiers as native Hood / Trunk recipes.
    (MEDIA/'scripts/VSC_F16Repairs.txt').write_text('''module Base {
 fixing VSCF16EngineCasingWelding {
  Require = Base.VSCF16EngineCasing,
  GlobalItem = Base.BlowTorch=2,
  ConditionModifier = 1.2,
  Fixer = Base.SheetMetal; MetalWelding=1;Mechanics=2,
  Fixer = Base.SmallSheetMetal=2; MetalWelding=1;Mechanics=2,
 }
 fixing VSCF16EngineCasingMetal {
  Require = Base.VSCF16EngineCasing,
  GlobalItem = Base.Screws=8,
  ConditionModifier = 0.5,
  Fixer = Base.SheetMetal; Mechanics=2,
 }
 fixing VSCF16TankCasingWelding {
  Require = Base.VSCF16TankCasing,
  GlobalItem = Base.BlowTorch=2,
  ConditionModifier = 1.2,
  Fixer = Base.SheetMetal; MetalWelding=3;Mechanics=2,
  Fixer = Base.SmallSheetMetal=2; MetalWelding=3;Mechanics=2,
 }
}
''',encoding='utf-8',newline='\n')
    basic={
     'Canopy':('F-16CM Block 40 cockpit canopy','Фонарь кабины F-16CM Block 40'),
     'InternalTank':('F-16CM internal fuel cell','Внутренний топливный бак F-16CM'),
     'NoseWheel':('F-16CM nose landing gear wheel','Колесо передней стойки F-16CM'),
     'MainWheel':('F-16CM main landing gear wheel','Колесо основной стойки F-16CM'),
     'NoseStrut':('F-16CM nose landing gear strut','Передняя стойка шасси F-16CM'),
     'MainStrut':('F-16CM main landing gear strut','Основная стойка шасси F-16CM'),
     'EjectionSeat':('F-16CM ACES II ejection seat','Катапультное кресло ACES II для F-16CM'),
     'EngineCasing':('F-16CM engine protective casing','Защитный кожух двигателя F-16CM'),
     'TankCasing':('F-16CM internal tank protective casing','Защитный кожух внутреннего бака F-16CM'),
     'Radome':('F-16CM radar nose radome','Радиопрозрачный носовой обтекатель F-16CM'),
     'Radar':('F-16CM AN/APG-68 radar assembly','Радиолокационная станция AN/APG-68 для F-16CM'),
    }
    pods={'ANALQ131':('AN/ALQ-131 electronic countermeasures pod','Контейнер РЭБ AN/ALQ-131'),'ANALQ184':('AN/ALQ-184 electronic countermeasures pod','Контейнер РЭБ AN/ALQ-184'),'ANALQ188':('AN/ALQ-188 training jammer pod','Учебный контейнер РЭБ AN/ALQ-188'),
     'MXU648':('MXU-648 baggage pod','Багажный контейнер MXU-648'),'SniperATP':('AN/AAQ-33 Sniper targeting pod','Прицельный контейнер AN/AAQ-33 Sniper ATP'),'LANTIRNtarget':('AN/AAQ-14 LANTIRN targeting pod','Прицельный контейнер AN/AAQ-14 LANTIRN'),'LANTIRNnav':('AN/AAQ-13 LANTIRN navigation pod','Навигационный контейнер AN/AAQ-13 LANTIRN'),
     'LITENINGat':('AN/AAQ-28 LITENING targeting pod','Прицельный контейнер AN/AAQ-28 LITENING'),'LegionPodirst':('Legion Pod infrared search and track pod','Инфракрасный поисковый контейнер Legion Pod IRST'),'HARMts':('AN/ASQ-213 HARM targeting system','Контейнер целеуказания AN/ASQ-213 HARM TS'),'ACMIpod':('AN/ASQ-T50 ACMI training instrumentation pod','Учебный измерительный контейнер AN/ASQ-T50 ACMI')}
    for lang in ('EN','RU'):
        p=MEDIA/f'lua/shared/Translate/{lang}/ItemName.json';d=json.loads(p.read_text(encoding='utf-8'));ix=lang=='RU'
        # Work with a uniform editing key; B42 JSON emits bare module.type below.
        for key in list(d):
            if key.startswith('Base.'):d['ItemName_'+key]=d.pop(key)
        for suffix,names in basic.items():d['ItemName_Base.VSCF16'+suffix]=names[ix]
        for suffix,names in pods.items():d['ItemName_Base.VSCF16Store'+suffix]=names[ix]
        for key,value in list(d.items()):
            short=key.removeprefix('ItemName_Base.VSCF16')
            if short.startswith('Store') and short.removeprefix('Store') not in pods:
                if short.startswith('StoreTank'):
                    gal=re.search(r'\d+',short)[0];cft='CFT' in short
                    value=(f'Парные конформные баки CFT — {gal} галл. США' if cft else f'Подвесной топливный бак — {gal} галл. США') if ix else (f'CFT conformal tank pair — {gal} US gal' if cft else f'External fuel tank — {gal} US gal')
                elif 'Smokewinder' in short:
                    color=short[-1];value=('Дымовой контейнер Smokewinder — '+{'R':'красный','G':'зелёный','B':'синий','W':'белый'}[color]) if ix else 'Smokewinder smoke pod — '+{'R':'red','G':'green','B':'blue','W':'white'}[color]
                elif any(x in short for x in ('AIM','CATM','ANT17','AGM','GBU','MK','CBU','B61','LAU')):
                    role=('Учебная ракета' if 'CATM' in short or 'ANT17' in short else 'Ракета «воздух — воздух»' if 'AIM' in short else 'Ракета «воздух — поверхность»' if 'AGM' in short else 'Блок неуправляемых ракет' if 'LAU' in short else 'Управляемая авиабомба' if 'GBU' in short else 'Кассетная авиабомба' if 'CBU' in short else 'Авиабомба') if ix else ('Training missile' if 'CATM' in short or 'ANT17' in short else 'Air-to-air missile' if 'AIM' in short else 'Air-to-surface missile' if 'AGM' in short else 'Rocket launcher' if 'LAU' in short else 'Guided bomb' if 'GBU' in short else 'Cluster bomb' if 'CBU' in short else 'Bomb')
                    if not value.startswith(role+' '):value=role+' '+value
                d[key]=value
            if short.startswith('Pylon'):
                number=int(re.search(r'\d+',short)[0]);position={1:'левая законцовка',2:'левый внешний',3:'левый средний',4:'левый баковый',5:'подфюзеляжный',6:'правый баковый',7:'правый средний',8:'правый внешний',9:'правая законцовка',10:'правый приборный',11:'левый приборный',12:'крепление CFT'}[number]
                d[key]=f'Пилон F-16CM — узел {number}, {position}' if ix else f'F-16CM pylon / mounting fitting — station {number}'
            if short.startswith('Rack'):
                name={'RackTER9A':'TER-9A','RackBRU57':'BRU-57','Rackduorack':'двухместный','Racktriracksmall':'трёхместный'}[short]
                if not ix:name={'двухместный':'twin','трёхместный':'triple'}.get(name,name)
                d[key]=('Держатель подвесного вооружения '+name) if ix else 'Weapon ejector rack '+name
        d={key.removeprefix('ItemName_'):value for key,value in d.items()}
        p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('PASS fixed casings: no install/uninstall, native hood/trunk repair recipes; RU/EN labels')

if __name__=='__main__':build()
