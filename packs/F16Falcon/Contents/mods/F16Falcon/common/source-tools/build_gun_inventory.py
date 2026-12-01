"""Provisional service models: not a claim of original M61 CAD geometry.
No installed-airframe mesh/UV/material is modified.
"""
import math
from build_inventory_parts import MEDIA, box, render, write_mesh, write_x
from PIL import Image, ImageDraw

def cylinder(radius,length,centre=(0,0,0),steps=16):
    v=[];n=[];u=[];f=[]
    for i in range(steps):
        a=i*math.tau/steps;b=(i+1)*math.tau/steps
        k=len(v)
        for ang,z in ((a,-length/2),(b,-length/2),(b,length/2),(a,length/2)):
            v.append((centre[0]+radius*math.cos(ang),centre[1]+radius*math.sin(ang),centre[2]+z))
            n.append((math.cos(ang),math.sin(ang),0));u.append((ang/math.tau,z/length+.5))
        f.extend(((k,k+1,k+2),(k,k+2,k+3)))
        for z,sign in ((-length/2,-1),(length/2,1)):
            k=len(v);v.extend(((centre[0],centre[1],centre[2]+z),
                (centre[0]+radius*math.cos(a),centre[1]+radius*math.sin(a),centre[2]+z),
                (centre[0]+radius*math.cos(b),centre[1]+radius*math.sin(b),centre[2]+z)))
            n.extend(((0,0,sign),)*3);u.extend(((.5,.5),(.5+.5*math.cos(a),.5+.5*math.sin(a)),(.5+.5*math.cos(b),.5+.5*math.sin(b))));f.append((k,k+1,k+2) if sign>0 else (k,k+2,k+1))
    return v,n,u,f

def combine(parts):
    v=[];n=[];u=[];f=[]
    for vv,nn,uu,ff in parts:
        base=len(v);v.extend(vv);n.extend(nn);u.extend(uu);f.extend(tuple(base+i for i in face) for face in ff)
    return v,n,u,f

def build():
    barrels=[cylinder(.018,.95,(.075*math.cos(i*math.tau/6),.075*math.sin(i*math.tau/6),.25)) for i in range(6)]
    gun=combine([box((.32,.28,.42),(0,0,-.4)),cylinder(.13,.14,(0,0,.63))]+barrels)
    rounds=[cylinder(.011,.168,((i-5.5)*.031,0,0)) for i in range(12)]
    models={
        'VSCF16M61A1':('M61A1',gun,(70,78,85,255)),
        'VSC20x102':('20x102',cylinder(.011,.168),(181,139,65,255)),
        'VSC20Belt':('20Belt',combine(rounds+[box((.37,.014,.055),(0,0,-.015))]),(150,125,65,255)),
        'VSC20Box':('20Box',box((.22,.14,.19)),(93,108,67,255)),
        'VSC20Carton':('20Carton',box((.52,.32,.40)),(130,105,69,255)),
    }
    scripts=[]
    for item,(suffix,(v,n,u,f),color) in models.items():
        name='VSC_F16Item'+suffix;atlas=Image.new('RGBA',(64,64),color)
        if suffix in ('20Box','20Carton'):
            draw=ImageDraw.Draw(atlas);draw.rectangle((0,20,63,40),fill=(194,176,110,255));draw.text((3,25),'20x102',fill=(30,35,25,255))
        atlas.save(MEDIA/f'textures/{name}.png')
        write_mesh(MEDIA/f'models/{name}.txt',name,[a+b+c for a,b,c in zip(v,n,u)],f)
        write_x(name,v,n,u,f);render(v,n,u,f,atlas).save(MEDIA/f'textures/Item_{item}.png')
        scripts.append(f' model {name} {{ mesh = {name}, texture = {name}, static = true, scale = 1.0, }}')
    (MEDIA/'scripts/VSC_F16GunModels.txt').write_text('module Base {\n'+'\n'.join(scripts)+'\n}\n',encoding='utf-8')
    print('PASS five provisional gun/ammunition service meshes and icons; installed aircraft untouched')
if __name__=='__main__':build()
