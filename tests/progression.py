"""Below level 60: item facts on the tooltip and in the window, leveling gear, suggestions,
restrictions, level changes and the step to 60.

Each session is a new Lua machine. Add --zip <archive> to test a release. Required levels come from
DeltaSim/Gear.lua, written from the pinned WoWSims database. The mock client answers only for the
two quest rewards that the database gives no level, and answers 1 for everything else: a level
known to the database must win."""
import sys
import display,ui

SETUP='''
-- Outlaw Sabre and Dreamer's Chestguard are quest rewards without a level in the database.
client={[16886]=27,[270043]=27}
need=setmetatable({},{__index=function(_,id) return DeltaSimLevels[id] or client[id] end})
C_Item={GetItemInfo=function(link)
 local id=tonumber(tostring(link):match("item:(%d+)")) or tonumber(link)
 if id==118 then return "Minor Healing Potion",link,1,5,1,"","",5,"" end
 if id==99999 then return "Unlisted Boots",link,1,2,1,"","",1,"INVTYPE_FEET" end
 if not DeltaSimCatalog.items[id] then return nil end
 return "x",link,2,10,client[id] or (DeltaSimLevels[id] and 1) or 0,"","",1,"INVTYPE_HAND"
end}
worn={}
enchant={}
canDual=true
function CanDualWield()return canDual end
function UnitFactionGroup()return mockFaction or "Alliance" end
function GetInventoryItemID(unit,s) return worn[s] end
function GetInventoryItemLink(unit,s) if worn[s] then return mockItem(worn[s],enchant[s]) end end
function login()
 mockEvent("ADDON_LOADED","DeltaSim")
 mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
end
function tooltip(link)
 GameTooltip:hover(link);mockDrain(60000)
 local body=GameTooltip:body()
 GameTooltip:Hide()
 -- As written, then its words alone.
 return body=="" and "" or body.."\\n"..mockSaid(body)
end
function verdictOf(id)
 for _,item in ipairs(DeltaSim.loot.bags) do if item.id==id then return DeltaSim.verdict.current(item),item end end
 error("not in bags "..id)
end
'''

def session(level,saved=None,first=True):
    vm=display.session(first=first,level=level,saved=saved)
    vm.execute(SETUP,name="progression setup")
    return vm

def level_one():
    vm=session(1)
    vm.execute('''
-- A new Rogue in its starting gear: no talent, no buff, one dagger, no Dual Wield.
canDual=false
worn={[16]=2092,[7]=48,[8]=47}
mockBags[0]={mockItem(14151),mockItem(4768),mockItem(2041),mockItem(118),mockItem(2092),mockItem(99999),mockItem(9776,0,-12720),mockItem(5939)}
login()
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local F,V=S.facts,S.verdict
assert(S.live.level==1 and S.sheet.level==1 and F.available())
assert(need[14151]==13 and need[1935]==19 and need[776]==26 and need[720]==23 and need[17068]==60 and need[2041]==nil)
assert(not next(S.live.talents) and M.points(S.sheet.talents)==0)
-- Nothing of a level-60 raid is granted: no buff, consumable, stone or poison on the sheet.
for _,k in ipairs({"buffs","consumes","stones","poisons"}) do assert(not next(S.sheet[k]),k) end
assert(not S.sheet.autoRaid and S.profile().error=="Niveau 60 requis.")
-- The very first scan already knows the leveling items, before the character was ever read.
assert(#S.loot.bags==6 and S.auto.done==S.auto.total and engineCalls==0,#S.loot.bags)
-- The tunic has no level requirement: its numbers are the raw item numbers, against an empty slot.
local tunic=verdictOf(2041)
assert(tunic.method=="facts" and tunic.status=="partial" and tunic.partial and tunic.direction=="gain" and tunic.unit==nil)
assert(tunic.delta==nil and tunic.margin==nil and tunic.samples==nil and tunic.percent==nil)
local seenKeys={}
for _,f in ipairs(tunic.rows[1].facts) do seenKeys[f.key]=f end
assert(seenKeys.agi.delta==11 and seenKeys.sta.delta==5 and seenKeys.armorValue.delta==DeltaSimArmor[2041] and seenKeys.armorValue.neutral)
local body=tooltip(mockItem(2041))
assert(body:find("Mieux qu’un emplacement vide",1,true) and body:find("+11 Agilité",1,true) and body:find("native.tga:10:",1,true),body)
assert(not body:find("DPS",1,true) and not body:find("±",1,true) and not body:find("combats",1,true),body)
-- The worn starting dagger is read, so the level-13 dagger gets real numbers and its restriction.
local blade=verdictOf(14151)
local old,new=db.items[2092],db.items[14151]
assert(old.leveling and blade.status=="unusable" and blade.cause=="level_item" and blade.required==13 and blade.level==1)
assert(blade.rows[1].slot==16 and blade.rows[1].reasons[1]=="Niveau 13 requis   ·   tu es niveau 1.")
assert(math.abs(blade.rows[1].facts[1].delta-((new.low+new.high)/2/new.speed-(old.low+old.high)/2/old.speed))<1e-9)
-- Without Dual Wield the off hand is refused and says why.
assert(blade.rows[2].status=="unusable" and blade.rows[2].cause=="dual" and not blade.rows[2].facts)
assert(tooltip(mockItem(14151)):find("ne manie pas encore deux armes",1,true))
-- A random green reads its suffix. White gloves that only bring armor say exactly that.
local boots=verdictOf(9776)
assert(boots.required==15 and boots.rows[1].facts and #boots.rows[1].facts>1)
local sewing=verdictOf(5939).rows[1]
assert(#sewing.facts==1 and sewing.facts[1].key=="armorValue" and sewing.direction=="gain" and V.label(sewing)=="Plus d’armure",V.label(sewing))
-- An equippable item that no source knows is named as unread. A potion gets no line.
body=tooltip(mockItem(99999))
assert(body:find("Objet absent du catalogue",1,true) and not body:find("DPS",1,true),body)
GameTooltip:hover(mockItem(99999));mockItemTooltip(GameTooltip,GameTooltip.data)
assert(GameTooltip:NumLines()==3);GameTooltip:Hide()
assert(tooltip(mockItem(118))=="" and engineCalls==0)
''')
    print("Level 1: starting gear, random green, armor-only white, Dual Wield, no level-60 bonus, facts only OK")

LEVELS='''
local S,M=DeltaSim,DeltaSimProfiles
local F,V,L=S.facts,S.verdict,S.loot
local level=S.live.level
assert(F.available() and S.auto.done==S.auto.total and #L.bags==#mockBags[0] and (level>=50 or engineCalls==0))
local usable,later=0,0
for _,item in ipairs(L.bags) do
 local v=V.current(item)
 local body=tooltip(item.link)
 assert(v.method=="facts" and v.level==level and v.required==(need[item.id] or 0),item.name)
 assert(v.unit==nil and v.delta==nil and v.margin==nil and v.samples==nil and (v.ahead or not body:find("DPS",1,true)))
 -- The plan still refuses the simulation, with its reason.
 assert(item.result.error=="Niveau 60 requis." and item.result.code=="level" and item.result.best==nil)
 for _,row in ipairs(v.rows) do
  -- The first line says it about the piece worn. No number sums it up: a bar does, for the best place.
  if row.facts then assert(body:find((V.phrase(row,v.required,true)),1,true),body) end
  assert((body:find("native.tga:10:",1,true)~=nil)==(v.rows[v.best or 1].tilt~=nil),body)
  if row.facts then
   local locked=(need[item.id] or 0)>level
   assert(row.status==(locked and "unusable" or "partial") and row.partial==not locked,item.name.." "..row.status)
   if locked then
    later=later+1
    assert(row.cause=="level_item" and row.reasons[1]:find("Niveau "..need[item.id].." requis",1,true))
    assert(body:find("Plus tard, au niveau "..need[item.id],1,true) and V.answer(row)=="none",body)
   else
    usable=usable+1
    assert(row.warnings[1]:find("sans simuler",1,true),body)
    assert((body:find("Mieux",1,true)~=nil)==(function() for _,q in ipairs(v.rows) do if q.direction=="gain" then return true end end return false end)(),body)
   end
   -- Same reading in the bags, on the tooltip and after a click in the list.
   -- Without any difference the first line alone says it.
   function IsShiftKeyDown() return true end;local whole=tooltip(item.link);IsShiftKeyDown=nil
   for _,fact in ipairs(row.facts) do
    -- The game writes the type and the speed of a weapon, and what counts for nobody of his role stays in the window. A full skill is no news.
    assert(fact.neutral and (fact.delta or fact.key=="weaponSpeed") or fact.key=="weaponType" and row.open~="type" or fact.key=="skill" and fact.rank>=fact.max or mockTold(whole,F.text(fact,true)) or mockTold(whole,F.cell(fact).text),F.text(fact).." missing in "..whole)
    assert(fact.neutral or not fact.delta or mockTold(body,F.cell(fact).text),F.cell(fact).text.." missing in "..body)
   end
  end
 end
 -- The fight that waits for level 60 sharpens once the piece is chosen: its answer stays, its number may move.
 local function said(v) local z={};for k,x in pairs(v) do z[k]=x end;if z.ahead then z.ahead=z.ahead.face end;return serialize(z) end
 local before=said(v)
 L.select(item);mockDrain(60000)
 assert(not S.busy and said(V.current(item))==before,item.name)
end
-- From level 50 on the pieces also fight as if at level 60, on a line of their own (tests/leveling.py).
assert(level>=50 or engineCalls==0)
return usable,later
'''

