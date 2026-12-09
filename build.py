# -*- coding: utf-8 -*-
import json, html, os, datetime
from content import *
DOMAIN="https://sanantoniosewerrepair.com"
BRAND="San Antonio Sewer Repair"
PHONE=None      # e.g. "(210) 555-0100" -> shows call buttons
EMAIL=None      # form endpoint; set to enable quote form
TODAY="2026-12-08"   # default publish date for pages that do not carry their own
E=html.escape
pages=[]  # (path, priority)

def jsonld(o): return '<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False)+'</script>'

def head(title,desc,path,img='og.jpg',extra=''):
    url=f"{DOMAIN}/{path}" if path!='index.html' else DOMAIN+"/"
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0f2a43"><link rel="icon" type="image/svg+xml" href="icon.svg">
<meta property="og:type" content="website"><meta property="og:site_name" content="{BRAND}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{DOMAIN}/img/{img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="styles.css">{extra}</head>'''

def cta_btn(cls='btn'):
    return (f'<a class="{cls}" href="tel:{"".join(c for c in PHONE if c.isdigit() or c=="+")}">Call {E(PHONE)}</a>' if PHONE else f'<a class="{cls}" href="contact.html">Get a free estimate</a>')

def header(active=''):
    nav=''.join(f'<a href="{h}"{" class=on" if active==k else ""}>{t}</a>' for k,h,t in [('s','services.html','Services'),('g','guides.html','Guides'),('f','faq.html','FAQ'),('a','about.html','About')])
    return f'''<body><a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap">Sewer emergency? SAWS emergency line: <a href="tel:2107047297">210-704-SAWS (7297)</a>, press 1, 24/7</div></div>
<header class="hd"><div class="wrap hd-in"><a class="logo" href="index.html"><img src="icon.svg" width="34" height="34" alt=""><span>San Antonio<br>Sewer Repair</span></a>
<nav class="nav" aria-label="Main">{nav}</nav>{cta_btn('btn sm')}</div></header><main id="main">'''

def footer():
    sv=''.join(f'<li><a href="{s["slug"]}.html">{s["name"]}</a></li>' for s in SERVICES)
    gd=''.join(f'<li><a href="{a["slug"]}.html">{E(a["title"].split("?")[0])}</a></li>' for a in ARTICLES[:5])
    return f'''</main><footer class="ft"><div class="wrap grid4"><div><strong>{BRAND}</strong><p>Independent information on sewer line repair, replacement and inspection in San Antonio, Texas. Facts are checked against SAWS, the City of San Antonio and Texas state sources.</p></div>
<div><strong>Services</strong><ul>{sv}</ul></div><div><strong>Guides</strong><ul>{gd}<li><a href="guides.html">All guides</a></li></ul></div>
<div><strong>Official sources</strong><ul><li><a href="https://www.saws.org/report-a-problem/" rel="noopener">SAWS emergencies</a></li><li><a href="https://tsbpe.texas.gov/consumer-information/" rel="noopener">Texas plumbing board</a></li><li><a href="https://texas811.org/i-want-to-dig/" rel="noopener">Texas811</a></li><li><a href="https://www.sa.gov/Directory/Departments/DSD/Contractor/Plumbing" rel="noopener">San Antonio permits</a></li></ul></div></div>
<div class="wrap fine">&copy; 2026 {BRAND}. Informational content, not legal or engineering advice. Price ranges are estimates, not quotes. Not affiliated with SAWS or the City of San Antonio. <a href="contact.html">Contact</a> &middot; <a href="sitemap.xml">Sitemap</a></div></footer></body></html>'''

def crumbs(items):
    ol=[{"@type":"ListItem","position":i+1,"name":n,"item":DOMAIN+"/"+h} for i,(n,h) in enumerate(items)]
    vis=' &rsaquo; '.join(f'<a href="{h}">{E(n)}</a>' if i<len(items)-1 else E(n) for i,(n,h) in enumerate(items))
    return f'<nav class="crumbs" aria-label="Breadcrumb">{vis}</nav>', {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":ol}

def faq_block(faq):
    items=''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q,a in faq)
    sch={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq]}
    return f'<section class="faq" id="faq"><h2>Frequently asked questions</h2>{items}</section>', sch

def sources(keys, checked="December 8, 2026"):
    li=''.join(f'<li><a href="{SRC[k][1]}" rel="noopener">{E(SRC[k][0])}</a></li>' for k in keys)
    return f'<section class="srcs"><h2>Sources</h2><ul>{li}</ul><p class="fine2">Checked {checked}. Rules and fees change; confirm with the agency before you act.</p></section>'

