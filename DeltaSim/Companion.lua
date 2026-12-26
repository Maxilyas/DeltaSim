-- What accompanies the player between two levels: the way to a known build, one point after the
-- other, the lines of the card of a level, and from level 50 on the same pieces compared as if the
-- character were level 60. Nothing here spends a point, learns a technique or equips a piece.
local S,M,C,db=DeltaSim,DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog
local L,F,G,V,T=S.loot,S.facts,S.goals,S.verdict,S.text
local H={}
S.companion=H
local trees,MAX=DeltaSimData.talentTrees,51
local function plain(v) return not (issecretvalue and issecretvalue(v)) end
-- One answer of the client, nil when it has none, fails or hides it.
local function ask(f,...)
 if type(f)~="function" then return nil end
 local r={pcall(f,...)}
 if not r[1] then return nil end
 for j=2,4 do if not plain(r[j]) then return nil end end
 return r[2],r[3],r[4]
end
local function spell(id,name)
 local text=ask(C_Spell and C_Spell.GetSpellName,id)
 return type(text)=="string" and text~="" and text or name
end
H.spell=spell

-- ---- the builds to walk to: the known ones, then the outfits the player kept
function H.split(t) return M.points(t,1).." / "..M.points(t,2).." / "..M.points(t,3) end
local function title(p) local name=p.name:match("^(.-) ·") or p.name;return S.texts["build."..name] or name end
-- How a build fights. The Warrior's list of priorities follows his talents and his weapon: a build leaves his habits alone.
local function manner(p)
 local D=S.class.combat
 if D and D.warrior then return end
 return D and {style=p.style,pet=p.pet} or p.role and {} or {backstab=p.backstab or nil,useSnD=not p.noSlice}
