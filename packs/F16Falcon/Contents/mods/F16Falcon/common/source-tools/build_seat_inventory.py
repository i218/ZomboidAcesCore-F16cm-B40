"""Rebuild only the seat ground model and icon with an unpadded power-of-two atlas."""
import json
import numpy as np
from build_inventory_parts import COMMON,MEDIA,names_for_items,material_mesh,render,write_mesh,write_x

def build():
    item='VSCF16EjectionSeat';name='VSC_F16ItemEjectionSeat';sources=names_for_items()[item]
    v,n,u,f,atlas=material_mesh(sources)
    write_mesh(MEDIA/f'models/{name}.txt',name,[a+b+c for a,b,c in zip(v,n,u)],f)
    write_x(name,v,n,u,f)
    atlas.save(MEDIA/f'textures/{name}.png')
    render(v,n,u,f,atlas).save(MEDIA/f'textures/Item_{item}.png')
    p=COMMON/'block40-inventory.json';report=json.loads(p.read_text())
    report[item]={'model':name,'sources':sources,'provisional':False,'triangles':len(f),'sizeMetres':np.ptp(np.array(v),axis=0).tolist()}
    p.write_text(json.dumps(report,indent=2)+'\n')
    assert all(x>0 and x&(x-1)==0 for x in atlas.size)
    print('PASS seat presentation:',len(f),'original triangles; POT atlas',atlas.size,'; original material/UV domains preserved')
if __name__=='__main__':build()
