-- A deterministic equipment module. No combat samples, rogue talents or poison defaults. A class that has fights can
-- choose it instead of them. A role that nothing fights for has nothing else at level 60, when its weights are published.
local class=DeltaSimClasses.active
if not class or class.mode~="equipment" then return end
local M,C,db=DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog
local S,T=DeltaSim,DeltaSim.text
local EP={}
class.ep=EP
local keys={}
EP.labels=keys
-- What a percentage says, its rating says better: left out of the lists of what is worth the most.
EP.percent={crit=true,sc=true,hit=true,sh=true,rhit=true,holyHit=true,exp=true,speed=true,cast=true,dodgep=true,parryp=true,blockp=true,feral=true,feralSkill=true,phys=true,
 -- The blow and the speed of a weapon complete its damage a second: no piece is looked for by one of them alone.
 mhHit=true,ohHit=true,bowHit=true,mhSpeed=true,ohSpeed=true,bowSpeed=true}
S.language.follow(function()
 -- The words of a class that has roles are in Roles.lua.
 if class.roles then return end
 for _,k in ipairs({"str","agi","int","spi","ap","rap","sp","holy","pierce","cr","hr","er","haste","arp","mp5","mh","oh","bow","holyHit","rhit","mhHit","ohHit","bowHit","mhSpeed","ohSpeed","bowSpeed"}) do keys[k]=T("stat."..k) end
 for _,k in ipairs({"hit","crit","speed","exp"}) do keys[k]=T("fact."..k) end
 for _,profile in ipairs(class.profiles) do
  profile.name,profile.description=T("profile."..class.key.."."..profile.key),T("profile."..class.key.."."..profile.key..".how")
 end
end)
function EP.profile()
 if class.roles then return DeltaSim.roles.weights() end
 local state=DeltaSim and DeltaSim.state
 for _,profile in ipairs(class.profiles) do
  if state and profile.key==state.gearProfile then return profile end
 end
 return class.profiles[1]
end
function EP.select(profile)
 if S.state.gearProfile==profile.key then return end
 S.epPage=1;S.state.gearProfile=profile.key
 S.changed(T("ui.profile",profile.name))
 if S.loot.pick then S.loot.pick.result=nil end
end
function M.live(state)
 local b={gear={},ench={},suffix={},talents={},buffs={},consumes={},stones={},options={},poisons={},
  level=UnitLevel("player"),name=UnitName("player"),race=M.people((select(2,UnitRace("player")))),warnings={}}
 for _,slot in ipairs(M.slots) do
  local id=GetInventoryItemID("player",slot)
  if not (issecretvalue and issecretvalue(id)) and id then
   b.gear[slot]=id
   local linked,ench,suffix=C.LinkParts(GetInventoryItemLink("player",slot))
   if linked==id then b.ench[slot]=ench;b.suffix[slot]=suffix end
   if linked~=id or (db.items[id] and db.items[id].suffix and not suffix) then
    b.pendingLinks=b.pendingLinks or {};b.pendingLinks[slot]=id
   end
  end
 end
 if not class.engine then
  if b.race=="Scourge" then b.race="Undead" end
  local talents=C.Talents(state)
  b.bare=not talents and (b.level or 60)<60 and C.untouched(b.level) or nil
  b.talents,b.unreadable=talents or {},not talents and not b.bare or nil
 end
 return b
end
local fits,canEquip=M.fits,M.canEquip
function M.fits(i,s)
 if not fits(i,s) then return false end
 if s==17 then return i.hand~=4 and (class.dual or i.wt=="Shield" or i.wt=="OffHand") end
 return true
end
function M.canEquip(gear,s,id)
 if s==17 and id and (db.items[gear[16]] or {}).hand==4 then return false,T("error.twoHands") end
 return canEquip(gear,s,id)
end
function M.enchantFits(e,i)
 if not i or (e.rule==2)~=(i.wt=="Shield") or (e.rule==5)~=(i.wt=="OffHand") then return false end
 if e.rule==1 and i.hand~=4 or e.rule==4 and i.wt~="Staff" then return false end
 if i.ranged and (i.ranged>3 or e.types[1]~=14) then return false end
 for _,kind in ipairs(e.types) do if kind==i.kind then return true end end
 return false
end
function M.equip(b,slot,id)
 local ok,reason=M.canEquip(b.gear,slot,id)
 if not ok then return false,reason end
 if slot==16 and (db.items[id] or {}).hand==4 then
  b.gear[17]=nil;b.suffix[17]=nil;M.follow(b,17)
 end
 b.gear[slot]=id;b.suffix[slot]=nil
 M.follow(b,slot)
 return true
