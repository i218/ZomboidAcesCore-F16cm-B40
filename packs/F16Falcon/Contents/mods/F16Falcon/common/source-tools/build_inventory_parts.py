"""Inventory/ground presentation from original runtime meshes, never vehicle replacements.

Original triangles are recentered and combined with a material atlas. Icons are
software renders of those same meshes. Internal fuel cell, radar and otherwise
invisible mount fittings use explicitly provisional service-object geometry.
"""
from pathlib import Path
import json, math, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from export_runtime import read, write_x
from convert_f16 import write_mesh

COMMON=Path(__file__).resolve().parents[1]; MEDIA=COMMON.parent/'42/media'
MODEL={}
for p in sorted((MEDIA/'scripts').glob('*.txt')):
    if p.name=='VSC_F16InventoryModels.txt': continue
    for m in re.finditer(r'\bmodel\s+(\w+)\s*\{([^{}]*)\}',p.read_text(encoding='utf-8')):
        fields=dict(re.findall(r'(mesh|texture|shader)\s*=\s*([^,\s]+)',m[2]))
        if 'mesh' in fields: MODEL[m[1]]=fields

def select(prefix):
    return [n for n in MODEL if n.startswith(prefix) and not n.endswith('Detached') and (MEDIA/f'models/{MODEL[n]["mesh"]}.txt').exists()]

def box(size,centre=(0,0,0)):
    v=[];n=[];u=[];f=[]
    for axis in range(3):
        for sign in (-1,1):
            ids=[];a=(axis+1)%3;b=(axis+2)%3
            for x,y in ((-1,-1),(1,-1),(1,1),(-1,1)):
                p=list(centre);p[axis]+=sign*size[axis]/2;p[a]+=x*size[a]/2;p[b]+=y*size[b]/2
                ids.append(len(v));v.append(tuple(p));q=[0,0,0];q[axis]=sign;n.append(tuple(q));u.append(((x+1)/2,(y+1)/2))
            if sign<0:ids.reverse()
            f.extend([(ids[0],ids[1],ids[2]),(ids[0],ids[2],ids[3])])
    return v,n,u,f

def provisional(kind):
    if kind=='radar':
        v,n,u,f=box((.65,.45,.55));count=32
        # Service representation of antenna face and electronics, not a claimed APG-68 CAD model.
        for i in range(count):
            a=i*math.tau/count;b=(i+1)*math.tau/count;k=len(v)
            v.extend([(0,0,.34),(.37*math.cos(a),.37*math.sin(a),.34),(.37*math.cos(b),.37*math.sin(b),.34)])
            n.extend([(0,0,1)]*3);u.extend([(.5,.5),(.5+.5*math.cos(a),.5+.5*math.sin(a)),(.5+.5*math.cos(b),.5+.5*math.sin(b))]);f.append((k,k+1,k+2))
        return v,n,u,f
    return box({'tank':(.7,.55,1.1),'mount':(.12,.12,.6),'casing':(.8,.08,1.3),'proxy':(.12,.12,.12)}[kind])

