"""Pack-owned material names; the optional Bridge has no aircraft-specific defaults."""
from pathlib import Path
import re
from export_motion import lua_value
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
def build():
 instruments=set();transparent=set()
 for path in (MEDIA/'scripts').glob('*.txt'):
  for m in re.finditer(r'\bmodel\s+\w+\s*\{([^{}]*)\}',path.read_text(encoding='utf-8')):
   t=re.search(r'\btexture\s*=\s*Vehicles/([^,\s]+)',m[1]);shader=re.search(r'\bshader\s*=\s*([^,\s]+)',m[1])
   if not t or not shader:continue
   if shader[1]in ('vsc_instruments','vsc_instruments_paged'):instruments.add(t[1]+'.png')
   if shader[1]in ('vsc_glass','vsc_canopy_wear'):transparent.add(t[1]+'.png')
 assert instruments and transparent
 (MEDIA/'lua/shared/F16/MaterialDefinition.lua').write_text('F16=F16 or {};F16.MaterialDefinition='+lua_value({'instruments':sorted(instruments),'transparent':sorted(transparent)})+'\nreturn F16.MaterialDefinition\n',encoding='utf-8',newline='\n')
 print('PASS registered pack material data:',len(instruments),'instrument textures and',len(transparent),'transparent textures')
if __name__=='__main__':build()
