#!/usr/bin/env python3
"""Copies Gilda's own words out of her current WordPress site and into content/.

    python3 tools/import_posts.py      saves the posts, the legal pages, and what clients said
    python3 build.py                   puts them into the finished pages

Until this is run, the site asks her WordPress for these words each time someone
opens a page that uses them. Run it once before the old site is switched off. It
only reads from her site, and nothing needs installing.
"""
import html, json, os, re, sys, urllib.parse, urllib.request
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

LABEL = {'': 'The Non-Profit Path', 'book/': 'Book a free call', 'free-tools/': 'Get the free guides', 'individuals/': 'See individual coaching', 'organizations/': 'See organization support'}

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

def curly(text, before=''):
    """Straight quote marks become curly ones, like everywhere else on the site."""
    out, opens = [], False
    for i, c in enumerate(text):
        if c not in '"\'':
            out.append(c)
            continue
        a = text[i - 1] if i else before
        if not a or a not in '"\'':
            opens = not a or a.isspace() or a in '([–—“‘'
        if c == '"':
            out.append('“' if opens else '”')
        else:
            out.append('‘' if opens and not re.match(r"'(\d|(til|tis|twas|em|cause)\b)", text[i:], re.I) else '’')
    return ''.join(out)

def curl(node, last=None):
    last = last if last is not None else ['']
    for i, k in enumerate(node.kids):
        if isinstance(k, str):
            node.kids[i] = curly(k, last[0])
            last[0] = node.kids[i][-1:] or last[0]
            continue
        block = k.tag in BLOCK.values()
        curl(k, [''] if block else last)
        if block:
            last[0] = ''

def place(link, site):
    """Where a page on the current site lives on this one."""
    if not link.startswith(site):
        return None
    rest = link[len(site):].lstrip('/')
    if re.search(r'^(wp-|category|tag|author|\?)|\.\w+$', rest):
        return None
    return 'free-tools/' if rest.startswith('#free') else MOVED.get(rest, rest)

def here(link, site):
    to = place(link, site)
    return link if to is None else '/' + to

def named(text, link, site):
    """A plain label, in place of a bare address or a pasted page title."""
    return re.search(r'^https?://\S+$|\(nonprofitpath\.com\)$', bare(text), re.I) and LABEL.get(place(link, site)) or text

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
        if named(out.text(), link, site) != out.text():
            out.kids = [named(out.text(), link, site)]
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
            p.kids = [Node('a', {'href': here(line, site)}, [named(line, line, site)])]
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
    whole = Node('div', kids=joined)
    curl(whole)
    return whole.kids

# ------------------------------------------------------------------ what clients said, laid out the same way as speak() in src/site.js

def has(node, name):
    return name in node.attrs.get('class', '').split()

def find(node, name):
    return next((n for n in node.walk() if has(n, name)), None)

def testimonial(page, name):
    """The box on the page that holds this person's words, photo and name."""
    boxes = [n for n in page.walk() if has(n, 'elementor-widget-testimonial')] or [n for n in page.walk() if has(n, 'elementor-testimonial-wrapper')]
    for box in boxes:
        who = find(box, 'elementor-testimonial-name')
        if who and same(who.text()) == same(name):
            return box

def paragraphs(node):
    out = ['']
    def go(n):
        for k in n.kids:
            if isinstance(k, str):
                out[-1] += k
            elif k.tag in ('br', 'div') or k.tag in BLOCK:
                out.append('')
                go(k)
                out.append('')
            else:
                go(k)
    go(node)
    return [bare(t) for t in out if bare(t)]

def count(text):
    return len(text.split(' '))

def split(paras):
    """A long quote shows its opening, and the rest on request."""
    if count(' '.join(paras)) <= 80:
        return paras, []
    first, rest, n = [], list(paras), 0
    while rest and n < 38:
        p = rest.pop(0)
        if n + count(p) <= 64:
            first.append(p)
            n += count(p)
            continue
        parts, a = re.findall(r'[^.!?]+[.!?]+["”’)]*\s*|[^.!?]+$', p) or [p], ''
        while parts and count((a + parts[0]).strip()) + n <= 62:
            a += parts.pop(0)
        first.append((a or parts.pop(0)).strip())
        n = 99
        if parts:
            rest.insert(0, ''.join(parts).strip())
    return first, rest

