/* The Non-Profit Path. Plain JavaScript, no libraries. */
{
const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];
const page = document.documentElement, ROOT = page.dataset.root || '', WP = page.dataset.wp;
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;

/* ---- opened straight from a folder, "about/" has to become "about/index.html" ---- */
const local = h => location.protocol !== 'file:' || /^(#|[a-z]+:)/i.test(h) ? h : h.replace(/(^|\/)(#.*)?$/, '$1index.html$2');
for (const a of $$('a[href]')) { const h = a.getAttribute('href'), to = local(h); if (to !== h) a.setAttribute('href', to); }

/* ---- menu ---- */
const top = $('#top'), menu = $('#menu');
const shut = () => { top.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); menu.textContent = 'Menu'; };
menu.onclick = () => { const o = top.classList.toggle('open'); menu.setAttribute('aria-expanded', o); menu.textContent = o ? 'Close' : 'Menu'; };
addEventListener('keydown', e => { if (e.key === 'Escape' && top.classList.contains('open')) { shut(); menu.focus(); } });

/* ---- one-file version only: every page sits in this document and shows at its own #name ---- */
const views = $$('[data-view]');
if (views.length) {
  const go = first => {
    const id = decodeURIComponent(location.hash.slice(1)) || 'home';
    let v = views.find(x => x.dataset.view === id), spot = null;
    if (!v && id !== 'content') { spot = document.getElementById(id); v = spot && spot.closest('[data-view]'); }
    if (!v) { if (first) v = views[0]; else return; }
    const same = !v.hidden;
    views.forEach(x => x.hidden = x !== v);
    $$('#nav a[data-nav]').forEach(a => a.dataset.nav === v.dataset.nav ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
    if ($('#end')) $('#end').hidden = v.dataset.end === 'no';
    shut();
    if (spot) spot.scrollIntoView();
    else if (!first || !same) { scrollTo(0, 0); if (!first) $('h1', v).focus({ preventScroll: true }); }
  };
  addEventListener('hashchange', () => go(false));
  document.addEventListener('click', e => { const a = e.target.closest('a[href^="#"]'); if (a && a.getAttribute('href') === location.hash) go(false); });
  go(true);
}

/* ---- 15-minute timers: a walk up the hill, with a post at 5 and 10 minutes and a flag at 15 ---- */
const FULL = 15 * 60e3, IDLE = 'Start a 15-minute timer';
$$('.timer').forEach(box => {
  const way = $('.walked', box), me = $('.me', box), btn = $('.go', box), left = $('.left', box); let end = 0, tick = 0;
  const walk = p => {                                  // p runs from 0 at the bottom to 1 at the flag
    const len = way.getTotalLength(), at = way.getPointAtLength(len * p);
    way.style.strokeDasharray = `${len * p} ${len + 20}`; way.style.opacity = p ? 1 : 0;
    me.setAttribute('cx', at.x); me.setAttribute('cy', at.y);
  };
  const step = () => {
    const ms = Math.max(0, end - Date.now()), s = Math.ceil(ms / 1000);
    left.setAttribute('aria-live', s <= 1 ? 'polite' : 'off');
    walk(1 - ms / FULL);
    left.textContent = ms ? `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}` : 'Time’s up. Nice work.';
    if (!ms) { clearInterval(tick); tick = 0; btn.textContent = 'Go again'; }
  };
  btn.onclick = () => {
    if (tick) { clearInterval(tick); tick = 0; left.textContent = ''; walk(0); btn.textContent = IDLE; return; }
    end = Date.now() + FULL; tick = setInterval(step, 1000); btn.textContent = 'Stop the timer'; step();
  };
  way.style.opacity = 0;
});

/* ---- home: pick what's weighing on you ---- */
if ($('#pick')) {
  const resets = JSON.parse($('#resets').textContent);
  $('#pick').innerHTML = resets.map((r, i) => `<label for="r${i}"><input type="radio" name="reset" id="r${i}" value="${i}"${i ? '' : ' checked'}>${r[0]}</label>`).join('');
  const show = i => { const [, step, link, title] = resets[i]; $('#do').textContent = step; $('#src').innerHTML = `From Gilda’s post <a href="${local(link)}">${title}</a>`; };
  $('#pick').addEventListener('change', e => show(+e.target.value));
  show(0);
}

/* ---- 90-day coaching: one stepping stone for each session ---- */
if ($('#lake')) {
  const lake = $('#lake'), pace = { 5: 'about one every two and a half weeks', 8: 'about one every week and a half', 12: 'about one a week' };
  const draw = () => {
    const W = lake.clientWidth, H = lake.clientHeight; if (!W) return;
    const count = +$('#count :checked').value, bank = Math.max(46, W * .1), gap = (W - 2 * bank) / (count + 1), rx = Math.min(gap * .4, 46), ry = rx * .42;
    const y = t => H * (.56 + .12 * Math.sin(t * 5.4 + .4));
    const tree = (x, y, k) => `<g transform="translate(${x} ${y}) scale(${k})"><path d="M-2.4 0V-24H2.4V0Z" fill="#0F5F58"/><path d="M0-68C15-68 21-46 18-32C15-18-15-18-18-32C-21-46-15-68 0-68Z" fill="#17766B"/><path d="M5-65C15-60 19-44 17-32C15-22 6-20 2-20C11-30 13-50 5-65Z" fill="#4DB39F"/></g>`;
    const y0 = y(0), y1 = y(1), k = Math.max(.6, H / 300), sx = W - bank * .9;
    let s = `<circle cx="${sx}" cy="${H * .17}" r="${H * .13}" fill="#FFDC68" stroke="#fff" stroke-opacity=".6" stroke-width="${H * .035}"/><path d="M0 ${H * .24}C${W * .2} ${H * .14} ${W * .4} ${H * .3} ${W * .6} ${H * .2}S${W * .9} ${H * .16} ${W} ${H * .2}V${H}H0Z" fill="#8FD2C2"/><rect y="${H * .36}" width="${W}" height="${H}" fill="#2F93A0"/>`;
    for (let i = 0; i < 16; i++) { const x = W * ((i * .37) % 1), yy = H * (.44 + .52 * ((i * .61) % 1)); s += `<path d="M${x} ${yy}h${24 + (i % 4) * 14}" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".26"/>`; }
    // the bank you start from, and the one you're heading for
    s += `<path d="M0 ${H * .38}C${bank * .5} ${H * .37} ${bank * 1.05} ${H * .45} ${bank * 1.02} ${y0 + 6}C${bank} ${H * .84} ${bank * .72} ${H * .96} ${bank * .5} ${H}H0Z" fill="#17766B"/><path d="M0 ${y0 - 13}C${bank * .4} ${y0 - 18} ${bank * .7} ${y0 - 9} ${bank * 1.01} ${y0 - 8}V${y0 + 9}C${bank * .7} ${y0 + 13} ${bank * .4} ${y0 + 10} 0 ${y0 + 20}Z" fill="#FFB43C"/>`;
    s += `<path d="M${W} ${H * .3}C${W - bank * .6} ${H * .3} ${W - bank * 1.1} ${H * .4} ${W - bank * 1.05} ${y1 + 4}C${W - bank * 1.02} ${H * .74} ${W - bank * .8} ${H * .92} ${W - bank * .5} ${H}H${W}Z" fill="#4DAE9D"/><path d="M${W} ${y1 - 22}C${W - bank * .4} ${y1 - 20} ${W - bank * .7} ${y1 - 8} ${W - bank * 1.03} ${y1 - 7}V${y1 + 8}C${W - bank * .7} ${y1 + 11} ${W - bank * .4} ${y1 + 2} ${W} ${y1 + 6}Z" fill="#FFB43C"/>`;
    s += tree(bank * .3, H * .42, k * 1.05) + tree(bank * .3 + 34 * k, H * .43, k * .76) + tree(W - bank * .28, H * .33, k * .95);
    for (let i = 1; i <= count; i++) {
      const t = i / (count + 1), x = bank + gap * i, yy = y(t), m = i % 2 ? 1 : .93;
      s += `<g${calm ? '' : ` style="transform-origin:${x}px ${yy}px;animation:plop .4s ${i * 40}ms cubic-bezier(.3,1.5,.5,1) both"`}><ellipse cx="${x}" cy="${yy + ry * .95}" rx="${rx * 1.22}" ry="${ry}" fill="#fff" opacity=".28"/><path d="M${x - rx * m} ${yy}V${yy + ry * .6}A${rx * m} ${ry * m} 0 0 0 ${x + rx * m} ${yy + ry * .6}V${yy}Z" fill="#7F969D"/><ellipse cx="${x}" cy="${yy}" rx="${rx * m}" ry="${ry * m}" fill="#CBD8DB"/><path d="M${x - rx * .62} ${yy - ry * .2}Q${x - rx * .2} ${yy - ry * .72} ${x + rx * .34} ${yy - ry * .56}" fill="none" stroke="#fff" stroke-width="${Math.max(2, rx * .09)}" stroke-linecap="round"/></g>`;
    }
    lake.innerHTML = `<svg viewBox="0 0 ${W} ${H}">${s}</svg>`;
    $('#pace').textContent = `Spread evenly, that’s ${pace[count]}.`;
  };
  $('#count').addEventListener('change', draw);
  new ResizeObserver(draw).observe(lake);
}

/* ---- Gilda's Gems: show the videos that fit the time you have ---- */
if ($('#mins')) $('#mins').addEventListener('change', e => {
  const all = $$('#videos li'), fit = all.filter(li => !(li.hidden = +li.dataset.s > +e.target.value)).length;
  $('#fits').textContent = fit === all.length ? 'All nine, shortest first' : `${['None', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight'][fit]} of the nine fit`;
});

/* ---- posts: Gilda's words come from her own WordPress and are laid out with this site's type ---- */
const same = s => s.toLowerCase().replace(/&/g, 'and').replace(/[^a-z0-9]+/g, '');
const bare = s => s.replace(/[\s\u00a0]+/g, ' ').trim();
const moved = { 'contact-form/': 'book/', 'work-with-me/': 'individuals/', 'organizations1/': 'organizations/' };
const place = h => {                                   // where a page on her current site lives on this one
  if (!WP || !h.startsWith(WP)) return null;
  const rest = h.slice(WP.length).replace(/^\//, '');
  if (/^(wp-|category|tag|author|\?)|\.\w+$/.test(rest)) return null;   // a file or a list that only exists over there
  return rest.startsWith('#free') ? 'free-tools/' : moved[rest] || rest;
};
const LABEL = { '': 'The Non-Profit Path', 'book/': 'Book a free call', 'free-tools/': 'Get the free guides', 'individuals/': 'See individual coaching', 'organizations/': 'See organization support' };
const named = (text, h) => /^https?:\/\/\S+$|\(nonprofitpath\.com\)$/i.test(bare(text)) && LABEL[place(h)] || text;   // instead of a bare address or a pasted page title
const home = h => {                                    // links that point at her current site go to the same page here
  const to = place(h); if (to === null) return h;
  if (views.length) return '#' + (to.split('/').filter(Boolean).pop() || 'home');
  return local(ROOT + to || './');
};
const INLINE = { A: 'a', STRONG: 'strong', B: 'strong', EM: 'em', I: 'em', BR: 'br' }, BLOCK = { P: 'p', H1: 'h2', H2: 'h2', H3: 'h3', H4: 'h3', H5: 'p', H6: 'p', UL: 'ul', OL: 'ol', LI: 'li', BLOCKQUOTE: 'blockquote', TABLE: 'table', TBODY: 'tbody', THEAD: 'thead', TR: 'tr', TD: 'td', TH: 'th' };
const curly = (t, before = '') => {                    // straight quote marks become curly ones, like everywhere else on the site
  let opens = false;
  return t.replace(/["']/g, (q, i) => {
    const a = i ? t[i - 1] : before; if (!a || !/["']/.test(a)) opens = !a || /[\s(\[–—“‘]/.test(a);
    if (q === '"') return opens ? '“' : '”';
    return opens && !/^'(\d|(til|tis|twas|em|cause)\b)/i.test(t.slice(i)) ? '‘' : '’';
  });
};
const curl = root => {
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let n, block = null, before = '';
  while ((n = w.nextNode())) {
    const b = n.parentElement.closest('p,li,h2,h3,td,th,blockquote'); if (b !== block) { block = b; before = ''; }
    n.data = curly(n.data, before); before = n.data.slice(-1) || before;
  }
};
const SKIP = /^(SCRIPT|STYLE|FORM|NOSCRIPT|IFRAME|IMG|SVG|FIGURE|BUTTON|INPUT)$/i;
const copy = node => {
  if (node.nodeType === 3) return [document.createTextNode(node.data.replace(/\u00a0/g, ' '))];
  if (node.nodeType !== 1 || SKIP.test(node.tagName)) return [];
  const kids = [...node.childNodes].flatMap(copy), tag = INLINE[node.tagName] || BLOCK[node.tagName];
  if (!tag) return kids;
  const el = document.createElement(tag); el.append(...kids);
  if (tag === 'a') { const h = node.getAttribute('href') || ''; if (!/^(https?:|mailto:)/i.test(h)) return kids; el.href = home(h); const t = el.textContent, n = named(t, h); if (n !== t) el.textContent = n; }
  return /^(br|td|th)$/.test(tag) || bare(el.textContent) ? [el] : [];
};
const tidy = (html, title, legal) => {
  const doc = new DOMParser().parseFromString(html, 'text/html');
  const parts = $$('.elementor-widget-text-editor,.elementor-widget-heading', doc), out = document.createElement('div');
  for (const p of parts.length ? parts : [doc.body]) out.append(...copy(p));
  for (const n of [...out.childNodes]) if (n.nodeType === 3 && !bare(n.data)) n.remove();
  for (let i = 0, el; i < 2 && (el = out.firstElementChild) && el.textContent.length < 110 && same(el.textContent).startsWith(same(title).slice(0, 12)); i++) el.remove();   // the title is already at the top
  for (const p of $$('p', out)) {                       // a short line that is all bold, or Typed Like This:, is really a heading
    const t = bare(p.textContent), bold = p.children.length === 1 && bare(p.firstElementChild.textContent) === t && $('strong', p);
    const only = p.nextElementSibling && (bold || !legal && /^([A-Z][\w’'-]*\s?){2,6}:$/.test(t));
    if (/^https?:\/\/\S+$/.test(t) && !$('a', p)) { const a = document.createElement('a'); a.href = home(t); a.textContent = named(t, t); p.replaceChildren(a); }
    const part = legal && t.match(/^(?:Article\s+)?(\d+)\s*[–—)-]+\s*(.{3,60}?):?$/i);
    if (p.parentElement === out && t.length < 90 && (only || part)) {
      const h = document.createElement(legal && !part ? 'h3' : 'h2'), w = part ? part[2] : t.replace(/:$/, '');
      h.textContent = part ? `${part[1]}. ${w === w.toUpperCase() ? w[0] + w.slice(1).toLowerCase() : w}` : w; p.replaceWith(h);
    }
  }
  for (const l of $$('ul,ol', out)) while (l.nextElementSibling && l.nextElementSibling.tagName === l.tagName) { l.append(...l.nextElementSibling.children); l.nextElementSibling.remove(); }
  for (let n = out.firstElementChild; n; n = n.nextElementSibling) {   // three or more quoted lines in a row read better as a list
    const run = []; for (let q = n; q && q.tagName === 'P' && /^[“"].{2,160}[”"][.?!]?$/.test(bare(q.textContent)); q = q.nextElementSibling) run.push(q);
    if (run.length > 2) { const ul = document.createElement('ul'); n.before(ul); for (const q of run) { const li = document.createElement('li'); li.append(...q.childNodes); ul.append(li); q.remove(); } n = ul; }
  }
  if (!$('h2', out)) for (const h of $$('h3', out)) { const b = document.createElement('h2'); b.append(...h.childNodes); h.replaceWith(b); }   // headings start at the level below the title
  for (const t of $$('table', out)) {                   // a table with three columns scrolls sideways on a phone
    const s = document.createElement('div'); s.className = 'scroll'; t.replaceWith(s); s.append(t);
    if (t.rows[0] && t.rows[0].cells.length > 2) { t.className = 'three'; s.tabIndex = 0; s.setAttribute('role', 'region'); s.setAttribute('aria-label', 'Table'); }
  }
  curl(out); return out.childNodes;
};
const contents = box => {   // legal pages: build "On this page" from the headings
  const toc = $('.toc'), hs = $$('h2', box); if (!toc || hs.length < 4) return;
  $('ol', toc).innerHTML = hs.map((h, i) => { h.id = 'part-' + (i + 1); return `<li><a href="#part-${i + 1}"></a></li>`; }).join('');
  $$('a', toc).forEach((a, i) => a.textContent = hs[i].textContent);
  if (!views.length) toc.hidden = false;
};
const load = async box => {
  const { kind, slug, title } = box.dataset;
  try {
    const r = await fetch(`${WP}/wp-json/wp/v2/${kind}?slug=${slug}&_fields=content`); if (!r.ok) throw 0;
    const [post] = await r.json(), nodes = tidy(post.content.rendered, title, kind === 'pages'); if (!nodes.length) throw 0;
    box.replaceChildren(...nodes); contents(box);
  } catch { $('.wait', box).hidden = true; $('.away', box).hidden = false; }
};
const seen = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { seen.unobserve(e.target); load(e.target); } }), { rootMargin: '600px' });
$$('[data-kind]').forEach(b => seen.observe(b));
$$('.prose [data-saved]').forEach(contents);

/* ---- clients: their own words and photos come from Gilda's current site too ---- */
const sheets = {};
const sheet = slug => sheets[slug] ||= fetch(`${WP}/wp-json/wp/v2/pages?slug=${slug}&_fields=content`).then(r => r.ok ? r.json() : Promise.reject()).then(([p]) => new DOMParser().parseFromString(p.content.rendered, 'text/html'));
const quoteOf = (doc, name) => { const n = $$('.elementor-testimonial-name', doc).find(e => same(e.textContent) === same(name)); return n && n.closest('.elementor-widget-testimonial,.elementor-testimonial-wrapper'); };
const smallest = img => {                              // the photos are huge, so take the smallest copy that is still sharp
  const all = (img.getAttribute('srcset') || '').split(',').map(x => x.trim().split(/\s+/)).filter(x => parseInt(x[1]) >= 180).sort((a, b) => parseInt(a[1]) - parseInt(b[1]));
  return all.length ? all[0][0] : img.getAttribute('src');
};
const addFace = (box, to) => {
  const img = $('.elementor-testimonial-image img', box); if (!img || !/^https:/.test(img.getAttribute('src'))) return;
  const f = new Image(150, 150); f.alt = ''; f.onload = () => to.prepend(f); f.src = smallest(img);
};
const paragraphs = box => {                            // plain paragraphs, however the text was typed
  const out = ['']; const read = n => { if (n.nodeType === 3) out[out.length - 1] += n.data; else if (/^(BR|DIV)$/.test(n.nodeName) || BLOCK[n.nodeName]) { out.push(''); n.childNodes.forEach(read); out.push(''); } else n.childNodes.forEach(read); };
  box.childNodes.forEach(read); return out.map(bare).filter(Boolean);
};
const count = t => t.split(' ').length;
const split = paras => {                               // a long quote shows its opening, and the rest on request
  if (count(paras.join(' ')) <= 80) return [paras, []];
  const first = [], rest = [...paras]; let n = 0;
  while (rest.length && n < 38) {
    const p = rest.shift();
    if (n + count(p) <= 64) { first.push(p); n += count(p); continue; }
    const parts = p.match(/[^.!?]+[.!?]+["”’)]*\s*|[^.!?]+$/g) || [p]; let a = '';
    while (parts.length && count((a + parts[0]).trim()) + n <= 62) a += parts.shift();
    if (!a) a = parts.shift();
    first.push(a.trim()); n = 99; if (parts.length) rest.unshift(parts.join('').trim());
  }
  return [first, rest];
};
const speak = (box, to) => {
  let paras = paragraphs($('.elementor-testimonial-content', box)).map(t => curly(t)); if (!paras.length) return;
  const all = paras.join(' ');                         // some start with "After working with Gilda," and put the rest in quotes
  if (!/^“/.test(all) && !/“.*”[.!?]?$/.test(all)) { paras = paras.map(t => t.replace(/“/g, '‘').replace(/”/g, '’')); paras[0] = '“' + paras[0]; paras[paras.length - 1] += '”'; }
  const [first, rest] = split(paras), p = t => { const e = document.createElement('p'); e.textContent = t; return e; };
  to.replaceChildren(...first.map(p));
  if (rest.length) { const d = document.createElement('details'), s = document.createElement('summary'); s.textContent = 'Read the rest'; d.append(s, ...rest.map(p)); to.append(d); }
};
const listen = async el => {
  try {
    const box = quoteOf(await sheet(el.dataset.from), el.dataset.voice || el.dataset.face); if (!box) return;
    if (el.dataset.voice) speak(box, $('blockquote', el));
    addFace(box, el.dataset.voice ? $('figcaption', el) : el);
  } catch {}                                           // the short summary stays
};
const near = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { near.unobserve(e.target); listen(e.target); } }), { rootMargin: '900px' });
$$('[data-voice],[data-face]').forEach(e => near.observe(e));
if ($('#pay')) sheet('personal-development-coaching').then(doc => { const a = $('a[href^="https://www.paypal.com/"]', doc); if (a) { $('#pay a').href = a.getAttribute('href'); $('#pay').hidden = false; } }).catch(() => {});

/* ---- forms ---- */
const sent = { guide: 'your guide would be on its way to your inbox.', tools: 'your guides would be on their way to your inbox.', tips: 'the tips would be on their way to your inbox.', say: 'this would land in Gilda’s inbox. To reach her today, write to gilda@nonprofitpath.com.' };
$$('form[data-done]').forEach(form => form.addEventListener('submit', e => {
  if (form.getAttribute('action')) return;            // connected in site.json, so let it send
  e.preventDefault();
  let n = $('.note', form);
  if (!n) { n = document.createElement('p'); n.className = 'note'; n.setAttribute('role', 'status'); $('[type=submit]', form).after(n); }
  n.textContent = 'This is a design preview, so nothing was sent. On the live site, ' + sent[form.dataset.done];
}));
const c = $('#copy');
if (c) c.onclick = async () => { try { await navigator.clipboard.writeText(c.dataset.text); c.textContent = 'Copied'; } catch { c.textContent = 'Select the address above to copy it'; } setTimeout(() => c.textContent = 'Copy the address', 2500); };
}