def write(path,content):
    open(path,'w',encoding='utf-8').write(content)

def contentpage(kind,d,all_items):
    path=d['slug']+'.html'
    parent=('Services','services.html') if kind=='s' else ('Guides','guides.html')
    cr,crs=crumbs([('Home','index.html'),parent,(d['name'] if kind=='s' else d['title'].split('?')[0],path)])
    secs=''.join(f'<h2>{E(h)}</h2>{b}' for h,b in d['sections'])
    fb,fs=faq_block(d['faq'])
    title=d['title'] if kind=='s' else d['title']+' | '+BRAND
    imgf=d.get('imgfile', d['img']+'.jpg')
    cls='hero-img diagram' if imgf.endswith('.svg') else 'hero-img'
    alt=d.get('alt', d.get('name',d['title'])+' in San Antonio, Texas')
    dims='width="1200" height="675"' if imgf.endswith('.svg') else 'width="1000" height="667"'
    ogf=d.get('ogimage', imgf)
    pub=d.get("date",TODAY)
    art={"@context":"https://schema.org","@type":"Article","headline":d['title'],"description":d['desc'],"image":DOMAIN+"/img/"+ogf,"datePublished":pub,"dateModified":pub,"author":{"@type":"Organization","name":BRAND},"publisher":{"@type":"Organization","name":BRAND,"url":DOMAIN},"mainEntityOfPage":DOMAIN+"/"+path}
    rel=''
    if kind=='a':
        others=[a for a in ARTICLES if a['slug']!=d['slug']][:4]
        rel='<aside class="rel"><h2>Related guides</h2><ul>'+''.join(f'<li><a href="{a["slug"]}.html">{E(a["title"])}</a></li>' for a in others)+'</ul></aside>'
    else:
        rel='<aside class="rel"><h2>Related guides</h2><ul>'+''.join(f'<li><a href="{a["slug"]}.html">{E(a["title"])}</a></li>' for a in ARTICLES[:4])+'</ul></aside>'
    side=f'''<aside class="card side"><h3>Need a licensed plumber?</h3><p>Request a free estimate and we will connect you with a Texas-licensed Responsible Master Plumber.</p>{cta_btn()}<p class="fine2">Verify any plumber's license at tsbpe.texas.gov.</p></aside>'''
    body=f'''{header('s' if kind=='s' else 'g')}<div class="wrap">{cr}<article class="art"><div class="kick">{E(d.get('tag','Service'))}</div><h1>{E(d['title'].split(' | ')[0])}</h1>
<p class="answer">{d['lead']}</p><img class="{cls}" src="img/{imgf}" alt="{E(alt)}" {dims} loading="eager">
<div class="cols"><div class="prose">{secs}{fb}{sources(d['src'], d.get('checked','December 8, 2026'))}</div><div>{side}{rel}</div></div></article></div>{footer()}'''
    write(path,head(title,d['desc'],path,img=ogf,extra=jsonld(art)+jsonld(fs)+jsonld(crs))+body)
    pages.append((path,'0.8',pub))

