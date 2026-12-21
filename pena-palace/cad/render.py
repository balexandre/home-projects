import pickle,sys,os,numpy as np,pyvista as pv
H=os.path.dirname(os.path.abspath(__file__));d,C=pickle.load(open(H+'/out/parts.pkl','rb'))
V={'sse':((60,-520,150),(0,0,62),24),'ne':((560,-330,330),(10,0,55),26),'nw':((250,560,260),(0,0,55),26),'sw':((-560,-260,240),(-10,0,55),26),'top':((0,-1,900),(0,0,0),22),
 'court':((-60,330,190),(20,0,75),20),'gate':((60,-330,150),(20,0,60),20),'clock':((300,250,220),(95,10,80),18)}
import math
def az(e,n,z=0,k=2.5,a=math.radians(76),c=(10.0,-6.0)):
    x,y=e-c[0],n-c[1];return ((x*math.cos(a)+y*math.sin(a))*k,(-x*math.sin(a)+y*math.cos(a))*k,(z+25)*k)
V['photo']=(az(10+.47*400,-8-.883*400,6),az(8,-6,3),12.5)
V['front']=(az(70,-55,22),az(2,-8,4),24);V['yard']=(az(-45,22,24),az(3,12,5),30);V['tower']=(az(-2,85,28),az(14,38,8),34);V['south']=(az(40,-95,16),az(0,-40,2),30)
V['court2']=(az(95,-75,55),az(12,-12,-2),30);V['west']=(az(-85,35,48),az(-4,2,2),32);V['hero']=(az(120,-95,60),az(6,-6,-2),30)
V['north']=(az(75,125,45),az(22,34,1),24);V['east']=(az(140,32,12),az(38,30,0),22);V['kitchen']=(az(70,15,25),az(3,-40,-7),20);V['link']=(az(40,-60,14),az(20,12,4),24);V['chapel']=(az(-50,95,30),az(0,34,2),24);V['spire']=(az(-45,-5,30),az(6,24,5),20)
def shot(n,out,size=(1500,1000)):
    p=pv.Plotter(off_screen=True,window_size=size);p.set_background('#dfe6ec')
    for c,h in C.items():
        v,f=d[c];p.add_mesh(pv.PolyData(v,np.c_[np.full(len(f),3),f].ravel()),color=h,ambient=.25,diffuse=.8,specular=.05)
    q=V[n];p.camera.position=q[0];p.camera.focal_point=q[1];p.camera.up=(0,1,0) if n=='top' else (0,0,1);p.camera.view_angle=q[2]
    p.enable_ssao(radius=8,bias=.4) if '--ao' in sys.argv else None;p.enable_anti_aliasing('ssaa');p.screenshot(out)
for n in [a for a in sys.argv[1:] if a[0]!='-'] or V: shot(n,f'{H}/out/{n}.png')
