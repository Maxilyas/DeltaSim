-- A deterministic equipment module. No combat samples, rogue talents or poison defaults. Hunter and Paladin can choose
-- it instead of their fights. A class without an engine has nothing else at level 60, and reads its weights by role.
local class=DeltaSimClasses.active
if not class or class.mode~="equipment" then return end
local M,C,db=DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog
local EP={}
class.ep=EP
M.slotNames[18]=class.slot
local keys={str="Force",agi="Agilité",int="Intelligence",spi="Esprit",ap="PA",rap="PA à distance",
 sp="Dégâts des sorts",holy="Dégâts du Sacré",pierce="Pénétration des sorts",cr="Score de critique",
 hr="Score de toucher",er="Score d’expertise",haste="Score de hâte",arp="Pénétration d’armure",
 mp5="Mana / 5 s",mh="Dégâts/s main droite",oh="Dégâts/s main gauche",bow="Dégâts/s à distance",
 holyHit="Toucher sacré (%)",rhit="Toucher distance (%)"}
EP.labels=keys
function EP.profile()
 if class.roles then return DeltaSim.roles.weights() end
 local state=DeltaSim and DeltaSim.state
 for _,profile in ipairs(class.profiles) do
  if state and profile.key==state.gearProfile then return profile end
 end
 return class.profiles[1]
end
function EP.select(profile)
 local S=DeltaSim
 if S.state.gearProfile==profile.key then return end
 S.epPage=1;S.state.gearProfile=profile.key
 S.changed(S.text("points.profile",profile.name))
 if S.loot.pick then S.loot.pick.result=nil end
end
function M.live(state)
 local b={gear={},ench={},suffix={},talents={},buffs={},consumes={},stones={},options={},poisons={},
  level=UnitLevel("player"),name=UnitName("player"),race=select(2,UnitRace("player")),warnings={}}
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
  b.talents,b.unreadable=talents or {},not talents or nil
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
 if s==17 and id and (db.items[gear[16]] or {}).hand==4 then return false,"Remplace d’abord l’arme à deux mains." end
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
  b.gear[17]=nil;b.suffix[17]=nil;b.ench[17]=nil
 end
 b.gear[slot]=id;b.suffix[slot]=nil
 if not M.enchant(b,slot) then b.ench[slot]=nil end
 return true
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
  t[k]=((lo+hi)*.5+(e and e.flat or 0))/i.speed
 end
end
local function points(t,profile)
 local score=0
 for k,weight in pairs(profile.weights) do score=score+(t[k] or 0)*weight end
 return score
end
function EP.priority(v,slot)
 local t={}
 accumulate(t,v.info,db.suffixes[v.suffix],nil,slot)
 if class.roles then t.armorValue=(t.armorValue or 0)+(DeltaSimArmor[v.id] or 0) end
 return points(t,class.roles and {weights=DeltaSim.roles.priority()} or EP.profile())
end
function M.build(b)
 local profile=EP.profile()
 local p={equipment=b.gear,ench=b.ench,stats={},warnings={},sets=M.setCounts(b.gear),target={},key=profile and profile.key,partial={}}
 local t=p.stats
 for _,slot in ipairs(M.slots) do
  local id=b.gear[slot]
  if id then
   local i=db.items[id]
   if not i or not M.fits(i,slot) then
    p.partial[slot]="Objet inconnu ou incompatible"
   else
    local suffix=i.suffix and db.suffixes[b.suffix[slot]]
    local e=M.enchant(b,slot)
    accumulate(t,i,suffix,e,slot)
    if i.suffix and not suffix then p.partial[slot]="Suffixe non évalué"
    elseif b.ench[slot] and not e then p.partial[slot]="Enchantement inconnu"
    elseif M.partialItem(id) or M.partialEnchant(e) then p.partial[slot]="Effet spécial non chiffré" end
   end
   if p.partial[slot] then p.warnings[#p.warnings+1]=M.slotNames[slot].."   ·   "..p.partial[slot] end
  end
 end
 if (db.items[b.gear[16]] or {}).hand==4 and b.gear[17] then p.error="Main gauche incompatible avec l’arme à deux mains." end
 if b.level and b.level~=60 then p.error="Niveau 60 requis." end
 if class.roles then
  -- Printed armor is a number like the others for a tank.
  for _,slot in ipairs(M.slots) do t.armorValue=(t.armorValue or 0)+(DeltaSimArmor[b.gear[slot]] or 0) end
  if not DeltaSim.ep then p.error=DeltaSim.text("reason.level") end
 end
 if profile then p.score=points(t,profile) end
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
 for id,n in pairs(before.sets) do if n~=(after.sets[id] or 0) and n>=2 then return "Bonus d’ensemble non chiffré" end end
 for id,n in pairs(after.sets) do if n~=(before.sets[id] or 0) and n>=2 then return "Bonus d’ensemble non chiffré" end end
end
function EP.explain(before,after)
 local changes,lines={},{}
 for k,weight in pairs(EP.profile().weights) do
  local diff=(after.stats[k] or 0)-(before.stats[k] or 0)
  if math.abs(diff)>.0001 then
   changes[#changes+1]={amount=weight*diff,key=k,diff=diff}
  end
 end
 table.sort(changes,function(a,b)return math.abs(a.amount)>math.abs(b.amount) end)
 if before.equipment[17] and not after.equipment[17] then lines[1]="Main gauche retirée dans le calcul." end
 local sets={}
 -- A class that has roles is told of a set when a bonus comes or goes (Describe.lua).
 for id,n in pairs(class.roles and {} or before.sets) do sets[id]=true end
 for id,n in pairs(class.roles and {} or after.sets) do sets[id]=true end
 for id in pairs(sets) do
  local a,b=before.sets[id] or 0,after.sets[id] or 0
  if a~=b then lines[#lines+1]=DeltaSim.names.set(id).."   ·   "..a.." → "..b.." pièces" end
 end
 for i=1,math.min(5,#changes) do
  local q=changes[i]
  lines[#lines+1]=class.roles and DeltaSim.roles.line(q) or string.format("%+.1f %s   ·   %+.1f EP",q.diff,keys[q.key],q.amount)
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
