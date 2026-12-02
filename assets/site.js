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

/* Homepage carousel: auto rotation, explicit pause, keyboard/touch controls. */
document.querySelectorAll('.hero-slider').forEach(root=>{
 const slides=[...root.querySelectorAll('.hero-slide')],controls=root.querySelector('.slider-controls'),dots=[...root.querySelectorAll('.slider-dot')],toggle=root.querySelector('.slider-toggle'),region=root.querySelector('.hero-slides');
 if(slides.length<2||!controls)return;
 const motion=matchMedia('(prefers-reduced-motion: reduce)');let current=0,timer=null,paused=motion.matches,hover=false,focused=false,touch=null;
 const interval=Math.max(3000,Math.min(15000,Number(root.dataset.interval)||5000));
 const usable=i=>!slides[i].classList.contains('slide-unavailable');
 const count=()=>slides.filter((_,i)=>usable(i)).length;
 function stop(){if(timer!==null){clearTimeout(timer);timer=null;}}
 function sync(){toggle.textContent=paused?'Play':'Pause';toggle.setAttribute('aria-label',paused?'Start automatic slideshow':'Pause automatic slideshow');region.setAttribute('aria-live',paused?'polite':'off');controls.hidden=count()<2;}
 function show(i){if(!usable(i))return;current=i;slides.forEach((s,k)=>{s.classList.toggle('is-active',k===i);s.setAttribute('aria-hidden',String(k!==i));});dots.forEach((d,k)=>d.setAttribute('aria-current',String(k===i)));}
 function step(dir){for(let offset=1;offset<=slides.length;offset++){const i=(current+dir*offset+slides.length*2)%slides.length;if(usable(i)){show(i);break;}}}
 function schedule(){stop();if(!paused&&!hover&&!focused&&!document.hidden&&count()>1)timer=setTimeout(()=>{step(1);schedule();},interval);}
 function manual(dir){step(dir);schedule();}
 function fail(i){slides[i].classList.add('slide-unavailable');dots[i].hidden=true;if(i===current){if(count())step(1);else slides[i].classList.remove('is-active');}sync();schedule();}
 slides.forEach((s,i)=>{const image=s.querySelector('img');image.addEventListener('error',()=>fail(i),{once:true});if(image.complete&&!image.naturalWidth)fail(i);});
 root.querySelector('[data-prev]').addEventListener('click',()=>manual(-1));root.querySelector('[data-next]').addEventListener('click',()=>manual(1));
 dots.forEach((d,i)=>d.addEventListener('click',()=>{show(i);schedule();}));
 toggle.addEventListener('click',()=>{paused=!paused;sync();schedule();});
 root.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse'){hover=true;schedule();}});root.addEventListener('pointerleave',()=>{hover=false;schedule();});
 root.addEventListener('focusin',()=>{focused=true;schedule();});root.addEventListener('focusout',e=>{if(!root.contains(e.relatedTarget)){focused=false;schedule();}});
 root.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();manual(e.key==='ArrowLeft'?-1:1);}});
 root.addEventListener('touchstart',e=>{touch=e.changedTouches[0].clientX;},{passive:true});root.addEventListener('touchend',e=>{if(touch===null)return;const delta=e.changedTouches[0].clientX-touch;touch=null;if(Math.abs(delta)>55)manual(delta>0?-1:1);},{passive:true});
 document.addEventListener('visibilitychange',schedule);motion.addEventListener('change',e=>{if(e.matches)paused=true;sync();schedule();});
 sync();schedule();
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
