# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["numpy","scipy","shapely","manifold3d"]
# ///
"""Palacio da Pena, 1:400, nine solid colours. Units: metres (x east, y north, z=0 forecourt).
Footprints: (c) OpenStreetMap contributors, ODbL. Heights estimated from photographs."""
import math, sys, time, pickle, os
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS, Mesh, OpType, JoinType
from scipy.ndimage import gaussian_filter
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = 2.5                                   # mm per metre -> 1:400
HL, HS, CH = 62.0, 42.5, 9.0                 # base half length, half width, corner chamfer
ANG, CEN = math.radians(76), (10.0, -6.0)      # long axis direction and base centre
ZB = -25.0                                    # underside
COLORS = {'red':'#B3262B','yellow':'#F0AE1B','purple':'#8C86A6','terracotta':'#C9683C','white':'#E9E4D8',
          'slate':'#3F4A54','rock':'#8D8B86','dgreen':'#2F5D3A','lgreen':'#758C29'}
PRIORITY = ['slate','white','terracotta','yellow','purple','red','rock','lgreen','dgreen']
P = {c: [] for c in COLORS}
CUT = []                                      # voids cut from every wall colour
rng = np.random.default_rng(7)

def add(c, *ms): P[c].extend(ms)
def ccw(p):
    p = [tuple(map(float, q)) for q in p]
    if p[0] == p[-1]: p = p[:-1]
    a = sum(p[i][0]*p[(i+1) % len(p)][1]-p[(i+1) % len(p)][0]*p[i][1] for i in range(len(p)))
    return p if a > 0 else p[::-1]
