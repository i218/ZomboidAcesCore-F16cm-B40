"""Measure mounted Smokewinder outlets; generic behaviour lives in Core."""
from pathlib import Path
from export_runtime import read
from export_motion import lua_value
MEDIA=Path(__file__).resolve().parents[2]/'42/media'
def build():
 config=dict(statePart='SeatFrontLeft',seconds=300,minimumKmh=36,types={},stations=[])
 for name,rgb in [('R',(1,.15,.12)),('G',(.15,.85,.25)),('B',(.18,.4,1)),('W',(.95,.95,.95))]:
  config['types']['Base.VSCF16StoreSmokewinder'+name]={'colour':dict(zip('rgb',rgb))}
 for station in [1,9]:
  vertices=read(f'VSC_F16StoreStation{station}SmokewinderWPart1_00')[0]
  tail=min(p[2]for p in vertices);end=[p for p in vertices if p[2]<tail+.1]
  point=dict(x=sum(p[0]for p in end)/len(end),y=sum(p[1]for p in end)/len(end),z=tail-.04)
  config['stations'].append(dict(part=f'VSCF16Store{station}_1',pylon=f'VSCF16Pylon{station}',point=point))
 path=MEDIA/'lua/shared/F16/SmokeDefinition.lua'
 path.write_text('F16=F16 or {}\n-- Outlets measured from the mounted source meshes; cosmetic endurance is game-scaled.\nF16.SmokeDefinition='+lua_value(config)+'\n',encoding='utf-8',newline='\n')
if __name__=='__main__':build()
