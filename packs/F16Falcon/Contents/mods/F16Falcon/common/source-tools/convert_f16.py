"""FlightGear AC3D -> static PZ mesh. GPL-2.0-or-later asset adaptation tool.
No FlightGear code executes in PZ. Source parts/pivots remain in the shipped manifest.
Requires Python 3 and Pillow. Run from any directory; all paths resolve beside this file.
"""
from pathlib import Path
import json, math, re, shlex, hashlib
import xml.etree.ElementTree as ET
from PIL import Image, ImageChops

COMMON = Path(__file__).resolve().parents[1]
SOURCE = COMMON / 'source-flightgear'
MEDIA = COMMON.parent / '42/media'
REVISION = 'ef4f192f06243cf4061c2be794511db0576ac2f9'

def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def unit(a):
    n=math.sqrt(dot(a,a))
    return tuple(x/n for x in a) if n>1e-12 else (0.,0.,0.)
def matrix(m,p): return tuple(sum(m[r*3+c]*p[c] for c in range(3)) for r in range(3))
IDENTITY=(1.,0.,0.,0.,1.,0.,0.,0.,1.)

def read_ac(path):
    lines=path.read_text(encoding='utf-8-sig').splitlines(); pos=1; materials=[]
    repair=globals().get('AC_ROOT_REPAIRS',{}).get(path.relative_to(SOURCE).as_posix())
    if repair:
        assert hashlib.sha256(path.read_bytes()).hexdigest()==repair['sha256']
        index=next(i for i,s in enumerate(lines) if s.startswith('kids '))
        assert lines[index]=='kids '+str(repair['declared'])
        lines[index]='kids '+str(repair['actual'])
    # This upstream right console declares one absent root child (28 instead of 27).
    # Repair only the verified source revision in memory; keep original bytes intact.
    if path.name=='panels_mlu_right-console.ac':
        assert hashlib.sha256(path.read_bytes()).hexdigest()=='1f13000ac0bc950695f59147ea32c8f3a9ba92e6a533b23904b179c83a491900'
        assert lines[6]=='kids 28';lines[6]='kids 27'
    while lines[pos].startswith('MATERIAL '):
        s=lines[pos]; materials.append({'rgb':tuple(map(float,re.search(r' rgb ([\d.eE+ -]+?) amb ',s)[1].split())), 'alpha':1-float(s.split(' trans ')[1])});pos+=1
    def obj():
        nonlocal pos
        assert lines[pos].startswith('OBJECT '), (path,pos,lines[pos])
        o={'type':lines[pos].split()[1],'name':'','loc':(0.,0.,0.),'rot':IDENTITY,'vertices':[],'faces':[],'texture':None,'texrep':(1.,1.),'texoff':(0.,0.),'crease':45.};pos+=1
        while pos<len(lines):
            tokens=shlex.split(lines[pos]);pos+=1
            if not tokens: continue
            key=tokens[0]
            if key in ('name','texture'): o[key]=tokens[1]
            elif key in ('loc','rot','texrep','texoff'): o[key]=tuple(map(float,tokens[1:]))
            elif key=='crease': o[key]=float(tokens[1])
            elif key=='data':
                # Exported AC3D data blocks are one line of exactly the stated byte length.
                assert len(lines[pos].encode())==int(tokens[1]),'unsupported multiline AC3D data'
                pos+=1
            elif key=='numvert':
                for _ in range(int(tokens[1])): o['vertices'].append(tuple(map(float,lines[pos].split())));pos+=1
            elif key=='numsurf':
                for _ in range(int(tokens[1])):
                    flag=int(lines[pos].split()[1],16);pos+=1;mat=0
                    if lines[pos].startswith('mat '): mat=int(lines[pos].split()[1]);pos+=1
                    assert lines[pos].startswith('refs ')
                    refs=[];n=int(lines[pos].split()[1]);pos+=1
                    for _ in range(n):
                        t=lines[pos].split();pos+=1
                        refs.append((int(t[0]),float(t[1]),float(t[2])))
                    if flag&15==0: o['faces'].append({'flag':flag,'mat':mat,'refs':refs})
            elif key=='kids':
                o['children']=[obj() for _ in range(int(tokens[1]))];return o
            elif key not in ('url','subdiv','hidden','locked','folded'):
                raise ValueError(f'Unsupported AC3D directive {key} in {path}')
        raise ValueError('AC3D object has no kids terminator')
    root=obj()
    assert pos==len(lines), 'trailing AC3D content'
    return root,materials

