import numpy as np; from gbase import smin,smax,sm,ell,tubef,grid,march
sv=lambda n,d:(np.savez(f'geo/{n}.npz',**d),print(n,len(d['v']),d['v'].min(0).round(2),d['v'].max(0).round(2)))
def blobs(X,Y,Z,B): d=np.full(X.shape,9.,np.float32); [np.minimum(d,np.sqrt(((X-x)/a)**2+((Y-y)/b)**2+((Z-z)/c)**2)-1+.16*np.sin(X*11+x*9)*np.sin(Z*9+Y*7),out=d) for x,y,z,a,b,c in B]; return d
if __name__=='__main__':
    h=.022; G=grid(((-1.2,1.45),(-.72,.72),(0,2.0)),h); X,Y,Z=G
    b=ell(X,Y,Z,(-.05,0,1.12),(.90,.52,.47),2.35); b=smin(b,ell(X,Y,Z,(.55,0,1.14),(.42,.42,.44),2.2),.18); b=smin(b,ell(X,Y,Z,(-.70,0,1.20),(.36,.42,.36),2.2),.14); b=smin(b,tubef(X,Y,Z,[(.55,0,1.20),(.85,0,1.42),(1.05,0,1.66)],[.36,.27,.215]),.20)
    lg=np.full(X.shape,9.,np.float32)
    for x in(.56,-.66):
        for y in(-.27,.27): lg=np.minimum(lg,tubef(X,Y,Z,[(x,y,1.0),(x+.01,y,.60),(x-.01,y,.30),(x,y,.02)],[.22,.150,.118,.138]))
    sp=blobs(X,Y,Z,[(-.62,-.45,1.28,.36,.4,.30),(.28,-.50,1.05,.24,.3,.26),(.95,0,1.6,.36,.6,.38),(-.25,.0,1.62,.30,.42,.16),(-.55,.5,1.1,.4,.3,.3),(.4,.5,1.3,.3,.3,.25),(-.66,-.3,.52,.2,.2,.13),(.56,.3,.45,.2,.2,.12)])
    sv('body',march(smax(smin(b,lg,.13),-Z,.02),G,h,dict(sp=sp))); sv('bodyn',march(b,G,h,dict(sp=sp)))
    # lining of the rumen window and the brew inside
    w=ell(X,Y,Z,(-.05,0,1.12),(.74,.44,.39),2.3); sv('lin',march(np.maximum(np.maximum(w,-(w+.035)),-(Y+.06)),G,h))
    for i in range(12): p=i/12*2*np.pi; sv(f'brew{i}',march(np.maximum(w+.035,Z-(1.20+.030*np.sin(X*8+p)+.016*np.sin(X*15-2*p)+.012*np.sin(Y*9+p))),G,h))
    h=.0125; G=grid(((-.36,.36),(-.60,.36),(-.42,.42)),h); X,Y,Z=G
    k=ell(X,Y,Z,(0,.02,.04),(.255,.27,.29),2.2); k=smin(k,ell(X,Y,Z,(0,-.18,-.05),(.18,.2,.16),2),.12); mz=ell(X,Y,Z,(0,-.34,-.115),(.245,.185,.150),2.35); mz=smin(mz,ell(X,Y,Z,(0,-.33,-.03),(.20,.16,.10),2),.06); k=smin(k,mz,.045)
    for s in(-1,1): k=smax(k,-ell(X,Y,Z,(s*.095,-.505,-.055),(.034,.045,.024),2),.018)
    k=smax(k,-ell(X,Y,Z,(0,-.36,-.262),(.19,.17,.05),2),.02)
    bl=np.maximum(np.abs(X)-.055-.05*np.clip(Z+.02,0,1)*2*(Z>0)-.012*np.sin(Z*28),-9); no=np.minimum(ell(X,Y,Z,(-.095,-.505,-.055),(.036,.05,.027),2),ell(X,Y,Z,(.095,-.505,-.055),(.036,.05,.027),2)); mo=ell(X,Y,Z,(0,-.36,-.262),(.195,.175,.055),2)
    sv('head',march(k,G,h,dict(mz=mz,bl=bl,no=no,mo=mo)))
    j=ell(X,Y,Z,(0,-.29,-.285),(.185,.200,.080),2.4); j=smin(j,ell(X,Y,Z,(0,-.10,-.20),(.13,.12,.09),2),.05); j=smax(j,-ell(X,Y,Z,(0,-.31,-.215),(.148,.155,.045),2.4),.02); sv('jaw',march(j,G,h,dict(mz=ell(X,Y,Z,(0,-.33,-.29),(.24,.20,.14),2),mo=ell(X,Y,Z,(0,-.31,-.215),(.152,.160,.050),2.4))))
    # ---------------- an invented mid-engined hypercar
    h=.021; G=grid(((-2.55,2.55),(-1.14,1.14),(.08,1.42)),h); X,Y,Z=G; ay=np.abs(Y)
    hw=.93-.13*np.exp(-((X+.05)/.62)**2)-.16*sm(1.5,2.4,X)-.05*sm(-1.7,-2.4,X); top=np.interp(X,[-2.4,-1.9,-1.2,-.3,.7,1.3,1.9,2.4],[.80,.86,.88,.80,.76,.74,.63,.44]).astype(np.float32); bot=.15+.07*sm(1.8,2.4,X)+.16*sm(-1.7,-2.4,X)
    c=smax(ay-hw,smax((Z-top)*.95,bot-Z,.05),.13); c=smax(c,smax(X-2.34+.55*ay**2*.6,-2.36-X,.02),.12)
    for x,r in((1.42,.40),(-1.42,.47)): c=smin(c,ell(X,ay,Z,(x,.74,.50),(.68,.25,r+.045),2.2),.12)
    cab=ell(X,Y,Z,(-.25,0,.74),(1.30,.66,.475),2.25); cab=smax(cab,(X-.2)*.52+(Z-1.10)*.85+.02,.10); c=smin(c,cab,.07); spine=ell(X,Y,Z,(-1.25,0,.86),(1.05,.10,.20),2); c=smin(c,spine,.08)
    for x,r in((1.42,.408),(-1.42,.425)): c=smax(c,-smax(np.sqrt((X-x)**2+(Z-.385)**2)-r,.50-ay,.03),.025)
    c=smax(c,-ell(X,ay,Z,(-.66,1.0,.50),(.40,.22,.20),2.3),.04)
    c=smax(c,-ell(X,ay,Z,(2.30,.62,.33),(.20,.22,.085),2.4),.03)
    # bonnet vents and shoulder line
    c=smax(c,-ell(X,ay,Z,(1.18,.34,.80),(.20,.10,.05),2.2),.02)
    gl=np.maximum(np.maximum(-(Z-.835-.05*np.clip(-X,0,2)*.6),X*.0+(-.95-X)),-(np.abs(X+.27)-.032)*(ay>.30)-9*(ay<=.30)); gl=np.maximum(gl,cab-.035)
    sp=blobs(X,Y,Z,[(-1.75,-.8,.75,.48,.5,.33),(-.35,-.95,.45,.36,.35,.20),(.72,-.80,.68,.30,.45,.22),(1.75,-.45,.62,.36,.40,.3),(1.05,.35,.78,.34,.36,.3),(-2.1,.4,.8,.4,.42,.3),(-1.3,.9,.7,.4,.4,.3),(.9,.95,.6,.4,.4,.3),(-.6,.05,1.2,.42,.30,.12)])
    sv('car',march(c,G,h,dict(sp=sp,gl=gl)))
    # mesas
    h=.5; G=grid(((-9,9),(-6,6),(0,13)),h); X,Y,Z=G; n=.55*np.sin(X*1.7+Y*.9)+.4*np.sin(Y*2.3-X)+.3*np.sin(X*4+Y*3)
    r=ell(X,Y,Z*0,(0,0,0),(5.5,3.6,9),2.6)*1; st=.35*np.sign(np.sin(Z*2.1+.6*np.sin(X)))*0+.3*np.sin(Z*2.6); m=np.maximum(np.sqrt((X/1.35)**2+(Y)**2)-(3.7+n+st*.6)-3.2*np.clip(1-Z/4.2,0,1)**1.3,Z-10.8-.3*np.sin(X)); sv('mesa',march(np.maximum(m,-Z+.1),G,h))
