#!/usr/bin/env python3
"""Copies Gilda's own words out of her current WordPress site and into content/.

    python3 tools/import_posts.py      saves the nine posts and the two legal pages
    python3 build.py                   puts them into the finished pages

Until this is run, those pages ask her WordPress for the text each time someone
opens them. Run it once before the old site is switched off. It only reads from
her site, and nothing needs installing.
"""
import html, json, os, re, sys, urllib.request
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(name):
    with open(os.path.join(ROOT, 'src', name), encoding='utf-8') as fh:
        return json.load(fh)

INLINE = {'a': 'a', 'strong': 'strong', 'b': 'strong', 'em': 'em', 'i': 'em', 'br': 'br'}
BLOCK = {'p': 'p', 'h1': 'h2', 'h2': 'h2', 'h3': 'h3', 'h4': 'h3', 'h5': 'p', 'h6': 'p', 'ul': 'ul', 'ol': 'ol', 'li': 'li', 'blockquote': 'blockquote',
         'table': 'table', 'tbody': 'tbody', 'thead': 'thead', 'tr': 'tr', 'td': 'td', 'th': 'th'}
SKIP = {'script', 'style', 'form', 'noscript', 'iframe', 'img', 'svg', 'figure', 'button', 'input'}
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
MOVED = {'contact-form/': 'book/', 'work-with-me/': 'individuals/', 'organizations1/': 'organizations/'}

bare = lambda s: re.sub(r'[\s\u00a0]+', ' ', s).strip()
same = lambda s: re.sub(r'[^a-z0-9]+', '', s.lower().replace('&', 'and'))

# ------------------------------------------------------------------ a very small document tree

class Node:
    def __init__(self, tag, attrs=None, kids=None):
        self.tag, self.attrs, self.kids = tag, dict(attrs or {}), list(kids or [])

    def text(self):
        return ''.join(k if isinstance(k, str) else k.text() for k in self.kids)

    def elements(self):
        return [k for k in self.kids if isinstance(k, Node)]

    def walk(self):
        for k in self.elements():
            yield k
            yield from k.walk()

    def html(self):
        attrs = ''.join(f' {k}="{html.escape(v, quote=True)}"' for k, v in self.attrs.items())
        inner = ''.join(html.escape(k, quote=False) if isinstance(k, str) else k.html() for k in self.kids)
        return f'<{self.tag}{attrs}>' + ('' if self.tag in VOID else f'{inner}</{self.tag}>')

