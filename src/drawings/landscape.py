"""The landscape behind the home page, the booking page and the foot of every page."""
import math
from lines import smooth
from kit import curve, f

def ray_path(x, y, n, r=1900, start=0.0):
    step, d = 2 * math.pi / n, ''
    for i in range(n):
        a = start + i * step
        b = a + step * .5
        d += f'M{f(x)} {f(y)}L{f(x + r * math.cos(a))} {f(y + r * math.sin(a))}L{f(x + r * math.cos(b))} {f(y + r * math.sin(b))}Z'
    return d

def ribbon(points, flat=.42, k=8):
    """A road seen from low down: wide where it is near, a thread where it meets the sky."""
    s = curve(points, k)
    left, right = [], []
    for i, (x, y, w) in enumerate(s):
        x0, y0, _ = s[max(i - 1, 0)]
        x1, y1, _ = s[min(i + 1, len(s) - 1)]
        dx, dy = x1 - x0, (y1 - y0) / flat
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n, dx / n * flat
        left.append((x + nx * w / 2, y + ny * w / 2))
        right.append((x - nx * w / 2, y - ny * w / 2))
    return smooth(left) + 'L' + smooth(right[::-1])[1:] + 'Z'

PATHS = {}
PATHS['RAYS']=ray_path(1308,372,22,1900,.06)
PATHS['ROAD1']=ribbon([(960,775,128),(1085,716,98),(1236,668,74),(1276,622,56),(1206,582,43),(1180,560,38)])
PATHS['ROAD2']=ribbon([(1180,592,40),(1246,552,31),(1330,524,24),(1306,494,17),(1254,472,13)])
PATHS['ROAD3']=ribbon([(1252,482,13),(1288,448,9),(1322,424,6.5),(1306,402,4.5),(1308,384,3)])
PATHS['RAYS_S']=ray_path(338,196,20,900,.05)
PATHS['ROADS1']=ribbon([(250,470,92),(330,428,64),(392,392,44),(372,360,30),(338,342,24)])
PATHS['ROADS2']=ribbon([(330,352,24),(372,316,16),(384,284,10),(350,256,6.5),(338,234,4)])
