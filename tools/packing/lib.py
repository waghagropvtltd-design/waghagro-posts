import numpy as np, cv2, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageEnhance
T=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W,H,S=1080,1350,2
GOLD=(244,183,49); CREAM=(251,246,232); DG=(14,59,46); DG2=(11,46,34); YEL=(247,206,22); RED=(196,28,28); BLK=(22,22,22)
def F(w,z): return ImageFont.truetype(f'{T}/Mukta-{w}.ttf',int(z*S),layout_engine=ImageFont.Layout.RAQM)
def s(v): return int(v*S)
PHOTO='/mnt/user-data/uploads/28ddd777-image.jpg'

def graded(size, fit=True, focus=(0.5,0.5), path=PHOTO):
    ph=Image.open(path).convert('RGB')
    # upscale first for detail, then grade
    up=ph.resize((ph.width*3,ph.height*3),Image.LANCZOS)
    a=np.asarray(up).astype(np.float32)/255
    # gentle S-curve + warm highlights
    a=np.clip(a,0,1); l=a.mean(-1,keepdims=True)
    a=a+0.10*(a-0.5)*(1-np.abs(a-0.5)*2)
    a=a*np.array([1.02,1.01,0.97])
    img=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
    img=ImageEnhance.Color(img).enhance(1.12)
    img=img.filter(ImageFilter.UnsharpMask(radius=6,percent=45,threshold=2))   # clarity
    img=img.filter(ImageFilter.UnsharpMask(radius=1.6,percent=70,threshold=1))  # detail
    if fit: img=ImageOps.fit(img,size,Image.LANCZOS,centering=focus)
    else:
        r=min(size[0]/img.width,size[1]/img.height); img=img.resize((int(img.width*r),int(img.height*r)),Image.LANCZOS)
    return img

def vignette(img,strength=0.35):
    w,h=img.size; yy,xx=np.mgrid[0:h,0:w]; d=np.sqrt(((xx-w/2)/(w/2))**2+((yy-h/2)/(h/2))**2)
    v=np.clip(1-strength*np.clip(d-0.6,0,1)**1.5,0,1)
    return Image.fromarray((np.asarray(img.convert('RGB')).astype(np.float32)*v[...,None]).astype(np.uint8))

def smooth_noise(n,scale,rng):
    k=max(2,n//scale); pts=rng.uniform(-1,1,k+3)
    x=np.linspace(0,k,n); i=x.astype(int); f=x-i
    f=f*f*(3-2*f); return pts[i]*(1-f)+pts[i+1]*f

def brush(w,h,color=YEL,seed=3):
    """Painted brush-stroke banner: many overlapping strokes, ragged ends, dry-brush texture."""
    rng=np.random.default_rng(seed); m=np.zeros((h,w),np.float32)
    for i in range(70):
        yc=rng.uniform(0.14,0.86)*h; th=rng.uniform(h/18,h/7)
        x0=rng.uniform(0,0.09)*w; x1=w-rng.uniform(0,0.09)*w
        xs=np.arange(int(x0),int(x1))
        wob=smooth_noise(len(xs),40,rng)*h*0.03
        for k,x in enumerate(xs[::2]):
            y=yc+wob[k*2]; t=th*(0.6+0.4*np.sin(k/len(xs)*math.pi*2)**2)
            y0,y1=int(max(0,y-t/2)),int(min(h,y+t/2)); m[y0:y1,x:x+2]=1.0
    # long streak tails at both ends
    for i in range(26):
        y=int(rng.uniform(0.15,0.85)*h); t=max(2,int(rng.uniform(1,h/30)))
        if rng.random()<0.5: xa,xb=int(rng.uniform(-0.02,0.06)*w),int(rng.uniform(0.12,0.3)*w)
        else: xa,xb=int(w-rng.uniform(0.12,0.3)*w),int(w-rng.uniform(-0.02,0.06)*w)
        cv2.line(m,(max(0,xa),y),(min(w-1,xb),y+int(rng.uniform(-6,6))),1.0,t)
    # dry-brush gaps (fine horizontal scratches)
    tex=rng.random((h,w)).astype(np.float32); tex=cv2.GaussianBlur(tex,(0,0),sigmaX=w/60,sigmaY=0.8)
    tex=(tex-tex.min())/(tex.max()-tex.min())
    ex=np.clip(1-np.minimum(np.arange(w)/(0.16*w),(w-np.arange(w))/(0.16*w)),0,1)[None,:]
    # vertical distance from the painted area's own edge: erode to find the inside
    inner=cv2.erode((m>0.5).astype(np.uint8),np.ones((int(h*0.12)|1,3),np.uint8)).astype(np.float32)
    inner=cv2.GaussianBlur(inner,(0,0),h*0.04)
    thr=0.02+0.42*ex+0.30*(1-inner)
    m=np.where(tex<thr,0.0,m)
    m=cv2.GaussianBlur(m,(0,0),0.8)
    a=(np.clip(m,0,1)*255).astype(np.uint8)
    shade=(cv2.GaussianBlur(rng.random((h,w)).astype(np.float32),(0,0),w/60)-0.5)*22
    rgb=np.clip(np.array(color,np.float32)[None,None,:]+shade[...,None]*np.array([1,0.9,0.3]),0,255).astype(np.uint8)
    out=Image.fromarray(rgb).convert('RGBA'); out.putalpha(Image.fromarray(a)); return out

def logo(img,h=130,x=None,y=None,badge=True):
    lg=Image.open(f'{T}/logo.png').convert('RGBA'); lh=s(h); lw=int(lg.width*lh/lg.height); lg=lg.resize((lw,lh),Image.LANCZOS)
    x=img.width-lw-s(30) if x is None else x; y=s(24) if y is None else y
    if badge:
        sh=Image.new('RGBA',(lw+s(60),lh+s(60)),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([s(18),s(22),sh.width-s(18),sh.height-s(14)],radius=s(20),fill=(0,0,0,110))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(8))),(x-s(30),y-s(30)))
        ImageDraw.Draw(img).rounded_rectangle([x-s(12),y-s(8),x+lw+s(12),y+lh+s(8)],radius=s(18),fill=CREAM+(245,))
    img.alpha_composite(lg,(x,y))

def fade_bottom(img,hh,alpha=210):
    band=Image.new('L',(1,hh))
    for y in range(hh): band.putpixel((0,y),int(alpha*(y/hh)**1.4))
    img.alpha_composite(Image.merge('RGBA',(*Image.new('RGB',(img.width,hh),(6,16,10)).split(),band.resize((img.width,hh)))),(0,img.height-hh))

def footer(img,col=(245,245,240)):
    d=ImageDraw.Draw(img); f=F(700,25)
    d.text((s(30),img.height-s(34)),"वाघ ॲग्रो प्रा. लि.",font=f,fill=col,anchor='lm')
    d.text((img.width-s(30),img.height-s(34)),"संपर्क करा: 8390002226 / 7448041444",font=f,fill=col,anchor='rm')

def save(img,name): img.convert('RGB').resize((W,H),Image.LANCZOS).save(name,quality=96)
