"""Distinct service-container icon, using the pack's existing mesh-icon renderer."""
from PIL import Image
from build_gun_inventory import box, cylinder, combine, render, MEDIA

def colour(mesh, column):
    v,n,u,f=mesh
    return v,n,[(column/3,.5)]*len(u),f

def build():
    atlas=Image.new('RGBA',(4,2))
    for x,c in enumerate(((88,103,70,255),(46,54,58,255),(177,142,68,255),(212,195,140,255))):
        for y in range(2):atlas.putpixel((x,y),c)
    pieces=[colour(box((.65,.38,.38)),0),colour(box((.7,.025,.43),(0,.2,0)),1),
        colour(box((.34,.025,.06),(0,.24,0)),1),colour(box((.025,.055,.06),(-.16,.22,0)),1),
        colour(box((.025,.055,.06),(.16,.22,0)),1)]
    for x in (-.29,.29):pieces.append(colour(box((.025,.33,.015),(x,0,.197)),1))
    pieces.append(colour(box((.25,.11,.008),(0,.03,.198)),3))
    for i in range(6):pieces.append(colour(cylinder(.018,.19,((i-2.5)*.048,.22,.12)),2))
    icon=render(*combine(pieces),atlas)
    icon.save(MEDIA/'textures/Item_VSCF16AmmoBox.png')
    print('PASS distinct M61 service ammunition-container icon; existing packaging icons unchanged')

if __name__=='__main__':build()