class Reader(HTMLParser):
    CLOSES = {'li': {'li'}, 'tr': {'tr', 'td', 'th'}, 'td': {'td', 'th'}, 'th': {'td', 'th'}}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('body')
        self.open = [self.root]

    def handle_starttag(self, tag, attrs):
        if tag in ('p', 'ul', 'ol', 'table', 'div', 'blockquote', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6') and self.open[-1].tag == 'p':
            self.open.pop()                                    # a paragraph ends where the next block begins
        if tag in self.CLOSES and self.open[-1].tag in self.CLOSES[tag]:
            self.open.pop()
        node = Node(tag, {k: v or '' for k, v in attrs})
        self.open[-1].kids.append(node)
        if tag not in VOID:
            self.open.append(node)

    def handle_startendtag(self, tag, attrs):
        self.open[-1].kids.append(Node(tag, {k: v or '' for k, v in attrs}))

    def handle_endtag(self, tag):
        for i in range(len(self.open) - 1, 0, -1):
            if self.open[i].tag == tag:
                del self.open[i:]
                return

    def handle_data(self, data):
        self.open[-1].kids.append(data)

# ------------------------------------------------------------------ the same tidying as tidy() in src/site.js

def here(link, site):
    """A link to a page on the current site becomes a link to the same page on this one."""
    if not link.startswith(site):
        return link
    rest = link[len(site):].lstrip('/')
    if re.search(r'^(wp-|category|tag|author|\?)|\.\w+$', rest):
        return link
    return '/' + ('free-tools/' if rest.startswith('#free') else MOVED.get(rest, rest))

def copy(node, site):
    if isinstance(node, str):
        return [node.replace('\u00a0', ' ')]
    if node.tag in SKIP:
        return []
    kids = [c for k in node.kids for c in copy(k, site)]
    tag = INLINE.get(node.tag) or BLOCK.get(node.tag)
    if not tag:
        return kids
    out = Node(tag, kids=kids)
    if tag == 'a':
        link = node.attrs.get('href', '')
        if not re.match(r'(https?:|mailto:)', link, re.I):
            return kids
        out.attrs['href'] = here(link, site)
    return [out] if tag in ('br', 'td', 'th') or bare(out.text()) else []

def tidy(source, title, legal, site):
    reader = Reader()
    reader.feed(source)
    reader.close()
    parts = [n for n in reader.root.walk() if re.search(r'\belementor-widget-(text-editor|heading)\b', n.attrs.get('class', ''))] or [reader.root]
    out = [k for p in parts for k in copy(p, site) if not isinstance(k, str) or bare(k)]
    for _ in range(2):                                         # the title is already at the top of the page
        if out and isinstance(out[0], Node) and len(out[0].text()) < 110 and same(out[0].text()).startswith(same(title)[:12]):
            out.pop(0)
    for i, p in enumerate(out):                                # a short line that is all bold, or Typed Like This:, is really a heading
        if not isinstance(p, Node) or p.tag != 'p' or len(bare(p.text())) >= 90:
            continue
        line, kids = bare(p.text()), p.elements()
        bold = len(kids) == 1 and bare(kids[0].text()) == line and (kids[0].tag == 'strong' or any(n.tag == 'strong' for n in kids[0].walk()))
        only = any(isinstance(n, Node) for n in out[i + 1:]) and (bold or not legal and re.match(r"([A-Z][\w’'-]*\s?){2,6}:$", line))
        if re.match(r'https?://\S+$', line) and not any(n.tag == 'a' for n in p.walk()):
            p.kids = [Node('a', {'href': here(line, site)}, [line])]
        part = legal and re.match(r'(?:Article\s+)?(\d+)\s*[–—)-]+\s*(.{3,60}?):?$', line, re.I)
        if part:
            words = part[2][0] + part[2][1:].lower() if part[2] == part[2].upper() else part[2]
            out[i] = Node('h2', kids=[f'{part[1]}. {words}'])
        elif only:
            out[i] = Node('h3' if legal else 'h2', kids=[re.sub(r':$', '', line)])
    joined = []
    for n in out:                                              # her editor splits one list into several
        if joined and isinstance(n, Node) and n.tag in ('ul', 'ol') and isinstance(joined[-1], Node) and joined[-1].tag == n.tag:
            joined[-1].kids += n.kids
        else:
            joined.append(n)
    quoted = lambda n: isinstance(n, Node) and n.tag == 'p' and re.match(r'[“"].{2,160}[”"][.?!]?$', bare(n.text()))
    i = 0
    while i < len(joined):                                     # three or more quoted lines in a row read better as a list
        run = i
        while run < len(joined) and quoted(joined[run]):
            run += 1
        if run - i > 2:
            joined[i:run] = [Node('ul', kids=[Node('li', kids=q.kids) for q in joined[i:run]])]
        i += 1
    if not any(isinstance(n, Node) and n.tag == 'h2' for n in joined):
        for n in joined:
            if isinstance(n, Node) and n.tag == 'h3':
                n.tag = 'h2'
    for i, n in enumerate(joined):                             # a table with three columns scrolls sideways on a phone
        if isinstance(n, Node) and n.tag == 'table':
            box, first = Node('div', {'class': 'scroll'}, [n]), next((r for r in n.walk() if r.tag == 'tr'), None)
            if first and len(first.elements()) > 2:
                n.attrs['class'] = 'three'
                box.attrs.update({'tabindex': '0', 'role': 'region', 'aria-label': 'Table'})
            joined[i] = box
    return joined

# ------------------------------------------------------------------ fetch and save

def fetch(site, kind, slug):
    url = f'{site}/wp-json/wp/v2/{kind}?slug={slug}&_fields=content'
    ask = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (The Non-Profit Path, moving to a new site)', 'Accept': 'application/json'})
    with urllib.request.urlopen(ask, timeout=30) as reply:
        found = json.load(reply)
    if not found:
        raise ValueError('nothing at that address')
    return found[0]['content']['rendered']

def main():
    site = load('site.json')['wordpress'].rstrip('/')
    source = sys.argv[sys.argv.index('--from') + 1].rstrip('/') if '--from' in sys.argv else site
    jobs = [('posts', p['slug'], re.sub(r'<[^>]+>', '', p['title'])) for p in load('posts.json')]
    jobs += [('pages', 'privacy-policy', 'Privacy policy'), ('pages', 'terms-conditions', 'Terms and conditions')]
    failed = 0
    for kind, slug, title in jobs:
        try:
            nodes = tidy(fetch(source, kind, slug), title, kind == 'pages', site)
            if not nodes:
                raise ValueError('no text found')
        except Exception as problem:                           # carry on with the rest, then say so at the end
            failed += 1
            print(f'  missed  {slug}: {problem}')
            continue
        path = os.path.join(ROOT, 'content', kind, slug + '.html')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(html.escape(n, quote=False).strip() if isinstance(n, str) else n.html() for n in nodes) + '\n')
        count = len(' '.join(n if isinstance(n, str) else n.text() for n in nodes).split())
        print(f'  saved   content/{kind}/{slug}.html  ({count} words)')
    print(f'{len(jobs) - failed} of {len(jobs)} saved. ' + ('Try again for the rest.' if failed else 'Now run: python3 build.py'))
    sys.exit(1 if failed else 0)

if __name__ == '__main__':
    main()
