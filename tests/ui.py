"""The mock client of the Lua suites, and the pictures of its windows.

    python tests/ui.py --audit      every Lua suite, each in its own client
    python tests/ui.py --render     one picture of each page, room and small window in apercus/ (pictures.py)
Add --zip <archive> to test a release, or the names of suites to run."""
from pathlib import Path
import os,re,sys
from lupa.lua51 import LuaRuntime
os.chdir(Path(__file__).resolve().parents[1])
archive=None
if '--zip' in sys.argv:
    import io,zipfile
    # In memory: worker processes inherit this object and must not share a file position.
    archive=zipfile.ZipFile(io.BytesIO(Path(sys.argv[sys.argv.index('--zip')+1]).read_bytes()))
    assert archive.testzip() is None
# Segoe UI on Windows. Elsewhere tools/preview_fonts.sh puts an open font with the same
# metrics under the same names in .ref/fonts.
FONTS=next((d for d in (Path('C:/Windows/Fonts'),Path('.ref/fonts')) if (d/'segoeui.ttf').is_file()),None)
def read(f):
    if archive and f.startswith('DeltaSim/'):
        return archive.read(f).decode('utf-8-sig')
    return Path(f).read_text(encoding="utf-8-sig")
def client(mocks=("loot_mock","auto_mock")):
    """A logged-out client with the files of the addon, in the order of the manifest."""
    vm=LuaRuntime(unpack_returned_tuples=True)
    scripts=["tests/mock.lua"]+["DeltaSim/"+f for f in read("DeltaSim/DeltaSim.toc").splitlines() if f.endswith(".lua")]
    for path in scripts+["tests/%s.lua"%m for m in mocks]+["tests/display.lua"]:vm.execute(read(path),name=path)
    return vm
# The window under test, for the drawing functions. bind says which client they read.
l=g=s=None
def bind(vm):
    global l,g,s
    l,g=vm,vm.globals();s=g.DeltaSim
    return vm
# Suites that start before the login, then those that start with the window open on a level 60 Rogue.
COLD=("insights","auto","verdict","captures","iso","released","loot_cold")
STARTED=("empty_preparation","migration","tooltip","integration","rooms","series","icons","loot")
def suite(name):
    vm=client()
    if name in STARTED:vm.execute("initMock()")
    vm.execute(read("tests/%s.lua"%name),name="tests/%s.lua"%name)
def catalogue_audit():
    """Every item, enchant, consumable, buff and talent goes through the engine."""
    vm=client();vm.execute("initMock();DeltaSimDB.iterations=10")
    for name in ("effects","sets","eranikus","audit"):vm.execute(read("tests/%s.lua"%name),name="tests/%s.lua"%name)
def memo_tests():
    """The comparisons of a session are read again at the next login, for the same fight only. The
    goals have their own memory, checked by goals.py."""
    def login(data="{}",changed=False):
        vm=client()
        vm.globals().DeltaSimDB=vm.execute("return "+data)
        vm.globals().changeTarget=changed
        vm.globals().reloaded=data!="{}"
        vm.execute("""
mockBags[0]={mockItem(8250),mockItem(17068)}
if reloaded then function time() return 77543 end end
mockEvent("ADDON_LOADED","DeltaSim")
local d=DeltaSimDB
d.duration=15;d.durationVariation=0;d.talentString=DeltaSimPresets[3].code
if changeTarget then d.target.armor=d.target.armor+300 end
mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
local S=DeltaSim
if reloaded then assert(S.insights.has(8250)) else S.insights.toggle(8250) end
assert(S.auto.done==2 and not S.auto.lastError)
if reloaded then assert(S.state.showUnreleased and S.planner.defaultPhase()==0)
else assert(not S.state.showUnreleased and S.planner.defaultPhase()==DeltaSimSources.release.current);S.state.showUnreleased=true end
mockEvent("PLAYER_LOGOUT")
local w=S.state
assert(w.wishes[8250] and w.lootMemo and w.lootMemo.rows["8250/0"] and w.lootMemo.rows["17068/0"])
values=serialize(w.lootMemo.rows)
""")
        return vm
    first=login()
    saved=first.eval("serialize(DeltaSimDB)")
    assert first.globals().engineCalls>0
    again=login(saved)
    assert again.globals().engineCalls==0,again.globals().engineCalls
    again.globals().expected=again.execute("return "+first.globals()["values"])
    again.execute("local d=difference(DeltaSim.state.lootMemo.rows,expected);assert(not d,d)")
    assert again.eval("DeltaSim.seed")==first.eval("DeltaSim.seed")
    changed=login(saved,True)
    assert changed.globals().engineCalls>0
    print("Saved comparisons: cold, same fight, other target",first.globals().engineCalls,again.globals().engineCalls,changed.globals().engineCalls,"fights OK",flush=True)

