"""F5 and F6 · Below level 60: item facts on the tooltip, restrictions, level changes and the step to 60.

Each session is a new Lua machine. Add --zip <archive> to test a release. Required levels come from
DeltaSim/Levels.lua, written from the pinned WoWSims database. The mock client answers only for the
two quest rewards that the database gives no level, and answers 1 for everything else: a level
known to the database must win."""
import sys
import display,ui

SETUP='''
-- Outlaw Sabre and Dreamer's Chestguard are quest rewards without a level in the database.
client={[16886]=27,[270043]=27}
need=setmetatable({},{__index=function(_,id) return DeltaSimLevels[id] or client[id] end})
assert(need[14151]==13 and need[1935]==19 and need[776]==26 and need[720]==23 and need[17068]==60 and need[2041]==nil)
C_Item={GetItemInfo=function(link)
 local id=tonumber(tostring(link):match("item:(%d+)")) or tonumber(link)
 if id==118 then return "Minor Healing Potion",link,1,5,1,"","",5,"" end
 if id==2092 or id==6126 or id==47 then return "Starting gear",link,1,2,1,"","",1,id==2092 and "INVTYPE_WEAPON" or id==47 and "INVTYPE_FEET" or "INVTYPE_LEGS" end
 if not DeltaSimCatalog.items[id] then return nil end
 return "x",link,2,10,client[id] or (DeltaSimLevels[id] and 1) or 0,"","",1,"INVTYPE_HAND"
end}
worn={}
enchant={}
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
 return body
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
-- A new Rogue: a starting dagger and trousers the catalog does not know, no talent, no buff.
worn={[16]=2092,[7]=6126,[8]=47}
mockBags[0]={mockItem(14151),mockItem(4768),mockItem(2041),mockItem(118),mockItem(2092)}
login()
local S,M=DeltaSim,DeltaSimProfiles
local F,V=S.facts,S.verdict
assert(S.live.level==1 and S.sheet.level==1 and F.available() and S.display.essential())
assert(not next(S.live.talents) and M.points(S.sheet.talents)==0)
-- Nothing of a level-60 raid is granted: no buff, consumable, stone or poison on the sheet.
for _,k in ipairs({"buffs","consumes","stones","poisons"}) do assert(not next(S.sheet[k]),k) end
assert(not S.sheet.autoRaid and S.profile().error=="Niveau 60 requis.")
assert(#S.loot.bags==3 and S.auto.done==3 and engineCalls==0)
-- The robe has no level requirement: its numbers are the raw item numbers, against an empty slot.
local tunic=verdictOf(2041)
assert(tunic.method=="facts" and tunic.status=="partial" and tunic.partial and tunic.direction=="gain" and tunic.unit==nil)
assert(tunic.delta==nil and tunic.margin==nil and tunic.samples==nil and tunic.percent==nil)
local facts=tunic.rows[1].facts
assert(#facts==2 and facts[1].key=="agi" and facts[1].delta==11 and facts[2].key=="sta" and facts[2].delta==5)
assert(S.same(tunic.rows[1].reasons,{"+11 Agilité","+5 Endurance"}),table.concat(tunic.rows[1].reasons,"|"))
local body=tooltip(mockItem(2041))
assert(body:find("Statistiques supérieures",1,true) and body:find("+11 Agilité",1,true) and body:find("Torse",1,true),body)
assert(not body:find("DPS",1,true) and not body:find("±",1,true) and not body:find("combats",1,true),body)
-- Level 13 dagger at level 1: not usable yet, said with its facts. The worn dagger is unknown, so no number either.
local blade=verdictOf(14151)
assert(blade.rows[1].slot==16 and blade.rows[1].status=="missing" and blade.rows[1].cause=="worn_unknown" and not blade.rows[1].facts)
assert(blade.status=="unusable" and blade.cause=="level_item" and blade.slot==17,blade.status)
assert(blade.rows[2].status=="unusable" and blade.rows[2].cause=="level_item" and blade.required==13 and blade.level==1)
assert(blade.rows[2].reasons[1]=="Niveau 13 requis   ·   tu es niveau 1." and blade.rows[2].facts[1].key=="dps")
body=tooltip(mockItem(14151))
assert(body:find("Pièce portée inconnue",1,true) and body:find("Utilisable plus tard",1,true) and body:find("Niveau 13 requis",1,true),body)
-- Equippable items outside the catalog are named as unread. A potion gets no line.
body=tooltip(mockItem(2092))
assert(body:find("Objet absent du catalogue",1,true) and not body:find("DPS",1,true),body)
GameTooltip:hover(mockItem(2092));mockItemTooltip(GameTooltip,GameTooltip.data)
assert(GameTooltip:NumLines()==3);GameTooltip:Hide()
assert(tooltip(mockItem(118))=="")
assert(engineCalls==0)
''')
    print("Level 1: empty slots, unknown starting gear, no talent, no level-60 bonus, facts only OK")

