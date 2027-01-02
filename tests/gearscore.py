"""The GearScore at the bottom left of the character window: the numbers of the formula, worked out by hand here, and when it shows.
Add --zip <archive>, or the names of functions to run. tests/dock.py draws it with the rest of that window, in apercus/fiche.png.

The client is the one of tests/dock.py, with the sizes of the real window. What it knows of a piece is given piece by piece."""
import re,sys
from fractions import Fraction
from math import floor
import dock,ui

HELPERS='''
S,K=DeltaSim,DeltaSim.gearscore
-- What the client can tell of each piece: its level, its rarity, its place.
told_of,asked={},0
C_Item=C_Item or {}
function C_Item.GetItemInfo(what)
 asked=asked+1
 local id=type(what)=="number" and what or tonumber(what:match("item:(%d+)"))
 local v=told_of[id]
 if v then return "Piece "..id,"item:"..id,v[2],v[1],0,"","",1,"INVTYPE_"..v[3],0,0,4,2 end
end
for slot in pairs(worn) do worn[slot]=nil end
function wear(slot,id,level,quality,place)
 worn[slot]=id
 if level then told_of[id]={level,quality,place} end
 mockEvent("PLAYER_EQUIPMENT_CHANGED",slot,id==nil)
end
plate=corner
-- The number on screen, nil when there is none.
function score() assert(not K.lastError,K.lastError);local b=plate();return b and b:IsVisible() and assert(tonumber(b.word.text:match("^GearScore (%d+)$")),b.word.text) or nil end
function shows(n,what) local got=score();assert(got==n,(what or "").." expected "..tostring(n)..", got "..tostring(got)) end
'''
def client(token='ROGUE',**more):
    vm=dock.client(token=token,**more)
    vm.execute(HELPERS,name='helpers')
    return vm
run=dock.run

# level, rarity, place, and the number worked out by hand. (level - A) / B, times the place, times 1.8618, times the rarity, rounded down.
CASES=(
 (66,4,'HEAD',75),          # 65.8/1.629 = 40.393, x 1.8618 = 75.20
 (71,4,'WEAPON',80),        # 70.8/1.629 = 43.462, x 1.8618 = 80.92
 (76,4,'2HWEAPON',173),     # 75.8/1.629 = 46.532, x 2 x 1.8618 = 173.27
 (76,4,'FINGER',48),        # 46.532 x 0.5625 x 1.8618 = 48.73
 (26,4,'CHEST',29),         # 25.8/1.629 = 15.838, x 1.8618 = 29.49
 (8,2,'CHEST',0),           # nothing left
 (63,3,'ROBE',64),          # 62.25/1.8 = 34.583, x 1.8618 = 64.39
 (63,3,'SHOULDER',48),      # x 0.75 = 48.29
 (63,3,'TRINKET',36),       # x 0.5625 = 36.22
 (63,3,'RANGEDRIGHT',20),   # x 0.3164 = 20.37
 (60,2,'LEGS',48),          # 52/2 = 26, x 1.8618 = 48.41
 (60,2,'CLOAK',27),         # x 0.5625 = 27.23
 (7,2,'FEET',0),            # below
 (60,1,'HEAD',0),           # a common piece: 48.41 x 0.005 = 0.24
 (60,0,'2HWEAPON',0),       # a poor one: 96.81 x 0.005 = 0.48
 (80,5,'WEAPONMAINHAND',118),# legendary: 79.8/1.629 = 48.987, x 1.8618 = 91.20, x 1.3 = 118.57
 (90,5,'2HWEAPON',266),     # 89.8/1.629 = 55.126, x 2 x 1.8618 x 1.3 = 266.85
 (120,4,'SHIELD',136),      # the last one of the first line: 119.8/1.629 = 73.542, x 1.8618 = 136.92
 (130,4,'HOLDABLE',110),    # above 120: 38.55/0.65 = 59.308, x 1.8618 = 110.42
 (130,3,'WEAPONOFFHAND',111),# 48.625/0.8125 = 59.846, x 1.8618 = 111.42
 (130,2,'WRIST',59),        # 57 x 0.5625 x 1.8618 = 59.69
)
PLACES={1:'HEAD CHEST ROBE LEGS WEAPON WEAPONMAINHAND WEAPONOFFHAND SHIELD HOLDABLE',2:'2HWEAPON',Fraction(3,4):'SHOULDER HAND WAIST FEET',
 Fraction(9,16):'NECK CLOAK WRIST FINGER TRINKET',Fraction('0.3164'):'RANGED RANGEDRIGHT THROWN RELIC'}
