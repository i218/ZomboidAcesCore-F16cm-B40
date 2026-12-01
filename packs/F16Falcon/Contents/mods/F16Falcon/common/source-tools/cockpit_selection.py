"""Bake only the source Block 40 preset's mutually exclusive cockpit surfaces.
The reference atlas/mesh stays intact. Unknown dynamic conditions are not guessed.
"""
import json,xml.etree.ElementTree as ET
from pathlib import Path
COMMON=Path(__file__).resolve().parents[1]
def evaluate(node,values):
 if node is None:return None
 kind=node.tag;children=list(node)
 if kind=='property':return values.get(node.text)
 if kind=='value':
  try:return float(node.text)
  except (ValueError,TypeError):return None
 if kind in ('condition','and','or','not'):
  items=[evaluate(c,values) for c in children]
  if kind=='not':return None if not items or items[0] is None else not items[0]
  if kind=='or':return True if any(x is not None and bool(x) for x in items) else None if None in items else False
  return False if any(x is not None and not bool(x) for x in items) else None if None in items else True
 if kind in ('equals','not-equals','less-than','less-than-equals','greater-than','greater-than-equals'):
  if len(children)!=2:return None
  a,b=[evaluate(c,values) for c in children]
  if a is None or b is None:return None
  return {'equals':lambda:a==b,'not-equals':lambda:a!=b,'less-than':lambda:a<b,'less-than-equals':lambda:a<=b,'greater-than':lambda:a>b,'greater-than-equals':lambda:a>=b}[kind]()
 return None

def selection():
 preset=ET.parse(COMMON/'source-flightgear/f16-block-40-set.xml').getroot()
 values={key:float(preset.findtext('sim/'+key.split('/')[-1])) for key in ('sim/variant-id','sim/variant-engine')}
 report=json.loads((COMMON/'block40-import.json').read_text());parts={p['name']:p for p in report['parts']}
 cfg=json.loads((COMMON/'source-tools/cockpit-static.json').read_text());hidden={}
 for model in cfg['models']:
  xml=ET.parse(COMMON/'source-flightgear'/model['path']).getroot()
  for a in xml.findall('animation'):
   if a.findtext('type')!='select':continue
   result=evaluate(a.find('condition'),values)
   if result is False:
    for item in a.findall('object-name'):
     name='Instruments/'+model['name']+'/'+item.text
     if name in parts:hidden[name]='source variant select'
  # Static caution panel baseline: never mount both source lit/unlit alternatives.
  prefix='Instruments/'+model['name']+'/'
  for name in parts:
   if name.startswith(prefix) and name.endswith('_lit') and name[:-4]+'_unlit' in parts:hidden[name]='static unlit caution baseline'
 indices=sorted({i for name in hidden for i in range(parts[name]['firstTriangle'],parts[name]['firstTriangle']+parts[name]['triangleCount'])})
 # Original canvas quads are replaced by exactly one powered/off static screen.
 for name in ('Instruments/MFD1/MFDimage1','Instruments/MFD2/MFDimage2'):
  assert name in parts
  hidden[name]='static display replacement'
 indices=sorted({i for name in hidden for i in range(parts[name]['firstTriangle'],parts[name]['firstTriangle']+parts[name]['triangleCount'])})
 return dict(preset='f16-block-40-set.xml',properties=values,excludedParts=hidden,excludedTriangles=indices)
