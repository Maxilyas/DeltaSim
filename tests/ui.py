from pathlib import Path
import os,re,sys
from lupa.lua51 import LuaRuntime
os.chdir(Path(__file__).resolve().parents[1])
l=LuaRuntime(unpack_returned_tuples=True)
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
def source(f):
    l.execute(read(f),name=str(f))
def test_runtime():
    vm=LuaRuntime(unpack_returned_tuples=True)
    scripts=["tests/mock.lua"]+["DeltaSim/"+f for f in read("DeltaSim/DeltaSim.toc").splitlines() if f.endswith(".lua")]
    for path in scripts+["tests/loot_mock.lua","tests/auto_mock.lua"]:
        vm.execute(read(path),name=path)
    return vm
def auto_tests(test='auto'):
    path=f'tests/{test}.lua'
    test_runtime().execute(read(path),name=path)
def memo_tests():
    def login(data="{}", changed=False):
        vm=test_runtime()
        vm.globals().DeltaSimDB=vm.execute("return "+data)
        vm.globals().changeTarget=changed
        vm.globals().reloaded=data!="{}"
        vm.execute("""
mockBags[0]={mockItem(8250)}
if reloaded then function time() return 77543 end end
calls=0
local run=DeltaSimEngine.RunIteration
DeltaSimEngine.RunIteration=function(...) calls=calls+1;return run(...) end
mockEvent("ADDON_LOADED","DeltaSim")
local d=DeltaSimDB
d.duration=15;d.durationVariation=0;d.talentString=DeltaSimPresets[3].code
if changeTarget then d.target.armor=d.target.armor+300 end
mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
local S=DeltaSim
if reloaded then assert(S.insights.has(8250)) else S.insights.toggle(8250) end
assert(S.auto.done==1)
bagCalls=calls
local P=S.planner
P.open(1)
if reloaded then
 assert(S.state.showUnreleased and P.phase==0)
else
 assert(not S.state.showUnreleased and P.phase==DeltaSimSources.release.current)
 S.journal.select("phase",0)
end
P.query="8250";P.availability=0;P.run();mockDrain()
assert(not P.running and #P.rows==1 and not P.lastError,P.lastError or tostring(#P.rows)..' '..tostring(P.message)..' '..calls)
mockEvent("PLAYER_LOGOUT")
local w=S.state
assert(w.wishes[8250] and w.lootMemo and next(w.lootMemo.rows) and w.plannerMemo and next(w.plannerMemo.results))
function serialize(v)
 local t=type(v)
 if t=="string" then return string.format("%q",v) end
 if t=="boolean" then return tostring(v) end
 if t=="number" then return string.format("%.17g",v) end
 assert(t=="table" and not getmetatable(v))
 local s={"{"}
 for k,x in pairs(v) do s[#s+1]="["..serialize(k).."]="..serialize(x).."," end
 s[#s+1]="}";return table.concat(s)
end
""")
        return vm
    first=login()
    saved=first.eval("serialize(DeltaSimDB)")
    assert first.globals().calls>first.globals().bagCalls>0
    assert first.eval('DeltaSim.state.wishes[8250]')
    again=login(saved)
    assert again.globals().calls==0,(again.globals().bagCalls,again.globals().calls)
    assert again.eval("DeltaSim.seed")==first.eval("DeltaSim.seed")
    changed=login(saved,True)
    assert changed.globals().calls>changed.globals().bagCalls>0
    print("SavedVariables round trip OK, cold / warm / different target iterations",first.globals().calls,again.globals().calls,changed.globals().calls, flush=True)
source('tests/mock.lua')
for f in read("DeltaSim/DeltaSim.toc").splitlines():
    if f.endswith(".lua"):source("DeltaSim/"+f)
g=l.globals()
if __name__=="__main__" and "--audit" in sys.argv:
    source("tests/loot_mock.lua")
    source("tests/loot_cold.lua")
g.initMock()
s=g.DeltaSim
def layout(tab):
    s.tab=tab;s.Draw()
    assert not s.drawing and not s.lastDrawError,s.lastDrawError
    cmd=list(s.layout().values())
    wide,high=s.extent()
    for v in cmd:
        assert v.x>=-.01 and v.y>=-.01 and v.x+v.w<=wide+.01 and v.y+v.h<=high+.01,(v.k,v.text,v.x,v.y)
    return cmd

