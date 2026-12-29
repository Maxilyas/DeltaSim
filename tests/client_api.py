"""Every client function and event DeltaSim uses, checked against the interface source of the client.

    git clone --depth 1 --branch forever https://github.com/Gethe/wow-ui-source .ref/wow-ui-source
    python tests/client_api.py [path]

A name counts as known when the generated API documentation declares it or when the client's own
interface uses it. Optional names are those the addon calls through a guard, for other clients."""
import re,struct,sys
from pathlib import Path
from lupa.lua51 import LuaRuntime
import ui

SOURCE=Path(sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith('--') else '.ref/wow-ui-source')
# Read behind a type check, with another path when absent.
OPTIONAL={'BankFrame','GetItemInfo','GetItemInfoInstant','GetContainerNumSlots','GetContainerItemLink','GetRealZoneText','GetInstanceInfo',
          'GetSpellTexture','GetTalentInfo','GetNumTalents','GetNumTalentTabs','GetTalentTabInfo','GetWeaponEnchantInfo','UnitCreatureFamily'}
def online():
    """The first number of the manifest, the one that CurseForge is told (tools/curseforge.py), is the version that is online."""
    number=re.search(r'## Interface: (\d+)',ui.read('DeltaSim/DeltaSim.toc'))[1]
    client=(SOURCE/'version.txt').read_text().strip()
    a,b,c,_=map(int,client.split('.'))
    assert int(number)==a*10000+b*100+c,('The game that is online is',client,'and the manifest starts with',number)
    print('Online: %s, the first version of the manifest OK'%client)
def used():
    functions,events={},{}
    for f in ui.read('DeltaSim/DeltaSim.toc').splitlines():
        if not f.endswith('.lua') or f in ('Catalog.lua','Sources.lua','Gear.lua','Checkup.lua'):continue # the last one holds the list of them all
        text=re.sub(r'--[^\n]*','',ui.read('DeltaSim/'+f))
        events.update((e,f) for e in re.findall(r'"([A-Z][A-Z]+(?:_[A-Z0-9]+)+)"',text) if not e.endswith(('SLOT','TOPLEFT')))
        code=re.sub(r'"(?:\\.|[^"\\\n])*"','""',text)
        functions.update((n,f) for n in re.findall(r'\bC_[A-Z]\w+\.[A-Z]\w+',code))
        # read(C_Item,"GetItemNameByID",id)
        functions.update((space+'.'+n,f) for space,n in re.findall(r'\b(C_[A-Z]\w+),"([A-Z]\w+)"',text))
        for alias,space in re.findall(r'\blocal (\w+)\s*=\s*(C_[A-Z]\w+)',code):
            functions.update((space+'.'+n,f) for n in re.findall(r'\b'+alias+r'\.([A-Z]\w+)',code))
        defined=set(re.findall(r'\bfunction (?:\w+[.:])?(\w+)',code))|set(re.findall(r'\blocal (?:function )?(\w+)',code))
        for n in re.findall(r'(?<![\w.:])((?:Get|Unit|Is|Can|In|Set|Handle|Create)[A-Z]\w+)\b',code):
            if n not in defined:functions[n]=f
    return functions,events
# Names of other addons, and strings of the client that its source does not hold.
OTHERS={'AtlasLootTooltip','Auctionator','Baganator','ElvUI','DAMAGE_TEMPLATE'}
def names():
    """Every global read by the files of the addon, from their bytecode: nothing depends on how a line is written."""
    dump=LuaRuntime(encoding=None).eval(b'function(source,name) return string.dump(assert(loadstring(source,name))) end')
    read,written={},set()
    for f in ui.read('DeltaSim/DeltaSim.toc').splitlines():
        if not f.endswith('.lua'):continue
        b=dump(ui.read('DeltaSim/'+f).encode(),f.encode());at=12
        def take(form):
            nonlocal at
            v=struct.unpack_from('<'+form,b,at);at+=struct.calcsize('<'+form)
            return v[0] if len(v)==1 else v
        def text():
            nonlocal at
            n=take('Q');at+=n
            return b[at-n:at-1] if n else None
        def function():
            text();take('ii4B')
            code=take('%dI'%n) if (n:=take('i'))>1 else (take('I'),)
            values=[]
            for _ in range(take('i')):
                kind=take('B');values.append(text() if kind==4 else take('d') if kind==3 else take('B') if kind==1 else None)
            for _ in range(take('i')):function()
            take('%di'%take('i'))
            for _ in range(take('i')):text();take('ii')
            for _ in range(take('i')):text()
            for word in code:
                if word&63==5:read.setdefault(values[word>>14].decode(),f)
                if word&63==7:written.add(values[word>>14].decode())
        function()
    plain=set(LuaRuntime().eval('function() local t={};for k in pairs(_G) do t[#t+1]=k end return t end')().values())
    return {n:f for n,f in read.items() if n not in written and n not in OTHERS and (n not in plain or n in ('os','io','require','package','debug','python'))}
