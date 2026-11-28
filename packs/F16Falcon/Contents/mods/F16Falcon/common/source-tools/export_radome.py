"""Split existing triangles at the source nose joint, without clipping or UV changes."""
from pathlib import Path
import json,re
from export_runtime import read,write_x
from convert_f16 import write_mesh
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
def build():
 info=json.loads((COMMON/'block40-textures.json').read_text(encoding='utf-8'));chunks=[m for m in info['meshes'] if m['source']=='VSC_F16Airframe'];models=[];nose=[];report=[]
 script=MEDIA/'scripts/VSC_F16Block40.txt';text=script.read_text(encoding='utf-8')
 for c in chunks:
  name=c['model'];v,n,u,f=read(name);front=[i for i,face in enumerate(f) if sum(v[j][2] for j in face)/3>6.1]
  if not front:continue
  for suffix,indices in [('Fixed',[i for i in range(len(f)) if i not in set(front)]),('Radome',front)]:
   vs=[];faces=[];mapping={}
   for i in indices:
    row=[]
    for j in f[i]:
     if j not in mapping:mapping[j]=len(vs);vs.append(v[j]+n[j]+u[j])
     row.append(mapping[j])
    faces.append(tuple(row))
   mn=name+suffix;write_mesh(MEDIA/f'models/{mn}.txt',mn,vs,faces);write_x(mn,[v[:3] for v in vs],[v[3:6] for v in vs],[v[6:] for v in vs],faces)
   models.append(' model %s { mesh = %s, texture = Vehicles/%s, shader = vsc_surface, static = true, invertX = true, scale = 1.0, }'%(mn,mn,c['texture']))
   if suffix=='Fixed':text=re.sub(r'(file = )'+re.escape(name)+r'(?:Fixed)?([,\s])',r'\g<1>'+mn+r'\2',text)
   else:nose.append(mn)
  report.append({'source':name,'originalTriangles':len(f),'fixedTriangles':len(f)-len(front),'radomeTriangles':len(front)})
 # Preserve root vehicle-material shader and texture pipeline for temporal motion.
 models=[s.replace('shader = vsc_surface','shader = vsc_aircraft') if 'VSC_F16Airframe_BodyFixed ' in s else s for s in models]
 (MEDIA/'scripts/VSC_F16RadomeModels.txt').write_text('module Base {\n'+'\n'.join(models)+'\n}\n',encoding='utf-8')
 (COMMON/'block40-radome.json').write_text(json.dumps({'splitCentroidZ':6.1,'chunks':report,'radomeModels':nose,'policy':'partition original triangles only; original reference/runtime inputs retained'},indent=2)+'\n',encoding='utf-8')
 script.write_text(text,encoding='utf-8');print('Radome triangles',sum(c['radomeTriangles'] for c in report))
if __name__=='__main__':build()
