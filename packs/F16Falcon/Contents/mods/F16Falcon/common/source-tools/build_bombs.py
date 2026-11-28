"""Wire existing conventional stores into generic Core bomb services.

No aircraft mesh/texture regeneration. Release origins are measured from each
actual mounted component, including the individual slots of multiple racks.
Blast/drag parameters are deliberately game-scaled, not weapon specifications.
"""
from pathlib import Path
import json
import re
from export_runtime import read

COMMON = Path(__file__).resolve().parents[1]
MEDIA = COMMON.parent / '42/media'
KINDS = ('MK82', 'MK82AIR', 'MK83', 'MK84', 'CBU105')


def centre(names):
    vertices = [point for name in names for point in read(name)[0]]
    return dict(zip(('x', 'y', 'z'),
                    (round((min(p[i] for p in vertices)+max(p[i] for p in vertices))/2, 6) for i in range(3))))


def build():
    catalogue = json.loads((COMMON/'block40-stores.json').read_text())['catalogue']
    stations = {}
    for entry in catalogue:
        if not any(component['item'] in {'VSCF16Store'+kind for kind in (*KINDS,'1xMK82')}
                   for component in entry['components']):
            continue
        for index, component in enumerate(entry['components'], 1):
            if component['item'] not in {'VSCF16Store'+kind for kind in (*KINDS,'1xMK82')}:continue
            key = f"VSCF16Store{entry['station']}_{index}"
            station = stations.setdefault(key, dict(part=key,
                side='left' if entry['station'] < 5 else 'right',
                pylon={4: 'VSCTankPylonL', 6: 'VSCTankPylonR'}.get(entry['station'], f"VSCF16Pylon{entry['station']}"), points={}))
            station['points']['Base.'+component['item']] = centre([m['model'] for m in component['models']])
    def lua(value):
        if isinstance(value, dict): return '{'+','.join('['+json.dumps(k)+']='+lua(v) for k,v in value.items())+'}'
        if isinstance(value, list): return '{'+','.join(map(lua,value))+'}'
        return json.dumps(value)
    types = {}
    for kind, radius, damage in [('MK82',8,100),('MK82AIR',8,100),('MK83',11,130),('MK84',14,170)]:
        types['Base.VSCF16Store'+kind] = dict(label=kind.replace('MK','Mk '), projectile='Base.VSCF16Bomb'+kind,
            radius=radius, damage=damage, drag=.015, ejectSpeed=1.5, armSeconds=.8, lifeSeconds=180)
    types['Base.VSCF16StoreMK82AIR'].update(retardSeconds=.7,retardDrag=.65,lifeSeconds=3600)
    types['Base.VSCF16StoreCBU105'] = dict(label='CBU-105',projectile='Base.VSCF16BombCBU105',
        radius=18,damage=0,drag=.015,ejectSpeed=1.5,armSeconds=.8,lifeSeconds=180,
        cluster=dict(height=30,radius=18,searchRadius=6,delay=1.2,damage=70,hitsPerTarget=4))
    types['Base.VSCF16Store1xMK82'] = dict(types['Base.VSCF16StoreMK82'],group='Base.VSCF16StoreMK82')
    definition = dict(cooldownMs=500,types=types,order=['Base.VSCF16Store'+kind for kind in KINDS],stations=list(stations.values()))
    code = "require 'VSC/Weapons/BombBodies'\nF16=F16 or {}\n-- Generated from measured mounted meshes; game-scaled effects.\nF16.BombDefinition="+lua(definition)+"\n"
    code += "for _,kind in ipairs({"+','.join(repr(k) for k in KINDS)+"})do VSC.BombBodies.register('Base.VSCF16Bomb'..kind)end\nreturn F16.BombDefinition\n"
    (MEDIA/'lua/shared/F16/BombDefinition.lua').write_bytes(code.encode())
    # Same verified zero-seat carrier layout as the existing missiles, without
    # any engine, driving, cockpit, motor flame, or detachable inventory cargo.
    template = (MEDIA/'scripts/VSC_F16Missiles.txt').read_text().split('model VSC_F16FlyingAIM9M')[0]
    template = template.removeprefix('module Base {\n')
    template = '\n'.join(line for line in template.splitlines() if 'model motor' not in line)
    template = template.replace('VSC_F16FlyingAIM9L','VSC_F16FlyingBombKIND').replace('VSCF16AIM9L','VSCF16BombKIND')
    template = template.replace('StoreAIM9L','StoreKIND').replace('VSCMissile','VSCBomb').replace('VSC.MissileBodies','VSC.BombBodies')
    carriers=[]
    for kind in KINDS:
        carrier=template.replace('KIND',kind)
        if kind=='MK82AIR':
            # The original catalogue retained the non-fired XML's hidden chute
            # as material batch 00. Reuse it intact, offset by the same body
            # centre used for the packed inventory model; never show on a rack.
            chute='VSC_F16StoreStation3MK82AIRPart1_00'
            original=(MEDIA/'scripts/VSC_F16StoreModels.txt').read_text()
            block=re.search(r'\bmodel\s+'+chute+r'\s*\{([^{}]+)',original)[1]
            texture=re.search(r'texture\s*=\s*([^,\s]+)',block)[1]
            body=next(s for s in stations.values()if s['part']=='VSCF16Store3_1')['points']['Base.VSCF16StoreMK82AIR']
            name='VSC_F16FlyingBombMK82AIRChute'
            carrier=f'model {name} {{ mesh = {chute}, texture = {texture}, shader = vsc_detached, static = true, scale = 1, }}\n'+carrier
            marker='  model body { file = VSC_F16FlyingBombMK82AIR, }'
            carrier=carrier.replace(marker,marker+f'\n  model retarder {{ file = {name}, offset = {-body["x"]} {-body["y"]} {-body["z"]}, }}')
        carriers.append(carrier)
    code = 'module Base {\n'+'\n'.join(carriers)+'\n}\n'
    (MEDIA/'scripts/VSC_F16Bombs.txt').write_bytes(code.encode())
    print('Bomb profiles: four conventional types, CBU-105 SFW, single-Mk82 alias,',len(stations),'measured release stations; existing inventory meshes reused')


if __name__ == '__main__':
    build()
