-- How the character plays, for the classes that have several ways to. A Druid can be a cat, a bear, a moonkin or a
-- healer, and each of them looks at other numbers. The player says which one, else the talents do.
-- The roles and what counts for them come from the reference (tools/gear_modules.py). docs/CLASSES.md
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local C,T=DeltaSimCharacter,S.text
local R={}
S.roles=R
local class=S.class
local list=class and class.roles
-- now is the role of the moment, nil for a class that has none: every other module then keeps its own rule. What
-- fights for it is S.engine: nothing below level 60, nor for a role that the engine of the class does not play.
R.list=list
-- Two numbers that feed the same blows of this role count as one (R.join): a table of numbers, to weigh two pieces.
function R.total(numbers)
 local pair=R.now and R.now.pair
 if pair and numbers[pair[1]] then numbers[pair[2]],numbers[pair[1]]=(numbers[pair[2]] or 0)+numbers[pair[1]],nil end
 return numbers
end
if not list then return end
local key=class.key
DeltaSimPresets=class.builds
local function capital(text) return (text:gsub("^%l",string.upper)) end

-- ---- the numbers a role looks at. Three sides: what the role is there for, what keeps it alive, what refills it.
local order={"dps","str","agi","ap","feral","heal","sp","arcane","fire","frost","holy","nature","shadow","int","cr","crit","sc","hr","hit","sh","er","exp",
 "haste","speed","cast","arp","phys","feralSkill","pierce","sta","armorValue","def","dodge","dodgep","parry","parryp","block","blockp","blockv","hp","hp5",
 "spi","mp5","mana","rap","rcrit","rhit","rspeed","holyHit","resArcane","resFire","resFrost","resNature","resShadow"}