PLACES={name:weight for weight,names in PLACES.items() for name in names.split()}
LINES={2:('8','2','73','1'),3:('0.75','1.8','81.375','0.8125'),4:('0.2','1.629','91.45','0.65')}
def exact(level,quality,place):
    """The same formula, in fractions: nothing here is rounded before the end."""
    line,part={0:(2,'0.005'),1:(2,'0.005'),5:(4,'1.3')}.get(quality,(quality,'1'))
    a,b=map(Fraction,LINES[line][2:] if level>120 else LINES[line][:2])
    return max(0,floor((level-a)/b*PLACES[place]*Fraction('1.8618')*Fraction(part)))

def formula():
    """Each rarity and each place, by hand, then every level against exact fractions."""
    piece=client().eval('K.piece')
    for level,quality,place,expected in CASES:
        assert exact(level,quality,place)==expected,(level,quality,place,expected,'by hand',exact(level,quality,place))
        assert piece(level,quality,'INVTYPE_'+place)==expected,(level,quality,place,expected,piece(level,quality,'INVTYPE_'+place))
    n=0
    for quality in range(6):
        for place in PLACES:
            for level in range(1,201):assert piece(level,quality,'INVTYPE_'+place)==exact(level,quality,place),(level,quality,place);n+=1
    for quality,place in ((6,'INVTYPE_HEAD'),(7,'INVTYPE_HEAD'),(4,''),(4,'INVTYPE_BAG')):assert piece(60,quality,place) is None
    print('Formula:',len(CASES),'numbers by hand,',n,'against exact fractions OK')

# What GearScore Forever 1.6.6 showed in the game, 2 January 2027: level, rarity, place, its number. Enchanted or not, it is the same.
SEEN=((40,4,'2HWEAPON',90),(44,4,'CHEST',50),(45,4,'WEAPON',51),(48,4,'2HWEAPON',109),(60,4,'2HWEAPON',136),(60,4,'FEET',51),(61,4,'CHEST',69),(61,4,'2HWEAPON',138),(65,4,'LEGS',74),
 (70,4,'2HWEAPON',159),(70,4,'HOLDABLE',79),(84,4,'2HWEAPON',191),(80,5,'2HWEAPON',237),(63,3,'SHIELD',64),(62,3,'RELIC',20),(40,2,'2HWEAPON',59),(65,2,'2HWEAPON',106))
# A whole outfit, slot by slot, and the 762 of its sheet.
OUTFIT=((1,57,3,'HEAD',58),(2,63,3,'NECK',36),(3,65,3,'SHOULDER',49),(15,65,3,'CLOAK',37),(5,61,4,'CHEST',69),(9,65,3,'WRIST',37),(10,58,3,'HAND',44),(6,65,3,'WAIST',49),(7,60,3,'LEGS',61),
 (8,60,4,'FEET',51),(11,63,3,'FINGER',36),(12,49,3,'FINGER',28),(13,63,3,'TRINKET',36),(14,58,3,'TRINKET',33),(16,63,3,'WEAPON',64),(17,54,3,'WEAPON',55),(18,61,3,'RANGED',19))
