"""Original vector-like interface textures, baked into power-of-two WoW TGA files."""
from pathlib import Path
from PIL import Image,ImageDraw
import math
folder=Path(__file__).resolve().parents[1]/'DeltaSim'/'Art'
folder.mkdir(exist_ok=True)
def save(im,name):
    im.save(folder/(name+'.tga'))
def symbol(name,lines,solid=(),circles=()):
    im=Image.new('RGBA',(256,256));d=ImageDraw.Draw(im)
    def xy(row):return [(x*8,y*8) for x,y in row]
    for path in lines:d.line(xy(path),'white',width=18,joint='curve')
    for path in solid:d.polygon(xy(path),'white')
    for x,y,r in circles:d.ellipse(((x-r)*8,(y-r)*8,(x+r)*8,(y+r)*8),outline='white',width=17)
    save(im.resize((64,64),Image.Resampling.LANCZOS),name)
star=[(16,2),(20,11),(30,12),(23,19),(25,29),(16,24),(7,29),(9,19),(2,12),(12,11),(16,2)]
symbol('star',[star])
symbol('pinned',[],[star])
symbol('mark',[],[[(1,29),(16,2),(27,22),(21,22),(16,12),(9,24),(28,24),(31,29)],[(13,22),(16,16),(19,22)]])
symbol('tab9',[[(3,4),(3,28),(30,28)],[(8,23),(8,17)],[(14,23),(14,12)],[(20,23),(20,15)],[(26,23),(26,6)]])
symbol('tab1',[[(4,18),(10,18),(13,9),(18,24),(22,14),(24,18),(29,18)]],[],[(16,16,14)])
symbol('tab2',[[(6,8),(13,4),(16,8),(19,4),(26,8),(24,16),(24,26),(8,26),(8,16),(6,8)],[(6,8),(3,15),(8,17)],[(26,8),(29,15),(24,17)],[(8,20),(24,20)]])
symbol('tab3',[[(16,8),(16,14),(6,14),(6,20)],[(16,14),(26,14),(26,20)],[(16,14),(16,20)]],[],[(16,5,3),(6,24,3),(16,24,3),(26,24,3)])
symbol('tab4',[[(10,4),(22,4)],[(12,5),(12,12),(5,23),(6,27),(26,27),(27,23),(20,12),(20,5)],[(9,19),(23,19)]],[],[(15,23,1),(20,22,1)])
symbol('tab5',[[(16,1),(16,9)],[(16,23),(16,31)],[(1,16),(9,16)],[(23,16),(31,16)]],[],[(16,16,11),(16,16,2)])
symbol('tab6',[[(3,10),(16,3),(29,10),(16,17),(3,10)],[(3,16),(16,23),(29,16)],[(3,22),(16,29),(29,22)]])
symbol('tab7',[[(3,15),(3,11),(7,6),(25,6),(29,11),(29,26),(3,26),(3,15),(13,15)],[(19,15),(29,15)],[(13,13),(19,13),(19,19),(13,19),(13,13)],[(8,7),(8,25)],[(24,7),(24,25)]])
symbol('undo',[[(5,14),(18,14),(23,15),(26,19),(26,23),(24,27)],[(12,6),(4,14),(12,22)]])
symbol('bolt',[],[[(18,2),(5,18),(14,18),(11,30),(27,12),(18,12),(22,2)]])
symbol('next',[[(7,6),(16,16),(7,26)],[(17,6),(26,16),(17,26)]])
symbol('swap',[[(3,10),(28,10),(22,4)],[(28,22),(3,22),(9,28)]])
symbol('tick',[[(4,16),(12,24),(28,7)]])
def wash(name,start,end):
    im=Image.new('RGBA',(256,8))
    for x in range(256):
        c=tuple(round(a+(b-a)*x/255) for a,b in zip(start,end))
        for y in range(8):im.putpixel((x,y),c+(255,))
    save(im,name)
wash('run',(66,244,218),(89,191,255))
wash('cool',(53,213,220),(97,245,206))
wash('violet',(103,116,194),(167,147,250))
im=Image.new('RGBA',(1024,128))
for x in range(1024):
    for y in range(128):
        level=math.exp(-((x-865)/235)**2-((y-70)/115)**2)
        glow=math.exp(-((x-85)/237)**2-((y-137)/121)**2)
        grid=3 if x%24==0 or y%24==0 else 0
        im.putpixel((x,y),(13+int(14*glow),24+int(36*level+7*glow)+grid,43+int(24*level+27*glow)+grid,255))
