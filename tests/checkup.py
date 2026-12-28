"""The text that a player copies when something is wrong (Checkup.lua): what the client answers, and nobody's name.
Add --zip <archive>, or the names of functions to run. --names writes the list of the functions that the addon asks for."""
import re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
import advice

# What nobody must read in it: the player, his realm, his guild, another player, his own number.
NAMES=("Zorglub","Hautroyaume","Les Gardiens","Quidam","Player-1234-0ABCDEF0")
CLIENT='''
function GetBuildInfo() return "1.60.1","71619","Dec 18 2026",16001 end
function UnitName(who) return who=="player" and "Zorglub" or "Quidam","Hautroyaume" end
function GetRealmName() return "Hautroyaume" end
function GetGuildInfo() return "Les Gardiens" end
local mine=UnitGUID
function UnitGUID(who) if who=="player" then return "Player-1234-0ABCDEF0" elseif who=="pet" then return "Pet-0-1-1-1-1863-0000000001" end return mine(who) end
C_SpellBook=C_SpellBook or {};C_SpellBook.IsSpellKnown=function(id) return id%2==0 end
C_DamageMeter={IsDamageMeterAvailable=function() return true end,GetAvailableCombatSessions=function() return {{sessionID=1,name="Quidam"}} end}
C_EventUtils={IsEventValid=function(e) return e~="PLAYER_SWING" end}
Enum=Enum or {};Enum.AddOnProfilerMetric={RecentAverageTime=1,PeakTime=2};C_AddOnProfiler={GetAddOnMetric=function(_,kind) return kind*.25 end}
function GetPhysicalScreenSize() return 1920,1080 end
C_AddOns={IsAddOnLoaded=function(name) return name=="Auctionator" end}
'''
def session(token='WARLOCK',role='affliction',level=30,lang='fr'):
    vm=advice.session(token,role,level,'Alliance','',lang=lang)
    vm.execute(CLIENT,name='client');vm.execute('S.read();mockDrain(60000)')
    return vm
def read(text):
    assert text.startswith('DeltaSim-diag-1; ') and '\n' not in text,text[:200]
    return dict(part.split('=',1) for part in text[len('DeltaSim-diag-1; '):].split('; '))

def told():
    """Every part has its number, and nobody is named, whatever was heard."""
    vm=session()
    vm.execute('''
for i=1,3 do mockEvent("PLAYER_SWING",i,0,"Quidam") end
mockEvent("INSPECT_READY","Player-1234-0ABCDEF0")
mockEvent("ADDON_ACTION_BLOCKED","DeltaSim","Button:SetPoint()");mockEvent("ADDON_ACTION_BLOCKED","Autre","Zorglub")
S.lastDrawError="Interface\\\\AddOns\\\\DeltaSim\\\\Widgets.lua:12: attempt to index a nil value; and more";S.bags.lastError="no field Zorglub of Player-1234-0ABCDEF0, realm Hautroyaume"
S.state.reviews={{at=1,dps=71,total=1420,duration=20,label="Quidam",source="1",spells={[0]=700,[686]=720},casts={[686]=6},swings={[0]=9,[1]=0,[2]=0}}}
''')
    text=vm.eval('S.checkup.text()');said=read(text)
    for name in NAMES:assert name not in text,(name,text)
    assert said['client']=='1.60.1.71619 (16001)' and said['class'].startswith('WARLOCK 30 ') and said['role']=='affliction, engine -, beta off',said
    assert re.match(r'\d+/\d+ missing \d',said['ranks']) and said['meter']=='yes, sessions list1',said
    assert said['heard'].count('PLAYER_SWING 3(1,0,text6)')==1 and 'INSPECT_READY 1(text20)' in said['heard'],said['heard']
    assert said['last']=='71 dps, 20 s, 2 sources, 6 casts, blows 9/0/0' and said['fights'].startswith('1, log '),said
    assert said['blocked']=='Button:SetPoint() 1' and said['error Widgets']=='Widgets.lua:12: attempt to index a nil value, and more' and said['error Bags']=='no field * of *, realm *',said
    assert 'PLAYER_SWING' in said['absent'] and said['beside']=='Auctionator' and said['screen'].startswith('1920x1080') and said['time']=='RecentAverageTime:0.25 PeakTime:0.50',said
    assert re.search(r'pet=text\d+, family',text) and ', read ' in said['pet'] and len(text)<9000,(len(text),said['pet'])
    # With the DPS of his level, the character that DeltaSim builds stands beside the one of the client.
    vm.execute('S.beta.set(true);S.beta.total();mockDrain(60000)');said=read(vm.eval('S.checkup.text()'))
    assert said['role']=='affliction, engine caster, beta on' and re.search(r'int:\d+/\d+',said['sheet']) and 'Succubus' in said['pet'],said
    print('The text of a player: %d parts, %d signs, nobody named OK'%(len(said),len(text)))

