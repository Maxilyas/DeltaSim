-- Differences that can be read from the items alone, with no fight simulated.
-- Used below level 60, where the engine has no validated rule yet. Nothing here
-- applies a level-60 formula: a difference of 4 Agility stays 4 Agility.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local T=S.text
local F={}
S.facts=F
-- Display order. Weapon speed and type are shown but carry no better or worse.
local order={"dps","agi","str","ap","rap","cr","crit","rcrit","hr","hit","rhit","er","haste","speed","rspeed","arp","phys",
 "sta","hp","int","spi","mp5","sp","holy","sc","fire","nature","pierce"}
local weapons={[16]=true,[17]=true,[18]=true}
-- Listed but outside better or worse: no rule ties these numbers to the class's damage yet.
local aside={
 ROGUE={int=true,sp=true,sc=true,fire=true,nature=true,pierce=true},
 HUNTER={sp=true,sc=true,fire=true,nature=true,holy=true,pierce=true},
 PALADIN={rap=true,rcrit=true,rhit=true,rspeed=true},
}
local caster=aside[S.class and S.class.key] or {}
-- Any supported class below level 60. At 60 the simulation or the score answers.
function F.available()
 local level=S.live and S.live.level
 return level~=nil and level~=60 and S.class~=nil
end
-- Mail or plate is proven usable once a piece at least as heavy is worn.
local function proven(base,kind)
 for _,slot in ipairs(M.slots) do
  if (DeltaSimHeavyArmor[base.gear[slot]] or 0)>=kind then return true end
 end
 return false
end
local function add(dst,stats,scale)
 for k,v in pairs(stats or {}) do
  dst[k]=(dst[k] or 0)+(scale and math.floor(v*scale/10000+.5) or v)
 end
end
-- Totals of a sheet: raw item, suffix, enchant and set numbers, and one weapon per hand.
function F.total(sheet)
 local t={stats={},weapons={}}
 for _,slot in ipairs(M.slots) do
  local id=sheet.gear[slot]
  local i=db.items[id]
  if i and M.fits(i,slot) then
   add(t.stats,i.stats)
   local suffix=i.suffix and db.suffixes[sheet.suffix[slot]]
   if suffix then add(t.stats,suffix.stats,i.points);add(t.stats,suffix.extra) end
   local e=M.enchant(sheet,slot)
   if e then add(t.stats,e.stats) end
   if weapons[slot] and i.low and i.high and i.speed and i.speed>0 then
    local low,high=i.low,i.high
    if suffix and suffix.caster and i.reduced then
     low=i.reduced.weaponDamageMin or low;high=i.reduced.weaponDamageMax or high
    end
    local flat=e and e.flat or 0
    t.weapons[slot]={type=i.wt,speed=i.speed,low=low+flat,high=high+flat,dps=((low+high)*.5+flat)/i.speed}
   end
  end
 end
 for id,n in pairs(M.setCounts(sheet.gear)) do
  for count,stats in pairs(db.sets[id] or {}) do if n>=count then add(t.stats,stats) end end
 end
 return t
