# Outro builder (turf theme). Replace decathlon.png with the official logo (transparent PNG) to swap it in.
import os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageChops
W,H,FPS,DUR=1920,1080,30,8
B="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
f=lambda p,s:ImageFont.truetype(p,s)
YEL=(255,214,31,255); WHITE=(255,255,255,255)
if not os.path.exists("decathlon.png"):
    t=Image.new("RGBA",(900,200),(0,0,0,0));d=ImageDraw.Draw(t)
    d.text((450,100),"DECATHLON",font=f(B,130),fill=(0,130,195,255),anchor="mm")
    t.crop(t.getbbox()).save("decathlon.png")

def spaced(txt,font,fill,sp):
    w=sum(font.getlength(ch)+sp for ch in txt)-sp
    im=Image.new("RGBA",(int(w)+4,font.size+20),(0,0,0,0));d=ImageDraw.Draw(im);x=0
    for ch in txt: d.text((x,0),ch,font=font,fill=fill);x+=font.getlength(ch)+sp
    return im

# --- background: night-sky black fading into striped turf with pitch markings
bg=Image.new("RGB",(W,H),(2,8,4));px=bg.load()
for x in range(W):
    stripe=(x//120)%2
    for y in range(300,H):
        k=min(1,(y-300)/420)
        base=(14,92,34) if stripe else (10,74,28)
        px[x,y]=tuple(int(a*(1-k)+b*k) for a,b in zip((2,8,4),base))
ov=Image.new("RGBA",(W,H),(0,0,0,0));od=ImageDraw.Draw(ov)
od.ellipse((960-330,H-330-120,960+330,H+330-120),outline=(255,255,255,50),width=4)
od.line((0,H-120,W,H-120),fill=(255,255,255,50),width=4)
bg=Image.alpha_composite(bg.convert("RGBA"),ov)
vig=Image.new("L",(W,H),0);ImageDraw.Draw(vig).ellipse((-300,-200,W+300,H+250),fill=255)
from PIL import ImageFilter
vig=vig.filter(ImageFilter.GaussianBlur(160))
dark=Image.new("RGBA",(W,H),(0,0,0,255))
bg=Image.composite(bg,dark,vig)

# --- logos
sig=Image.open("sigaram_logo.png").convert("RGB")
a=ImageChops.lighter(ImageChops.lighter(*sig.split()[:2]),sig.split()[2]).point(lambda v:min(255,v*3))
sig=sig.convert("RGBA");sig.putalpha(a)
sig=sig.resize((int(340*sig.width/sig.height),340),Image.LANCZOS)
und=Image.open("undefined.png").convert("L")
und=und.resize((660,int(660*und.height/und.width)),Image.LANCZOS)
und=Image.merge("RGBA",(Image.new("L",und.size,255),)*3+(und,))
xmark=spaced("X",f(B,90),YEL,0)
citi=Image.open("citinext.png").resize((250,250),Image.LANCZOS)
dec=Image.open("decathlon.png");dec=dec.resize((380,int(380*dec.height/dec.width)),Image.LANCZOS)
def card(w,h):
    c=Image.new("RGBA",(w,h),(0,0,0,0));d=ImageDraw.Draw(c)
    d.rounded_rectangle((0,0,w-1,h-1),24,fill=WHITE,outline=YEL,width=6);return c
CW,CH=520,290
c1=card(CW,CH);c1.alpha_composite(citi,((CW-250)//2,(CH-250)//2))
c2=card(CW,CH);c2.alpha_composite(dec,((CW-dec.width)//2,(CH-dec.height)//2))
lab1=spaced("MEDIA PARTNER",f(B,30),YEL,8)
lab2=spaced("SPORT PARTNER",f(B,30),YEL,8)
call=spaced("FOR ENQUIRIES",f(B,26),WHITE,8)
num=spaced("6369357792",f(B,92),YEL,10)
pill=Image.new("RGBA",(num.width+120,150),(0,0,0,0))
ImageDraw.Draw(pill).rounded_rectangle((0,0,pill.width-1,149),75,fill=(4,40,16,235),outline=YEL,width=4)
pill.alpha_composite(num,((pill.width-num.width)//2,(150-num.height)//2+4))
call_im=call

gap=0;tw=sig.width+gap+xmark.width+gap+und.width;x0=960-tw//2
items=[(sig,x0+sig.width//2,185,0.2),(xmark,x0+sig.width+gap+xmark.width//2,185,0.5),(und,x0+tw-und.width//2,185,0.8),
 (lab1,520,505,1.2),(c1,520,670,1.4),(lab2,1400,505,1.8),(c2,1400,670,2.0),(call_im,960,858,3.0),(pill,960,975,3.2)]
ease=lambda t:1-(1-max(0,min(1,t)))**3
os.makedirs("frames",exist_ok=True)
N=FPS*DUR
for i in range(N):
    t=i/FPS
    fr=bg.copy();d=ImageDraw.Draw(fr)
    k=ease((t-0.8)/0.8);d.line((960-700*k,365,960+700*k,365),fill=YEL,width=4)
    for im,x,y,s in items:
        al=ease((t-s)/0.7)
        if al<=0: continue
        g=im.copy();g.putalpha(g.getchannel("A").point(lambda v:int(v*al)))
        fr.alpha_composite(g,(x-g.width//2,y+int(30*(1-al))-g.height//2))
    if t>DUR-0.6:
        fr.alpha_composite(Image.new("RGBA",(W,H),(0,0,0,int(255*(t-(DUR-0.6))/0.6))))
    fr.convert("RGB").save(f"frames/{i:04d}.png")
    if i==N-30: fr.convert("RGB").save("preview.png")
subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(FPS),"-i","frames/%04d.png","-c:v","libx264","-pix_fmt","yuv420p","-crf","16","outro.mp4"],check=True)
