"""Original textures of the Sanctuary windows: engraved gold, leather, parchment, cut stones.

Every piece is drawn here as SVG and lit by filters. Nothing comes from the game's own art.
Needs Node with Playwright and Chromium for the rendering, NumPy and Pillow for the assembly.

    python tools/forge/forge.py            writes DeltaSim/Art/forge*.tga and DeltaSim/ForgeAtlas.lua

Pieces are drawn at twice the size they have on screen. Those that repeat are separate files."""
import json,math,random,subprocess,sys,tempfile
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import eol

LIGHT='<feDistantLight azimuth="240" elevation="%s"/>'
def metal(name,blur,scale,noise=0):
    grain='<feTurbulence type="fractalNoise" baseFrequency=".11" numOctaves="4" seed="4" result="n"/><feComposite in="h0" in2="n" operator="arithmetic" k1="%s" k2="%s" result="h"/>'%(noise,1-noise/2) if noise else '<feOffset in="h0" result="h"/>'
    return f'''<filter id="{name}" x="-30%" y="-30%" width="160%" height="160%" color-interpolation-filters="sRGB"><feGaussianBlur in="SourceAlpha" stdDeviation="{blur}" result="h0"/>{grain}
<feDiffuseLighting in="h" surfaceScale="{scale}" diffuseConstant="1.25" lighting-color="#fff" result="d">{LIGHT%52}</feDiffuseLighting><feBlend in="SourceGraphic" in2="d" mode="multiply" result="m"/>
<feSpecularLighting in="h0" surfaceScale="{scale*1.2}" specularConstant=".95" specularExponent="24" lighting-color="#FFF1C4" result="s">{LIGHT%48}</feSpecularLighting>
<feComposite in="m" in2="s" operator="arithmetic" k2="1" k3=".82" result="ms"/><feComposite in="ms" in2="SourceAlpha" operator="in"/></filter>'''
def fade(name,*stops,x2=0,y2=1,box=''):
    return f'<linearGradient id="{name}" x1="0" y1="0" x2="{x2}" y2="{y2}"{box}>'+''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o,c in stops)+'</linearGradient>'
