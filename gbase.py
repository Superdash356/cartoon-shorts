# original molar, built as distance fields so every cut shows real thickness
import numpy as np,sys
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def ell(X,Y,Z,c,r,p=2.6):
    q=(np.abs((X-c[0])/r[0])**p+np.abs((Y-c[1])/r[1])**p+np.abs((Z-c[2])/r[2])**p)**(1/p); return (q-1)*min(r)
def tubef(X,Y,Z,P,Rr):
    d=np.full(X.shape,9.,np.float32)
    for a,b,ra,rb in zip(P,P[1:],Rr,Rr[1:]):
        a=np.array(a,float);b=np.array(b,float);u=b-a; t=np.clip(((X-a[0])*u[0]+(Y-a[1])*u[1]+(Z-a[2])*u[2])/(u@u),0,1); d=np.minimum(d,np.sqrt((X-a[0]-t*u[0])**2+(Y-a[1]-t*u[1])**2+(Z-a[2]-t*u[2])**2)-(ra+(rb-ra)*t))
    return d
def crv(P,n=16):
    P=np.array(P,float); t=np.linspace(0,len(P)-1,n); return [tuple(np.interp(t,range(len(P)),gaussian_filter(np.interp(np.linspace(0,len(P)-1,200),range(len(P)),P[:,i]),12,mode='nearest')[np.linspace(0,199,len(P)).astype(int)]) [k] for i in range(P.shape[1])) for k in range(n)]
ROOT={-1:[(-.50,0,.55),(-.60,0,-.2),(-.74,0,-1.0),(-.72,0,-1.8),(-.56,0,-2.45)],1:[(.50,0,.55),(.62,0,-.2),(.80,0,-1.0),(.84,0,-1.8),(.74,0,-2.55)]}
def outer(X,Y,Z):
    c=ell(X,Y,Z,(0,0,1.0),(1.17,1.05,.86),2.7)
    top=np.zeros_like(X)
    for x,y,h in((-.58,-.50,.30),(.56,-.52,.26),(-.56,.50,.24),(.60,.48,.28)): top+=h*np.exp(-((X-x)**2+(Y-y)**2)/.115)
    top-=.10*np.exp(-(X/.10)**2)*np.exp(-(Y/.8)**2)+.13*np.exp(-((Y+.02*np.sin(X*6))/.11)**2)*np.exp(-(X/.8)**2)+.10*np.exp(-(X**2+Y**2)/.12)
    c=smax(c,(Z-1.56-top)*.8,.10); r=9
    for s in(-1,1): P=crv(ROOT[s]); r=np.minimum(r,tubef(X,Y/1.25,Z,P,np.interp(np.linspace(0,1,16),[0,.3,.7,1],[.56,.47,.33,.13])))
    trunk=ell(X,Y,Z,(0,0,.15),(.98,.84,.62),2.4); return smin(smin(c,trunk,.25),r,.22)
def cavity(X,Y,Z):
    c=ell(X,Y,Z,(0,0,.52),(.60,.42,.27),2.6)
    for s in(-1,1): c=smin(c,ell(X,Y,Z,(s*.45,0,.72),(.13,.14,.17),2),.12); c=smin(c,tubef(X,Y,Z,crv(ROOT[s]),np.interp(np.linspace(0,1,16),[0,.2,.7,1],[.22,.185,.115,.040])),.12)
    return c
def dentin(o,Z): return o+.30*sm(.02,.75,Z)-.02*(1-sm(-.05,.05,Z))
def tunnel(X,Y,Z):
    P=[(.12,0,1.75),(.20,-.02,1.45),(.06,0,1.2),(.16,.02,.95),(.08,0,.6)]; w=.035*np.sin(X*23+Z*9)*np.sin(Z*17+Y*13)+.02*np.sin(Z*41+X*11); return tubef(X,Y,Z,P,[.20,.15,.15,.12,.12])+w
