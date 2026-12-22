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

/* ---- the knot: tangled at 0, a straight line at 1 ---- */
const N = 360, ease = p => {
  const v = Array.from({ length: N + 1 }, (_, n) => { const t = n / N; let i = 1; while (i < p.length - 1 && t > p[i][0]) i++; const [a, x] = p[i - 1], [b, y] = p[i]; return x + (y - x) * (t - a) / (b - a); });
  return v.map((_, i) => { const k = Math.min(10, i, N - i); let s = 0; for (let j = i - k; j <= i + k; j++) s += v[j]; return s / (2 * k + 1); });
};
const X = ease([[0, 70], [.5, 140], [.8, 360], [1, 552]]), A = ease([[0, 0], [.5, 7.2], [.8, 11.2], [1, 12.1]]),
  RX = ease([[0, 58], [.5, 42], [.74, 25], [.82, 17], [.86, 0], [1, 0]]), RY = ease([[0, 50], [.5, 40], [.8, 19], [.88, 9], [1, 3]]);
const wob = (t, q) => (Math.sin(t + q) + .5 * Math.sin(2 * t + q * 1.7) + .33 * Math.sin(3 * t + q * .6)) / 1.83, n1 = v => v.toFixed(1);
const line = q => { let d = `M${n1(q[0][0])} ${n1(q[0][1])}`; for (let i = 1; i < q.length - 1; i++) { const [x, y] = q[i], [a, b] = q[i + 1]; d += `Q${n1(x)} ${n1(y)} ${n1((x + a) / 2)} ${n1((y + b) / 2)}`; } return d; };
const knotted = p => {
  const g = 1 - p;
  return X.map((x, i) => {
    const t = i / N; let k = Math.max(0, 1 - t / .56); k *= k * (3 - 2 * k);
    const th = 2 * Math.PI * A[i] + 2.4, ph = 4 * k * Math.sin(t * 9 + 12), w = g * (1 + .3 * k * wob(t * 31, 3)), u = RX[i] * w * Math.cos(th), v = RY[i] * w * (1 - .28 * k) * Math.sin(th);
    return [x * g + (8 + 544 * t) * p + u * Math.cos(ph) - v * Math.sin(ph) + 30 * k * g * wob(t * 26, 1), 66 + u * Math.sin(ph) + v * Math.cos(ph) + 18 * k * g * wob(t * 23, 5)];
  });
};

/* ---- 15-minute timers: the knot comes loose as the time passes ---- */
const FULL = 15 * 60e3, IDLE = 'Start a 15-minute timer';
$$('.timer').forEach(box => {
  const loose = $('.loose', box), btn = $('.go', box), left = $('.left', box); let end = 0, tick = 0;
  const step = () => {
    const ms = Math.max(0, end - Date.now()), s = Math.ceil(ms / 1000);
    left.setAttribute('aria-live', s <= 1 ? 'polite' : 'off');
    loose.setAttribute('d', line(knotted(1 - ms / FULL)));
    left.textContent = ms ? `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}` : 'Time’s up. Nice work.';
    if (!ms) { clearInterval(tick); tick = 0; btn.textContent = 'Go again'; }
  };
  btn.onclick = () => {
    if (tick) { clearInterval(tick); tick = 0; left.textContent = ''; loose.setAttribute('d', line(knotted(0))); btn.textContent = IDLE; return; }
    end = Date.now() + FULL; tick = setInterval(step, 1000); btn.textContent = 'Stop the timer'; step();
  };
  loose.setAttribute('d', line(knotted(0)));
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
const home = h => {   // links that point at her current site go to the same page here
  if (!WP || !h.startsWith(WP)) return h;
  const rest = h.slice(WP.length).replace(/^\//, ''), to = rest.startsWith('#free') ? 'free-tools/' : moved[rest] || rest;
  if (/^(wp-|category|tag|author|\?)|\.\w+$/.test(rest)) return h;   // a file or a list that only exists over there
  if (views.length) return '#' + (to.split('/').filter(Boolean).pop() || 'home');
  return local(ROOT + to || './');
};
const INLINE = { A: 'a', STRONG: 'strong', B: 'strong', EM: 'em', I: 'em', BR: 'br' }, BLOCK = { P: 'p', H1: 'h2', H2: 'h2', H3: 'h3', H4: 'h3', H5: 'p', H6: 'p', UL: 'ul', OL: 'ol', LI: 'li', BLOCKQUOTE: 'blockquote', TABLE: 'table', TBODY: 'tbody', THEAD: 'thead', TR: 'tr', TD: 'td', TH: 'th' };
const SKIP = /^(SCRIPT|STYLE|FORM|NOSCRIPT|IFRAME|IMG|SVG|FIGURE|BUTTON|INPUT)$/i;
const copy = node => {
  if (node.nodeType === 3) return [document.createTextNode(node.data.replace(/\u00a0/g, ' '))];
  if (node.nodeType !== 1 || SKIP.test(node.tagName)) return [];
  const kids = [...node.childNodes].flatMap(copy), tag = INLINE[node.tagName] || BLOCK[node.tagName];
  if (!tag) return kids;
  const el = document.createElement(tag); el.append(...kids);
  if (tag === 'a') { const h = node.getAttribute('href') || ''; if (!/^(https?:|mailto:)/i.test(h)) return kids; el.href = home(h); }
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
    if (/^https?:\/\/\S+$/.test(t) && !$('a', p)) { const a = document.createElement('a'); a.href = home(t); a.textContent = t; p.replaceChildren(a); }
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
  return out.childNodes;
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

/* ---- posts: a trail down the margin that shows how far you've read ---- */
$$('.trail').forEach(t => {
  const svg = $('svg', t), [ahead, done] = $$('path', svg), end = $('circle', svg); let len = 0;
  const draw = () => {
    const h = t.clientHeight; if (!h || getComputedStyle(t).display === 'none') return;
    const k = knotted(0).slice(0, 300).map(([x, y]) => [48 + (y - 66) * .62, 40 + (x - 60) * .46]), [lx, ly] = k[k.length - 1];
    for (let y = ly + 24; y < h - 34; y += 24) { const g = Math.min(1, (y - ly) / 200); k.push([lx + (48 - lx) * g + 15 * g * Math.sin((y - ly) / 92), y]); }
    const d = line(k); ahead.setAttribute('d', d); done.setAttribute('d', d);
    end.setAttribute('cx', k[k.length - 1][0]); end.setAttribute('cy', h - 24); end.setAttribute('r', 15);
    len = done.getTotalLength(); done.style.strokeDasharray = len; move();
  };
  const move = () => { if (!len) return; const r = t.getBoundingClientRect(), p = calm ? 1 : Math.min(1, Math.max(0, (innerHeight * .62 - r.top) / r.height)); done.style.strokeDashoffset = len * (1 - p); };
  new ResizeObserver(draw).observe(t); addEventListener('scroll', move, { passive: true });
});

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
