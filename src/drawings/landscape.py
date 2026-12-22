"""The landscape behind the home page, the booking page and the foot of every page, plus the line that loosens."""
import math
from lines import unwind, smooth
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
knot=unwind([(0,125),(.5,215),(.8,445),(1,640)],[(0,0),(.5,7.2),(.8,11.2),(1,12.1)],[(0,100),(.5,66),(.74,34),(.82,22),(.86,0),(1,0)],
    [(0,84),(.5,62),(.8,26),(.88,13),(1,5)],[(0,108),(.8,114),(1,128)],12,n=380,mess=.72,messy_until=.56,prec=4)
knot=knot[:-34]; (xa,ya),(xb,yb)=knot[-2],knot[-1]; m=(yb-ya)/(xb-xa)   # leave the curve on its own slope, then run on level behind Gilda
L=905-xb; knot+=[(xb+L*t,(2*t**3-3*t*t+1)*yb+(t**3-2*t*t+t)*L*m*.9+(3*t*t-2*t**3)*134) for t in (i/16 for i in range(1,17))]
PATHS['TANGLE']=smooth(knot)
st=unwind([(0,170),(.45,330),(.78,905),(1,1530)],[(0,0),(.45,9),(.78,14.2),(1,16.4)],[(0,104),(.45,78),(.70,52),(.79,40),(.83,0),(1,0)],
    [(0,100),(.45,82),(.78,44),(.86,24),(1,10)],[(0,120),(1,120)],5,n=460)
PATHS['STAGES']=smooth(st)

# The same line in three pieces for phones, one above each program. Every piece runs in from the left edge and out to the right.
def ease_to(p,q,mp=0,mq=0,n=14):
    L=q[0]-p[0]
    return [(p[0]+L*t,(2*t**3-3*t*t+1)*p[1]+(t**3-2*t*t+t)*L*mp+(3*t*t-2*t**3)*q[1]+(t**3-t*t)*L*mq) for t in (i/n for i in range(1,n+1))]
tops=[i for i in range(1,len(st)-1) if st[i][1]<st[i-1][1] and st[i][1]<=st[i+1][1]]     # the pen moves level and to the right here
level=[(x,132) for x in range(-900,-20,80)]
def piece(core,x0):
    core=[(x-x0,y) for x,y in core]
    into=level+ease_to(level[-1],core[0]); out=ease_to(core[-1],(core[-1][0]+250,132),n=12)
    return smooth(into+core[1:]+out+[(out[-1][0]+80*i,132) for i in range(1,14)])
ka=[i for i in tops if st[i][0]>150][0]; kb=[i for i in tops if 330<st[i][0]<420][-1]
la=[i for i in tops if st[i][0]>430][0]; lb=[i for i in tops if st[i][0]>740][0]
PATHS['BIT1']=piece(st[ka:kb+1],-45); PATHS['BIT2']=piece(st[la:lb+1],290)
PATHS['BIT3']=smooth([(x,124+math.sin((x-40)/92)*(30*math.exp(-max(0,x+40)/420) if x>-60 else 30)) for x in range(-900,1700,22)])
PATHS['RAYS']=ray_path(1308,372,22,1900,.06)
PATHS['ROAD1']=ribbon([(960,775,128),(1085,716,98),(1236,668,74),(1276,622,56),(1206,582,43),(1180,560,38)])
PATHS['ROAD2']=ribbon([(1180,592,40),(1246,552,31),(1330,524,24),(1306,494,17),(1254,472,13)])
PATHS['ROAD3']=ribbon([(1252,482,13),(1288,448,9),(1322,424,6.5),(1306,402,4.5),(1308,384,3)])
PATHS['RAYS_S']=ray_path(338,196,20,900,.05)
PATHS['ROADS1']=ribbon([(250,470,92),(330,428,64),(392,392,44),(372,360,30),(338,342,24)])
PATHS['ROADS2']=ribbon([(330,352,24),(372,316,16),(384,284,10),(350,256,6.5),(338,234,4)])