# home
def home():
    sv=''.join(f'<a class="card svc" href="{s["slug"]}.html"><img src="img/{s["img"]}.jpg" alt="" width="1000" height="667" loading="lazy"><h3>{s["name"]}</h3><p>{s["short"]}</p><span>Learn more &rarr;</span></a>' for s in SERVICES)
    ar=''.join(f'<a class="card art-c" href="{a["slug"]}.html"><span class="tag">{a["tag"]}</span><h3>{E(a["title"])}</h3><p>{E(a["lead"][:140].rsplit(" ",1)[0])}...</p></a>' for a in ARTICLES[:6])
    fb,fs=faq_block([(q,a) for q,a,_ in SITE_FAQ[:6]])
    org={"@context":"https://schema.org","@type":"WebSite","name":BRAND,"url":DOMAIN+"/"}
    body=f'''{header()}<section class="hero" style="background-image:linear-gradient(90deg,rgba(15,42,67,.92),rgba(15,42,67,.55)),url(img/hero.jpg)"><div class="wrap"><div class="kick lt">San Antonio, Texas</div><h1>Sewer line repair in San Antonio, done by licensed plumbers</h1>
<p class="answer lt">Sewer repair in San Antonio starts with a camera inspection, then a permitted repair, lining or replacement by a Texas-licensed plumber. We explain who is responsible (you or SAWS), what it costs and how to hire safely.</p>
<div class="actions">{cta_btn()}<a class="btn ghost" href="services.html">See services</a></div>
<ul class="trust"><li>Texas-licensed Master Plumbers only</li><li>City permits and inspections</li><li>SAWS rules explained</li></ul></div></section>
<section class="band"><div class="wrap grid3"><div><strong>1. Camera inspection</strong><p>See what is wrong before you pay for a fix.</p></div><div><strong>2. Written estimate</strong><p>Scope, method, permit and warranty in writing.</p></div><div><strong>3. Permitted repair</strong><p>Work inspected by the City of San Antonio.</p></div></div></section>
<section class="wrap sec"><h2>Sewer services in San Antonio</h2><div class="grid3">{sv}</div></section>
<section class="wrap sec split"><div><h2>Who is responsible for your sewer line?</h2><p>SAWS maintains the sewer lateral from the main to your property line or easement line. You maintain the pipe from there to your house. If the break is beyond your property line, you may qualify for the SAWS Sewer Lateral Reimbursement Program.</p><p><a class="btn" href="who-is-responsible-for-sewer-line-san-antonio.html">Read the rule</a></p></div><img src="img/about.jpg" alt="San Antonio neighborhood" width="1000" height="667" loading="lazy"></section>
<section class="wrap sec"><h2>Guides for San Antonio homeowners</h2><div class="grid3">{ar}</div><p><a href="guides.html">All guides &rarr;</a></p></section>
<section class="wrap sec">{fb}<p><a href="faq.html">More questions &rarr;</a></p></section>{footer()}'''
    write('index.html',head(f'{BRAND} | Sewer Line Repair, Replacement and Inspection in San Antonio, TX','Sewer line repair in San Antonio, TX: camera inspection, spot repair, trenchless lining and replacement. SAWS rules, permits, costs and licensed plumber checklist.','index.html',extra=jsonld(org)+jsonld(fs))+body)
    pages.append(('index.html','1.0',TODAY))

def listing(path,title,desc,h1,intro,items,kind):
    cr,crs=crumbs([('Home','index.html'),(h1,path)])
    cards=''.join(f'<a class="card svc" href="{i["slug"]}.html"><img src="img/{i["img"]}.jpg" alt="" width="1000" height="667" loading="lazy"><h3>{E(i.get("name") or i["title"])}</h3><p>{E(i.get("short") or i["desc"])}</p><span>Read more &rarr;</span></a>' for i in items)
    body=f'{header(kind)}<div class="wrap">{cr}<h1>{h1}</h1><p class="answer">{intro}</p><div class="grid3 sec">{cards}</div></div>{footer()}'
    write(path,head(title,desc,path,extra=jsonld(crs))+body); pages.append((path,'0.9',TODAY))

def faqpage():
    fb,fs=faq_block([(q,a) for q,a,_ in SITE_FAQ])
    cr,crs=crumbs([('Home','index.html'),('FAQ','faq.html')])
    links=''.join(f'<li><a href="{l}">{E(q)}</a></li>' for q,a,l in SITE_FAQ)
    body=f'{header("f")}<div class="wrap">{cr}<h1>Sewer repair FAQ for San Antonio</h1><p class="answer">Short answers to the questions San Antonio homeowners ask most about sewer repair, SAWS responsibility, permits, licenses and costs. Each links to a full guide.</p><div class="prose">{fb}<h2>Read the full guides</h2><ul>{links}</ul>{sources(["usr","backup","tsbpe","tx811","dsd","costs"])}</div></div>{footer()}'
    write('faq.html',head('Sewer Repair FAQ for San Antonio, TX | '+BRAND,'Answers on sewer line responsibility, SAWS reimbursement, permits, 811, licensed plumbers and cost in San Antonio.','faq.html',extra=jsonld(fs)+jsonld(crs))+body); pages.append(('faq.html','0.8',TODAY))

