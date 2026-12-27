-- The equipment of the class that is playing, out of the single table of Gear.lua. The texts of that class are
-- compiled and everything else is let go: the other rows never become tables. Measured in docs/CLASSES.md.
local gear=DeltaSimGear
DeltaSimGear=nil
DeltaSimCatalog=DeltaSimCatalog or {}
DeltaSimSources=DeltaSimSources or {}
local db,sources=DeltaSimCatalog,DeltaSimSources
-- The independent reference harness loads the Rogue without the registry.
local class=DeltaSimClasses and DeltaSimClasses.active
local key=class and class.key or not DeltaSimClasses and "ROGUE" or nil
local A={}
DeltaSimArmory=A
-- Required level, mail (3) or plate (4), and printed armor of each piece. Nil when the reference does not say.
local function clear()
 DeltaSimLevels,DeltaSimHeavyArmor,DeltaSimArmor={},{},{}
 db.items,db.enchants,db.suffixes,db.setNames,db.setSteps,db.setGives,db.setOpen={},{},{},{},{},{},{}
 sources.items,sources.costs,sources.phase={},{},{}
end
clear()
if not key then return end

-- ---- what each engine reads. These two classes keep the numbers they always had, not one more: a new column would
-- change the lists and the comparisons that their tests hold still. A class without a line here keeps everything: each
-- of its roles says which numbers are its own (Roles.lua).
local function words(text) local t={};for word in text:gmatch("%S+") do t[word]=true end return t end
local rates=" hit sh crit sc speed exp"
local mana="str agi sta int sp holy pierce spi mana ap rap hr cr haste arp er mp5 holyHit rspeed rhit rcrit"..rates
local kept=({ROGUE=words("str agi sta int sp fire nature pierce ap hr cr haste arp er hp phys"..rates),HUNTER=words(mana)})[key]
-- The Paladin's pieces carry more, for the roles that heal and hold. His fights read this and leave the rest aside
-- (ManaProfiles.lua).
A.fights=words(mana.." mh oh bow")
-- Their pieces known below level 60 only also carry these.
local low=kept and key~="ROGUE" and words(mana.." fire nature hp phys") or kept
local function trim(stats,keep) for k in pairs(stats) do if not keep[k] then stats[k]=nil end end end
local function fit(rows,keep,early)
 for _,i in pairs(rows) do
  local c=getmetatable(i)
  if early then c.effects=nil end
  trim(i.stats,keep)
  for _,stats in pairs(i.mobs or {}) do trim(stats,keep) end
  for _,stats in pairs(i.areas or {}) do stats.heal=nil end
  -- To the Rogue, a piece whose numbers say everything has no effect left to describe.
  if key=="ROGUE" then c.effects,c.special,c.petBonus=c.effects and not c.stated or nil,nil,nil end
  c.stated=nil
 end
end

-- ---- pieces
-- A piece keeps what is its own and finds the rest in c, that it shares with the pieces of the same kind: half of the memory.
local function common(c) c.__index=c;return c end
local open="local i,l,h,a,w,p,s,m,k=...\n"
-- True when the text of a group of pieces was read. A client can lack loadstring, or refuse it: never an error here.
local function compile(rows,text)
 local ok,run=pcall(loadstring,open..text,"Gear.lua")
 return ok and type(run)=="function" and pcall(run,rows,DeltaSimLevels,DeltaSimHeavyArmor,DeltaSimArmor,sources.items,gear.places,gear.suffixes,setmetatable,common)
end
local waiting={}
for _,part in ipairs(gear and gear.parts or {}) do
 if part[1]:find(key,1,true) then
  if part.early then waiting[#waiting+1]=part[2] elseif not A.refused and not compile(db.items,part[2]) then A.refused=true end
 end
end
-- Without its pieces the class is put aside, as one that DeltaSim does not know, and the player is told why (UI.lua).
if A.refused or not gear then
 A.refused=true;clear();gear=nil
 function A.extend() end
 function A.shrink() end
 if DeltaSimClasses then DeltaSimClasses.active=nil end
 return
end
if kept then fit(db.items,kept) end
-- Starting gear, white pieces and random greens. They join the catalogue when the character needs them (Facts.lua).
DeltaSimLeveling=waiting
-- both: the engine of the class leaves a role out, which still reads them at level 60. Their texts stay for it.
local early
function A.extend(both)
 if early or not DeltaSimLeveling then return end
 early={}
 for _,text in ipairs(DeltaSimLeveling) do if not compile(early,text) then break end end
 if low then fit(early,low,true) end
 for id,i in pairs(early) do db.items[id]=i end
 if not both then DeltaSimLeveling,gear=nil,nil end
 return true
end
-- What had joined leaves again: true when something did. The texts go too: nobody comes back from level 60.
function A.shrink(both)
 local joined=early~=nil
 for id in pairs(early or {}) do
  db.items[id],sources.items[id],DeltaSimLevels[id],DeltaSimHeavyArmor[id],DeltaSimArmor[id]=nil,nil,nil,nil,nil
 end
 early=nil
 if not both then DeltaSimLeveling,gear=nil,nil end
 return joined
end

-- ---- enchants, suffixes and sets. The numbers of the set bonuses were measured on a Rogue. The Paladin's fights have
-- always counted them (ManaProfiles.lua). Where nothing fights, what a set gives is read from the spells of its bonuses:
-- setSteps, the numbers of pieces that give something; setGives, the statistics given there; setOpen, where it does
-- something else, that no comparison counts.
if not kept and key~="PALADIN" then db.sets={} end
for _,row in ipairs(gear.enchants) do
 if row[1]:find(key,1,true) then
  local e=row[2]
  if kept then trim(e.stats,kept) end
  -- The Rogue has one hand for objects and no shield, staff or two-handed weapon: one word is enough.
  if key=="ROGUE" then e.off,e.rule=e.rule==5 or nil,nil end
  db.enchants[#db.enchants+1]=e
  sources.phase[e.apply]=e.phase
  -- A kit or a scope costs itself. The reagents of an enchant are read from the client in game (Insights.lua).
  if e.product and (e.name:find("Armor Kit",1,true) or e.name:find("Scope",1,true)) then sources.costs[e.apply]={e.product,1} end
 end
end
for id,s in pairs(gear.random) do
 if kept then trim(s.stats,kept);trim(s.extra,kept) end
 db.suffixes[id]=s
end
for _,i in pairs(db.items) do
 local set=i.set and gear.sets[i.set]
 if set and not db.setNames[i.set] then
  db.setNames[i.set],db.setSteps[i.set],db.setGives[i.set],db.setOpen[i.set]=set[1],set[2],set[3],{}
  for _,n in ipairs(set[4]) do db.setOpen[i.set][n]=true end
  if kept then for _,stats in pairs(set[3]) do trim(stats,kept) end end
 end
end
gear.parts,gear.enchants,gear.random,gear.sets=nil,nil,nil,nil
