"""Export only upstream safety/service placards; keep the livery/insignia group excluded.
No image resampling or new artwork. Run independently or after other mesh exporters.
"""
from pathlib import Path
import hashlib,json,re,shutil
from convert_f16 import SOURCE,COMMON,MEDIA,collect,triangulate,to_pz,unit,cross,sub,write_mesh
from export_runtime import write_x
NAME="VSC_F16ServiceStencils"
SOURCE_OBJECT="LogoPilotRight"
def build():
    objects=[o for o in collect(SOURCE/'Models/f16.ac',set()) if o['name']==SOURCE_OBJECT]
    assert len(objects)==1,"Service stencil source changed"
    o=objects[0];assert o['texture']=='f16trans.png' and len(o['faces'])==15
    vertices=[];faces=[]
    for f in o['faces']:
        refs=f['refs'];points=[o['vertices'][r[0]] for r in refs]
        for tri in triangulate(points):
            normal=unit(cross(sub(points[tri[1]],points[tri[0]]),sub(points[tri[2]],points[tri[0]])))
            face=[]
            for index in tri:
                vi,u,v=refs[index];u=u*o['texrep'][0]+o['texoff'][0];v=v*o['texrep'][1]+o['texoff'][1]
                # Entire service region is below all national/serial/unit markings in the sheet.
                assert .01<=u<=1 and .04<=v<=.22,"UV entered an insignia/livery region"
                point=o['vertices'][vi]
                # 1 mm normal standoff avoids coplanar flicker; do not change the actual airframe.
                point=tuple(point[k]+normal[k]*.001 for k in range(3))
                face.append(len(vertices));vertices.append(to_pz(point)+to_pz(normal)+(u,1-v))
            faces.append(tuple(face))
    write_mesh(MEDIA/'models'/f'{NAME}.txt',NAME,vertices,faces)
    write_x(NAME,[v[:3] for v in vertices],[v[3:6] for v in vertices],[v[6:] for v in vertices],faces)
    source=SOURCE/'Models/f16trans.png';target=MEDIA/'textures/Vehicles'/f'{NAME}.png'
    shutil.copyfile(source,target)
    (MEDIA/'scripts/VSC_F16ServiceStencils.txt').write_text('module Base {\n model '+NAME+' { mesh = '+NAME+', texture = Vehicles/'+NAME+', shader = vsc_stencils, static = true, invertX = true, scale = 1.0, }\n}\n',encoding='utf-8',newline='\n')
    script=MEDIA/'scripts/VSC_F16Block40.txt';text=script.read_text(encoding='utf-8')
    start='        /* BEGIN SERVICE STENCILS */';end='        /* END SERVICE STENCILS */'
    text=re.sub(re.escape(start)+'.*?'+re.escape(end)+r'\n','',text,flags=re.S)
    part=start+'\n        part VSCServiceStencils { category = nodisplay, model pose { file = '+NAME+', scale = 1.0, offset = 0 0 0, rotate = 0 0 0, } lua { create = F16.MotionParts.init, init = F16.MotionParts.init, } }\n'+end+'\n'
    marker='        /* BEGIN GENERATED TEXTURE CARRIERS */';assert marker in text
    text=text.replace(marker,part+marker,1);script.write_text(text,encoding='utf-8',newline='\n')
    report=dict(source='Models/f16.ac',object=SOURCE_OBJECT,texture='Models/f16trans.png',textureSha256=hashlib.sha256(source.read_bytes()).hexdigest(),vertices=len(vertices),triangles=len(faces),standoffMetres=.001,policy='source safety/service placards only; no national insignia, tail codes, serial numbers or unit bands; original RGBA bytes and UV orientation')
    (COMMON/'block40-stencils.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('Service stencils:',len(faces),'triangles; both nose sides; unchanged source RGBA')
if __name__=='__main__':build()
