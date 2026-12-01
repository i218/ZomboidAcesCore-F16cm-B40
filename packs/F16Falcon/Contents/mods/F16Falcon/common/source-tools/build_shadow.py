"""Project the shipped F-16 mesh into PZ's native vehicle shadow texture.
Independent implementation; no third-party mod code or textures are copied.
Run after convert_f16.py. Coordinates follow 42.21 initShadowPoly/renderShadow.
"""
from pathlib import Path
import hashlib, json
from PIL import Image, ImageDraw, ImageFilter

COMMON = Path(__file__).resolve().parents[1]
MEDIA = COMMON.parent / '42/media'

def build():
    mesh = MEDIA / 'models/VSC_F16Block40.txt'
    lines = [line for line in mesh.read_text(encoding='utf-8').splitlines() if not line.startswith('#')]
    count = int(lines[10])
    vertices = [tuple(map(float, lines[11 + i * 3].split(','))) for i in range(count)]
    faces = [tuple(map(int, line.split(','))) for line in lines[12 + count * 3:]]
    assert len(faces) == int(lines[11 + count * 3])
    margin = .2
    low_x, high_x = min(v[0] for v in vertices)-margin, max(v[0] for v in vertices)+margin
    low_z, high_z = min(v[2] for v in vertices)-margin, max(v[2] for v in vertices)+margin
    width, length = high_x-low_x, high_z-low_z
    size, supersample = 512, 4
    alpha = Image.new('L', (size*supersample, size*supersample), 0)
    draw = ImageDraw.Draw(alpha)
    # Native quad order: +X/+Z, -X/+Z, -X/-Z, +X/-Z.
    # Image top is nose (+Z), image left is +X. Collision remains independent.
    def pixel(v):
        return ((high_x-v[0])/width*(size*supersample-1), (high_z-v[2])/length*(size*supersample-1))
    for face in faces:
        draw.polygon([pixel(vertices[i]) for i in face], fill=220)
    alpha = alpha.filter(ImageFilter.GaussianBlur(2)).resize((size,size), Image.Resampling.LANCZOS)
    result = Image.new('RGBA', (size,size), (0,0,0,0))
    result.putalpha(alpha)
    output = MEDIA / 'textures/Vehicles/VSC_F16Block40_shadow.png'
    result.save(output)
    report = {'meshSha256':hashlib.sha256(mesh.read_bytes()).hexdigest(),
              'textureSha256':hashlib.sha256(output.read_bytes()).hexdigest(),
              'shadowExtents':[width,length], 'shadowOffset':[(low_x+high_x)/2,(low_z+high_z)/2],
              'imageSize':size, 'marginMetres':margin, 'orientation':'image left +X; image top +Z',
              'limitation':'static plan projection; native ground shadow, no animated gear or solar projection'}
    (COMMON/'block40-shadow.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))
    return report

if __name__ == '__main__':
    build()
