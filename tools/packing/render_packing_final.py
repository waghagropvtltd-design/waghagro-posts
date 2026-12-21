"""Wagh Agro packing post (approved design 4, Big typography).
Usage: python packing_final.py <photo> <out_prefix> "<day, date in Marathi>"
Photo is never cropped. Vertical photo: full height, centred, blurred sides.
Horizontal photo: full width, placed below the headline, blurred top/bottom."""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *

def fit_photo(path,w,h):
    ph=Image.open(path); ph=ImageOps.exif_transpose(ph).convert('RGB')
    r=min(w/ph.width,h/ph.height); ph=ph.resize((int(ph.width*r),int(ph.height*r)),Image.LANCZOS)
    ph=ImageEnhance.Color(ph).enhance(1.10); ph=ImageEnhance.Contrast(ph).enhance(1.05)
    return ph.filter(ImageFilter.UnsharpMask(radius=2,percent=55,threshold=2))

def soft_edges(ph,top,bottom):
    # fade the photo's top/bottom edge into the blurred background
    m=Image.new('L',ph.size,255); d=ImageDraw.Draw(m)
    for i in range(top): d.line([(0,i),(ph.width,i)],fill=int(255*i/top))
    for i in range(bottom): d.line([(0,ph.height-1-i),(ph.width,ph.height-1-i)],fill=int(255*i/bottom))
    return m

HERE=os.path.dirname(os.path.abspath(__file__))
DAYS=['सोमवार','मंगळवार','बुधवार','गुरुवार','शुक्रवार','शनिवार','रविवार']
MONTHS=['जानेवारी','फेब्रुवारी','मार्च','एप्रिल','मे','जून','जुलै','ऑगस्ट','सप्टेंबर','ऑक्टोबर','नोव्हेंबर','डिसेंबर']
def mr(n): return str(n).translate(str.maketrans('0123456789','०१२३४५६७८९'))
def today_mr():
    import datetime; d=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).date()
    return f"{DAYS[d.weekday()]}, {mr(d.day)} {MONTHS[d.month-1]} {mr(d.year)}"
def next_tagline():
    """Every packing post gets a NEW English tagline: first unused line of taglines.txt, logged in taglines_used.txt."""
    bank=[l.strip() for l in open(os.path.join(HERE,'taglines.txt'),encoding='utf-8') if '|' in l]
    up=os.path.join(HERE,'taglines_used.txt'); used=set(l.strip() for l in open(up,encoding='utf-8')) if os.path.exists(up) else set()
    pick=next((b for b in bank if b not in used),bank[0])
    open(up,'a',encoding='utf-8').write(pick+'\n')
    return [x.strip() for x in pick.split('|')]
def fitfont(d,text,maxw,size=96):
    while size>60 and d.textlength(text,font=F(800,size))>s(maxw): size-=2
    return F(800,size)

def make(path,CW,CH,out,date,title_y,top_h,tag=("Quality First.","Quality Always.")):
    W2,H2=CW*S,CH*S
    bg=graded((W2,H2),path=path).filter(ImageFilter.GaussianBlur(s(34)))
    img=Image.blend(bg,Image.new('RGB',bg.size,(8,22,13)),0.55).convert('RGBA')
    src=Image.open(path); src=ImageOps.exif_transpose(src)
    landscape=src.width>src.height*1.05
    if not landscape:   # vertical: full height, centred
        ph=fit_photo(path,W2,H2); x=(W2-ph.width)//2
        sh=Image.new('RGBA',(ph.width+s(90),H2),(0,0,0,0)); ImageDraw.Draw(sh).rectangle([s(45),0,ph.width+s(45),H2],fill=(0,0,0,190))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(22))),(x-s(45),0)); img.paste(ph,(x,0))
    else:               # horizontal: full width, sits under the headline block
        ph=fit_photo(path,W2,H2)
        if CH==1350:   # 21 Dec (Suyog): feed post, middle photo much bigger, fade starts higher; fill the band under the text, trim only the sides
            band=H2-s(118)-s(title_y+345); r=band/ph.height
            if r>1:
                big=ph.resize((int(ph.width*r),band),Image.LANCZOS); cx=(big.width-W2)//2; ph=big.crop((cx,0,cx+W2,band))
            img.paste(ph,(0,s(title_y+345)),soft_edges(ph,s(170),s(80)))
        text_bottom=s(title_y+440)
        free=H2-s(150)-text_bottom                      # space between text and footer
        y=text_bottom+max(0,(free-ph.height)//2) if ph.height<free else H2-s(150)-ph.height
        y=max(s(title_y+400),y); y=min(y,H2-ph.height)   # never push the photo off the canvas
        if CH!=1350: img.paste(ph,(0,y),soft_edges(ph,s(110),s(90)))
    g=Image.new('L',(1,s(top_h)))
    for yy in range(s(top_h)): g.putpixel((0,yy),int(215*(1-yy/s(top_h))**1.25))
    img.alpha_composite(Image.merge('RGBA',(*Image.new('RGB',(W2,s(top_h)),(6,18,10)).split(),g.resize((W2,s(top_h))))),(0,0))
    fade_bottom(img,s(230))
    d=ImageDraw.Draw(img); y=s(title_y)
    l1,l2=tag; f=min([fitfont(d,l1,900),fitfont(d,l2,900)],key=lambda x:x.size)   # same size for both lines
    d.text((s(60),y),l1,font=f,fill=(255,255,255))
    d.text((s(60),y+s(112)),l2,font=f,fill=GOLD)
    d.rectangle([s(64),y+s(262),s(200),y+s(268)],fill=GOLD)          # gold rule, clear gap under the title
    d.text((s(60),y+s(284)),"दर्जेदार पॅकिंग हीच वाघ ॲग्रोची ओळख",font=F(700,36),fill=(242,242,235))
    d.text((s(60),y+s(338)),"आजची पॅकिंग • "+date,font=F(400,26),fill=(215,224,216))
    logo(img); ImageDraw.Draw(img).text((W2//2,H2-s(86)),"@waghagro",font=F(700,32),fill=(255,255,255,150),anchor='mm')
    footer(img); img.convert('RGB').resize((CW,CH),Image.LANCZOS).save(out,quality=96)

if __name__=='__main__':
    # python packing_final.py <photo> <out_prefix> ["Line one|Line two"] ["Marathi date"]
    p=sys.argv[1] if len(sys.argv)>1 else PHOTO
    o=sys.argv[2] if len(sys.argv)>2 else 'packing'
    tag=[x.strip() for x in sys.argv[3].split('|')] if len(sys.argv)>3 and sys.argv[3] else next_tagline()
    dt=sys.argv[4] if len(sys.argv)>4 else today_mr()
    make(p,1080,1350,o+'_post.png',dt,125,640,tag)    # feed 4:5
    make(p,1080,1920,o+'_story.png',dt,230,880,tag)   # story 9:16
    print('tagline:',' / '.join(tag),'| date:',dt)
