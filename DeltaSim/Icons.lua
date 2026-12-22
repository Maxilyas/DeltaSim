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
 local function register(name,id,spell,texture)
  if name and not map[name] then
   map[name]={id=id,spell=spell,icon=texture or (spell and DeltaSimSpellIcons[spell]) or (id and item(id).icon)}
  end
 end
 for name,id in pairs(consumables) do register(name,id) end
 for name,id in pairs(spells) do register(name,nil,id) end
 for id in pairs(b.consumes) do if db.consumes[id] then register(db.consumes[id].name,id) end end
 local function addEffects(def,id)
  if not def then return end
  if id then register(def.name,id) end
  for _,p in ipairs(def.procs or {}) do
   register(p.label or def.name,id,p.spell)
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
  addEffects(DeltaSimItems.enchants[b.ench[slot]])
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
-- Sources without a spell of their own, or that share the one of another source.
local own={["Pet Attack"]=true,Hawk=true}
-- What a player calls a damage source. The engine writes in English: the client answers first, then
-- Texts.lua. The second value is set for the attacks that an item or a talent adds.
function S.sourceName(name,visual)
 if name=="Main Hand" or name=="Off Hand" then return M.slotNames[name=="Main Hand" and 16 or 17] end
 local base,extra=name:gsub("^Extra Attack: ","")
 local plain,rank=base:match("^(.-) %(R(%d+)%)$")
 base=plain or base
 local text=not own[base] and client(C_Spell,"GetSpellName",visual.spell) or S.texts["source."..base] or client(C_Item,"GetItemNameByID",visual.id) or base
 return rank and S.text("source.rank",text,rank) or text,extra>0
end