def triangulate(points):
    """Ear clipping preserves winding of concave polygons; reject broken polygons."""
    if len(points)<3: return []
    normal=tuple(sum((points[i][(j+1)%3]-points[(i+1)%len(points)][(j+1)%3])*(points[i][(j+2)%3]+points[(i+1)%len(points)][(j+2)%3]) for i in range(len(points))) for j in range(3))
    if dot(normal,normal)<1e-18: return []
    drop=max(range(3),key=lambda i:abs(normal[i])); axes=[i for i in range(3) if i!=drop]
    p=[(v[axes[0]],v[axes[1]]) for v in points]
    def area(a,b,c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    signed=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))
    sign=1 if signed>0 else -1
    indices=list(range(len(p)));out=[]
    while len(indices)>3:
        for k,b in enumerate(indices):
            a,c=indices[k-1],indices[(k+1)%len(indices)]
            if sign*area(p[a],p[b],p[c])<=1e-12: continue
            if any(all(sign*area(p[x],p[y],p[t])>=-1e-12 for x,y in ((a,b),(b,c),(c,a))) for t in indices if t not in (a,b,c)): continue
            out.append((a,b,c));indices.pop(k);break
        else:
            # AC exporter can leave collinear boundary points. Remove only those.
            for k,b in enumerate(indices):
                if abs(area(p[indices[k-1]],p[b],p[indices[(k+1)%len(indices)]]))<1e-10:
                    indices.pop(k);break
            else: raise ValueError('Non-simple polygon; cannot safely triangulate')
    if len(indices)==3: out.append(tuple(indices))
    return out

def to_pz(p):
    # AC3D: aft X, up Y, right Z -> PZ local: right X, up Y, forward Z.
    # Proper rotation (determinant +1), metres retained without car-model scaling.
    return (p[2],p[1],-p[0])

def collect(path, excluded, parentloc=(0.,0.,0.), parentrot=IDENTITY, prefix=''):
    root,mats=read_ac(path);out=[]
    def walk(o,loc,rot,hidden=False):
        hidden=hidden or o['name'] in excluded
        local=matrix(rot,o['loc']);loc=tuple(a+b for a,b in zip(loc,local))
        rot=tuple(sum(rot[r*3+k]*o['rot'][k*3+c] for k in range(3)) for r in range(3) for c in range(3))
        if not hidden and o['vertices'] and o['faces']:
            vertices=[tuple(a+b for a,b in zip(matrix(rot,v),loc)) for v in o['vertices']]
            o.update(vertices=vertices,source=str(path.relative_to(SOURCE)),name=prefix+o['name'],materials=mats)
            out.append(o)
        for child in o['children']:walk(child,loc,rot,hidden)
    walk(root,parentloc,parentrot)
    return out

def write_mesh(path,name,verts,triangles):
    path.parent.mkdir(parents=True,exist_ok=True)
    lines=['# Project Zomboid Mesh','# Adapted from FlightGear F-16; GPL-2.0-or-later','1.00000000',name,'3','32','0','VertexArray','12','NormalArray','24','TextureCoordArray',str(len(verts))]
    for v in verts:lines.extend(', '.join(f'{c:.8f}' for c in v[a:b]) for a,b in ((0,3),(3,6),(6,8)))
    lines += ['# Number of Faces:',str(len(triangles))]+[', '.join(map(str,t)) for t in triangles]
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')

