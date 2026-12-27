-- The best outfit of the bags. Every profile the search builds is checked against the physical
-- inventory: copies, unique items, hands, slot enchants and set thresholds.
-- Runs once per class; `token` is set by tests/scenarios.py.
local S,M,E,db=DeltaSim,DeltaSimProfiles,DeltaSimEngine,DeltaSimCatalog
local P,A,L,O,W,T=S.planner,S.auto,S.loot,S.outfit,S.workshop,S.texts
local class=DeltaSimClasses.active
local kind=token or "ROGUE"
-- The simulator never moves, buys or rolls on anything. Any such client call fails the test.
local forbidden={"EquipItemByName","EquipCursorItem","PickupInventoryItem","PickupContainerItem","UseContainerItem",
 "UseInventoryItem","AutoEquipCursorItem","RollOnLoot","ConfirmLootRoll","BuyMerchantItem","PlaceAuctionBid","DeleteCursorItem"}
local touched
for _,name in ipairs(forbidden) do _G[name]=function() touched=name;error("Appel interdit "..name) end end
for _,name in ipairs({"UseContainerItem","PickupContainerItem"}) do C_Container[name]=_G[name] end

local worn
if kind=="ROGUE" then
 worn=M.preset(3,true)
 assert(M.equip(worn,10,226828) and M.equip(worn,7,226827))
 worn.ench[10]=8206;worn.ench[7]=1508;worn.ench[15]=nil
else
 local x=class.builds[1]
 worn={gear=M.copy(x.gear),ench=M.copy(x.ench),suffix={},code=x.code}
 worn.ench[16]=1900 -- Crusader fits one- and two-handers; the two-hand-only case comes later.
 function GetTalentInfo()return nil end
 C_Traits=nil;C_SpecializationInfo=nil
end
function GetInventoryItemID(unit,slot) return worn.gear[slot] end
function GetInventoryItemLink(unit,slot)
 if worn.gear[slot] then return mockItem(worn.gear[slot],worn.ench[slot],worn.suffix[slot]) end
end
mockBags={[0]={}}
DeltaSimDB={duration=15,durationVariation=0,iterations=18,lootAuto=false}
if kind~="ROGUE" then DeltaSimDB.characters={["Mock-1"]={talentString=worn.code}} end
mockEvent("ADDON_LOADED","DeltaSim")
local d=DeltaSimDB
if kind=="ROGUE" then d.talentString=DeltaSimPresets[3].code end
mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
SlashCmdList.DELTASIM("auto off");mockDrain()
assert(S.live and not S.ep and S.unit~="EP")

local function key(id,suffix) return (id or 0).."/"..(suffix or 0) end
-- Physical copies: worn pieces, bags and, only while it is open, the bank.
local function stock()
 local n={}
 local function add(id,suffix) if id then local k=key(id,suffix);n[k]=(n[k] or 0)+1 end end
 for _,s in ipairs(M.slots) do add(worn.gear[s],worn.suffix[s]) end
 for bag,list in pairs(mockBags) do
  if bag<6 or L.bankOpen then
   for _,link in ipairs(list) do
    local id,_,suffix=DeltaSimCharacter.LinkParts(link)
    add(id,suffix~=0 and suffix or nil)
   end
  end
 end
 return n
