-- Read-only inspection of bag and loot links. Never acts on a roll or an inventory slot.
local S,M,C,db=DeltaSim,DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog
local T=S.text
local L={bags={},bank={},recent={},rolls={},source=1}
S.loot=L
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function now() return GetTime and GetTime() or time() end
local function safe(f,...)
 if type(f)~="function" then return nil end
 local ok,v=pcall(f,...)
 if ok and not (issecretvalue and issecretvalue(v)) then return v end
 return nil
end
local function visible()
 return S.essential and S.essential.listing() and S.frame and S.frame:IsShown()
end
function L.draw()
 if S.quests then S.quests.draw() end
 if S.paintRoll then S.paintRoll(L.active) end
 if visible() then S.Draw() end
end
local function stopItem(item)
 if item and S.comparing==item then S.stop() end
end
function L.invalidate()
 if S.planner then S.planner.invalidate() end
 -- The goals read their conditions again on the next frame.
 if S.goals then S.goals.checked=nil end
 if S.auto and S.auto.keep() then return end
 if S.auto then S.auto.reset() end
 for _,list in ipairs({L.bags,L.bank,L.recent}) do for _,v in ipairs(list) do v.result=nil end end
 for _,r in ipairs(L.rolls) do if r.item then r.item.result=nil end end
 if S.quests then S.quests.invalidate() end
 if S.reminders then S.reminders.invalidate() end
 if L.active and S.paintRoll then S.paintRoll(nil) end
end
-- The places of a piece: {16,17} for a sword, nil when it has none. The same few lists serve them all, and nobody writes in them.
local places={}
function L.slots(i)
 local first,second
 for _,s in ipairs(M.slots) do if M.fits(i,s) then if first then second=s else first=s end end end
 if not first then return end
 local key=first*20+(second or 0)
 places[key]=places[key] or {first,second}
 return places[key]
end
function L.parse(link,title)
 local id,enchant,suffix=C.LinkParts(link,title)
 local i=db.items[id]
 if not i then return end
 local slots=L.slots(i)
 if not slots then return end
 -- Links keep their actual enchant for WoW. The simulation always uses the worn slot.
 local key=id.."/"..(suffix or 0)
 return {id=id,icon=i.icon,link=link,ench=enchant,suffix=suffix,slots=slots,info=i,
  name=link:match("|h%[(.+)%]|h") or (suffix and i.name.." "..db.suffixes[suffix].name) or safe(C_Item and C_Item.GetItemNameByID,id) or i.name,
  key=key,result=S.auto and S.auto.cached(key)}
