-- Resolve damage sources from the current sheet, including extra attacks and item procs.
local S,M,D,db=DeltaSim,DeltaSimProfiles,DeltaSimData,DeltaSimCatalog
local spells={["Windfury Totem"]=8512,["Flametongue Totem"]=8227,Dismantle=435467}
local fallback={InstantPoison="Ability_Poisons",DeadlyPoison="Ability_Rogue_DualWeild",Ambush="Ability_Rogue_Ambush",Garrote="Ability_Rogue_Garrote"}
local consumables={["Dragonbreath Chili"]=12217,["Oil of Immolation"]=8956,["Shadow Oil"]=3824,["Frost Oil"]=3829,["Instant Toxin"]=5654}
local function item(id)
 local v=db.items[id] or db.consumes[id]
 return {id=id,icon=v and v.icon}
end
function S.damageIcons(b)
 local map={}
 local counts=M.setCounts(b.gear)
 -- picture: the one of the enchant. The client has none for what some of them send, and draws its own emblem.
 local function register(name,id,spell,texture,picture)
  if name and not map[name] then
   map[name]={id=id,spell=spell,icon=texture or (spell and DeltaSimSpellIcons[spell]) or (id and item(id).icon),picture=picture}
  end
 end
 for name,id in pairs(consumables) do register(name,id) end
 for name,id in pairs(spells) do register(name,nil,id) end
 for id in pairs(b.consumes) do if db.consumes[id] then register(db.consumes[id].name,id) end end
 local function addEffects(def,id,picture)
  if not def then return end
  if id then register(def.name,id) end
  for _,p in ipairs(def.procs or {}) do
   register(p.label or def.name,id,p.spell,nil,picture)
  end
 end
 for _,slot in ipairs(M.slots) do
  local id=b.gear[slot]
  if id then
   addEffects(DeltaSimItems.items[id],id)
   local set=db.items[id] and db.items[id].set
   if set and DeltaSimItems.sets[set] then
    for n,bonus in pairs(DeltaSimItems.sets[set].bonuses) do
     if (counts[set] or 0)>=n then addEffects(bonus,id) end
    end
   end
  end
  addEffects(DeltaSimItems.enchants[b.ench[slot]],nil,b.ench[slot] and (M.enchant(b,slot) or {}).icon)
 end
 register("Main Hand",b.gear[16]);register("Off Hand",b.gear[17])
 local ranks={Backstab=b.options.backstabRank9 and 9 or 8,Eviscerate=b.options.eviscerateRank9 and 9 or 8}
 for _,p in pairs(b.poisons) do
  if p.kind=="IP" then ranks.InstantPoison=p.rank elseif p.kind=="DP" then ranks.DeadlyPoison=p.rank end
 end
 return function(name)
  local base=name:gsub("^Extra Attack: ","")
  if map[base] then return map[base] end
  local key=base:gsub(" ",""):gsub("and","And")
  local r=D.ranks[key]
  if r and r.ids then
   local id=r.ids[ranks[key] or #r.ids]
   if id then return {spell=id,icon=DeltaSimSpellIcons[id] or fallback[key] or "Ability_Rogue_SliceDice"} end
  end
  if base=="Touch of the Grave" then return {icon="Spell_Shadow_LifeDrain02"} end
  return {icon="Ability_Rogue_SliceDice"}
 end
end
local function client(space,ask,id)
 if not id or not space or not space[ask] then return end
 local ok,text=pcall(space[ask],id)
 if ok and type(text)=="string" and not (issecretvalue and issecretvalue(text)) and text~="" then return text end
end
-- Sources without a spell of their own, or that share the one of another source. The two hands can throw two ranks of a
-- poison, and the client would name one of them.
local own={Paw=true,["Pet Attack"]=true,["Demon Attack"]=true,Hawk=true,["Deadly Poison"]=true,["Instant Poison"]=true,["Lightning Bolt overload"]=true,["Chain Lightning overload"]=true}
-- What a player calls a damage source. The engine writes in English: the client answers first, then
-- Texts.lua. The second value is set for the attacks that an item or a talent adds.
function S.sourceName(name,visual)
 if name=="Main Hand" or name=="Off Hand" then return S.text(name=="Main Hand" and "source.main" or "source.off") end
 local base,extra=name:gsub("^Extra Attack: ","")
 local plain,rank=base:match("^(.-) %(R(%d+)%)$")
 base=plain or base
 local text=not own[base] and client(C_Spell,"GetSpellName",visual.spell) or S.texts["source."..base] or client(C_Item,"GetItemNameByID",visual.id) or base
 return rank and S.text("source.rank",text,rank) or text,extra>0
end
-- What burns after the blow of a spell belongs to that spell for the player: one source instead of two records.
function S.sources(abilities)
 local out
 for name,v in pairs(abilities) do
  local base=name:match("^(.+) burn$")
  if base then
   if not out then out={};for k,q in pairs(abilities) do out[k]=q end end
   local both={}
   for _,q in ipairs({v,abilities[base] or {}}) do for k,n in pairs(q) do both[k]=type(n)=="number" and (both[k] or 0)+n or n end end
   out[name],out[base]=nil,both
  end
 end
 return out or abilities
end
-- Hunter, Paladin and Warrior name their own techniques and the pet.
if S.class and S.class.combat then
 local icons={
  ["Auto Shot"]=75,["Arcane Shot"]=14287,["Aimed Shot"]=20904,["Aimed Shot (R1)"]=19434,["Multi-Shot"]=2643,["Volley"]=14295,
  ["Serpent Sting"]=13555,["Serpent Sting (R4)"]=13551,["Sniper Shot"]=1310786,["Raptor Strike"]=14266,
  ["Mongoose Bite"]=14271,["Strider Kick"]=1317257,["Wing Clip"]=14268,["Immolation Trap"]=14305,
  ["Lacerating Strikes"]=1310536,["Summon Hawk"]=1293527,Hawk=1293527,Bite=17261,Claw=3009,
  ["Holy Strike"]=10333,["Seal of Command"]=20920,["Seal of Righteousness"]=20293,
  ["Judgement of Command"]=20968,["Judgement of Righteousness"]=20286,["Holy Shock"]=20930,
  ["Hammer of Wrath"]=24239,Consecration=20924,Exorcism=10314,Windfury=8512,
  ["Holy Shield"]=1239570,["Seal of Fury"]=20423,["Judgement of Fury"]=20414,Shieldsworn=1328544,["Templar's Bulwark"]=1311015,
  ["Eye for an Eye"]=9799,Reckoning=20177,["Retribution Aura"]=10301,Thorns=9910
 }
 if S.class.combat.warrior then icons={
  Bloodthirst=23894,["Mortal Strike"]=21553,Whirlwind=1680,["Heroic Strike"]=11567,Cleave=20569,Execute=20662,Overpower=11585,Slam=11605,
  ["Spearing Strike"]=1310222,Rend=11574,Hamstring=7373,["Sunder Armor"]=11597,["Deep Wounds"]=12834,["Sweeping Strikes"]=12292,
  ["Death Wish"]=12328,Recklessness=1719,["Berserker Rage"]=18499,["Reckless Swings"]=1329555,Bloodrage=2687,["Battle Shout"]=11551,["Shield Slam"]=23925,Revenge=11601,["Shield Block"]=2565,["Thunder Clap"]=11581,["Demoralizing Shout"]=11556,Retaliation=20230,
  ["Battle Stance"]=2457,["Berserker Stance"]=2458,["Extra Attack: Weaponmaster"]=1290261
 } end
 for _,a in pairs(S.class.petSkills or {}) do icons[a.name]=a.id end
 local other=S.damageIcons
 function S.damageIcons(b)
  local ask,own=other(b),S.class.combat
  -- An effect of a piece or of a set is named after it.
  local pieces={}
  if own.icon then
   for _,slot in ipairs(M.slots) do
    local i=db.items[b.gear[slot]]
    if i then pieces[i.name]=b.gear[slot];if i.set then pieces[db.setNames[i.set] or ""]=b.gear[slot] end end
   end
  end
  return function(name)
   if own.icon then
    local id=own.icon(name,b)
    if id then return {spell=id} elseif pieces[name] then return item(pieces[name]) end
   end
   if name=="Pet Attack" then return {icon="Ability_Hunter_Pet_"..(b.options.pet or "Raptor")} end
   if icons[name] then return {spell=icons[name]} end
   return ask(name)
  end
 end
end
