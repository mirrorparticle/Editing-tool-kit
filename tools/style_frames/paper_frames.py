import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
S=sys.argv[1]; K=S+'/kit'
W,H=1920,1080
F=lambda n,s: ImageFont.truetype(S+'/'+n+'.ttf', s)
def load(n): return Image.open(K+'/'+n).convert('RGBA')
def shadow(im, off=(14,20), blur=18, op=110):
    a=im.split()[3]; sh=Image.new('RGBA', im.size, (0,0,0,0)); blk=Image.new('RGBA', im.size,(20,15,10,op))
    sh.paste(blk,(0,0),a); pad=60; c=Image.new('RGBA',(im.width+pad*2,im.height+pad*2),(0,0,0,0)); c.paste(sh,(pad+off[0],pad+off[1]),sh)
    return c.filter(ImageFilter.GaussianBlur(blur)), pad
def place(bg, im, xy, rot=0, sh=True):
    im=im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if sh:
        s,pad=shadow(im); bg.alpha_composite(s,(int(xy[0]-pad), int(xy[1]-pad)))
    bg.alpha_composite(im,(int(xy[0]),int(xy[1])))
def cutout(photo, kind, size, bw=False, rim=True):
    m=Image.open(K+f'/torn_matte_{kind}.png').resize(size)
    p=ImageOps.fit(photo.convert('RGB'), size)
    if bw: p=ImageOps.grayscale(p).convert('RGB'); p=ImageOps.autocontrast(p, cutoff=1)
    out=Image.new('RGBA', size,(0,0,0,0)); out.paste(p,(0,0),m)
    if rim:
        r=load(f'torn_rim_{kind}.png').resize(size); r.alpha_composite(out); return r
    return out
def tape(bg, xy, rot, i=1, scale=1.0):
    t=load(f'tape_{i}.png'); t=t.resize((int(t.width*scale),int(t.height*scale)))
    place(bg, t, xy, rot, sh=False)
def strip(text, font, color=(20,20,20), kind='white', pad=(70,40), sub=None, subfont=None, hl=None):
    f=font; bbox=f.getbbox(text); tw,th=bbox[2]-bbox[0], bbox[3]-bbox[1]
    h=th+pad[1]*2+(subfont.size+16 if sub else 0); w=tw+pad[0]*2
    st=load(f'strip_{kind}.png').resize((w,h)); d=ImageDraw.Draw(st)
    if hl:  # highlighter UNDER the ink
        d.rectangle([pad[0]-12, pad[1]+th*0.35, pad[0]+tw+12, pad[1]+th+10], fill=hl)
    d.text((pad[0]-bbox[0], pad[1]-bbox[1]), text, font=f, fill=color)
    if sub: d.text((pad[0], pad[1]+th+18), sub, font=subfont, fill=(90,80,70))
    return st
def marker_circle(d, box, col=(214,40,40,235), w=9, turns=1.12, seed=1):
    x0,y0,x1,y1=box; cx,cy=(x0+x1)/2,(y0+y1)/2; rx,ry=(x1-x0)/2+28,(y1-y0)/2+22
    rng=np.random.default_rng(seed); pts=[]
    for i in range(90):
        a=-1.9+i/89*math.pi*2*turns; j=1+0.04*math.sin(i*0.37+seed)+0.02*rng.standard_normal()
        pts.append((cx+rx*j*(1+0.05*i/90)*math.cos(a), cy+ry*j*(1+0.05*i/90)*math.sin(a)))
    d.line(pts, fill=col, width=w, joint='curve')
def grain(bg):
    g=load('grain_overlay.png'); bg.alpha_composite(g)

# ---------- FRAME 1: cold open ----------
bg=load('paper_cream.png')
ph=Image.new('RGB',(900,600),(120,112,100)); d=ImageDraw.Draw(ph)
d.rectangle([0,0,899,599], fill=(150,142,128)); d.text((60,250),"PHOTO: voters queue at a polling booth\n(PIB, Wikimedia Commons, GODL-India)", font=F('typewriter',34), fill=(245,240,230))
place(bg, cutout(ph,'wide',(900,600)), (110,170), rot=3)
tape(bg,(330,140),-8,1); tape(bg,(760,700),12,2)
num=strip("2,29,46,182", F('anton-latin-400-normal',190), color=(25,22,20), sub="VOTES FOR ONE PARTY  ·  LOK SABHA 2014", subfont=F('typewriter',34))
place(bg, num, (880,560), rot=-2.5)
d=ImageDraw.Draw(bg); d.text((1020,890),"= more than all of Sri Lanka!", font=F('marker',52), fill=(200,40,40))
d.line([(1010,965),(1760,950)], fill=(200,40,40,220), width=6)
tape(bg,(1560,520),-15,3,0.8)
grain(bg); bg.convert('RGB').save(S+'/frame1_coldopen.png')

# ---------- FRAME 2: the evidence, printed and pinned ----------
bg=load('paper_kraft.png')
r1=Image.open(S+'/r1.png').convert('RGB').crop((0,0,960,1000))
sheet=cutout(r1,'tall',(760,920),rim=False)
place(bg, sheet, (180,70), rot=-2)
tape(bg,(330,40),-6,1,1.1); tape(bg,(760,60),8,2,1.0)
d=ImageDraw.Draw(bg)
zero=strip("0 MPs", F('anton-latin-400-normal',230), color=(205,30,30), kind='white', pad=(60,30))
place(bg, zero, (1050,250), rot=4)
d.text((1080,640),"2,29,46,182 votes.", font=F('marker',64), fill=(30,28,25))
d.text((1080,725),"Not one seat.", font=F('marker',64), fill=(200,35,35))
tape(bg,(1280,215),-10,3,0.9)
src=strip("SOURCE: Wikipedia · BSP Lok Sabha results", F('typewriter',30), color=(60,55,50), kind='newsprint', pad=(30,14))
place(bg, src, (1080,860), rot=-1, sh=True)
grain(bg); bg.convert('RGB').save(S+'/frame2_evidence.png')

# ---------- FRAME 3: Ambedkar ----------
bg=load('paper_newsprint.png')
amb=Image.open(S+'/amb.jpg')
place(bg, cutout(amb,'tall',(560,740),bw=True), (120,150), rot=-3)
tape(bg,(250,120),-12,2); tape(bg,(520,830),10,1)
q1=strip("“One man one vote", F('anton-latin-400-normal',120), color=(25,22,20), pad=(50,26))
q2=strip("and one vote", F('anton-latin-400-normal',120), color=(25,22,20), pad=(50,26))
q3=strip("ONE VALUE.”", F('anton-latin-400-normal',150), color=(25,22,20), pad=(50,26), hl=(255,200,61,255))
place(bg,q1,(760,190),rot=-1.5); place(bg,q2,(820,400),rot=1.2); place(bg,q3,(760,600),rot=-2)
d=ImageDraw.Draw(bg)
d.text((780,880),"Dr. B.R. Ambedkar · 25 Nov 1949", font=F('typewriter',40), fill=(60,55,50))
marker_circle(d,(790,600,1390,790),seed=3)
grain(bg); bg.convert('RGB').save(S+'/frame3_quote.png')
print('frames ok')
