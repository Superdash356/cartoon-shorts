#!/usr/bin/env python3
"""Original foley, synthesised from scratch (no samples). make_sfx.py OUTDIR [SEED]
A different SEED gives slightly different takes, so no two reels carry identical sounds."""
import sys, os, wave
import numpy as np
SR=48000
def T(d): return np.arange(int(SR*d))/SR
def bp(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR)
    return np.fft.irfft(X/(1+(lo/np.maximum(f,1))**6)**.5/(1+(f/hi)**6)**.5,len(x))
def modes(d,fs,dec,amp,rng,det=.004):
    t=T(d); y=np.zeros(len(t))
    for f,k,a in zip(fs,dec,amp):
        f*=1+rng.normal(0,det); y+=a*np.exp(-t*k)*(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.0017*t+rng.random()*6))
    n=int(.0008*SR); y[:n]*=np.linspace(0,1,n); return y
def put(b,x,t,g=1.):
    i=int(t*SR); n=min(len(x),len(b)-i)
    if n>0: b[i:i+n]+=g*x[:n]
def fade(x,a=.004,r=.03):
    n,m=int(a*SR),int(r*SR); x=x.copy(); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m); return x
def room(x,rng,wet=.16,d=.28):
    t=T(d); out=[]
    for _ in range(2):
        ir=bp(rng.normal(size=len(t))*np.exp(-t*17),250,6500); ir/=np.sqrt((ir**2).sum()); n=len(x)+len(ir)
        out.append(np.r_[x,np.zeros(len(ir))]+wet*np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir,n),n))
    return np.stack(out,1)
def coin(rng,big=1.):
    b=rng.uniform(3300,4700)/big; return modes(.55,[b,b*1.52,b*2.24,b*2.9],[13,17,24,38],[1,.7,.45,.25],rng)+np.r_[bp(rng.normal(size=480),2500,12000)*.5,np.zeros(int(.55*SR)-480)]
def coins(rng):          # one coin drops and settles, two more land behind it
    b=np.zeros(int(1.15*SR)); t,g,gap=0,1.,.17
    c=coin(rng)
    while gap>.018: put(b,c,t,g); t+=gap; gap*=.68; g*=.74
    put(b,coin(rng,1.15),.24,.75); put(b,coin(rng,.9),.33,.55); return b
def cloth(rng):          # sleeve moving past the mic
    t=T(.3); x=bp(rng.normal(size=len(t)),500,3800); g=bp(rng.normal(size=len(t)),4,45); g=.75+.25*g/np.abs(g).max()
    return x*np.sin(np.pi*(t/.3)**.7)**2*g
def wood(rng):           # knuckle on a wooden table
    t=T(.42); return modes(.42,[118,212,347,590,930],[17,22,30,44,70],[1,.8,.5,.25,.12],rng)+bp(rng.normal(size=len(t)),300,2600)*np.exp(-t*160)*.6
def glass(rng):          # fingernail on thin glass
    b=rng.uniform(1650,1950); return modes(.95,[b,b*2.32,b*4.25,b*6.63],[6,9,15,26],[1,.55,.3,.12],rng)
def peel(rng):           # felt / sticker being pulled off
    t=T(.5); x=np.zeros(len(t)); p=0
    while p<.46: 
        n=int(rng.uniform(.002,.007)*SR); g=rng.normal(size=n)*np.hanning(n); put(x,g,p,rng.uniform(.3,1)); p+=rng.uniform(.004,.02)*(1.3-p)
    return bp(x,900,7000)+.35*bp(rng.normal(size=len(t)),700,3000)*np.sin(np.pi*t/.5)
def drip(rng):
    b=np.zeros(int(.6*SR))
    for s,f,g in ((0,520,1),(.13,690,.6),(.3,600,.4)):
        t=T(.16); ph=2*np.pi*np.cumsum(f*(1+rng.normal(0,.05))*(1+1.5*(t/.16)**1.6))/SR; put(b,np.sin(ph)*np.exp(-t*30)*np.minimum(1,t/.003),s,g)
    return b
def chime(rng):          # small brass chimes for the clean 'after' shot
    b=np.zeros(int(1.5*SR)); f0=1174.7*(1+rng.normal(0,.006)); g=1.
    for k,r in enumerate((1,1.125,1.5,1.6875,2.25)): put(b,modes(1.1,[f0*r,f0*r*2.76,f0*r*5.4],[5,8,14],[1,.35,.12],rng),k*.075+rng.uniform(0,.018),g); g*=.86
    return b
def shutter(rng):        # leaf shutter: mirror slap, curtain, return
    b=np.zeros(int(.26*SR))
    for s,g,lo,hi in ((0,1,350,4200),(.062,.75,700,7500)):
        t=T(.05); put(b,bp(rng.normal(size=len(t)),lo,hi)*np.exp(-t*130)+.5*modes(.05,[410,1330],[90,120],[1,.5],rng),s,g)
    t=T(.05); put(b,bp(rng.normal(size=len(t)),2500,9000)*.12,.012); return b
def scan(rng):           # a clock-like tick that hurries up to the price
    b=np.zeros(int(1.3*SR)); t,gap=0,.21
    while t<1.24: put(b,modes(.05,[1480,2630],[120,170],[1,.5],rng),t,.45+.45*t); t+=gap; gap=max(.055,gap*.86)
    return b
def register(rng):       # old till: key, drawer, bell, coins
    b=np.zeros(int(1.9*SR)); put(b,wood(rng),0,.7); t=T(.2); put(b,bp(rng.normal(size=len(t)),250,2400)*np.sin(np.pi*t/.2)*.5,.03)
    f=2030*(1+rng.normal(0,.01)); bell=modes(1.6,[f,f*1.007,f*2.41,f*3.9],[3.2,3.6,7,13],[1,.6,.4,.18],rng); put(b,bell,.12,.8); put(b,bell,.25,.45)
    put(b,wood(rng),.2,.45); put(b,coins(rng),.34,.42); put(b,coins(rng),.5,.25); return b
SET=dict(cloth=(cloth,.05),wood=(wood,.14),glass=(glass,.2),coins=(coins,.16),peel=(peel,.06),drip=(drip,.2),chime=(chime,.24),shutter=(shutter,.08),scan=(scan,.08),register=(register,.18))
def make(name,seed=1):
    rng=np.random.default_rng([seed,list(SET).index(name)]); f,w=SET[name]; y=room(fade(f(rng)),rng,w); return y*.7/np.abs(y).max()
def save(p,y):
    with wave.open(p,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes())
if __name__=='__main__':
    out=sys.argv[1]; s=int(sys.argv[2]) if len(sys.argv)>2 else 1; os.makedirs(out,exist_ok=True)
    for n in SET: save(f'{out}/{n}.wav',make(n,s))
