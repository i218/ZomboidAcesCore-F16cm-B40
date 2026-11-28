"""Procedural service representations; dimensions follow the existing wheel inventory bounds."""
from pathlib import Path
import json,math
from PIL import Image
from export_runtime import write_x
from convert_f16 import write_mesh
from build_inventory_parts import render
COMMON=Path(__file__).resolve().parents[1];MEDIA=COMMON.parent/'42/media'

def torus(radius,width,rubber):
    vertices=[];normals=[];uv=[];faces=[];segments=32;sides=12
    major=radius*(.75 if rubber else .94);minor=radius*(.25 if rubber else .06)
    for i in range(segments+1):
        a=i/segments*math.tau
        for j in range(sides+1):
            b=j/sides*math.tau;r=major+minor*math.cos(b)
            vertices.append((width/2*math.sin(b),r*math.cos(a),r*math.sin(a)))
            n=(math.sin(b)/(width/2),math.cos(b)*math.cos(a)/minor,math.cos(b)*math.sin(a)/minor)
            length=math.sqrt(sum(x*x for x in n));normals.append(tuple(x/length for x in n));uv.append((i/segments,j/sides))
    for i in range(segments):
        for j in range(sides):
            k=i*(sides+1)+j;faces.extend([(k,k+sides+2,k+1),(k,k+sides+1,k+sides+2)])
    return vertices,normals,uv,faces

def rim(radius,width):
    v,n,u,f=torus(radius,width,False)
    # A closed service hub, with a shallow centre and contrasting bolt ring in its atlas.
    for sign in (-1,1):
        for i in range(32):
            a=i/32*math.tau;b=(i+1)/32*math.tau;k=len(v)
            v.extend([(sign*width*.3,0,0),(sign*width/2,radius*.92*math.cos(a),radius*.92*math.sin(a)),(sign*width/2,radius*.92*math.cos(b),radius*.92*math.sin(b))])
            n.extend([(sign,0,0)]*3);u.extend([(.5,.5),(.5+.46*math.cos(a),.5+.46*math.sin(a)),(.5+.46*math.cos(b),.5+.46*math.sin(b))]);f.append((k,k+1,k+2) if sign>0 else (k,k+2,k+1))
    return v,n,u,f

def build():
    inventory=json.loads((COMMON/'block40-inventory.json').read_text());models=[];report={}
    for leg in ('Nose','Main'):
        width,height,depth=inventory['VSCF16'+leg+'Wheel']['sizeMetres'];radius=max(height,depth)/2
        for kind in ('Tyre','Rim'):
            rubber=kind=='Tyre';v,n,u,f=torus(radius,width,rubber) if rubber else rim(radius*.55,width*.8)
            for a,b,c in f:
                ab=tuple(v[b][i]-v[a][i]for i in range(3));ac=tuple(v[c][i]-v[a][i]for i in range(3))
                cross=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0])
                assert sum(cross[i]*(n[a][i]+n[b][i]+n[c][i])for i in range(3))>=-1e-10,'Inward-facing service model triangle'
            atlas=Image.new('RGBA',(64,64),(34,36,38,255) if rubber else (158,164,169,255))
            pix=atlas.load()
            for y in range(64):
                for x in range(64):
                    if rubber and x%8<2:pix[x,y]=(23,25,27,255)
                    if not rubber:
                        dx,dy=(x-31.5)/64,(y-31.5)/64;r=math.hypot(dx,dy);angle=math.atan2(dy,dx)
                        if r<.10 or .28<r<.36 and abs(math.sin(4*angle))<.25:pix[x,y]=(62,65,69,255)
            item='VSCF16'+leg+kind;name='VSC_F16Item'+leg+kind
            write_mesh(MEDIA/f'models/{name}.txt',name,[a+b+c for a,b,c in zip(v,n,u)],f);write_x(name,v,n,u,f)
            p=MEDIA/f'models/{name}.txt';p.write_text(p.read_text().replace('# Adapted from FlightGear F-16; GPL-2.0-or-later','# Procedural aircraft maintenance item; GPL-2.0-or-later'),encoding='utf-8',newline='\n')
            atlas.save(MEDIA/f'textures/{name}.png');render(v,n,u,f,atlas).save(MEDIA/f'textures/Item_{item}.png')
            models.append(f' model {name} {{ mesh = {name}, texture = {name}, static = true, scale = 1.0, }}')
            report[item]={'proceduralServiceModel':True,'outerRadiusMetres':radius if rubber else radius*.55,'widthMetres':width if rubber else width*.8,'triangles':len(f)}
    (MEDIA/'scripts/VSC_F16TyreModels.txt').write_text('module Base {\n'+'\n'.join(models)+'\n}\n',encoding='utf-8',newline='\n')
    (COMMON/'block40-tyre-service.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('Built four tyre/rim inventory models and icons; original vehicle meshes unchanged')
if __name__=='__main__':build()
