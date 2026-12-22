-- Differences that can be read from the items alone, with no fight simulated.
-- Used below level 60, where the engine has no validated rule yet, and at any level for a class without
-- an engine (Roles.lua). Nothing here applies a level-60 formula: a difference of 4 Agility stays 4 Agility.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local T=S.text
local F={}
S.facts=F
-- Starting gear, white pieces and random greens (Armory.lua) join the catalogue under level 60 only, so the
-- level-60 lists, searches and simulations never see them. Statistics can read them at any level.
function F.sync(level)
 if not S.class then return end
 -- A role that the engine leaves out reads them at level 60 too. True when they have just joined.
 local both=S.class.fights~=nil
 if level and level>0 and (level<60 or not S.class.engine or both and S.roles.now and not S.roles.fights()) then return DeltaSimArmory.extend(both)
 elseif level and level>=60 and DeltaSimArmory.shrink(both) then
  -- Listed bags and loot can hold one of these items. They leave with their catalog row.
  local L=S.loot
  for _,name in ipairs({"bags","bank","recent"}) do
   for j=#L[name],1,-1 do if L[name][j].info.leveling then table.remove(L[name],j) end end
  end
  if L.pick and L.pick.info.leveling then L.pick=nil end
 end
end
-- Display order. Weapon speed and type are shown but carry no better or worse.
local order={"dps","agi","str","ap","rap","cr","crit","rcrit","hr","hit","rhit","er","haste","speed","rspeed","arp","phys",
 "sta","hp","armorValue","int","spi","mp5","sp","holy","sc","fire","nature","pierce"}
local weapons={[16]=true,[17]=true,[18]=true}
-- Listed but outside better or worse: no rule ties these numbers to the class's damage yet.
-- Armor is shown the same way: a few points between two pieces are not a trade-off.
local aside={
 ROGUE={int=true,sp=true,sc=true,fire=true,nature=true,pierce=true},
 HUNTER={sp=true,sc=true,fire=true,nature=true,holy=true,pierce=true},
 PALADIN={rap=true,rcrit=true,rhit=true,rspeed=true},
}
local caster=aside[S.class and S.class.key] or {}
caster.armorValue=true
-- Any supported class below level 60. At 60 the simulation or the score answers, when the class has one.
function F.available()
 local level=S.live and S.live.level
 return level~=nil and S.class~=nil and (level~=60 or not S.engine and not S.ep)
end
-- Is the last level still to come? Raids, honor and the pieces out of reach wait for it.
function F.low() return S.live~=nil and S.live.level~=nil and S.live.level<60 end
-- Mail or plate is proven usable once a piece at least as heavy is worn.
local function proven(base,kind)
 for _,slot in ipairs(M.slots) do
  if (DeltaSimHeavyArmor[base.gear[slot]] or 0)>=kind then return true end
 end
 return false
