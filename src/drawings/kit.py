"""Shapes shared by every drawing on the site: hills, trees, sun, clouds, roads."""
import math, random
from lines import smooth

INK, LAGOON, DEEP, SKY, MIST = '#14183D', '#0C5A63', '#073B43', '#BFEAE6', '#E3F6F2'
SUN, PATH, LOTUS, LOTUS_DARK = '#FFDC68', '#FFB43C', '#C4286A', '#A01B53'

def f(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.') or '0'

def shape(d, fill, extra=''):
    return f'<path d="{d}" fill="{fill}"{" " + extra if extra else ""}/>'

def stroke(d, color, width, extra=''):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{f(width)}" stroke-linecap="round" stroke-linejoin="round"{" " + extra if extra else ""}/>'

def circle(x, y, r, fill, extra=''):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}"{" " + extra if extra else ""}/>'

def ellipse(x, y, rx, ry, fill, extra=''):
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}"{" " + extra if extra else ""}/>'

def rect(x, y, w, h, fill, extra=''):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{fill}"{" " + extra if extra else ""}/>'

def group(inner, x=0, y=0, scale=1, rotate=0, extra=''):
    t = f'translate({f(x)} {f(y)})' + (f' rotate({f(rotate)})' if rotate else '') + (f' scale({scale})' if scale != 1 else '')
    return f'<g transform="{t}"{" " + extra if extra else ""}>{inner}</g>'

def curve(points, k=12):
    """A smooth line through the points (Catmull-Rom), as a list of points."""
    out = []
    for i in range(len(points) - 1):
        a, b, c, d = points[max(i - 1, 0)], points[i], points[i + 1], points[min(i + 2, len(points) - 1)]
        for j in range(k):
            t = j / k
            out.append(tuple(.5 * (2 * b[m] + (c[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * t * t
                                   + (3 * b[m] - a[m] - 3 * c[m] + d[m]) * t ** 3) for m in range(len(b))))
    return out + [tuple(points[-1])]

def hill_line(points):
    return curve(points, 14)

def hill(points, fill, bottom=580, extra=''):
    p = hill_line(points)
    return shape(smooth(p) + f'L{f(p[-1][0])} {bottom}L{f(p[0][0])} {bottom}Z', fill, extra)

def height_at(points, x):
    p = hill_line(points)
    for a, b in zip(p, p[1:]):
        if a[0] <= x <= b[0]:
            return a[1] + (b[1] - a[1]) * (x - a[0]) / ((b[0] - a[0]) or 1)
    return p[-1][1]

def road(points, fill=PATH, flat=.42):
    """A road seen from low down. Each point is (x, y, width)."""
    s = curve(points, 9)
    left, right = [], []
    for i, (x, y, w) in enumerate(s):
        x0, y0, _ = s[max(i - 1, 0)]
        x1, y1, _ = s[min(i + 1, len(s) - 1)]
        dx, dy = x1 - x0, (y1 - y0) / flat
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n, dx / n * flat
        left.append((x + nx * w / 2, y + ny * w / 2))
        right.append((x - nx * w / 2, y - ny * w / 2))
    return shape(smooth(left) + 'L' + smooth(right[::-1])[1:] + 'Z', fill)

def rays(x, y, n, color='#fff', opacity=.36, r=1900, start=0.0):
    step, d = 2 * math.pi / n, ''
    for i in range(n):
        a = start + i * step
        b = a + step * .5
        d += f'M{f(x)} {f(y)}L{f(x + r * math.cos(a))} {f(y + r * math.sin(a))}L{f(x + r * math.cos(b))} {f(y + r * math.sin(b))}Z'
    return shape(d, color, f'opacity="{opacity}"')

def sun(x, y, r, fill='#FFE27F', ring=.55):
    return circle(x, y, r, fill) + f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="none" stroke="#fff" stroke-opacity="{ring}" stroke-width="{f(r * .22)}"/>'

def tree(x, y, s=1.0, dark='#17766B', light='#4DB39F', trunk='#0F5F58'):
    g = (shape('M-2.4 0V-24H2.4V0Z', trunk) + shape('M0-68C15-68 21-46 18-32C15-18-15-18-18-32C-21-46-15-68 0-68Z', dark)
         + shape('M5-65C15-60 19-44 17-32C15-22 6-20 2-20C11-30 13-50 5-65Z', light))
    return group(g, x, y, s)

def pine(x, y, s=1.0, dark='#17766B', light='#4DB39F', trunk='#0F5F58'):
    g = (rect(-3, -14, 6, 14, trunk) + shape('M0-92L20-58H11L26-34H14L32-10H-32L-14-34H-26L-11-58H-20Z', dark)
         + shape('M0-92L20-58H11L26-34H14L32-10H6C10-40 6-70 0-92Z', light, 'opacity=".55"'))
    return group(g, x, y, s)

def cloud(x, y, s=1.0, fill='#fff', shade=None):
    body = 'M-92 30C-124 30-126-10-92-12C-92-44-48-54-32-30C-18-66 44-62 48-22C74-36 108-14 98 10C112 14 108 30 92 30Z'
    g = shape(body, fill)
    if shade:
        g += shape('M-92 30C-116 30-122 8-106-4C-92 14-60 16-34 10C-8 22 44 20 62 8C78 18 96 16 102 12C108 20 104 30 92 30Z', shade)
    return group(g, x, y, s)

def stars(n, seed, x0, x1, y0, y1, fill=SKY, big=2.6):
    r = random.Random(seed)
    return ''.join(circle(r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(1, big), fill, f'opacity="{f(r.uniform(.35, .95))}"') for _ in range(n))

def dog(x, y, s=1.0, coat='#F2D9A2', shadow='#D9B670', pose='lying', flip=False):
    """Gilda writes about her golden lab, so he turns up on a few pages."""
    if pose == 'lying':
        g = (stroke('M-46-10C-64-10-66-22-60-28', coat, 8)
             + shape('M-52 0C-54-24-28-34-4-32C16-34 30-28 34-18C40-20 52-20 58-12C62-6 60 0 54 0Z', coat)
             + shape('M-52 0C-52-12-44-20-34-22C-22-18-20-6-26 0Z', shadow, 'opacity=".7"')
             + shape('M30-18C28-8 32-2 40-3C44-10 42-19 36-21Z', shadow)
             + circle(57, -10, 2.8, INK) + stroke('M46-14C48-12 50-12 52-14', INK, 1.6)
             + shape('M26 0C26-6 34-7 44-6L58-4C64-4 64 0 60 0Z', coat))
    else:
        g = (stroke('M-24-6C-40-6-44-18-38-26', coat, 7)
             + shape('M-28 0C-34-24-20-48-2-56C4-70 20-78 32-72C40-72 48-66 50-60C48-54 40-52 34-52C28-38 24-20 24 0Z', coat)
             + shape('M-28 0C-32-18-20-28-8-24C2-18 0-6-4 0Z', shadow, 'opacity=".7"')
             + shape('M8-66C2-58 2-46 8-42C16-44 18-58 16-68Z', shadow)
             + circle(49, -62, 3.2, INK) + circle(34, -65, 2, INK))
    return group(g, x, y) if s == 1 and not flip else f'<g transform="translate({f(x)} {f(y)}) scale({-s if flip else s} {s})">{g}</g>'

def picture(inner, title, background, w=1440, h=560, window=None):
    x, y, vw, vh = window or (0, 0, w, h)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{vw}" height="{vh}" viewBox="{x} {y} {vw} {vh}" role="img" aria-label="{title}">'
            f'<rect width="{w}" height="{h}" fill="{background}"/>{inner}</svg>\n')
