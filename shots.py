def carmouth(mo): mo=max(0,mo); mzc.location=(0,-.40,-.20+.075*mo); mzc.rotation_euler=(R(-9*mo),0,0); CJ.location=(0,-.41,-.30-.085*mo); CJ.rotation_euler=(R(6*mo),0,0); CMO.scale=(.43,.225,.04+.105*mo); CMO.location=(0,-.375,-.275-.015*mo)
P=path; SUN0=SUN.rotation_euler.copy(); BEL=(-.05,0,1.10)
def J(f,CH,o=5):
    """jaw and head size around each chomp: gape, snap, munch"""
    j=.04; hs=1
    for i,c in enumerate(CH):
        a=max(c-o,(CH[i-1]+.8) if i else c-o)
        if a<=f<c: u=ss(a,min(a+3.2,c-.6),f); j=max(j,1.75*u); hs=max(hs,1+.34*u)
        elif c<=f<c+9: d=f-c; j=max(j,.42*abs(math.sin(d*1.25))*(1-d/9)); hs=hs if hs>1.05 else 1-.13*math.exp(-d*.55)*math.cos(d*1.2)
    return j,hs
def neck(f,a,n=7,amp=.17,r=.24):
    u=(f-a)/n
    if not 0<=u<=1: return []
    p=V((1.02,0,1.62)).lerp(V((.35,0,1.18)),u); return [((p.x,p.y,p.z),r,amp*math.sin(math.pi*min(1,u*1.25+.12))**.5)]
def feed(o,f,a,c,st,arc=.35,s0=1,spin=(0,0,0),pw=1.35,s1=.30):
    on=a<=f<c; show(o,on)
    if not on: return
    t=(f-a)/(c-a); m=mp(0,-.34,-.37); w_=mp(0,-1.15,-.62); u=t**pw; p=V(st)*(1-u)**2+w_*2*u*(1-u)+m*u*u; p.z+=arc*2*t*(1-t)*(1-t); o.location=p; o.scale=(s0*L(1,s1,ss(.45,1,t)),)*3; o.rotation_euler=[R(q*t) for q in spin]
def boing(f,a,A=.2,w=1.1,d=.16): return 0 if f<a else A*(1-math.exp(-(f-a)*1.2)*0-math.exp(-(f-a)*d)*math.cos((f-a)*w))
def cam(p,t,f,roll=0,lens=42,hh=1): look(V(p)+V((.035*math.sin(f*.31),0,.03*math.sin(f*.23+1)))*hh,V(t)+V((.02*math.sin(f*.27+2),0,.02*math.sin(f*.37)))*hh,roll=roll+.5*hh*math.sin(f*.19),fs=8,lens=lens)
def shk(f,hits,a=.05,d=.35): return sum(a*math.exp(-(f-h_)*d)*math.sin((f-h_)*2.6+h_) for h_ in hits if f>=h_)
def wheels4(f,dz=0,jx=0,jy=0,spin=0,pop=None):
    for i,((e,s_),(x,y)) in enumerate(zip(CW,CWP)): show(e,True); k_=1 if pop is None else max(.01,spring((f-pop-.5*i)/24,20,.35)); e.scale=(k_,)*3; e.location=(x+jx,y+jy,.36*k_); s_.rotation_euler=(0,-spin,0)
def rest(f):
    base_state(); [show(o,False) for o in PROPS]; SUN.rotation_euler=SUN0; show(DN,f<446); CARR.rotation_euler=(0,0,0); BN.scale=(1,)*3