def material_mesh(names,kind=None):
    batches=[]
    if names:
        for name in names:
            spec=MODEL[name];v,n,u,f=read(spec['mesh'])
            if f:batches.append((v,n,u,f,spec.get('texture')))
    else:
        v,n,u,f=provisional(kind or 'mount');batches=[(v,n,u,f,None)]
    coords=np.array([p for v,n,u,f,t in batches for p in v]);centre=(coords.min(0)+coords.max(0))/2
    side=1 << (math.ceil(math.sqrt(len(batches)))-1).bit_length();tile=256;atlas=Image.new('RGBA',(side*tile,side*tile))
    vertices=[];normals=[];uvs=[];faces=[]
    for idx,(v,n,u,f,tex) in enumerate(batches):
        tx=(idx%side)*tile;ty=(idx//side)*tile
        im=Image.open(MEDIA/f'textures/{tex}.png').convert('RGBA') if tex else Image.new('RGBA',(16,16),(93,107,112,255))
        # Preserve repeated source UVs by tiling the material over this batch's entire domain.
        uv=np.array(u);lo=np.floor(uv.min(0));hi=np.maximum(lo+1,np.ceil(uv.max(0)));span=hi-lo
        yy,xx=np.mgrid[0:tile,0:tile];su=(lo[0]+xx/(tile-1)*span[0])%1;sv=(lo[1]+yy/(tile-1)*span[1])%1
        pix=np.array(im);sample=pix[np.minimum((sv*(im.height-1)).astype(int),im.height-1),np.minimum((su*(im.width-1)).astype(int),im.width-1)]
        atlas.paste(Image.fromarray(sample),(tx,ty));offset=len(vertices)
        vertices.extend(tuple(p-centre) for p in np.array(v));normals.extend(n)
        uvs.extend(((tx+1+(a-lo[0])/span[0]*(tile-3))/atlas.width,(ty+1+(b-lo[1])/span[1]*(tile-3))/atlas.height) for a,b in u)
        faces.extend(tuple(offset+j for j in face) for face in f)
    return vertices,normals,uvs,faces,atlas

def render(v,n,u,f,atlas):
    size=192;v=np.array(v);n=np.array(n);uv=np.array(u);tex=np.array(atlas)
    # Choose the long axis horizontally for weapons/tanks, retain upright seats/wheels.
    extent=np.ptp(v,axis=0);long=int(np.argmax(extent))
    if long==2: screen=np.array([[.82,0,.57],[-.24,.91,.35],[.52,.41,-.75]])
    else: screen=np.array([[.84,0,.54],[-.22,.91,.35],[.49,.41,-.77]])
    p=v@screen.T;scale=166/max(np.ptp(p[:,:2],axis=0));p[:,:2]=(p[:,:2]-(p[:,:2].max(0)+p[:,:2].min(0))/2)*scale
    p[:,0]+=size/2;p[:,1]=size/2-p[:,1];out=np.zeros((size,size,4),np.uint8);depth=np.full((size,size),-np.inf)
    light=np.array([-.35,.8,.48]);light/=np.linalg.norm(light)
    for face in f:
        ids=np.array(face);q=p[ids];x0,y0=np.maximum(0,np.floor(q[:,:2].min(0)).astype(int));x1,y1=np.minimum(size-1,np.ceil(q[:,:2].max(0)).astype(int))
        if x1<x0 or y1<y0:continue
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1];a,b,c=q
        den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-8:continue
        wa=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/den
        wb=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/den;wc=1-wa-wb
        z=wa*a[2]+wb*b[2]+wc*c[2];mask=(wa>=0)&(wb>=0)&(wc>=0)&(z>depth[y0:y1+1,x0:x1+1])
        t=wa[...,None]*uv[ids[0]]+wb[...,None]*uv[ids[1]]+wc[...,None]*uv[ids[2]]
        color=tex[np.clip((t[...,1]*(atlas.height-1)).astype(int),0,atlas.height-1),np.clip((t[...,0]*(atlas.width-1)).astype(int),0,atlas.width-1)].copy()
        shade=.48+.52*abs(float(np.mean(n[ids],axis=0)@light));color[:,:,:3]=(color[:,:,:3]*shade).astype(np.uint8)
        # A lightly tinted glass surface remains visible against inventory backgrounds.
        mask &= color[:,:,3]>5;color[:,:,3]=np.maximum(color[:,:,3],100)
        out[y0:y1+1,x0:x1+1][mask]=color[mask];depth[y0:y1+1,x0:x1+1][mask]=z[mask]
    return Image.fromarray(out).resize((64,64),Image.Resampling.LANCZOS)