def seen():
    """The numbers of GearScore Forever itself, piece by piece, then the total of a character that wore seventeen of them."""
    vm=client();piece=vm.eval('K.piece')
    for level,quality,place,n in SEEN+tuple(q[1:] for q in OUTFIT):assert piece(level,quality,'INVTYPE_'+place)==n,(level,quality,place,n,piece(level,quality,'INVTYPE_'+place))
    run(vm,'player();'+';'.join('wear(%d,%d,%d,%d,"%s")'%(slot,400+slot,level,quality,place) for slot,level,quality,place,_ in OUTFIT)+';shows(762,"the total of GearScore Forever")')
    print('Seen in the game:',len(SEEN)+len(OUTFIT),'pieces and a total of 762, the same as GearScore Forever OK')

def worn():
    """The outfit piece by piece: each change shows at once, an empty place counts for nothing, the shirt and the tabard neither."""
    vm=client()
    run(vm,'''
player();shows(0,"nobody wears anything")
wear(1,101,66,4,"HEAD");shows(75)
wear(16,102,71,4,"WEAPON");shows(155);wear(17,103,63,3,"WEAPON");shows(219)
-- Both hands leave for a two-handed weapon.
worn[17]=nil;wear(16,104,76,4,"2HWEAPON");shows(248)
wear(18,105,63,3,"THROWN");shows(268)
wear(4,106,60,4,"BODY");wear(19,107,60,4,"TABARD");shows(268,"shirt and tabard")
wear(1,nil);shows(193,"an empty place")
wear(16,108,80,5,"WEAPONMAINHAND");shows(138,"legendary")
-- Closed, then opened again: what changed in between is read.
player();assert(not score());worn[2]=109;told_of[109]={63,3,"NECK"};player();shows(174)
''')
    vm=client('HUNTER')
    run(vm,'''
-- Two rare weapons of 64 and a bow of 20, each rounded before its own factor: 64 x 0.3164 + 64 x 0.3164 + 20 x 5.3224 = 146.95.
-- 191 with the main hand alone reduced, 149 if the pieces were not rounded first.
player();wear(16,201,63,3,"WEAPON");shows(20);wear(17,202,63,3,"WEAPONOFFHAND");shows(40);wear(18,203,63,3,"RANGED");shows(146)
-- 173 x 0.3164 = 54.74, + 106.45.
worn[17]=nil;wear(16,204,76,4,"2HWEAPON");shows(161);wear(1,205,66,4,"HEAD");shows(236)
''')
    print('Outfit: each change at once, two-handed, empty place, legendary, a Hunter with two weapons and a bow OK')

HANDS={1:'WEAPONMAINHAND',2:'WEAPON',3:'WEAPONOFFHAND',4:'2HWEAPON'}
SLOTS={1:'HEAD',2:'NECK',3:'SHOULDER',5:'CHEST',6:'WAIST',7:'LEGS',8:'FEET',9:'WRIST',10:'HAND',11:'FINGER',12:'FINGER',13:'TRINKET',14:'TRINKET',15:'CLOAK',18:'RANGED'}
def outfits(show=False):
    """The outfits that the addon knows for level 60, with their levels and rarities: the total is the one of the fractions."""
    n=0
    for token in ('ROGUE','HUNTER'):
        vm=client(token);items=vm.globals().DeltaSimCatalog['items'];vm.execute('player()')
        for preset in vm.eval('DeltaSimPresets').values():
            total=Fraction();known={}
            for slot,id in preset.gear.items():
                i=items[id];place=HANDS[i.hand] if slot in (16,17) and i.hand else 'SHIELD' if slot==17 and i.wt=='Shield' else 'HOLDABLE' if slot==17 else SLOTS[slot]
                known[slot]=(id,i.ilvl,int(i.q),place)
                total+=exact(i.ilvl,int(i.q),place)*(Fraction({16:'0.3164',17:'0.3164',18:'5.3224'}.get(slot,'1')) if token=='HUNTER' else 1)
            vm.globals().outfit=vm.table_from({slot:vm.table_from(v) for slot,v in known.items()})
            run(vm,'for s in pairs(worn) do worn[s]=nil end;for s,v in pairs(outfit) do worn[s]=v[1];told_of[v[1]]={v[2],v[3],v[4]} end;mockEvent("PLAYER_EQUIPMENT_CHANGED",1,false);shows(%d,"%s")'%(floor(total),token))
            n+=1
            if show:print(token,preset.name,floor(total),known)
    print('Outfits of level 60:',n,'of them, the same total as in fractions OK')

