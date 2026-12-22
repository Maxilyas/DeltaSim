-- Common presentation and optional client integrations. Nothing here equips, buys or rolls.
local S,M,db,D=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimSources
local I={sources={"Donjon","Raid","Monde","Artisans","Quête","Marchand","JcJ","Réputation","Source inconnue"}}
S.insights=I
local function read(f,...)
 if type(f)~="function" then return end
 local ok,v=pcall(f,...)
 if ok and not (issecretvalue and issecretvalue(v)) then return v end
end
local function fighting() return InCombatLockdown() or UnitAffectingCombat("player") end
local function notice(text) print("|cff54f2dcDeltaSim|r  "..text) end
function I.explain(before,after,old,id)
 if S.ep then return S.ep.explain(before,after) end
 local list,stats={},{}
 local function diff(field,label,percent)
  local v=(after[field] or 0)-(before[field] or 0)
  if math.abs(v)<.005 then return end
  local value=(percent and string.format("%+.2f",v):gsub("0$",""):gsub("%.0$",""):gsub("%.",",").." %" or string.format("%+.0f",v))
  stats[#stats+1]=(v>0 and "|cff00ff00" or "|cffff6666")..value.." "..label.."|r"
 end
 if S.mana then if S.mana.hunter then diff("rap","PA à distance");diff("rangedCrit","critique à distance",true) else diff("sp","dégâts des sorts");diff("holy","dégâts du Sacré") end;diff("mana","mana") end
 diff("ap",S.mana and S.mana.hunter and "PA" or "puissance d’attaque");diff("agility","Agilité");diff("strength","Force")
 diff("hit","toucher",true);diff("crit","critique",true);diff("expertise","expertise",true)
 -- A weapon says more by its blows than by its statistics.
 for _,hand in ipairs({"mh","oh","bow"}) do
  local a,b=before[hand],after[hand]
  if a and b and a.speed and b.speed and (a.min~=b.min or a.max~=b.max or a.speed~=b.speed) then
   local gap=(b.min+b.max)/2/b.speed-(a.min+a.max)/2/a.speed
   local words={string.format("|cff%s%+.1f dégâts/s|r",gap>0 and "00ff00" or "ff6666",gap)}
   if a.speed~=b.speed then words[2]="|cffffffff"..S.text("cell.weaponSpeed",string.format("%.1f",b.speed),string.format("%.1f",a.speed)).."|r" end
   list[#list+1]=table.concat(words,"   "):gsub("(%d)%.(%d)","%1,%2")
  end
 end
 for i=1,#stats,3 do list[#list+1]=table.concat(stats,"   ",i,math.min(i+2,#stats)) end
 for _,hand in ipairs({"mh","oh","bow"}) do
  local first,last=DeltaSimEngine.SpecialMiss(before,hand),DeltaSimEngine.SpecialMiss(after,hand)
  if first and last and math.abs(first-last)>.005 and (hand=="mh" or last~=DeltaSimEngine.SpecialMiss(after,"mh") or first~=DeltaSimEngine.SpecialMiss(before,"mh")) then
   local side=S.text(hand=="bow" and "miss.bow" or hand=="mh" and "miss.mh" or "miss.oh")
   list[#list+1]=last<.005 and S.text("miss.none",side) or S.text(first<.005 and "miss.lost" or "miss.now",side,(string.format("%.1f",last):gsub("%.",",")),(string.format("%.1f",first):gsub("%.",",")))
  end
 end
 local info=DeltaSimEffectInfo
 for _,k in ipairs({id,old~=id and old or nil}) do
  -- An effect left out is told by the limits of the answer.
  if k and not M.partialItem(k) and info.tips[k] then list[#list+1]=(k==id and "Objet testé" or "Équipé").."   ·   "..info.tips[k] end
 end
 return list
end
-- Keep reliability separate from direction. Compare unrounded paired values,
-- including the exact boundary, and distinguish an exact tie from a noisy zero.
function I.dpsVerdict(row,partial,preview,interrupted)
 local identical=row.delta==0 and row.margin==0
 local uncertain=not identical and math.abs(row.delta)<=row.margin
 if partial then return "Calcul partiel","partial",uncertain end
 if interrupted then return "Aperçu arrêté","stopped",uncertain end
 if preview then return "Estimation","preview",uncertain end
 if identical then return "DPS identique","equal",false end
 if uncertain then return "Écart incertain","uncertain",true end
 if row.delta>0 then return "Gain probable","gain",false end
 return "Perte probable","loss",false
end
function I.summary(r,row)
 if not r or not row or not row.delta then return end
 if S.ep then return row.note or "Score d’équipement","ep",false end
 local partial=row.note or (not r.slotNotes and #r.notes>0)
 return I.dpsVerdict(row,partial,r.preview or r.n and r.n<60,r.interrupted)
end
function I.detailLines(r,row)
 local lines={}
 if not row or not row.delta then return lines end
 local label,_,uncertain=I.summary(r,row)
 lines[1]=label.."   ·   "..(S.ep and S.ep.profile().name or r.n.." combats")
 if uncertain then
  lines[#lines+1]=S.text("reason.uncertain")
 end
 for _,s in ipairs(row.details or {}) do lines[#lines+1]=s end
 if #r.rows==2 and r.best and r.best~=row then
  lines[#lines+1]="Meilleur écart estimé   ·   "..M.slotNames[r.best.slot]
 end
 if r.slotNotes then
  if row.note then lines[#lines+1]=row.note end
 else
  for i=1,math.min(2,#r.notes) do lines[#lines+1]=r.notes[i] end
 end
 return lines
end
function I.has(id)
 return S.state and S.state.wishes and S.state.wishes[id]
end
function I.toggle(id)
 if not S.state or not db.items[id] then notice("Utilise /dsim favori suivi d’un lien ou d’un identifiant d’objet.");return end
 local w=S.state.wishes or {};S.state.wishes=w
 w[id]=not w[id] or nil
 notice(S.text(w[id] and "wish.on" or "wish.off",S.names.of(id)))
 if S.auto then S.auto.refresh() end
 S.Draw()
end
local lastLoot={}
function I.alert(v)
 if not I.has(v.id) or fighting() then return end
 local now=time()
 if lastLoot[v.id] and now-lastLoot[v.id]<20 then return end
 lastLoot[v.id]=now
 notice("|cffffd27a"..S.text("wish.loot").."|r   ·   "..v.link)
end
local zoneNames={}
function I.zone(id)
 if not id or id==0 then return end
 if not zoneNames[id] then
  local name=read(C_Map and C_Map.GetAreaInfo,id)
  zoneNames[id]=(name and name~="" and name) or D.zones[id]
 end
 return zoneNames[id]
end
local unknown={{9,0,"Source inconnue",0}}
function I.where(id) return D.items[id] or unknown end
function I.label(src)
 if src[1]==5 then return S.text("from.quest",S.names.quest(src[5],src[3])) end
 if src[1]==7 then return S.text("from.pvp") end
 local zone=I.zone(src[2])
 local prefix=zone or (src[1]~=9 and I.sources[src[1]])
 local giver=S.names.giver(src)
 return prefix and prefix~=src[3] and prefix.."   ·   "..giver or giver
end
-- What a recipe asks for, as the client itself gives it (Blizzard_ProfessionsTemplates reads the same
-- table). The addon stores none of it. Nil when the client does not answer for this spell.
local recipes={}
local function recipe(e)
 local known=recipes[e.apply]
 if known~=nil then return known or nil end
 local ask=C_TradeSkillUI and C_TradeSkillUI.GetRecipeSchematic
 if type(ask)~="function" then return end
 local ok,s=pcall(ask,e.apply,false)
 local slots=ok and type(s)=="table" and type(s.reagentSlotSchematics)=="table" and s.reagentSlotSchematics
 local mats={}
 for _,slot in ipairs(slots or {}) do
  local first=slot.required and type(slot.reagents)=="table" and slot.reagents[1]
  local id,n=first and first.itemID,slot.quantityRequired
  if type(id)=="number" and type(n)=="number" and n>0 and not (issecretvalue and (issecretvalue(id) or issecretvalue(n))) then mats[#mats+1]=id;mats[#mats+1]=n end
 end
 recipes[e.apply]=#mats>0 and mats or false
 return recipes[e.apply] or nil
end
function I.cost(e)
 local a=Auctionator and Auctionator.API and Auctionator.API.v1
 -- A kit or a scope is an item of the catalogue. An enchant is a recipe of the game.
 local mats=D.costs[e.apply] or recipe(e)
 if not mats then return nil,"Composants inconnus" end
 if not a or not a.GetAuctionPriceByItemID then return nil,"Auctionator indisponible" end
 local total,lines=0,{}
 for j=1,#mats,2 do
  local id,n=mats[j],mats[j+1]
  local price=read(a.GetAuctionPriceByItemID,"DeltaSim",id)
  if type(price)~="number" or price<=0 then return nil,"Prix manquant pour l’objet #"..id end
  total=total+n*price
  lines[#lines+1]=string.format("%d × %s   ·   %.2f po",n,read(C_Item and C_Item.GetItemNameByID,id) or ("#"..id),n*price/10000)
 end
 return total/10000,table.concat(lines,"\n")
end
I.presets={{"Raid",180,63,5},{"Donjon",45,62,0},{"Trash",15,60,0},{"Burst",30,63,0}}
-- Write a scenario into a table of settings. The Combat page does it on a copy.
function I.scenario(d,n)
 local p=I.presets[n]
 d.duration,d.durationVariation,d.target.level=p[2],p[4],p[3]
 d.followTarget=false
 d.target.mob,d.target.family=nil,nil
 -- A scenario is no place in particular: no bonus of a biome or of a zone comes with it.
 S.biomes.clear(d.target)
 d.target.boss=nil;d.target.count=nil;d.target.pauseLen=nil;S.encounter.normalize(d)
end
function I.preset(n)
 local placed=S.biomes.label(DeltaSimDB.target)
 I.scenario(DeltaSimDB,n)
 S.changed("Scénario "..I.presets[n][1].." appliqué. Armure et affaiblissements conservés."..(placed and " "..S.text("biome.removed") or ""))
end
local types={Beast=1,["Bête"]=1,Demon=2,["Démon"]=2,Dragonkin=3,Draconien=3,Elemental=4,["Élémentaire"]=4,Giant=5,["Géant"]=5,Humanoid=6,["Humanoïde"]=6,Mechanical=7,["Mécanique"]=7,Undead=8,["Mort-vivant"]=8}
function I.target()
 local d=DeltaSimDB
 if not d or not d.followTarget or fighting() then return end
 local guid=read(UnitGUID,"target")
 local id=type(guid)=="string" and tonumber(guid:match("^Creature%-%d+%-%d+%-%d+%-%d+%-(%d+)"))
 if not id then return end
 local entry=D.bosses[id]
 local level=entry and entry[2] or read(UnitLevel,"target")
 if level==-1 then level=63 end
 if not level or level<60 or level>63 then return end
 local mob=entry and entry[3] or types[read(UnitCreatureType,"target")]
 local armor=entry and entry[4] or d.manualArmor or d.target.armor
 local t=d.target
 local boss=entry and id or nil
 if t.level==level and t.mob==mob and t.armor==armor and not t.family and t.boss==boss then return end
 -- A named boss brings the biomes of its zone, and takes them back. The player's own choice stays.
 if t.boss~=boss and (boss or t.boss) then S.biomes.place(t,DeltaSimAreas.bosses[boss]) end
 t.level,t.mob,t.armor,t.family=level,mob,armor,nil;t.boss=boss
 local biomes=S.biomes.label(t)
 S.changed((entry and entry[1] or "Cible niveau "..level).."   ·   "..(entry and "Armure WoWSims" or "Armure manuelle")..(biomes and "   ·   "..biomes or ""))
 S.Draw()
end
local aliases={["Blackrock Depths"]=1584,["Profondeurs de Rochenoire"]=1584,["Pic Rochenoire"]=1583,["Cœur du Magma"]=2717,["Repaire d’Onyxia"]=2159}
local lastZone
local pause=CreateFrame("Frame")
function I.zoneAlert()
 if fighting() then return end
 local name=read(GetInstanceInfo) or read(GetRealZoneText)
 if not name or name=="" or name==lastZone then return end
 local function here(zone) return zone==aliases[name] or D.zones[zone]==name or I.zone(zone)==name end
 local instance=false
 for zone in pairs(D.kind) do if here(zone) then instance=true;break end end
 if not S.state and not (instance and S.goals and S.read()) then return end
 lastZone=name
 local n,example=0
 local phase=S.planner.defaultPhase()
 for id in pairs(S.state.wishes or {}) do
  for _,where in ipairs(I.where(id)) do
   local zone=where[2]
   if zone~=0 and S.planner.fitsPhase(db.items[id],phase) and here(zone) then
    n=n+1;example=example or S.names.of(id);break
   end
  end
 end
 if n>0 then notice(name.."   ·   "..S.text(n>1 and "wish.heres" or "wish.here",n,example)..(n>1 and "   /dsim favoris" or "")) end
 if not instance or not S.goals then return end
 -- What is left to win here. Below level 60 it takes a few frames, at level 60 only what the goals page
 -- already measured is told.
 local function tell(late)
  if fighting() or lastZone~=name then return end
  -- A line of the chat stays as it was written: a moment for the names in the language of the game.
  if not late and S.goals.naming(here) then
   local left=1.5
   pause:SetScript("OnUpdate",function(self,dt) left=left-dt;if left<=0 then self:SetScript("OnUpdate",nil);tell(true) end end)
   return
  end
  local text,quests=S.goals.announce(here)
  if text then notice(name.."   ·   "..text) end
  if quests then notice(quests) end
 end
 if not S.goals.survey(tell) then tell() end
end
local events=CreateFrame("Frame")
for _,e in ipairs({"PLAYER_TARGET_CHANGED","PLAYER_REGEN_ENABLED","ZONE_CHANGED_NEW_AREA","PLAYER_ENTERING_WORLD"}) do events:RegisterEvent(e) end
events:SetScript("OnEvent",function(_,event)
 if not DeltaSimDB or fighting() or not S.supported() then return end
 if not S.state and event=="PLAYER_ENTERING_WORLD" then
  local chars=DeltaSimDB.characters
  local key=read(UnitGUID,"player")
  if chars and chars[key] and chars[key].wishes then S.read() end
 end
 if event~="ZONE_CHANGED_NEW_AREA" then I.target() end
 if event~="PLAYER_TARGET_CHANGED" then I.zoneAlert() end
end)
