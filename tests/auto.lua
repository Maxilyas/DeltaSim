local S,L,E=DeltaSim,DeltaSim.loot,DeltaSimEngine
local A=S.auto
local tip=GameTooltip
local function has(str) return tip:body():find(str,1,true) end
assert(not S.frame and not S.live)
mockEvent("ADDON_LOADED","DeltaSim")
assert(DeltaSimDB.lootAuto)
DeltaSimDB.talentString=DeltaSimPresets[3].code
DeltaSimDB.duration=24
local base=mockBags[0]
local weapon,ring,helm=base[1],base[2],base[3]
mockBags[0]={weapon,ring,helm,weapon,mockItem(17068,1900),mockItem(15603,0,-12718),mockItem(15603),mockItem(12217)}
mockBags[6]={mockItem(19120),ring};mockBags[15]={mockItem(19289)}
local original=E.RunIteration
local n=0
E.RunIteration=function(c)n=n+1;return original(c) end
mockEvent("PLAYER_ENTERING_WORLD")
mockStep()
assert(not S.frame and not S.busy)
tip:hover(helm)
assert(has("Calcul en cours") and tip:NumLines()==4)
mockItemTooltip(tip,tip.data)
assert(tip:NumLines()==4)
local preview
for i=1,3500 do
 advance()
 assert(not A.lastError,A.lastError);assert(not A.lastTipError,A.lastTipError)
 if has("Estimation") then preview=true end
 if has("60 combats") then break end