def spoken(box):
    paras = paragraphs(find(box, 'elementor-testimonial-content') or Node('p'))
    if not paras:
        raise ValueError('no words found')
    paras = [curly(t) for t in paras]
    said = ' '.join(paras)                                     # some start with "After working with Gilda," and put the rest in quotes
    if not said.startswith('“') and not re.search(r'“.*”[.!?]?$', said):
        paras = [t.replace('“', '‘').replace('”', '’') for t in paras]
        paras[0] = '“' + paras[0]
        paras[-1] += '”'
    first, rest = split(paras)
    p = lambda t: f'<p>{html.escape(t, quote=False)}</p>'
    return ''.join(map(p, first)) + (f'<details><summary>Read the rest</summary>{"".join(map(p, rest))}</details>' if rest else '')

def photo(box):
    """The address of the smallest copy of the photo that is still sharp."""
    img = next((n for n in (find(box, 'elementor-testimonial-image') or Node('p')).walk() if n.tag == 'img'), None)
    if not img:
        return None
    sizes = [x.split() for x in img.attrs.get('srcset', '').split(',') if len(x.split()) == 2]
    sizes = sorted((int(re.sub(r'\D', '', w) or 0), link) for link, w in sizes)
    return next((link for w, link in sizes if w >= 180), img.attrs.get('src'))

def read_clients(source, site):
    """Saves every testimonial the site shows, the photos, and the PayPal link her current clients use."""
    people, pages, saved, missed = load('voices.json'), {}, {}, 0
    for v in people:
        try:
            if v['from'] not in pages:
                reader = Reader()
                reader.feed(fetch(source, 'pages', v['from']))
                pages[v['from']] = reader.root
            box = testimonial(pages[v['from']], v['name'])
            if not box:
                raise ValueError(f'not on the {v["from"]} page')
            mine, link = {'html': spoken(box)}, photo(box)
            if link:
                kind = os.path.splitext(urllib.parse.urlparse(link).path)[1].lower() or '.jpg'
                where = os.path.join(ROOT, 'content', 'clients')
                os.makedirs(where, exist_ok=True)
                with open(os.path.join(where, v['id'] + kind), 'wb') as fh:
                    fh.write(get(link.replace(site, source, 1)))
                mine['photo'] = v['id'] + kind
            saved[v['id']] = mine
            print(f'  saved   {v["name"]}\'s words' + (' and photo' if link else ''))
        except Exception as problem:
            missed += 1
            print(f'  missed  {v["name"]}: {problem}')
    pay = [n.attrs['href'] for p in pages.values() for n in p.walk() if n.tag == 'a' and n.attrs.get('href', '').startswith('https://www.paypal.com/')]
    if pay:
        saved['pay'] = pay[0]
        print('  saved   the PayPal link')
    if saved:
        os.makedirs(os.path.join(ROOT, 'content'), exist_ok=True)
        with open(os.path.join(ROOT, 'content', 'voices.json'), 'w', encoding='utf-8') as fh:
            json.dump(saved, fh, ensure_ascii=False, indent=1)
            fh.write('\n')
    return len(people), missed

# ------------------------------------------------------------------ fetch and save

def get(url):
    ask = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (The Non-Profit Path, moving to a new site)'})
    with urllib.request.urlopen(ask, timeout=30) as reply:
        return reply.read()

def fetch(site, kind, slug):
    found = json.loads(get(f'{site}/wp-json/wp/v2/{kind}?slug={slug}&_fields=content'))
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
    people, missed = read_clients(source, site)
    total, failed = len(jobs) + people, failed + missed
    print(f'{total - failed} of {total} saved. ' + ('Try again for the rest.' if failed else 'Now run: python3 build.py'))
    sys.exit(1 if failed else 0)

if __name__ == '__main__':
    main()
