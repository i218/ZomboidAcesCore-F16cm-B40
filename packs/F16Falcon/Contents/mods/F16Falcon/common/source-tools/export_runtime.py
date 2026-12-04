"""Export native static X meshes and the seat-menu outline from our converted TXT geometry.
The native X importer populates ModelMesh bounds; the TXT path does not.
No third-party assets or code are used.
"""
from pathlib import Path
from PIL import Image, ImageDraw
COMMON=Path(__file__).resolve().parents[1]
MEDIA=COMMON.parent/'42/media'
def read(name):
 lines=[l for l in (MEDIA/f'models/{name}.txt').read_text().splitlines() if not l.startswith('#')]
 n=int(lines[10]);vertices=[tuple(map(float,lines[11+i*3].split(','))) for i in range(n)]
 normals=[tuple(map(float,lines[12+i*3].split(','))) for i in range(n)]
 uvs=[tuple(map(float,lines[13+i*3].split(','))) for i in range(n)]
 faces=[tuple(map(int,l.split(','))) for l in lines[12+n*3:]]
 return vertices,normals,uvs,faces
def write_x(name,vertices,normals,uvs,faces):
 out=MEDIA/'models_X';out.mkdir(parents=True,exist_ok=True)
 def rows(values):return ',\n'.join(';'.join(str(x) for x in row)+';' for row in values)+';\n'
 face_rows=rows([(3,*face) for face in faces])
 text='xof 0303txt 0032\nMesh '+name+' {\n'+str(len(vertices))+';\n'+rows(vertices)+str(len(faces))+';\n'+face_rows
 text+='MeshNormals {\n'+str(len(normals))+';\n'+rows(normals)+str(len(faces))+';\n'+face_rows+'}\n'
 text+='MeshTextureCoords {\n'+str(len(uvs))+';\n'+rows(uvs)+'}\n}\n'
 (out/f'{name}.x').write_text(text,encoding='ascii')

def build():
 out=MEDIA/'models_X';out.mkdir(parents=True,exist_ok=True)
 for name in ('VSC_F16Block40','VSC_F16NoseWheel','VSC_F16LeftWheel','VSC_F16RightWheel'):
  vertices,normals,uvs,faces=read(name)
  write_x(name,vertices,normals,uvs,faces)
 # Vanilla seat coordinates use a 350px-high footprint, centred at model origin.
 vertices,_,_,faces=read('VSC_F16Block40')
 scale=350/14.4;w,h=263,500;ss=3
 image=Image.new('RGBA',(w*ss,h*ss));draw=ImageDraw.Draw(image)
 for face in faces:
  draw.polygon([((w/2-vertices[i][0]*scale)*ss,(h/2-vertices[i][2]*scale)*ss) for i in face],fill=(145,160,175,210))
 image=image.resize((w,h),Image.Resampling.LANCZOS)
 out=MEDIA/'ui/vehicles/seatui';out.mkdir(parents=True,exist_ok=True)
 image.save(out/'vsc_f16_base_small.png')
if __name__=='__main__':build()
