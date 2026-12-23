"""Approved विश्वास cream-card template. Usage: python3 render_vishwas_cream.py info.txt out.png"""
import numpy as np, cv2, os, sys
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageEnhance
T=os.path.dirname(os.path.abspath(__file__))
W,H,S=1080,1350,2
def F(w,z): return ImageFont.truetype(f'{T}/Mukta-{w}.ttf',int(z*S),layout_engine=ImageFont.Layout.RAQM)
def s(v): return int(v*S)
GOLD=(244,183,49); CREAM=(251,246,232); DG=(14,59,46); DG2=(11,46,34); INK=(30,50,38)


MR_MONTHS=['जानेवारी','फेब्रुवारी','मार्च','एप्रिल','मे','जून','जुलै','ऑगस्ट','सप्टेंबर','ऑक्टोबर','नोव्हेंबर','डिसेंबर']
def mr_date(s):
    """'20.12.2026' or '20/12/26' -> '२० डिसेंबर २०२६' (day month year, Marathi digits)"""
    import re
    m=re.match(r'\s*(\d{1,2})[./-](\d{1,2})[./-](\d{2,4})',s or '')
    if not m: return ''
    dd,mm,yy=int(m.group(1)),int(m.group(2)),int(m.group(3)); yy+=2000 if yy<100 else 0
    dev=str.maketrans('0123456789','०१२३४५६७८९')
    return f"{str(dd).translate(dev)} {MR_MONTHS[mm-1]} {str(yy).translate(dev)}"

