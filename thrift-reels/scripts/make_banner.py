"""App Store style GET banner (FoodGauge funnel).
Usage: make_banner.py [icon.png] [out.png]  (default out: <skill>/brand/appstore_banner.png)
Then point compose.py at it with SFW_BANNER=out.png if not the default."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
SK=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K=os.path.join(SK,'kit','templates','fonts')+'/'; OUT=os.path.join(SK,'brand')+'/'
F=lambda n,s: ImageFont.truetype(K+n,s)
def placeholder_icon(S):
    im=Image.new('RGBA',(S*4,S*4),(0,0,0,0)); d=ImageDraw.Draw(im); s=S*4
    d.rounded_rectangle([0,0,s-1,s-1],radius=int(s*.225),fill='#121412')
    lime='#D4FF3A'; w=int(s*.07); a=int(s*.2); m=int(s*.2)
    for (x,y,dx,dy) in [(m,m,1,1),(s-m,m,-1,1),(m,s-m,1,-1),(s-m,s-m,-1,-1)]:
        d.line([(x,y),(x+dx*a,y)],fill=lime,width=w); d.line([(x,y),(x,y+dy*a)],fill=lime,width=w)
    f=F('BricolageGrotesque_800ExtraBold.ttf',int(s*.42)); d.text((s/2,s/2),'$',font=f,fill=lime,anchor='mm')
    return im.resize((S,S),Image.LANCZOS)
def icon(S):
    p=sys.argv[1] if len(sys.argv)>1 else ''
    if p and os.path.exists(p):
        im=Image.open(p).convert('RGBA').resize((S*4,S*4),Image.LANCZOS)
        mask=Image.new('L',im.size,0); ImageDraw.Draw(mask).rounded_rectangle([0,0,S*4-1,S*4-1],radius=int(S*4*.225),fill=255)
        im.putalpha(mask); return im.resize((S,S),Image.LANCZOS)
    return placeholder_icon(S)
# banner
W,H=1000,210; b=Image.new('RGBA',(W*2,H*2),(0,0,0,0)); d=ImageDraw.Draw(b)
d.rounded_rectangle([0,0,W*2-1,H*2-1],radius=56,fill=(255,255,255,250))
b=b.resize((W,H),Image.LANCZOS); d=ImageDraw.Draw(b)
ic=icon(150); b.alpha_composite(ic,(30,30))
d.text((205,44),'Scan For Worth: Worth Estimate',font=F('Inter_700Bold.ttf',38),fill='#111')
d.text((205,94),'Scan items, see what they sell for',font=F('Inter_400Regular.ttf',30),fill='#8a8a8e')
d.text((205,140),'Shopping · Free',font=F('Inter_600SemiBold.ttf',26),fill='#8a8a8e')
# GET pill
px,py,pw,ph=W-185,H-80,150,58
g=Image.new('RGBA',(pw*4,ph*4),(0,0,0,0)); ImageDraw.Draw(g).rounded_rectangle([0,0,pw*4-1,ph*4-1],radius=ph*2,fill='#0A84FF')
b.alpha_composite(g.resize((pw,ph),Image.LANCZOS),(px,py)); d.text((px+pw/2,py+ph/2),'GET',font=F('Inter_700Bold.ttf',30),fill='white',anchor='mm')
b.save(sys.argv[2] if len(sys.argv)>2 else OUT+'appstore_banner.png')
print('banner', 'real icon' if len(sys.argv)>1 and os.path.exists(sys.argv[1]) else 'placeholder icon')
