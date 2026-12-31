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
 if R.now and R.now.force and numbers.str then numbers.ap,numbers.str=(numbers.ap or 0)+2*numbers.str,nil end
 if pair and numbers[pair[1]] then numbers[pair[2]],numbers[pair[1]]=(numbers[pair[2]] or 0)+numbers[pair[1]],nil end
 return numbers
end
-- A class that has a single way to play has no other one to keep a piece for.
function R.other() end
function R.also() end
-- An outfit kept for the other engine of the class: its pieces can be worn, its talents and its habits are not for this one.
-- The same for one that heals beside one that hurts, when one engine plays both (Healers.lua): its talents say which.
function R.foreign(o)
 if not class or o.engine==nil then return false elseif class.engines then return o.engine~=S.engine end
 local role=R.now and R.guess(o.talents)
 return role~=nil and (role.side=="heal")~=(R.now.side=="heal")
end
-- The time between two blows that an enchant or a stone adds its damage to. A paw takes it at every blow, one second for a
-- cat, two and a half for a bear, whatever the weapon (sim/druid/forms.go, imbue_test.go).
function R.pace(i)
 local role=R.now
 if role and role.forms and i.hand then return role.side=="kill" and (S.live and S.live.level or 60)>=20 and 1 or 2.5 end
 return i.speed
end
-- ---- what the numbers leave out. Nothing fights for these classes: an effect or the bonus of a set stays unread.
-- It can only help its owner, so it never weakens an answer that already goes its way. Two leathers take something back,
-- a tenth more damage from fire and a quarter of the speed: theirs can go either way.
local costly={[9509]=true,[273084]=true}
local function silent(id,whole)
 local i=db.items[id]
 if not i then return false end
 local relic=(i.ranged or 0)>5
 if not relic and (not i.effects or i.stated and not i.skills and not i.mobs) then return false end
 -- The fights of a level below 60 (Beta.lua) leave out what those of level 60 do, and no more. Three weapons are in them as a guess. whole: a
 -- protection or a journey counts too, that no fight has to play.
 if whole or not S.beta or not S.beta.on() or S.beta.guessed(id)>0 then return whole or not S.beta or not S.beta.on() end
 -- Nobody they fight there is a beast, an undead or a demon, and the reference says nothing of the effect of some pieces of these levels.
 return relic and not DeltaSimItems.items[id] or i.mobs~=nil or i.leveling and not DeltaSimItems.items[id] or M.partialItem(id) and true or false
