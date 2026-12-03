# Outro builder. Replace decathlon.png with the official logo (transparent PNG) to swap it in.
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,DUR=1920,1080,30,8
B="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
f=lambda p,s:ImageFont.truetype(p,s)
if not os.path.exists("decathlon.png"):  # placeholder wordmark
    t=Image.new("RGBA",(900,200),(0,0,0,0));d=ImageDraw.Draw(t)
    d.text((450,100),"DECATHLON",font=f(B,130),fill=(0,130,195,255),anchor="mm")
    t.crop(t.getbbox()).save("decathlon.png")
und=Image.open("undefined.png").convert("L")
und=und.resize((720,int(1000*und.height/und.width)),Image.LANCZOS)
und=Image.merge("RGBA",(Image.new("L",und.size,255),)*3+(und,))
def spaced(txt,font,fill,sp):
    w=sum(font.getlength(ch)+sp for ch in txt)-sp
    im=Image.new("RGBA",(int(w)+4,font.size+20),(0,0,0,0));d=ImageDraw.Draw(im);x=0
    for ch in txt: d.text((x,0),ch,font=font,fill=fill);x+=font.getlength(ch)+sp
    return im
sig=Image.open("sigaram.png").resize((250,250),Image.LANCZOS)
xmark=spaced("X",f(B,90),(255,255,255,255),0)
citi=Image.open("citinext.png").resize((250,250),Image.LANCZOS)
dec=Image.open("decathlon.png"); dec=dec.resize((380,int(380*dec.height/dec.width)),Image.LANCZOS)

def card(w,h):
    c=Image.new("RGBA",(w,h),(0,0,0,0));ImageDraw.Draw(c).rounded_rectangle((0,0,w-1,h-1),24,fill=(255,255,255,255));return c
CW,CH=520,290
c1=card(CW,CH);c1.alpha_composite(citi,((CW-250)//2,(CH-250)//2))
c2=card(CW,CH);c2.alpha_composite(dec,((CW-dec.width)//2,(CH-dec.height)//2))
def label(txt):
    im=Image.new("RGBA",(700,60),(0,0,0,0));d=ImageDraw.Draw(im)
    d.text((350,30),txt,font=f(B,30),fill=(255,255,255,255),anchor="mm");return im
lab1=spaced("MEDIA PARTNER",f(B,30),(255,255,255,255),8)
lab2=spaced("SPORT PARTNER",f(B,30),(255,255,255,255),8)
call=spaced("FOR ENQUIRIES",f(R,28),(170,170,170,255),8)
num=spaced("6369357792",f(B,96),(255,255,255,255),10)

# (image, center x, center y, start time)
items=[(sig,497,190,0.2),(xmark,725,190,0.5),(und,1188,190,0.8),(lab1,520,520,1.2),(c1,520,700,1.4),(lab2,1400,520,1.8),(c2,1400,700,2.0),(call,960,905,3.0),(num,960,980,3.2)]
ease=lambda t:1-(1-max(0,min(1,t)))**3
os.makedirs("frames",exist_ok=True)
N=FPS*DUR
for i in range(N):
    t=i/FPS
    fr=Image.new("RGBA",(W,H),(0,0,0,255))
    d=ImageDraw.Draw(fr)
    k=ease((t-0.8)/0.8); d.line((960-700*k,385,960+700*k,385),fill=(255,255,255,255),width=3)
    for im,x,y,s in items:
        a=ease((t-s)/0.7)
        if a<=0: continue
        y2=y+int(30*(1-a))
        g=im.copy();al=g.getchannel("A").point(lambda v:int(v*a));g.putalpha(al)
        fr.alpha_composite(g,(x-g.width//2,y2-g.height//2))
    if t>DUR-0.6:
        o=Image.new("RGBA",(W,H),(0,0,0,int(255*(t-(DUR-0.6))/0.6)));fr.alpha_composite(o)
    fr.convert("RGB").save(f"frames/{i:04d}.png")
    if i==N-30: fr.convert("RGB").save("preview.png")
subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(FPS),"-i","frames/%04d.png","-c:v","libx264","-pix_fmt","yuv420p","-crf","16","outro.mp4"],check=True)