def widgets():
    """Every method called on a frame, a button, a texture, a text, a line to type in or the model, on every page, against the
    documentation of that kind: the mock gives all of them to everybody."""
    base=SOURCE/'Interface/AddOns/Blizzard_APIDocumentationGenerated'
    def api(files):return {n for f in files.split() for n in re.findall(r'\n\t\t\tName = "(\w+)",\n\t\t\tType = "Function"',(base/(f+'Documentation.lua')).read_text(encoding='utf-8',errors='replace'))}
    region=api('SimpleScriptRegionAPI SimpleScriptRegionResizingAPI SimpleFrameScriptObjectAPI')
    frame=region|api('SimpleFrameAPI')
    kinds={'Frame':frame,'Button':frame|api('SimpleButtonAPI'),'EditBox':frame|api('SimpleEditBoxAPI'),
        'Texture':region|api('SimpleRegionAPI SimpleTextureBaseAPI SimpleTextureAPI'),'FontString':region|api('SimpleRegionAPI SimpleFontStringAPI'),
        'DressUpModel':frame|api('FrameAPICharacterModelBase FrameAPIDressUpModel')}
    used=set()
    import modules
    log="""
called={};print=function() end
local make=CreateFrame
function CreateFrame(kind,...)
 local f=make(kind,...)
 if kind~="GameTooltip" then
  local mt=getmetatable(f);local methods=mt.__index
  mt.__index=function(_,k) if type(k)=="string" and k:find("^%u") then called[kind.."."..k]=true end;return methods[k] end
 end
 return f
end
"""
    read=ui.read
    # The recorder starts with the mock, before the first frame of the addon.
    ui.read=lambda f:read(f)+log.replace('\n',' ') if f=='tests/mock.lua' else read(f)
    try:
        for token in ('ROGUE','HUNTER'):
            vm=modules.load(token);vm.execute("""
mockBags={[0]={mockItem(17068)}};DeltaSimDB={duration=20,iterations=20}
if token~="ROGUE" then DeltaSimDB.characters={["Mock-1"]={talentString=DeltaSimClasses.active.builds[1].code}} end
mockEvent("ADDON_LOADED","DeltaSim");if token=="ROGUE" then DeltaSimDB.talentString=DeltaSimPresets[3].code end;mockEvent("PLAYER_ENTERING_WORLD")
local S=DeltaSim
local function look() S.Draw();for i=1,30 do advance() end;assert(not S.lastDrawError,S.lastDrawError) end
SlashCmdList.DELTASIM("");look()
for page=1,4 do S.essential.navigate(page);look() end
for _,room in ipairs(S.workshop.order) do S.essential.lab(room);look() end
S.workshop.rooms.sets.view="trade";look()
mockStart(1,mockItem(17068),30);for i=1,60 do advance() end;assert(S.rollFrame and not S.rollError)
S.goals.places=S.goals.places;S.state.goal={key="quests",name="x",lines={{id=17068,text="y"}}};S.tracker.set(true);assert(S.trackerFrame and not S.trackerError)
""")
            used|=set(vm.eval('function() local t={};for k in pairs(called) do t[#t+1]=k end return t end')().values())
    finally:ui.read=read
    wrong=sorted(k for k in used if k.split('.')[1] not in kinds[k.split('.')[0]])
    print('Widgets:',len(used),'methods on',len({k.split('.')[0] for k in used}),'kinds')
    if wrong:raise SystemExit('No such method in this client: '+', '.join(wrong))
