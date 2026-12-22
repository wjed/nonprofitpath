"""Turns a list of points into a smooth SVG line."""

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