end
local function containers(bank)
 local list={}
 local function add(id,name)
  if type(id)=="number" then list[#list+1]={id=id,name=name} end
 end
 if not bank then
  for i=0,NUM_BAG_SLOTS or 4 do add(i,i==0 and T("bag.0") or T("bag.one",i)) end
 elseif L.bankOpen then
  local ids=Enum and Enum.BagIndex or {}
  if ids.CharacterBankTab_1 then
   for i=1,9 do add(ids["CharacterBankTab_"..i],T("bag.bank",i)) end
   for i=1,9 do add(ids["AccountBankTab_"..i],T("bag.account",i)) end
  else
   add(BANK_CONTAINER or -1,T("remind.bank"))
   for i=1,NUM_BANKBAGSLOTS or 7 do add((NUM_BAG_SLOTS or 4)+i,T("bag.bank",i)) end
  end
 end
 return list
end
-- While he fishes, the weapons that count for him are in his bags (Profiles.lua): {[key]=how many}. One of them is no second copy of itself.
local function held()
 local hands,list=S.live and S.live.fishing and S.state and S.state.hands,{}
 for slot=16,17 do
  local one=hands and hands[slot]
  if one and one.id then local key=one.id.."/"..(one.suffix or 0);list[key]=(list[key] or 0)+1 end
 end
 return list
end
-- Is this piece of the bags one of them? Like what he wears, it has no answer then.
function L.mine(key)
 if not held()[key] then return false end
 for _,v in ipairs(L.bags) do if v.key==key then return false end end
 return true
end
-- Publish a complete snapshot only. A bank scan can span many frames.
function L.scanBags(afterLoad,bank,yieldScan)
 if combat() then return end
 local api=C_Container or {}
 local slots=api.GetContainerNumSlots or GetContainerNumSlots
 local links=api.GetContainerItemLink or GetContainerItemLink
 local list,old,waiting={},{},{}
 for _,v in ipairs(bank and L.bank or L.bags) do old[v.where]=v end
 local own=bank and {} or held()
 local found=false
 for _,container in ipairs(containers(bank)) do
  local bag=container.id
  for slot=1,safe(slots,bag) or 0 do
   if yieldScan then yieldScan() end
   local link=safe(links,bag,slot)
   if not link then
    local info=safe(api.GetContainerItemInfo,bag,slot)
    if type(info)=="table" then link=info.hyperlink end
    local id=safe(api.GetContainerItemID,bag,slot) or (type(info)=="table" and info.itemID)
    if not link and db.items[id] and not waiting[id] then waiting[id]=true end
   end
   local where=bag.."/"..slot
   local prior=old[where]
   local v=prior and prior.link==link and (prior.suffix or not prior.info.suffix) and prior or L.parse(link)
   if v and prior and prior.link==link and prior.key==v.key then v=prior end
   if v and (own[v.key] or 0)>0 then own[v.key]=own[v.key]-1;v=nil end
   if v then
    -- A piece that the client has not loaded yet has an empty name in its link.
    if v.info.suffix and not v.suffix or link:find("|h[]|h",1,true) then waiting[v.id]=true end
    v.where=where;v.origin=container.name.."   ·   "..T("bag.slot",slot)
    if L.pick==v then found=true end
    list[#list+1]=v
   end
  end
 end
 if S.planner then S.planner.inventory(list,bank) end
 if bank and S.reminders then S.reminders.remember(list) end
 if bank then L.bank=list;L.bankWaiting=waiting else L.bags=list;L.waiting=waiting;L.scanned=true end
 if bank and S.wardrobe then S.wardrobe.look() end
 if L.source==(bank and 3 or 1) and not found then stopItem(L.pick);L.pick=nil end
 if not yieldScan and S.auto then S.auto.collect() end
 if not afterLoad then
  for id in pairs(waiting) do safe(C_Item and C_Item.RequestLoadItemDataByID,id) end
 end
end
local function record(item,origin,roll)
 item.origin=origin;item.roll=roll
 if S.insights and origin~=T("from.link") then S.insights.alert(item) end
 for j,old in ipairs(L.recent) do
  if old.key==item.key and old.ench==item.ench and not old.roll then
   if not roll and origin==T("from.loot") then return old end
   if L.pick==old then stopItem(old);L.pick=item end
   table.remove(L.recent,j);break
  elseif old.link==item.link and old.roll and not roll then return old end
 end
 table.insert(L.recent,1,item)
 if S.auto then S.auto.collect() end
 if #L.recent>30 then
  for j=#L.recent,1,-1 do
   local old=L.recent[j]
   if not old.roll and old~=L.pick then table.remove(L.recent,j);break end
  end
 end
 return item
end
L.record=record
function L.baseline()
 -- Always compare to what is worn, even when the simulator has unsaved equipment edits.
 local b=M.copy(S.sheet)
 for _,key in ipairs({"gear","ench","suffix"}) do b[key]=M.copy(S.live[key]) end
 b.aside=nil
 -- A weapon on trial may have put a poison or a stone aside: the worn one has them.
 M.hold(b,16);M.hold(b,17)
 b.pendingLinks=M.copy(S.live.pendingLinks)
 b.race=S.live.race
 return b
end
-- The second value names the refusal for Verdict.lua. The text stays the one shown.
local function swap(b,v,slot,enchant)
 local ok,err=M.equip(b,slot,v.id)
 -- A shield is no wrong piece for who holds a two-hander: it waits for another weapon.
 if not ok then return err,err==T("error.twoHands") and "hands" or "equip" end
 b.suffix[slot]=v.suffix
 b.ench[slot]=enchant
 if enchant and not M.enchant(b,slot) then return T("error.enchant"),"enchant" end
end
L.swap=swap
-- The enchant that a piece takes in this place: the one of the piece that leaves, so that both sides are what the
-- character has. Every trial and every number follow this rule. The second value is an enchant that cannot go with it:
-- the piece is then compared without it, as it would be in the game.
function L.enchant(b,item,slot)
 local id=b.gear[slot] and b.ench[slot] or b.aside and b.aside[slot]
 if not id then return end
 local lost
 for _,e in ipairs(M.enchants(id)) do
  if M.enchantFits(e,db.items[item.id]) then return id end
  lost=lost or e
 end
 return nil,lost
end
-- Explain conditional stats on either side using the target of this simulation. The ids and the set
-- counts add what the biomes of the fight change.
local function mobNotes(old,new,target,oldID,newID,before,after)
 if old==new then return end
 local lines={}
 local function describe(i,label)
  if not i or not i.mobs then return end
  for mob=1,8 do
   local st=i.mobs[mob]
   if st and (st.ap or st.sp) then
    local bonus=st.ap and "+"..T("biome.stat.ap",st.ap) or ""
    if st.sp then bonus=bonus..(st.ap and ", " or "").."+"..T("biome.stat.sp",st.sp) end
    lines[#lines+1]=label.."   ·   "..M.mobNames[mob+1].."   ·   "..bonus.." "..T(target.mob==mob and "biome.on" or "biome.off")
   end
  end
 end
 describe(old,T("biome.worn"))
 describe(new,T("biome.tested"))
 S.biomes.compare(lines,oldID,newID,target,before,after)
 if #lines>0 then return lines end
end
L.mobNotes=mobNotes
-- Build exactly one replacement from worn gear. Also used by the single-item
-- planner, including when a filter only shows one of two possible slots.
-- The sheet with this one piece replaced, before any profile is built. Only what a piece can move is its own, the rest is that of b:
-- a search builds a thousand of them. brief: this sheet is only read, before the next one is asked for. The same tables are written over each time:
-- the client keeps what they weigh until it collects it.
local moved={"gear","ench","suffix","poisons","stones"}
local draft,parts={},{gear={},ench={},suffix={},poisons={},stones={}}
local function over(to,from)
 for k in pairs(to) do if from[k]==nil then to[k]=nil end end
 for k,v in pairs(from) do to[k]=v end
 return to
end
function L.trial(b,item,slot,brief)
 local old=b.gear[slot]
 local worn=db.items[old]
 local enchant=old and b.ench[slot]
 if old and not worn then return nil,T("error.worn"),"worn_unknown" end
 if worn and worn.suffix and not b.suffix[slot] then return nil,T("error.wornSuffix"),"worn_suffix" end
 if b.pendingLinks and b.pendingLinks[slot] then return nil,T("error.enchantWait"),"enchant_pending" end
 if enchant and not M.enchant(b,slot) then return nil,T("part.enchant"),"enchant_unknown" end
 local z=over(brief and draft or {},b)
 for _,k in ipairs(moved) do z[k]=brief and b[k] and over(parts[k],b[k]) or M.copy(b[k]) end
 local keep,lost=L.enchant(b,item,slot)
 local err,code=swap(z,item,slot,keep)
 if err then return nil,err,code end
 return z,nil,nil,lost
end
function L.replacement(b,item,slot)
 local z,err,code,lost=L.trial(b,item,slot)
 if not z then return nil,err,nil,code end
 local p=M.build(z,DeltaSimDB)
 if p.error then return nil,p.error,nil,"build" end
 return p,nil,z,nil,lost
end
-- Keep simultaneous coverage when choosing between two valid slots.
function L.itemDiff(a,b,n,dual)
 return S.pairedDiff(a,b,n,dual and 2 or 1)
end
-- What the simulation leaves out. A limit that both sides share does not blur their difference: only
-- the ones of a single side count. An effect left out can only help its owner. When it is on one side
-- alone, the gap is a floor: "gain" when the new piece has more to give, "loss" when the worn one has.
function L.limits(ref,p,new,old)
 -- Two worn copies of a piece give the same sentence twice: each one has to find its own on the other side.
 local left={}
 for _,w in ipairs(ref.warnings) do left[w]=(left[w] or 0)+1 end
 local more,less,common
 for _,w in ipairs(p.warnings) do
  if (left[w] or 0)>0 then left[w]=left[w]-1;common=common or {};common[#common+1]=w else more=more or w end
 end
 for _,w in ipairs(ref.warnings) do if left[w]>0 then less=less or w end end
 local function silent(id)
  local key=id and M.partialItem(id) and M.rateKey(id)
  return id and M.partialItem(id) and not (key and DeltaSimDB.rates and (DeltaSimDB.rates[key] or 0)>0)
 end
 local floor=more and not less and silent(new) and "gain" or less and not more and silent(old) and "loss" or nil
 return more or less,floor,common
end
-- What the same fights measured beside the answer (Engine.lua), for who asks for one thing and pays with another: a tank.
function L.beside(a,b,n)
 local out
 for _,word in ipairs(a.beside and S.mana.aims or {}) do
  local x,y=a.beside[word],b.beside[word]
  if x and y then
   local delta,margin=S.pairedDiff(x.samples,y.samples,n,1,word)
   out=out or {};out[#out+1]={word=word,delta=delta,margin=margin,share=word=="hold" and delta or 100*delta/math.max(.01,x.mean)}
  end
 end
 return out
end
-- The techniques behind a gap, the biggest first. Both sides fight with the same luck. They are damage, or the heals of a healer: they
-- explain nothing else.
function L.causes(a,b)
 if S.measure and S.measure~="heal" or not a.abilities or not b.abilities then return end
 local list={}
 local before,after=S.sources(a.abilities),S.sources(b.abilities)
 for name,v in pairs(after) do list[#list+1]={name,v.dps-(before[name] and before[name].dps or 0)} end
 for name,v in pairs(before) do if not after[name] then list[#list+1]={name,-v.dps} end end
 table.sort(list,function(x,y) if math.abs(x[2])~=math.abs(y[2]) then return math.abs(x[2])>math.abs(y[2]) end return x[1]<y[1] end)
 for j=#list,1,-1 do if j>5 or math.abs(list[j][2])<.05 then table.remove(list,j) end end
 return list
end
-- One row for each place the piece can take on the sheet b, then the profiles that have to fight.
function L.pairs(r,item,b,ref)
 local jobs={ref}
 local seen={}
 for _,slot in ipairs(item.slots) do
  local p,err,z,code,lost=L.replacement(b,item,slot)
  local row={slot=slot,old=b.gear[slot],error=err,code=code}
  r.rows[#r.rows+1]=row
  if p then
   row.details=S.insights.explain(ref,p,row.old,item.id)
   row.mobNotes=mobNotes(db.items[row.old],item.info,ref.target,row.old,item.id,ref.sets,p.sets)
   row.setChanges=S.setChanges(ref.sets,p.sets,row.old,item.id)
   row.ench=z.ench[slot]
   local e=M.enchant(z,slot)
   row.enchantName,row.enchantLost=e and S.describe.enchant(e),lost and S.describe.enchant(lost)
   row.index=#jobs+1;jobs[row.index]=p
   -- How long a tank holds beside a creature that one of the two calls is to be checked, whatever he asks for (Foe.lua, calls).
   row.called=S.mana and DeltaSimFoe and DeltaSimFoe.on() and not ref.target.front and (DeltaSimFoe.called(item.id) or DeltaSimFoe.called(row.old)) or nil
   if not S.ep then
    row.note,row.floor,r.common=L.limits(ref,p,item.id,row.old)
    if row.note and not seen[row.note] then seen[row.note]=true;r.notes[#r.notes+1]=row.note end
   end
  end
 end
 -- A warning that only belongs to one usable alternative stays on that row.
 if #jobs==3 and #r.notes>0 and (not r.rows[1].note or not r.rows[2].note) then r.slotNotes=true end
 return jobs
end
function L.plan(item)
 local b=L.baseline()
 local ref=M.build(b,DeltaSimDB)
 local r={rows={},notes={}}
 if S.live.level~=60 or S.facts and S.facts.available() then r.error,r.code=T("error.level"),"level"
 elseif b.needsTalents and not next(b.talents) then r.error,r.code=T("reason.talents"),"talents"
 elseif ref.error then r.error,r.code=ref.error,"sheet" end
 if item.info.suffix and not item.suffix then
  r.error,r.code=T("reason.suffix"),"suffix"
 end
 -- Without a fight or points to count, the plan carries what the items alone say.
 if r.code=="level" and S.facts.available() then r.facts=S.facts.plan(b,item) end
 if r.error then return r end
 return r,L.pairs(r,item,b,ref)
end
local function average(result,n)
 if n==result.iterations then return result.dps end
 local total=0
 for j=1,n do total=total+result.samples[j] end
 return total/n
end
function L.score(r,results,count,n)
  r.n=count;r.preview=count<n;r.dps=average(results[1],count);r.best=nil
  for _,row in ipairs(r.rows) do
   if row.index then
    local replacement=results[row.index]
    row.dps=average(replacement,count)
    row.delta,row.margin=L.itemDiff(results[1].samples,replacement.samples,count,#results==3)
    row.apart=nil
    row.percent=100*row.delta/math.max(.01,r.dps)
    row.causes,row.beside=L.causes(results[1],replacement),L.beside(results[1],replacement,count)
    if not r.best or row.delta>r.best.delta then r.best=row end
   end
  end
end
function L.calculate(item,n)
 if not item or combat() or not DeltaSimDB then return end
 if (not S.live or S.stale) and not S.read() then return end
 local old=item.result
 local from=old and old.best and not old.preview and not old.interrupted and (old.n==60 or old.n==200) and old.n
 local extend=from and n>from
 if S.comparing==item then S.stop() end
 local r,jobs=L.plan(item)
 item.result=r
 if S.ep and jobs then S.ep.scoreLoot(r,jobs);jobs=nil end
 if not jobs or #jobs==1 then
  if S.auto then S.auto.publish(item,r) end
  L.draw();return
 end
 if S.busy then S.stop() end
 if item.roll then item.roll.fresh=nil end
 local function display(results,count)
  L.score(r,results,count,n)
  if S.auto then S.auto.publish(item,r) end
  L.draw()
  -- /dsim verdict waits for the last fight before it prints.
  if count==n and item.report then
   local report=item.report
   item.report=nil;report()
  end
 end
 S.runSeries(jobs,n,extend and from or 12,display,display,item)
 L.draw()
end
function L.select(item)
 if not item then return end
 S.message=nil
 L.pick=item
 if item.roll and not item.roll.closed and DeltaSimDB.lootPopup==true then L.active=item.roll end
 if not item.result or item.result.interrupted or (item.result.preview and S.comparing~=item) then
  L.calculate(item,60)
 else L.draw() end
end
function L.setSource(source)
 L.source=source;L.pick=nil;S.message=nil
 if source==1 then L.scanBags() elseif source==3 and S.auto then S.auto.scanBank() end
end
function L.open(source,link,entry)
 if S.essential then S.essential.enter(1) end
 L.setSource(source)
 if link then
  local item=L.parse(link)
  if item then entry=record(item,T("from.link")) else S.message=T("error.link") end
 end
 if not entry and not link and source==2 then entry=L.active and L.active.item or L.recent[1] end
 if entry then L.select(entry) end
 S.open();S.total()
end
-- A piece dropped on the window. In the room of the pieces it goes on trial, elsewhere it gets its answer. It never left
-- its bag: the cursor only showed it.
function L.drop(link)
 local item=L.parse(link)
 if not item then S.message=T("error.link");return end
 local E,W=S.essential,S.workshop
 if E.page==5 and W.room=="pieces" then
  local R=W.rooms.pieces
  local slot=M.fits(item.info,R.slot) and R.slot or item.slots[1]
  R.pick(slot,"item")
  W.change(function(b)
   local ok,err=M.equip(b,slot,item.id)
   if not ok then return err end
   b.suffix[slot]=item.suffix
  end,T("essential.previewed",item.name))
  return
 end
 for _,list in ipairs({L.bags,L.bank}) do for _,v in ipairs(list) do
  if v.key==item.key then E.navigate(1);E.open(v);L.select(v);return end
 end end
 L.open(2,link)
end
function L.tryOn(row)
 local v=L.pick
 if not v or not v.result or row.error or not row.index then return end
 local b=M.copy(S.sheet)
 local err=swap(b,v,row.slot,row.ench)
 if err then S.message=err;return end
 local p=M.build(b,DeltaSimDB)
 if p.error then S.message=p.error;return end
 S.replace(b)
 S.simulate(false,true,true)
end
-- Watch rolls without hooking, reparenting or pressing any of the game's buttons.
local events=CreateFrame("Frame")
local update
local function schedule()
 events:SetScript("OnUpdate",update)
end
local function find(id)
 for i,r in ipairs(L.rolls) do if r.id==id then return r,i end end
end
local function finish(i)
 local r=table.remove(L.rolls,i)
 if r==L.active then L.active=nil end
 if r.item then
  r.item.roll=nil;r.item.origin=T("from.rolled")
  if not (visible() and L.pick==r.item) then stopItem(r.item) end
 end
end
local function addRoll(id,ms)
 if not id or find(id) then return end
 local whole=((ms and ms>0) and ms or 60000)/1000
 -- A roll found after a reload only tells what is left: its bar starts from the usual minute.
 local r={id=id,expires=now()+whole,whole=math.max(60,whole)}
 L.rolls[#L.rolls+1]=r
 schedule()
end
function L.available()
 local list,index={},1
 for _,r in ipairs(L.rolls) do
  if r.item and not r.closed then
   list[#list+1]=r
   if r==L.active then index=#list end
  end
 end
 return list,index
end
-- The roll on screen first, then the others that wait behind it: more fights when chance still
-- decides the number or the slot. Only with automatic comparisons, otherwise "Affiner" asks.
local function extend()
 if not S.auto then return end
 local item,n
 if L.active and not combat() and not S.ep then
  local list,index=L.available()
  for j=0,#list-1 do
   local one=list[(index-1+j)%#list+1].item
   -- Every open roll gets its first answer before one of them is extended.
   if not one.result then item,n=nil,nil;break end
   local more=S.auto.further((S.auto.latest(one)))
   if more and not item then item,n=one,more end
  end
 end
 S.auto.improve("roll",item,n)
end
local function choose()
 if combat() or not DeltaSimDB or DeltaSimDB.lootPopup~=true then
  L.active=nil;extend();L.draw();return
 end
 local list,index=L.available()
 L.active=list[index]
 if L.active and not L.active.item.result and (not S.busy or L.active.fresh) then
  L.active.fresh=nil
  L.calculate(L.active.item,60)
 end
 extend()
 L.draw()
end
function L.nextRoll(dir)
 local list,index=L.available()
 if #list==0 then return end
 L.active=list[(index-1+dir)%#list+1]
 L.active.fresh=true
 if L.active.item.result and L.active.item.result.interrupted then L.active.item.result=nil end
 choose()
end
function L.dismiss()
 if L.active then
  local r=L.active
  r.closed=true;L.active=nil
  if not (visible() and L.pick==r.item) then stopItem(r.item) end
 end
 choose()
end
function L.togglePopup()
 DeltaSimDB.lootPopup=DeltaSimDB.lootPopup~=true
 if not DeltaSimDB.lootPopup and L.active and L.pick~=L.active.item then stopItem(L.active.item) end
 choose()
end
local elapsed=0
update=function(self,dt)
 elapsed=elapsed+dt
 if elapsed<.15 then return end
 elapsed=0
 local changed=false
 for j=#L.rolls,1,-1 do
  local r=L.rolls[j]
  local left=safe(GetLootRollTimeLeft,r.id)
  if left and left>0 then r.expires=math.min(r.expires,now()+left/1000) end
  local seconds=math.ceil(r.expires-now())
  if seconds<=0 or (left==0 and r.item) then
   finish(j);changed=true
  else
   if r.seconds~=seconds and r==L.active then changed=true end
   r.seconds=seconds
   if not r.item then
    local link=safe(GetLootRollItemLink,r.id)
    if link and C.LinkParts(link) then
     local item=L.parse(link)
     if item then
      r.item=record(item,T("from.roll"),r);r.fresh=true;changed=true
     else finish(j) end
    end
   end
  end
 end
 -- During a fight nothing opens: the window of the game carries the arrow, and its tooltip the answer (Auto.lua).
 if combat() then
  if S.auto then S.auto.press() end
  S.signs.rolls()
  if #L.rolls==0 then self:SetScript("OnUpdate",nil) end
  return
 end
 if L.active and S.auto and select(2,S.auto.latest(L.active.item)) then changed=true end
 if changed or (L.active and not L.active.item.result and not S.busy) or (not L.active and L.resume) then choose() end
 L.resume=nil
 extend()
 S.signs.rolls()
 if #L.rolls==0 then self:SetScript("OnUpdate",nil) end
end
local function scanLoot()
 for slot=1,safe(GetNumLootItems) or 0 do
  local item=L.parse(safe(GetLootSlotLink,slot))
  if item then record(item,T("from.loot")) end
 end
 if visible() and L.source==2 then S.Draw() end
end
for _,event in ipairs({"PLAYER_ENTERING_WORLD","BAG_UPDATE_DELAYED","LOOT_READY","LOOT_OPENED",
 "START_LOOT_ROLL","CANCEL_LOOT_ROLL","PLAYER_REGEN_DISABLED","PLAYER_REGEN_ENABLED","ITEM_DATA_LOAD_RESULT"}) do
 events:RegisterEvent(event)
end
events:SetScript("OnEvent",function(_,event,id,ms)
 if not S.supported() then return end
 if event=="START_LOOT_ROLL" then addRoll(id,ms)
 elseif event=="CANCEL_LOOT_ROLL" then
  local r,j=find(id)
  if r then finish(j);choose() end
 elseif event=="PLAYER_REGEN_DISABLED" then
  if #L.rolls==0 then events:SetScript("OnUpdate",nil) end
  if L.active and L.active.item.result and (not L.active.item.result.n or L.active.item.result.preview) then L.active.item.result=nil end
  L.active=nil;S.paintRoll(nil)
 elseif not combat() then
  if event=="PLAYER_ENTERING_WORLD" or event=="PLAYER_REGEN_ENABLED" then
   local ids=safe(GetActiveLootRollIDs)
   if type(ids)=="table" then for _,k in ipairs(ids) do addRoll(k,safe(GetLootRollTimeLeft,k)) end end
   if #L.rolls>0 then L.resume=true;schedule() end
  elseif event=="LOOT_READY" or event=="LOOT_OPENED" then scanLoot()
  elseif not DeltaSimDB.lootAuto and visible() and L.source==1 and (event=="BAG_UPDATE_DELAYED" or (L.waiting and L.waiting[id] and ms)) then
   L.scanBags(event=="ITEM_DATA_LOAD_RESULT");S.Draw()
  end
 end
end)
