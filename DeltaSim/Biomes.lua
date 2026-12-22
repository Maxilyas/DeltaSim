-- Biomes of the simulated fight: the areas of WoWSims (AreaType in proto/common.proto), their
-- names, the zones that have them and what an item gives there. Nothing is drawn here, and nothing
-- is chosen for the player: a fight has no biome until the player or a named boss gives it one.
local S,M,db,I=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSim.insights
local T,data=S.text,DeltaSimAreas
local B={list={},keys={}}
S.biomes=B
for id,key in ipairs({"forest","mountain","snow","desert","swamp","wasteland","haunted","cavern","volcanic","city",
 "day","night","water","spring","summer","autumn","winter"}) do
 B.list[id]={id=id,key=key,kind=id<=10 and "terrain" or id<=12 and "time" or id==13 and "water" or "season"}
 B.keys[key]=id
end
S.language.follow(function() for _,b in ipairs(B.list) do b.name=T("biome."..b.key) end end)
local snow=B.keys.snow
local function secret(v) return issecretvalue and issecretvalue(v) end
local function read(f)
 if type(f)~="function" then return end
 local ok,v=pcall(f)
 if ok and not secret(v) and type(v)=="string" and v~="" then return v end
end
-- Every biome of a zone, by AreaTable id. Nil when the database does not say.
function B.of(zone)
 return zone and data.zones[zone] and M.copy(data.zones[zone]) or nil
