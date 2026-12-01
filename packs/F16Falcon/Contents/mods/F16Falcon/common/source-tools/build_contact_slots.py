"""Generate unspawned contact-script leases; runtime keeps canonical vehicle IDs."""
from pathlib import Path
root=Path(__file__).resolve().parents[2]
output=root/'42/media/scripts/VSC_F16ContactSlots.txt'
output.write_text('module Base\n{\n'+''.join(f'    vehicle VSCF16Contact_{i:03d} {{ extents = 1 1 1, seats = 0, }}\n' for i in range(1,129))+'}\n',encoding='utf-8',newline='\n')

import json
for lang in ('EN','RU'):
    path=root/f'42/media/lua/shared/Translate/{lang}/IG_UI.json'
    names=json.loads(path.read_text(encoding='utf-8'))
    for i in range(1,129):names[f'IGUI_VehicleNameVSCF16Contact_{i:03d}']=f'F-16 collision proxy {i:03d}' if lang=='EN' else f'Физическая опора F-16 {i:03d}'
    path.write_text(json.dumps(names,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
