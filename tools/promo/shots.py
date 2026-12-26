"""What the promotion shows, taken from the addon: its windows at three times their size, and the exact lines of its tooltips.

    node tools/promo/icons.js <folder>
    python tools/promo/shots.py <folder> [en] [fr]

Writes <folder>/<language>/*.png and *.json. Icons: tools/promo/icons.js in place of the plain
stand-ins of tests/glyphs.py. Every number comes from the fights that the addon simulates in the mock client."""
import json,re,sys
from pathlib import Path
from functools import lru_cache
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/promo'),str(ROOT/'tools'),str(ROOT/'tests')]
OUT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT/'apercus/promo'
SCALE=3
HERO=13348     # the blue sword that opens the film: Demonshear, slow and strong, better than a good axe

def paint():
    """The painted icons take the place of the plain ones, everywhere in the drawings."""
    import glyphs,ui
    index=json.loads((OUT/'icons.json').read_text());sheet=Image.open(OUT/'icons.png').convert('RGB');side=index['size'];rows={k:i for i,k in enumerate(index['kinds'])}
    WORN={1:'helm',2:'neck',3:'shoulders',4:'cloak',5:'chest',6:'wrist',7:'hands',8:'waist',9:'legs',10:'feet',11:'ring',12:'trinket',14:'bow'}
    ARMS={'Sword':'sword','Dagger':'dagger','Axe':'axe','Mace':'mace','Fist':'fist','Staff':'staff','Polearm':'polearm','Shield':'shield','OffHand':'offhand'}
    POISONS={11354,11337,25351,2824,2823,11340,8679}
    @lru_cache(None)
    def glyph(n,kind,wt,seed,dim):
        name=WORN.get(kind) or ARMS.get(wt) or ('sword' if kind==13 else 'poison' if seed in POISONS else ('slash','bolt','star','eye','slash')[seed%5])
        v=7 if seed==HERO else seed*7%30;x,y=v*side,rows[name]*side;tile=sheet.crop((x,y,x+side,y+side))
        if dim:tile=tile.convert('L').point(lambda q:int(q*.55)).convert('RGB')
        return tile.resize((n,n),Image.Resampling.LANCZOS)
    glyphs.glyph=ui.glyph=glyph
    return glyph

def answer(vm,item,words):
    """One tooltip: its name, its colour, its slot, then our lines as the addon wrote them."""
    import ingame,ui
    vm.execute("for i=1,3 do GameTooltip:hover(mockItem(%d));mockDrain(120000);GameTooltip:Hide() end"%item)
    kept=[];real=ui.tooltip
    ui.tooltip=lambda *a,**k:kept.append(a) or real(*a,**k)
    try:ingame.shot(vm,item)
    finally:ui.tooltip=real
    name,color,native,lines=kept[0][:4];assert any('DPS' in q for q in lines),(item,lines)
    return dict(id=item,name=name,color=color,slot=native[0][0],type=native[0][1],lines=[q for q in lines])

def rogue(language):
    """The level 60 Rogue of the page: his bags, the page of a slot, a trial, the map, the workshop, the best talents."""
    import goals,ingame,pictures,ui,display
    glyph=paint();pictures.PREFIX='en-' if language=='en' else ''
    folder=OUT/language;folder.mkdir(parents=True,exist_ok=True);data={}
    vm=ingame.session();g=vm.globals();g.mockBrief=True;g.mockWidth,g.mockGoals,g.length=ui.game_width,True,45
    vm.execute(goals.ROGUE,name='goals setup');vm.execute(pictures.client()+'function UnitFactionGroup() return "Alliance" end',name='names')
    if language=='fr':vm.execute('local name=C_Item.GetItemNameByID;local other={[12082]="Épaulières du lynx",[14503]="Épaulières de minuit",[12927]="Épaulières du veilleur"};C_Item.GetItemNameByID=function(id) return other[id] or name(id) end')
    vm.execute('''
mockBags[0]={mockItem(15063),mockItem(17768),mockItem(12082),mockItem(12590),mockItem(8250),mockItem(13965),mockItem(18821),mockItem(9492),mockItem(118),mockItem(18814)}
S=DeltaSim;login();S.context.write(DeltaSimDB,"dungeon");S.changed()
DeltaSimDB.iterations=200;W=S.workshop
for _,k in ipairs({"sunder","curseOfRecklessness","curseOfElements","giftOfArthas"}) do DeltaSimDB.target[k]=false end
W.change(function(b) b.buffs,b.consumes,b.stones={},{},{} end);S.changed()
function calm() S.Draw();mockDrain(400000);S.Draw() end
mockDrain(400000);mockBags[0][11]=mockItem(12927);mockEvent("BAG_UPDATE_DELAYED");mockDrain(400000);openBags(true)
for _,i in ipairs(L.bags) do if i.id==12927 then L.calculate(i,200) end end;mockDrain(400000)''')
    def page(name):
        file='promo-%s-%s'%(language,name)
        ui.bind(vm);vm.execute('S.message=nil;S.Draw();assert(not S.lastDrawError,tostring(S.lastDrawError))')
        ui.draw(None,file,commands=display.checked_layout(vm,file),dims=tuple(ui.s.extent()),scale=SCALE)
        img=Image.open('apercus/%s.png'%file).convert('RGB');img.crop((33,33,img.width-33,img.height)).save(folder/(name+'.png'));Path('apercus/%s.png'%file).unlink()
    vm.execute('SlashCmdList.DELTASIM("");search();mockDrain(400000);E.navigate(1);E.pickSlot(3);search();calm();E.pickSlot(3,"own12927/0");calm()');page('slot')
    vm.execute('E.navigate(2);search();calm()');page('map')
    vm.execute('E.navigate(3);calm()');page('combat')
    vm.execute('E.lab("pieces",16);calm()');page('workshop')
    vm.execute('W.change(W.rooms.pieces.shown[1].apply);mockFinish();calm()');page('trial')
    vm.execute('W.enter("talents");calm();W.rooms.talents.show("best");calm();S.search.start("talents");mockDrain(400000);calm()');page('talents')
    return data,glyph
