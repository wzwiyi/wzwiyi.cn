#!/usr/bin/env python3
"""Build the static site from CMS-editable data. Python standard library only.

Visual language follows the reference EyouCMS template:
  dark photo hero -> white/grey content blocks -> dark banner -> brand request bar.
The same block vocabulary is used on the homepage and on every inner page.
"""
import json, os, re, shutil, html
from urllib.parse import quote as urlquote
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = ROOT / 'site'
DATA = ROOT / 'data'
BASE = 'https://wzwiyi.cn'

def E(s):
    return html.escape(str(s or ''), quote=True)

def load_json(name):
    with open(DATA / name, encoding='utf-8') as f:
        return json.load(f)

settings = load_json('settings.json')
products = load_json('products.json')
CAT_NAMES = {
    'hand-dryer': 'Hand Dryers',
    'hair-dryer': 'Hair Dryers',
    'soap-dispenser': 'Soap Dispensers',
    'air-freshener-dispenser': 'Air Fresheners',
    'faucet': 'Sensor Faucets',
}
CAT_ORDER = list(CAT_NAMES)

def load_posts():
    out = []
    for p in sorted((ROOT / 'content/posts').glob('*.md')):
        raw = p.read_text(encoding='utf-8')
        meta, body = {}, raw
        if raw.startswith('---'):
            parts = raw.split('---', 2)
            if len(parts) >= 3:
                for line in parts[1].strip().splitlines():
                    if ':' in line:
                        k, v = line.split(':', 1)
                        meta[k.strip()] = v.strip().strip('"')
                body = parts[2].strip()
        meta['body'] = body
        meta['slug'] = meta.get('slug') or p.stem
        if str(meta.get('draft', 'false')).lower() == 'true':
            continue
        out.append(meta)
    out.sort(key=lambda x: x.get('date', ''), reverse=True)
    return out

posts = load_posts()