def items(f): pass
def tremble(f,a): return a*math.sin(f*2.9),a*.6*math.sin(f*3.7)
def pose(f,fi):
    rest(f)
    if fi<=72:      # a magnet for breakfast
        ch=61; j,hs=J(f,[ch],9); sw=math.sin(f*.21); m0=V((2.16+.07*sw,-.95,1.36+.05*math.sin(f*.33)-.55*(1-spring((f+9)/24,9,.45)))); q=ss(36,46,f)
        cow(f,pit=P([(1,2),(20,-3),(40,3),(52,-10),(ch,6),(72,-4)],f),hy=P([(1,-42),(24,-34),(44,-44),(72,-52)],f),hp=P([(1,4),(20,-4),(50,-14),(ch,10),(72,-6)],f),hr=P([(1,-6),(18,7),(36,-5),(52,0),(72,8)],f),jaw=max(j,P([(1,.10),(10,.5),(16,.1),(24,.5),(30,.1),(44,.2)],f)),op=min(blink(f,22,68),P([(1,1.1),(30,.8),(44,1.3),(ch,1.2),(ch+3,.35),(72,1.25)],f)),gx=P([(1,20),(30,14),(40,-6),(52,20),(72,-10)],f),gz=P([(1,0),(ch,0),(72,-20)],f),ear=P([(1,0),(40,0),(48,-26),(72,8)],f)+4*math.sin(f*.7),tail=30*math.sin(f*.34),tongue=P([(1,.2),(24,1.2),(44,.4)],f),bl=neck(f,ch+1,8,.22,.27),hs=hs,sq=1-.05*shk(f,[ch],1),bell=P([(1,38),(ch-6,62),(ch,95),(ch+2,20),(72,-10)],f)+7*math.sin(f*1.7),low=1)
        if f<ch: m=mp(0,-.34,-.38); t=ss(ch-10,ch-.5,f)**1.4; w_=mp(0,-1.2,-.6); MAG.location=m0*(1-t)**2+w_*2*t*(1-t)+m*t*t; s=.86*L(1,.42,ss(.45,1,t)); MAG.scale=(s,)*3; MAG.rotation_euler=(0,R(12*sw+90*t),R(-8+10*sw)); show(MAG,True); lids(MEY,min(blink(f,14,31),P([(1,.8),(40,.9),(48,1.3)],f)),gx=P([(1,-10),(24,-14),(40,14),(ch,20)],f),gz=0,low=1); MMO.scale=(.055,.03,P([(1,.012),(40,.016),(47,.055)],f)); show(ROPE,f<ch-8); ROPE.location=MAG.location+Euler(MAG.rotation_euler).to_matrix()@V((0,0,-.14*s)); ROPE.rotation_euler=(0,0,0)
        cam(P([(1,(2.45,-3.9,1.70)),(40,(2.60,-4.4,1.62)),(56,(2.35,-3.4,1.62)),(72,(2.2,-4.3,1.6))],f),P([(1,(1.68,0,1.50)),(40,(1.66,0,1.46)),(58,(1.28,0,1.58)),(72,(.95,0,1.42))],f),f,roll=P([(1,-5),(40,2),(60,-4),(72,3)],f)+30*shk(f,[ch],.05))
    elif fi<=107:   # anything at all
        CH=[82,90,98]; j,hs=J(f,CH); cow(f,pit=P([(73,-6),(82,8),(86,-4),(90,8),(94,-4),(98,8),(103,-8)],f),hy=P([(73,-60),(100,-66),(107,-74)],f),hp=P([(73,0),(82,8),(90,6),(98,8),(104,-8)],f),hr=P([(73,12),(82,-8),(90,10),(98,-12),(107,10)],f),jaw=max(j,P([(99,0),(103,.75),(107,.6)],f)),op=P([(73,1.2),(82,.6),(86,1.2),(98,.5),(102,1.4)],f),gx=P([(73,20),(96,-15),(102,0)],f),ear=12*math.sin(f*.9),tail=30*math.sin(f*.5),hs=hs,tongue=P([(100,0),(104,1.4)],f),low=1,bl=neck(f,83,6)+neck(f,91,6)+neck(f,99,6),bell=25*math.sin(f*.8))
        feed(CAN,f,72,82,(2.6,-1.4,.9),.5,1.35,(200,300,80)); feed(CONE,f,80,90,(.55,-1.9,.7),.8,1.3,(300,120,40)); feed(PLUG,f,88,98,(3.0,-1.1,1.3),.2,1.3,(260,200,0))
        cam(P([(73,(2.5,-4.0,1.35)),(98,(2.1,-3.5,1.45)),(104,(1.75,-2.75,1.60)),(107,(1.72,-2.65,1.60))],f),(1.12,0,1.55),f,roll=P([(73,6),(90,-5),(100,4)],f)+30*shk(f,CH))
    elif fi<=120:   # nails
        ch=113; j,hs=J(f,[ch],6); cow(f,pit=P([(108,-8),(113,10),(120,0)],f),hy=-50,hp=P([(108,-10),(113,10),(120,-4)],f),jaw=j if f>=ch else 1.6,op=P([(108,1.35),(114,.3),(120,1.2)],f),hs=hs if f>=ch else 1.3,ear=-20,hr=-8,low=1,bl=neck(f,114,6),gx=10)
        for i,e in enumerate(NL): feed(e,f,103+i*.75,109+i*.75 if i<6 else 113.2,(2.9+.3*h(i),-1.3+.5*h(i,1),.6+.9*h(i,2)),.35,1.5,(300*h(i,3),200*h(i,4)+260,90),1.2,.6)
        cam(P([(108,(3.3,-2.6,1.25)),(120,(2.9,-2.3,1.35))],f),(1.30,-.15,1.56),f,roll=-9+40*shk(f,[ch]))
    elif fi<=134:   # screws
        ch=126; j,hs=J(f,[ch],6); cow(f,pit=P([(121,-6),(126,10),(134,-2)],f),hy=P([(121,-70),(134,-64)],f),hp=P([(121,-14),(126,12),(134,-4)],f),jaw=j if f>=ch else 1.7,op=P([(121,1.4),(127,.3),(134,1.3)],f),hs=hs if f>=ch else 1.32,ear=-24,hr=12,low=1,bl=neck(f,127,6),gx=-10)
        for i,e in enumerate(SC): feed(e,f,116+i*.75,122+i*.75 if i<6 else 126.2,(.2+.4*h(i),-1.9+.4*h(i,1),.5+.9*h(i,2)),.5,1.5,(340*h(i,3),300*h(i,4)+160,90),1.2,.6)
        cam(P([(121,(1.0,-3.3,1.30)),(134,(1.15,-2.9,1.42))],f),(1.16,-.1,1.60),f,roll=9+40*shk(f,[ch]))
    elif fi<=176:   # barbed wire, eaten like spaghetti
        k_=ss(141,171,f); sl=ss(139,143,f)*(1-ss(171,173,f)); cow(f,pit=P([(135,0),(143,8),(156,-6),(166,-12),(171,-16),(176,4)],f),hy=P([(135,-20),(145,-16),(172,-22),(176,-50)],f),hp=P([(135,0),(150,-4),(171,-14),(176,4)],f),jaw=.16*sl*(1+.8*math.sin(f*2.2))+P([(170,0),(173,.75),(176,.5)],f),op=P([(135,1.1),(144,.55),(166,.4),(171,1.45)],f),gx=P([(135,10),(171,12),(176,-10)],f),ear=10*math.sin(f*1.1),tail=40*math.sin(f*.8),low=1,hr=4*sl*math.sin(f*1.4),bl=[((.9-.5*((f*.09+i*.33)%1),0,1.55-.33*((f*.09+i*.33)%1)),.17,.085*sl) for i in range(3)],bell=20*math.sin(f*1.6),hs=1+.05*sl*math.sin(f*2.2))
        if 137<=f<171.5:
            m=mp(0,-.52,-.215); show(WR,True); Lw=L(4.4,.05,k_)*ss(136,139,f)**.3; pts=[]
            for i in range(46): u=i/45*Lw; am=.42*min(1,u/1.2)*(.5+.5*k_); pts.append(m+V((u*.58,-.30*u+am*.5*math.sin(u*3.3+f*.9),-.32*min(u,1.6)+am*math.sin(u*2.6+f*1.25)+(.35*max(0,u-2)))))
            for q_,p_ in zip(WR.data.splines[0].points,pts): q_.co=(*p_,1)
            for i,b in enumerate(WBR):
                u=(i+.6)*.32-L(0,4.4,k_)*0; u=(i+.5)/14*4.4-(4.4-Lw); on=.05<u<Lw; show(b,on)
                if on: z_=u/Lw*45; a=int(z_); b.location=pts[a].lerp(pts[min(45,a+1)],z_-a); b.rotation_euler=(i+f*.6,i*2,f*.4); b.scale=(1.35,)*3
        cam(P([(135,(2.9,-4.4,1.45)),(150,(2.7,-3.9,1.45)),(170,(2.2,-3.1,1.55)),(176,(2.0,-2.9,1.55))],f),P([(135,(1.65,0,1.45)),(170,(1.35,0,1.60))],f),f,roll=P([(135,0),(170,-7),(173,5)],f)+20*shk(f,[171],.08))
    elif fi<=242:   # inside: the magnet sits, then grabs
        wn=spring((f-181)/24,14,.5) if f>181 else 0; hit=195; g0=217; cow(f,pit=12,hy=P([(177,-50),(190,-74)],f),hp=12,op=1,gx=-10,gz=-16,win=max(0,wn),tail=20*math.sin(f*.3),bul=.02*math.sin(f*.5)+.05*shk(f,[hit]+list(range(217,232,2)),1,.8)); guts(f,wn>.05); [show(o,False) for o in MIC+GRS]
        inn=wn>.05
        if inn:
            z=1.12+.03*math.sin(f*.25); y=-.40
            if f<hit: z=1.10+.20*(1-ss(187,hit,f)**2)
            MAG.location=(-.05,y,z-.02-.06*shk(f,[hit],1,.25)); show(MAG,f>=187); k_=.50*L(.35,1,ss(186.5,190,f))*(1+.10*shk(f,[hit]+list(range(217,232,2)),1,.7)); MAG.scale=(k_*(1+.0),k_,k_); MAG.rotation_euler=(0,R(8*math.sin(f*.22)+ (90*(1-ss(186,hit,f)))),0); lids(MEY,min(blink(f,204,212),P([(186,1.3),(hit,.5),(200,.9),(214,.5),(218,1.4)],f)),gx=P([(196,-25),(204,25),(212,-20),(217,0)],f),low=1); MMO.scale=(P([(200,.055),(217,.085)],f),.03,P([(186,.05),(196,.014),(214,.014),(219,.07),(242,.045)],f))
            IT=NL[:9]+SC[:9]+[COIL]
            for i,e in enumerate(IT):
                show(e,True); a=i*2.4; r=math.sqrt((i+.8)/19); x0=V((-.05+.50*r*math.cos(a),y+.02*h(i),1.06+.13*r*math.sin(a)+.03*math.sin(f*.2+i*2))); 
                if abs(x0.x+.05)<.2: x0.x+=math.copysign(.22,x0.x+.05)
                an=h(i,3)*6.28; side=1 if i%2 else -1; tgt=MAG.matrix_basis@V((side*(.26+.10*(h(i,5)-.5)),-.15-.06*h(i,7),.40+.22*(h(i,6)-.4))); 
                if e is COIL: x0=V((.30,y,1.00)); tgt=MAG.matrix_basis@V((0,-.10,.44))
                t0=g0+.9*i; t=min(1,max(0,(f-t0)/3.2)); jig=.02*ss(210,217,f)*math.sin(f*2.5+i); e.location=x0.lerp(tgt,t*t)+V((jig,0,jig)); s=.55 if e is not COIL else .72; e.scale=(s,)*3; e.rotation_euler=(.3*math.sin(i),an+f*.02*(t==0)+5*t,.2) if t<1 else (.3,an+5,.2)
        PL.energy=0; hts=[hit]+list(range(219,236,2)); cam(P([(177,(1.6,-4.6,1.5)),(186,(.5,-3.0,1.30)),(212,(.02,-2.05,1.14)),(217,(.0,-1.95,1.12)),(222,(-.05,-2.25,1.14)),(242,(-.05,-1.85,1.12))],f),P([(177,(.35,0,1.25)),(186,(0,0,1.14)),(242,(-.05,0,1.09))],f),f,roll=P([(177,8),(195,-4),(217,3),(224,-6),(242,0)],f)+25*shk(f,hts,.05,.6),hh=.5)
    elif fi<=301:   # one wheel
        ch=289; j,hs=J(f,[ch],7); t=ss(243,264,f); wx=L(4.6,2.12,t)-.10*shk(f,[262],1,.2); bz=298; cow(f,pit=P([(243,0),(258,10),(272,16),(281,16),(286,24),(ch,8),(294,-10),(301,0)],f),hy=P([(243,-14),(266,-20),(272,-62),(280,-62),(284,-20),(301,-55)],f),hp=P([(243,4),(262,20),(271,0),(281,2),(285,20),(ch,0),(301,-6)],f),hr=P([(262,0),(273,12),(281,10),(285,0)],f),jaw=j,op=min(blink(f,269),P([(243,1.1),(262,1.3),(272,.55),(281,.5),(285,1.2),(ch+2,.3),(296,1.4)],f)),gx=P([(243,25),(264,10),(272,0),(281,0),(284,15)],f),gz=P([(262,-20),(272,0),(301,-22)],f),ear=P([(262,0),(265,-20),(272,10)],f),tail=26*math.sin(f*.4),hs=hs,low=1,bl=neck(f,290,8,.26,.30)+[(( .05,-.12,1.02),.42,boing(f,bz,.20))],sq=1+.04*shk(f,[ch,bz],1,.3),bell=15*math.sin(f*.5))
        e,s_=FW[0]
        if f<281: show(e,True); e.location=(wx,-.42,.36+.10*abs(math.sin(f*.55))*(1-t)+.03*(f>262)*abs(shk(f,[262],1,.2))); s_.rotation_euler=(0,-(L(4.6,2.12,t)-2.12)/.36,0); e.rotation_euler=(0,0,0); e.scale=(1,)*3
        else: feed(e,f,281,ch,(2.12,-.42,.36),.5,1,(0,0,-60),1.5,.45)
        cam(P([(243,(3.0,-5.6,1.15)),(264,(2.7,-5.0,1.05)),(273,(2.15,-3.9,1.35)),(281,(2.1,-3.7,1.35)),(290,(2.2,-4.4,1.30)),(301,(1.6,-4.6,1.30))],f),P([(243,(1.7,0,1.05)),(264,(1.6,0,1.05)),(273,(1.35,0,1.32)),(290,(1.10,0,1.30)),(301,(.65,0,1.22))],f),f,roll=P([(264,0),(273,-6),(282,-6),(ch,5),(301,0)],f)+36*shk(f,[ch]))
    elif fi<=337:   # two
        CH=[324,329]; j,hs=J(f,CH,7); cow(f,pit=P([(302,-4),(312,-10),(321,4),(324,12),(326,-2),(329,12),(337,-6)],f),hy=P([(302,-70),(320,-78),(337,-72)],f),hp=P([(302,-6),(318,-12),(324,10),(329,10),(337,-6)],f),hr=P([(302,-14),(310,14),(318,-10),(324,10),(329,-12),(337,0)],f),jaw=max(j,P([(302,.9),(308,.3),(312,.95),(318,.4),(321,.2)],f)),op=P([(302,1.4),(320,1.45),(326,.4),(332,1.4)],f),gx=P([(302,25),(308,-25),(314,25),(320,-20),(330,0)],f),ear=20*math.sin(f*.9),tail=40*math.sin(f*.6),hs=hs,low=1,tongue=P([(302,1),(320,1.4)],f),bl=neck(f,325,6,.24,.28)+neck(f,330,6,.24,.28)+[((.05,-.12,1.02),.45,.20+boing(f,334,.08)),((-.45,-.12,1.12),.40,boing(f,334,.2))],sq=1+.05*shk(f,CH+[334],1,.3))
        for i,(c,x) in enumerate(zip(CH,(2.35,.10))):
            e,s_=FW[i]; bn=abs(math.sin((f-302)*.42+i*1.2)); 
            if f<c-6: show(e,True); e.location=(x+(-.0),-1.05,.36+.55*bn+(2.2*(1-ss(299,305,f)))); e.rotation_euler=(0,0,R(70 if i==0 else -70)+.4*math.sin(f*.3)); s_.rotation_euler=(0,f*.5*(1-2*i),0); e.scale=(1,1,1-.12*(bn<.2))
            else: feed(e,f,c-6,c,(x,-1.05,.6),.5,1,(0,0,60),1.4,.45)
        cam(P([(302,(1.5,-5.6,1.05)),(320,(1.45,-4.9,1.15)),(330,(1.4,-4.2,1.35)),(337,(1.3,-4.5,1.3))],f),P([(302,(1.15,0,1.15)),(337,(.95,0,1.30))],f),f,roll=P([(302,8),(318,-6),(326,6),(337,-3)],f)+40*shk(f,CH))
    elif fi<=364:   # four
        CH=[354,357,360,363]; j,hs=J(f,CH,7); cow(f,pit=P([(338,-12),(348,-6),(354,10),(355.5,-4),(357,10),(358.5,-4),(360,10),(361.5,-4),(363,10)],f),hy=P([(338,-50),(350,-60),(354,-40),(357,-75),(360,-45),(363,-80)],f),hp=P([(338,-10),(352,-14),(354,8)],f),hr=P([(338,10),(344,-12),(350,12),(354,-10),(357,14),(360,-14),(363,14)],f),jaw=max(j,P([(338,1.0),(342,.4),(346,1.1),(350,.5)],f)),op=1.45,gx=30*math.sin(f*1.3),gz=20*math.cos(f*1.3),ear=26*math.sin(f*1.3),tail=60*math.sin(f*.9),hs=max(hs,.95),low=1,tongue=1.2,bl=sum([neck(f,c+1,5,.24,.28) for c in CH],[])+[((.05+.1*math.sin(f*.9),-.12,1.02),.45,.25),((-.45,-.12,1.12+.1*math.sin(f*.8)),.42,.22+.03*math.sin(f*1.4))],pos=(*tremble(f,.012),0))
        ST_=[(3.4,-1.3,.36),(-.9,-1.9,.5),(2.2,-1.6,3.1),(.2,-1.7,2.9)]
        for i,(c,(e,s_)) in enumerate(zip(CH,FW)):
            u=ss(336+i,349+i,f); a0=V(ST_[i]); a1=V((1.25+1.05*math.cos(f*.32+i*1.571),-1.0,1.35+.95*math.sin(f*.32+i*1.571)))
            if f<c-4: show(e,True); e.location=a0.lerp(a1,u); e.scale=(.85,)*3; e.rotation_euler=(0,0,R(20*math.sin(f*.2+i))); s_.rotation_euler=(0,f*.9,0)
            else:
                b=c-4; feed(e,f,b,c,V((1.25+1.05*math.cos(b*.32+i*1.571),-1.0,1.35+.95*math.sin(b*.32+i*1.571))),.0,.85,(0,0,40),1.2,.5)
        cam(P([(338,(1.7,-5.4,1.5)),(352,(1.6,-4.4,1.5)),(364,(1.55,-3.6,1.5))],f),(1.18,0,1.40),f,roll=P([(338,-10),(364,14)],f)+40*shk(f,CH))
    elif fi<=401:   # the engine
        ch=391; j,hs=J(f,[ch],11); pop=366; hs=1+(hs-1)*(2.2 if f<ch else 1.4); dz=-.30+(.30+.22)*math.exp(-max(0,f-pop)*.22)*abs(math.cos((f-pop)*.42)) if f>=pop else 0; er=ss(400,401,f); A=ss(392,401,f)
        cow(f,pos=(*tremble(f,.02*A),dz),pit=P([(365,0),(372,-6),(380,-16),(388,-20),(ch,12),(396,-6),(401,-12)],f),hy=P([(365,-60),(371,-70),(376,-30),(388,-26),(401,-50)],f),hp=P([(365,10),(371,20),(377,-10),(388,-20),(ch,12),(401,-8)],f),jaw=j,op=P([(365,1.3),(371,.8),(376,1.45),(ch-1,1.4),(ch+2,.2),(398,1.5)],f),gx=P([(365,0),(376,12),(401,-6)],f),gz=P([(365,-24),(372,-24),(377,20),(388,14),(401,-20)],f),ear=P([(365,-24),(377,-10),(401,-30)],f),legs=f<pop,hs=hs,low=1,bl=neck(f,393,8,.46,.36)+[((.10,-.12,1.04),.46,.18+boing(f,400,.2)),((-.42,-.12,1.12),.42,.18)],tail=30*math.sin(f*.7))
        if f>=pop: wheels4(f,pop=pop)
        if 366<=f<381: cloud(SMK,f,366,34,lambda b,i:((.56,-.66)[i%2]+(h(i)-.5)*.3,(-.42,.42)[(i//2)%2],.22),lambda i:((h(i,1)-.5)*4.4,-1.8*h(i,2)*(1 if (i//2)%2==0 else -1),1.2*h(i,3)),life=13,grow=(.07,.20),rate=.05)
        if f<ch:
            show(ENG,True); s=ss(366,379,f); E0=V((2.35,-.35,L(4.6,2.0,s)-.12*shk(f,[379],1,.25))); m=mp(0,-.30,-.42); t=ss(ch-8,ch-.4,f)**1.2; w_=mp(0,-1.2,-.6); ENG.location=E0*(1-t)**2+w_*2*t*(1-t)+m*t*t; k_=1.0*L(1,.45,ss(.35,1,t)); ENG.scale=(k_,)*3; ENG.rotation_euler=(R(10+4*math.sin(f*.4)),R(5*math.sin(f*.33)-20*t),R(-35)); FAN.rotation_euler=(f*.9,0,0); [show(c_,t<.05) for c_ in CHN]
        cam(P([(365,(2.7,-6.0,1.00)),(378,(2.9,-5.6,1.15)),(388,(2.4,-4.2,1.45)),(394,(2.3,-4.7,1.35)),(401,(1.7,-5.0,1.20))],f),P([(365,(.75,0,1.05)),(378,(1.55,0,1.62)),(388,(1.55,0,1.66)),(401,(.55,0,1.15))],f),f,roll=P([(365,-6),(378,5),(388,-8),(ch,8),(401,0)],f)+60*shk(f,[ch,400]))
    elif fi<=457:   # held on fast-forward
        CU=[402,411,421,429,439,446,451,458]; n=max(i for i,c in enumerate(CU) if fi>=c); a,b=CU[n],CU[n+1]; ch=b-2; j,hs=J(f,[ch],b-a); big=(f-402)/55; tw=(f-402)
        SUN.rotation_euler=(V((0,0,0))-V((3.6*math.cos(tw*.55+4.0),-3.0,2.6+1.4*math.sin(tw*.55)))).to_track_quat('-Z','Y').to_euler()
        hy=(-55,-85,-30,-100,-45,-20,-60)[n]; cow(f,pos=(*tremble(f,.015+.02*big),-.30+.05*abs(math.sin(f*1.4))),pit=P([(a,-10),(ch-1,-14),(ch,14),(b,-4)],f),hy=hy+10*math.sin(f*1.1),hp=P([(a,-10),(ch-1,-16),(ch,12)],f),hr=14*math.sin(f*1.5+n),jaw=j,op=1.3+.2*math.sin(f*2),gx=30*math.sin(f*2.1),gz=25*math.cos(f*1.7),ear=30*math.sin(f*1.7),tail=70*math.sin(f*1.3),legs=False,hs=1+(hs-1)*(2.6 if n>=5 else 1.8),low=1,bl=neck(f,a,4,.34,.32)*(n>0)+[(BEL,.62,.18+.42*big+.05*math.sin(f*2.2))],tongue=1); wheels4(f,spin=f*1.3)
        r0=a; TY=[FW[0][0],FW[1][0],STV,ENG,CAC,None,None][n]; ST_=[(3.0,-1.0,.5),(-.4,-1.8,1.0),(1.6,-1.7,1.9),(2.4,-1.4,3.2),(2.7,-1.2,.6),0,0][n]
        if TY: feed(TY,f,r0,ch,ST_,.3,(1,1,.9,.95,1.3)[n],(200,160*(1 if n%2 else -1),200),1.5,.35)
        if n==1: feed(FW[2][0],f,a,ch,(2.9,-1.4,2.6),.0,1,(100,200,90),1.5,.4)
        if n==3: [show(c_,False) for c_ in CHN]
        if n==5:   # the whole diner
            t=(f-a)/(ch-a); show(DN,f<ch); m=mp(0,-.4,-.2); DN.location=V((-2.6,8.6,0)).lerp(m,min(1,t)**1.6); DN.scale=(L(1,.05,min(1,t)**.6),)*3; DN.rotation_euler=(0,R(70*t),R(40*t))
        elif n<5: DN.location=(-2.6,8.6,0); DN.scale=(1,)*3; DN.rotation_euler=(0,0,0)
        if n==6:
            for i,e in enumerate([CONE,CAN,PLUG,FW[0][0],FW[1][0],CAC]+NL+SC): feed(e,f,a-1+.12*i,ch+.3,(1.3+3.2*math.cos(i*2.4),-1.2-1.0*h(i),1.4+2.2*math.sin(i*2.4)),.0,1.1,(300,200*h(i),100),1.2,.35)
        C=[((2.6,-3.6,1.2),(1.15,0,1.4)),((.9,-4.2,1.7),(1.05,0,1.4)),((2.6,-4.6,1.4),(1.35,0,1.25)),((1.2,-3.8,1.0),(1.1,0,1.65)),((2.7,-3.2,1.7),(1.25,0,1.5)),((2.9,-4.8,1.3),(.75,0,1.75)),((1.5,-3.0,1.4),(1.15,0,1.5))][n]; z_=ss(a,b,f); cam(V(C[0]).lerp(V(C[1]),.18*z_),C[1],f,roll=(-14,12,-10,16,-18,10,-6)[n]*(1-1.6*z_)+50*shk(f,[ch]),hh=2)
    elif fi<=511:   # about to blow
        fz=min(f,497) if fi>=497 else f; dead=fi>=497; k_=ss(458,496,fz); sw=.60+.22*k_; A=0 if dead else .02+.07*k_; bw=[(BEL,.66,sw+.05*k_*math.sin(fz*2.4)*(not dead)),((.25,-.2,1.2),.36,.10*k_*math.sin(fz*1.9)*(not dead)),((-.5,-.2,1.0),.36,.10*k_*math.sin(fz*2.3+2)*(not dead))]
        cow(f,pos=(*tremble(f,A),-.30+(.0 if dead else .06*k_*abs(math.sin(f*1.5)))),pit=-14 if dead else P([(458,-8),(496,-24)],f)+6*k_*math.sin(f*1.7),hy=-82 if dead else -62+12*k_*math.sin(f*1.3),hp=0 if dead else -6,hr=0 if dead else 16*k_*math.sin(f*2.1),jaw=.0 if dead else P([(458,.2),(464,.6),(470,.2),(475,.8),(496,1.4)],f),op=min(blink(f,504,508),.95) if dead else 1.45,gx=0 if dead else 34*math.sin(f*2.3),gz=0 if dead else 34*math.cos(f*2.3),ear=0 if dead else 34*math.sin(f*1.9),tail=0 if dead else 80*math.sin(f*1.9),legs=False,hs=1 if dead else 1+.14*k_*math.sin(f*2.7),low=1,bl=bw,bell=0 if dead else 60*math.sin(f*1.9),tongue=0); wheels4(f,spin=0 if dead else f*2)
        if not dead:
            for sd in(0,1):   # steam from the ears
                for i in range(17): o=SMK[i+sd*17]; per=9; t=((f+i*per/17)%per)/per; ea=headM()@V(((-.42,.42)[sd],.05,.10)); d=V(((-1,1)[sd]*.0,-.1,.8))+(headM().to_3x3()@V(((-1,1)[sd],0,.25))).normalized()*1.0; show(o,k_>.05); o.location=ea+d*t*1.1+V((h(i)-.5,h(i,1)-.5,h(i,2)-.5))*.22*t; o.scale=(max(.001,(.03+.17*t)*(1-t**4)*min(1,k_*4)),)*3
        ST=[479,482,485,487,489,491,493,495]; q=sum(fi>=s for s in ST)
        if dead: tw_=(f-497)/15; show(TWD,True); TWD.location=(L(-3.2,3.2,tw_),-1.9,.27+.16*abs(math.sin(tw_*9))); TWD.rotation_euler=(0,tw_*14,.4)
        if dead: cam((.35,-9.2,1.7),(.30,0,1.35),f,hh=0)
        elif q==0: cam(P([(458,(2.0,-6.0,1.3)),(478,(1.3,-4.6,1.4))],f),P([(458,(.4,0,1.2)),(478,(.75,0,1.35))],f),f,roll=P([(458,-8),(478,8)],f)+3*k_*math.sin(f*2.2),hh=2)
        else:
            hd_=HEAD.location; V_=[((1.5,-4.0,1.5),(1.0,0,1.5)),((-.2,-3.3,1.1),(-.05,0,1.1)),((1.35,-2.6,1.7),hd_),((.2,-2.5,.9),(-.1,0,1.0)),((1.5,-2.1,1.75),hd_),((-.5,-2.4,1.2),(-.3,0,1.1)),((1.4,-1.75,1.8),hd_+V((0,0,.05))),((.5,-2.2,1.1),(.2,0,1.1)),((1.35,-1.5,1.85),hd_+V((0,0,.1))),((0,-2.0,1.1),(0,0,1.1)),((1.3,-1.25,1.88),hd_+V((0,0,.12)))][q-1]; cam(V_[0],V_[1],f,roll=(10,-14,12,-16,14,-18,16,-20,18,-20,0)[q-1]+4*math.sin(f*2.3),hh=2)
    elif fi<=592:   # MOOGATTI
        base_state(cowon=False,car=True); [show(o,False) for o in PROPS]; show(DN,False); t=(f-512)/24; la=575; tl=max(0,(f-la)/24); x=.5*30*tl*tl; sq=ss(566,574,f)*(1-ss(575,579,f)); po=spring(t,17,.30); rv=ss(548,556,f)*(1-ss(575,579,f)); hop=max(0,1.5*math.sin(math.pi*min(1,t/.55))) if t<.55 else 0; CARR.location=(-.35+x,0,hop); CARR.rotation_euler=(R(20*math.sin(t*9)*math.exp(-t*4)),R(-22*math.sin(math.pi*min(1,t/.55))),R(360*ss(0,.55,t))); s=max(.05,po); CARR.scale=(s,s,s); lift=3.8*ss(574,577,f)*(1-ss(582,592,f)); q=max(0,t-.55); CB.location=(-.09*sq,0,(-.10*math.exp(-q*6)*math.cos(q*22) if q>0 else 0)-.035*sq+rv*.012*math.sin(f*2.6)); CB.rotation_euler=(rv*R(1.2)*math.sin(f*2.1),R(-lift*.9-1.8*sq),0)
        for i,(e,s_) in enumerate(VW): s_.rotation_euler=(0,x/.38+(6*max(0,f-552)*.35*(1 if i>1 else 0) if f<la else 0),0)
        FC.rotation_euler=(0,0,R(90)); lids(CEY,min(blink(f,536),P([(512,1.35),(530,1.2),(546,.9),(560,.45),(573,.42),(576,1.4)],f)),gx=P([(512,-26),(546,-26),(556,-12),(566,0)],f)); mzc.scale=(1,1,1+.05*rv*math.sin(f*2)); mo=P([(512,1.5),(536,1.3),(540,.35),(543,1.6),(554,1.4),(557,.5),(561,1.25),(592,1.5)],f); carmouth(mo+.10*math.sin(f*2.2)); w_=22*math.sin(f*1.1); CE[0].rotation_euler=(0,R(-12+w_*.5),R(24+40*ss(575,583,f))); CE[1].rotation_euler=(0,R(12-w_*.5),R(-24-40*ss(575,583,f))); CT.rotation_euler=(R(34*math.sin(f*.9)),R(30*ss(575,583,f)),0)
        bl=max(rv*(1 if int(f/2)%2 else .45),ss(574,576,f)*1.9,.9*(t<.6))
        for i,e in enumerate(XF): show(e,bl>.05); q=bl*(1+.3*math.sin(f*1.9+i*2)); e.scale=(max(.01,1.5*q),1.25,1.25)
        if f<548:
            for i,o in enumerate(SMK): a=i*2.4; u=t/1.15; d=.4+3.0*(1-math.exp(-4.2*t)); show(o,u<1); r=.55+.6*h(i,3); o.location=(-.05+1.25*r*d*math.cos(a),-.25+.8*r*d*math.sin(a),(.25+1.5*h(i,4))*(.6+.7*t)); o.scale=(max(.001,.62*(.6+.7*h(i,6))*(1-ss(.10,1.0,u))),)*3
            for i,e in enumerate(NL+SC): u=t/.9; show(e,u<1); a=i*2.4; e.location=(4.6*t*math.cos(a),-.6-1.6*t,1.2+4.0*t*abs(math.sin(a))+1.5*t-5*t*t); e.rotation_euler=(t*14+i,t*11,i); e.scale=(1.6,)*3
        else: cloud(SMK,f,556,40,lambda b,i:(-1.95+(.5*30*(max(0,(b-la)/24))**2),(-.76,.76)[i%2],.10),lambda i:(-3.0-1.8*h(i),(h(i,1)-.5)*1.6,.9*h(i,2)),life=24,grow=(.12,.50),rate=.62)
        tgt=V(P([(512,(.2,0,1.35)),(526,(.95,0,1.18)),(570,(1.25,0,1.05))],f))+V((x*.92,0,0)); cam(P([(512,(3.6,-4.8,1.5)),(520,(5.0,-4.4,1.3)),(541,(5.2,-3.6,.95)),(544,(4.5,-2.7,.85)),(560,(5.1,-3.3,.70)),(574,(4.6,-2.7,.62)),(592,(5.6,-2.4,1.0))],f),tgt,f,roll=P([(512,-16),(524,6),(541,0),(544,-7),(574,5),(592,-9)],f)+rv*1.2*math.sin(f*2.3)+80*shk(f,[512,525],.06,.2),lens=P([(512,30),(541,40),(544,38),(574,40),(584,36),(592,44)],f),hh=1.5)
    else:           # she comes back for one thing
        base_state(cowon=False,car=True); [show(o,False) for o in PROPS]; show(DN,False); u=ss(596,611,f)**.62 if f>596 else 0; q=max(0,(f-610)/24); CARR.location=(L(-14,-.55,u),L(1.2,0,u),0); CARR.scale=(1,)*3; CARR.rotation_euler=(0,0,R(38*(1-u)*1.0+5*math.exp(-q*7)*math.sin(q*24))); bp=ss(614,616,f)*(1-ss(622,624,f)); CB.rotation_euler=(R(7*(1-u)),R(4*u*(1-ss(610,613,f))-1.2*math.exp(-q*6)*math.sin(q*22)*(q>0)),0); CB.location=(0,0,.02*bp*math.sin(f*2.8))
        for i,(e,s_) in enumerate(VW): s_.rotation_euler=(0,-CARR.location.x/.38,0)
        FC.rotation_euler=(0,0,R(90)); lids(CEY,min(blink(f,628),P([(596,1.3),(611,.95),(614,.5),(616,.25),(622,.25),(625,1.2)],f)),gx=-14); mzc.scale=(1+.05*bp*math.sin(f*2.8),1,1+.10*bp); mo=P([(611,.1),(613,0),(615,1.6),(621,1.4),(624,.1)],f); carmouth(mo); CE[0].rotation_euler=(0,R(-12+25*bp*math.sin(f*2)),R(24)); CE[1].rotation_euler=(0,R(12-25*bp*math.sin(f*2)),R(-24)); CT.rotation_euler=(0,0,0); [show(e,False) for e in XF]
        cloud(SMK,f,598,40,lambda b,i:(L(-14,-.55,ss(596,611,b)**.62 if b>596 else 0)+(1.42 if i%2 else -1.42),(-.8,.8)[(i//2)%2],.12),lambda i:(-.8*h(i),(h(i,1)-.5)*1.2-.3,.9*h(i,2)),life=20,grow=(.10,.42),rate=.36)
        m=CARR.matrix_basis@V((2.42,0,.33))
        if f>=614: cloud(GAS,f,614.5,24,lambda b,i:m,lambda i:(2.2+1.4*h(i),-1.0-2.4*h(i,1),1.1*(h(i,2)-.5)),life=11,grow=(.05,.22),rate=.30,drag=2.0)
        e=NL[0]; 
        if f>=621: t=(f-621)/24; show(e,True); e.location=m+V((3.9*t,-3.1*t,2.9*t-6.2*t*t+.05)); e.rotation_euler=(t*30,t*22,0); e.scale=(2.0,)*3
        cam(P([(593,(5.3,-3.6,.95)),(612,(5.1,-3.5,.95)),(616,(4.6,-3.0,.85)),(630,(4.9,-3.2,.85))],f),P([(593,(1.1,0,.95)),(630,(1.35,0,.86))],f),f,roll=P([(593,-6),(610,4),(616,-5),(630,0)],f)+50*shk(f,[610],.05,.25)+1.5*bp*math.sin(f*2.5),lens=42)
MB_=[]