end
-- A class without an engine only has the tables of the Rogue: no oil goes on a staff there, and the two mana oils say nothing.
-- The files of the engines say both for the other classes (ManaProfiles.lua, CasterProfiles.lua).
if not class.engine then
 function M.stoneFits(i,stone)
  if not i or not i.speed or not stone or stone.kind~=6 then return false end
  local k=({Axe=i.hand==4 and 1 or 0,Mace=i.hand==4 and 5 or 4,Sword=i.hand==4 and 8 or 7,Polearm=6,Staff=10,Fist=13,Dagger=15})[i.wt]
  return k and (not stone.mask or math.floor(stone.mask/2^k)%2==1)
 end
 for id,n in pairs({[20745]=5,[20747]=10}) do db.consumes[id].stats.mp5=n end
 -- What the class makes for its own weapon: the stones of the Warlock.
 for id,stone in pairs(class.consumes or {}) do db.consumes[id]=stone end
end
function M.rateKey() return nil end
function M.partialItem(id) local i=db.items[id];return i and (i.effects or i.ranged==7) end
function M.partialEnchant(e) return e and e.proc end
local weaponStat={[16]="mh",[17]="oh",[18]="bow"}
local function add(dst,stats,scale)
 for k,v in pairs(stats or {}) do
  dst[k]=(dst[k] or 0)+(scale and math.floor(v*scale/10000+.5) or v)
 end
end
local function accumulate(t,i,suffix,e,slot)
 add(t,i.stats)
 if suffix then add(t,suffix.stats,i.points);add(t,suffix.extra) end
 if e then add(t,e.stats) end
 local k=weaponStat[slot]
 if k and i.low and i.high and i.speed and i.speed>0 then
  local lo,hi=i.low,i.high
  if suffix and suffix.caster and i.reduced then
   lo=i.reduced.weaponDamageMin or lo;hi=i.reduced.weaponDamageMax or hi
  end
  local flat=e and e.flat or 0
  t[k]=(lo+hi)*.5/i.speed+flat/DeltaSim.roles.pace(i)
  -- Some weights read the same weapon in three numbers: a slow one strikes harder with every technique.
  t[k.."Hit"],t[k.."Speed"]=(lo+hi)*.5+flat,slot==18 and 1/i.speed or i.speed
 end
end
-- A rating is worth its weight until nothing misses any more: past these percentages it is worth less, then nothing (caps,
-- read from the reference by tools/gear_modules.py). Talents and a people bring a part of it, that no piece has to.
local kin={hit="hr",sh="hr",exp="er"}
local PER=10
-- What the character has without a piece, in per cent.
local function granted(b,profile)
 local out={}
 for word,cap in pairs(profile and profile.caps or {}) do
  local n=word=="hr" and b.race=="Dwarf" and 1 or 0
  for talent,ranks in pairs(cap.from or {}) do n=n+(ranks[(b.talents or {})[talent] or 0] or 0) end
  out[word]=n
 end
 return out
end
-- The worth of a rating between two percentages.
local function climb(cap,full,from,to)
 local sum,low,rate=0,-math.huge,full
 for j=1,#cap.steps+1 do
  local step=cap.steps[j]
  local high=step and step[1] or math.huge
  sum=sum+math.max(0,math.min(to,high)-math.max(from,low))*PER*rate
  low,rate=high,step and step[2]
 end
 return sum