def levels():
    plan={
        10:("{[16]=2092}","{mockItem(2041),mockItem(4768),mockItem(14151)}"),
        20:("{[16]=14151,[17]=14151,[5]=2041,[10]=4768,[11]=1156}","{mockItem(1935),mockItem(1121),mockItem(252447),mockItem(1978),mockItem(6332),mockItem(1156)}"),
        27:("{[16]=1935,[17]=14151,[5]=2041,[8]=1121,[10]=1978,[1]=252447}","{mockItem(776),mockItem(16886),mockItem(720),mockItem(270043),mockItem(4768)}"),
        40:("{[16]=16886,[17]=776,[5]=270043,[8]=1121,[10]=720}","{mockItem(776),mockItem(1935),mockItem(1978),mockItem(2041)}"),
        59:("{[16]=16886,[17]=776,[5]=270043,[8]=1121,[10]=720}","{mockItem(17068),mockItem(8250),mockItem(1978)}"),
    }
    for level,(gear,bags) in plan.items():
        vm=session(level)
        vm.execute("worn=%s;mockBags[0]=%s;login()"%(gear,bags))
        usable,later=vm.execute(LEVELS)
        display.checked_layout(vm,"level %d"%level)
        print("Level %d: %d usable comparisons, %d for later, tooltip, bags and click agree, no fight"%(level,usable,later))

def details():
    vm=session(27)
    vm.execute('''
worn={[16]=776,[17]=14151,[5]=2041,[8]=1121,[10]=1978,[11]=1156,[12]=6332}
enchant={[10]=1887,[16]=241}
mockBags[0]={mockItem(1935),mockItem(776),mockItem(16886),mockItem(720),mockItem(4768),mockItem(1156),mockItem(15603,0,-12718)}
login()
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local F,V,L=S.facts,S.verdict,S.loot
assert(M.enchant(S.live,10) and M.enchant(S.live,16),"fixture enchants")
-- The worn enchant goes on the candidate, so it never shows up as a difference.
local gloves=verdictOf(720)
local row=gloves.rows[1]
assert(row.enchantId==1887 and row.status=="partial" and row.open==nil and row.direction=="loss" and row.weighed and V.label(row)=="Plus de pertes que de gains" and V.answer(row)=="down")
local expected={str=8-5,agi=-6,sta=7-6,armorValue=DeltaSimArmor[720]-DeltaSimArmor[1978]}
for _,fact in ipairs(row.facts) do assert(expected[fact.key]==fact.delta,fact.key);expected[fact.key]=nil end
assert(not next(expected))
-- An enchant that no source knows, or that cannot move to the piece, is left out of both sides.
local known=S.live.ench[10]
S.live.ench[10]=987654
local odd=L.parse(mockItem(720));L.calculate(odd,60)
local plain=V.current(odd).rows[1]
assert(plain.facts and plain.plain and plain.enchantId==nil and plain.warnings[1]=="Enchantement porté non compté des deux côtés.")
for _,f in ipairs(plain.facts) do assert(({str=3,agi=-6,sta=1,armorValue=DeltaSimArmor[720]-DeltaSimArmor[1978]})[f.key]==f.delta,f.key) end
S.live.ench[10]=known
-- Caster numbers are listed but do not make an item better or worse for the Rogue.
local adept=verdictOf(4768).rows[1]
local int
for _,fact in ipairs(adept.facts) do if fact.key=="int" then int=fact end end
assert(int and int.neutral and adept.direction=="loss" and V.label(adept)=="Statistiques utiles inférieures")
-- Weapons: damage per second with the worn enchant, speed as information, type as a stop.
local sabre=verdictOf(16886)
assert(#sabre.rows==2 and sabre.rows[1].open=="type" and V.label(sabre.rows[1])=="Type d’arme différent")
local dps,speed,kind
for _,fact in ipairs(sabre.rows[1].facts) do
 if fact.key=="dps" then dps=fact elseif fact.key=="weaponSpeed" then speed=fact elseif fact.key=="weaponType" then kind=fact end
end
local flat=M.enchant(S.live,16).flat or 0
local old,new=db.items[776],db.items[16886]
assert(math.abs(dps.delta-(((new.low+new.high)/2+flat)/new.speed-((old.low+old.high)/2+flat)/old.speed))<1e-9)
assert(speed.neutral and speed.from==1.3 and speed.to==2.7 and kind.from=="Dagger" and kind.to=="Sword" and kind.blocks)
local blade=verdictOf(1935)
assert(blade.rows[1].direction==nil and blade.rows[2].facts and blade.rows[1].enchantId==241 and blade.rows[2].enchantId==nil)
-- A unique item already worn: refused in the other hand, compared with itself in its own.
local vendetta=verdictOf(776)
assert(vendetta.rows[1].direction=="equal" and V.label(vendetta.rows[1])=="Statistiques identiques" and #vendetta.rows[1].facts==0)
assert(vendetta.best==1 and vendetta.rows[2].status=="unusable" and vendetta.rows[2].cause=="equip" and vendetta.rows[2].reasons[1]=="Objet unique déjà équipé.")
local ring=verdictOf(1156)
assert(ring.rows[1].direction=="equal" and ring.rows[2].status=="unusable")
-- A random suffix scales with the item. Without it the item is not read.
local gauntlets,item=verdictOf(15603)
assert(item.suffix and gauntlets.rows[1].facts and #gauntlets.rows[1].facts>0)
local plain=L.parse(mockItem(15603))
L.calculate(plain,60)
assert(V.current(plain).status=="missing" and V.current(plain).cause=="suffix" and not plain.result.facts)
-- Totals are pure and count each worn piece once.
local base=L.baseline()
local a,b=F.total(base),F.total(base)
assert(S.same(a,b) and a.weapons[16].type=="Dagger" and a.weapons[17] and not a.weapons[18])
local sum=0
for _,slot in ipairs(M.slots) do local i=db.items[base.gear[slot]];sum=sum+(i and i.stats.agi or 0) end
local e=M.enchant(base,10)
assert(a.stats.agi==sum+(e.stats and e.stats.agi or 0),a.stats.agi.." "..sum)
assert(#F.diff(a,b)==0 and F.direction({})=="equal")
-- Armor decides only when nothing else differs. Caster numbers alone are no gain and no tie.
local function read(...) return table.concat({tostring((F.direction({...}))),tostring((select(2,F.direction({...}))))}," ") end
local up,down,arm,int={key="agi",delta=2},{key="sta",delta=-1},{key="armorValue",delta=-9,neutral=true},{key="int",delta=3,neutral=true}
assert(read(up,arm)=="gain nil" and read(down)=="loss nil" and read(up,down)=="nil mixed")
assert(read(arm)=="loss guard" and read(int)=="nil aside" and read(int,arm)=="loss guard")
assert(engineCalls==0)
''')
    print("Details: worn enchant kept, caster stats neutral, weapon speed and type, unique items, suffix, totals OK")

def level_up():
    vm=session(26)
    vm.execute('''
worn={[16]=1935,[17]=14151,[5]=2041}
mockBags[0]={mockItem(16886),mockItem(776),mockItem(720)}
login()
local S=DeltaSim
local V,L=S.verdict,S.loot
assert(S.live.level==26)
local sabre=verdictOf(16886)
assert(sabre.status=="unusable" and sabre.required==27 and tooltip(mockItem(16886)):find("Plus tard, au niveau 27",1,true))
assert(verdictOf(776).status=="partial")
local done=S.auto.done
-- The event carries the new level. The unit still answers 26 for a moment.
mockEvent("PLAYER_LEVEL_UP",27)
assert(S.live.level==27 and S.sheet.level==27 and S.auto.done==0,S.auto.done)
mockDrain(60000)
assert(S.auto.done==done and engineCalls==0)
sabre=verdictOf(16886)
assert(sabre.status=="partial" and sabre.level==27 and sabre.rows[1].facts)
local body=tooltip(mockItem(16886))
assert(not body:find("Plus tard",1,true) and body:find("Type d’arme différent, à vérifier",1,true),body)
-- A level gained in combat is read when the fight ends.
mockLevel=27
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED")
mockEvent("PLAYER_LEVEL_UP",28)
assert(S.live.level==27)
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");mockDrain(60000)
assert(S.live.level==28 and S.sheet.level==28 and verdictOf(16886).level==28)
''')
    saved=display.logout(vm)
    again=session(28,saved=saved,first=False)
    again.execute('''
worn={[16]=1935,[17]=14151,[5]=2041}
mockBags[0]={mockItem(16886),mockItem(776),mockItem(720)}
login()
local S=DeltaSim
assert(S.live.level==28 and S.sheet.level==28 and not next(S.sheet.buffs) and verdictOf(776).method=="facts" and engineCalls==0)
''')
    print("Level up: event before the unit, in combat, caches reset without a fight, reload OK")