end
-- The place where the player stands: its biomes, its id and its name. The same name can be a zone and
-- a dungeon (Zul'Gurub, Uldaman), so the kind of instance must agree. A listed sub-zone comes first.
local kinds={none=0,party=1,raid=2,pvp=3}
function B.here()
 local kind,title=0
 if type(GetInstanceInfo)=="function" then
  local ok,name,instance=pcall(GetInstanceInfo)
  if not ok or secret(instance) then return end
  kind=kinds[instance]
  title=kind~=0 and not secret(name) and name or nil
 end
 for _,text in ipairs({read(GetSubZoneText) or false,read(GetRealZoneText) or false,title or false}) do
  for id in pairs(text and data.zones or {}) do
   if (data.kind[id] or 0)==kind and (I.zone(id)==text or DeltaSimSources.zones[id]==text) then return B.of(id),id,text end
  end
 end
end
function B.has(target,key)
 return M.areas(target)[B.keys[key] or key] or false
end
-- Ids of the fight's biomes, in the order of the list.
function B.active(target)
 local here,out=M.areas(target),{}
 for id=1,#B.list do if here[id] then out[#out+1]=id end end
 return out
end
-- One choice of the player. A fight has one time of day and one season (sim/core/target.go).
function B.set(target,key,on)
 local id=B.keys[key] or key
 local entry=B.list[id]
 if not target or not entry then return false end
 local set=target.biomes or {}
 if on and (entry.kind=="time" or entry.kind=="season") then
  for _,other in ipairs(B.list) do if other.kind==entry.kind then set[other.id]=nil end end
 end
 if id==snow then target.snowy=on and true or nil;set[id]=nil else set[id]=on and true or nil end
 target.biomes=next(set) and set or nil
 return true
end
-- Puts the fight in a zone, as WoWSims does: its biomes replace the terrain, and a flask that names the
-- zone works. The time of day, the season and the water stay. Without a zone the terrain is cleared.
function B.place(target,zone)
 for _,entry in ipairs(B.list) do if entry.kind=="terrain" then B.set(target,entry.id,false) end end
 target.zone=zone and data.flasks[zone] and zone or nil
 local list=B.of(zone)
 for _,id in ipairs(list or {}) do B.set(target,id,true) end
 return list
end
function B.clear(target) target.biomes,target.snowy,target.zone=nil,nil,nil end
-- Saved settings. A file of an earlier version has only `snowy` and `zone`, which keep their meaning.
function B.normalize(target)
 local set={}
 for id,on in pairs(type(target.biomes)=="table" and target.biomes or {}) do
  if on==true and id==snow then target.snowy=true elseif on==true and B.list[id] then set[id]=true end
 end
 target.biomes=next(set) and set or nil
end
-- What the place adds, or nil. Used wherever a fight is described, so that no bonus is silent.
function B.label(target)
 local names={}
 for _,id in ipairs(B.active(target)) do names[#names+1]=B.list[id].name end
 if target and target.zone then names[#names+1]=T("biome.flasks") end
 return names[1] and table.concat(names,", ") or nil
end

local function amount(v) return S.comma(string.format("%.4g",v)) end
local function where(areas)
 local names,other={},"biome.else"
 for _,id in ipairs(areas) do
  names[#names+1]=T("biome.in."..B.list[id].key)
  if B.list[id].kind=="time" or B.list[id].kind=="season" then other="biome.otherwise" end
 end
 return table.concat(names," "..T("biome.or").." "),T(other)
end
local function set(areas)
 local here={}
 for _,id in ipairs(areas) do here[id]=true end
 return here
end
-- Melee and ranged attack power, and the three critical chances, are one number on the tooltip.
local order={"str","agi","int","ap","rap","sp","holy","crit","sc","rcrit","cr","hr","er","pierce","mp5","spi","block","res"}
local function stats(bonus,base,areas)
 local out={}
 local place,other=where(areas)
 for _,k in ipairs(order) do
  local v=bonus[k]
  local twin=k=="rap" and bonus.ap or (k=="sc" or k=="rcrit") and bonus.crit
  if v and v~=twin then
   local from=base[k]
   out[#out+1]=from and T("biome.split",T("biome.stat."..k,amount(from+v)),place,k:find("^r?crit$") and S.percent(string.format("%.4g",from)) or amount(from),other)
    or T("biome.plus",T("biome.stat."..k,amount(v)),place)
  end
 end
 return table.concat(out,T("biome.and"))
end
local function factor(rule,base)
 local place=where(rule.areas)
 local key,only=next(base or {})
 if rule.amount and not rule.dur and key and not next(base,key) and S.texts["biome.stat."..key] then
  return stats({[key]=only*(rule.amount-1)},base,rule.areas)
 end
 return T(rule.dur and "biome.both" or rule.amount==2 and "biome.double" or "biome.more",place)
end
local function own(id,i)
 if i and i.areas then
  local out={}
  for area=1,#B.list do if i.areas[area] then out[#out+1]=stats(i.areas[area],i.stats or {},{area}) end end
  return table.concat(out,T("biome.and")),i.areas
 end
 local rule=id and data.items[id]
 if not rule then return end
 local place=where(rule.areas)
 local text
 if rule.amount then
  local row=DeltaSimItems.items[id]
  text=T("biome.use",factor(rule,row and row.onUse and row.onUse.stats))
 elseif rule.rate then text=T("biome.rate",place)
 elseif rule.hits then text=T("biome.hits",place)
 elseif rule.extra then text=T("biome.extra",amount((rule.extra.min+rule.extra.max)/2),place)
 elseif rule.school then text=T("biome.school")
 else text=T(rule.only and "biome.only" or "biome.linked",place) end
 return text,set(rule.areas)
end
local function state(text,areas,target)
 if not target then return text end
 local here=M.areas(target)
 for area in pairs(areas) do if here[area] then return text.." "..T("biome.on") end end
 return text.." "..T("biome.off")
end
-- One line for an item: its id, its catalog row, or an entry of Loot.parse. With a target, the line
-- says whether the fight counts the bonus. Nil when no biome changes the item.
function B.note(item,target)
 local id=type(item)=="table" and item.id or item
 local i=type(item)=="table" and (item.info or item) or db.items[id]
 local text,areas=own(type(id)=="number" and id,i)
 if text then return state(text,areas,target) end
end
-- The same for the bonus of a set, or nil: B.setNote(2136,5).
function B.setNote(id,pieces,target)
 local rule=(data.sets[id] or {})[pieces]
 if not rule then return end
 local model=DeltaSimItems.sets[id] and DeltaSimItems.sets[id].bonuses[pieces]
 local proc=model and model.procs and model.procs[1]
 local base=proc and proc.stats or db.sets[id] and db.sets[id][pieces]
 -- One critical chance, stated once for melee and spells.
 if base and base.crit then base={crit=base.crit} end
 return state(T("biome.set",pieces,factor(rule,base)),set(rule.areas),target)
end
-- Adds the lines of a comparison: both items, then the set bonus that the change gains or loses.
function B.compare(lines,old,new,target,before,after)
 local function put(label,id)
  local text=id and B.note(id,target)
  if text then lines[#lines+1]=T(label).."   ·   "..text end
 end
 if old~=new then put("biome.worn",old);put("biome.tested",new) end
 for id,list in pairs(before and after and data.sets or {}) do
  for pieces in pairs(list) do
   if ((before[id] or 0)>=pieces)~=((after[id] or 0)>=pieces) then
    lines[#lines+1]=(S.names.set(id) or "").."   ·   "..B.setNote(id,pieces,target)
   end
  end
 end
 return lines
end