end
-- Every statistic that has points: {key, amount, value}, the percentages of a capped rating counted with it. already is
-- what the character has of it without a piece: without it nothing is capped, for a piece alone.
local function worths(t,profile,already)
 local out,capped={},{}
 for k,weight in pairs(profile.weights) do
  local word=kin[k] or k
  local cap=already and profile.caps and profile.caps[word]
  if cap then
   -- In points of the rating itself.
   capped[word]=(capped[word] or 0)+(t[k] or 0)*weight/profile.weights[word]
  else out[#out+1]={key=k,amount=t[k] or 0,value=(t[k] or 0)*weight,weight=weight} end
 end
 for word,amount in pairs(capped) do
  local cap,full,from=profile.caps[word],profile.weights[word],already[word] or 0
  local now=from+amount/PER
  local worth=full
  for _,step in ipairs(cap.steps) do if now>=step[1] then worth=step[2] end end
  out[#out+1]={key=word,amount=amount,value=climb(cap,full,from,now),weight=worth,full=full,now=now,cap=cap.steps[1][1],
   -- What ten more points bring: the step can be in between.
   ten=climb(cap,full,now,now+10/PER)}
 end
 return out
end
-- Their sum alone, in the same order: read for every piece of a search.
local function points(t,profile,already)
 local score,capped,caps=0,nil,already and profile.caps
 for k,weight in pairs(profile.weights) do
  local word=kin[k] or k
  if caps and caps[word] then
   capped=capped or {}
   capped[word]=(capped[word] or 0)+(t[k] or 0)*weight/profile.weights[word]
  else score=score+(t[k] or 0)*weight end
 end
 if capped then
  for word,amount in pairs(capped) do
   local from=already[word] or 0
   score=score+climb(caps[word],profile.weights[word],from,from+amount/PER)
  end
 end
 return score
end
-- For the pages: what each statistic of an outfit brings, and what more of it would (weight, or ten when it is capped).
function EP.parts(p) return worths(p.stats,EP.profile(),p.granted) end
function EP.priority(v,slot)
 local t={}
 accumulate(t,v.info,db.suffixes[v.suffix],nil,slot)
 if class.roles then t.armorValue=(t.armorValue or 0)+(DeltaSimArmor[v.id] or 0) end
 return points(t,class.roles and {weights=DeltaSim.roles.priority()} or EP.profile())
end
-- fought: this profile goes on to an engine, which adds what the sets give by itself.
function M.build(b,_,fought)
 local profile=EP.profile()
 local p={equipment=b.gear,ench=b.ench,stats={},warnings={},sets=M.setCounts(b.gear),target={},key=profile and profile.key,partial={}}
 local t=p.stats
 for _,slot in ipairs(M.slots) do
  local id=b.gear[slot]
  if id then
   local i=db.items[id]
   if not i or not M.fits(i,slot) then
    p.partial[slot]=T("part.item")
   else
    local suffix=i.suffix and db.suffixes[b.suffix[slot]]
    local e=M.enchant(b,slot)
    accumulate(t,i,suffix,e,slot)
    if i.suffix and not suffix then p.partial[slot]=T("part.suffix")
    elseif b.ench[slot] and not e then p.partial[slot]=T("part.enchant")
    elseif M.partialItem(id) or M.partialEnchant(e) then p.partial[slot]=T("part.effect") end
   end
   if p.partial[slot] then p.warnings[#p.warnings+1]=M.slotNames[slot].."   ·   "..p.partial[slot] end
  end
 end
 if not fought then for id,n in pairs(p.sets) do for count,stats in pairs(db.setGives[id] or {}) do if n>=count then add(t,stats) end end end end
 if (db.items[b.gear[16]] or {}).hand==4 and b.gear[17] then p.error=T("error.offHand") end
 -- b.at: these fights say themselves at which level they are played (ManaProfiles.lua).
 if b.level and b.level~=60 and not (fought and b.at) then p.error=T("error.level") end
 if class.roles then
  -- Printed armor is a number like the others for a tank.
  for _,slot in ipairs(M.slots) do t.armorValue=(t.armorValue or 0)+(DeltaSimArmor[b.gear[slot]] or 0) end
  if not S.ep and not class.engine then p.error=T("reason.level") end
 end
 p.granted=granted(b,profile)
 if profile then p.score=points(t,profile,p.granted) end
 return p
end
-- The remark of a comparison, then the side it can only strengthen.
function EP.note(before,after)
 if class.roles then return DeltaSim.roles.note(before,after) end
 for _,slot in ipairs(M.slots) do
  if before.equipment[slot]~=after.equipment[slot] or before.ench[slot]~=after.ench[slot] then
   local note=after.partial[slot] or before.partial[slot]
   if note then return note end
  end
 end
 for id,steps in pairs(db.setOpen) do
  for n in pairs(steps) do if ((before.sets[id] or 0)>=n)~=((after.sets[id] or 0)>=n) then return T("part.set") end end
 end
end
function EP.explain(before,after)
 local changes,lines={},{}
 local old={}
 for _,q in ipairs(EP.parts(before)) do old[q.key]=q end
 for _,q in ipairs(EP.parts(after)) do
  local diff=q.amount-old[q.key].amount
  if math.abs(diff)>.0001 then
   changes[#changes+1]={amount=q.value-old[q.key].value,key=q.key,diff=diff,capped=q.cap and math.max(q.now,old[q.key].now)>q.cap or nil}
  end
 end
 table.sort(changes,function(a,b)return math.abs(a.amount)>math.abs(b.amount) end)
 if before.equipment[17] and not after.equipment[17] then lines[1]=T("diff.offHand") end
 local sets={}
 -- A class that has roles is told of a set when a bonus comes or goes (Describe.lua).
 for id,n in pairs(class.roles and {} or before.sets) do sets[id]=true end
 for id,n in pairs(class.roles and {} or after.sets) do sets[id]=true end
 for id in pairs(sets) do
  local a,b=before.sets[id] or 0,after.sets[id] or 0
  if a~=b then lines[#lines+1]=T("diff.set",S.names.set(id),a,b) end
 end
 for i=1,math.min(5,#changes) do
  local q=changes[i]
  lines[#lines+1]=class.roles and DeltaSim.roles.line(q) or string.format("%+.1f %s   ·   %+.1f EP",q.diff,keys[q.key],q.amount)..(q.capped and "   ·   "..T("points.capped") or "")
 end
 if class.roles then lines[#lines+1]=DeltaSim.roles.unweighed(before,after) end
 return lines
end
-- Loot and the journal share one scoring path, including the reference enchant.
function EP.scoreLoot(r,jobs)
 r.n=0;r.fast=true;r.score=jobs[1].score
 for _,row in ipairs(r.rows) do
  if row.index then
   local p=jobs[row.index]
   row.score=p.score;row.delta=p.score-r.score;row.margin=0
   row.percent=r.score>0 and 100*row.delta/r.score or 0
   row.note,row.floor=EP.note(jobs[1],p)
   if row.note then r.notes[#r.notes+1]=row.note end
   if not r.best or row.delta>r.best.delta then r.best=row end
  end
 end
end
