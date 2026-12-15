"""Generate self-contained, indexable locale pages with Python 3.9+."""
import json
from tutorials import gallery
import publications as docs
from html import escape
from film import film, spotlight
from downloads import downloads, labels
from pathlib import Path

src = Path(__file__).resolve().parent
root = src.parent
base = 'https://leejongyoung.github.io/AI4All/'
official = 'https://ai4all.go.kr/partners.html'
providers = [('SKT','https://all.adot.ai/'), ('Kakao','https://ai4all.kakao.com/'), ('KT','https://ai.daum.net/moai?w=ai')]

def load(name):
    return json.loads((src / (name+'.json')).read_text(encoding='utf8'))

art, topics = load('art'), load('topics')
langs = {p.stem:load(p.stem) for p in sorted(src.glob('*.json')) if p.stem not in ('art','topics')}
ko = langs['ko']

def page(code, guide=False):
    suffix = '' if code=='ko' else '-'+code
    return ('guide'+suffix if guide else ('index' if code=='ko' else code))+'.html'

def url(code, guide):
    return base + (page(code,guide) if guide or code!='ko' else '')

def icon(name):
    return f'<svg aria-hidden="true"><use href="#{name}"/></svg>'

def heading(title):
    return f'<h2><span class="burst" aria-hidden="true">✳</span> {title}</h2>'

def home(d, code):
    h,s,g,u = d['hero'],d['sections'],d['guide'],d['ui']
    cards = ''
    for i,(provider,link) in enumerate(providers):
        name = d['names'][i]
        label = '카카오' if i==1 and code=='ko' else provider
        cards += f"""<article><small>{label}</small><h3>{name}</h3>
{art['icons'][i]}<p>{d['cards'][i]}</p>
<a href="{link}" target="_blank" rel="noopener">{d['start'] % name} {icon('out')}</a></article>"""
    tips = ''.join(f'<details{" open" if i==0 else ""}><summary>{q}</summary><p>{a}</p><blockquote>{ex}</blockquote></details>' for i,(q,a,ex) in enumerate(d['tips']))
    faq = ''
    for i,(q,a) in enumerate(d['faq']):
        if i==2:
            if code=='ko':
                a=a.replace('서비스 소개','<a href="#services">서비스 소개</a>').replace('공식 서비스 안내',f'<a href="{official}">공식 서비스 안내</a>')
            else:
                a+=f' <a href="{official}">{d["nav"][5]} ↗</a>'
        faq+=f'<details><summary>{q}</summary><p>{a}</p></details>'
    return f"""<section class="hero"><div class="wrap intro">
<div class="copy"><div class="badge"><i></i> {h[0]}</div>
<h1>{h[1]}<br>{h[2]}<em>{h[3]}</em></h1>
<p>{h[4]}<br>{h[5]}</p>
<div class="actions"><button class="primary" id="find">{icon('magic')}{h[6]}</button><a class="secondary" href="#services">{h[7]} {icon('arrow')}</a></div></div>
{spotlight(code)}</div></section>
<section class="wrap block" id="services">{heading(s[0])}<div class="cards">{cards}</div>
<p class="availability">{g[7]} <a href="#download"><u>{labels[code][0]} ↓</u></a></p></section>
<section class="wrap block" id="examples">{heading(s[1])}
<div id="choices" aria-label="{d['nav'][0]}" role="group"></div>
<div class="sample"><p id="question" aria-live="polite"></p><button id="copy" aria-live="polite">{u[4]}</button></div>
<label class="extra"><input type="checkbox" id="extend"><span id="hint"></span></label>
<a class="guide-link" href="{page(code,True)}"><img src="flower.svg?v=4" width="44" height="44" alt=""><span><b>{g[0]}</b>{g[1]}</span>{icon('arrow')}</a></section>
<div class="wrap">{gallery(d,code,providers)}</div>
<section class="wrap block" id="tips">{heading(s[2])}<p class="lead">{s[3]}</p>{tips}</section>
{film(code)}
{downloads(code)}
<section class="wrap block" id="faq"><div>{heading(s[4])}<img src="friends.svg" width="650" height="490" alt=""></div><div>{faq}</div></section>
<dialog aria-labelledby="title"><button id="close" aria-label="{u[3]}">×</button><h2 id="title">{u[0]}</h2><div id="options"></div></dialog>
<dialog id="cinema" aria-labelledby="film-title"><div><strong>{d['brand']}</strong><button aria-label="{u[3]}">×</button></div></dialog>"""