def late():
    """A piece that the client has not told yet: no number at all, then the whole one as soon as it answers."""
    vm=client()
    run(vm,'''
worn[1]=301;worn[5]=302;told_of[301]={66,4,"HEAD"}
player();assert(plate() and not score(),"a part of the total")
mockEvent("GET_ITEM_INFO_RECEIVED",999,true);assert(not score())
-- Another item of the bags or of the auction house asks for nothing.
local before=asked;for id=1,200 do mockEvent("GET_ITEM_INFO_RECEIVED",id,true) end;assert(asked==before)
told_of[302]={63,3,"ROBE"};mockEvent("GET_ITEM_INFO_RECEIVED",302,true);shows(139)
-- The old number does not stay while a new piece is unknown.
worn[1]=303;mockEvent("PLAYER_EQUIPMENT_CHANGED",1,false);assert(not score(),"the number of the old outfit")
told_of[303]={76,4,"HEAD"};mockEvent("GET_ITEM_INFO_RECEIVED",303,true);shows(150)
-- A piece without its link is asked by its number.
local link=GetInventoryItemLink;GetInventoryItemLink=function(u,s) if s~=1 then return link(u,s) end end;mockEvent("PLAYER_EQUIPMENT_CHANGED",1,false);shows(150);GetInventoryItemLink=link
-- A rarity that the formula does not know: nothing rather than a guess.
wear(1,304,60,7,"HEAD");assert(not score());wear(1,nil);shows(64)
C_Item.GetItemInfo=nil;mockEvent("PLAYER_EQUIPMENT_CHANGED",1,true);assert(not score())
''')
    print('Late pieces: no partial number, the whole one when the client answers OK')

def setting():
    """The switch of the settings: off at once, off at the next login, on again."""
    vm=client()
    run(vm,'''
wear(1,101,66,4,"HEAD")
player();shows(75);dsim();S.essential.navigate(4);S.essential.settings=1;S.Draw();assert(not S.lastDrawError,S.lastDrawError)
function row() for _,r in ipairs(S.essentialModel().settings.rows) do if r.key=="gearscore" then return r end end end
assert(row().on and row().title=="GearScore" and row().text:find("bas à gauche",1,true))
row().run();assert(not score() and DeltaSimDB.gearScore==false and not row().on)
-- Off, nothing brings it back: another piece, the window again.
wear(1,102,76,4,"HEAD");assert(not score());S.frame:Hide();player();player();assert(CharacterFrame:IsShown() and not score())
row().run();shows(86);assert(DeltaSimDB.gearScore==true)
row().run()
saved=DeltaSimDB.gearScore
''')
    assert vm.eval('saved') is False
    vm=client(saved='{gearScore=false,tour=nil}')
    run(vm,'player();assert(CharacterFrame:IsShown() and not plate(),"made for who does not want it");DeltaSimDB.gearScore=true;K.show();shows(0)')
    print('Setting: off at once and at the next login, on again OK')

