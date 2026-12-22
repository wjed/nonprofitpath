"""Draws the one line the whole site is built around: a tangle that works itself loose."""
import math, random, json

def smooth(pts, d=1):
    """Catmull-Rom through pts, written as cubic Beziers."""
    f=lambda v:(f'{v:.{d}f}'.rstrip('0').rstrip('.') or '0')
    out=[f'M{f(pts[0][0])} {f(pts[0][1])}']
    n=len(pts)
    for i in range(n-1):
        p0=pts[max(i-1,0)];p1=pts[i];p2=pts[i+1];p3=pts[min(i+2,n-1)]
        c1=(p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6)
        c2=(p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6)
        out.append('C'+' '.join(f(v) for v in (*c1,*c2,*p2)))
    return ''.join(out)

def noise(seed,k=6):
    r=random.Random(seed);a=[(r.uniform(.4,1),r.uniform(0,6.28),i+1) for i in range(k)]
    s=sum(x[0]/x[2] for x in a)
    return lambda t:sum(w/m*math.sin(m*t+p) for w,p,m in a)/s

def interp(t,pts):
    for (a,x),(b,y) in zip(pts,pts[1:]):
        if t<=b: return x+(y-x)*(t-a)/(b-a)
    return pts[-1][1]

def blur(v,w):
    n=len(v); out=[]
    for i in range(n):
        k=min(w,i,n-1-i); out.append(sum(v[i-k:i+k+1])/(2*k+1))
    return out

def unwind(xs,turns,rx,ry,cy,seed,n=520,mess=.55,messy_until=.45,prec=3.0,phase=2.4):
    """The three states in one stroke: knotted, looping, calm. Each argument is a list of (time, value)."""
    nx,ny,nr=noise(seed,3),noise(seed+1,3),noise(seed+2,3)
    T=[i/n for i in range(n+1)]
    col=lambda p,w=14: blur([interp(t,p) for t in T],w)
    X,A,RX,RY,CY=col(xs),col(turns),col(rx),col(ry),col(cy)
    pts=[]
    for i,t in enumerate(T):
        k=max(0,1-t/messy_until); k=k*k*(3-2*k)
        th=2*math.pi*A[i]+phase; ph=prec*k*math.sin(t*9+seed)
        w=1+.34*k*nr(t*31)
        u,v=RX[i]*w*math.cos(th),RY[i]*w*(1-.28*k)*math.sin(th)
        x=X[i]+u*math.cos(ph)-v*math.sin(ph)+mess*RX[0]*k*nx(t*26)
        y=CY[i]+(u*math.sin(ph)+v*math.cos(ph))+mess*.62*RX[0]*k*ny(t*23)
        pts.append((x,y))
    return pts
