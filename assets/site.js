'use strict';
const menu=document.querySelector('.menu'), nav=document.querySelector('#navigation');
function closeMenu(){nav?.classList.remove('open');menu?.setAttribute('aria-expanded','false');}
menu?.addEventListener('click',()=>{const open=nav.classList.toggle('open');menu.setAttribute('aria-expanded',String(open));});
nav?.querySelectorAll('a').forEach(a=>a.addEventListener('click',closeMenu));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav?.classList.contains('open')){closeMenu();menu.focus();}});
document.querySelectorAll('img[src]').forEach(i=>{const fail=()=>{i.hidden=true;};i.addEventListener('error',fail);if(i.complete&&!i.naturalWidth&&i.getAttribute('src'))fail();});
const filter=document.querySelector('#gallery-filter');filter?.addEventListener('input',()=>{let n=0;document.querySelectorAll('[data-filter]').forEach(el=>{el.hidden=!el.dataset.filter.includes(filter.value.trim().toLowerCase());if(!el.hidden)n++;});document.querySelector('#gallery-count').textContent=n+' albums';});
const dialog=document.querySelector('.gallery-dialog');if(dialog&&dialog.showModal){document.querySelectorAll('.photo-link').forEach(a=>a.addEventListener('click',e=>{if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;e.preventDefault();const img=dialog.querySelector('img');img.src=a.href;img.alt=a.querySelector('img').alt;dialog.showModal();}));dialog.querySelector('button').addEventListener('click',()=>dialog.close());dialog.addEventListener('close',()=>dialog.querySelector('img').removeAttribute('src'));}
const search=document.querySelector('#site-search');if(search){fetch('../search-index.json').then(r=>{if(!r.ok)throw Error('Search unavailable');return r.json();}).then(data=>{const results=document.querySelector('#results'),status=document.querySelector('#search-status');function update(){const q=search.value.trim().toLowerCase();results.replaceChildren();const matches=data.filter(x=>!['admin','search'].includes(x.path)&&(!q||(x.title+' '+x.description).toLowerCase().includes(q)));for(const x of matches){const a=document.createElement('a');a.className='panel';a.href='../'+(x.path?x.path+'/':'');const h=document.createElement('h3');h.textContent=x.title;const p=document.createElement('p');p.textContent=x.description;a.append(h,p);results.append(a);}status.textContent=matches.length+' pages found';}search.addEventListener('input',update);update();}).catch(()=>{document.querySelector('#search-status').textContent='Search is unavailable. Use the navigation menu.';});}

/* Hybrid carousel. Permanent programme messages stay available in the
   programme cards below; only the selected message is keyboard-accessible. */
document.querySelectorAll('.hybrid-hero').forEach(root=>{
 const slides=[...root.querySelectorAll('.hero-slide')],messages=[...root.querySelectorAll('.slide-message')],tiles=[...root.querySelectorAll('.slide-tile')];
 const controls=root.querySelector('.hybrid-controls'),toggle=root.querySelector('.slider-toggle'),position=root.querySelector('.slide-position'),region=root.querySelector('.hero-copy');
 if(!slides.length||!controls)return;
 const motion=matchMedia('(prefers-reduced-motion: reduce)'),mobile=matchMedia('(max-width: 720px), (pointer: coarse)');
 let current=0,timer=null,paused=motion.matches||mobile.matches,hover=false,focused=false,touch=null;
 const interval=Math.max(10000,Math.min(20000,Number(root.querySelector('.hero-slider').dataset.interval)||12000));
 const eligible=()=>tiles.map((t,i)=>!t.hidden?i:-1).filter(i=>i>=0);
 function stop(){if(timer!==null){clearTimeout(timer);timer=null;}}
 function sync(){
   const available=eligible(),index=available.indexOf(current);
   toggle.textContent=paused?'Play':'Pause';
   toggle.setAttribute('aria-label',paused?'Start automatic slideshow':'Pause automatic slideshow');
   region.setAttribute('aria-live',paused?'polite':'off');
   position.textContent=(index+1)+' / '+available.length;
   controls.hidden=available.length<2;
 }
 function show(i){
   if(!eligible().includes(i))return;
   current=i;
   messages.forEach((m,k)=>{m.classList.toggle('is-active',k===i);m.setAttribute('aria-hidden',String(k!==i));m.inert=k!==i;});
   slides.forEach((s,k)=>{s.classList.toggle('is-active',k===i);s.setAttribute('aria-hidden',String(k!==i));});
   tiles.forEach((t,k)=>t.setAttribute('aria-current',String(k===i)));
   const image=slides[i].querySelector('img[data-src]');
   if(image){image.src=image.dataset.src;image.removeAttribute('data-src');}
   sync();
 }
 function step(dir){const available=eligible(),i=available.indexOf(current);if(available.length)show(available[(i+dir+available.length)%available.length]);}
 function schedule(){stop();if(!paused&&!hover&&!focused&&!document.hidden&&eligible().length>1)timer=setTimeout(()=>{step(1);schedule();},interval);}
 function manual(i){paused=true;show(i);schedule();}
 function manualStep(dir){paused=true;step(dir);schedule();}
 function todayIST(){const parts=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Kolkata',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());const value=k=>parts.find(p=>p.type===k).value;return value('year')+'-'+value('month')+'-'+value('day');}
 function refreshCampaign(){
   const today=todayIST();
   tiles.forEach((t,i)=>{
     if(!t.dataset.start)return;
     const available=t.dataset.start<=today&&today<=t.dataset.end;
     if(!available&&(messages[i].contains(document.activeElement)||t===document.activeElement))tiles[0].focus();
     t.hidden=messages[i].hidden=slides[i].hidden=!available;
   });
   if(!eligible().includes(current))show(eligible()[0]);else sync();
   schedule();
 }
 slides.forEach(s=>{const image=s.querySelector('img');if(image){const fail=()=>{image.hidden=true;};image.addEventListener('error',fail);if(image.hasAttribute('src')&&image.complete&&!image.naturalWidth)fail();}});
 root.querySelector('[data-prev]').addEventListener('click',()=>manualStep(-1));
 root.querySelector('[data-next]').addEventListener('click',()=>manualStep(1));
 tiles.forEach((t,i)=>t.addEventListener('click',()=>manual(i)));
 toggle.addEventListener('click',()=>{paused=!paused;sync();schedule();});
 root.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse'){hover=true;schedule();}});
 root.addEventListener('pointerleave',()=>{hover=false;schedule();});
 root.addEventListener('focusin',()=>{focused=true;schedule();});
 root.addEventListener('focusout',e=>{if(!root.contains(e.relatedTarget)){focused=false;schedule();}});
 root.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();manualStep(e.key==='ArrowLeft'?-1:1);}});
 root.addEventListener('touchstart',e=>{const p=e.changedTouches[0];touch={x:p.clientX,y:p.clientY};},{passive:true});
 root.addEventListener('touchend',e=>{if(!touch)return;const p=e.changedTouches[0],dx=p.clientX-touch.x,dy=p.clientY-touch.y;touch=null;if(Math.abs(dx)>55&&Math.abs(dx)>Math.abs(dy)*1.5)manualStep(dx>0?-1:1);},{passive:true});
 root.addEventListener('touchcancel',()=>{touch=null;},{passive:true});
 document.addEventListener('visibilitychange',refreshCampaign);
 for(const q of [motion,mobile])q.addEventListener('change',e=>{if(e.matches)paused=true;sync();schedule();});
 if(tiles.some(t=>t.dataset.start))setInterval(refreshCampaign,60000);
 refreshCampaign();show(0);schedule();
});

