#!/usr/bin/env python3
"""Builds the website. Nothing to install: it only needs Python 3.

    python3 build.py                 writes the finished site to the top of this repo
    python3 build.py --one FILE      also writes the whole site as one HTML file you can double-click
    python3 build.py --preview DIR   also writes a one-page version that uses the asset files beside it
"""
import base64, hashlib, html, json, math, os, re, shutil, sys, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = os.path.join(HERE, 'src'), HERE          # GitHub Pages serves the top of the repo
sys.path.insert(0, os.path.join(SRC, 'drawings'))
import art, landscape            # noqa: E402  (the drawings are Python too)
from kit import curve, f as num   # noqa: E402
from lines import smooth          # noqa: E402

def read(*path):
    with open(os.path.join(SRC, *path), encoding='utf-8') as fh:
        return fh.read()

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)

SITE = json.loads(read('site.json'))
POSTS = json.loads(read('posts.json'))
RESETS = json.loads(read('resets.json'))
GEMS = json.loads(read('gems.json'))
VOICES = {v['id']: v for v in json.loads(read('voices.json'))}
BY_SLUG = {p['slug']: p for p in POSTS}
plain = lambda s: re.sub(r'<[^>]+>', '', s)

# Addresses on the current site that move. Each one becomes a small page that sends people on.
MOVED = {
    'work-with-me': '/individuals/', 'organizations1': '/organizations/', 'organization-solutions': '/organizations/',
    'break-free-from-burnout': '/book/#for-an-organization', 'contact-form': '/book/',
    'operation-mission': '/operation-mission-impact/', 'operation-mission-impact-design': '/operation-mission-impact/',
}

LOGO = ('<svg viewBox="0 0 48 48" aria-hidden="true"><clipPath id="lm"><circle cx="24" cy="24" r="24"/></clipPath><g clip-path="url(#lm)">'
        '<path d="M0 0H48V48H0Z" fill="#fff"/><path d="M32 16L0 0V14ZM32 16L0 24V34ZM32 16L14 0H26ZM32 16L38 0H48V6Z" fill="#BFEAE6"/>'
        '<circle cx="32" cy="16" r="7" fill="#FFD23F"/><path d="M0 27C12 20 32 21 48 25V48H0Z" fill="#1F8779"/>'
        '<path d="M9 50C12 40 35 42 31 34C28 29 20 31 25 23L27 23C25 29 37 28 38 35C39 43 24 42 27 50Z" fill="#FFB43C"/></g></svg>')

GEM = ('<svg viewBox="0 0 360 270" aria-hidden="true"><path d="M78 8H282L352 92 180 262 8 92Z" fill="#5FC2AE"/><path d="M78 8L112 92H8ZM282 8L352 92H248Z" fill="#9ADFD0"/>'
       '<path d="M78 8H180L112 92ZM282 8H180L248 92Z" fill="#D9F4EF"/><path d="M180 8L248 92H112Z" fill="#fff"/><path d="M8 92H112L180 262Z" fill="#2C9A89"/>'
       '<path d="M352 92H248L180 262Z" fill="#3FAE9B"/><path d="M112 92H248L180 262Z" fill="#7FD3C1"/><circle cx="180" cy="124" r="46" fill="#C4286A"/><path d="M166 100L208 124 166 148Z" fill="#fff"/></svg>')

def climb():
    """The 15-minute timer: a walk up a hill to a flag, with a post at 5 and at 10 minutes."""
    line = curve([(16, 104), (110, 98), (206, 74), (300, 70), (400, 52), (516, 34)], 20)
    steps = [math.dist(a, b) for a, b in zip(line, line[1:])]
    def at(share):
        left = share * sum(steps)
        for (a, b), d in zip(zip(line, line[1:]), steps):
            if left <= d:
                return a[0] + (b[0] - a[0]) * left / d, a[1] + (b[1] - a[1]) * left / d
            left -= d
    posts = ''.join(f'<path class="stake" d="M{num(x)} {num(y - 17)}V{num(y - 40)}"/><text x="{num(x)}" y="{num(y + 38)}">{n} min</text>' for n, (x, y) in ((5, at(1 / 3)), (10, at(2 / 3))))
    return (f'<svg class="climb" viewBox="0 -10 560 140" aria-hidden="true"><path class="way" d="{smooth(line)}"/>{posts}<path class="stake" d="M524 32V-6"/><path class="flag" d="M526-6C535-11 543 0 553-5V13C543 18 535 7 526 12Z"/>'
            f'<path class="walked" d="{smooth(line)}"/><circle class="me" cx="16" cy="104" r="11"/></svg>\n'
            '<div class="act"><button class="btn go" type="button">Start a 15-minute timer</button><span class="left" role="timer" aria-live="off"></span></div>')

