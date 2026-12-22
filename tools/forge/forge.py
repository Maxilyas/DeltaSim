"""Original textures of the DeltaSim windows, in the spirit of the game's own: dark stone, bronze edges.

Every piece is drawn here as SVG or computed as noise. Nothing comes from the game's own art.
Needs Node with Playwright and Chromium for the rendering, NumPy and Pillow for the assembly.

    python tools/forge/forge.py            writes DeltaSim/Art/native*.tga and DeltaSim/NativeAtlas.lua

Pieces are drawn at twice the size they have on screen. The stone and the map are separate files."""
import base64,json,subprocess,sys,tempfile
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import eol

DEFS='''<filter id="b1" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="1"/></filter><filter id="b2" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="2.4"/></filter>
<filter id="b6" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="6"/></filter>'''
def fade(name,*stops): return f'<linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1">'+''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o,c in stops)+'</linearGradient>'
pieces=[]
def piece(name,w,h,body,defs='',ox=0,oy=0):
    """ox, oy: where the origin of the drawing sits inside the piece."""
    pieces.append(dict(name=name,w=w,h=h,svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{-ox} {-oy} {w} {h}"><defs>{DEFS}{defs}</defs>{body}</svg>'))
def box(x,y,w,h,fill,extra=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'
def edge(x,y,w,h,t,fill): return f'<path fill-rule="evenodd" fill="{fill}" d="M{x},{y}h{w}v{h}h{-w}zM{x+t},{y+t}v{h-2*t}h{w-2*t}v{-(h-2*t)}z"/>'

# ---- frames, cut in nine. The window is hollow: the stone lies under it.
BRONZE=fade('bronze',(0,'#A08C66'),(.12,'#7E6E51'),(.9,'#6A5B42'),(1,'#463B29'))
piece('window',112,112,f'<g filter="url(#b6)" opacity=".85">{edge(-3,0,86,86,8,"#000")}</g>{edge(-5,-5,90,90,2.5,"#0A0908")}{edge(-3,-3,86,86,3,"url(#bronze)")}{edge(-3,-3,86,86,.8,"#C2AD82")}{edge(0,0,80,80,2,"#0A0908")}<path d="M2,2h76" stroke="#fff" stroke-opacity=".07"/>',BRONZE,16,16)
piece('well',40,40,box(0,0,40,40,'#080808','opacity=".62"')+edge(0,0,40,40,1,'#57503F')+'<path d="M1,1.6h38" stroke="#000" stroke-opacity=".6"/>')
piece('well_hot',40,40,box(0,0,40,40,'#5A420A','opacity=".55"')+edge(0,0,40,40,2,'#FFD21A')+edge(2,2,36,36,.7,'#000'))
def button(top,bottom,rim,hi): return box(0,0,48,40,'#0A0908')+box(1,1,46,38,'url(#r)')+box(3,3,42,34,'url(#f)')+f'<path d="M3,3.6h42" stroke="{hi}" stroke-opacity=".55"/>'+box(3,35,42,2,'#000','opacity=".28"'),fade('f',(0,top),(1,bottom))+fade('r',*rim)
for name,args in (('red',('#A8241B','#5A0D08',((0,'#DDB957'),(1,'#96742C')),'#FF9A80')),('dark',('#4E4A44','#292623',((0,'#8E7C5C'),(1,'#5C4F39')),'#CFC6B4'))):
    body,defs=button(*args);piece('button_'+name,48,40,body,defs)
def tab(fill,rim): return f'<path d="M0,0H48V48H0Z" fill="#0A0908"/><path d="M1,0H47V47H1Z" fill="{rim}"/><path d="M3,0H45V45H3Z" fill="url(#t)"/><path d="M0,0H48V6H0Z" fill="url(#s)"/>',fade('t',(0,fill[0]),(1,fill[1]))+'<linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".55"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>'
for name,args in (('tab',(('#1D1B19','#272421'),'#6A5C43')),('tab_on',(('#3A352F','#443E37'),'#A08A55'))):
    body,defs=tab(*args);piece(name,48,48,body,defs)
piece('bar',28,16,box(0,0,28,16,'#0B0A09')+edge(0,0,28,16,1,'#7C6C50'))
piece('plate',28,20,box(0,0,28,20,'#14100C','opacity=".84"'))
piece('map_edge',48,48,edge(0,0,48,48,2,'#0A0908')+edge(2,2,44,44,2,'#A08A55')+edge(4,4,40,40,1.6,'#0A0908'))

# ---- small white pieces, tinted by the addon
piece('gloss',16,16,box(0,0,16,16,'url(#g)'),fade('g',(0,'#FFFFFF'),(.35,'#E6E6E6'),(1,'#A9A9A9')))
piece('disc',48,48,'<circle cx="24" cy="24" r="21" fill="#fff"/>')
piece('ring',48,48,'<circle cx="24" cy="24" r="22.8" fill="none" stroke="#000" stroke-width="2.2" opacity=".9"/><circle cx="24" cy="24" r="20.4" fill="none" stroke="#fff" stroke-width="3.6"/>')
# A round picture: the icon is square, the ring is wide enough to hide its corners.
piece('medal',64,64,'<path fill-rule="evenodd" fill="#16120E" d="M32,1A31,31 0 1 1 31.990,1ZM32,11A21,21 0 1 0 32.010,11Z"/><circle cx="32" cy="32" r="27.400" fill="none" stroke="url(#z)" stroke-width="4.400"/><circle cx="32" cy="32" r="30.300" fill="none" stroke="#0A0908" stroke-width="1.600"/><circle cx="32" cy="32" r="24.700" fill="none" stroke="#0A0908" stroke-width="1"/><circle cx="32" cy="32" r="22" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="1"/>',fade('z',(0,'#FFFFFF'),(.5,'#D8D8D8'),(1,'#8E8E8E')))
# One step back, where the word has no room.
piece('undo',24,24,'<path d="M8,9.500H15A5.200,5.200 0 0 1 15,19.900H8" fill="none" stroke="#fff" stroke-width="2.800"/><path d="M10.500,3.500L3.500,9.500L10.500,15.500Z" fill="#fff"/>')
piece('halo',72,72,'<circle cx="36" cy="38" r="22" fill="#fff" filter="url(#b6)"/>')
piece('dot',12,12,'<circle cx="6" cy="6" r="4.6" fill="#fff"/>')
piece('wedge',64,32,'<path d="M0,32L64,0V32Z" fill="#fff"/>')
piece('glow',64,64,box(16,16,32,32,'#fff','filter="url(#b6)" rx="4"'))
# An item border takes the colour of its quality. The other marks the slot being looked at.
piece('rim',52,52,edge(0,0,52,52,2,'#0A0908')+edge(2,2,48,48,2,'#fff'))
piece('select',64,64,f'<g filter="url(#b2)" opacity=".8">{edge(4,4,56,56,5,"#FFB400")}</g>{edge(4,4,56,56,3.4,"#FFD21A")}{edge(3,3,58,58,1,"#2A1C00")}')

# ---- marks: the answer before the numbers
def mark(glyph,colour): return f'<circle cx="16" cy="17" r="14" fill="#000" opacity=".5" filter="url(#b1)"/><circle cx="16" cy="16" r="14" fill="#0A0908"/><circle cx="16" cy="16" r="12.6" fill="none" stroke="{colour}" stroke-opacity=".55" stroke-width="1.2"/><path d="{glyph}" fill="{colour}"/>'
for name,glyph,colour in (('up','M16,5.500L25,16H19.500V25.500H12.500V16H7Z','#45E650'),('down','M16,26.500L25,16H19.500V6.500H12.500V16H7Z','#FF6A55'),('same','M8.500,10.500H23.500V14.500H8.500ZM8.500,17.500H23.500V21.500H8.500Z','#FFC04D'),('none','M7.500,14h4.400v4.400h-4.400zM13.800,14h4.400v4.400h-4.400zM20.100,14h4.400v4.400h-4.400z','#C6BFB2')):
    piece('mark_'+name,32,34,mark(glyph,colour))
# Two more readings of the amber sign: a gain on one side with a loss on the other, and something that is not counted.
piece('mark_mixed',32,34,mark('M14.400,6.700H17.600V10.900H21.800V14.100H17.600V18.300H14.400V14.100H10.200V10.900H14.400ZM10.200,21H21.800V24.200H10.200Z','#FFC04D'))
piece('mark_check',32,34,mark('M14.300,21.800h3.600v3.600h-3.600z','#FFC04D')+'<path d="M11.300,12.300C11.300,6.500 20.900,6.700 20.900,11.900C20.900,15.600 16.100,15.400 16.100,19.900" fill="none" stroke="#FFC04D" stroke-width="3.300"/>')
piece('tick',14,34,'<rect x="5" y="4" width="4" height="26" fill="#0A0908" opacity=".7"/><rect x="6" y="5" width="2" height="24" fill="#FFD21A"/><path d="M2.500,2h9l-4.500,6z M2.500,32h9l-4.500,-6z" fill="#FFD21A"/>')
for on in (True,False):
    x=43 if on else 19
    piece('switch_on' if on else 'switch_off',62,38,f'<rect x="4" y="6" width="54" height="26" rx="4" fill="#0A0908"/><rect x="5" y="7" width="52" height="24" rx="3" fill="url(#m)"/><rect x="7" y="9" width="48" height="20" rx="2" fill="{"#1F5A22" if on else "#171513"}"/><rect x="{x-11}" y="7" width="22" height="24" rx="2" fill="url(#k)" stroke="#0A0908"/>',fade('m',(0,'#8E7C5C'),(1,'#5C4F39'))+fade('k',*(((0,'#8DF093'),(1,'#2C8A33')) if on else ((0,'#8C857A'),(1,'#4B463F')))))
# Three grounds for the three kinds of fights.
LAND=dict(solo='<path d="M0,40Q40,20 90,33T240,24V60H0Z" fill="#3E5A34"/><path d="M0,50Q70,34 140,48T240,42V60H0Z" fill="#2D4427"/>',dungeon='<path d="M0,60V36L40,14L74,34L108,8L150,36L190,18L240,40V60Z" fill="#5C4A34"/><path d="M92,60V38A16,16 0 0 1 124,38V60Z" fill="#3A2D1F"/><path d="M97,60V42A11,11 0 0 1 119,42V60Z" fill="#070605"/>',raid='<path d="M0,60V44L50,26L84,40L122,2L164,38L204,22L240,46V60Z" fill="#6B3226"/><path d="M122,2L108,22L118,20L122,30L128,19L136,22Z" fill="#E07A4A"/>')
for name,body in LAND.items():piece('land_'+name,240,60,body)

# ---- computed grounds
def blur(a,sigma):
    k=np.exp(-.5*(np.arange(-3*sigma,3*sigma+1)/sigma)**2);k/=k.sum();pad=np.pad(a,3*sigma,mode='edge')
    pad=np.apply_along_axis(np.convolve,0,pad,k,'valid');return np.apply_along_axis(np.convolve,1,pad,k,'valid')
def tile(size,cells,seed,octaves=6):
    """Noise that repeats without a seam."""
    r=np.random.default_rng(seed);out=np.zeros((size,size));a=1;total=0
    for o in range(octaves):
        n=min(size,cells*2**o);g=r.random((n,n)).astype('float32')
        big=Image.fromarray(np.tile(g,(3,3))).resize((size*3,size*3),Image.BICUBIC)
        out+=a*np.asarray(big)[size:2*size,size:2*size];total+=a;a*=.55
    return out/total
def stone(size=512):
    n=tile(size,3,41);n=(n-n.min())/(n.max()-n.min())
    pad=np.pad(tile(size,7,43),2,mode='wrap');gy,gx=np.gradient(pad*46);shade=(.5-(gx+gy)*.12)[2:-2,2:-2]
    a,b=np.array([50.,47,44]),np.array([31.,29,28]);t=np.clip(n*1.2-.1,0,1)[...,None]
    c=(a*(1-t)+b*t)*np.clip(.81+.38*shade,.7,1.25)[...,None]
    return Image.fromarray(np.clip(c,0,255).astype('uint8')).convert('RGBA')
def relief(w=1552,h=572):
    """An imaginary country seen from above, with contour lines. It says nothing about real distances."""
    r=np.random.default_rng(21)
    def noise(cells,octaves=6,per=.52):
        out=np.zeros((h,w));a=1;t=0
        for o in range(octaves):
            n=cells*2**o;m=max(2,round(n*h/w));g=Image.fromarray(r.random((m+3,n+3)).astype('float32')).resize((round(w*(n+3)/n),round(h*(m+3)/m)),Image.BICUBIC)
            out+=a*np.asarray(g)[:h,:w];t+=a;a*=per
        return out/t
    y,x=np.mgrid[0:h,0:w];z=noise(4)
    z=z+.30*np.exp(-(((x-1180)/420)**2+((y-250)/230)**2))+.16*np.exp(-(((x-560)/330)**2+((y-330)/170)**2))-.34*np.exp(-(((x-10)/190)**2+((y-540)/190)**2))
    z=blur(z,5);z=(z-z.min())/(z.max()-z.min())
    gy,gx=np.gradient(z*150);shade=np.clip(.5-(gx+gy)*.23,0,1)
    stops=[(0,(94,130,128)),(.27,(118,150,142)),(.30,(170,178,138)),(.5,(156,164,118)),(.68,(178,168,122)),(.85,(204,190,150)),(1,(232,224,200))]
    c=np.stack([np.interp(z,[s[0] for s in stops],[s[1][i] for s in stops]) for i in range(3)],-1)*(.62+.62*shade)[...,None]
    slope=np.hypot(*np.gradient(z))+1e-6;lines=np.zeros((h,w))
    for k,v in enumerate(np.arange(.31,1,.035)):lines=np.maximum(lines,np.clip(1.2-np.abs(z-v)/slope,0,1)*(1 if k%4==0 else .55))
    c=c*(1-.34*lines[...,None])+np.array([70,58,34])*.34*lines[...,None]
    c=np.where((np.abs(z-.285)/slope<1.6)[...,None],np.array([66,88,84]),c)
    vign=np.minimum.reduce([x,w-x,y,h-y])/60;c=c*(1-.35*np.exp(-vign*2))[...,None]
    return Image.fromarray(np.clip(c,0,255).astype('uint8')).convert('RGBA').resize((1024,512),Image.LANCZOS)
def hero():
    """The stand-in shown when the client offers no model: the silhouette of the first versions, lit."""
    f=BytesIO();Image.open(ROOT/'tools/forge/silhouette.png').convert('RGBA').save(f,'PNG');data=base64.b64encode(f.getvalue()).decode()
    glow=lambda n,c,a,e,k:f'<feSpecularLighting in="h" surfaceScale="7" specularConstant="{k}" specularExponent="12" lighting-color="{c}" result="{n}"><feDistantLight azimuth="{a}" elevation="{e}"/></feSpecularLighting>'
    piece('hero',256,256,f'<image href="data:image/png;base64,{data}" width="256" height="256" filter="url(#lit)"/>',f'<filter id="lit" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB"><feColorMatrix in="SourceGraphic" type="matrix" values=".42 0 0 0 0  0 .42 0 0 0  0 0 .46 0 .01  0 0 0 1 0" result="c"/><feGaussianBlur in="SourceAlpha" stdDeviation="1.8" result="h"/>{glow("l1","#FF9A45",168,14,1.5)}{glow("l2","#FFB066",12,14,1.3)}{glow("l3","#74FFF0",270,18,1.5)}<feComposite in="c" in2="l1" operator="arithmetic" k2="1" k3=".8" result="a1"/><feComposite in="a1" in2="l2" operator="arithmetic" k2="1" k3=".7" result="a2"/><feComposite in="a2" in2="l3" operator="arithmetic" k2="1" k3=".9" result="a3"/><feComposite in="a3" in2="SourceAlpha" operator="in" result="fin"/><feGaussianBlur in="SourceAlpha" stdDeviation="5" result="g"/><feFlood flood-color="#5DF6E6" flood-opacity=".5"/><feComposite in2="g" operator="in" result="gg"/><feMerge><feMergeNode in="gg"/><feMergeNode in="fin"/></feMerge></filter>')
hero()

def bleed(im):
    """Give transparent pixels the colour of their neighbours: bilinear filtering reads them."""
    a=np.asarray(im).astype(float);rgb,al=a[...,:3],a[...,3:]/255
    fill,weight=rgb*al,al.copy()
    for _ in range(6):
        s=sum(np.roll(np.roll(fill,y,0),x,1) for y in (-1,0,1) for x in (-1,0,1));w=sum(np.roll(np.roll(weight,y,0),x,1) for y in (-1,0,1) for x in (-1,0,1))
        fill,weight=s/9,w/9
    near=fill/np.maximum(weight,1e-6)
    return Image.fromarray(np.dstack([np.where(al>.02,rgb,near),a[...,3:]]).clip(0,255).round().astype('uint8'),'RGBA')
ALONE=('hero',)
# Stretched pieces whose ends must stay full: their place leaves out the outer pixels.
FULL=('gloss','wedge')
def main():
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder);(folder/'pieces.json').write_text(json.dumps(pieces))
        subprocess.run(['node',str(ROOT/'tools/forge/render.js'),str(folder/'pieces.json'),str(folder)],check=True)
        im={p['name']:Image.open(folder/(p['name']+'.png')).convert('RGBA') for p in pieces}
    art=ROOT/'DeltaSim/Art'
    stone().save(art/'native_stone.tga');relief().save(art/'native_relief.tga');bleed(im['hero']).save(art/'native_hero.tga')
    rest=sorted((p for p in pieces if p['name'] not in ALONE),key=lambda p:(-p['h'],-p['w'],p['name']))
    size=1024;sheet=Image.new('RGBA',(size,size));x=y=row=0;rows=[]
    for p in rest:
        w,h_=im[p['name']].size
        if x+w+4>size:x,y,row=0,y+row,0
        assert y+h_+4<=size,(p['name'],y+h_)
        sheet.paste(im[p['name']],(x+2,y+2));k=p['name'] in FULL;rows.append((p['name'],x+2+k,y+2+k,w-2*k,h_-2*k));x+=w+4;row=max(row,h_+4)
    print('sheet used up to',y+row,'of',size)
    if y+row<=512:sheet=sheet.crop((0,0,size,512))
    bleed(sheet).save(art/'native.tga');H=sheet.height
    eol.write(ROOT/'DeltaSim/NativeAtlas.lua','-- Generated by tools/forge/forge.py. Do not edit by hand.\n-- Pieces of Art\\native.tga: left, right, top, bottom, then width and height on screen.\nDeltaSimNative={\n'+''.join(f' {n}={{{x/size:.6g},{(x+w)/size:.6g},{y/H:.6g},{(y+h)/H:.6g},{w/2:g},{h/2:g}}},\n' for n,x,y,w,h in sorted(rows))+'}\n',crlf=True)
    for n in sorted(art.glob('native*.tga')):print(n.name,Image.open(n).size,n.stat().st_size//1024,'Ko')
if __name__=='__main__':main()