def names_for_items():
    d=json.loads((COMMON/'block40-stores.json').read_text(encoding='utf-8'));mapping={}
    for e in d['catalogue']:
        for comp in e['components']:mapping.setdefault(comp['item'],[m['model'] for m in comp['models']])
        if e.get('rack'):mapping.setdefault(e['rack'],[m['model'] for m in e['rackModels']])
    for number,p in d['pylons'].items():mapping['VSCF16Pylon'+number]=[m['model'] for m in p['models']]
    for gal in (300,370,600):mapping['VSCF16DIYTank'+str(gal)]=mapping['VSCF16StoreTank'+str(gal)]
    for suffix in ('','Chute'):mapping['VSCF16PassengerPod'+suffix]=mapping['VSCF16StoreTank370']
    # Their upstream non-fired XML explicitly hides B61-7_Dragchute / MK-82AIR_Chute.
    # Material chunks 00/01 and 00 respectively contain those deployed-only surfaces.
    mapping['VSCF16StoreB617']=[n for n in mapping['VSCF16StoreB617'] if n.endswith(('_02','_03'))]
    mapping['VSCF16StoreMK82AIR']=[n for n in mapping['VSCF16StoreMK82AIR'] if not n.endswith('_00')]
    mapping.update(VSCF16Canopy=select('VSC_F16MotionCanopy_')+['VSC_F16MotionCanopyGlass'],VSCF16Radome=select('VSC_F16Airframe_BodyRadome')+select('VSC_F16Airframe_Detail05Radome')+select('VSC_F16Airframe_Detail06Radome'),
        VSCF16NoseWheel=select('VSC_F16MotionNoseWheel_'),VSCF16MainWheel=select('VSC_F16MotionMainWheelL_'),
        VSCF16NoseStrut=select('VSC_F16MotionNoseStrut_')+select('VSC_F16MotionNoseSupport'),VSCF16MainStrut=select('VSC_F16MotionMainStrutL'),
        VSCF16EjectionSeat=[n for n in MODEL if n.startswith('VSC_F16') and n.endswith('SeatAttached')])
    return mapping

def build():
    mapping=names_for_items();models=[];report={};icons=[]
    for path in (MEDIA/'scripts/VSC_F16Items.txt',MEDIA/'scripts/VSC_F16StoreItems.txt'):
        text=path.read_text(encoding='utf-8')
        def item(match):
            id,body=match[1],match[2]
            if id.endswith('Proxy'):return match[0] # Hidden native carriers never enter ordinary inventory.
            names=mapping.get(id,[]);kind='tank' if id=='VSCF16InternalTank' else 'radar' if id=='VSCF16Radar' else 'casing' if 'Casing' in id else 'mount'
            v,n,u,f,atlas=material_mesh(names,kind);name='VSC_F16Item'+id.removeprefix('VSCF16');icon='Item_'+id
            write_mesh(MEDIA/f'models/{name}.txt',name,[a+b+c for a,b,c in zip(v,n,u)],f);write_x(name,v,n,u,f)
            atlas.save(MEDIA/f'textures/{name}.png');image=render(v,n,u,f,atlas);image.save(MEDIA/f'textures/{icon}.png');icons.append((id,image))
            # Core.DoPushIsoStuff scales ordinary items by 1.5, vehicles by 1.
            # Keep the source's metre scale when this mounted mesh is on the floor.
            models.append(f' model {name} {{ mesh = {name}, texture = {name}, static = true, scale = 0.666666667, }}')
            body=re.sub(r'\bIcon\s*=\s*[^,]+,',f'Icon = {id},',body);body=re.sub(r'\bWorldStaticModel\s*=\s*[^,]+,','',body)
            body+=f' WorldStaticModel = {name}, '
            report[id]={'model':name,'sources':names,'provisional':not bool(names),'triangles':len(f),'sizeMetres':np.ptp(np.array(v),axis=0).tolist()}
            return f'item {id} {{{body}}}'
        text=re.sub(r'item\s+(\w+)\s*\{([^{}]*)\}',item,text)
        path.write_text('\n'.join(line.rstrip() for line in text.splitlines())+'\n',encoding='utf-8',newline='\n')
    (MEDIA/'scripts/VSC_F16InventoryModels.txt').write_text('module Base {\n'+'\n'.join(models)+'\n}\n',encoding='utf-8',newline='\n')
    (COMMON/'block40-inventory.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    sheet=Image.new('RGB',(720,math.ceil(len(icons)/6)*106),(28,33,40));draw=ImageDraw.Draw(sheet)
    for i,(id,im) in enumerate(icons):
        x=(i%6)*120;y=(i//6)*106;sheet.paste(im,(x+28,y+4),im);draw.text((x+3,y+74),id.removeprefix('VSCF16')[:19],fill='white')
    (COMMON/'artwork').mkdir(exist_ok=True);sheet.save(COMMON/'artwork/inventory-parts-preview.png')
    print('PASS inventory presentation:',len(report),'items; original mesh renders; provisional service models explicitly recorded')

if __name__=='__main__':build()