STRIP = ('<aside class="strip" aria-label="About this preview"><p>Design concept. The forms don’t send yet. '
         '<a href="https://nonprofitpath.com/">Compare it with the current site</a></p></aside>\n')

# ------------------------------------------------------------------ pieces of a page

def small_gem(seconds, color):
    """A gem for each video, bigger when the video is longer."""
    k = .66 + .34 * min(1, (seconds - 80) / 230)
    a, b, c, d = color
    return (f'<svg viewBox="0 0 62 50" aria-hidden="true"><g transform="translate(31 25) scale({k:.2f}) translate(-31 -25)"><path d="M14 2H48L61 17 31 49 1 17Z" fill="{b}"/>'
            f'<path d="M14 2L20 17H1ZM48 2L61 17H42Z" fill="{a}"/><path d="M31 2L42 17H20Z" fill="#fff"/><path d="M1 17H20L31 49Z" fill="{c}"/><path d="M61 17H42L31 49Z" fill="{d}"/></g></svg>')

GEM_COLORS = [('#FFE99B', '#FFDC68', '#F0A92E', '#FFB43C'), ('#F3A3C3', '#E8709F', '#A01B53', '#C4286A'), ('#D9F4EF', '#7FD3C1', '#2C9A89', '#3FAE9B')]

def videos():
    out = []
    for i, v in enumerate(GEMS):
        m, s = v['length'].split(':')
        secs = int(m) * 60 + int(s)
        sub = f'<small>{v["sub"]}</small>' if v.get('sub') else ''
        out.append(f'<li data-s="{secs}"><a href="https://www.youtube.com/watch?v={v["id"]}">{small_gem(secs, GEM_COLORS[i % 3])}<span><b>{v["title"]}</b>{sub}'
                   f'<time datetime="PT{int(m)}M{int(s)}S">{int(m)} min{f" {int(s)} sec" if int(s) else ""}</time></span></a></li>')
    return '\n'.join(out)

def when(date):
    y, m, d = date.split('-')
    return f'{"January February March April May June July August September October November December".split()[int(m) - 1]} {int(d)}, {y}'

def card(slug):
    p = BY_SLUG[slug]
    crop = f' style="--crop:{p["crop"]}"' if p.get('crop') else ''   # what a small square crop should centre on
    return (f'<a class="card" href="/{slug}/"><img src="/assets/art/{slug}.svg" alt="" width="1440" height="560" loading="lazy"{crop}>'
            f'<b>{p["title"]}</b><span>{p["line"]}</span><small>{p["minutes"]}-minute read</small></a>')

def cards(slugs):
    return '\n'.join(card(s) for s in slugs.split(','))

DAYS = {'When the day falls apart': ('falling-apart', 'It’s falling apart'), 'When your head won’t quiet down': ('loud-head', 'My head won’t quiet down'), 'When you need to stop': ('need-to-stop', 'I need to stop')}

def blog():
    return '\n'.join(f'<section class="day" id="{at}"><div class="w"><h2>{g}</h2><div class="cards">\n' + '\n'.join(card(p['slug']) for p in POSTS if p['group'] == g) + '\n</div></div></section>' for g, (at, _) in DAYS.items())

def header(args):
    name, background, mode, inner = args.split('|', 3)
    return (f'<section class="hd {mode}" style="--bg:{background}"><img class="art" src="/assets/art/{name}.svg" alt="" width="1440" height="560">'
            f'<div class="w"><div class="t">{inner}</div></div></section>')

def hundred(args):
    now, before = map(int, args.split(','))
    return ''.join(f'<i{" class=b" if i < before else " class=a" if i < now else ""}></i>' for i in range(100))