def md_inline(s):
    s = E(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\[(.+?)\]\((https?://[^)]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    return s

def md(text):
    lines = text.splitlines()
    out, para = [], []
    def flush():
        if para:
            out.append('<p>' + md_inline(' '.join(para)) + '</p>')
            para.clear()
    for line in lines:
        t = line.strip()
        if not t:
            flush(); continue
        if t.startswith('## '):
            flush(); out.append('<h2>' + md_inline(t[3:]) + '</h2>')
        elif t.startswith('### '):
            flush(); out.append('<h3>' + md_inline(t[4:]) + '</h3>')
        elif t.startswith('- '):
            flush(); out.append('<li>' + md_inline(t[2:]) + '</li>')
        elif t.startswith('# '):
            flush(); out.append('<h2>' + md_inline(t[2:]) + '</h2>')
        else:
            para.append(t)
    flush()
    return '\n'.join(out)

def wa_link():
    return 'https://wa.me/' + E(settings.get('whatsapp', ''))

ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6L9 17l-5-5"/></svg>'

def header(active=''):
    def cls(key): return ' class="is-active" aria-current="page"' if active == key else ''
    menu = '\n'.join(
        f'          <a href="/products.html#{c}"><span>{CAT_NAMES[c]}</span><em>{sum(1 for p in products if p["category"]==c)} models</em></a>'
        for c in CAT_ORDER if any(p['category'] == c for p in products))
    return f'''<header class="site-header">
  <div class="container header-inner">
    <a class="brand" href="/index.html" aria-label="Wiyi Washroom Solutions — Home"><img src="/assets/img/site/logo-dark.png" alt="Wiyi Washroom Solutions" width="166" height="40"></a>
    <nav class="nav" aria-label="Main navigation">
      <a href="/index.html"{cls('home')}>Home</a>
      <div class="nav-item has-menu">
        <a href="/products.html" class="nav-link{' is-active' if active=='products' else ''}">Products
          <svg class="caret" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>
        </a>
        <div class="menu">
{menu}
          <a href="/products.html" class="menu-all"><span>View full range</span><em>{len(products)}</em></a>
        </div>
      </div>
      <a href="/about.html"{cls('about')}>About Us</a>
      <a href="/blog.html"{cls('blog')}>Blog</a>
      <a href="/contact.html"{cls('contact')}>Contact Us</a>
    </nav>
    <div class="header-contact">
      <a class="hc-item" href="tel:{E(settings.get('phone','').replace(' ',''))}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 01-2.2 2 19.8 19.8 0 01-8.6-3.1 19.5 19.5 0 01-6-6A19.8 19.8 0 012.1 4.2 2 2 0 014.1 2h3a2 2 0 012 1.7c.1 1 .4 1.9.7 2.8a2 2 0 01-.5 2.1L8.1 9.9a16 16 0 006 6l1.3-1.2a2 2 0 012.1-.5c.9.3 1.8.6 2.8.7a2 2 0 011.7 2z"/></svg><span>{E(settings.get('phone'))}</span></a>
      <a class="hc-item" href="mailto:{E(settings.get('email'))}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="M2.5 6.5l9.5 7 9.5-7"/></svg><span>{E(settings.get('email'))}</span></a>
    </div>
    <div class="header-actions">
      <a class="nav-search" href="/products.html" aria-label="Search products">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>
      </a>
      <button class="nav-toggle" type="button" aria-label="Toggle menu" aria-expanded="false"><span></span></button>
    </div>
  </div>
</header>'''

def footer():
    links = '\n'.join(f'        <li><a href="/products.html#{c}">{CAT_NAMES[c]}</a></li>' for c in CAT_ORDER)
    soc = settings.get('social', {})
    FB = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M22 12a10 10 0 10-11.6 9.9v-7H7.9V12h2.5V9.8c0-2.5 1.5-3.9 3.8-3.9 1.1 0 2.2.2 2.2.2v2.5h-1.3c-1.2 0-1.6.8-1.6 1.6V12h2.8l-.4 2.9h-2.4v7A10 10 0 0022 12z"/></svg>'
    IN = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.4 20.4h-3.5v-5.6c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9v5.7H9.4V9h3.4v1.6h.1a3.7 3.7 0 013.3-1.8c3.6 0 4.2 2.3 4.2 5.4v6.2zM5.3 7.4a2 2 0 110-4 2 2 0 010 4zM7.1 20.4H3.6V9h3.5v11.4z"/></svg>'
    YT = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M23 12s0-3.4-.4-5c-.3-.9-1-1.6-1.9-1.9C19 4.6 12 4.6 12 4.6s-7 0-8.7.5c-.9.3-1.6 1-1.9 1.9C1 8.6 1 12 1 12s0 3.4.4 5c.3.9 1 1.6 1.9 1.9 1.7.5 8.7.5 8.7.5s7 0 8.7-.5c.9-.3 1.6-1 1.9-1.9.4-1.6.4-5 .4-5zM9.8 15.5v-7l6 3.5-6 3.5z"/></svg>'
    return f'''<footer class="site-footer">
  <div class="container tpl-footer-grid">
    <div class="tpl-footer-col">
      <h4>CONTACT US</h4>
      <p>{E(settings.get('address'))}</p>
      <p><a href="mailto:{E(settings.get('email'))}">{E(settings.get('email'))}</a></p>
    </div>
    <div class="tpl-footer-col">
      <h4>REACH US</h4>
      <p><a href="tel:{E(settings.get('phone','').replace(' ',''))}">{E(settings.get('phone'))}</a></p>
      <p><a href="{wa_link()}" target="_blank" rel="noopener">WhatsApp</a></p>
    </div>
    <div class="tpl-footer-col">
      <h4>PRODUCTS</h4>
      <ul>{links}</ul>
    </div>
    <div class="tpl-footer-col tpl-footer-follow">
      <h4>FOLLOW</h4>
      <div class="tpl-social">
        <a href="{E(soc.get('facebook','#'))}" target="_blank" rel="noopener" aria-label="Facebook">{FB}</a>
        <a href="{E(soc.get('linkedin','#'))}" target="_blank" rel="noopener" aria-label="LinkedIn">{IN}</a>
        <a href="{E(soc.get('youtube','#'))}" target="_blank" rel="noopener" aria-label="YouTube">{YT}</a>
      </div>
    </div>
  </div>
  <div class="tpl-footer-bottom"><div class="container"><span>Copyright © <span data-year>2026</span> Hangzhou Wiyi Sanitary Ware Co., Ltd. All rights reserved.</span>
  <nav><a href="/index.html">HOME</a><a href="/about.html">ABOUT</a><a href="/products.html">PRODUCTS</a><a href="/blog.html">BLOG</a><a href="/contact.html">CONTACT</a></nav></div></div>
</footer>
<a class="wa-float" href="{wa_link()}" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">
  <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 00-8.6 15.1L2 22l5-1.3A10 10 0 1012 2zm0 18a8 8 0 01-4.1-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8 8 0 1112 20zm4.5-5.9c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.6 6.6 0 01-3.3-2.9c-.2-.4.2-.4.6-1.2a.5.5 0 000-.5c0-.1-.6-1.4-.8-1.9s-.4-.4-.6-.4h-.5a1 1 0 00-.7.3 3 3 0 00-.9 2.2 5.2 5.2 0 001.1 2.7 11.8 11.8 0 004.5 4 5 5 0 002.3.5 2.6 2.6 0 001.7-1.1 2.1 2.1 0 00.2-1.1c-.1-.1-.2-.2-.5-.3z"/></svg>
  <span>WhatsApp</span>
</a>'''

def page(title, body, active='', desc=None, extra_head='', bg='', canonical=None):
    noindex = '<meta name="robots" content="noindex, nofollow">' if settings.get('trialMode') else ''
    d = desc or settings.get('siteDescription', '')
    body_class = ' '.join(x for x in ['home' if active == 'home' else '', bg] if x)
    canon = canonical if canonical is not None else (BASE + '/')
    return f'''<!DOCTYPE html>
<html lang="en" data-theme="navy">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(d)}">
{noindex}
<link rel="canonical" href="{E(canon)}">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="stylesheet" href="/assets/css/theme.css">
<link rel="stylesheet" href="/assets/css/style.css">
<link rel="stylesheet" href="/assets/css/template.css">
{extra_head}
</head>
<body class="{body_class}">
{header(active)}
{body}
{footer()}
<script src="/assets/js/main.js" defer></script>
</body>
</html>
'''

# --------------------------------------------------------------------------
# Shared template blocks
# --------------------------------------------------------------------------

def page_hero(kicker, h1, lead, crumbs):
    """Dark photo hero used on every inner page."""
    crumb_html = ' / '.join(
        f'<a href="{E(href)}">{E(label)}</a>' if href else f'<span>{E(label)}</span>'
        for label, href in crumbs)
    return f'''<section class="tpl-page-hero">
<div class="tpl-page-hero-bg"></div>
<div class="container tpl-page-hero-inner">
<span class="tpl-kicker">{E(kicker)}</span>
<h1>{E(h1)}</h1>
<p>{E(lead)}</p>
<nav class="tpl-crumbs" aria-label="Breadcrumb">{crumb_html}</nav>
</div>
</section>'''

def sec_head(kicker, h2, text='', left=False):
    cls = ' left' if left else ''
    p = f'<p>{E(text)}</p>' if text else ''
    return f'''<div class="tpl-sec-head{cls}"><span class="tpl-kicker">{E(kicker)}</span><h2>{E(h2)}</h2>{p}</div>'''

def banner(text, btn1=('REQUEST A QUOTE', '/contact.html'), btn2=('CHAT ON WHATSAPP', wa_link())):
    b = ''
    if btn1:
        b += f'<a class="tpl-outline" href="{E(btn1[1])}">{E(btn1[0])}</a>'
    if btn2:
        b += f'<a class="tpl-outline" href="{E(btn2[1])}" target="_blank" rel="noopener">{E(btn2[0])}</a>'
    return f'''<section class="tpl-banner"><div class="container"><p>{E(text)}</p><div class="tpl-banner-btns">{b}</div></div></section>'''

def request_bar(text='Have a fixture list to quote?', btn='SEND SPEC'):
    return f'''<section class="tpl-request"><div class="container"><span>{E(text)}</span><a class="tpl-dark-btn" href="/contact.html">{E(btn)}</a></div></section>'''

def adv_block():
    """2x2 service grid + brand accent block (homepage block 4).

    Text comes from settings.json so it can be edited from the CMS.
    """
    items = settings.get('advantages') or []
    services_html = ''.join(
        f'<div class="tpl-svc"><span class="tpl-svc-ico">{CHECK}</span><div><h4>{E(i.get("title"))}</h4><p>{E(i.get("text"))}</p></div></div>'
        for i in items)
    return f'''<section class="tpl-adv"><div class="tpl-adv-left"><div class="tpl-adv-grid">{services_html}</div></div>
<div class="tpl-adv-accent"><div><h3>Fixtures specified for real-world restrooms.</h3><a class="tpl-dark-btn" href="/about.html">OUR APPROACH</a></div></div></section>'''

def product_card(p):
    href = '/products/' + E(p['slug']) + '/'
    title = re.sub(r'^' + re.escape(p['model']) + r'\s*', '', p['title'], flags=re.I) or p['title']
    return f'''<article class="product-card" data-cat="{E(p['category'])}">
<a class="pic" href="{href}"><img src="{E(p['image'])}" alt="{E(p['title'])}" loading="lazy" width="640" height="640"></a>
<div class="body"><span class="model">{E(p['model'])}</span><h3>{E(title)}</h3>
<p class="summary">{E(p.get('summary',''))}</p>
<a class="quote" href="/contact.html?product={urlquote(p['model']+' '+p['title'])}">Get a quote {ARROW}</a></div></article>'''

def write(rel, content):
    out = SITE / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding='utf-8')

# --------------------------------------------------------------------------
# Homepage
# --------------------------------------------------------------------------

def build_home():
    strip = ['f-826-hand-dryer.jpg','f-801a-hand-dryer.jpg','h-709b-hair-dryer.jpg',
             'wy-068-soap-dispenser.jpg','s-22-automatic-air-freshener-dispenser-300ml-320ml.jpg',
             'commercial-infrared-sensor-faucet-touchless-automatic-basin-tap-chrome-brass-ceramic-cartridge.jpg']
    strip_html = ''.join(f'<a class="tpl-strip-item" href="/products.html"><img src="/assets/img/products/{E(n)}" alt="Wiyi product" loading="lazy" width="640" height="640"></a>' for n in strip)
    icons = [
        ('Restroom Fit-Outs', 'Touchless hand drying, soap dispensing and faucets matched to hotel, office and public-facility specs.'),
        ('Specification Support', 'Drawings, voltage, finish and mounting options lined up with your project schedule — sample to container.'),
        ('One-Source Range', 'Hair dryers, air fresheners and sensor faucets that complete a consistent washroom package.'),
    ]
    icon_svg = ['<circle cx="12" cy="12" r="8"/><path d="M12 8v8M8 12h8"/>',
                '<rect x="4" y="7" width="16" height="10" rx="2"/><path d="M9 7V5h6v2"/>',
                '<path d="M4 12h16M12 4v16"/><circle cx="12" cy="12" r="4"/>']
    icons_html = ''.join(f'''<div class="tpl-col reveal"><div class="tpl-col-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{icon_svg[i]}</svg></div><h3>{E(t)}</h3><p>{E(d)}</p></div>''' for i,(t,d) in enumerate(icons))
    showcase = ['f-826-hand-dryer.jpg','h-709b-hair-dryer.jpg','wy-068-soap-dispenser.jpg']
    showcase_html = ''.join(f'<a class="tpl-show-item" href="/products.html"><img src="/assets/img/products/{E(n)}" alt="Wiyi product" loading="lazy" width="640" height="640"></a>' for n in showcase)

    body = f'''<section class="tpl-hero">
<div class="tpl-hero-bg"></div>
<div class="container tpl-hero-inner">
<div class="tpl-hero-copy">
<h1>WASHROOM FIXTURES FOR EVERY PROJECT</h1>
<p>TOUCHLESS, SPECIFICATION-READY RESTROOM EQUIPMENT</p>
<a class="tpl-outline" href="/products.html">Explore the range <span>&rsaquo;</span></a>
</div>
</div>
<div class="tpl-hero-dots"><i class="on"></i><i></i><i></i></div>
<a class="tpl-online" href="{wa_link()}" target="_blank" rel="noopener">Ask Our Team</a>
</section>

<section class="tpl-intro"><div class="container"><p>From a single guestroom to a full public restroom, Wiyi supplies touchless washroom fixtures with practical specification support — helping distributors, hotel groups and facility teams choose equipment that holds up in daily use.</p></div></section>

<section class="tpl-products"><button class="tpl-arrow tpl-arrow-l" type="button" aria-label="Previous products">&lsaquo;</button>
<div class="tpl-strip" data-tpl-strip>{strip_html}</div>
<button class="tpl-arrow tpl-arrow-r" type="button" aria-label="Next products">&rsaquo;</button>
<div class="tpl-products-btn"><a class="tpl-outline" href="/products.html">VIEW THE FULL RANGE</a></div></section>

{adv_block()}

{banner('Share your fixture schedule — we return model options, specification and lead time within one business day.')}

<section class="tpl-cols"><div class="container"><div class="tpl-cols-grid">{icons_html}</div></div></section>

<section class="tpl-showcase"><div class="container"><div class="tpl-show-grid">{showcase_html}</div></div></section>

{request_bar()}'''
    write('index.html', page(settings.get('siteTitle', 'Wiyi Washroom Solutions'), body, 'home', canonical=BASE + '/'))

# --------------------------------------------------------------------------
# Products
# --------------------------------------------------------------------------

def build_products():
    chips = f'<button class="filter-chip is-active" type="button" data-filter="all" aria-pressed="true">All products<em>{len(products)}</em></button>'
    for c in CAT_ORDER:
        n = sum(1 for p in products if p['category'] == c)
        if n: chips += f'<button class="filter-chip" type="button" data-filter="{c}" aria-pressed="false">{CAT_NAMES[c]}<em>{n}</em></button>'
    tiles = ''
    for c in CAT_ORDER:
        ps = [p for p in products if p['category'] == c]
        if not ps: continue
        tiles += f'''<a class="tpl-cat-tile" href="/products.html#{c}">
<span class="tpl-cat-img"><img src="{E(ps[0]['image'])}" alt="{E(CAT_NAMES[c])}" loading="lazy" width="640" height="640"></span>
<strong>{E(CAT_NAMES[c])}</strong><em>{len(ps)} models</em></a>'''

    body = f'''{page_hero('Washroom Fixtures', f'{len(products)} restroom models across five fixture lines',
  'Browse by fixture type to find a model for your fit-out, or send us your project specification for a tailored recommendation.',
  [('Home', '/index.html'), ('Washroom Fixtures', None)])}

<section class="tpl-cat-strip"><div class="container"><div class="tpl-cat-row">{tiles}</div></div></section>

<section class="tpl-product-section"><div class="container">
{sec_head('Fixture Range', 'Every restroom model', 'Each fixture can be matched to your voltage, plug, finish and mounting requirements — ask for the full datasheet on any model.')}
<div class="tpl-filter" role="group" aria-label="Filter fixtures by category">{chips}<span class="filter-count" data-product-count></span></div>
<div class="tpl-product-grid" data-product-grid>{''.join(product_card(p) for p in products)}</div>
<div class="tpl-load-more"><button type="button" data-load-more>Load more</button></div>
</div></section>

{banner('Send your fixture schedule and we will reply with model options, lead time and packing details within one business day.')}

{request_bar()}'''
    write('products.html', page('Washroom Fixtures — Touchless Hand Dryers, Dispensers & Sensor Faucets | Wiyi',
      body, 'products', bg='bg-products', canonical=BASE + '/products.html'))

    for p in products:
        specs = ''.join(f'<tr><th>{E(s.get("label"))}</th><td>{E(s.get("value"))}</td></tr>' for s in p.get('specs', []))
        spec_rows = specs or '<tr><th>Category</th><td>' + E(CAT_NAMES.get(p['category'], 'Products')) + '</td></tr><tr><th>Origin</th><td>Hangzhou, China</td></tr><tr><th>Certification</th><td>CE / RoHS</td></tr>'
        title = re.sub(r'^' + re.escape(p['model']) + r'\s*', '', p['title'], flags=re.I) or p['title']
        rel = [x for x in products if x['category'] == p['category'] and x['slug'] != p['slug']][:8]
        rel_html = ''.join(f'<a class="tpl-strip-item" href="/products/{E(x["slug"])}/"><img src="{E(x["image"])}" alt="{E(x["title"])}" loading="lazy" width="640" height="640"></a>' for x in rel)
        body2 = f'''{page_hero(CAT_NAMES.get(p['category'], 'Products'), p['model'] + ' — ' + title,
  p.get('summary', ''), [('Home', '/index.html'), ('Products', '/products.html'), (p['model'], None)])}

<section class="tpl-detail"><div class="container"><div class="tpl-detail-grid">
<div class="tpl-detail-media"><img src="{E(p['image'])}" alt="{E(p['title'])}" loading="lazy" width="640" height="640"></div>
<div class="tpl-detail-copy">
<span class="tpl-detail-model">{E(p['model'])}</span>
<h2>{E(p['title'])}</h2>
<p>{E(p.get('summary',''))}</p>
<table class="tpl-spec">{spec_rows}</table>
<div class="tpl-detail-actions">
<a class="tpl-btn-solid" href="/contact.html?product={urlquote(p['model']+' '+p['title'])}">Get a Quote {ARROW}</a>
<a class="tpl-btn-line" href="/products.html">All Products</a>
</div>
</div>
</div></div></section>

<section class="tpl-related"><div class="container">
<h3>More {E(CAT_NAMES.get(p['category'],'products'))}</h3>
<div class="tpl-strip" data-tpl-strip>{rel_html}</div>
</div></section>

{banner('Need this fixture matched to your voltage, finish or mounting drawing? Send us the project specification.')}

{request_bar()}'''
        write(f'products/{p["slug"]}/index.html', page(p['title'] + ' | Wiyi Washroom Solutions',
          body2, 'products', bg='bg-product', canonical=BASE + f'/products/{p["slug"]}/'))

# --------------------------------------------------------------------------
# Blog
# --------------------------------------------------------------------------

def build_blog():
    rows = ''
    for i, p in enumerate(posts, 1):
        rows += f'''<a class="tpl-post-row" href="/blog/{E(p['slug'])}/">
<span class="tpl-post-idx">{i:02d}</span>
<div><h3>{E(p.get('title'))}</h3>
<p class="tpl-post-meta"><em>{E(p.get('category'))}</em> · {E(p.get('date'))}</p>
<p class="tpl-post-excerpt">{E(p.get('description'))}</p></div>
<span class="tpl-post-cta"><span class="tpl-btn-line">Read {ARROW}</span></span>
</a>'''
    body = f'''{page_hero('Insights', 'Practical guides to specifying commercial washrooms',
  'Short, useful articles for facility managers, hospitality buyers and contractors — on hygiene, touchless fixtures and restroom planning.',
  [('Home', '/index.html'), ('Insights', None)])}

<section class="tpl-post-list"><div class="container">
{sec_head('Latest Articles', 'Notes from the washroom floor', 'Selection checklists, maintenance tips and specification advice for real projects.')}
{rows}
</div></section>

{banner('Need a written fixture recommendation for your project? Send the layout and our team will reply.')}

{request_bar()}'''
    write('blog.html', page('Insights — Commercial Washroom Planning & Fixture Guides | Wiyi',
      body, 'blog', bg='bg-blog', canonical=BASE + '/blog.html'))

    for p in posts:
        body2 = f'''{page_hero(p.get('category', 'Insights'), p.get('title', ''),
  p.get('description', ''), [('Home', '/index.html'), ('Insights', '/blog.html'), (p.get('date', ''), None)])}

<section class="tpl-article"><div class="container"><div class="tpl-article-inner">
<div class="prose">{md(p.get('body',''))}</div>
<p class="tpl-article-back"><a href="/blog.html">{ARROW} Back to all articles</a></p>
</div></div></section>

{request_bar()}'''
        write(f'blog/{p["slug"]}/index.html', page(p.get('title','') + ' | Wiyi Washroom Solutions',
          body2, 'blog', bg='bg-blog', canonical=BASE + f'/blog/{p["slug"]}/'))

# --------------------------------------------------------------------------
# About
# --------------------------------------------------------------------------

def build_about():
    a = settings.get('about', {})
    stats = settings.get('stats', [])
    stat_html = ''.join(f'<div class="tpl-stat-cell"><strong>{E(s.get("value"))}</strong><span>{E(s.get("label"))}</span></div>' for s in stats)
    steps = settings.get('steps') or []
    step_html = ''.join(
        f'<div class="tpl-step"><span class="tpl-step-no">{E(s.get("step"))}</span><h3>{E(s.get("title"))}</h3><p>{E(s.get("text"))}</p></div>'
        for s in steps)
    certs = settings.get('certifications') or []
    cert_html = ''.join(
        f'<div class="tpl-cert"><strong>{E(c.get("name"))}</strong><span>{E(c.get("text"))}</span></div>'
        for c in certs)

    body = f'''{page_hero('About Wiyi', a.get('title', ''),
  a.get('lead', ''), [('Home', '/index.html'), ('About Us', None)])}

<section class="tpl-about"><div class="container"><div class="tpl-about-grid">
<figure class="tpl-about-media"><img src="/assets/img/bg/about-facility.jpg" alt="Touchless fixtures in a commercial washroom" loading="lazy" width="1600" height="900"><figcaption>Specified for hotels, offices and public facilities</figcaption></figure>
<div class="tpl-about-copy">
<span class="tpl-kicker" style="color:var(--brand);border-color:var(--brand-line);background:var(--brand-t)">Our story</span>
<h2>From a Hangzhou workshop to restroom projects in 50+ markets</h2>
<p>{E(a.get('story1'))}</p>
<p>{E(a.get('story2'))}</p>
<div class="tpl-detail-actions"><a class="tpl-btn-solid" href="/products.html">Explore the range {ARROW}</a></div>
</div>
</div></div></section>

<section class="tpl-stat-band"><div class="container"><div class="tpl-stat-row">{stat_html}</div></div></section>

{adv_block()}

<section class="tpl-steps"><div class="container">
{sec_head('How we work', 'From fixture schedule to delivery')}
<div class="tpl-step-grid">{step_html}</div>
</div></section>

<section class="tpl-certs"><div class="container">
{sec_head('Certifications', 'Documented to the standards your market requires')}
<div class="tpl-cert-grid">{cert_html}</div>
</div></section>

{banner('Ask us for a sample, a mounting drawing or a project quotation for your washroom fit-out.')}

{request_bar()}'''
    write('about.html', page('About Us — Commercial Washroom Fixture Supply from Hangzhou | Wiyi',
      body, 'about', bg='bg-about', canonical=BASE + '/about.html'))

# --------------------------------------------------------------------------
# Contact
# --------------------------------------------------------------------------

def build_contact():
    opts = ''.join(f'<option value="{CAT_NAMES[c]}">{CAT_NAMES[c]}</option>' for c in CAT_ORDER)
    inquiry_email = E(settings.get('email', 'info@wzwiyi.cn'))
    form_action = f'https://formsubmit.co/ajax/{inquiry_email}'
    body = f'''{page_hero('Contact us', 'Share your washroom project — we reply within one business day.',
  'Send a fixture schedule, a mounting drawing, or simply the model numbers. We will come back with options, lead time and packing details.',
  [('Home', '/index.html'), ('Contact Us', None)])}

<section class="tpl-contact"><div class="container"><div class="tpl-contact-grid">
<div class="tpl-contact-info">
<span class="tpl-kicker">Project desk</span>
<h2>Talk to our specification team</h2>
<p>One point of contact in Hangzhou for model selection, drawings and export supply — no call centre, no reseller.</p>
<div class="tpl-contact-list">
<div class="tpl-contact-row"><small>Email</small><a href="mailto:{E(settings.get('email'))}">{E(settings.get('email'))}</a></div>
<div class="tpl-contact-row"><small>Phone / WhatsApp</small><a href="{wa_link()}" target="_blank" rel="noopener">{E(settings.get('phone'))}</a><span>{E(settings.get('hours'))}</span></div>
<div class="tpl-contact-row"><small>Address</small><strong>{E(settings.get('address'))}</strong></div>
</div>
</div>
<div class="tpl-form-card" id="inquiry">
<h2>Send your specification</h2>
<p>Fields marked * are required.</p>
<form class="form" action="{form_action}" method="POST" data-inquiry-form data-email="{inquiry_email}">
<input type="hidden" name="_subject" value="New washroom project inquiry from wzwiyi.cn">
<input type="hidden" name="_template" value="table">
<input type="hidden" name="_captcha" value="false">
<input type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">
<div class="field"><label for="name">Full name <i>*</i></label><input id="name" name="name" type="text" required autocomplete="name" placeholder="Your name"></div>
<div class="field"><label for="company">Company</label><input id="company" name="company" type="text" autocomplete="organization" placeholder="Company name"></div>
<div class="field"><label for="email">Email <i>*</i></label><input id="email" name="email" type="email" required autocomplete="email" placeholder="you@company.com"></div>
<div class="field"><label for="phone">Phone / WhatsApp</label><input id="phone" name="phone" type="tel" autocomplete="tel" placeholder="+1 555 000 0000"></div>
<div class="field"><label for="country">Country / market <i>*</i></label><input id="country" name="country" type="text" required autocomplete="country-name" placeholder="e.g. Germany, UAE, Brazil"></div>
<div class="field"><label for="interest">Fixture type <i>*</i></label><select id="interest" name="interest" required><option value="">Select a fixture type</option>{opts}<option value="Multiple fixtures / full washroom package">Multiple fixtures / full washroom package</option></select></div>
<div class="field full"><label for="message">Your requirements <i>*</i></label><textarea id="message" name="message" required placeholder="Model numbers, quantity, voltage / plug, finish or mounting needs, target delivery date…"></textarea></div>
<div class="tpl-form-foot"><button class="tpl-btn-solid" type="submit">Send Inquiry</button><small>Your details are used only to answer this inquiry.</small></div>
<div class="tpl-form-status" role="status" aria-live="polite"></div>
</form>
</div>
</div></div></section>

{request_bar('Have a fixture list to quote?', 'SEND SPEC')}'''
    write('contact.html', page('Contact Us — Washroom Project Specification & Quotation | Wiyi',
      body, 'contact', bg='bg-contact', canonical=BASE + '/contact.html'))

# --------------------------------------------------------------------------
# Static files
# --------------------------------------------------------------------------

def build_files():
    write('robots.txt', 'User-agent: *\nDisallow: /\n' if settings.get('trialMode') else 'User-agent: *\nAllow: /\n\nSitemap: https://wzwiyi.cn/sitemap.xml\n')
    urls = ['index.html','products.html','about.html','blog.html','contact.html'] + [f'products/{p["slug"]}/' for p in products] + [f'blog/{p["slug"]}/' for p in posts]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>https://wzwiyi.cn/{u}</loc></url>\n' for u in urls) + '</urlset>\n'
    write('sitemap.xml', sm)
    write('CNAME', 'wzwiyi.cn\n')
    write('.nojekyll', '')

def main():
    # Overwrite in place instead of deleting the directory: fast locally and on CI.
    SITE.mkdir(parents=True, exist_ok=True)
    if (ROOT/'assets').exists(): shutil.copytree(ROOT/'assets', SITE/'assets', dirs_exist_ok=True)
    if (ROOT/'favicon.ico').exists(): shutil.copy2(ROOT/'favicon.ico', SITE/'favicon.ico')
    build_home(); build_products(); build_blog(); build_about(); build_contact(); build_files()
    print('built', len(list(SITE.rglob('*.html'))), 'html files,', len(products), 'products,', len(posts), 'posts')

if __name__ == '__main__':
    main()
