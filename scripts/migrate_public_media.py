"""Download and optimise public WordPress images referenced by editable content.
Never changes DNS or the original website. Failed assets retain their source URLs.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit, unquote
from urllib.request import Request, urlopen
from io import BytesIO
from PIL import Image, ImageOps
import base64, hashlib, json, re, time

ROOT=Path(__file__).resolve().parents[1]
CONTENT=ROOT/'content'
UPLOADS=ROOT/'uploads'/'original'
UPLOADS.mkdir(parents=True,exist_ok=True)
Image.MAX_IMAGE_PIXELS=50_000_000
docs={p:json.loads(p.read_text()) for p in sorted(CONTENT.glob('*.json'))}
settings=docs[CONTENT/'settings.json']
logos={x.get('image','') for x in settings.get('supporters',[])}|{settings.get('logo','')}
def source(v):
    if not isinstance(v,str): return False
    u=urlsplit(v)
    return u.scheme=='https' and u.hostname=='pratibhafoundation.org' and u.path.startswith('/wp-content/uploads/') and not u.username and not u.password
def walk(v):
    if source(v): yield v
    elif isinstance(v,list):
        for x in v: yield from walk(x)
    elif isinstance(v,dict):
        for x in v.values(): yield from walk(x)
urls=sorted({u for v in docs.values() for u in walk(v)})
def download(url):
    try:
        req=Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; PratibhaMigration/1.0)'})
        last=None
        for attempt in range(3):
            try:
                with urlopen(req,timeout=20) as response:
                    if not source(response.geturl()): raise ValueError('Unexpected redirect target')
                    raw=response.read(25_000_001)
                if len(raw)>25_000_000: raise ValueError('Image exceeds 25 MB')
                break
            except Exception as exc:
                last=exc
                if attempt==2: raise
                time.sleep(attempt+1)
        with Image.open(BytesIO(raw)) as check:
            if check.format not in {'JPEG','PNG','WEBP','GIF'}: raise ValueError('Unexpected image format')
            check.verify()
        with Image.open(BytesIO(raw)) as im:
            im=ImageOps.exif_transpose(im)
            im.thumbnail((1800,1800),Image.Resampling.LANCZOS)
            im=im.convert('RGBA' if 'A' in im.getbands() or 'transparency' in im.info else 'RGB')
            stem=re.sub(r'[^A-Za-z0-9_-]+','-',Path(unquote(urlsplit(url).path)).stem)[:65]
            name=hashlib.sha256(url.encode()).hexdigest()[:12]+'-'+stem+'.webp'
            dest=UPLOADS/name
            im.save(dest,format='WEBP',lossless=url in logos,quality=86,method=4)
            if url.endswith('/2024/07/3-1.png'):
                preview=im.copy()
                preview.thumbnail((300,150))
                buf=BytesIO()
                preview.save(buf,format='PNG')
                print('UNIDENTIFIED_LOGO_PREVIEW '+base64.b64encode(buf.getvalue()).decode(),flush=True)
        return url,{'local':'/uploads/original/'+name,'bytes':dest.stat().st_size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()}
    except Exception as exc: return url,{'error':str(exc)}
with ThreadPoolExecutor(max_workers=8) as pool:
    result=dict(pool.map(download,urls))
def replace(v):
    if isinstance(v,str) and v in result: return result[v].get('local',v)
    if isinstance(v,list): return [replace(x) for x in v]
    if isinstance(v,dict): return {k:replace(x) for k,x in v.items()}
    return v
for path,data in docs.items():
    updated=replace(data)
    if updated!=data: path.write_text(json.dumps(updated,ensure_ascii=False,indent=2)+'\n')
report={'attempted':len(urls),'downloaded':sum('local' in x for x in result.values()),'failed':sum('error' in x for x in result.values()),'assets':result}
(ROOT/'docs'/'media-migration-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('MEDIA_RESULT '+json.dumps({k:v for k,v in report.items() if k!='assets'}),flush=True)
for url,item in result.items():
    if 'error' in item: print('MEDIA_FAILURE '+url+' '+item['error'],flush=True)