def words(kind, slug, title):
    """Text that Gilda wrote. If it has been saved into content/ it goes straight in, otherwise the page asks her WordPress for it."""
    saved = os.path.join(HERE, 'content', kind, slug + '.html')
    if os.path.exists(saved):
        with open(saved, encoding='utf-8') as fh:
            return f'<div data-saved>{fh.read()}</div>'
    where = f'{SITE["wordpress"]}/{slug}/'
    what = 'post' if kind == 'posts' else 'page'
    return (f'<div data-kind="{kind}" data-slug="{slug}" data-title="{html.escape(plain(title), quote=True)}"><p class="wait">Loading the full {what}…</p>'
            f'<div class="away" hidden><p>The full {what} is on Gilda’s current site.</p><a class="btn" href="{where}">Read the full {what}</a></div></div>')

def saved_voices():
    path = os.path.join(HERE, 'content', 'voices.json')
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)

def voices(ids):
    """What clients said. Saved words go straight in, otherwise the page asks Gilda's current site for them and shows a short summary until they arrive."""
    out, saved = [], saved_voices()
    for i in ids.split(','):
        v, mine = VOICES[i], saved.get(i)
        role = v['role'] and f'{v["role"]}'
        live = '' if mine else f' data-voice="{html.escape(v["name"], quote=True)}" data-from="{v["from"]}"'
        face = f'<img src="/assets/img/clients/{mine["photo"]}" alt="" width="150" height="150" loading="lazy">' if mine and mine.get('photo') else ''
        words = mine['html'] if mine else f'<p>{v["gist"]}</p>'
        out.append(f'<figure class="voice"{live}><blockquote>{words}</blockquote><figcaption{"" if v.get("photo", True) else " class=bare"}>{face}<span><b>{v["name"]}</b>{role}</span></figcaption></figure>')
    return '\n'.join(out)

def face(i):
    """Just the name and photo of one client."""
    v, mine = VOICES[i], saved_voices().get(i)
    live = '' if mine else f' data-face="{html.escape(v["name"], quote=True)}" data-from="{v["from"]}"'
    photo = f'<img src="/assets/img/clients/{mine["photo"]}" alt="" width="150" height="150" loading="lazy">' if mine and mine.get('photo') else ''
    return f'<figcaption{live}>{photo}<span><b>{v["name"]}</b>{v["role"]}</span></figcaption>'

def post_page(p):
    i = POSTS.index(p)
    nearby = [q['slug'] for q in POSTS if q['group'] == p['group'] and q is not p]
    nearby.append(POSTS[(i + 4) % len(POSTS)]['slug'])
    sub = f'<p class="sub">{p["sub"]}</p>' if p.get('sub') else ''
    top = header(f'{p["slug"]}|{p["background"]}|{p["art_text"]}|<a class="back" href="/blog/">All posts</a><h1 tabindex="-1">{p["title"]}</h1>{sub}'
                 f'<p class="meta"><time datetime="{p["date"]}">{when(p["date"])}</time><span>{p["minutes"]}-minute read</span></p>')
    body = f'''<article>
{top}
<div class="w read">
<div class="prose">
<p class="short">{p["short"]}</p>
{words("posts", p["slug"], p["title"])}
</div>
<aside class="side" aria-label="Something to try">
<div class="timer try"><h2>Try this today</h2>
<p class="do">{p["step"]}</p>
{climb()}
</div>
</aside>
</div>
</article>
<section class="byline"><div class="w">
<img src="/assets/img/gilda-portrait.jpg" alt="" width="848" height="1130" loading="lazy">
<div><h2>Written by Gilda Vanderheyden</h2><p>She’s a certified life coach in Northern Virginia who helps people who look after everyone else get some balance back. <a href="/about/">More about Gilda</a></p></div>
<a class="btn" href="/book/">Talk it through with her</a>
</div></section>
<section class="band picks next"><div class="w">
<div class="top-line"><h2>Read next</h2><a href="/blog/">All nine posts</a></div>
<div class="cards">{cards(",".join(nearby[:3]))}</div>
</div></section>'''
    meta = {'url': f'/{p["slug"]}/', 'nav': 'blog', 'title': plain(p['title']), 'description': p['short'], 'art': p['slug']}
    return meta, body

