"""Build pack-owned localized operator-card data. Core owns the reader."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2]
def lua(v):
 if isinstance(v,bool):return 'true' if v else 'false'
 if isinstance(v,str):return json.dumps(v,ensure_ascii=True)
 if isinstance(v,list):return '{'+','.join(lua(x)for x in v)+'}'
 if isinstance(v,dict):return '{'+','.join('['+lua(k)+']='+lua(x)for k,x in v.items())+'}'
 return str(v)
def build():
 data=json.loads((ROOT/'common/operator-manual.json').read_text(encoding='utf-8'))
 texts={'EN':{},'RU':{}};config={'title':'UI_F16_Manual_Title','pages':[]}
 for lang in texts:texts[lang][config['title']]=data['title'][lang.lower() if lang=='EN'else 'ru']
 for pi,page in enumerate(data['pages'],1):
  p={'title':f'UI_F16_Manual_Page{pi}','columns':[]};config['pages'].append(p)
  for lang in texts:texts[lang][p['title']]=page['title']['en'if lang=='EN'else 'ru']
  for ci,column in enumerate(page['columns'],1):
   rows=[];p['columns'].append(rows)
   for ri,row in enumerate(column,1):
    key=f'UI_F16_Manual_P{pi}C{ci}R{ri}';entry={k:v for k,v in row.items()if k not in ('en','ru')};entry['text']=key;rows.append(entry)
    for lang in texts:texts[lang][key]=row['en'if lang=='EN'else 'ru']
 for lang,values in texts.items():
  path=ROOT/'42/media/lua/shared/Translate'/lang/'UI.json'
  previous=json.loads(path.read_text(encoding='utf-8-sig'));previous={k:v for k,v in previous.items()if not k.startswith('UI_F16_Manual_')};previous.update(values)
  path.write_text(json.dumps(previous,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 out=ROOT/'42/media/lua/client/F16/OperatorManual.lua'
 out.write_text("require 'VSC/OperatorManual'\nrequire 'VSC/AircraftSystems'\nF16=F16 or {}\nF16.OperatorManual="+lua(config)+"\nVSC.AircraftSystems.bind('Base.VSCF16Block40','manual',F16.OperatorManual)\nreturn F16.OperatorManual\n",encoding='utf-8')
 return data
if __name__=='__main__':build()
