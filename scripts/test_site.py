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
assert 'data-interval="5000"' in page if home.get('slider_seconds')==5 else 'data-interval=' in page
assert page.count('data-slide="')==1+len(home.get('hero_slides',[]))
assert 'aria-label="Previous image"' in page and 'aria-label="Next image"' in page and 'Pause automatic slideshow' in page
assert page.count('hero-slide is-active')==1
print('PASS: homepage slideshow markup, image count, initial active slide and controls')