def expand(text):
    for k, v in SITE.items():
        text = text.replace('{{site.%s}}' % k, str(v))
    for k, v in landscape.PATHS.items():
        text = text.replace('{{%s}}' % k, v)
    pay = saved_voices().get('pay')
    if pay:
        text = text.replace('<div id="pay" hidden>', '<div>').replace('<a class="plain">Pay with PayPal</a>', f'<a class="plain" href="{html.escape(pay, quote=True)}">Pay with PayPal</a>')
    text = text.replace('{{gem}}', GEM).replace('{{timer}}', climb())
    macros = {'voices': voices, 'face': face, 'cards': cards, 'header': header, 'hundred': hundred, 'text': lambda a: words(*a.split('|')[0].split('/'), title=a.split('|')[1])}
    for name, fn in macros.items():
        text = re.sub(r'\{\{%s:(.*?)\}\}' % name, lambda m: fn(m[1]), text, flags=re.S)
    days = ''.join(f'<a class="btn lite" href="#{at}">{label}</a>' for at, label in DAYS.values())
    return text.replace('{{days}}', days).replace('{{videos}}', videos()).replace('{{blog}}', blog())

def load_pages():
    pages = []
    for name in sorted(os.listdir(os.path.join(SRC, 'pages'))):
        _, head, body = read('pages', name).split('---\n', 2)
        meta = dict(line.split(': ', 1) for line in head.strip().split('\n'))
        pages.append((meta, body))
    return [(m, expand(b)) for m, b in pages] + [post_page(p) for p in POSTS]

# ------------------------------------------------------------------ the finished files

def relative(text, url):
    """Links are written as /about/ in src/. Here they become ../about/ so the site works in any folder."""
    depth = 0 if url.endswith('.html') else url.strip('/').count('/') + (1 if url.strip('/') else 0)
    root = '../' * depth
    text = re.sub(r'(href|src)="/(?!/)([^"]*)"', lambda m: f'{m[1]}="{(root + m[2]) or "./"}"', text)
    return text, root

def head_tags(meta):
    tags = ''
    if SITE['preview'] or meta.get('hidden'):
        tags += '<meta name="robots" content="noindex">\n'
    if SITE['url']:
        base = SITE['url'].rstrip('/')
        picture = f'{base}/assets/og/' + (meta['art'] + '.png' if meta.get('art') else 'site.jpg')
        tags += (f'<link rel="canonical" href="{base}{meta["url"]}">\n<meta property="og:title" content="{html.escape(meta["title"], quote=True)}">\n'
                 f'<meta property="og:description" content="{html.escape(meta["description"], quote=True)}">\n<meta property="og:image" content="{picture}">\n<meta name="twitter:card" content="summary_large_image">\n')
    return tags

def symbols(paths=landscape.PATHS):
    text = read('symbols.html')
    for k, v in paths.items():
        text = text.replace('{{%s}}' % k, v)
    return text

def resets(link):
    rows = [[label, step, link(slug), plain(BY_SLUG[slug]['title'])] for label, step, slug in RESETS]
    return '<script type="application/json" id="resets">' + json.dumps(rows, ensure_ascii=False).replace('</', '<\\/') + '</script>'

def connect(text):
    """Point the forms at real addresses once they are filled in, in src/site.json."""
    if SITE['guide_form']:
        text = re.sub(r'<form (id="f-(?:guide|tools|tips)")', rf'<form action="{SITE["guide_form"]}" method="post" \1', text).replace('name="name" autocomplete="given-name"', 'name="fields[first_name]" autocomplete="given-name"').replace('name="email" type="email"', 'name="email_address" type="email"')
    if SITE['message_form']:
        text = re.sub(r'<form (id="f-say")', rf'<form action="{SITE["message_form"]}" method="post" \1', text)
    return text

