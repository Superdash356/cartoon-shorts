import sys,json,subprocess,os
sys.path.insert(0,'/home/claude/skill/thrift-reels/scripts'); import numpy as np, make_sfx as F
V='/root/thrift-work/clips/tt_s.mp4'; B=[70,270,940,170]
def P(t,**k): return dict(box=B,text=t,pad=6,max_size=62,**k)
def C(s,d,src,txt=None,**k):
    x=dict(type='clip',src=V,start=s,dur=d,speed=round(min(1,src/d),3),src_dur=src,**k)
    if txt: x['plate']=[P(txt)] if isinstance(txt,str) else txt
    return x
def M(m,d,c=''): return dict(type='meme',meme=m,dur=d,caption=c,start=0.0)
lens=lambda val,rev,box,cy,sub:dict(snap_at=.3,name="Footed silver dish",value=val,sub=sub,scan_label="scanning…",sheet_at=1.1,reveal_at=rev,banner=False,card_box=[170,cy,740,230],scan_box=box)
seg=[C(1.25,1.5,1.0,"NO way 😳"),M('lebron_lookup',.8),C(2.35,1.0,.6),
 C(2.95,3.6,.35,[P("scan it dirty first",t1=2.0),P("that's it?? 💀",t0=2.0)],lens=lens("$5–8",2.0,[70,540,850,1360],1470,"tarnished")),
 M('crying_bucket_hat',1.0,'all that hope 😭'),C(3.45,1.1,.7,"paid $2 anyway"),
 C(17.95,1.1,1.0),C(20.2,1.3,1.3),C(23.1,.9,.9),M('nose_pinch',.8,'the SMELL'),C(34.55,1.0,1.0),C(51.15,1.1,.8),M('hold_up_woman',.9,'hold on…'),C(53.3,1.5,1.0,"is that the SAME dish?"),C(54.85,1.0,.4),
 C(55.22,8.0,.9,[P("scan it again…",t1=1.9),P("comment your guess 👇",t0=1.9,t1=3.9),P("follow before I show it…",t0=3.9,t1=4.9),P("3… 2… 1…",t0=4.9,t1=5.9),P("for a $2 dish?! 😭",t0=5.9)],lens=lens("$25–35",5.9,[165,770,935,1490],1530,"polished")),
 M('staring_face',1.3,'everyone: "what app is that??" 👇')]
t=0; T=[]
for s in seg: T.append(round(t,2)); t+=s['dur']
print('total',round(t,2),T)
d='/root/thrift-work/reels/r37_dish'; os.makedirs(d,exist_ok=True)
json.dump(dict(voice=[],ambience_db=-60,voice_db=3,segments=seg,sfx=[],auto_sfx=False,texts=[]),open(d+'/spec.json','w'),indent=1,ensure_ascii=False)
if '--mix' in sys.argv:
    SR=48000; m=np.zeros((int(t*SR),2)); db=lambda x:10**(x/20)
    a,b=T[3],T[15]
    ev=[('cloth',0,-11),('glass',.45,-14),('wood',T[1],-6),('cloth',T[2],-13),('shutter',a+.3,-8),('scan',a+.75,-13),('wood',a+2.0,-4),('wood',T[4],-8),('cloth',T[5],-13),('coins',T[5]+.35,-9),
        ('cloth',T[6],-15),('drip',T[7],-9),('drip',T[7]+.6,-13),('peel',T[8],-14),('wood',T[9],-7),('peel',T[10],-14),('drip',T[11],-11),('wood',T[12],-6),('chime',T[13],-8),('glass',T[14],-12),
        ('shutter',b+.3,-7),('scan',b+.7,-14),('wood',b+3.9,-10),('wood',b+4.55,-9),('wood',b+5.2,-7),('register',b+5.82,-2),('wood',T[16],-6)]
    for i,(n,at,g) in enumerate(ev):
        y=F.make(n,470+i)*db(g); k=int(at*SR); q=min(len(y),len(m)-k); m[k:k+q]+=y[:q]
    F.save('/tmp/mix.wav',m*min(1,.8/np.abs(m).max()))