def to_sixty():
    vm=session(59)
    vm.execute('''
mockBags[0]={mockItem(17068),mockItem(8250),mockItem(18821)}
mockEvent("ADDON_LOADED","DeltaSim")
DeltaSimDB.talentString=DeltaSimPresets[3].code;DeltaSimDB.duration=45;DeltaSimDB.durationVariation=0
function GetInventoryItemID(unit,s) return DeltaSimPresets[3].gear[s] end
function GetInventoryItemLink(unit,s)
 local p=DeltaSimPresets[3]
 if p.gear[s] then return mockItem(p.gear[s],p.ench[s]) end
end
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
local S=DeltaSim
local V,L=S.verdict,S.loot
assert(S.live.level==59 and S.facts.available())
assert(verdictOf(8250).method=="facts" and not next(S.sheet.buffs) and S.profile().error=="Niveau 60 requis.")
SlashCmdList.DELTASIM("");mockDrain(60000)
local v=S.essentialModel()
-- The three pieces of the bags, then the poisons and the stone that his bare weapons wait for.
local bag,free=0,0
for _,e in ipairs(v.items) do if e.free then free=free+1;assert(e.key=="tip/own" or e.key=="tip/coat",e.key) else bag=bag+1 end end
assert(v.page==1 and v.value==nil and not v.contexts and v.action.run and bag==3 and free==2)
assert(seen(S.texts["bar.facts"]) and not seen("—") and not S.lastDrawError)
for _,e in ipairs(v.items) do
 for _,row in ipairs(e.rows) do assert(row.method=="facts" and row.unit==nil and (row.status=="partial" or row.status=="unusable")) end
end
assert(not seen("Calcul partiel") and not seen("Gain probable"))
-- Level 60: the simulation takes over, with the fights it needs and without adding raid buffs behind the player.
mockLevel=60
mockEvent("PLAYER_LEVEL_UP",60);mockDrain(200000)
assert(S.live.level==60 and S.sheet.level==60 and not S.facts.available() and S.profile().error==nil)
assert(not next(S.sheet.buffs) and engineCalls>0)
local now=verdictOf(8250)
assert(now.method=="simulation" and now.unit=="DPS" and now.delta and now.margin and now.samples>=24,now.status)
for _,item in ipairs(L.bags) do assert(item.result.facts==nil and item.result.best) end
local body=tooltip(mockItem(8250))
assert(body:find("DPS",1,true) and not body:find("Statistiques",1,true),body)
S.essential.navigate(1);S.simulate(false,true);mockDrain(200000)
v=S.essentialModel()
assert(v.value==S.results.dps and #v.contexts>=3 and v.contexts[1].tip:find("sans amélioration de groupe",1,true))
''')
    display.checked_layout(vm,"59 to 60")
    print("59 to 60: facts until the level, then the simulation, no raid preparation added OK")

def old_file():
    vm=session(27)
    vm.execute('''
worn={[16]=1935,[5]=2041}
mockBags[0]={mockItem(776),mockItem(720)}
-- A file from 0.18.2 opened the nine tabs, which refused everything below 60. This character gets
-- the window that answers, and is told once.
DeltaSimDB={duration=95,characters={["Mock-9"]={wishes={[17068]=true}}}}
login()
local S=DeltaSim
local T=S.texts
assert(DeltaSimDB.duration==95 and DeltaSimDB.characters["Mock-9"].wishes[17068] and S.facts.available())
SlashCmdList.DELTASIM("");mockDrain(60000);assert(S.essentialModel().page==1 and notices()==1)
local short=tooltip(mockItem(720))
assert(short:find("Mieux qu’un emplacement vide",1,true),short)
-- The details, to the letter: one slot, two slots, later, unread.
DeltaSimDB.detailed=true
local function details(id,...)
 local body=tooltip(mockItem(id))
 for _,text in ipairs({...}) do assert(mockTold(body,text),text.." not in "..body) end
 assert(not body:find("DPS",1,true) or body:find("niveau 60",1,true),body)
 return body
end
assert(details(720,"Mieux qu’un emplacement vide","+8 Force","+7 Endurance",T["tip.facts"])~=short)
details(8250,"Plus tard, au niveau 47","+4 Agilité")
details(776,"+3,7 dégâts/s de l’arme","+3 Agilité","-3 Force",
 "Main gauche","Mieux qu’un emplacement vide","+19,2 dégâts/s","+7 Agilité",T["tip.facts"])
details(99999,T["fact.unknown"])
-- The workshop answers with the same differences, and never with a number that sums them up.
SlashCmdList.DELTASIM("expert");mockDrain(60000)
local W=S.workshop
assert(W.open() and W.room=="pieces" and engineCalls==0)
for _,room in ipairs({"prep","target","talents","sets"}) do W.enter(room);S.Draw();assert(not S.lastDrawError and engineCalls==0 and (W.room==room)==W.useful(room),room) end
S.read();assert(S.essentialModel() and notices()==1)
''')
    vm=display.session()
    vm.execute(SETUP)
    vm.execute('''
before=0
for _ in pairs(DeltaSimCatalog.items) do before=before+1 end
'''+display.ROGUE_LOGIN+'''
local S=DeltaSim
assert(not S.facts.available() and S.loot.bags[1].result.facts==nil and DeltaSimLeveling==nil)
local after=0
for _ in pairs(DeltaSimCatalog.items) do after=after+1 end
assert(before==after,"the level-60 catalog changed")
assert(tooltip(mockItem(2092))=="" and tooltip(mockItem(99999))=="")
''')
    print("Old saved file on a leveling character, details to the letter and an untouched level-60 catalog OK")

GEAR={
    ("ROGUE",1):("{[16]=2092,[7]=48,[8]=47}","{mockItem(2041),mockItem(9776,0,-12720),mockItem(5939)}"),
    ("ROGUE",12):("{[16]=2092,[5]=2379}","{mockItem(14151),mockItem(4768),mockItem(1121)}"),
    ("ROGUE",27):("{[16]=1935,[17]=14151,[5]=2041,[8]=1121,[10]=4768,[11]=1156}","{mockItem(776),mockItem(16886),mockItem(720),mockItem(1978),mockItem(270043),mockItem(8250),mockItem(1156)}"),
    ("ROGUE",45):("{[16]=16886,[17]=776,[5]=270043,[8]=1121,[10]=720}","{mockItem(17068),mockItem(8250),mockItem(1978)}"),
    ("HUNTER",27):("{[16]=279887,[18]=2505,[5]=252434,[10]=10401}","{mockItem(20437),mockItem(13136),mockItem(279881),mockItem(279829),mockItem(279910)}"),
    ("PALADIN",27):("{[16]=281586,[17]=279831,[5]=279881}","{mockItem(279825),mockItem(279885),mockItem(279829),mockItem(279831)}"),
}

