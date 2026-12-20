# -*- coding: utf-8 -*-
"""ConvertHive static site generator.
Usage:  python3 build.py https://YOURNAME.github.io/converthive      (or a custom domain)
Writes the finished site into ./dist (ready to publish on GitHub Pages)."""
import os, sys, re, json, shutil, hashlib, html as _html
from urllib.parse import urlparse
from content import TOOLS, CATS, F
from guides import GUIDES
from reqs import REQS, CHECKED, CHECKED_H
from site_config import GA_ID, ADSENSE_ID, FEEDBACK_KEY, ENABLE_APPLY
if not ENABLE_APPLY:
    TOOLS = [t for t in TOOLS if t['cat'] != 'apply']
    CATS = {k: v for k, v in CATS.items() if k != 'apply'}
    REQS = []

SITE = 'ConvertHive'
TAGLINE = 'Free online file converter that never uploads your files'
SITE_URL = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get('SITE_URL', 'https://YOUR-USERNAME.github.io/converthive')).rstrip('/')
BASE = urlparse(SITE_URL).path.rstrip('/')
TODAY = '2026-12-20'
TODAY_H = 'December 20, 2026'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dist')
SRC = os.path.dirname(os.path.abspath(__file__))
e = _html.escape

# ------------------------------------------------------------------ helpers
def href(path=''):
    return f'{BASE}/{path}/' if path else f'{BASE}/'
def absurl(path=''):
    return f'{SITE_URL}/{path}/' if path else f'{SITE_URL}/'
def short(t):
    return re.sub(r'\s+(Converter|Online)$', '', t['h1']).replace(' (Favicon Generator)', '').replace(' (Text)', '')
def first_sentence(s):
    m = re.match(r'(.+?[.!?])(\s|$)', s.strip())
    return m.group(1) if m else s.strip()
def trim(s, n):
    s = ' '.join(s.split())
    if len(s) <= n: return s
    cut = s[:n - 1].rsplit(' ', 1)[0].rstrip(',;:.')
    return cut + '…'
def asset_v(name):
    with open(os.path.join(SRC, 'assets', name), 'rb') as fh:
        return hashlib.md5(fh.read()).hexdigest()[:8]
BY = {t['slug']: t for t in TOOLS}
RBY = {r['slug']: r for r in REQS}
CONTACT = (sys.argv[2] if len(sys.argv) > 2 else os.environ.get('CONTACT_EMAIL', '')).strip()

ICONS = {
 'image': '<path d="M4 5h16v14H4z"/><circle cx="9" cy="10" r="1.6"/><path d="m4 17 5-4 4 3 3-2 4 3"/>',
 'pdf':   '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
 'doc':   '<path d="M5 4h14v16H5z"/><path d="M8 9h8M8 13h8M8 17h5"/>',
 'data':  '<ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v6c0 1.7 3.1 3 7 3s7-1.3 7-3V6M5 12v6c0 1.7 3.1 3 7 3s7-1.3 7-3v-6"/>',
 'audio': '<path d="M4 10v4M8 7v10M12 4v16M16 8v8M20 11v2"/>',
 'apply': '<rect x="5" y="3" width="14" height="18" rx="2"/><circle cx="12" cy="10" r="2.6"/><path d="M8 17c.8-2 2.3-3 4-3s3.2 1 4 3"/>',
 'util':  '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/>',
}
def icon(k, size=20):
    return f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[k]}</svg>'

LOGO = '''<svg viewBox="0 0 40 40" width="34" height="34" aria-hidden="true"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffbe1a"/><stop offset="1" stop-color="#ff7a18"/></linearGradient></defs><path d="M20 2.5 35 11v18L20 37.5 5 29V11z" fill="url(#lg)"/><path d="M12.5 17.5h13m0 0-3.5-3.5m3.5 3.5L22 21M27.5 23.5h-13m0 0L18 20m-3.5 3.5L18 27" fill="none" stroke="#1c1300" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/></svg>'''
FAVICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffbe1a"/><stop offset="1" stop-color="#ff7a18"/></linearGradient></defs><path d="M20 2.5 35 11v18L20 37.5 5 29V11z" fill="url(#g)"/><path d="M12.5 17.5h13m0 0-3.5-3.5m3.5 3.5L22 21M27.5 23.5h-13m0 0L18 20m-3.5 3.5L18 27" fill="none" stroke="#1c1300" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/></svg>'''

# ---------------------------------------------------------- tool derived data
def tool_name(t): return short(t)

def chips(t):
    f, to = t.get('frm'), t.get('to')
    if f and to and f != to and f in F and (to in F or to in ('base64',)):
        return f'<span class="chips"><span class="chip">{e(F[f]["l"])}</span><span class="arrow">→</span><span class="chip to">{e(F[to]["l"] if to in F else to.upper())}</span></span>'
    if f and f == to and f in F:
        return f'<span class="chips"><span class="chip to">{e(F[f]["l"])}</span></span>'
    lab = (f or t['cat']).upper() if (f or '').upper() in ('ZIP', 'QR') else CATS[t['cat']]['name'].split(' ')[0]
    return f'<span class="chips"><span class="chip to">{e(lab)}</span></span>'

def why_of(t):
    if t.get('why'): return t['why']
    f, to = t['frm'], t['to']
    return f"{F[f]['pain']} {F[to]['gain']}"

def related_of(t, n=8):
    out = []
    def push(s):
        if s != t['slug'] and s in BY and s not in out: out.append(s)
    for x in TOOLS:
        if t['frm'] and t['to'] and x['frm'] == t['to'] and x['to'] == t['frm']: push(x['slug'])
    for x in TOOLS:
        if t['frm'] and x['frm'] == t['frm'] and x['cat'] == t['cat'] and x['to'] != x['frm']: push(x['slug'])
    for x in TOOLS:
        if t['to'] and x['to'] == t['to'] and x['cat'] == t['cat']: push(x['slug'])
    for x in TOOLS:
        if x['cat'] == t['cat']: push(x['slug'])
    return out[:n]

def desc_of(t):
    d = first_sentence(why_of(t))
    tail = ' Free, no sign-up, and your files never leave your device.'
    return trim(d, 160 - len(tail)).rstrip('…') + ('' if d.endswith(('.', '!', '?')) else '.') + tail if len(d) + len(tail) > 160 else d + tail

def title_of(t):
    for c in (f"{t['h1']} – Free, No Upload | {SITE}", f"{t['h1']} – Free & Private | {SITE}", f"{t['h1']} | {SITE}"):
        if len(c) <= 64: return c
    return t['h1'] + ' | ' + SITE

def faqs_of(t):
    f, to, cta = t['frm'], t['to'], t['cta']
    nm = tool_name(t)
    many = t['multi'] and t['mode'] in ('file', 'both') and not t['combine']
    fs = []
    how = {
        'file': f"Add your file{'s' if t['multi'] else ''} by dropping {'them' if t['multi'] else 'it'} onto the converter above or clicking Choose {'files' if t['multi'] else 'file'}. {'Adjust the options if you want to, then ' if t['opts'] else 'Then '}press “{cta}”. Your result appears in seconds and you can download it right away.",
        'both': f"Drop a file or paste your content into the box above{', adjust the options' if t['opts'] else ''}, then press “{cta}”. Copy the result or download it as a file.",
        'text': f"Paste or type your content into the box above{', adjust the options' if t['opts'] else ''}, then press “{cta}”. Copy the result or download it as a file.",
        'live': f"Type or paste your link or text into the box above. The code updates instantly. Choose a format and size, then download it.",
    }[t['mode']]
    fs.append((f"How do I use the {nm} tool?" if not (f and to and f != to and f in F and to in F) else f"How do I convert {F[f]['l']} to {F[to]['l']}?", how))
    fs += t['faq']
    if f and to and f != to and f in F and to in F:
        a, b = F[f], F[to]
        fs.append((f"What is the difference between {a['l']} and {b['l']}?", f"{a['what']} {b['what']}"))
        if a['lossy'] and not b['lossy']:
            qa = (f"Does converting {a['l']} to {b['l']} improve quality?", f"No. {a['l']} already discarded some detail when it was saved, and {b['l']} cannot bring it back. The benefit is that further edits and re-saves will not degrade the image or audio any more.")
        elif not a['lossy'] and b['lossy']:
            qa = (f"Will I lose quality converting {a['l']} to {b['l']}?", f"A little, because {b['l']} is a lossy format. You control the trade-off with the quality setting: at high settings the difference is hard to notice but the file is much smaller.")
        elif a['lossy'] and b['lossy']:
            qa = (f"Will I lose quality converting {a['l']} to {b['l']}?", f"Converting between two lossy formats causes a small additional quality loss. Use a high quality setting, and keep your original file.")
        else:
            qa = (f"Does converting {a['l']} to {b['l']} lose quality?", f"No. Both formats are lossless for this kind of content, so the conversion preserves what is in the original.")
        fs.append(qa)
    fs.append((f"Is the {nm} tool free? Do I need to sign up?", f"Yes, it is completely free. There is no account, no watermark, no daily conversion limit and no paywall. Because the work happens on your own device, there are no server costs that would force limits on you."))
    fs.append(("Are my files uploaded to a server?", "No. Everything runs locally in your browser with JavaScript. Your files are never sent to us or anyone else. You can verify this by opening your browser’s developer tools (Network tab) while converting, or by switching to airplane mode after the page has loaded."))
    fs.append(("Does it work on iPhone, Android, Mac and Windows?", "Yes. It works in any modern browser (Chrome, Edge, Safari, Firefox) on phones, tablets and computers. Very large files need more memory, so a laptop or desktop is best for big batches."))
    fs.append(("Is there a file size limit?", "There is no fixed limit. The practical limit is your device’s memory: most computers handle files of a few hundred megabytes, while phones are better suited to smaller files."))
    return fs