def access(X,Y,Z): return smax(ell(X,Y,Z,(0,0,1.3),(.50+.04*0,.38,1.0),5),-(Z-.56),.03)
PER=2.52
def gumtop(X,Y):
    x=(X+PER/2)%PER-PER/2; return .34+.24*(np.abs(x)/(PER/2))**3-.05*np.cos(X*1.3)-.42*(np.abs(Y)/1.55)**4
def grid(b,h): a=[np.arange(b[i][0],b[i][1]+h,h,dtype=np.float32) for i in range(3)]; return np.meshgrid(*a,indexing='ij')
def march(f,G,h,attrs={}):
    v,F,_,_=marching_cubes(f,0); o=np.array([G[i][0,0,0] for i in range(3)]); from scipy.ndimage import map_coordinates as mc
    A={k:mc(a,v.T,order=1).astype(np.float32) for k,a in attrs.items()}; return dict(v=(v*h+o).astype(np.float32),f=F[:,::-1].astype(np.int32),**A)
if __name__=='__main__':
    h=.028; G=grid(((-1.45,1.45),(-1.35,1.35),(-2.85,2.05)),h); X,Y,Z=G; o=outer(X,Y,Z); c=cavity(X,Y,Z); de=dentin(o,Z); tu=tunnel(X,Y,Z); ac=access(X,Y,Z); solid=np.maximum(o,-c); at=dict(de=de,dc=c,dt=tu,do=o)
    sv=lambda n,d:(np.savez(f'geo/{n}.npz',**d),print(n,len(d['v'])))
    sv('front',march(np.maximum(solid,Y),G,h,at)); sv('whole',march(o,G,h,at)); sv('back',march(np.maximum(solid,-Y),G,h,at))
    for i,z in enumerate(np.linspace(1.6,.55,10)): sv(f'tun{i}',march(np.maximum(np.maximum(solid,-Y),-np.maximum(tu,z-Z)),G,h,at))
    full=np.minimum(tu,ac)
    for i,z in enumerate(np.linspace(1.68,.52,14)): sv(f'acc{i}',march(np.maximum(np.maximum(solid,-Y),-np.maximum(tu if 0 else np.minimum(np.maximum(ac,z-Z),tu),-9)),G,h,at))
    sv('open',march(np.maximum(np.maximum(solid,-Y),-ac),G,h,at)); sv('openfront',march(np.maximum(np.maximum(solid,Y),-ac),G,h,at))
    sv('pulp',march(c+.035,G,h,dict(dc=c)))
    for i,z in enumerate(np.linspace(-2.4,1.5,16)): sv(f'fl{i}',march(np.maximum(np.minimum(c,np.maximum(ac,-(Z-.4)))+.012,np.maximum(Z-z+.02*np.sin(X*9),-Y-.015)),G,h))
    for s in(-1,1): sv(f'gp{s}',march(np.maximum(np.maximum(tubef(X,Y,Z,crv(ROOT[s]),np.interp(np.linspace(0,1,16),[0,.2,.7,1],[.22,.185,.115,.040]))+.012,Z-.36),-Y-.05),G,h))
    sv('core',march(np.maximum(np.maximum(np.minimum(c,ac)+.012,-(Z-.36)),np.maximum(Z-1.42,-Y-.03)),G,h))
    sv('crown',march(np.maximum(o-.055,-(Z-.36)-0*X),G,h,dict(do=o)))
    h=.045; G=grid(((-5.3,5.3),(-1.75,1.75),(-4.6,1.1)),h); X,Y,Z=G; gt=gumtop(X,Y); xx=(X+PER/2)%PER-PER/2; ot=np.where(np.abs(X)<PER*2.5,outer(xx,Y,Z),9); b=np.maximum(Z-gt,np.abs(Y)-1.62); b=smax(b,-(ot-.02),.05); at=dict(dg=gt-Z,do=ot)
    sv('gumb',march(np.maximum(b,-Y),G,h,at)); sv('gumf',march(np.maximum(b,Y),G,h,at))
