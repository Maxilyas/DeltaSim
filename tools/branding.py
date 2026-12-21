"""Draw DeltaSim's original project icon and animated DPS example. Run on Windows with Pillow."""
import json, math
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
root=Path(__file__).resolve().parents[1]
folder=root/'docs'/'media'
folder.mkdir(exist_ok=True)
data=json.loads((root/'tests/loot_comparison.json').read_text(encoding="utf-8"))
S=2
W,H=1120,334
navy='#081122'
cyan='#55f1dc'
blue='#57bcff'
white='#f3f7ff'
muted='#a3bad7'
green='#5ef5ac'
def xy(points):
    return [tuple(round(z*S) for z in pt) for pt in points]
def poly(d,points,color):
    d.polygon(xy(points),fill=color)
def line(d,points,color,w=1):
    d.line(xy(points),fill=color,width=round(S*w),joint='curve')
def box(d,x,y,w,h,fill,outline=None,r=8):
    d.rounded_rectangle(xy([(x,y),(x+w,y+h)]),r*S,fill=fill,outline=outline,width=S)
def dot(d,x,y,r,color):
    d.ellipse(xy([(x-r,y-r),(x+r,y+r)]),fill=color)
@lru_cache(None)
def font(size,kind):
    return ImageFont.truetype('C:/Windows/Fonts/'+kind+'.ttf',size*S)
def label(d,x,y,s,size,color=white,kind='seguisb',anchor='lm'):
    d.text((round(x*S),round(y*S)),s,font=font(size,kind),fill=color,anchor=anchor)
def mark(im,x,y,w):
    # Same polygon as the native mark.tga in skin.py.
    mask=Image.new('L',im.size)
    m=ImageDraw.Draw(mask)
    def path(a):return [(x+(i-1)*w/30,y+(j-2)*w/30) for i,j in a]
    poly(m,path([(1,29),(16,2),(27,22),(21,22),(16,12),(9,24),(28,24),(31,29)]),255)
    poly(m,path([(13,22),(16,16),(19,22)]),255)
    im.paste('#0f686c',mask=mask.filter(ImageFilter.GaussianBlur(w*S*.09)))
    gradient=Image.new('RGB',im.size)
    g=ImageDraw.Draw(gradient)
    for i in range(math.ceil(w*S)+1):
        t=i/(w*S)
        g.line([(0,int(y*S)+i),(im.width,int(y*S)+i)],fill=(int(100-36*t),int(253-62*t*t),int(204+51*t)))
    im.paste(gradient,mask=mask)
def field(w,h):
    im=Image.new('RGB',(w*S,h*S),navy)
    d=ImageDraw.Draw(im)
    for i in range(52,0,-1):
        t=(52-i)/52
        dot(d,w*.26,h*.39,i*w/69,(8+int(5*t),17+int(29*t),34+int(36*t)))
    return im
def icon():
    im=field(400,400)
    d=ImageDraw.Draw(im)
    for i in range(17):
        line(d,[(i*32-140,400),(i*32+91,0)],'#102b42')
    for radius in (168,175):
        d.ellipse(xy([(200-radius,200-radius),(200+radius,200+radius)]),outline='#245069',width=2)
    for a in range(0,360,120):
        d.arc(xy([(25,25),(375,375)]),a+3,a+33,fill=cyan,width=5)
    mark(im,70,69,260)
    im.resize((400,400),Image.Resampling.LANCZOS).save(folder/'deltasim.png',optimize=True)
def weapon(d,x,y,ring):
    def p(ps,c):poly(d,[(x+i,y+j) for i,j in ps],c)
    box(d,x,y,64,64,'#201939','#9966db',10)
    if ring:
        for i,col in [(20,'#714832'),(18,'#ffb96a'),(14,'#88502a'),(11,'#181631')]:
            dot(d,x+32,y+38,i,col)
        p([(32,5),(47,18),(32,34),(17,18)],'#f1cf86')
        p([(32,8),(43,18),(32,30),(21,18)],'#8640c8')
        p([(32,8),(32,19),(21,18)],'#eed6ff')
        p([(32,8),(43,18),(32,19)],'#c892ff')
    else:
        p([(9,52),(46,13),(51,18),(14,56)],'#b98456')
        p([(10,53),(48,13),(50,15),(12,55)],'#efbe7b')
        p([(19,7),(27,13),(37,12),(51,26),(55,39),(59,42),(54,48),(43,52),(32,49),(39,42),(33,29),(21,23),(14,25)],'#a79cde')
        p([(19,7),(31,17),(39,16),(48,27),(52,40),(43,47),(38,30),(24,21),(15,23)],'#544d88')
        p([(19,7),(13,15),(10,32),(13,29),(21,23)],'#efeaff')
        p([(59,42),(43,48),(32,49),(42,55),(55,51)],'#e4edff')
        p([(31,18),(38,15),(46,23),(44,31),(36,30)],'#af76fb')
        p([(34,19),(39,17),(43,23),(39,25)],'#ffe1ff')
