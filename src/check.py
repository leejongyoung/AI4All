"""Check alternate links, local targets, language codes, and preview images."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import struct

class Tags(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.nodes = []
        self.feed(path.read_text(encoding='utf8'))

    def handle_starttag(self, tag, attrs):
        self.nodes.append((tag,dict(attrs)))

root = Path(__file__).resolve().parent.parent
pages = {p.name:Tags(p).nodes for p in root.glob('*.html')}
count = len(list((root/'src/docs').glob('*.txt')))
assert count and len(pages)==5*count
for name,nodes in pages.items():
    ids = [a['id'] for _,a in nodes if 'id' in a]
    assert len(set(ids))==len(ids),name
    lang = next(a['lang'] for tag,a in nodes if tag=='html')
    alternates = {a['hreflang']:a['href'] for tag,a in nodes if tag=='link' and a.get('hreflang')}
    assert len(alternates)==count+1 and lang in alternates, name
    meta = {a['property']:a['content'] for tag,a in nodes if 'property' in a}
    assert meta['og:url']==alternates[lang]
    image = root / Path(urlsplit(meta['og:image']).path).name
    assert struct.unpack('>II',image.read_bytes()[16:24])==(1200,630),image
    for tag,a in nodes:
        link = urlsplit(a.get('href',a.get('src','')))
        if link.netloc or link.scheme=='mailto':
            continue
        if link.path:
            assert (root/link.path).is_file(),(name,link)
        if link.fragment:
            target = pages[link.path or name]
            assert any(b.get('id')==link.fragment for _,b in target),(name,link)
print(len(pages),'pages OK')
