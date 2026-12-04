"""Native first-person HUD on the original HUDImage2 plane, without Java or a screen overlay."""
from pathlib import Path
import sys,json,math,re,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from convert_f16 import collect,to_pz,write_mesh
from cockpit_static import transform
from export_runtime import write_x
from export_motion import lua_value
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'
FONT=ImageFont.truetype('consola.ttf',112)
ATLAS_W,ATLAS_H,TILE=2048,1024,256
class ScaledDraw:
 def __init__(self,image,aspect=1):self.image=image;self.draw=ImageDraw.Draw(image);self.aspect=aspect
 def line(self,xy,fill,width=1):
  points=xy if isinstance(xy[0],tuple)else list(zip(xy[::2],xy[1::2]))
  self.draw.line([(x*4,y*4)for x,y in points],fill=fill,width=max(1,round(width*4)))
 def text(self,xy,value,font,**kw):
  font=ImageFont.truetype(font.path,font.size*4);anchor=kw.get('anchor','la')
  box=font.getbbox(value,anchor=anchor,stroke_width=kw.get('stroke_width',0));pad=4
  image=Image.new('RGBA',(box[2]-box[0]+pad*2,box[3]-box[1]+pad*2))
  ImageDraw.Draw(image).text((pad-box[0],pad-box[1]),value,font=font,**kw)
  image=image.resize((max(1,round(image.width/self.aspect)),image.height),Image.Resampling.LANCZOS)
  self.image.alpha_composite(image,(round(xy[0]*4+(box[0]-pad)/self.aspect),round(xy[1]*4+box[1]-pad)))
 def ellipse(self,box,outline,width):
  cx=(box[0]+box[2])*2;cy=(box[1]+box[3])*2;rx=(box[2]-box[0])*2/self.aspect;ry=(box[3]-box[1])*2
  self.draw.ellipse((cx-rx,cy-ry,cx+rx,cy+ry),outline=outline,width=width*4)