end
-- Ordered list of what changes between two totals. Pure.
function F.diff(before,after)
 local list={}
 for _,slot in ipairs({16,17,18}) do
  local a,b=before.weapons[slot],after.weapons[slot]
  if a or b then
   local old,new=a and a.dps or 0,b and b.dps or 0
   if math.abs(new-old)>1e-9 then
    list[#list+1]={key="dps",slot=slot,delta=new-old,from=a and a.dps,to=b and b.dps,low=b and b.low,high=b and b.high}
   end
   if a and b and a.speed~=b.speed then list[#list+1]={key="weaponSpeed",slot=slot,neutral=true,from=a.speed,to=b.speed} end
   if a and b and a.type~=b.type then list[#list+1]={key="weaponType",slot=slot,neutral=true,blocks=true,from=a.type,to=b.type} end
  end
 end
 for j=2,#order do
  local key=order[j]
  local delta=(after.stats[key] or 0)-(before.stats[key] or 0)
  if math.abs(delta)>1e-9 then list[#list+1]={key=key,delta=delta,neutral=caster[key]} end
 end
 return list
end
-- gain or loss only when every number agrees. Opposite signs are a trade-off and a
-- change of weapon type gives no reading: the second value says which.
function F.direction(list)
 local up,down=false,false
 for _,fact in ipairs(list) do
  if fact.blocks then return nil,"type" end
  if fact.delta and not fact.neutral and fact.delta>0 then up=true end
  if fact.delta and not fact.neutral and fact.delta<0 then down=true end
 end
 if up and down then return nil,"mixed" end
 return up and "gain" or down and "loss" or "equal"
end
local function number(v,sign)
 local text=string.format(sign and "%+.1f" or "%.1f",v):gsub("%.0$","")
 return (text:gsub("%.",","))
end
F.number=number
function F.text(fact)
 if fact.key=="weaponSpeed" then return T("fact.weaponSpeed",number(fact.from),number(fact.to)) end
 if fact.key=="offHand" then return T("fact.offHand") end
 if fact.key=="weaponType" then return T("fact.weaponType",T("weapon."..tostring(fact.from)),T("weapon."..tostring(fact.to))) end
 local text=number(fact.delta,true).." "..T("fact."..fact.key)
 if fact.key=="dps" and fact.low then text=text.."   ("..T("fact.range",number(fact.low),number(fact.high))..")" end
 return text
end
-- Minimum level of the item: the pinned database first, then the client for an item that
-- the database gives no level. Nil when neither knows yet.
function F.required(item)
 local known=DeltaSimLevels and DeltaSimLevels[item.id]
 if known then return known end
 local get=C_Item and C_Item.GetItemInfo or GetItemInfo
 if type(get)~="function" then return nil end
 local ok,_,_,_,_,level=pcall(get,item.link or item.id)
 if ok and type(level)=="number" and not (issecretvalue and issecretvalue(level)) then return level end
 return nil
end
-- True for a link the client calls equippable. Bags, ammunition, shirts and tabards never count.
local ignored={INVTYPE_BAG=true,INVTYPE_QUIVER=true,INVTYPE_AMMO=true,INVTYPE_TABARD=true,INVTYPE_BODY=true,INVTYPE_NON_EQUIP_IGNORE=true}
function F.equippable(link)
 local get=C_Item and C_Item.GetItemInfo or GetItemInfo
 if type(get)~="function" then return false end
 local ok,_,_,_,_,_,_,_,_,where=pcall(get,link)
 if not ok or type(where)~="string" or (issecretvalue and issecretvalue(where)) then return false end
 return where:find("^INVTYPE_")~=nil and not ignored[where]
end
-- One row per possible slot, from the worn equipment and at the worn enchant.
function F.plan(base,item)
 local plan={level=S.live.level,rows={}}
 local before=F.total(base)
 for _,slot in ipairs(item.slots) do
  local trial,err,code=S.loot.trial(base,item,slot)
  local row={slot=slot,old=base.gear[slot],error=err,code=code}
  if trial then
   local e=M.enchant(trial,slot)
   row.ench,row.enchantName=trial.ench[slot],e and e.name
   row.list=F.diff(before,F.total(trial))
   -- A two-handed weapon empties the off hand. Its numbers are in the list: name the cause.
   if slot~=17 and base.gear[17] and not trial.gear[17] then row.list[#row.list+1]={key="offHand",neutral=true} end
   row.direction,row.open=F.direction(row.list)
   -- The level at which a class learns mail or plate is not in the data: no reading until one is worn.
   local heavy=DeltaSimHeavyArmor[item.id]
   if heavy and not proven(base,heavy) then row.armor,row.direction,row.open=heavy,nil,"armor" end
   row.setChanges=S.setChanges(M.setCounts(base.gear),M.setCounts(trial.gear),row.old,item.id)
  end
  plan.rows[#plan.rows+1]=row
 end
 return plan
end
