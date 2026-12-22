"""The icon and the avatar of DeltaSim, in the material of its windows: DeltaSim/Art/icon.tga, docs/media/deltasim.png.

    python tools/branding.py

tools/showcase.py uses the same material for the animation and the pictures of the CurseForge page. Only original
material: the stone of tools/forge, the mark below, the open font of the previews."""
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

if __name__=='__main__':pictures()
