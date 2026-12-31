-- The outfits that the player keeps in the equipment manager of the game: one to strike, one to hold, one to heal (docs/TENUES.md).
-- A piece is compared with the one of every outfit, for what that outfit is there for, beside the answer for what he wears.
-- DeltaSim reads them. It never saves, changes or puts one on.
local S,M,C,db=DeltaSim,DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog
local L,T=S.loot,S.text
-- list: the outfits in the order of the game, each one with its role. stamp: another number each time that one of them changes.
local W={list={},stamp=0}
S.wardrobe=W
-- In a tooltip that stays short. Shift shows them all.
W.most=4
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function plain(v) return not (issecretvalue and issecretvalue(v)) end
-- What the client answers, and nothing at all when it hides one part of it.
local function ask(f,...)
 if type(f)~="function" then return end
 local out={pcall(f,...)}
 if not out[1] then return end
 for j=2,10 do if not plain(out[j]) then return end end
 return unpack(out,2,10)
end

-- ---- what an outfit holds
-- Where a piece is, in one number: worn, in a bag, in the bank. The client reads it this way (EquipmentManager_GetLocationData).
local WORN,BAG,BANK=0x100000,0x200000,0x400000
local function linkAt(at)
 local function has(flag) return math.floor(at/flag)%2==1 end
 local slot=at%WORN
 if not has(BAG) then return (has(WORN) or has(BANK)) and ask(GetInventoryItemLink,"player",slot) or nil end
 local bag=math.floor(slot/256)+(has(BANK) and (ITEM_INVENTORY_BANK_BAG_OFFSET or 5) or 0)
 return ask(C_Container and C_Container.GetContainerItemLink,bag,slot%256)
end
-- The piece itself carries its enchant and its suffix. A bank that is closed does not answer: as it was when it was last seen.
local function piece(id,at)
 local link=type(at)=="number" and at>1 and linkAt(at)
 local item=type(link)=="string" and L.parse(link)
 if item and item.id==id then return item end
 for _,list in ipairs({L.bags,L.bank}) do for _,v in ipairs(list) do if v.id==id then return v end end end
 for _,seen in ipairs(S.state and S.state.bankSeen or {}) do
  if C.LinkParts(seen.link)==id then return L.parse(seen.link) end
 end
end
-- The client calls lost whatever lies in a bank that is closed, and the player would be told to save again an outfit that is whole. What
-- each outfit had there is remembered: by outfit then by slot, a link (state.banked). Without a memory of it, the bank as it was last seen.
local function stored(mine,slot,held)
 local known=type(held)=="number" and held>0 and held or nil
 local item=mine[slot] and L.parse(mine[slot])
 -- The bank is open, and was read: what is not in it is gone.
 local gone=L.bankOpen and L.bankWaiting and item
 for _,v in ipairs(gone and L.bank or {}) do if v.id==item.id then gone=false end end
 if item and not gone and (not known or item.id==known) then return item end
 if not known then return end
 local found,several
 local function look(v)
  if not v or v.id~=known then return end
  if found and (found.suffix~=v.suffix or found.ench~=v.ench) then several=true end
  found=found or v
 end
 for _,v in ipairs(L.bank) do look(v) end
 if not found then for _,seen in ipairs(S.state and S.state.bankSeen or {}) do if C.LinkParts(seen.link)==known then look(L.parse(seen.link)) end end end
 return found and (several and {id=known} or found) or nil
end
-- What nobody wears to fight: a fishing pole, by its kind for the client, and the carrot of a rider.
local CARROT=11122
local function tool(slot,id)
 if id==CARROT then return true end
 if slot~=16 then return false end
 local class,kind=select(6,ask(C_Item and C_Item.GetItemInfoInstant or GetItemInfoInstant,id))
 return class==2 and kind==20