def build():
    config=json.loads((Path(__file__).parent/'block40.json').read_text())
    objects=collect(SOURCE/'Models/f16.ac',set(config['exclude']))
    # SG wraps earlier transforms: apply constant GE motions in reverse XML order.
    # FlightGear XML axes differ from AC3D: FG (X,Y,Z) = AC (X,-Z,Y).
    nozzle=collect(SOURCE/'Models/nozzle-GE.ac',{'InNozzleROpen'},prefix='GE/')
    main=ET.parse(SOURCE/'Models/F-16.xml').getroot()
    for o in nozzle:
        pts=[tuple(a+b for a,b in zip(v,(4.61285,0.,0.))) for v in o['vertices']]
        for a in reversed(main.findall('animation')):
            if 'GE_nozzle' not in [n.text for n in a.findall('object-name')]:continue
            if a.findtext('type')=='scale':
                center=tuple(float(a.findtext('center/'+k+'-m','0')) for k in ('x','y','z'))
                scale=tuple(float(a.findtext(k+'-offset','1')) for k in ('x','y','z'))
                pts=[tuple((v[i]-center[i])*scale[i]+center[i] for i in range(3)) for v in pts]
            elif a.findtext('type')=='translate':
                delta=tuple(float(a.findtext('axis/'+k,'0'))*float(a.findtext('offset-m','0')) for k in ('x','y','z'))
                delta=(delta[0],delta[2],-delta[1]) # FG X/Y/Z -> AC3D X/Y/Z
                pts=[tuple(v[i]+delta[i] for i in range(3)) for v in pts]
        o['vertices']=pts
    objects+=nozzle
    objects+=collect(SOURCE/'Models/Cockpit/Main/cockpit.ac',{'hud-optic'},prefix='Cockpit/')
    objects+=collect(SOURCE/'Models/Cockpit/chair/chair.ac',{'cables','cables.001','cables.002','screws'},prefix='Seat/')
    from cockpit_static import collect_cockpit
    cockpit,cockpit_roots=collect_cockpit(SOURCE,collect)
    objects+=cockpit
    textures={}; uv_bounds={}
    for o in objects:
        for f in o['faces']:
            key=(o['source'],o['texture'],f['mat'])
            box=uv_bounds.setdefault(key,[float('inf'),float('inf'),float('-inf'),float('-inf')])
            for _,u,v in f['refs']:
                u=u*o['texrep'][0]+o['texoff'][0];v=v*o['texrep'][1]+o['texoff'][1]
                if not o['texture']:u=v=0.5
                box[0]=min(box[0],u);box[1]=min(box[1],v);box[2]=max(box[2],u);box[3]=max(box[3],v)
    # Crop on source pixel boundaries: preserve texel density, aspect ratio and
    # negative/repeating UVs without wasting entire duplicate texture sheets.
    for o in objects:
        for f in o['faces']:
            key=(o['source'],o['texture'],f['mat'])
            if key in textures: continue
            m=o['materials'][f['mat']]
            original=Image.open((SOURCE/o['source']).parent/o['texture']).convert('RGBA') if o['texture'] else Image.new('RGBA',(8,8),'white')
            w,h=original.size
            low_u,low_v,high_u,high_v=uv_bounds[key]
            left=math.floor(low_u*w); right=max(left+1,math.ceil(high_u*w))
            bottom=math.floor(low_v*h); top=max(bottom+1,math.ceil(high_v*h))
            lo_u,hi_u=math.floor(left/w),math.ceil(right/w)
            lo_v,hi_v=math.floor(bottom/h),math.ceil(top/h)
            if hi_u-lo_u>16 or hi_v-lo_v>16: raise ValueError('Excessive texture repetition '+str(key)+' '+str((lo_u,hi_u,lo_v,hi_v)))
            tiled=Image.new('RGBA',((hi_u-lo_u)*w,(hi_v-lo_v)*h))
            for ty in range(hi_v-lo_v):
                for tx in range(hi_u-lo_u): tiled.paste(original,(tx*w,ty*h))
            image=tiled.crop((left-lo_u*w,hi_v*h-top,right-lo_u*w,hi_v*h-bottom))
            uv_bounds[key]=(left/w,bottom/h,right/w,top/h)
            # Bake source diffuse/opacity; PZ does not execute FG material shaders.
            tint=tuple(round(max(0,min(1,c))*255) for c in m['rgb'])+(round(m['alpha']*255),)
            textures[key]=ImageChops.multiply(image,Image.new('RGBA',image.size,tint))
    # Deterministic shelf packing, with four extruded pixels around every tile.
    # No resampling, including small cockpit maps and non-square nozzle textures.
    padding=4
    # Share byte-identical material crops, including repeated instrument faces.
    unique={};aliases={}
    for key,img in textures.items():
        fingerprint=(img.size,hashlib.sha256(img.tobytes()).digest())
        aliases[key]=unique.setdefault(fingerprint,key)
    ordered=sorted(set(aliases.values()),key=lambda key:(-textures[key].height,-textures[key].width,str(key)))
    size=512
    while True:
        rects={};free=[(0,0,size,size)]
        for key in ordered:
            w,h=textures[key].size;tw,th=w+2*padding,h+2*padding
            fits=[r for r in free if r[2]>=tw and r[3]>=th]
            if not fits:break
            x,y,_,_=min(fits,key=lambda r:(min(r[2]-tw,r[3]-th),max(r[2]-tw,r[3]-th),r[1],r[0]))
            rects[key]=(x+padding,y+padding,w,h)
            next_free=[]
            for fx,fy,fw,fh in free:
                if x>=fx+fw or x+tw<=fx or y>=fy+fh or y+th<=fy:
                    next_free.append((fx,fy,fw,fh));continue
                if x>fx:next_free.append((fx,fy,x-fx,fh))
                if x+tw<fx+fw:next_free.append((x+tw,fy,fx+fw-x-tw,fh))
                if y>fy:next_free.append((fx,fy,fw,y-fy))
                if y+th<fy+fh:next_free.append((fx,y+th,fw,fy+fh-y-th))
            free=[r for i,r in enumerate(next_free) if not any(i!=j and t[0]<=r[0] and t[1]<=r[1] and t[0]+t[2]>=r[0]+r[2] and t[1]+t[3]>=r[1]+r[3] and (t!=r or j<i) for j,t in enumerate(next_free))]
        if len(rects)==len(ordered):break
        size*=2
        if size>8192:raise ValueError('Atlas exceeds 8192; split materials instead of losing source detail')
    for key,canonical in aliases.items():rects[key]=rects[canonical]
    atlas=Image.new('RGBA',(size,size),(0,0,0,0))
    tiles=[]
    for key,img in textures.items():
        x,y,w,h=rects[key]
        for dy in range(-padding,h+padding):
            sy=max(0,min(h-1,dy))
            row=img.crop((0,sy,w,sy+1))
            atlas.paste(row,(x,y+dy))
            atlas.paste(row.crop((0,0,1,1)).resize((padding,1),Image.Resampling.NEAREST),(x-padding,y+dy))
            atlas.paste(row.crop((w-1,0,w,1)).resize((padding,1),Image.Resampling.NEAREST),(x+w,y+dy))
        tiles.append({'source':key[0],'texture':key[1],'material':key[2],
                      'rect':[x,y,w,h],'uvBounds':uv_bounds[key]})
    wheel_names={'FrontTire':'VSC_F16NoseWheel','LeftMainTire':'VSC_F16LeftWheel','RightMainTire':'VSC_F16RightWheel'}
    wheel_meshes=[]
    # Keep the same atlas UVs, but let PZ animate the visible tires with suspension.
    wheel_objects=[o for o in objects if o['name'] in wheel_names]
    objects=[o for o in objects if o['name'] not in wheel_names]
    for o in wheel_objects:
        name=wheel_names[o['name']]
        centre=tuple((min(v[k] for v in o['vertices'])+max(v[k] for v in o['vertices']))/2 for k in range(3))
        wverts=[];wfaces=[]
        for f in o['faces']:
            refs=f['refs'];points=[o['vertices'][r[0]] for r in refs]
            for tri in triangulate(points):
                normal=unit(cross(sub(points[tri[1]],points[tri[0]]),sub(points[tri[2]],points[tri[0]])))
                face=[]
                for j in tri:
                    i,u,v=refs[j];u=u*o['texrep'][0]+o['texoff'][0];v=v*o['texrep'][1]+o['texoff'][1]
                    if not o['texture']:u=v=0.5
                    lo_u,lo_v,hi_u,hi_v=uv_bounds[(o['source'],o['texture'],f['mat'])]
                    u=(u-lo_u)/(hi_u-lo_u);v=(v-lo_v)/(hi_v-lo_v)
                    x,y,w,h=rects[(o['source'],o['texture'],f['mat'])]
                    uv=((x+u*w)/size,(y+(1-v)*h)/size)
                    face.append(len(wverts));wverts.append(to_pz(sub(o['vertices'][i],centre))+to_pz(normal)+uv)
                wfaces.append(tuple(face))
        write_mesh(MEDIA/'models'/f'{name}.txt',name,wverts,wfaces)
        wheel_meshes.append({'object':o['name'],'mesh':name,'centre':to_pz(centre),'vertices':len(wverts),'triangles':len(wfaces)})
    verts=[];triangles=[];parts=[];lookup={};degenerate=0
    for o in objects:
        start=len(triangles); adjacent={};faces=[]
        for f in o['faces']:
            refs=f['refs'];pts=[o['vertices'][r[0]] for r in refs];ts=triangulate(pts)
            if not ts:degenerate+=1;continue
            n=unit(cross(sub(pts[ts[0][1]],pts[ts[0][0]]),sub(pts[ts[0][2]],pts[ts[0][0]])))
            faces.append((f,ts,n))
            for i in set(r[0] for r in refs):adjacent.setdefault(i,[]).append(n)
        for f,ts,n in faces:
            x,y,w,h=rects[(o['source'],o['texture'],f['mat'])]
            def vertex(ref,reverse=False):
                i,u,v=ref;u=u*o['texrep'][0]+o['texoff'][0];v=v*o['texrep'][1]+o['texoff'][1]
                if not o['texture']:u=v=0.5
                lo_u,lo_v,hi_u,hi_v=uv_bounds[(o['source'],o['texture'],f['mat'])]
                u=(u-lo_u)/(hi_u-lo_u);v=(v-lo_v)/(hi_v-lo_v)
                normal=n
                if f['flag']&16:
                    normals=[a for a in adjacent[i] if dot(a,n)>=math.cos(math.radians(o['crease']))-1e-8]
                    normal=unit(tuple(sum(a[k] for a in normals) for k in range(3)))
                if reverse:normal=tuple(-a for a in normal)
                # AC3D UV is bottom-origin; convert to the atlas PNG top-origin convention.
                uv=((x+u*w)/size,(y+(1-v)*h)/size)
                value=to_pz(o['vertices'][i])+to_pz(normal)+uv
                key=tuple(round(c,8) for c in value)
                if key not in lookup:lookup[key]=len(verts);verts.append(value)
                return lookup[key]
            for t in ts:
                triangles.append(tuple(vertex(f['refs'][i]) for i in t))
                if f['flag']&32:triangles.append(tuple(vertex(f['refs'][i],True) for i in reversed(t)))
        parts.append({'name':o['name'],'source':o['source'],'firstTriangle':start,'triangleCount':len(triangles)-start})
    # B42 TXT/X and the native VBO use 32-bit indices (verified by native mesh tests).
    assert len(verts)<1000000,'Mesh exceeds import budget: '+str(len(verts))
    model=MEDIA/'models/VSC_F16Block40.txt'; model.parent.mkdir(parents=True,exist_ok=True)
    write_mesh(model,'VSC_F16Block40',verts,triangles)
    texture=MEDIA/'textures/Vehicles/VSC_F16Block40.png';texture.parent.mkdir(parents=True,exist_ok=True);atlas.save(texture)
    # Use a colour outside all vanilla mask zones: no car doors/roof to hide.
    Image.new('RGBA',(32,32),(17,19,23,255)).save(texture.with_name('VSC_F16Block40_mask.png'))
    # Every vehicle shader sampler must be bound; null leaves stale GL bindings.
    Image.new('RGBA',(32,32),(0,0,0,0)).save(texture.with_name('VSC_F16Block40_neutral.png'))
    bounds={k:[min(v[i] for v in verts),max(v[i] for v in verts)] for i,k in enumerate(('x','y','z'))}
    motion=[{'type':a.findtext('type'),'objects':[s.text for s in a.findall('object-name')],'sourceXml':ET.tostring(a,encoding='unicode')} for a in main.findall('animation') if a.findtext('type') in ('rotate','translate','spin')]
    report={'revision':REVISION,'target':'F-16C Block 40, July 1993','runtime':'static airframe and cockpit integration prototype','cockpitStaticModels':cockpit_roots,'vertices':len(verts),'triangles':len(triangles),'boundsMetres':bounds,'excluded':config['exclude'],'parts':parts,'wheelMeshes':wheel_meshes,'motionSource':motion,'degeneratePolygonsSkipped':degenerate,'atlasSize':size,'atlasPadding':padding,'atlasPolicy':'source texel density; pixel-aligned UV crops; no resampling','atlasTiles':tiles,'sourceSha256':{str(p.relative_to(SOURCE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(SOURCE.rglob('*')) if p.is_file()}}
    (COMMON/'block40-import.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:report[k] for k in ('vertices','triangles','boundsMetres','degeneratePolygonsSkipped','atlasSize')}))
    return verts,triangles

if __name__=='__main__':
    build()
    from export_runtime import build as export_runtime
    export_runtime()
    from export_motion import build as export_motion
    export_motion()
