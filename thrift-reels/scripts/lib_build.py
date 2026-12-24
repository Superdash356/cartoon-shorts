import json, os
SK=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'brand','sfx','')
CARD=[170,1450,740,230]
def M(m,dur,cap,start=0.1): return dict(type='meme',meme=m,dur=dur,caption=cap,start=start)
def build(rid,segs,caps,sfx,box,cta,cta_y,max_size=62):
    t=0
    for g in segs:
        if g['type']=='clip':
            cap=[c for c in caps if c[0]<=t+0.05][-1][1]
            g['plate']=[{"box":box,"text":cap,"pad":6,"max_size":max_size}]
        t+=g['dur']
    spec={"voice":[{"file":"vo/full.wav","t":0,"caption":False}],"ambience_db":-60,"voice_db":3,"segments":segs,
      "sfx":[{"file":SK+f,"t":a,"db":d} for f,a,d in sfx],
      "texts":[{"text":"Download Scan For Worth · free to try 🔍","t0":cta,"t1":round(t,2),"y":cta_y,"style":"red"}]}
    os.makedirs(f'/root/thrift-work/reels/{rid}',exist_ok=True)
    json.dump(spec,open(f'/root/thrift-work/reels/{rid}/spec.json','w'),indent=1,ensure_ascii=False); print('total',round(t,2))
