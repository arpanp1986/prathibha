"""Browser smoke tests against the actual generated website.
External images are deliberately blocked for deterministic CI; they are tested separately before cutover.
Screenshots are review artifacts, not pixel-baseline comparisons.
"""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from urllib.parse import urlsplit
import json, os
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]; DIST=ROOT/'dist'; OUT=ROOT/'test-results'
OUT.mkdir(exist_ok=True)
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(DIST)))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
pages=json.loads((DIST/'search-index.json').read_text())
profile=os.environ.get('TEST_PROFILE','full')
assert profile in ('full','fast')
settings=json.loads((ROOT/'content/settings.json').read_text())
themes=('roots','hope','editorial') if profile=='full' else (settings.get('theme','editorial'),)
viewports=[(360,800),(768,1024),(1440,1000)] if profile=='full' else [(360,800),(1440,1000)]
print(f'TEST_PROFILE={profile}; {len(themes)*len(viewports)*len(pages)} page-layout combinations',flush=True)
def screenshot(page,name):
    if profile=='full': page.screenshot(path=str(OUT/name),full_page=True,animations='disabled')
def intercept(route):
    if urlsplit(route.request.url).hostname=='127.0.0.1': route.continue_()
    else: route.abort()
def setup(browser,w,h,motion='no-preference'):
    context=browser.new_context(viewport={'width':w,'height':h},reduced_motion=motion)
    context.route('**/*',intercept)
    # Standard navigation runs represent a visitor who has already dismissed
    # any real CMS promotion. Explicit fixture tests below still exercise
    # the modal as a first-time visitor. Never disable the production popup.
    import re, hashlib
    real_events=json.loads((ROOT/'content/events.json').read_text()).get('events') or []
    keys=[]
    for item in real_events:
        if item.get('popup') is not True: continue
        ident=str(item.get('event_id') or '').strip().lower()
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,79}',ident):
            ident=str(item.get('date') or '')+'-'+hashlib.sha256(str(item.get('title') or '').encode()).hexdigest()[:10]
        keys.append('pratibha-event-popup-'+ident)
    context.add_init_script("try { for (const key of "+json.dumps(keys)+") sessionStorage.setItem(key,'1'); } catch {}")
    page=context.new_page()
    errors=[]
    page.on('pageerror',lambda error: errors.append(str(error)))
    return context,page,errors
def no_overflow(page,label):
    widths=page.evaluate('''() => ({actual:document.documentElement.scrollWidth, expected:window.innerWidth})''')
    assert widths['actual']<=widths['expected']+1,(label,widths)
