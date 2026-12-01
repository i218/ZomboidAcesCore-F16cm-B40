"""Static MFD pages on the two original canvas quads; no invented live sensor data."""
import json,re
from PIL import Image,ImageDraw,ImageFont
from export_runtime import COMMON,MEDIA,read,write_x
from convert_f16 import write_mesh

def build():
 report=json.loads((COMMON/'block40-import.json').read_text());parts={p['name']:p for p in report['parts']}
 v,n,uv,faces=read('VSC_F16Block40');models=['module Base {'];carriers=[]
 font=ImageFont.load_default(size=24)
 for side,root in [('L','MFD1'),('R','MFD2')]:
  p=parts[f'Instruments/{root}/MFDimage{1 if side=="L" else 2}'];selected=faces[p['firstTriangle']:p['firstTriangle']+p['triangleCount']]
  ids=sorted({i for f in selected for i in f});lookup={i:j for j,i in enumerate(ids)}
  low=[min(uv[i][k] for i in ids) for k in (0,1)];high=[max(uv[i][k] for i in ids) for k in (0,1)]
  coords=[tuple((uv[i][k]-low[k])/(high[k]-low[k]) for k in (0,1)) for i in ids]
  name='VSC_F16StaticMFD'+side;tri=[tuple(lookup[i] for i in f) for f in selected]
  write_mesh(MEDIA/f'models/{name}.txt',name,[v[i]+n[i]+u for i,u in zip(ids,coords)],tri)
  write_x(name,[v[i] for i in ids],[n[i] for i in ids],coords,tri)
  for mode in ('Off','Day','Night'):
   image=Image.new('RGBA',(512,512),(1,4,2,255));draw=ImageDraw.Draw(image)
   if mode!='Off':
    green=(99,225,120,255) if mode=='Day' else (65,160,85,255)
    draw.rectangle((30,30,482,482),outline=green,width=2)
    draw.text((55,47),'FCR' if side=='L' else 'SMS',font=font,fill=green)
    draw.text((55,445),'STBY',font=font,fill=green)
    if side=='L':
     for radius in (90,170,240):draw.arc((256-radius,345-radius,256+radius,345+radius),200,340,fill=green,width=2)
     draw.line((256,115,256,350),fill=green,width=2)
     draw.text((179,370),'NO TRACK',font=font,fill=green)
    else:
     draw.line((256,130,256,345),fill=green,width=3);draw.line((130,260,382,260),fill=green,width=3)
     for x in (145,200,312,367):draw.rectangle((x-8,250,x+8,308),outline=green,width=2)
     draw.text((165,370),'STORES',font=font,fill=green)
   image.save(MEDIA/f'textures/Vehicles/{name}{mode}.png')
   shader='vsc_surface' if mode=='Off' else 'vsc_instruments_paged'
   models.append(f' model {name}{mode} {{ mesh = {name}, texture = Vehicles/{name}{mode}, shader = {shader}, static = true, invertX = true, scale = 1.0, }}')
 for mode in ('Off','Day','Night'):
  carriers.append('        part VSCDisplay'+mode+' { category = nodisplay, '+' '.join(f'model screen{side} {{ file = VSC_F16StaticMFD{side}{mode}, scale = 1.0, }}' for side in ('L','R'))+' lua { create = F16.Instruments.init, init = F16.Instruments.init, } }')
 models.append('}');(MEDIA/'scripts/VSC_F16StaticDisplays.txt').write_text('\n'.join(models)+'\n',encoding='utf8',newline='\n')
 path=MEDIA/'scripts/VSC_F16Block40.txt';text=path.read_text();start='        /* BEGIN STATIC DISPLAYS */';end='        /* END STATIC DISPLAYS */'
 text=re.sub(re.escape(start)+'.*?'+re.escape(end)+r'\n?','',text,flags=re.S)
 text=text.replace('        passenger FrontLeft',start+'\n'+'\n'.join(carriers)+'\n'+end+'\n        passenger FrontLeft')
 path.write_text(text,encoding='utf8',newline='\n')
 print('BUILT static MFD standby pages on 4 original source triangles; mutually exclusive off/day/night states')

if __name__=='__main__':build()