end
local built,capture={},false
local build=M.build
M.build=function(b,...)
 if capture then built[#built+1]=M.copy(b) end
 return build(b,...)
end
local function has(b,id)
 local n=0
 for _,s in ipairs(M.slots) do if b.gear[s]==id then n=n+1 end end
 return n
end
local function check(b,have)
 local uses,unique={},{}
 for _,s in ipairs(M.slots) do
  local id=b.gear[s]
  if id then
   local i=db.items[id]
   assert(i and M.fits(i,s),"emplacement "..s.." "..id)
   local k=key(id,b.suffix[s])
   uses[k]=(uses[k] or 0)+1
   assert(uses[k]<=(have[k] or 0),"exemplaire absent "..k)
   if i.unique then assert(not unique[id],"unique en double "..id);unique[id]=true end
   assert(M.canEquip(b.gear,s,id))
   -- The enchant stays with the worn slot, never with the bag copy. One that the piece cannot hold is not counted.
   local fits=false
   for _,e in ipairs(worn.ench[s] and M.enchants(worn.ench[s]) or {}) do fits=fits or M.enchantFits(e,i) end
   assert(b.ench[s]==(fits and worn.ench[s] or nil),"enchantement du slot "..s)
   if b.ench[s] then assert(M.enchant(b,s),"enchantement incompatible "..s) end
  else
   assert(not b.ench[s] or s==17 and not worn.gear[17] or b.ench[s]==worn.ench[s],"enchantement orphelin "..s)
  end
 end
 local mh,oh=db.items[b.gear[16]],db.items[b.gear[17]]
 if mh then assert(mh.hand~=3) end
 if oh then assert(oh.hand~=1 and oh.hand~=4 and not (mh and mh.hand==4),"main gauche avec une arme à deux mains") end
end
-- Through the room: the command that leads to it, then its red button.
local function start()
 SlashCmdList.DELTASIM("tenue")
 assert(W.open() and W.room=="sets" and W.rooms.sets.view=="best" and not S.lastDrawError,S.lastDrawError)
 -- The total of the sheet that opens with the window is not what is tested here.
 S.stop();press(T[O.complete and "best.again" or "best.start"]);assert(P.running)
end
local function shows(text) for _,c in pairs(S.layout()) do if c.k=="label" and c.text==text then return true end end end
local function search(deep)
 built={};capture=true
 O.deep=deep or false
 start()
 local frames=mockDrain(400000)
 capture=false
 assert(not P.lastError and not S.lastDrawError and not P.running,P.lastError or S.lastDrawError)
 local have=stock()
 for _,b in ipairs(built) do check(b,have) end
 for _,r in ipairs(O.results) do
  check(r.base,have)
  -- One that the best clearly beats after sixty fights stops there.
  assert(#r.changes>0 and (r.n==(deep and 1000 or 200) or r.n==60 and r~=O.best and r.delta<O.best.delta+r.margin+O.best.margin) and r.margin>=0)
  for _,s in ipairs(r.changes) do assert(r.base.gear[s]~=worn.gear[s] or r.base.suffix[s]~=worn.suffix[s]) end
 end
 for j=2,#O.results do local a,b=O.results[j-1],O.results[j];assert(a.n>b.n or a.n==b.n and a.delta>=b.delta) end
 S.Draw();assert(not S.lastDrawError,S.lastDrawError)
 assert(not touched,touched)
 return frames
end
local function any(test)
 for _,b in ipairs(built) do if test(b) then return b end end
end
local before=M.copy(S.live)
local one,off,two

if kind=="ROGUE" then
 -- Two Devilsaur pieces, a unique ring twice, two weapons. Too many combinations for a full walk.
 mockBags[0]={mockItem(15063,931),mockItem(15062),mockItem(280212),mockItem(280212),mockItem(13098),mockItem(12590),mockItem(17068,803)}
 mockEvent("BAG_UPDATE_DELAYED");mockDrain()
 search(false)
 assert(O.complete and not O.exact and #O.results>0 and O.best==O.results[1])
 -- Set threshold: the pair is seeded together and keeps the worn glove and leg enchants.
 local pair=any(function(b) return b.gear[10]==15063 and b.gear[7]==15062 end)
 assert(pair and pair.ench[10]==8206 and pair.ench[7]==1508)
 assert(M.setCounts(pair.gear)[143]==2)
 -- Two copies of a unique ring still fill one finger only.
 assert(not any(function(b) return has(b,280212)>1 end) and any(function(b) return has(b,280212)==1 end))
 -- The bag copy's Fiery Weapon is ignored, the hand keeps Crusader.
 local sword=any(function(b) return b.gear[16]==17068 end)
 assert(sword and sword.ench[16]==1900)
 local top=O.results[1]
 assert(top.delta>top.margin and top.dps>top.old)
 -- A direct simulation of the proposed sheet agrees with the paired result, on fights that did not choose it.
 local direct=E.Run(M.build(top.base,d),top.n,S.seed+S.fresh)
 assert(math.abs(direct.dps-top.dps)<1e-8)
 -- Try it on the sheet only.
 press(T["best.wear"]);mockFinish()
 assert(S.same(S.sheet.gear,top.base.gear) and S.same(S.sheet.ench,top.base.ench) and S.results.gain and #W.changes()>0)
 assert(S.same(S.live.gear,before.gear) and S.same(S.live.ench,before.ench) and not touched)
 W.undo();mockFinish()
 assert(S.same(S.sheet.gear,before.gear))
 -- Exhaustive walk on a small pool: exactly the legal combinations, each once.
 -- Painweaver Band is not unique: with two copies it may fill both fingers.
 local function exhaustive(rings)
  mockBags[0]={mockItem(15063),mockItem(15062),mockItem(280212),mockItem(280212)}
  for j=1,rings do table.insert(mockBags[0],mockItem(13098)) end
  mockEvent("BAG_UPDATE_DELAYED");mockDrain()
  search(false)
  assert(O.exact)
  local have=stock()
  local order={10,7,11,12,13,14,16,17}
  local options={}
  for _,s in ipairs(order) do
   options[s]={}
   for k in pairs(have) do
    local id=tonumber(k:match("^%d+"))
    if M.fits(db.items[id],s) then options[s][#options[s]+1]=id end
   end
  end
  -- Independent count. Swapping the two rings or the two trinkets is the same outfit.
  local outfits,legal={},0
  local g=M.copy(worn.gear)
  local function signature(gear)
   local t={}
   for _,slot in ipairs(M.slots) do t[slot]=gear[slot] or 0 end
   for _,pair in ipairs({{11,12},{13,14}}) do
    if t[pair[1]]>t[pair[2]] then t[pair[1]],t[pair[2]]=t[pair[2]],t[pair[1]] end
   end
   local out={}
   for _,slot in ipairs(M.slots) do out[#out+1]=t[slot] end
   return table.concat(out,",")
  end
  outfits[signature(worn.gear)]=true
  local function walk(j)
   local s=order[j]
   if not s then
    local uses,ok={},true
    for _,slot in ipairs(M.slots) do
     local id=g[slot]
     if id then
      uses[id]=(uses[id] or 0)+1
      if uses[id]>have[key(id)] or not M.canEquip(g,slot,id) then ok=false end
     end
    end
    local sig=signature(g)
    if ok and not outfits[sig] then outfits[sig]=true;legal=legal+1 end
    return
   end
   for _,id in ipairs(options[s]) do g[s]=id;walk(j+1) end
   g[s]=worn.gear[s]
  end
  walk(1)
  assert(legal>20 and P.candidates==legal,P.candidates.." / "..legal)
  -- Each outfit is simulated once at 12 fights; only the five finalists are run again.
  local seen,again={},0
  for _,b in ipairs(built) do
   local sig=signature(b.gear)
   if seen[sig] and sig~=signature(worn.gear) then again=again+1 end
   seen[sig]=true
  end
  assert(again<=5,again)
  -- No result is a mere swap of the two worn rings or trinkets.
  for _,r in ipairs(O.results) do assert(signature(r.base.gear)~=signature(worn.gear)) end
  return legal
 end
 local twoCopies=exhaustive(2)
 assert(any(function(b) return b.gear[11]==13098 and b.gear[12]==13098 end))
 assert(not any(function(b) return has(b,280212)>1 end))
 -- Without the second copy the same ring cannot fill both fingers.
 local oneCopy=exhaustive(1)
 assert(not any(function(b) return has(b,13098)>1 end) and any(function(b) return has(b,13098)==1 end))
 assert(twoCopies>oneCopy)
else
 -- A two-hander is worn. One-handers, a shield or off-hand and another two-hander wait in the bags.
 local hunter=kind=="HUNTER"
 one=hunter and 12590 or 22384
 for id,i in pairs(db.items) do
  if i.kind==13 and i.phase==1 then
   if not hunter and i.wt=="Shield" and (not off or id<off) then off=id end
   if hunter and i.hand==3 and (not off or id<off) then off=id end
   if i.hand==4 and id~=worn.gear[16] and i.wt==db.items[worn.gear[16]].wt and (not two or id<two) then two=id end
  end
 end
 assert(db.items[one] and db.items[one].hand~=4 and off and two and db.items[worn.gear[16]].hand==4 and not worn.gear[17])
 mockBags[0]={mockItem(one,803),mockItem(off),mockItem(two)}
 mockEvent("BAG_UPDATE_DELAYED");mockDrain()
 search(false)
 assert(O.complete and O.exact and #O.results>0)
 -- Hands: the off hand only ever appears next to a one-hander.
 assert(any(function(b) return b.gear[16]==one and b.gear[17]==off end))
 assert(any(function(b) return b.gear[16]==one and not b.gear[17] end))
 assert(any(function(b) return b.gear[16]==two and not b.gear[17] end))
 assert(not any(function(b) return b.gear[17] and db.items[b.gear[16]].hand==4 end))
 -- Now wear the pair and keep the two-hander in the bags: it must free the off hand.
 local old=M.copy(worn)
 worn.gear[16]=one;worn.gear[17]=off;worn.ench[17]=nil
 mockBags[0]={mockItem(old.gear[16]),mockItem(two)}
 mockEvent("PLAYER_EQUIPMENT_CHANGED",16);mockEvent("BAG_UPDATE_DELAYED");mockDrain()
 S.restore();mockDrain(60000)
 before=M.copy(S.live)
 search(false)
 local freed
 for _,r in ipairs(O.results) do
  if db.items[r.base.gear[16]].hand==4 then
   assert(not r.base.gear[17] and not r.base.ench[17])
   local listed=false
   for _,s in ipairs(r.changes) do if s==17 then listed=true end end
   assert(listed);freed=r
  end
 end
 assert(freed and freed.base.ench[16]==worn.ench[16])
 for index,r in ipairs(O.results) do if r==freed then O.index=index end end
 S.Draw();assert(not S.lastDrawError,S.lastDrawError)
 W.rooms.sets.line=99;S.Draw();assert(shows(T["best.free"]) and seen(T["best.twoHands"]))
 press(T["best.wear"]);mockFinish()
 assert(S.sheet.gear[16]==freed.base.gear[16] and not S.sheet.gear[17])
 assert(S.same(S.live.gear,before.gear) and not touched)
 W.undo();mockFinish()
 -- A two-hand-only enchant cannot follow the slot onto a one-hander: those outfits are tried without it.
 worn=old
 local twoHandOnly
 for _,e in ipairs(db.enchants) do if e.rule==1 and M.enchantFits(e,db.items[worn.gear[16]]) then twoHandOnly=e.id;break end end
 assert(twoHandOnly)
 worn.ench[16]=twoHandOnly
 mockBags[0]={mockItem(one),mockItem(off),mockItem(two)}
 mockEvent("PLAYER_EQUIPMENT_CHANGED",16);mockEvent("BAG_UPDATE_DELAYED");mockDrain()
 S.restore();mockDrain(60000)
 search(false)
 local n=0;for _,r in ipairs(O.results) do if r.base.gear[16]==one then n=n+1 end end
 assert(any(function(b) return b.gear[16]==one and not b.ench[16] end),"skipped "..P.skipped.." results "..#O.results.." one-handers "..n)
 -- The list says it, and only for the piece that cannot hold it.
 for index,r in ipairs(O.results) do
  O.index=index;W.rooms.sets.line=1;S.Draw();assert(not S.lastDrawError,S.lastDrawError)
  local gone=false;for _,s in ipairs(r.changes) do gone=gone or r.base.gear[s] and worn.ench[s] and not r.base.ench[s] end
  if #r.changes<5 then assert((seen(T["best.lost"]) and true or false)==(gone and true or false),index) end
 end
 assert(any(function(b) return b.gear[16]==two and b.ench[16]==twoHandOnly end))
end

-- Bank: ignored while closed, part of the stock once opened, dropped again on close.
local extra=kind=="ROGUE" and 18821 or 19325
if has(worn,extra)>0 then extra=18821 end
mockBags[6]={mockItem(extra)}
mockEvent("BAG_UPDATE_DELAYED");mockDrain()
search(false)
assert(O.bank==0 and not any(function(b) return has(b,extra)>0 end))
mockEvent("BANKFRAME_OPENED");mockDrain()
search(false)
assert(O.bank>0 and any(function(b) return has(b,extra)==1 end))
mockEvent("BANKFRAME_CLOSED");mockDrain()
search(false)
assert(O.bank==0 and not any(function(b) return has(b,extra)>0 end))
mockBags[6]=nil

-- Large inventory: bounded progressive search, same invariants, still finishes.
local bag,count={},0
local ids={}
for id,i in pairs(db.items) do if i.phase==1 and not i.suffix and i.kind and i.kind<=12 then ids[#ids+1]=id end end
table.sort(ids)
for j=1,#ids,math.floor(#ids/60) do bag[#bag+1]=mockItem(ids[j]);count=count+1 end
if kind=="ROGUE" then bag[#bag+1]=mockItem(17068);bag[#bag+1]=mockItem(12590)
else
 -- Back to an enchant both weapon sizes accept.
 worn.ench[16]=1900
 bag[#bag+1]=mockItem(one);bag[#bag+1]=mockItem(off)
 mockEvent("PLAYER_EQUIPMENT_CHANGED",16);mockDrain()
 S.restore();mockDrain(60000)
end
mockBags[0]=bag
mockEvent("BAG_UPDATE_DELAYED");mockDrain()
search(false)
assert(O.complete and not O.exact and P.candidates>10 and P.candidates<count*4+80,P.candidates)
assert(#O.results<=5)
-- Both hands are tried as a pair even in the progressive search.
if kind=="ROGUE" then
 assert(any(function(b) return b.gear[16]==worn.gear[17] and b.gear[17]==worn.gear[16] end))
 assert(any(function(b) return b.gear[16]==17068 and b.gear[17]==12590 end))
else
 assert(any(function(b) return b.gear[16]==one and b.gear[17]==off end))
end
-- A stale result cannot be worn: another target, other bags, other equipment take it off the screen.
local kept=#O.results
assert(kept>0 and shows(T["best.wear"]))
local sheet=M.copy(S.sheet)
W.fight(function(q) q.target.armor=q.target.armor+500 end);mockFinish()
assert(not O.complete and not O.best and #O.results==0 and not shows(T["best.wear"]) and shows(T["best.start"]) and S.same(S.sheet.gear,sheet.gear))
W.fight(function(q) q.target.armor=q.target.armor-500 end);mockFinish()
local bagged=mockBags[0];mockBags[0]={mockItem(17068)};mockEvent("BAG_UPDATE_DELAYED");mockDrain(60000)
search(false);assert(O.complete)
mockBags[0]={mockItem(12590)};mockEvent("BAG_UPDATE_DELAYED");mockDrain(60000)
L.scanBags();S.Draw();assert(not O.complete and not shows(T["best.wear"]))
mockBags[0]=bagged;mockEvent("BAG_UPDATE_DELAYED");mockDrain(60000);L.scanBags()
-- Combat, a closed window, another room and the button itself stop the search.
start();advance();advance();assert(P.running and not O.complete)
mockCombat=true;mockDrain();assert(not P.running and not O.complete);mockCombat=false
start();advance();S.frame:Hide();mockDrain(60000);assert(not P.running and not O.complete and not S.lastDrawError)
start();advance();W.enter("pieces");S.Draw();assert(not P.running)
start();advance();press(T["action.stop"]);assert(not P.running and not O.complete and S.same(S.sheet.gear,sheet.gear))

-- An unreadable worn enchant stops the search with a reason instead of a misleading ranking.
local slot=5
local real=worn.ench[slot]
worn.ench[slot]=999999
mockEvent("PLAYER_EQUIPMENT_CHANGED",slot);mockDrain()
S.restore();mockDrain(60000)
built={};capture=true
start();mockDrain(60000)
capture=false
assert(not P.running and not O.complete and #O.results==0 and O.reason and O.reason:find(M.slotNames[slot],1,true),tostring(O.reason))
for _,b in ipairs(built) do assert(S.same(b.gear,worn.gear)) end
S.Draw();assert(not S.lastDrawError and seen(M.slotNames[slot]),S.lastDrawError)
worn.ench[slot]=real
mockEvent("PLAYER_EQUIPMENT_CHANGED",slot);mockDrain()
S.restore();mockDrain(60000)

assert(not touched)
M.build=build
echo(kind,"Outfit: copies, uniques, hands, slot enchants, set seeding, bank, stale results, unreadable gear and large bags OK")
