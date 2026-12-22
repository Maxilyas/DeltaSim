"""The icon, the avatar and the presentation animation of DeltaSim, in the material of its windows.

    python tools/branding.py              icon and avatar: DeltaSim/Art/icon.tga, docs/media/deltasim.png
    python tools/branding.py --animation  docs/media/deltasim.gif and docs/media/en/deltasim.gif, from the pictures of
                                          tests/pictures.py --publish, then with --english

Only original material: the stone of tools/forge, the mark below, the open font of the previews."""
import sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
ROOT=Path(__file__).resolve().parents[1]
MEDIA=ROOT/'docs'/'media'
GOLD,BRONZE,DARK,CREAM,DIM=(255,210,26),(160,138,85),(10,9,8),(239,232,218),(196,188,174)
OUTER=[(1,29),(16,2),(27,22),(21,22),(16,12),(9,24),(28,24),(31,29)]
INNER=[(13,22),(16,16),(19,22)]

def font(size):return ImageFont.truetype(str(ROOT/'.ref/fonts/Marcellus-Regular.ttf'),size)
def stone(w,h,light=1.0):
    tile=Image.open(ROOT/'DeltaSim/Art/native_stone.tga').convert('RGB')
    out=Image.new('RGB',(w,h))
    for y in range(0,h,tile.height):
        for x in range(0,w,tile.width):out.paste(tile,(x,y))
    return out.point(lambda v:min(255,int(v*light)))
def fade(size,top,bottom):
    out=Image.new('RGB',(1,size[1]))
    for y in range(size[1]):
        k=y/max(1,size[1]-1);out.putpixel((0,y),tuple(round(a+(b-a)*k) for a,b in zip(top,bottom)))
    return out.resize(size)
def mark(img,x,y,w):
    """The triangle of DeltaSim, in struck gold with a soft light behind it."""
    s=4;size=(img.width*s,img.height*s)
    mask=Image.new('L',size);d=ImageDraw.Draw(mask)
    def path(points):return [((x+(i-1)*w/30)*s,(y+(j-2)*w/30)*s) for i,j in points]
    d.polygon(path(OUTER),fill=255);d.polygon(path(INNER),fill=255)
    mask=mask.resize(img.size,Image.Resampling.LANCZOS)
    glow=mask.filter(ImageFilter.GaussianBlur(w*.10)).point(lambda v:int(v*.45))
    img.paste((214,150,24),mask=glow)
    shade=ImageChops.offset(mask,0,max(1,round(w*.018)));img.paste((0,0,0),mask=shade.point(lambda v:int(v*.8)))
    img.paste(fade(img.size,(255,233,140),(196,136,18)),mask=mask)
def frame(img,t):
    """Bronze between two dark lines, like the edge of the window."""
    d=ImageDraw.Draw(img);w,h=img.size
    for k in range(t):
        if k<t*.25 or k>=t*.75:color=DARK
        else:color=tuple(round(a+(b-a)*(k/t-.25)*2) for a,b in zip((176,156,112),(96,80,54)))
        d.rectangle((k,k,w-1-k,h-1-k),outline=color)
