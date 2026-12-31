import sys; sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','scripts')); from story_reel import render
O='/mnt/user-data/outputs/renders/no music/'; C='/root/thrift-work/clips/'
c=lambda a,d,src,text,*snd:dict(a=a,d=d,src=src,text=text,snd=list(snd))
G=("Comment your guess before I show you 👇",1.4,4.4)
if 'a' in sys.argv[1]: print(render(O+'Glass server Instagram reel no music.mp4',C+'tt_u.mp4',[
 c(1.0,1.7,.75,"Goodwill wanted $13 for this 😬",('cloth',0,-11),('glass',.5,-13)),
 dict(scan=True,a=.1,d=3.5,box=[40,300,1040,1500],name='Glass server, tarnished',value='$10–15',reveal=1.4,lines=[("Is it even worth that? Scan it",0,1.4),("So… barely what they're asking 💀",1.4,9)]),
 c(1.82,1.3,.5,"Bought it anyway",('cloth',0,-13),('coins',.35,-9)),
 c(3.42,1.4,.9,"because look at those rims",('peel',.2,-9)),
 c(14.9,1.4,1.3,"First, clean the glass",('cloth',0,-14)),
 c(18.1,1.1,.9,"scrub, scrub, scrub",('peel',.1,-13)),
 c(33.0,1.4,1.3,"Then polish off the black",('peel',.1,-14)),
 c(48.7,1.4,1.3,"Rinse… and wait for it",('drip',.1,-9),('drip',.7,-12)),
 dict(meme='gosling_water',d=.9,text="hold on 👀"),
 c(50.05,1.9,1.1,"Look at that SHINE 😍",('chime',.05,-8)),
 c(60.5,1.5,1.1,"and now it holds eggs 🥚",('glass',.2,-11)),
 dict(scan=True,a=62.95,d=7.2,box=[50,480,1030,1300],name='Glass server, polished',value='$35–55',reveal=4.6,hidden=True,lines=[("Same server. Second scan…",0,1.4),G,("Paid $13. Worth up to $55 🤯",4.6,9)]),
 ],"Would you have paid $13 for it?",610))
if 'b' in sys.argv[1]: print(render(O+'Sugar bowl Instagram reel no music.mp4',C+'tt_v.mp4',[
 c(0,1.6,1.3,"He paid $5 for this…",('cloth',0,-11),('glass',.6,-15)),
 c(56.75,1.6,.75,"…and threw it in the TRASH 😳",('wood',.6,-3),('coins',.66,-12)),
 c(2.2,1.3,.9,"Here's what happened",('cloth',0,-13)),
 c(4.85,1.0,.65,"$5 at Goodwill",('coins',.3,-9)),
 c(16.9,1.5,1.4,"First he tried silver cream",('peel',.1,-12)),
 c(28.0,1.2,1.2,"then a toothbrush",('peel',.1,-12)),
 c(34.3,1.4,1.3,"Rinsed it… still black",('drip',.1,-9),('drip',.6,-12)),
 c(41.0,1.5,1.4,"So it got a cleaning bath",('drip',.1,-9),('drip',.8,-11)),
 c(42.6,1.3,.8,"STILL black 💀",('wood',.1,-9)),
 c(46.1,1.3,1.2,"One last scrub… nope",('cloth',0,-13)),
 dict(meme='praying_bw',d=1.0,text="he really tried 🙏"),
 c(55.8,1.3,.85,"So into the bin it went",('cloth',0,-10)),
 dict(scan=True,a=6.6,d=7.2,box=[90,620,1000,1270],name='Silver plate sugar bowl',value='$15–25',reveal=4.6,hidden=True,lines=[("But what was it worth?",0,1.4),G,("Worth 3x what he paid, at least 🤦",4.6,9)]),
 ],"Would you have saved it?",660))