def steps_of(t):
    if t.get('steps'): return t['steps']
    plural = 's' if t['multi'] else ''
    if t['mode'] in ('text', 'live'):
        s1 = ('Enter your content', 'Type or paste your link or text into the box.')
    elif t['mode'] == 'both':
        s1 = ('Add your content', f"Drop a {t['fromLabel']} file or paste your content into the box.")
    else:
        s1 = (f"Add your {t['fromLabel']} file{plural}", f"Drag and drop {'them' if plural else 'it'} onto the converter or click Choose file{plural}." + (' You can also paste from the clipboard.' if t['paste'] else ''))
    return [s1,
            ('Choose your options', 'Optional: adjust quality, size, pages or format. The defaults work well for most cases.' if t['opts'] else 'No settings are needed; the defaults are tuned for the best result.'),
            (t['cta'], f"Press the “{t['cta']}” button. Processing happens instantly on your device."),
            ('Download your result', 'Save the file, or use “Download all as ZIP” when you have several files.' if t['multi'] else 'Save the file to your device.')]

def uses_of(t):
    u = list(t.get('uses') or [])
    for k in (t['frm'], t['to']):
        if k in F and F[k]['tip'] not in u and len(u) < 5 and k is not None:
            u.append(F[k]['tip'])
    return u

# ------------------------------------------------------------- page shell
CH_CFG = json.dumps({'ga': GA_ID, 'ads': ADSENSE_ID, 'fb': FEEDBACK_KEY, 'base': BASE}, separators=(',', ':'))
ADS_META = f'<meta name="google-adsense-account" content="{e(ADSENSE_ID)}">\n' if ADSENSE_ID else ''

def head(title, desc, path, jsonld, og_type='website', noindex=False, image='og.png'):
    canon = absurl(path)
    img = f'{SITE_URL}/assets/{image}'
    robots = 'noindex,follow' if noindex else 'index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1'
    ld = json.dumps({'@context': 'https://schema.org', '@graph': jsonld}, ensure_ascii=False, separators=(',', ':'))
    return f'''<!DOCTYPE html>
<html lang="en" data-base="{BASE}">
<head>
<meta charset="utf-8">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#f6a500">
<meta name="color-scheme" content="light dark">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{img}">
<link rel="icon" href="{BASE}/assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{BASE}/assets/logo-512.png">
<link rel="manifest" href="{BASE}/manifest.webmanifest">
{ADS_META}<script>window.CH_CFG={CH_CFG};</script>
<script>try{{var t=localStorage.getItem('ch-theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<link rel="stylesheet" href="{BASE}/assets/style.css?v={asset_v('style.css')}">
<script type="application/ld+json">{ld}</script>
</head>'''

NAV = ([('application-tools', 'Applications')] if ENABLE_APPLY else []) + [('image-tools', 'Image'), ('pdf-tools', 'PDF'), ('data-tools', 'Data'), ('audio-tools', 'Audio'), ('guides', 'Guides')]

