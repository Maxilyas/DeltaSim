-- Characters that nobody chose, for tests/any_check.py: an outfit, enchants, a group, drinks and an enemy drawn by lot. Only what
-- the reference plays too: no habit of the workshop, no effect that the addon says it does not count, no weapon too low for it.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local class=DeltaSimClasses.active
local presets=class.builds or DeltaSimPresets
local D=class.combat
anyCases={}
local C=anyCases
local races=({ROGUE={"Human","Orc","Undead","Troll","NightElf","Gnome","Dwarf"},HUNTER={"Orc","Troll","Tauren","NightElf","Dwarf"},PALADIN={"Human","Dwarf"},WARRIOR={"Human","Orc","Troll","Tauren","NightElf","Gnome","Dwarf","Undead"},
 MAGE={"Human","Gnome","Undead","Troll"},PRIEST={"Human","Dwarf","NightElf","Undead","Troll"},WARLOCK={"Human","Orc","Gnome","Undead"},SHAMAN={"Orc","Troll","Tauren"},DRUID={"NightElf","Tauren"}})[class.key]
-- What is drawn. anyCases.only={level=true} leaves the rest as the raid of the page has it, to find where a gap comes from.
local function drawn(word) return not C.only or C.only[word] end
-- Pieces by slot, in a fixed order.
local pools={}
local function pool(slot)
 if pools[slot] then return pools[slot] end
 local list={}
 for id,i in pairs(db.items) do
  if M.fits(i,slot) and (i.phase or 0)<=DeltaSimSources.release.current and (i.ilvl or 0)>=50 and (DeltaSimLevels[id] or 60)>=45 and not i.leveling and not M.partialItem(id) then list[#list+1]=id end
 end
 table.sort(list);pools[slot]=list
 return list
end
local builds,odd={}
-- WoWSims gives here the damage alone: those who hold and who heal are compared by tank_check.py and heal_check.py.
for j,x in ipairs(presets) do if (not x.role or S.roles.find(x.role).side=="kill") and (not class.engines and (not class.fights or not x.role or class.fights[x.role]) or class.engines and class.engines[x.role]==class.engine) then builds[#builds+1]=j end end
-- anyCases.odd: talents that no guide advises. Twenty-one points or more in one tree, most of the others in a second one, each way
-- in its turn; a talent is most often taken to its last rank. Two times in three his weapons come from the whole catalogue too, and
-- a Hunter has any beast. The list of priorities is then the one that the addon settles for these talents.
local WAYS={{1,2},{2,1},{3,1},{1,3},{2,3},{3,2}}
function odd(k,b)
 local seed=(k*104729+7)%2147483647
 local function u() seed=seed*16807%2147483647;return seed/2147483647 end
 local function pick(t) return t[math.floor(u()*#t)+1] end
 for _=1,4 do u() end
 local t,way=C.talents and C.talents[k] or {},WAYS[(k-1)%6+1]
 if not next(t) then
  local first=21+math.floor(u()*16)
  local second=math.min(51-first,math.floor((.6+.4*u())*(51-first)+.5))
  for j,points in pairs({[way[1]]=first,[way[2]]=second,[6-way[1]-way[2]]=51-first-second}) do
   local spent,list=0,DeltaSimData.talentTrees[j].talents
   while spent<points do
    local open={}
    for _,v in ipairs(list) do
     local root=DeltaSimPrereqs[v.key]
     local most
     for _,w in ipairs(list) do if w.key==root then most=w.max end end
     if (t[v.key] or 0)<v.max and spent>=5*v.row and (not root or t[root]==most) then for _=1,1+v.row do open[#open+1]=v end end
    end
    if #open==0 then break end
    local v=pick(open)
    local n=math.min(points-spent,v.max-(t[v.key] or 0))
    if u()<.2 then n=math.min(n,1+math.floor(u()*n)) end
    t[v.key]=(t[v.key] or 0)+n;spent=spent+n
   end
  end
 end
 if not M.validTalents(t) then return end
 b.talents=t
 if D then D.auto(b) else b.options={} end
 if D and D.beside then b.options.pet=pick({"Cat","Wolf","Boar","Raptor","WindSerpent","Bear","CarrionBird","Scorpid","Crab","PetNone"}) end
 for _,slot in ipairs({16,17}) do
  local daggers=class.key=="ROGUE" and t.Mutilate
  if daggers or u()<.66 then
   local list={}
   for _,id in ipairs(pool(slot)) do if not daggers or db.items[id].wt=="Dagger" then list[#list+1]=id end end
   if #list>0 and (slot==16 or db.items[b.gear[16]].hand~=4) then
    local z=M.copy(b)
    if M.equip(z,slot,pick(list)) then for key,v in pairs(z) do b[key]=v end end
   end
  end
 end
 if db.items[b.gear[16]].hand==4 then b.gear[17],b.ench[17],b.suffix[17]=nil,nil,nil end
 return true
end
function C.points(t) return M.points(t,1).."/"..M.points(t,2).."/"..M.points(t,3) end
function C.draw(k,change)
 local seed=(k*7919+13)%2147483647
 local function u() seed=seed*16807%2147483647;return seed/2147483647 end
 local function pick(t) return t[math.floor(u()*#t)+1] end
 local function maybe(p) return u()<p end
 local race=pick(races)
 local b=M.preset(builds[(k-1)%#builds+1],true,drawn("race") and race or races[1])
 if b.gear[16]==nil then return end
 -- ---- the outfit: a third of the slots changes, with its enchant and its suffix.
 for _,slot in ipairs(M.slots) do
  local list=pool(slot)
  if #list>0 and maybe(change or .33) and drawn("gear") then
   local id=pick(list)
   if M.canEquip(b.gear,slot,id) and (slot~=17 or db.items[b.gear[16]] and db.items[b.gear[16]].hand~=4) then
    local z=M.copy(b)
    if M.equip(z,slot,id) then b=z end
   end
  end
  local i=db.items[b.gear[slot]]
  if i and maybe(.3) and drawn("enchants") then
   local fits={};for _,e in ipairs(db.enchants) do if M.enchantFits(e,i) and (e.phase or 0)<=DeltaSimSources.release.current and not M.partialEnchant(e) then fits[#fits+1]=e.id end end
   table.sort(fits)
   if #fits>0 then b.ench[slot]=pick(fits) end
  end
  if i and i.suffixes and maybe(.8) then b.suffix[slot]=pick(i.suffixes) end
 end
 -- ---- the group and the drinks.
 if C.odd and not odd(k,b) then return end
 local names={};for name in pairs(b.buffs) do names[#names+1]=name end;table.sort(names)
 -- What he casts on himself stays: the list of the page casts it whatever its settings say.
 for _,name in ipairs(names) do if maybe(.25) and drawn("buffs") and not (D and D.own and D.own[name]) then M.toggleBuff(b,name) end end
 local food={};for id in pairs(M.food or {}) do food[#food+1]=id end;table.sort(food)
 b.consumes={}
 for _,id in ipairs(food) do if db.consumes[id] and db.consumes[id].kind~=5 and id~=10646 and maybe(.5) and drawn("food") then M.toggleFood(b,id) end end
 for _,slot in ipairs({16,17}) do
  b.stones[slot]=nil
  local fits={};for id,x in pairs(db.consumes) do if x.kind==6 and (x.level or 60)>=45 and M.stoneFits(db.items[b.gear[slot]],x) and id~=13603 and id~=13701 and id~=13699 and id~=13700 and id~=13602 then fits[#fits+1]=id end end
  table.sort(fits)
  if #fits>0 and maybe(.5) and drawn("stones") then b.stones[slot]=pick(fits) end
 end
 -- ---- the enemy.
 local level,armor,mob=pick({63,63,63,62,61,60}),pick({3731,3731,4500,3000,2000}),maybe(.5) and math.floor(u()*8)+1 or nil
 local t={level=drawn("level") and level or 63,armor=drawn("armor") and armor or 3731,mob=drawn("mob") and mob or nil}
 for _,word in ipairs({"sunder","curseOfRecklessness","curseOfElements","giftOfArthas"}) do if maybe(.7) or not drawn("debuffs") then t[word]=true end end
 if maybe(C.only and .8 or .15) and drawn("count") then t.count=math.floor(u()*3)+2 end
 local length=pick({60,90,120,180,240})
 if C.odd then length,t.count=k%4<2 and 180 or 45,k%3==0 and 4 or nil end
 if C.seconds then length=C.seconds end
 if C.count then t.count=C.count>1 and C.count or nil end
 local d={duration=drawn("length") and length or 180,durationVariation=0,rates={},target=t}
 -- anyCases.turn: the same character with one piece changed, another one for each number.
 if C.turn then
  seed=(k*15485863+C.turn*7919+3)%2147483647
  local z
  for _=1,40 do
   u()
   local slot=pick(M.slots)
   local list=pool(slot)
   local id=#list>0 and pick(list)
   if id and id~=b.gear[slot] and b.gear[slot] and (slot<16 or (db.items[id].hand==4)==(db.items[b.gear[slot]].hand==4)) then
    z=M.copy(b)
    if M.equip(z,slot,id) and not M.build(z,d).error then C.turned={slot,b.gear[slot],id};break end
    z=nil
   end
  end
  if not z then return end
  b=z
 end
 for key,v in pairs(C.habits or {}) do b.options[key]=v end
 local p=M.build(b,d)
 if p.error then return end
 return b,d,p
end
local function style(b,p)
 if class.key=="ROGUE" then local o=p and p.options or b.options or {};return ((o.useSnD==nil and (b.talents.ImprovedSliceAndDice or 0)>=3 or o.useSnD) and "slice" or "plain")..(o.backstab and not (p and p.target.front) and "backstab" or "") end
 if class.combat and class.combat.key and class.combat.key:find("%.") then return class.combat.key:match("%.(.*)") end
 if class.key=="HUNTER" and b.talents.summonHawk and (p.options.style=="mm" or p.options.style=="sv") then return "bm" end -- the switch of the page that casts his hawks
 if class.key=="SHAMAN" and not b.talents.lightningMastery and not (b.options or {}).noChain then return "elemental_chain" end
 if class.key=="MAGE" then
  local one=p.options.style
  if one:find("^frost") and one~="frostfire" then return one end
  return one..(one=="arcane" and not b.talents.arcaneBlast and "_bolt" or "")..((p.target.count or 1)>2 and not (b.options or {}).noFlamestrike and "_strike" or "")
 end
 if class.key=="WARLOCK" and p.options.style=="wrack" and not b.talents.wrack then return "wrack_bolt" end
 if class.key=="WARLOCK" and b.talents.siphonLife and not (b.options or {}).noSiphon and (p.options.style=="destruction" or p.options.style:find("^demo")) then return p.options.style.."_siphon" end
 -- A list that follows the talents and the weapon is settled in the profile.
 return p.options and p.options.style or D and D.style and D.style(b)
end
C.races,C.builds,C.style=races,builds,style -- for tests/short.py
-- One talent more or less than a build of the page, raid and drinks of the page: what each one is worth on both sides. Its row and its
-- root do not count (`loose`).
function C.each(j,key,rank,seconds,count)
 local b=M.preset(builds[j],true,races[1])
 if key then b.talents[key]=rank>0 and rank or nil;b.loose=true end
 if class.key=="ROGUE" then b.options={} end
 local d={duration=seconds or 180,durationVariation=0,rates={},target={level=63,armor=3731,sunder=true,curseOfRecklessness=true,curseOfElements=true,giftOfArthas=true,count=count}}
 local p=M.build(b,d)
 if p.error then return end
 return S.exchange.fight(b,d),style(b,p),p,(b.talents[key] or 0)
end
-- The text for the reference, and what this engine makes of the same character.
function C.text(k,change)
 local b,d,p=C.draw(k,change)
 if not b then return end
 return S.exchange.fight(b,d),style(b,p),#p.warnings
end
function C.run(k,n,change)
 local b,d,p=C.draw(k,change)
 return DeltaSimEngine.Run(p,n,k),p,b,d
end
-- One line a character, to read a gap: what differs from the outfit that it started from.
function C.words(k,change)
 local b,d=C.draw(k,change)
 local out={b.race,d.duration.." s","niveau "..d.target.level,"armure "..d.target.armor}
 if d.target.mob then out[#out+1]="type "..d.target.mob end
 if d.target.count then out[#out+1]=d.target.count.." cibles" end
 local start=M.preset(builds[(k-1)%#builds+1],true,"Human")
 for _,slot in ipairs(M.slots) do
  local id=b.gear[slot]
  if id~=start.gear[slot] or b.ench[slot]~=start.ench[slot] or b.suffix[slot]~=start.suffix[slot] then
   out[#out+1]=slot.."="..tostring(id).." "..(id and db.items[id].name or "vide")..(b.ench[slot]~=start.ench[slot] and "/"..tostring(b.ench[slot]) or "")..(b.suffix[slot] and "~"..b.suffix[slot] or "")
  end
 end
 local names={};for name in pairs(start.buffs) do if not b.buffs[name] then names[#names+1]="-"..name end end
 for id in pairs(b.consumes) do names[#names+1]=db.consumes[id].name end
 for slot,id in pairs(b.stones) do names[#names+1]=slot..":"..db.consumes[id].name end
 for word in pairs(d.target) do if d.target[word]==true then names[#names+1]=word end end
 table.sort(names)
 local own={};if C.odd then for key,n in pairs(b.talents) do own[#own+1]=key..":"..n end end
 table.sort(own)
 return table.concat(out," | ").." | "..table.concat(names,", ")..(#own>0 and " | "..C.points(b.talents).." "..table.concat(own," ") or "")
end