local holds,flows,hurts={},{},{}
for word in ("sta armorValue def dodge dodgep parry parryp block blockp blockv hp hp5"):gmatch("%S+") do holds[word]=true end
for word in ("spi mp5 mana"):gmatch("%S+") do flows[word]=true end
-- To a healer who also counts them, these numbers are for killing (the Paladin).
for word in ("sp arcane fire frost holy nature shadow"):gmatch("%S+") do hurts[word]=true end
-- A wand shoots for its own damage: it is the weapon of these classes until they reach the last level.
local wands={MAGE=true,WARLOCK=true,PRIEST=true}
for _,role in ipairs(list) do
 -- side is what the role is for: "kill", "hold" or "heal". caster: neither its weapon nor its form strikes.
 role.caster=not role.main
 local count={sta=true,hp=true}
 for _,word in ipairs(role.counts) do count[word]=true end
 role.count,role.sides,role.order={},{},{}
 local job=role.side=="heal" and "heal" or "kill"
 for _,word in ipairs(order) do
  role.count[word]=count[word]
  -- Agility makes a tank harder to hit. Intelligence is damage for a caster, only mana for the others.
  role.sides[word]=(holds[word] or role.side=="hold" and word=="agi") and "hold" or (flows[word] or word=="int" and not role.caster) and "mana" or hurts[word] and "kill" or job
 end
 role.sides.dps="kill"
 -- What the role is there for comes first, then what else counts, then the rest in grey.
 local first=role.side=="hold" and "hold" or job
 local function rank(word)
  if not (word=="dps" and (role.main or wands[key]) or count[word]) then return 3 end
  return (role.sides[word]==first and not (first=="hold" and word=="agi") or word=="dps" and first=="kill" and role.main) and 1 or 2
 end
 for pass=1,3 do for _,word in ipairs(order) do if rank(word)==pass then role.order[#role.order+1]=word end end end
 -- Two numbers for the same blows: the power of every spell and the power of the only school of this role, the attack
 -- power and the one that a Druid only has in a form.
 local school
 for word in ("arcane fire frost holy nature shadow"):gmatch("%S+") do if count[word] then school=school==nil and word or false end end
 role.pair=school and count.sp and {"sp",school} or role.forms and count.ap and count.feral and {"ap","feral"} or nil
 role.ways=role.side=="hold" and {"hold","kill","mana","rest"} or role.side=="heal" and {"heal","kill","hold","mana","rest"} or {"kill","hold","mana","rest"}
 role.profiles={}
 for _,profile in ipairs(class.profiles) do
  if profile.role==role.key then role.profiles[#role.profiles+1]=profile end
 end
end
S.language.follow(function()
 R.unit=T("points.unit")
 M.slotNames[18]=T("ranged."..key)
 for _,role in ipairs(list) do role.name=T("role."..key.."."..role.key) end
 for _,profile in ipairs(class.profiles) do
  local word="points."..key.."."..profile.key
  profile.name,profile.description=T(word),S.texts[word..".text"] or ""
 end
end)
function R.find(name) for _,role in ipairs(list) do if role.key==name then return role end end end
-- Do the blows of this hand count? A bow only calls the enemy, and a caster's staff hits nothing.
function R.blow(role,slot)
 if slot==18 then return wands[key] and S.live~=nil and (S.live.level or 60)<60 end
 return role.main and (slot==16 or role.off) or false
end

-- ---- which one
-- The known build closest to these talents names the role. Before the tenth level there is nothing to read.
local function guess(talents)
 local tree,most
 for j=1,3 do local n=M.points(talents or {},j);if n>(most or 0) then tree,most=j,n end end
 if not tree then return end
 local best,near
 for _,role in ipairs(list) do
  if role.tree==tree then
   local common=0
   for _,build in ipairs(class.builds) do
    if build.role==role.key then
     local n=0
     for word,rank in pairs(C.ParseTalentString(build.code) or {}) do n=n+math.min(rank,talents[word] or 0) end
     common=math.max(common,n)
    end
   end
   if not best or common>near then best,near=role,common end
  end
 end
 return best
end
R.guess=guess
-- The choice of the player, else the destination of the talents, else the talents learned, else the usual one. A class
-- that fights has no page for its destination at level 60: one kept from the lower levels says nothing any more.
function R.read()
 local state,live=S.state or {},S.live or {}
 local role=state.role and R.find(state.role)
 if role then return role,"chosen" end
 local road=type(state.road)=="table" and (live.level~=60 or not class.engine or live.fallback or state.road.at==60) and state.road or nil
 role=road and (R.find(road.role) or type(road.code)=="string" and guess(C.ParseTalentString(road.code)))
 if role then return role,"road" end
 -- Talents that could not be read are only stand-ins: they name the role of the fights, not that of a lower level.
 role=(not live.fallback or live.level==60) and guess(live.talents)
 if role then return role,live.fallback and "first" or "talents" end
 return R.find(class.first),"first"
end
-- Under one point, about one statistic more or less, the weights are not precise enough to decide.
R.least=1
-- Points only exist at level 60, for the roles whose weights are published.
function R.scored(role) return S.live~=nil and S.live.level==60 and #(role or R.now).profiles>0 end
-- Does the engine of the class play this role? class.fights names the ones it knows, all of them without it.
function R.fights(role) return class.engine~=nil and (not class.fights or class.fights[(role or R.now).key]==true) end
-- What the places offered was compared for another role or in another way: a page that is open must not mix the two.
local function forget()
 local G=S.goals
 if not G then return end
 G.preempt()
 G.places,G.rows,G.shown,G.recommended,G.ready,G.facts,G.quiet,G.sign={},{},{},nil,nil,nil,nil,nil
 G.settle()
end
function R.sync()
 local role,why=R.read()
 local state=S.state or {}
 local engine=S.live and S.live.level==60 and R.fights(role) and class.engine or nil
 -- Points are a choice beside a fight, and the first answer without one.
 local ep=R.scored(role) and (engine and state.useEP or not engine and not state.plain) and class.ep or nil
 local moved,voice=R.now~=role or S.ep~=ep or S.engine~=engine,S.engine~=engine or R.now==nil or R.fights(R.now)~=R.fights(role)
 R.now,R.why,S.ep,S.engine,S.mana=role,why,ep,engine,engine and class.combat or nil
 S.unit=engine and (ep and "EP" or "DPS") or ep and R.unit or ""
 -- Other sentences: the words that some files keep are written again.
 if voice then S.language.again() end
 if moved then forget() end
 return moved
end
-- ---- the sentences of a class that nothing fights for start with "plain." (Texts.lua). When its engine only waits
-- for level 60, the ones about fights are those of every class. When it leaves this role out, they say so. A sentence
-- written for somebody who strikes has another one, ending with ".caster", for who fights with spells.
local usual={["fact.limit"]=true,["essential.levelTip"]=true,["reason.level"]=true,["reason.levelNext"]=true,["context.score"]=true,["context.blockedTip"]=true,["origin.facts"]=true,["history.howLevel"]=true,["help.1Low"]=true}
function S.language.voice(key)
 if S.engine then return S.engine=="caster" and S.texts[key..".caster"] or nil end
 local words=S.texts
 if class.engine and R.fights() then return words["later."..key] or not usual[key] and words["plain."..key] or nil end
 local text=words["plain."..key]
 if not class.engine then return text end
 return text and text:gsub(words["role.ofClass"],words["role.ofRole"]) or key=="role.noFight" and words[key]:gsub(words["role.ofClass"],words["role.ofRole"]) or nil
end
local function renew(text)
 if S.planner then S.planner.stop() end
 -- What fights is not the same any more: the sheet on trial is made again.
 if S.sheet and S.sheet.engine~=S.engine then S.read(true) end
 S.last=nil;S.past={};S.changed(text)
 if S.auto then S.auto.reset() end
 if S.reminders then S.reminders.update() end
 S.Draw()
end
-- nil goes back to the talents.
function R.choose(name)
 if InCombatLockdown() or not S.state then return end
 S.state.role=name
 if R.sync() then renew(T("role.now",R.now.name)) else S.Draw() end
end
-- The destination of the talents changed. A new one says how the player wants to play: the last choice wins.
function R.follow(new)
 if new and S.state then S.state.role=nil end
 if R.sync() then renew() end
end
-- Points or statistics alone.
function R.method(plain)
 if InCombatLockdown() or not S.state then return end
 if S.engine then S.toggleMode(not plain);return end
 S.state.plain=plain or nil
 if R.sync() then renew() end
end
-- The weights of the role. A Fury Warrior has two sets of them: what is in the hand decides, unless the player did.
function R.weights()
 local role,state=R.now,S.state
 local two=S.live and (db.items[S.live.gear[16]] or {}).hand==4
 local first
 for _,profile in ipairs(role.profiles) do
  if state and state.gearProfile==profile.key then return profile end
  if profile.two and two then first=profile elseif not first and not profile.two then first=profile end
 end
 return first
end
-- One button for each role, for the bar and the settings.
function R.options()
 local out={}
 for j,role in ipairs(list) do
  out[j]={label=role.name,on=role==R.now,key=role.key,tip=R.about(role),run=function() R.choose(role.key) end}
 end
 return out
end
-- The rows of the settings page: the role, the weights when it has two sets of them, then the method.
function R.settings(rows)
 local options=R.options()
 table.insert(options,1,{label=T("set.guess"),on=not (S.state and S.state.role),tip=T("role.auto"),run=function() R.choose(nil) end})
 for j=2,#options do options[j].on=options[j].on and not options[1].on end
 rows[1]={kind="choice",key="role",options=options,fit=true}
 local weights=R.variants()
 if weights then rows[2]={kind="choice",key="weights",options=weights,fit=true} end
end
function R.variants()
 if not S.ep or #R.now.profiles<2 then return end
 local out,now={},R.weights()
 for j,profile in ipairs(R.now.profiles) do
  out[j]={label=profile.name,on=profile==now,tip=T("points."..key.."."..profile.key..".text"),run=function() if profile~=R.weights() then class.ep.select(profile);renew() end end}
 end
 return out
end
function R.methods(rows)
 if not R.scored() then return end
 rows[1]={kind="choice",key="method",options={{label=T("points.name"),on=S.ep~=nil,run=function() R.method(false) end},{label=T("points.facts"),on=S.ep==nil,run=function() R.method(true) end}}}
end
function R.about(role)
 return role.name.."\n"..T("role.side."..role.side).."\n"..T("role."..key.."."..role.key..".1").." "..T("role."..key.."."..role.key..".2")
  ..(role==R.now and "\n"..T("role.why."..R.why) or "\n"..T("role.pick"))
end
-- The names of what counts, on one side: "Force, Agilité, critique".
local rates={cr=true,hr=true,er=true,haste=true,def=true,dodge=true,parry=true,block=true}
local twins={crit="cr",sc="cr",hit="hr",sh="hr",rhit="hr",holyHit="hr",exp="er",speed="haste",cast="haste",dodgep="dodge",parryp="parry",blockp="block",feral="ap",hp="sta"}
function R.names(role,side)
 local out={}
 if side=="kill" and role.main then out[1]=T("role.weapon") end
 for _,word in ipairs(role.order) do
  if word~="dps" and role.count[word] and role.sides[word]==side and not (twins[word] and role.count[twins[word]]) then out[#out+1]=T((rates[word] and "role.stat." or "fact.")..word) end
 end
 if side=="kill" and R.blow(role,18) then out[#out+1]=T("role.wand") end
 return out
end

-- What is lost on one side of such a pair and won on the other is one number: "-14 aux sorts, +21 Ombre" is seven more.
function R.join(list)
 local pair=R.now.pair
 if not pair then return list end
 local at={}
 for j,fact in ipairs(list) do if fact.delta and not fact.neutral and not fact.slot then at[fact.key]=j end end
 local a,b=at[pair[1]],at[pair[2]]
 if not (a and b) or list[a].delta*list[b].delta>0 then return list end
 local one,two=list[a].delta,list[b].delta
 list[a]={key=pair[2],delta=one+two,parts={{pair[1],one},{pair[2],two}}}
 table.remove(list,b)
 if math.abs(one+two)<1e-9 then table.remove(list,a) end
 return list
end

-- ---- what the numbers leave out. Nothing fights for these classes: an effect or the bonus of a set stays unread.
-- It can only help its owner, so it never weakens an answer that already goes its way.
local function silent(id)
 local i=db.items[id]
 return i and ((i.ranged or 0)>5 or i.effects and not (i.stated and not i.skills and not i.mobs)) or false
end
R.silent=silent
-- more: the new outfit has something else to give. less: the old one had. Each says what: an effect or a set.
function R.beyond(old,new)
 local more,less
 for _,slot in ipairs(M.slots) do
  if old[slot]~=new[slot] then more=more or silent(new[slot]) and "limit.new";less=less or silent(old[slot]) and "limit.old" end
 end
 local a,b=M.setCounts(old),M.setCounts(new)
 for set,steps in pairs(db.setSteps) do
  for _,n in ipairs(steps) do
   if (a[set] or 0)<n and (b[set] or 0)>=n then more=more or "limit.setNew" elseif (a[set] or 0)>=n and (b[set] or 0)<n then less=less or "limit.setOld" end
  end
 end
 return more,less
end
local function two(id) return (db.items[id] or {}).hand==4 end
-- The remark beside a number of points, then the side it can only strengthen.
function R.note(before,after)
 local old,new=before.equipment,after.equipment
 -- The weights were measured with one way to hold the weapons.
 if R.now.main and not R.now.forms and old[16] and new[16] and two(old[16])~=two(new[16]) then return T("points.hands") end
 local more,less=R.beyond(old,new)
 if more and less then return T("limit.both") end
 if more then return T(more),"gain" end
 if less then return T(less),"loss" end
end
-- The same for a comparison of statistics (Facts.lua): an answer that an unread effect could turn is left open.
function R.settle(row,old,new)
 local more,less=R.beyond(old,new)
 if not (more or less) then return end
 row.beyond=T(more and less and "limit.both" or more or less)
 if row.open=="mixed" or row.open=="type" or row.open=="armor" or row.open=="untrained" then return end
 if row.direction=="gain" and not less or row.direction=="loss" and not more then row.least=true;return end
 -- seems: what the numbers alone would say, for the page of a slot.
 row.seems,row.direction,row.open=row.direction,nil,"effect"
end
-- A tank counts armor, but a few points between two pieces are not a trade-off: a twentieth of the piece.
function R.weigh(facts,old,new)
 if R.now.side~="hold" then return end
 for _,fact in ipairs(facts) do
  if fact.key=="armorValue" and math.abs(fact.delta)<.05*math.max(DeltaSimArmor[old] or 0,DeltaSimArmor[new] or 0) then fact.neutral=true end
 end
end

-- ---- is a piece worth going for? It raises what the role is there for. When it costs something else, it must clearly
-- bring more than it takes (Path.lua): the page then names it as a trade-off.
local function raises(r)
 local role=R.now
 local first=role.ways[1]
 for _,fact in ipairs(r.list or {}) do
  if fact.delta and not fact.neutral and fact.key~="unskilled" and fact.delta>0 then
   local side=fact.key=="dps" and "kill" or role.sides[fact.key]
   if side==first or side=="kill" and role.side=="hold" or side=="mana" and role.side=="heal" or fact.key=="dps" then return true end
  end
 end
 return false
end
function R.useful(r)
 if r.direction~="gain" and r.open~="mixed" or not raises(r) then return false end
 local up,down=S.path.balance(r.list)
 return up>=1.25*down
end
-- It would be, if an effect that nobody reads did not stand in the way: something to check, never an advice.
function R.check(r) return r.open=="effect" and r.seems=="gain" and raises(r) or false end
-- An order for the lists only, never a number on screen: the weights of the role, else what a caster looks at.
local rough={kill={sp=1,int=.6,hr=1,sh=8,cr=.6,sc=8,haste=.8,cast=8,pierce=1,spi=.3,mp5=.8,mana=.03,sta=.2,arcane=.8,fire=.8,frost=.8,nature=.6,shadow=.8,holy=.8},
 heal={heal=1,int=.6,cr=.5,sc=6,haste=.4,cast=4,spi=.5,mp5=1,mana=.03,sta=.2}}
function R.priority()
 local profile=R.weights()
 return profile and profile.weights or rough[R.now.side] or rough.kill
end
local ep=class.ep
ep.labels=setmetatable({},{__index=function(_,word) return capital(S.texts["fact."..word] or word) end})
-- "+15 Force   ·   +33 pts", in the unit of the answer above it.
function R.line(q)
 local number=S.facts.number
 return S.count(number(q.diff,true),T("fact."..q.key)).."   ·   "..number(q.amount,true).." "..S.unit
end
-- What a comparison by points leaves aside: stamina for who kills, said rather than forgotten.
function R.unweighed(before,after)
 local weights,out=R.weights().weights,{}
 for _,word in ipairs({"sta","hp","armorValue"}) do
  local d=(after.stats[word] or 0)-(before.stats[word] or 0)
  if not weights[word] and math.abs(d)>.5 then out[#out+1]=S.count(string.format("%+.0f",d),T("fact."..word)) end
 end
 if #out>0 then return T("points.aside",table.concat(out,", ")) end
end
-- What a percentage says, its rating says better: left out of the lists of what is worth the most.
R.percent={crit=true,sc=true,hit=true,sh=true,rhit=true,holyHit=true,exp=true,speed=true,cast=true,dodgep=true,parryp=true,blockp=true,feral=true,feralSkill=true,phys=true}
R.sync()

-- ---- /dsim role, points, stats. What asks for a fight says that there is none.
local fights={dps=true,run=true,fresh=true,poison=true,bilan=true,boss=true,preparation=true,["préparation"]=true}
function R.command(cmd,arg)
 local function say(text) print("|cffffd100DeltaSim|r "..text) end
 if cmd=="role" or cmd=="rôle" then
  for _,role in ipairs(list) do if arg==role.key or arg==role.name:lower() then R.choose(role.key);say(T("role.now",role.name));return true end end
  if arg=="auto" then R.choose(nil);say(T("role.now",R.now.name));return true end
  -- The page of the fight takes the place of the page of the role: the choice is then in the settings.
  if S.engine then S.essential.settings=2;S.essential.navigate(4) else S.essential.navigate(3);S.essential.enter(3) end
  S.open()
  return true
 end
 if cmd=="points" or cmd=="ep" or cmd=="stats" then
  R.method(cmd=="stats")
  say(T(S.ep and "points.on" or S.engine and "ui.modeDPS" or cmd=="stats" and "points.off" or #R.now.profiles==0 and "points.none" or "points.later"))
  return true
 end
 if S.engine then return end
 if cmd=="debug" then say(T("role.now",R.now.name).."   "..C.TalentString(S.live.talents));return true end
 if fights[cmd] then say(T("role.noFight"));return true end
end