def beside():
    """Another addon that shows it: ours stays away, and the setting says why. Only when that addon is loaded."""
    for name,loaded in (('GearScore_Forever',True),('Gearscore_Foreverv1.6.5',True),('TacoTip',True),('TacoTip',False),('TitanGearScore',True),('Bagnon',True)):
        vm=client();g=vm.globals();g.theirName,g.theirs=name,loaded
        run(vm,'''
local list={"Auctionator",theirName,"DeltaSim"}
C_AddOns={GetNumAddOns=function() return #list end,GetAddOnInfo=function(i) return list[i],"title" end,IsAddOnLoaded=function(i) return i~=2 or theirs end}
player()
''')
        mine=not loaded or name in ('Bagnon','TitanGearScore')
        run(vm,('shows(0)' if mine else 'assert(not plate(),"two numbers")')+''';dsim();S.essential.navigate(4);S.essential.settings=1
for _,r in ipairs(S.essentialModel().settings.rows) do if r.key=="gearscore" then assert((r.text:find(theirName.." l’affiche déjà",1,true)==1)==%s,r.text) end end'''%('false' if mine else 'true'))
    print('Another addon that shows it: ours stays away, and says why OK')

def fighting():
    """In combat nothing is made. What is there already follows a change of weapon."""
    vm=client()
    run(vm,'''
worn[16]=102;told_of[102]={71,4,"WEAPON"}
mockCombat=true;player();assert(CharacterFrame:IsShown() and not plate(),"made in combat");player();mockCombat=false
player();shows(80);mockCombat=true;wear(16,104,76,4,"2HWEAPON");shows(173);player();player();shows(173);mockCombat=false
''')
    print('Combat: nothing made, a change of weapon followed OK')

def hidden():
    """What the client hides from addons is no number and no error."""
    for what in ('id','link','quality','level','place'):
        vm=client();vm.globals().what=what
        run(vm,'''
wear(1,101,66,4,"HEAD");player();shows(75)
-- Not even compared: a value of this kind stops the addon that touches it.
local veil=setmetatable({},{__eq=function() error("read") end,__lt=function() error("read") end,__index=function() error("read") end})
function issecretvalue(v) return rawequal(v,veil) end
local id,link,info=GetInventoryItemID,GetInventoryItemLink,C_Item.GetItemInfo
if what=="id" then GetInventoryItemID=function(u,s) if s==1 then return veil end return id(u,s) end
elseif what=="link" then GetInventoryItemLink=function(u,s) if s==1 then return veil end return link(u,s) end
else C_Item.GetItemInfo=function(x) local r={info(x)};r[({quality=3,level=4,place=9})[what]]=veil;return unpack(r,1,13) end end
K.show();assert(not score());local late=what=="id" and veil or 101
for _,f in ipairs(mockState[PaperDollItemsFrame].children) do if f.events and f.events.GET_ITEM_INFO_RECEIVED then f.scripts.OnEvent(f,"GET_ITEM_INFO_RECEIVED",late,true) end end
assert(not score());GetInventoryItemID,GetInventoryItemLink,C_Item.GetItemInfo=id,link,info;K.show();shows(75)
''')
    print('Hidden values: no number, no error, and it comes back OK')

