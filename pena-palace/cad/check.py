"""Printability: islands (material starting in mid-air), thin features, watertightness. Args: worker, workers."""
import pickle,sys,os,numpy as np
from manifold3d import Manifold as M, Mesh, CrossSection, JoinType
H=os.path.dirname(os.path.abspath(__file__));d,_=pickle.load(open(H+'/out/parts.pkl','rb'));k,n=int(sys.argv[1]),int(sys.argv[2])
load=lambda c:M(Mesh(d[c][0].astype(np.float32),d[c][1].astype(np.uint32)))
w=load('_whole');LH=.16;N=int(w.bounding_box()[5]/LH)
if k==0:
    for c in d: m=load(c);print('solid' if m.status().name=='NoError' and m.volume()>0 else 'BAD',c,end='; ')
    print()
a,b=N*k//n,N*(k+1)//n;prev=w.slice(max(0.01,(a-.5)*LH));out=[];worst=[]
for i in range(max(a,1),b):
    z=(i+.5)*LH;s=w.slice(z)
    un=s-prev.offset(.45,JoinType.Round)                      # beyond a normal overhang step
    for p in un.decompose():
        if p.area()>.15:
            isl=[q for q in s.decompose() if (q^p).area()>.01 and (q^prev).area()<.02]
            x=p.bounds();(out if isl else worst).append((round(z,1),round(p.area(),1),[round(v) for v in x]))
    prev=s
print(f'z {a*LH:.0f}-{b*LH:.0f}: islands',len(out),out[:12],'| overhang patches',len(worst),sorted(worst,key=lambda t:-t[1])[:6])
