"""Copy currently referenced original images into uploads. Run on a networked machine BEFORE domain cutover. Review image rights/consents first. Does not scrape or import unpublished images."""
import json, hashlib, urllib.request
from pathlib import Path
from urllib.parse import urlsplit, unquote
R=Path(__file__).resolve().parents[1]; out=R/'uploads';out.mkdir(exist_ok=True); memo={}; errors=[]
def convert(x):
 if isinstance(x,dict):return {k:convert(v) for k,v in x.items()}
 if isinstance(x,list):return [convert(v) for v in x]
 if not isinstance(x,str):return x
 u=urlsplit(x)
 if u.scheme!='https' or u.hostname!='pratibhafoundation.org' or not u.path.startswith('/wp-content/uploads/'):return x
 if x in memo:return memo[x]
 name=hashlib.sha256(x.encode()).hexdigest()[:10]+'-'+Path(unquote(u.path)).name
 try:
  req=urllib.request.Request(x,headers={'User-Agent':'Pratibha-Website-Migration/1.0'})
  with urllib.request.urlopen(req,timeout=25) as r:
   if not r.headers.get_content_type().startswith('image/'):raise ValueError('Not an image')
   data=r.read(20_000_001)
   if len(data)>20_000_000:raise ValueError('Image exceeds 20 MB')
  (out/name).write_bytes(data);memo[x]='/uploads/'+name;return memo[x]
 except Exception as ex:errors.append((x,str(ex)));return x
for p in (R/'content').glob('*.json'):
 before=json.loads(p.read_text());after=convert(before)
 if before!=after:p.write_text(json.dumps(after,ensure_ascii=False,indent=2)+'\n')
print(f'Imported {len(memo)} unique images; {len(errors)} failures');print(*errors,sep='\n');raise SystemExit(bool(errors))
