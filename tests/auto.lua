local S,L,E=DeltaSim,DeltaSim.loot,DeltaSimEngine
local A=S.auto
local tip=GameTooltip
-- What each statistic is worth asks for fights of its own: tests/shares.py counts them.
S.shares.mute=true
local function has(str) return tip:body():find(str,1,true) end
-- The tooltip never says how many fights: the answer that it shows does.
local function fights(link) return S.verdict.current(L.parse(link)).samples end
-- Two places: the picture of the piece worn in each of them, in front of its answer.
local function hands(first)
 for slot=first or 16,(first or 16)+1 do if not tip:body():lower():find("icons\\"..DeltaSimCatalog.items[S.live.gear[slot]].icon:lower()..":",1,true) then return false end end
 return true
end
assert(not S.frame and not S.live)
mockEvent("ADDON_LOADED","DeltaSim")
assert(DeltaSimDB.lootAuto and not DeltaSimDB.detailed)
-- The numbers, the enchants and the reasons, without holding Shift.
DeltaSimDB.detailed=true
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
-- The answer keeps its places while it is computed.
assert(has("Calcul en cours") and tip:NumLines()==6)
mockItemTooltip(tip,tip.data)
assert(tip:NumLines()==6)
local preview
for i=1,3500 do
 advance()
 assert(not A.lastError,A.lastError);assert(not A.lastTipError,A.lastTipError)
 if has("Estimation en cours") then preview=true end
 if fights(helm)==60 then break end
