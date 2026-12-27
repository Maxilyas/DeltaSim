-- The outfit to aim for: the best one this character could wear among everything the game holds today,
-- not only what is in the bags. The goals page has already measured the pieces one by one against the
-- worn ones. Here they are worn together, slot after slot, until nothing improves the outfit any more.
-- The one the player keeps as a target stays on the goals page.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local P,G,L,O,T=S.planner,S.goals,S.loot,S.outfit,S.text
local N={scope="mine"}
S.ideal=N
N.scopes={"mine","free","all"}
-- For each slot: the best pieces measured one by one, then the best ones on paper. Checked against
-- wider lists (docs/OBJECTIFS.md).
N.width={measured=6,paper=5,again=6}
-- Fights for a first look at every candidate, then for the three best: while exploring, then while
-- choosing among what the explorations kept.
N.fights={6,24,24,60}
-- A known outfit made for another role is no start for this one.
local function mine(q) return not (S.roles.now and q.role) or q.role==S.roles.now.key end
local function word(src,key)
 if not src then return T("best.unknown") end
 local how=S.essential.origin(src)
 if type(key)~="number" and key~="world" then return how end
 return (type(key)=="number" and S.insights.zone(key) or S.insights.zone(src[2]) or T("goal.world")).."   ·   "..how