def window(token,level):
    """What the player reads in the pages, not only the data behind them."""
    vm=display.session(token,first=True,level=level)
    vm.execute(SETUP)
    vm.execute("canDual=mockLevel>=10;worn=%s;mockBags[0]=%s;login();SlashCmdList.DELTASIM('');mockDrain(60000)"%GEAR[token,level])
    g=vm.globals()
    ui.l,ui.g,ui.s=vm,g,g.DeltaSim
    vm.execute('''
S,V,F,G,E=DeltaSim,DeltaSim.verdict,DeltaSim.facts,DeltaSim.goals,DeltaSim.essential
function model() S.Draw();assert(not S.lastDrawError,S.lastDrawError);return assert(S.essentialModel()) end
function screen()
 local t={}
 for _,c in ipairs(S.layout()) do if c.k=="label" then t[#t+1]=c.text end end
 return "\\n"..table.concat(t,"\\n").."\\n"
end
function shows(text) return screen():find("\\n"..text.."\\n",1,true)~=nil end
function honest()
 local all=screen()
 for _,word in ipairs({"\\n—\\n","Calcul partiel","Gain probable","Niveau 60 requis.","±"," EP\\n","combats"}) do assert(not all:find(word,1,true),word.." in "..all) end
 assert(not all:find("%d DPS"),all)
end
-- The list: what the bags hold, recomputed from the verdicts.
local v=model()
local up=0
for _,item in ipairs(S.loot.bags) do local r=V.current(item);if r.cause~="level_item" and r.direction=="gain" then up=up+1 end end
honest()
-- A class that has roles holds them there: the sentence keeps the other half.
if S.roles.now then assert(v.page==1 and v.value==nil and v.roles and #v.contexts==#S.roles.list and screen():find("DeltaSim compare les statistiques. En vert et en rouge",1,true))
else assert(v.page==1 and v.value==nil and not v.contexts and shows("DeltaSim compare les statistiques de tes pièces.")) end
local places=0;for _ in pairs(v.hold.better) do places=places+1 end
if up>0 then assert(places>0 and places<=up and v.sub:find(places>1 and "^Tu as mieux pour "..places.." emplacements" or "^Tu as mieux pour un emplacement") and v.selected.verdict.direction=="gain",v.sub) else assert(not v.sub:find("^Tu as mieux"),v.sub) end
assert(#v.items>0)
-- An amber sign on a slot of the character says which kind: never the dots of an answer that is not there.
local amber={same=true,check=true,mixed=true}
for _,slot in ipairs(DeltaSimProfiles.slots) do
 local m,open=v.marks[slot].mark,v.hold.open[slot]
 assert(m==(v.hold.better[slot] and "up" or open) and (not open or amber[open]),slot.." "..tostring(m))
end
-- Every item shows the reading of its tooltip, or the level it asks for.
for _,e in ipairs(v.items) do if e.free then
 -- What a bare weapon waits for: its name, what it brings and why, and no number of a fight.
 e.open();mockDrain(60000);local now=model();honest()
 assert(now.selected.key==e.key and (e.key=="tip/coat" or e.key=="tip/own") and shows(e.name) and e.caption~="" and e.note~="",e.key)
else
 local r=e.focus
 local expected=r.cause=="level_item" and "Niveau "..e.verdict.required.." requis" or V.label(r)
 assert(r.view.label==expected,e.name.." "..r.view.label)
 e.open();mockDrain(60000)
 local now=model();honest()
 assert(shows(expected) or shows((select(2,V.answer(r)))),e.name.." "..expected)
 assert(now.selected.id==e.id)
 -- What counts is on the short tooltip, everything with Shift.
 local short=tooltip(e.link)
 function IsShiftKeyDown() return true end;local body=tooltip(e.link);IsShiftKeyDown=nil
 for _,row in ipairs(now.selected.rows) do
  for j,cell in ipairs(row.view.cells) do
   assert(cell.tone=="neutral" or mockTold(body,(cell.tip:gsub("%s+%(%d[%d,]* à %d[%d,]*%)$",""))) or mockTold(body,cell.text),cell.tip.." not on the tooltip "..body)
   assert(cell.tone=="neutral" or mockTold(short,cell.text),cell.text.." not on the short tooltip "..short)
  end
 end
 -- Each place in turn: the other hand, ring or trinket is one click away, and its answer is already on screen.
 for j=1,#now.selected.rows do
  local row=now.selected.rows[j]
  if row~=now.selected.focus then assert(shows("Aussi possible   ·   "..DeltaSimProfiles.slotNames[row.slot]));row.choose();now=model();honest();row=now.selected.rows[j] end
  assert(row==now.selected.focus)
  if #row.view.cells<=8 then for k,cell in ipairs(row.view.cells) do assert(shows(cell.text) or cell.brief and shows(cell.brief),cell.text.." not in the window") end end
 end
end end
-- Trying a piece changes the simulated sheet only. The worn gear comes back in one click.
v=model()
for _,e in ipairs(v.items) do if e.focus and e.focus.facts and e.id~=S.live.gear[e.focus.slot] then e.open();break end end
v=model()
if v.selected.focus.facts then
 local slot=v.selected.focus.slot
 local id,gear=v.selected.id,DeltaSimProfiles.copy(S.live.gear)
 assert(v.action.label=="Essayer sans l’équiper");v.action.run()
 v=model();honest()
 assert(v.page==1 and S.sheet.gear[slot]==id and S.same(S.live.gear,gear) and v.reset)
 v.reset();v=model();assert(S.same(S.sheet.gear,gear) and not v.reset)
end
-- One slot after the other: the worn piece, what else is owned, then what exists elsewhere, never a number that sums it up.
local tried=0
for _,slot in ipairs(DeltaSimProfiles.slots) do
 E.enter(1);E.pickSlot(slot);mockDrain(60000);v=model();honest()
 local own=v.chart and v.chart.own
 assert(v.chart and v.chart.facts and v.chart.slot==slot and #v.chart.options<=(own and 8 or 7))
 assert((own~=nil)==(S.live.gear[slot]~=nil) and (not own or v.chart.options[1]==own and own.id==S.live.gear[slot] and own.where=="Tu la portes en jeu" and shows("Ta pièce")))
 for _,o in ipairs(v.chart.options) do
  assert(o==own or o.verdict.view and o.verdict.slot==slot and not o.value.delta and (o.tier>0)==(o.place~=nil),o.name)
  o.open();assert(model().chart.selected.key==o.key);honest();tried=tried+1
 end
 if #v.chart.options==(own and 1 or 0) then assert(v.empty and v.empty~="") end
end
assert(tried>10,tried)
-- The places, then the pieces of each one.
E.navigate(2);mockDrain(60000);v=model();honest()
assert(G.ready and not G.error and #v.map.places>1 and v.map.selected.recommended)
for _,p in ipairs(v.map.places) do
 E.pickPlace(p.key);local now=model();honest()
 assert(now.map.selected.key==p.key and shows(p.amount) and #now.map.selected.pieces==p.count and now.map.selected.why~="",p.name)
 local lit=0;for _,m in pairs(now.marks) do if m.lit then lit=lit+1 end end
 assert(lit==p.count or p.count>lit and lit>0,p.name)
 E.all=true;assert(model().map.all);honest();E.all=nil
end
assert(engineCalls==0)
''')
    pages=(("liste","E.navigate(1)"),("main","E.enter(1);E.pickSlot(16)"),("dos","E.enter(1);E.pickSlot(15)"),("lieux","E.navigate(2);E.place=nil"),("pieces","E.navigate(2);E.all=true"))
    for name,step in pages:
        vm.execute(step+";mockDrain(60000)")
        display.checked_layout(vm,"%s %d %s"%(token,level,name))
        # With a font of the right metrics, no text may run out of its box.
        if ui.FONTS:ui.draw(None,"progression-%s-%d-%s"%(token.lower(),level,name),strict=True,commands=list(ui.s.layout().values()),dims=tuple(ui.s.extent()),scale=2)
    print(token,"level %d window: readings, cells, every slot, every place, try and reset, nothing blank or invented OK"%level)

def rolls():
    """Group loot below level 60: the small window reads like the tooltip."""
    for token,ids in (("ROGUE",(776,720,8250,1156)),("HUNTER",(20437,279829)),("PALADIN",(279885,279825))):
        vm=display.session(token,first=True,level=27)
        vm.execute(SETUP)
        vm.execute("worn=%s;mockBags[0]={};login()"%GEAR[token,27][0])
        g=vm.globals()
        ui.l,ui.g,ui.s=vm,g,g.DeltaSim
        for n,item in enumerate(ids):
            vm.globals().roll,vm.globals().item=500+n,item
            vm.execute('''
local S=DeltaSim
mockStart(roll,mockItem(item),40);for i=1,40 do advance() end
assert(S.loot.active and S.rollFrame:IsShown() and not S.rollError and engineCalls==0)
local texts={}
for _,c in ipairs(S.rollLayout(S.loot.active)) do
 assert(c.x>=0 and c.y>=0 and c.x+c.w<=S.rollSize[1]+.01 and c.y+c.h<=S.rollSize[2]+.01)
 if c.k=="label" then texts[#texts+1]=c.text end
end
local all="\\n"..table.concat(texts,"\\n").."\\n"
assert(not all:find("Niveau 60 requis.",1,true) and not all:find("DPS",1,true) and not all:find("EP\\n",1,true),all)
local fact=S.essential.facts(S.loot.active.item)
assert(all:find("\\n"..fact.view.label.."\\n",1,true),all)
-- What counts comes first, on the two lines that the bar leaves.
local n=0;for _,cell in ipairs(fact.view.cells) do if cell.tone~="neutral" and n<5 then n=n+1;assert(all:find("\\n"..cell.text.."\\n",1,true),cell.text..all) end end
''')
            if ui.FONTS:ui.draw(7,"jet-%s-%d"%(token.lower(),item),True,strict=True)
            vm.execute("mockEnd(roll);for i=1,40 do advance() end;assert(not DeltaSim.rollFrame:IsShown())")
    print("Group loot window below 60: reading, differences and level for the three classes, no fight OK")