def place():
    """On no slot, no button and no text of the game, whatever the class and the weapons, and gone with its page."""
    for token,level in (('ROGUE',60),('HUNTER',60),('WARRIOR',7),('PALADIN',7),('MAGE',7),('WARLOCK',7),('PRIEST',7),('SHAMAN',7),('DRUID',7)):
        vm=client(token,level=level)
        run(vm,'''
player();shows(0)
local names="Head Neck Shoulder Shirt Chest Waist Legs Feet Wrist Hands Finger0 Finger1 Trinket0 Trinket1 Back MainHand SecondaryHand Ranged Tabard"
-- Four digits, the widest that level 60 can ask for. The frame of a slot goes past it by a few units.
for i,v in ipairs({{1,"HEAD"},{5,"ROBE"},{7,"LEGS"},{16,"2HWEAPON"},{3,"SHOULDER"},{10,"HAND"},{6,"WAIST"},{8,"FEET"},{2,"NECK"},{15,"CLOAK"},{9,"WRIST"}}) do wear(v[1],400+i,110,4,v[2]) end
assert(score()>=1000,score())
local b=plate();local l,r,d,t=mockRect(b);local pl,pr,pd,pt=mockRect(CharacterFrame.LeftPaneHost)
assert(l>=pl+14 and d>=pd+14,"on the edge of the window")
local function clear(what,gap)
 local x,y,z,w=mockRect(what)
 return r+gap<=x or l-gap>=y or t+gap<=z or d-gap>=w
end
for name in names:gmatch("%S+") do assert(clear(_G["Character"..name.."Slot"],6),name) end
assert(clear(CharacterFrame.RightPaneToggleButton,0) and clear(CharacterFrame.RightPaneHost,0) and clear(PaperDollLevelInfo,0) and clear(PaperDollModelControls,0))
assert(S.native.width(b.word.text,11)<=b:GetWidth()-6 and b:GetFrameLevel()>PaperDollItemsFrame:GetFrameLevel())
-- It is read, never clicked: the click goes to the character of the game.
local x,y=middle(b);assert(point(x,y)==b);local said=told();local _,lines=said:gsub("[^\\n]+","");assert(lines==3 and said:find("ne sait pas ce qui sert à ta classe",1,true) and said:find("DeltaSim n’en tient jamais compte",1,true),said)
assert(tap(x,y,"LeftButton")~=b and tap(x,y,"RightButton")~=b and not (S.frame and S.frame:IsShown()));point(5,5)
-- The pet takes the page, then another page of the window, then the character again.
pets(true);assert(not score());pets(false);assert(score());player("ReputationFrame");assert(not score());player("PaperDollFrame");assert(score())
''')
    # Opened on another page first: it is there when the equipment comes.
    vm=client();run(vm,'player("ReputationFrame");assert(not score());player("PaperDollFrame");shows(0)')
    # A client without this page keeps the rest of the addon.
    vm=client();run(vm,'PaperDollItemsFrame=nil;player();assert(badge() and not S.dockError and not K.lastError);dsim();assert(S.dock.active())')
    print('Place: clear of the nineteen slots, for the nine classes, at level 7 and 60 OK')

def quiet():
    """Nothing is asked with the window closed nor from one image to the next, and no answer of the addon reads it."""
    vm=client()
    run(vm,'''
wear(1,101,66,4,"HEAD");assert(asked==0 and not plate(),"before the window ever opened")
player();shows(75);local before=asked;for i=1,300 do advance(.02) end;assert(asked==before,"asked at each image")
player();for i=1,20 do wear(1,101+i%2,66,4,"HEAD") end;for id=1,50 do mockEvent("GET_ITEM_INFO_RECEIVED",id,true) end
assert(asked==before,"asked with the window closed")
-- What a new number leaves in memory, and an opening that changes nothing.
player();K.show();collectgarbage();collectgarbage();collectgarbage("stop");local at=collectgarbage("count")
for i=1,100 do K.show() end;local cost=collectgarbage("count")-at;collectgarbage("restart");assert(cost<120,"a hundred readings leave "..cost.." KB")
perReading=cost/100
local version=S.version;DeltaSimDB.gearScore=false;K.show();DeltaSimDB.gearScore=nil;K.show();assert(S.version==version)
''')
    files=[f for f in ui.read('DeltaSim/DeltaSim.toc').splitlines() if f.endswith('.lua') and re.search('gearscore',ui.read('DeltaSim/'+f),re.I)]
    assert sorted(files)==['Checkup.lua','Dock.lua','Essential.lua','GearScore.lua','Texts.lua','TextsEN.lua'],files
    print('Quiet: nothing with the window closed, nothing at each image, %.2f KB for a reading, the client of the test included, read by no answer OK'%vm.eval('perReading'))

