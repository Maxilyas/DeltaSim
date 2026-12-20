local S,M,E=RogueSim,RogueSimProfiles,RogueSimEngine
local P,A,L,I=S.planner,S.auto,S.loot,S.insights
local b=M.preset(3,true)
assert(M.equip(b,10,226828) and M.equip(b,7,226827))
b.ench[10]=8206;b.ench[7]=1508;b.ench[15]=nil
function GetInventoryItemID(unit,slot) return b.gear[slot] end
function GetInventoryItemLink(unit,slot) if b.gear[slot] then return mockItem(b.gear[slot],b.ench[slot]) end end
mockBags[0]={mockItem(15063,931),mockItem(15062),mockItem(280212),mockItem(12590),mockItem(17068)}
mockBags[6]={mockItem(18821),mockItem(19120)}
mockEvent("ADDON_LOADED","RogueSim")
local d=RogueSimDB
d.duration=15;d.durationVariation=0;d.iterations=18
d.talentString=RogueSimPresets[3].code
mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
local function finish()
 local steps=mockDrain(40000)
 assert(not P.lastError and not S.lastDrawError and not P.running,P.lastError or S.lastDrawError)
 return steps
end
local function reset(mode)
 P.open(mode)
 assert(S.tab==8 and S.frame:IsShown() and P.running)
end
local function find(id,slot)
 for _,q in ipairs(P.rows) do if q.v.id==id and (not slot or q.slot==slot) then return q end end
end
local worn=M.copy(S.live)
-- The winning pair is scored as a single gear set with both original enchants, and
-- marked as such when hovering either component. No action may touch the real gear.
reset(2);finish()
local pair
local seen={}
for _,q in ipairs(P.rows) do
 assert(not seen[q.key] and q.slot~=q.second);seen[q.key]=true
 if q.v.id==15063 and q.other.id==15062 then pair=q end
