import sys, math, random
import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','packing'))
from lib import *
from PIL import Image, ImageDraw, ImageFilter
random.seed(11)
W2,H2=W*S,H*S
# 1. background: radial emerald glow
bg=Image.new('RGB',(W2,H2),(5,22,13))
gl=Image.new('L',(W2,H2),0); g=ImageDraw.Draw(gl)
cx,cy=W2//2,s(860)
for r in range(s(900),0,-s(6)): g.ellipse([cx-r,cy-r,cx+r,cy+r],fill=int(255*(1-r/s(900))**1.6))
img=Image.composite(Image.new('RGB',(W2,H2),(22,96,50)),bg,gl.filter(ImageFilter.GaussianBlur(s(40)))).convert('RGBA')
# 2. bokeh
bk=Image.new('RGBA',(W2,H2),(0,0,0,0)); b=ImageDraw.Draw(bk)
for _ in range(70):
    r=random.randint(s(6),s(34)); x=random.randint(0,W2); y=random.randint(s(250),H2-s(150))
    col=random.choice([(244,183,49),(255,214,120),(255,240,200),(124,184,62)])
    b.ellipse([x-r,y-r,x+r,y+r],fill=col+(random.randint(25,80),))
img.alpha_composite(bk.filter(ImageFilter.GaussianBlur(s(5))))
# 3. fireworks
def firework(cx,cy,R,col,n=36,seed=0):
    rr=random.Random(seed)
    lay=Image.new('RGBA',(W2,H2),(0,0,0,0)); d=ImageDraw.Draw(lay)
    for k in range(n):
        a=2*math.pi*k/n+rr.uniform(-0.05,0.05); L=R*rr.uniform(0.75,1.0)
        steps=14
        for j in range(steps):
            t0=0.25+0.75*j/steps; t1=0.25+0.75*(j+1)/steps
            x0,y0=cx+L*t0*math.cos(a),cy+L*t0*math.sin(a); x1,y1=cx+L*t1*math.cos(a),cy+L*t1*math.sin(a)
            al=int(255*(j/steps)**0.8); w=max(1,int(s(4)*(1-j/steps*0.6)))
            d.line([(x0,y0),(x1,y1)],fill=col+(al,),width=w)
        ex,ey=cx+L*math.cos(a),cy+L*math.sin(a); e=s(5)
        d.ellipse([ex-e,ey-e,ex+e,ey+e],fill=(255,250,230,255))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(s(9))))
    img.alpha_composite(lay)
firework(s(210),s(470),s(150),(255,196,70),32,1)
firework(s(880),s(430),s(175),(255,236,190),36,2)
firework(s(930),s(1010),s(105),(244,140,40),26,3)
firework(s(150),s(1040),s(90),(255,214,120),24,4)
# 4. marigold garland (zendu toran) along top
gar=Image.new('RGBA',(W2,H2),(0,0,0,0)); gd=ImageDraw.Draw(gar)
def marigold(x,y,r,base):
    for k in range(3):
        rr=r*(1-k*0.28); c=tuple(min(255,int(v*(0.85+k*0.12))) for v in base)
        for p in range(14):
            a=2*math.pi*p/14+k*0.3; px,py=x+rr*0.35*math.cos(a),y+rr*0.35*math.sin(a)
            gd.ellipse([px-rr*0.62,py-rr*0.62,px+rr*0.62,py+rr*0.62],fill=c+(255,))
    gd.ellipse([x-r*0.18,y-r*0.18,x+r*0.18,y+r*0.18],fill=(190,90,10,255))
def leaf(x,y,L,ang):
    a=math.radians(ang); tx,ty=x+L*math.cos(a),y+L*math.sin(a); nx,ny=-math.sin(a)*L*0.28,math.cos(a)*L*0.28
    mx,my=(x+tx)/2,(y+ty)/2
    gd.polygon([(x,y),(mx+nx,my+ny),(tx,ty),(mx-nx,my-ny)],fill=(46,120,40,255))
    gd.line([(x,y),(tx,ty)],fill=(90,160,60,255),width=s(2))