class Inline(str):
    """A texture written inside a text. It reads as no letter: joining or measuring words skips it."""
    def picture(self,scale=1):
        from PIL import Image,ImageChops
        from io import BytesIO
        size=max(1,round(self.w*scale)),max(1,round(self.h*scale))
        # Files of the client are not here: its transparent spacer, the pictures of its spells and pieces, and the one of an outfit,
        # known by its number, as a plain square.
        if self.path.startswith('Interface/Icons/'):
            from glyphs import glyph,emblem,EMBLEMS
            name=self.path.rpartition('/')[2].lower()
            if 'shield' in name:name='inv_shield_04'
            if name in EMBLEMS:return emblem(size[0],name,False).convert('RGBA')
            kind=next((k for word,k in (('_ring',11),('necklace',2),('amulet',2),('shoulder',3),('helm',1),('chest',5),('belt',6),('pants',7),('boots',8),('bracer',9),('gauntlet',10),('gloves',10),('talisman',12),('trinket',12),('_gem',12),('cape',4),('cloak',4)) if word in name),13 if name.startswith('inv_') else 0)
            return glyph(64,kind,'mace' if 'mace' in name or 'hammer' in name else 'axe' if '_axe' in name else 'dagger' if 'shortblade' in name else 'sword',sum(map(ord,name)),False).convert('RGBA').resize(size,Image.Resampling.LANCZOS)
        if self.path.isdigit():
            from PIL import ImageOps
            return ImageOps.expand(Image.new('RGBA',(size[0]-2,size[1]-2),[(150,104,58,255),(86,112,150,255),(168,150,92,255)][int(self.path)%3]),1,'#0B0A09')
        if not self.path.startswith('Interface/AddOns/'):
            assert self.path=='Interface/Common/spacer',self.path
            return Image.new('RGBA',size)
        f=self.path.removeprefix('Interface/AddOns/')
        img=Image.open(BytesIO(archive.read(f)) if archive else f).convert('RGBA')
        assert img.size==self.file and 0<=self.box[0]<self.box[2]<=img.width and 0<=self.box[1]<self.box[3]<=img.height,(f,self.file,self.box)
        return ImageChops.multiply(img.crop(self.box).resize(size,Image.Resampling.LANCZOS),Image.new('RGBA',size,self.tint+(255,)))
def inline(code):
    """|Tpath:height:width:offsetX:offsetY:textureWidth:textureHeight:left:right:top:bottom:r:g:b|t"""
    path,*rest=code[2:-2].split(':')
    n=[int(v) for v in rest]
    t=Inline();t.path=path.replace('\\','/')
    t.h,t.w=n[0],n[1] if len(n)>1 else n[0]
    assert t.h>0 and t.w>0 and all(v==0 for v in n[2:4]),code
    t.file=tuple(n[4:6]);t.box=(n[6],n[8],n[7],n[9]) if len(n)>9 else None
    t.tint=tuple(n[10:13]) if len(n)>12 else (255,255,255)
    assert len(n) in (2,10,13) and all(0<=v<=255 for v in t.tint),code
    return t
def spans(text,base):
    """The runs of a line and their colour. An inline texture comes as an Inline."""
    color=base
    for part in re.split(r"(\|cff[\da-fA-F]{6}|\|r|\|T.*?\|t)",text):
        if part=="|r":color=base
        elif part.startswith("|cff"):color="#"+part[4:]
        elif part.startswith("|T"):yield inline(part),color
        elif part:yield part,color
def fonts(q,font):
    """The letters of a run with their font. Marcellus has no arrow: that one comes from the other font."""
    from PIL import ImageFont
    for part in re.split('(→)',q):
        if part:yield part,ImageFont.truetype(str(FONTS/'segoeui.ttf'),font.size*.9) if part=='→' else font
def run_width(p,parts,font,scale=1):
    return sum(q.w*scale if isinstance(q,Inline) else sum(p.textlength(t,font=f) for t,f in fonts(q,font)) for q,_ in parts)
def write_runs(img,p,x,y,parts,font,scale=1,shadow=False):
    """Draw the runs from x, centred on y like the client does, textures included. Returns the end."""
    for q,color in parts:
        if isinstance(q,Inline):
            tile=q.picture(scale);img.paste(tile,(round(x),round(y-tile.height/2)),tile);x+=q.w*scale
            continue
        for t,f in fonts(q,font):
            if shadow:p.text((x+scale,y+scale),t,font=f,anchor='lm',fill='#000000')
            p.text((x,y),t,font=f,anchor='lm',fill=color);x+=p.textlength(t,font=f)
    return x