def spans(text,base):
    color=base
    for part in re.split(r"(\|cff[\da-f]{6}|\|r)",text):
        if part=="|r":color=base
        elif part.startswith("|cff"):color="#"+part[4:]
        elif part:yield part,color

# The client writes up to 16 % wider than the preview font, measured on a player's screenshot.
GAME=1.16
SKINS=('skin1','skin2','skin3','skin4','skin5','skin6','skin7')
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
    p=t.copy() if False else t
    s=(p[b0][:,a0]*(1-fu)+p[b0][:,a1]*fu)*(1-fv)+(p[b1][:,a0]*(1-fu)+p[b1][:,a1]*fu)*fv
    s=s.reshape(h,m,w,n,4).mean((1,3))
    c=v.color or 'FFFFFF';s[...,:3]*=np.array([int(c[i:i+2],16)/255 for i in (0,2,4)]);s[...,3]*=v.alpha or 1
    piece=Image.fromarray(s.clip(0,255).round().astype('uint8'),'RGBA');img.paste(piece,(x0,y0),piece)
def wrapped(p,text,font,width):
    lines=['']
    for word in text.split(' '):
        trial=(lines[-1]+' '+word).strip()
        if lines[-1] and p.textlength(trial,font=font)*GAME>width:lines.append(word)
        else:lines[-1]=trial
    return lines
