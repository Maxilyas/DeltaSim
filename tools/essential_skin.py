"""Bake the decorative layers of the Essential view. No game assets needed."""
import math
from random import Random
from pathlib import Path
from PIL import Image, ImageDraw

ART = Path(__file__).resolve().parents[1] / 'DeltaSim' / 'Art'


def horizon():
    rng = Random(534)
    sky = Image.new("RGB", (512, 512))
    px = sky.load()
    for x in range(512):
        u = (x - 256) / 256
        curtain = 235 - 84 * abs(u) + 32 * math.sin(6*u) + 13 * math.cos(8*u)
        for y in range(512):
            mist = math.exp(-((y-280)/108)**2 - (u/1.1)**2)
            rays = math.exp(-((y-curtain)/82)**2) * (.55 + .3*math.sin(13*u+.011*y) + .13*rng.random())
            violet = math.exp(-((y-190)/118)**2 - ((u+.6)/.57)**2)
            px[x,y] = (int(10+28*mist+49*violet), int(20+106*mist+88*rays+18*violet),
                       min(255, int(38+114*mist+64*rays+84*violet)))
    sky = sky.resize((1024, 1024))
    d = ImageDraw.Draw(sky)
    for _ in range(360):
        x, y = rng.randrange(1024), rng.randrange(144,620)
        r = rng.choice([1,1,1,2])
        d.ellipse((x-r,y-r,x+r,y+r), rng.choice(['#73bacb','#7283ad','#b4fff7']))
    # A segmented astrolabe, concentric with the character model.
    for r, color in [(318,'#466488'),(309,'#6fb3cc'),(276,'#8bd7db'),(265,'#507a9f')]:
        for a in range(0,360,45):
            d.arc((512-r,488-r,512+r,488+r),a+2,a+43,color,width=2)
    for i in range(120):
        a = i * math.pi / 60
        def at(r):
            return 512+r*math.cos(a),488+r*math.sin(a)
        if i % 15 == 0:
            x,y = at(309)
            d.polygon([(x-11,y),(x,y-11),(x+11,y),(x,y+11)],'#12283f','#9ce9e7',width=2)
            d.polygon([(x-5,y),(x,y-5),(x+5,y),(x,y+5)],'#79f6e5')
        else:
            d.line([at(286),at(300 if i%5==0 else 291)],'#86c2d7',2)
    for x,y in [(175,357),(778,182),(300,161),(899,271),(227,240),(663,175)]:
        d.polygon([(x-7,y),(x-2,y-2),(x,y-12),(x+2,y-2),(x+7,y),(x+2,y+2),(x,y+12),(x-2,y+2)],'#defbff')
    for layer,(base,light) in enumerate([('#44648e','#91bfdb'),('#274b70','#5386a2'),('#143350','#295a77')]):
        for x in range(-80,1250,95):
            y = int(600 + layer*60 - abs(x-512)*.35 + rng.randrange(-65,75))
            d.polygon([(x-247,y+252),(x-35,y+46),(x,y),(x+35,y+28),(x+208,y+246)],base)
            d.polygon([(x-35,y+46),(x,y),(x+35,y+28),(x+15,y+22),(x+49,y+80),
                       (x+10,y+44),(x-8,y+65),(x-7,y+24),(x-82,y+111)],light)
    for x,y,w in [(741,538,32),(770,485,41),(804,508,25),(827,463,35),(857,526,26)]:
        d.rectangle((x,y,x+w,700),'#162e50')
        d.rectangle((x,y,x+5,678),'#356077')
        d.polygon([(x-4,y),(x+w//2,y-w*2),(x+w+4,y)],'#12213c')
        for k in range(3):
            d.rectangle((x+10,y+14+k*27,x+13,y+24+k*27),'#baf3dd')
    for n,c in enumerate(('#102643','#0d1e34','#091526')):
        for x in range(-10,1050,5):
            y = 772+n*65 - int(abs(x-512)*.48) + int(22*math.sin(x/54+n))
            d.line((x,y,x,1024),c,10)
            h = rng.randrange(35,90+n*30)
            for k in range(4):
                t = y-h+k*h//5
                d.polygon([(x,t),(x-6-4*k,t+h//2),(x+6+4*k,t+h//2)],c)
    d.rectangle((0,865,1024,1024),'#091526')
    for r,t,c in [(340,48,'#213d55'),(319,42,'#407283'),(308,38,'#78f4ea'),(297,35,'#2594a9'),(273,32,'#42728b')]:
        d.ellipse((512-r,803-t,512+r,803+t),'#102238',c,2)
    sky.resize((512,512), Image.Resampling.LANCZOS).save(ART/'horizon.tga')


def current():
    # A quiet, non-quantitative wave behind the DPS readout.
    im = Image.new('RGB',(512, 128))
    d = ImageDraw.Draw(im)
    for x in range(512):
        for y in range(128):
            a = math.exp(-((x-428)/167)**2-((y-77)/77)**2)
            b = math.exp(-((x-63)/176)**2-((y-100)/92)**2)
            im.putpixel((x,y),(int(16+6*b),int(31+41*a+13*b),int(51+42*a+26*b)))
    curves = Image.new("L", (1536,384))
    pen = ImageDraw.Draw(curves)
    for k in range(24):
        points = [(x, int(3*(81+k*1.6+(21-k*.4)*math.sin(.025*x/3+.086*k))))
                  for x in range(630,1536)]
        pen.line(points, 110+k*4, width=2)
    mask = curves.resize(im.size, Image.Resampling.LANCZOS)
    for x in range(210,512):
        fade = min(1, (x-210)**2/43000)
        for y in range(128):
            mask.putpixel((x,y),int(mask.getpixel((x,y))*fade))
    im.paste("#58ede2",(0,0,512,128),mask)
    im.save(ART/'current.tga')


if __name__ == '__main__':
    horizon()
    current()