def numbers():
    """What the text says of a Paladin beside the client: his whole attack power, plate of his level, the number of each aura on him, and
    the talent points that he did not pay for. A point more than fifty-one, given by the game, never stops the fights of level 60."""
    vm=session('PALADIN','retribution',42)
    vm.execute('''
S.beta.set(true);mockDrain(60000)
function UnitAttackPower() return 180,22,-2 end
wearing={};C_PlayerInfo={CanUseItem=function(id) wearing[#wearing+1]=id;return true end}
C_UnitAuras={GetBuffDataByIndex=function(_,j) return ({{spellId=20217,points={}},{spellId=999001,points={}}})[j] end}
''')
    # A client that knows most of his strokes, the last rank of an aura without the lower ones, one rank of a seal and nothing of a third.
    vm.execute('''C_SpellBook=C_SpellBook or {};local own={[679]=1,[678]=1,[1866]=1,[680]=1,[2495]=1,[10299]=1,[1311649]=1,[21084]=1,[20287]=1,[20288]=1,[20289]=1,[20290]=1}
C_SpellBook.IsSpellKnown=function(id) asked=asked or {};asked[id]=true;return own[id]~=nil end''')
    said=read(vm.eval('S.checkup.text()'))
    assert re.match(r'15/\d\d missing 20163 20291 20419 20421 1311656 never .*\b26573\b',said['ranks']) and not vm.eval('asked[1752] or asked[2098]'),said['ranks']
    assert re.search(r'\bap:\d+/200\b',said['sheet']) and 'rap:' not in said['sheet'],said['sheet']
    assert said['wear']=='yes, heaviest yes' and said['auras'].endswith('spells 20217 999001'),(said['wear'],said['auras'])
    assert vm.eval('DeltaSimHeavyArmor[wearing[#wearing]]==4 and DeltaSimLevels[wearing[#wearing]]<=42')
    # Who heals at that level has no fight there: his sheet is that of his level all the same, and not that of level 60.
    vm=session('PALADIN','holy',42);vm.execute('S.roles.choose("holy");mockDrain(60000)');said=read(vm.eval('S.checkup.text()'))
    mine=dict(q.split(':') for q in said['sheet'].split())
    young,old=vm.execute('local b=M.copy(S.sheet);local old=M.build(b,DeltaSimDB).spirit;b.at=42;return M.build(b,DeltaSimDB).spirit,old')
    assert said['role'].startswith('holy, engine -') and int(mine['spi'].split('/')[0])==young<old,(said['role'],said['sheet'],young,old)
    vm=session('ROGUE',None,60)
    vm.execute('''
local nodes,by,want={},{},nil
for _,q in ipairs(DeltaSimPresets) do -- talents that his weapons allow
 local b=M.copy(S.loot.baseline());b.talents=DeltaSimCharacter.ParseTalentString(q.code or "")
 if not want and M.points(b.talents)==51 and not M.build(b,DeltaSimDB).error then want=b.talents end
end
local gift
for j,t in ipairs(DeltaSimData.talentTrees) do for i,v in ipairs(t.talents) do
 nodes[#nodes+1]=j*100+i;by[j*100+i]=v
 if not gift and v.row==0 and (want[v.key] or 0)<v.max then gift=v.key end
end end
assert(M.points(want)==51 and gift);want[gift]=(want[gift] or 0)+1
C_ClassTalents={GetActiveConfigID=function() return 501 end,HasUnspentTalentPoints=function() return false,0,0 end}
C_Traits={GetConfigInfo=function() return {treeIDs={900}} end,GetTreeNodes=function() return nodes end,
 GetNodeInfo=function(_,n) local v=by[n];local r=want[v.key] or 0;return {activeRank=r,ranksPurchased=v.key==gift and r-1 or r,activeEntry={entryID=n}} end,
 GetEntryInfo=function(_,e) return {definitionID=by[e].def} end,GetDefinitionInfo=function() return {} end}
local extra=M.copy(want);assert(not M.validTalents(extra))
S.read(true);mockDrain(200000)
assert(M.points(S.live.talents)==52 and M.validTalents(S.live.talents) and not S.live.fallback,M.points(S.live.talents))
local b=M.copy(S.loot.baseline());b.talents=M.copy(S.live.talents);assert(M.points(b.talents)==52 and not M.build(b,DeltaSimDB).error,M.build(b,DeltaSimDB).error)
''')
    assert '(52, bought 51, free 0)' in read(vm.eval('S.checkup.text()'))['talents'],read(vm.eval('S.checkup.text()'))['talents']
    print('Attack power in three parts, plate of his level, the auras by their number, a talent point given by the game OK')