d=ImageDraw.Draw(im)
for x in [309,650]:
    d.line([(x+18,0),(x-8,127)],'#2e475b',1)
for x in range(833,1020,8):
    d.line([(x,0),(x-2,7 if x%32==1 else 3)],'#317279')
for x in range(4,1024,24):
    d.line([(x,127),(x+18,127)],'#243c52')
for y in [0,127]:d.line([(0,y),(37,y)],'#6cebe1',2)
save(im,'readout')

# 0.5.0. Original geometry, gradients and an offline stand-in for the 3D preview.
from random import Random
rng=Random(17017)
def canvas(w,h,base,glow,glow2=(0,0,0)):
    im=Image.new('RGBA',(w,h));px=im.load()
    for y in range(h):
        for x in range(w):
            a=math.exp(-((x/w-.50)/.276)**2-((y/h-.55)/.43)**2)
            b=math.exp(-((x/w-.28)/.38)**2-((y/h-.34)/.48)**2)
            px[x,y]=tuple(min(255,int(c+a*g+b*k)) for c,g,k in zip(base,glow,glow2))+(255,)
    return im,ImageDraw.Draw(im)
im,d=canvas(512,512,(10,18,35),(4,84,86),(46,15,65))
for x in range(0,512,24):
    for y in range(0,512,24):
        if 110<x<410:d.point((x,y),'#63728E')
for r in (113,121,135,150):
    for a in range(20,360,60):
        d.arc((256-r,212-r,256+r,212+r),a,a+(33 if r==150 else 54),'#456283' if r>135 else '#398895')
for angle in range(0,360,3):
    a=angle*math.pi/180
    pt=lambda r:(256+math.cos(a)*r,212+math.sin(a)*r)
    d.line([pt(124),pt(131 if angle%15==0 else 126)],'#36AFB2' if angle%15==0 else '#306A83',1)
for layer,c in enumerate(['#183756','#162E49','#10213B','#0C1A31']):
    x=65;pts=[(65,400)]
    while x<457:
        y=316+24*layer+rng.randrange(-40,10)-.12*abs(x-256)
        pts.extend([(x,y+20),(x+18,y),(x+22,y+8)])
        x+=rng.randrange(13,36)
    d.polygon(pts+[(455,425),(59,425)],c)
for i in range(120):
    x=rng.randint(101,411);y=rng.randint(66,404)
    w=1 if i%7 else 2
    d.line([(x,y),(x+w-1,y-w)],rng.choice(['#5374A0','#268C9D','#80FFF2','#758EBB']))
for r,t,c in [(159,23,'#21435A'),(150,19,'#317284'),(143,17,'#41E3D0'),(135,15,'#2E858D'),(117,11,'#327584')]:
    d.ellipse((256-r,392-t,256+r,392+t),outline=c)
for x in [9,502]:
    dx=1 if x==9 else -1
    for y in [10,501]:
        dy=1 if y==10 else -1
        d.line([(x+dx*71,y),(x+dx*9,y),(x,y+dy*9),(x,y+dy*34)],'#456486',1)
        d.line([(x+dx*25,y+dy*4),(x+dx*11,y+dy*4)],'#68F8E2',2)
save(im,'scene')
im,d=canvas(512,128,(9,27,42),(1,20,25),(11,6,36))
for i in range(14):
    d.line((338+i*15,127,411+i*15,0),'#183649',1)