end
assert(pair and pair.value.solo1 and pair.value.solo2 and #pair.value.sets>=2)
assert(pair.applied==8206 and pair.applied2==1508)
local tested=L.baseline()
assert(M.equip(tested,10,15063) and M.equip(tested,7,15062))
local direct=E.Run(M.build(tested,d),pair.value.n,S.seed)
assert(math.abs(direct.dps-pair.value.dps)<1e-8)
assert(S.same(S.live,worn))
P.try(pair);finish()
assert(S.sheet.gear[10]==15063 and S.sheet.gear[7]==15062 and S.sheet.ench[10]==8206 and S.sheet.ench[7]==1508)
assert(S.same(S.live,worn))
S.undo();finish()
assert(S.sheet.gear[10]==226828)
mockBags[0][1],mockBags[0][2]=mockBags[0][2],mockBags[0][1]
reset(2);finish()
local flipped=false
for _,q in ipairs(P.rows) do
 if q.key==pair.key then
  assert(q.slot==pair.second and q.value.solo1==pair.value.solo2 and q.value.solo2==pair.value.solo1)
  flipped=true
 end
end
assert(flipped)
mockBags[0][1],mockBags[0][2]=mockBags[0][2],mockBags[0][1]
mockEvent("BAG_UPDATE_DELAYED");finish()
mockEvent("BANKFRAME_OPENED");finish()
P.open(2,L.bags[3]);finish()
assert(#P.rows>0)
for _,q in ipairs(P.rows) do
 assert(q.v.id==280212 or q.other.id==280212)
 assert(q.v.where~=q.other.where)
end
assert(find(280212))
mockEvent("BANKFRAME_CLOSED");finish()
assert(#L.bank==0)
for _,q in ipairs(P.rows) do assert(q.v.id~=18821 and q.other.id~=18821) end
-- Native tooltip compatibility including marked links, Shift and the fallback
-- when AtlasLoot provides only the ID. No controls are attached to a loot roll.
local shift=false
function IsShiftKeyDown()return shift end
I.toggle(15063)
local tip=GameTooltip
tip:hover(mockBags[0][1]);finish()
assert(tip:body():find("Favori") and tip:body():find("DPS"),tip:body())
tip:AddLine("Auctionator price")
local priceLine=tip:NumLines()
local compact=tip:body()
shift=true;mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",1)
-- An already simulated pair with a gain takes the place of the suggestion; which one shows depends on the draw.
assert(#tip:body()>#compact and tip:body():find(" PA") and (tip:body():find("Duo à tester") or tip:body():find("Duo avec ")),tip:body())
shift=false;mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",0)
assert(tip:body():sub(1,#compact)==compact)
shift=true;mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",1)
assert(tip:GetLeftLine(priceLine):GetText()=="Auctionator price" and tip:body():find(" PA"))
shift=false;mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",0)
assert(tip:GetLeftLine(priceLine):GetText()=="Auctionator price")
tip:Hide()
AtlasLootTooltip=mockExternalTip()
AtlasLootTooltip:AddLine("Native item");AtlasLootTooltip:AddLine("Other addon")
AtlasLootTooltip.data={id=15063};mockItemTooltip(AtlasLootTooltip,AtlasLootTooltip.data)
assert(AtlasLootTooltip:body():find("Favori"))
AtlasLootTooltip:Hide()
-- Price the actual application materials. Never use a formula's vendor price.
local calls={}
Auctionator={API={v1={GetAuctionPriceByItemID=function(caller,id)
 assert(caller=="RogueSim" and id~=16252);calls[id]=true
 return id==14344 and 10000 or id==12811 and 30000 or 5000
end}}}
local price=I.cost(M.enchant(b,16));assert(price==10 and calls[14344] and calls[12811])
local quote=Auctionator.API.v1.GetAuctionPriceByItemID
Auctionator.API.v1.GetAuctionPriceByItemID=function(_,id) if id==14344 then return 10000 end end
assert(not I.cost(M.enchant(b,16)))
Auctionator.API.v1.GetAuctionPriceByItemID=quote
reset(3);P.slot=15;P.run();finish()
assert(#P.rows==1)
local best=P.rows[1]
assert(best.ench and best.slot==15 and not best.prior and best.cost and best.value.delta>0)
local old=S.sheet.gear[15]
P.try(best);finish()
assert(S.sheet.gear[15]==old and S.sheet.ench[15]==best.ench.id and not S.live.ench[15])
S.undo();finish()
-- Sources, acquisition filters, favorites, grouping, exact lookup and drill-down.
I.toggle(17068);I.toggle(11815)
SlashCmdList.ROGUESIM("favoris");finish()
assert(#P.rows==3 and find(17068) and find(11815))
reset(1);P.source=4;P.slot=10;P.query="15063";P.run();finish()
assert(#P.rows==1 and P.rows[1].v.id==15063 and P.rows[1].v.owned)
P.availability=1;P.run();finish();assert(#P.rows==0)
P.availability=2;P.run();finish();assert(#P.rows==1)
reset(1);P.query="12082";P.run();finish()
local shoulders=assert(find(12082,3))
assert(table.concat(shoulders.value.details," "):find("18 PA") and table.concat(shoulders.value.details," "):find("inactif"))
reset(5);P.zone=2159;P.query="17068";P.run();finish()
assert(#P.rows==1 and P.rows[1].area==2159 and P.rows[1].v.id==17068)
clickAt(320,245);finish();assert(P.mode==1 and P.zone==2159)
local q=find(17068,16);assert(q)
P.run(q);finish();assert(q.value.n==1000)
local _,cases=L.plan(L.parse(mockItem(17068)))
assert(math.abs(E.Run(cases[2],1000,S.seed).dps-q.value.dps)<1e-8)
-- Verify availability of new session snapshots, including disjoint contexts.
mockEvent("PLAYER_LOGOUT")
local saved=assert(S.state.plannerMemo)
assert(saved.results[q.key] and saved.results[q.key].n==1000)
assert(S.state.lootMemo and S.state.lootMemo.rows[L.bags[1].key])
P.cache={};P.context=nil;P.restore()
assert(P.cache[q.key].n==1000)
local log,show={},print
print=function(text) log[#log+1]=text end
function GetInstanceInfo()return "Onyxia's Lair" end
mockEvent("ZONE_CHANGED_NEW_AREA")
local n=#log;mockEvent("ZONE_CHANGED_NEW_AREA")
assert(n>=1 and #log==n and log[1]:find("favori"))
mockStart(561,mockItem(17068),30);mockStep();mockFinish()
assert(#log>n and log[n+1]:find("Favori dans le butin"))
mockEnd(561);finish()
print=show
-- The engine must never interleave unfinished loot, automatic, or planner iterations.
reset(1);P.deep=true;P.run()
for i=1,10 do advance() end
assert(P.running)
tip:hover(mockItem(23041),"GetHyperlink")
for i=1,6000 do
 advance()
 if tip:body():find("DPS") then break end
end
assert(tip:body():find("DPS") and P.running);tip:Hide()
mockStart(562,mockItem(21180),30);mockStep()
assert(not P.running and L.active);mockFinish();mockEnd(562);finish()
reset(1);advance();mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");advance()
assert(not P.running and not S.frame:IsShown())
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");finish()
-- Scenario values, invalidation of the persistent cache, and known/unknown target armor.
I.preset(2);assert(d.duration==45 and d.target.level==62 and d.durationVariation==0)
assert(not P.context and not next(P.cache))
S.state.plannerMemo=saved;P.restore();assert(not P.context)
I.preset(3);assert(d.duration==15 and d.target.level==60)
I.preset(4);assert(d.duration==30 and d.target.level==63)
I.preset(1);assert(d.duration==180 and d.durationVariation==5 and d.target.level==63)
d.followTarget=true;d.manualArmor=2641
local boss=10184
function UnitGUID(unit) return unit=="target" and ("Creature-0-1-2-3-"..boss.."-ABC") or "Mock-1" end
function UnitCreatureType()return "Demon" end
function UnitLevel(unit) return unit=="target" and 62 or 60 end
mockEvent("PLAYER_TARGET_CHANGED")
assert(d.target.mob==3 and d.target.armor==3731)
boss=123456;mockEvent("PLAYER_TARGET_CHANGED")
assert(d.target.mob==2 and d.target.armor==2641 and d.target.level==62)
local a={target={level=63},mh={skill=0},hit=8};local z=M.copy(a);z.hit=6.5
assert(E.SpecialMiss(a,"mh")==0 and math.abs(E.SpecialMiss(z,"mh")-1.5)<.00001)
assert(I.explain(a,z,8259,8250)[2]:find("Seuil perdu"))
assert(not P.lastError and not S.lastDrawError and not A.lastError)
print("Planner: two-slot swaps, synergies, bank, sources, costs, native details, favorites, precision, combat, seed and targets OK")