def hunter():
    """A Hunter has no roles: his talents, or where he takes them, say whether he shoots or strikes, and what counts. Two of
    them change what a number is worth. Attack power is said once, mail waits for level 40, what only luck gives is never
    chosen, and the lists of enchants and oils are for him."""
    vm=display.session("HUNTER",first=True,level=45)
    vm.execute(SETUP)
    vm.execute('''
canDual=true
-- Every type of weapon and of armor is learned.
C_PlayerInfo={CanUseItem=function() return true end}
C_SkillInfo={GetSkillLineInfoByID=function(id) return {name="line "..id,rank=225,maxRank=225,modifier=0} end}
worn={[16]=274431,[18]=17686,[10]=7359,[6]=3985}
login()
local S,M,C=DeltaSim,DeltaSimProfiles,DeltaSimCharacter
local G,E,W,F=S.goals,S.essential,S.path,S.facts
local read,learned=C.Read,nil
function C.Read(...) local p=read(...);if learned then p.talents,p.sources.talents=C.ParseTalentString(learned),"code" end return p end
local function wear(code) learned=code;S.read(true) end
local function weight(word) return W.weights()[word] end
-- Nothing to read, then Beast Mastery with its hawks, Marksmanship with Careful Aim, Survival with Predator's Edge.
wear(nil);assert(not W.strikes() and weight("int")<.2 and weight("mh")<.5 and not F.counts("str"))
wear("53200015011");assert(not W.strikes() and weight("mh")>1.5 and weight("int")<.2)
wear("-005005");assert(math.abs(weight("int")-1.2)<1e-9 and weight("mh")<.5)
wear("--50025003003");assert(W.strikes()=="sv_weave" and weight("mh")>weight("bow") and F.counts("str") and F.counts("er"))
-- The destination comes before the talents learned, a pasted code included.
S.companion.choose({name="code",code="502-0053552501520051-5"});assert(not W.strikes() and not F.counts("str"))
wear("53200015011");S.companion.choose({name="code",code="53200005001-005005-5002302300500221"});assert(W.strikes()=="sv_melee")
S.companion.choose(nil);wear(nil)
-- The effect of a bow counts whole for the three ways. That of a weapon in his hand is nothing to who shoots, hawks included,
-- and half to who strikes. Read beside the numbers or alone, it is the same.
local bow,blade
for id,i in pairs(DeltaSimCatalog.items) do if i.proc and not i.unrated and i.speed then
 if i.ranged and (not bow or id<bow) then bow=id elseif not i.ranged and i.hand==1 and (not blade or id<blade) then blade=id end
end end
local function told(id,slot) local up=W.balance({effect={slot=slot,delta=DeltaSimCatalog.items[id].proc}});return up end
for _,way in ipairs({{"53200015011",0},{"--50025003003",.5}}) do
 wear(way[1]);local w,one=W.weights()
 for id,at in pairs({[bow]={18,"bow",1},[blade]={16,"mh",way[2]}}) do
  local worth=at[3]*DeltaSimCatalog.items[id].proc*w[at[2]]/one
  assert(math.abs(told(id,at[1])-worth)<1e-9 and math.abs(W.extra(id,at[1])-W.extra(id,at[1],true)-worth)<1e-9,id)
 end
end
wear(nil)
-- "+22 attack power" is one line, and weighs what it brings to the shots.
SlashCmdList.DELTASIM("");E.navigate(2);S.Draw();mockDrain(60000);assert(G.ready)
local base=S.loot.baseline()
local row=F.row(base,F.total(base),S.loot.parse("item:10823"),16)
local power=0
for _,fact in ipairs(row.list) do assert(fact.key~="rap");if fact.key=="ap" then power=power+1;assert(fact.delta==22 and fact.both=="rap" and not fact.neutral) end end
assert(power==1 and W.balance({{key="ap",delta=22,both="rap"}})>W.balance({{key="ap",delta=22}}))
-- Mail is learned at level 40, like the plate of others.
assert(W.reach(7724)==40 and W.reach(271209)==40 and W.reach(6679)==24)
-- Eyegouger drops from any creature of Zul'Farrak: in the list, never the piece chosen for him.
local seen
for _,one in ipairs(G.list(16)) do seen=seen or one.row.item.id==9480 and one.luck end
assert(seen)
local weak=G.weakest();assert(weak and weak.row.item.id~=9480)
E.pickSlot(16);S.Draw();local chart=S.essentialModel().chart;assert(chart.selected and chart.selected.id~=9480 and not chart.selected.luck)
-- One-handed weapons beside a staff are read with a second one, never themselves.
local pairs_=0
for _,p in ipairs(G.places) do for _,r in ipairs(p.rows) do local v=r.values[16];local mate=v and (v.facts and v.facts.mate or v.spare);if mate then pairs_=pairs_+1;assert(mate.id~=r.item.id) end end end
assert(pairs_>3,pairs_)
-- Two weapons against a staff: each number says its hand, in a sentence, in a cell and where there is no room. One weapon says
-- none, nor does a staff against another.
local both,single=0,0
local function hand(fact) return fact.key=="dps" and fact.hand end
for _,p in ipairs(G.places) do for _,r in ipairs(p.rows) do
 local f=r.values[16] and r.values[16].facts
 local right,left,plain
 for _,fact in ipairs(f and f.list or {}) do if hand(fact)==16 then right=fact elseif hand(fact)==17 then left=fact elseif fact.key=="dps" then plain=fact end end
 if right or left then
  assert(left and f.mate and not plain,r.item.info.name);both=both+(right and 1 or 0)
  assert(not right or F.text(right):find(S.texts["fact.dps16"],1,true))
  assert(F.text(left):find(S.texts["fact.dps17"],1,true) and F.cell(left).text:find(S.texts["cell.dps17"],1,true) and F.cell(left).brief:find(S.texts["brief.dps17"],1,true))
 elseif plain then assert(F.text(plain):find(S.texts["fact.dps"],1,true));single=single+1 end
end end
assert(both>3 and single>3,both.." "..single)
-- Vanquisher's Sword hits like his staff: what he gains is all in the other hand, and is not said of the sword.
local same,said=F.row(base,F.total(base),S.loot.parse("item:10823"),16,{id=7961}),0
for _,fact in ipairs(same.list) do if fact.key=="dps" then said=said+1;assert(fact.slot==17 and F.text(fact):find(S.texts["fact.dps17"],1,true)) end end
assert(said==1,said)
-- The best scope that he can use comes first, and an oil for spells is not for him.
E.lab("pieces",18);local R=S.workshop.rooms.pieces;R.pick(18,"enchant");S.Draw()
assert(R.shown[1].enchant.name=="Sniper Scope" and R.shown[2].enchant.name=="Deadly Scope",R.shown[1].enchant.name)
R.pick(16,"stone");S.Draw()
for _,r in ipairs(R.shown) do assert(not (r.stone and r.stone.stats.sp),r.stone and r.stone.name) end
assert(R.shown[1].stone.stats.mp5)
assert(engineCalls==0)
''')
    print("Hunter below level 60: shoots or strikes, two talents, attack power once, mail at 40, luck never chosen, two weapons that say their hand, scopes and oils OK")

def rogue():
    """A Rogue has one row of weights, whatever is in his hands: what a dagger changes is said beside what a piece gives, never
    counted. A talent makes his left hand worth more, a slow weapon goes in the right hand and a quick one in the left, a bow
    is read for what it carries, and his poisons are those of his level."""
    vm=display.session("ROGUE",first=True,level=30)
    vm.execute(SETUP)
    vm.execute('''
-- Every weapon is learned, but swords later on.
swords=true
C_PlayerInfo={CanUseItem=function(id) local i=DeltaSimCatalog.items[tonumber(id) or tonumber(tostring(id):match("item:(%d+)"))];return swords or not i or i.wt~="Sword" end}
C_SkillInfo={GetSkillLineInfoByID=function(id) return {name="line "..id,rank=150,maxRank=150,modifier=0} end}
-- A sword in the right hand, a dagger in the left one, a bow.
worn={[16]=13033,[17]=6448,[18]=4383,[5]=10399,[7]=10410,[10]=7348,[6]=6468}
login()
local S,M,C=DeltaSim,DeltaSimProfiles,DeltaSimCharacter
local G,E,W,F,V,H=S.goals,S.essential,S.path,S.facts,S.verdict,S.companion
local D=DeltaSimCatalog.items
local read,learned=C.Read,nil
function C.Read(...) local p=read(...);if learned then p.talents,p.sources.talents=C.ParseTalentString(learned),"code" end return p end
local function wear(code,main) learned=code;if main then worn[16]=main end;S.read(true) end
local function w(word) return W.weights()[word] end
local function near(a,b) return math.abs(a-b)<1e-9 end
local base
local function row(id,slot) base=S.loot.baseline();return F.row(base,F.total(base),S.loot.parse("item:"..id),slot) end
-- ---- the weights: Dual Wield Specialization alone moves one of them.
wear(nil);local one,two=w("mh"),w("oh")
wear("-3200330212012321551");local three=w("oh")
assert(near(w("mh"),one) and near(three,two+1.2) and three<one/2,three.." "..two)
wear(nil)
-- Same damage per second: the slow one is worth more in the right hand, the quick one in the left hand.
local function pace(id,slot) local i=D[id];return W.extra(id,slot,true)/((i.low+i.high)/2/i.speed) end
assert(D[13033].speed==2.8 and D[6448].speed==1.8 and pace(13033,16)>pace(6448,16) and pace(13033,17)<pace(6448,17))
-- Hack and Slash rewards a type once it is learned: a mace first, in either hand and once for both, then what cuts or pierces.
local HACK="-3200330212012321551"
local function gain(id,slot) wear(nil);local before=W.extra(id,slot,true);wear(HACK);local after=W.extra(id,slot,true)-before*(slot==17 and w("oh")/two or 1);return after*select(2,W.weights())/w("crit") end
local mace,sword_,knife=7687,13033,6448
assert(D[mace].wt=="Mace" and D[sword_].wt=="Sword" and D[knife].wt=="Dagger")
assert(near(gain(mace,16),5) and near(gain(mace,17),5) and near(gain(sword_,16),1.75) and near(gain(sword_,17),1) and near(gain(knife,16),3.75) and near(gain(knife,17),.75),gain(mace,17).." "..gain(sword_,17))
worn[17]=2848;assert(D[2848].wt=="Mace" and near(gain(mace,16),0) and near(gain(sword_,16),1.75));worn[17]=6448;wear(nil)
-- ---- the dagger question. Neither the road, nor no talent at all, asks for a dagger. Backstab and Ambush do.
local road=H.builds()[1]
assert(road.name==S.texts["build.ROGUE.combatRoad"] and not W.dagger(),road.name)
H.choose(road);assert(not W.dagger());H.choose(nil)
wear("-320303");assert(W.dagger());wear("-320033021101131");assert(not W.dagger())
H.choose({name="code",code="-320303"});assert(W.dagger());H.choose(nil);wear(nil);assert(not W.dagger())
-- A sword to a better dagger, without these talents: a different weapon, not for him.
local dagger,sword=12247,13033
assert(D[dagger].wt=="Dagger" and D[sword].wt=="Sword")
local r=row(dagger,16);assert(r.open=="type" and not r.swap)
-- With them, what he wins is told, and stays his choice.
wear("-320303");r=row(dagger,16);assert(r.swap=="dagger" and r.open=="mixed",tostring(r.swap).." "..tostring(r.open));wear(nil)
-- The other way round, from a poor dagger.
wear(nil,1935);assert(D[1935].wt=="Dagger")
r=row(sword,16);assert(r.open=="mixed" and r.swap=="blade",tostring(r.open))
SlashCmdList.DELTASIM("");E.navigate(2);S.Draw();mockDrain(60000);assert(G.ready)
local shown,first=0,nil
for _,one in ipairs(G.list(16)) do
 first=first or one
 if one.row.item.info.wt~="Dagger" then shown=shown+1;assert(one.value.facts.swap=="blade",one.row.item.name) end
end
assert(shown>3 and first.row.item.info.wt=="Dagger",first.row.item.name)
local weak=G.weakest();assert(not weak or weak.slot~=16 or weak.row.item.info.wt=="Dagger")
E.pickSlot(16);S.Draw();local chart=S.essentialModel().chart;assert(not chart.selected or not chart.selected.swap)
wear(nil,13033)
-- ---- a bow is worth what it carries: its damage is told in grey, its skill costs nothing.
r=row(3567,18)
for _,fact in ipairs(r.list) do if fact.key=="dps" or fact.key=="weaponSpeed" then assert(fact.neutral,fact.key) end;assert(fact.key~="unskilled") end
-- ---- his class quests: the ring asks for level 23, the blade is offered even when swords are to learn.
assert(W.reach(277210)==23 and W.reach(7298)==8,W.reach(277210).." "..W.reach(7298))
swords=false;S.changed();S.read(true);G.survey(function() ready=true end);mockDrain(200000)
local quest,plain
for _,p in ipairs(G.places) do for _,one in ipairs(p.rows) do if one.item.id==277246 then quest=true elseif one.item.info.wt=="Sword" and F.trained(one.item.info)==false and not W.given(one.item.id) then plain=one.item.name end end end
assert(quest and not plain,tostring(plain));swords=true
-- ---- the poisons of his level in the workshop, and no oil that only brings mana back.
local R=S.workshop.rooms.pieces
local function poisons() E.lab("pieces",16);R.pick(16,"poison");S.Draw();local out={};for _,one in ipairs(R.shown) do if one.couple and one.couple[1] then out[#out+1]=one.couple[1].kind..one.couple[1].rank.."/"..one.couple[2].kind..one.couple[2].rank end end;return table.concat(out," ") end
assert(poisons()=="DP1/IP2 DP1/DP1 IP2/DP1 IP2/IP2",poisons())
mockLevel=27;S.read(true);assert(poisons()=="IP1/IP1",poisons())
R.pick(16,"stone");S.Draw();for _,one in ipairs(R.shown) do assert(one.id~=20745 and one.id~=20747,one.id) end
mockLevel=19;S.read(true);E.lab("pieces",16);assert(not R.fits(S.sheet,16,"poison") and R.fits(S.sheet,16,"stone"))
assert(engineCalls==0 and not S.lastDrawError,S.lastDrawError)
''')
    print("Rogue below level 60: one row, the left hand of a talent, slow right and quick left, the dagger told and never chosen, bows, class quests and poisons of his level OK")

