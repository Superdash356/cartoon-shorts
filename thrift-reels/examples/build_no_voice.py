import sys; sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','scripts'))
from lib_build import *
BOX=[70,520,940,260]
def C(start,dur,src,**k): return dict(type='clip',src='/root/thrift-work/clips/kettle.mp4',start=start,dur=dur,speed=round(min(1,src/dur),3),src_dur=src,**k)
segs=[C(0.0,2.3,2.0),M('gosling_water',1.1,'the thrifter in me ✨',0.0),C(2.0,1.9,1.9),C(4.2,1.2,1.2),
 M('lebron_lookup',0.9,'$13 for a BODUM?? 😳',0.1),C(10.0,1.7,1.7),
 C(5.42,4.7,0.6,lens={"snap_at":0.25,"name":"Bodum gooseneck kettle","value":"$35–50","sub":"new in box","scan_label":"Scan For Worth","sheet_at":1.1,"reveal_at":2.5,"banner":True,"card_box":[170,1450,740,230],"scan_box":[380,820,1060,1330]})]
caps=[(0,"POV: $20 white elephant limit… but you're a thrifter"),(3.4,"a Bodum gooseneck kettle, still in the box"),(5.3,"for $13 🤯"),(7.4,"okay… is it actually new?"),(9.1,"guess what it's worth…")]
sfx=[("whoosh.wav",0.0,-9),("whoosh.wav",2.3,-10),("ding.wav",3.4,-12),("vine_boom.wav",5.35,-7),("whoosh.wav",7.4,-11)]
build('r22_kettle_silent',segs,caps,sfx,BOX,11.6,0.43,60)
p='/root/thrift-work/reels/r22_kettle_silent/spec.json'; s=json.load(open(p)); s['voice']=[]
s['sfx'].append({"file":"/root/thrift-work/reels/r22_kettle_silent/bed.wav","t":0,"db":-2})
s['texts'][0]['text']="Scan For Worth · free to try"
json.dump(s,open(p,'w'),indent=1,ensure_ascii=False)