GOLD=((0,'#F7D88A'),(.45,'#C98F35'),(1,'#7A4A17'))
DEFS=fade('gold',*GOLD)+fade('goldd',(0,'#FFE7A6'),(.5,'#B97D2B'),(1,'#5E3611'),x2=1)+metal('worked',1.5,4.2,.22)+metal('metal',1.5,4.2)+metal('fine',.7,2.4)+'''
<filter id="b1"><feGaussianBlur stdDeviation="1"/></filter><filter id="b2" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.5"/></filter>
<filter id="b6" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="6"/></filter><filter id="b12" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="12"/></filter>'''
pieces=[]
def piece(name,w,h,body,defs='',ox=0,oy=0):
    """ox, oy: where the origin of the drawing sits inside the piece."""
    pieces.append(dict(name=name,w=w,h=h,svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{-ox} {-oy} {w} {h}"><defs>{DEFS}{defs}</defs>{body}</svg>'))
def rr(x,y,w,h,r): return f'M{x+r},{y}H{x+w-r}Q{x+w},{y} {x+w},{y+r}V{y+h-r}Q{x+w},{y+h} {x+w-r},{y+h}H{x+r}Q{x},{y+h} {x},{y+h-r}V{y+r}Q{x},{y} {x+r},{y}Z'
def ring(x,y,w,h,r,a,b): return f'<path fill-rule="evenodd" d="{rr(x+a,y+a,w-2*a,h-2*a,max(1,r-a))}{rr(x+b,y+b,w-2*b,h-2*b,max(1,r-b))}"'
STONE=dict(teal=('#D6FFF7','#2FD0C0','#075A5C'),amber=('#FFF3C4','#F0A422','#6E3B04'),red=('#FFD9C9','#E0412E','#5E0B0B'),green=('#E4FFD0','#4CC93A','#0D4A12'))
def cabochon(x,y,r,c='teal'):
    a,b,d=STONE[c];i=f'c{c}{int(x*10)}{int(y*10)}'.replace('-','m')
    return f'<radialGradient id="{i}" cx=".38" cy=".3" r=".8"><stop offset="0" stop-color="{a}"/><stop offset=".35" stop-color="{b}"/><stop offset="1" stop-color="{d}"/></radialGradient><g filter="url(#fine)"><circle cx="{x}" cy="{y}" r="{r+3}" fill="url(#goldd)"/></g><circle cx="{x}" cy="{y}" r="{r+.6}" fill="#160B04"/><circle cx="{x}" cy="{y}" r="{r-.4}" fill="url(#{i})"/><ellipse cx="{x-r*.25}" cy="{y-r*.42}" rx="{r*.42}" ry="{r*.24}" fill="#fff" opacity=".75"/>'

# ---- frame: four corners, edges that repeat every 32 units, beads every 8
PLATE='M-9,-9 H78 C74,-1 66,3 58,4 C48,5 42,9 38,15 C33,23 23,33 15,38 C9,42 5,48 4,58 C3,66 -1,74 -9,78 Z'
SCROLL='M66,-2 C54,-2 40,1 32,9 M-2,66 C-2,54 1,40 9,32 M32,9 C28,13 23,12 23,8 C23,5 27,4 29,6 M9,32 C13,28 12,23 8,23 C5,23 4,27 6,29'
for name,fx,fy in (('tl',1,1),('tr',-1,1),('bl',1,-1),('br',-1,-1)):
    t=f'transform="scale({fx},{fy})"'   # mirrored drawing, same light
    ox=16 if fx>0 else 80;oy=16 if fy>0 else 80
    piece('corner_'+name,96,96,f'<g filter="url(#b2)" opacity=".7" transform="translate(1,3)"><path {t} d="{PLATE}"/></g><g filter="url(#worked)"><path {t} d="{PLATE}" fill="url(#gold)"/></g><path {t} d="{SCROLL}" fill="none" stroke="#4A2A0C" stroke-width="2.4" stroke-linecap="round"/><path {t} d="{SCROLL}" fill="none" stroke="#FFE9AE" stroke-width="1" stroke-linecap="round"/>',ox=ox,oy=oy)
# The stone set in each corner takes the colour of the answer.
for c in STONE:piece('stud_'+c,24,24,cabochon(12,12,7.5,c))
def strip(length):
    """A long frame, cut later in its middle so that nothing betrays the seam."""
    beads=f'<g filter="url(#fine)">{ring(0,0,length,length,10,9.4,12)} fill="none"/><path d="M0,10.7H{length}M0,{length-10.7}H{length}M10.7,0V{length}M{length-10.7},0V{length}" fill="none" stroke="#D9A64B" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="0 8" stroke-dashoffset="-4"/></g>'
    return f'<g filter="url(#b6)" opacity=".85">{ring(0,3,length,length,10,6,21)} fill="#000"/></g>{ring(0,0,length,length,10,-2,15)} fill="#0B0604"/><g filter="url(#metal)">{ring(0,0,length,length,10,0,8)} fill="url(#edge)"/></g>{ring(0,0,length,length,10,8,13.5)} fill="#170C05"/>{beads}<g filter="url(#fine)">{ring(0,0,length,length,10,13.5,16.5)} fill="#D9A450"/></g>'
piece('frame',288,288,strip(256),fade('edge',(0,'#F2D084'),(.5,'#C98F35'),(1,'#8A561D')),ox=16,oy=16)
def titleplate(w,h):
    a=h/2;x0,x1=a+6,a+6+w
    o=f'M{x0-a},{a} L{x0},0 H{x1} L{x1+a},{a} L{x1},{h} H{x0} Z';i=f'M{x0-a+7},{a} L{x0+3},5 H{x1-3} L{x1+a-7},{a} L{x1-3},{h-5} H{x0+3} Z'
    return f'<path d="{o}" fill="#000" opacity=".8" filter="url(#b2)" transform="translate(0,4)"/><g filter="url(#metal)"><path d="{o}" fill="url(#gold)"/></g><path d="{i}" fill="#120604"/><path d="{i}" fill="url(#enamel)" transform="translate(0,.5)"/><path d="M{x0-a+10},{a} L{x0+4},7 H{x1-4} L{x1+a-10},{a}" fill="none" stroke="#FFB08A" stroke-opacity=".28"/>'+cabochon(x0-a+3,a,4.5)+cabochon(x1+a-3,a,4.5)
piece('plate',170,54,titleplate(110,42),fade('enamel',(0,'#7A1B14'),(.5,'#4C0E0B'),(1,'#2A0605')),ox=3,oy=4)

# ---- the answer, as a cut stone
FACE=dict(up=('#F1FFD9','#7BE04A','#2E9A2B','#0C4A17','#8CFF6A'),down=('#FFE3D6','#F2603F','#B0201A','#4E0909','#FF6B4A'),same=('#FFF8D8','#FFC53C','#C27A12','#5A3003','#FFC24A'),none=('#E8EDF2','#9AA5B0','#566069','#23292F','#8FA0B0'))
SIGN=dict(up='M0,-.40 L.36,.02 H.15 V.38 H-.15 V.02 H-.36Z',down='M0,.40 L.36,-.02 H.15 V-.38 H-.15 V-.02 H-.36Z',same='M-.34,-.24H.34V-.07H-.34Z M-.34,.09H.34V.26H-.34Z',none='M-.38,-.09h.2v.2h-.2z M-.1,-.09h.2v.2h-.2z M.18,-.09h.2v.2h-.2z')
def stone(kind,x,y,r):
    a=FACE[kind]
    ringof=lambda n,rr_,o=0:[(x+rr_*math.cos(math.pi*2*(k+o)/n-math.pi/2),y+rr_*math.sin(math.pi*2*(k+o)/n-math.pi/2)) for k in range(n)]
    path=lambda q:'M'+' L'.join(f'{u:.1f},{v:.1f}' for u,v in q)+'Z'
    def mix(c1,c2,k):
        h=lambda c:[int(c[i:i+2],16) for i in (1,3,5)];return '#'+''.join(f'{round(u+(v-u)*k):02x}' for u,v in zip(h(c1),h(c2)))
    o,m,t=ringof(12,r,.5),ringof(12,r*.84),ringof(12,r*.62,.5);f='';n=0
    for k in range(12):
        for q in ([o[k],o[k-1],m[k]],[o[k],m[k],m[(k+1)%12]],[m[k],t[k],t[k-1]],[m[k],m[(k+1)%12],t[k]]):
            cx=sum(u for u,_ in q)/3-x;cy=sum(v for _,v in q)/3-y
            v=(-.55*cx-.83*cy)/(math.hypot(cx,cy) or 1)+(.18 if n%3==0 else -.05);v=max(-1,min(1,v));n+=1
            f+=f'<path d="{path(q)}" fill="{mix(a[2],a[0],v*.9) if v>0 else mix(a[2],a[3],-v)}" stroke="{a[1]}" stroke-opacity=".25" stroke-width=".4"/>'
    big=r>16
    claws='<g filter="url(#fine)">'+''.join(f'<path d="M-3.2,{-r-4} L0,{-r+2.5} L3.2,{-r-4}Z" transform="translate({x},{y}) rotate({k*60})" fill="url(#gold)"/>' for k in range(6))+'</g>' if big else ''
    return f'''<circle cx="{x}" cy="{y}" r="{r*1.12}" fill="{a[4]}" opacity=".5" filter="url(#{'b6' if big else 'b2'})"/><g filter="url(#worked)"><circle cx="{x}" cy="{y}" r="{r+(6 if big else 3)}" fill="url(#gold)"/></g><circle cx="{x}" cy="{y}" r="{r+1.2}" fill="#120702"/>{f}
<radialGradient id="t" cx=".4" cy=".25" r=".9"><stop offset="0" stop-color="{a[1]}"/><stop offset=".6" stop-color="{a[2]}"/><stop offset="1" stop-color="{a[3]}"/></radialGradient><path d="{path(t)}" fill="url(#t)"/>{claws}
<g transform="translate({x},{y}) scale({r*.775})"><path d="{SIGN[kind]}" fill="#000" opacity=".55" transform="translate(.02,.07)"/><path d="{SIGN[kind]}" fill="#FFFDF2"/></g><path d="M{x-r*.72},{y-r*.2} A{r*.76},{r*.76} 0 0 1 {x+r*.3},{y-r*.7}" fill="none" stroke="#fff" stroke-width="{r*.09}" stroke-linecap="round" opacity=".6"/>'''
for k in FACE:
    piece('gem_'+k,116,116,stone(k,58,58,40));piece('gems_'+k,40,40,stone(k,20,20,12))

# ---- borders cut in nine: the middle stretches, the corners do not
def thin(hot): return f'{ring(0,0,64,64,6,-1.5,4)} fill="#0A0604"/><g filter="url(#fine)">{ring(0,0,64,64,6,0,2.6)} fill="{"#E3B258" if hot else "#8A5F2A"}"/></g>'
def well(d): return f'<clipPath id="k"><path d="{rr(0,0,64,64,6)}"/></clipPath><g clip-path="url(#k)"><path fill-rule="evenodd" d="{rr(-30,-30,124,124,4)}{rr(0,0,64,64,6)}" fill="#000" opacity="{d}" filter="url(#b6)"/><rect width="64" height="64" fill="url(#sheen)"/></g>'
SHEEN='<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".07"/><stop offset=".5" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".3"/></linearGradient>'
piece('panel',72,72,well(.6)+thin(False),SHEEN,4,4);piece('panel_hot',72,72,well(.3)+thin(True),SHEEN,4,4)
piece('glow',96,96,f'<path d="{rr(0,0,64,64,8)}" fill="#fff" filter="url(#b6)"/>',ox=16,oy=16)
for n,c in dict(red=('#D2392A','#8E1710','#4A0806'),dark=('#5A4A41','#352A25','#1C1513'),gold=('#FFE093','#D79A34','#8A5312')).items():
    o=rr(0,0,64,44,7)
    piece('button_'+n,74,56,f'<path d="{o}" fill="#000" opacity=".8" filter="url(#b2)" transform="translate(0,3)"/><g filter="url(#metal)"><path d="{o}" fill="url(#gold)"/></g><path d="{rr(3.5,3.5,57,37,5)}" fill="#140703"/><path d="{rr(5,5,54,34,4)}" fill="url(#face)"/><path d="{rr(6,6,52,14,4)}" fill="#fff" opacity=".13"/>',fade('face',(0,c[0]),(.55,c[1]),(1,c[2])),5,5)
piece('bar',56,28,f'<path d="{rr(-3,-3,46,18,5)}" fill="#000" opacity=".7" filter="url(#b1)"/><g filter="url(#fine)">{ring(-4,-4,48,20,6,0,3.2)} fill="url(#goldd)"/></g><path d="{rr(-.8,-.8,41.6,13.6,3)}" fill="#0C0604"/><path d="{rr(0,0,40,12,2)}" fill="url(#inside)"/>',fade('inside',(0,'#0B0705'),(1,'#33241B')),8,8)
piece('gloss',16,16,'<rect width="16" height="16" fill="url(#g)"/>',fade('g',(0,'#F4F4F4'),(.3,'#FFFFFF'),(.42,'#BDBDBD'),(.7,'#A6A6A6'),(1,'#5E5E5E')))
piece('tick',14,34,'<rect x="5.5" y="7" width="3" height="20" fill="#F5E3B5"/><path d="M2,1h10l-5,6.500z M2,33h10l-5,-6.500z" fill="#FFD873"/>')
for k in ('up','down','same'):
    a=FACE[k];piece('marker_'+k,40,40,f'<circle cx="20" cy="20" r="9" fill="{a[4]}" opacity=".7" filter="url(#b2)"/><g filter="url(#fine)"><path d="M20,8.500l8,11.500l-8,11.500l-8,-11.500z" fill="url(#goldd)"/></g><path d="M20,12.500l5.200,7.500l-5.200,7.500l-5.200,-7.500z" fill="{a[0]}"/>')
piece('spark',16,28,'<rect x="6" y="3" width="4" height="22" fill="#FFF3C0" filter="url(#b1)"/>')
piece('rim',66,66,f'<path fill-rule="evenodd" d="{rr(2,2,62,62,11)}{rr(9.5,9.5,47,47,4)}" fill="#000" opacity=".6" filter="url(#b1)"/><g filter="url(#fine)">{ring(6,6,54,54,8,0,3.4)} fill="url(#goldd)"/></g>{ring(6,6,54,54,8,3.2,4.6)} fill="#0A0502"/><clipPath id="r"><path d="{rr(12,12,42,42,3)}"/></clipPath><g clip-path="url(#r)"><path fill-rule="evenodd" d="{rr(-10,-10,86,86,4)}{rr(11.5,11.5,43,43,4)}" fill="#000" opacity=".9" filter="url(#b2)"/></g>')
piece('quality',66,66,f'{ring(6,6,54,54,8,4.2,6.4)} fill="#fff"/>')

# ---- paper things
piece('ink',48,48,f'<path d="{rr(0,0,40,40,6)}" fill="#7A4A1C" opacity=".14"/>{ring(0,0,40,40,6,0,1.4)} fill="#6A3D14" opacity=".75"/>{ring(0,0,40,40,6,3,3.7)} fill="#6A3D14" opacity=".45"/>',ox=4,oy=4)
piece('gilt',56,56,f'<g filter="url(#metal)">{ring(0,0,48,48,7,-2,4.5)} fill="url(#gold)"/></g>{ring(0,0,48,48,6,4.5,6)} fill="#4A2408" opacity=".7"/>',ox=4,oy=4)
W=166
piece('ribbon',W+12,56,f'<g filter="url(#b2)" opacity=".7" transform="translate(0,4)"><path d="M0,8 H{W} L{W-10},23 L{W},38 H0 L10,23Z"/></g><path d="M0,12 H26 V40 H0 L10,26Z M{W},12 H{W-26} V40 H{W} L{W-10},26Z" fill="#6A0E0A"/><path d="M14,40 L26,40 L26,46Z M{W-14},40 L{W-26},40 L{W-26},46Z" fill="#2E0403"/><path d="M14,4 H{W-14} V40 H14Z" fill="url(#cloth)"/><path d="M14,7.500H{W-14}M14,36.500H{W-14}" stroke="#FFD67A" stroke-width="1.600"/>',fade('cloth',(0,'#E0402C'),(.5,'#B01D15'),(1,'#7C0F0B')),6,4)

# ---- grounds, each in its own file
TILE=256
def leather():
    noise=lambda f,o,s,r:f'<feTurbulence type="fractalNoise" baseFrequency="{f}" numOctaves="{o}" seed="{s}" stitchTiles="stitch" x="0" y="0" width="{TILE}" height="{TILE}" result="{r}0"/><feTile in="{r}0" x="0" y="0" width="{3*TILE}" height="{3*TILE}" result="{r}"/>'
    f=f'<filter id="hide" filterUnits="userSpaceOnUse" x="0" y="0" width="{3*TILE}" height="{3*TILE}" color-interpolation-filters="sRGB">{noise(.546875,3,3,"n")}{noise(.01171875,3,12,"s")}<feDiffuseLighting in="n" surfaceScale="1.5" diffuseConstant="1.15" lighting-color="#fff" result="d"><feDistantLight azimuth="240" elevation="58"/></feDiffuseLighting><feBlend in="SourceGraphic" in2="d" mode="multiply" result="m"/><feColorMatrix in="s" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.5 0 0 0 -.62" result="stain"/><feMerge><feMergeNode in="m"/><feMergeNode in="stain"/></feMerge></filter>'
    piece('leather',TILE,TILE,f'<rect width="{3*TILE}" height="{3*TILE}" fill="#7A5842" filter="url(#hide)"/>',f,-TILE,-TILE)
def parchment():
    R=random.Random(5);n=TILE;j=3.2;q=[]
    for k in range(28):q.append((4+k*8.8,4+R.random()*j))
    for k in range(28):q.append((n-4-R.random()*j,4+k*8.8))
    for k in range(28):q.append((n-4-k*8.8,n-6-R.random()*j))
    for k in range(28):q.append((4+R.random()*j,n-6-k*8.8))
    d='M'+' L'.join(f'{a:.1f},{b:.1f}' for a,b in q)+'Z'
    f='<filter id="sheet" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="6" seed="21" result="n"/><feDiffuseLighting in="n" surfaceScale="1.5" diffuseConstant="1.13" lighting-color="#fff" result="d"><feDistantLight azimuth="240" elevation="62"/></feDiffuseLighting><feBlend in="SourceGraphic" in2="d" mode="multiply" result="m"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 .48  0 0 0 0 .24  0 0 0 0 .06  1 0 0 0 -.5" result="st"/><feMerge result="p"><feMergeNode in="m"/><feMergeNode in="st"/></feMerge><feComposite in="p" in2="SourceAlpha" operator="in"/></filter>'
    piece('parchment',n,n,f'<path d="{d}" fill="#000" opacity=".8" filter="url(#b2)" transform="translate(0,2)"/><g filter="url(#sheet)"><path d="{d}" fill="#EDC583"/></g><clipPath id="pc"><path d="{d}"/></clipPath><g clip-path="url(#pc)"><path fill-rule="evenodd" d="M-40,-40H{n+40}V{n+40}H-40Z{rr(9,9,n-18,n-18,16)}" fill="#5A2E0C" opacity=".7" filter="url(#b12)"/><path d="{d}" fill="none" stroke="#3A1B06" stroke-width="2.500" opacity=".7"/></g>',f)
    piece('page',128,128,'<g filter="url(#sheet)"><rect width="128" height="128" fill="#FBE6B4"/></g>',f)
leather();parchment()

def bleed(im):
    """Give transparent pixels the colour of their neighbours: bilinear filtering reads them."""
    a=np.asarray(im).astype(float);rgb,al=a[...,:3],a[...,3:]/255
    out,known=rgb*al,al.copy();fill,weight=out.copy(),known.copy()
    for _ in range(6):
        s=sum(np.roll(np.roll(fill,y,0),x,1) for y in (-1,0,1) for x in (-1,0,1));w=sum(np.roll(np.roll(weight,y,0),x,1) for y in (-1,0,1) for x in (-1,0,1))
        fill,weight=s/9,w/9
    near=fill/np.maximum(weight,1e-6)
    return Image.fromarray(np.dstack([np.where(al>.02,rgb,near),a[...,3:]]).clip(0,255).round().astype('uint8'),'RGBA')
ALONE=('frame','leather','parchment','page')
def main():
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder);(folder/'pieces.json').write_text(json.dumps(pieces))
        subprocess.run(['node',str(ROOT/'tools/forge/render.js'),str(folder/'pieces.json'),str(folder)],check=True)
        im={p['name']:Image.open(folder/(p['name']+'.png')).convert('RGBA') for p in pieces}
    art=ROOT/'DeltaSim/Art'
    im['leather'].save(art/'forge_leather.tga');bleed(im['parchment']).save(art/'forge_parchment.tga');im['page'].save(art/'forge_page.tga')
    # The edges of the frame, 32 units taken in the middle of a side.
    f=im['frame'];mid=(16+112)*2
    top,bottom=f.crop((mid,0,mid+64,96)),f.crop((mid,576-96,mid+64,576));left,right=f.crop((0,mid,96,mid+64)),f.crop((576-96,mid,576,mid+64))
    h=Image.new('RGBA',(64,256));h.paste(top,(0,8));h.paste(bottom,(0,136));bleed(h).save(art/'forge_edgeh.tga')
    v=Image.new('RGBA',(256,64));v.paste(left,(8,0));v.paste(right,(136,0));bleed(v).save(art/'forge_edgev.tga')
    rest=sorted((p for p in pieces if p['name'] not in ALONE),key=lambda p:(-p['h'],-p['w'],p['name']))
    size=1024;sheet=Image.new('RGBA',(size,size));x=y=row=0;rows=[]
    for p in rest:
        w,h_=im[p['name']].size
        if x+w+4>size:x,y,row=0,y+row,0
        assert y+h_+4<=size,(p['name'],y+h_)
        sheet.paste(im[p['name']],(x+2,y+2));rows.append((p['name'],x+2,y+2,w,h_));x+=w+4;row=max(row,h_+4)
    print('sheet used up to',y+row,'of',size)
    if y+row<=512:sheet=sheet.crop((0,0,size,512))
    bleed(sheet).save(art/'forge.tga')
    H=sheet.height
    eol.write(ROOT/'DeltaSim/ForgeAtlas.lua','-- Generated by tools/forge/forge.py. Do not edit by hand.\n-- Pieces of Art\\forge.tga: left, right, top, bottom, then width and height on screen.\nDeltaSimForge={\n'+''.join(f' {n}={{{a/size:.6g},{(a+w)/size:.6g},{b/H:.6g},{(b+h_)/H:.6g},{w/2:g},{h_/2:g}}},\n' for n,a,b,w,h_ in sorted(rows))+'}\n',crlf=True)
    for n in sorted(art.glob('forge*.tga')):print(n.name,Image.open(n).size,n.stat().st_size//1024,'Ko')
if __name__=='__main__':main()