def fields():
    """A field of a module is a function or a value, never both: the second would break the calls of the first."""
    functions,values={},{}
    for f in ui.read('DeltaSim/DeltaSim.toc').splitlines():
        if not f.endswith('.lua'):continue
        code=ui.read('DeltaSim/'+f).replace('\r\n','\n')
        if len(code)>400000:continue
        code=re.sub(r'--[^\n]*','',code);alias={}
        for name,local in re.findall(r'^S\.(\w+)=(\w+)$',code,re.M):alias[local]='S.'+name
        for left,right in re.findall(r'^local ([\w,]+)=(.+)$',code,re.M):
            for a,b in zip(left.split(','),right.split(',')):
                if re.fullmatch(r'S\.\w+',b.strip()):alias[a]=b.strip()
                elif b.strip() in ('DeltaSim','DeltaSimProfiles'):alias[a]={'DeltaSim':'S','DeltaSimProfiles':'M'}[b.strip()]
        def full(x):head,_,rest=x.partition('.');return alias.get(head,f+':'+head)+'.'+rest
        for x in re.findall(r'function (\w+(?:\.\w+)+)\s*\(',code):functions[full(x)]=f
        for x in re.findall(r'(?<![\w.])(\w+(?:\.\w+)+)\s*=(?!=)',code):values[full(x)]=f
    # Foe.lua gives a function to c.lent both times, once behind the table of c.called on the same line.
    both=sorted(set(functions)&set(values)-{'Foe.lua:c.lent'})
    assert not both,'A function and a value under one name: '+', '.join(both)
    print(len(functions),'functions of the modules, none hidden by a value')
def known():
    documented,events,body=set(),set(),[]
    base=SOURCE/'Interface/AddOns'
    for path in (base/'Blizzard_APIDocumentationGenerated').glob('*.lua'):
        text=path.read_text(encoding='utf-8',errors='replace')
        space=re.search(r'Namespace = "(\w+)"',text)
        for n in re.findall(r'Name = "(\w+)",\s*Type = "Function"',text):
            documented.add((space[1]+'.' if space else '')+n);documented.add(n)
        events.update(re.findall(r'LiteralName = "(\w+)"',text))
    for path in base.rglob('*'):
        if path.suffix in ('.lua','.xml'):body.append(path.read_text(encoding='utf-8',errors='replace'))
    return documented,events,set(re.findall(r'\b(?:C_\w+\.)?\w+','\n'.join(body)))
def window(words):
    """The character window: every name Dock.lua counts on, and the places tests/dock.py gives to its own copy."""
    import dock
    def text(path):return (SOURCE/'Interface/AddOns'/path).read_text(encoding='utf-8',errors='replace')
    game='Blizzard_UIPanels_Game/Camelot/'
    frame,doll,code=text(game+'CharacterFrame.xml'),text(game+'PaperDollFrame.xml'),text(game+'CharacterFrame.lua')
    vm=dock.client();vm.execute('player()')
    sizes=dict(re.findall(r'CHARACTER_FRAME_(\w+) = (\d+)',text(game+'CharacterFrameConstants.lua')))
    assert sizes==dict(WIDTH='631',HEIGHT='484',COLLAPSED_WIDTH='398') and vm.eval('CharacterFrame:GetWidth()*1000+CharacterFrame:GetHeight()')==631484,sizes
    assert re.search(r'parentKey="LeftPaneHost">\s*<Size x="398"/>\s*<Anchors>\s*<Anchor point="TOPLEFT" x="0" y="-20"/>',frame)
    assert re.search(r'parentKey="ModeTabs">\s*<Size x="64" y="384"/>\s*<Anchors>\s*<Anchor point="TOPLEFT" relativePoint="TOPRIGHT" y="-30"/>',frame)
    assert len(re.findall(r'name="CharacterFrameModeTab\d" parentArray="Tabs"',frame))==6 and 'previousVisibleTab, "BOTTOMLEFT", 0, -2)' in code
    for event in ('Show','Hide'):assert 'TriggerEvent("CharacterFrame.%s")'%event in code,event
    assert '"InsecureKeyboardInputPropagatorTemplate" propagateKeyboardInput="true"' in text('Blizzard_FrameXML/SecureTemplatesBase.xml')
    # The slots. The first weapon is placed by PaperDollItemSlotButton_OnLoad, for a class with a ranged weapon.
    assert 'self:SetPoint("BOTTOM", CharacterFrame.LeftPaneHost, -60, 30)' in text(game+'PaperDollFrame.lua')
    slots=re.findall(r'<ItemButton name="(Character\w+Slot)" inherits="PaperDollItemSlotButton\w+Template"(?:/>|>\s*<Anchors>\s*<Anchor ([^>]*)/>)',doll)
    for name,anchor in slots:
        a=dict(re.findall(r'(\w+)="([^"]*)"',anchor)) or dict(point='BOTTOM',relativeTo='CharacterFrameLeftPaneHost',x='-60',y='30')
        point,rel,to,x,y=vm.eval('function(n) return unpack(mockState[_G[n]].points[1]) end')(name)
        assert (point,to,x,y)==(a['point'],a.get('relativePoint',a['point']),float(a['x']),float(a['y'])),(name,a,point,to,x,y)
        assert vm.eval('function(f,n) return f==_G[n] end')(rel,a['relativeTo']),(name,a)
    # The GearScore stands in the corner of the page of the slots, which is as large as the window. What the client tells of a piece,
    # in this order, and the names of its places.
    assert 'name="PaperDollItemsFrame" parentKey="ItemsFrame" setAllPoints="true"' in doll and 'name="PaperDollFrame" mixin="PaperDollFrameMixin" setAllPoints="true"' in doll
    asks=text('Blizzard_APIDocumentationGenerated/ItemDocumentation.lua');asks=asks[asks.index('Name = "GetItemInfo",'):]
    answers=re.findall(r'Name = "(\w+)"',asks[asks.index('Returns ='):])
    assert (answers[2],answers[3],answers[8])==('itemQuality','itemLevel','itemEquipLoc'),answers[:9]
    places={'INVTYPE_'+n for q in re.findall(r'"((?:[A-Z0-9]{3,} ?)+)"',re.search(r'for weight,names in .*? do\n',ui.read('DeltaSim/GearScore.lua').replace('\r\n','\n'),re.S)[0]) for n in q.split()}
    assert len(places)==23 and not places-words,(len(places),places-words)
    # Opened by ToggleCharacter from an addon, this window ends on the health bar of the player, hidden from addons.
    assert 'showNumeric = true' in code and 'self.activeSubframe == "PaperDollFrame"' in code
    assert not re.search(r'\bToggleCharacter\(',re.sub(r'--[^\n]*','',ui.read('DeltaSim/Dock.lua')))
    names=set(re.findall(r'\b(?:Show|Hide|Spell|Cursor|Static|Smart|Insecure|CHARACTER_)\w+',ui.read('DeltaSim/Dock.lua')))
    assert len(slots)==19 and not names-words,(len(slots),names-words)
    print('Character window: 19 slots, 6 side tabs, sizes, events and',len(names),'names as in the client')