def letters(size):
    """Closer to the letters of the game than the interface font of the preview."""
    from PIL import ImageFont
    own=FONTS/'Marcellus-Regular.ttf'
    return ImageFont.truetype(str(own if own.exists() else FONTS/'segoeui.ttf'),size)
def game_width(text):
    """Width of a line in a tooltip of the game, for a client that is asked to measure it."""
    from PIL import Image,ImageDraw
    p=ImageDraw.Draw(Image.new('RGB',(1,1)))
    return max(run_width(p,spans(line,'#FFFFFF'),letters(127.2),10) for line in (text or '').split('\n'))/10
def tooltip(name,color,native,lines,scale=2):
    """A stand-in for a tooltip of the game: twelve units a letter, the lines of the item, then ours. The client gives a line the height
    of its letters, or of its tallest picture, and two units more: measured on a video of a player."""
    from PIL import Image,ImageDraw
    p=ImageDraw.Draw(Image.new('RGB',(1,1)))
    title,body=letters(14*1.06*scale),letters(12*1.06*scale)
    rows=[(list(spans(name,color)),title,13.6,None)]
    for left,right in native:rows.append((list(spans(left,'#FFFFFF')),body,11.7,right))
    for text in lines:rows.append((list(spans(text,'#FFFFFF')),body,11.7 if text else 6,None))
    heights=[max([h]+[q.h for q,_ in parts if isinstance(q,Inline)])+2 for parts,_,h,_ in rows]
    wide=max(run_width(p,parts,f,scale)/scale+(run_width(p,[(right,0)],f)/scale+30 if right else 0) for parts,f,_,right in rows)
    w,h=round((wide+20)*scale),round((sum(heights)+18)*scale)
    img=Image.new('RGB',(w,h),'#0A0C16');p=ImageDraw.Draw(img)
    p.rounded_rectangle((0,0,w-1,h-1),4*scale,'#0A0C16',outline='#8D8672',width=scale)
    y=9.0
    for (parts,f,_,right),tall in zip(rows,heights):
        write_runs(img,p,10*scale,(y+tall/2)*scale,parts,f,scale,True)
        if right:p.text((w-10*scale,(y+tall/2)*scale),right,font=f,anchor='rm',fill='#FFFFFF')
        y+=tall
    return img

# The client writes up to 16 % wider than the preview font, measured on a player's screenshot.
GAME=1.16
SKINS=('skin1','skin2','skin3','skin4','skin5','skin6','skin7','glow')
def skin(img,v,scale,cache={}):
    """One piece of a texture, cut, repeated and tinted like the client does."""
    from PIL import Image
    from io import BytesIO
    import numpy as np
    name=v.asset or 'native';f='DeltaSim/Art/'+name+'.tga'
    if name not in cache:cache[name]=np.asarray(Image.open(BytesIO(archive.read(f)) if archive else f).convert('RGBA')).astype(np.float32)
    t=cache[name];H,W=t.shape[:2]
    x0,y0=round(v.x*scale),round(v.y*scale);w,h=max(1,round((v.x+v.w)*scale)-x0),max(1,round((v.y+v.h)*scale)-y0)
    l,r,top,b=[v.crop[i] for i in (1,2,3,4)]
    assert v.wrap or (all(-1e-6<=c<=1+1e-6 for c in (l,r,top,b)) and top<=b),(name,l,r,top,b)
    # Average enough samples for a clean reduction.
    n=max(1,min(4,round(abs(r-l)*W/w)));m=max(1,min(4,round(abs(b-top)*H/h)))
    us=(l+(r-l)*(np.arange(w*n)+.5)/(w*n))*W-.5;vs=(top+(b-top)*(np.arange(h*m)+.5)/(h*m))*H-.5
    def grid(c,size):
        i=np.floor(c).astype(int);f=c-i
        return ((i%size,(i+1)%size) if v.wrap else (i.clip(0,size-1),(i+1).clip(0,size-1)))+(f,)
    a0,a1,fu=grid(us,W);b0,b1,fv=grid(vs,H)
    fu=fu[None,:,None];fv=fv[:,None,None]
    s=(t[b0][:,a0]*(1-fu)+t[b0][:,a1]*fu)*(1-fv)+(t[b1][:,a0]*(1-fu)+t[b1][:,a1]*fu)*fv
    s=s.reshape(h,m,w,n,4).mean((1,3))
    c=v.color or 'FFFFFF';s[...,:3]*=np.array([int(c[i:i+2],16)/255 for i in (0,2,4)]);s[...,3]*=v.alpha or 1
    piece=Image.fromarray(s.clip(0,255).round().astype('uint8'),'RGBA');img.paste(piece,(x0,y0),piece)