def fishing():
    """With a fishing pole in hand, the last weapon counts in its place, and the rest of the addon goes on with it (29 December 2026)."""
    vm=client()
    run(vm,'''
-- What the client says of a pole: a weapon, of the kind 20.
local poles={[6256]=true}
C_Item.GetItemInfoInstant=function(id) if type(id)=="string" then id=tonumber(id:match("item:(%d+)")) end;return id,"Arme","","INVTYPE_2HWEAPON",1,2,poles[id] and 20 or 7 end
told_of[6256]={1,1,"2HWEAPON"}
local M=DeltaSimProfiles;dsim();S.frame:Hide()
assert(M.pole(6256) and not M.pole(17075) and not M.pole(nil))
wear(1,101,66,4,"HEAD")
-- A pole and no weapon ever seen: the head alone, and the pages say what to do.
S.state.hands=nil;worn[16]=6256;worn[17]=nil;S.read();if not CharacterFrame:IsShown() then player() end;K.show();shows(75);assert(not plate().tip:find("canne",1,true))
S.state.hands=nil;S.live.fishing=true;assert(M.unarmed()==S.text("error.fishing"));S.live.fishing=nil
-- Two blades, then the pole: the same number and the same outfit.
worn[16]=17075;worn[17]=18832;told_of[17075]={70,4,"WEAPONMAINHAND"};told_of[18832]={66,4,"WEAPON"}
S.read();mockEvent("PLAYER_EQUIPMENT_CHANGED",16,false);local n=score();assert(n==75+79+75,n)
local level=plate().level.text;assert(level=="iLvl 67,3",level)
assert(S.live.gear[16]==17075 and S.live.gear[17]==18832 and not S.live.fishing)
local inputs=S.auto.inputs()
worn[16]=6256;worn[17]=nil;S.read();mockEvent("PLAYER_EQUIPMENT_CHANGED",16,false)
shows(n,"with the pole");assert(plate().tip:find("canne à pêche",1,true) and plate().level.text==level,plate().tip.." "..plate().level.text)
assert(S.live.fishing and S.live.gear[16]==17075 and S.live.gear[17]==18832,"another outfit")
local now=S.auto.inputs();for k,v in pairs(inputs) do assert(S.same(v,now[k]),"another "..k) end;for k in pairs(now) do assert(inputs[k]~=nil,"one more "..k) end
local why=M.build(S.loot.baseline(),DeltaSimDB).error;assert(why~=S.text("error.mainHand") and why~=S.text("error.fishing"),why)
-- The weapon comes back, then another one: the memory follows.
worn[16]=17075;worn[17]=18832;S.read();assert(not S.live.fishing,"still fishing");mockEvent("PLAYER_EQUIPMENT_CHANGED",16,false);assert(not plate().tip:find("canne",1,true))
worn[16]=18832;worn[17]=nil;S.read();worn[16]=6256;S.read();assert(S.live.gear[16]==18832 and not S.live.gear[17],tostring(S.live.gear[16]).." "..tostring(S.live.gear[17]))
-- The colours: grey, white, green, blue, purple, orange, 200 points each. 762 is blue in the game.
for n,want in pairs({[0]="0.55 0.55 0.55",[200]="0.55 0.55 0.55",[201]="1.00 1.00 1.00",[401]="0.12 1.00 0.00",[601]="0.20 0.55 1.00",[762]="0.20 0.55 1.00",[800]="0.20 0.55 1.00",[801]="0.69 0.28 0.97",[1001]="0.94 0.47 0.00",[5000]="0.94 0.47 0.00"}) do
 local got=("%.2f %.2f %.2f"):format(K.color(n));assert(got==want,n.." "..got)
end
''')
    print('Fishing: the last weapons count in the place of the pole, the outfit and the answers stay, the colours OK')

PARTS=('formula','seen','worn','outfits','late','setting','beside','fighting','hidden','place','quiet','fishing')
if __name__=='__main__':
    import parallel
    names=[a for a in sys.argv[1:] if a in PARTS] or PARTS
    parallel.run('gearscore',[(name,()) for name in names])
    print('GearScore OK')
