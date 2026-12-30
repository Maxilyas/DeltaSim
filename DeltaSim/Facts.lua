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
 -- True when they have just joined.
 if level and level>0 and level<60 then return DeltaSimArmory.extend()
 elseif level and level>=60 and DeltaSimArmory.shrink() then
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
F.order=order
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
-- A Hunter who shoots strikes nobody: neither Strength, nor the blows that an enemy dodges, nor a percentage of the blows
-- alone change his shots. Those of his shots have their own words.
local shooter=S.class and S.class.key=="HUNTER" and {str=true,er=true,exp=true,hit=true,crit=true,speed=true} or {}
-- A Rogue shoots or throws once, to call his enemy: what his bow deals is written in grey, whatever he knows of bows.
local idle=S.class and S.class.key=="ROGUE" and {[18]=true} or {}
-- Does a class without roles write this number in grey?
function F.grey(word) return caster[word] or shooter[word] and not S.path.strikes() or false end
-- Does it count as better or worse for the character of the moment?
function F.counts(word)
 local role=S.roles and S.roles.now
 if role then return role.count[word] or false end
 return not F.grey(word)
end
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
 if not stats then return end
 for k,v in pairs(stats) do
  dst[k]=(dst[k] or 0)+(scale and math.floor(v*scale/10000+.5) or v)
 end
