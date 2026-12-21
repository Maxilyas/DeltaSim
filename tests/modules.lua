local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local P,L,EP=S.planner,S.loot,S.class.ep
local hunter=token=="HUNTER"
assert(EP and S.class.key==token and S.unit=="DPS")
DeltaSimEngine.Run=function() error("Unexpected call to the rogue engine") end
function UnitName()return "Elara" end
local gear={[1]=18490,[2]=22403,[3]=8250,[5]=11726,[10]=15063,[13]=19120,[15]=8259,[16]=17068,[17]=hunter and 17075 or 1168,[18]=hunter and 18482 or 22401}
local ench={[15]=849,[18]=hunter and 664 or nil}
function GetInventoryItemID(unit,slot)return gear[slot] end
function GetInventoryItemLink(unit,slot)if gear[slot] then return mockItem(gear[slot],ench[slot]) end end
mockBags[0]={mockItem(12082),mockItem(11926),mockItem(11931),mockItem(15062),mockItem(17075)}
DeltaSimDB={talentString="legacy",characters={["Mock-1"]={useEP=true},["Mock-2"]={useEP=true},rogue={snapshot="untouched"}}}
mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
SlashCmdList.DELTASIM("")
local function finish()
 mockDrain(40000)
 assert(not S.busy and not P.running and not P.lastError and not S.lastDrawError,P.lastError or S.lastDrawError)
end
finish()
assert(S.live and S.auto.started and DeltaSimDB.talentString=="legacy" and DeltaSimDB.characters.rogue.snapshot=="untouched")
assert(not S.sheet.needsTalents and not next(S.sheet.poisons))
local function near(a,b)assert(math.abs(a-b)<.00001,tostring(a).." vs "..tostring(b)) end
for slot,id in pairs(gear) do assert(M.fits(db.items[id],slot),id) end
assert(not db.items[226828])
assert(M.fits(db.items[11931],16) and not M.fits(db.items[11931],17))
local function fits(eid,id)
 for _,e in ipairs(db.enchants) do if e.id==eid and M.enchantFits(e,db.items[id]) then return true end end
