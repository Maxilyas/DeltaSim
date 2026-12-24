-- Rogues who are not level 60 yet: how to draw them by lot (tools/below60/reference.py), and how to read again those that
-- are kept with the fights of WoWSims (tests/low_rogue_refs.json). A drawn one wears what his level can wear, out of the whole
-- catalogue of the reference, and has the talents of a way that the addon knows or any that the trees allow.
local S,M,C,db=DeltaSim,DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog
local class=DeltaSimClasses.active
lowCases={}
local L=lowCases
-- The talents of a character of this level on the way to a build: as many points as his level gives, in the order of the addon
-- (Companion.lua, H.steps). road: the way made for who levels.
function L.talents(code,level,road)
 local order
 for _,p in ipairs(class.roads) do if road then code,order=p.code,p.order end end
 local t={}
 for j,step in ipairs(S.companion.steps(C.ParseTalentString(code),{},order)) do if j<=level-9 then t[step.talent.key]=step.rank end end
 return t
end
-- Any talents, one legal point after another. tree: the one that he favours, nil for none.
function L.anyTalents(seed,points,tree)
 local function u() seed=seed*16807%2147483647;return seed/2147483647 end
 for _=1,5 do u() end
 local trees,t,n=DeltaSimData.talentTrees,{},0
 for _=1,4000 do
  if n==points then break end
  local own=trees[tree and u()<.92 and tree or math.floor(u()*#trees)+1].talents
  local v=own[math.floor(u()*#own)+1]
  local had=t[v.key]
  if (had or 0)<v.max then
   t[v.key]=(had or 0)+1
   if M.validTalents(t) then n=n+1 else t[v.key]=had end
  end
 end
 return t
end
-- The best rank of a poison that this level can spread, nothing below its first one. The last of Deadly Poison comes from a book.
function L.poison(kind,level)
 local best
 for _,q in pairs(DeltaSimData.poisonEnchants) do
  if q.kind==kind and DeltaSimData.ranks[kind=="IP" and "InstantPoison" or "DeadlyPoison"].lvl[q.rank]<=level and not (kind=="DP" and q.rank==5) and q.rank>(best and best.rank or 0) then best={kind=kind,rank=q.rank} end
 end
 return best
end
local pools={}
-- What the reference plays: the pieces and the enchants to which it gives an effect, when reference.go has told them ("effects"). The
-- addon counts some that it does not: no such piece is drawn.
L.items,L.enchants=nil,nil
local function both(mine,theirs,id)
 if not theirs then return true end
 return (mine and (mine.procs and #mine.procs>0 or mine.onUse) and true or false)==(theirs[id] or false)
end
-- Pieces of a slot that he can wear, of the last ten levels, whose effects both count.
local function pool(slot,level,wt)
 local key=slot.."/"..level.."/"..tostring(wt)
 if pools[key] then return pools[key] end
 local list={}
 for id,i in pairs(db.items) do
  local need=DeltaSimLevels[id] or 60
  if M.fits(i,slot) and need<=level and need>=level-10 and i.hand~=4 and (not wt or i.wt==wt) and (slot<16 or slot==18 or i.speed and i.low) and (i.phase or 0)<=DeltaSimSources.release.current and not M.partialItem(id) and both(DeltaSimItems.items[id],L.items,id) then
   list[#list+1]=id
  end
 end
 table.sort(list);pools[key]=list
 return list
end
-- Character n of a level. ask: arms ("Sword", "Dagger"...), off (the other hand, false for none), code (a build, the way of who levels
-- without it) or tree (any talents, most of them there, 0 for none), effect (a main hand that does something), poisons, race, options.
function L.draw(n,level,ask)
 local seed=(n*7919+level*104729+13)%2147483647
 local function u() seed=seed*16807%2147483647;return seed/2147483647 end
 for _=1,5 do u() end
 local function pick(t) return t[math.floor(u()*#t)+1] end
 local b={race=ask.race or pick({"Human","Orc","Undead","Troll","NightElf","Gnome","Dwarf"}),gear={},ench={},suffix={},at=level,
  talents=ask.tree and L.anyTalents(level*1000+n*37+5,math.max(0,level-9),ask.tree>0 and ask.tree or nil) or L.talents(ask.code,level,not ask.code),
  options=M.copy(ask.options or {}),buffs={},consumes={},stones={},poisons={}}
 for _,slot in ipairs(M.slots) do
  local arms=slot==16 and ask.arms or slot==17 and ask.off
  local list=slot<16 and pool(slot,level) or slot==18 and pool(18,level) or arms and pool(slot,level,arms) or {}
  if slot==16 and ask.effect or slot==17 and ask.offEffect then
   local some={}
   for _,id in ipairs(list) do if DeltaSimItems.items[id] then some[#some+1]=id end end
   if #some>0 then list=some end
  end
  -- An empty place now and then: helmets, trinkets and rings come late.
  if #list>0 and (slot==16 or slot==17 or u()<.85) then
   for _=1,20 do
    local id=pick(list)
    if M.canEquip(b.gear,slot,id) then
     b.gear[slot]=id
     local i=db.items[id]
     if i.suffix then b.suffix[slot]=pick(i.suffix) end
     if u()<.25 then
      local fits={}
      for _,e in ipairs(db.enchants) do if M.enchantFits(e,i) and (e.phase or 0)<=1 and not M.partialEnchant(e) and both(DeltaSimItems.enchants[e.id],L.enchants,e.id) then fits[#fits+1]=e.id end end
      table.sort(fits)
      if #fits>0 then b.ench[slot]=pick(fits) end
     end
     break
    end
   end
  end
 end
 for slot,hand in pairs({[16]="mh",[17]="oh"}) do
  if b.gear[slot] and ask.poisons then b.poisons[hand]=L.poison(ask.poisons[hand] or "",level) end
 end
 return b
end
-- What the engine decides for this sheet and this fight: the ranks, the talents that serve and the habits.
function L.habits(b,d)
 local p=M.build(b,d)
 if p.error then error(p.error) end
 local c=DeltaSimEngine.Prepare(p)
 local ids,hidden={},{}
 for name,ladder in pairs(DeltaSimData.ranks) do for _,id in ipairs(ladder.ids) do ids[id]=ladder.ids[c.rank(name)] or 1 end end
 for key in pairs(p.talents) do if not c.talents[key] then for _,id in ipairs(DeltaSimData.ranks[key].ids) do hidden[id]=true end end end
 return {ids=ids,hidden=hidden,useSnD=c.useSnD or false,backstab=c.backstab or false,stealth=c.stealth or false,ambush=c.ambush or false,expose=c.expose or false,
  useVanishGarrote=c.useVanishGarrote or false,ambushVanish=c.ambushVanish or false,ambushGhost=c.ambushGhost or false,prioSlice=c.prioSlice or false,
  evisCP=c.evisCP,ruptureMode=c.ruptureMode,openly=c.openly or false,long=c.long,front=c.front or false}
end
-- A stored fight of the reference: {at=,race=,gear=,...,code=,fight={level=,armor=,front=,count=,duration=,variation=}}. Its sheet, then its settings.
function L.sheet(x)
 local function slots(t) local out={};for slot,v in pairs(t or {}) do out[tonumber(slot)]=v end;return out end
 local b={at=x.at,race=x.race,talents=C.ParseTalentString(x.code),gear=slots(x.gear),ench=slots(x.ench),suffix=slots(x.suffix),lack=x.lack and slots(x.lack),
  poisons=x.poisons or {},options=M.copy(x.options or {}),buffs={},consumes={},stones={}}
 if x.unlearned then b.unlearned={};for _,id in ipairs(x.unlearned) do b.unlearned[id]=true end end
 local f=x.fight
 -- Those fights were played without a Vanish in front (tools/below60/reference.py).
 if f.front then b.options.useVanishGarrote=false end
 return b,{duration=f.duration,durationVariation=f.variation,target={level=f.level,armor=f.armor,front=f.front,strikes=false,count=f.count},rates={}} -- nobody strikes him there
end
function L.play(x,n,seed)
 local p=M.build(L.sheet(x))
 if p.error then error(p.error) end
 return DeltaSimEngine.Run(p,n,seed),p
end
-- What the reference reads: the text of the whole fight (Exchange.lua).
function L.text(b,d) return S.exchange.fight(b,d) end