end
assert(has("60 combats") and has("Tête") and has("DPS") and preview,tip:body())
assert(has("Perdu") and has("Darkmantle 4 → 3") and has("Regain d’énergie"),tip:body())
assert(not S.frame and not S.busy and not L.bags[1].result)
mockDrain()
assert(A.done==5 and A.total==5 and #L.bags==7 and #L.bank==0)
assert(L.bags[1].result==L.bags[4].result and L.bags[1].result==L.bags[5].result)
assert(L.bags[6].result.best and L.bags[7].result.error)
assert(not S.results and not S.previous and S.live.gear[16]==S.sheet.gear[16])
local calls=n
tip:hover(weapon)
assert(has("Main droite") and has("Main gauche") and has("±") and tip:NumLines()==6 and has("Crusader"),tip:body())
local predicted=tip:body()
tip:hover(nil,"GetBagItem",{0,1});assert(tip:body()==predicted)
mockRolls[508]={link=weapon,ends=mockTime+25}
tip:hover(nil,"GetLootRollItem",{508});assert(tip:body()==predicted)
mockRolls[508]=nil
tip:hover(weapon,"GetLootRollItem")
assert(tip:body()==predicted)
-- A brief hover followed by a rescan must not start a precision pass.
tip:Hide()
mockEvent("BAG_UPDATE_DELAYED");mockDrain()
assert(n==calls)
local liveResult=L.bags[1].result
-- Force both directions for one item. Confidence and preview status must not invert the colors.
do
 local r=liveResult
 local rows,best,preview,notes=r.rows,r.best,r.preview,r.notes
 local tab,pick=S.tab,L.pick
 local function label(view,part,color)
  for _,v in ipairs(view) do
   if v.k=="label" and v.text:find(part,1,true) and v.color==color then return true end
  end
  error("Missing label "..part.." in "..color)
 end
 r.rows=DeltaSimProfiles.copy(rows)
 local up,down=r.rows[1],r.rows[2]
 up.delta,up.margin,up.percent=3.5,5,0.35
 down.delta,down.margin,down.percent=-8,2,-0.8
 r.best,r.notes,r.preview=up,{},false
 tip:hover(weapon)
 assert(has("|cff00ff00+3,5 DPS|r") and has("|cffff3333-8,0 DPS|r") and has("± 5,0   Écart incertain") and not has("± 2,0   Écart incertain"),tip:body())
 S.tab,L.pick=7,L.bags[1]
 local view=S.layout()
 label(view,"+3.5 DPS","00ff00")
 label(view,"-8.0 ± 2.0 DPS","ff3333")
 label(view,"Écart incertain","B3A3FF")
 local roll=S.rollLayout({item=L.pick,seconds=25})
 -- The loot window colours the answer: a gain its margin can cancel is amber, never green.
 local tone=S.native.tone
 label(roll,"+3,5",tone.same);label(roll,"Trop proche",tone.same);label(roll,"Écart incertain, à 5 DPS près",S.native.dim)
 label(roll,"+3,5 ± 5 DPS",tone.same);label(roll,"-8 ± 2 DPS",tone.down)
 r.preview=true
 tip:hover(weapon)
 assert(has("Estimation") and has("|cff00ff00+3,5 DPS|r") and has("|cffff3333-8,0 DPS|r"))
 r.preview=false
 r.notes={"Limite"}
 tip:hover(weapon)
 assert(has("Calcul partiel") and has("|cff00ff00+3,5 DPS|r") and has("|cffff3333-8,0 DPS|r"))
 r.notes={}
 up.delta,up.margin,down.delta=0,0,-0.01
 tip:hover(weapon)
 assert(has("|cff9cb2caDPS identique|r") and has("|cff9cb2ca0,0 DPS|r"),tip:body())
 r.rows,r.best,r.preview,r.notes=rows,best,preview,notes
 S.tab,L.pick=tab,pick
 tip:hover(weapon)
 assert(tip:body()==predicted)
end
local _,prepared=L.plan(L.bags[1])
local raw=E.Run(prepared[1],60,S.seed)
for _,row in ipairs(liveResult.rows) do
 local ref=E.Run(prepared[row.index],60,S.seed)
 local delta,margin=S.pairedDiff(raw.samples,ref.samples)
 assert(ref.dps==row.dps and math.abs(row.delta-delta)<1e-8 and row.margin>=margin)
end
-- A sustained hover on this noisy two-hand comparison should reuse all 60
-- iterations and keep the result for the next appearance of the same item.
calls=n
mockDrain()
liveResult=L.bags[1].result
assert(liveResult.n==1000 and has("1000 combats"),tip:body())
assert(n-calls>=2*(1000-60) and n-calls<=3*(1000-60),n-calls)
for _,row in ipairs(liveResult.rows) do
 local ref=E.Run(prepared[row.index],1000,S.seed)
 assert(math.abs(ref.dps-row.dps)<1e-8)
end
predicted=tip:body()
calls=n
local trial=DeltaSimProfiles.copy(S.sheet)
assert(DeltaSimProfiles.equip(trial,16,19019))
S.replace(trial);mockDrain()
assert(L.bags[1].result==liveResult and n==calls)
S.undo();mockDrain()
-- Bank contents are loaded only while open. Both personal and account tabs are covered.
mockEvent("BANKFRAME_OPENED");mockDrain()
assert(#L.bank==3 and A.total==7 and A.done==7)
assert(L.bank[2].result==L.bags[2].result)
tip:hover(mockBags[15][1])
assert(has("Bijou 1") and has("Bijou 2") and has("DPS"))
mockBags[6][1]=mockItem(18821);mockEvent("PLAYERBANKSLOTS_CHANGED",1);mockDrain()
assert(L.bank[1].id==18821 and L.bank[1].result.n==60)
mockEvent("BANKFRAME_CLOSED");mockDrain()
assert(#L.bank==0 and A.total==5)
-- A hover outside the inventory is computed without opening the simulator.
tip:hover(mockItem(19019),"GetLootItem")
assert(has("Calcul en cours"))
mockDrain()
assert(has("DPS") and not S.frame and not S.busy)
assert(has("Crusader"),tip:body())
tip:hover(mockItem(18814),"GetLootItem")
tip.lines[3]:SetText("Another addon replaced this line")
mockDrain()
assert(tip.lines[3].text=="Another addon replaced this line")
tip:hover(mockItem(12590,2564),"GetHyperlink")
mockStep()
tip:hover(mockItem(12217))
mockDrain()
assert(tip:body()=="" and tip:NumLines()==2)
tip:hover(mockItem(19019),"GetInventoryItem",{"player",16})
assert(tip:body()=="")
tip.owner.deltaSimButton=true;tip:hover(weapon);assert(tip:body()=="");tip.owner.deltaSimButton=nil
tip.forbidden=true;tip:hover(weapon);assert(tip:body()=="");tip.forbidden=nil
local shopping=mockExternalTip();shopping:hover(ring);assert(shopping:body()=="")
ItemRefTooltip:hover(weapon,"GetHyperlink");assert(ItemRefTooltip:body()==predicted)
-- Refresh an already visible tooltip on a settings or real equipment change.
tip:hover(weapon);local old=L.bags[1].result
DeltaSimDB.target.armor=2600;S.changed()
assert(has("Calcul en cours"))
mockDrain()
assert(L.bags[1].result~=old and has(L.bags[1].result.n.." combats"))
local readID,readLink=GetInventoryItemID,GetInventoryItemLink
GetInventoryItemID=function(u,k)if k==16 then return 17068 end;return readID(u,k) end
GetInventoryItemLink=function(u,k)if k==16 then return weapon end;return readLink(u,k) end
mockEvent("PLAYER_EQUIPMENT_CHANGED",16)
assert(not L.bags[1].result)
mockDrain()
assert(S.live.gear[16]==17068 and has("DPS identique"),tip:body())
GetInventoryItemID,GetInventoryItemLink=readID,readLink
mockEvent("PLAYER_EQUIPMENT_CHANGED",16)
-- Control priority. Hit the foreground button in the middle of background work.
for i=1,25 do advance() end
S.simulate(false,true,true)
assert(S.busy)
tip:hover(ring)
mockFinish()
local direct=E.Run(S.profile(),DeltaSimDB.iterations,S.seed)
assert(S.results and S.results.dps==direct.dps)
do
 local r,tab=S.results,S.tab
 local delta,margin=r.delta,r.margin
 r.delta,r.margin=-5,10
 for i=1,2 do
  S.tab=i
  local found=false
  for _,v in ipairs(S.layout()) do
   if v.text=="-5.0 DPS" and v.color=="ff3333" then found=true end
  end
  assert(found,"Missing negative DPS on tab "..i)
 end
 S.tab,r.delta,r.margin=tab,delta,margin
end
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED")
local paused=n
tip:hover(ring);assert(tip:body()=="")
mockStep()
assert(n==paused and not S.busy)
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");mockDrain()
assert(A.total>0 and A.done==A.total)
-- A loot roll can preempt the automatic queue without interleaving random streams.
S.newSeed()
for i=1,35 do advance() end
mockStart(102,mockItem(19019),20);mockStep()
assert(L.active and S.rollFrame:IsShown());mockFinish()
local result=L.active.item.result
local _,profiles=L.plan(L.active.item)
for _,row in ipairs(result.rows) do
 if row.index then assert(E.Run(profiles[row.index],60,S.seed).dps==row.dps) end
end
mockEnd(102);mockDrain()
assert(A.total==A.done and not S.busy)
-- Toggling never disables manual comparison.
SlashCmdList.DELTASIM("sacs")
clickAt(504,592);assert(not DeltaSimDB.lootAuto)
tip:hover(weapon);assert(tip:body()=="")
mockEvent("BANKFRAME_OPENED");SlashCmdList.DELTASIM("banque");mockDrain()
assert(L.source==3 and #L.bank==3)
mockEvent("BANKFRAME_CLOSED");SlashCmdList.DELTASIM("sacs")
local stop=n
mockEvent("BAG_UPDATE_DELAYED");mockStep()
assert(n==stop)
clickAt(135,230);mockFinish();assert(L.pick.result.best)
SlashCmdList.DELTASIM("auto on");mockDrain()
assert(DeltaSimDB.lootAuto)
tip:hover(weapon);assert(has("DPS"))
SlashCmdList.DELTASIM("auto off");assert(not has("DeltaSim"))
assert(not S.lastDrawError and not A.lastError and not A.lastTipError and not advance())
E.RunIteration=original
print("Auto mode: cold login, native tooltip refresh, deduplication, bank, loot, changes, foreground priority, combat pause, opt-out OK")