def wrapped(p,text,font,width):
    # Widgets.lua keeps the French signs with their word.
    text=re.sub(' ([:;!?»%])','\u00a0\\1',text).replace('« ','«\u00a0')
    lines=[]
    for own in text.split('\n'):
        lines.append('')
        for word in own.split(' '):
            trial=(lines[-1]+' '+word).strip()
            if lines[-1] and p.textlength(trial,font=font)*GAME>width+.5:lines.append(word)
            else:lines[-1]=trial
    return [line.replace('\u00a0',' ') for line in lines]
def layout():
    """The commands of the main window, all inside it."""
    s.Draw()
    assert not s.drawing and not s.lastDrawError,s.lastDrawError
    cmd=list(s.layout().values())
    wide,high=s.extent()
    for v in cmd:
        assert v.x>=-.01 and v.y>=-.01 and v.x+v.w<=wide+.01 and v.y+v.h<=high+.01,(v.k,v.text,v.x,v.y)
    return cmd
def stacking():
    """The kinds of drawing from the lowest to the highest, read in the table of Widgets.lua."""
    import re
    ranks=dict(BACKGROUND=0,BORDER=1,ARTWORK=2,OVERLAY=3)
    table=re.search(r'^local layers=\{(.*?)^S\.layers=layers',read('DeltaSim/Widgets.lua'),re.S|re.M)[1]
    found=[(ranks[layer],int(sub),k) for k,layer,sub in re.findall(r'(\w+)=\{"([A-Z]+)",(-?\d+)\}',table)]
    assert len(found)==16 and len({f[:2] for f in found})==16,found
    return [k for _,_,k in sorted(found)]
def lost(text,said={},known={}):
    """The sentence of the addon whose end this text has lost (F.lay and F.fit, Native.lua). A name of the game can lose its own: the cut
    must fall among the words of the sentence, not in what fills its places."""
    import re
    # Statistics side by side can end on a whole one (F.fit): nothing is said by half.
    if not text.endswith('…') or text.endswith('   …') or s is None:return
    key=s.language.key
    if (key,text) in known:return known[key,text]
    if key not in said:
        # What a totem or an idol does can be longer than its line: the tooltip has the rest.
        words=[v for k,v in dict(s.texts).items() if isinstance(v,str) and len(v)>9 and not k.startswith('relic.') and not v.endswith('…')]
        said[key]=set(dict(s.texts).values()),[(v,[q.replace('\0','%') for q in re.split(r'%[-+0-9.]*[a-zA-Z]',v.replace('%%','\0'))]) for v in words]
    head,found=text[:-1].strip(),None
    for v,parts in said[key][1] if len(head)>8 and text not in said[key][0] else ():
        # Where the words of this sentence stand in the text: the first of them at its beginning, the others after what fills a place.
        at=0
        for n,part in enumerate(parts):
            left=head[at:]
            whole=0 if left.startswith(part) else -1
            # A line that puts several things side by side starts with the ones that must be read: what comes last can be cut.
            if n and part:whole=left.find(part,1);whole=-1 if '·' in left[:max(whole,0)] else whole
            if whole<0:
                # Not there in full: the end of the text is the beginning of these words, or this is another sentence.
                if '·' not in left and any(left.endswith(part[:k].rstrip()) and (n or left==part[:k].rstrip()) for k in range(len(part)-1,11 if n else 5,-1)):found=v
                break
            at+=whole+len(part)
        if found:break
    known[key,text]=found
    return found
