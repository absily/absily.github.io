import json,re,datetime
from pathlib import Path
from bs4 import BeautifulSoup
import requests
catalog=json.loads(Path('rights/arab-laws.json').read_text())
out={'updated':datetime.date.today().isoformat(),'documents':{}}
# Initial batch: explicit HTML sources, never guess missing legal text.
targets={'ly-1','om-1','sa-1','sa-2','dj-1','km-1','ye-1'}
for c in catalog['countries']:
 for l in c['laws']:
  if l['id'] not in targets:continue
  record={'source':l['url'],'title':l['title'],'status':'needs-review'}
  try:
   r=requests.get(l['url'],timeout=30,headers={'User-Agent':'RightsLibrary/1.0 (legal reference research)'})
   r.raise_for_status()
   soup=BeautifulSoup(r.content,'html.parser')
   for tag in soup.select('script,style,nav,header,footer,aside,form,noscript'):tag.decompose()
   candidates=soup.select('article,.entry-content,.post-content,main,.article-content')
   body=max(candidates,key=lambda x:len(x.get_text(strip=True))) if candidates else None
   if body is None:raise ValueError('No identifiable article body')
   text=body.get_text('\n',strip=True)
   matches=re.findall(r'(?m)^\s*(?:المادة|مادة|Article)\s*[\s(:（]*[0-9٠-٩]+',text,re.I)
   if len(text)<1500:raise ValueError('Text too short')
   record.update({'text':text,'numeric_heading_count':len(matches),'status':'extracted-unreviewed'})
  except Exception as e:record.update({'status':'fetch-failed','error':str(e)[:200]})
  out['documents'][l['id']]=record
Path('rights/national-review.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print({k:v['status'] for k,v in out['documents'].items()})