end
-- same: the places that this outfit leaves as they are, those that the player set aside and those whose piece is gone. The game
-- too keeps there what is worn. vague: a piece that nobody can read, no answer for its place. away: how many wait in the bank.
local function build(id)
 local name,icon,_,on,count,worn,_,lost=ask(C_EquipmentSet.GetEquipmentSetInfo,id)
 if type(name)~="string" then return end
 local ids,places,skip=ask(C_EquipmentSet.GetItemIDs,id),ask(C_EquipmentSet.GetItemLocations,id),ask(C_EquipmentSet.GetIgnoredSlots,id)
 if type(ids)~="table" then return end
 local o={id=id,name=name,icon=type(icon)=="number" and icon or nil,on=on==true,share=(count or 0)>0 and (worn or 0)/count or 0,count=count,wears=worn or 0,lost=lost or 0,away=0,gear={},ench={},suffix={},same={},vague={}}
 local all=S.state and S.state.banked or {}
 local mine,kept=all[id] or {},{}
 for _,slot in ipairs(M.slots) do
  local held,at=ids[slot],type(places)=="table" and places[slot] or nil
  local aside=type(skip)=="table" and skip[slot]
  local far=not aside and at==-1 and stored(mine,slot,held)
  -- An empty place is said by its location, whatever number comes with it.
  if far then
   local info=db.items[far.id]
   o.away,o.gear[slot],o.ench[slot],o.suffix[slot],kept[slot]=o.away+1,far.id,far.ench,far.suffix,far.link
   o.tool=o.tool or tool(slot,far.id)
   if not info or info.suffix and not far.suffix then o.vague[slot]=true end
  elseif aside or at~=0 and (at==1 or at==-1 or type(held)~="number" or held<0) then o.same[slot]=true
  elseif at~=0 and held>0 then
   local info=db.items[held]
   local item=info and piece(held,at)
   o.gear[slot]=held
   o.tool=o.tool or tool(slot,held)
   if item then o.ench[slot],o.suffix[slot]=item.ench,item.suffix end
   if type(at)=="number" and math.floor(at/BANK)%2==1 then o.banked=(o.banked or 0)+1;kept[slot]=item and item.link end
   if not info or info.suffix and not o.suffix[slot] then o.vague[slot]=true end
  end
 end
 o.lost=math.max(0,o.lost-o.away)
 o.away=o.away+(o.banked or 0)
 if S.state then all[id]=next(kept) and kept or nil;S.state.banked=next(all) and all or nil end
 return o
end

-- ---- what it is there for: the player says so, else its name does, else its pieces.
local roles=S.roles.list
-- The start of a word, without its accents. Several of them for two sides say nothing.
local called={arms={"armes","arms"},fury={"fury","fureur","furie"},retribution={"ret ","retri","vindic"},holy={"holy","sacre"},shadow={"shadow","ombre"},smite={"smite","chati"},
 disc={"disc"},elemental={"ele"},enhancement={"enh","ameli"},restoration={"resto","resta"},balance={"balance","equil","boom","moonk","selen"},cat={"cat","chat","felin"},
 bear={"bear","ours"},frost={"frost","givre"},fire={"fire","feu"},arcane={"arcan"},affliction={"affli"},demonology={"demon"},destruction={"destr"}}
local sides={hold={"tank","prot","def ","defen"},heal={"heal","soin","soign"},kill={"dps","degat","damage","solo","farm","quest","quete","level"}}
-- Nobody fights in these.
local idle={"pech","fish","montur","mount","ville","town","rp "}
local letters={["à"]="a",["â"]="a",["ä"]="a",["ç"]="c",["é"]="e",["è"]="e",["ê"]="e",["ë"]="e",["î"]="i",["ï"]="i",["ô"]="o",["ö"]="o",["ù"]="u",["û"]="u",["ü"]="u",
 ["À"]="a",["Â"]="a",["Ç"]="c",["É"]="e",["È"]="e",["Ê"]="e",["Î"]="i",["Ô"]="o",["Û"]="u"}