end
-- Totals of a sheet: raw item, suffix, enchant and set numbers, and one weapon per hand. into: the last total that nobody reads any more, written
-- over.
function F.total(sheet,into)
 local t=into or {stats={},weapons={},hands={}}
 for k in pairs(t.stats) do t.stats[k]=nil end
 for k in pairs(t.weapons) do t.weapons[k]=nil end
 for _,slot in ipairs(M.slots) do
  local id=sheet.gear[slot]
  local i=db.items[id]
  if i and M.fits(i,slot) then
   add(t.stats,i.stats)
   local armor=DeltaSimArmor[id]
   if armor then t.stats.armorValue=(t.stats.armorValue or 0)+armor end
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
    local w=t.hands[slot] or {type=i.wt,speed=0,low=0,high=0,dps=0}
    w.type,w.speed,w.low,w.high,w.dps=i.wt,i.speed,low+flat,high+flat,(low+high)*.5/i.speed+flat/S.roles.pace(i)
    t.hands[slot],t.weapons[slot]=w,w
   end
  end
 end
 for id,n in pairs(M.setCounts(sheet.gear)) do
  for count,stats in pairs(db.setGives[id] or {}) do if n>=count then add(t.stats,stats) end end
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
   local counts=not role and not idle[slot] or role and S.roles.blow(role,slot) or false
   -- Under a twentieth, both read the same number on the pieces.
   if math.abs(new-old)>=.05 then
    blows[#blows+1]={key="dps",slot=slot,delta=new-old,from=a and a.dps,to=b and b.dps,low=b and b.low,high=b and b.high,neutral=not counts or nil}
   end
   -- The staff of a caster and the claws of a Druid: neither its speed nor its type says anything.
   if counts and not (role and (role.caster or role.forms)) then
    if a and b and a.speed~=b.speed then blows[#blows+1]={key="weaponSpeed",slot=slot,neutral=true,from=a.speed,to=b.speed} end
    if a and b and a.type~=b.type then blows[#blows+1]={key="weaponType",slot=slot,neutral=true,blocks=true,from=a.type,to=b.type} end
   end
  end
 end
 -- Two weapons against a two-handed one: each number says its hand.
 local right,left
 for _,fact in ipairs(blows) do if fact.key=="dps" then if fact.slot==16 then right=fact elseif fact.slot==17 then left=fact end end end
 if right and left then right.hand,left.hand=16,17 end
 for _,key in ipairs(role and role.order or order) do
  if key=="dps" then for _,fact in ipairs(blows) do list[#list+1]=fact end
  else
   local delta=(after.stats[key] or 0)-(before.stats[key] or 0)
   if math.abs(delta)>1e-9 then
    -- Nearly every piece that heals also hurts, and says it twice: the other half is not for this role.
    local other=role and (key=="heal" and "sp" or key=="sp" and "heal")
    -- The attack power of a piece serves the blows and the shots of a Hunter: said once, both counted (W.balance).
    local shots=(after.stats.rap or 0)-(before.stats.rap or 0)
    local both=not role and math.abs(shots-((after.stats.ap or 0)-(before.stats.ap or 0)))<1e-9
    if not (other and not role.count[key] and (role.count[other] or key=="heal") and after.stats[other]~=before.stats[other]) and not (key=="rap" and both) then
     list[#list+1]={key=key,delta=delta,neutral=not F.counts(key) or nil,both=key=="ap" and both and "rap" or nil}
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
-- What the effect of a weapon adds, in damage a second, when the reference gives both its damage and its rate: told beside
-- the numbers, never added to them. Neither the talents nor the Strength of the player are in it.
function F.effect(id) local i=id and db.items[id];return i and i.proc and not i.unrated and i.proc or nil end
-- Below level 60 the fights play these effects, and the three that no engine plays are in the answer as a guess (Beta.lua).
local function effects(old,new)
 local a,b=F.effect(new),F.effect(old)
 if not a and not b then return end
 if S.beta.on() then
  if a then return T(S.beta.guessed(new)>0 and "effect.guessed" or "effect.played",number(a)) end
  return S.beta.guessed(old)>0 and T("effect.mineGuessed",number(b)) or nil
 end
 local x,y=db.items[new],db.items[old]
 if a and b then return T("effect.both",number(a),number(b)) end
 if a then return T(y and y.effects and not y.stated and "effect.new" or "effect.only",number(a)) end
 return T(x.effects and not x.stated and "effect.old" or "effect.mine",number(b))
end
-- What is known at this level of one side (Beta.lua): a DPS, or the answer of a role that does not kill, in percent and in the words of its
-- side. The text that says it, its number, how sure it is.
function F.said(key,fact) return key..(fact.side and "."..fact.side or "") end
local function written(fact,text) return fact.side and S.percent(text) or S.comma(text) end
function F.gap(fact) return written(fact,string.format(math.abs(fact.delta)<9.95 and "%+.1f" or "%+.0f",fact.delta)) end
function F.within(fact) return written(fact,string.format("%.1f",math.max(.1,fact.margin))) end
-- "short": beside the tooltip of the game, which already writes the two ends of its blows.
function F.text(fact,short)
 if fact.key=="fights" then return T(F.said("fact.fights",fact),F.gap(fact),F.within(fact)) end
 if fact.key=="weaponSpeed" then return T("fact.weaponSpeed",number(fact.to),number(fact.from)) end
 if fact.key=="offHand" or fact.key=="freeHand" or fact.key=="oneHand" or fact.key=="spareHand" or fact.key=="bothHands" then return T("fact."..fact.key) end
 if fact.key=="mate" then return T("fact.mate",S.names.item(fact.id) or db.items[fact.id].name) end
 if fact.key=="skill" then return T(fact.mine and "fact.skillMine" or "fact.skill",fact.name,fact.rank,fact.max) end
 if fact.key=="weaponType" then return T("fact.weaponType",T("weapon."..tostring(fact.to)),T("weapon."..tostring(fact.from))) end
 local text=S.count(number(fact.delta,true),T("fact."..fact.key..(fact.hand or "")))
 if fact.key=="dps" and fact.low and not short then text=text.."   ("..T("fact.range",number(fact.low),number(fact.high))..")" end
 if fact.parts then
  local t={}
  for j,q in ipairs(fact.parts) do t[j]=S.count(number(q[2],true),T((S.texts["cell."..q[1]] and "cell." or S.texts["brief."..q[1]] and "brief." or "fact.")..q[1])) end
  text=text.."   ("..table.concat(t,", ")..")"
 end
 return text
end
-- Short text and tone for a cell of the window. The tooltip keeps the full words.
function F.cell(fact)
 -- What the fights of this level say (Beta.lua): never a colour of its own, the answer has one.
 if fact.key=="fights" then
  local text=math.abs(fact.delta)<.05 and T(F.said("cell.even",fact)) or T(F.said("cell.fights",fact),F.gap(fact))
  return {text=text,brief=fact.side and "≈ "..F.gap(fact) or text,tip=F.text(fact),side=fact.side or "kill",tone=math.abs(fact.delta)<=fact.margin and "close" or fact.delta>0 and "gain" or "loss"}
 end
 local hand=fact.hand or ""
 local key="cell."..fact.key..hand
 local text
 if fact.key=="weaponSpeed" then text=T(key,number(fact.to),number(fact.from))
 elseif fact.key=="skill" then text=T(fact.mine and "fact.skillMine" or key,S.brief(fact.name),fact.rank,fact.max)
 elseif fact.key=="freeHand" or fact.key=="oneHand" or fact.key=="spareHand" then text=T(key)
 -- The name of the other piece is long: it is in the tooltip, and beside the picture on the page of a slot.
 elseif fact.key=="mate" or fact.key=="bothHands" then text=T("brief."..fact.key)
 elseif not fact.delta then text=F.text(fact)
 else text=S.count(number(fact.delta,true),S.texts[key] and T(key) or T("fact."..fact.key)) end
 local brief=fact.key=="weaponSpeed" and T("cell.speedBrief",number(fact.to),number(fact.from)) or fact.key=="weaponType" and T("weapon."..tostring(fact.to)) or fact.key=="offHand" and T("brief.offHand")
   or fact.key=="unskilled" and fact.rank and T("brief.unskilled",fact.rank,fact.max) or fact.delta and S.texts["brief."..fact.key..hand] and S.count(number(fact.delta,true),T("brief."..fact.key..hand)) or nil
 local rank=fact.key=="unskilled" and fact.rank or nil
 return {text=text,tip=F.text(fact),brief=brief,short=rank and T("short.unskilled",rank) or fact.key=="weaponSpeed" and T("cell.speedShort",number(fact.to)) or nil,start=rank and true or nil,frees=fact.key=="freeHand" or nil,small=fact.key=="weaponSpeed" and T("small.speed",number(fact.to),number(fact.from)) or nil,side=S.path and S.path.side(fact),
  tone=fact.key=="freeHand" and "gain" or (fact.neutral or not fact.delta) and "neutral" or fact.delta>0 and "gain" or "loss"}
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
-- A dagger for a Paladin, plate for a Rogue: the catalog of a class leaves out what it can never learn, and the game writes it in red. Only
-- a kind that no piece of the catalog has is refused, by the number of the client. Nil when it does not say.
local heaviest={MAGE=1,PRIEST=1,WARLOCK=1,ROGUE=2,DRUID=2,HUNTER=3,SHAMAN=3}
local relics={[7]="PALADIN",[8]="DRUID",[9]="SHAMAN"}
-- Enum.ItemWeaponSubclass, by the words of the catalog. What fires is left aside: the catalog has it for whoever shoots.
local arms={[0]="Axe",[1]="Axe2",[4]="Mace",[5]="Mace2",[6]="Polearm2",[7]="Sword",[8]="Sword2",[10]="Staff2",[13]="Fist",[15]="Dagger"}
local kinds
function F.taught(link)
 local instant=C_Item and C_Item.GetItemInfoInstant or GetItemInfoInstant
 if type(instant)~="function" then return end
 local ok,_,_,_,_,_,class,kind=pcall(instant,link)
 if not ok or issecretvalue and (issecretvalue(class) or issecretvalue(kind)) or type(kind)~="number" then return end
 local me=S.class and S.class.key
 if class==4 then
  if relics[kind] then return relics[kind]==me end
  if kind==6 then return me=="WARRIOR" or me=="PALADIN" or me=="SHAMAN" end
  return kind>4 or kind<=(heaviest[me] or 4)
 end
 local name=class==2 and arms[kind]
 if not name then return end
 if not kinds then kinds={};for _,i in pairs(DeltaSimCatalog.items) do if i.wt then kinds[i.wt..(i.hand==4 and "2" or "")]=true end end end
 return kinds[name]==true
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
-- From so many points on, a skill that is behind is told: the numbers suppose a full one.
F.BEHIND=15
-- The weapon in his hands whose skill is the furthest behind: {own={name,rank,max}, slot, info}. Nil when none counts for his role.
function F.behind(gear,refused)
 local role,worst=S.roles.now,nil
 if role and (role.caster or role.forms) then return end
 for _,slot in ipairs(S.class.key=="HUNTER" and S.path.strikes()~="sv_melee" and {18} or {16,17}) do
  local i=db.items[gear[slot]]
  local own=i and i.low and (not role or S.roles.blow(role,slot)) and F.skill(i) or nil
  if own and own.max-own.rank>=F.BEHIND and not (refused and refused(slot,"skill")) and (not worst or own.rank<worst.own.rank) then worst={own=own,slot=slot,info=i} end
 end
 return worst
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
-- What a skill that is behind takes from his plain attacks at first, in percent, against a creature of his level. The Skills panel of the client writes
-- 0.04 % a point; the table of WoWSims says that nearly every plain blow becomes a glancing one. A Paladin settled it on 30 December 2026: 42 fights
-- with a mace from 176 to 217 of 225. More than thirty points behind the defense of the creature, a blow did 6 % of what it does with a full skill, as
-- this table says (docs/PROGRESSION.md). Never more than that measure. Written, never counted: the skill rises as he strikes, and the weapon stays.
local MOST=94
function F.early(own,ranged)
 local lag=math.max(0,5*S.live.level-own.skill)
 local table_=DeltaSimEngine and DeltaSimEngine.attackTable
 if lag==0 or not table_ then return 0 end
 local function worth(points)
  local h=table_(0,-points)
  local crit=math.max(0,.15-h.critSupp)
  -- A shot is neither parried nor dodged, and never glances.
  if ranged then return math.max(0,1-h.miss)*(1+crit) end
  local left=math.max(0,1-h.miss-h.dodge-h.parry)
  local glance=math.min(left,h.glance)
  left=left-glance
  return glance*(h.glanceMin+h.glanceMax)/2+left+math.min(left,crit)
 end
 return math.min(MOST,100*(1-worth(lag)/worth(0)))
end
-- The points that the skill of each weapon in his hands lacks: for a fight that took place, which is played as it was (Review.lua).
function F.lacking(gear)
 local out
 for _,slot in ipairs(S.class.key=="HUNTER" and {16,17,18} or {16,17}) do
  local i=db.items[gear[slot]]
  local own=i and i.low and F.skill(i) or nil
  local lag=own and 5*S.live.level-own.skill or 0
  if lag>0 then out=out or {};out[slot]=lag end
 end
 return out
end
-- A Rogue between a dagger and another weapon: his techniques change with it. Toward the one that his talents live on
-- (Path.lua), it is a trade-off, named by the second value. The other way, no number answers.
local function blades(old,new,slot)
 if S.class.key~="ROGUE" or slot~=16 or not old or (old.wt=="Dagger")==(new.wt=="Dagger") then return end
 return T("fact.dagger"),S.path.dagger()==(new.wt=="Dagger") and (new.wt=="Dagger" and "dagger" or "blade") or nil
end
local function schooling(list,old,new,slot)
 local id=school(new)
 local own=line(id)
 if not own or school(old)==id then return end
 local worn=line(school(old))
 local cost=F.early(own,new.ranged)
 -- A full skill for an empty hand is no news.
 if old or cost>=1 then list[#list+1]={key="skill",slot=slot,neutral=true,name=own.name,rank=own.rank,max=own.max} end
 -- The other way round: a number that he owes to the weapon in his hand, that he has not learned to hold yet.
 if worn and worn.skill<worn.max and F.early(worn,old.ranged)-cost>=10 then list[#list+1]={key="skill",slot=slot,neutral=true,mine=true,name=worn.name,rank=worn.rank,max=worn.max} end
 if cost>=1 then list[#list+1]={key="unskilled",slot=slot,delta=-cost,neutral=true,rank=own.rank,max=own.max} end
 -- Both types are learned and their skills are compared: the type itself hides nothing more, but the techniques of a Rogue.
 if old and not worn then return end
 local text,swap=blades(old,new,slot)
 if text and not swap then return text end
 for _,fact in ipairs(list) do if fact.key=="weaponType" and fact.slot==slot then fact.blocks=nil end end
 return text,swap
end
-- The same for a type that he never learned: a weapon master teaches it, and it starts from one.
local function novice(new)
 return {key="unskilled",slot=nil,delta=-F.early({skill=1},new and new.ranged),neutral=true,rank=1,max=5*S.live.level}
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
-- The total of the other outfit: nothing keeps it once its row is made.
local tried
-- One slot, from the totals of the worn equipment and at the worn enchant. mate is the object {id,suffix} that comes in
-- the left hand with it, for who holds a staff today (Goals.lua): the list says its name.
function F.row(base,before,item,slot,mate)
 local trial,err,code,lost=S.loot.trial(base,item,slot,true)
 local plain
 -- An enchant that is not in the data would hide everything else. Leave it out of both sides and say so. At level 60
 -- the simulation still refuses.
 if code=="enchant_unknown" then
  local bare=M.copy(base)
  bare.ench[slot]=nil
  trial,err,code=S.loot.trial(bare,item,slot,true)
  if trial then before,plain=F.total(bare),true end
 end
 if trial and slot==17 and item.info.wt~="Shield" and item.info.wt~="OffHand" and F.dual()==false then
  trial,err,code=nil,T("reason.dual"),"dual"
 end
 if trial and mate then
  local ok,why=M.equip(trial,17,mate.id)
  if ok then trial.suffix[17]=mate.suffix else trial,err,code=nil,why,"equip" end
 end
 local row={slot=slot,old=base.gear[slot],bare=base.gear[slot]==nil or nil,error=err,code=code,plain=plain,mate=mate}
 if trial then
  local e=M.enchant(trial,slot)
  row.ench,row.enchantName,row.enchantLost=trial.ench[slot],e and S.describe.enchant(e),lost and S.describe.enchant(lost)
  tried=F.total(trial,tried)
  local after=tried
  row.list=F.diff(before,after)
  -- What changes in the other hand says so, even when nothing changes in this one.
  for _,fact in ipairs(row.list) do if fact.key=="dps" and fact.slot~=slot and fact.slot~=18 then fact.hand=fact.slot end end
  local role=S.roles and S.roles.now
  if role then S.roles.weigh(row.list,row.old,item.id,before) end
  -- A two-handed weapon empties the off hand. Its numbers are in the list: name the cause.
  if slot~=17 and base.gear[17] and not trial.gear[17] then row.list[#row.list+1]={key="offHand",neutral=true}
  -- Nothing is lost today, but nothing can be put there any more: who holds one weapon alone is told.
  elseif slot==16 and item.info.hand==4 and (db.items[base.gear[16]] or {hand=4}).hand~=4 and not base.gear[17] then row.list[#row.list+1]={key="bothHands",neutral=true} end
  if mate then row.list[#row.list+1]={key="mate",id=mate.id,neutral=true} end
  local strikes=weapons[slot] and (not role and not idle[slot] or role and S.roles.blow(role,slot) and not role.caster and not role.forms)
  if strikes then row.techniques,row.swap=schooling(row.list,db.items[base.gear[slot]],item.info,slot) end
  row.direction,row.open=F.direction(row.list)
  -- Better numbers, and two techniques less or more: never a plain gain.
  if row.swap and row.direction=="gain" then row.direction,row.open=nil,"mixed" end
  -- A tank who holds a two-hander has no hand for his shield. The one-handed weapon that frees it says so before what it
  -- costs: a trade-off whose best part is not in its numbers.
  if role and slot==16 and S.roles.shield(role) and item.info.hand~=4 and (db.items[base.gear[16]] or {}).hand==4 then
   table.insert(row.list,1,{key="freeHand"})
   if row.direction=="loss" or row.open=="mixed" then row.direction,row.open,row.hands=nil,"mixed",true end
  -- The same for a caster who holds a staff and owns nothing for the other hand. A weapon worth half of the staff leaves the
  -- answer open: an object can give the rest.
  elseif role and role.caster and slot==16 and not mate and row.direction=="loss" and item.info.hand~=4 and (db.items[base.gear[16]] or {}).hand==4
    and S.path.measure(item.id,item.suffix,16)>=.5*S.path.measure(base.gear[16],base.suffix[16],16) then
   table.insert(row.list,1,{key="spareHand",neutral=true})
   row.direction,row.open,row.hands=nil,"mixed","object"
  end
  -- The level at which a class learns mail or plate is not in the data: no reading until one is worn.
  local heavy=DeltaSimHeavyArmor[item.id]
  if heavy and not item.proven and not proven(base,heavy) and F.wearable(item)~=true then row.armor,row.direction,row.open=heavy,nil,"armor" end
  if weapons[slot] then
   row.told=effects(row.old,item.id)
   local kind,talent,share=S.path.craft(item.id,row.old,slot)
   if kind then row.craft=T("craft."..kind,S.names.spell(talent) or "Hack and Slash",share) end
   -- Told beside the numbers, and weighed with them (Path.lua): two weapons of the same damage are not worth the same when
   -- one of them adds seven points a second.
   local more=(F.effect(item.id) or 0)-(F.effect(row.old) or 0)
   if more~=0 then row.list.effect={slot=slot,delta=more} end
  end
  -- What rises weighed against what falls (Path.lua): a trade-off whose balance holds whatever the weights is no trade-off any
  -- more, and a gain that the speed of the weapon or an hour of practice can turn is one.
  -- What names this exchange for the lists that are read again: not with another enchant than the worn one.
  row.list.fights=S.beta.tell(base,trial,slot,F.near,before,after,not plain and (mate and item.key.."+"..mate.id.."/"..(mate.suffix or 0) or item.key) or nil)
  row.tilt=S.path.tilt(row,item.id,base)
  if not row.swap and not row.hands then
   -- Gains and losses whose number is within its margin, with nothing heavier on its side: too close, as at level 60.
   local fights=row.open=="mixed" and row.tilt.sure and row.list.fights
   if fights and math.abs(fights.delta)<=fights.margin and not S.verdict.against({tilt=row.tilt,facts=row.list,direction=row.tilt.sure}) then row.close=true
   elseif row.open=="mixed" and row.tilt.sure then row.direction,row.open,row.weighed=row.tilt.sure,nil,true
   elseif row.direction and row.direction~="equal" and not row.open and row.tilt.told~=row.direction then row.direction,row.open=nil,"mixed" end
  -- Between a dagger and another weapon the techniques change too: worse only when nothing can make up for it.
  elseif row.swap and row.direction=="loss" and row.tilt.told~="loss" then row.direction,row.open=nil,"mixed" end
  if role then S.roles.settle(row,base.gear,trial.gear) end
  -- An effect that nobody counts can be all that keeps the numbers from answering, or all that a trinket has: it is his to read.
  if row.direction=="equal" or row.open=="effect" or row.open=="mixed" and row.tilt.told and not row.tilt.sure then
   local more,less=S.roles.beyond(base.gear,trial.gear,row.direction=="equal")
   if more or less then
    row.beyond=row.beyond or T(more and less and more~=less and "limit.both" or more or less)
    row.unread=more=="limit.new" and "new" or not more and less=="limit.old" and "old" or nil
    if row.direction=="equal" then row.direction,row.open=nil,"effect" end
   end
  end
  -- A two-hander whose numbers are all better still leaves a tank without his shield: never a plain gain to him.
  if role and slot==16 and row.direction=="gain" and item.info.hand==4 and S.roles.shield(role) then row.direction,row.open,row.weighed,row.unshielded=nil,"mixed",nil,true end
  if F.trained(item.info)==false and not item.proven and F.wearable(item)~=true then
   -- Neither the claws of a Druid nor spells use the skill of a weapon: to them it is an errand to a weapon master, from
   -- level 20 for a polearm. The weapon that a class quest gives is worth the errand to everybody. once keeps what the
   -- numbers say, for the pieces worth going for (Roles.lua).
   -- To who strikes with it, it is the trip and an hour of practice: worth them when it brings much more than his own.
   local free=role and (role.caster or role.forms) or S.path.given(item.id)
   local text,swap=blades(db.items[row.old],item.info,slot)
   row.id=item.id
   row.errand=not free and strikes and not (text and not swap) and S.path.errand(row,slot,base.suffix[slot]) or nil
   if (free or row.errand) and (item.info.wt~="Polearm" or S.live.level>=20) then
    -- Its numbers, once the type is learned: the skill is all that kept them from answering.
    local rest={};for _,fact in ipairs(row.list) do if fact.key~="weaponType" then rest[#rest+1]=fact end end
    row.once=row.open=="type" and {F.direction(rest)} or {row.direction,row.open}
    if row.errand then
     local low=novice(item.info);low.slot=slot;row.list[#row.list+1]=low
     row.techniques,row.swap=text,swap
    end
   else row.errand=nil end
   row.untrained,row.direction,row.open,row.weighed=T("reason.untrained."..school(item.info)),nil,"untrained",nil
  end
  row.setChanges=S.setChanges(M.setCounts(base.gear),M.setCounts(trial.gear),row.old,item.id)
  -- No fight below level 60: what a biome adds is said, never added to the numbers above.
  local notes=S.biomes.compare({},row.old,item.id)
  row.mobNotes=notes[1] and notes or nil
 end
 return row
end
-- Who strikes with neither hand and holds a staff: a one-handed weapon is only half of what takes its place. The best object
-- that the character already owns for the other hand, or nil.
function F.company(base,item)
 local role=S.roles and S.roles.now
 if not role or not role.caster or (db.items[base.gear[16]] or {}).hand~=4 or item and (item.info.hand==4 or not item.info.low) then return end
 local best
 for _,list in ipairs({S.loot.bags,S.loot.bank}) do for _,one in ipairs(list or {}) do
  local i=db.items[one.id]
  if i and not i.low and M.fits(i,17) and (F.required(one) or 0)<=S.live.level then
   local v=S.path.measure(one.id,one.suffix,17)
   if v>0 and (not best or v>best.v or v==best.v and one.id<best.id) then best={id=one.id,suffix=one.suffix,v=v} end
  end
 end end
 return best
end
function F.plan(base,item)
 local plan={level=S.live.level,rows={}}
 local before=F.total(base)
 F.near=item.key
 for _,slot in ipairs(item.slots) do
  local row=F.row(base,before,item,slot)
  -- Read together when that says more than the weapon alone, unless it is better on its own already.
  local mate=slot==16 and row.list and row.direction~="gain" and F.company(base,item)
  if mate then
   local pair=F.row(base,before,item,slot,mate)
   local function weight(r) local up,down=S.path.balance(r.list);return up-down end
   if pair.list and weight(pair)>weight(row) then row=pair end
  end
  plan.rows[#plan.rows+1]=row
 end
 F.near=nil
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