def build():
 loc,rot=transform({'x-m':.013,'z-m':.010})
 source=next(o for o in collect(COMMON/'source-flightgear/Models/Cockpit/f16_war_hud.ac',set(),parentloc=loc,parentrot=rot)if o['name']=='HUDImage2')
 points=np.array([to_pz(v)for v in source['vertices']]);centre=points.mean(axis=0)
 # The pilot looks along native +Z: screen-right is native -X. Reflect the
 # complete layout, including digit order, rather than individual glyph UVs.
 right=np.array([-1.,0.,0.]);up=np.array([0.,points[:,1].max()-points[:,1].min(),points[points[:,1].argmax(),2]-points[points[:,1].argmin(),2]])
 up/=np.linalg.norm(up);normal=np.cross(-right,up);centre-=normal*.001
 width=.110;height=.125;gain=.085
 profile={'centre':dict(zip('xyz',map(float,centre))),'right':dict(zip('xyz',map(float,right))),'up':dict(zip('xyz',map(float,up))),'normal':dict(zip('xyz',map(float,normal))),
          'width':width,'ladderHeight':.079,'metresPerRadian':gain,'groups':[]}
 atlas=Image.new('RGBA',(ATLAS_W,ATLAS_H));tiles={};models=[];parts=[];counter=0;preview=Image.new('RGBA',(880,1000),(6,12,11,255))
 def tile(key,paint,aspect):
  if key in tiles:return tiles[key]
  index=len(tiles);assert index<32;x=(index%8)*TILE;y=(index//8)*TILE
  image=Image.new('RGBA',(512,512));paint(ScaledDraw(image,aspect));atlas.paste(image.resize((TILE,TILE),Image.Resampling.LANCZOS),(x,y));tiles[key]=(x,y,TILE,TILE);return tiles[key]
 def mesh(name,x,y,w,h,key,paint):
  box=tile(key,paint,w/h);xx,yy,ww,hh=box
  # Native meshes use PNG top-origin UVs, like the rest of the cockpit.
  uv=[(xx/ATLAS_W,(yy+hh)/ATLAS_H),((xx+ww)/ATLAS_W,(yy+hh)/ATLAS_H),((xx+ww)/ATLAS_W,yy/ATLAS_H),(xx/ATLAS_W,yy/ATLAS_H)]
  vertices=[tuple(centre+right*(x+u*w/2)+up*(y+v*h/2))for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  normals=[tuple(-normal)]*4;faces=[(0,1,2),(0,2,3)]
  write_mesh(MEDIA/f'models/{name}.txt',name,[v+n+t for v,n,t in zip(vertices,normals,uv)],faces);write_x(name,vertices,normals,uv,faces)
  for mode in ('Day','Night'):models.append(f' model {name}{mode} {{ mesh = {name}, texture = Vehicles/VSC_F16HUD{mode}, shader = vsc_instruments, static = true, invertX = true, scale = 1, }}')
  return name
 def add(desc,variants):
  nonlocal counter
  counter+=1;part='VSCHUD'+str(counter);desc['part']=part;profile['groups'].append(desc)
  lines=[f'        part {part} {{ category = nodisplay,']
  for key,model in variants:
   for mode in ('Day','Night'):lines.append(f'            model {key}{mode} {{ file = {model}{mode}, scale = 1, }}')
  lines.append('            lua { create = VSC.CockpitHUD.init, init = VSC.CockpitHUD.init, } }');parts.append('\n'.join(lines))
 colour=(70,255,105,230)
 def text(draw,value):draw.text((64,64),value,font=FONT,anchor='mm',fill=colour,stroke_width=0)
 # Explicit fixed-width numerals avoid relying on the game's Unicode/font renderer.
 for field,count,x,y in [('speed',4,-.039,.004),('altitude',6,.032,.004),('heading',3,0,.049),('alpha',2,-.040,-.043)]:
  for digit in range(1,count+1):
   variants=[];position=x+(digit-(count+1)/2)*.0042
   for frame in range(10):
    name=f'VSC_F16HUD{field}{digit}_{frame}';mesh(name,position,y,.0041,.008,'digit'+str(frame),lambda d,n=frame:text(d,str(n)));variants.append(('d'+str(frame),name))
   add({'field':field,'digit':digit},variants)
 # Static unit labels, airframe reference and bank arc, in one transparent sheet.
 def fixed(d):
  def at(x,y):return (64+x/width*128,64-y/height*128)
  font=ImageFont.truetype('consola.ttf',4)
  for value,x,y in [('KT',-.039,-.006),('FT',.032,-.006),('A',-.050,-.043),('HDG',0,.059)]:d.text(at(x,y),value,font=font,anchor='mm',fill=colour)
  for degree in [-60,-30,-20,-10,0,10,20,30,60]:
   a=math.radians(degree);d.line([at(math.sin(a)*r,math.cos(a)*r)for r in (.043,.047)],fill=colour,width=.25)
 name=mesh('VSC_F16HUDFixed',0,0,width,height,'fixed',fixed);add({'model':name},[('',name)])
 for angle in range(-80,81,10):
  def line(d,a=angle):
   if a>=0:d.line((32,64,53,64),fill=colour,width=2);d.line((75,64,96,64),fill=colour,width=2)
   else:
    for x in (32,45,75,88):d.line((x,64,x+7,64),fill=colour,width=2)
   d.text((14,64),str(abs(a)),font=FONT,anchor='mm',fill=colour);d.text((114,64),str(abs(a)),font=FONT,anchor='mm',fill=colour)
  name=mesh('VSC_F16HUDPitch'+str(angle).replace('-','N'),0,0,.050,.008,'pitch'+str(angle),line)
  add({'angle':angle,'model':name,'halfWidth':.025,'halfHeight':.004},[('',name)])
 def path(d):
  d.ellipse((44,44,84,84),outline=colour,width=3);d.line((8,64,44,64),fill=colour,width=3);d.line((84,64,120,64),fill=colour,width=3);d.line((64,10,64,44),fill=colour,width=3)
 name=mesh('VSC_F16HUDPath',0,0,.012,.010,'path',path);add({'path':True,'model':name},[('',name)])
 name=mesh('VSC_F16HUDBank',0,.039,.005,.005,'bank',lambda d:d.line((15,112,64,15,113,112),fill=colour,width=5));add({'bank':True,'model':name},[('',name)])
 for flag,x,y in [('negativeAltitude',.017,.004),('negativeAlpha',-.047,-.043)]:
  name=mesh('VSC_F16HUD'+flag,x,y,.003,.007,'minus',lambda d:text(d,'-'));add({'flag':flag,'model':name},[('',name)])
 def gun(d):
  d.line([(16,64),(32,64),(48,96),(64,64),(80,96),(96,64),(112,64)],fill=colour,width=3)
 name=mesh('VSC_F16HUDGun',0,0,.024,.012,'gun',gun);add({'waterline':True,'optional':True,'model':name},[('',name)])
 for mode,mult in [('Day',1),('Night',.45)]:
  a=np.array(atlas);a[:,:,3]=(a[:,:,3].astype(float)*mult).astype('uint8');Image.fromarray(a).save(MEDIA/f'textures/Vehicles/VSC_F16HUD{mode}.png')
 (MEDIA/'scripts/VSC_F16HUDModels.txt').write_text('module Base {\n'+'\n'.join(models)+'\n}\n',encoding='utf-8',newline='\n')
 p=MEDIA/'scripts/VSC_F16Block40.txt';s=p.read_text(encoding='utf-8');s=re.sub(r'        /\* BEGIN HUD \*/.*?        /\* END HUD \*/\n','',s,flags=re.S)
 s=s.replace('        template! = PassengerCommon,','        /* BEGIN HUD */\n'+'\n'.join(parts)+'\n        /* END HUD */\n        template! = PassengerCommon,',1);p.write_text(s,encoding='utf-8',newline='\n')
 profile['configurable']=True;profile['textures']=['VSC_F16HUDDay.png','VSC_F16HUDNight.png']
 (MEDIA/'lua/shared/F16/HUDDefinition.lua').write_text('require "VSC/CockpitHUD"\nrequire "VSC/AircraftSystems"\nF16=F16 or {};F16.HUDDefinition='+lua_value(dict(profile,pathScale=1.1))+'\nVSC.AircraftSystems.bind("Base.VSCF16Block40","hud",F16.HUDDefinition)\nreturn F16.HUDDefinition\n',encoding='utf-8',newline='\n')
 (COMMON/'block40-hud.json').write_text(json.dumps({'source':'Models/Cockpit/f16_war_hud.ac:HUDImage2','sourceSha256':hashlib.sha256((COMMON/'source-flightgear/Models/Cockpit/f16_war_hud.ac').read_bytes()).hexdigest(),'sourcePlaneVertices':points.tolist(),'surfaceOffsetMetres':.001,'profile':profile,'units':{'speed':'model equivalent airspeed, knots','altitude':'feet MSL','heading':'degrees'},'groups':len(parts),'models':len(models),'trueCollimation':False},indent=2)+'\n',encoding='utf-8')
 p=MEDIA/'lua/shared/F16/Block40.lua';s=p.read_text(encoding='utf-8')
 if 'require "F16/HUDDefinition"'not in s:s=s.replace('require "F16/MotionDefinition"','require "F16/MotionDefinition"\nrequire "F16/HUDDefinition"');p.write_text(s,encoding='utf-8',newline='\n')
 # Standalone expected symbology sample, independent of game/GPU rendering.
 def paste(key,x,y,w,h):
  tileImage=atlas.crop((tiles[key][0],tiles[key][1],tiles[key][0]+TILE,tiles[key][1]+TILE)).resize((round(w/width*880),round(h/height*1000)),Image.Resampling.LANCZOS)
  preview.alpha_composite(tileImage,(round((.5+x/width)*880-tileImage.width/2),round((.5-y/height)*1000-tileImage.height/2)))
 paste('fixed',0,0,width,height)
 paste('gun',0,0,.024,.012)
 for field,value,count,x,y in [('speed',' 320',4,-.039,.004),('altitude',' 12500',6,.032,.004),('heading','270',3,0,.049),('alpha',' 4',2,-.040,-.043)]:
  for i,n in enumerate(value):
   if n!=' ':paste('digit'+n,x+(i-(count-1)/2)*.0042,y,.0041,.008)
 for angle in (-20,-10,0,10,20):paste('pitch'+str(angle),0,math.radians(angle-4)*gain,.050,.008)
 paste('path',0,-math.radians(4)*gain,.012,.010);paste('bank',0,.039,.005,.005)
 out=COMMON.parents[5]/'build/hud-preview.png';out.parent.mkdir(parents=True,exist_ok=True);preview.save(out)
 print('Built HUD:',len(parts),'carrier parts;',len(models),'models; preview',out)
if __name__=='__main__':build()