def rewards():
    """The click on a reward of a quest (Quests.lua): the buttons of the game, what one of its clicks writes, and what its big button reads."""
    base=SOURCE/'Interface/AddOns/Blizzard_UIPanels_Game'
    def has(path,*parts):
        body=re.sub(r'\s+',' ',(base/path).read_text(encoding='utf-8',errors='replace'))
        for part in parts:assert part in body,(path,part)
    has('Blizzard_UIPanels_Game.toc','[Family]\\QuestInfo.lua [AllowLoadGameType mainline]')
    has('Mainline/QuestInfo.lua','function QuestInfoItem_OnClick(self) if ( self.type == "choice" ) then','QuestInfoFrame.itemChoice = self:GetID();','if ( QuestInfoFrame.chooseItems ) then QuestInfoItem_OnClick(self);',
        'QUEST_TEMPLATE_REWARD = { questLog = nil, chooseItems = true','QUEST_TEMPLATE_DETAIL = { questLog = nil, chooseItems = nil','QuestInfoFrame.rewardsFrame = QuestInfoRewardsFrame;','local rewardButtons = rewardsFrame.RewardButtons;','questItem.type = "choice";','-- deselect item QuestInfoFrame.itemChoice = 0;')
    has('Mainline/QuestFrame.lua','QuestInfo_Display(QUEST_TEMPLATE_REWARD, QuestRewardScrollChildFrame','if ( QuestInfoFrame.itemChoice == 0 and GetNumQuestChoices() > 0 ) then QuestChooseRewardError();')
    has('Mainline/QuestFrame.xml','name="QuestFrameCompleteQuestButton" inherits="UIPanelButtonTemplate" text="COMPLETE_QUEST"')
    print('Rewards of a quest: the click of the game, its choice and its button as in the client')