for x in range(4,510,9):d.line((x,127,x+1,122 if x%36==4 else 125),'#257284')
d.line((0,0,130,0),'#4CFFE0',2);d.line((511,74,511,128),'#5A91E4',2)
save(im,'meter')
im,d=canvas(1024,64,(9,16,30),(0,11,15),(12,7,24))
for x in range(24,480,12):d.line((x,63,x+9,53),'#17283A')
save(im,'strip')
im=Image.new("RGBA",(512,128));d=ImageDraw.Draw(im)
pts=[(0,63),(70,63),(110,50),(145,79),(189,10),(234,117),(278,48),(300,70),(336,28),(363,63),(427,63),(460,49),(488,63),(512,63)]
for w,c in [(30,(255,255,255,10)),(16,(255,255,255,36)),(6,(255,255,255,255))]:d.line(pts,c,w,joint='curve')
save(im,'pulse')
statlines=[
[[(6,26),(24,8),(28,4),(27,11),(12,25)],[(4,17),(15,28)]],
[[(20,2),(6,18),(15,18),(12,30),(27,13),(18,13),(20,2)]],
[[(6,26),(26,6)]],
[[(4,16),(12,16)],[(20,16),(28,16)],[(16,4),(16,12)],[(16,20),(16,28)]],
[[(16,3),(27,8),(25,21),(16,29),(7,21),(5,8),(16,3)],[(11,15),(15,19),(21,12)]],
[[(4,7),(14,16),(4,25)],[(16,7),(26,16),(16,25)]],
[[(4,25),(16,13),(28,25)],[(4,16),(16,4),(28,16)]],
[[(10,5),(22,5)],[(12,5),(12,12),(5,24),(7,27),(25,27),(27,24),(20,12),(20,5)],[(10,19),(22,19)]],
[[(5,4),(8,12),(5,18),(10,22),(11,27),(21,27),(22,22),(27,18),(24,12),(27,4),(21,8),(11,8),(5,4)],[(10,15),(14,17)],[(22,15),(18,17)]]]
for i,lines in enumerate(statlines):
    symbol(('stat'+str(i+1) if i<6 else 'prep'+str(i-5)),lines,circles={2:[(9,9,4),(23,23,4)],3:[(16,16,11)]}.get(i,[]))
for j,c in enumerate([(215,117,129),(68,238,215),(173,138,248)],1):
    im,d=canvas(512,64,(14,24,44),(3,3,7),tuple(int(a*.17) for a in c))
    d.line((0,0,0,63),c,5)
    for x in range(405,504,20):d.line((x,63,x+37,0),tuple(int(a*.30) for a in c),2)
    save(im,'school'+str(j))
    im=Image.open(folder/('stat'+str([2,1,5][j-1])+'.tga')).convert('RGBA')
    tinted=Image.new('RGBA',im.size,c);tinted.putalpha(im.getchannel('A'));save(tinted,'spec'+str(j))
for name,c in [('gem','#4CF5E2'),('changed','#BEA2FF'),('focus','#7FFFF0')]:
    im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im)
    if name=='focus':
        for x in (0,63):
            for y in (0,63):
                d.line([(x+(1 if not x else -1)*13,y),(x,y),(x,y+(1 if not y else -1)*13)],c,3)
    else:
        d.polygon([(32,2),(62,32),(32,62),(2,32)],'#071527')
        d.polygon([(32,10),(54,32),(32,54),(10,32)],c)
        if name=='gem':d.polygon([(32,22),(42,32),(32,42),(22,32)],'#166971')
        else:d.line([(18,32),(29,41),(46,23)],'#32154D',5)
    save(im,name)


im=Image.new("RGBA",(1024,1024));d=ImageDraw.Draw(im)
def poly(c,*coords):
    d.polygon([(x*4,y*4) for x,y in zip(coords[::2],coords[1::2])],c)
base='#0A1226';rim='#488AA6';silver='#99C6DB';mid='#24355B';sash='#5A407F';aqua='#69F9E3'
def pair(c,*v):
    poly(c,*v);poly(c,*[a if i%2 else 256-a for i,a in enumerate(v)])
