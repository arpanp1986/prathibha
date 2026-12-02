from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json
R=Path(__file__).resolve().parents[1];D=R/'dist'
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.ids=set();self.duplicates=[];self.titles=0;self.h1=0;self.alt_errors=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='title':self.titles+=1
  if tag=='h1':self.h1+=1
  if 'id' in a:
   if a['id'] in self.ids:self.duplicates.append(a['id'])
   self.ids.add(a['id'])
  if tag=='img' and 'alt' not in a:self.alt_errors.append(a.get('src'))
  for k in ('href','src'):
   if k in a:self.links.append(a[k])
errors=[];pages=list(D.rglob('index.html'))
for p in pages:
 parser=Parser();parser.feed(p.read_text(encoding='utf-8'));assert parser.titles==1 and parser.h1==1,(p,parser.titles,parser.h1);assert not parser.duplicates and not parser.alt_errors
 for href in parser.links:
  u=urlsplit(href)
  if u.scheme or u.netloc:continue
  target=(p.parent/unquote(u.path)).resolve() if u.path else p
  if target.is_dir():target=target/'index.html'
  if not target.exists():errors.append(f'{p.relative_to(D)}: {href}')
assert not errors,errors
config=json.loads((R/'.pages.yml').read_text());assert all((R/x['path']).is_file() for x in config['content']);assert len(pages)==17
print(f'PASS: {len(pages)} pages; internal links/assets, headings, IDs, alt attributes, CMS content files')


home=json.loads((R/'content/home.json').read_text());page=(D/'index.html').read_text()
assert 'class="hero-photo hero-slider"' in page
try: expected=max(3000,min(15000,int(home.get('slider_seconds',5))*1000))
except (TypeError,ValueError): expected=5000
assert f'data-interval="{expected}"' in page
n=page.count('data-slide="')
if n>=2: assert 'aria-label="Previous image"' in page and 'aria-label="Next image"' in page and 'Pause automatic slideshow' in page
assert page.count('hero-slide is-active')==min(1,n)
settings=json.loads((R/'content/settings.json').read_text())
assert settings.get('theme','roots') in ('roots','hope','editorial')
assert 'assets/themes.css?' in page and 'class="theme-preview"' not in page
assert f'data-theme="{settings.get("theme","editorial")}"' in page
assert (D/'uploads/slider-test-education.svg').is_file()
config=json.loads((R/'.pages.yml').read_text())
assert config['media']['input']=='uploads' and config['media']['output']=='/uploads'
for item in config['content']:
    data=json.loads((R/item['path']).read_text())
    assert {f['name'] for f in item['fields']}==set(data),item['path']
print('PASS: slideshow markup, local test media, themes and CMS field coverage')

for slug,headings in {'sky':['LEAF','STEM','CTC','TAPE','Teacher training','Why SKY?'],'swwa':['AAA','skills training','awareness','Why SWWA?'],'coat':['governance','rights and responsibilities','health and wellness','public safety','equality','disaster management']}.items():
    actual=' '.join(x['heading'] for x in json.loads((R/f'content/{slug}.json').read_text())['sections']).lower()
    assert all(x.lower() in actual for x in headings),(slug,actual)
print('PASS: programme topic coverage')