LEVELS='''
local S,M=DeltaSim,DeltaSimProfiles
local F,V,L=S.facts,S.verdict,S.loot
local level=S.live.level
assert(F.available() and S.auto.done==S.auto.total and #L.bags==#mockBags[0] and engineCalls==0)
local usable,later=0,0
for _,item in ipairs(L.bags) do
 local v=V.current(item)
 local body=tooltip(item.link)
 assert(v.method=="facts" and v.level==level and v.required==(need[item.id] or 0),item.name)
 assert(v.unit==nil and v.delta==nil and v.margin==nil and v.samples==nil and not body:find("DPS",1,true))
 -- The plan still refuses the simulation: the expert tabs say so, as before.
 assert(item.result.error=="Niveau 60 requis." and item.result.code=="level" and item.result.best==nil)
 for _,row in ipairs(v.rows) do
  if row.facts then
   local locked=(need[item.id] or 0)>level
   assert(row.status==(locked and "unusable" or "partial") and row.partial==not locked,item.name.." "..row.status)
   if locked then
    later=later+1
    assert(row.cause=="level_item" and row.reasons[1]:find("Niveau "..need[item.id].." requis",1,true))
    assert(body:find("Utilisable plus tard",1,true) or #v.rows>1,body)
   else
    usable=usable+1
    assert(row.warnings[1]:find("sans simuler",1,true) and body:find(V.label(row),1,true),body)
   end
   -- Same reading in the bags, on the tooltip and after a click in the list.
   for _,text in ipairs(row.reasons) do
    -- Without any difference the label alone says it.
    if #row.facts>0 then assert(body:find(text,1,true),text.." missing in "..body) end
   end
  end
 end
 local before=serialize(v)
 L.select(item);mockDrain(60000)
 assert(not S.busy and serialize(V.current(item))==before,item.name)
end
assert(engineCalls==0)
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
assert(row.enchantId==1887 and row.status=="partial" and row.open=="mixed" and row.direction==nil and V.label(row)=="Compromis")
local expected={str=8-5,agi=-6,sta=7-6}
for _,fact in ipairs(row.facts) do assert(expected[fact.key]==fact.delta,fact.key);expected[fact.key]=nil end
assert(not next(expected))
-- Caster numbers are listed but do not make an item better or worse for the Rogue.
local adept=verdictOf(4768).rows[1]
local int
for _,fact in ipairs(adept.facts) do if fact.key=="int" then int=fact end end
assert(int and int.neutral and adept.direction=="loss" and V.label(adept)=="Statistiques inférieures")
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
assert(vendetta.rows[2].status=="unusable" and vendetta.rows[2].cause=="equip" and vendetta.rows[2].reasons[1]=="Objet unique déjà équipé.")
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
assert(sabre.status=="unusable" and sabre.required==27 and tooltip(mockItem(16886)):find("Niveau 27 requis   ·   tu es niveau 26",1,true))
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
assert(not body:find("Niveau 27 requis",1,true) and body:find("Type d’arme différent",1,true),body)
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
assert(S.live.level==59 and S.facts.available() and engineCalls==0)
assert(verdictOf(8250).method=="facts" and not next(S.sheet.buffs) and S.profile().error=="Niveau 60 requis.")
SlashCmdList.DELTASIM("");mockDrain(60000)
local v=S.essentialModel()
assert(v.value==nil and v.subtitle=="DPS simulé à partir du niveau 60." and v.action.label=="Comparer mes sacs" and v.action.run and not v.setContext)
v.action.run();mockDrain(60000);S.Draw()
v=S.essentialModel()
assert(v.page==2 and #v.items==3 and not S.lastDrawError)
for _,e in ipairs(v.items) do
 for _,row in ipairs(e.rows) do assert(row.method=="facts" and row.unit==nil and (row.status=="partial" or row.status=="unusable")) end
end
assert(seen("Calcul partiel") and not seen("Gain probable") and engineCalls==0)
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
assert(v.value==S.results.dps and v.setContext and v.contextTip:find("sans amélioration de groupe",1,true),v.contextTip)
''')
    display.checked_layout(vm,"59 to 60")
    print("59 to 60: facts until the level, then the simulation, no raid preparation added OK")