end
R.unread=silent
-- For the column of a chart, where a role reads it.
R.silent=list and silent or nil
-- more: the new outfit has something else to give. less: the old one had. Each says what: an effect or a set.
function R.beyond(old,new,whole)
 local more,less
 for _,slot in ipairs(M.slots) do
  if old[slot]~=new[slot] then
   more=more or silent(new[slot],whole) and "limit.new" or costly[old[slot]] and "limit.old" or nil
   less=less or silent(old[slot],whole) and "limit.old" or costly[new[slot]] and "limit.new" or nil
  end
 end
 local a,b=M.setCounts(old),M.setCounts(new)
 -- Only the sets that one of the two outfits holds: the answer is the same for all the others.
 for _,held in ipairs({a,b}) do for set in pairs(held) do
  for n in pairs(db.setOpen[set] or {}) do
   if (a[set] or 0)<n and (b[set] or 0)>=n then more=more or "limit.setNew" elseif (a[set] or 0)>=n and (b[set] or 0)<n then less=less or "limit.setOld" end
  end
 end end
 return more,less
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
  -- Agility makes a tank harder to hit. Intelligence is damage for a caster, and for who turns it into attack power with a
  -- talent (mind), only mana for the others: a healer heals longer with it, not more.
  role.sides[word]=(holds[word] or role.side=="hold" and word=="agi") and "hold" or (flows[word] or word=="int" and (role.side=="heal" or not role.caster and not role.mind)) and "mana" or hurts[word] and "kill" or job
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
 -- One point of Strength is two of attack power, and nothing else for who strikes without a shield (sim/warrior/warrior.go,
 -- paladin.go, shaman.go, druid.go).
 role.force=(role.forms or role.main and role.side=="kill") and count.str and count.ap or nil
 role.ways=role.side=="hold" and {"hold","kill","mana","rest"} or role.side=="heal" and {"heal","kill","hold","mana","rest"} or {"kill","hold","mana","rest"}
 role.profiles={}
 for _,profile in ipairs(class.profiles) do
  if profile.role==role.key then role.profiles[#role.profiles+1]=profile end
 end
end
S.language.follow(function()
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
-- A tank holds a shield in the other hand, unless he fights in a form.
function R.shield(role) return role.side=="hold" and role.main and not role.forms or false end

-- ---- which one
-- The known build closest to these talents names the role. Before the tenth level there is nothing to read.
-- Two talents of the Priest say nothing of his role, everybody levels with them: with his first points in the wand, he was
-- a healer. Every Mage starts with the wand and the free missiles of the Arcane tree, whatever he casts. Three others only
-- raise the damage of the Holy spells of a Priest: no healer takes them, whatever the tree they are in.
local anybody={PRIEST={"wandSpecialization","spiritTap"},MAGE={"wandSpecialization","improvedChanneling","missileBarrage","arcaneConcentration"}}
local striker={PRIEST={"smite","powerInLight","holyPrecision","searingLight"}}
local function guess(talents)
 if anybody[key] then talents=M.copy(talents or {});for _,word in ipairs(anybody[key]) do talents[word]=nil end end
 local tree,most
 for j=1,3 do local n=M.points(talents or {},j);if n>(most or 0) then tree,most=j,n end end
 if not tree then return end
 local sign=striker[key]
 if sign and tree~=R.find(class.first).tree then
  for j=2,#sign do if (talents[sign[j]] or 0)>0 then return R.find(sign[1]) end end
 end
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
-- Between the choice and the talents, the outfit that he wears (Wardrobe.lua): who levels to strike puts another one on to heal.
function R.base()
 local state,live=S.state or {},S.live or {}
 local role
 local road=type(state.road)=="table" and not state.road.left and (live.level~=60 or not class.engine or live.fallback or state.road.at==60) and state.road or nil
 role=road and (R.find(road.role) or type(road.code)=="string" and guess(C.ParseTalentString(road.code)))
 if role then return role,"road" end
 role=not live.fallback and guess(live.talents)
 if role then
  if not state.talentString then state.known=role.key end -- read in the game, not typed
  return role,"talents"
 end
 -- Nothing to read for a moment: the client that has just started, the trainer who takes the points back. The last talents still
 -- say who he is; another role would make his sheet again, without the piece that he tries.
 role=(live.fallback or not next(live.talents or {})) and R.find(state.known)
 if role then return role,"talents" end
 -- Talents that could not be read are only stand-ins: they name the role of the fights, not that of a lower level.
 role=live.level==60 and guess(live.talents)
 if role then return role,"first" end
 return R.find(class.first),"first"
end
-- Taking his points back to heal instead of killing is a choice too, and the last one: the role that he had picked before goes, and so does the
-- say of a build that he followed the other way (road.left: it stays his, for the day when he comes back to it). built: the points of each tree, as
-- they were last read. A few points more change nothing, and those that a trainer has just taken back are waited for.
local built
local function respent()
 local state,live=S.state,S.live
 if not state or not live or live.fallback or state.talentString or built==live.talents or not next(live.talents or {}) then return end
 built=live.talents
 local base=guess(live.talents)
 if not base then return end
 local was,now,all,old,less=type(state.built)=="table" and state.built or {},{side=base.side},0,0,false
 for j=1,3 do now[j]=M.points(live.talents,j);all,old,less=all+now[j],old+(was[j] or 0),less or now[j]<(was[j] or 0) end
 if all<.8*old then return end
 if less and was.side~=base.side then
  state.role=nil
  local road=type(state.road)=="table" and state.road
  local to=road and (R.find(road.role) or type(road.code)=="string" and guess(C.ParseTalentString(road.code)))
  if to then road.left=to.side~=base.side or nil end
 end
 state.built=now
end
function R.read()
 respent()
 local base,why=R.base()
 -- Read first: another outfit undoes the last choice.
 local worn=S.wardrobe and S.wardrobe.plays(base)
 local role=S.state and S.state.role and R.find(S.state.role)
 if role then return role,"chosen" end
 if worn then return worn,"outfit" end
 return base,why
end
-- Under one point, about one statistic more or less, the weights are not precise enough to decide.
R.least=1
-- Points only exist at level 60, for the roles whose weights are published.
function R.scored(role) return S.live~=nil and S.live.level==60 and #(role or R.now).profiles>0 end
-- Does the engine of the class play this role before level 60 too? A tank only when it is his damage that he wants to know: how long he holds needs no
-- fight (Foe.lua, F.outlasts). Not a healer: his spells of these levels are not written yet (PriestHeal.lua).
function R.early(role)
 role=role or R.now
 return role.side=="kill" or role.side=="hold" and S.state~=nil and S.state.aim=="damage"
end
-- Is it the engine in place that plays it? A class with two engines only fights with one of them at a time (Stage.lua).
-- Those that strike, that hold and that heal are not measured by the same number: he sees those of his kind.
function R.plays(role)
 role=R.find((role or R.now).key)
 return (not class.engines or class.engines[role.key]==class.engine) and role.side==R.now.side
end
function R.sync()
 local role,why=R.read()
 local state=S.state or {}
 if role.side~="heal" and class.combat and class.combat.heals and state.sheet then state.people=(state.sheet.options or {}).group end
 -- The healer's side leaves before his engine does: the stage keeps an engine as its files left it (Stage.lua).
 if role.side~="heal" and class.combat and class.combat.turn then class.combat.turn(false) end
 local turned=DeltaSimStage.play(role.key)
 local engine=S.live and (S.live.level==60 or S.beta.level(role) and R.early(role)) and class.engine or nil
 S.fought=engine and role or nil -- whose fights it plays: another role can be asked about for a moment (R.other)
 -- Points are a choice beside a fight.
 local ep=R.scored(role) and engine and state.useEP and class.ep or nil
 local moved,voice=turned or R.now~=role or S.ep~=ep or S.engine~=engine,turned or S.engine~=engine or R.now==nil
 R.now,R.why,S.ep,S.engine,S.mana=role,why,ep,engine,engine and class.combat or nil
 if class.combat and class.combat.turn then class.combat.turn(engine~=nil and role.side=="heal") end
 local measured=S.measure
 local unit=S.measured(engine and not ep and S.mana.measure and S.mana.measure() or nil)
 -- A tank who strikes and a Warrior who strikes share an engine, not their sentences; nor do those of level 60 (said, below).
 local tone=(S.fought and S.fought.side or "")..(S.live and S.live.level<60 and "<" or "")
 moved,voice=moved or S.measure~=measured,voice or S.measure~=measured or R.tone~=tone
 R.tone=tone
 S.unit=engine and (ep and "EP" or unit) or ""
 -- Other sentences: the words that some files keep are written again.
 if voice then S.language.again() end
 -- What the places offered was compared for another role or in another way: a page that is open must not mix the two.
 if moved and S.goals then S.goals.forget() end
 return moved
end
-- ---- the sentences of who waits for level 60, whom nothing fights for yet, start with "plain." (Texts.lua). A sentence
-- written for somebody who strikes has another one, ending with ".caster", for who fights with spells, or with the word of
-- the class when it is true of this one alone. A role that strikes beside a caster of its class has words of its own, DRUID.cat, or names in
-- its table the sentences that it borrows from the caster (says).
local function said(key)
 -- A tank who asks what he deals before level 60 meets two elites of a dungeon, where the others are alone in front of one creature.
 if S.fought and S.fought.side=="hold" and S.live.level<60 and S.texts[key..".dungeon"] then return S.texts[key..".dungeon"] end
 -- What measures something else than damage says so, or does not name it (S.measure).
 -- A healer keeps his own words with points too: they never speak of damage. Those that are true of his class alone end with his name, SHAMAN.heal.
 local other=S.mana and S.mana.heals and S.texts[key.."."..S.mana.key] or (S.measure or S.mana and S.mana.heals) and S.texts[key.."."..(S.measure or "heal")] or (S.measure or S.ep and S.mana and S.mana.measure and S.mana.measure()) and S.texts[key..".measure"]
 if other then return other end
 if S.engine=="caster" then return S.texts[key.."."..class.key] or S.texts[key..".caster"] or nil end
 local own=S.engine and S.mana
 if S.engine then return own and (own.key and S.texts[key.."."..own.key] or own.says and own.says[key] and S.texts[own.says[key]]) or nil end
 return S.texts["plain."..key]
end
function S.language.voice(key) return S.language.heard(key,said) end
-- borrowed: the talents of the sheet are those of a known build of the last role, that nobody could read in the game.
local function renew(text,borrowed)
 if S.planner then S.planner.stop() end
 -- What fights is not the same any more: the sheet on trial is made again.
 if S.sheet and (S.sheet.engine~=S.engine or borrowed) then S.read(true) end
 S.last=nil;S.past={};S.changed(text)
 if S.auto then S.auto.reset() end
 if S.reminders then S.reminders.update() end
 S.Draw()
end
-- nil goes back to the talents.
function R.choose(name)
 if InCombatLockdown() or not S.state then return end
 S.state.role=name
 -- Talents that nobody could read were those of a known build of the last role: they do not say the next one.
 if not name and class.engines and S.live and S.live.fallback then S.live=M.live(S.state) end
 if R.sync() then renew(T("role.now",R.now.name),class.engines and S.sheet and S.sheet.fallback) else S.Draw() end
end
-- One click on "follow my talents": what he picked and the build that he followed have no more say.
function R.back()
 if InCombatLockdown() or not S.state then return end
 if type(S.state.road)=="table" then S.state.road.left=true end
 R.choose(nil)
end
-- What his talents say, against what speaks for him now: a role that he picked, or at level 60 a build that he follows. Nil when they agree on what he
-- is there for. Before level 60 a build is where he goes, not where he is.
function R.against()
 local state,live=S.state,S.live
 if not state or not live or live.fallback or not (R.why=="chosen" or R.why=="road" and live.level==60) then return end
 local his=guess(live.talents)
 return his and his.side~=R.now.side and his or nil
end
-- The destination of the talents changed. A new one says how the player wants to play: the last choice wins.
function R.follow(new)
 if new and S.state then S.state.role=nil end
 if R.sync() then renew() end
end
-- What a tank can be judged on: the three measures of a fight at level 60, before it how long he holds or his damage. Nil where nothing answers.
function R.aims()
 if R.now.side~="hold" or S.ep or not S.live then return end
 if S.live.level==60 then return S.mana and S.mana.aims end
 return S.beta.answers(true) and DeltaSimDB.beta~=false and {"hold","damage"} or nil
end
function R.aimed() return S.live.level==60 and S.mana.aim() or S.fought and "damage" or "hold" end
-- What the fights of a tank measure (Foe.lua, F.aim).
function R.aim(word)
 if InCombatLockdown() or not S.state then return end
 S.state.aim=word
 if R.sync() then renew(T("aim."..R.aimed()..".now")) end
end
-- Points, or not.
function R.method(plain)
 if not InCombatLockdown() and S.state and S.engine then S.toggleMode(not plain) end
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
 local words=R.aims()
 if words then
  local aims={}
  for j,word in ipairs(words) do aims[j]={label=T("aim."..word),tip=T("aim."..word..".tip"),on=R.aimed()==word,run=function() R.aim(word) end} end
  rows[#rows+1]={kind="choice",key="aim",options=aims,fit=true,text=#words==2 and T("set.aimYoung") or nil}
 end
end
function R.variants()
 if not S.ep or #R.now.profiles<2 then return end
 local out,now={},R.weights()
 for j,profile in ipairs(R.now.profiles) do
  out[j]={label=profile.name,on=profile==now,tip=T("points."..key.."."..profile.key..".text"),run=function() if profile~=R.weights() then class.ep.select(profile);renew() end end}
 end
 return out
end
function R.about(role)
 -- What a role that strikes much less than another one of its class is worth beside it, at level 60 and before (docs/PRETRE.md).
 local beside="role."..key.."."..role.key..(S.live and S.live.level==60 and ".worth" or ".young")
 return role.name.."\n"..T("role.side."..role.side).."\n"..T("role."..key.."."..role.key..".1").." "..T("role."..key.."."..role.key..".2")
  ..(role==R.now and "\n"..T("role.why."..R.why) or "\n"..T("role.pick"))
  ..(S.texts[beside] and "\n"..T(beside) or "")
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
 -- Before level 40 the wand comes first, as long as a point of its damage outweighs one of spell damage in the order of the
 -- pieces (Path.lua): not once a Warlock drains life instead.
 if side=="kill" and R.blow(role,18) then table.insert(out,S.live.level<40 and (S.path.weights().bow or 0)>1 and 1 or #out+1,T("role.wand")) end
 return out
end

-- What is lost on one side of such a pair and won on the other is one number: "-14 aux sorts, +21 Ombre" is seven more,
-- "+11 Force, -12 PA" is ten.
local function merge(list,a,b,rate)
 local i,j
 for n,fact in ipairs(list) do
  if fact.delta and not fact.neutral and not fact.slot then if fact.key==a then i=n elseif fact.key==b then j=n end end
 end
 if not (i and j) or list[i].delta*list[j].delta>0 then return end
 local parts,sum={},list[i].delta*rate+list[j].delta
 for _,fact in ipairs({list[i],list[j]}) do
  for _,q in ipairs(fact.parts or {{fact.key,fact.delta}}) do parts[#parts+1]=q end
 end
 -- force: Strength is in it. The order of the pieces still weighs each of its numbers (W.balance).
 list[i]=math.abs(sum)>1e-9 and {key=b,delta=sum,parts=parts,force=rate>1 or list[i].force or list[j].force or nil} or false
 table.remove(list,j)
 for n=#list,1,-1 do if not list[n] then table.remove(list,n) end end
 return true
end
function R.join(list)
 local pair,force=R.now.pair,R.now.force
 while pair and merge(list,pair[1],pair[2],1) or force and (merge(list,"str","ap",2) or merge(list,"str","feral",2)) do end
 return list
end

local function two(id) return (db.items[id] or {}).hand==4 end
-- The remark beside a number of points, then the side it can only strengthen.
function R.note(before,after)
 local old,new=before.equipment,after.equipment
 local more,less=R.beyond(old,new)
 -- A tank holds a shield, and no point says it: the weapon that fills both hands is never plainly better, the one that leaves
 -- him a hand gives more than its number.
 if new[16] and old[16]~=new[16] and R.shield(R.now) then
  if two(new[16]) then return T("fact.unshielded"),not more and "loss" or nil end
  if two(old[16]) then return T("fact.hands"),not less and "gain" or nil end
 end
 -- The weights were measured with one way to hold the weapons.
 if R.now.main and not R.now.forms and old[16] and new[16] and two(old[16])~=two(new[16]) then return T("points.hands") end
 if more and less then return T(more~=less and "limit.both" or more) end
 if more then return T(more),"gain" end
 if less then return T(less),"loss" end
end
-- What an effect adds to a weapon: a tenth of its damage, 18 % at most, Thunderfury apart, for the 167 blades and wands whose
-- rate and damage the reference gives. A weapon that strikes a fifth harder than the other is past it, whatever that one does. When the reference
-- knows what it does, a quarter more than that is enough: techniques multiply the blows, not the effect.
-- which: the side whose effect stands in the way, "old" for a gain, "new" for a loss. A wand (5) is a weapon like another here.
local function past(row,old,new,which)
 local id=which=="old" and old[row.slot] or new[row.slot]
 local i,known=db.items[id],S.facts.effect(id)
 if not i or not i.low or i.ranged and i.ranged~=5 or i.set then return false end
 for _,fact in ipairs(row.list) do
  if fact.key=="dps" and fact.slot==row.slot and not fact.neutral then
   local ahead=which=="old" and fact.delta or -fact.delta
   if ahead<(known and 1.25*known or .2*(i.low+i.high)/2/(i.speed or 1)) then return false end
   local a,b=M.copy(old),M.copy(new)
   a[row.slot],b[row.slot]=nil,nil
   local more,less=R.beyond(a,b)
   return not (which=="old" and less or which=="new" and more)
  end
 end
 return false
end
-- The same for a comparison of statistics (Facts.lua): an answer that an unread effect could turn is left open.
function R.settle(row,old,new)
 local more,less=R.beyond(old,new)
 if not (more or less) then return end
 row.beyond=T(more and less and more~=less and "limit.both" or more or less)
 if row.open=="mixed" or row.open=="type" or row.open=="armor" or row.weighed then return end
 if row.direction=="gain" and not less or row.direction=="loss" and not more then row.least=true;return end
 if row.direction=="gain" and past(row,old,new,"old") or row.direction=="loss" and past(row,old,new,"new") then return end
 -- seems: what the numbers alone would say, for the page of a slot.
 row.seems,row.direction,row.open=row.direction,nil,"effect"
end
-- A tank counts armor, but a few points between two pieces are not a trade-off: a twentieth of the piece. Below level 60
-- a Warrior, a Paladin or a Shaman who strikes takes every blow himself: he counts it from a twentieth of all he wears,
-- plate for mail.
function R.weigh(facts,old,new,worn)
 local hold=R.now.side=="hold"
 if not hold and not (R.now.main and S.live and S.live.level<60 and S.path.minds("armorValue")) then return end
 for _,fact in ipairs(facts) do
  if fact.key=="armorValue" then
   if hold and math.abs(fact.delta)<.05*math.max(DeltaSimArmor[old] or 0,DeltaSimArmor[new] or 0) then fact.neutral=true
   elseif not hold and math.abs(fact.delta)>=.05*(worn.stats.armorValue or 0) then fact.neutral=nil end
  end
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
   -- Mana is what a healer heals with, and what these two kill with: Spirit Tap turns the Spirit of a Priest into the next
   -- fight, and a Mage alone spends a fifth of his time drinking (docs/MAGE.md). Life Tap turns the life of a Warlock into
   -- mana: whatever counts for him is a reason (docs/CLASSES.md).
   if side==first or side=="kill" and role.side=="hold" or side=="mana" and (role.side=="heal" or key=="PRIEST" or key=="MAGE") or fact.key=="dps" or key=="WARLOCK" then return true end
  end
 end
 return false
end
-- What its numbers say of a weapon that a weapon master teaches first (Facts.lua), else its answer.
local function told(r) if r.once then return r.once[1],r.once[2] end return r.direction,r.open end
function R.useful(r)
 local direction,open=told(r)
 if direction~="gain" and open~="mixed" or not raises(r) then return false end
 local up,down=S.path.balance(r.list)
 return up>=1.25*down
end
-- Who kills alone and heals in dungeons would sell a good staff if nobody said a word. For a choice that cannot be taken
-- back, a quest reward or a roll: the first side that the player does not play today ("heal", "kill", "hold") for which
-- this piece would be shown among those worth going for, how much, to choose between two pieces, and the words for it.
-- Its page has the numbers, one click away.
-- A healer wants healing or mana on it: the critical strikes of a helmet of Strength are no reason to keep it for him.
local feeds={heal=true,int=true,spi=true,mp5=true,mana=true}
-- Who holds a two-handed weapon has no hand for the shield of his other role: it is read against the hand that he would free.
local function serves(item,base,before)
 local most
 local both=R.shield(R.now) and two(base.gear[16])
 for _,slot in ipairs(item.slots) do
  local own,total=base,before
  if both and slot==17 then own=M.copy(base);own.gear[16],own.ench[16],own.suffix[16]=nil,nil,nil;total=S.facts.total(own) end
  local r=S.facts.row(own,total,item,slot)
  local up,down=S.path.balance(r.list)
  local least=math.max(1,(slot>15 and .05 or .1)*S.path.measure(base.gear[slot],base.suffix[slot]))
  local fit=R.now.side~="heal"
  for _,fact in ipairs(r.list or {}) do fit=fit or feeds[fact.key] and (fact.delta or 0)>0 end
  if fit and not r.error and not r.untrained and up-down>=least and R.useful(r) then most=math.max(most or 0,up-down) end
 end
 return most
end
function R.other(item)
 if #list<2 or not item or not S.facts.available() then return end
 local own,base,seen=R.now,S.loot.baseline(),{[R.now.side]=true}
 local before=S.facts.total(base)
 for _,role in ipairs(list) do
  if not seen[role.side] then
   -- An outfit that he keeps for this side: the piece is read against it, not against what he strikes with.
   local mine,plays=S.wardrobe.dressed(role.side)
   R.now=plays or role
   local ok,gain=pcall(function() return serves(item,mine or base,mine and S.facts.total(mine) or before) end)
   R.now=own
   if not ok then error(gain,0) end
   if gain then
    -- Named only when nothing else could be meant: two roles that heal are one word, "to heal".
    local alone=true;for _,q in ipairs(list) do if q~=role and q.side==role.side then alone=false end end
    return role.side,gain,(plays or alone) and T("roll.alsoRole",(plays or role).name) or (T("side."..role.side):gsub("^%u",string.lower))
   end
  end
 end
end
-- The same question for a tooltip and for the page of the bags: a piece that is no better today is not one to sell yet. The
-- answer is kept until the character or his role changes, since both are drawn all the time.
local also={}
function R.also(item,verdict)
 for _,row in ipairs(verdict and verdict.rows or {}) do if row.direction=="gain" or row.cause or not row.facts then return end end
 if also.live~=S.live or also.role~=R.now then also={live=S.live,role=R.now} end
 local one=also[item.key]
 if not one then one={R.other(item)};also[item.key]=one end
 return one[1],one[3]
end
-- It would be, if an effect that nobody reads did not stand in the way: something to check, never an advice.
function R.check(r) return select(2,told(r))=="effect" and r.seems=="gain" and raises(r) or false end
-- An order for the lists only, never a number on screen: the weights that the reference publishes for the role, else those
-- of the levels (Path.lua), which know its schools of magic.
function R.priority()
 local profile=R.weights()
 return profile and profile.weights or (S.path.weights())
end
local ep=class.ep
ep.labels=setmetatable({},{__index=function(_,word) return capital(S.texts["fact."..word] or word) end})
-- "+15 Force   ·   +33 pts", in the unit of the answer above it.
function R.line(q)
 local number=S.facts.number
 return S.count(number(q.diff,true),T("fact."..q.key)).."   ·   "..number(q.amount,true).." "..S.unit..(q.capped and "   ·   "..T("points.capped") or "")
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
R.sync()

-- ---- /dsim role, points, stats. What asks for a simulated fight says that there is none: the real ones have their page.
local fights={dps=true,run=true,fresh=true,poison=true,boss=true,preparation=true,["préparation"]=true}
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
 if fights[cmd] then say(S.beta.hint() or S.beta.answer() and T("role.noFight."..S.beta.answer()) or T("role.noFight"));return true end
end