def graded_photo(path, crop_bottom=140, focus=0.9, crop_top=0, main_only=False, full_color=False, lift=None):
    ph=Image.open(path).convert('RGB')
    if lift is not None:  # 21 Dec (Suyog): whole photo, no zoom; fit full width and slide it up so what the farmer holds sits above the card
        sc=W*S/ph.width; full=ph.resize((W*S,round(ph.height*sc)),Image.LANCZOS)
        canvas=full.resize((W*S,H*S)).filter(ImageFilter.GaussianBlur(30*S))   # soft fill if the slid photo leaves a gap at the bottom
        m=Image.new('L',full.size,255); fh=160*S
        for i in range(fh): ImageDraw.Draw(m).line([(0,full.height-1-i),(full.width,full.height-1-i)],fill=int(255*i/fh))
        canvas.paste(full,(0,-int(lift*S)),m); ph=canvas   # feathered bottom edge, no hard seam
    else:
        ph=ph.crop((0,crop_top,ph.width,ph.height-crop_bottom))
        ph=ImageOps.fit(ph,(W*S,H*S),Image.LANCZOS,centering=(focus,0.4))
    if full_color:  # 21 Dec (Suyog): whole photo in colour, simple and sober grade only, nothing cut out
        out=ImageEnhance.Contrast(ph).enhance(1.03)          # very light contrast
        out=ImageEnhance.Color(out).enhance(1.02)            # colours almost as shot
        out=out.filter(ImageFilter.UnsharpMask(radius=1.5,percent=25,threshold=3))
        return out.convert('RGBA')
    if True:
        from rembg import new_session, remove
        pm=remove(ph,session=new_session('u2net_human_seg'),only_mask=True).convert('L')
    hsv=np.asarray(ph.convert('HSV')).astype(np.int16); h,sa,v=hsv[...,0],hsv[...,1],hsv[...,2]
    m=((h>=30)&(h<=85)&(sa>=80)&(v>=90)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    k=ph.width//140|1
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    m=ndimage.binary_fill_holes(m).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(m); keep=np.zeros(n,np.uint8); keep[1:][st[1:,cv2.CC_STAT_AREA]>=ph.width*ph.height//900]=1
    strict=keep[lab]
    # looser green mask (stalks, darker fruit) kept only where it touches the strict banana mask
    loose=((h>=22)&(h<=100)&(sa>=40)&(v>=35)).astype(np.uint8)
    loose=cv2.morphologyEx(loose,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    pass
    n2,lab2=cv2.connectedComponents(np.maximum(loose,strict))
    ids=np.unique(lab2[strict>0]); ids=ids[ids>0]
    m=np.isin(lab2,ids).astype(np.uint8)*255
    pmb=(np.asarray(pm)>110).astype(np.uint8)*255
    if main_only:  # colour only the main (largest) person, others stay B&W (21 Dec: farmer only)
        n3,lab3,st3,_=cv2.connectedComponentsWithStats((pmb>0).astype(np.uint8))
        if n3>1:
            big=1+int(np.argmax(st3[1:,cv2.CC_STAT_AREA])); pmb=((lab3==big)*255).astype(np.uint8)
    mask=Image.fromarray(np.maximum(m,pmb).astype(np.uint8),'L').filter(ImageFilter.GaussianBlur(3))
    # colour part: richer but natural
    col=ImageEnhance.Color(ph).enhance(1.18); col=ImageEnhance.Contrast(col).enhance(1.06)
    # B&W part: soft matte, slightly warm, gentle S-curve
    g=np.asarray(ImageOps.grayscale(ph)).astype(np.float32)/255
    g=np.clip((g-0.5)*1.12+0.5,0,1); g=0.07+0.88*g
    rgb=np.stack([g*1.02,g*1.0,g*0.95],-1)
    bw=Image.fromarray((np.clip(rgb,0,1)*255).astype(np.uint8))
    out=bw.copy(); out.paste(col,(0,0),mask)
    # vignette
    yy,xx=np.mgrid[0:H*S,0:W*S]; d=np.sqrt(((xx-W*S/2)/(W*S/2))**2+((yy-H*S*0.42)/(H*S*0.62))**2)
    vig=np.clip(1-0.28*np.clip(d-0.55,0,1)**1.4,0,1)
    out=Image.fromarray((np.asarray(out).astype(np.float32)*vig[...,None]).astype(np.uint8))
    return out.convert('RGBA')

def logo(img, badge=False, x=None, y=None, h=150):
    lg=Image.open(f'{T}/logo.png').convert('RGBA'); lh=s(h); lw=int(lg.width*lh/lg.height); lg=lg.resize((lw,lh),Image.LANCZOS)
    x=W*S-lw-s(26) if x is None else x; y=s(20) if y is None else y
    if badge:
        ImageDraw.Draw(img).rounded_rectangle([x-s(12),y-s(8),x+lw+s(12),y+lh+s(8)],radius=s(18),fill=CREAM+(230,))
    img.alpha_composite(lg,(x,y))

def footer(img, color=(240,240,235), y=H-34):
    d=ImageDraw.Draw(img); ff=F(700,25)
    d.text((s(30),s(y)),"वाघ ॲग्रो प्रा. लि.",font=ff,fill=color,anchor='lm')
    d.text((s(W-30),s(y)),"संपर्क करा: 8390002226 / 7448041444",font=ff,fill=color,anchor='rm')

def fade(img, top, color=(6,20,12), alpha=235, power=1.3):
    hh=H*S-top; band=Image.new('L',(1,hh))
    for y in range(hh): band.putpixel((0,y),int(alpha*min(1,(y/(hh*0.55)))**power))
    img.alpha_composite(Image.merge('RGBA',(*Image.new('RGB',(W*S,hh),color).split(),band.resize((W*S,hh)))),(0,top))

def wrap(d,t,f,mw):
    L,c=[], ''
    for w in t.split():
        x=(c+' '+w).strip()
        if d.textlength(x,font=f)<=mw: c=x
        else: L.append(c); c=w
    if c: L.append(c)
    return L

def save(img,name): img.convert('RGB').resize((W,H),Image.LANCZOS).save(name)



def read_info(path):
    info={}
    for line in open(path,encoding='utf-8'):
        if ':' in line and not line.strip().startswith('#'):
            k,v=line.split(':',1); info[k.strip().lower()]=v.strip()
    return info

DEV=str.maketrans('0123456789','०१२३४५६७८९')

def render(info_path,out):
    """'विश्वास' cream-card post (approved by Suyog 21 Dec 2026).
    info.txt: photo, quote (farmer's OWN words), name, village, boxes, crop_bottom (opt), focus (opt)."""
    info=read_info(info_path); base_dir=os.path.dirname(os.path.abspath(info_path))
    QUOTE=info['quote'].strip('"“”'); NAME=info['name']; PLACE=info.get('village','')
    HDATE=mr_date(info.get('date','')) if info.get('show_date','yes').lower() not in ('no','false','0') else ''
    BOX=info.get('boxes','').translate(DEV)
    img=graded_photo(os.path.join(base_dir,info['photo']),int(info.get('crop_bottom',0)),float(info.get('focus',0.5)),int(info.get('crop_top',0)),info.get('main_only','').lower() in ('yes','true','1'),info.get('color','').lower()=='full',float(info['lift']) if info.get('lift') else None)
    fade(img,s(900),alpha=170)
    # 21 Dec (Suyog): compact card so the photo (what the farmer holds) shows properly
    COMPACT=info.get('layout','').lower()=='compact'   # 24 Dec (Suyog): smaller card, village + date on one line, more of the farmer visible
    qsz,qlh,r0=(26,36,s(58)) if COMPACT else (28,40,s(68))
    _d=ImageDraw.Draw(img); tw=s(W-92-(230 if COMPACT else 250) if BOX else W-92-120); qf=F(700,qsz); _L=wrap(_d,QUOTE,qf,tw)
    cx0,cx1,cy1=s(46),s(W-46),s(H-84)
    meta=[]
    if COMPACT:
        line=" • ".join(x for x in [PLACE,("काढणी: "+HDATE) if HDATE else ""] if x)
        if line: meta=[line]
    elif info.get('meta','').lower()=='oneline':   # 24 Dec (Suyog): "महाळुंग, काढणी दिनांक: ..." on one line, regular sizes
        line=", ".join(x for x in [PLACE,("काढणी दिनांक: "+HDATE) if HDATE else ""] if x)
        if line: meta=[line]
    else:
        if PLACE: meta.append(PLACE)
        if HDATE: meta.append("काढणी दिनांक: "+HDATE)
    top_pad=s(20) if COMPACT else s(26)
    cy0=cy1-max(top_pad+len(_L)*s(qlh)+s(46 if COMPACT else 50)+len(meta)*s(30)+s(14 if COMPACT else 18),s(150 if COMPACT else 170))
    sh=Image.new('RGBA',(cx1-cx0+s(60),cy1-cy0+s(60)),(0,0,0,0))
    ImageDraw.Draw(sh).rounded_rectangle([s(30),s(36),sh.width-s(30),sh.height-s(24)],radius=s(22),fill=(0,0,0,150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(14))),(cx0-s(30),cy0-s(30)))
    d=ImageDraw.Draw(img)
    d.rounded_rectangle([cx0,cy0,cx1,cy1],radius=s(22),fill=CREAM)
    d.rounded_rectangle([cx0,cy0,cx0+s(12),cy1],radius=s(6),fill=(18,85,43))
    d.text((cx0+s(34),cy0-s(2)),"“",font=F(800,80 if COMPACT else 88),fill=GOLD)
    y=cy0+top_pad
    for ln in _L:
        d.text((cx0+s(92),y),ln,font=qf,fill=(18,85,43)); y+=s(qlh)
    d.text((cx0+s(92),y+s(8)),NAME,font=F(800,25),fill=INK); y+=s(8)+s(40)
    for m in meta: d.text((cx0+s(92),y),m,font=F(700,21),fill=(90,105,95)); y+=s(30)
    if BOX:
        r=r0; bx,by=cx1-s(30)-r,(cy0+cy1)//2
        d.ellipse([bx-r,by-r,bx+r,by+r],fill=(18,85,43)); d.ellipse([bx-r+s(6),by-r+s(6),bx+r-s(6),by+r-s(6)],outline=GOLD,width=s(2))
        d.text((bx,by-s(9)),BOX,font=F(800,34 if COMPACT else 38),fill=GOLD,anchor='mm')
        d.text((bx,by+s(22)),"बॉक्स",font=F(700,18 if COMPACT else 19),fill=CREAM,anchor='mm')
    logo(img,badge=True,h=130); footer(img); save(img,out); print('saved',out)

if __name__=='__main__':
    render(sys.argv[1],sys.argv[2])