def expert_and_other_classes():
    vm=session(27)
    vm.execute('''
worn={[16]=1935,[5]=2041}
mockBags[0]={mockItem(776),mockItem(720)}
mockSavedAsIs=nil
login()
local S=DeltaSim
assert(S.display.current()=="expert" and S.facts.available())
local expert=tooltip(mockItem(720))
SlashCmdList.DELTASIM("");mockDrain(60000)
-- The nine tabs keep their level-60 gate. The tooltip carries the facts in both displays.
S.tab=7;S.loot.select(S.loot.bags[2]);mockDrain(60000)
assert(seen("Niveau 60 requis.") and expert:find("Statistiques supérieures",1,true) and engineCalls==0)
S.display.set("essential")
assert(tooltip(mockItem(720))==expert)
''')
    vm=display.session()
    vm.execute(SETUP)
    vm.execute(display.ROGUE_LOGIN+'''
local S=DeltaSim
assert(not S.facts.available() and S.loot.bags[1].result.facts==nil)
assert(tooltip(mockItem(2092))=="")
''')
    print("Expert display and level 60: unchanged gates, same facts in both displays OK")

CLASSES='''
local S,M=DeltaSim,DeltaSimProfiles
local F,V,L=S.facts,S.verdict,S.loot
assert(S.live.level==27 and F.available() and (S.ep~=nil)==(useEP==true) and engineCalls==0)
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
assert(bow.slot==18 and bow.status=="partial" and bow.direction=="gain" and V.label(bow)=="Statistiques supérieures")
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
            if ep:vm.execute('DeltaSimDB={characters={["Mock-1"]={useEP=true}},displayDefault="essential"}')
            vm.execute("login()")
            vm.execute(script,name=token+" facts")
            vm.execute('SlashCmdList.DELTASIM("");mockDrain(60000);DeltaSim.essential.navigate(2);mockDrain(60000)')
            cmds=display.checked_layout(vm,token+" level 27")
            assert not any("DPS" in (c.text or "") or " EP" in (c.text or "") for c in cmds if c.k=="label" and c.y>90),token
            # Level 60 brings back the simulation or the score of the class.
            vm.execute('''
mockLevel=60;mockEvent("PLAYER_LEVEL_UP",60);mockDrain(200000)
local S=DeltaSim
assert(S.live.level==60 and not S.facts.available())
for _,item in ipairs(S.loot.bags) do assert(not item.result or item.result.facts==nil,item.name) end
''')
        print(token,"level 27 in DPS and EP modes: ranged, two hands, mail and plate, then level 60 OK")

if __name__=="__main__":
    level_one()
    levels()
    details()
    level_up()
    to_sixty()
    expert_and_other_classes()
    classes()
    print("F5 and F6 item facts below level 60 OK")