def handbook(d,code):
    g,u = d['guide'],d['ui']
    filters = ''.join(f'<button data-filter="{i}" aria-pressed="{str(i==0).lower()}">{label}</button>' for i,label in enumerate(g[3:7]))
    items = ''
    for key,category in topics.items():
        title,note,example = d['lessons'][key]
        translated = f'<blockquote>{example}</blockquote>' if code!='ko' else ''
        items+=f"""<section class="lesson" id="{key}" data-topic="{category}">
<small>{g[3+category]}</small><h2><a href="#{key}">{title}</a></h2>
<p>{note}</p>{translated}<blockquote lang="ko">{ko['lessons'][key][2]}</blockquote>
<a class="try" target="_blank" rel="noopener" href="{providers[category-1][1]}">{d['openService'] % d['names'][category-1]} ↗</a></section>"""
    return f"""<div class="wrap book">

<div class="bookhead"><div><h1>{g[0]}</h1><p>{g[1]}</p></div><img src="friends.svg" alt=""></div>
{gallery(d,code,providers)}
<p class="notice">{g[2]}</p>
<div class="filters" role="group" aria-label="{g[0]}">{filters}</div>
{items}{downloads(code)}<p class="availability">{g[7]}</p><a class="back" href="{page(code)}#services">← {d['nav'][0]}</a></div>"""

def build(code,d,guide,kind=None):
    image = "og.png?v=guide-01" if code=="ko" and not guide else "share-"+page(code,guide)[:-5]+".png"
    if guide:
        image += '?v=3'
    n,u,g,f = d['nav'],d['ui'],d['guide'],d['footer']
    title = g[0]+' · '+d['brand'] if guide else d['title']
    desc = g[1] if guide else d['desc']
    if kind:
        title,desc,body = docs.document(code,kind,page(code))
        title += ' · '+d['brand']
        image = 'og.png?v=guide-01' if code=='ko' else 'share-'+code+'.png'
    else:
        body = handbook(d,code) if guide else home(d,code)
    def target(k):
        return docs.file(k,kind) if kind else page(k,guide)
    def canonical(k):
        return base+target(k) if kind else url(k,guide)
    alt = ''.join(f'<link rel="alternate" hreflang="{l["lang"]}" href="{canonical(k)}">\n' for k,l in langs.items())
    languages = ''.join(f'<a lang="{l["lang"]}" hreflang="{l["lang"]}" href="{target(k)}" aria-current="{str(k==code).lower()}">{l["language"]}</a>' for k,l in langs.items())
    nav = ''.join(f'<a href="{page(code) if guide or kind else ""}#{anchor}">{n[i]}</a>' for i,anchor in enumerate(['services','examples','tips','faq']))
    data = json.dumps({k:d[k] for k in ('ui','methods','questions','extras')},ensure_ascii=False).replace('<',r'\u003c')
    return f"""<!doctype html>
<html lang="{d['lang']}"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<meta name="theme-color" content="#fffaef">
<link rel="canonical" href="{canonical(code)}">
{alt}<link rel="alternate" hreflang="x-default" href="{canonical('ko')}">
<meta property="og:type" content="website">
<meta property="og:locale" content="{d['locale']}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:image" content="{base}{image}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{escape(title)}">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:url" content="{canonical(code)}">
<link rel="icon" href="flower.svg?v=4" type="image/svg+xml"><link rel="apple-touch-icon" href="flower.png">
<link rel="stylesheet" href="style.css?v=7">
<script type="application/json" id="strings">{data}</script>
<script defer src="app.js?v=5"></script></head>
<body id="top">{art['defs']}
<header><div class="wrap bar">
<a class="brand" href="{page(code) if guide or kind else '#top'}"><img src="flower.svg?v=4" width="39" height="39" alt="">{d['brand']}</a>
<nav>{nav}</nav>
<a class="book-link" href="{page(code,not guide)}">{u[9] if guide else n[4]}</a>
<details class="language"><summary aria-label="{u[8]} · {d['language']}"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><ellipse cx="12" cy="12" rx="4.4" ry="10"/><path d="M2 12h20"/></svg>{d['language']}</summary><div>{languages}</div></details>
<a class="official" href="https://ai4all.go.kr/" target="_blank" rel="noopener">{n[5]} {icon('out')}</a></div></header>
<main>{body}</main>
<footer><div class="wrap">{f[0]} <a href="{official}">{f[1]}</a><a href="https://ai4all.go.kr/">{n[5]} ↗</a><a href="#top">{f[2]}</a>{docs.links(code)}</div></footer>
</body></html>
"""

for code,d in langs.items():
    assert d.keys()==ko.keys() and d['lessons'].keys()==topics.keys(),code
    for key,value in ko.items():
        if isinstance(value,list):
            assert len(d[key])==len(value),(code,key)
    for guide in (False,True):
        (root/page(code,guide)).write_text(build(code,d,guide),encoding='utf8')
    for kind in docs.kinds:
        (root/docs.file(code,kind)).write_text(build(code,d,False,kind),encoding='utf8')