pair(base,128,95,96,98,93,136,82,160,79,186,68,227,54,237,50,245,81,245,95,230,101,201,110,183,116,151,128,137)
pair(mid,101,125,94,153,95,167,111,144,122,134)
pair(rim,104,144,85,157,83,180,99,195,111,171)
pair(base,103,147,86,159,93,178,99,186,106,169)
pair(sash,96,184,80,172,78,185,96,201)
pair(mid,79,186,71,225,86,218,93,200)
pair(silver,77,204,89,210,90,205)
pair(rim,66,231,53,239,81,238,88,225,78,231)
pair(base,102,49,71,56,55,92,42,138,52,146,69,134,85,93,102,83)
pair(mid,61,83,48,120,67,116,81,87)
pair(sash,62,85,56,103,76,96,83,86)
pair(rim,53,112,71,102,63,122,48,131)
pair(aqua,54,113,65,108,52,119)
pair(silver,47,135,49,145,18,190,17,177)
pair(aqua,17,190,33,156,17,176)
pair('#7E6997',32,127,45,138,60,141,63,148,42,142)
poly(base,87,51,128,41,169,51,159,91,168,122,128,152,88,122,97,91)
pair(mid,81,50,103,45,128,76,128,103,96,87)
pair(rim,93,63,127,83,101,78)
pair(sash,101,83,128,95,128,101,101,91)
pair(mid,102,95,128,107,128,118,102,107)
pair(rim,50,77,65,48,97,43,105,63,87,82,79,74,57,81,45,88)
pair(base,49,83,67,53,95,47,101,64,86,74,79,69)
pair('#394972',59,69,68,55,90,52,77,62)
pair(aqua,52,45,78,58,67,62)
pair(rim,89,108,128,116,128,128,86,118)
pair(sash,103,121,128,130,128,167,115,153)
poly(base,128,107,142,121,128,135,114,121)
poly(aqua,128,113,135,121,128,128,121,121)
poly(base,98,44,106,17,128,4,150,17,158,44,142,65,128,76,114,65)
pair('#48608A',96,47,104,16,128,3,128,16,110,26,103,44,115,61)
pair(mid,102,32,106,17,128,6,128,14,113,22)
pair('#6B4E90',107,43,115,30,128,22,128,27,118,31)
pair(aqua,111,38,124,40,124,43,115,42)
pair('#353459',109,46,128,49,128,60,118,55)
pair(rim,106,53,128,64,128,68,117,62)
pair(silver,112,68,128,75,128,79)
save(im.resize((512,512),Image.Resampling.LANCZOS),'shadow')


# Small original illustrated badges, also used when client paintings are not available.
symbol('down',[[(7,12),(16,21),(25,12)]])
symbol('forward',[[(10,6),(20,16),(10,26)]])
symbol('back',[[(21,6),(11,16),(21,26)]])
symbol('tick',[[(5,16),(13,24),(27,8)]])
symbol('coin',[],[],[(16,16,13),(16,16,8)])
def vista(index,palette):
    sky,glow,middle,base,light=palette
    im=Image.new("RGBA",(384,384),sky)
    d=ImageDraw.Draw(im)
    def rgb(a):return tuple(bytes.fromhex(a[1:]))
    for y in range(384):
        u=max(0,1-abs(y-227)/243)
        d.line((0,y,384,y),tuple(round(a+(b-a)*u) for a,b in zip(rgb(sky),rgb(glow))))
    x=117 if index%2 else 247
    d.ellipse((x-64,58,x+64,186),light)
    for n in range(19):
        x=(n*89+index*17)%384;y=14+((n*63+index*23)%156)
        d.ellipse((x,y,x+3,y+3),light)
    for j in range(2):
        pts=[(x,(221+j*66)-int(abs(math.sin((x+index*63)/(39+j*11)))*85)-int(24*math.sin(x/12))) for x in range(-5,401,12)]
        d.polygon(pts+[(400,390),(-5,390)],middle if j==0 else base)
    def tower(x,y,w):
        d.rectangle((x-w,y,x+w,320),base)
        d.polygon([(x-w-10,y),(x,y-75),(x+w+10,y)],base)
        d.line((x,y-92,x,y),base,6)
        for sy in range(y+16,270,37):d.rectangle((x-3,sy,x+3,sy+15),light)
    if index in (1,3,5):
        for x,y,w in [(100,191,19),(160,139,25),(215,209,18),(264,185,22)]:tower(x,y,w)
        d.rectangle((99,240,272,310),base)
        d.ellipse((157,251,214,318),glow)
        d.rectangle((157,283,214,318),glow)
        d.polygon([(171,306),(201,306),(281,384),(56,384)],middle)
    else:
        for x in (4,45,91,325,353,380):
            y=(x*23+index*29)%109+85
            for z in range(y,270,41):d.polygon([(x,z),(x-47,z+100),(x+47,z+100)],base)
        d.polygon([(173,235),(229,235),(173,285),(242,309),(207,334),(298,384),(87,384),(185,309),(143,289)],glow)
    save(im.resize((128,128),Image.Resampling.LANCZOS),'vista'+str(index))
for i,colors in enumerate([
    ('#112b53','#3ebab4','#246077','#0a263e','#f3e590'),
    ('#281830','#ea7234','#96352d','#251c34','#ffe387'),
    ('#24245d','#8281df','#404981','#1c2147','#cdf4ff'),
    ('#270e43','#ab62cb','#553780','#1c1636','#ffe8cb'),
    ('#103546','#9bd073','#337365','#0f303e','#fff3b7'),
    ('#0b2450','#399ed0','#264f84','#0f1f3a','#bdf3f7')]):vista(i,colors)
