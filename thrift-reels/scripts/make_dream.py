#!/usr/bin/env python3
"""Original dreamy, cinematic score: string swells with gliding voices, wordless lead, deep pulses, sparse bells, no drums.
make_dream.py OUT.wav SECONDS SEED [HIT]   HIT = second the price appears: music holds its breath before it and blooms on it."""
import sys, wave
import numpy as np
SR=48000; f=lambda m:440*2**((np.asarray(m)-69)/12)
PROG=[[[50,57,62,66,69],[47,57,62,66,71],[43,55,62,66,71],[45,57,61,64,71]],
      [[43,55,59,66,69],[50,57,62,64,69],[52,55,59,66,71],[45,57,62,64,69]],
      [[47,54,62,66,69],[43,55,62,66,71],[50,57,61,66,69],[45,55,61,64,69]]]
SCALE=[62,64,66,69,71,74,76,78,81]
def smooth(t,pts,g):      # step targets joined by S-shaped glides of g seconds
    y=np.full(len(t),float(pts[0][1]))
    for (a,m),(_,p) in zip(pts[1:],pts[:-1]):
        u=np.clip((t-a+g*.35)/g,0,1); y+=(m-p)*u*u*(3-2*u)
    return y
def compose(dur,seed=1,hit=None):
    r=np.random.default_rng(seed); tail=.6; t=np.arange(int(SR*(dur+tail)))/SR; tr=int(r.integers(-2,3)); prog=PROG[int(r.integers(len(PROG)))]
    hit=dur-3.2 if hit is None else hit
    n=max(2,round(hit/3.1)); bars=list(np.linspace(0,hit,n+1))      # chord changes; the last one lands on the price
    while bars[-1]+3.1<dur: bars.append(bars[-1]+3.1)
    ch=[[m+tr for m in prog[(i-n)%4]] for i in range(len(bars))]      # home chord on the price
    br=[bars[i] for i in range(2,n,2) if hit-bars[i]>2.5]+[hit]
    env=.62+.38*np.sin(np.pi*np.clip(np.interp(t,bars+[dur+3],np.arange(len(bars)+1))%2/2,0,1)); env*=np.minimum(1,(t+.25)/.9)
    for b in br: d=.55 if b==hit else .4; env*=1-(.93 if b==hit else .7)*np.exp(-np.maximum(0,(b-.06-t)/(d*.5))**2)*np.where(t<b,1,np.exp(-((t-b)/.09)**2))
    env*=np.where(t>=hit,1.12,1)
    L=np.zeros(len(t)); R=L.copy()
    for v in range(1,5):                                             # string section: 4 parts x 6 players
        p=smooth(t,[(b,c[v]) for b,c in zip(bars,ch)],r.uniform(.7,1.2))
        for k in range(6):
            w=p+r.normal(0,.055)+.05*np.sin(2*np.pi*r.uniform(4.6,5.8)*t+r.random()*6)*np.minimum(1,t)+.03*np.sin(2*np.pi*r.uniform(.1,.35)*t+r.random()*6)
            fr=f(w); ph=2*np.pi*np.cumsum(fr)/SR+r.random()*6; x=np.zeros(len(t)); cut=2300+3000*env
            for h in range(1,19): x+=np.sin(h*ph)/h**1.15/np.sqrt(1+(h*fr/cut)**4)
            pan=r.uniform(.15,.85); g=(.05,.05,.045,.035)[v-1]; L+=x*g*np.sqrt(1-pan); R+=x*g*np.sqrt(pan)
    L*=env; R*=env
    m0=[SCALE[int(i)]+tr for i in np.clip(np.cumsum(r.choice([-2,-1,1,1,2],len(bars)*2))+4,2,8)]   # new tune every seed
    pts=[]; 
    for i,b in enumerate(bars): e=bars[i+1] if i+1<len(bars) else b+3.1; pts+= [(b,m0[2*i]),(b+(e-b)*r.choice([.5,.625]),m0[2*i+1])]
    fr=f(smooth(t,pts,.38)+.16*np.sin(2*np.pi*5.1*t)*np.minimum(1,t/1.5)); ph=2*np.pi*np.cumsum(fr)/SR; x=np.zeros(len(t))
    for h in range(1,9): F=h*fr; x+=np.sin(h*ph)*(np.exp(-((F-480)/300)**2)+.5*np.exp(-((F-980)/320)**2)+.06*np.exp(-((F-2700)/600)**2)+.015)
    x*=env**1.4*.085; L+=x; R+=x
    def put(y,at,g,pan=.5):
        i=int(at*SR); k=min(len(y),len(t)-i)
        if k>0: L[i:i+k]+=y[:k]*g*np.sqrt(2*(1-pan)); R[i:i+k]+=y[:k]*g*np.sqrt(2*pan)
    u=np.arange(int(SR*2.2))/SR
    for i,b in enumerate(bars):
        e=bars[i+1] if i+1<len(bars) else b+3.1; f0=f(ch[i][0]-(12 if ch[i][0]>47 else 0))
        for q,g in ((0,.3),(.5,.17)):
            if b+q*(e-b)<dur-.3: put((np.sin(2*np.pi*f0*u)+.45*np.sin(4*np.pi*f0*u)+.12*np.sin(6*np.pi*f0*u))*np.minimum(1,u/.018)*np.exp(-u*1.9),b+q*(e-b),g*(1.35 if b==hit else 1))
        for q in r.choice([.125,.25,.375,.625,.75,.875],2,replace=False):
            m=r.choice([c for c in ch[i][2:]])+24; y=sum(a*np.sin(2*np.pi*f(m)*h*u)*np.exp(-u*k) for h,a,k in ((1,1,2.6),(2.01,.28,4.5),(3.93,.14,9))); put(y*np.minimum(1,u/.004),b+q*(e-b),.085,r.uniform(.2,.8))
    air=np.fft.rfft(r.normal(size=len(t))); q=np.fft.rfftfreq(len(t),1/SR); air=np.fft.irfft(air*(q>1500)*(q<11000)/(1+(q/6000)**2),len(t)); L+=air*env*.075; R+=np.roll(air,900)*env*.075
    out=[]; k=int(SR*2.6); s=np.arange(k)/SR
    for d in (L,R):
        ir=r.normal(size=k)*np.exp(-s*2.5)*np.minimum(1,s/.02); X=np.fft.rfft(ir); qq=np.fft.rfftfreq(k,1/SR); ir=np.fft.irfft(X*(qq>180)/(1+(qq/5200)**2),k); ir/=np.sqrt((ir**2).sum()); N=len(d)+k
        out.append(.8*d+.42*np.fft.irfft(np.fft.rfft(d,N)*np.fft.rfft(ir,N),N)[:len(d)])
    y=np.stack(out,1)[:int(SR*dur)]; y=np.tanh(y/np.percentile(np.abs(y),99.9)*.85); z=int(SR*.5); y[-z:]*=np.linspace(1,.0,z)[:,None]; return y/np.abs(y).max()*.92
if __name__=='__main__':
    a=sys.argv; y=compose(float(a[2]),int(a[3]),float(a[4]) if len(a)>4 else None)
    with wave.open(a[1],'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32000).astype('<i2').tobytes())