def signs():
    """What is not read is not called good: talents that a known build replaces, a damage meter that the player turned off."""
    vm=session('MAGE','frost',30);marks=lambda:{m['text']:m['good'] for m in vm.eval('S.checkup.marks()').values()}
    vm.execute('C_CVar={GetCVarBool=function(name) if name=="damageMeterEnabled" then return on end end};on=true')
    good=marks();meter=vm.eval('S.text("check.meter.good")');assert good.get(meter) is True and read(vm.eval('S.checkup.text()'))['meter'].startswith('yes, sess')
    vm.execute('on=false;OPTIONS="Optionen";ADVANCED_OPTIONS_LABEL="Erweitert"');off=marks()
    assert meter not in off and off[vm.eval('S.text("check.meterOff.bad","Optionen, Erweitert")')] is False,off
    assert read(vm.eval('S.checkup.text()'))['meter'].startswith('yes off, sess')
    vm.execute('C_DamageMeter.GetAvailableCombatSessions=function() return {} end;S.review.import(true)')
    assert vm.eval('S.review.error')==vm.eval('S.text("review.meterOff","Optionen, Erweitert")'),vm.eval('S.review.error')
    vm.execute('on=true;S.review.import(true)');assert vm.eval('S.review.error')==vm.eval('S.text("review.noDamage")')
    bad=vm.eval('S.text("check.talents.bad")')
    vm.execute('S.live.unreadable,S.live.fallback=nil,true');assert marks().get(bad) is False
    vm.execute('S.live.fallback,S.live.talents,S.live.bare=nil,{},true');assert bad not in marks() and marks()[vm.eval('S.text("check.talents.good",0)')] is True
    print('Talents that a known build replaces, an empty tree, a damage meter turned off: each has its line OK')

def silent():
    """A client that has nothing, hides everything or refuses everything still gives a text, and the page stays up."""
    for what,client in (('absent','C_DamageMeter,C_EventUtils,C_AddOnProfiler,C_AddOns,GetPhysicalScreenSize,GetBuildInfo,C_SpellBook,IsSpellKnown=nil'),
        ('hidden','local secret={};issecretvalue=function(v) return v==secret end;for _,f in ipairs({"UnitAttackPower","UnitStat","GetCritChance","GetSpellBonusDamage","UnitPowerMax"}) do _G[f]=function() return secret,secret,secret end end;C_DamageMeter={IsDamageMeterAvailable=function() return secret end}'),
        ('refused','for _,f in ipairs({"UnitAttackPower","UnitStat","GetCritChance","GetHitModifier"}) do _G[f]=function() error("Zorglub") end end;C_DamageMeter={IsDamageMeterAvailable=function() error("no") end}')):
        vm=session('PALADIN','retribution',38);vm.execute('S.beta.set(true);mockDrain(60000)');vm.execute(client)
        text=vm.eval('S.checkup.text()');said=read(text)
        assert 'Zorglub' not in text and (what!='hidden' or 'hidden' in said['sheet'] and said['meter'].startswith('hidden')) and (what!='absent' or said['meter']=='absent, sessions absent'),said
        vm.execute('S.essential.navigate(4);S.essential.settings=5;S.Draw();assert(not S.lastDrawError,S.lastDrawError);assert(not S.checkup.lastError,S.checkup.lastError)')
        assert dict(vm.eval('S.checkup.marks()')[4]).get('good') is not True,what
    # Even when the text itself breaks, the page says what broke.
    vm=session();vm.execute('function S.facts.skills() error("broken on purpose") end;S.essential.navigate(4);S.essential.settings=5;S.Draw();assert(not S.lastDrawError,S.lastDrawError)')
    assert 'broken on purpose' in vm.eval('S.checkup.lastError')
    assert any('broken on purpose' in (c.text or '') for c in vm.eval('S.layout()').values() if c.k=='input')
    print('A client without them, one that hides them, one that refuses, and a part that breaks: always a text OK')