def paladin():
    """The seals and the judgements of a Paladin are spells: spell damage is offered to him. What costs a little is offered
    too when it clearly pays, what asks for a higher level stands apart, and a rare monster of a far region is no goal."""
    vm=display.session("PALADIN",first=True,level=39)
    vm.execute(SETUP)
    vm.globals().mockFaction="Alliance"
    vm.execute('''
canDual=false
worn={[1]=3836,[3]=4705,[15]=281305,[5]=273035,[10]=4107,[6]=273023,[7]=274962,[8]=273042,[11]=1156,[13]=273298,[16]=13042}
login()
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local G,E,W=S.goals,S.essential,S.path
SlashCmdList.DELTASIM("");E.navigate(2);S.Draw();mockDrain(60000);assert(G.ready)
local function offered(slot) local now,later={},{} for _,one in ipairs(G.list(slot)) do (one.value.later and later or now)[one.row.item.info.name]=one end return now,later end
-- A helmet of the Scarlet Monastery against one that asks for five more levels.
local now,later=offered(1);assert(now["Raging Berserker's Helm"] and later["Embrace of the Lycan"])
-- Nine points of spell damage and four of Stamina against three points of mana; eight of Holy damage on a cloak.
now=offered(5);assert(now["Archon Chestpiece"] and now["Archon Chestpiece"].value.facts.weighed and now["Archon Chestpiece"].value.facts.direction=="gain")
now=offered(15);assert(now["Cloak of the Divine Storm"])
local spells=0
for _,slot in ipairs(M.slots) do for _,one in ipairs(G.list(slot)) do for _,fact in ipairs(one.value.facts.list) do if (fact.key=="sp" or fact.key=="holy") and fact.delta>0 and not fact.neutral then spells=spells+1;break end end end end
assert(spells>5,spells)
-- One point of Strength is not a reason to go somewhere.
for _,p in ipairs(G.places) do for _,row in ipairs(p.pieces) do local up,down=W.balance(row.value.facts.list);assert(up-down>=1,row.item.info.name) end end
-- High Priestess MacDonnell carries shoulders of level 30, and lives in the Western Plaguelands.
for _,one in ipairs(G.list(3)) do assert(one.src[1]~=3 or one.src[2]~=28,one.row.item.info.name) end
-- On the page of a slot, the pieces of the next levels are the last ones, two at most, and none of them is chosen.
for _,slot in ipairs({1,3,16}) do
 E.pickSlot(slot);S.Draw()
 local c,n=S.essentialModel().chart,0
 for j,o in ipairs(c.options) do if o.later then n=n+1;assert(o.tier==4 and o.later>39) else assert(n==0 and o.tier~=4,o.name) end end
 assert(n<=2 and not c.selected.later and #c.options<=8)
end
-- The workshop opens on what can be worn today. "All" adds the next five levels, which say so.
E.lab("pieces",1);S.Draw()
local R=S.workshop.rooms.pieces
assert(R.filter=="easy")
for _,row in ipairs(R.shown) do assert(not row.later and (W.reach(row.id) or 99)<=39,row.info.name) end
local few=#R.shown
R.filter="all";S.Draw();assert(#R.shown>few)
local high=0;for _,row in ipairs(R.shown) do if row.later then high=high+1;assert(row.later>39 and row.later<=44) end end;assert(high>0)
-- What pays comes first, and the piece of the player is not repeated below itself.
assert(W.useful(R.shown[1].change,1));for _,row in ipairs(R.shown) do assert(row.id~=3836) end
-- A blade that drops anywhere can be bought. Without a known source, one that binds at once cannot. A quest says its name.
local I=S.insights
assert(I.label(I.where(13042)[1])==S.texts["kind.10"] and I.where(13262)[1][1]==9 and I.where(8708)[1][1]==5)
-- The label of a trade-off says which way it leans, and its answer stays a trade-off.
local V=S.verdict
local tusken=now;now=offered(1);tusken=now["Tusken Helm"].value.facts
local view={open="mixed",facts=tusken.list}
assert(V.lean(view)=="for" and V.reading(view)==S.texts["fact.mixed.for"] and select(2,V.answer(view))==S.texts["answer.mixed"])
local turned={};for j,fact in ipairs(tusken.list) do turned[j]=M.copy(fact);turned[j].delta=fact.delta and -fact.delta end
do local gap={gap=2,low=-1,high=5};local function one(n) return V.lean({open="mixed",tilt=gap,facts={fights={delta=n}}}) end;assert(one(.5)=="for" and one(-.5)==nil) end
assert(V.lean({open="mixed",facts=turned})=="against" and V.lean({open="mixed",facts={{key="str",delta=3},{key="agi",delta=-8}}})==nil)
-- Stones: those of this level, with what they add to this weapon.
R.pick(16,"stone");S.Draw()
local by={};for _,row in ipairs(R.shown) do if row.stone then by[row.id]=row;assert(R.asks[row.id]<=39,row.stone.name) end end
assert(by[12404] and not by[18262] and math.abs(by[12404].change.list[1].delta-8/3.3)<1e-9)
R.filter="easy"
assert(not S.lastDrawError and engineCalls==0)
''')
    # The same character heals: healing power, Intellect, the power of his spells and mana are offered to him and shown.
    vm.execute('''
mockBags[0]={mockItem(9889,0,12735)};mockEvent("BAG_UPDATE_DELAYED")
S,V,F,G,E,W=DeltaSim,DeltaSim.verdict,DeltaSim.facts,DeltaSim.goals,DeltaSim.essential,DeltaSim.path
assert(S.roles.now.key=="retribution" and S.roles.why=="first")
S.roles.choose("holy");SlashCmdList.DELTASIM("sacs");mockDrain(60000);S.Draw()
-- Huntsman's Cap of Healing: both numbers, each of them good for him, on the tooltip and on the page.
local cap=verdictOf(9889).rows[1];local by={};for _,f in ipairs(cap.facts) do by[f.key]=f end
assert(by.heal.delta==35 and not by.heal.neutral and by.sp.delta==12 and not by.sp.neutral and by.str.neutral and (cap.open=="mixed" or cap.weighed and cap.direction=="gain"))
function IsShiftKeyDown() return true end;local body=tooltip(mockItem(9889,0,12735));IsShiftKeyDown=nil;assert(body:find("+35 soins",1,true) and body:find("+12 dégâts des sorts",1,true) and body:find("-11 Endurance",1,true),body)
E.pickSlot(1);S.Draw();mockDrain(60000);S.Draw();assert(not S.lastDrawError,S.lastDrawError)
local text="";for _,c in ipairs(S.layout()) do if c.k=="label" then text=text.."\\n"..c.text end end
assert(text:find("+35 soins",1,true) and text:find("+12 aux sorts",1,true),text)
E.navigate(2);S.Draw();mockDrain(60000);assert(G.ready and #G.places>4)
local n={heal=0,int=0,sp=0,mana=0}
for _,p in ipairs(G.places) do for _,row in ipairs(p.pieces) do
 local r,use=row.value.facts,false
 for _,f in ipairs(r.list) do if f.delta and f.delta>0 and not f.neutral then
  if n[f.key] then n[f.key]=n[f.key]+1 elseif f.key=="mp5" or f.key=="spi" then n.mana=n.mana+1 end
  use=use or f.key=="heal" or f.key=="int" or f.key=="mp5" or f.key=="spi" or f.key=="cr" or f.key=="haste"
 end end
 -- Or anything that counts, for a place that holds nothing.
 local up,down=W.balance(r.list);assert((use or r.bare) and up>=1.25*down,row.item.info.name)
end end
for what,count in pairs(n) do assert(count>=8,what.." "..count) end
assert(not S.lastDrawError and engineCalls==0)
''')
    print("Paladin at level 39: spell damage, trade-offs that pay, next levels apart, far regions left out, workshop at his level, stones, the same one who heals OK")

