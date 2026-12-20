import sys; sys.path.insert(0,'.')
from lib import *
DATE="सोमवार, २१ डिसेंबर २०२६"

def fullphoto_canvas():
    """Tall photo shown whole, centred; sides filled with blurred, darker copy."""
    bg=graded((W*S,H*S)).filter(ImageFilter.GaussianBlur(s(30)))
    bg=Image.blend(bg,Image.new('RGB',bg.size,(10,28,16)),0.5).convert('RGBA')
    fg=graded((W*S,H*S),fit=False)
    x=(W*S-fg.width)//2
    sh=Image.new('RGBA',(fg.width+s(80),fg.height),(0,0,0,0)); ImageDraw.Draw(sh).rectangle([s(40),0,fg.width+s(40),fg.height],fill=(0,0,0,170))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(20))),(x-s(40),0)); bg.paste(fg,(x,0)); return bg

def brush_text(img,cy,l1,l2,w=960,h=250,seed=3,f1=60,f2=42,c2=RED):
    b=brush(s(w),s(h),seed=seed); x=(img.width-b.width)//2; y=cy-b.height//2
    sh=b.copy(); sh.putalpha(b.getchannel('A').point(lambda v:int(v*0.35))); sh=sh.filter(ImageFilter.GaussianBlur(s(6)))
    img.alpha_composite(Image.merge('RGBA',(*Image.new('RGB',sh.size,(0,0,0)).split(),sh.getchannel('A'))),(x+s(6),y+s(10)))
    img.alpha_composite(b,(x,y)); d=ImageDraw.Draw(img)
    d.text((img.width//2,y+b.height*0.40),l1,font=F(800,f1),fill=BLK,anchor='mm')
    d.text((img.width//2,y+b.height*0.73),l2,font=F(800,f2),fill=c2,anchor='mm')

def date_chip(img,y,txt=DATE):
    d=ImageDraw.Draw(img); f=F(700,26); tw=d.textlength(txt,font=f)
    d.rounded_rectangle([img.width/2-tw/2-s(26),y,img.width/2+tw/2+s(26),y+s(52)],radius=s(26),fill=DG2+(235,),outline=GOLD,width=s(2))
    d.text((img.width/2,y+s(26)),txt,font=f,fill=GOLD,anchor='mm')

def watermark(img,y):
    ImageDraw.Draw(img).text((img.width//2,y),"@waghagro",font=F(700,32),fill=(255,255,255,150),anchor='mm')

# 1. Classic brush top (his style, upgraded)
img=fullphoto_canvas(); fade_bottom(img,s(260))
brush_text(img,s(250),"दर्जात कोणतीही तडजोड नाही!","Quality First. Quality Always.")
date_chip(img,s(395)); logo(img); watermark(img,s(H-86)); footer(img); save(img,'1.png')

# 2. Brush at bottom: DNA line
img=Image.new('RGBA',(W*S,H*S)); img.paste(vignette(graded((W*S,H*S),focus=(0.5,0.45)),0.4),(0,0)); fade_bottom(img,s(560),235)
d=ImageDraw.Draw(img)
d.text((s(60),s(70)),"आजची पॅकिंग",font=F(800,44),fill=(255,255,255))
d.text((s(62),s(128)),DATE,font=F(700,26),fill=GOLD)
brush_text(img,s(1040),"क्वालिटी पॅकिंग हाच आमचा DNA","Quality Packing is our DNA",w=1000,h=240,seed=7,f1=54,f2=40)
d=ImageDraw.Draw(img); d.text((W*S//2,s(1192)),"प्रत्येक बॉक्स, प्रत्येक दिवस, एकच दर्जा.",font=F(700,30),fill=(240,240,232),anchor='mm')
logo(img); footer(img); save(img,'2.png')

# 3. Split: photo left, green panel right
img=Image.new('RGBA',(W*S,H*S),DG+(255,))
ph=graded((s(540),H*S),focus=(0.5,0.4)); img.paste(ph,(0,0))
d=ImageDraw.Draw(img); d.rectangle([s(540),0,s(546),H*S],fill=GOLD)
px=s(600)
logo(img,h=120,x=s(W-30)-int(Image.open(f'{T}/logo.png').width*s(120)/Image.open(f'{T}/logo.png').height),y=s(40))
d=ImageDraw.Draw(img)
d.text((px,s(270)),"आजची पॅकिंग",font=F(700,30),fill=GOLD)
y=s(320)
for t_,c in [("दर्जात",CREAM),("कोणतीही",CREAM),("तडजोड",CREAM),("नाही!",GOLD)]:
    d.text((px,y),t_,font=F(800,76),fill=c); y+=s(92)
y+=s(20); d.rectangle([px,y,px+s(80),y+s(5)],fill=GOLD); y+=s(34)
d.text((px,y),"Quality First.",font=F(800,40),fill=CREAM); y+=s(52)
d.text((px,y),"Quality Always.",font=F(800,40),fill=GOLD); y+=s(80)
for line in ["निवडक घड","काळजीपूर्वक हाताळणी","निर्यात दर्जाची पॅकिंग"]:
    d.ellipse([px,y+s(14),px+s(14),y+s(28)],fill=GOLD); d.text((px+s(30),y),line,font=F(700,30),fill=(215,232,220)); y+=s(52)
d.text((px,s(H-110)),DATE,font=F(700,24),fill=GOLD)
footer(img,(200,222,206)); save(img,'3.png')

# 4. Big typography over full-bleed photo
img=Image.new('RGBA',(W*S,H*S)); img.paste(vignette(graded((W*S,H*S),focus=(0.5,0.55)),0.5),(0,0))
top=Image.new('L',(1,s(620)))
for y in range(s(620)): top.putpixel((0,y),int(225*(1-y/s(620))**1.3))
img.alpha_composite(Image.merge('RGBA',(*Image.new('RGB',(W*S,s(620)),(6,18,10)).split(),top.resize((W*S,s(620))))),(0,0))
fade_bottom(img,s(240))
d=ImageDraw.Draw(img)
d.text((s(60),s(150)),"Quality First.",font=F(800,96),fill=(255,255,255))
d.text((s(60),s(262)),"Quality Always.",font=F(800,96),fill=GOLD)
d.rectangle([s(64),s(392),s(200),s(398)],fill=GOLD)
d.text((s(60),s(420)),"दर्जेदार पॅकिंग हीच वाघ ॲग्रोची ओळख",font=F(700,36),fill=(240,240,232))
d.text((s(60),s(474)),"आजची पॅकिंग • "+DATE,font=F(400,26),fill=(210,220,212))
logo(img); watermark(img,s(H-86)); footer(img); save(img,'4.png')

# 5. Seal badge
img=fullphoto_canvas(); fade_bottom(img,s(300))
d=ImageDraw.Draw(img)
cx,cy,R=s(W-200),s(H-330),s(150)
seal=Image.new('RGBA',(2*R+s(40),2*R+s(40)),(0,0,0,0)); sd=ImageDraw.Draw(seal); c=seal.width//2
sd.ellipse([s(20)+s(6),s(20)+s(10),seal.width-s(20)+s(6),seal.height-s(20)+s(10)],fill=(0,0,0,90))
seal=seal.filter(ImageFilter.GaussianBlur(s(6))); sd=ImageDraw.Draw(seal)
sd.ellipse([s(20),s(20),seal.width-s(20),seal.height-s(20)],fill=DG2+(250,),outline=GOLD,width=s(5))
sd.ellipse([s(44),s(44),seal.width-s(44),seal.height-s(44)],outline=GOLD,width=s(2))
txt="QUALITY FIRST • QUALITY ALWAYS • "; ff=F(800,22); n=len(txt)
for i,ch in enumerate(txt):
    ang=-90+i*360/n; r=R-s(38)
    gl=Image.new('RGBA',(s(40),s(40)),(0,0,0,0)); ImageDraw.Draw(gl).text((s(20),s(20)),ch,font=ff,fill=GOLD,anchor='mm')
    gl=gl.rotate(-ang-90,resample=Image.BICUBIC)
    x=c+r*math.cos(math.radians(ang)); y=c+r*math.sin(math.radians(ang))
    seal.alpha_composite(gl,(int(x-s(20)),int(y-s(20))))
sd=ImageDraw.Draw(seal)
sd.text((c,c-s(30)),"दर्जा",font=F(800,40),fill=CREAM,anchor='mm')
sd.text((c,c+s(18)),"हाच आमचा",font=F(700,24),fill=CREAM,anchor='mm')
sd.text((c,c+s(58)),"DNA",font=F(800,44),fill=GOLD,anchor='mm')
img.alpha_composite(seal,(cx-seal.width//2,cy-seal.height//2))
d=ImageDraw.Draw(img)
d.text((s(60),s(H-170)),"आजची निर्यात दर्जाची पॅकिंग",font=F(800,40),fill=(255,255,255),anchor='lm')
d.text((s(60),s(H-118)),DATE,font=F(700,26),fill=GOLD,anchor='lm')
logo(img); footer(img); save(img,'5.png')

# 6. Polaroid diary
img=Image.new('RGBA',(W*S,H*S),DG+(255,))
tex=np.random.default_rng(1).random((H*S//8,W*S//8)).astype(np.float32); tex=cv2.resize(cv2.GaussianBlur(tex,(0,0),3),(W*S,H*S))
arr=np.asarray(img).astype(np.float32); arr[...,:3]*= (0.92+0.16*tex[...,None]); img=Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
pw,ph_=s(480),s(800)
pol=Image.new('RGBA',(pw+s(40),ph_+s(150)),(250,248,240,255))
pol.paste(graded((pw,ph_),focus=(0.5,0.45)),(s(20),s(20)))
pd=ImageDraw.Draw(pol); pd.text((pol.width//2,ph_+s(62)),"आजची पॅकिंग",font=F(800,40),fill=DG,anchor='mm')
pd.text((pol.width//2,ph_+s(110)),DATE,font=F(400,24),fill=(90,100,90),anchor='mm')
pol=pol.rotate(-4,expand=True,resample=Image.BICUBIC)
sh=Image.new('RGBA',pol.size,(0,0,0,0)); sh.putalpha(pol.getchannel('A').point(lambda v:int(v*0.5)))
sh=Image.merge('RGBA',(*Image.new('RGB',pol.size,(0,0,0)).split(),sh.getchannel('A'))).filter(ImageFilter.GaussianBlur(s(14)))
px,py=s(60),s(200); img.alpha_composite(sh,(px+s(14),py+s(20))); img.alpha_composite(pol,(px,py))
d=ImageDraw.Draw(img); rx=s(700)
d.text((rx,s(420)),"दर्जात",font=F(800,62),fill=CREAM); d.text((rx,s(498)),"तडजोड",font=F(800,62),fill=CREAM); d.text((rx,s(576)),"नाही!",font=F(800,62),fill=GOLD)
d.rectangle([rx,s(680),rx+s(70),s(685)],fill=GOLD)
d.text((rx,s(710)),"Quality First.",font=F(800,34),fill=CREAM); d.text((rx,s(756)),"Quality Always.",font=F(800,34),fill=GOLD)
d.text((rx,s(840)),"क्वालिटी पॅकिंग",font=F(700,30),fill=(210,228,214)); d.text((rx,s(882)),"हाच आमचा DNA",font=F(700,30),fill=(210,228,214))
logo(img); footer(img,(200,222,206)); save(img,'6.png')
print('done')
