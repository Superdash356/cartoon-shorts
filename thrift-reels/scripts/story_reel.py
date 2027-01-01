#!/usr/bin/env python3
"""Story-format reel renderer (31 Dec 2026). Full-frame video, one native-looking caption style and size, scan card, CTA end card.
render(out, clip, shots, question): shots are dicts
 {a,d,src,text}                 clip from second a, d seconds long, using src seconds of footage
 {meme,d,text}                  meme over its own blurred background
 {scan:True,a,d,lines:[(text,t0,t1)],value,name,box:[x,y,x2,y2],reveal,hidden:True|False,card_y:1330}
The end card is added automatically on the last scan frame."""
import sys,os,subprocess,html,tempfile,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import make_sfx as F
W,H,FPS,SR=1080,1920,30,48000
SK=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TMP=tempfile.mkdtemp()
CSS="""*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;font-family:Inter,'Noto Color Emoji',sans-serif;position:relative;overflow:hidden}
.cap{position:absolute;left:90px;right:90px;top:300px;text-align:center;font-weight:800;font-size:64px;line-height:1.16;letter-spacing:-1px;color:#fff;-webkit-text-stroke:11px #000;paint-order:stroke fill;text-wrap:balance}
.card{position:absolute;left:260px;width:560px;top:1330px;background:#fff;border-radius:34px;padding:26px 20px 28px;text-align:center;box-shadow:0 14px 44px rgba(0,0,0,.38)}
.card small{display:block;font-size:29px;font-weight:600;color:#6b6b70}.card b{display:block;font-size:94px;font-weight:800;letter-spacing:-3px;line-height:1.12;color:#111}
.q{position:absolute;left:80px;right:80px;top:430px;text-align:center;font-weight:800;font-size:78px;line-height:1.12;letter-spacing:-2px;color:#fff;text-wrap:balance}
.bub{position:absolute;left:130px;width:820px;top:760px;background:#fff;border-radius:44px;padding:38px 40px;text-align:center;font-weight:800;font-size:66px;color:#111;letter-spacing:-1px}
.bub span{display:block;font-weight:600;font-size:38px;color:#555;margin-top:10px;letter-spacing:0}
.fol{position:absolute;left:290px;width:500px;top:1130px;background:#0095f6;border-radius:26px;padding:30px;text-align:center;font-weight:800;font-size:56px;color:#fff}.fs{position:absolute;left:90px;right:90px;top:1262px;text-align:center;font-weight:600;font-size:38px;color:#fff}"""
def png(body):
    n=os.path.join(TMP,f'{abs(hash(body))}'); 
    if not os.path.exists(n+'.png'):
        open(n+'.html','w').write(f'<meta charset=utf8><style>{CSS}</style><body>{body}')
        subprocess.run(['google-chrome','--headless=new','--no-sandbox','--hide-scrollbars','--force-device-scale-factor=1','--default-background-color=00000000','--window-size=1080,1920',f'--screenshot={n}.png',n+'.html'],check=True,stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
    return cv2.imread(n+'.png',cv2.IMREAD_UNCHANGED)[:H,:W]
def over(f,o,al=1.):
    ys=np.flatnonzero(o[:,:,3].any(1)); 
    if not len(ys): return
    a,b=ys[0],ys[-1]+1; m=cv2.multiply(o[a:b,:,3],al) if al<1 else o[a:b,:,3]; m=cv2.merge([m]*3); s=f[a:b]
    f[a:b]=cv2.add(cv2.multiply(o[a:b,:,:3],m,scale=1/255),cv2.multiply(s,255-m,scale=1/255))
def cap(t): return png(f'<div class=cap>{html.escape(t)}</div>')
def card(v,n,y=1330): return png(f'<div class=card style="top:{y}px"><small>Estimated resale value</small><b>{v}</b><small>{html.escape(n)}</small></div>')
def grab(p,a,src,n):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(src+.15),'-i',p,'-vf',f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    q=np.frombuffer(r,np.uint8).reshape(-1,H,W,3); k=max(1,min(len(q),round(src*FPS))); return [q[min(k-1,int(i*k/n))] for i in range(n)]
def meme(name,n):
    p=next(os.path.join(SK,'brand/memes',f) for f in sorted(os.listdir(SK+'/brand/memes')) if f.startswith(name+'.'))
    c=cv2.VideoCapture(p); fs=[]
    while len(fs)<n:
        ok,x=c.read()
        if not ok: break
        fs.append(x)
    x=fs[0]; g=cv2.cvtColor(fs[len(fs)//2],cv2.COLOR_BGR2GRAY); r=np.flatnonzero(g.max(1)>24); q=np.flatnonzero(g.max(0)>24); y0,y1,x0,x1=r[0],r[-1]+1,q[0],q[-1]+1; out=[]
    for i in range(n):
        m=fs[min(i,len(fs)-1)][y0:y1,x0:x1]; h,w=m.shape[:2]; s=min(W/w,1250/h); s2=max(W/w,H/h)
        b=cv2.resize(m,(int(w*s2)+1,int(h*s2)+1)); oy,ox=(b.shape[0]-H)//2,(b.shape[1]-W)//2; b=cv2.resize(cv2.GaussianBlur(cv2.resize(b[oy:oy+H,ox:ox+W],(135,240)),(0,0),9),(W,H)); b=cv2.convertScaleAbs(b,alpha=.55)
        t=cv2.resize(m,(int(w*s),int(h*s)),interpolation=cv2.INTER_CUBIC); yy,xx=(H-t.shape[0])//2+60,(W-t.shape[1])//2; b[yy:yy+t.shape[0],xx:xx+t.shape[1]]=t[:H-yy]; out.append(b)
    return out
def render(out,clip,shots,question,seed=1,end=4.2):
    T=[0.]; 
    for s in shots: T.append(T[-1]+s['d'])
    tot=T[-1]+end; au=np.zeros((int(tot*SR)+SR,2)); k=[0]
    def snd(n,t,g):
        k[0]+=1; y=F.make(n,seed+k[0])*10**(g/20); a=int(t*SR); q=min(len(y),len(au)-a); au[a:a+q]+=y[:q]
    raw=out+'.v.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p',raw],stdin=subprocess.PIPE)
    last=None
    for s,t0 in zip(shots,T):
        n=round((t0+s['d'])*FPS)-round(t0*FPS)
        for q in s.get('snd',[]): snd(q[0],t0+q[1],q[2])
        if s.get('scan'):
            base=grab(clip,s['a'],.05,1)[0]; x0,y0,x1,y1=s['box']; rv=s['reveal']; hide=s.get('hidden'); L=[(cap(a),b,c) for a,b,c in s['lines']]; c1,c2=card('$ ? ? ?',s['name'],s.get('card_y',1330)),card(s['value'],s['name'],s.get('card_y',1330))
            snd('shutter',t0+.12,-7); snd('scan',t0+.35,-14)
            if hide: [snd('wood',t0+rv-j,-9) for j in (1.8,1.2,.6)]; snd('register',t0+rv-.08,-2)
            else: snd('wood',t0+rv,-4)
            for i in range(n):
                t=i/FPS; z=1+.045*min(1,t/s['d']); M=np.float32([[z,0,W/2*(1-z)],[0,z,900*(1-z)]]); f=cv2.warpAffine(base,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
                if .3<t<1.35:
                    for cx,cy,sx,sy in ((x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)): cv2.line(f,(cx,cy),(cx+sx*85,cy),(255,255,255),9,cv2.LINE_AA); cv2.line(f,(cx,cy),(cx,cy+sy*85),(255,255,255),9,cv2.LINE_AA)
                    y=int(y0+(y1-y0)*abs(((t-.3)/.52)%2-1)); f[y-22:y+22,x0+14:x1-14]=cv2.add(f[y-22:y+22,x0+14:x1-14],(45,45,45,0)); cv2.line(f,(x0+14,y),(x1-14,y),(255,255,255),4,cv2.LINE_AA)
                if .1<t<.26: f=cv2.addWeighted(f,1-.8*(1-(t-.1)/.16),np.full_like(f,255),.8*(1-(t-.1)/.16),0)
                if t>=rv: over(f,c2)
                elif hide and t>=1.4: over(f,c1,min(1,(t-1.4)/.12))
                for o,a,b in L:
                    if a<=t<b: over(f,o)
                p.stdin.write(f.tobytes()); last=f
            clean=cv2.warpAffine(base,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
        else:
            fr=meme(s['meme'],n) if 'meme' in s else grab(clip,s['a'],s['src'],n); o=cap(s['text']) if s.get('text') else None
            if 'meme' in s: snd('wood',t0,-6)
            for f in fr:
                f=f.copy()
                if o is not None: over(f,o)
                p.stdin.write(f.tobytes())
    t0=T[-1]; bg=cv2.convertScaleAbs(cv2.resize(cv2.GaussianBlur(cv2.resize(clean,(270,480)),(0,0),7),(W,H)),alpha=.42)
    q=png(f'<div class=q>{html.escape(question)}</div>'); b=png('<div class=bub>Comment “APP” 👇<span>and I’ll tell you what I scanned it with</span></div>'); fo=png('<div class=fol>+ Follow</div><div class=fs>so you don’t miss the next find</div>')
    snd('cloth',t0,-10); snd('glass',t0+.55,-11); snd('glass',t0+1.15,-11)
    for i in range(round(tot*FPS)-round(t0*FPS)):
        t=i/FPS; f=cv2.addWeighted(last,max(0,1-t/.2),bg,min(1,t/.2),0); over(f,q,min(1,t/.2))
        if t>.5: over(f,b,min(1,(t-.5)/.15))
        if t>1.1: over(f,fo,min(1,(t-1.1)/.15))
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); au=au[:int(tot*SR)]; F.save(out+'.wav',au*min(1,.8/np.abs(au).max()))
    subprocess.run(['ffmpeg','-v','error','-y','-i',raw,'-i',out+'.wav','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True); os.remove(raw); os.remove(out+'.wav'); return round(tot,2)