def bag(language):
    """The same Rogue: the sign that the addon puts on each piece of the bag."""
    import goals,ingame,pictures,ui
    glyph=paint();pictures.PREFIX='en-' if language=='en' else '';data={}
    vm=ingame.session();g=vm.globals();g.mockBrief=True;g.mockWidth,g.length=ui.game_width,45
    vm.execute(goals.ROGUE,name='goals setup');vm.execute(pictures.client()+'function UnitFactionGroup() return "Alliance" end',name='names')
    if language=='fr':vm.execute('local name=C_Item.GetItemNameByID;local other={[12082]="Épaulières du lynx",[14503]="Épaulières de minuit",[12590]="Dague du givre",[12927]="Épaulières du veilleur"};C_Item.GetItemNameByID=function(id) return other[id] or name(id) end')
    vm.execute('''
mockBags[0]={mockItem(15063),mockItem(17768),mockItem(12082),mockItem(12590),mockItem(8250),mockItem(13965),mockItem(18821),mockItem(9492),mockItem(118),mockItem(18814)}
S=DeltaSim;login();S.context.write(DeltaSimDB,"dungeon");S.changed();DeltaSimDB.iterations=200
for _,k in ipairs({"sunder","curseOfRecklessness","curseOfElements","giftOfArthas"}) do DeltaSimDB.target[k]=false end
S.workshop.change(function(b) b.buffs,b.consumes,b.stones={},{},{} end);S.changed()
mockDrain(400000);mockBags[0][11]=mockItem(12927);mockEvent("BAG_UPDATE_DELAYED");mockDrain(400000);openBags(true)
for _,i in ipairs(L.bags) do if i.id==12927 then L.calculate(i,200) end end;mockDrain(400000)''')
    signs=vm.eval('signs()');data['bag']=[]
    for slot in range(1,12):
        g.link=vm.eval('mockBags[0][%d]'%slot);v=vm.eval('DeltaSim.loot.parse(link)')
        data['bag'].append(None if not v else dict(id=v.id,name=v.name,color=ingame.QUALITY[v.info.q],face=signs['0/%d'%slot],kind=v.info.kind,wt=v.info.wt or ''))
    assert sum(1 for q in data['bag'] if q and q['face']=='up')>5,data['bag']
    return data,glyph
def hero(language):
    """A level 60 Paladin with one weapon, and the blue sword that drops: the tooltip that opens the film."""
    import advice,ingame,pictures,ui
    glyph=paint();pictures.PREFIX='en-' if language=='en' else ''
    setup=advice.SETUP;advice.SETUP=pictures.client()+setup
    if language=='fr':advice.SETUP+='local name=C_Item.GetItemNameByID;C_Item.GetItemNameByID=function(id) return id==%d and "Tranche-démon" or name(id) end;'%HERO
    vm=advice.session("PALADIN","retribution",60,"Alliance","16=13018,1=12640,3=12927,5=11726,7=14554,8=14616,10=12639,11=13098,12=12548,13=13965",lang=language)
    vm.globals().mockWidth=ui.game_width;vm.execute("DeltaSimDB.lootAuto=true;DeltaSimDB.hinted=99;DeltaSim.state.told={role=DeltaSim.roles.now and DeltaSim.roles.now.key,n=99};mockDrain(90000)")
    data=dict(hero=answer(vm,HERO,None));advice.SETUP=setup
    return data,glyph
