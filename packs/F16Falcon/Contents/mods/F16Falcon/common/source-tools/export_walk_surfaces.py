"""Export upward original body/wing triangles; movable upper surfaces are NO STEP."""
import json,math
from pathlib import Path
from export_runtime import read
from export_motion import lua_value
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
def build():
 report=json.loads((COMMON/'block40-import.json').read_text());vv,_,_,ff=read('VSC_F16Block40')
 walk=[];noStep=[];counts={}
 for p in report['parts']:
  name=p['name'];fixed=name in ['RadarDomeTop','Poly.001','WingTips']
  moving=any(s in name for s in ['UpperFlap','UpperAileron','UpperLef','UpperHorizonTail','UpperSpeedbrake'])
  if not (fixed or moving):continue
  target=walk if fixed else noStep
  for face in ff[p['firstTriangle']:p['firstTriangle']+p['triangleCount']]:
   a,b,c=[vv[k] for k in face];ab=[b[i]-a[i] for i in range(3)];ac=[c[i]-a[i] for i in range(3)]
   ny=ab[2]*ac[0]-ab[0]*ac[2];length=math.sqrt(sum(t*t for t in (ab[1]*ac[2]-ab[2]*ac[1],ny,ab[0]*ac[1]-ab[1]*ac[0])))
   if length<1e-8 or ny/length<.5:continue
   if fixed and (max(a[1],b[1],c[1])<-.05 or min(a[2],b[2],c[2])< -4.65):continue
   target.extend(a+b+c);counts[name]=counts.get(name,0)+1
 assert walk and noStep
 (MEDIA/'lua/shared/F16/WalkSurfaces.lua').write_text('F16=F16 or {}\nF16.WalkSurfaces={triangles='+lua_value(walk)+',noStep='+lua_value(noStep)+'}\nreturn F16.WalkSurfaces\n',encoding='utf-8',newline='\n')
 (COMMON/'block40-walk-surfaces.json').write_text(json.dumps(dict(source='VSC_F16Block40',upwardNormalMinimum=.5,counts=counts,walkTriangles=len(walk)//9,noStepTriangles=len(noStep)//9),indent=2)+'\n',encoding='utf-8',newline='\n')
 print('Exported original walk mesh',len(walk)//9,'NO STEP',len(noStep)//9)
if __name__=='__main__':build()