def draw(tab,filename=None,roll=False,strict=False,commands=None,dims=None,scale=1,dry=False):
    """dry only checks that every text fits its box, without painting anything."""
    from PIL import Image,ImageDraw,ImageFont
    import functools
    @functools.lru_cache(None)
    def font(n,b=False):
        return ImageFont.truetype(str(FONTS/('seguisb.ttf' if b else 'segoeui.ttf')),n)
    dims=dims or (tuple(s.rollSize.values()) if roll else tuple(s.extent()))
    img=Image.new("RGB",(dims[0]*scale,dims[1]*scale),'#2B2622' if roll or commands else 0);p=ImageDraw.Draw(img)
    def title(n):
        # Closer to the letters of the game than the interface font of the preview.
        own=FONTS/'Marcellus-Regular.ttf'
        return ImageFont.truetype(str(own),round(n)) if own.exists() else font(round(n))
    if commands is None:commands=list(s.rollLayout(s.loot.active).values()) if roll else layout(tab)
    order=['skin1','skin2','skin3','fill','art','skin4','edge','skin5','model','icon','decal','badge','mini','skin6','skin7','label','input','hit']
    for v in sorted(commands,key=lambda v:order.index(v.k)):
        x,y,w,h=v.x,v.y,v.w,v.h
        assert x>=-.01 and y>=-.01 and x+w<=dims[0]+.01 and y+h<=dims[1]+.01,(v.k,x,y,w,h,v.text)
        if dry and v.k!='label':continue
        if v.k in SKINS:skin(img,v,scale);continue
        if v.k=='label' and (v.shadow or v.lines or scale>1):
            parts=list(spans(v.text,'#'+(v.color or 'F2F4F7')));plain=''.join(q for q,_ in parts);size=v.size or 14
            measure=font(round(size))
            lines=wrapped(p,plain,measure,w) if v.lines else [plain]
            assert len(lines)<=(v.lines or 1),(filename,plain,lines)
            for q in lines:assert p.textlength(q,font=measure)*GAME<=w+.5,(filename,q,round(p.textlength(q,font=measure)*GAME),w)
            assert len(lines)*size*1.18<=h+2,(filename,plain,len(lines),size,h)
            f=title(size*scale*1.06);a={'CENTER':'m','RIGHT':'r'}.get(v.align,'l');tall=size*scale*1.18
            top=(y+h/2)*scale-tall*(len(lines)-1)/2
            for j,q in enumerate(lines):
                at=((x+{'m':w/2,'r':w,'l':0}[a])*scale,top+j*tall)
                runs=parts if len(lines)==1 else [(q,parts[0][1])]
                left=at[0]-{'m':.5,'r':1,'l':0}[a]*sum(p.textlength(t,font=f) for t,_ in runs)
                for t,c in runs:
                    if v.shadow:p.text((left+scale,at[1]+scale),t,font=f,anchor='lm',fill='#000000')
                    p.text((left,at[1]),t,font=f,anchor='lm',fill=c);left+=p.textlength(t,font=f)
            continue
        if v.k in ("fill","edge","badge"):p.rectangle((round(x*scale),round(y*scale),round((x+w)*scale)-1,round((y+h)*scale)-1),'#'+v.color)
        if v.k in ('art','model','decal'):
            from PIL import ImageChops
            from io import BytesIO
            f='DeltaSim/Art/'+(v.asset or 'shadow')+'.tga'
            tex=Image.open(BytesIO(archive.read(f)) if archive else f).convert('RGBA').resize((max(1,round(w*scale)),max(1,round(h*scale))),Image.Resampling.LANCZOS)
            if v.color:tex=ImageChops.multiply(tex,Image.new("RGBA",tex.size,"#"+v.color))
            img.paste(tex,(round(x*scale),round(y*scale)),tex)
        if v.k in ('icon','mini'):
            from glyphs import glyph
            entry=g.DeltaSimCatalog['items'][v.item] if v.item else None
            side=max(1,round(w*scale));picture=glyph(max(16,round(w)),entry.kind if entry else 0,entry.wt if entry else '',v.item or v.product or v.spell or sum(map(ord,v.icon or '')),v.dim)
            img.paste(picture if side==picture.width else picture.resize((side,side),Image.Resampling.LANCZOS),(round(x*scale),round(y*scale)))
        if v.k=='input' and scale>1:
            f=title(14*scale);text=v.text
            while text and p.textlength(text,font=f)>w*scale:text=text[:-1]
            p.text((x*scale,(y+h/2)*scale),text,font=f,anchor='lm',fill='#F2F4F7');continue
        if v.k not in ('label','input'):continue
        color='#'+(v.color or 'F2F4F7')
        f=font(v.size or 14,(v.size or 14)>15 or color=='#F1C575')
        text=v.text
        if v.k=="label" and "|cff" in text:
            parts=list(spans(text,color))
            width=sum(p.textlength(part,font=f) for part,_ in parts)
            assert width<=w,(text,width,w)
            pos=x+{"CENTER":(w-width)/2,"RIGHT":w-width}.get(v.align,0)
            for part,tint in parts:
                p.text((pos,y+h/2-1),part,font=f,anchor="lm",fill=tint)
                pos+=p.textlength(part,font=f)
            continue
        if p.textlength(text,font=f)>w:
            if strict:raise AssertionError((filename,text,p.textlength(text,font=f),w))
            if tab!=1 or not s.editSlot:print('truncate',tab,text)
            while text and p.textlength(text+'…',font=f)>w:text=text[:-1]
            text+='…'
        a={'CENTER':'m','RIGHT':'r'}.get(v.align,'l')
        p.text((x+{'m':w/2,'r':w,'l':0}[a],y+h/2-1),text,font=f,anchor=a+'m',fill=color)
    if filename=="survol":
        # The offline client has no GameTooltip. Show the real item data and
        # tooltip content in a stand-in frame with explicit preview labelling.
        candidate=next(v for v in layout(tab) if v.k=="hit" and v.x==557 and v.item==19019)
        p.rectangle((candidate.x,candidate.y,candidate.x+candidate.w-1,candidate.y+candidate.h-1),outline='#5DF2DC',width=2)
        for i,key in enumerate((s.live.gear[16],candidate.item)):
            item=g.DeltaSimCatalog['items'][key]
            x,y=13+i*271,310
            accent=['#B3A3FF','#56F2DC'][i]
            p.rounded_rectangle((x,y,x+263,y+157),5,'#050B16',outline=accent,width=1)
            p.text((x+12,y+10),['PORTÉ','OBJET SURVOLÉ'][i],font=font(11,True),fill=accent)
            p.text((x+251,y+10),'Niv. '+str(item.ilvl),font=font(11),fill='#BECBE2',anchor='ra')
            text=item.name
            if len(text)>35:text=text.replace(' of the Windseeker','\nof the Windseeker')
            p.text((x+12,y+31),text,font=font(13,True),fill=['#83BCFF','#FFAD58'][i])
            p.text((x+12,y+72),str(int(item.low))+'–'+str(int(item.high))+' dégâts',font=font(13),fill='white')
            p.text((x+251,y+72),'Vit. '+str(item.speed),font=font(13),fill='white',anchor='ra')
            info=[]
            for k,word in [('agi','Agilité'),('str','Force'),('ap','PA'),('sta','Endurance'),('hr','Toucher'),('cr','Critique')]:
                if item.stats[k]:info.append('+'+str(int(item.stats[k]))+' '+word)
            if not info:info=['Effet spécial'] if item.effects else ['Main droite']
            p.text((x+12,y+95),'   '.join(info),font=font(12),fill='#9CE7A5')
            p.text((x+12,y+128),candidate.tip.splitlines()[-1] if i else 'Main droite du personnage',font=font(12),fill=accent)
        p.polygon([(591,349),(608,363),(601,363),(604,371),(599,373),(595,365),(591,371)],'white',outline='#060D1B')
        p.rounded_rectangle((85,472,476,493),3,'#050B16')
        p.text((280,482),'Aperçu hors jeu · infobulles et icônes de démonstration',font=font(12),anchor='mm',fill='#C3CDDF')
    if dry:return
    name=filename or ['personnage','degats','talents','buffs','combat','profils','sacs'][tab-1]
    Path('apercus').mkdir(exist_ok=True)
    img.save('apercus/'+name+'.png')