def full_page(meta, body):
    needs = 'href="#scene' in body or meta.get('end') != 'no'
    page = read('layout.html')
    title = SITE['name'] if meta['url'] == '/' else f'{meta["title"]} | {SITE["name"]}'
    parts = {'title': html.escape(title, quote=False), 'description': html.escape(meta['description'], quote=True), 'head': head_tags(meta), 'symbols': symbols() if needs else '',
             'strip': STRIP if SITE['preview'] else '', 'logo': LOGO, 'content': connect(body.strip()), 'end': read('closing.html') if meta.get('end') != 'no' else ''}
    page = page.replace('{{site.wordpress}}', SITE['wordpress']).replace('{{site.tagline}}', SITE['tagline'])
    for k, v in parts.items():
        page = page.replace('{{%s}}' % k, v)
    if meta.get('nav') and meta['nav'] != 'book':
        page = page.replace(f'data-nav="{meta["nav"]}"', f'data-nav="{meta["nav"]}" aria-current="page"')
    page = re.sub(r' data-nav="[^"]*"', '', page)
    page, root = relative(page, meta['url'])
    if meta['url'] == '/':
        page = page.replace('<script src="assets/site.js">', resets(lambda s: s + '/') + '\n<script src="assets/site.js">')
    return page.replace('{{root}}', root)

STAMPS = {}

def stamp(page):
    """Adds a short fingerprint to each file's address, so a browser that has been here before never pairs a new page with an old style, script or picture."""
    def mark(m):
        if m[2] not in STAMPS:
            with open(os.path.join(OUT, 'assets', m[2]), 'rb') as fh:
                STAMPS[m[2]] = hashlib.sha1(fh.read()).hexdigest()[:8]
        return f'{m[1]}assets/{m[2]}?v={STAMPS[m[2]]}"'
    return re.sub(r'((?:src|href|content)="[^"]*?)assets/([^"?#]+)"', mark, page)

KEEP = {'.git', '.gitignore', 'CNAME', 'README.md', 'build.py', 'content', 'src', 'tools'}      # the build never touches these

def clear():
    """Take away what the last build made, going by the list it left in src/built.txt."""
    listing = os.path.join(SRC, 'built.txt')
    for name in read('built.txt').split('\n') if os.path.exists(listing) else []:
        path = os.path.join(OUT, name)
        if name and name not in KEEP and '/' not in name and os.path.exists(path):
            shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)