def draw(_,filename,roll=False,strict=True,commands=None,dims=None,scale=1,dry=False,ground=None):
    """Draws a window like the client does. Every text must fit its box, no text may cover another, no sentence loses its end.
    dry only checks that, without painting anything."""
    from PIL import Image,ImageChops,ImageDraw,ImageFont
    from io import BytesIO
    from glyphs import glyph,emblem,EMBLEMS
    import functools
    measure=functools.lru_cache(None)(lambda n:ImageFont.truetype(str(FONTS/'segoeui.ttf'),n))
    dims=dims or (tuple(s.rollSize.values()) if roll else tuple(s.extent()))
    img=ground.copy() if ground else Image.new("RGB",(dims[0]*scale,dims[1]*scale),'#2B2622');p=ImageDraw.Draw(img)
    if commands is None:commands=list(s.rollLayout(s.loot.active).values()) if roll else layout()
    # The layers of the client, as Widgets.lua gives them: a picture that stacks them another way hides a mistake.
    order=stacking()+['model','label','input','hit']
    written=[]
    for v in sorted(commands,key=lambda v:order.index(v.k)):
        x,y,w,h=v.x,v.y,v.w,v.h
        assert x>=-.01 and y>=-.01 and x+w<=dims[0]+.01 and y+h<=dims[1]+.01,(v.k,x,y,w,h,v.text)
        if v.k=='label':
            parts=list(spans(v.text,'#'+(v.color or 'F2F4F7')));plain=''.join(q for q,_ in parts);size=v.size or 14
            font=measure(round(size))
            lines=wrapped(p,plain,font,w) if v.lines else [plain]
            assert len(lines)<=(v.lines or 1),(filename,plain,lines)
            assert not lost(plain),(filename,'a sentence without its end',plain,lost(plain))
            signs=sum(q.w for q,_ in parts if isinstance(q,Inline))
            wide=max(p.textlength(q,font=font) for q in lines)*GAME+signs
            assert wide<=w+.5,(filename,plain,round(wide),w)
            assert len(lines)*size*1.18<=h+2,(filename,plain,len(lines),size,h)
            side={'CENTER':.5,'RIGHT':1}.get(v.align,0)
            if plain.strip():
                # The letters themselves, a little smaller than their line.
                left,tall=x+(w-wide)*side,len(lines)*size*1.18-size*.4
                above=size*.2 if v.top else (h-tall)/2
                box=(left,y+above,left+wide,y+above+tall)
                for text,o in written:
                    assert box[0]>=o[2]-1 or o[0]>=box[2]-1 or box[1]>=o[3]-1 or o[1]>=box[3]-1,(filename,'one text over another',plain,text,box,o)
                written.append((plain,box))
            if dry:continue
            face=letters(size*scale*1.06);tall=size*scale*1.18
            top=y*scale+tall/2 if v.top else (y+h/2)*scale-tall*(len(lines)-1)/2
            for j,q in enumerate(lines):
                runs=parts if len(lines)==1 else [(q,parts[0][1])]
                write_runs(img,p,(x+w*side)*scale-side*run_width(p,runs,face,scale),top+j*tall,runs,face,scale,v.shadow)
        elif dry:continue
        elif v.k in SKINS:skin(img,v,scale)
        elif v.k in ("under","fill","edge","badge"):p.rectangle((round(x*scale),round(y*scale),round((x+w)*scale)-1,round((y+h)*scale)-1),'#'+v.color)
        elif v.k in ('art','model','decal'):
            f='DeltaSim/Art/'+(v.asset or 'native_hero')+'.tga'
            tex=Image.open(BytesIO(archive.read(f)) if archive else f).convert('RGBA').resize((max(1,round(w*scale)),max(1,round(h*scale))),Image.Resampling.LANCZOS)
            if v.color:tex=ImageChops.multiply(tex,Image.new("RGBA",tex.size,"#"+v.color))
            img.paste(tex,(round(x*scale),round(y*scale)),tex)
        elif v.k in ('icon','mini'):
            entry=g.DeltaSimCatalog['items'][v.item] if v.item else None
            side=max(1,round(w*scale));picture=emblem(side,v.icon,v.dim) if v.icon in EMBLEMS and not v.item and not v.spell else glyph(max(16,round(w)),entry.kind if entry else 0,entry.wt if entry else '',v.item or v.product or v.spell or sum(map(ord,v.icon or '')),v.dim)
            img.paste(picture if side==picture.width else picture.resize((side,side),Image.Resampling.LANCZOS),(round(x*scale),round(y*scale)))
        elif v.k=='input':
            face=letters(14*scale);text=v.text
            while text and p.textlength(text,font=face)>w*scale:text=text[:-1]
            p.text((x*scale,(y+h/2)*scale),text,font=face,anchor='lm',fill='#F2F4F7')
    if dry:return
    Path('apercus').mkdir(exist_ok=True)
    img.save('apercus/'+filename+'.png')
if __name__=="__main__":
    if '--render' in sys.argv:
        import pictures
        pictures.run()
    names=[a for a in sys.argv[1:] if a in COLD+STARTED+('catalogue_audit','memo_tests')]
    if names or '--render' not in sys.argv or '--audit' in sys.argv:
        import parallel
        jobs=[('suite',(t,)) for t in COLD+STARTED]
        if '--audit' in sys.argv or names:jobs+=[('catalogue_audit',()),('memo_tests',())]
        parallel.run('ui',[j for j in jobs if not names or j[0] in names or j[1] and j[1][0] in names])
