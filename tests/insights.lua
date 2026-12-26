-- What surrounds a comparison: prices, followed pieces, alerts, known fights and the followed target.
local S,M,E,D=DeltaSim,DeltaSimProfiles,DeltaSimEngine,DeltaSimSources
local L,I,P,T=S.loot,S.insights,S.planner,S.texts
local b=M.preset(3,true)
assert(M.equip(b,10,226828) and M.equip(b,7,226827))
b.ench[10]=8206;b.ench[7]=1508;b.ench[15]=nil
function GetInventoryItemID(unit,slot) return b.gear[slot] end
function GetInventoryItemLink(unit,slot) if b.gear[slot] then return mockItem(b.gear[slot],b.ench[slot]) end end
mockBags[0]={mockItem(15063,931),mockItem(15062),mockItem(280212),mockItem(12590),mockItem(17068)}
mockEvent("ADDON_LOADED","DeltaSim")
local d=DeltaSimDB
d.duration=15;d.durationVariation=0;d.iterations=18
d.talentString=DeltaSimPresets[3].code
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
-- A followed piece says so on every tooltip, also on the one of AtlasLoot that only gives a number.
-- The price that another addon wrote below stays in its place when Shift adds and removes the details.
local shift=false
function IsShiftKeyDown()return shift end
I.toggle(15063)
local tip=GameTooltip
tip:hover(mockBags[0][1]);mockDrain(60000)
assert(tip:body():find(T["tip.favorite"],1,true) and tip:body():find("DPS"),tip:body())
tip:AddLine("Auctionator price")
local priceLine=tip:NumLines()
local compact=tip:body()
for i=1,2 do
 shift=true;mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",1)
 assert(#tip:body()>#compact and tip:body():find(" PA") and tip:GetLeftLine(priceLine):GetText()=="Auctionator price",tip:body())
 shift=false;mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",0)
 assert(tip:body():sub(1,#compact)==compact and tip:GetLeftLine(priceLine):GetText()=="Auctionator price")
end
tip:Hide()
AtlasLootTooltip=mockExternalTip()
AtlasLootTooltip:AddLine("Native item");AtlasLootTooltip:AddLine("Other addon")
AtlasLootTooltip.data={id=15063};mockItemTooltip(AtlasLootTooltip,AtlasLootTooltip.data)
assert(AtlasLootTooltip:body():find(T["tip.favorite"],1,true));AtlasLootTooltip:Hide()
-- Two recipes that give the same bonus keep their own materials, their own icon and their own phase. One
-- missing price: no price at all.
local same={}
for _,e in ipairs(DeltaSimCatalog.enchants) do
 assert(e.apply and e.apply>0 and e.phase and e.icon)
 if e.id==2564 then same[e.apply]=e end
end
assert(same[25080].phase==D.release.unknown and same[23800].phase==1)
C_TradeSkillUI={GetRecipeSchematic=function(id) return {reagentSlotSchematics={{required=true,quantityRequired=2,reagents={{itemID=id==25080 and 14344 or 12811}}}}} end}
Auctionator={API={v1={GetAuctionPriceByItemID=function(caller,id) assert(caller=="DeltaSim");return id==14344 and 10000 or nil end}}}
assert(I.cost(same[25080])==2 and not I.cost(same[23800]))
Auctionator.API.v1.GetAuctionPriceByItemID=function(_,id) return id==14344 and 10000 or 30000 end
do
 -- A piece has the price of its own tooltip, asked by its link. By its number when the link is not there yet, or is not known.
 local v1,items=Auctionator.API.v1,C_Item
 local ask=v1.GetAuctionPriceByItemID
 v1.GetAuctionPriceByItemID=function(_,id) return id==2244 and 980000 or ask(_,id) end
 v1.GetAuctionPriceByItemLink=function(caller,link) assert(caller=="DeltaSim" and link:find("item:2244",1,true));return 858898 end
 v1.GetAuctionAgeByItemLink=function() return 1 end
 C_Item=setmetatable({GetItemInfo=function(id) if id==2244 then return "Krol Blade","|Hitem:2244::::::::60:::::|h[Krol Blade]|h" end end},{__index=items})
 assert(math.abs(S.insights.price(2244,true)-85.8898)<1e-9 and S.insights.price(2245,true)==3)
 v1.GetAuctionAgeByItemLink=function() return 9 end;assert(S.insights.price(2244,true)==nil)
 v1.GetAuctionAgeByItemLink,v1.GetAuctionPriceByItemLink=nil,nil;assert(S.insights.price(2244,true)==98)
 C_Item,v1.GetAuctionPriceByItemID=items,ask
end
assert(I.cost(same[25080])==2 and I.cost(same[23800])==6)
Auctionator,C_TradeSkillUI=nil,nil
-- A tooltip goes to the line between two facts, never after a point, and a color goes on with the next line.
assert(S.parted("+27 DPS   ·   ± 3,3 à 95 %   ·   200 combats simulés\ncourt   ·   ici",14)=="+27 DPS   ·   ± 3,3 à 95 %\n200 combats simulés\ncourt   ·   ici")
assert(S.parted("|cff9cb2caInactif   ·   à 3 pièces   ·   Chance de récupérer 20 points d’énergie|r",14)=="|cff9cb2caInactif   ·   à 3 pièces|r\n|cff9cb2caChance de récupérer 20 points d’énergie|r")
-- The place of a followed piece is announced once, and the piece itself when it drops.
I.toggle(17068);I.toggle(11815)
local count=#printed
function GetInstanceInfo()return "Onyxia's Lair" end
mockEvent("ZONE_CHANGED_NEW_AREA")
local n=#printed;mockEvent("ZONE_CHANGED_NEW_AREA")
assert(n>count and #printed==n and printed[count+1]:find("suivie",1,true),printed[count+1])
mockStart(561,mockItem(17068),30);mockStep();mockFinish()
assert(#printed>n and printed[n+1]:find("Pièce suivie dans le butin",1,true))
mockEnd(561);mockDrain(60000)
-- The four known fights set the length and the level of the target, and forget what was measured in another one.
local before=S.auto.inputs()
-- Alone, the creature faces the player.
for _,q in ipairs({{2,45,62},{3,15,60,true},{4,30,63},{1,180,63}}) do
 I.preset(q[1]);assert(d.duration==q[2] and d.target.level==q[3] and d.durationVariation==5 and d.target.front==q[4])
 assert(not S.same(before,S.auto.inputs()));before=S.auto.inputs()
end
-- The target of the player: type and armor of a known boss, the armor chosen by the player for the others.
d.followTarget=true;d.manualArmor=2641
local boss=10184
function UnitGUID(unit) return unit=="target" and ("Creature-0-1-2-3-"..boss.."-ABC") or "Mock-1" end
function UnitCreatureType()return "Demon" end
function UnitLevel(unit) return unit=="target" and 62 or 60 end
mockEvent("PLAYER_TARGET_CHANGED")
assert(d.target.mob==3 and d.target.armor==3731)
boss=123456;mockEvent("PLAYER_TARGET_CHANGED")
assert(d.target.mob==2 and d.target.armor==2641 and d.target.level==62)
-- The number that the client gives after the name: the same in every language, and not the order of the reference.
for number,mob in pairs({[1]=1,[2]=3,[3]=2,[4]=4,[5]=5,[6]=8,[7]=6,[9]=7}) do
 function UnitCreatureType()return "Wildtier",number end
 mockEvent("PLAYER_TARGET_CHANGED");assert(d.target.mob==mob,number)
end
function UnitCreatureType()return "Demon" end
-- The threshold where special attacks stop missing is named when a piece loses it.
local a={target={level=63},mh={skill=0},hit=8};local z=M.copy(a);z.hit=6.5
assert(E.SpecialMiss(a,"mh")==0 and math.abs(E.SpecialMiss(z,"mh")-1.5)<.00001)
assert(I.explain(a,z,8259,8250)[2]:find("Techniques de nouveau ratées en main droite : 1,5 %",1,true))
mockDrain(60000);assert(not S.auto.lastError and not S.auto.lastTipError and not S.lastDrawError)
echo("Prices, followed pieces, alerts, known fights and the followed target OK")