end
F.proven=proven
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
   add(t.stats,{armorValue=DeltaSimArmor[id]})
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
-- Ordered list of what changes between two totals. Pure, but for the role of a class that has several.
function F.diff(before,after)
 local list,blows={},{}
 local role=S.roles and S.roles.now
 for _,slot in ipairs({16,17,18}) do
  local a,b=before.weapons[slot],after.weapons[slot]
  if a or b then
   local old,new=a and a.dps or 0,b and b.dps or 0
   local counts=not role or S.roles.blow(role,slot)
   if math.abs(new-old)>1e-9 then
    blows[#blows+1]={key="dps",slot=slot,delta=new-old,from=a and a.dps,to=b and b.dps,low=b and b.low,high=b and b.high,neutral=not counts or nil}
   end
   -- The staff of a caster and the claws of a Druid: neither its speed nor its type says anything.
   if counts and not (role and (role.caster or role.forms)) then
    if a and b and a.speed~=b.speed then blows[#blows+1]={key="weaponSpeed",slot=slot,neutral=true,from=a.speed,to=b.speed} end
    if a and b and a.type~=b.type then blows[#blows+1]={key="weaponType",slot=slot,neutral=true,blocks=true,from=a.type,to=b.type} end
   end
  end
 end
 for _,key in ipairs(role and role.order or order) do
  if key=="dps" then for _,fact in ipairs(blows) do list[#list+1]=fact end
  else
   local delta=(after.stats[key] or 0)-(before.stats[key] or 0)
   if math.abs(delta)>1e-9 then
    -- Nearly every piece that heals also hurts, and says it twice: the other half is not for this role.
    local other=role and (key=="heal" and "sp" or key=="sp" and "heal")
    if not (other and not role.count[key] and (role.count[other] or key=="heal") and after.stats[other]~=before.stats[other]) then
     list[#list+1]={key=key,delta=delta,neutral=role and not role.count[key] or not role and caster[key] or nil}
    end
   end
  end
 end
 return role and S.roles.join(list) or list
end
-- gain or loss only when every counted number agrees. Opposite signs are a trade-off and a
-- change of weapon type gives no reading: the second value says which.
function F.direction(list)
 local up,down=false,false
 for _,fact in ipairs(list) do
  if fact.blocks then return nil,"type" end
  if fact.delta and not fact.neutral and fact.delta>0 then up=true end
  if fact.delta and not fact.neutral and fact.delta<0 then down=true end
 end
 if up and down then return nil,"mixed" end
 if up or down then return up and "gain" or "loss" end
 -- White armor often differs by its armor alone: then, and only then, armor decides.
 local other=false
 for _,fact in ipairs(list) do
  if fact.key=="armorValue" then return fact.delta>0 and "gain" or "loss","guard" end
  if fact.delta then other=true end
 end
 if other then return nil,"aside" end
 return "equal"
end
local function number(v,sign)
 local text=string.format(sign and "%+.1f" or "%.1f",v):gsub("%.0$","")
 return S.comma(text)
end
F.number=number
function F.text(fact)
 if fact.key=="weaponSpeed" then return T("fact.weaponSpeed",number(fact.to),number(fact.from)) end
 if fact.key=="offHand" then return T("fact.offHand") end
 if fact.key=="skill" then return T("fact.skill",fact.name,fact.rank,fact.max) end
 if fact.key=="weaponType" then return T("fact.weaponType",T("weapon."..tostring(fact.to)),T("weapon."..tostring(fact.from))) end
 local text=S.count(number(fact.delta,true),T("fact."..fact.key))
 if fact.key=="dps" and fact.low then text=text.."   ("..T("fact.range",number(fact.low),number(fact.high))..")" end
 if fact.parts then
  local t={}
  for j,q in ipairs(fact.parts) do t[j]=S.count(number(q[2],true),T((S.texts["cell."..q[1]] and "cell." or "brief.")..q[1])) end
  text=text.."   ("..table.concat(t,", ")..")"
 end
 return text
end
-- Short text and tone for a cell of the window. The tooltip keeps the full words.
function F.cell(fact)
 local key="cell."..fact.key
 local text
 if fact.key=="weaponSpeed" then text=T(key,number(fact.to),number(fact.from))
 elseif fact.key=="skill" then text=T(key,S.brief(fact.name),fact.rank,fact.max)
 elseif not fact.delta then text=F.text(fact)
 else text=S.count(number(fact.delta,true),S.texts[key] and T(key) or T("fact."..fact.key)) end
 return {text=text,tip=F.text(fact),brief=fact.key=="weaponSpeed" and T("cell.speedBrief",number(fact.to)) or fact.key=="unskilled" and fact.rank and T("brief.unskilled",fact.rank,fact.max) or fact.delta and S.texts["brief."..fact.key] and S.count(number(fact.delta,true),T("brief."..fact.key)) or nil,small=fact.key=="weaponSpeed" and T("small.speed",number(fact.to),number(fact.from)) or nil,side=S.path and S.path.side(fact),
  tone=(fact.neutral or not fact.delta) and "neutral" or fact.delta>0 and "gain" or "loss"}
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
 local instant=C_Item and C_Item.GetItemInfoInstant or GetItemInfoInstant
 local get=C_Item and C_Item.GetItemInfo or GetItemInfo
 local ok,where,_
 -- The instant form needs no item data. The other one answers once the item is loaded.
 if type(instant)=="function" then ok,_,_,_,where=pcall(instant,link)
 elseif type(get)=="function" then ok,_,_,_,_,_,_,_,_,where=pcall(get,link)
 else return false end
 if not ok or type(where)~="string" or (issecretvalue and issecretvalue(where)) then return false end
 return where:find("^INVTYPE_")~=nil and not ignored[where]
end
-- A weapon in the off hand needs Dual Wield, learned while leveling. Nil when the client does not say.
function F.dual()
 if type(CanDualWield)~="function" then return nil end
 local ok,can=pcall(CanDualWield)
 if ok and type(can)=="boolean" and not (issecretvalue and issecretvalue(can)) then return can end
 return nil
end
-- ---- weapon skills. The numbers are the lines of the client's own character sheet
-- (Camelot/PaperDollFrameStats.lua, WEAPON_SUBCLASS_TO_SKILL_ID). Fist weapons share the line of bare
-- hands there, so that line proves nothing about them.
local BARE=162
local schools={Sword={43,55},Axe={44,172},Mace={54,160},Dagger={173},Polearm={229},Staff={136},Fist={BARE}}
local shots={45,226,46,176,228}
local every={43,55,44,172,54,160,173,229,136,45,226,46,176,228,BARE}
local function school(i)
 if not i or not i.low then return end
 if i.ranged then return shots[i.ranged] end
 local pair=schools[i.wt]
 return pair and (i.hand==4 and pair[2] or pair[1])
end
local lines={}
local function plain(v) return type(v)=="number" and not (issecretvalue and issecretvalue(v)) end
-- A line of the client: its table, false when this character has none, nil when it cannot be read.
local function line(id)
 if not id then return nil end
 if lines[id]==nil then
  local ask=type(C_SkillInfo)=="table" and C_SkillInfo.GetSkillLineInfoByID
  if type(ask)~="function" then return nil end
  local ok,info=pcall(ask,id)
  if not ok or issecretvalue and issecretvalue(info) then return nil end
  if info==nil then lines[id]=false
  elseif type(info)~="table" or not plain(info.rank) or not plain(info.maxRank) then return nil
  elseif info.rank<=0 then lines[id]=false
  else
   local name=info.name
   if type(name)~="string" or issecretvalue and issecretvalue(name) or name=="" then return nil end
   lines[id]={name=name,rank=info.rank,max=info.maxRank,skill=info.rank+(plain(info.modifier) and info.modifier or 0)}
  end
 end
 return lines[id]
end
-- True when the character learned this type of weapon, false when the client shows its other weapon
-- lines and not this one. Nil when it does not say.
function F.trained(i)
 local id=school(i)
 if not id or id==BARE then return nil end
 local own=line(id)
 if own~=false then return own and true or nil end
 for _,other in ipairs(every) do if other~=id and line(other) then return false end end
end
-- The line of a weapon for this character: {name,rank,max}, false when it is not learned, nil when nobody says.
function F.skill(i)
 local id=school(i)
 if not id or id==BARE then return nil end
 if F.trained(i)==false then return false end
 return line(id) or nil
end
-- Changes with each point learned: the comparisons that show a rank have to be made again.
function F.skills()
 local t={}
 for _,id in ipairs(every) do local own=line(id);if own then t[#t+1]=id..":"..own.skill.."/"..own.max end end
 return table.concat(t," ")
end
-- What a weapon of another line changes at first. The client writes the rule in its Skills panel
-- (Camelot/SkillsFrame.lua, GetHitDodgeParryChance and GetCriticalHitChance): each point below the
-- defense of the target costs 0.04 of hit and 0.04 of critical strike. Compared to the weapon in the
-- hand, or to a full skill when there is none. Under one percent it is written but does not count.
local COST=.04
local function schooling(list,old,new,slot)
 local id=school(new)
 local own=line(id)
 if not own or school(old)==id then return end
 local worn=line(school(old))
 local cost=((worn and worn.skill or 5*S.live.level)-own.skill)*COST
 -- A full skill for an empty hand is no news.
 if old or cost>=.05 then list[#list+1]={key="skill",slot=slot,neutral=true,name=own.name,rank=own.rank,max=own.max} end
 if cost>=.05 then list[#list+1]={key="unskilled",slot=slot,delta=-cost,neutral=cost<.95 or nil,rank=own.rank,max=own.max} end
 -- Both types are learned and their skills are compared: the type itself hides nothing more, except
 -- for a Rogue between a dagger and another weapon, whose techniques change with it.
 if old and not worn then return end
 if S.class.key=="ROGUE" and slot==16 and old and (old.wt=="Dagger")~=(new.wt=="Dagger") then return T("fact.dagger") end
 for _,fact in ipairs(list) do if fact.key=="weaponType" and fact.slot==slot then fact.blocks=nil end end
end
-- The client's own answer for this character, asked about gear in its bags. A "yes" covers the
-- armor or weapon type. A "no" can also mean a level or an item still loading: never use it alone.
function F.wearable(item)
 local ask=C_PlayerInfo and C_PlayerInfo.CanUseItem
 if type(ask)~="function" then return nil end
 local ok,can=pcall(ask,item.id)
 if ok and type(can)=="boolean" and not (issecretvalue and issecretvalue(can)) then return can end
 return nil
end
-- One slot, from the totals of the worn equipment and at the worn enchant.
function F.row(base,before,item,slot)
 local trial,err,code,lost=S.loot.trial(base,item,slot)
 local plain
 -- An enchant that is not in the data would hide everything else. Leave it out of both sides and say so. At level 60
 -- the simulation still refuses.
 if code=="enchant_unknown" then
  local bare=M.copy(base)
  bare.ench[slot]=nil
  trial,err,code=S.loot.trial(bare,item,slot)
  if trial then before,plain=F.total(bare),true end
 end
 if trial and slot==17 and item.info.wt~="Shield" and item.info.wt~="OffHand" and F.dual()==false then
  trial,err,code=nil,T("reason.dual"),"dual"
 end
 local row={slot=slot,old=base.gear[slot],error=err,code=code,plain=plain}
 if trial then
  local e=M.enchant(trial,slot)
  row.ench,row.enchantName,row.enchantLost=trial.ench[slot],e and S.describe.enchant(e),lost and S.describe.enchant(lost)
  row.list=F.diff(before,F.total(trial))
  local role=S.roles and S.roles.now
  if role then S.roles.weigh(row.list,row.old,item.id) end
  -- A two-handed weapon empties the off hand. Its numbers are in the list: name the cause.
  if slot~=17 and base.gear[17] and not trial.gear[17] then row.list[#row.list+1]={key="offHand",neutral=true} end
  if weapons[slot] and (not role or S.roles.blow(role,slot) and not role.caster and not role.forms) then row.techniques=schooling(row.list,db.items[base.gear[slot]],item.info,slot) end
  row.direction,row.open=F.direction(row.list)
  -- The level at which a class learns mail or plate is not in the data: no reading until one is worn.
  local heavy=DeltaSimHeavyArmor[item.id]
  if heavy and not item.proven and not proven(base,heavy) and F.wearable(item)~=true then row.armor,row.direction,row.open=heavy,nil,"armor" end
  if F.trained(item.info)==false and not item.proven and F.wearable(item)~=true then row.untrained,row.direction,row.open=T("reason.untrained."..school(item.info)),nil,"untrained" end
  if role then S.roles.settle(row,base.gear,trial.gear) end
  row.setChanges=S.setChanges(M.setCounts(base.gear),M.setCounts(trial.gear),row.old,item.id)
  -- No fight below level 60: what a biome adds is said, never added to the numbers above.
  local notes=S.biomes.compare({},row.old,item.id)
  row.mobNotes=notes[1] and notes or nil
 end
 return row
end
function F.plan(base,item)
 local plan={level=S.live.level,rows={}}
 local before=F.total(base)
 for _,slot in ipairs(item.slots) do plan.rows[#plan.rows+1]=F.row(base,before,item,slot) end
 return plan
end
-- Ready before the first bag scan, which runs ahead of the first reading of the character.
local events=CreateFrame("Frame")
events:RegisterEvent("PLAYER_ENTERING_WORLD");events:RegisterEvent("PLAYER_REGEN_ENABLED")
pcall(events.RegisterEvent,events,"SKILL_LINES_CHANGED")
local learned
events:SetScript("OnEvent",function(_,event)
 if event~="PLAYER_ENTERING_WORLD" then
  -- A point of weapon skill, often won in the middle of a fight: read after it.
  if event=="SKILL_LINES_CHANGED" then learned=true end
  if learned and not InCombatLockdown() and not UnitAffectingCombat("player") then
   learned=nil;lines={}
   if F.available() and S.loot then S.loot.invalidate() end
  end
  return
 end
 lines={};M.forget()
 local level=UnitLevel("player")
 if type(level)=="number" and not (issecretvalue and issecretvalue(level)) then F.sync(level) end
end)