def draw_auto_tooltips(sets=False):
    # Stand-ins for WoW artwork and item text. Draw the exact lines from the live post-call.
    from PIL import Image,ImageDraw,ImageFont
    from glyphs import glyph
    img=Image.new("RGB",(960 if sets else 844,370 if sets else 320),"#080F1E")
    p=ImageDraw.Draw(img)
    def font(n,b=False):
        return ImageFont.truetype(str(FONTS/("seguisb.ttf" if b else "segoeui.ttf")),n)
    title="BONUS DE SET ET ENCHANTEMENTS" if sets else "INFOBULLES DES OBJETS"
    p.text((25,16),"APERÇU HORS JEU    /    "+title,font=font(14,True),fill="#8FECE3")
    for x,index in ([(24,10),(490,9)] if sets else [(24,2),(432,6)]):
        if sets:
            b=g.DeltaSimProfiles.preset(3,True)
            assert g.DeltaSimProfiles.equip(b,9,278977)
            b.ench[9]=None
            if index==10:assert g.DeltaSimProfiles.equip(b,10,226828)
            b.level=60
            s.live=b
            s.changed()
            link=g.mockItem(15063,931) if index==10 else g.mockItem(226830,7656)
            v=s.loot.parse(link)
        else:v=s.loot.bags[index]
        item=v.info
        g.GameTooltip.hover(g.GameTooltip,v.link,"GetBagItem")
        g.mockDrain()
        text=g.GameTooltip.body(g.GameTooltip)
        assert "DPS" in text and re.search(r"(24|60|200|1000) combats",text),text
        w=446 if sets else 387
        p.rounded_rectangle((x,54,x+w,img.height-23),7,"#0E1521","#536078",width=2)
        img.paste(glyph(48,item.kind,item.wt or "",v.id,False),(x+18,75))
        p.text((x+82,72),v.name,font=font(20,True),fill="#83BCFF" if sets else "#D195FF")
        if sets:
            slot="Mains" if index==10 else "Poignets"
            desc="Gants portés   ·   Greater Agility" if index==10 else "Poignets portés   ·   Sans enchantement"
            assert ("Devilsaur 1 → 2" if index==10 else "Darkmantle 3 → 4") in text,text
        else:
            slot="Dague" if item.wt else "Anneau"
            desc=(f"{int(item.low)} – {int(item.high)} dégâts    ·    Vitesse {item.speed:.2f}" if item.wt else f"+{item.stats.str} Force     +{item.stats.agi} Agilité     +{item.stats.hr} Toucher")
        p.text((x+82,101),slot+"   ·   Niveau d’objet "+str(item.ilvl),font=font(15),fill="#ECD997")
        p.text((x+18,136),desc.replace(".",","),font=font(15),fill="#EBEFF7")
        p.line((x+17,168,x+w-16,168),fill="#354053")
        for j,line in enumerate(text.splitlines()):
            pos=x+18
            for part,color in spans(line,"#D9E3F3"):
                face=font(16,j==0 or "DPS" in part)
                p.text((pos,180+j*26),part,font=face,fill=color)
                pos+=p.textlength(part,font=face)
            assert pos<x+w-9 and 180+j*26+20<img.height-22
    img.save("apercus/ensembles.png" if sets else "apercus/survol-auto.png")