spans=[(-s(40),s(290)),(s(290),s(620)),(s(620),s(950)),(s(950),s(1120))]
cols=[(255,140,0),(255,190,20)]
for (x0,x1) in spans:
    sag=s(70); n=12
    pts=[(x0+(x1-x0)*i/n, s(6)+sag*math.sin(math.pi*i/n)) for i in range(n+1)]
    for i,(x,y) in enumerate(pts): marigold(x,y,s(17),cols[i%2])
    mx=(x0+x1)/2
    for k,dx in enumerate([-s(20),0,s(20)]): leaf(mx+dx,s(6)+sag+s(10),s(55),90+(k-1)*18)
# hanging strings at joints
for x in [s(290),s(620),s(950)]:
    for j in range(5): marigold(x,s(20)+j*s(30),s(15),cols[j%2])
    leaf(x,s(170),s(45),90)
sh=gar.copy(); sh=Image.merge('RGBA',(*Image.new('RGB',gar.size,(0,0,0)).split(),gar.split()[3].point(lambda v:v*0.55)))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(6))),(0,s(6)))
img.alpha_composite(gar)
d=ImageDraw.Draw(img)
# 5. logo
logo(img)
# 6. greeting text
d.text((W2//2,s(390)),'नवीन वर्षाच्या',font=F(700,66),fill=CREAM,anchor='mm')
d.text((W2//2,s(475)),'हार्दिक शुभेच्छा!',font=F(800,84),fill=GOLD,anchor='mm')
# 7. hero 2027 with glow + gold gradient + shadow
f=F(800,330); txt='२०२७'; ty=s(790)
lay=Image.new('RGBA',(W2,H2),(0,0,0,0)); ImageDraw.Draw(lay).text((W2//2,ty),txt,font=f,anchor='mm',fill=(255,200,80,230))
img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(s(30))))
shd=Image.new('RGBA',(W2,H2),(0,0,0,0)); ImageDraw.Draw(shd).text((W2//2+s(8),ty+s(10)),txt,font=f,anchor='mm',fill=(0,0,0,170))
img.alpha_composite(shd.filter(ImageFilter.GaussianBlur(s(6))))
mask=Image.new('L',(W2,H2),0); ImageDraw.Draw(mask).text((W2//2,ty),txt,font=f,anchor='mm',fill=255)
grad=Image.new('RGBA',(W2,H2)); gg=ImageDraw.Draw(grad)
y0,y1=ty-s(150),ty+s(150)
for y in range(H2):
    t=min(1,max(0,(y-y0)/(y1-y0)))
    if t<0.45: c=(255,int(236-40*t/0.45),int(160-80*t/0.45))
    else: u=(t-0.45)/0.55; c=(int(255-40*u),int(196-56*u),int(80-50*u))
    gg.line([(0,y),(W2,y)],fill=c+(255,))
img.alpha_composite(Image.composite(grad,Image.new('RGBA',(W2,H2),(0,0,0,0)),mask))
# thin highlight edge on top half
hl=mask.filter(ImageFilter.FIND_EDGES)
img.alpha_composite(Image.merge('RGBA',(*Image.new('RGB',(W2,H2),(255,248,220)).split(),hl.point(lambda v: min(255,v*2)))))
d=ImageDraw.Draw(img)
# ornament line
def orn(y):
    d.line([(W2//2-s(250),y),(W2//2-s(30),y)],fill=GOLD,width=s(3)); d.line([(W2//2+s(30),y),(W2//2+s(250),y)],fill=GOLD,width=s(3))
    d.polygon([(W2//2,y-s(12)),(W2//2+s(12),y),(W2//2,y+s(12)),(W2//2-s(12),y)],fill=GOLD)
orn(s(985))
d.text((W2//2,s(1045)),'नवं वर्ष, नवी उमेद, भरघोस पीक',font=F(700,44),fill=CREAM,anchor='mm')
d.text((W2//2,s(1103)),'आणि तुमच्या कष्टाला योग्य भाव!',font=F(700,44),fill=CREAM,anchor='mm')
d.text((W2//2,s(1180)),'वाघ ॲग्रो परिवाराकडून सर्व शेतकरी बांधवांना 🍌'.replace(' 🍌',''),font=F(700,34),fill=GOLD,anchor='mm')
fade_bottom(img,s(170))
footer(img)
img.convert('RGB').resize((W,H),Image.LANCZOS).save(sys.argv[1],quality=96)
