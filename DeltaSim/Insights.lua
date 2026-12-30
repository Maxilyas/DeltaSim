-- Common presentation and optional client integrations. Nothing here equips, buys or rolls.
local S,M,db,D=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimSources
local T=S.text
local I={sources={}}
S.insights=I
S.language.follow(function() for j=1,10 do I.sources[j]=T("kind."..j) end end)
local function read(f,...)
 if type(f)~="function" then return end
 local ok,v=pcall(f,...)
 if ok and not (issecretvalue and issecretvalue(v)) then return v end
end
local function fighting() return InCombatLockdown() or UnitAffectingCombat("player") end
local function notice(text) print("|cff54f2dcDeltaSim|r  "..text) end
-- " (+0.4)": what one statistic is worth (Shares.lua). The tooltip writes the unit, once (Hover.lua).
function I.share(n) return " ("..S.comma(string.format(math.abs(n)<9.95 and "%+.1f" or "%+.0f",n))..")" end
-- by: what each number of the sheet is worth. Strength and Agility are inside the others then.
function I.explain(before,after,old,id,by)
 if S.ep then return S.ep.explain(before,after) end
 local list,stats={},{}
 local function of(p,field) return type(field)=="function" and field(p) or p[field] or 0 end
 local function diff(field,label,percent)
  local v=of(after,field)-of(before,field)
  if math.abs(v)<.005 or by and (field=="strength" or field=="agility") then return end
  local value=percent and S.percent((string.format("%+.2f",v):gsub("0$",""):gsub("%.0$",""))) or string.format("%+.0f",v)
  stats[#stats+1]=(v>0 and "|cff00ff00" or "|cffff6666")..value.." "..T(label:find("%.") and label or "diff."..label)..(by and by[field] and I.share(by[field]) or "").."|r"
 end
 local own=S.mana and S.roles.now and S.roles.now.side=="hold" and S.mana.holds or S.mana and S.mana.lines
 if own then
  for _,q in ipairs(own) do if not (q[4] and (after[q[4]] or 0)~=(before[q[4]] or 0)) then diff(q[1],q[2],q[3]) end end
 else
  if S.mana and not S.mana.warrior then if S.mana.hunter then diff("rap","rap");diff("rangedCrit","rcrit",true) else diff("sp","sp");diff("holy","holy") end;diff("mana","mana") end
  diff("ap",S.mana and S.mana.hunter and "ap" or "power");diff("agility","agi");diff("strength","str")
  diff("hit","hit",true);diff("crit","crit",true);diff("expertise","er",true)
 end
 -- Half of what some bracers bring is here: a point of skill makes every blow and every poison land more often.
 for _,hand in ipairs({"mh","oh","bow"}) do
  local a,b=before[hand],after[hand]
  local v=a and b and (b.skill or 0)-(a.skill or 0) or 0
  if v~=0 then stats[#stats+1]=(v>0 and "|cff00ff00" or "|cffff6666")..string.format("%+.0f",v).." "..T("diff.skill").."|r";break end
 end
 -- The fights are those of a trained hand. A new type of weapon asks for some training first.
 local fresh=db.items[id]
 if fresh and fresh.low and old~=id then
  local own=S.facts.skill(fresh)
  local worn=S.facts.skill(db.items[old])
  if own==false then list[#list+1]="|cffffc04d"..T("skill.none").."|r"
  elseif own and own.rank<own.max-4 and not (worn and worn.name==own.name) then list[#list+1]="|cffffc04d"..T("fact.skillFull",own.name,own.rank,own.max).."|r" end
 end
 -- A weapon says more by its blows than by its statistics.
 for _,hand in ipairs({"mh","oh","bow"}) do
  local a,b=before[hand],after[hand]
  if a and b and a.speed and b.speed and (a.min~=b.min or a.max~=b.max or a.speed~=b.speed) then
   local gap=(b.min+b.max)/2/b.speed-(a.min+a.max)/2/a.speed
   local words={"|cff"..(gap>0 and "00ff00" or "ff6666")..T("diff.dps",gap)..(by and by.blow and I.share(by.blow) or "").."|r"}
   if a.speed~=b.speed then words[2]="|cffffffff"..T("cell.weaponSpeed",string.format("%.1f",b.speed),string.format("%.1f",a.speed)).."|r" end
   list[#list+1]=S.numbers(table.concat(words,"   "))
  end
 end
 -- Three on a line, or as many as the panel holds when their names are long.
 local wide=own and 56
 local first,letters=1,0
 for i=1,#stats do
  letters=letters+3+#(stats[i]:gsub("|cff%x%x%x%x%x%x",""):gsub("|r",""):gsub("[\128-\191]",""))
  local text=stats[i+1] and wide and stats[i+1]:gsub("|cff%x%x%x%x%x%x",""):gsub("|r",""):gsub("[\128-\191]","") or ""
  if i==#stats or i-first==2 or wide and letters+#text>wide then list[#list+1]=table.concat(stats,"   ",first,i);first,letters=i+1,0 end
 end
 for _,hand in ipairs({"mh","oh","bow"}) do
  local first,last=DeltaSimEngine.SpecialMiss(before,hand),DeltaSimEngine.SpecialMiss(after,hand)
  if first and last and math.abs(first-last)>.005 and (hand=="mh" or last~=DeltaSimEngine.SpecialMiss(after,"mh") or first~=DeltaSimEngine.SpecialMiss(before,"mh")) then
   local side=T("miss."..hand)
   list[#list+1]=last<.005 and T("miss.none",side) or T(first<.005 and "miss.lost" or "miss.now",side,S.comma(string.format("%.1f",last)),S.comma(string.format("%.1f",first)))
  end
 end
 local info=DeltaSimEffectInfo
 for _,k in ipairs({id,old~=id and old or nil}) do
  -- An effect left out is told by the limits of the answer.
  local tip=k and not M.partialItem(k) and (S.mana and S.mana.guards and S.mana.guards(k) or info.tips[k] and S.note(info.tips[k]))
  if tip then
   local text=T(k==id and "biome.tested" or "biome.worn").."   ·   "..tip
   -- The effects of a caster are told in whole sentences: the end goes on the next line.
   while wide and S.native.width(text,13)>400 do
    local at=0
    for j in text:gmatch("()[,:] ") do if S.native.width(text:sub(1,j),13)<=400 then at=j end end
    if at==0 then break end
    list[#list+1],text=text:sub(1,at),text:sub(at+2)
   end
   list[#list+1]=text
  end
 end
 return list
end
-- Keep reliability separate from direction. Compare unrounded paired values,
-- including the exact boundary, and distinguish an exact tie from a noisy zero.
function I.dpsVerdict(row,partial,preview,interrupted)
 local identical=row.delta==0 and row.margin==0 and not row.apart
 local uncertain=not identical and math.abs(row.delta)<=row.margin
 if partial then return T("status.partial"),"partial",uncertain end
 if interrupted then return T("status.halted"),"stopped",uncertain end
 if preview then return T("status.preview"),"preview",uncertain end
 if identical then return T("status.same"),"equal",false end
 if uncertain then return T("status.uncertain"),"uncertain",true end
 if row.delta>0 then return T("status.gain"),"gain",false end
 return T("status.loss"),"loss",false
end
function I.summary(r,row)
 if not r or not row or not row.delta then return end
 if S.ep then return row.note or T("status.points"),"ep",false end
 local partial=row.note or (not r.slotNotes and #r.notes>0)
 return I.dpsVerdict(row,partial,r.preview or r.n and r.n<60,r.interrupted)
end
function I.detailLines(r,row)
 local lines={}
 if not row or not row.delta then return lines end
 local label,_,uncertain=I.summary(r,row)
 lines[1]=label.."   ·   "..(S.ep and S.ep.profile().name or T("tip.samples",r.n))
 if uncertain then
  lines[#lines+1]=T("reason.uncertain")
 end
 for _,s in ipairs(row.details or {}) do lines[#lines+1]=s end
 if #r.rows==2 and r.best and r.best~=row then
  lines[#lines+1]=T("diff.best",M.slotNames[r.best.slot])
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
 if not S.state or not db.items[id] then notice(T("wish.help"));return end
 local w=S.state.wishes or {};S.state.wishes=w
 w[id]=not w[id] or nil
 notice(T(w[id] and "wish.on" or "wish.off",S.names.of(id)))
 if S.auto then S.auto.refresh() end
 S.Draw()
end
local lastLoot={}
function I.alert(v)
 -- A roll does not wait for the end of a fight.
 if not I.has(v.id) or fighting() and not v.roll then return end
 local now=time()
 if lastLoot[v.id] and now-lastLoot[v.id]<20 then return end
 lastLoot[v.id]=now
 notice("|cffffd27a"..T("wish.loot").."|r   ·   "..v.link)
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
local unknown,sold={{9,0,"",0}},{{10,0,"",0}}
-- These ones do not bind before they are worn: somebody can sell them. Thousands of names, one bit each, thirty-two in a number.
local traded
function I.traded(id)
 if not traded then
  traded={}
  for n in (D.traded or ""):gmatch("%d+") do local at=math.floor(n/32);traded[at]=(traded[at] or 0)+2^(n%32) end
 end
 local bits=traded[math.floor(id/32)]
 return bits~=nil and math.floor(bits/2^(id%32))%2==1
end
function I.where(id) return D.items[id] or I.traded(id) and sold or unknown end
-- What a piece costs at the auction house, in gold, as Auctionator last saw it. Nil without it, without a price, or when
-- that was more than a week ago.
-- sold: nobody has to ask whether it is for sale.
local function linked(id) local _,link=C_Item.GetItemInfo(id);return link end
-- By the link of the piece, as its own tooltips are: the number alone can hold another price. By the number when the link is not
-- there yet, or for a version that does not know links.
local function quoted(a,what,id)
 local link=a[what.."ByItemLink"] and C_Item and C_Item.GetItemInfo and read(linked,id)
 local value=type(link)=="string" and read(a[what.."ByItemLink"],"DeltaSim",link)
 if type(value)~="number" then value=a[what.."ByItemID"] and read(a[what.."ByItemID"],"DeltaSim",id) end
 return type(value)=="number" and value or nil
end
function I.price(id,sold)
 local a=Auctionator and Auctionator.API and Auctionator.API.v1
 if not a or not (sold or I.traded(id)) then return end
 local age=quoted(a,"GetAuctionAge",id)
 if age and age>7 then return end
 local price=quoted(a,"GetAuctionPrice",id)
 return price and price>0 and price/10000 or nil
end
function I.gold(price) return T("slot.gold",S.comma(string.format(price<10 and "%.1f" or "%.0f",math.max(.1,price)))) end
-- Who has it. The database writes the trades and one more word in French, two more in English for what any monster of a
-- place may drop, and the rest is a name of the client.
function I.who(src)
 if src[3]=="Trash" or src[3]=="Multiple NPCs" then return S.text("from.several") end
 return src[1]>=9 and I.sources[src[1]] or S.texts["craft."..src[3]] or S.names.giver(src)
end
function I.label(src)
 if src[1]==5 then return S.text("from.quest",S.names.quest(src[5],src[3])) end
 if src[1]==7 then return S.text("from.pvp") end
 local zone=I.zone(src[2])
 local prefix=zone or (src[1]<9 and I.sources[src[1]])
 local who=I.who(src)
 return prefix and prefix~=who and prefix~=src[3] and prefix.."   ·   "..who or who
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
 if not mats then return nil,T("cost.materials") end
 if not a or not a.GetAuctionPriceByItemID then return nil,T("cost.auctionator") end
 local total,lines=0,{}
 for j=1,#mats,2 do
  local id,n=mats[j],mats[j+1]
  local price=read(a.GetAuctionPriceByItemID,"DeltaSim",id)
  if type(price)~="number" or price<=0 then return nil,T("cost.price",id) end
  total=total+n*price
  lines[#lines+1]=T("cost.line",n,read(C_Item and C_Item.GetItemNameByID,id) or ("#"..id),n*price/10000)
 end
 return total/10000,table.concat(lines,"\n")
end
-- "8,4 po", for a line that has no room for the materials. Nil when it is unknown.
function I.priced(e)
 local cost=I.cost(e)
 return cost and T("slot.gold",S.comma(string.format(cost<10 and "%.1f" or "%.0f",cost))) or nil
end
-- Name, seconds, level of the target, and how far the length goes on each side. An exact length would let one blow at the very end
-- decide between two weapons: in fifteen seconds, five swings or four. The last word: a player alone has the creature in front of him.
-- It parries, it blocks, it strikes, and nobody stabs it in the back. In a group it looks at somebody else.
I.presets={{"raid",180,63,5},{"dungeon",45,62,5},{"trash",15,60,5,true},{"burst",30,63,5}}
-- Write a scenario into a table of settings. The Combat page does it on a copy.
function I.scenario(d,n)
 local p=I.presets[n]
 d.duration,d.durationVariation,d.target.level,d.target.front=p[2],p[4],p[3],p[5]
 d.followTarget=false
 d.target.mob,d.target.family=nil,nil
 -- A scenario is no place in particular: no bonus of a biome or of a zone comes with it.
 S.biomes.clear(d.target)
 d.target.boss=nil;d.target.count=nil;d.target.pauseLen=nil;S.encounter.normalize(d)
end
function I.preset(n)
 local placed=S.biomes.label(DeltaSimDB.target)
 I.scenario(DeltaSimDB,n)
 S.changed(T("ui.scenario",T("scenario."..I.presets[n][1]))..(placed and " "..S.text("biome.removed") or ""))
end
-- What the target is, by the number that the client gives after its name, the same in every language. The names are for a client without it.
local numbers={[1]=1,[2]=3,[3]=2,[4]=4,[5]=5,[6]=8,[7]=6,[9]=7}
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
 local ok,name,number=pcall(UnitCreatureType or function() end,"target")
 local secret=issecretvalue or function() end
 local mob=entry and entry[3] or ok and (not secret(number) and numbers[number or 0] or not secret(name) and types[name or 0]) or nil
 local armor=entry and entry[4] or d.manualArmor or d.target.armor
 local t=d.target
 local boss=entry and id or nil
 if t.level==level and t.mob==mob and t.armor==armor and not t.family and t.boss==boss then return end
 -- A named boss brings the biomes of its zone, and takes them back. The player's own choice stays.
 if t.boss~=boss and (boss or t.boss) then S.biomes.place(t,DeltaSimAreas.bosses[boss]) end
 t.level,t.mob,t.armor,t.family=level,mob,armor,nil;t.boss=boss
 local biomes=S.biomes.label(t)
 S.changed((entry and entry[1] or T("encounter.level",level)).."   ·   "..T(entry and "encounter.known" or "encounter.manual")..(biomes and "   ·   "..biomes or ""))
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
 if n>0 then notice(name.."   ·   "..T(n>1 and "wish.heres" or "wish.here",n,example)..(n>1 and "   /dsim "..T("wish.word") or "")) end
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