def header(active=''):
    links = ''.join(f'<a href="{href(s)}"{" aria-current=page" if s == active else ""}>{n}</a>' for s, n in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="hdr"><div class="wrap">
<a class="logo" href="{href()}" aria-label="{SITE} home">{LOGO}<span>Convert<b>Hive</b></span></a>
<nav class="nav" id="site-nav" aria-label="Main">{links}</nav>
<button class="icon-btn" id="theme" type="button" aria-label="Toggle dark mode" title="Toggle dark mode"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10z"/></svg></button>
<button class="icon-btn" id="menu-btn" type="button" aria-label="Menu" aria-expanded="false" aria-controls="site-nav"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
</div></header>'''

def footer(studio=False, extra=''):
    app = ['compress-image-to-exact-kb', 'resize-crop-photo', 'clean-and-resize-signature', 'compress-pdf-to-size']
    pop = ['heic-to-jpg', 'png-to-jpg', 'webp-to-png', 'jpg-to-pdf', 'compress-image-to-100kb', 'image-to-pdf']
    pdf = ['merge-pdf', 'split-pdf', 'compress-pdf', 'pdf-to-jpg', 'rotate-pdf', 'pdf-to-word']
    dat = ['csv-to-json', 'json-to-csv', 'csv-to-excel', 'json-formatter', 'yaml-to-json', 'mp4-to-mp3']
    li = lambda ss: ''.join(f'<li><a href="{href(s)}">{e(tool_name(BY[s]))}</a></li>' for s in ss)
    app_col = f'<div><h4>Applications</h4><ul>{li(app)}<li><a href="{href("guides/photo-signature-size-requirements-cheat-sheet")}">Size cheat sheet</a></li></ul></div>' if ENABLE_APPLY else ''
    studio_tag = f'<script src="{BASE}/assets/studio.js?v={asset_v("studio.js")}" defer></script>\n' if studio else ''
    contact_li = f'<li><a href="{href("about")}#contact">Contact</a></li>' if CONTACT else ''
    return f'''<footer class="ftr"><div class="wrap">
<div class="fgrid"{' style="grid-template-columns:1.3fr repeat(5,1fr)"' if ENABLE_APPLY else ''}>
<div><a class="logo" href="{href()}">{LOGO}<span>Convert<b>Hive</b></span></a><p>{TAGLINE}. Every conversion runs in your browser.</p></div>
{app_col}<div><h4>Images</h4><ul>{li(pop)}</ul></div>
<div><h4>PDF</h4><ul>{li(pdf)}</ul></div>
<div><h4>Data &amp; audio</h4><ul>{li(dat)}</ul></div>
<div><h4>{SITE}</h4><ul><li><a href="{href('about')}">About</a></li><li><a href="{href('privacy')}">Privacy policy</a></li><li><a href="{href('terms')}">Terms of use</a></li><li><button type="button" class="linklike" data-cookie-settings>Cookie settings</button></li><li><a href="{href('feedback')}">Feedback</a></li><li><a href="{href('cloudconvert-alternative')}">CloudConvert alternative</a></li><li><a href="{href('guides')}">Guides</a></li><li><a href="{href('all-tools')}">All tools</a></li>{contact_li}<li><a href="{BASE}/sitemap.xml">Sitemap</a></li></ul></div>
</div>
<div class="copy"><span>© 2026 {SITE}. Free forever, private by design.</span><span>All {len(TOOLS)} tools run locally in your browser.</span></div>
</div></footer>
<script src="{BASE}/assets/app.js?v={asset_v('app.js')}" defer></script>
<script src="{BASE}/assets/consent.js?v={asset_v('consent.js')}" defer></script>
{studio_tag}{extra}</body></html>'''

def card(t):
    kwtxt = ' '.join([t['slug'].replace('-', ' '), t['h1'], t.get('kw', ''), CATS[t['cat']]['name'], t['frm'] or '', t['to'] or '']).lower()
    badge = '<span class="badge-new">NEW</span>' if t.get('new') else ''
    return f'''<a class="card" href="{href(t['slug'])}" data-card="{e(kwtxt)}">{badge}{chips(t)}<h3>{e(tool_name(t))}</h3><p>{e(trim(first_sentence(why_of(t)), 112))}</p></a>'''

def breadcrumbs(items):
    lis = ''.join(f'<li>{f"<a href={chr(34)}{u}{chr(34)}>{e(n)}</a>" if u else f"<span aria-current={chr(34)}page{chr(34)}>{e(n)}</span>"}</li>' for n, u in items)
    return f'<nav class="crumbs wrap" aria-label="Breadcrumb"><ol>{lis}</ol></nav>'

def ld_crumbs(items, path):
    return {'@type': 'BreadcrumbList', '@id': absurl(path) + '#crumbs', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(items)]}

ORG = {'@type': 'Organization', '@id': SITE_URL + '/#org', 'name': SITE, 'url': absurl(),
       'logo': {'@type': 'ImageObject', 'url': f'{SITE_URL}/assets/logo-512.png', 'width': 512, 'height': 512},
       'description': f'{SITE} is a free, privacy-first collection of online file converters and tools that run entirely in the browser.'}
if CONTACT: ORG['contactPoint'] = {'@type': 'ContactPoint', 'email': CONTACT, 'contactType': 'customer support'}
WEBSITE = {'@type': 'WebSite', '@id': SITE_URL + '/#website', 'url': absurl(), 'name': SITE, 'description': TAGLINE, 'inLanguage': 'en',
           'publisher': {'@id': SITE_URL + '/#org'},
           'potentialAction': {'@type': 'SearchAction', 'target': {'@type': 'EntryPoint', 'urlTemplate': f'{SITE_URL}/?q={{search_term_string}}'}, 'query-input': 'required name=search_term_string'}}

def faq_html(fs):
    return ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in fs)
def ld_faq(fs, path):
    return {'@type': 'FAQPage', '@id': absurl(path) + '#faq', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in fs]}

# --------------------------------------------------------------- tool page
def tool_page(t):
    path = t['slug']; cat = CATS[t['cat']]
    title, desc = title_of(t), desc_of(t)
    fs = faqs_of(t); steps = steps_of(t); rel = related_of(t); uses = uses_of(t)
    why = why_of(t)
    crumbs = [('Home', absurl()), (cat['name'], absurl(cat['slug'])), (tool_name(t), None)]
    crumbs_html = [('Home', href()), (cat['name'] + ' tools', href(cat['slug'])), (tool_name(t), None)]
    h1 = e(t['h1'])
    answer = f"{e(first_sentence(why))} Add your {'content' if t['mode'] in ('text', 'live') else 'file'} above, press <strong>{e(t['cta'])}</strong> and download the result. It is free, needs no sign-up, and nothing is uploaded."
    cfg = dict(slug=t['slug'], handler=t['handler'], mode=t['mode'], accept=t.get('accept', ''), multi=t['multi'], combine=t['combine'], opts=t['opts'], params=t['params'],
               fromLabel=t['fromLabel'], cta=t['cta'], showDelta=t['showDelta'], paste=t['paste'],
               textLabel=t.get('textLabel'), placeholder=t.get('placeholder'), sample=t.get('sample'),
               related=[[s, tool_name(BY[s])] for s in rel[:4]])
    cfg_json = json.dumps(cfg, ensure_ascii=False).replace('</', '<\\/')
    is_studio = bool(t.get('studio'))
    if is_studio:
        sc = dict(t['studio']); sc['editable'] = True
        conv_html = '<div class="wrap"><div class="studio" id="converter" data-studio="' + e(json.dumps(sc, ensure_ascii=False), quote=True) + '"></div></div>'
    else:
        conv_html = f'<div class="wrap" id="converter"></div>\n<script type="application/json" id="tool-config">{cfg_json}</script>'
    reqlinks = ''
    if t['cat'] == 'apply':
        reqlinks = '<section><div class="narrow prose"><h2>Check the exact rules for your application</h2><p>Each page lists the official size, format and KB limits, checked against the official source, with a ready-made resizer.</p><div class="tags">' + ''.join(f'<a href="{href(r["slug"])}">{e(r["short"])}</a>' for r in REQS) + '</div></div></section>'
    # format explainer boxes
    boxes = ''
    f, to = t['frm'], t['to']
    if f in F and to in F and f != to:
        boxes = f'''<section><div class="narrow"><h2>{F[f]["l"]} vs {F[to]["l"]}: what’s the difference?</h2><div class="two"><div class="box"><h3>What is {F[f]["l"]}?</h3><p>{e(F[f]["what"])}</p><p><strong>Why convert it:</strong> {e(F[f]["pain"])}</p></div><div class="box"><h3>What is {F[to]["l"]}?</h3><p>{e(F[to]["what"])}</p><p><strong>Why use it:</strong> {e(F[to]["gain"])}</p></div></div></div></section>'''
    elif f in F and f == to and f in ('json', 'csv', 'pdf'):
        boxes = f'''<section><div class="narrow"><div class="box"><h3>About {F[f]["l"]}</h3><p>{e(F[f]["what"])}</p></div></div></section>'''
    relhtml = ''.join(f'<a href="{href(s)}">{e(tool_name(BY[s]))}</a>' for s in rel)
    app_cat = 'MultimediaApplication' if t['cat'] in ('audio', 'image') else 'UtilitiesApplication'
    app = {'@type': 'WebApplication', '@id': absurl(path) + '#app', 'name': t['h1'], 'url': absurl(path), 'description': desc,
           'applicationCategory': app_cat, 'operatingSystem': 'Any (modern web browser)', 'browserRequirements': 'Requires JavaScript',
           'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'inLanguage': 'en',
           'publisher': {'@id': SITE_URL + '/#org'},
           'featureList': ['Runs 100% in your browser', 'Files are never uploaded', 'No sign-up or watermark', 'No daily limits', 'Works on mobile and desktop']}
    howto = {'@type': 'HowTo', '@id': absurl(path) + '#howto', 'name': f"How to use the {tool_name(t)} tool", 'totalTime': 'PT1M',
             'step': [{'@type': 'HowToStep', 'position': i + 1, 'name': n, 'text': d, 'url': absurl(path) + '#converter'} for i, (n, d) in enumerate(steps)]}
    page = {'@type': 'WebPage', '@id': absurl(path) + '#webpage', 'url': absurl(path), 'name': title, 'description': desc, 'isPartOf': {'@id': SITE_URL + '/#website'},
            'about': {'@id': absurl(path) + '#app'}, 'breadcrumb': {'@id': absurl(path) + '#crumbs'}, 'datePublished': TODAY, 'dateModified': TODAY, 'inLanguage': 'en',
            'primaryImageOfPage': {'@type': 'ImageObject', 'url': f'{SITE_URL}/assets/og.png'},
            'speakable': {'@type': 'SpeakableSpecification', 'cssSelector': ['h1', '.answer']}}
    ld = [ORG, WEBSITE, page, ld_crumbs(crumbs, path), app, ld_faq(fs, path), howto]
    body = f'''<body>
{header(cat['slug'])}
<main id="main">
{breadcrumbs(crumbs_html)}
<div class="wrap thead">
<h1>{h1.replace(' Converter', ' <em>Converter</em>') if ' Converter' in h1 else h1}</h1>
<p class="answer">{answer}</p>
</div>
{conv_html}
<div class="wrap"><p class="microtrust"><span>100% private: runs in your browser</span><span>No sign-up</span><span>No watermark</span><span>No limits</span></p></div>
<section><div class="narrow prose">
<h2>How to use the {e(tool_name(t))} tool</h2>
<ol class="steps">{''.join(f'<li><div><b>{e(n)}</b>{e(d)}</div></li>' for n, d in steps)}</ol>
</div></section>
<section><div class="narrow prose">
<h2>Why use ConvertHive for this?</h2>
<p>{e(why)}</p>
<div class="two">
<div class="box"><h3>Private by design</h3><ul><li>Files are processed on your device and never uploaded</li><li>No account, cookies or tracking needed</li><li>Works offline once the page has loaded</li></ul></div>
<div class="box"><h3>Built to be easy</h3><ul><li>No watermark, no daily limits</li><li>Drag, drop, done: results in seconds</li><li>Works on phones, tablets and desktops</li></ul></div>
</div>
{f"<h2>Common uses &amp; tips</h2><ul>{''.join(f'<li>{e(u)}</li>' for u in uses)}</ul>" if uses else ''}
</div></section>
{boxes}
<section><div class="narrow prose">
<h2>Frequently asked questions</h2>
{faq_html(fs)}
</div></section>
<section><div class="narrow prose">
<h2>Related tools</h2>
<div class="tags">{relhtml}<a href="{href(cat['slug'])}">All {e(cat['name'])} tools →</a></div>
<p class="updated">Last updated {TODAY_H}. Part of <a href="{href()}">{SITE}</a>, a free file converter that runs in your browser.</p>
</div></section>
{reqlinks}
</main>
{footer(is_studio)}'''
    return path, head(title, desc, path, ld) + '\n' + body

# ------------------------------------------------------- requirement pages
def kbt(kb):
    return f'{kb/1024:g} MB' if kb >= 1024 else f'{kb:g} KB'

def fmt_names(fs):
    return ' or '.join(x.upper().replace('JPEG', 'JPG') for x in fs)

def reject_reasons(r):
    out = []
    for p in r['parts']:
        ru = p['rules']; nm = p['label']
        if ru.get('maxKB') and ru.get('minKB'): out.append(f"{nm}: file size outside {kbt(ru['minKB'])} to {kbt(ru['maxKB'])}")
        elif ru.get('maxKB'): out.append(f"{nm}: file larger than {kbt(ru['maxKB'])}")
        elif ru.get('minKB'): out.append(f"{nm}: file smaller than {kbt(ru['minKB'])}")
        if ru.get('formats'): out.append(f"{nm}: wrong file type (needs {fmt_names(ru['formats'])})")
        if ru.get('exactW') or ru.get('minW') or ru.get('maxW'): out.append(f"{nm}: pixel dimensions outside the allowed size")
        for m in p['manual'][:2]: out.append(f"{nm}: {m[0].lower() + m[1:]} not met")
    seen = []
    for x in out:
        if x not in seen: seen.append(x)
    return seen[:10]

def dims_of(ru):
    d = []
    if ru.get('exactW'): d.append(f"{ru['exactW']} × {ru['exactH']} px" + (' (preferred)' if ru.get('soft') else ''))
    elif ru.get('minW') and ru.get('maxW'): d.append(f"{ru['minW']}×{ru.get('minH', '')} to {ru['maxW']}×{ru.get('maxH', '')} px")
    elif ru.get('minW'): d.append(f"min {ru['minW']} × {ru.get('minH', '?')} px")
    elif ru.get('maxW'): d.append(f"max {ru['maxW']} × {ru.get('maxH', '?')} px")
    return ', '.join(d)

def req_page(r):
    path = r['slug']
    title = f"{r['short']} – Free Resizer | {SITE}"
    if len(title) > 64: title = f"{r['short']} | {SITE}"
    tail = ' Free resizer & checker, nothing uploaded.'
    desc = trim(r['summary'], 160 - len(tail)).rstrip('…') + tail
    h1 = r['name'][0].upper() + r['name'][1:] + ' requirements'
    crumbs = [('Home', absurl()), ('Application tools', absurl('application-tools')), (r['short'], None)]
    rows = ''.join(f'<tr><th>{e(a)}</th><td>{e(b)} <span class="tag-{"off" if fl == "o" else "rec"}">{"OFFICIAL" if fl == "o" else "RECOMMENDED"}</span></td></tr>' for a, b, fl in r['table'])
    studios = ''
    for p in r['parts']:
        cfg = dict(p); cfg['editable'] = False
        studios += '<div class="studio" data-studio="' + e(json.dumps(cfg, ensure_ascii=False), quote=True) + '"></div>'
    docs = ''
    if r.get('docs'):
        docs = '<div class="warnbox"><strong>PDF documents:</strong> ' + '; '.join(f"{e(n)} must be {kbt(a)} to {kbt(b)}" for n, a, b in r['docs']) + f'. Use <a href="{href("compress-pdf-to-size")}">Compress PDF to a specific size</a> and enter the limit.</div>'
    srcs = ''.join(f'<li><a href="{e(u)}" rel="noopener" target="_blank">{e(l)}</a> <span style="color:var(--muted)">({e(n)})</span></li>' for l, u, n in r['sources'])
    why = reject_reasons(r)
    steps = [('Read the official numbers', 'Check the Quick specs table above. Every number comes from the official page listed under Sources.'),
             ('Add your file', 'Choose your photo, scan or signature image in the tool. HEIC iPhone photos work too.'),
             ('Position and adjust', 'Drag and zoom the frame, rotate if needed, and use the head-size guide where one is shown.'),
             ('Create and verify', 'Press the create button. A pass/fail list shows each rule the tool can measure.'),
             ('Check the manual list, then upload', 'Go through the checklist for background, expression and similar rules, then upload your file on the official site.')]
    fs = list(r['faq']) + [
        (f"Are these {r['name']} requirements up to date?", f"We checked every number against the official source listed on this page on {CHECKED_H}. Authorities and exam bodies change rules, so always confirm on the official application page before uploading."),
        ("Does this tool guarantee my file will be accepted?", f"No. The tool resizes, crops and compresses to the measurable limits (dimensions, file size, file type, DPI) and shows a pass/fail check. Acceptance also depends on rules a tool cannot judge, such as background, lighting and expression, and {r['org']} has the final say."),
        ("Is my photo uploaded to your server?", "No. Everything happens in your browser. Your photo, signature and documents never leave your device.")]
    howto = {'@type': 'HowTo', '@id': absurl(path) + '#howto', 'name': f"How to make a file meet the {r['name']} requirements", 'totalTime': 'PT3M',
             'step': [{'@type': 'HowToStep', 'position': i + 1, 'name': n, 'text': d} for i, (n, d) in enumerate(steps)]}
    app = {'@type': 'WebApplication', '@id': absurl(path) + '#app', 'name': f"{r['short']} resizer and checker", 'url': absurl(path), 'applicationCategory': 'MultimediaApplication',
           'operatingSystem': 'Any (modern web browser)', 'browserRequirements': 'Requires JavaScript', 'isAccessibleForFree': True,
           'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'publisher': {'@id': SITE_URL + '/#org'}}
    page = {'@type': 'WebPage', '@id': absurl(path) + '#webpage', 'url': absurl(path), 'name': title, 'description': desc, 'isPartOf': {'@id': SITE_URL + '/#website'},
            'about': {'@id': absurl(path) + '#app'}, 'breadcrumb': {'@id': absurl(path) + '#crumbs'}, 'datePublished': TODAY, 'dateModified': TODAY, 'lastReviewed': CHECKED, 'inLanguage': 'en',
            'citation': [{'@type': 'CreativeWork', 'name': l, 'url': u} for l, u, n in r['sources']],
            'speakable': {'@type': 'SpeakableSpecification', 'cssSelector': ['h1', '.answer']}}
    ld = [ORG, WEBSITE, page, ld_crumbs(crumbs, path), app, ld_faq(fs, path), howto]
    relreq = ''.join(f'<a href="{href(s)}">{e(RBY[s]["short"])}</a>' for s in r['related'] if s in RBY)
    tools = ''.join(f'<a href="{href(s)}">{e(tool_name(BY[s]))}</a>' for s in ['compress-image-to-exact-kb', 'resize-crop-photo', 'clean-and-resize-signature', 'compress-pdf-to-size'])
    step_html = ''.join(f'<li><div><b>{e(n)}</b>{e(d)}</div></li>' for n, d in steps)
    why_html = ''.join(f'<li>{e(x)}</li>' for x in why)
    body = f"""<body>{header('application-tools')}<main id="main">
{breadcrumbs([('Home', href()), ('Application tools', href('application-tools')), (r['short'], None)])}
<div class="wrap thead"><h1>{e(h1)}</h1><p class="answer">{e(r['summary'])} <strong>Checked against the official source on {CHECKED_H}.</strong></p></div>
<div class="wrap"><p class="microtrust"><span>Verified against official sources</span><span>Free, no sign-up</span><span>Your files never leave your device</span></p></div>
<section><div class="narrow prose"><div class="warnbox"><strong>Before you upload:</strong> {e(r['warn'])}</div>
<h2>Quick specs</h2><table class="spec"><tbody>{rows}</tbody></table>
<p style="font-size:.85rem;color:var(--muted)"><span class="tag-off">OFFICIAL</span> numbers are stated by {e(r['org'])}. <span class="tag-rec">RECOMMENDED</span> values are our defaults where the official page is silent.</p>{docs}</div></section>
<section><div class="wrap"><h2 style="text-align:center">Free resizer &amp; checker</h2><p class="sub" style="text-align:center;margin-inline:auto">Add your image. The tool crops, resizes and compresses it to these limits, then shows a pass/fail result for every rule it can measure.</p>
<div class="req-tabs">{studios}</div></div></section>
<section><div class="narrow prose"><h2>How to meet the requirement</h2><ol class="steps">{step_html}</ol>
<h2>Common reasons uploads are rejected</h2><ul>{why_html}</ul>
<h2>Frequently asked questions</h2>{faq_html(fs)}
<h2>Sources</h2><div class="srcbox"><p style="margin:0"><strong>Checked {CHECKED_H}</strong> against these official pages:</p><ul>{srcs}</ul>
<p style="margin:.6rem 0 0;font-size:.85rem;color:var(--muted)">{SITE} is an independent tool and is not affiliated with {e(r['org'])}. This page is a convenience summary: the official page always takes precedence.</p></div>
<h2>Related requirements and tools</h2><div class="tags">{relreq}{tools}<a href="{href('application-tools')}">All application tools →</a></div>
<p class="updated">Last verified {CHECKED_H}.</p></div></section>
</main>{footer(True)}"""
    return path, head(title, desc, path, ld) + '\n' + body

def cheatsheet_guide():
    def sizes(p):
        ru = p['rules']
        if ru.get('minKB') and ru.get('maxKB'): return f"{kbt(ru['minKB'])} to {kbt(ru['maxKB'])}"
        if ru.get('maxKB'): return f"max {kbt(ru['maxKB'])}"
        if ru.get('minKB'): return f"min {kbt(ru['minKB'])}"
        return 'not stated'
    rows = ''
    for r in REQS:
        for p in r['parts']:
            ft = fmt_names(p['rules'].get('formats', [])).replace(' OR ', ' / ') or 'not stated'
            rows += f'<tr><td><a href="{href(r["slug"])}">{e(r["short"])}</a><br><small>{e(p["label"])}</small></td><td>{e(ft)}</td><td>{e(sizes(p))}</td><td>{e(dims_of(p["rules"]) or "not stated")}</td></tr>'
    body = f"""<p>These are the file requirements published by each authority, checked against the official pages on {CHECKED_H}. “Not stated” means the official page does not give that number. Click an application for the full rules, sources and a free resizer.</p>
<table class="cmp"><thead><tr><th>Application</th><th>File type</th><th>File size</th><th>Pixel dimensions</th></tr></thead><tbody>{rows}</tbody></table>
<h2>How to hit a KB limit</h2><p>Use <a href="{href('compress-image-to-exact-kb')}">Compress Image to Exact KB Size</a>: enter a maximum (and a minimum if the form has one). The tool finds the best JPEG quality that fits.</p>
<h2>How to convert mm or cm to pixels</h2><p>Pixels = millimetres ÷ 25.4 × DPI. For example, 35 × 45 mm at 300 DPI is 413 × 531 pixels, and 2 × 2 inches at 300 DPI is 600 × 600 pixels.</p>
<h2>Rules change</h2><p>Exam bodies update specifications every cycle and governments revise photo rules. Treat this table as a quick reference and confirm on the official application page.</p>"""
    return dict(slug='photo-signature-size-requirements-cheat-sheet', title='Photo & Signature Size Requirements Cheat Sheet (2026)',
                h1='Photo and signature size requirements: quick reference (2026)',
                desc='File type, KB limit and pixel size for US, UK, Canada and China photos and India exam photos and signatures, each checked against the official source.',
                answer='<strong>Quick answer:</strong> limits vary by application, from 10 KB signatures to 10 MB passport photos. This table lists the official numbers for 12 popular applications.',
                tools=['compress-image-to-exact-kb', 'resize-crop-photo', 'clean-and-resize-signature', 'compress-pdf-to-size'], body=body,
                faq=[('What is the most common photo file size limit?', 'It varies: US visa photos allow up to 240 KB, UPSC photos 20 to 200 KB, JEE Main and NEET photos 10 to 200 KB, and the UK passport photo 50 KB to 10 MB.'),
                     ('Where do these numbers come from?', 'Directly from the official pages of each authority, listed on every requirement page with the date they were checked.')])

def req_hub_html():
    groups = {}
    for r in REQS: groups.setdefault(r['group'], []).append(r)
    out = '<section><div class="wrap"><h2>Official requirements, checked</h2><p class="sub">Pick your application to see the exact size, format and KB limits with the source link, plus a ready-made resizer.</p>'
    for g, rs in groups.items():
        cards = ''.join(f'<a class="card" href="{href(r["slug"])}"><span class="chips"><span class="chip to">VERIFIED</span></span><h3>{e(r["short"])}</h3><p>{e(trim(r["summary"], 120))}</p></a>' for r in rs)
        out += f'<h3 style="margin:1.4rem 0 .6rem">{e(g)}</h3><div class="grid">{cards}</div>'
    return out + '</div></section>'

# ---------------------------------------------------------------- hub pages
def cat_page(key):
    c = CATS[key]; path = c['slug']
    tools = [t for t in TOOLS if t['cat'] == key]
    title = f"{c['title']} | {SITE}"
    if len(title) > 66: title = f"{c['title']} | {SITE}"
    desc = trim(c['blurb'] + ' Free, no sign-up, files stay on your device.', 158)
    crumbs = [('Home', absurl()), (c['name'] + ' tools', None)]
    items = {'@type': 'ItemList', '@id': absurl(path) + '#list', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': absurl(t['slug']), 'name': t['h1']} for i, t in enumerate(tools)]}
    ld = [ORG, WEBSITE, {'@type': 'CollectionPage', '@id': absurl(path) + '#webpage', 'url': absurl(path), 'name': title, 'description': desc, 'isPartOf': {'@id': SITE_URL + '/#website'}, 'breadcrumb': {'@id': absurl(path) + '#crumbs'}, 'dateModified': TODAY}, ld_crumbs(crumbs, path), items]
    body = f'''<body>{header(path)}<main id="main">
{breadcrumbs([('Home', href()), (c['name'] + ' tools', None)])}
<div class="wrap thead"><h1>{e(c['title'].replace('Free ', 'Free <em>', 1) + '</em>' if False else c['title'])}</h1><p class="answer">{e(c['blurb'])} {e(c['pain'])}</p></div>
<section><div class="wrap"><div class="grid">{''.join(card(t) for t in tools)}</div></div></section>
{req_hub_html() if key == 'apply' else ''}
<section><div class="narrow prose"><h2>Why use {SITE} for {e(c['name'].lower())} tasks?</h2>
<p>Most online converters upload your files to a remote server, make you wait in a queue and limit how many you can convert per day. {SITE} works differently: the conversion code is downloaded into your browser and your files are processed on your own device. That means it is private, instant, free of daily limits and usable even on a slow connection once the page has loaded.</p>
<div class="tags">{''.join(f'<a href="{href(k["slug"])}">{e(k["name"])}</a>' for kk, k in CATS.items() if kk != key)}</div></div></section>
</main>{footer()}'''
    return path, head(title, desc, path, ld) + '\n' + body

def all_tools_page():
    path = 'all-tools'
    title = f"All {len(TOOLS)} Free Online File Converters & Tools | {SITE}"
    desc = f"Browse every {SITE} tool: image, PDF, document, data, audio and video converters plus utilities. All free, private and run in your browser."
    groups = ''
    for k, c in CATS.items():
        ts = [t for t in TOOLS if t['cat'] == k]
        groups += f'<div class="group" data-group="{k}"><h2><a href="{href(c["slug"])}" style="text-decoration:none">{e(c["name"])}</a> <small>{len(ts)} tools</small></h2><div class="grid">{"".join(card(t) for t in ts)}</div></div>'
    crumbs = [('Home', absurl()), ('All tools', None)]
    ld = [ORG, WEBSITE, {'@type': 'CollectionPage', '@id': absurl(path) + '#webpage', 'url': absurl(path), 'name': title, 'description': desc, 'isPartOf': {'@id': SITE_URL + '/#website'}, 'breadcrumb': {'@id': absurl(path) + '#crumbs'}}, ld_crumbs(crumbs, path)]
    body = f'''<body>{header()}<main id="main">{breadcrumbs([('Home', href()), ('All tools', None)])}
<div class="wrap thead"><h1>All <em>tools</em></h1><p class="answer">Every converter and utility in one place. Press <kbd>/</kbd> to search.</p>
<div class="finder" data-finder style="margin-top:1.2rem"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg><input type="search" placeholder="Search tools, e.g. heic, merge pdf, csv…" aria-label="Search tools" autocomplete="off"><kbd>/</kbd></div></div>
<div class="wrap">{groups}<p id="no-results" hidden>No tools match that search. Try “jpg”, “pdf” or “csv”.</p></div></main>{footer()}'''
    return path, head(title, desc, path, ld) + '\n' + body

# --------------------------------------------------------------------- home
HOME_FAQ = [
 ("What is ConvertHive?", "ConvertHive is a free online file converter and toolbox with more than 70 tools for images, PDFs, documents, spreadsheets and data, audio and video. Unlike most converters, every tool runs inside your browser, so your files are never uploaded to a server."),
 ("Is ConvertHive really free?", "Yes. There is no account, no watermark, no daily limit and no paid tier. Because conversions run on your own device, there are no per-file server costs to pass on."),
 ("Are my files safe and private?", "Your files never leave your device. The converter code is downloaded to your browser and processes the file locally. You can confirm in your browser’s Network tab that no file is sent anywhere."),
 ("Is ConvertHive a CloudConvert alternative?", "For common everyday conversions, yes: images, PDFs, spreadsheets, JSON, audio and more. If you need server-side formats such as video transcoding, e-books, CAD files, OCR or an API, a service like CloudConvert is the better fit. See our honest comparison page."),
 ("What file types can I convert?", "Popular conversions include HEIC to JPG, PNG to JPG, WebP to PNG, JPG to PDF, PDF to JPG, merge and split PDF, compress PDF and images, CSV to JSON, JSON to Excel, MP4 to MP3 and WAV to MP3, plus utilities like ZIP, QR codes and Base64."),
 ("Does it work on my phone?", "Yes. It works in modern mobile browsers on iPhone and Android. For very large files or big batches, a desktop or laptop is faster because it has more memory."),
]
FIXES = [
 ('The form says my photo must be between 20 and 50 KB', 'compress-image-to-exact-kb', 'Compress to exact KB'),
 ('My signature must be an exact size', 'clean-and-resize-signature', 'Signature cleaner'),
 ('My iPhone photos won’t open on Windows', 'heic-to-jpg', 'HEIC to JPG'),
 ('The form says my image must be under 100 KB', 'compress-image-to-100kb', 'Compress to 100KB'),
 ('My PDF is too large to email', 'compress-pdf-to-2mb', 'Compress PDF to 2MB'),
 ('A website rejects my WebP image', 'webp-to-jpg', 'WebP to JPG'),
 ('I need one PDF from several photos', 'jpg-to-pdf', 'JPG to PDF'),
 ('Excel shows weird characters in my CSV', 'json-to-csv', 'JSON to CSV (Excel-safe)'),
 ('I only need the audio from a video', 'mp4-to-mp3', 'MP4 to MP3'),
 ('I need to combine several PDFs', 'merge-pdf', 'Merge PDF'),
]
FIXES = [f for f in FIXES if f[1] in BY][:10]

def home_page():
    path = ''
    title = f"{SITE} – Free Online File Converter (No Upload, No Signup)"
    desc = "Convert images, PDFs, audio and data free in your browser: HEIC to JPG, merge and compress PDF, MP4 to MP3, CSV to JSON. Private: files never leave your device."
    tabs = '<button type="button" data-tab="all" aria-pressed="true">All tools</button>' + ''.join(f'<button type="button" data-tab="{k}" aria-pressed="false">{e(c["name"])}</button>' for k, c in CATS.items())
    groups = ''
    for k, c in CATS.items():
        ts = [t for t in TOOLS if t['cat'] == k]
        groups += f'<div class="group" data-group="{k}"><h2><a href="{href(c["slug"])}" style="text-decoration:none">{e(c["name"])}</a> <small>{len(ts)} tools</small></h2><div class="grid">{"".join(card(t) for t in ts)}</div></div>'
    fixes = ''.join(f'<a class="card" href="{href(s)}"><span class="chips"><span class="chip">Problem</span></span><h3>{e(p)}</h3><p>Fix it with <strong>{e(n)}</strong> →</p></a>' for p, s, n in FIXES)
    req_cards = '' if not REQS else ''.join(f'<a class="card" href="{href(r["slug"])}"><span class="chips"><span class="chip to">VERIFIED</span></span><h3>{e(r["short"])}</h3><p>{e(trim(r["summary"], 105))}</p></a>' for r in REQS[:6])
    apply_band = f'<section><div class="wrap"><h2>Make your photo, signature &amp; PDF meet the rules</h2><p class="sub">Resize to exact mm or pixels, hit an exact KB limit and see a pass/fail check, against rules we verified on official sources.</p><div class="grid">{req_cards}</div><p style="margin-top:1.2rem"><a class="btn primary" href="{href("application-tools")}">See all application tools</a></p></div></section>' if REQS else ''
    pillars = f'''<div class="pillars">
<div class="pillar"><div class="cat-ic">{icon('util')}</div><h3>Private by design</h3><p>Files are processed in your browser. Nothing is uploaded, so contracts, IDs and family photos stay yours.</p></div>
<div class="pillar"><div class="cat-ic">{icon('audio')}</div><h3>Instant, no queue</h3><p>No upload or download wait. Conversion starts the moment you drop a file, even for batches.</p></div>
<div class="pillar"><div class="cat-ic">{icon('doc')}</div><h3>Genuinely free</h3><p>No account, no watermark, no daily limit. There is no paywall hiding behind “free”.</p></div>
<div class="pillar"><div class="cat-ic">{icon('data')}</div><h3>Solves real annoyances</h3><p>Target-size compression, Excel-safe CSV, EXIF removal, HEIC support, page ranges: built around what people actually struggle with.</p></div>
</div>'''
    crumbs = []
    items = {'@type': 'ItemList', '@id': absurl() + '#tools', 'name': f'{SITE} tools', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': absurl(t['slug']), 'name': t['h1']} for i, t in enumerate(TOOLS)]}
    ld = [ORG, WEBSITE, {'@type': 'WebPage', '@id': absurl() + '#webpage', 'url': absurl(), 'name': title, 'description': desc, 'isPartOf': {'@id': SITE_URL + '/#website'}, 'about': {'@id': SITE_URL + '/#org'}, 'dateModified': TODAY,
                          'speakable': {'@type': 'SpeakableSpecification', 'cssSelector': ['h1', '.lead']}}, items, ld_faq(HOME_FAQ, path)]
    body = f'''<body>{header()}<main id="main">
<div class="hero"><div class="wrap">
<span class="eyebrow"><i></i> {len(TOOLS)} tools · 100% in your browser · nothing uploaded</span>
<h1>Convert anything. <em>Keep it private.</em></h1>
<p class="lead">Free online converters for images, PDFs, spreadsheets, audio and more. No sign-up, no watermark, and your files never leave your device.</p>
<div class="finder" data-finder><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg><input type="search" placeholder="What do you want to convert? e.g. heic to jpg, merge pdf…" aria-label="Search tools" autocomplete="off"><kbd>/</kbd></div>
<div class="trust">{''.join(f'<span><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5 9-10"/></svg> {x}</span>' for x in ['No upload', 'No signup', 'No watermark', 'No limits'])}</div>
</div></div>
<section><div class="wrap"><div class="tabs" role="group" aria-label="Tool categories">{tabs}</div>{groups}<p id="no-results" hidden>No tools match that search. Try “jpg”, “pdf” or “csv”.</p></div></section>
{apply_band}
<section><div class="wrap"><h2>Fix the problem you’re actually having</h2><p class="sub">Most people do not search for a format. They search for a fix. Start from the problem.</p><div class="grid">{fixes}</div></div></section>
<section><div class="wrap"><h2>Why people switch to {SITE}</h2><p class="sub">Most converters upload your file to a server, make you wait, cap you at a handful of conversions a day and nag you to upgrade. We took a different approach.</p>{pillars}</div></section>
<section><div class="narrow prose"><h2>Frequently asked questions</h2>{faq_html(HOME_FAQ)}<p style="margin-top:1.2rem">Looking for a comparison? Read our honest <a href="{href('cloudconvert-alternative')}">CloudConvert alternative</a> guide.</p></div></section>
</main>{footer()}'''
    return path, head(title, desc, path, ld) + '\n' + body

# -------------------------------------------------------------- info pages
def simple_page(path, title, desc, h1, inner, crumbs_name, extra_ld=None, answer=None, og_type='website', scripts=''):
    crumbs = [('Home', absurl()), (crumbs_name, None)]
    ld = [ORG, WEBSITE, {'@type': 'WebPage', '@id': absurl(path) + '#webpage', 'url': absurl(path), 'name': title, 'description': desc, 'isPartOf': {'@id': SITE_URL + '/#website'}, 'breadcrumb': {'@id': absurl(path) + '#crumbs'}, 'datePublished': TODAY, 'dateModified': TODAY}, ld_crumbs(crumbs, path)] + (extra_ld or [])
    body = f'''<body>{header()}<main id="main">{breadcrumbs([('Home', href()), (crumbs_name, None)])}
<div class="wrap thead"><h1>{h1}</h1>{f'<p class="answer">{answer}</p>' if answer else ''}</div>
<section><div class="narrow prose">{inner}<p class="updated">Last updated {TODAY_H}.</p></div></section></main>{footer(extra=scripts)}'''
    return path, head(title, desc, path, ld, og_type) + '\n' + body

def about_page():
    inner = f'''<h2>What {SITE} is</h2>
<p>{SITE} is a free toolbox of {len(TOOLS)} file converters and utilities for images, PDFs, documents, spreadsheets, data, audio and video. It exists for one reason: everyday file jobs should not require handing your files to a stranger’s server, creating an account, or fighting a paywall.</p>
<h2>How it works</h2>
<p>When you open a tool, your browser downloads a small amount of code (and, for some tools, an open-source library such as pdf-lib, SheetJS or lamejs). When you drop a file, that code processes it locally using your device’s own memory and processor. The result is created in your browser and handed to you as a download. There is no upload step, so there is no server that could store, scan or leak your file.</p>
<h2>What it can and cannot do</h2>
<div class="two"><div class="box"><h3>Good at</h3><ul><li>Image conversion, compression and resizing</li><li>Merging, splitting, rotating and compressing PDFs</li><li>CSV, JSON, Excel, XML and YAML conversion</li><li>Audio conversion and extracting audio from video</li><li>ZIP, QR codes and Base64</li></ul></div>
<div class="box"><h3>Not the right tool for</h3><ul><li>Video transcoding or very large video files</li><li>Pixel-perfect PDF to Word/Excel (tables, columns, images)</li><li>OCR of scanned documents</li><li>E-books, CAD and other specialist formats</li><li>Automated conversion through an API</li></ul></div></div>
<p>We would rather tell you that than waste your time. For those jobs a server-based service is the better option.</p>
{('<h2 id="contact">Contact</h2><p>Questions, corrections or a requirement that has changed? Email <a href="mailto:' + CONTACT + '">' + CONTACT + '</a>.</p>') if CONTACT else ''}
<h2>Open and transparent</h2>
<p>The site is a static website: plain HTML, CSS and JavaScript with no backend and no database. There is nothing to sign into and no user data to lose. Read our <a href="{href('privacy')}">privacy page</a> for details.</p>'''
    return simple_page('about', f'About {SITE} – Private, Free File Converters', f'{SITE} is a free toolbox of browser-based file converters. Learn how it works, why files never leave your device, and what it can and cannot do.', f'About <em>{SITE}</em>', inner, 'About',
                       answer=f'{SITE} is a free, privacy-first collection of file converters that run entirely in your browser.')

def privacy_page():
    ga = bool(GA_ID); ads = bool(ADSENSE_ID)
    inner = f"""<p><strong>Summary:</strong> files you convert never leave your device. With your permission we use Google Analytics (anonymous usage statistics) and Google AdSense (ads that keep {SITE} free). You choose in the cookie banner and can change your choice at any time with <button type="button" class="linklike" data-cookie-settings>Cookie settings</button>.</p>
<h2>1. Your files</h2>
<p>Files and text you add to {SITE} are processed locally inside your browser. They are not uploaded, transmitted, stored or logged by us or by any third party. Close the tab and they are gone. You can verify this in your browser’s developer tools (Network tab): converting a file produces no upload request.</p>
<h2>2. Information we collect</h2>
<ul>
<li><strong>Usage statistics (only if you accept analytics):</strong> Google Analytics collects anonymised data such as pages viewed, approximate location (country or city level), device and browser type, and how you arrived. IP addresses are anonymised. We never send the content or names of your files.</li>
<li><strong>Advertising (only if you accept advertising):</strong> Google AdSense and its partners may use cookies and similar technologies to show and measure ads, which may be personalised to your interests.</li>
<li><strong>Feedback you send us:</strong> if you use the <a href="{href('feedback')}">feedback form</a>, we receive the name, email address, rating, tool name and message you type, plus the page address, your browser language and screen size. We use this only to read your feedback, reply to you and improve the site. The form is delivered by Web3Forms, which passes it to us by email.</li>
<li><strong>Your preferences:</strong> your theme (light or dark) and your cookie choice are saved in your own browser’s local storage. They are never sent to us.</li>
</ul>
<h2 id="cookies">3. Cookies and similar technologies</h2>
<p>The first time you visit you can accept all, reject everything that is not necessary, or choose by category. Nothing from Google loads until you opt in.</p>
<table class="cktable"><thead><tr><th>Name</th><th>Purpose</th><th>Category</th><th>Lifetime</th></tr></thead><tbody>
<tr><td>ch-theme (local storage)</td><td>Remembers light or dark mode</td><td>Necessary</td><td>Until you clear site data</td></tr>
<tr><td>ch-consent (local storage)</td><td>Remembers your cookie choice</td><td>Necessary</td><td>Until you clear site data</td></tr>
<tr><td>_ga, _ga_&lt;ID&gt;</td><td>Google Analytics: tells visits apart and counts page views</td><td>Analytics</td><td>Up to 2 years</td></tr>
<tr><td>__gads, __gpi, IDE and similar</td><td>Google AdSense and partners: show, limit and measure ads</td><td>Advertising</td><td>Up to about 13 months</td></tr>
</tbody></table>
<p>To change your mind, use <button type="button" class="linklike" data-cookie-settings>Cookie settings</button>. Turning a category off stops it loading and deletes the cookies we can access. You can also delete cookies in your browser settings. Google explains how it uses data from sites that use its services at <a href="https://policies.google.com/technologies/partner-sites" rel="noopener" target="_blank">policies.google.com/technologies/partner-sites</a>, and you can manage ad personalisation at <a href="https://adssettings.google.com" rel="noopener" target="_blank">adssettings.google.com</a>.</p>
<h2>4. Why we use your information</h2>
<p>To run and improve the site (analytics), to pay for hosting and development through advertising, and to respond to your feedback. Where the law requires consent (for example in the EU, UK and similar regions) we rely on the choice you make in the cookie banner.</p>
<h2>5. Third parties</h2>
<ul>
<li><strong>Google LLC</strong>: Google Analytics and Google AdSense (only after you opt in).</li>
<li><strong>Web3Forms</strong>: delivers feedback form messages to us by email.</li>
<li><strong>GitHub Pages</strong>: hosts the website files. Like any web host it may keep standard server logs such as IP address and requested page.</li>
<li><strong>Open-source libraries</strong> (pdf.js, pdf-lib, SheetJS, JSZip, lamejs, heic2any, marked, Turndown, mammoth, js-yaml, qrcode) are served from this site and run locally. They do not contact other servers.</li>
</ul>
<p>We do not sell your personal information.</p>
<h2>6. Retention</h2>
<p>Feedback emails are kept for as long as needed to respond and improve the site, then deleted. Analytics data is retained by Google Analytics according to the retention period configured for the property (up to 14 months).</p>
<h2>7. Your rights</h2>
<p>Depending on where you live (for example under the GDPR, UK GDPR or California law) you may have the right to access, correct or delete personal information we hold about you, to object to or restrict its use, and to withdraw consent at any time. Because we hold almost no personal information, the only data that can identify you is a feedback message. To exercise a right, send a message through the <a href="{href('feedback')}">feedback form</a> and ask for the details to be removed.</p>
<h2>8. Children</h2>
<p>{SITE} is a general-audience tool and is not directed at children under 13. We do not knowingly collect personal information from children.</p>
<h2>9. Security</h2>
<p>The site is served over HTTPS. Because files are never uploaded, there is no server copy of your files that could be exposed.</p>
<h2>10. Changes to this policy</h2>
<p>If we change how we handle data we will update this page and the date below. Continued use after a change means you accept the updated policy.</p>
<h2>11. Contact</h2>
<p>Questions about this policy? Use the <a href="{href('feedback')}">feedback form</a>. See also our <a href="{href('terms')}">Terms of Use</a>.</p>"""
    return simple_page('privacy', f'Privacy Policy & Cookies | {SITE}', f'How {SITE} handles your data: files never leave your device, cookies only with your consent, Google Analytics and AdSense details, and your rights.', 'Privacy <em>policy</em>', inner, 'Privacy',
                       answer='Short version: your files stay on your device, and cookies for statistics and ads load only if you say yes.')

def terms_page():
    inner = f"""<p>Welcome to {SITE}. By using this website you agree to these Terms of Use. If you do not agree, please do not use the site.</p>
<h2>1. The service</h2>
<p>{SITE} provides free online tools for converting, compressing and editing files. The tools run in your web browser on your own device. We do not receive or store your files.</p>
<h2>2. Using the site</h2>
<p>You may use {SITE} for personal and commercial purposes, free of charge. You agree not to:</p>
<ul><li>use the site to process content that is illegal or that you have no right to use;</li><li>attempt to disrupt, overload, scrape at abusive rates, or break the security of the site;</li><li>copy the site’s code, design or branding and present it as your own;</li><li>use automated means to place a heavy load on the site.</li></ul>
<h2>3. Your files and your responsibility</h2>
<p>You keep all rights to your files. You are responsible for having the right to convert them and for keeping your own backups. Always check the result before relying on it, and keep the original file. Results depend on your browser, device and the input file, and conversions can differ from the original (for example, layout, fonts or image quality).</p>
<h2>4. No warranty</h2>
<p>The site and tools are provided “as is” and “as available”, without warranties of any kind, express or implied, including accuracy, reliability, fitness for a particular purpose or non-infringement. We do not guarantee that the site will be uninterrupted, error-free or that results will meet your requirements, including the requirements of any third party that receives your file.</p>
<h2>5. Limitation of liability</h2>
<p>To the fullest extent permitted by law, {SITE} and its operators are not liable for any indirect, incidental, special or consequential damages, or for loss of data, profits or business, arising from your use of, or inability to use, the site. Where liability cannot be excluded, it is limited to the greatest extent the law allows. Nothing in these terms limits rights you have under mandatory consumer law.</p>
<h2>6. Advertising, analytics and cookies</h2>
<p>The site may show ads and use analytics with your consent. See our <a href="{href('privacy')}">Privacy Policy</a> for details. We are not responsible for the content of advertisers or other third-party websites that ads or links lead to.</p>
<h2>7. Intellectual property</h2>
<p>The {SITE} name, logo, design and original text are protected by copyright. The conversion libraries used by the site are open-source software, each under its own licence, and remain the property of their authors.</p>
<h2>8. Feedback</h2>
<p>If you send us feedback or ideas, you allow us to use them to improve the site without obligation to you. We handle personal details in feedback as described in the Privacy Policy.</p>
<h2>9. Changes and availability</h2>
<p>We may change, suspend or remove any tool or part of the site, and update these terms, at any time. Changes take effect when posted on this page. Continuing to use the site after a change means you accept the new terms.</p>
<h2>10. Governing law</h2>
<p>These terms are governed by the laws of Pakistan, where the site is operated, without limiting any mandatory consumer rights you have in your own country.</p>
<h2>11. Contact</h2>
<p>Questions about these terms? Use the <a href="{href('feedback')}">feedback form</a>.</p>"""
    return simple_page('terms', f'Terms of Use | {SITE}', f'The terms for using {SITE}: free use, your responsibility for your files, no warranty, advertising and cookies, and how to contact us.', 'Terms of <em>use</em>', inner, 'Terms of use',
                       answer=f'By using {SITE} you agree to these terms. In short: the tools are free and run on your device, you keep your files and your responsibility for them, and the service is provided as is.')

def feedback_page():
    inner = f"""<p>Found a bug, missing a tool, or have an idea? Tell us. Every message is read.</p>
<form id="fb-form" class="fb-form" novalidate>
<div class="fb-two">
<div><label for="fb-name">Your name</label><input id="fb-name" name="name" type="text" autocomplete="name" required maxlength="80"></div>
<div><label for="fb-email">Your email (so we can reply)</label><input id="fb-email" name="email" type="email" autocomplete="email" required maxlength="120"></div>
</div>
<div class="fb-two">
<div><label for="fb-type">What is this about?</label><select id="fb-type" name="type"><option>Suggestion or new tool idea</option><option>Bug or something not working</option><option>Compliment</option><option>Question</option><option>Other</option></select></div>
<div><label for="fb-tool">Which tool? (optional)</label><input id="fb-tool" name="tool" type="text" maxlength="80" placeholder="e.g. Compress PDF"></div>
</div>
<div><label id="fb-r">How would you rate {SITE}? (optional)</label><input type="hidden" name="rating" value=""><div class="fb-stars" role="group" aria-labelledby="fb-r">{''.join(f'<button type="button" aria-label="{i} star{"s" if i > 1 else ""}" aria-pressed="false">★</button>' for i in range(1, 6))}</div></div>
<div><label for="fb-msg">Your feedback</label><textarea id="fb-msg" name="message" required maxlength="4000" placeholder="Tell us what happened or what you would like to see. For bugs, mention your browser and what you clicked."></textarea></div>
<label class="fb-check"><input type="checkbox" name="agree"><span>I agree that {SITE} may use my name and email to read and reply to this message, as described in the <a href="{href('privacy')}">Privacy Policy</a>. Please do not include your files or sensitive information.</span></label>
<div class="hp" aria-hidden="true"><label>Leave this empty <input type="checkbox" name="botcheck" tabindex="-1" autocomplete="off"></label></div>
<button type="submit" class="btn primary big">Send feedback</button>
<div id="fb-status" class="fb-status" role="status" aria-live="polite"></div>
</form>
<div id="fb-done" class="fb-done" hidden tabindex="-1"><h2 style="margin-top:0">Thank you!</h2><p>Your feedback has been sent. If it needs a reply, we will email you.</p><p><a class="btn" href="{href()}">Back to the tools</a></p></div>"""
    return simple_page('feedback', f'Send Feedback | {SITE}', f'Report a bug, request a tool or share an idea. Send feedback to the {SITE} team; your files are never uploaded.', 'Send <em>feedback</em>', inner, 'Feedback',
                       answer='Tell us what to fix or add next. We read every message and reply when you leave an email address.', scripts=f'<script src="{BASE}/assets/feedback.js?v={asset_v("feedback.js")}" defer></script>\n')

def alt_page():
    rows = [
     ('Where files are processed', 'In your browser, on your device', 'Uploaded to the provider’s servers'),
     ('Account needed', 'No', 'Optional for the free tier; required for higher limits'),
     ('Free usage', 'No quota, no watermark', 'Limited free tier; paid plans or credits for more'),
     ('Speed on small files', 'Instant, with no upload or download wait', 'Depends on upload and queue time'),
     ('Works offline after page load', 'Yes', 'No'),
     ('Format breadth', f'Focused on the most-requested conversions ({len(TOOLS)} tools)', 'Very broad (200+ formats incl. video, e-books, CAD)'),
     ('Heavy jobs (video, OCR, exact DOCX→PDF layout)', 'Not supported', 'Supported'),
     ('API / automation', 'Not offered', 'Offered'),
     ('Extra tools like page numbers, EXIF removal, QR, target-size compression', 'Built in', 'Mostly conversion-focused'),
    ]
    tbl = '<table class="cmp"><thead><tr><th></th><th>' + SITE + '</th><th>Server-based converters like CloudConvert</th></tr></thead><tbody>' + ''.join(f'<tr><td><strong>{e(a)}</strong></td><td>{e(b)}</td><td>{e(c)}</td></tr>' for a, b, c in rows) + '</tbody></table>'
    fs = [("Is ConvertHive a free alternative to CloudConvert?", "For common conversions such as images, PDFs, spreadsheets, JSON and audio, yes: it is free with no account or daily quota, and files stay on your device. For specialist formats and automation, CloudConvert remains the more capable option."),
          ("Which is more private, ConvertHive or CloudConvert?", "ConvertHive never uploads your files, because conversion happens in your browser. Server-based converters must receive your file to process it, even if they delete it afterwards."),
          ("When should I use CloudConvert instead?", "Use a server-based service when you need video transcoding, e-book or CAD conversion, OCR, exact layout-preserving DOCX to PDF conversion, or API access.")]
    inner = f'''<p>CloudConvert is a capable, well-known service, and for some jobs it is the right choice. But if you just need to turn a HEIC into a JPG, merge two PDFs or shrink an image for a form, uploading your file to a remote server is slower, less private and usually comes with limits. Here is an honest side-by-side.</p>
<h2>Side-by-side comparison</h2>{tbl}
<h2>Choose {SITE} when…</h2><ul><li>Your file is sensitive (contracts, IDs, medical or financial documents)</li><li>You want results instantly with no sign-up and no daily limit</li><li>You need a small, practical tool such as compress to 100 KB, page numbers or EXIF removal</li></ul>
<h2>Choose a server-based converter when…</h2><ul><li>You need to convert video files, e-books or CAD drawings</li><li>You need OCR or perfect layout from DOCX/PDF conversions</li><li>You want to automate conversions via an API</li></ul>
<h2>Popular tools to try</h2><div class="tags">{''.join(f'<a href="{href(s)}">{e(tool_name(BY[s]))}</a>' for s in ['heic-to-jpg', 'png-to-jpg', 'webp-to-png', 'merge-pdf', 'compress-pdf', 'jpg-to-pdf', 'csv-to-json', 'mp4-to-mp3'])}</div>
<h2>FAQ</h2>{faq_html(fs)}
<p style="font-size:.85rem;color:var(--muted)">{SITE} is an independent project and is not affiliated with CloudConvert. Product details may change; check each provider’s website for current information.</p>'''
    return simple_page('cloudconvert-alternative', f'Free CloudConvert Alternative (No Upload) | {SITE}', f'Looking for a CloudConvert alternative? Compare {SITE}: free, no sign-up, files never uploaded. Plus when a server-based converter is the better choice.', 'A free <em>CloudConvert alternative</em> that never uploads your files', inner, 'CloudConvert alternative',
                       extra_ld=[ld_faq(fs, 'cloudconvert-alternative')], answer=f'{SITE} is a free, private alternative for everyday conversions, and we are upfront about where a server-based tool like CloudConvert is still the better choice.')

def guides_index():
    cards = ''.join(f'<a class="card" href="{href("guides/" + g["slug"])}"><span class="chips"><span class="chip">Guide</span></span><h3>{e(g["title"])}</h3><p>{e(g["desc"])}</p></a>' for g in GUIDES)
    inner = f'<div class="grid" style="margin-top:1rem">{cards}</div>'
    path, html = simple_page('guides', f'File Conversion Guides & How-Tos | {SITE}', 'Plain-English guides: convert HEIC to JPG, compress a PDF for email, WebP vs JPG vs PNG, reduce image size, fix garbled CSV characters.', 'Guides &amp; <em>how-tos</em>', '', 'Guides',
                             answer='Clear, practical answers to the file problems people run into most.')
    html = html.replace('<section><div class="narrow prose"></div></section>', f'<section><div class="wrap">{inner}</div></section>')
    html = re.sub(r'<section><div class="narrow prose"><p class="updated">.*?</p></div></section>', f'<section><div class="wrap">{inner}</div></section>', html, flags=re.S)
    return path, html

def guide_page(g):
    path = 'guides/' + g['slug']
    body_html = g['body']
    for s in g['tools']:
        pass
    tl = ''.join(f'<a href="{href(s)}">{e(tool_name(BY[s]))}</a>' for s in g['tools'])
    inner = f'{body_html}<h2>Try the tools</h2><div class="tags">{tl}</div>'
    crumbs = [('Home', absurl()), ('Guides', absurl('guides')), (g['title'], None)]
    art = {'@type': 'Article', '@id': absurl(path) + '#article', 'headline': g['title'], 'description': g['desc'], 'datePublished': TODAY, 'dateModified': TODAY,
           'author': {'@type': 'Organization', 'name': SITE, '@id': SITE_URL + '/#org'}, 'publisher': {'@id': SITE_URL + '/#org'}, 'mainEntityOfPage': absurl(path), 'image': f'{SITE_URL}/assets/og.png', 'inLanguage': 'en'}
    fsx = g.get('faq') or []
    ld = [ORG, WEBSITE, {'@type': 'WebPage', '@id': absurl(path) + '#webpage', 'url': absurl(path), 'name': g['title'], 'isPartOf': {'@id': SITE_URL + '/#website'}, 'breadcrumb': {'@id': absurl(path) + '#crumbs'}}, ld_crumbs(crumbs, path), art] + ([ld_faq(fsx, path)] if fsx else [])
    faqh = f'<h2>Quick answers</h2>{faq_html(fsx)}' if fsx else ''
    title = f"{g['title']} | {SITE}"
    body = f'''<body>{header('guides')}<main id="main">{breadcrumbs([('Home', href()), ('Guides', href('guides')), (g['title'], None)])}
<div class="wrap thead"><h1>{e(g['h1'])}</h1><p class="answer">{g['answer']}</p></div>
<section><div class="narrow prose">{inner}{faqh}<p class="updated">Last updated {TODAY_H}.</p></div></section></main>{footer()}'''
    return path, head(title, g['desc'], path, ld, 'article') + '\n' + body

def not_found():
    body = f'''<body>{header()}<main id="main"><div class="wrap thead" style="padding:4rem 0"><h1>Page <em>not found</em></h1><p class="answer">That page does not exist, but these popular tools do.</p>
<div class="tags" style="justify-content:center;margin-top:1.5rem">{''.join(f'<a href="{href(s)}">{e(tool_name(BY[s]))}</a>' for s in ['heic-to-jpg', 'png-to-jpg', 'merge-pdf', 'compress-pdf', 'jpg-to-pdf', 'csv-to-json'])}<a href="{href()}">Home</a></div></div></main>{footer()}'''
    return '404.html', head(f'Page not found | {SITE}', 'This page could not be found.', '404', [ORG], noindex=True) + '\n' + body

# ---------------------------------------------------------------- writers
def write(rel, content):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as fh: fh.write(content)

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    pages = []
    pages.append(home_page())
    for t in TOOLS: pages.append(tool_page(t))
    for k in CATS: pages.append(cat_page(k))
    for r in REQS: pages.append(req_page(r))
    if ENABLE_APPLY: GUIDES.append(cheatsheet_guide())
    pages += [all_tools_page(), about_page(), privacy_page(), terms_page(), feedback_page(), alt_page(), guides_index()]
    for g in GUIDES: pages.append(guide_page(g))
    urls = []
    for path, html in pages:
        write(f'{path}/index.html' if path else 'index.html', html)
        urls.append(path)
    nf = not_found(); write('404.html', nf[1])
    # static assets
    shutil.copytree(os.path.join(SRC, 'assets'), os.path.join(OUT, 'assets'))
    shutil.copytree(os.path.join(SRC, 'vendor'), os.path.join(OUT, 'vendor'))
    write('assets/favicon.svg', FAVICON)
    write('.nojekyll', '')
    # Cloudflare Pages: security + caching headers (ignored by GitHub Pages)
    write('_headers', '/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n/assets/*\n  Cache-Control: public, max-age=604800\n/vendor/*\n  Cache-Control: public, max-age=2592000\n')
    write('manifest.webmanifest', json.dumps({'name': SITE, 'short_name': SITE, 'description': TAGLINE, 'start_url': href(), 'scope': href(), 'display': 'standalone', 'background_color': '#fbfaf6', 'theme_color': '#f6a500',
                                              'icons': [{'src': f'{BASE}/assets/logo-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any maskable'}, {'src': f'{BASE}/assets/favicon.svg', 'sizes': 'any', 'type': 'image/svg+xml'}]}, indent=1))
    # sitemap
    pri = lambda p: '1.0' if p == '' else ('0.9' if (p in BY or p in RBY) else ('0.7' if p in [c['slug'] for c in CATS.values()] or p == 'all-tools' else ('0.3' if p in ('privacy', 'terms', 'feedback') else '0.6')))
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f'<url><loc>{absurl(p)}</loc><lastmod>{TODAY}</lastmod><changefreq>{"weekly" if p == "" else "monthly"}</changefreq><priority>{pri(p)}</priority></url>\n' for p in urls) + '</urlset>\n'
    write('sitemap.xml', sm)
    bots = ['GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-User', 'Claude-SearchBot', 'PerplexityBot', 'Google-Extended', 'Applebot-Extended', 'CCBot', 'Bingbot', 'Googlebot']
    write('robots.txt', 'User-agent: *\nAllow: /\n\n' + ''.join(f'User-agent: {b}\nAllow: /\n\n' for b in bots) + f'Sitemap: {SITE_URL}/sitemap.xml\n')
    if ADSENSE_ID: write('ads.txt', f'google.com, {ADSENSE_ID.replace("ca-", "")}, DIRECT, f08c47fec0942fa0\n')
    # llms.txt (GEO)
    L = [f'# {SITE}', '', f'> {SITE} is a free, privacy-first set of {len(TOOLS)} online file converters and utilities (images, PDF, documents, spreadsheets/data, audio/video). Every conversion runs locally in the visitor’s browser; files are never uploaded. No account, watermark or daily limit.', '',
         '## Key facts', '- Free, no sign-up, no watermark, no usage limits', '- Files are processed on-device (client-side JavaScript); nothing is uploaded to a server', '- Works offline after the page loads; works on desktop and mobile browsers',
         '- Not suited to: video transcoding, OCR, e-books, CAD, exact-layout DOCX/PDF conversion, or API automation', '', ]
    for k, c in CATS.items():
        L += [f'## {c["name"]} tools', c['blurb']]
        L += [f'- [{t["h1"]}]({absurl(t["slug"])}): {trim(first_sentence(why_of(t)), 140)}' for t in TOOLS if t['cat'] == k]
        L.append('')
    if REQS: L += ['## Official photo, signature and PDF requirement pages (each checked against the official source on ' + CHECKED + ')'] + [f'- [{r["name"]}]({absurl(r["slug"])}): {trim(r["summary"], 150)}' for r in REQS] + ['']
    L += ['## Guides'] + [f'- [{g["title"]}]({absurl("guides/" + g["slug"])}): {g["desc"]}' for g in GUIDES] + ['', '## About', f'- [About]({absurl("about")})', f'- [Privacy]({absurl("privacy")})', f'- [Terms of use]({absurl("terms")})', f'- [CloudConvert alternative comparison]({absurl("cloudconvert-alternative")})', '']
    write('llms.txt', '\n'.join(L))
    print(f'Built {len(pages)+1} pages, {len(TOOLS)} tools -> {OUT}   (site url: {SITE_URL}, base path: "{BASE}")')
    # lint report
    bad = 0
    for t in TOOLS:
        ti, de = title_of(t), desc_of(t)
        if len(ti) > 66 or len(de) > 165:
            bad += 1; print('LEN', t['slug'], len(ti), len(de))
    slugs = [t['slug'] for t in TOOLS]
    assert len(slugs) == len(set(slugs)), 'duplicate slugs'
    print('title/desc length issues:', bad)

if __name__ == '__main__':
    main()