def about():
    cr,crs=crumbs([('Home','index.html'),('About','about.html')])
    body=f'''{header("a")}<div class="wrap">{cr}<h1>About {BRAND}</h1><p class="answer">{BRAND} is an independent information and referral site for homeowners in San Antonio, Texas. We explain how sewer repair works under SAWS and City rules, and we connect homeowners with Texas-licensed plumbers.</p>
<div class="cols"><div class="prose"><h2>How we research</h2><p>Every rule on this site is checked against a primary source: SAWS, the City of San Antonio Development Services Department, the Texas State Board of Plumbing Examiners and Texas811. Each page lists its sources and the date they were checked.</p><h2>How we handle prices</h2><p>We show published market ranges, not quotes, and say so on each page. The Texas State Board of Plumbing Examiners does not regulate plumbing prices, so we recommend several written estimates.</p><h2>Plumber licensing</h2><p>Plumbers we refer must hold a Texas Master Plumber license, and the Responsible Master Plumber's license number belongs on estimates and invoices. You can verify any license at <a href="https://tsbpe.texas.gov/consumer-information/" rel="noopener">tsbpe.texas.gov</a>.</p><h2>Independence</h2><p>We are not part of SAWS or the City of San Antonio. For emergencies call SAWS at 210-704-SAWS (7297).</p></div><div><img class="hero-img" src="img/about.jpg" alt="San Antonio neighborhood" width="1000" height="667"></div></div></div>{footer()}'''
    write('about.html',head('About | '+BRAND,'About San Antonio Sewer Repair: how we research SAWS and City rules and how we work with Texas-licensed plumbers.','about.html',extra=jsonld(crs))+body); pages.append(('about.html','0.5',TODAY))

def contact():
    cr,crs=crumbs([('Home','index.html'),('Contact','contact.html')])
    if EMAIL:
        form=f'''<form class="card form" action="https://formsubmit.co/{EMAIL}" method="POST"><label>Name<input name="name" required></label><label>Phone<input name="phone" type="tel" required></label><label>Email<input name="email" type="email"></label><label>ZIP code<input name="zip" inputmode="numeric" pattern="[0-9]{{5}}" required></label><label>What is happening?<textarea name="message" rows="4" required></textarea></label><input type="hidden" name="_subject" value="Sewer estimate request"><input type="text" name="_honey" style="display:none"><button class="btn" type="submit">Request a free estimate</button></form>'''
    else:
        form='<div class="card"><h3>Online requests open soon</h3><p>For an emergency, call SAWS at <a href="tel:2107047297">210-704-7297</a> (press 1) and a licensed plumber of your choice.</p></div>'
    body=f'''{header()}<div class="wrap">{cr}<h1>Get a free sewer repair estimate</h1><p class="answer">Tell us what is happening and your ZIP code. We will connect you with a Texas-licensed plumber serving San Antonio. In a sewer emergency, call SAWS first at 210-704-7297 and press 1.</p><div class="cols"><div>{form}</div><div class="card side"><h3>Before you hire anyone</h3><ul><li>Get the Responsible Master Plumber license number (starts with M).</li><li>Verify it at tsbpe.texas.gov.</li><li>Ask for a written estimate and the camera video.</li><li>Ask who pulls the city permit.</li></ul></div></div></div>{footer()}'''
    write('contact.html',head('Contact | Free Sewer Repair Estimate in San Antonio, TX','Request a free sewer repair estimate in San Antonio, TX from a Texas-licensed plumber.','contact.html',extra=jsonld(crs))+body); pages.append(('contact.html','0.6',TODAY))

def notfound():
    write('404.html',head('Page not found | '+BRAND,'Page not found','404.html').replace('<meta name="robots" content="index,follow,max-image-preview:large">','<meta name="robots" content="noindex">')+f'{header()}<div class="wrap sec"><h1>Page not found</h1><p>Try the <a href="index.html">home page</a>, our <a href="services.html">services</a> or <a href="guides.html">guides</a>.</p></div>{footer()}')

if __name__ == "__main__":
    for s in SERVICES: contentpage('s',s,SERVICES)
    for a in ARTICLES: contentpage('a',a,ARTICLES)
    home()
    listing('services.html','Sewer Repair Services in San Antonio, TX | '+BRAND,'Sewer line repair, replacement, trenchless lining, camera inspection, hydro jetting, cleanouts and emergency backup response in San Antonio.','Sewer services in San Antonio','Seven services that cover diagnosis, repair, replacement and prevention of sewer line problems in San Antonio homes.',SERVICES,'s')
    listing('guides.html','Sewer Repair Guides for San Antonio Homeowners | '+BRAND,'Plain-English guides on SAWS responsibility, costs, permits, 811, licensed plumbers and sewer backups in San Antonio.','Sewer repair guides','Direct answers on who is responsible, what it costs, which permits apply and how to hire a licensed plumber in San Antonio.',ARTICLES,'g')
    faqpage(); about(); contact(); notfound()
    # sitemap
    sm='<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{DOMAIN}/{"" if p=="index.html" else p}</loc><lastmod>{lm}</lastmod><priority>{pr}</priority></url>' for p,pr,lm in pages)+'</urlset>'
    write('sitemap.xml',sm)
    write('robots.txt',f'User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n')
    write('.nojekyll','')
    print(len(pages),'pages')