def build():
    pages = load_pages()
    clear()
    shutil.copytree(os.path.join(SRC, 'assets'), os.path.join(OUT, 'assets'))
    if os.path.isdir(os.path.join(HERE, 'content', 'clients')):
        shutil.copytree(os.path.join(HERE, 'content', 'clients'), os.path.join(OUT, 'assets', 'img', 'clients'))
    art.write(os.path.join(OUT, 'assets', 'art'))
    for name in ('site.css', 'site.js'):
        shutil.copy(os.path.join(SRC, name), os.path.join(OUT, 'assets', name))
    write(os.path.join(OUT, 'assets', 'icon.svg'), LOGO.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" '))
    for meta, body in pages:
        path = meta['url'].strip('/')
        page = stamp(full_page(meta, body))
        if path == '404.html':      # shown at any address, so it works out where the site starts
            page = page.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<script>if(location.protocol!="file:")document.write(\'<base href="\'+(/github\\.io$/.test(location.hostname)?"/"+location.pathname.split("/")[1]+"/":"/")+\'">\')</script>')
        write(os.path.join(OUT, path if path.endswith('.html') else os.path.join(path, 'index.html')), page)
    for old, new in MOVED.items():
        to = '..' + new
        write(os.path.join(OUT, old, 'index.html'), f'<!DOCTYPE html>\n<html lang="en"><meta charset="utf-8"><title>This page has moved</title><meta name="robots" content="noindex">\n'
              f'<meta http-equiv="refresh" content="0;url={to}"><script>location.replace({json.dumps(to)}.replace(/\\/(#|$)/,location.protocol=="file:"?"/index.html$1":"/$1"))</script>\n<p>This page has moved. <a href="{to}">Go to the new page</a></p></html>\n')
    open(os.path.join(OUT, '.nojekyll'), 'w').close()
    write(os.path.join(OUT, 'robots.txt'), 'User-agent: *\n' + ('Disallow: /\n' if SITE['preview'] else f'Allow: /\nSitemap: {SITE["url"].rstrip("/")}/sitemap.xml\n'))
    if SITE['url'] and not SITE['preview']:
        urls = ''.join(f'<url><loc>{SITE["url"].rstrip("/")}{m["url"]}</loc></url>\n' for m, _ in pages if not m.get('hidden'))
        write(os.path.join(OUT, 'sitemap.xml'), f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    made = {(m['url'].strip('/') or 'index.html').split('/')[0] for m, _ in pages} | set(MOVED) | {'assets', '.nojekyll', 'robots.txt', 'sitemap.xml'}
    write(os.path.join(SRC, 'built.txt'), '\n'.join(sorted(made)) + '\n')
    return pages

# ------------------------------------------------------------------ everything in one document

def one_page(pages, extra_head=''):
    """All the pages in a single HTML document. Each one shows at its own #name."""
    name = lambda url: url.strip('/').split('/')[-1] or 'home'
    urls = {m['url']: name(m['url']) for m, _ in pages}
    def link(m):
        path, _, spot = m[1].partition('#')
        return f'href="#{spot or urls.get(path, "home")}"' if path in urls else m[0]
    views = ''
    for i, (meta, body) in enumerate(sorted(pages, key=lambda p: p[0]['url'] != '/')):
        if meta['url'] == '/404.html':
            continue
        views += f'<div data-view="{urls[meta["url"]]}" data-nav="{meta.get("nav", "")}"{" data-end=no" if meta.get("end") == "no" else ""}{" hidden" if i else ""}>\n{connect(body.strip())}\n</div>\n'
    page = read('layout.html').replace('{{site.wordpress}}', SITE['wordpress']).replace('{{site.tagline}}', SITE['tagline']).replace('{{root}}', '')
    parts = {'title': f'{SITE["name"]} redesign', 'description': next(m['description'] for m, _ in pages if m['url'] == '/'), 'head': extra_head, 'symbols': symbols(), 'strip': STRIP, 'logo': LOGO, 'content': views, 'end': read('closing.html')}
    for k, v in parts.items():
        page = page.replace('{{%s}}' % k, v)
    page = re.sub(r'href="(/(?!/|assets/)[^"]*)"', link, page)
    page = re.sub(r'(href|src)="/(assets/[^"]*)"', r'\1="\2"', page)
    return page.replace('<script src="assets/site.js">', resets(lambda s: '#' + s) + '\n<script src="assets/site.js">')

MIME = {'svg': 'image/svg+xml', 'jpg': 'image/jpeg', 'webp': 'image/webp', 'woff2': 'font/woff2', 'png': 'image/png'}

def embed(page):
    """Put the styles, script, pictures and fonts inside the document."""
    def data(path):
        with open(os.path.join(OUT, path), 'rb') as fh:
            raw = fh.read()
        kind = MIME[path.rsplit('.', 1)[1]]
        return f'data:{kind},' + urllib.parse.quote(raw.decode(), safe=" =:/;,'()+*") if kind.endswith('xml') else f'data:{kind};base64,' + base64.b64encode(raw).decode()
    css = re.sub(r'url\((fonts/[^)]+)\)', lambda m: f'url({data("assets/" + m[1])})', read('site.css'))
    page = page.replace('<link rel="stylesheet" href="assets/site.css">', f'<style>\n{css}</style>').replace('<script src="assets/site.js"></script>', f'<script>\n{read("site.js")}</script>')
    shared = {}                                       # a picture used five times is stored once and shared by the script below
    def picture(m):
        shared.setdefault(m[1], len(shared))
        return f'data-src="{shared[m[1]]}"'
    page = re.sub(r'src="(assets/[^"]+)"', picture, page).replace(' loading="lazy"', '')
    page = re.sub(r'href="(assets/icon\.svg)"', lambda m: f'href="{data(m[1])}"', page)
    store = json.dumps([data(p) for p in shared])
    return page.replace('</footer>', f'</footer>\n<script>{{const p={store};document.querySelectorAll("img[data-src]").forEach(i=>i.src=p[i.dataset.src])}}</script>', 1)

if __name__ == '__main__':
    done = build()
    print(f'Built {len(done)} pages and {len(MOVED)} forwarding addresses. Open index.html to see the site.')
    args = sys.argv[1:]
    if '--one' in args:
        target = args[args.index('--one') + 1]
        write(os.path.abspath(target), embed(one_page(done)))
        print(f'{target}: {os.path.getsize(target) / 1e6:.1f} MB')
    if '--preview' in args:
        target = args[args.index('--preview') + 1]
        shutil.copytree(os.path.join(OUT, 'assets'), os.path.join(target, 'assets'), dirs_exist_ok=True)
        write(os.path.join(os.path.abspath(target), 'index.html'), one_page(done))
        print(f'{target}: ready')