end
-- Every piece the search can use: {{id=,origin=,copies=,delta={[slot]=}}}. Nil while the goals page
-- still compares them one by one.
function N.pool(scope,pause)
 if scope=="mine" or not G.settled() then return end
 local free,ranks=scope=="free",N.ranks
 local list,known={},{}
 local function take(id,src,key)
  if known[id] then return known[id] end
  local i=db.items[id]
  -- A reward is given once. The same blade or ring can drop twice when nothing forbids to wear both.
  local twice=src and not i.unique and not i.limit and src[1]~=5 and (i.low and i.hand~=4 or i.kind==11)
  known[id]={id=id,origin=word(src,key),copies=twice and 2 or 1,delta={}}
  list[#list+1]=known[id]
  return known[id]
 end
 -- What binds when it is worn and drops anywhere has no place of its own: another player sells it.
 local sold={10,0,"",0}
 local function from(id)
  local src,key=G.from(id,free,ranks)
  if src then return src,key end
  if S.insights.traded(id) then return sold,"auction" end
 end
 local measured,paper,sets={},{},{}
 for _,slot in ipairs(M.slots) do measured[slot],paper[slot]={},{} end
 for _,row in ipairs(G.rows) do
  local src,key=from(row.item.id)
  for slot,v in pairs(src and row.values or {}) do if v.delta then table.insert(measured[slot],{id=row.item.id,order=v.delta,src=src,key=key}) end end
  if pause then pause() end
 end
 local side,phase=S.path.faction(),P.defaultPhase()
 local counts=M.setCounts(S.live.gear)
 for id,i in pairs(db.items) do
  if i.kind and i.ilvl and not i.suffix and P.fitsPhase(i,phase) and (not side or not i.faction or i.faction==side) then
   local src,key=from(id)
   if src then
    for _,slot in ipairs(M.slots) do
     if M.fits(i,slot) then table.insert(paper[slot],{id=id,order=P.priority({id=id,info=i},counts,slot),src=src,key=key}) end
    end
    if i.set then sets[i.set]=sets[i.set] or {};table.insert(sets[i.set],{id=id,src=src,key=key}) end
   end
  end
  if pause then pause() end
 end
 local function first(rows,n)
  table.sort(rows,function(a,b) if a.order~=b.order then return a.order>b.order end return a.id<b.id end)
  for j=1,math.min(#rows,n) do take(rows[j].id,rows[j].src,rows[j].key) end
 end
 for _,slot in ipairs(M.slots) do
  first(measured[slot],N.width.measured)
  first(paper[slot],N.width.paper*((slot==16 or slot==17 or slot==13 or slot==14) and 2 or 1))
  for _,q in ipairs(measured[slot]) do if known[q.id] then known[q.id].delta[slot]=q.order end end
 end
 -- A set is worth more than its pieces: all of them come along, when two at least can be had.
 for _,pieces in pairs(sets) do if #pieces>1 then for _,q in ipairs(pieces) do take(q.id,q.src,q.key) end end end
 -- The outfits WoWSims publishes for this class before raids, or for all of them.
 for _,q in ipairs(DeltaSimPresets) do
  if mine(q) and (q.tier=="pre" or q.tier and not free) then
   for _,id in pairs(q.gear) do
    local i=db.items[id]
    if i and not i.suffix and P.fitsPhase(i,phase) and (not side or not i.faction or i.faction==side) then
     local src,key=from(id)
     if src or not DeltaSimSources.items[id] then take(id,src,key) end
    end
   end
  end
 end
 table.sort(list,function(a,b) return a.id<b.id end)
 return list
end

-- ---- the search
local function key(id,suffix) return (id or 0).."/"..(suffix or 0) end
-- The same fights for every outfit of the list, that each one keeps: the search comes back to it, or wants more of them.
local function race(list,n,fresh)
 while S.auto.focused() do P.yielded=true;coroutine.yield() end
 P.yielded=nil
 local jobs,held={},not fresh and {} or nil
 for j,q in ipairs(list) do jobs[j]=q.profile;if held then held[j]=q.acc end end
 local nextFrame=S.makeSeries(jobs,n,nil,nil,nil,fresh,held)
 -- Sixty outfits take a frame to be copied and compared: their fights start on the next one.
 if #jobs>20 then coroutine.yield() end
 repeat
  local ok,res,progress=nextFrame(DeltaSimDB.budget or 5)
  O.fraction=progress
  if not ok then error(res,0) end
  if res then
   -- The damage of each technique is not read here.
   for _,acc in ipairs(held or {}) do acc.agg=nil end
   return res
  end
  coroutine.yield()
 until false
end
local function put(b,slot,q,ench)
 if not q then b.gear[slot],b.suffix[slot]=nil,nil;return true end
 local _,code=L.swap(b,q,slot,ench)
 -- The enchant of a two-hander does not follow a one-hander: the piece is tried without it.
 if code=="enchant" then b.ench[slot]=nil;return true end
 return not code
end
function N.search(work,pause)
 local base,ref=work.base,work.ref
 O.best,O.index,O.complete,O.page,O.results,O.reason,O.finalCount,O.fraction,O.exact=nil,1,false,1,{},nil,nil,0,false
 for _,slot in ipairs(M.slots) do
  local i=db.items[base.gear[slot]]
  if base.gear[slot] and (not i or i.suffix and not base.suffix[slot] or base.pendingLinks and base.pendingLinks[slot] or base.ench[slot] and not M.enchant(base,slot)) then
   O.reason=T("best.incomplete",M.slotNames[slot]);return
  end
 end
 local wide=N.pool(O.scope,pause)
 if not wide then O.reason=T("best.failed");return end
 local pool,qty,lists,sets={},{},{},{}
 local function add(id,suffix,where,copies,delta)
  local i=db.items[id]
  if not i or i.suffix and not suffix then return end
  local k=key(id,suffix)
  qty[k]=(qty[k] or 0)+copies
  if pool[k] then pool[k].delta=pool[k].delta or delta;return end
  pool[k]={id=id,suffix=suffix,info=i,origin=where,key=k,delta=delta}
 end
 for _,slot in ipairs(M.slots) do if base.gear[slot] then add(base.gear[slot],base.suffix[slot],T("best.worn1"),1) end end
 for _,list in ipairs({L.bags,L.bankOpen and L.bank or {}}) do for _,v in ipairs(list) do add(v.id,v.suffix,v.origin,1) end end
 for id in pairs(S.state.wishes or {}) do if db.items[id] and not pool[key(id)] then add(id,nil,T("best.followed"),1) end end
 for _,q in ipairs(wide) do add(q.id,nil,q.origin,q.copies,q.delta) end
 O.pool=pool
 local open={}
 for _,slot in ipairs(M.slots) do
  local list={}
  if not (O.locked and O.locked[slot]) then
   for _,q in pairs(pool) do
    if M.fits(q.info,slot) then
     list[#list+1]=q
     if q.info.set then sets[q.info.set]=sets[q.info.set] or {};sets[q.info.set][q.key]=q end
    end
   end
   table.sort(list,function(a,b) return a.key<b.key end)
   open[#open+1]=slot
  end
  lists[slot]=list
  pause()
 end
 local function legal(b)
  local uses={}
  for _,slot in ipairs(M.slots) do
   local id=b.gear[slot]
   if id then
    local k=key(id,b.suffix[slot]);uses[k]=(uses[k] or 0)+1
    if uses[k]>(qty[k] or 0) or not M.canEquip(b.gear,slot,id) then return false end
   end
  end
  return true
 end
 local fights={}
 local function trial(b,built)
  local words={}
  for j,slot in ipairs(M.slots) do words[j]=key(b.gear[slot],b.suffix[slot])..":"..(b.ench[slot] or 0) end
  local name=table.concat(words," ")
  fights[name]=fights[name] or {}
  return {base=b,profile=built,acc=fights[name]}
 end
 -- An outfit with some pieces changed at once. Their places are freed first.
 local function with(b,moves)
  local z=M.copy(b)
  for slot in pairs(moves) do z.gear[slot],z.suffix[slot]=nil,nil end
  for _,slot in ipairs(M.slots) do if moves[slot] and not put(z,slot,moves[slot],base.ench[slot]) then return end end
  if not legal(z) then return end
  local built=M.build(z,DeltaSimDB)
  pause()
  if built.error then return end
  return trial(z,built)
 end
 local function changes(b)
  local list={}
  for _,slot in ipairs(M.slots) do if b.gear[slot]~=base.gear[slot] or b.suffix[slot]~=base.suffix[slot] then list[#list+1]=slot end end
  return list
 end
 local more=O.deep and 2 or 1
 local look,quick,firm=N.fights[1]*more,N.fights[1]*more,N.fights[2]*more
 local worn=trial(base,ref)
 local current=worn
 -- What each piece brought the last time its place was tried, the one that was there at zero.
 local last={}
 local function worthOf(slot,q)
  local v=last[slot] and last[slot][q.key]
  if v then return v end
  return q.delta and q.delta[slot] and q.delta[slot]-1000 or -2000
 end
 -- The n best pieces of a place, as they were worth the last time.
 local function closest(slot,n)
  local list={}
  for _,q in ipairs(lists[slot]) do list[#list+1]=q end
  table.sort(list,function(x,y) local u,v=worthOf(slot,x),worthOf(slot,y);if u~=v then return u>v end return x.key<y.key end)
  while #list>n do table.remove(list) end
  return list
 end
 local function instead(slot,set)
  local best,top
  for _,q in ipairs(lists[slot]) do
   local v=worthOf(slot,q)
   if q.info.set~=set and (not top or v>top) then best,top=q,v end
  end
  return best
 end
 -- The best of a few variants of the outfit, or nothing when none beats it.
 local function choose(variants,slot)
  if #variants==0 then return end
  P.candidates=P.candidates+#variants
  local before,rest,res=current.base,variants
  -- A longer look starts like the first one: what is clearly worse after it stops there.
  for _,n in ipairs(quick>look and {look,quick} or {quick}) do
   local jobs,left={current},{}
   for j,q in ipairs(rest) do jobs[j+1]=q end
   res=race(jobs,n)
   for j,q in ipairs(rest) do
    q.delta,q.margin=S.pairedDiff(res[1].samples,res[j+1].samples,n)
    if q.delta+q.margin>0 then left[#left+1]=q end
   end
   rest=left
   if #rest==0 then break end
  end
  if slot then
   last[slot]={[key(before.gear[slot],before.suffix[slot])]=0}
   for _,q in ipairs(variants) do last[slot][q.piece]=q.delta end
  end
  if #rest==0 then return end
  table.sort(rest,function(a,b) if a.delta~=b.delta then return a.delta>b.delta end return (a.name or "")<(b.name or "") end)
  local jobs={current,worn}
  for j=1,math.min(3,#rest) do jobs[j+2]=rest[j] end
  res=race(jobs,firm)
  local best
  for j=3,#jobs do
   local q=rest[j-2]
   q.delta,q.margin=S.pairedDiff(res[1].samples,res[j].samples,firm)
   if q.delta>.3*q.margin and (not best or q.delta>best.delta) then
    best=q;q.gain,q.around=S.pairedDiff(res[2].samples,res[j].samples,firm);q.dps=res[j].dps
   end
  end
  if not best then return end
  current=best
  if not O.best or best.gain>O.best.delta then O.best={base=best.base,from=base,delta=best.gain,margin=best.around,dps=best.dps,n=firm,changes=changes(best.base)} end
  return true
 end
 -- The best piece of each slot, as they were measured one by one. known fills the places it can.
 local function gathered(known)
  local start,taken={},{}
  for _,slot in ipairs(open) do
   local best
   local wanted=known and known[slot] and pool[key(known[slot])]
   if wanted and (taken[wanted.key] or 0)<qty[wanted.key] then best=wanted
   else
    for _,q in ipairs(lists[slot]) do
     local v=q.delta and q.delta[slot]
     if v and v>0 and (taken[q.key] or 0)<qty[q.key] and (not best or v>best.delta[slot]) and not (q.info.hand==4 and slot==16 and not known) then best=q end
    end
   end
   if best then taken[best.key]=(taken[best.key] or 0)+1;start[slot]=best end
  end
  if known and start[16] and start[16].info.hand==4 then start[17]=nil end
  return with(base,start)
 end
 local order={}
 for _,slot in ipairs({13,14,11,12,18,16,17,5,7,1,3,10,8,6,9,15,2}) do for _,s in ipairs(open) do if s==slot then order[#order+1]=s end end end
 local rounds=O.deep and 6 or 4
 local pass=#order+2
 O.steps,O.bound=0,(2*rounds+2)*pass
 -- One slot after the other, there and back, until nothing improves the outfit any more.
 local function climb(limit)
  local began=O.steps
  for round=1,limit do
   local moved=false
   -- Both hands together: a lone one-hander never beats a two-hander, the pair might.
   if round<3 and #lists[16]>1 and #lists[17]>1 then
    local function top(slot,n)
     local list={}
     for _,q in ipairs(lists[slot]) do list[#list+1]=q end
     table.sort(list,function(a,b)
      local x,y=a.delta and a.delta[slot] or -999,b.delta and b.delta[slot] or -999
      if x~=y then return x>y end
      return P.priority(a,{},slot)>P.priority(b,{},slot)
     end)
     while #list>n do table.remove(list) end
     return list
    end
    local variants={}
    for _,a in ipairs(top(16,5)) do
     if a.info.hand~=4 then for _,b in ipairs(top(17,5)) do
      local z=with(current.base,{[16]=a,[17]=b})
      if z then z.name="16:"..a.key.."+"..b.key;variants[#variants+1]=z end
     end end
    end
    moved=choose(variants) or moved
   end
   O.steps=O.steps+1
   for j=1,#order do
    local slot=order[round%2==1 and j or #order+1-j]
    local variants={}
    local two=(db.items[current.base.gear[16]] or {}).hand==4
    -- The first round tries the whole list, the next ones what came close.
    for _,q in ipairs(round>1 and last[slot] and closest(slot,N.width.again) or lists[slot]) do
     if key(current.base.gear[slot],current.base.suffix[slot])~=q.key and not (slot==17 and two) then
      local z=with(current.base,{[slot]=q})
      if z then z.name,z.piece=slot..":"..q.key,q.key;variants[#variants+1]=z end
     end
    end
    moved=choose(variants,slot) or moved
    O.steps=O.steps+1
   end
   -- Sets. A bonus can sit on several choices of places, and moving it takes four pieces at once: every
   -- small group of the best pieces of a set is tried, and the places it leaves go to their best other piece.
   local variants={}
   for id,pieces in pairs(sets) do
    local by,list={},{}
    for _,q in pairs(pieces) do
     for _,slot in ipairs(open) do
      if M.fits(q.info,slot) then
       local worth=worthOf(slot,q)
       local other=by[slot]
       if not other or worth>other.worth or worth==other.worth and q.key<other.q.key then by[slot]={slot=slot,q=q,worth=worth} end
      end
     end
    end
    for _,one in pairs(by) do list[#list+1]=one end
    table.sort(list,function(a,b) if a.worth~=b.worth then return a.worth>b.worth end return a.slot<b.slot end)
    local function group(chosen)
     local moves,name={},{}
     for _,one in ipairs(chosen) do if current.base.gear[one.slot]~=one.q.id then moves[one.slot]=one.q end;name[#name+1]=one.slot end
     for _,one in ipairs(list) do
      local kept
      for _,other in ipairs(chosen) do kept=kept or other==one end
      -- A piece of the set outside the group gives its place back.
      if not kept and current.base.gear[one.slot]==one.q.id then moves[one.slot]=instead(one.slot,id) end
     end
     local z=next(moves) and with(current.base,moves)
     if z then table.sort(name);z.name="set"..id..":"..table.concat(name,",");variants[#variants+1]=z end
    end
    local function groups(size,from,chosen)
     if #chosen==size then group(chosen);return end
     for j=from,math.min(#list,5) do chosen[#chosen+1]=list[j];groups(size,j+1,chosen);chosen[#chosen]=nil end
    end
    -- Only the numbers of pieces that give something the simulation counts.
    local steps={}
    for n in pairs((S.mana and S.mana.outfits and S.mana.outfits() or db.sets)[id] or {}) do steps[n]=true end
    for n in pairs(DeltaSimItems.sets[id] and DeltaSimItems.sets[id].bonuses or {}) do steps[n]=true end
    -- Those that change a spell, for a class that names them (DruidCombat.lua).
    for n in pairs(S.mana and S.mana.setTexts and S.mana.setTexts[id] or {}) do steps[n]=true end
    for size=2,#list do
     if steps[size] and size<=3 then groups(size,1,{})
     elseif steps[size] then local chosen={};for j=1,size do chosen[j]=list[j] end;group(chosen) end
    end
   end
   table.sort(variants,function(a,b) return a.name<b.name end)
   moved=choose(variants) or moved
   O.steps=O.steps+1
   if not moved then break end
  end
  O.steps=began+limit*pass
  return current
 end
 -- Two explorations from far apart: a search that goes up from one side only can stop on a hill.
 current=gathered() or current
 local kept={climb(rounds)}
 local others,jobs={},{worn}
 for _,q in ipairs(DeltaSimPresets) do
  local z=mine(q) and (q.tier=="pre" or O.scope=="all" and q.tier) and gathered(q.gear)
  if z then others[#others+1]=z;jobs[#jobs+1]=z end
 end
 if #others>0 then
  local res=race(jobs,firm)
  local best
  for j,z in ipairs(others) do z.delta=S.pairedDiff(res[1].samples,res[j+1].samples,firm);if not best or z.delta>best.delta then best=z end end
  current=best;kept[2]=climb(rounds)
 else O.steps=O.steps+rounds*pass end
 -- Then the pieces they kept, and the closest ones, on more fights.
 quick,firm=N.fights[3]*more,N.fights[4]*more
 if kept[2] then
  local res=race(kept,firm)
  current=S.pairedDiff(res[1].samples,res[2].samples,firm)>0 and kept[2] or kept[1]
 end
 for _,slot in ipairs(open) do
  local near,seen={},{}
  local function take(q) if q and not seen[q.key] then seen[q.key]=true;near[#near+1]=q end end
  for _,z in ipairs(kept) do take(pool[key(z.base.gear[slot],z.base.suffix[slot])]) end
  for _,q in ipairs(closest(slot,3)) do take(q) end
  lists[slot]=near
 end
 climb(2)
 -- The number of the outfit comes from fights that did not serve to choose it.
 O.steps,O.finalCount=O.bound,1
 P.done=P.candidates;P.total=P.done+1
 local n=O.deep and 1000 or 200
 if current~=worn then
  local res=race({worn,current},n,true)
  local delta,margin=S.pairedDiff(res[1].samples,res[2].samples,n)
  O.results[1]={base=current.base,from=base,delta=delta,margin=margin,old=res[1].dps,dps=res[2].dps,n=n,note=current.profile.warnings[1] or ref.warnings[1],changes=changes(current.base)}
 else O.results[1]={base=base,delta=0,margin=0,old=0,dps=0,n=n,changes={}} end
 P.done=P.total
 O.best,O.complete,O.original=O.results[1],true,base
end

-- ---- the controls. The pieces have to be compared one by one first: the goals page does it in idle
-- frames, and goes on while the workshop is open.
function N.start()
 if N.scope=="mine" or G.settled() then N.waiting=nil;O.scope=N.scope~="mine" and N.scope or nil;P.run();return end
 N.waiting=true;P.stop();G.ask()
end
function N.stop() N.waiting=nil;P.stop() end
-- Called by each drawing of the room.
function N.follow()
 if not N.waiting then return end
 if G.blocked or G.error then N.waiting=nil
 elseif G.settled() then N.start() else G.wake() end
end
function N.choose(scope)
 if N.scope==scope then return end
 N.stop();N.scope=scope;P.forget()
end
function N.withRanks(on) N.stop();N.ranks=on or nil;P.forget() end

-- ---- the one the player keeps
local function outfit() return S.state and S.state.ideal end
function N.current() return outfit() end
-- Its pieces join the followed ones: DeltaSim tells when one of them drops. The pieces that an older
-- target had brought there leave with it.
function N.drop()
 local old=outfit()
 if not old then return end
 for _,id in ipairs(old.added or {}) do if S.state.wishes then S.state.wishes[id]=nil end end
 S.state.ideal=nil;S.auto.refresh()
end
function N.keep(row,scope)
 if not S.state then return end
 N.drop()
 local wishes=S.state.wishes or {};S.state.wishes=wishes
 local added,mine={},G.owned()
 for _,slot in ipairs(row.changes) do
  local id=row.base.gear[slot]
  if id and not mine[id] and not wishes[id] then wishes[id]=true;added[#added+1]=id end
 end
 S.state.ideal={gear=M.copy(row.base.gear),suffix=M.copy(row.base.suffix),scope=scope,added=added}
 -- The goals page has one more thing to measure.
 G.quiet=nil;S.auto.refresh()
end
-- How many of its pieces the character has already, worn or in the bags.
function N.progress()
 local t=outfit()
 if not t then return end
 local mine,have,all=G.owned(),0,0
 local left={}
 for _,slot in ipairs(M.slots) do
  local id=t.gear[slot]
  if id then all=all+1;if mine[id] then have=have+1 else left[#left+1]={slot=slot,id=id} end end
 end
 return {have=have,all=all,left=left,gap=G.gap()}
end