def active(page): return page.locator('.hero-slide.is-active').get_attribute('data-slide')
try:
    with sync_playwright() as p:
        browser=p.chromium.launch()
        # Test every generated page at three viewport widths under every theme.
        for theme in themes:
            for w,h in viewports:
                ctx,page,errors=setup(browser,w,h,'reduce')
                for entry in pages:
                    path=entry['path']
                    response=page.goto(base+(path+'/' if path else '')+'?theme='+theme,wait_until='load')
                    assert response and response.ok,(theme,w,path)
                    expect(page.locator('body')).to_have_attribute('data-theme',theme)
                    expect(page.locator('main h1')).to_have_count(1)
                    donation=page.locator('header .header-donate')
                    expect(donation).to_have_count(1)
                    expect(donation).to_be_visible()
                    expect(donation).to_have_text('Donate now')
                    payment=settings.get('donation_url')
                    expect(donation).to_have_attribute('href',payment or ('../donate/' if path else './donate/'))
                    dbox=donation.bounding_box()
                    brand=page.locator('header .brand').bounding_box()
                    assert dbox and brand and dbox['height']>=44 and dbox['x']>=brand['x']+brand['width']-1,(theme,w,path,dbox,brand)
                    assert dbox['x']+dbox['width']<=w-19,(theme,w,path,dbox)
                    expect(page.locator('.footer-action').get_by_role('link',name='Become a volunteer')).to_have_count(1)

                    no_overflow(page,(theme,w,path))
                    if path in ('volunteer','internship-program','contact'):
                        field={'volunteer':'volunteer_form','internship-program':'internship_form','contact':'contact_form'}[path]
                        action={'volunteer':'Apply to volunteer','internship-program':'Apply for an internship','contact':'Send an enquiry'}[path]
                        form=page.locator('.form-entry')
                        expect(form).to_have_count(1)
                        expect(form.get_by_role('link',name=action)).to_be_visible()
                        configured=str(settings.get(field) or '').strip()
                        target=configured if configured.startswith('https://') and urlsplit(configured).hostname else f'https://pratibhafoundation.org/{path}/'
                        expect(form.get_by_role('link',name=action)).to_have_attribute('href',target)
                        expect(form.get_by_role('link',name='Email the foundation')).to_be_visible()
                        expect(page.locator('main form')).to_have_count(0)
                    if path in ('sky','swwa','coat'):
                        data=json.loads((ROOT/f'content/{path}.json').read_text())
                        selected=data.get('image') or []
                        expect(page.locator('.programme-photo img')).to_have_count(int(bool(selected)))
                        if selected:
                            expected=('../'+selected[0].lstrip('/')) if selected[0].startswith('/uploads/') else selected[0]
                            expect(page.locator('.programme-photo img')).to_have_attribute('src',expected)
                        expect(page.locator('.programme-group')).to_have_count(4)
                        expect(page.locator('.programme-item')).to_have_count(sum(len(g.get('items') or []) for g in data['sections']))
                        expect(page.locator('.programme-nav a')).to_have_count(4)
                        activity=page.locator('.programme-group').filter(has=page.locator('ol.programme-items.activities'))
                        expect(activity).to_have_count(1)
                        expect(activity.locator('h2')).to_have_count(1)
                        expect(activity.locator('ol > li > h3')).to_have_count({'coat':6,'sky':4,'swwa':3}[path])
                        assert activity.locator('ol').evaluate("(el)=>getComputedStyle(el).listStyleType")=='decimal'
                        assert activity.locator('li').first.evaluate("(el)=>getComputedStyle(el).borderTopWidth")=='0px'
                        assert page.locator('.programme-nav').evaluate("(el)=>getComputedStyle(el).position")=='static'

                        # Each major section has its own visual panel; activities stay grouped.
                        panels=page.locator('.programme-group')
                        assert panels.nth(0).evaluate("(el)=>getComputedStyle(el).backgroundColor")!=activity.evaluate("(el)=>getComputedStyle(el).backgroundColor")
                        assert activity.evaluate("(el)=>parseFloat(getComputedStyle(el).paddingLeft)")>=17
                        assert activity.evaluate("(el)=>getComputedStyle(el).borderLeftWidth")=='4px'
                        assert activity.locator('li').first.evaluate("(el)=>getComputedStyle(el).backgroundColor")=='rgba(0, 0, 0, 0)'
                        assert page.locator('.programme-nav a').first.evaluate("(el)=>parseFloat(getComputedStyle(el).paddingLeft)")>=11
                        # No ghost timeline connectors: the old :not(:last-child)::after
                        # had higher specificity and was positioned against the panel.
                        for item in page.locator('.programme-item').all():
                            for pseudo in ('::before','::after'):
                                assert item.evaluate('(el,pseudo)=>getComputedStyle(el,pseudo).content',pseudo) in ('none','normal'),(path,theme,w,pseudo)
                        styles=panels.evaluate_all("(els)=>els.map(el=>{const s=getComputedStyle(el);return [s.borderLeftWidth,s.borderLeftColor,s.paddingLeft,s.borderRadius]})")
                        assert len({tuple(s) for s in styles})==1,(path,theme,w,styles)
                        for g in page.locator('.programme-group').all():
                            bounds=g.bounding_box()
                            assert bounds and bounds['x']>=20 and bounds['x']+bounds['width']<=w-19,(path,w,bounds)
                        expect(page.locator('.programme-cta a')).to_have_count(2)
                        expect(page.locator('.programme-related')).to_have_count(2)
                        if theme=='editorial':
                            page.locator('.programme-nav a').nth(2).click()
                            assert page.url.endswith('#programme-section-3')
                            screenshot(page,f'{path}-{w}.png')
                    if path=='gallery':
                        albums=json.loads((ROOT/'content/gallery.json').read_text())['albums']
                        expect(page.locator('.gallery [data-filter]')).to_have_count(len(albums))
                        expect(page.locator('.gallery .photo-link')).to_have_count(sum(len(set(a.get('images') or [])) for a in albums))
                        expect(page.locator('.gallery .album-cover')).to_have_count(sum(bool(a.get('images')) for a in albums))
                    if path=='team':
                        members=json.loads((ROOT/'content/team.json').read_text())['members']
                        expect(page.locator('.team-member')).to_have_count(len(members))
                        expect(page.locator('.team-member .placeholder')).to_have_count(0)
                        assert page.locator('.team-member h3').all_text_contents()==[m['name'] for m in members]
                        for card,member in zip(page.locator('.team-member').all(),members):
                            expect(card.locator('.team-photo')).to_have_count(1 if member.get('image') else 0)
                        if theme=='editorial': screenshot(page,f'team-{w}.png')
                    if path=='admin':
                        expect(page.get_by_role('link',name='Sign in to Pages CMS')).to_have_attribute('href','https://app.pagescms.org/')
                    if path:
                        head=page.locator('.page-head h1')
                        assert head.count()==1,(theme,w,path)
                        box=head.bounding_box()
                        font=head.evaluate('(el)=>parseFloat(getComputedStyle(el).fontSize)')
                        assert box and box['x']>=20 and font<=48.01,(theme,w,path,box,font)
                        for block in page.locator('.reading-block, main .wrap.section').all():
                            bounds=block.bounding_box()
                            if bounds:
                                assert bounds['x']>=20 or block.evaluate('(el)=>parseFloat(getComputedStyle(el).paddingLeft)')>=20,(theme,w,path,bounds)
                        if path=='about':
                            first=page.locator('.reading-block h2').first.bounding_box()
                            para=page.locator('.reading-block p').first.bounding_box()
                            cta=page.locator('.inner-cta h2').bounding_box()
                            assert first and para and cta
                            assert abs(first['x']-box['x'])<=1 and abs(para['x']-box['x'])<=1 and abs(cta['x']-box['x'])<=1,(theme,w,first,para,cta,box)
                            assert para['width']<=min(w-40,900),(theme,w,para)
                            assert page.locator('.page-head').bounding_box()['height']<=300,(theme,w)
                            screenshot(page,f'about-{theme}-{w}.png')
                    if not path:
                        hero=page.locator('.hero h1')
                        spacing=hero.evaluate('(el)=>parseFloat(getComputedStyle(el).letterSpacing)||0')
                        words=hero.evaluate('(el)=>parseFloat(getComputedStyle(el).wordSpacing)||0')
                        font=hero.evaluate('(el)=>parseFloat(getComputedStyle(el).fontSize)')
                        assert spacing>=0 and words>=0 and font<=70,(theme,w,spacing,words,font)
                        image=page.locator('.hero-slider').bounding_box()
                        copy=page.locator('.hero-copy').bounding_box()
                        quick=page.locator('.hero-quicklinks')
                        assert image and copy
                        if theme=='roots':
                            assert image['y']+image['height']<=copy['y']+1,(theme,w,image,copy)
                            assert page.locator('.mission').bounding_box()['y']<page.locator('.programme-section').bounding_box()['y']
                            expect(quick).to_be_hidden()
                        elif theme=='hope':
                            expect(quick).to_be_visible()
                            assert image['y']>=max(copy['y']+copy['height'],quick.bounding_box()['y']+quick.bounding_box()['height'])-1
                        else:
                            expect(quick).to_be_hidden()
                            if w>720: assert image['x']>copy['x']+copy['width']-1
                            else: assert image['y']>=copy['y']+copy['height']-1
                        if theme=='editorial':
                            assert page.locator('.hero').evaluate("(el)=>getComputedStyle(el).backgroundColor")=='rgb(19, 44, 64)'
                            assert page.locator('.impact-section').bounding_box()['y']<page.locator('.programme-section').bounding_box()['y']
                            assert page.locator('.programme-section').bounding_box()['y']<page.locator('.mission').bounding_box()['y']
                            expect(page.locator('.slide-message.is-active .actions a')).to_have_count(2)
                            # The permanent site H1 is pale blue; the changing H2 messages are white.
                            assert page.locator('.hero-site-heading').evaluate("(el)=>getComputedStyle(el).color")=='rgb(229, 237, 242)'
                            assert page.locator('.slide-message h2').evaluate_all("(els)=>els.every(el=>getComputedStyle(el).color==='rgb(255, 255, 255)')")
                            assert page.locator('.program-image img').first.evaluate("(el)=>getComputedStyle(el).objectFit")=='contain'
                        config=json.loads((ROOT/'content/settings.json').read_text())
                        impact=page.locator('.impact-stat')
                        expect(impact).to_have_count(len(config['impact']))
                        assert impact.locator('.impact-value').all_text_contents()==[str(x['value']) for x in config['impact']]
                        expect(page.locator('.supporter-tile')).to_have_count(len(config['supporters']))
                        assert page.locator('.supporter-name').all_text_contents()==[x['name'] for x in config['supporters']]
                        expect(page.locator('.hero-slide.is-active img')).to_be_visible()
                        assert page.locator('.hero-slide.is-active img').evaluate('(i)=>i.complete&&i.naturalWidth>0')
                        expect(page.locator('.slide-tile:visible')).to_have_count(3 if not page.locator('.slide-tile[data-start]:visible').count() else 4)
                        expect(page.locator('.slide-message.is-active')).to_have_count(1)
                        assert page.locator('.slide-message:not(.is-active)').evaluate_all('(els)=>els.every(el=>el.inert)')
                        assert page.locator('.slide-tile:visible').first.bounding_box()['height']>=44
                        screenshot(page,f'{theme}-{w}.png')
                assert not errors,(theme,w,errors)
                ctx.close()
            print('PASS: '+theme+' at '+', '.join(str(w) for w,h in viewports)+' pixels, all '+str(len(pages))+' pages',flush=True)
        # Slider: desktop rotation, paired text/image, persistent pause on manual selection.
        ctx,page,errors=setup(browser,1440,900)
        page.clock.install()
        page.goto(base,wait_until='load')
        page.mouse.move(2,2)
        expect(page.locator('.hybrid-controls')).to_be_visible()
        first=active(page)
        interval=int(page.locator('.hero-slider').get_attribute('data-interval'))
        assert 10000<=interval<=20000
        old_height=page.locator('.hybrid-hero').bounding_box()['height']
        page.clock.fast_forward(interval+100)
        assert active(page)!=first, 'Automatic slideshow did not advance'
        second=active(page)
        expect(page.locator('.slide-message.is-active')).to_have_attribute('data-message',second)
        page.get_by_role('button',name='Next slide').click()
        assert active(page)!=second
        page.get_by_role('button',name='Previous slide').click()
        assert active(page)==second
        expect(page.get_by_role('button',name='Start automatic slideshow')).to_be_visible()
        page.mouse.move(2,2)
        page.locator('h1').click()
        paused=active(page)
        page.clock.fast_forward(interval+500)
        assert active(page)==paused
        page.locator('.slide-tile:visible').first.click()
        assert active(page)==first
        expect(page.locator('.slide-message.is-active')).to_have_attribute('data-message',first)
        assert abs(page.locator('.hybrid-hero').bounding_box()['height']-old_height)<=2
        page.keyboard.press('ArrowRight')
        assert active(page)!=first
        expect(page.locator('.slide-tile').first).to_be_focused()
        paused=active(page)
        page.get_by_role('button',name='Start automatic slideshow').click()
        page.locator('h1').click()
        page.mouse.move(2,2)
        page.clock.fast_forward(interval+100)
        assert active(page)!=paused, 'Slideshow did not resume'
        config=json.loads((ROOT/'content/settings.json').read_text())
        if config['impact']:
            page.locator('.impact-grid').scroll_into_view_if_needed()
            page.clock.run_for(1200)
            expect(page.locator('.impact-value').first).to_have_text(str(config['impact'][0]['value']),timeout=4000)
        # Explicit QA preview remains possible, but bare URLs always use CMS default.
        default_theme=json.loads((ROOT/'content/settings.json').read_text()).get('theme','editorial')
        page.goto(base+'?theme=hope')
        expect(page.locator('body')).to_have_attribute('data-theme','hope')
        expect(page.locator('.theme-preview')).to_have_count(0)
        page.evaluate("sessionStorage.setItem('prathibha-preview-theme','roots')")
        page.goto(base+'project/')
        expect(page.locator('body')).to_have_attribute('data-theme',default_theme)
        page.goto(base)
        expect(page.locator('body')).to_have_attribute('data-theme',default_theme)
        expect(page.locator('.theme-preview')).to_have_count(0)
        expect(page.locator('.hero-quicklinks')).to_be_hidden() if default_theme!='hope' else expect(page.locator('.hero-quicklinks')).to_be_visible()
        # Search results and gallery filtering.
        page.goto(base+'search/')
        page.locator('#site-search').fill('volunteer')
        expect(page.locator('#results a').first).to_be_visible()
        assert 'volunteer' in page.locator('#results').inner_text().lower()
        page.goto(base+'gallery/')
        page.locator('#gallery-filter').fill('dental')
        expect(page.locator('.gallery [data-filter]:visible')).to_have_count(1)
        assert 'dental' in page.locator('.gallery [data-filter]:visible').inner_text().lower()
        assert not errors,errors
        ctx.close()
        print('PASS: automatic rotation, manual navigation, pause/play, CMS default theme and explicit QA preview, search, album filtering')
        # The real saved CMS entries must be visible in the rendered events list,
        # including with JavaScript disabled. Compare browser state to static HTML.
        for scripting in (False,True):
            ctx=browser.new_context(viewport={'width':390,'height':844},java_script_enabled=scripting)
            ctx.route('**/*',intercept)
            page=ctx.new_page()
            page.goto(base+'events/')
            # The static HTML and JS use the same IST day, independent of visitor timezone.
            from datetime import datetime
            from zoneinfo import ZoneInfo
            today=datetime.now(ZoneInfo('Asia/Kolkata')).date().isoformat()
            upcoming=page.locator('.event-upcoming-list .event-list-card')
            archived=page.locator('.event-past-list .event-list-card')
            assert upcoming.evaluate_all("(els,today)=>els.every(el=>el.dataset.eventArchived==='false'&&el.dataset.eventDate>=today)",today)
            assert archived.evaluate_all("(els,today)=>els.every(el=>el.dataset.eventArchived==='true'||el.dataset.eventDate<today)",today)
            assert page.locator('.no-upcoming').is_visible()==(upcoming.count()==0)
            assert page.locator('.no-past').is_visible()==(archived.count()==0)
            for card in upcoming.all(): expect(card).to_be_visible()
            page.goto(base)
            active_features=page.locator('.event-feature-card:visible')
            assert active_features.evaluate_all("(els,today)=>els.every(el=>el.dataset.eventStart<=today&&today<=el.dataset.eventEnd)",today)
            if active_features.count():
                expect(page.locator('.upcoming-events')).to_be_visible()
            no_overflow(page,'real CMS event presentation')
            ctx.close()
        print('PASS: actual CMS upcoming and past events visible with and without JavaScript')
        # Generated, isolated event fixtures: promotion, date cutoff, archive and dismissal.
        import tempfile, shutil, subprocess, sys
        from datetime import datetime, timezone
        with tempfile.TemporaryDirectory() as folder:
            fixture=Path(folder)
            for name in ('content','assets','scripts'):
                shutil.copytree(ROOT/name,fixture/name)
            (fixture/'uploads').mkdir()
            data=json.loads((fixture/'content/events.json').read_text())
            event={'event_id':'scheduled-fixture','title':'Scheduled fixture','date':'2030-01-02','description':'A test event only.','status':'Published','image':['/uploads/slider-test-education.svg'],'registration_url':'https://example.org/register','registration_deadline':'2030-01-01','promotion_start':'2030-01-01','promotion_end':'2030-01-02','feature_home':True,'feature_slider':True,'announcement_bar':True,'popup':True}
            data['events']=[event,dict(event,event_id='later-fixture',title='Later fixture',date='2030-01-03',promotion_end='2030-01-03',popup=False)]
            (fixture/'content/events.json').write_text(json.dumps(data),encoding='utf-8')
            subprocess.run([sys.executable,str(fixture/'scripts/build.py')],check=True,capture_output=True)
            markup=(fixture/'dist/index.html').read_text()
            event_markup=(fixture/'dist/events/index.html').read_text()
            cases=[(datetime(2029,12,31,18,29,tzinfo=timezone.utc),3,0,0),(datetime(2029,12,31,18,30,tzinfo=timezone.utc),4,2,2),(datetime(2030,1,1,18,30,tzinfo=timezone.utc),4,2,0),(datetime(2030,1,2,18,30,tzinfo=timezone.utc),4,1,0),(datetime(2030,1,3,18,30,tzinfo=timezone.utc),3,0,0)]
            for moment,count,features,registrations in cases:
                ctx,page,errors=setup(browser,1440,900,'reduce')
                page.clock.install(time=moment)
                page.route(base,lambda route: route.fulfill(status=200,content_type='text/html',body=markup))
                page.route(base+'events/',lambda route: route.fulfill(status=200,content_type='text/html',body=event_markup))
                page.goto(base)
                expect(page.locator('.slide-tile:visible')).to_have_count(count)
                expect(page.locator('.event-feature-card:visible')).to_have_count(features)
                expect(page.locator('.event-feature-card .event-register:visible')).to_have_count(registrations)
                expect(page.locator('.event-announcement:visible')).to_have_count(int(features>0))
                if features==2:
                    page.clock.fast_forward(3000)
                    expect(page.locator('.event-popup[open]')).to_have_count(1)
                    page.keyboard.press('Escape')
                    expect(page.locator('.event-popup[open]')).to_have_count(0)
                    page.reload()
                    page.clock.fast_forward(3000)
                    expect(page.locator('.event-popup[open]')).to_have_count(0)
                    page.locator('.event-dismiss-bar:visible').click()
                    expect(page.locator('.event-announcement:visible')).to_have_count(1)
                    page.locator('.event-dismiss-bar:visible').click()
                    expect(page.locator('.event-announcement:visible')).to_have_count(0)
                    page.locator('.slide-tile[data-start]:visible').click()
                    expect(page.locator('.slide-message.is-active h2')).to_have_text('Scheduled fixture')
                page.goto(base+'events/')
                expected_past=2 if count==3 and moment.year==2030 else 1 if features==1 else 0
                expect(page.locator('.event-past-list .event-list-card')).to_have_count(expected_past)
                expect(page.locator('.event-upcoming-list .event-list-card')).to_have_count(2-expected_past)
                assert not errors,errors
                ctx.close()
            # Confirm the full event feature fits narrow screens without overflow.
            ctx,page,errors=setup(browser,360,800,'reduce')
            page.clock.install(time=datetime(2030,1,1,12,tzinfo=timezone.utc))
            page.route(base,lambda route: route.fulfill(status=200,content_type='text/html',body=markup))
            page.goto(base)
            no_overflow(page,'event promotion mobile')
            page.clock.fast_forward(3000)
            expect(page.locator('.event-popup[open]')).to_have_count(1)
            no_overflow(page,'event popup mobile')
            page.get_by_role('button',name='Close event announcement').click()
            expect(page.locator('.event-popup[open]')).to_have_count(0)
            assert not errors,errors
            ctx.close()
        print('PASS: unified event surfaces, IST deadlines, archive, modal session dismissal and mobile layout')
        # No JavaScript: permanent first message and programme links remain available.
        ctx=browser.new_context(viewport={'width':360,'height':800},java_script_enabled=False)
        page=ctx.new_page()
        page.goto(base)
        expect(page.locator('.slide-message.is-active h2')).to_be_visible()
        expect(page.locator('.program .more')).to_have_count(3)
        expect(page.locator('.hybrid-controls')).to_be_hidden()
        ctx.close()
        # Mobile menu keyboard and navigation.
        ctx,page,errors=setup(browser,390,844,'reduce')
        page.goto(base)
        menu=page.locator('.menu')
        expect(menu).to_be_visible()
        expect(menu).to_have_attribute('aria-expanded','false')
        menu.click()
        expect(menu).to_have_attribute('aria-expanded','true')
        expect(page.locator('#navigation')).to_be_visible()
        page.keyboard.press('Escape')
        expect(menu).to_have_attribute('aria-expanded','false')
        menu.click()
        page.locator('#navigation').get_by_role('link',name='Our work').click()
        expect(page.locator('main h1')).to_have_text('Our programmes')
        no_overflow(page,'mobile programme page')
        page.goto(base)
        expect(page.get_by_role('button',name='Start automatic slideshow')).to_be_visible()
        assert not errors,errors
        ctx.close()
        # Mobile manual by default even without reduced motion.
        ctx,page,errors=setup(browser,390,844)
        page.clock.install()
        page.goto(base)
        expect(page.get_by_role('button',name='Start automatic slideshow')).to_be_visible()
        first=active(page)
        page.clock.fast_forward(25000)
        assert active(page)==first
        page.locator('.hybrid-hero').evaluate("""el=>{for(const [type,x,y] of [['touchstart',260,200],['touchend',90,205]]){const event=new Event(type,{bubbles:true});Object.defineProperty(event,'changedTouches',{value:[{clientX:x,clientY:y}]});el.dispatchEvent(event);}}""")
        assert active(page)!=first
        expect(page.locator('.slide-message.is-active')).to_have_attribute('data-message',active(page))
        assert not errors,errors
        ctx.close()
        print('PASS: mobile navigation, manual rotation, swipe and reduced motion')
        browser.close()
except Exception:
    # Collect a failure screenshot even on fast runs when the current page is still open.
    try:
        if 'page' in locals() and not page.is_closed():
            page.screenshot(path=str(OUT/'failure.png'),full_page=True,timeout=3000)
    except Exception:
        pass
    raise
finally:
    server.shutdown()
