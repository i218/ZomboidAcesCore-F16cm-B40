"""Generate maintenance artwork from the shipped F-16 mesh, without third-party UI assets."""
from pathlib import Path
import hashlib
import json
from PIL import Image, ImageDraw

COMMON = Path(__file__).resolve().parents[1]
MEDIA = COMMON.parent / '42/media'

def build():
    mesh = MEDIA / 'models/VSC_F16Block40.txt'
    lines = [x for x in mesh.read_text().splitlines() if not x.startswith('#')]
    count = int(lines[10])
    verts = [tuple(map(float, lines[11+i*3].split(','))) for i in range(count)]
    faces = [tuple(map(int, s.split(','))) for s in lines[12+count*3:]]
    assert len(faces) == int(lines[11+count*3])
    low = [min(v[i] for v in verts) for i in range(3)]
    high = [max(v[i] for v in verts) for i in range(3)]
    scale = min(260/(high[0]-low[0]), 380/(high[2]-low[2]))
    ss = 3
    def point(v):
        # Match invertX=true in the aircraft script: +X is port in game.
        return ((140-v[0]*scale)*ss, (15+(high[2]-v[2])*scale)*ss)
    image = Image.new('RGBA', (300*ss, 460*ss))
    draw = ImageDraw.Draw(image)
    for face in sorted(faces, key=lambda f: sum(verts[i][1] for i in f)):
        pts = [verts[i] for i in face]
        y = sum(p[1] for p in pts)/3
        shade = int(120+90*(y-low[1])/(high[1]-low[1]))
        draw.polygon([point(p) for p in pts], fill=(shade,shade,shade,255))
    image = image.resize((300,460), Image.Resampling.LANCZOS)
    out = MEDIA / 'ui/vehicles/mechanic overlay/vsc_f16_base.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out)
    # Original canopy and seat geometry get condition overlays; internal components
    # and assemblies use numbered service callouts, rather than invented mesh shapes.
    report = json.loads((COMMON/'block40-import.json').read_text())
    for key, predicate in {
        'Canopy': lambda n: n.startswith('Canopy') and 'Back' not in n,
        'Seat': lambda n: n.startswith('Seat/'),
        'Engine': lambda n: n.startswith('GE/') or n in ('FanR',),
    }.items():
        alpha=Image.new('L',(300*ss,460*ss));ad=ImageDraw.Draw(alpha)
        for part in report['parts']:
            if predicate(part['name']):
                for face in faces[part['firstTriangle']:part['firstTriangle']+part['triangleCount']]:
                    ad.polygon([point(verts[i]) for i in face],fill=255)
        overlay=Image.new('RGBA',(300,460),(255,255,255,0))
        overlay.putalpha(alpha.resize((300,460),Image.Resampling.LANCZOS))
        overlay.save(out.with_name('vsc_f16_'+key+'.png'))
    data={'meshSha256':hashlib.sha256(mesh.read_bytes()).hexdigest(),
          'imageSha256':hashlib.sha256(out.read_bytes()).hexdigest(),
          'size':[300,460], 'projection':'top, nose up, +X image left (runtime invertX=true)',
          'scalePixelsPerMetre':scale,'source':'shipped mesh and original triangle ranges'}
    (COMMON/'block40-mechanics.json').write_text(json.dumps(data,indent=2)+'\n')
    print('PASS original F-16 maintenance projection and component layers')

if __name__=='__main__': build()
