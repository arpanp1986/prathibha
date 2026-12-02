"""Read-only audit of publicly visible media and links on the original site."""
from urllib.request import Request,urlopen
from urllib.parse import urljoin,urlsplit
from bs4 import BeautifulSoup
import json,re
BASE='https://pratibhafoundation.org/'
for path in ('','about/','gallery/','project/','team/','contact/','volunteer/','internship-program/','sky/','swwa/','coat/'):
    print('PAGE '+path,flush=True)
    try:
        req=Request(urljoin(BASE,path),headers={'User-Agent':'Mozilla/5.0 (compatible; PratibhaMigrationAudit/1.0)'})
        with urlopen(req,timeout=15) as r:
            raw=r.read(8_000_000)
        soup=BeautifulSoup(raw,'html.parser')
        widgets=soup.select('.elementor-widget')
        for w in widgets:
            typ=w.get('data-widget_type','')
            if not typ:continue
            heading=w.select_one('h1,h2,h3,h4,h5,h6')
            images=[]
            for img in w.select('img'):
                src=img.get('data-src') or img.get('data-lazy-src') or img.get('src') or ''
                if '/wp-content/uploads/' in src:images.append({'url':urljoin(BASE,src),'alt':img.get('alt','')})
            for a in w.select('a[href]'):
                src=a.get('href','')
                if '/wp-content/uploads/' in src and re.search(r'\.(png|jpe?g|webp|gif|svg)(?:\?|$)',src,re.I) and not any(x['url']==urljoin(BASE,src) for x in images):images.append({'url':urljoin(BASE,src),'alt':''})
            if heading or images:
                print(json.dumps({'widget':typ,'heading':heading.get_text(' ',strip=True) if heading else '', 'images':images},ensure_ascii=False),flush=True)
        # Support carousels may use background image URLs or JSON configuration.
        urls=sorted(set(re.findall(r'https?://(?:www\.)?pratibhafoundation\.org/wp-content/uploads/[^"\'<>\s\\]+',raw.decode('utf-8','replace').replace('\\/','/'))))
        if path in ('','about/','gallery/'):
            print('ASSET_URLS '+json.dumps(urls,ensure_ascii=False),flush=True)
    except Exception as ex:print('AUDIT_ERROR '+str(ex),flush=True)