local function words(name) return " "..name:gsub("\195[\128-\191]",letters):lower():gsub("[^%a\128-\255]+"," ").." " end
local function says(text,list) for _,word in ipairs(list or {}) do if text:find(" "..word,1,true) then return true end end return false end
-- A role by its key, a side by its word, false for no fight at all. Nil when the name says nothing, or two things.
local function named(name)
 local text=words(name)
 if says(text,idle) then return false end
 local role,side,many
 for _,one in ipairs(roles or {}) do if says(text,called[one.key]) then many=role and role.side~=one.side or many;role=role or one end end
 for word,list in pairs(sides) do if says(text,list) then many=many or side or role and role.side~=word;side=word end end
 if many then return end
 return role,side or role and role.side
end
-- Another role speaks for a moment. No fight of his level starts meanwhile: they are those of what he wears.
local function under(role,run,...)
 local now,quiet,fought=S.roles.now,S.beta.quiet,S.fought
 S.roles.now,S.beta.quiet=role,GetTime()
 local ok,a=pcall(run,...)
 S.roles.now,S.beta.quiet,S.fought=now,quiet,fought
 if not ok then error(a,0) end
 return a
end
W.under=under
-- How much each role likes each outfit beside the others: a healer finds little on what strikes, and the other way round. Two sides that
-- like it as much as each other say nothing. His own way speaks alone for its side: a Shaman who strikes keeps no outfit to throw lightning.
local CLEAR=.03
-- Worth less than half of another outfit of his for every role: clothes for the town, or what he has outgrown.
local WEAK=.5
local function weigh(list)
 local worn={gear=S.live.gear,suffix=S.live.suffix,same={}}
 local all={worn};worn.likes={};for _,o in ipairs(list) do all[#all+1]=o;o.likes={} end
 for _,role in ipairs(roles or {false}) do
  local sums,top=under(role or nil,function()
   local sums={}
   S.fought=nil -- what an outfit is there for does not depend on what its tank asks today (Roles.lua, R.aim)
   for j,o in ipairs(all) do
    sums[j]=0
    for slot,id in pairs(o.gear) do if not o.same[slot] and slot<=18 then sums[j]=sums[j]+S.path.measure(id,o.suffix[slot],slot) end end
   end
   return sums
  end),1e-9
  for _,v in ipairs(sums) do top=math.max(top,v) end
  for j,o in ipairs(all) do o.likes[role]=sums[j]/top end
 end
 return worn
end
-- Two sides that like an outfit as much: a shield pleases who holds, even in the hands of a healer. The one that finds little in his other
-- outfits knows it best. Nil when that says nothing either, or when his talents are one of the two: a Cat and a Bear share their leather.
local APART=.1
local function rarest(o,list,worn,best,first,base)
 if best[first]-(best[base.side] or 0)<=CLEAR then return end
 local rest={};for _,p in ipairs(list) do if p~=o then rest[#rest+1]=p end end
 if #rest==0 and not o.on then rest[1]=worn end
 if #rest==0 then return end
 local top,much,second
 for side,v in pairs(best) do
  if best[first]-v<=CLEAR then
   -- The role that likes it so much, not another one of its side: the clothes of a healer please a Balance Druid, never a Cat.
   local sum,who=0
   for role,w in pairs(o.likes) do if role.side==side and w==v then who=role end end
   for _,p in ipairs(rest) do sum=sum+(p.likes[who] or 0) end
   local apart=v-sum/#rest
   if not much or apart>much then top,much,second=side,apart,much elseif not second or apart>second then second=apart end
  end
 end
 return second and much-second>APART and top or nil
end
-- Only when the whole of it can be read: a few places kept by the game are those that he wears.
local function weak(o)
 local same=0;for _ in pairs(o.same) do same=same+1 end
 if same>2 or next(o.vague) then return false end
 for _,v in pairs(o.likes) do if v>=WEAK then return false end end
 return true
end
local function of(side,base,likes)
 if base.side==side then return base end
 local best
 for _,role in ipairs(roles) do if role.side==side and (not best or likes and likes[role]>likes[best]) then best=role end end
 return best
end
-- role: what it is there for, false for no line at all. how: who says so, the player, its name, a tool that it holds, or what it is worth.
-- sure: enough to change what DeltaSim plays.
-- What the game would say: some of its pieces are gone, or he wears others in their place. It is for him to save it again.
function W.stale(o)
 if o.role==false or not o.count then return end
 if (o.lost or 0)>0 then return T(o.lost==1 and "outfit.lostOne" or "outfit.lost",o.lost) end
 if o~=W.now or W.aside or o.on then return end
 local n=o.count-o.wears
 if n>0 then return T(n==1 and "outfit.changedOne" or "outfit.changed",n) end
end
local function settle(list,base)
 local kept=S.state and S.state.outfits or {}
 local guess={}
 for _,o in ipairs(list) do
  local mine=kept[o.id]
  local role,side=named(o.name)
  o.how,o.side=nil,nil
  if mine==false then o.role,o.how,o.sure=false,"chosen",false
  elseif mine==nil and (role==false or o.tool) then o.role,o.how,o.sure=false,role==false and "name" or "tool",false
  elseif not roles then o.role,o.how,o.sure=nil,nil,false;if mine==nil then guess[#guess+1]=o end
  elseif mine and S.roles.find(mine) then o.role,o.how,o.sure=S.roles.find(mine),"chosen",true
  elseif role then o.role,o.how,o.sure=role,"name",true
  else o.side,guess[#guess+1]=side,o end
 end
 if #guess==0 then return end
 local worn=weigh(list)
 for j=#guess,1,-1 do if not guess[j].side and weak(guess[j]) then guess[j].role,guess[j].how,guess[j].sure=false,"weak",false;table.remove(guess,j) end end
 for _,o in ipairs(roles and guess or {}) do
  local side,first,second=o.side,nil,0
  if side then o.how=("name") else
   local best={}
   for role,v in pairs(o.likes) do if role==base or role.side~=base.side then best[role.side]=math.max(best[role.side] or 0,v) end end
   for word,v in pairs(best) do if not first or v>best[first] then first=word end end
   for word,v in pairs(best) do if word~=first then second=math.max(second,v) end end
   side=best[first]-second>CLEAR and first or rarest(o,list,worn,best,first,base)
   if side then o.how="pieces" end
  end
  o.sure=side~=nil
  o.role,o.how=of(side or base.side,base,o.likes),o.how or "talents"
 end
end

-- ---- which ones, and which one he wears
local function sign(o)
 local t={o.id,o.name,tostring(o.on),o.share,o.lost}
 for _,slot in ipairs(M.slots) do t[#t+1]=(o.same[slot] and "s" or o.gear[slot] or "")..":"..(o.suffix[slot] or "")..":"..(o.ench[slot] or "") end
 return table.concat(t,"/")
end
-- The one that is on, whole. Else the last one, that he goes on improving piece by piece, unless he left it for most of another.
local function worn(list,last)
 local on,old,near
 for _,o in ipairs(list) do
  if o.on and (not on or o.id==last) then on=o end
  if o.id==last then old=o end
  if not near or o.share>near.share then near=o end
 end
 if on then return on end
 if old and (old.share>=.5 or not near or near.share<.75) then return old end
 return near and near.share>=.75 and near or old
end
local born
function W.possible() return C_EquipmentSet~=nil and type(C_EquipmentSet.GetEquipmentSetIDs)=="function" end
function W.none() return W.possible() and #W.list==0 and W.seen~=nil end
-- Read again when the character was, or when the client says that something moved. Never in a fight: what was known stays.
function W.read()
 if not S.live or not S.state or combat() or W.seen==S.live and not W.dirty then return end
 local ids=W.possible() and ask(C_EquipmentSet.GetEquipmentSetIDs) or nil
 W.seen,W.dirty,born=S.live,nil,born or GetTime()
 local list,text={},{}
 for _,id in ipairs(type(ids)=="table" and ids or {}) do
  local o=build(id)
  if o then list[#list+1],text[#text+1]=o,sign(o) end
 end
 text=table.concat(text,"|")
 -- A bank that opens or closes changes no answer: only where the pieces are.
 if text~=W.text then W.text,W.list,W.base=text,list,nil;W.stamp=W.stamp+1 else for j,o in ipairs(list) do W.list[j].away=o.away end end
 local state=S.state
 -- The client may know nothing yet, just after the login: what the last session said waits for it, one minute at most. Later, or once
 -- some were seen, none means that the player deleted them, when the client says that they changed.
 if #list==0 then
  W.now=nil
  if W.had and W.changed or not W.had and GetTime()-born>60 then state.outfit,state.outfits,state.banked=nil end
  W.changed=nil
  return
 end
 W.had,W.moved,W.changed=true,true,nil
 -- The game gives the number of a deleted outfit to the next one: what he said of the first does not stay for it.
 local known={};for _,o in ipairs(list) do known[o.id]=true end
 for id in pairs(state.outfits or {}) do if not known[id] then state.outfits[id]=nil end end
 if state.outfits and not next(state.outfits) then state.outfits=nil end
 for id in pairs(state.banked or {}) do if not known[id] then state.banked[id]=nil end end
 if state.banked and not next(state.banked) then state.banked=nil end
end
-- Those that nobody fights in are never the one that he plays: he fishes, and he is a healer all the same. aside: he wears one of them.
local function dress()
 if not W.moved then return end
 W.moved,W.aside=nil,false
 local state,fit=S.state,{}
 local on=false
 for _,o in ipairs(W.list) do if o.role==false then W.aside=W.aside or o.on else fit[#fit+1]=o;on=on or o.on end end
 -- Two pieces of what he fights in are no clothes for the town.
 W.aside=W.aside and not on
 local last=state.outfit and state.outfit.id
 W.now=worn(fit,last)
 local id=W.now and W.now.id
 -- Another outfit is a choice of the player, and the last choice wins.
 if last and id and id~=last then W.changed=true end
 if id then state.outfit={id=id,role=last==id and state.outfit.role or nil} else state.outfit=nil end
end
-- Less than half of it is left on him: he replaced it piece by piece, or he left it for clothes that he never saved. Then what he wears tells. A
-- Priest who had put his Shadow outfit away healed whole dungeons and was answered as a Shadow one (30 December 2026).
local CHANGED=1.2
local kept={}
local function suits(o,role,base)
 if o.on or o.share>=.5 or role.side==base.side then return true end
 if kept.live~=S.live or kept.o~=o or kept.base~=base or kept.role~=role then
  local function gain(who)
   return under(who,function()
    local now,was=0,0
    for slot,id in pairs(S.live.gear) do if slot<=18 then now=now+S.path.measure(id,S.live.suffix[slot],slot) end end
    for slot,id in pairs(o.gear) do if slot<=18 then was=was+S.path.measure(id,o.suffix[slot],slot) end end
    return now/math.max(was,1e-9)
   end)
  end
  kept={live=S.live,o=o,base=base,role=role,yes=gain(base)<=CHANGED*gain(role)}
 end
 return kept.yes
end
-- The role that it gives him, for Roles.lua. base: the one of his talents. Two ways to kill look alike on the pieces: only the name or the
-- player tells one from the other.
function W.plays(base)
 if not S.state then return end
 W.read()
 if #W.list==0 then local kept=S.state.outfit;return kept and kept.role and S.roles.find(kept.role) or nil end
 if W.base~=base then W.base=base;settle(W.list,base) end
 dress()
 local kept=S.state.outfit
 local o=W.now
 local role=o and o.sure and o.role and (o.how~="pieces" or o.role.side~=base.side) and suits(o,o.role,base) and o.role or nil
 if W.changed then W.changed=nil;if role or o and o.sure then S.state.role=nil end end
 if kept then kept.role=role and role.key or nil end
 return role
end
-- The same for a class that has no role: nobody asked for it on the way.
local function fresh()
 if roles then W.plays(S.roles.base()) else
  W.read()
  if W.base==nil and #W.list>0 then W.base=true;settle(W.list) end
  if #W.list>0 then dress() end
 end
end
-- Those that the answer for the worn equipment does not speak of.
function W.others()
 fresh()
 local out={}
 for _,o in ipairs(W.list) do if o.role~=false and (W.aside or not (o==W.now and o.role==S.roles.now)) then out[#out+1]=o end end
 return out
end
-- The sheet of an outfit: his own, dressed with its pieces.
function W.sheet(o)
 if o.sheet and o.live==S.live then return o.sheet end
 local b=L.baseline()
 for _,slot in ipairs(M.slots) do
  if not o.same[slot] then b.gear[slot],b.ench[slot],b.suffix[slot]=o.gear[slot],o.ench[slot],o.suffix[slot] end
 end
 if (db.items[b.gear[16]] or {}).hand==4 then b.gear[17],b.ench[17],b.suffix[17]=nil,nil,nil end
 o.sheet,o.live=b,S.live
 return b
end
-- An outfit for this side, when he has one: what a reward or a roll is compared with for a role that he does not play now (Roles.lua).
function W.dressed(side)
 for _,o in ipairs(W.others()) do if o.role and o.role.side==side then return W.sheet(o),o.role end end
end

-- ---- the answers
-- An outfit is as old as the day it was saved in the game. Since then he may have found better for it: a piece of a bag, or one that he
-- wears now, takes its place first. Is there still a slot where this one is a gain? In a hand, only what is held the same way counts.
local function useful(o,item)
 local role=o.role or S.roles.now
 local function gains(b)
  local plan=under(role,S.facts.plan,b,item)
  local rows,top,down=S.verdict.item(item,{facts=plan},{}).rows,nil,{}
  for j,row in ipairs(rows) do
   local face=S.verdict.tone(row)
   if face=="up" and (not top or row.best) then top=plan.rows[j].slot elseif face=="down" then down[plan.rows[j].slot]=true end
  end
  return top,down
 end
 local sheet=W.sheet(o)
 local slot=gains(sheet)
 local level=S.live.level or 60
 local function try(p)
  if not slot or not p.info or p.id==item.id or p.info.suffix and not p.suffix or (slot==16 or slot==17) and p.info.hand~=item.info.hand then return end
  -- What he cannot put on yet is nothing better. A weapon that nobody taught him answers nothing by itself (Facts.lua).
  if (S.facts.required(p) or 0)>level then return end
  local fits=false
  for _,k in ipairs(item.slots) do if sheet.gear[k]==p.id then return end end
  for _,k in ipairs(p.slots) do fits=fits or k==slot end
  if not fits then return end
  local b=M.copy(sheet);for _,key in ipairs({"gear","ench","suffix"}) do b[key]=M.copy(sheet[key]) end
  b.gear[slot],b.ench[slot],b.suffix[slot]=p.id,p.ench,p.suffix
  local still,down=gains(b)
  if down[slot] then sheet,slot=b,still end
 end
 for _,k in ipairs(item.slots) do
  local id=S.live.gear[k]
  if id then try({id=id,info=db.items[id],slots=(k==16 or k==17) and {k} or item.slots,suffix=S.live.suffix[k],ench=S.live.ench[k]}) end
 end
 for _,p in ipairs(L.bags) do try(p) end
 return slot~=nil
end
-- One for each outfit: {outfit,mine} for a piece that it holds already, {outfit,face,word,row} else.
local function judge(o,item)
 local one={outfit=o}
 for _,slot in ipairs(item.slots) do if o.gear[slot]==item.id and (o.suffix[slot] or 0)==(item.suffix or 0) then one.mine,one.face,one.word=true,"none",T("outfit.mine");return one end end
 local plan=under(o.role or S.roles.now,S.facts.plan,W.sheet(o),item)
 for j=#plan.rows,1,-1 do if o.vague[plan.rows[j].slot] then table.remove(plan.rows,j) end end
 if #plan.rows==0 then return end
 local v=S.verdict.item(item,{facts=plan},{},S.facts.required(item))
 local row=v.rows[v.best or 1]
 one.row=row
 one.face=S.verdict.tone(row)
 local face,word=S.verdict.answer(row)
 if not row.facts then one.face,one.word="none",T(row.cause=="untrained" and "answer.untrained" or "outfit.out")
 elseif one.face=="up" and not useful(o,item) then one.face,one.word,one.owned="none",T("outfit.owned"),true
 elseif one.face=="up" then one.word=T("outfit.gain") elseif one.face=="down" then one.word=T("answer.loss")
 else one.word=face=="none" and row.tilt and T("answer.mixed") or word end
 return one
end
local told={}
-- What he carries, in one text: a piece that comes or goes changes what is a gain, a potion does not.
local carried={}
local function luggage()
 if carried.list~=L.bags then
  local t={};for j,p in ipairs(L.bags) do t[j]=p.key end
  table.sort(t);carried.list,carried.text=L.bags,table.concat(t," ")
 end
 return carried.text
end
function W.answers(item,known)
 if not item or not item.info or not S.live or item.info.suffix and not item.suffix then return {} end
 if not combat() then
  local list=W.others()
  if told.live~=S.live or told.stamp~=W.stamp or told.role~=S.roles.now or told.base~=W.base or told.bags~=luggage() then told={live=S.live,stamp=W.stamp,role=S.roles.now,base=W.base,bags=luggage(),by={}} end
  if told.by[item.key]==nil and not known then
   local out={}
   for _,o in ipairs(list) do out[#out+1]=judge(o,item) end
   told.by[item.key]=out
  end
 end
 return told.by and told.by[item.key] or not known and {} or nil
end
-- Those of a tooltip that stays short: every gain first, in the order of the game.
function W.brief(item)
 local all=W.answers(item)
 if #all<=W.most then return all end
 local keep,out,n={},{},0
 for pass=1,2 do for _,one in ipairs(all) do if n<W.most and not keep[one] and (pass==2 or one.face=="up") then keep[one]=true;n=n+1 end end end
 for _,one in ipairs(all) do if keep[one] then out[#out+1]=one end end
 return out
end

-- ---- the signs of the bags: they read what is known, and ask for the rest. One piece for each frame.
local waiting,queue,last={},{},{}
local worker=CreateFrame("Frame")
local function work(self)
 if combat() or #queue==0 then self:SetScript("OnUpdate",nil);if #queue==0 then S.bags.refresh() end;return end
 local item=table.remove(queue);waiting[item.key]=nil
 local ok,err=pcall(W.answers,item)
 if not ok then W.lastError=err end
end
-- Is it better in another outfit? Nil until it was compared, and the last answer while it is compared again: the arrow does not blink.
function W.serves(item)
 if combat() then return end
 if #W.list==0 and W.seen==S.live and not W.dirty then return false end
 local all=W.answers(item,true)
 if not all then
  if #W.others()==0 then return false end
  if not waiting[item.key] then waiting[item.key]=true;queue[#queue+1]=item;worker:SetScript("OnUpdate",work) end
  return last[item.key]
 end
 local up=false
 for _,one in ipairs(all) do up=up or one.face=="up" end
 last[item.key]=up or nil
 return up
end

-- ---- the player decides
-- role: a key, true for a class that has no role, false to look at it no more, nil to let DeltaSim guess again.
function W.choose(id,role)
 if combat() or not S.state then return end
 local kept=S.state.outfits or {}
 kept[id]=role;S.state.outfits=next(kept)~=nil and kept or nil
 W.base,W.moved=nil,true
 W.follow()
end
-- What the outfits say changed: the role with them, perhaps, and every tooltip on the screen.
function W.follow()
 if not S.live or combat() then return end
 if S.roles.follow then S.roles.follow() end
 S.auto.refresh();S.bags.refresh()
end
-- The page of the settings: one row for each outfit, or how to make the first one.
local ROWS=6
function W.settings(page)
 fresh()
 local out={}
 if #W.list==0 then return {{kind="note",key=W.possible() and "outfitNone" or "outfitNever"}} end
 local many=#W.list>ROWS
 local size=many and ROWS-1 or ROWS
 local from=many and (page or 0)*size%(math.ceil(#W.list/size)*size) or 0
 for j=from+1,math.min(#W.list,from+size) do
  local o=W.list[j]
  local chosen=(S.state.outfits or {})[o.id]
  local options={}
  local function put(label,role,on,tip) options[#options+1]={label=label,on=on,tip=tip,run=function() W.choose(o.id,role) end} end
  put(T("set.guess"),nil,chosen==nil,T("outfit.auto"))
  if roles then
   for _,role in ipairs(roles) do put(role.name,role.key,chosen==role.key,T("outfit.for",role.name)) end
  else put(T("outfit.look"),true,chosen==true,T("outfit.kept")) end
  put(T("outfit.hide"),false,chosen==false,T("outfit.hideTip"))
  local text=o.role==false and T("outfit.idle."..o.how) or o.role and T("outfit.how."..o.how,o.role.name) or T("outfit.kept")
  local on=(o.on or o==W.now and not W.aside) and T("outfit.worn")
  local old=W.stale(o)
  -- Two lines at most: who says so gives way to what there is to do.
  if old then text=(o.role and o.role.name..". " or "")..old elseif on then text=text.."  "..on
  elseif o.role~=false and o.away>0 then text=(o.role and o.role.name..". " or "")..T(o.away==1 and "outfit.awayOne" or "outfit.away",o.away) end
  out[#out+1]={kind="choice",key="outfit",title=o.name,text=text,options=options,fit=true}
 end
 if many then out[#out+1]={kind="choice",key="outfitMore",options={{label=T("outfit.next"),run=function() W.page=(W.page or 0)+1 end}}} end
 return out
end
-- For the diagnostic (Checkup.lua): how many, and what was understood of each one. Never a name.
function W.told()
 if not W.possible() then return "none" end
 local out={#W.list..""}
 for _,o in ipairs(W.list) do
  local pieces,same,vague=0,0,0
  for _ in pairs(o.gear) do pieces=pieces+1 end;for _ in pairs(o.same) do same=same+1 end;for _ in pairs(o.vague) do vague=vague+1 end
  out[#out+1]=(o.role and o.role.key or o.role==false and "aside" or "-")..":"..tostring(o.how)..":"..pieces.."+"..same.."-"..vague.."/"..o.lost..(o.away>0 and "b"..o.away or "")..(o==W.now and "*" or "")
 end
 return table.concat(out," ")
end

local events=CreateFrame("Frame")
-- The bank is open: what each outfit has there can be read, now or never. Again once the bank was read (Loot.lua): what is not in it is gone.
local function look(self)
 self:SetScript("OnUpdate",nil)
 if not S.state then return end
 local ok,err=pcall(W.read)
 if not ok then W.lastError=err end
end
function W.look() W.dirty=true;events:SetScript("OnUpdate",look) end
for _,e in ipairs({"EQUIPMENT_SETS_CHANGED","EQUIPMENT_SWAP_FINISHED","BAG_UPDATE_DELAYED","PLAYER_REGEN_ENABLED","BANKFRAME_OPENED","BANKFRAME_CLOSED"}) do pcall(events.RegisterEvent,events,e) end
local open
events:SetScript("OnEvent",function(_,e)
 W.dirty=true
 if e=="EQUIPMENT_SETS_CHANGED" then W.changed=true end
 if e=="BANKFRAME_OPENED" then open=true elseif e=="BANKFRAME_CLOSED" then open=nil end
 if open then W.look() end
 if e:sub(1,9)=="EQUIPMENT" then W.follow() end
end)
