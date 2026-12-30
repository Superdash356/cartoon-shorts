import sys,json,subprocess,os
sys.path.insert(0,'/home/claude/skill/thrift-reels/scripts'); import numpy as np, make_sfx as F
SR=48000; db=lambda x:10**(x/20); O='/mnt/user-data/outputs/renders/no music/'
def make(rid,name,src,B,segs,ev,seed):
    P=lambda t,**k: dict(box=B,text=t,pad=6,max_size=62,**k); out=[]
    for s in segs:
        if s[0]=='C':
            _,a,d,sd,txt,*l=s; x=dict(type='clip',src=src,start=a,dur=d,speed=round(min(1,sd/d),3),src_dur=sd)
            if txt: x['plate']=[P(txt)] if isinstance(txt,str) else [P(t,**{k:v for k,v in (('t0',t0),('t1',t1)) if v is not None}) for t,t0,t1 in txt]
            if l: n,val,sub,rev,box,cy=l[0]; x['lens']=dict(snap_at=.3,name=n,value=val,sub=sub,scan_label="scanning…",sheet_at=1.1,reveal_at=rev,banner=False,card_box=[170,cy,740,230],scan_box=box)
        else: x=dict(type='meme',meme=s[1],dur=s[2],caption=s[3],start=0.0)
        out.append(x)
    T=[0]
    for x in out: T.append(round(T[-1]+x['dur'],2))
    print(rid,T); d=f'/root/thrift-work/reels/{rid}'; os.makedirs(d,exist_ok=True)
    json.dump(dict(voice=[],ambience_db=-60,voice_db=3,segments=out,sfx=[],auto_sfx=False,texts=[]),open(d+'/spec.json','w'),indent=1,ensure_ascii=False)
    m=np.zeros((int(T[-1]*SR),2))
    for i,x in enumerate(out):
        if 'lens' in x:
            r=x['lens']['reveal_at']; ev=ev+[('shutter',i,.3,-7),('scan',i,.7,-14)]+([('wood',i,r-1.95,-10),('wood',i,r-1.3,-9),('wood',i,r-.65,-7),('register',i,r-.08,-2)] if r>4 else [('wood',i,r,-4)])
        if x['type']=='meme': ev=ev+[('wood',i,0,-6)]
    for k,(n,i,o,g) in enumerate(ev):
        y=F.make(n,seed+k)*db(g); a=int((T[i]+o)*SR); q=min(len(y),len(m)-a); m[a:a+q]+=y[:q]
    F.save(f'/tmp/mix_{rid}.wav',m*min(1,.8/np.abs(m).max()))
    subprocess.run(['python3','/home/claude/skill/thrift-reels/scripts/compose.py',d+'/spec.json',f'/tmp/{rid}.mp4'],check=True,stdout=subprocess.DEVNULL)
    f=f'{O}{name} Instagram reel no music.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'/tmp/{rid}.mp4','-i',f'/tmp/mix_{rid}.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',f],check=True)
    print(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,duration','-of','csv=p=0',f],text=True))
G=lambda first,last:[(first,None,1.9),("comment your guess 👇",1.9,3.9),("follow before I show it…",3.9,4.9),("3… 2… 1…",4.9,5.9),(last,5.9,None)]
APP='everyone: "what app is that??" 👇'
if 'a' in sys.argv[1]: make('r38_server','Glass server','/root/thrift-work/clips/tt_u.mp4',[70,215,940,140],[
 ('C',1.0,1.4,.75,"$13 for THIS?? 💀"),('M','creepy_eyes',.8,''),
 ('C',.05,3.6,.7,[("scan it dirty first",None,2.0),("they overcharged me 😭",2.0,None)],("Triple glass server","$10–15","tarnished rims",2.0,[40,330,1040,1500],1540)),
 ('M','hollow_emoji',.9,''),('C',1.82,1.0,.5,"bought it anyway"),('C',3.45,1.0,.8,None),('C',14.9,1.1,1.1,None),('C',18.1,1.0,.9,None),('M','speed_yelling',.9,'SCRUB HARDER'),
 ('C',33.0,1.0,1.0,None),('C',48.7,1.3,1.2,None),('M','gosling_water',.9,'hold on…'),('C',50.05,1.5,1.0,"EXCUSE me?? 😍"),('C',60.6,1.1,.9,None),
 ('C',62.85,8.0,.9,G("scan it again…","for a $13 server?! 😭"),("Triple glass server","$35–55","polished silver plate rims",5.9,[45,470,1040,1560],1590)),
 ('M','durag_shocked',1.3,APP)],
 [('cloth',0,0,-11),('glass',0,.5,-13),('glass',2,.05,-15),('cloth',4,0,-13),('coins',4,.35,-9),('peel',5,.1,-9),('cloth',6,0,-13),('peel',7,.1,-13),('peel',9,.1,-14),('drip',10,.1,-9),('drip',10,.7,-12),('chime',12,.05,-8),('glass',13,.2,-10),('glass',13,.6,-13)],510)
if 'b' in sys.argv[1]: make('r39_sugar','Sugar bowl','/root/thrift-work/clips/tt_v.mp4',[70,235,940,150],[
 ('C',.0,1.6,1.3,"he did WHAT with this?! 😳"),('M','beanie_what',.8,''),('C',2.2,1.1,.8,"$5 at Goodwill"),('C',4.85,.9,.6,None),
 ('C',16.9,1.1,1.0,"round 1: silver cream"),('C',28.0,1.0,1.0,None),('C',34.3,1.2,1.1,None),('M','praying_bw',.9,'please come clean 🙏'),
 ('C',41.1,1.3,1.3,"round 2: a hot bath"),('C',46.1,1.0,1.0,None),('C',42.6,1.1,.75,"STILL black 💀"),('M','staring_face',.9,''),
 ('C',55.85,.9,.75,None),('C',56.75,1.4,.75,"he threw it in the TRASH 😭"),('M','speed_hands_mouth',1.0,'NOOO'),
 ('C',6.42,8.0,.5,G("wait… scan it first","in the TRASH?! 😭"),("Silver plate sugar bowl","$15–25","tarnished, with lid",5.9,[100,640,985,1260],1480)),
 ('M','lebron_confused',1.3,APP)],
 [('cloth',0,0,-11),('glass',0,.6,-15),('cloth',2,0,-13),('cloth',3,0,-14),('coins',3,.3,-9),('peel',4,.1,-12),('peel',5,.1,-12),('drip',6,.1,-9),('drip',6,.6,-12),('drip',8,.1,-9),('drip',8,.7,-11),('cloth',9,0,-13),('wood',10,.1,-9),('cloth',12,0,-10),('wood',13,.55,-3),('coins',13,.62,-12)],560)