def num(v):
    return f"{v:,.1f}".replace(',',' ').replace('.',',')
def base():
    im=field(W,H)
    d=ImageDraw.Draw(im)
    for i in range(11):
        line(d,[(292+i*21,334),(485+i*21,0)],'#14314c')
    for i in range(6):
        for j in range(8):
            dot(d,365+i*16-j*3,180+j*16,1,'#245069')
    line(d,[(0,1),(1120,1)],'#1d465f',2)
    line(d,[(0,1),(240,1)],cyan,2)
    mark(im,42,99,81)
    label(d,42,54,'WOW FOREVER     /     NIVEAU 60',17,cyan,'consolab')
    label(d,140,130,'DeltaSim',65,white,'segoeuib')
    label(d,44,214,'Ce butin augmente ton DPS ?',24,white)
    box(d,44,256,89,36,'#133b4b','#277375',6)
    label(d,88,274,'/dsim',20,cyan,'consolab','mm')
    label(d,148,274,'Voleur  ·  Chasseur  ·  Paladin',17,muted)
    box(d,500,24,594,286,'#101e33','#27435d',15)
    label(d,528,54,'GAIN DE DPS',16,cyan,'consolab')
    label(d,1064,54,'2 000 combats',16,muted,'seguisb','rm')
    line(d,[(528,78),(1064,78)],'#284057')
    return im
def pane(im,k):
    d=ImageDraw.Draw(im)
    ring=k>0
    weapon(d,528,100,ring)
    label(d,609,116,'Band of Fallen Ambition' if ring else 'Deathbringer',21,'#d7adff')
    label(d,609,149,('Anneau '+str(k)) if ring else 'Main droite  ·  Croisé',17,muted)
    for i in range(3):
        box(d,1018+17*i,176,11,3,cyan if i==k else '#314861',None,1)
    return im
def frames():
    bg=base()
    for k,index in enumerate((3,5,6)):
        row=data[index]
        template=pane(bg.copy(),k)
        for j in range(32):
            # The next interval slides into place before the card switches.
            t=max(0,(j-22)/9)
            following=data[(5,6,3)[k]]
            q=t*t*(3-2*t)
            im=template.copy()
            d=ImageDraw.Draw(im)
            gain=row['delta']
            label(d,1064,113,'+'+num(gain),42,green,'segoeuib','rm')
            label(d,1064,152,'± '+num(row['margin'])+' à 95 %',16,muted,'seguisb','rm')
            x=530+530*(gain+(following['delta']-gain)*q)/40
            line(d,[(530,214),(1060,214)],'#2a405a',9)
            if x>530:
                line(d,[(530,214),(x,214)],'#238a86',8)
                line(d,[(530,212),(x,212)],cyan,3)
            for i in range(5):
                pos=530+i*132.5
                line(d,[(pos,207),(pos,222)],'#56718c',1)
                label(d,pos,239,str(i*10),14,muted,'consola','mm')
            r=530*(row['margin']+(following['margin']-row['margin'])*q)/40
            line(d,[(x-r,214),(x+r,214)],green,4)
            for a in [x-r,x+r]:line(d,[(a,205),(a,223)],green,2)
            dot(d,x,214,11,'#153e43')
            dot(d,x,214,7,green)
            dot(d,x,214,3,white)
            label(d,528,279,'Équipé   '+num(data[0]['lua'])+' DPS',17,muted)
            label(d,1064,279,'Simulé   '+num(row['lua'])+' DPS',17,white,'seguisb','rm')
            # Small moving light along the left edge of the data panel.
            y=41+(j/31)*249
            line(d,[(500,y),(500,y+9)],cyan,2)
            yield im.resize((W,H),Image.Resampling.LANCZOS)
if __name__=='__main__':
    icon()
    stream=iter(frames())
    first=next(stream)
    colors=Image.new('RGB',(W,2*H))
    colors.paste(first)
    colors.paste(pane(base(),1).resize((W,H)),(0,H))
    palette=colors.quantize(256,method=Image.Quantize.MEDIANCUT)
    def convert(im):return im.quantize(palette=palette,dither=Image.Dither.NONE)
    convert(first).save(folder/'deltasim.gif',save_all=True,append_images=[convert(f) for f in stream],
        duration=100,loop=0,disposal=1,optimize=True)