def social():
    """What Inspect.lua, Share.lua and History.lua count on: the inspect window, the line of the chat, the character sheet."""
    base=SOURCE/'Interface/AddOns'
    def text(path):return re.sub(r'\s+',' ',(base/path).read_text(encoding='utf-8',errors='replace'))
    def has(path,*parts):
        body=text(path)
        for part in parts:assert part in body,(path,part)
    # The game writes the unit when it asks, shows the window with the answer, and forgets the player when it closes.
    has('Blizzard_InspectUI/Camelot/Blizzard_InspectUI.lua','NotifyInspect(unit); InspectFrame.unit = unit;','UnitGUID(inspectUnit) == unit then','ShowUIPanel(InspectFrame);','the server drops the inspect data when flooded with inspect requests',
        'self.unit = nil;','if not PlayerSpellsFrame or not PlayerSpellsFrame:IsInspecting() then ClearInspectPlayer();')
    has('Blizzard_InspectUI/Camelot/Blizzard_InspectUI.xml','parentKey="ModeTabs"> <Size x="64" y="384"/> <Anchors> <Anchor point="TOPLEFT" relativePoint="TOPRIGHT" y="-30"/>','name="InspectFrameModeTab3" parentArray="Tabs"')
    has('Blizzard_InspectUI/Mainline/InspectPaperDollFrame.lua','GetInventoryItemLink(InspectFrame.unit,')
    has('Blizzard_PlayerSpells/Blizzard_PlayerSpellsFrame.lua','return (self.inspectUnit ~= nil) or (self.inspectString ~= nil);')
    has('Blizzard_UnitPopupShared/UnitPopupSharedButtonMixins.lua','UnitCanAttack("player", contextData.unit)','CanInspect(contextData.unit)')
    script=text('Blizzard_APIDocumentationGenerated/PlayerScriptDocumentation.lua')
    notify=script[script.index('Name = "NotifyInspect"'):];notify=notify[:notify.index('Name = ',30+notify.index('Arguments'))]
    assert 'Restrict' not in notify and 'Protected' not in notify,notify
    has('Blizzard_APIDocumentationGenerated/PaperDollInfoDocumentation.lua','LiteralName = "INSPECT_READY", SynchronousEvent = true, Payload = { { Name = "inspecteeGUID"')
    # A text opens the line, it is not sent. A line holds what Share.lua allows itself.
    limit=re.search(r'LIMIT=(\d+)',ui.read('DeltaSim/Share.lua'))[1]
    has('Blizzard_ChatFrameBase/Mainline/ChatFrameEditBox.xml','visibleBytes="%s"'%limit)
    has('Blizzard_ChatFrameBase/Shared/ChatFrameUtil.lua','function ChatFrameUtil.OpenChat(text, chatFrame','function ChatFrameUtil.GetActiveWindow()','if ( ChatFrameUtil.GetActiveWindow() ) then ChatFrameUtil.InsertLink(itemLink); else ChatFrameUtil.OpenChat(itemLink); end')
    first=re.search(r'FROM=(\d+)',ui.read('DeltaSim/History.lua'))[1]
    has('Blizzard_UIPanels_Game/Camelot/PaperDollFrame.lua','MIN_PLAYER_LEVEL_FOR_ITEM_LEVEL_DISPLAY = %s;'%first,'local avgItemLevel, avgItemLevelEquipped, avgItemLevelPvP = GetAverageItemLevel();','displayItemLevel = floor(displayItemLevel);')
    print('Inspection, line of the chat, level of the pieces: as in the client')
if __name__=='__main__':
    if not SOURCE.is_dir():raise SystemExit('Clone the client interface source first, see the top of this file.')
    functions,events=used();documented,declared,words=known()
    missing=[(n,f) for n,f in sorted(functions.items()) if n not in documented and n not in words]
    absent=[(n,f) for n,f in sorted(events.items()) if n not in declared and n not in words]
    print(len(functions),'client functions and',len(events),'event names used;',(SOURCE/'version.txt').read_text().strip())
    for n,f in missing:print('  function' if n not in OPTIONAL else '  optional',n,f)
    for n,f in absent:print('  event   ',n,f)
    unexpected=[n for n,_ in missing if n not in OPTIONAL]
    unexpected+=[n+' ('+f+')' for n,f in names().items() if n not in documented and n not in words]
    # The client refuses to listen to an event that it does not have, and the file stops there.
    unexpected+=[n+' ('+f+')' for n,f in events.items() if n not in declared and not n.startswith(('ANCHOR_','INVTYPE_'))]
    if unexpected:raise SystemExit('Unknown to this client: '+', '.join(unexpected))
    widgets()
    fields()
    window(words)
    rewards()
    social()
    online()
