"""Own game carrier definitions and procedural ejection-pin animation meshes.
Missiles reuse the aircraft pack's existing FlightGear-derived item geometry.
"""
from pathlib import Path
import math
from PIL import Image
from convert_f16 import write_mesh
from export_runtime import write_x
MEDIA=Path(__file__).resolve().parents[2]/'42/media'
def build():
 lines=['module Base {']
 for kind in ['AIM9L','AIM9M','AIM9X']:
  lines += [f'model VSC_F16Flying{kind} {{ mesh = VSC_F16ItemStore{kind}, texture = VSC_F16ItemStore{kind}, shader = vsc_detached, static = true, scale = 1, }}',f'vehicle VSCF16{kind} {{',
   ' mechanicType = 3, mass = 1, engineForce = 0, engineQuality = 0, engineLoudness = 0, maxSpeed = 0, seats = 0,',
   ' model { file = VSC_DetachedRoot, scale = 1, }',
   ' skin { texture = Vehicles/VSC_DetachedInvisible, textureShadow = Vehicles/VSC_DetachedInvisible, }',
   ' textureMask = Vehicles/VSC_DetachedInvisible, textureRust = Vehicles/VSC_DetachedInvisible, textureLights = Vehicles/VSC_DetachedInvisible,',
   ' textureDamage1Overlay = Vehicles/VSC_DetachedInvisible, textureDamage1Shell = Vehicles/VSC_DetachedInvisible, textureDamage2Overlay = Vehicles/VSC_DetachedInvisible, textureDamage2Shell = Vehicles/VSC_DetachedInvisible,',
   ' extents = 0.5 0.5 3, shadowExtents = 0 0, physicsChassisShape = 0.01 0.01 0.01, useChassisPhysicsCollision = false,',
   ' physics box { offset = 0 0 0, extents = 0.01 0.01 0.01, rotate = 0 0 0, }',
   ' part Engine { category = nodisplay, lua { checkEngine = VSC.DetachedAdapter.noEngine, } }',
   ' part VSCMissile { category = nodisplay, lua { create = VSC.MissileBodies.init, init = VSC.MissileBodies.init, }',
   f'  model body {{ file = VSC_F16Flying{kind}, }}',
   '  model motor { file = VSC_IRFlare0, offset = 0 0 -1.45, scale = 0.35, }',
   ' }','}']
 (MEDIA/'scripts/VSC_F16Missiles.txt').write_bytes(('\n'.join(lines)+'\n}\n').encode())
 image=Image.new('RGBA',(4,4),(245,200,35,255))
 for y in [2,3]:
  for x in range(4):image.putpixel((x,y),(200,35,25,255))
 image.save(MEDIA/'textures/VSC_EjectionSafety.png')
 models=['module Base {']
 for pose,dx,dy in [('Safe',0,0),('Pull',.06,.025),('Clear',.14,.045)]:
  verts=[];faces=[]
  def quad(points,uv):
   k=len(verts)
   for j,(x,y,z)in enumerate(points):verts.append((x+dx,y+dy,z,0,0,1,uv[0]+(.10 if j in (1,2)else -.10),uv[1]))
   faces.extend([(k,k+1,k+2),(k,k+2,k+3),(k+2,k+1,k),(k+3,k+2,k)])
  for i in range(24):
   a=i*math.tau/24;b=(i+1)*math.tau/24
   quad([(r*math.cos(t),r*math.sin(t),0)for r,t in [(.026,a),(.026,b),(.019,b),(.019,a)]],(.25,.25))
  quad([(.020,-.003,0),(.08,-.003,0),(.08,.003,0),(.020,.003,0)],(.25,.25))
  quad([(-.009,-.021,.001),(.009,-.021,.001),(.009,-.10,.001),(-.009,-.10,.001)],(.25,.75))
  name='VSC_F16EjectionPin'+pose
  write_mesh(MEDIA/f'models/{name}.txt',name,verts,faces)
  text=(MEDIA/f'models/{name}.txt').read_text().replace('# Adapted from FlightGear F-16; GPL-2.0-or-later','# Original procedural safety-pin geometry; GPL-2.0-or-later');(MEDIA/f'models/{name}.txt').write_bytes(text.encode())
  write_x(name,[v[:3]for v in verts],[v[3:6]for v in verts],[v[6:8]for v in verts],faces)
  models.append(f'model {name} {{ mesh = {name}, texture = VSC_EjectionSafety, shader = vsc_detached, static = true, scale = 1, }}')
 (MEDIA/'scripts/VSC_F16EjectionPinModels.txt').write_bytes(('\n'.join(models)+'\n}\n').encode())
if __name__=='__main__':build()