def quest(language):
    """A level 22 Warrior who hands in The Defias Brotherhood: the three rewards of the game, and the sign on each."""
    import classes,ingame,pictures
    glyph=paint();fr=language=='fr';pictures.PREFIX='' if fr else 'en-'
    names=("Chausses de l’Ouest","Tunique de l’Ouest","Bâton de l’Ouest") if fr else ("Chausses of Westfall","Tunic of Westfall","Staff of Westfall")
    vm=classes.session('WARRIOR',22)
    vm.execute(pictures.client()+'''begin();S.frame:Hide();worn[7],worn[5]=4800,14730;reread();S.beta.set(true);mockDrain(200000)
turnIn({{id=6087,name="%s",quality=3},{id=2041,name="%s",quality=3},{id=2042,name="%s",quality=3}});mockDrain(400000)
Q=S.quests;faces={};for i,e in ipairs(Q.entries) do faces[i]=S.bags.face(e.item) end;given=S.signs.offer(Q.state(),faces,#Q.entries)'''%names)
    out=[]
    for i,name in enumerate(names,1):
        info=vm.eval('Q.entries[%d].item.info'%i);out.append(dict(id=vm.eval('Q.entries[%d].item.id'%i),name=name,color=ingame.QUALITY[3],face=vm.eval('given[%d]'%i),kind=info.kind,wt=info.wt or ''))
    assert sum(q['face']=='up' for q in out)==1,out
    return dict(rewards=out),glyph
def paladin(language):
    """The level 40 Paladin: better, worse, too close to call, then a mace that only his healing outfit wants."""
    import advice,ingame,pictures,ui,outfits as sets
    glyph=paint();pictures.PREFIX='en-' if language=='en' else '';said=lambda fr,en:en if language=='en' else fr
    setup=advice.SETUP;advice.SETUP=pictures.client()+setup
    if language=='fr':advice.SETUP+='local name=C_Item.GetItemNameByID;local other={[870]="Hache de guerre du brasier",[7721]="Masse de l’aube",[10574]="Casque des ombres"};C_Item.GetItemNameByID=function(id) return other[id] or name(id) end;'
    vm=advice.session("PALADIN","retribution",40,"Alliance","16=13042,1=3836,3=4835,5=2870,7=4831,8=8160,11=2933",lang=language,talents="--05233011201301351")
    vm.globals().mockWidth=ui.game_width
    vm.execute("DeltaSimDB.lootAuto=true;C_SkillInfo={GetSkillLineInfoByID=function() return {name='%s',rank=200,maxRank=200,modifier=0} end}"%said("Armes","Weapons"))
    vm.execute("mockEvent('SKILL_LINES_CHANGED');mockEvent('PLAYER_REGEN_ENABLED');mockDrain(60000);DeltaSim.beta.set(true);DeltaSimDB.hinted=99;DeltaSim.state.told={role='retribution',n=99};mockDrain(90000)")
    pieces=(870,7721,10574);data={}
    for i in pieces:vm.execute("GameTooltip:hover(mockItem(%d));mockDrain(60000);GameTooltip:Hide()"%i)
    data['verdicts']=[answer(vm,i,None) for i in pieces]
    vm.execute(sets.CLIENT,name="outfits client")
    vm.execute("""S,W,R,E=DeltaSim,DeltaSim.wardrobe,DeltaSim.roles,DeltaSim.essential;worn=copy(S.live.gear)
outfits={{id=0,icon=1,name="%s",gear=copy(worn)},{id=1,icon=2,name="%s",gear=best("tank",38,2,1,true)},{id=2,icon=3,name="%s",gear=best("holy",38,2,1,true)}}
pack({870,7721});mockEvent("EQUIPMENT_SETS_CHANGED");mockEvent("BAG_UPDATE_DELAYED");mockDrain(90000);S.state.told={role=S.roles.now.key,n=0}"""%tuple(said("Dégâts|Tank|Soins","Damage|Tank|Healing").split("|")))
    vm.execute("GameTooltip:hover(mockItem(7721));mockDrain(60000);GameTooltip:Hide()");data['outfits']=answer(vm,7721,None)
    advice.SETUP=setup
    return data,glyph
KINDS=dict(rogue=rogue,bag=bag,hero=hero,paladin=paladin,quest=quest)
def run(kind,language):
    data,glyph=KINDS[kind](language)
    (OUT/language).mkdir(parents=True,exist_ok=True);(OUT/language/(kind+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
    print(kind,language,len(data))
if __name__=='__main__':
    if len(sys.argv)>3 and sys.argv[2] in KINDS:run(sys.argv[2],sys.argv[3])
    else:
        import subprocess
        for name in ('native','mark','native_stone'):Image.open(ROOT/('DeltaSim/Art/%s.tga'%name)).convert('RGBA').save(OUT/(name+'.png'))
        from concurrent.futures import ThreadPoolExecutor
        # The two long ones first, four at a time.
        jobs=[(kind,language) for kind in KINDS for language in ([a for a in sys.argv[2:] if a in ('en','fr')] or ('en','fr'))]
        with ThreadPoolExecutor(4) as pool:done=list(pool.map(lambda q:subprocess.call([sys.executable,__file__,str(OUT),*q]),jobs))
        assert not any(done),list(zip(jobs,done))
