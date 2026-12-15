from pathlib import Path
from html import escape

kinds = ('releases', 'privacy', 'terms')
anchors = (('v1-1-0','v1-0-1','v1-0-0','install'),
           ('clipboard','alerts','providers','rights'),
           ('scope','use','accuracy','changes'))
updated = '2026-12-15'
email = 'leejongyoung@icloud.com'
repo = 'https://github.com/leejongyoung/AI4All'

def file(code,kind):
    return kind + ('' if code=='ko' else '-'+code) + '.html'

def content(code):
    raw = (Path(__file__).parent/'docs'/(code+'.txt')).read_text(encoding='utf8')
    labels,*lines = raw.strip().splitlines()
    groups = '\n'.join(lines).split('\n---\n')
    assert len(groups)==len(kinds) and len(labels.split('|'))==9
    return labels.split('|'), groups

def links(code,current=None):
    names,_ = content(code)
    items = []
    for i,kind in enumerate(kinds):
        state = ' aria-current="page"' if current==kind else ''
        items.append(f'<a href="{file(code,kind)}"{state}>{names[i]}</a>')
    return '<div class="doclinks">'+''.join(items)+'</div>'

def document(code,kind,home):
    names,groups = content(code)
    idx = kinds.index(kind)
    intro,*rows = groups[idx].splitlines()
    assert len(rows)==4
    outline,body = [],[]
    for i,(anchor,row) in enumerate(zip(anchors[idx],rows)):
        heading,*paragraphs = row.split('|')
        assert paragraphs
        outline.append(f'<a href="#{anchor}">{escape(heading)}</a>')
        status = extra = ''
        if kind=='releases' and i<3:
            status = f'<span class="stage">{names[6 if i==0 else 7]}</span>'
            if i:
                status += ' <time datetime="2026-12-15">2026-12-15</time>'
                extra = f'<a class="ref" href="{repo}/releases/tag/v{heading.split()[0]}">GitHub · SHA256SUMS.txt ↗</a>'
        if kind=='privacy' and i==1:
            extra = '<a class="ref" href="https://developer.chrome.com/docs/webstore/program-policies/limited-use">Chrome Web Store · Limited Use ↗</a>'
        if kind=='privacy' and i==2:
            extra = '<a class="ref" href="https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection">GitHub Pages ↗</a>'
        text = ''.join(f'<p>{escape(p)}</p>' for p in paragraphs)
        body.append(f'<section id="{anchor}">{status}<h2>{escape(heading)}</h2>{text}{extra}</section>')
    title = names[idx]
    html = f"""<div class="wrap publication {kind}">
{links(code,kind)}
<div class="mast"><div><h1>{title}</h1><p>{escape(intro)}</p><small>{names[8]} · <time datetime="{updated}">{updated}</time></small></div>
<img src="flower.svg?v=4" width="144" height="144" alt=""></div>
<div class="reading"><aside>{''.join(outline)}<a class="ref" href="{home}#download">{names[5]} ↗</a></aside>
<div>{''.join(body)}
<div class="byline"><b>{names[3]} · 마루</b><a href="mailto:{email}">{names[4]} ↗<br>{email}</a></div></div></div></div>"""
    return title,intro,html