def page():
    """One click in the settings or one word in the chat, in both languages, every sentence whole; the old command says the errors."""
    import display,ui
    for lang in ('fr','en'):
        for token,role,level in (('WARLOCK','affliction',30),('ROGUE',None,7),('PALADIN','tank',45)):
            vm=session(token,role,level,lang);ui.bind(vm)
            if ui.FONTS:vm.globals().mockWidth=ui.game_width
            for word in ('diagnostic','diag','checkup','bug'):
                vm.execute('S.essential.settings=1;SlashCmdList.DELTASIM("%s");assert(S.essential.page==4 and S.essential.settings==5)'%word)
            vm.execute('S.essential.settings=1;S.Draw()');vm.eval('S.essentialModel().settings.pick')(5);vm.execute('S.Draw()')
            commands=display.checked_layout(vm,'checkup')
            if ui.FONTS:ui.draw(None,'diagnostic-%s-%s'%(token.lower(),lang),commands=commands,dims=tuple(ui.s.extent()),scale=2,dry='--draw' not in sys.argv)
            boxes=[c.text for c in commands if c.k=='input']
            assert len(boxes)==2 and boxes[0].startswith('DeltaSim-diag-1; ') and boxes[1]==vm.eval('S.checkup.PLACE'),boxes
            # Drawn again and again, it asks once; a moment later it asks again.
            vm.execute('asked=0;local text=S.checkup.text;S.checkup.text=function() asked=asked+1;return text() end;for i=1,20 do S.Draw() end;assert(asked<=1,asked)')
            vm.execute('local now=GetTime;GetTime=function() return now()+6 end;S.Draw();assert(asked>=1,"not again");GetTime=now')
    vm.execute('printed={};S.lastDrawError="one";SlashCmdList.DELTASIM("perf")')
    assert any('Widgets' in line for line in vm.eval('printed').values())
    print('The page: from the settings and from the chat, six characters, both languages OK')

def names():
    """The list of what the addon asks of the client is whole: a function that this client does not have is named in the text."""
    import client_api,ui
    functions,_=client_api.used();asked=sorted(set(functions)-client_api.OPTIONAL)
    file=root/'DeltaSim'/'Checkup.lua'
    if '--names' in sys.argv:
        import eol
        lines=['']
        for n in asked:
            if len(lines[-1])+len(n)>150:lines.append(n)
            else:lines[-1]=(lines[-1]+' '+n).strip()
        text=eol.read(file);i=text.index('K.names=[[');j=text.index(']]',i)
        eol.write(file,text[:i]+'K.names=[['+'\n'.join(lines)+text[j:])
    said=re.search(r'K\.names=\[\[(.*?)\]\]',ui.read('DeltaSim/Checkup.lua'),re.S)[1].split()
    assert said==asked,('python tests/checkup.py names --names',set(said)^set(asked))
    print('What the addon asks of the client: %d functions, all in the list OK'%len(said))

PARTS=('told','numbers','signs','silent','page','names')
if __name__=='__main__':
    import parallel
    names=[a for a in sys.argv[1:] if a in PARTS] or PARTS
    parallel.run('checkup',[(name,()) for name in names])
    print('Diagnostic OK')