end
assert(fights(helm)==60 and has("Mieux") and has("± ") and has("DPS") and preview,tip:body())
assert(has("Perdu") and has("Darkmantle (4)") and has("Regain d’énergie"),tip:body())
assert(not S.frame and not S.busy and not L.bags[1].result)
mockDrain()
assert(A.done==5 and A.total==5 and #L.bags==7 and #L.bank==0)
assert(L.bags[1].result==L.bags[4].result and L.bags[1].result==L.bags[5].result)
assert(L.bags[6].result.best and L.bags[7].result.error)
assert(not S.results and #S.past==0 and S.live.gear[16]==S.sheet.gear[16])
local calls=n
-- Sixty fights, or twenty-four that nothing can turn round.
local function answered(r) return r.n>=60 or r.n==24 and r.fast and (r.best.delta>1.5*r.best.margin or r.best.delta<-1.5*r.best.margin) end
for _,list in ipairs({L.bags,L.bank}) do for _,v in ipairs(list) do assert(v.result.error or #v.result.rows==0 or answered(v.result),v.name) end end
tip:hover(weapon)
assert(hands() and has("± ") and fights(weapon)==L.bags[1].result.n and has("Crusader") and not has("combats") and not has("près"),tip:body())
-- Without the details: a line, the answer, its gauge, its precision and the other hand.
do
 local long=tip:body()
 DeltaSimDB.detailed=nil;A.refresh()
 local body=tip:body():gsub("\n+$","")
 assert(select(2,body:gsub("\n",""))==4 and not has("±") and not has("combats") and not has("Crusader") and hands(),body)
 DeltaSimDB.detailed=true;A.refresh();assert(tip:body()==long)
end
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
 local rows,best,preview,notes,fought=r.rows,r.best,r.preview,r.notes,r.n
 local tone=S.native.tone
 local function label(view,part,color)
  for _,v in ipairs(view) do
   if v.k=="label" and v.text:find(part,1,true) and v.color==color then return true end
  end
  error("Missing label "..part.." in "..color)
 end
 local function number(text,face) return "|cff"..tone[face]..text.." DPS|r" end
 -- The answer is written by hand here, without a word to its tooltip: its sentences hold for a second (Auto.lua).
 local function again() mockTime=mockTime+1;tip:hover(weapon) end
 r.rows=DeltaSimProfiles.copy(rows)
 local up,down=r.rows[1],r.rows[2]
 up.delta,up.margin,up.percent=3.5,5,0.35
 down.delta,down.margin,down.percent=-8,2,-0.8
 r.best,r.notes,r.preview,r.n=up,{},false,60
 again()
 -- A gain that its margin can cancel is amber, a loss outside its margin is red. Neither is green.
 assert(has(number("+3,5","same")) and has(number("-8,0","down")) and has("Trop proche") and has("Moins bien") and has("± 5 DPS") and has("± 2 DPS") and not has(number("+3,5","up")),tip:body())
 local roll=S.rollLayout({item=L.bags[1],seconds=25})
 label(roll,"+3,5",tone.same);label(roll,"Trop proche",tone.same);label(roll,"Écart incertain, à 5 DPS près",S.native.dim)
 label(roll,"+3,5 ± 5 DPS",tone.same);label(roll,"-8 ± 2 DPS",tone.down)
 r.preview=true
 again()
 assert(has("Estimation en cours") and has(number("+3,5","same")) and has(number("-8,0","down")),tip:body())
 r.preview=false
 r.notes={"Limite"}
 again()
 -- An answer with a limit is never a yes or a no, whatever the size of its number.
 assert(has("À vérifier") and has("Limite") and has(number("+3,5","same")) and has(number("-8,0","same")) and not has("Mieux") and not has("Moins bien"),tip:body())
 r.notes={}
 up.delta,up.margin,down.delta=0,0,-0.01
 again()
 assert(has("Pareil") and has("Aucun écart de DPS") and has(number("0,0","same")),tip:body())
 r.rows,r.best,r.preview,r.notes,r.n=rows,best,preview,notes,fought
 again()
 assert(tip:body()==predicted)
end
local _,prepared=L.plan(L.bags[1])
local first=liveResult.n
local raw=E.Run(prepared[1],first,S.seed)
for _,row in ipairs(liveResult.rows) do
 local ref=E.Run(prepared[row.index],first,S.seed)
 local delta,margin=S.pairedDiff(raw.samples,ref.samples)
 assert(ref.dps==row.dps and math.abs(row.delta-delta)<1e-8 and row.margin>=margin)
end
-- A sustained hover on this noisy two-hand comparison should reuse all these
-- iterations and keep the result for the next appearance of the same item.
calls=n
mockDrain()
liveResult=L.bags[1].result
assert(liveResult.n==600 and fights(weapon)==600,tip:body())
assert(n-calls>=2*(600-first) and n-calls<=3*(600-first),n-calls)
for _,row in ipairs(liveResult.rows) do
 local ref=E.Run(prepared[row.index],600,S.seed)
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
assert(hands(13) and has("DPS"),tip:body())
mockBags[6][1]=mockItem(18821);mockEvent("PLAYERBANKSLOTS_CHANGED",1);mockDrain()
assert(L.bank[1].id==18821 and answered(L.bank[1].result))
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
-- What another player wears is a piece like any other, in his window as by its link.
tip:hover(weapon,"GetInventoryItem",{"target",16});assert(tip:body()==predicted,tip:body())
tip.owner.deltaSimButton=true;tip:hover(weapon);assert(tip:body()=="");tip.owner.deltaSimButton=nil
tip.forbidden=true;tip:hover(weapon);assert(tip:body()=="");tip.forbidden=nil
local shopping=mockExternalTip();shopping:hover(ring);assert(shopping:body()=="")
ItemRefTooltip:hover(weapon,"GetHyperlink");assert(ItemRefTooltip:body()==predicted)
-- Refresh an already visible tooltip on a settings or real equipment change.
tip:hover(weapon);local old=L.bags[1].result
DeltaSimDB.target.armor=2600;S.changed()
assert(has("Calcul en cours"))
mockDrain()
assert(L.bags[1].result~=old and fights(weapon)==L.bags[1].result.n and has("DPS"))
-- The client also sends these events when nothing changed, at each loading screen: no fight starts again.
old=L.bags[1].result;local fought=engineCalls
for _,e in ipairs({"PLAYER_TALENT_UPDATE","PLAYER_EQUIPMENT_CHANGED","TRAIT_CONFIG_LIST_UPDATED","PLAYER_ENTERING_WORLD"}) do mockEvent(e,16);mockDrain() end
assert(L.bags[1].result==old and engineCalls==fought and not S.stale,engineCalls-fought)
local readID,readLink=GetInventoryItemID,GetInventoryItemLink
GetInventoryItemID=function(u,k)if k==16 then return 17068 end;return readID(u,k) end
GetInventoryItemLink=function(u,k)if k==16 then return weapon end;return readLink(u,k) end
mockEvent("PLAYER_EQUIPMENT_CHANGED",16)
assert(not L.bags[1].result)
mockDrain()
assert(S.live.gear[16]==17068 and hands() and has("Pareil") and has("Aucun écart de DPS"),tip:body())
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
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED")
local paused=n
-- What was answered before the fight still shows. What nobody looks at any more waits for its end (tests/melee.py plays the rest).
tip:hover(ring);assert(tip:body():find("DPS",1,true))
tip:hover(mockItem(12590));assert(tip:body():find("Calcul en cours",1,true),tip:body());tip:Hide()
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
 if row.index then assert(E.Run(profiles[row.index],result.n,S.seed).dps==row.dps) end
end
mockEnd(102);mockDrain()
assert(A.total==A.done and not S.busy)
-- Switched off, nothing is computed alone and the player still compares by hand.
SlashCmdList.DELTASIM("sacs");mockDrain()
S.essential.navigate(4);press("Dans les infobulles");assert(not DeltaSimDB.lootAuto)
tip:hover(weapon);assert(tip:body()=="")
mockEvent("BANKFRAME_OPENED");SlashCmdList.DELTASIM("banque");mockDrain()
assert(L.source==3 and #L.bank==3 and seen(L.bank[2].name:sub(1,12)))
mockEvent("BANKFRAME_CLOSED");SlashCmdList.DELTASIM("sacs");mockDrain()
local stop=n
mockBags[0][#mockBags[0]+1]=mockItem(19120);mockEvent("BAG_UPDATE_DELAYED");mockStep()
local new=L.bags[#L.bags];assert(n==stop and new.id==19120 and not new.result)
L.pick=new;S.Draw();press("Comparer");mockFinish();assert(L.pick==new and new.result.best and n>stop)
SlashCmdList.DELTASIM("auto on");mockDrain()
assert(DeltaSimDB.lootAuto)
tip:hover(weapon);assert(has("DPS"))
SlashCmdList.DELTASIM("auto off");assert(not has("DeltaSim"))
assert(not S.lastDrawError and not A.lastError and not A.lastTipError and not advance())
E.RunIteration=original
echo("Auto mode: cold login, native tooltip refresh, deduplication, bank, loot, changes, foreground priority, combat pause, opt-out OK")
