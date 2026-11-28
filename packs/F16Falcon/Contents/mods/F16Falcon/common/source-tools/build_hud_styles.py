"""Register native brightness materials without rebaking HUD glyphs or changing camera settings."""
from pathlib import Path
import re
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
def build():
 text=(MEDIA/'scripts/VSC_F16HUDModels.txt').read_text();out=['module Base {']
 for m in re.finditer(r'model (\w+) \{([^{}]*)\}',text):
  for n in range(25,201,25):out.append(' model '+m[1]+'_L'+str(n)+' {'+re.sub(r'shader = [^,]+', 'shader = vsc_hud_'+str(n),m[2])+'}')
 out.append('}');(MEDIA/'scripts/VSC_F16HUDStyleModels.txt').write_text('\n'.join(out)+'\n',encoding='utf-8',newline='\n')
 print('Registered native HUD brightness levels, existing glyph geometry retained')
if __name__=='__main__':build()
