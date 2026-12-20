import sys, subprocess; sys.path.insert(0,'.')
from lib import *
RW,RH,FPS,DUR=1080,1920,30,12.0
S1=1  # render at 1x for speed
def Fx(w,z): return ImageFont.truetype(f'{T}/Mukta-{w}.ttf',int(z),layout_engine=ImageFont.Layout.RAQM)
# tall graded photo, width = RW
ph=graded((RW,10),fit=False) if False else None
src=Image.open(PHOTO).convert('RGB')
big=graded((RW*3,RH*3),fit=False)        # keeps aspect
big=big.resize((RW, int(big.height*RW/big.width)),Image.LANCZOS)   # 1080 x ~2460
pan_max=big.height-RH
logo_img=Image.open(f'{T}/logo.png').convert('RGBA'); lh=150; lw=int(logo_img.width*lh/logo_img.height); logo_img=logo_img.resize((lw,lh),Image.LANCZOS)
badge=Image.new('RGBA',(lw+28,lh+20),(0,0,0,0)); ImageDraw.Draw(badge).rounded_rectangle([0,0,lw+27,lh+19],radius=18,fill=CREAM+(240,)); badge.alpha_composite(logo_img,(14,10))

def brush_layer(l1,l2,seed,f1=58,f2=40):
    b=brush(980,250,seed=seed); d=ImageDraw.Draw(b)
    d.text((b.width//2,int(b.height*0.40)),l1,font=Fx(800,f1),fill=BLK,anchor='mm')
    d.text((b.width//2,int(b.height*0.73)),l2,font=Fx(800,f2),fill=RED,anchor='mm')
    return b
B1=brush_layer("दर्जात कोणतीही तडजोड नाही!","Quality First. Quality Always.",3)
B2=brush_layer("क्वालिटी पॅकिंग हाच आमचा DNA","Quality Packing is our DNA",7,f1=54)
fade=Image.new('L',(1,520))
for y in range(520): fade.putpixel((0,y),int(200*(y/520)**1.4))
fadeL=Image.merge('RGBA',(*Image.new('RGB',(RW,520),(6,16,10)).split(),fade.resize((RW,520))))
chip_txt="आजची पॅकिंग • २१ डिसेंबर २०२६"
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)

# end card
end=Image.new('RGBA',(RW,RH),DG+(255,))
ed=ImageDraw.Draw(end)
L2=Image.open(f'{T}/logo.png').convert('RGBA'); h2=520; w2=int(L2.width*h2/L2.height); L2=L2.resize((w2,h2),Image.LANCZOS)
card=Image.new('RGBA',(w2+80,h2+60),(0,0,0,0)); ImageDraw.Draw(card).rounded_rectangle([0,0,w2+79,h2+59],radius=40,fill=CREAM+(255,)); card.alpha_composite(L2,(40,30))
ed.text((RW//2,1260),"दर्जा हाच आमचा DNA",font=Fx(800,64),fill=GOLD,anchor='mm')
ed.text((RW//2,1350),"शेतापासून जागतिक बाजारपेठेपर्यंत",font=Fx(700,40),fill=CREAM,anchor='mm')
ed.rectangle([RW//2-60,1410,RW//2+60,1416],fill=GOLD)
ed.text((RW//2,1480),"संपर्क: 8390002226 / 7448041444",font=Fx(700,40),fill=CREAM,anchor='mm')
ed.text((RW//2,1560),"@waghagro",font=Fx(700,38),fill=(190,214,196),anchor='mm')

p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{RW}x{RH}','-r',str(FPS),'-i','-',
   '-i','music.wav','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','reel.mp4'],stdin=subprocess.PIPE)
N=int(DUR*FPS)
for i in range(N):
    t=i/FPS
    if t<9.2:
        off=int(pan_max*ease(t/9.2)*0.85)
        zoom=1+0.05*ease(t/9.2)
        fr=big.crop((0,off,RW,off+RH))
        if zoom>1.001:
            cw,ch=int(RW/zoom),int(RH/zoom); fr=fr.crop(((RW-cw)//2,(RH-ch)//2,(RW-cw)//2+cw,(RH-ch)//2+ch)).resize((RW,RH),Image.BILINEAR)
        fr=fr.convert('RGBA'); fr.alpha_composite(fadeL,(0,RH-520))
        # brush wipe-in
        B=B1 if t<4.6 else B2; t0=0.4 if t<4.6 else 4.8
        prog=ease((t-t0)/0.7)
        if prog>0:
            wv=int(B.width*prog); bb=B.crop((0,0,max(1,wv),B.height)); fr.alpha_composite(bb,((RW-B.width)//2,330))
        if 4.45<t<4.8:  # quick swap fade
            pass
        d=ImageDraw.Draw(fr)
        ca=int(255*ease((t-1.2)/0.5))
        if ca>0:
            f=Fx(700,34); tw=d.textlength(chip_txt,font=f)
            d.rounded_rectangle([RW/2-tw/2-30,620,RW/2+tw/2+30,684],radius=32,fill=DG2+(int(ca*0.92),),outline=GOLD+(ca,),width=3)
            d.text((RW/2,652),chip_txt,font=f,fill=GOLD+(ca,),anchor='mm')
        fr.alpha_composite(badge,(RW-badge.width-36,60))
        d.text((RW//2,RH-150),"@waghagro",font=Fx(700,38),fill=(255,255,255,170),anchor='mm')
        d.text((40,RH-80),"वाघ ॲग्रो प्रा. लि.",font=Fx(700,32),fill=(245,245,240),anchor='lm')
        if t>8.6:  # fade to end card
            fr=Image.blend(fr.convert('RGB'),end.convert('RGB'),ease((t-8.6)/0.6)).convert('RGBA')
    else:
        fr=end.copy(); k=ease((t-9.2)/0.6); sc=0.85+0.15*k
        c=card.resize((int(card.width*sc),int(card.height*sc)),Image.LANCZOS)
        a=c.getchannel('A').point(lambda v:int(v*k)); c.putalpha(a)
        fr.alpha_composite(c,((RW-c.width)//2,560-c.height//2+40))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('reel ok')