def cs(p): return p if isinstance(p, CS) else CS([ccw(p)])
def off(p, d): return cs(p).offset(d, JoinType.Miter, 2.0)
def pr(p, z0, z1): return M.extrude(cs(p), z1-z0).translate((0, 0, z0))
def cyl(c, r, z0, z1, r2=None, n=48): return M.cylinder(z1-z0, r, r if r2 is None else r2, n).translate((c[0], c[1], z0))
def circ(c, r, n=48, a0=0): return [(c[0]+r*math.cos(a0+2*math.pi*i/n), c[1]+r*math.sin(a0+2*math.pi*i/n)) for i in range(n)]
def rect(c, w, d, a=0):
    ca, sa = math.cos(a), math.sin(a)
    return [(c[0]+x*ca-y*sa, c[1]+x*sa+y*ca) for x, y in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
def dome(c, r, z, k=1.0, n=48):
    s = M.sphere(r, n).scale((1, 1, k)).translate((c[0], c[1], z))
    return s ^ cyl(c, r*2, z, z+r*2*k)
def flare(p, z, out, h):                      # 45-degree corbel ending at z, then a band of height h
    n = max(2, round(out/0.12)); s = [pr(off(p, out*(i+1)/n), z-out+out*i/n, z+h) for i in range(n)]
    return M.batch_boolean(s, OpType.Add)
def ring(p, t, z0, z1): return pr(cs(p)-off(p, -t), z0, z1)
def merlons(p, z, h=1.0, w=0.85, gap=0.7, t=0.5, closed=True, point=True):
    p = ccw(p) if closed else [tuple(q) for q in p]
    o = []
    for i in range(len(p) if closed else len(p)-1):
        a, b = np.array(p[i]), np.array(p[(i+1) % len(p)]); L = np.linalg.norm(b-a)
        if L < 0.6: continue
        u = (b-a)/L; nn = np.array([-u[1], u[0]]); k = max(1, round((L+gap)/(w+gap))); q = (L-w)/max(1, k-1) if k > 1 else 0
        for j in range(k):
            s = w/2+j*q if k > 1 else L/2
            m, r_ = a+u*s+nn*t/2, math.atan2(u[1], u[0]); w_ = min(w, L)
            if point: o.append(M.hull_points(np.array([(*q_, z_) for q_ in rect(m, w_, t, r_) for z_ in (z-.05, z+h*.6)]+[(*q_, z+h*1.15) for q_ in rect(m, w_*.3, t, r_)])))
            else: o.append(pr(rect(m, w_, t, r_), z-0.05, z+h))
    return M.batch_boolean(o, OpType.Add)
def round_merlons(c, r, z, n, h=1.0, t=0.5):
    o = [pr([(c[0]+q*math.cos(b), c[1]+q*math.sin(b)) for q, b in ((r-t, a-d), (r, a-d), (r, a+d), (r-t, a+d))], z-0.05, z+h)
         for a in np.arange(n)*2*math.pi/n for d in [0.27*2*math.pi/n]]
    return M.batch_boolean(o, OpType.Add)

# ---- openings: profile drawn in the wall plane, extruded along the outward normal
def profile(w, h, kind):
    if kind == 'rect': return [(-w/2, 0), (w/2, 0), (w/2, h), (-w/2, h)]
    if kind == 'round': return [(w/2*math.cos(t), h/2+w/2*math.sin(t)) for t in np.linspace(0, 2*math.pi, 20, endpoint=False)]
    if kind == 'gothic':
        s = h-w*0.866; a = [(-w/2+w*math.cos(t), s+w*math.sin(t)) for t in np.linspace(0, math.pi/3, 7)]
        return [(-w/2, 0), (w/2, 0)]+a+[(-x, y) for x, y in a[-2::-1]]
    s = h-w/2; return [(-w/2, 0), (w/2, 0)]+[(w/2*math.cos(t), s+w/2*math.sin(t)) for t in np.linspace(0, math.pi, 13)]
def onwall(sec, pt, nrm, z, d0, d1):          # d0..d1 along the outward normal
    m = M.extrude(cs(sec), d1-d0).translate((0, 0, d0))
    n = np.array(nrm)/np.linalg.norm(nrm); r = (-n[1], n[0])   # local x -> r, y -> up, z -> n
    return m.transform(np.array([[r[0], 0, n[0], pt[0]], [r[1], 0, n[1], pt[1]], [0, 1, 0, z]]))
def window(pt, nrm, z, w=1.1, h=2.0, kind='arch', f=0.24, mull=True, deep=0.6, out=0.2):
    p = profile(w, h, kind); g = off(p, f)-cs(p)
    if mull and w >= 1.0:
        g = g+((cs(rect((0, h/2), 0.2, h+.2))+cs(rect((0, h*0.55), w+.2, 0.2))) ^ cs(p))
    add('white', onwall(g, pt, nrm, z, -deep, out)); add('slate', onwall(off(p, .02), pt, nrm, z, -deep, 0.05))
def edge(a, b, inside):
    a, b = np.array(a, float), np.array(b, float); u = (b-a)/np.linalg.norm(b-a); n = np.array([u[1], -u[0]])
    if np.dot(np.array(inside)-a, n) > 0: n = -n
    return a, b, n
def windows(a, b, inside, fr, z, **k):        # fr: count or list of fractions along the edge
    a, b, n = edge(a, b, inside)
    if isinstance(fr, int): fr = [(i+.5)/fr for i in range(fr)]
    for f in fr: window(a+(b-a)*f, n, z, **k)
def cwin(c, r, angs, z, **k):
    for d in angs:
        t = math.radians(d); n = (math.cos(t), math.sin(t)); window((c[0]+r*n[0], c[1]+r*n[1]), n, z, **k)
def quoins(p, z0, z1, s=0.62, pro=0.12):       # stone corners, only for right-angled plans
    g = off(p, pro)-off(p, -0.35); k = cs([(0, 0), (.01, 0), (0, .01)])
    for q in ccw(p): k = k+cs(rect(q, s*2, s*2, math.atan2(p[1][1]-p[0][1], p[1][0]-p[0][0])))
    return pr(g ^ k, z0, z1)
def gable(a, b, c, d, z0, z1):                # eaves a-b and d-c, ridge between midpoints of a-d and b-c
    m1, m2 = ((a[0]+d[0])/2, (a[1]+d[1])/2), ((b[0]+c[0])/2, (b[1]+c[1])/2)
    return M.hull_points(np.array([(*q, z) for q in (a, b, c, d) for z in (z0-.3, z0)]+[(*m1, z1), (*m2, z1)]))
def hip(p, z, inset, h):
    q = off(p, -inset).to_polygons()
    if not q: return pr(off(p, -.3), z-.3, z+.1)
    t = max(q, key=len); return M.hull_points(np.array([(*x, z-.3) for x in ccw(p)]+[(*x, z) for x in ccw(p)]+[(*x, z+h) for x in t]))
def finial(c, z, r=.32, h=1.5): add('white', cyl(c, r, z-.4, z+h*.5, r*.8, 12), M.sphere(r*1.5, 12).translate((c[0], c[1], z+h*.5)), cyl(c, r, z+h*.5, z+h, .16, 12))
def turret(c, r, z0, z1, body, cone=1.8, n=20):  # corner turret on a corbel with a stone cone
    add(body, cyl(c, .1, z0-r*1.3, z0, r, n), cyl(c, r, z0, z1, n=n)); add('white', cyl(c, r+.12, z1, z1+.3, n=n), cyl(c, r+.05, z1+.3, z1+.3+cone, .16, n))

# =============================== great tower ===============================
GT, GR = (-13.2, -25.8), 7.1
add('yellow', cyl(GT, GR, -14, 16, n=96), M.batch_boolean([cyl(GT, GR+.12*i, 14.9+.12*i, 16.4, n=96) for i in range(1, 4)], OpType.Add),
    round_merlons(GT, GR+.36, 16.4, 30, .9, .55))
for z in (3.0, 6.9, 11.2): add('yellow', cyl(GT, GR+.18, z, z+.35, n=96))
add('white', cyl(GT, GR+.42, 15.5, 15.9, n=96))
add('slate', cyl(GT, GR-.3, 16, 16.45, n=96), cyl(GT, 6.1, 16.3, 17, n=96), dome(GT, 6.1, 16.95, 1.06, 96))
for i in range(16):                          # dome ribs
    a = i*math.pi/8; s = M.sphere(6.28, 96).scale((1, 1, 1.06)).translate((*GT, 16.95))
    add('slate', s ^ pr(rect((GT[0]+3.2*math.cos(a), GT[1]+3.2*math.sin(a)), 6.4, .24, a), 16.95, 24))
BAY = [-6, 45, 97, 200, 252, 304]
cwin(GT, 6.05, BAY, 17.35, w=1.0, h=1.0, kind='round', mull=False, out=.3)
add('slate', cyl(GT, 1.0, 23.1, 23.8, n=24)); add('white', cyl(GT, .7, 23.7, 25.1, n=20), cyl(GT, .95, 25.1, 25.4, n=20), dome(GT, .85, 25.4, 1.1, 20), cyl(GT, .3, 26, 27.6, .16, 12))
cwin(GT, GR, BAY, 12.1, w=1.2, h=2.3); cwin(GT, GR, [-6, 200, 252, 304], 7.7, w=1.2, h=2.4); cwin(GT, GR, [-6, 200, 252, 304], 4.0, w=1.0, h=1.6)
cwin(GT, GR, [-6, 200, 252], .3, w=1.1, h=1.9); cwin(GT, GR, [97], 7.6, w=1.2, h=2.2, mull=False)
cwin(GT, GR+1.3, [178, 203, 243], -4.0, w=1.1, h=.9, kind='rect', mull=False)
add('yellow', cyl(GT, GR+1.3, -16, -2.2, n=96), cyl(GT, GR+1.3, -2.3, -1.2, n=96)-cyl(GT, GR+.8, -3, 0, n=96))
ST = (-19.8, -18.5)
add('yellow', cyl(ST, 2.85, -14, 18.6), M.batch_boolean([cyl(ST, 2.85+.12*i, 17.6+.12*i, 18.8) for i in (1, 2, 3)], OpType.Add), round_merlons(ST, 3.2, 18.8, 12, .8, .5))
add('slate', cyl(ST, 2.6, 18.5, 19.8, .3)); add('yellow', cyl(ST, 3.0, 11.2, 11.55), cyl(ST, 3.0, 3, 3.35));
for z in (.4, 2.2, 4.0, 5.9, 7.8, 10.2, 12.7, 15.3): cwin(ST, 2.85, [197], z, w=.8, h=.8, kind='round', mull=False)   # one round window per turn of the stair
for z in (12.5, 15.4): cwin(ST, 2.85, [42], z, w=.8, h=.8, kind='round', mull=False)

# =============================== purple wing ===============================
A, B, C, D = (3.214, -9.631), (-3.5, -20.3), (-12.4, -14.8), (-5.786, -4.131)
PW = [(-5.786,-4.131),(-3.886,-5.331),(-1.7,-1.9),(-1.0,-2.4),(3.4,-5.0),(2.7,-6.2),(1.314,-8.431),(3.214,-9.631),(-3.5,-20.3),(-5.3,-19.1),(-7.2,-22.1),(-12.2,-18.8),(-10.5,-16.0),(-12.4,-14.8)]
PC = [(3.9,6.0),(8.4,3.4),(3.4,-5.0),(-1.0,-2.4)]
main = [A, B, C, D]; mid = (-4.3, -11.7)
for poly, top in ((main, 12.4), (PW, 10.6), (PC, 11.0)):
    add('purple', pr(poly, -16, top)); t_ = M.batch_boolean([flare(poly, top, .36, .4), ring(off(poly, .2), .6, top, top+.8)], OpType.Add); add('white', t_ if poly is main else t_-pr(off(main, .45), 0, 30))
m_ad, m_bc = (np.array(A)+D)/2, (np.array(B)+C)/2; wd = np.array([-.85, .53])
west = cs([tuple(m_ad+(m_ad-m_bc)*.30), tuple(m_bc-(m_ad-m_bc)*.5), tuple(m_bc-(m_ad-m_bc)*.5+wd*12), tuple(m_ad+(m_ad-m_bc)*.30+wd*12)])
add('yellow', pr(cs(main) ^ west, -16, 12.0), pr(cs(PW) ^ west, -16, 10.2))
add('terracotta', hip(ccw([tuple(q) for q in off(main, -.3).to_polygons()[0]]), 13.1, 2.6, 1.3), pr(off(PW, -.3), 10.5, 11.2), pr(off(PC, -.3), 10.9, 11.6))
for z in (3.3, 6.9): add('rock', pr(off(main, .16), z, z+.3), pr(off(PW, .16), z, z+.3), pr(off(PC, .16), z, z+.3))
for (a, b) in ((A, B), (C, D)):              # 2 - 2 - 3 windows, the middle bay is the porch / the arch
    windows(a, b, mid, (.17, .83), .7, h=1.9); windows(a, b, mid, (.17, .83), 4.3, h=1.7); windows(a, b, mid, (.17, .83), 7.5, h=2.3)
windows(A, B, mid, [.5], 7.4, w=1.7, h=2.7); windows(C, D, mid, [.5], 7.5, w=1.4, h=2.2, kind='rect')
windows(A, B, mid, (.17, .83), 10.5, w=.9, h=.9, kind='round', mull=False); windows(A, B, mid, [.5], 10.8, w=1.1, h=1.1, kind='round', mull=False)
for a, b, f in (((3.4,-5.0), (1.314,-8.431), .74), ((-3.886,-5.331), (-1.7,-1.9), .5)):   # the bays between the block and the minaret / the gate
    windows(a, b, mid, [f], .7, h=1.9); windows(a, b, mid, [f], 4.3, h=1.6); windows(a, b, mid, [f], 7.5, h=2.2)
windows((-12.2,-18.8), (-10.5,-16.0), mid, [.6], 7.4, h=2.2); windows((-12.2,-18.8), (-10.5,-16.0), mid, [.6], .7, h=1.8)
windows((-5.3,-19.1), (-7.2,-22.1), mid, 1, 7.4); windows((-5.3,-19.1), (-7.2,-22.1), mid, 1, 4.1, h=1.6); windows((-5.3,-19.1), (-7.2,-22.1), mid, 1, .6)
a, b, n = edge(A, B, mid); m0 = (a+b)/2; an = math.atan2(n[1], n[0])       # balcony porch
add('white', pr(rect(m0+n*.9, 2.0, 4.3, an), -2, 5.3), pr(rect(m0+n*1.0, 2.7, 5.0, an), 5.0, 5.4), ring(rect(m0+n*1.0, 2.7, 5.0, an), .4, 5.3, 6.1))
add('slate', onwall(profile(2.3, 4.1, 'arch'), m0, n, 0, 1.5, 2.02)); CUT.append(onwall(profile(2.3, 4.1, 'arch'), m0, n, 0, 1.98, 3.2))
kk = np.array([-n[1], n[0]])
for k_ in (-1.95, 1.95): add('white', cyl(m0+n*1.95+kk*k_, .4, -2, 5.1, n=12))
# triton gate between the minarets, neo-manueline window on the courtyard side
a, b, n = edge((8.4, 3.4), (3.4, -5.0), (3, 0)); m1 = (a+b)/2
def gate(m, n, w, h, kind='gothic', out=.7, fr=.6):
    add('white', onwall(off(profile(w, h, kind), fr), m, n, -.2, -.4, out)); add('slate', onwall(profile(w, h, kind), m, n, 0, -1.0, out-.55)); CUT.append(onwall(profile(w, h, kind), m, n, 0, out-.6, out+2))
gate(m1, n, 2.2, 4.2)
an = math.atan2(n[1], n[0])
add('white', pr(circ(m1+n*.2, 1.35, 16), 5.9, 9.6), M.cylinder(1.4, .3, 1.35, 16).translate((*(m1+n*.2), 4.5)), cyl(m1+n*.2, 1.5, 9.6, 9.9, n=16))
for s in (-.42, .42): add('slate', onwall(profile(.6, 2.1, 'gothic'), m1+np.array([-n[1], n[0]])*s*1.1, n, 6.9, 1.0, 1.55))
a, b, n = edge((3.9, 6.0), (-1.0, -2.4), (3, 0)); m2 = (a+b)/2
gate(m2, n, 1.9, 3.8); window(m2, n, 7.2, w=1.3, h=2.6, kind='gothic', f=.6, out=.4)
add('white', onwall(profile(1.7, 1.7, 'round'), m2, n, 4.5, -.4, .35)); add('slate', onwall(profile(.8, .8, 'round'), m2, n, 4.95, -.3, .4))
for f in (.14, .86): windows((3.9, 6.0), (-1.0, -2.4), (3, 0), [f], 7.5, h=2.2); windows((3.9, 6.0), (-1.0, -2.4), (3, 0), [f], 4.0, h=1.6); windows((3.9, 6.0), (-1.0, -2.4), (3, 0), [f], .7 if f > .5 else .1, w=1.1 if f > .5 else 1.3, h=1.7 if f > .5 else 2.4, kind='gothic' if f > .5 else 'arch', mull=f > .5)
_a, _b, _n = edge(C, D, mid); gate((_a+_b)/2, _n, 2.4, 4.7)
MD = (3.7, .6)
add('yellow', cyl(MD, 2.75, 11.4, 12.3), dome(MD, 2.75, 12.3, .95)); finial(MD, 14.8, h=1.2)
fa = math.atan2(11.6, 7.3)
for c in ((5.7, -5.9), (10.0, 2.3)):
    o = circ(c, 2.45, 8, fa+math.pi/8)
    add('purple', pr(o, -16, 14.3)); add('white', flare(o, 13.7, .36, .5)); add('purple', ring(off(o, .3), .6, 14.1, 14.9), merlons(ccw(off(o, .3).to_polygons()[0]), 14.85, .7, .75, .5, .5))
    add('yellow', cyl(c, 1.95, 14.2, 15.2, n=32), dome(c, 1.95, 15.15, 1.0, 32)); finial(c, 17.0, .28, 1.4)
    for z in (3.3, 6.9, 10.6): add('rock', pr(off(o, .16), z, z+.3))
    for d in (-32.5, 147.5):                 # one column of windows on the entrance side, a roof door behind
        t = math.radians(d); r = 2.45*math.cos(math.pi/8)
        for z, h in ((.8, 1.6), (4.3, 1.5), (7.7, 1.9), (11.4, 1.8)) if d < 0 else ((11.6, 1.7),): window((c[0]+r*math.cos(t), c[1]+r*math.sin(t)), (math.cos(t), math.sin(t)), z, w=.75, h=h, mull=False, out=.24)

# =============================== yellow link + south front ===============================
LK = [(12.4,18.1),(10.3,17.7),(4.9,15.1),(4.1,11.6),(5.9,10.4),(3.3,6.4),(3.9,6.0),(8.4,3.4),(10.0,6.3),(11.8,5.9),(14.1,13.4),(15.6,18.2)]
def block(col, poly, z0, z1, roof='terracotta', mer=True, h=.95, cor='white'):
    add(col, pr(poly, z0, z1)); add(cor, flare(poly, z1-.35, .3, .35))
    if roof: add(roof, pr(off(poly, -.35), z1-.4, z1+.15))
    q = ccw(off(poly, .28).to_polygons()[0])
    if mer: add(cor, merlons(q, z1, h))
    return q
block('yellow', LK, -16, 8.7)
add('terracotta', hip([(9, 16), (6.2, 13), (7, 9), (10.5, 8.5), (13, 15.5)], 8.8, 2, .9))
ic = (9, 11)
windows((11.8,5.9), (14.1,13.4), ic, (.3, .74), 5.5, h=2.0); windows((11.8,5.9), (14.1,13.4), ic, [.42], 2.0, w=.8, h=1.3, mull=False)
windows((11.8,5.9), (14.1,13.4), ic, (.62, .78, .94), .1, w=.9, h=1.6, mull=False, f=.14)      # open arcade
windows((4.9,15.1), (4.1,11.6), ic, [.5], 5.5, w=1.2, h=1.9); windows((4.9,15.1), (4.1,11.6), ic, [.5], 2.7, w=1.0, h=1.4)
SF = [(15.0,18.3),(13.8,13.4),(26.8,13.0),(38.1,14.2),(38.1,18.3)]
block('yellow', SF, -18, 8.7, mer=False); add('white', merlons([(19.9,12.9),(26.8,12.7),(38.1,13.9)][::1], 8.7, .95, closed=False))
UB = [(13.9,13.5),(19.6,13.25),(19.6,17.9),(14.6,17.9)]; block('yellow', UB, 8, 11.0); windows(UB[0], UB[1], (17,16), [.66], 9.0, w=1.1, h=1.3)   # attic room with one window
windows((13.8,13.4), (26.8,13.0), (20,16), [(x-13.8)/13 for x in (17.4, 21.3, 25.1)], 5.4, h=2.0)
windows((13.8,13.4), (26.8,13.0), (20,16), [(x-13.8)/13 for x in (15.0, 18.6)], 2.2, w=.9, h=.8, kind='rect', mull=False)
windows((13.8,13.4), (26.8,13.0), (20,16), [(x-13.8)/13 for x in (18.0, 19.5, 21.0, 22.5)], .1, w=.95, h=1.6, mull=False, f=.14)   # open arcade
windows((26.8,13.0), (38.1,14.2), (30,17), [(x-26.8)/11.3 for x in (28.8, 32.6, 36.0)], 5.4, h=2.0)
add('white', pr([(13.9,13.4),(13.7,12.5),(26.8,12.1),(26.8,13.1)], 3.6, 4.1), ring(off([(13.9,13.4),(13.7,12.5),(26.8,12.1),(26.8,13.1)], 0), .4, 4.0, 4.9))
add('white', pr([(13.9,13.4),(13.8,12.9),(26.8,12.5),(26.8,13.1)], 3.1, 3.7))
LW = [(26.7,13.4),(26.7,8.9),(29.2,8.6),(37.6,11.3),(40.1,12.7),(38.1,14.6)]          # lower front with two round bays
b1, b2 = (28.2, 9.3), (38.3, 12.2)
front = cs(LW)+cs(circ(b1, 2.35))+cs(circ(b2, 2.5))
add('yellow', pr(front, -18, 4.0)); add('white', M.batch_boolean([pr(front.offset(.12*i, JoinType.Round), 3.2+.12*i, 4.2) for i in (1, 2, 3)], OpType.Add), pr(front.offset(.36, JoinType.Round)-front.offset(-.14, JoinType.Round), 4.1, 5.1))
add('terracotta', pr(front, 3.9, 4.25)); add('white', pr(front.offset(.15, JoinType.Round), .1, .45))
LG = [s/8.823 for s in (1.84, 2.50, 3.16, 3.82, 4.98, 5.64, 6.30, 6.96)]     # two loggias, 4 + 4 arches each, split by a stone buttress
for z in (1.0, -3.0): windows((29.2,8.6), (37.6,11.3), (32,13), LG, z, w=.46, h=1.8, mull=False, f=.1)
_a, _b, _n = edge((29.2,8.6), (37.6,11.3), (32,13)); add('rock', pr(rect(_a+(_b-_a)*(4.40/8.823)+_n*.1, .9, .5, math.atan2(_n[1], _n[0])), -18, 3.9))
cwin(b1, 2.35, (-92,), .75, w=.8, h=1.7, mull=False)
cwin(b2, 2.5, range(-144, -35, 18), 1.0, w=.55, h=1.8, mull=False, f=.11); cwin(b2, 2.5, (-73,), -3, w=1.3, h=2.0)

# =============================== red monastery ===============================
RD = [(13.2,45.3),(37.9,45.1),(38.1,18.3),(12.4,18.2),(5.0,30.6),(12.6,35.8),(17.5,39.2)]
CT = [(20.3,37.0),(20.3,29.3),(27.9,29.3),(27.9,37.0)]
add('red', pr(cs(RD)-cs(CT), -18, 7.9)); add('white', flare(RD, 7.7, .3, .3) - pr(CT, 0, 20)); q = ccw(off(RD, .28).to_polygons()[0]); add('white', merlons(q, 8.0, 1.0))
add('terracotta', pr(off(RD, -.4)-off(CT, .3), 7.7, 8.2))
for r in ([(33,43.9),(33,19.5),(36.9,19.5),(36.9,43.9)], [(16.5,43.9),(16.5,40.6),(33,40.6),(33,43.9)], [(18.5,23.5),(18.5,19.5),(33,19.5),(33,23.5)]):
    if r[0][0] == 33: add('terracotta', gable((33,19.5),(33,43.9),(36.9,43.9),(36.9,19.5), 8.1, 9.3))
    else: add('terracotta', gable(r[1], r[2], r[3], r[0], 8.1, 9.2))
add('white', pr(CT, -.2, .3), pr(off(CT, .6)-cs(CT), 0, 8.5)); add('rock', pr(CT, -18, -.2)); add('dgreen', dome((24.1, 33.1), 1.0, .3, 1.2, 12))
for i in range(4):
    a, b = CT[i], CT[(i+1) % 4]; a_, b_, n = edge(a, b, (24.1, 33.1)); n = n     # arcade faces the court
    for f in (.17, .39, .61, .83):
        for z in (.4, 4.4): add('slate', onwall(profile(1.1, 2.8, 'arch'), a_+(b_-a_)*f, -n, z, -.35, .02))
for c in list(off(CT, .3).to_polygons()[0])+[(24.1,37.3),(24.1,29.0),(20,33.1),(28.2,33.1)]: add('white', cyl(c, .42, 8.3, 9.4, n=10), cyl(c, .42, 9.4, 11.0, .16, 10))
rc = (25, 30)
AX = [(13.2,45.45),(17.0,45.45),(17.0,41.5),(13.2,41.5)]     # stair block in front of the clock tower
P['white'][:] = [m-pr(off(AX, .9), 7.5, 9.6) if m.bounding_box()[4] > 45 and m.bounding_box()[2] > 7 else m for m in P['white']]
add('red', pr(AX, -18, 10.3)); add('white', flare(AX, 10.2, .15, .25)); windows(AX[0], AX[1], (15,43), 1, 7.4, w=1.0, h=.9, kind='rect', mull=False); windows(AX[0], AX[1], (15,43), 1, 3.6, w=1.0, h=.9, kind='rect', mull=False)
windows((37.9,45.1), (13.2,45.3), rc, (.17,.37,.57,.75), 4.4, w=1.3, h=2.1); windows((37.9,45.1), (13.2,45.3), rc, (.13,.38,.55,.72), .2, h=1.5, w=1.1, kind='rect')
windows((37.9,41), (38.1,18.3), rc, (.154,.42,.683,.925), 5.6, h=1.6); windows((37.9,41), (38.1,18.3), rc, (.2,.55,.88), 3.05, w=1.3, h=1.9)
RB = [(14.3,35.6),(18.7,28.7),(11.0,23.8),(6.5,30.7)]
add('red', pr(RB, 4, 10)); add('white', flare(RB, 9.8, .24, .25)); add('terracotta', gable(RB[0], RB[3], RB[2], RB[1], 10.1, 11.6))
windows(RB[2], RB[1], (12,30), [.5], 8.4, w=1.2, h=1.2, mull=False)
windows((12.4,18.2), (5.0,30.6), (20,30), (.4,.65,.88), 6.25, w=.9, h=1.2, mull=False); windows((12.4,18.2), (5.0,30.6), (20,30), (.1,.4,.68), 4.3, w=.9, h=1.45, mull=False)
def tower(poly, z0, z1, col='red', tr=.62):
    q = block(col, poly, z0, z1, roof='terracotta', h=.9); add('rock', quoins(poly, z0, z1-.3))
    for c in poly: turret(c, tr, z1-1.0, z1+1.3, col, 1.6)
T1, T2 = [(36.9,16.6),(36.9,11.4),(42.3,11.4),(42.3,16.6)], [(36.8,45.3),(36.8,40.6),(41.4,40.6),(41.4,45.3)]
tower(T1, -18, 11.2); tower(T2, -18, 10.0)
windows((42.3,11.4), (42.3,16.6), (39,14), 1, 6.6, w=1.3, h=2, kind='rect'); windows((42.3,11.4), (42.3,16.6), (39,14), 1, 1.8, w=1.2, h=1.8, kind='rect'); windows((42.3,11.4), (42.3,16.6), (39,14), 1, -2.4, w=1.1, h=1.6, kind='rect')
windows((41.4,45.3), (41.4,40.6), (39,43), 1, 5.6, w=1.3, h=2, kind='rect'); windows((41.4,45.3), (41.4,40.6), (39,43), 1, .9, w=1.2, h=1.8, kind='rect'); windows((41.4,45.3), (41.4,40.6), (39,43), 1, -2.6, w=1.1, h=1.6, kind='rect')
add('red', pr([(37.8,16.4),(40.3,16.4),(39.8,41),(37.8,41)], -18, 2.6)); add('white', pr([(37.8,16.4),(40.4,16.4),(39.9,41),(37.8,41)], 2.5, 2.95), ring([(37.8,16.4),(40.4,16.4),(39.9,41),(37.8,41)], .4, 2.9, 3.7))
MB = [(39.4,27.4),(43.0,27.4),(43.0,31.9),(39.4,31.9)]; add('red', pr(MB, -18, 2.8)); add('white', pr(off(MB, .1), 2.5, 2.95), ring(off(MB, .1), .4, 2.9, 3.7)-pr([(38,27.9),(40,27.9),(40,31.4),(38,31.4)], 2.95, 5))
for y in (21.8, 36.6): x = 40.3-.5*(y-16.4)/24.6; add('slate', onwall(profile(4.2, 5.6, 'arch'), np.array([x,y]), np.array([1,.02]), -4.7, -1, .05)); add('rock', onwall(off(profile(4.2, 5.6, 'arch'), .35), np.array([x,y]), np.array([1,.02]), -4.7, -.6, .2))
windows((43,27.4), (43,31.9), (40,30), 1, -.4, w=1.4, h=1.4, kind='round', mull=False)

# chapel, clock tower, west turret
c1, c2, c3, c4 = (-4.9,33.3), (-0.5,26.9), (12.6,35.8), (8.3,41.9)
add('red', pr([c1, c2, c3, c4], -18, 8.6)); u = np.array([.83, .556]); u /= np.linalg.norm(u)
add('red', gable(c1, c4, c3, c2, 8.6, 12.0) ^ pr(rect(np.array([-2.7,30.1])+u*.45, .9, 12, math.atan2(u[1], u[0])), 0, 20))
add('terracotta', gable(*[tuple(np.array(p)+u*k) for p, k in ((c1, .85), (c4, 0), (c3, 0), (c2, .85))], 8.7, 11.7))
for s in (0, 1):                             # stepped merlons up the gable
    e = np.array(c1 if s == 0 else c2); m = np.array([-2.7, 30.1])
    for f in (.04, .27, .5, .73, .94):
        p = e+(m-e)*f; z = 8.6+3.4*f; add('white', pr(rect(p+u*.35, .8, .85, math.atan2(u[1], u[0])), z-.5, z+1.1))
add('white', merlons([c4, tuple(np.array(c1)+u*1.5)], 8.5, .9, closed=False), flare([c1, c2, c3, c4], 8.3, .24, .3))
add('rock', quoins([c1, c2, c3, c4], -4, 8.05) ^ pr(rect(np.array([-2.7,30.1]), 3, 12, math.atan2(u[1], u[0])), -20, 20))
window(np.array([-2.7,30.1]), -u, 3.4, w=1.9, h=3.9, kind='gothic', f=.35)
windows(c1, c4, (4,34), (.22,.5), 4.2, w=.8, h=1.9, mull=False); windows(c1, c4, (4,34), [.86], 1.5, w=.5, h=3.4, kind='rect', mull=False)
CK, ca = (12.9, 40.4), math.atan2(3.4, 4.9)
def sq(h): return rect(CK, 2*h, 2*h, ca)
nrm = [np.array([math.cos(ca+k*math.pi/2), math.sin(ca+k*math.pi/2)]) for k in range(4)]
add('red', pr(sq(3.15), -18, 9.6), pr(sq(2.75), 9, 17.2), pr(sq(2.3), 17, 22.8))
add('rock', quoins(sq(3.15), -4, 9.15), quoins(sq(2.75), 9.8, 16.2), quoins(sq(2.3), 18.1, 22.2, .5))
add('white', flare(sq(3.15), 9.4, .24, .35), flare(sq(2.75), 16.8, .48, .4), merlons(ccw(off(sq(2.75), .45).to_polygons()[0]), 17.2, .85, .8, .6),
    flare(sq(2.3), 22.5, .24, .35), merlons(ccw(off(sq(2.3), .24).to_polygons()[0]), 22.8, .9, .75, .55))
for n in nrm:
    k = np.array([-n[1], n[0]]); f1, f2 = np.array(CK)+n*2.75, np.array(CK)+n*2.3
    for s in (-.55, .55): window(f1+k*s, n, 12.1, w=.7, h=2.6, kind='gothic', mull=False, f=.22)
    add('white', pr(rect(f1+n*.3, .9, 2.8, math.atan2(n[1], n[0])), 11.0, 11.8), M.hull_points(np.array([(*(f1+k*s+n*d), z) for s in (-1.4, 1.4) for d, z in ((-.1, 9.9), (-.1, 11.05), (.75, 11.05))])))
    add('white', onwall(rect((0, 0), 2.7, 2.7), f2, n, 20.3, -.5, .24))
    face = cs(circ((0, 0), 1.2, 24))-cs(circ((0, 0), .98, 24))+cs([(-.13, -.15), (.13, -.15), (.13, .85), (-.13, .85)])+cs([(-.1, .13), (-.1, -.13), (.6, -.13), (.6, .13)])
    add('slate', onwall(face, f2, n, 20.3, -.1, .34))
for q in sq(2.3): turret(q, .62, 20.6, 23.9, 'red', 1.9)
fl = lambda x0, x1, zt=28.4: pr([(CK[0]+x0, CK[1]-.22), (CK[0]+x1, CK[1]-.22), (CK[0]+x1, CK[1]+.22), (CK[0]+x0, CK[1]+.22)], 20, zt)
wedge = M.hull_points(np.array([(CK[0]+x, CK[1]+y, z) for y in (-.22, .22) for x, z in ((0, 25.2), (2.5, 27.0), (2.5, 28.4), (0, 28.4))]))
add('white', cyl(CK, .75, 22.7, 23.6, .3, 12), cyl(CK, .3, 23, 28.8, n=12)); add('dgreen', (wedge ^ fl(0, 1.0))); add('red', wedge ^ fl(1.0, 2.6)); add('yellow', M.cylinder(.56, .42, .42, 16, True).rotate((90, 0, 0)).translate((CK[0]+1.0, CK[1], 27.6)))
WT = (-6.3, 33.6); add('red', cyl(WT, 2.3, -18, 3.0)); add('white', M.batch_boolean([cyl(WT, 2.3+.12*i, 1.9+.12*i, 3.1) for i in (1, 2, 3)], OpType.Add), round_merlons(WT, 2.66, 3.1, 10, .95)); add('rock', cyl(WT, 2.0, 2.8, 3.2))
cwin(WT, 2.3, (40, 95, 174, 215), -.6, w=.5, h=1.9, kind='rect', mull=False, f=.2)

# =============================== courtyard of the arches ===============================
TR = [(5.0,30.6),(-0.5,26.9),(-5.5,23.5),(-0.3,15.2),(10.2,21.9)]
add('yellow', pr(TR, -16, 4.0)); add('rock', pr(off(TR, -.3), 3.8, 4.25)); add('white', pr(cs(TR)-off(TR, -.45), 3.95, 4.7) - pr([(5,16),(12,19),(11,24),(6,22)], 0, 9))
gate(np.array([-2.9,19.3]), np.array([-.85,-.53]), 1.3, 2.6, 'arch', .35, .35)
s0, s1 = np.array([-.2,12.6]), np.array([8.6,18.4]); su = (s1-s0)/np.linalg.norm(s1-s0); L = np.linalg.norm(s1-s0); sa = math.atan2(su[1], su[0]); N = 11
for i in range(N): add('rock', pr(rect(s0+su*(L*(i+.5)/N+ (L-L*(i+.5)/N)/2), L-L*i/N, 3.0, sa), -14, 4.2*(i+1)/N))
for s in (-1.7, 1.7):
    k = np.array([-su[1], su[0]])*s; add('white', M.hull_points(np.array([(*(p+k+np.array([-su[1], su[0]])*d), z) for d in (-.25, .25) for p, zs in ((s0, (-3, .8)), (s1, (-3, 5.0))) for z in zs])))
SP = (2.4, 26.6)                             # tiled spire over the chapel porch
o = circ(SP, 1.95, 8, math.pi/8)
add('white', pr(o, 4.0, 4.6), flare(o, 7.7, .24, .4)); add('slate', pr(circ(SP, 1.1, 8, math.pi/8), 4.2, 7.8))
for q in o: add('white', pr(circ((SP[0]+(q[0]-SP[0])*.86, SP[1]+(q[1]-SP[1])*.86), .32, 10), 4.2, 7.9))
def cr(z): return 2.0+(0.2-2.0)*(z-8.1)/9.0
for i in range(10):
    z = 8.1+i*.9; add('white' if i % 2 == 0 else 'slate', M.cylinder(.9, cr(z), cr(z+.9), 8).rotate((0, 0, 22.5)).translate((*SP, z)))
finial(SP, 17.0, .24, .9)
AR = [(-21.6,-15.2),(-18.2,-7.5),(-13.6,2.4),(-9.6,12.6),(-5.6,23.4)]
CY = AR+[(-.3,15.2),(5,15),(4.1,11.6),(3.5,6.2),(-1,-2.4),(-5.2,-3.2),(-12.4,-14.8),(-12.2,-18.8),(-17,-18)]
add('rock', pr(CY, -14, 0))
for i in range(len(AR)-1):
    a, b = np.array(AR[i]), np.array(AR[i+1]); L = np.linalg.norm(b-a); t = (b-a)/L; an = math.atan2(t[1], t[0]); n = np.array([-t[1], t[0]])
    add('yellow', pr(rect((a+b)/2, L+.4, .8, an), -14, 4.2)); add('white', pr(rect((a+b)/2, L+.6, 1.1, an), 4.1, 4.5), merlons([tuple(a-n*.25), tuple(b-n*.25)], 4.45, 1.0, .9, .7, closed=False)); add('yellow', pr(rect(a, 1.3, 1.3, an), -14, 4.9)); add('white', M.hull_points(np.array([(*q, 4.9) for q in rect(a, 1.6, 1.6, an)]+[(*a, 5.9)])))
    k = int((L-1.6)/2.1) if i else 0
    for j in range(k): CUT.append(onwall(profile(1.35, 2.5, 'arch'), a+t*(L/2+(j-(k-1)/2)*2.1), n, .9, -1.2, 1.2))

HU = (-20.4, -12.6); hr = rect(HU, 3.6, 3.6, math.atan2(7.7, 3.4)); add('yellow', pr(hr, -16, 5.2))
add('terracotta', M.hull_points(np.array([(*q, z) for q in off(hr, .3).to_polygons()[0] for z in (5.2, 5.4)]+[(*HU, 7.0)])), pr(off(hr, .15), 5.0, 5.25))
window(np.array(HU)+np.array([-.915,.404])*1.8, (-.915, .404), 2.4, w=1.0, h=1.3, kind='rect'); window(np.array(HU)+np.array([-.915,.404])*1.8, (-.915, .404), -.8, w=1.0, h=1.1, kind='rect')
# =============================== forecourt, ramp, gatehouse ===============================
FC = [(-9,-31.8),(-1.6,-26.6),(4.4,-18.2),(11.5,-9.8),(15.6,-9.4),(20.4,2.6),(19.6,8.4),(26.8,8.6),(26.8,13.2),(12,13.2),(8,3),(-3,-16),(-7,-22)]
add('rock', pr(FC, -16, 0))
add('rock', merlons([(-8.6,-32),(-1.4,-26.9),(4.7,-18.4),(11.3,-10.2)][::1], -.1, 1.3, 1.1, .8, .6, closed=False))
CUT.append(onwall(profile(4.2, 6.4, 'gothic'), np.array([1.4,-22.4]), np.array([.814,-.581]), -9, -1.1, 3))
RW = [(11.4,-10.0),(15.8,-9.6),(20.6,2.6),(19.8,8.6),(26.6,8.8)]
rw = LineString(RW).buffer(.45, cap_style=2, join_style=1); rw = CS([ccw(list(rw.exterior.coords))])
add('red', pr(rw, -4.2, .6)); add('rock', pr(rw.offset(.1, JoinType.Round), -12, -4.2)); add('white', pr(rw.offset(.12, JoinType.Round), .5, 1.0))
for p, n in (((17.6,-5.0), (.93,-.366)), ((19.0,-1.5), (.93,-.366))): window(np.array(p)+np.array(n)*.45, n, -2.6, w=1.3, h=1.3, kind='round', mull=False, out=.2)
RP = [(22.9,-16.6),(25.6,-5),(28.6,6),(28,9.5),(20,9),(20.4,2.6),(15.6,-9.4),(11.5,-9.8),(13,-13),(19,-15.4)]
add('rock', pr(RP, -20, -5.0)); add('white', merlons([(22.9,-16.6),(25.6,-5),(28.6,6)], -5.1, 1.0, closed=False), pr(LineString([(22.9,-16.6),(25.6,-5),(28.6,6)]).buffer(.35, cap_style=2).exterior.coords, -5.4, -4.95))
for (p, q, fr) in (((22.9,-16.6), (25.6,-5), (.3, .68)), ((25.6,-5), (28.6,6), (.22, .6))):
    p, q, n = edge(p, q, (18, -3))
    for f in fr: g_ = profile(3.0, 4.6, 'gothic'); CUT.append(onwall(g_, p+(q-p)*f, n, -11.4, -.9, 3)); add('slate', onwall(g_, p+(q-p)*f, n, -11.4, -1.6, -.88))
    for f in ((.49, .92) if fr[0] > .25 else (.41,)): c = p+(q-p)*f+n*.4; add('rock', cyl(c, .85, -20, -4.2, n=20)); add('yellow', cyl(c, .85, -4.2, -3.0, n=20)); add('white', cyl(c, .85, -3.3, -3.0, 1.15, 20), cyl(c, 1.15, -3.0, -2.6, n=20), round_merlons(c, 1.15, -2.6, 6, .7, .45), cyl(c, 1.0, -7.6, -7.2, n=20))
BS = (20.5, -37.5); LC = cs([(1.4,-33),(14.3,-42.1),(17,-40.5),(24,-34.5),(30.5,-25),(32,-20.5),(23,-18),(14,-22),(4,-22),(-1.6,-26.6)])+cs(circ(BS, 4.2))
add('rock', pr(LC, -21, -11.9)); ed_ = LineString([(14.6,-41.9),(17,-41.3)]); add('rock', M.batch_boolean([ring(circ(BS, 4.2), .6, -12, -11.2), round_merlons(BS, 4.2, -11.25, 15, 1.1, .6)], OpType.Add)-pr(LC.offset(-.7, JoinType.Round), -11.9, 0))
GH = (13.6, -15.2); ga = math.radians(-22); gd = np.array([math.cos(ga-math.pi/2), math.sin(ga-math.pi/2)]); gr = np.array([math.cos(ga), math.sin(ga)])
g0 = rect(GH, 5.4, 4.6, ga); block('yellow', g0, -16, 0.0, roof='rock'); add('rock', quoins(g0, -9, -.4))
window(np.array(GH)+gd*2.3, gd, -3.6, w=1.2, h=1.5, kind='rect')
for s in (-4.2, 4.2):
    c = np.array(GH)+gr*s+gd*.6; add('yellow', cyl(c, 1.7, -16, -2.0)); add('white', M.batch_boolean([cyl(c, 1.7+.12*i, -3+.12*i, -1.9) for i in (1, 2, 3)], OpType.Add), round_merlons(c, 2.06, -1.9, 8, .9)); add('rock', cyl(c, 1.4, -2.2, -1.85))
G1 = np.array(GH)+gd*4.6; g1 = rect(G1, 10.6, 3.0, ga)
add('white', pr(g1, -18, -6.2), merlons(g1, -6.25, .9, 1.0, .8)); add('rock', pr(off(g1, -.5), -7, -6.1))
CUT.append(onwall(profile(3.2, 4.6, 'arch'), G1, gd, -11.6, .2, 4)); add('slate', onwall(profile(3.2, 4.6, 'arch'), G1, gd, -11.6, -.3, .22))
for i in range(7):                           # diamond-stud masonry
    for j in range(5):
        x = -4.2+1.4*i+(.7 if j % 2 else 0); z = -11+.95*j
        if abs(x) < 2.3 and z < -6.7 or abs(x) > 4.6: continue
        p = G1+gd*1.5+gr*x; k = .42; add('white', M.hull_points(np.array([(*(p+gr*dx-gd*.1), z+dz) for dx, dz in ((-k, 0), (k, 0), (0, k), (0, -k))]+[(*(p+gd*.38), z)])))
for s in (-5.3, 5.3): c = G1+gr*s+gd*1.5; add('rock', M.cylinder(1.3, .1, 1.05, 16).translate((*c, -9.3)), cyl(c, 1.05, -8, -5.0, n=16), dome(c, 1.1, -5.0, 1.2, 16))
TA = [(23.3,-16.4),(22.6,-18.8),(33.0,-21.9),(33.7,-19.4)]     # triumphal arch on the ramp
add('yellow', pr(TA, -19, -4.2)); add('white', flare(TA, -4.5, .3, .35), merlons(ccw(off(TA, .28).to_polygons()[0]), -4.2, .95)); add('rock', pr(off(TA, -.4), -4.6, -4.05))
tn = np.array([-.285, -.958]); tm = np.array([28.15, -19.1]); tw = profile(4.6, 5.6, 'arch')
tw = profile(4.6, 7.4, 'arch'); add('white', onwall(off(tw, .55)-cs(tw), tm, tn, -14, -1.5, 1.5)); CUT.append(onwall(tw, tm, tn, -14, -4, 4))

# =============================== kitchen wing and terrace (south) ===============================
KT = [(-9.3,-31.8),(-1.7,-37.1),(1.4,-33.0),(14.3,-42.1),(1.1,-58.8),(-2.2,-56.2),(-10.8,-49.1),(-18.2,-41.3)]
add('yellow', pr(KT, -20, -3.2)); add('white', flare(KT, -3.6, .3, .4), ring(off(KT, .28), .5, -3.3, -2.6), merlons(ccw(off(KT, .28).to_polygons()[0]), -2.65, 1.0)); add('terracotta', pr(off(KT, -.4), -3.5, -3.0))
kc = (2, -45)
for a, b, fr, z in (((14.3,-42.1), (1.1,-58.8), (.14,.38,.63,.87), -12.2), ((1.4,-33.0), (14.3,-42.1), (.24,.50,.76), -11.7)):
    p, q, n = edge(a, b, kc)
    for f in fr:
        big = f == .50; windows(a, b, kc, [f], -7.6, w=2.0 if big else 1.3, h=2.0, kind='rect')
        if not big: windows(a, b, kc, [f], z, w=1.2, h=2.0)
        add('white', pr(rect(p+(q-p)*f+n*.2, .8, 2.9 if big else 2.0, math.atan2(n[1], n[0])), -5.35, -5.0))
add('white', pr(off(KT, .16), -9.2, -8.9)); _a, _b, _n = edge((1.4,-33), (14.3,-42.1), kc); gate(_a+(_b-_a)*.55, _n, 2.2, 3.6, 'arch', .35, .4) if 0 else None
_m = _a+(_b-_a)*.50; add('white', onwall(off(profile(2.2, 3.6, 'arch'), .35), _m, _n, -12.1, -.5, .25)); add('slate', onwall(profile(2.2, 3.6, 'arch'), _m, _n, -11.9, -.8, .3))
for c in ((5.2,-40.0), (8.6,-43.2), (4.2,-45.6)): add('white', cyl(c, .32, -3.2, -.7, n=12), cyl(c, .3, -2.0, -.8, 1.5, 6), cyl(c, 1.5, -.8, .1, .2, 6))
K1 = [(-18.2,-41.3),(-10.8,-49.1),(-1.7,-37.1),(-9.3,-31.8)]; K2 = [(-10.8,-49.1),(-6.7,-52.6),(-2.3,-52.4),(0.6,-48.8),(-6.5,-43.3)]
block('yellow', K1, -20, 1.2); block('yellow', K2, -20, .4)
add('terracotta', hip(ccw([tuple(q) for q in off(K1, -.8).to_polygons()[0]]), 1.3, 3.6, 1.5), hip(ccw([tuple(q) for q in off(K2, -.8).to_polygons()[0]]), .5, 2.2, 1.0))
windows((-1.7,-37.1), (-6.5,-43.3), (-10,-40), (.2, .75), -2.9, w=1.3, h=2.1)
windows((-9.3,-31.8), (-18.2,-41.3), (-8,-41), [.78], -2.0, h=2.0); windows((-18.2,-41.3), (-10.8,-49.1), (-8,-41), [.85], -2.0, h=2); windows((-18.2,-41.3), (-10.8,-49.1), (-8,-41), (.53,.85), -7.5, h=2)
def drum(c, r, z0, z1, k=14):
    add('yellow', cyl(c, r, z0, z1)); add('white', M.batch_boolean([cyl(c, r+.12*i, z1-.8+.12*i, z1+.3) for i in (1, 2, 3)], OpType.Add), round_merlons(c, r+.36, z1+.3, k, 1.0)); add('terracotta', cyl(c, r-.4, z1, z1+.4))
R1, R2 = (-4.9,-54.8), (-18.6,-43.9)
drum(R1, 3.5, -20, 2.0); drum(R2, 2.75, -20, 2.0, 12)
cwin(R1, 3.5, [-139], -3.4, w=1.2, h=1.9, kind='rect'); add('white', pr(rect((R1[0]-.755*3.6, R1[1]-.656*3.6), 1.0, 1.9, math.radians(-139)), -1.2, -.85)); cwin(R1, 3.5, [-139], -8, w=1.1, h=2.0)
cwin(R2, 2.75, (193, 228, 264, 305), -3.0, w=.6, h=1.2, kind='rect', mull=False, f=.18); cwin(R2, 2.75, (193, 228, 264, 305), -.7, w=.5, h=.5, kind='round', mull=False, f=.16)
add('yellow', cyl(R2, 1.35, 2, 5.6, 1.05, 20)); add('white', cyl(R2, 1.05, 5.5, 5.9, 1.45, 20), cyl(R2, 1.45, 5.9, 6.3, n=20)); add('yellow', cyl(R2, .75, 6.2, 8.4, n=16)); add('white', cyl(R2, .7, 8.3, 8.7, 1.05, 16), dome(R2, 1.05, 8.7, .9, 16), cyl(R2, .28, 9.4, 10.6, .16, 10))
for f in (.25, .45, .65): c = np.array(K1[2])*(1-f)+np.array(K1[1])*f+np.array([-2.0, 1.6]); add('yellow', cyl(c, .7, 1, 4.0, n=16)); add('white', cyl(c, .7, 3.9, 4.2, .95, 16), cyl(c, .95, 4.2, 4.5, n=16))
for c in ((14.3,-42.1),):       # corner bartizans with golden caps
    add('white', cyl(c, .15, -8.0, -6.6, 1.2, 20)); add('yellow', cyl(c, 1.2, -6.6, -.9, n=20)); cwin(c, 1.2, (-85, 10), -3.4, w=.45, h=1.3, kind='rect', mull=False, f=.16); add('white', cyl(c, 1.2, -1.2, -.9, 1.45, 20), cyl(c, 1.45, -.9, -.5, n=20)); add('yellow', dome(c, 1.3, -.55, 1.15, 20)); add('white', cyl(c, .25, .7, 1.7, .16, 10))
for c in ((8.8,15.4), (6.4,9.0), (12.2,10.5)): add('yellow', cyl(c, .55, 8.5, 11, n=14)); add('white', cyl(c, .55, 10.9, 11.2, .8, 14), cyl(c, .8, 11.2, 11.6, n=14))

# =============================== wall walk round the monastery ===============================
WE = [(27.2,8.2),(31,5.2),(42,7.2),(46.4,10),(46.6,24),(46.4,46.5),(43,49.4),(12,49.4),(6,47.2),(-9.5,38.5),(-9.8,31.5)]
WK = WE+[(-2,30),(10,30),(27,20)]
add('rock', pr(WK, -19, -4.6)); add('white', merlons(WE, -4.7, 1.3, 1.1, .8, .6, closed=False))
for c in ((46.4,10), (46.2,46.7), (46.6,28)): add('rock', cyl(c, 1.3, -19, -2.6, n=20), cyl(c, 1.45, -2.6, -2.2, n=20), dome(c, 1.3, -2.2, 1.0, 20))

# =============================== terrain ===============================
ca_, sa_ = math.cos(ANG), math.sin(ANG)
def to_uv(x, y): x, y = np.asarray(x)-CEN[0], np.asarray(y)-CEN[1]; return x*ca_+y*sa_, -x*sa_+y*ca_
def to_xy(u, v): return CEN[0]+u*ca_-v*sa_, CEN[1]+u*sa_+v*ca_
OUT = [(-HL+CH,-HS),(HL-CH,-HS),(HL,-HS+CH),(HL,HS-CH),(HL-CH,HS),(-HL+CH,HS),(-HL,HS-CH),(-HL,-HS+CH)]
OUTxy = [tuple(map(float, to_xy(*p))) for p in OUT]
built = unary_union([Polygon(p).buffer(.01) for p in (KT, FC, CY, WK, RD, TR, main, PW, LK, TA, K1, K2)]+[Point(GT).buffer(GR+1.4), Point(BS).buffer(4.3), Polygon(RP), Polygon(hr), Polygon([(1.4,-33),(14.3,-42.1),(17,-40.5),(24,-34.5),(30.5,-25),(32,-20.5),(23,-18),(14,-22),(4,-22),(-1.6,-26.6)]), Point(ST).buffer(2.9), Point(R1).buffer(3.6), Point(R2).buffer(2.9), Point(WT).buffer(2.6)]+[Polygon(g0), Polygon(g1)])
road = LineString([(26,-26),(28.2,-19.1),(31,-11.5),(38,-7),(47,-8.5),(60,-16)]).buffer(2.1)
step = .5; us = np.linspace(-HL-1, HL+1, int(2*(HL+1)/step)+1); vs = np.linspace(-HS-1, HS+1, int(2*(HS+1)/step)+1)
U, V = np.meshgrid(us, vs, indexing='ij'); X, Y = to_xy(U, V)
import shapely
pts = shapely.points(X.ravel(), Y.ravel()); dist = shapely.distance(pts, built).reshape(X.shape); rd = shapely.distance(pts, road).reshape(X.shape)
ctl = np.array([(14,-50,-14.5),(-3,-62,-15),(-16,-52,-14),(-24,-42,-12),(-24,-28,-10),(-26,-16,-8),(-20,0,-7),(-14,16,-7.5),(-13,30,-9),(-8,44,-9),(10,55,-9),(30,56,-9.5),(50,50,-11),(53,30,-11),(52,8,-11.5),(36,0,-11),(30,-6,-11.6),(14,-24,-12.6),(27,-36,-14),(20,-44,-15),(6,-26,-10),(8,-33,-12),(33,-25,-12.5),(26,-14,-11.6)])
w = 1/((X[..., None]-ctl[:, 0])**2+(Y[..., None]-ctl[:, 1])**2+4)**1.5; near = (w*ctl[:, 2]).sum(-1)/w.sum(-1)
def noise(s): g = gaussian_filter(rng.standard_normal(X.shape), s/step); return g/g.std()
H = near-.50*np.maximum(dist-1, 0)**1.05+1.1*noise(5)*np.clip(dist/4, 0, 1)+.35*noise(1.6)
Hr = near-.42*dist+.0; k = np.clip((rd)/1.5, 0, 1); H = H*k+Hr*(1-k); H = np.clip(H, -22, -5.5)
court_ = unary_union([Polygon([(1.4,-33),(14.3,-42.1),(17,-40.5),(24,-34.5),(30.5,-25),(32,-20.5),(23,-18),(14,-22),(4,-22),(-1.6,-26.6)]), Point(BS).buffer(4)]); H = np.where(shapely.distance(pts, court_).reshape(X.shape) < .3, np.minimum(H, -12.7), H)   # ground stays under the paving
def field(Z, z0):                             # closed height-field solid
    nu, nv = Z.shape; top = np.stack([X, Y, Z], -1).reshape(-1, 3); bot = top.copy(); bot[:, 2] = z0; n = nu*nv
    i = np.arange(n).reshape(nu, nv); a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    f = [np.c_[a, b, c], np.c_[a, c, d], np.c_[a, c, b]+n, np.c_[a, d, c]+n]
    lo = np.r_[i[:-1, 0], i[-1, :-1], i[:0:-1, -1], i[0, :0:-1]]; nx = np.roll(lo, -1); f += [np.c_[lo, lo+n, nx+n], np.c_[lo, nx+n, nx]]
    m = M(Mesh(np.vstack([top, bot]).astype(np.float32), np.vstack(f).astype(np.uint32)))
    assert not m.is_empty() and m.volume() > 0, m.status(); return m
base = pr(OUTxy, ZB, 60)
ground = field(H, ZB) ^ base
skin = ground-(field(H-.9, ZB-2))
def mask(F, lvl):                             # merged grid cells where F > lvl
    g = gaussian_filter(F, 1.2) > lvl; r = []
    for i in range(0, g.shape[0]-1):
        row = g[i, :-1]; e = np.flatnonzero(np.diff(np.r_[0, row.astype(int), 0]))
        for s, t in zip(e[::2], e[1::2]): r.append(shapely.Polygon([to_xy(us[i]-.01, vs[s]), to_xy(us[i+1]+.01, vs[s]), to_xy(us[i+1]+.01, vs[min(t, len(vs)-1)]), to_xy(us[i]-.01, vs[min(t, len(vs)-1)])]))
    q = unary_union(r).buffer(.6).buffer(-1.2).buffer(.6).simplify(.12); o = []
    for p in (q.geoms if hasattr(q, 'geoms') else [q]):
        if p.area > 6: o.append(ccw(list(p.exterior.coords))); o += [ccw(list(h.coords))[::-1] for h in p.interiors if Polygon(h).area > 4]
    return M.extrude(CS(o), 60).translate((0, 0, -40))
slope = np.hypot(*np.gradient(gaussian_filter(H, 1.5), step)); nz = noise(4.5)
green = np.where(rd < .3, -9, 1.0+.55*nz-1.1*np.maximum(slope-.55, 0))
gm = mask(green, .45); lg = mask(np.minimum(green, 1.0*noise(6)), .55)
SK = {'lgreen': skin ^ gm ^ lg, 'dgreen': (skin ^ gm)-lg}
def hz(x, y): u, v = to_uv(x, y); return float(H[int(np.clip(round((u-us[0])/step), 0, len(us)-1)), int(np.clip(round((v-vs[0])/step), 0, len(vs)-1))])
def boulder(x, y, r, up=.35):
    q = rng.standard_normal((16, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; q *= r*rng.uniform(.8, 1.1, (16, 1))*np.array([1, .85, 1.0]); q[:, 2] = np.maximum(q[:, 2], -r*.5)
    add('rock', M.hull_points(q+np.array([x, y, hz(x, y)+r*up])))
BO = [(37,-1,2.4),(33,-1,2.0),(31,2.5,1.8),(38,52.5,3.4),(43,51.5,3.0),(34,53,2.6),(49.5,44,2.8),(50,37,2.2),(24,52.5,2.4),(16,52,2.8),(-11,44,2.4),(-14,26,2.4),(-24,-5,2.4),(47,3,2.4),(-27,-34,2.4),(24,-41,2.2)]
for b in BO: boulder(*b)
# trees: conifers are stacked cones, broadleaf trees are drops with 45-degree undersides
def low(x, y, r): return min(hz(x+k*r*math.cos(a), y+k*r*math.sin(a)) for k in (0, .5, 1) for a in np.arange(12)*math.pi/6)-.25   # lowest ground under the tree
def conifer(x, y, h):
    r = h*.27; z = low(x, y, r); o = []
    for i in range(4): f = i/4; o.append(M.cylinder(h*(.5 if i else .56), r*(1-f*.72), .16, 9).rotate((0, 0, i*20)).translate((x, y, z+h*f*.66)))
    add('dgreen', M.batch_boolean(o, OpType.Add))
def leafy(x, y, h):
    r = min(h, 8)*.38; z = low(x, y, r*.6); q = rng.standard_normal((70, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; q *= r*rng.uniform(.93, 1.05, (70, 1)); q[:, 2] *= 1.05; q = q[q[:, 2] > -r*.7]
    a = np.arange(10)*math.pi/5; q = np.vstack([q+[0, 0, r*1.25], np.c_[r*.55*np.cos(a), r*.55*np.sin(a), 0*a]])
    add('lgreen', M.hull_points(q+np.array([x, y, z])))
base_in = Polygon(OUTxy).buffer(-3.0); T = []; bo = unary_union([Point(b[0], b[1]).buffer(b[2]*.9) for b in BO])
for _ in range(9000):
    u, v = rng.uniform(-HL, HL), rng.uniform(-HS, HS); x, y = map(float, to_xy(u, v)); p = Point(x, y)
    if len(T) > 175 or not base_in.contains(p) or road.distance(p) < 1.9 or bo.contains(p): continue
    d = built.distance(p); h = float(rng.uniform(5.5, 9.5)); con = rng.random() < .6; rr = h*(.27 if con else .38)
    if d < rr+.5 or any((x-a)**2+(y-b)**2 < ((rr+r)*.86)**2 for a, b, r in T): continue
    if v < -14 and u > -52: h = min(h, max(5, -4.0-hz(x, y)))          # keep the show side open
    T.append((x, y, rr)); (conifer if con else leafy)(x, y, h)

# =============================== colour separation ===============================
def finish():
    t = time.time(); deep = field(H-1.4, ZB-3); cut = M.batch_boolean(CUT, OpType.Add); zscale = lambda m: m
    U_ = {c: M.batch_boolean(P[c], OpType.Add) for c in PRIORITY}
    for c in ('yellow', 'purple', 'red', 'white', 'terracotta', 'rock'):
        if c != 'rock': U_[c] = (U_[c]-cut)-deep
        else:
            st = U_[c]-cut; U_[c] = st+(ground-SK['lgreen']-SK['dgreen'])
            for g in SK: U_[g] = U_[g]+(SK[g]-st)
    out, taken = {}, None
    for c in PRIORITY:
        m = U_[c] ^ base
        if taken is not None: m = m-taken
        taken = m if taken is None else taken+m
        out[c] = m
    # to print space: long axis on X, millimetres, resting on z = 0
    R = np.array([[ca_, sa_, 0, -(CEN[0]*ca_+CEN[1]*sa_)], [-sa_, ca_, 0, -(-CEN[0]*sa_+CEN[1]*ca_)], [0, 0, 1, -ZB]])*SCALE
    return {c: m.transform(R) for c, m in out.items()}, taken.transform(R), len(T)
def mesh(m, least=.02):                      # join the components, leaving out slivers under 0.02 mm3
    v, f, n = [], [], 0
    for q in m.decompose():
        if q.volume() < least: continue
        e = q.to_mesh(); a = np.asarray(e.vert_properties)[:, :3]; v.append(a.copy()); f.append(np.asarray(e.tri_verts).astype(np.int64)+n); n += len(a)
    return np.vstack(v), np.vstack(f)
if __name__ == '__main__':
    t = time.time(); parts, whole, nt = finish()
    d = {}
    for c, m in parts.items():
        d[c] = mesh(m); print(f'{c:11s} tris {len(d[c][1]):7d}  cm3 {m.volume()/1000:7.1f}')
    b = whole.bounding_box(); print('size mm', [round(b[i+3]-b[i], 1) for i in range(3)], 'trees', nt, 'pieces', len(whole.decompose()))
    d['_whole'] = mesh(whole)
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    pickle.dump((d, COLORS), open(os.path.join(HERE, 'out', 'parts.pkl'), 'wb')); print('s', round(time.time()-t, 1))
    for p in whole.decompose():
        if p.volume() < 1e5: print('LOOSE', round(p.volume(), 2), [round(v/SCALE, 1) for v in p.bounding_box()])