end
assert(fits(1904,11931) and not fits(1904,17068))
local a=M.copy(S.live)
assert(M.equip(a,16,11931) and not a.gear[17] and not a.ench[17])
assert(not M.canEquip(a.gear,17,gear[17]))
local first=EP.profile()
if hunter then
 assert(#S.class.profiles==3 and first.key=="Turret" and not db.items[1168] and not db.items[14624] and not db.items[22401])
 assert(M.fits(db.items[17068],17) and M.fits(db.items[13000],16) and fits(664,18482))
 local bow=db.items[18482]
 near(S.profile().stats.bow,((bow.low+bow.high)*.5+7)/bow.speed)
 near(first.weights.rap,.34)
else
 assert(#S.class.profiles==2 and first.key=="UnsealedWrath" and not db.items[18482] and not db.items[13000])
 assert(not M.fits(db.items[17068],17) and db.items[14624] and fits(1886,1168) and not fits(664,22401))
 near(first.weights.holy,1.59)
end
local v=L.parse(mockItem(12082))
L.calculate(v,60);finish()
local result=v.result
assert(result.best and result.best.score and not result.best.dps and not result.dps)
-- Wyrmhide's shared attack power and 15 hit rating vs 4 Agility and 15 Intellect.
local expected=hunter and (.34*12+15*1.32-4-15*.81) or (12+15*7.76-4*1.91-15*1.48)
near(result.best.delta,expected)
GameTooltip:hover(mockItem(12082));finish()
local text=GameTooltip:body()
assert(text:find("EP") and not text:find("DPS") and text:find("00ff00"),text)
GameTooltip:Hide()
local score=S.profile().score
L.pick=v;L.tryOn(result.best);finish()
near(S.profile().score-score,expected)
assert(gear[3]==8250 and S.sheet.gear[3]==12082)
S.restore();near(S.profile().score,score)
local two=L.parse(mockItem(11931));L.calculate(two,60);finish()
near(two.result.best.score,M.build(a).score)
local iso=L.parse(mockItem(8259,0));L.calculate(iso,60);finish()
assert(iso.result.best and iso.result.best.ench==849 and iso.result.best.delta==0)
mockStart(481,mockItem(12082),30);mockStep();mockFinish()
assert(L.active and L.active.item.result.best)
for _,c in ipairs(S.rollLayout(L.active)) do assert(not (c.text or ""):find("DPS")) end
mockEnd(481);finish()
P.open(1);P.query="12082";P.run();finish()
near(P.rows[1].value.delta,expected)
clickAt(300,78);assert(S.tab==2)
clickAt(130,286);finish()
assert(EP.profile()==S.class.profiles[2] and S.state.gearProfile==EP.profile().key)
local new=EP.profile()
local delta=hunter and (.39*12+15*1.43-4-15*.44) or (12+15*7.23-4*1.91-15*1.77)
P.open(1);P.query="12082";P.run();finish()
near(P.rows[1].value.delta,delta)
GameTooltip:hover(mockItem(12082));finish()
assert(GameTooltip:body():find(new.name,1,true),GameTooltip:body())
GameTooltip:Hide()
for mode=2,5 do
 if mode==4 then S.state.wishes={[17068]=true} end
 P.open(mode);finish()
 assert(#P.rows>0,tostring(mode))
 for _,c in ipairs(S.layout()) do
  local t=(c.text or "")..(c.tip or "")
  assert(not t:find("DPS") and not t:find("combats"),t)
 end
end
EP.select(first)
-- A physical equipment change must invalidate the old tooltip, including its sign.
gear[3]=12082
mockEvent("PLAYER_EQUIPMENT_CHANGED",3,true);finish()
GameTooltip:hover(mockItem(8250));finish()
assert(GameTooltip:body():find("ff3333"),GameTooltip:body())
GameTooltip:Hide()
gear[3]=8250;mockEvent("PLAYER_EQUIPMENT_CHANGED",3,true);finish()
local proc=L.parse(mockItem(10455));L.calculate(proc,60);finish()
assert(proc.result.best and proc.result.best.note)
local set=L.parse(mockItem(15062));L.calculate(set,60);finish()
assert(set.result.best and set.result.best.note)
local previous=S.state
EP.select(new);finish()
function UnitGUID()return "Mock-2" end
assert(S.read() and S.state~=previous and EP.profile()==first)
function UnitGUID()return "Mock-1" end
assert(S.read() and S.state==previous and EP.profile()==new)
EP.select(first)
S.tab=1;S.editSlot=nil;finish()

for _,slot in ipairs(M.slots) do
 for mode=1,3 do
  S.mode=mode;S.editSlot=true;S.slot=slot;S.tab=1;S.page=1;S.Draw()
  assert(not S.lastDrawError,S.lastDrawError)
  for _,cmd in ipairs(S.layout()) do
   if cmd.text then assert(not cmd.text:find("DPS") and not cmd.text:find("poison"),cmd.text) end
  end
 end
end
S.sheet.gear[15]=10108;S.mode=3;S.slot=15;S.Draw()
assert(not S.lastDrawError,S.lastDrawError)
clickAt(658,254)
assert(S.sheet.suffix[15])
assert(S.profile().score>0)
S.restore();S.Draw()
mockBags[6]={mockItem(12082)}
mockEvent("BANKFRAME_OPENED");mockDrain()
assert(#S.loot.bank==1 and S.loot.bank[1].result.best)
mockEvent("BANKFRAME_CLOSED");mockDrain()
assert(not S.loot.bankOpen)
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");assert(not S.frame:IsShown())
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");mockDrain()
SlashCmdList.DELTASIM("")
print(token,"17 slots x 3 modes + suffix, bank and combat passed")