def casters():
    """A wand is the weapon of a caster until level 40: without a statistic on it, it is offered all the same. A staff
    leaves both hands: a one-handed weapon is read with the best object of the left hand, named beside it. Spirit alone is
    enough for a Priest who kills. The oils go on a staff."""
    def character(token,level,gear,role,bags="{}"):
        vm=display.session(token,first=True,level=level)
        vm.execute(SETUP)
        vm.execute("""
worn=%s;mockBags[0]=%s;login()
S,M,db,D=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimSources
G,E,W,F=S.goals,S.essential,S.path,S.facts
S.roles.choose("%s");SlashCmdList.DELTASIM("");E.navigate(2);S.Draw();mockDrain(60000);assert(G.ready and not S.lastDrawError)
function offered(slot) local now,later={},{};for _,one in ipairs(G.list(slot)) do (one.value.later and later or now)[one.row.item.info.name]=one end;return now,later end
"""%(gear,bags,role))
        return vm
    vm=character("PRIEST",20,"{[18]=8071,[2]=277203,[16]=2271}","shadow")
    vm.execute('''
-- Cookie's Stirring Rod has no statistic for a caster, and five more points of damage per second.
local now,later=offered(18);assert(now["Cookie's Stirring Rod"] and now["Firebelcher"] and later["Gravestone Scepter"])
assert(G.weakest().slot==18 and S.roles.names(S.roles.now,"kill")[1]==S.texts["role.wand"])
-- What is made and sold is worn at the level it states: 5 and 13 for the two Magic Wands. A reward keeps its item level.
assert(W.reach(11287)==5 and W.reach(11288)==13 and W.reach(8071)==18 and W.reach(271804)==37)
-- Spirit alone, against three Stamina and two Spirit.
assert(offered(2)["Ephemeral Choker"])
-- What goes on a staff, and nothing that sharpens it.
E.lab("pieces",16);S.workshop.rooms.pieces.pick(16,"stone");S.Draw()
local n=0;for _,row in ipairs(S.workshop.rooms.pieces.shown) do if row.stone then n=n+1;assert(next(row.stone.stats) and row.order>0,row.stone.name) end end;assert(n==2,n)
-- The enchants stand in the order of the pieces: Spirit counts for who levels, the weights of a raid leave it out.
worn[8]=10578;mockEvent("PLAYER_EQUIPMENT_CHANGED",8);mockDrain(60000);S.read(true)
E.lab("pieces",8);S.workshop.rooms.pieces.pick(8,"enchant");S.Draw()
local at={};for j,row in ipairs(S.workshop.rooms.pieces.shown) do if row.enchant then at[row.enchant.name]=j end end
assert(at["Enchant Boots - Spirit"]<at["Mystic Medium Armor Kit"] and at["Mystic Medium Armor Kit"]<at["Enchant Boots - Greater Agility"] and at["Mystic Rugged Armor Kit"]==1)
''',name="casters 20")
    for token,level,role,gear,bags in (("PRIEST",40,"shadow","{[16]=7713,[18]=273043}","{}"),("SHAMAN",42,"restoration","{[16]=6689}","{}"),("WARLOCK",36,"affliction","{[16]=7713}","{mockItem(7685)}")):
        vm=character(token,level,gear,role,bags)
        vm.execute('''
local base=S.loot.baseline()
local before,pairs_,alone=F.total(base),0,0
for _,one in ipairs(G.list(16)) do
 local v,i=one.value,one.row.item.info
 local z=M.copy(base);assert(M.equip(z,16,one.row.item.id));z.suffix[16]=one.row.item.suffix
 local mate=v.facts.mate
 assert(not mate or i.hand~=4,i.name)
 if mate then
  local o=db.items[mate.id]
  pairs_=pairs_+1
  assert((o.wt=="OffHand" or o.wt=="Shield") and W.reach(mate.id)<=S.live.level and M.equip(z,17,mate.id),o.name)
 else alone=alone+1 end
 -- Every number of the list is the one of both pieces against the staff.
 local list=F.diff(before,F.total(z))
 local n=0;for _,f in ipairs(v.facts.list) do if f.delta then n=n+1;assert(f.key==list[n].key and math.abs(f.delta-list[n].delta)<1e-9,i.name.." "..f.key) end end;assert(n==#list,i.name)
end
assert(pairs_>1 and alone>0,pairs_.." "..alone)
-- Its name is told where the numbers are, and a trial puts both on.
E.navigate(1);E.pickSlot(16);S.Draw()
local pick
for _,o in ipairs(S.essentialModel().chart.options) do if o.mate then pick=pick or o;assert(o.from:find(db.items[o.mate.id].name,1,true) and o.verdict.view.cells[#o.verdict.view.cells].tip:find("en main gauche",1,true),o.name) end end
E.choice=pick.key;S.Draw();S.essentialModel().action.run();S.Draw()
assert(S.sheet.gear[16]==pick.id and S.sheet.gear[17]==pick.mate.id and not S.lastDrawError)
S.essentialModel().action.run();assert(S.sheet.gear[16]==S.live.gear[16] and not S.sheet.gear[17] and engineCalls==0)
''',name="pairs "+token)
    # The object of the bags gives nearly as much as the best one of this level: it is the one.
    assert vm.eval("(function() for _,one in ipairs(G.list(16)) do if one.value.facts.mate then return one.value.facts.mate.id==7685 end end end)()")
    print("Casters below level 60: wands, crafted pieces at their own level, Spirit, a weapon with its object, oils on a staff OK")