end
-- fights: only those that the engine of the class can play (a Warrior's tank has none). Below level 60 the ways made for
-- who levels come first (tools/gear_modules.py): the others are the talents of a raid. One that ends with the same talents as
-- a raid takes its place, and fights like it at level 60.
function H.builds(fights)
 local list,seen={},{}
 local function add(name,code,options,role)
  local talents=C.ParseTalentString(code)
  local id=code..(options and options.style or "")
  if seen[id] or not talents or not M.validTalents(talents) then return end
  seen[id]=true
  list[#list+1]={name=name,code=code,talents=talents,options=options,role=role}
 end
 if not fights and S.live and (S.live.level or 60)<60 then
  for _,p in ipairs(S.class.roads or {}) do
   local twin
   for _,q in ipairs(DeltaSimPresets) do if q.code==p.code then twin=twin or q end end
   add(title(p),p.code,twin and manner(twin) or {},p.role)
  end
 end
 for _,p in ipairs(DeltaSimPresets) do
  if not (fights and S.roles.now and p.role) or S.roles.plays({key=p.role}) then add(title(p),p.code,manner(p),p.role) end
 end
 for _,saved in ipairs(S.state and S.state.saved or {}) do
  if saved.talents and next(saved.talents) and not (fights and S.roles.foreign(saved)) then add(saved.name or "?",C.TalentString(saved.talents),M.copy(saved.options)) end
 end
 return list
end
-- The destination of this character. A code that no longer fits the trees of the game is not one.
local parsed={}
function H.target()
 local road=S.state and S.state.road
 if type(road)~="table" or type(road.code)~="string" then return end
 if parsed.code~=road.code then
  local talents=C.ParseTalentString(road.code)
  parsed={code=road.code,talents=talents and next(talents) and M.validTalents(talents) and talents or nil}
  -- Kept before the Paladin had roles: the same build has one now, and maybe another name.
  local style=S.roles.list and not road.role and road.options and road.options.style
  for _,p in ipairs(style and DeltaSimPresets or {}) do
   if p.code==road.code and p.style==style then road.name,road.role=title(p),p.role;break end
  end
 end
 if parsed.talents then return {name=road.name or T("road.own"),code=road.code,talents=parsed.talents,options=road.options} end
end
function H.lost() return S.state and S.state.road and not H.target() or false end
-- nil forgets it. edited: only a point of it moved.
function H.choose(build,edited)
 if not S.state then return end
 S.state.road=build and {name=build.name,code=build.code,options=M.copy(build.options),role=build.role,at=S.live and S.live.level==60 and 60 or nil} or nil
 -- The destination says how the player wants to play (Roles.lua).
 if S.roles.now then S.roles.follow(build and not edited) end
 H.sync();S.auto.collect()
 if S.reminders then S.reminders.update() end
end
-- One point more or less in the destination itself, which then belongs to the player.
function H.edit(talent,d)
 local now=H.target()
 local b={talents=M.copy(now and now.talents or H.learned() or {}),options={}}
 local ok,why=M.rank(b,talent,d)
 if not ok then return why end
 H.choose({name=T("road.mine"),code=C.TalentString(b.talents),role=S.state.road and S.state.road.role},true)
end

-- ---- where the character stands on it
-- Points left to place. The client gives two numbers, for the class and for the specialization: this
-- game has one kind of point, so the larger one is the count (ClassTalentsDocumentation.lua).
function H.unspent()
 local any,first,second=ask(C_ClassTalents and C_ClassTalents.HasUnspentTalentPoints)
 if any==false then return 0 end
 if any~=true then return nil end
 local n=math.max(type(first)=="number" and first or 0,type(second)=="number" and second or 0)
 return n>0 and n or nil
end
-- The talents already learned, nil when they cannot be read. An empty tree reads like an unreadable
-- one: only the points still free tell them apart.
function H.learned()
 local live=S.live
 if not live then return end
 if not live.unreadable and not live.fallback then return live.talents end
 local free=H.unspent()
 if free and free>0 and free>=(live.level or 60)-9 or (live.level or 60)<10 then return {} end
end
-- From the points learned to the destination, one after the other: the main tree first, each tree from
-- its top, every step a legal tree. What the player climbs down for, the talent at the foot, comes the day it opens, at
-- level 40 for who never strayed, and what it needs just before: Mortal Strike and Bloodthirst waited behind the talents
-- above them. Pure. extra counts the points that are not part of it. first is the order of a way made for who levels,
-- "spiritTap=5 mindFlay=1": the rule places what it leaves.
function H.steps(target,have,first)
 local now,steps,extra=M.copy(have),{},0
 for key,n in pairs(have) do extra=extra+math.max(0,n-(target[key] or 0)) end
 local order={}
 for j=1,#trees do order[j]=j end
 table.sort(order,function(a,b)
  local x,y=M.points(target,a),M.points(target,b)
  if x~=y then return x>y end
  return a<b
 end)
 local room=MAX-M.points(have)
 -- One more point of this talent, when the trees allow it.
 local function place(v,j)
  local old=now[v.key]
  if #steps>=room or (old or 0)>=(target[v.key] or 0) then return false end
  now[v.key]=(old or 0)+1
  if M.validTalents(now) then steps[#steps+1]={talent=v,tree=j,rank=now[v.key]};return true end
  now[v.key]=old
  return false
 end
 for key,n in (first or ""):gmatch("(%a+)=(%d+)") do
  for j,tree in ipairs(trees) do for _,v in ipairs(tree.talents) do
   if v.key==key then while (now[key] or 0)<tonumber(n) and place(v,j) do end end
  end end
 end
 for _,j in ipairs(order) do
  local foot,down,list,moved=0,{},{},true
  for _,v in ipairs(trees[j].talents) do foot=math.max(foot,v.row) end
  for _,v in ipairs(trees[j].talents) do
   local key=v.row==foot and (target[v.key] or 0)>0 and v.key
   while key do down[key]=true;key=DeltaSimPrereqs[key] end
  end
  for pass=1,2 do for _,v in ipairs(trees[j].talents) do if (down[v.key] or false)==(pass==1) then list[#list+1]=v end end end
  while moved do
   moved=false
   for _,v in ipairs(list) do if place(v,j) then moved=true;break end end
  end
 end
 return steps,extra
end
local cache={}
-- What the room and the card read: the next points, how many are right, how many lead elsewhere.
function H.road()
 local target,have=H.target(),H.learned()
 if not target then return end
 local key=target.code.."|"..target.name.."|"..(have and C.TalentString(have) or "?")
 if cache.key==key then return cache.road end
 local road={target=target,have=have,steps={},extra=0,spent=0}
 if have then
  local way
  for _,p in ipairs(S.class.roads or {}) do if p.code==target.code then way=p end end
  road.steps,road.extra=H.steps(target.talents,have,way and way.order)
  -- What tools/roads.py measured is this order from its first point, not what is left of it after points placed elsewhere.
  road.measured=way and way.measured and road.extra==0
  road.spent=M.points(have)
 end
 road.right=road.spent-road.extra
 road.done=have~=nil and #road.steps==0 or nil
 cache={key=key,road=road}
 return road
end
-- "Précision ×3, Estoc": the next n points, one name for each talent.
function H.upcoming(road,n)
 local names,by,count={},{},{}
 for j=1,math.min(n,#road.steps) do
  local v=road.steps[j].talent
  local at=by[v.key] or #names+1
  by[v.key]=at;count[at]=(count[at] or 0)+1
  names[at]=spell(v.spell,v.name)..(count[at]>1 and " ×"..count[at] or "")
 end
 return names
end

-- ---- the lines of the card of a level: what to place, what to learn, where to go. Each one stays away
-- when the client does not answer, and when it brings nothing new.
local function toTalents()
 return function()
  if S.essential then S.display.opening();S.essential.lab("talents");S.open() end
 end
end
local function points()
 local free=H.unspent()
 if not free or free<1 then return end
 local line={kind="talent",count=free,title=T(free>1 and "card.points" or "card.point",free),run=toTalents()}
 local road=H.road()
 if road and road.steps[1] then
  local names=H.upcoming(road,free)
  line.text=T(#names>1 and "card.nexts" or "card.next",table.concat(names,", "))
  -- With the beta on, what it adds to the DPS of this level (RoomTalents.lua). Only a clear gain: the fights leave out what comes back in
  -- two minutes or more, and a zero would say that Adrenaline Rush is worth nothing.
  local gain=#names==1 and S.workshop.rooms.talents.worth(road.steps[1].talent,road.have)
  if gain and gain.delta>gain.margin then line.text=S.facts.cell(gain).text.."   ·   "..names[1] end
  line.spell,line.icon=road.steps[1].talent.spell,nil
  line.tip=T("card.nextTip",road.target.name,T(road.measured and "road.measured" or "road.order"))
 else
  -- No destination, or talents that cannot be read. At level 60 the workshop measures them instead.
  local sixty=S.engine and S.live.level>=60
  line.text=road and T(road.done and "card.arrived" or "road.to",road.target.name) or T(sixty and "card.measure" or "card.choose")
  line.tip=T((road or sixty) and "card.openTip" or "card.chooseTip")
 end
 return line
end
-- C_SpellBook.GetCurrentLevelSpells gives what is learned at one level (SpellBookDocumentation.lua).
-- What the game already taught, or the character learned meanwhile, is not on the list.
local function techniques(from,to)
 local list,by={},{}
 H.told={}
 for level=from+1,to do
  local ids=ask(C_SpellBook and C_SpellBook.GetCurrentLevelSpells,level)
  for _,id in ipairs(type(ids)=="table" and ids or {}) do
   if type(id)=="number" and plain(id) then H.told[id]=true end
   if type(id)=="number" and plain(id) and ask(C_SpellBook and C_SpellBook.IsSpellKnown,id)==false then
    local name=spell(id)
    if name then
     -- Two levels can bring two ranks of the same technique: the last one is enough.
     local rank=ask(C_Spell and C_Spell.GetSpellSubtext,id)
     local at=by[name] or #list+1
     by[name]=at;list[at]={id=id,name=name,rank=type(rank)=="string" and rank~="" and rank or nil}
    end
   end
  end
 end
 if #list==0 then return end
 local names,lines={},{T("card.learnTip")}
 for j,one in ipairs(list) do names[j]=one.name;lines[#lines+1]=one.name..(one.rank and "   "..one.rank or "") end
 return {kind="learn",count=#list,title=T(#list>1 and "card.learns" or "card.learn",#list),text=table.concat(names,", "),spell=list[1].id,tip=table.concat(lines,"\n")}
end
-- What the trainer of a class teaches one day and that changes every piece to look for: two weapons at once, then mail or
-- plate at level 40 (DeltaSimHeavyArmor: 111 pieces of plate ask for that level, a single one for less). Left out when the
-- client has it in the list above, or when the character already does it. A quest gives the demons of a Warlock, one every ten
-- levels: each one changes the way he fights. Another one gives the poisons of a Rogue, at level 20.
local lessons={WARRIOR={dual=20,plate=40},HUNTER={dual=20,mail=40},ROGUE={dual=10,poison=20},SHAMAN={mail=40},PALADIN={plate=40},WARLOCK={voidwalker=10,succubus=20,felhunter=30}}
local taught={dual=674,mail=8737,plate=750,voidwalker=697,succubus=712,felhunter=691,poison=2842}
local won={voidwalker="demon",succubus="demon",felhunter="demon",poison="lesson"}
local function lesson(from,to)
 for word,level in pairs(lessons[S.class.key] or {}) do
  local id=taught[word]
  if level>from and level<=to and not (H.told or {})[id] and not (word=="dual" and F.dual()) and ask(C_SpellBook and C_SpellBook.IsSpellKnown,id)~=true then
   local way="card."..(won[word] or "trainer")
   return {kind="train",title=T("card."..word),text=T(way),spell=id,tip=T(way.."Tip",level)}
  end
 end
end
-- A better oil or stone opens at these levels, for the weapon in hand and this role, and beside it what a Warlock or a Rogue
-- makes himself (Tips.lua).
local function coat(from,to,own)
 local c=S.tips and S.tips.coat(to,own)
 if not c or c.level<=from or S.tips.refused(c.id) then return end
 local gain=S.tips.worth(c)
 if gain and gain.delta<=gain.margin then gain=nil end
 return {kind="coat",own=own,title=c.name,text=gain and S.facts.cell(gain).text.."   ·   "..c.gain or c.poison and c.gain or T("card.coat",c.gain),brief=c.short,icon=c.icon,product=c.id,tip=T("card.coatTip").."\n"..T("coat."..c.by),
  run=function() S.display.opening();S.essential.advise(own and "tip/own" or "tip/coat");S.open() end,refuse=function() S.tips.refuse(c.id) end}
end
-- The quest of the class that opens at these levels, when one of its rewards is better than what is worn today.
local function errand(from,to)
 if not G or G.blocked or G.error or not G.facts then return end
 local refused=S.state and S.state.refused or {}
 local best
 for _,key in ipairs({"quests","party"}) do
  local p=G.place(key)
  for _,row in ipairs(p and p.pieces or {}) do
   local src=row.where[key]
   local at=src and S.path.classQuest(src) and S.path.reach(row.item.id)
   if at and at>from and at<=to and not row.value.later and not row.value.check and not G.accepted(src[5]) then
    local id=type(src[5])=="table" and src[5][1] or src[5]
    if not refused["quest/"..id] and (not best or best.id==id) then
     best=best or {id=id,key=key,name=S.names.quest(src[5],src[3]),item=row.item,names={}}
     best.names[#best.names+1]=S.names.of(row.item.id)
    end
   end
  end
 end
 if not best then return end
 return {kind="quest",title=best.name,text=T("card.questText",table.concat(best.names,", ")),item=best.item,tip=T("card.questTip"),
  run=function() S.display.opening();S.essential.pickPlace(best.key);S.open() end,
  refuse=function() if S.state then S.state.refused=S.state.refused or {};S.state.refused["quest/"..best.id]=true end end}
end
-- One dungeon at most: within reach since these levels, never visited, with something to win that the
-- player did not refuse. Goals.lua knows the places, the pieces and the kills.
local function place(from,to)
 if not G or G.blocked or G.error or G.facts and not F.available() then return end
 local refused,ignored=S.state and S.state.refused or {},S.state and S.state.reminded or {}
 local best,most
 for _,p in ipairs(G.places) do
  if p.kind=="dungeon" and p.at and p.at>from and p.at<=to and not refused[p.key] and not (p.seen and p.seen.bosses>0) and not p.rough then
   local now,all,names=0,0,{}
   for _,row in ipairs(p.pieces) do
    if not ignored[row.key] then
     all=all+1
     if not row.value.later then now=now+1 end
     S.names.ask(row.item.id)
    if all<=6 then names[#names+1]=S.names.of(row.item.id).."   "..T(row.value.later and "view.level" or "card.now",row.value.reach) end
    end
   end
   if all>0 and (not most or now>most.now or now==most.now and all>most.all) then best,most=p,{now=now,all=all,names=names} end
  end
 end
 if not best then return end
 local n=most.all
 local text=T(n>1 and "card.pieces" or "card.piece",n)
 if G.facts and most.now==0 then text=text..", "..T("card.soon") elseif G.facts and most.now<n then text=text..", "..T("card.already",most.now) end
 return {kind="place",key=best.key,title=G.name(best),text=text,tip=table.concat(most.names,"\n").."\n"..T("card.placeTip"),run=function()
  S.display.opening();S.essential.pickPlace(best.key);S.open()
 end,refuse=function()
  if S.state then S.state.refused=S.state.refused or {};S.state.refused[best.key]=true end
 end}
end
-- fn receives them in the order of their use. The quest and the place take a few frames below level 60.
function H.lines(from,to,fn)
 local list={}
 local function add(line) if line then list[#list+1]=line end end
 add(points());add(techniques(from,to));add(lesson(from,to));add(coat(from,to));add(coat(from,to,true))
 local function last() add(errand(from,to));add(place(from,to));fn(list) end
 if not G or not G.survey(last) then last() end
end
-- The same card a moment later: a point placed or a technique learned leaves it.
function H.refresh(lines,from,to)
 local list={}
 local function add(line) if line then list[#list+1]=line end end
 for _,old in ipairs(lines) do
  if old.kind=="talent" then add(points()) elseif old.kind=="learn" then add(techniques(from,to)) elseif old.kind=="coat" then add(coat(from,to,old.own)) else add(old) end
 end
 return list
end

-- ---- as if the character were level 60. The engine is only checked at that level: it fights with the
-- equipment worn today, the talents of the destination and no preparation, exactly like the sheet of
-- a level-60 character who has them.
local FIRST=50
function H.applies()
 local level=S.live and S.live.level
 return level~=nil and level>=FIRST and level<60 and S.class~=nil and S.class.engine~=nil and (not S.roles.now or S.roles.fights()) and not S.ep and DeltaSimDB~=nil
end
-- Without a destination, the known build that keeps most of the points already placed, among those the
-- weapons in hand allow. Its name is always told.
local function draft()
 local b=L.baseline()
 local out=0
 for _,slot in ipairs(M.slots) do
  local i=db.items[b.gear[slot]]
  -- Unknown to the catalogue of level 60: it counts on neither side.
  if b.gear[slot] and (not i or i.leveling) then b.gear[slot],b.ench[slot],b.suffix[slot]=nil,nil,nil;out=out+1 end
 end
 b.name,b.warnings,b.level,b.needsTalents,b.fallback=nil,nil,nil,nil,nil
 b.at,b.lack,b.unlearned=nil,nil,nil
 M.prepareRaid(b,false)
 local function with(build)
  local z=M.copy(b)
  z.talents=M.copy(build.talents);z.options=M.copy(build.options or {})
  local combat=S.class.combat
  if combat and not z.options.style then combat.auto(z) end
  return z,M.build(z,DeltaSimDB)
 end
 local target=H.target()
 if target then
  local z,ref=with(target)
  return {base=z,ref=ref,name=target.name,chosen=true,out=out,error=ref.error}
 end
 local have,best=H.learned() or {},nil
 for _,build in ipairs(H.builds(true)) do
  local z,ref=with(build)
  if not ref.error then
   local common=0
   for key,n in pairs(have) do common=common+math.min(n,build.talents[key] or 0) end
   if not best or common>best.common then best={base=z,ref=ref,name=build.name,common=common,out=out} end
  end
 end
 return best or {error=true}
end
local function context(now)
 local d=DeltaSimDB
 return {build=S.auto.build,class=S.class.key,base=now.base,seed=S.seed,duration=d.duration,variation=d.durationVariation,target=M.copy(d.target),rates=M.copy(d.rates or {})}
end
-- Called before each series of the bags (Auto.lua). The answers live as long as nothing they depend on
-- changes: a level more keeps them.
function H.sync()
 if not H.applies() then H.now=nil;return end
 local ok,now=pcall(draft)
 if not ok then H.lastError=now end
 if not ok or now.error then H.now=nil;return end
 S.seed=S.seed or S.state.sixty and S.state.sixty.context and S.state.sixty.context.seed or math.floor(time()%100000)+1
 now.context,now.values=context(now),{}
 -- The same fights under another name keep their answers.
 if H.now and S.same(H.now.context,now.context) then now.values=H.now.values;H.now=now;return end
 local saved=S.state.sixty
 if type(saved)=="table" and type(saved.rows)=="table" and S.same(saved.context,now.context) then
  for key,r in pairs(saved.rows) do if r.rows and r.rows[r.best] then r.best=r.rows[r.best];now.values[key]=r end end
 end
 S.state.sixty=nil
 H.now=now
end
-- What the answers were made for. The same table as long as they hold.
function H.memory() return H.now and H.now.values end
function H.save()
 local now=H.now
 if not now or not S.state then return end
 local rows,n={},0
 for key,r in pairs(now.values) do
  if r.best and n<96 then
   local copy=M.copy(r)
   for j,row in ipairs(r.rows) do if row==r.best then copy.best=j end end
   rows[key]=copy;n=n+1
  end
 end
 S.state.sixty=n>0 and {context=M.copy(now.context),rows=rows} or nil
end
-- Is an answer of level 60 still to be made for this piece?
function H.missing(item)
 return H.now~=nil and not H.now.values[item.key] and not item.info.leveling and not (item.info.suffix and not item.suffix)
end
-- The rewards of the quest on screen first, with more fights when chance still decides: the choice is
-- for good. The second value is that number of fights.
function H.next(queue)
 if not H.now then return end
 local rewards=S.quests and S.quests.active and S.quests.entries or {}
 for _,e in ipairs(rewards) do if e.item and H.missing(e.item) then return e.item end end
 for _,e in ipairs(rewards) do
  local r=e.item and H.value(e.item)
  local n=r and S.auto.further(r)
  if n then return e.item,n end
 end
 for _,item in ipairs(queue) do if H.missing(item) then return item end end
end
-- The rows and the fights of Loot.plan, on the sheet of level 60.
function H.plan(item)
 local r,slots={rows={},notes={}},{}
 -- Against a worn piece that level 60 does not know, there is nothing to say.
 for _,slot in ipairs(item.slots) do if S.live.gear[slot]==H.now.base.gear[slot] then slots[#slots+1]=slot end end
 return r,L.pairs(r,setmetatable({slots=slots},{__index=item}),H.now.base,H.now.ref)
end
function H.keep(item,r)
 local old=H.now and H.now.values[item.key]
 if H.now and not (old and (old.n or 0)>(r.n or 0)) then H.now.values[item.key]=r end
end
-- Forgets the pieces only seen in passing. known(key) says which ones still matter.
function H.prune(known)
 for key in pairs(H.now and H.now.values or {}) do if not known(key) then H.now.values[key]=nil end end
end
-- The finished answer of a piece, to give it more fights while the player reads it.
function H.value(item)
 local r=H.now and H.now.values[item.key]
 return r and r.best and r or nil
end
-- What a finished answer allows to say, nil otherwise. today is the reading of the statistics.
function H.reading(item,today)
 local r=H.now and H.now.values[item.key]
 if not r or not r.best or r.error or today and today.cause=="untrained" then return end
 local best
 for _,row in ipairs(r.rows) do
  if row.delta and (not best or row.delta>best.delta) then best=row end
 end
 if not best then return end
 local v=V.row(r,best,{method="simulation",unit="DPS"})
 -- An effect that the simulation leaves out: no answer rather than a doubtful one.
 if v.partial then return end
 local face=V.answer(v)
 local out={row=v,face=face,name=H.now.name,chosen=H.now.chosen,out=H.now.out,context=S.context.describe(DeltaSimDB,H.now.base,60).key}
 out.keep=face=="up" and not (today and today.direction=="gain" and today.status=="partial") or nil
 return out
end