/* Preview-only design comparison; CMS controls the published default. */
(()=>{
 const valid=['roots','hope','editorial'],body=document.body,defaultTheme=body.dataset.theme||'editorial';
 const requested=new URLSearchParams(location.search).get('theme');
 function layout(t){
   const hero=document.querySelector('.hero-grid'),content=document.querySelector('.home-content');
   if(!hero||!content)return;
   const copy=hero.querySelector('.hero-copy'),slider=hero.querySelector('.hero-slider'),quick=hero.querySelector('.hero-quicklinks');
   if(t==='roots'){hero.append(slider,copy,quick);}
   else if(t==='hope'){hero.append(copy,quick,slider);}
   else{hero.append(copy,slider,quick);}
   const strip=content.querySelector('.strip'),mission=content.querySelector('.mission'),programmes=content.querySelector('.programme-section');
   const impact=content.querySelector('.impact-section');
   if(strip&&mission&&programmes){if(t==='roots'){strip.after(mission,programmes);if(impact)programmes.after(impact);}else if(t==='editorial'){strip.after(...[impact,programmes,mission].filter(Boolean));}else{strip.after(programmes,mission);if(impact)mission.after(impact);}}
 }
 const selected=valid.includes(requested)?requested:defaultTheme;
 body.dataset.theme=selected;
 layout(selected);
})();

/* Progressive impact count-up. Static final figures remain available to assistive technology. */
(()=>{const nodes=[...document.querySelectorAll('[data-count]')];if(!nodes.length||matchMedia('(prefers-reduced-motion: reduce)').matches||!('IntersectionObserver'in window))return;
 const target=document.querySelector('.impact-grid');const observer=new IntersectionObserver(entries=>{if(!entries.some(e=>e.isIntersecting))return;observer.disconnect();const start=performance.now(),duration=1000;function draw(now){const p=Math.min(1,(now-start)/duration),ease=1-Math.pow(1-p,3);nodes.forEach(el=>{const n=Number(el.dataset.count);el.textContent=p===1?el.dataset.final:Math.round(n*ease).toLocaleString('en-US')+(el.dataset.suffix||'');});if(p<1)requestAnimationFrame(draw);}nodes.forEach(el=>el.dataset.final=el.textContent);requestAnimationFrame(draw);},{threshold:.15});observer.observe(target);})();


/* The temporary link must never send a visitor back to the same page after cutover. */
document.querySelectorAll('.legacy-form-link').forEach(a=>{
 const destination=new URL(a.href);
 if(destination.hostname.replace(/^www\./,'')===location.hostname.replace(/^www\./,'')){
   a.hidden=true;
   const p=a.closest('.form-entry')?.querySelector('p');
   if(p)p.textContent='The online form is not configured yet. Please contact the foundation by email.';
 }
});