def render():
    g.initMock()
    g.DeltaSimDB.iterations=200
    s.restore();s.message=None;s.previous=None;s.only=False
    draw(1,"accueil")
    def click_label(text):
        labels=[c for c in s.layout().values() if c.k=="label" and c.text==text and 60<=c.y<140]
        assert len(labels)==1,(text,len(labels))
        c=labels[0]
        g.clickAt(c.x+c.w/2,c.y+c.h/2)
    click_label("Préparation")
    assert s.tab==4
    click_label("Tout retirer")
    click_label("Personnage")
    assert s.tab==1 and not s.lastDrawError
    draw(1,"sans-preparation")
    s.restore();s.message=None;s.previous=None
    s.simulate(False,True)
    while g.advance():pass
    assert s.results.dps>0
    draw(1,"personnage")
    g.clickAt(187,569)
    draw(1,"equipement")
    draw(1,"survol")
    s.mode=2;draw(1,"enchantements")
    s.mode=4;draw(1,"pierres")
    s.mode=1;s.Draw()
    g.clickAt(654,349,'RightButton')
    while g.advance():pass
    assert s.sheet.gear[16]==19019 and s.results.delta
    g.clickAt(935,177)
    draw(1,"modifications")
    draw(1,"resume")
    for i in range(2,7):draw(i)
    g.initMock()
    g.DeltaSimDB.target=g.DeltaSimProfiles.copy(g.DeltaSimProfiles.target)
    g.DeltaSimDB.duration=180
    g.DeltaSimDB.durationVariation=0
    eranikus=g.DeltaSimProfiles.preset(3,True)
    assert g.DeltaSimProfiles.equip(eranikus,13,10455)
    s.replace(eranikus)
    s.last=None
    s.chart=1
    s.simulate(False,True)
    while g.advance():pass
    name=g.DeltaSimCatalog['items'][10455].name
    assert s.results.abilities[name].dps>0
    for page in range(1,6):
        s.listPage=page
        if any(c.k=="label" and c.text==name for c in layout(2)):break
    else:raise AssertionError("Eranikus missing from damage breakdown")
    draw(2,"eranikus")
    g.DeltaSimDB.durationVariation=5
    g.initMock()
    source("tests/loot_mock.lua")
    s.loot.recent=l.table();s.loot.pick=None
    g.DeltaSimDB.lootPopup=True
    source("tests/auto_mock.lua")
    s.auto.set(True);g.mockDrain()
    g.SlashCmdList.DELTASIM("sacs")
    g.clickAt(135,230);g.mockFinish()
    draw_auto_tooltips()
    draw(7,"sacs")
    l.execute("mockBags[6]={mockItem(12590,1900),mockItem(18821),mockItem(278260)};mockBags[15]={mockItem(19289)}")
    g.mockEvent("BANKFRAME_OPENED");g.mockDrain()
    g.clickAt(346,145);g.mockDrain();g.clickAt(120,233);g.mockFinish()
    draw(7,"banque")
    g.mockEvent("BANKFRAME_CLOSED");g.mockDrain()
    g.mockStart(596,g.mockItem(17068),38);g.mockStep();g.mockFinish()
    g.mockStart(597,g.mockItem(280212),42);g.mockStep()
    draw(7,"jet",True)
    g.SlashCmdList.DELTASIM("butin");g.mockFinish()
    draw(7,"butin")
    s.loot.calculate(s.loot.active.item,200);g.mockFinish()
    draw(7,"jet-affine",True)
    g.mockEnd(596);g.mockEnd(597)
    g.mockFinish()
    draw_auto_tooltips(True)
def catalogue_audit():
    g.DeltaSimDB.iterations=10
    source('tests/loot_mock.lua')
    source('tests/effects.lua')
    g.initMock();source('tests/sets.lua');source('tests/eranikus.lua')
    source('tests/audit.lua')
if __name__=='__main__':
    g.DeltaSimDB.iterations=10
    source('tests/empty_preparation.lua')
    g.initMock()
    source('tests/migration.lua')
    g.initMock()
    source('tests/loot_mock.lua');source('tests/tooltip.lua')
    g.initMock()
    source('tests/integration.lua')
    if '--audit' in sys.argv:
        import parallel
        parallel.run('ui',[('auto_tests',(t,)) for t in ('planner','auto','verdict','journal','captures','iso','released')]+
            [('catalogue_audit',()),('memo_tests',())])
        # These three continue the session of the tests above and keep their order.
        g.initMock()
        source('tests/series.lua')
        g.initMock();source('tests/icons.lua')
        g.initMock();source('tests/loot_mock.lua');source('tests/loot.lua')
    if '--render' in sys.argv:render()
