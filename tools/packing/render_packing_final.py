import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
DATE="सोमवार, २१ डिसेंबर २०२६"
def make(CW,CH,name,top_h,title_y):
    # background: same photo, blurred + darkened (only fills the sides)
    bg=graded((CW*S,CH*S)).filter(ImageFilter.GaussianBlur(s(34)))
    bg=Image.blend(bg,Image.new('RGB',bg.size,(8,22,13)),0.55).convert('RGBA')
    # the photo exactly as given: full height, nothing cut, light grading only
    ph=Image.open(PHOTO).convert('RGB'); h=CH*S; w=int(ph.width*h/ph.height)
    ph=ph.resize((w,h),Image.LANCZOS)
    ph=ImageEnhance.Color(ph).enhance(1.10); ph=ImageEnhance.Contrast(ph).enhance(1.05)
    ph=ph.filter(ImageFilter.UnsharpMask(radius=2,percent=55,threshold=2))
    x=(CW*S-w)//2
    sh=Image.new('RGBA',(w+s(90),h),(0,0,0,0)); ImageDraw.Draw(sh).rectangle([s(45),0,w+s(45),h],fill=(0,0,0,190))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(22))),(x-s(45),0)); bg.paste(ph,(x,0))
    img=bg
    # top dark gradient for the headline
    g=Image.new('L',(1,s(top_h)))
    for y in range(s(top_h)): g.putpixel((0,y),int(215*(1-y/s(top_h))**1.25))
    img.alpha_composite(Image.merge('RGBA',(*Image.new('RGB',(CW*S,s(top_h)),(6,18,10)).split(),g.resize((CW*S,s(top_h))))),(0,0))
    fade_bottom(img,s(230))
    d=ImageDraw.Draw(img); y=s(title_y)
    d.text((s(60),y),"Quality First.",font=F(800,96),fill=(255,255,255))
    d.text((s(60),y+s(112)),"Quality Always.",font=F(800,96),fill=GOLD)
    d.rectangle([s(64),y+s(242),s(200),y+s(248)],fill=GOLD)
    d.text((s(60),y+s(270)),"दर्जेदार पॅकिंग हीच वाघ ॲग्रोची ओळख",font=F(700,36),fill=(242,242,235))
    d.text((s(60),y+s(324)),"आजची पॅकिंग • "+DATE,font=F(400,26),fill=(215,224,216))
    logo(img); ImageDraw.Draw(img).text((img.width//2,img.height-s(86)),"@waghagro",font=F(700,32),fill=(255,255,255,150),anchor='mm')
    footer(img); img.convert('RGB').resize((CW,CH),Image.LANCZOS).save(name,quality=96)
make(1080,1350,'4v2_post.png',640,150)        # Instagram feed post (4:5, the tallest feed allows)
make(1080,1920,'4v2_story.png',820,230)       # Story / Reel cover (9:16)
