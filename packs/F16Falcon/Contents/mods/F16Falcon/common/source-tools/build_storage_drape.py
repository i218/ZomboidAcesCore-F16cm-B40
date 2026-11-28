"""Build the standalone canvas cover for the original F-16 airframe."""
from math import cos, pi, sin, sqrt

from PIL import Image

from export_runtime import MEDIA, write_x


# Longitudinal stations measured against the canopy and its frame. Each row
# gives Z, half-width, side hem height and crown height in native mesh axes.
STATIONS = (
    (2.37, .08, .88, .98),
    (2.53, .25, .75, 1.05),
    (2.80, .36, .56, 1.10),
    (3.15, .43, .48, 1.20),
    (3.47, .48, .43, 1.23),
    (3.90, .49, .38, 1.22),
    (4.30, .48, .37, 1.16),
    (4.69, .46, .35, 1.08),
    (5.02, .42, .35, .91),
    (5.31, .39, .35, .69),
    (5.49, .33, .37, .55),
    (5.56, .13, .42, .50),
)
AROUND = 24


def mesh():
    vertices, uvs, faces = [], [], []
    for row in range((len(STATIONS) - 1) * 2 + 1):
        index = min(row // 2, len(STATIONS) - 2)
        t = row / 2 - index
        z, width, hem, crown = (a + (b - a) * t for a, b in zip(STATIONS[index], STATIONS[index + 1]))
        along = (z - STATIONS[0][0]) / (STATIONS[-1][0] - STATIONS[0][0])
        for column in range(AROUND + 1):
            across = column / AROUND
            angle = (across - .5) * pi
            roundness = max(0, cos(angle))
            loose = abs(sin(angle)) ** 3
            fold = sin(22 * along + 2.6 * across) + .35 * sin(51 * along - 5 * across)
            x = sin(angle) * (width + .019 * loose * fold)
            y = hem + (crown - hem) * roundness ** .57 + loose * (.024 * fold + .012 * sin(14 * across + 9 * along))
            depth = z + .028 * loose * sin(13 * along + 4 * across)
            vertices.append((x, y, depth))
            uvs.append((across, 1 - along))
            if row and column:
                d = len(vertices) - 1
                a = d - AROUND - 2
                b, c = a + 1, d - 1
                faces.extend(((a, c, b), (b, c, d)))

    normals = [[0., 0., 0.] for _ in vertices]
    for face in faces:
        a, b, c = (vertices[i] for i in face)
        u = [b[i] - a[i] for i in range(3)]
        v = [c[i] - a[i] for i in range(3)]
        cross = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        for index in face:
            for axis in range(3):
                normals[index][axis] += cross[axis]
    for index, normal in enumerate(normals):
        length = sqrt(sum(value * value for value in normal))
        normals[index] = tuple(round(value / length, 5) for value in normal)
    write_x('VSC_F16StorageDrape', [tuple(round(x, 5) for x in p) for p in vertices],
            normals, [tuple(round(x, 5) for x in uv) for uv in uvs], faces)


def texture():
    width, height = 128, 256
    image = Image.new('RGB', (width, height))
    for y in range(height):
        for x in range(width):
            # Warm waxed cloth with a broad dark hem and stitched joining seams.
            fold = 12 * sin(y*.080 + x*.053) + 5 * sin(y*.19 - x*.085)
            fold *= .35 + .65 * abs(2*x/width - 1)
            weave = ((x * 19 + y * 31 + x * y * 3) % 23 - 11) * .6 + (x % 2 - y % 2) * 2
            edge = min(x, width-1-x, y//2, (height-1-y)//2)
            seam = min(abs(x-46), abs(x-81), abs(y-61)//2, abs(y-182)//2)
            ink = -30 if edge < 6 else (-18 if seam == 0 else 0)
            if (edge == 5 or seam == 1) and (x + y) % 6 < 3:
                ink += 22
            image.putpixel((x, y), tuple(round(c + fold + weave + ink) for c in (161, 133, 87)))
    image.save(MEDIA/'textures/Vehicles/VSC_F16StorageCanvas.png', optimize=True)


if __name__ == '__main__':
    mesh()
    texture()
