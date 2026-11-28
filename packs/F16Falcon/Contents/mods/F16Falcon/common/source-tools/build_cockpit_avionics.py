"""Live INS/RWR pages fitted to the existing, source-derived MFD screen quads."""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from export_runtime import COMMON, MEDIA, read, write_x
from convert_f16 import write_mesh
from export_motion import lua_value

FIELDS = [("east", 5, "GRID X", 100, False), ("north", 5, "GRID Y", 149, False),
          ("heading", 3, "HDG", 198, True), ("track", 3, "TRK", 247, True),
          ("speed", 4, "GS KT", 296, False), ("altitude", 6, "ALT M", 345, False),
          ("referenceBearing", 3, "REF BRG", 394, True), ("referenceDistance", 4, "REF KM", 443, False)]
FONT = ImageFont.truetype("consola.ttf", 25)
DIGIT = ImageFont.truetype("consola.ttf", 42)


def build():
    definitions = ["module Base {"]
    profile = {"Day": "VSCDisplayDay", "Night": "VSCDisplayNight", "models": {},
               "fields": [{"name": name, "count": count, "angle": angle} for name, count, _, _, angle in FIELDS]}
    planes = {}
    for side in ("L", "R"):
        vertices, normals, uvs, faces = read("VSC_F16StaticMFD" + side)
        design = np.column_stack([np.ones(len(uvs)), np.array(uvs)])
        coefficients = np.linalg.lstsq(design, np.array(vertices), rcond=None)[0]
        normal = np.mean(normals, axis=0)
        planes[side] = coefficients, normal
        for mode, green in [("Day", (100, 240, 140, 255)), ("Night", (50, 140, 75, 255))]:
            image = Image.new("RGBA", (512, 512), (1, 5, 3, 255))
            draw = ImageDraw.Draw(image)
            draw.rectangle((18, 18, 494, 494), outline=green, width=2)
            draw.text((40, 32), "INS  NAV" if side == "L" else "RWR", font=FONT, fill=green)
            if side == "L":
                for _, _, label, y, _ in FIELDS:
                    draw.text((39, y), label, anchor="lm", font=FONT, fill=green)
            else:
                cx, cy = 256, 262
                for radius in (65, 120, 175):
                    draw.ellipse((cx-radius, cy-radius, cx+radius, cy+radius), outline=green, width=2)
                draw.line((cx, 70, cx, 88), fill=green, width=3)
                draw.line((cx-9, cy+12, cx, cy-12, cx+9, cy+12), fill=green, width=2)
                draw.text((256, 472), "S SEARCH  T TRACK", anchor="mm", font=ImageFont.truetype("consola.ttf", 20), fill=green)
            image.save(MEDIA / f"textures/Vehicles/VSC_F16AvionicsFace{side}{mode}.png")
    for mode, green in [("Day", (100, 240, 140, 255)), ("Night", (50, 140, 75, 255))]:
        for symbol in list("0123456789") + ["Minus", "Search", "Track", "Clear", "Scanning", "Tracking"]:
            size = (32, 48) if symbol in list("0123456789") + ["Minus"] else (256, 48) if symbol in ["Clear", "Scanning", "Tracking"] else (64, 64)
            image = Image.new("RGBA", size, (0, 0, 0, 0)); draw = ImageDraw.Draw(image)
            text = {"Minus": "-", "Search": "S", "Track": "T", "Clear": "NO EMITTER", "Scanning": "RADAR", "Tracking": "TRACK"}.get(symbol, symbol)
            if symbol == "Search": draw.ellipse((4, 4, 60, 60), outline=green, width=3)
            if symbol == "Track": draw.line((32, 1, 63, 32, 32, 63, 1, 32, 32, 1), fill=green, width=3)
            font = DIGIT if symbol in list("0123456789") + ["Minus"] else FONT
            draw.text((size[0]/2, size[1]/2), text, anchor="mm", font=font, fill=green)
            image.save(MEDIA / f"textures/Vehicles/VSC_F16Avionics{symbol}{mode}.png")

    def mesh(name, side, x, y, width, height, overlay=True):
        coefficients, normal = planes[side]
        corners = [(x-width/2, y-height/2), (x+width/2, y-height/2), (x+width/2, y+height/2), (x-width/2, y+height/2)]
        vertices = [tuple(np.array([1, xx/512, yy/512]) @ coefficients + normal * (.0004 if overlay else 0)) for xx, yy in corners]
        normals = [tuple(normal)] * 4; uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]; faces = [(0, 1, 2), (0, 2, 3)]
        write_mesh(MEDIA / f"models/{name}.txt", name, [v+n+uv for v, n, uv in zip(vertices, normals, uvs)], faces)
        write_x(name, vertices, normals, uvs, faces)

    def model(key, mesh_name, texture):
        name = "VSC_F16Avionics" + key
        profile["models"][key] = name
        for mode in ("Day", "Night"):
            definitions.append(f" model {name}{mode} {{ mesh = {mesh_name}, texture = Vehicles/VSC_F16Avionics{texture}{mode}, shader = vsc_instruments_paged, static = true, invertX = true, scale = 1, }}")

    for side in ("L", "R"):
        name = "VSC_F16AvionicsFace" + side
        mesh(name, side, 256, 256, 512, 512, False)
        model("face" + side, name, "Face" + side)
    for field, count, _, y, _ in FIELDS:
        for index in range(1, count + 1):
            name = f"VSC_F16Avionics{field}{index}"
            mesh(name, "L", 271 + (index-1)*30, y, 29, 43)
            for digit in range(10): model(f"{field}{index}d{digit}", name, str(digit))
        if field in ("east", "north", "altitude"):
            name = f"VSC_F16Avionics{field}Minus"
            mesh(name, "L", 242, y, 29, 43); model(field + "Minus", name, "Minus")
    for sector in range(12):
        angle = sector * math.tau / 12
        name = f"VSC_F16AvionicsSector{sector}"
        mesh(name, "R", 256 + math.sin(angle)*146, 262-math.cos(angle)*146, 42, 42)
        model("search" + str(sector), name, "Search"); model("track" + str(sector), name, "Track")
    name = "VSC_F16AvionicsStatus"
    mesh(name, "R", 350, 45, 230, 38)
    for key in ("clear", "scanning", "tracking"): model(key, name, key.capitalize())
    definitions.append("}")
    (MEDIA / "scripts/VSC_F16CockpitAvionics.txt").write_text("\n".join(definitions) + "\n", encoding="utf-8", newline="\n")
    profile["textures"] = sorted(path.name for path in (MEDIA / "textures/Vehicles").glob("VSC_F16Avionics*.png"))
    (MEDIA / "lua/shared/F16/CockpitAvionicsDefinition.lua").write_text('require "VSC/AircraftSystems"\nF16=F16 or {}\nF16.CockpitAvionics='+lua_value(profile)+'\nVSC.AircraftSystems.bind("Base.VSCF16Block40","cockpitAvionics",F16.CockpitAvionics)\nreturn F16.CockpitAvionics\n', encoding="utf-8", newline="\n")
    print("Built INS/RWR on original MFD quads:", len(profile["models"]), "model states")

if __name__ == "__main__":
    build()