def icon(size):
    big=stone(256,256,1.25);mark(big,46,48,164)
    out=big.resize((size,size),Image.Resampling.LANCZOS);frame(out,max(3,size//20));return out

def pictures():
    icon(64).convert('RGBA').save(ROOT/'DeltaSim/Art/icon.tga')
    avatar=stone(400,400,1.2);mark(avatar,76,78,248);frame(avatar,14);avatar.save(MEDIA/'deltasim.png')
    print('icon.tga, deltasim.png')

# What the animation shows: a picture of docs/media, the part of it, a title and one line.
CLASSES='Voleur, Chasseur, Paladin'
SLIDES=[
    ('equipement.jpg','Est-ce mieux ?','La réponse d’abord, puis le gain et sa marge.'),
    ('objectifs.jpg','Où trouver mieux ?','Du plus facile au plus dur, selon ce que tu as vaincu.'),
    ('carte-23.png','Du niveau 1 au niveau 60','Quoi mettre, quoi placer, quoi apprendre, où aller.'),
    ('atelier-pieces.jpg','Et si je changeais ceci ?','Tout le jeu sur ton personnage d’essai, mesuré en direct.'),
    ('tenue-ideale.jpg','La tenue à viser','La meilleure de tout le jeu pour ton personnage.'),
]
ENGLISH=[
    ('en/equipement.jpg','Is it an upgrade?','The answer first, then the gain and its margin.'),
    ('en/objectifs.jpg','Where to find better?','From easy to hard, based on what you have killed.'),
    ('en/carte-23.png','From level 1 to 60','What to wear, what to learn, where to go.'),
    ('en/atelier-pieces.jpg','What if I changed this?','The whole game on your trial character, measured live.'),
    ('en/tenue-ideale.jpg','The gear to aim for','The best in the whole game for your character.'),
]
def animation(slides=SLIDES,classes=CLASSES,target='deltasim.gif'):
    W,H=1120,560
    frames,times=[],[]
    left=360
    shots=[]
    for name,title,line in slides:
        path=MEDIA/name
        if not path.exists():print('missing',name);continue
        shot=Image.open(path).convert('RGB');k=min((W-left-24)/shot.width,(H-48)/shot.height)
        shots.append((shot.resize((round(shot.width*k),round(shot.height*k)),Image.Resampling.LANCZOS),title,line))
    def slide(shot,title,line):
        img=stone(W,H,1.05);d=ImageDraw.Draw(img)
        mark(img,34,40,58);d=ImageDraw.Draw(img)
        d.text((106,69),'DeltaSim',font=font(42),fill=GOLD,anchor='lm')
        d.text((34,132),'WoW Forever',font=font(20),fill=DIM,anchor='lm')
        y=220
        for part in wrap(d,title,font(30),left-60):d.text((34,y),part,font=font(30),fill=CREAM,anchor='lm');y+=38
        y+=12
        for part in wrap(d,line,font(19),left-60):d.text((34,y),part,font=font(19),fill=DIM,anchor='lm');y+=27
        d.text((34,H-64),'/dsim',font=font(26),fill=GOLD,anchor='lm')
        d.text((34,H-34),classes,font=font(17),fill=DIM,anchor='lm')
        box=(left+(W-left-24-shot.width)//2,(H-shot.height)//2)
        img.paste(shot,box);frame(img,8);return img
    all_=[slide(*s) for s in shots]
    for j,img in enumerate(all_):
        frames.append(img);times.append(3400)
        after=all_[(j+1)%len(all_)]
        for k in (.33,.66):frames.append(Image.blend(img,after,k));times.append(70)
    palette=[colours(f) for f in frames]
    palette[0].save(MEDIA/target,save_all=True,append_images=palette[1:],duration=times,loop=0,optimize=True)
    print(target,len(frames),round((MEDIA/target).stat().st_size/1e6,2),'Mo')
def colours(img):
    """256 colours chosen with more weight for the few vivid pixels: green gains, gold titles, red buttons."""
    import numpy as np
    a=np.asarray(img).reshape(-1,3);vivid=a[(a.max(1).astype(int)-a.min(1))>90]
    # The colours that carry a meaning keep their exact shade (Native.lua).
    signs=np.array([[int(c[i:i+2],16)*k//10 for i in (0,2,4)] for c in ('45E650','3FD14A','FF6A55','FFC04D','FFD21A','C98BFF','7FB2FF') for k in (10,8,6,4)],a.dtype)
    pool=np.concatenate([a[::3]]+[vivid]*4+[np.repeat(signs,max(1,len(a)//160),0)]);side=int(len(pool)**.5)
    table=Image.fromarray(pool[:side*side].reshape(side,side,3)).quantize(256,method=Image.Quantize.MEDIANCUT)
    return img.quantize(palette=table,dither=Image.Dither.NONE)
def wrap(d,text,f,w):
    lines=['']
    text=text.replace(' ?','\u00a0?')
    for word in text.split(' '):
        trial=(lines[-1]+' '+word).strip()
        if lines[-1] and d.textlength(trial,font=f)>w:lines.append(word)
        else:lines[-1]=trial
    return [line.replace('\u00a0',' ') for line in lines]
if __name__=='__main__':
    pictures()
    if '--animation' in sys.argv:animation();animation(ENGLISH,'Rogue, Hunter, Paladin','en/deltasim.gif')