def suggestions():
    for token,level,faction in (("ROGUE",27,"Alliance"),("ROGUE",9,"Horde"),("HUNTER",27,"Horde"),("PALADIN",41,"Alliance")):
        vm=display.session(token,first=True,level=level)
        vm.execute(SETUP)
        gear=GEAR[token,27][0]
        vm.globals().mockFaction=faction
        vm.execute("canDual=mockLevel>=10;worn=%s;mockBags[0]={mockItem(720)};login()"%gear)
        n=vm.execute('''
local S,M,db,D=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimSources
local G,F=S.goals,S.facts
local level,side=S.live.level,mockFaction=="Alliance" and 1 or 2
assert(#G.places==0 and not G.sign)
SlashCmdList.DELTASIM("");S.essential.navigate(2);S.Draw()
assert(G.awake);mockDrain(60000)
assert(not G.awake and G.ready and #G.places>4)
local base=S.loot.baseline()
local before=F.total(base)
local fights=({ROGUE={"agi","str","ap","cr","hr","er","haste","phys","crit","hit","speed"},HUNTER={"agi","ap","rap","cr","hr","haste","crit","hit","speed","rcrit","rhit","rspeed"},
 PALADIN={"str","agi","ap","sp","holy","pierce","arp","cr","hr","er","haste","crit","sc","hit","speed"}})[S.class.key]
-- What a point is worth beside the first statistic of the class, on the safe side: a trade-off that is shown must hold
-- with these numbers too, written here and not read from the addon. For the Paladin they stand under the weights that the
-- reference publishes at level 60 (UnsealedWrathEpWeights): .61 for spell damage and for Holy damage, .46 for Intellect.
local worth=({ROGUE={agi=1,str=.6,ap=.6,sta=.25,spi=.1},HUNTER={agi=1,ap=.05,rap=.4,sta=.3,int=.1,spi=.1},
 PALADIN={str=1,agi=.5,ap=.4,sp=.6,holy=.6,sta=.3,int=.45,spi=.1,mp5=.6}})[S.class.key]
local blow=({ROGUE=5.5,HUNTER=6,PALADIN=6.3})[S.class.key]
local count=0
for _,p in ipairs(G.places) do
 for _,row in ipairs(p.pieces) do
  local i,v,id=row.item.info,row.value,row.item.id
  local where=row.item.name.." slot "..v.slot.." "..G.name(p)
  count=count+1
  -- Within reach: neither the stated level nor item level minus five is above the window, and plate waits for level 40. A
  -- craftsman's piece only has the level it states, the cloak of the Paladins and the ring of the Rogue that of their quest.
  local need=math.max(DeltaSimLevels[id] or 0,id==277205 and 22 or id==277210 and 23 or i.ilvl-5)
  for _,src in ipairs(D.items[id] or {}) do if src[1]==4 and (DeltaSimLevels[id] or 0)>1 then need=DeltaSimLevels[id] end end
  -- A Hunter learns mail at that level too.
  need=math.max(need,(DeltaSimHeavyArmor[id] or 0)>=(S.class.key=="HUNTER" and 3 or 4) and 40 or 0)
  assert(need==v.reach and need<=level+5 and (need>level)==v.later and (i.suffix~=nil)==(row.item.suffix~=nil) and (not i.suffix or p.key=="auction"),where.." "..need)
  local src=row.where[p.key]
  assert(({[1]=1,[3]=1,[4]=1,[5]=1,[6]=1,[10]=i.suffix and 1})[src[1]] and (src[1]~=3 or src[2]~=0) and (src[4]==0 or src[4]==side),where)
  assert(not i.faction or i.faction==side,where)
  -- Recompute the numbers from the raw rows of the two items.
  local z=M.copy(base);assert(M.equip(z,v.slot,id));z.suffix[v.slot]=row.item.suffix
  if v.facts.mate then assert(M.equip(z,17,v.facts.mate.id));z.suffix[17]=v.facts.mate.suffix end
  local after=F.total(z)
  local useful,worse=false,false
  for _,key in ipairs(fights) do if (after.stats[key] or 0)>(before.stats[key] or 0)+1e-9 then useful=true end end
  -- Strength is nothing to a Hunter who shoots.
  for _,key in ipairs({"agi","str","ap","cr","hr","sta","hp"}) do if (key~="str" or S.class.key~="HUNTER") and (after.stats[key] or 0)<(before.stats[key] or 0)-1e-9 then worse=true end end
  local a,b=before.weapons[v.slot],after.weapons[v.slot]
  local harder=b and b.dps>(a and a.dps or 0)
  if v.facts.direction=="gain" and not v.facts.weighed then assert(not worse and (useful or harder or v.facts.bare and not before.weapons[v.slot]),where)
  else
   -- Weighed: it costs something, and what it brings clearly prevails.
   assert((v.facts.open=="mixed" or v.facts.weighed) and (useful or harder),where)
   local up,down=0,0
   -- What the role does not count is written in grey: Spirit on the piece of a Paladin who strikes is no loss.
   for key,w in pairs(worth) do local d=(not S.roles.now or S.roles.now.count[key]) and ((after.stats[key] or 0)-(before.stats[key] or 0))*w or 0;if d>0 then up=up+d else down=down-d end end
   for _,key in ipairs({"cr","hr","er","haste"}) do local d=((after.stats[key] or 0)-(before.stats[key] or 0))*.3;if d>0 then up=up+d else down=down-d end end
   if (v.slot==18)==(S.class.key=="HUNTER") or v.slot==16 and S.class.key~="HUNTER" then local d=((b and b.dps or 0)-(a and a.dps or 0))*blow;if d>0 then up=up+d else down=down-d end end
   assert(up>(v.facts.weighed and 1.1 or 1)*down,where.." "..up.." "..down)
  end
  if v.slot==17 and i.low then assert(CanDualWield(),where) end
 end
end
assert(count>8,count)
-- Same list until the gear, the bags or the level change.
local places=G.places
S.essential.navigate(1);S.essential.navigate(2);S.Draw();mockDrain(60000);assert(G.places==places)
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");assert(not S.frame:IsShown());mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED")
SlashCmdList.DELTASIM("");mockDrain(60000);assert(G.places==places and engineCalls==0)
mockLevel=60;mockEvent("PLAYER_LEVEL_UP",60);mockDrain(200000)
for _,i in pairs(db.items) do assert(not i.leveling,i.name) end
for _,name in ipairs({"bags","bank","recent"}) do for _,item in ipairs(S.loot[name]) do assert(not item.info.leveling) end end
assert(not D.items[2379] or not DeltaSimLeveling)
return count
''')
        print(token,"level",level,faction+":",n,"suggestions within reach, sourced, recomputed, kept until something changes OK")

CLASSES='''
local S,M=DeltaSim,DeltaSimProfiles
local F,V,L=S.facts,S.verdict,S.loot
-- Points wait for level 60 when the class has roles.
assert(S.live.level==27 and F.available() and (S.ep~=nil)==(useEP==true and not S.roles.now) and engineCalls==0)
local function row(id,slot)
 local v=verdictOf(id)
 assert(v.method=="facts" and v.unit==nil and v.delta==nil and v.margin==nil and v.samples==nil,id)
 for _,r in ipairs(v.rows) do if not slot or r.slot==slot then return r,v end end
end
local function fact(r,key) for _,f in ipairs(r.facts) do if f.key==key then return f end end end
'''

def classes():
    hunter=CLASSES+'''
-- Ranged weapons are compared in their own slot, at their own damage per second.
local bow=row(20437)
local old,new=DeltaSimCatalog.items[2505],DeltaSimCatalog.items[20437]
assert(bow.slot==18 and bow.status=="partial" and bow.direction=="gain" and V.label(bow)=="Statistiques utiles supérieures")
assert(math.abs(fact(bow,"dps").delta-((new.low+new.high)/2/new.speed-(old.low+old.high)/2/old.speed))<1e-9 and fact(bow,"weaponSpeed").neutral)
assert(row(13136).slot==18 and not row(13136).open)
-- Mail with no mail worn: the numbers, no reading, and a warning. No pet, ammunition or ability is involved.
local mail=row(279881)
assert(mail.status=="partial" and mail.open=="armor" and mail.direction==nil and V.label(mail)=="Armure à vérifier")
assert(mail.warnings[1]:find("mailles",1,true) and fact(mail,"agi").delta==9 and fact(mail,"spi").delta==16)
assert(tooltip(mockItem(279881)):find("Armure à vérifier",1,true))
-- A two-handed polearm against a one-handed axe: another weapon type, so no reading.
local trident=row(279910)
assert(trident.slot==16 and trident.open=="type" and fact(trident,"weaponType").to=="Polearm" and not fact(trident,"offHand"))
-- Spell numbers are listed for the Hunter but stay outside better or worse.
assert(not fact(row(279829),"sp") and row(279829).open=="armor")
-- Once a mail piece is worn, mail reads like any other armor.
worn[5]=279881
mockEvent("PLAYER_EQUIPMENT_CHANGED",5);mockDrain(60000)
local shoulders=row(279829)
assert(shoulders.open==nil and shoulders.direction=="gain" and #shoulders.warnings==1,shoulders.open)
assert(engineCalls==0)
'''
    paladin=CLASSES+'''
-- Mail is worn, plate is not: plate gets the warning, mail reads normally.
local plate=row(279825)
assert(plate.open=="armor" and plate.warnings[1]:find("plaques",1,true) and V.label(plate)=="Armure à vérifier")
local mail=row(279829)
assert(mail.open==nil and mail.direction=="gain")
-- A two-handed mace empties the shield hand: its numbers are counted once and the cause is named.
local mallet=row(279885,16)
local shield=DeltaSimCatalog.items[279831]
assert(mallet.status=="partial" and mallet.open=="mixed" and fact(mallet,"offHand") and fact(mallet,"offHand").neutral)
local old,new=DeltaSimCatalog.items[281586],DeltaSimCatalog.items[279885]
assert(fact(mallet,"sta").delta==(new.stats.sta or 0)-(old.stats.sta or 0)-shield.stats.sta)
assert(fact(mallet,"rap").neutral and not fact(mallet,"weaponType"))
assert(tooltip(mockItem(279885)):find("main gauche retirée",1,true))
-- The shield hand refuses a two-handed weapon and accepts a shield.
local buckler=row(279831,17)
assert(buckler.direction=="equal" and #buckler.facts==0)
assert(engineCalls==0)
'''
    for token,gear,bags,script in (
        ("HUNTER","{[16]=279887,[18]=2505,[5]=252434,[10]=10401}","{mockItem(20437),mockItem(13136),mockItem(279881),mockItem(279829),mockItem(279910)}",hunter),
        ("PALADIN","{[16]=281586,[17]=279831,[5]=279881}","{mockItem(279825),mockItem(279885),mockItem(279829),mockItem(279831)}",paladin)):
        for ep in (False,True):
            vm=display.session(token,first=True,level=27)
            vm.execute(SETUP)
            vm.globals().useEP=ep
            vm.execute("worn=%s;mockBags[0]=%s"%(gear,bags))
            if ep:vm.execute('DeltaSimDB={characters={["Mock-1"]={useEP=true}}}')
            vm.execute("login()")
            vm.execute(script,name=token+" facts")
            vm.execute('SlashCmdList.DELTASIM("");mockDrain(60000);DeltaSim.essential.navigate(1);mockDrain(60000)')
            cmds=display.checked_layout(vm,token+" level 27")
            assert not any("DPS" in (c.text or "") or " EP" in (c.text or "") for c in cmds if c.k=="label" and "calculera ton DPS" not in c.text and c.text!="Mon DPS (bêta)"),token
            # Level 60 brings back the simulation or the score of the class.
            vm.execute('''
mockLevel=60;mockEvent("PLAYER_LEVEL_UP",60);mockDrain(200000)
local S=DeltaSim
assert(S.live.level==60 and not S.facts.available())
for _,item in ipairs(S.loot.bags) do assert(not item.result or item.result.facts==nil,item.name) end
''')
        print(token,"level 27 in DPS and EP modes: ranged, two hands, mail and plate, then level 60 OK")

if __name__=="__main__":
    import parallel
    parallel.run("progression",[(name,()) for name in ("level_one","levels","details","level_up","to_sixty","old_file","classes","suggestions","hunter","rogue","paladin","casters","rolls")]+
        [("window",key) for key in GEAR])
    print("Below level 60 OK")
