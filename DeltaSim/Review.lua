-- The real fights of the player, at every level: only his own completed session of the meter is read. No CLEU, group
-- history or network calls. Beside a simulation at level 60; alone everywhere else, because nothing is simulated there.
local S,M,T=DeltaSim,DeltaSimProfiles,DeltaSim.text
local R={page=1}
S.review=R
local min,max,fmt=math.min,math.max,string.format
local function safe(v)
 if issecretvalue and issecretvalue(v) then return nil end
 return v
end
local function number(v)
 v=safe(v)
 if type(v)=="number" and v>=0 and v<math.huge then return v end
end
local function query(fn,...)
 if type(fn)~="function" then return end
 local ok,v=pcall(fn,...)
 if ok then return safe(v) end
end
local function blocked()return InCombatLockdown() or UnitAffectingCombat("player") end
-- The first versions kept the white hits under the number that the meter gives them: they stand under ours like the others.
local mended
local function history()
 local list=S.state.reviews or {}
 S.state.reviews=list
 if mended~=list then
  mended=list
  for _,r in ipairs(list) do
   local white=r.spells and r.spells[6603]
   if white then r.spells[0]=(r.spells[0] or 0)+white;r.spells[6603]=nil end
   -- Compared by an older version with a whole raid, when nobody knew what he had on him: the question is asked again.
   if r.model and r.bare==nil and not r.carried and not (r.snapshot and r.snapshot.sheet and r.snapshot.sheet.at) then
    r.model,r.sd,r.n,r.predicted,r.reference,r.scenario,r.warn,r.advice,r.least=nil
   end
  end
 end
 return list
end
local function store(row)
 local h=history()
 table.insert(h,1,row)
 while #h>10 do h[#h]=nil end
 R.page=1;R.row=row;R.error=nil;R.confirm=nil
end
local function current()
 return R.row or history()[1]
end
function R.choose(index)
 R.row=history()[index];R.error=nil;R.page=1;R.confirm=nil
end
-- Does he heal today? A fight that he healed (row.heals) holds healing per second under dps, whatever he plays when he reads it again.
local function heals() return S.roles.now~=nil and S.roles.now.side=="heal" end
R.heals=heals
-- Can this character fight in the simulation? Without it, a fight is shown for what it was.
local function simulated() return S.engine and not S.ep and S.beta.plays() or false end
-- Damage says nothing of a healer's fights, and healing nothing of those of who strikes.
local function plays(r) return simulated() and (r.heals or false)==(S.measure=="heal") end
local function copyBase()
 -- A creature killed with a fishing pole says nothing of his outfit.
 if not S.live or not S.state or not S.sheet or S.stale or S.live.fishing or not simulated() then return end
 local b=S.loot.baseline()
 if not S.live.fallback and next(S.live.talents or {}) and not S.same(S.live.talents,b.talents) then
  b.talents=M.copy(S.live.talents);b.options=M.copy(S.live.options or {});b.needsTalents=nil
 end
 b.name=nil;b.warnings=nil
 return {sheet=b,target=S.beta.on() and S.beta.foe() or M.copy(DeltaSimDB.target)}
end
local pending,serial,prior,latest=nil,0,{},nil
-- ---- the time when he fights. The meter of the game counts from the first blow of anybody to the end of the last creature: a friend or a pet that
-- goes first, a walk, a beast that dies to somebody else. The real players of the beta were timed on what they did (tools/below60/logs.py, acting):
-- from his first gesture to his last one, a cast or a swing, without the pauses that are longer than what his weapon needs (Beta.lua, B.pause), half a
-- pause between two of them on each side.
-- lasting: {when, how long} of what he left burning, up to the end of the fight: it fights for him.
local function acting(times,pause,lasting,finish)
 local all,from,last,n=0,nil,nil,0
 if lasting and lasting[1] then
  local list={}
  for j,t in ipairs(times) do list[j]=t end
  for _,q in ipairs(lasting) do for t=q[1]+3,q[1]+q[2],3 do if t<=finish then list[#list+1]=t end end end
  table.sort(list);times=list
 end
 for _,t in ipairs(times) do
  if last and t-last>pause then all,from,n=all+(n>1 and (last-from)*(1+1/(n-1)) or 1.5),nil,0 end
  -- A shot is told as a cast and as a swing: one gesture.
  if n==0 or t-last>.05 then from,n,last=from or t,n+1,t end
 end
 return n>0 and all+(n>1 and (last-from)*(1+1/(n-1)) or 1.5) or nil
end
R.acting=acting
-- What the weapons of his sheet take, when no blow of the fight said it: the bow of a Hunter, and nothing for the paws of a Druid.
local function pace(snap)
 local slow
 for _,slot in ipairs(S.class.key=="HUNTER" and {18} or S.class.key=="DRUID" and {} or {16,17}) do
  local i=snap and snap.sheet and DeltaSimCatalog.items[snap.sheet.gear[slot]]
  if i and i.low and (i.speed or 0)>0 then slow=max(slow or 0,i.speed) end
 end
 return slow
end
-- Before level 60, a fight shorter than that compares with nothing. At level 60, ten seconds.
local LEAST,SHORT=4,10
-- A buff of his own that was off is told from that much DPS on, over all the fights that are read.
local LOST=1
-- What he did a second while he fought, and whether it is known: before level 60, and at level 60 against what is no boss (r.common), where the
-- meter counts the walk from one creature to the next. A pet has a time of its own: that of its
-- skills, or the whole fight when it has too few of them.
function R.rate(r)
 if not r.busy or r.heals or not (S.beta.on() or r.common) or r.busy<(r.common and SHORT or LEAST)*(r.fights or 1) then return r.dps,false end
 local pet=0
 for _,n in pairs(r.pet or {}) do pet=pet+n end
 return (r.total-pet)/r.busy+pet/(r.petBusy or r.duration),true
end
-- The last spells used out of combat: the one that opens a fight leaves before it.
local before={}
local function makeRow(total,duration,label,manual)
 if not total or not duration or duration<1 or duration>86400 or total<=0 then return end
 return {at=time(),dps=total/duration,total=total,duration=duration,label=label or T("review.fight"),manual=manual,spells={}}
end
local function collect(source,details,seconds)
 if not source or not safe(source.isLocalPlayer) then return end
 local row=makeRow(number(source.totalAmount),seconds)
 if not row then return end
 for _,s in ipairs(safe(details and details.combatSpells) or {}) do
  if safe(s) then
   local id,total=number(s.spellID),number(s.totalAmount)
   if id==6603 then id=0 end
   -- The blows of a pet are among those of its master, with the name of the creature beside (DamageMeterEntry.lua).
   local creature=safe(s.creatureName)
   local list=row.spells
   if type(creature)=="string" and creature~="" then row.pet=row.pet or {};list=row.pet end
   if id and total and total>0 then list[id]=(list[id] or 0)+total end
   row.over=(row.over or 0)+(number(s.overkillAmount) or 0)
  end
 end
 return row
end
local function fetch(id,seconds,heal)
 local api=C_DamageMeter
 local kinds=Enum and Enum.DamageMeterType or {}
 local kind=heal and (kinds.HealingDone or 2) or kinds.DamageDone or 0
 local session=query(api.GetCombatSessionFromID,id,kind)
 if not session then return end
 for _,src in ipairs(safe(session.combatSources) or {}) do
  if safe(src) and safe(src.isLocalPlayer) then
   local guid=safe(src.sourceGUID) or query(UnitGUID,"player")
   local details=guid and query(api.GetCombatSessionSourceFromID,id,kind,guid,number(src.sourceCreatureID))
   return collect(src,details,number(session.durationSeconds) or seconds),number(src.totalAmount)
  end
 end
end
-- Who heals reads his healing, unless he struck more than he healed: alone against a creature, he fights like anybody. The meter has no word for
-- what fell on somebody already healed (DamageMeterDocumentation.lua). The one that it has for blows, overkillAmount, is only told by the
-- diagnosis: nobody knows yet what it says of a heal.
local function read(id,seconds,heal)
 local dealt=fetch(id,seconds)
 local healed,said
 if heal then healed,said=fetch(id,seconds,true) end
 if healed and not (dealt and dealt.total>healed.total) then healed.heals=true;return healed end
 if dealt then
  dealt.over=nil
  -- What the meter gave of his heals all the same, false when it named nobody: told by the diagnosis alone.
  if heal then dealt.healed={said or false,healed and healed.over or 0} end
 end
 return dealt
end
-- The meter of the game is an option that the player can turn off: it is there, and may have nothing to say (Blizzard_DamageMeter).
function R.off()
 local ok,on=pcall(C_CVar and C_CVar.GetCVarBool or function() end,"damageMeterEnabled")
 if not ok or issecretvalue and issecretvalue(on) or on~=false then return end
 -- Where it is, in the words of this client.
 local where=type(OPTIONS)=="string" and OPTIONS or T("review.options")
 return type(ADVANCED_OPTIONS_LABEL)=="string" and where..", "..ADVANCED_OPTIONS_LABEL or where
end
-- Can he type a number of his own? Damage, where something is simulated beside it.
local function types() return simulated() and not heals() end
local function unreadable() return T("review.unreadable")..(types() and " "..T("review.typeIt") or "") end
local function readMeter(manual)
 local api=C_DamageMeter
 if not api or query(api.IsDamageMeterAvailable)==false then return nil,T("review.noMeter") end
 local sessions=query(api.GetAvailableCombatSessions)
 if not sessions then return nil,R.off() and T("review.meterOff",R.off()) or T("review.noSession") end
 local candidates,hidden={}
 local heal=manual and heals() or not manual and pending and pending.heal
 for _,s in ipairs(sessions) do
  local id=safe(s) and number(s.sessionID)
  if id then
   candidates[#candidates+1]={id=id,seconds=number(s.durationSeconds)}
  else
   -- Unknown ordering. Never pair an older session with the latest pull automatically.
   if not manual then return nil,unreadable() end
   hidden=unreadable()
  end
 end
 table.sort(candidates,function(a,b)return a.id>b.id end)
 -- Saved rows keep their session signature, so a reload cannot store one twice.
 prior={}
 for _,old in ipairs(history()) do if old.source then prior[old.source]=old end end
 for _,entry in ipairs(candidates) do
  local id=entry.id
  local r=read(id,entry.seconds,heal)
  if not r then
   -- An older session never stands in for a fight whose figures are protected or missing.
   if not manual then return nil,unreadable() end
   hidden=unreadable()
  else
   local signature=id.."/"..r.duration.."/"..r.total
   local known=prior[signature]
   if known then
    if manual then R.row=known;R.page=1;R.error=nil end
    return known,hidden
   end
   if not manual and latest and id<=latest then return nil,T("review.nothingNew") end
   if not manual and pending and math.abs(pending.elapsed-r.duration)>max(6,r.duration*.2) then
    return nil,T("review.otherLength")
   end
   local ctx=not manual and pending
   -- Against another player nothing compares: his armor and his health are his own, and he runs away (docs/CARNET.md).
   r.rival=ctx and not ctx.boss and ctx.rival or nil
   r.label=r.rival and T("review.rival") or ctx and (ctx.boss or ctx.name) or T("review.session")
   r.snapshot=ctx and ctx.snapshot or nil
   -- His weapon was as good as he handled it.
   if r.snapshot then r.snapshot.sheet.fought,r.snapshot.sheet.lack=true,S.facts.lacking(r.snapshot.sheet.gear) end
   -- The same fight is played with what he had on him, not with the preparation of the workshop.
   if r.snapshot and ctx.seen then
    S.present.wear(r.snapshot.sheet,ctx.seen);S.present.used(r.snapshot.sheet,ctx.casts)
    r.snapshot.sheet.lived=true -- what he had there worked there (Profiles.lua, M.gives)
    r.carried,r.gauge={ctx.seen.help,ctx.seen.drunk,ctx.seen.world},ctx.gauge
   end
   r.casts,r.swings,r.petCasts=ctx and ctx.casts or nil,ctx and ctx.swings or nil,ctx and ctx.petCasts or nil
   r.outcome=ctx and ctx.outcome or nil
   if ctx and ctx.seen and ctx.seen.off and not r.heals then
    r.off={}
    for _,id in ipairs(ctx.seen.off) do if not S.beta.renewed(id,ctx.casts) then r.off[#r.off+1]=id end end
   end
   if ctx and not r.heals then
    local mine,hers=acting(ctx.acts,S.beta.pause(ctx.pace or pace(ctx.snapshot)),ctx.lasting,ctx.started+ctx.elapsed),#ctx.petActs>=r.duration/8 and acting(ctx.petActs,5) or nil
    -- Nearly the whole fight is the whole fight.
    local function within(n) return n and (n>=.95*r.duration and r.duration or math.floor(n*10+.5)/10) or nil end
    r.busy,r.petBusy=within(mine),within(hers)
   end
   r.boss=ctx and ctx.boss and true or nil
   r.common=ctx and ctx.met and not ctx.boss and not r.heals and not (r.snapshot and r.snapshot.sheet.at) and true or nil
   r.raid=r.boss and ctx.lone or nil
   if r.heals and ctx then
    r.left,r.crowd=ctx.left,r.boss and ctx.crowd or nil
    -- In a raid he heals a whole group.
    if ctx.crowd and r.snapshot then r.snapshot.sheet.options.group=5 end
   end
   r.source=signature
   latest=max(latest or 0,id)
   if manual or not S.state.noReview then store(r) end
   R.fresh=r
   return r,hidden
  end
 end
 return nil,hidden or R.off() and T("review.meterOff",R.off()) or T("review.noDamage")
end
function R.import(manual)
 if not S.state then return end
 if blocked() then R.error=T("review.fighting");return end
 local ok,r,msg=pcall(readMeter,manual)
 if not ok then R.error=T("review.protected");return end
 if msg then R.error=msg end
 return r
end
function R.manual()
 local dps=tonumber((R.dps or ""):gsub(",","."):match("^[%d%.]+$") or "")
 local seconds=tonumber(R.seconds)
 if not dps or not seconds or dps<=0 or dps>1000000 or seconds<10 or seconds>1200 then
  R.error=T("review.wrong");return
 end
 store(makeRow(dps*seconds,seconds,T("review.manual"),true))
 R.form=nil
end
local level
-- White hits have no spell of their own: 0 stands for them on both sides. The blow that Blade Flurry copies has one, 1230700 in
-- the logs of the game (WoWSims, EV-0233).
local aliases={["Main Hand"]=0,["Off Hand"]=0,["Pet Attack"]="p0",["Demon Attack"]="p0",["Seal of Command"]=20424,["Seal of Righteousness"]=25713,["Judgement of Righteousness"]=20286,
 ["Seal of Fury"]=20418,["Judgement of Fury"]=20414,["Holy Shield"]=1239570,Shieldsworn=456544,["Eye for an Eye"]=25997,Reckoning=0,
 ["Holy Shock"]=25902,["Consecration"]=1280349,["Windfury"]=10610,["Blade Flurry"]=1230700,["Volley"]=1279715,
 ["Deep Wounds"]=412609,["Sweeping Strikes"]=12723}
-- One blow more is a plain blow for the meter of the game, whoever gives it: a talent or a piece.
setmetatable(aliases,{__index=function(_,name) return type(name)=="string" and name:find("^Extra Attack: ") and 0 or nil end})
local cooldowns={ROGUE={{13750,"AdrenalineRush"},{13877,"BladeFlurry"}},HUNTER={{3045},{19574,"bestialWrath"}},PALADIN={{20216,"divineFavor"}},
 WARRIOR={{12328,"deathWish"}}}
-- A technique that he knows, that weighs in the estimate and that he never used: a fact, for him to judge. The client gives the names, which join
-- the ranks of one technique and the number of its damage. Nothing is said of what may be there before the fight begins, a seal, a poison, a
-- totem, nor of what a demon does, nor of what only strikes an enemy whose life is low: nobody knows whether he could.
local WEIGHS=.08
local lasting={"^Seal of","Poison$","Weapon$","Totem$","Aura$","Shield$","^Windfury","^Thorns","^Firebolt","^Lash of Pain","^Execute$","^Hammer of Wrath$"}
local function presses(name) for _,word in ipairs(lasting) do if name:find(word) then return false end end return true end
-- Those that wait for each other: who casts one goes without the other, and what the estimate gets from it is not what he lost. A Shaman was told
-- "never used here: Flame Shock, 70 DPS" for a gain of nothing beside his Earth Shock (30 December 2026), and a Hunter would have been told
-- "Summon Hawk, 17 DPS" beside his Arcane Shot.
local together=({SHAMAN={{8042,8050,8056}},HUNTER={{3044,1293241}}})[S.class and S.class.key] or {}
local missed,spellName
-- Several series as one, each with its share of the seconds.
local function mixed(results,shares)
 local all,out=0,{dps=0,stdev=0,abilities={}}
 for _,seconds in ipairs(shares) do all=all+seconds end
 for j,z in ipairs(results) do
  local k=(shares[j] or 0)/all -- a series beyond them asks something else
  out.dps,out.stdev=out.dps+k*z.dps,out.stdev+k*z.stdev
  for name,v in pairs(z.abilities) do out.abilities[name]=out.abilities[name] or {dps=0};out.abilities[name].dps=out.abilities[name].dps+k*v.dps end
 end
 return out
end
-- lost: what the best of his own buffs would have brought, and in how many of these fights he went without: {id, delta, fights, of}.
-- grown: {own, what the estimate would be with a full skill}.
local function advice(r,p,pressed,lost,grown)
 -- What a skill that was behind cost him says more than anything else.
 if grown then return T("review.grown",grown.own.name,grown.rank,grown.own.max,S.whole(grown.dps)) end
 -- A fight kept before 0.48.3 does not say how he handled his weapon: its estimate supposes a full skill.
 local worn=r.snapshot and r.snapshot.sheet and not r.snapshot.sheet.fought and r.snapshot.sheet.gear
 local low=worn and S.live and S.facts.behind(worn)
 if low and worn[low.slot]==S.live.gear[low.slot] then return T("review.skill",low.own.name,low.own.rank,low.own.max) end
 if not r.casts or not next(r.casts) then return end
 local name,dps=missed(r,pressed)
 local gone=lost and spellName(lost.id)
 if gone and (not name or lost.delta*(lost.fights and lost.fights/lost.of or 1)>dps) then
  if not lost.fights then return T("review.off",gone,S.whole(lost.delta)) end
  -- Those that an older version kept do not say it: they are not counted among them.
  return lost.of==r.fights and T("review.offIn",gone,lost.fights,lost.of,S.whole(lost.delta)) or T("review.offSome",gone,lost.fights,S.whole(lost.delta))
 end
 if name then return T("review.never",name,S.whole(dps)) end
 for _,v in ipairs(S.mana and S.mana.cooldowns or cooldowns[S.class.key] or {}) do
  local name=S.names.spell(v[1]) or S.texts["review.spell."..v[1]]
  -- His talents say that he has it. The client says it of what a trainer teaches: too young a Hunter has no Rapid Fire.
  local has=v[2] and p.talents[v[2]] or not v[2] and S.beta.knows(v[1])
  if name and has and not r.casts[v[1]] and r.duration>=30 then return T("review.unused",name) end
 end
end
-- What comes back in two minutes or more waits for a boss: against a creature of a dungeon it only counts when he used it there.
local function spent(r)
 for _,v in ipairs(S.mana and S.mana.cooldowns or cooldowns[S.class.key] or {}) do if (r.casts or {})[v[1]] then return true end end
 return false
end
-- What a piece, its enchant or a set sends has the number of its spell for the meter; one blow more is a plain blow.
local function sent(name,b)
 local function among(def)
  for _,one in ipairs(def and def.procs or {}) do if (one.label or def.name)==name then return one.kind=="extra" and 0 or one.spell end end
 end
 for slot,id in pairs(b.gear) do
  local found=among(DeltaSimItems.items[id]) or among(DeltaSimItems.enchants[b.ench[slot]])
  if not found then
   local set=DeltaSimItems.sets[(DeltaSimCatalog.items[id] or {}).set]
   for _,bonus in pairs(set and set.bonuses or {}) do found=found or among(bonus) end
  end
  if found then return found end
 end
end
function R.compare()
 if S.busy or blocked() or not simulated() then return end
 -- At his own level the sum of his fights says more than any of them: it is played like one of them.
 local low=S.beta.on()
 local r=low and R.whole and level() or current()
 if not r then R.error=T("review.none");return end
 local timed,least=low or r.common,low and LEAST or SHORT
 local seconds=(timed and r.busy or r.duration)/(r.fights or 1)
 if timed and r.busy and r.busy<r.duration and seconds<least then R.error=T(r.fights and "review.briefAll" or "review.brief",math.floor(seconds+.5));return end
 if seconds<least or seconds>1200 then R.error=T("review.length",least);return end
 if not plays(r) or r.rival then return end
 local snap=r.snapshot or copyBase()
 if not snap then R.error=T("review.stale");return end
 local d={duration=seconds,durationVariation=r.fights and min(5,seconds/3) or 0,target=M.copy(snap.target),rates=M.copy(DeltaSimDB.rates)}
 if not snap.sheet.at and not r.common then S.encounter.normalize(d) end
 local p=M.build(snap.sheet,d)
 if snap.sheet.at and r.casts and not p.error then S.beta.played(p,r.casts,r.fights,r.petCasts) end
 local kept=r.common and not spent(r) or false
 local function alone(one) if kept and one.options then one.options.cooldowns=false end end
 alone(p)
 if p.error or not S.beta.plays() or snap.sheet.needsTalents then R.error=p.error or T("review.sheet");return end
 R.error=nil
 -- The game measured damage, whatever a tank asks of his pieces.
 if S.mana and S.mana.aims then p.options.aim="damage" end
 -- What he had on him that day is not known: a fight of before 0.31, one read by hand, or one where the client hid it. The truth lies between
 -- the preparation of the workshop and nothing at all but his poisons: both are played.
 local jobs,shares,sheet={p},nil,snap.sheet
 -- The fights of a level were not all fought with the same help: each kind of it is played, the four that lasted longest, and counts for its
 -- seconds. The stones of the sheet stay: what a line of the logbook says of them is the number of an enchant.
 if r.fights and r.had then
  jobs,shares={},{}
  for j=1,min(4,#r.had) do
   local what,b=r.had[j][1],M.copy(snap.sheet)
   if what~="" then
    S.present.wear(b,S.present.recall(what));b.stones,b.lived=M.copy(snap.sheet.stones),true
   end
   local one=M.build(b,d)
   S.beta.played(one,r.casts,r.fights,r.petCasts)
   if one.error then jobs,shares={p},nil;break end
   if S.mana and S.mana.aims then one.options.aim="damage" end
   jobs[j],shares[j]=one,r.had[j][2]
   if j==1 then sheet=b end
  end
 end
 if not low and not r.carried then
  local bare=M.copy(snap.sheet)
  M.prepareRaid(bare,false);bare.poisons=M.copy(snap.sheet.poisons or {})
  jobs[2]=M.build(bare,d);alone(jobs[2])
  if jobs[2].error then jobs[2]=nil elseif S.mana and S.mana.aims then jobs[2].options.aim="damage" end
 end
 -- What he puts on himself and did not have: the same fight without it. It counts for nothing in the estimate itself.
 local first,off=#jobs,{}
 for _,id in ipairs(low and not r.heals and r.off or {}) do
  local z=M.copy(sheet);S.beta.without(z,id)
  local one=M.build(z,d)
  S.beta.played(one,r.casts,r.fights,r.petCasts)
  if S.mana and S.mana.aims then one.options.aim="damage" end
  if not one.error then off[#off+1]=id;jobs[first+#off]=one end
 end
 -- The skill of his weapon was far behind: the same fight with a full one, to say what it cost.
 local late,full=not r.heals and snap.sheet.lack,nil
 local slot=late and ((late[18] or 0)>=S.facts.BEHIND and 18 or (late[16] or 0)>=S.facts.BEHIND and 16 or (late[17] or 0)>=S.facts.BEHIND and 17) or nil
 local own=slot and S.facts.skill(DeltaSimCatalog.items[snap.sheet.gear[slot]])
 if own then
  local z=M.copy(sheet);z.lack=nil
  local one=M.build(z,d)
  S.beta.played(one,r.casts,r.fights,r.petCasts);alone(one)
  if S.mana and S.mana.aims then one.options.aim="damage" end
  if not one.error then full=#jobs+1;jobs[full]=one end
 end
 local n=DeltaSimDB.iterations
 local icons=S.damageIcons(snap.sheet)
 S.runSeries(jobs,n,nil,nil,function(results)
  local z,least=results[1],first>1 and results[2] or nil
  if shares then z,least=mixed(results,shares),nil end
  r.model=z.dps;r.sd=z.stdev;r.n=n;r.predicted={}
  -- False once it was asked: nothing on him that day would have changed it.
  r.bare=least and least.dps<.98*z.dps and least.dps or false
  -- What he would have had left without a pause: the seconds that the simulation gives to his mana, beside those of this fight. They leave out the
  -- potions and what a Druid gives, which can last to the end of a fight of less than a minute: nothing is known of these.
  local long=0
  for _,one in ipairs(r.heals and results or {}) do long=max(long,one.beside and one.beside.lasts and one.beside.lasts.mean or 0) end
  r.rest=seconds>=60 and long>0 and max(0,1-seconds/long) or nil
  r.reference=T(r.snapshot and "review.then" or "review.now")
  r.scenario=(snap.sheet.at or r.common) and T("beta.foe",p.target.level) or r.heals and T((p.options.group or 1)>1 and "healed.five" or "healed.one") or S.encounter.label(p.target)
  r.warn=p.warnings[1] or snap.sheet.fallback and T("review.fallback") or nil
  local pressed={}
  -- Another order of heals is no mistake: only the whole is put side by side.
  for name,v in pairs(r.heals and {} or z.abilities) do
   local icon=icons(name)
   local id=S.mana and S.mana.meter and S.mana.meter(name,snap.sheet) or aliases[name] or icon.spell or sent(name,snap.sheet)
   if id and v.dps>0 then r.predicted[id]=(r.predicted[id] or 0)+v.dps;pressed[id]=presses(name) or nil end
  end
  local lost,most
  for j,id in ipairs(off) do
   local delta,margin=S.pairedDiff(results[first+j].samples,results[1].samples,n)
   local fights=r.fights and r.offIn[id]
   local weight=delta*(fights and fights/r.asked or 1)
   if delta>margin and weight>=LOST and (not most or weight>most) then lost,most={id=id,delta=delta,fights=fights,of=r.asked},weight end
  end
  -- Worth a word when it cost him a tenth.
  local more=full and results[full].dps
  r.advice=not r.heals and advice(r,p,pressed,lost,more and more>=1.1*z.dps and {own=own,rank=own.max-late[slot],dps=more} or nil) or nil
 end)
end
local frame=CreateFrame("Frame")
for _,e in ipairs({"PLAYER_REGEN_DISABLED","PLAYER_REGEN_ENABLED","ENCOUNTER_START","ENCOUNTER_END","UNIT_SPELLCAST_SUCCEEDED","PLAYER_SWING","PLAYER_TARGET_CHANGED","DAMAGE_METER_RESET"}) do pcall(frame.RegisterEvent,frame,e) end
pcall(function() frame:RegisterUnitEvent("UNIT_TARGET","target") end) -- the friend that he heals turns to another creature
local boss,lone
local book=function() return S.logbook end -- it comes after this file
local OPENING=3
-- A spell that goes on by itself fights for him as long.
local function lasts(q,spell,t) local n=S.beta.lasting()[spell];if n then q.lasting[#q.lasting+1]={t,n} end end
-- What he carries as the fight begins. The client can hide it while he fights: it is read again at the end then.
local function carried(q)
 -- Nothing stays on who died: that is not what he fought with.
 if not q.snapshot or q.seen or query(UnitIsDeadOrGhost,"player") then return end
 local seen=S.present.read()
 -- The sheet of the client at that moment, for the diagnosis alone (Checkup.lua).
 if seen and not seen.hidden then
  q.seen,q.gauge=seen,S.checkup and S.checkup.gauge() or nil
  -- Only the start of a fight says that something of his own was off all along.
  if not q.elapsed and S.beta.on() then seen.off=S.beta.off(seen) end
 end
end
-- What was off as the fight began and is on him at its end came meanwhile, from him or from a friend: nobody knows how long he went without. Nor
-- when the end says nothing, or when he died.
local function stays(q)
 local off=q.seen and q.seen.off
 if not off or not off[1] then return end
 local now=not query(UnitIsDeadOrGhost,"player") and S.present.read()
 if not now or now.hidden then q.seen.off=nil;return end
 local still,kept={},{}
 for _,id in ipairs(S.beta.off(now)) do still[id]=true end
 for _,id in ipairs(off) do if still[id] then kept[#kept+1]=id end end
 q.seen.off=kept
end
-- The first creature that he looks at in this fight is the one that the simulation plays, below level 60 (Beta.lua) and at level 60 out of a raid:
-- thirty-eight dungeon fights of a Shaman were read beside the boss of a raid, level 63, that his page is set to (30 December 2026). Nobody weakens
-- it, as far as anybody knows. Who is alone has it in front of him, and so has a tank. The one who heals has no creature at all.
local FAR=5
local function against(q)
 if not q.snapshot or q.met then return end
 local low=q.snapshot.sheet.at
 if not low and (q.crowd or q.heal) then return end
 local foe,met=S.beta.foe()
 if not met then return end
 if not low then
  -- Far below him, it dies before anything can be said: the levels that the fights know stop there.
  if foe.level<60-FAR then return end
  -- Alone against a level 62 or more: a training dummy. It stands for the one that he set on his page.
  if foe.level>=62 and not query(IsInGroup) then return end
  if query(IsInGroup) and not (S.roles.now and S.roles.now.side=="hold") then foe.front=nil end
 end
 q.met,q.snapshot.target=true,foe
end
-- What the player looks at, by its name in the list: a creature, never another player, whose name is not ours to keep. The second value says that
-- it was one, or what belongs to one. Who heals looks at a friend: the creature is then the one that this friend looks at.
local function facing()
 for _,unit in ipairs({"target","targettarget"}) do
  if query(UnitExists,unit) and query(UnitCanAttack,"player",unit)~=false then
   if query(UnitIsPlayer,unit) or query(UnitPlayerControlled,unit) then return nil,true end
   local name=query(UnitName,unit)
   return type(name)=="string" and name~="" and name or nil
  end
 end
end
-- What stands before him, or before the friend that he heals.
local function look(q) local name,rival=facing();q.name,q.rival=q.name or name,q.rival or rival;against(q);book().target(q) end
-- What is left of his mana, as a share. The client can hide it while he fights, and nothing says what it answers for who died.
local function left()
 if query(UnitIsDeadOrGhost,"player") then return end
 local now,most=number(query(UnitPower,"player",0)),number(query(UnitPowerMax,"player",0))
 return now and most and most>0 and min(1,now/most) or nil
end
frame:SetScript("OnEvent",function(_,event,a,b,c,d,e)
 if event=="DAMAGE_METER_RESET" then latest=nil;return end
 if not S.state or S.state.noReview and not book().on() then return end
 if event=="PLAYER_REGEN_DISABLED" then
  serial=serial+1
  pending={started=GetTime(),casts={},petCasts={},acts={},petActs={},lasting={},swings={[0]=0,[1]=0,[2]=0},snapshot=copyBase(),boss=boss,lone=lone,heal=heals(),crowd=query(IsInRaid) or nil}
  for _,q in ipairs(before) do if GetTime()-q[2]<=OPENING then pending.casts[q[1]]=(pending.casts[q[1]] or 0)+1;pending.acts[#pending.acts+1]=q[2];lasts(pending,q[1],q[2]) end end
  before={}
  pending.name,pending.rival=facing()
  carried(pending);against(pending)
  book().open(pending)
 elseif event=="PLAYER_SWING" then
  local hand=safe(b)
  if pending and not pending.elapsed and pending.swings[hand] then
   -- The client says how long this weapon takes with the haste of that moment.
   local speed=number(a)
   if speed and speed>0 and speed<10 then pending.pace=max(pending.pace or 0,speed) end
   pending.swings[hand]=pending.swings[hand]+1;pending.acts[#pending.acts+1]=GetTime() end
 elseif event=="PLAYER_TARGET_CHANGED" or event=="UNIT_TARGET" then
  if pending and not pending.elapsed then look(pending) end
 elseif event=="ENCOUNTER_START" then
  boss,lone=safe(b),S.beta.lone(number(a)) or nil
  if pending then pending.boss,pending.lone=boss,lone end
 elseif event=="ENCOUNTER_END" then
  if pending then pending.outcome=number(e) end
  boss,lone=nil
 elseif event=="UNIT_SPELLCAST_SUCCEEDED" then
  local who=safe(a)
  if pending and not pending.elapsed and (who=="player" or who=="pet") then
   local spell,list=number(c),who=="pet" and pending.petCasts or pending.casts
   if spell then
    list[spell]=(list[spell] or 0)+1
    local acts=who=="pet" and pending.petActs or pending.acts
    acts[#acts+1]=GetTime()
    if who~="pet" then lasts(pending,spell,GetTime()) end
   end
   -- A friend turns to another one without a word to who heals him.
   if pending.heal and who=="player" then look(pending) end
  elseif who=="player" and number(c) then
   -- The fight before may still wait for its meter.
   before[#before+1]={number(c),GetTime()}
   if #before>5 then table.remove(before,1) end
  end
 elseif event=="PLAYER_REGEN_ENABLED" and pending then
  pending.elapsed=GetTime()-pending.started
  pending.left=pending.heal and left() or nil
  carried(pending);stays(pending)
  before={}
  local id=serial
  local function finish(retry)
   if serial~=id or not pending or blocked() or S.state.noReview and not book().on() then return end
   R.fresh=nil
   local r=R.import(false)
   if not r and retry and C_Timer and C_Timer.After then C_Timer.After(1.5,function()finish(false)end);return end
   -- A fight the meter had already given is in the book since then.
   if r and R.fresh==r then book().add(r,pending) end
   pending=nil
   if S.frame and S.frame:IsShown() then S.Draw() end
  end
  if C_Timer and C_Timer.After then C_Timer.After(.6,function()finish(true)end) else finish(false) end
 end
end)
spellName=function(id)
 local name=C_Spell and query(C_Spell.GetSpellName,id)
 return name or query(GetSpellInfo,id) or (id==0 and T("review.swings") or T("review.spell",id))
end
-- What helps a Warlock is a demon, not a pet.
local demon=S.class and S.class.key=="WARLOCK"
-- Nor is a totem: the meter gives its name beside what it strikes.
local totems=S.class and S.class.key=="SHAMAN"
local function called(v) return v.pet and not totems and T(demon and "real.ofDemon" or "real.ofPet",spellName(v.id)) or spellName(v.id) end
-- ---- the real fights, beside the simulated ones. Drawn on the combat page.
local LEFT=236
local whole=S.whole
local function length(v)
 local s=math.floor(v+.5)
 return s<120 and T("fight.seconds",s) or s%60==0 and T("fight.minutes",s/60) or T("review.both",math.floor(s/60),s%60)
end
-- How often a spell was used, as far as the client tells: the blows of both hands for the white hits, and nothing for what
-- goes off by itself.
-- A heal that has another number than the spell that gives it: Holy Shock, Light's Vigil, Prayer of Mending, Penance, Holy Nova, the totem.
local gives={[1311605]=1311606,[25914]=20473,[25913]=20929,[25903]=20930,[1310912]=1310911,[1311591]=1311590,[1311596]=1311595,
 [401863]=401859,[1313379]=1240826,[1313381]=1240827,[402289]=402174,[1240723]=1240720,[1240724]=1240721,[1316991]=1316995,
 [23455]=15237,[23458]=15430,[23459]=15431,[27803]=27799,[27804]=27800,[27805]=27801,[5672]=5394,[6371]=6375,[6372]=6377,[10460]=10462,[10461]=10463}
local function times(r,id)
 local swings,casts=r.swings or {},r.casts or {}
 local n=id==0 and (swings[0] or 0)+(swings[1] or 0) or casts[gives[id]] or casts[id] or id==75 and swings[2]
 return n and n>0 and n or nil
end
-- The white hits have no spell to give them a picture: theirs is the weapon that he held. What an enchant sends has the one of the enchant.
function S.meterIcon(ui,x,y,size,r,v)
 local b=r.snapshot and r.snapshot.sheet or S.live
 local item=v.id==0 and not v.pet and b and b.gear and b.gear[16]
 for slot=16,17 do
  local e=not item and b and b.gear and b.gear[slot] and b.ench and M.enchant(b,slot)
  for _,one in ipairs(e and (DeltaSimItems.enchants[e.id] or {}).procs or {}) do if one.spell==v.id and e.icon then return ui.icon(x,y,size,{icon=e.icon}) end end
 end
 return ui.icon(x,y,size,item and {id=item,icon=(DeltaSimCatalog.items[item] or {}).icon} or nil,not item and v.id or nil)
end
-- One line per technique of either side: what was measured, what the simulation expects. met: only what the game counted, for a page that
-- has no simulation to show, even when the fight was simulated as another role.
-- The meter of the game counts what a wand does under the number of the shot of a Hunter, 75, and tells its casts under its own, 5019 (seen on a
-- Priest, client 1.60.1, 30 December 2026). The fights name it by its own.
local wand=S.class and ({MAGE=true,PRIEST=true,WARLOCK=true})[S.class.key] and 5019 or 75
local function techniques(r,met)
 local by,rows={},{}
 -- Beside an estimate, what each one did a second is that of the time when he fought, as the whole.
 local known=not met and select(2,R.rate(r))
 local his,hers=known and r.busy or r.duration,known and r.petBusy or r.duration
 for id,total in pairs(r.spells or {}) do
  local n=times(r,id)
  if id==75 then id,n=wand,n or times(r,wand) end
  if total>0 then by[id]={id=id,real=total/his,times=n,each=n and total/n} end
 end
 -- A pet has its own lines: its plain blows, "p0", are none of those of its master.
 for id,total in pairs(r.pet or {}) do
  local n=r.petCasts and r.petCasts[id]
  by["p"..id]={id=id,pet=true,real=total/hers,times=n,each=n and total/n}
 end
 for id,dps in pairs(not met and r.predicted or {}) do
  local key=id~="p0" and not by[id] and by["p"..id] and "p"..id or id
  -- Another rank of the same technique has another number, and the same name.
  if type(id)=="number" and id~=0 and not by[key] then
   for other,row in pairs(by) do if not row.pet and row.id~=0 and not row.model and spellName(row.id)==spellName(id) then key=other end end
  end
  by[key]=by[key] or {id=id=="p0" and 0 or id,pet=id=="p0" or nil}
  by[key].model=dps
 end
 for _,row in pairs(by) do row.top=max(row.real or 0,row.model or 0);rows[#rows+1]=row end
 table.sort(rows,function(a,b) if a.top~=b.top then return a.top>b.top end if a.id~=b.id then return a.id<b.id end return not a.pet and b.pet or false end)
 return rows
end
R.techniques=techniques
-- The heaviest of those that he presses in the estimate, knows, and used in no way that the meter or the client tells. pressed: their numbers.
missed=function(r,pressed)
 local known,best={},nil
 for _,id in ipairs(S.beta.learned()) do known[spellName(id)]=true end
 local cast={}
 for _,list in ipairs({r.casts or {},r.petCasts or {}}) do for id in pairs(list) do cast[spellName(id)]=true end end
 local beside={}
 for _,group in ipairs(together) do
  local any=false
  for _,id in ipairs(group) do any=any or cast[spellName(id)] end
  if any then for _,id in ipairs(group) do beside[spellName(id)]=true end end
 end
 for _,v in ipairs(techniques(r)) do
  local name=not v.pet and spellName(v.id)
  if name and v.model and not v.real and not v.times and pressed[v.id] and known[name] and not cast[name]
   and v.model>=WEIGHS*r.model and not beside[name] and (not best or v.model>best.model) then best=v end
 end
 if best then return spellName(best.id),best.model end
end
-- The fights kept at this level, as one row: the logbook adds them up.
level=function()
 local sum=S.logbook.today()
 if sum then sum.label=T("log.level",S.live.level) end
 return sum
end
local BOOK,TOOLS=98,72
local function recent(ui,F,T,X,Y,h)
 local tall=h-BOOK-TOOLS-16
 F.well(ui,X,Y,LEFT,tall)
 local function flip() S.state.noReview=not S.state.noReview or nil;serial=serial+1;pending=nil end
 F.text(ui,X+14,Y+8,LEFT-88,34,T("real.after"),F.ink,13,nil,2)
 F.switch(ui,X+LEFT-72,Y+6,not S.state.noReview,flip,T("real.afterTip"))
 ui.hit(X+8,Y+6,LEFT-84,38,flip,T("real.afterTip"))
 local list,rows=history(),{}
 local sum=level()
 if sum then rows[1]={row=sum,on=R.whole,run=function() R.whole,R.form,R.copy,R.page=true,nil,nil,1 end,tip=T("real.fights",sum.fights,length(sum.duration))} end
 for j,z in ipairs(list) do rows[#rows+1]={row=z,on=not R.whole and z==current(),run=function() R.choose(j);R.whole,R.form,R.copy=nil end,tip=T(z.heals and "healed.line" or "real.line",whole(z.dps),length(z.duration))} end
 -- Damage and healing in one list: each number says which one it is.
 local mixed=false
 for _,one in ipairs(rows) do mixed=mixed or (one.row.heals or false)~=(rows[1].row.heals or false) end
 if #rows==0 then F.text(ui,X+18,Y+60,LEFT-36,80,T("real.empty"),F.dim,13,"CENTER",4) end
 for j=1,min(#rows,math.floor((tall-52)/32)) do
  local one=rows[j]
  local z,y=one.row,Y+48+(j-1)*32
  local on=one.on and not R.form and not R.copy
  if on then F.well(ui,X+8,y,LEFT-16,30,true) end
  F.text(ui,X+18,y,LEFT-100,30,F.fit(z.label or "",13,LEFT-102),(on or z.fights) and F.gold or F.ink,13)
  F.text(ui,X+LEFT-84,y,66,30,whole(z.dps)..(mixed and (z.heals and " HPS" or " DPS") or ""),F.ink,mixed and 12 or 14,"RIGHT")
  ui.hit(X+8,y,LEFT-16,30,one.run,(z.label or "").."\n"..one.tip)
 end
 -- The logbook keeps what this list forgets.
 local book=S.logbook
 local y,n=Y+tall+8,book.count()
 F.well(ui,X,y,LEFT,BOOK)
 local function keep() book.set(not book.on());serial=serial+1;pending=nil end
 F.text(ui,X+14,y+7,LEFT-88,24,T("log.title"),F.gold,14)
 F.switch(ui,X+LEFT-72,y+6,book.on(),keep,T("log.tip"))
 ui.hit(X+8,y+6,LEFT-84,26,keep,T("log.tip"))
 if n>0 then
  F.text(ui,X+14,y+36,LEFT-28,20,T(n>1 and "log.many" or "log.one",n),F.dim,12)
  F.button(ui,X+10,y+60,LEFT-20,28,T("log.copy"),function() R.copy=not R.copy or nil;R.form,R.confirm,R.every=nil end,R.copy and "red" or "dark",T("log.copyTip"),13)
 else F.text(ui,X+14,y+34,LEFT-28,56,T(book.on() and "log.none" or "log.off"),F.dim,12,nil,3) end
 y=y+BOOK+8
 F.button(ui,X,y,LEFT,34,T("real.read"),function() R.form,R.copy,R.whole=nil;R.import(true) end,"red",T(heals() and "healed.readTip" or "real.readTip"),14)
 local half=math.floor(LEFT/2)-3
 if types() then F.button(ui,X,y+40,half,30,T("real.type"),function() R.form=not R.form or nil;R.copy,R.error=nil;R.seconds=tostring(DeltaSimDB.duration) end,"dark",T("real.typeTip"),12)
 else half=LEFT end
 F.button(ui,X+LEFT-half,y+40,half,30,T(R.confirm=="list" and "real.sure" or "real.clear"),function()
  if R.confirm~="list" then R.confirm="list";return end
  S.state.reviews={};R.row,R.confirm,R.error,R.form=nil;prior={};pending=nil;serial=serial+1
 end,"dark",T("real.clearTip"),12)
end
local function form(ui,F,T,X,Y,w,h)
 F.well(ui,X,Y,w,h)
 -- Nothing to compare with: the meter alone, and no number to type.
 local low=not simulated() or heals()
 F.text(ui,X+20,Y+14,w-40,28,T(low and "real.view.real" or "real.title"),F.gold,18)
 for j=1,3 do F.text(ui,X+20,Y+50+(j-1)*26,w-40,24,T(j==2 and heals() and "healed.how" or "real.how"..j..(low and j<3 and "Low" or "")),F.dim,13) end
 if low then return end
 F.text(ui,X+20,Y+150,200,22,T("real.dps"),F.ink,14)
 F.input(ui,X+20,Y+176,200,32,"realDps",R.dps or "",function(text) R.dps=text end,function(text) R.dps=text end)
 F.text(ui,X+236,Y+150,200,22,T("real.seconds"),F.ink,14)
 F.input(ui,X+236,Y+176,120,32,"realTime",R.seconds or tostring(DeltaSimDB.duration),function(text) R.seconds=text end,function(text) R.seconds=text end)
 F.button(ui,X+372,Y+176,140,32,T("real.save"),function() R.seconds=R.seconds or tostring(DeltaSimDB.duration);R.manual() end,"red",nil,14)
end
-- A technique that does next to nothing still does something.
local function little(v) return not v and "–" or v>0 and v<.5 and "< 1" or whole(v) end
-- A bar for each number, all of them over the same length. Unknown between two ends: dark there, like the margin of every other bar.
local function bars(ui,F,X,Y,w,list,top)
 local wide=w-250
 for j,v in ipairs(list) do
  local y,from=Y+(j-1)*26,v[2] and v[4]
  F.text(ui,X+20,y,120,22,v[1],F.ink,13)
  F.nine(ui,"skin4","bar",X+140,y+4,wide,14,{4,4},1)
  if v[2] then F.fill(ui,X+141,y+5,(wide-2)*v[2]/top,12,from and (v[5] or "43607A") or v[3]) end
  if from then F.fill(ui,X+141,y+5,(wide-2)*from/top,12,v[3]) end
  F.text(ui,X+w-110,y,90,22,from and whole(from).."–"..whole(v[2]) or v[2] and whole(v[2]) or "?",F.ink,from and 13 or 15,"RIGHT")
 end
end
-- real: how many players, then the shares of the model where the half in the middle of them begins, is cut in two and ends.
local function zone(ui,F,X,Y,w,name,real,model,top,tip)
 local wide=w-250
 local function at(j) return (wide-2)*real[j]*model/top end
 F.text(ui,X+20,Y,120,22,F.fit(name,13,118),F.dim,13)
 F.nine(ui,"skin4","bar",X+140,Y+4,wide,14,{4,4},1)
 F.fill(ui,X+141+at(2),Y+5,at(4)-at(2),12,"5FA86B")
 F.fill(ui,X+140+at(3),Y+5,2,12,"FFFFFF")
 F.text(ui,X+w-110,Y,90,22,whole(real[2]*model).."–"..whole(real[4]*model),F.dim,13,"RIGHT")
 ui.hit(X+16,Y,w-36,24,nil,name.."\n"..tip)
end
-- What the simulation gave him, in one sentence: his group, his bags, the bonuses of the world by their names. A fight kept by an older version
-- does not say whether he had one of these: the second value says so. Nil when nothing is known. brief: at the foot of the page, two lines hold these names alone, or
-- only how many there are, the third value.
local function held(r,brief)
 if r.fights then
  if not r.had or not r.had[1] then return end
  for _,q in ipairs(r.had) do if q[1]=="" and q[2]>=.1*r.duration then return T("real.unsaid")..(brief and "" or " "..T("real.unsaidTip")),true end end
  return T("real.carriedAll")
 end
 if not r.carried then return end
 if not r.carried[3] then return T("real.unsaid")..((brief or r.raid) and "" or " "..T("real.unsaidTip")),true end -- in a raid, most of them do nothing
 local b=r.snapshot and r.snapshot.sheet
 local world,many
 if b then world,many=S.present.world(b.buffs) end
 if brief and world then return T("real.with",world),false,T("real.withMany",many) end
 return T("real.carried",r.carried[1],r.carried[2])..(world and " "..T("real.world",world) or "")
end
-- A sentence that has its two lines, or a shorter one.
local function room(F,text,w,short) return (F.lay(text,12,w,2)==text or not short) and text or short end
-- Which fight, how long, against what. When there is no room, the preparation goes first, then the end of the name, which the list tells too: how long he
-- fought always stands. All of it under the mouse.
local function where(ui,F,T,r,X,Y,w,time,scenario)
 local whole=T("real.where",r.label or "",time,scenario)
 local line=whole
 if F.width(line,12)>w then line=T("real.brief",r.label or "",time) end
 if F.width(line,12)>w then line=T("real.brief",F.fit(r.label,12,w-F.width(T("real.brief","",time),12)),time) end
 F.text(ui,X,Y,w,20,line,F.dim,12)
 if line~=whole then ui.hit(X,Y,w,20,nil,whole) end
end
local function report(ui,F,T,r,X,Y,w,h)
 F.well(ui,X,Y,w,h)
 local rate,known=R.rate(r)
 local ratio=r.model and r.model>0 and rate/r.model
 local paused=whole(rate)~=whole(r.dps) and rate>r.dps
 -- The sentence first, then the two numbers behind it.
 -- Before level 60 the estimate is on trial as much as the player.
 local place,real
 -- At level 60, only the bosses where raiders were read have some to stand among, simulated as theirs were: alone, seen from behind.
 local beta=S.beta.on()
 local snap=r.raid and r.snapshot
 local foe=snap and snap.target
 -- Without the time when he fought, nothing says where he stands among those who were timed so.
 if ratio and beta then if known then place,real=S.beta.place(ratio) end
 elseif ratio and not r.bare and foe and foe.level==63 and (foe.count or 1)==1 and not foe.front then place,real=S.beta.place(ratio,S.beta.raiders(snap.sheet) or false) end
 -- One short fight is luck for a good part: he has his place among them once a minute was counted.
 local sure=place and (known and r.busy or r.duration)>=60
 local function hundred(v) return math.floor(v*100+.5) end
 -- A tank stands among tanks: their whole name would not fit in the sentence.
 local holds=S.roles.now and S.roles.now.side=="hold"
 local folk=T("folk."..(holds and "hold" or beta and S.beta.who() or S.class.key))
 local text=sure and T((beta and "beta.ratio." or "raid.ratio.")..place,folk,hundred(ratio)) or ratio and beta and (paused and T("beta.acting",whole(rate),hundred(ratio)) or T("beta.ratio",hundred(ratio))) or ratio and r.bare and T("real.between",hundred(ratio),hundred(r.dps/r.bare)) or ratio and T(ratio>=1.05 and "real.above" or ratio>=.95 and "real.even" or "real.part",math.floor(ratio*100+.5)) or T("real.ask")
 local line,size=F.snug(text,16,w-40,13)
 F.text(ui,X+20,Y+10,w-40,28,line,ratio and F.gold or F.ink,size)
 where(ui,F,T,r,X+20,Y+38,w-126,(beta or r.common) and r.busy and r.busy<r.duration and T("real.acting",length(r.duration),length(r.busy)) or length(r.duration),r.scenario or T("real.sheet"))
 S.share.button(ui,X+w-94,Y+37,function() return S.share.fight(r) end)
 local top=max(rate,r.model or 0,place and real[4]*r.model or 0,1)
 -- His number is the one of the meter. When he fought for a part of the fight only, his bar goes on to what he did meanwhile, which is what compares.
 bars(ui,F,X,Y+66,w,{{T("real.you"),rate,"FFD94F",paused and r.dps or nil,"8A7430"},{T(S.beta.on() and "beta.model" or "real.model"),r.model,"8FC7FF",r.bare}},top)
 -- Where the half in the middle of the real players of his class stands, beside the same estimate.
 local lower=place and 26 or 0
 if place then
  local crowd=T("beta.folk",T("folk."..(holds and "hold" or S.class.key)))
  zone(ui,F,X,Y+118,w,crowd,real,r.model,top,T(beta and "beta.among" or holds and "raid.amongHold" or "raid.among",real[1],T("folk."..((beta or holds) and S.beta.who() or S.class.key))))
 end
 if r.bare then ui.hit(X+16,Y+62,w-36,54,nil,T("real.blind"))
 elseif held(r) or paused then
  local told={paused and T("real.actingTip",whole(r.dps),whole(rate)) or false,held(r) or false,held(r) and T("real.carriedTip") or false,r.advice and r.warn or false}
  local words={};for _,one in ipairs(told) do if one then words[#words+1]=one end end
  ui.hit(X+16,Y+62,w-36,54,nil,table.concat(words,"\n"))
 end
 local rows=techniques(r)
 local y=Y+130+lower
 F.text(ui,X+20,y,w-220,20,T("real.by"),F.gold,14)
 F.text(ui,X+w-190,y,80,20,T("real.you"),F.dim,12,"RIGHT");F.text(ui,X+w-100,y,80,20,T(S.beta.on() and "beta.model" or "real.model"),F.dim,12,"RIGHT")
 y=y+24
 local shown=math.floor((h-240-lower)/30)
 R.page=max(1,min(R.page or 1,max(1,#rows-shown+1)))
 for j=0,shown-1 do
  local v=rows[R.page+j]
  if not v then break end
  local at=y+j*30
  local limit=rows[1].top
  S.meterIcon(ui,X+20,at+2,24,r,v)
  local name,size=F.snug(called(v),13,158,10)
  F.text(ui,X+52,at,160,27,name,F.ink,size)
  if v.real then F.fill(ui,X+216,at+5,max(1,(w-420)*v.real/limit),8,"FFD94F") end
  if v.model then F.fill(ui,X+216,at+15,max(1,(w-420)*v.model/limit),8,"8FC7FF",.8) end
  F.text(ui,X+w-190,at,80,27,little(v.real),F.ink,14,"RIGHT")
  F.text(ui,X+w-100,at,80,27,little(v.model),F.dim,14,"RIGHT")
  ui.hit(X+16,at,w-36,28,nil,T("real.match"),nil,nil,v.id)
 end
 if #rows==0 then F.text(ui,X+20,y+10,w-40,40,T("real.noDetail"),F.dim,13,nil,2) end
 F.scroll(ui,X+w-9,y,shown*30-4,R.page,shown,#rows,function(step) R.page=(R.page or 1)+step end)
 local brief,unsaid,fewer
 if r.model then brief,unsaid,fewer=held(r,true) end -- before that, nothing was simulated with it
 F.text(ui,X+20,Y+h-78,w-240,40,F.lay(unsaid and brief or r.advice or r.warn or r.bare and T("real.blind") or place and not sure and T("beta.short") or brief and room(F,brief,w-244,fewer) or T(r.pet and next(r.pet) and (demon and "real.demon" or "real.pet") or r.source and (demon and "real.noDemon" or S.class.key=="HUNTER" and "real.noPet") or "real.check"),12,w-244,2),F.dim,12,nil,2)
 F.button(ui,X+w-206,Y+h-50,190,38,T(S.busy and "action.stop" or r.model and "real.again" or "real.compare"),function() if S.busy then S.stop() else R.compare() end end,S.busy and "dark" or "red",T(r.snapshot and "real.compareTip" or "real.compareNow"),14)
end
-- A fight that nothing simulates: the number of the game, then each technique, how often it was used and what one use dealt.
local function digits(v) return v<9.95 and S.comma(fmt("%.1f",v)) or whole(v) end
R.digits,R.length=digits,length
-- What each weapon of the right hand came to at this level: numbers side by side, and no verdict between them.
local function weapons(ui,F,T,list,X,Y,w)
 F.text(ui,X+20,Y,w-40,20,T("log.weapons"),F.gold,14)
 for j=1,min(3,#list) do
  local q,y=list[j],Y+24+(j-1)*30
  local i=DeltaSimCatalog.items[q.id]
  F.slot(ui,X+20,y,26,{id=q.id,icon=i and i.icon},i and ui.qcolor[i.q])
  F.text(ui,X+54,y,w-330,26,F.fit(S.names.of(q.id) or "",13,w-334),i and ui.qcolor[i.q] or F.ink,13)
  F.text(ui,X+w-270,y,110,26,T("log.fights",q.fights),F.dim,12,"RIGHT")
  F.text(ui,X+w-150,y,130,26,T("log.near",digits(q.dps),digits(max(.1,q.margin or 0))),F.ink,14,"RIGHT")
  ui.hit(X+16,y-1,w-32,28,nil,T("log.weaponTip"),q.id)
 end
end
local function columns(ui,F,T,r,X,y,w)
 F.text(ui,X+20,y,w-250,20,T(r.heals and "healed.by" or "real.byAll"),F.gold,14)
 for j,word in ipairs({r.heals and "HPS" or "DPS",T("real.times"),T(r.heals and "healed.each" or "real.each")}) do F.text(ui,X+w-222+(j-1)*68,y,66,20,word,F.dim,12,"RIGHT") end
 ui.hit(X+w-156,y-2,140,24,nil,T(r.heals and "healed.eachTip" or "real.eachTip"))
end
local function lines(ui,F,T,r,rows,X,y,w,shown)
 R.page=max(1,min(R.page or 1,max(1,#rows-shown+1)))
 for j=0,shown-1 do
  local v=rows[R.page+j]
  if not v then break end
  local at=y+j*30
  S.meterIcon(ui,X+20,at+2,24,r,v)
  local name,size=F.snug(called(v),13,158,10)
  F.text(ui,X+52,at,160,27,name,F.ink,size)
  F.fill(ui,X+216,at+9,max(1,(w-450)*v.real/rows[1].top),9,"FFD94F")
  F.text(ui,X+w-222,at,66,27,digits(v.real),F.ink,14,"RIGHT")
  F.text(ui,X+w-154,at,66,27,v.times and whole(v.times) or "–",F.dim,14,"RIGHT")
  F.text(ui,X+w-86,at,66,27,v.each and digits(v.each) or "–",F.ink,14,"RIGHT")
  ui.hit(X+16,at,w-36,28,nil,T(r.heals and "healed.eachTip" or "real.eachTip"),nil,nil,v.id)
 end
 if #rows==0 then F.text(ui,X+20,y+10,w-40,40,T("real.noDetail"),F.dim,13,nil,2) end
 F.scroll(ui,X+w-9,y,shown*30-4,R.page,shown,#rows,function(step) R.page=(R.page or 1)+step end)
end
local function counted(ui,F,T,r,X,Y,w,h)
 F.well(ui,X,Y,w,h)
 local number=digits(r.dps)
 local wide=math.ceil(F.width(number,32))+12
 F.text(ui,X+20,Y+12,wide,46,number,F.gold,32)
 F.text(ui,X+20+wide,Y+30,50,20,r.heals and "HPS" or "DPS",F.dim,13)
 local x=X+20+wide+56
 F.text(ui,x,Y+12,w-(x-X)-104,24,F.fit(r.label or "",15,w-(x-X)-108),F.ink,15)
 F.text(ui,x,Y+34,w-(x-X)-20,20,F.fit(r.fights and T("real.fights",r.fights,length(r.duration)) or length(r.duration),12,w-(x-X)-24),F.dim,12)
 if r.fights and r.fights>1 then F.text(ui,X+20,Y+60,w-40,20,(r.margin and T("log.nearly",digits(max(.1,r.margin))).." " or "")..T(r.heals and "healed.spread" or "real.spread",digits(r.least),digits(r.most)),F.dim,12)
 elseif r.left then F.text(ui,X+20,Y+60,w-40,20,T("healed.left",math.floor(100*r.left+.5)),F.dim,12) end
 S.share.button(ui,X+w-94,Y+12,function() return S.share.fight(r) end)
 local rows=techniques(r,true)
 local y=Y+88
 columns(ui,F,T,r,X,y,w)
 y=y+24
 local arms=r.weapons and #r.weapons>1 and r.weapons
 local block=arms and 32+30*min(3,#arms) or 0
 lines(ui,F,T,r,rows,X,y,w,math.floor((h-176-block)/30))
 if arms then weapons(ui,F,T,arms,X,Y+h-60-block,w) end
 local hint=not r.rival and S.beta.hint()
 F.text(ui,X+20,Y+h-54,w-40,40,F.lay(T(r.rival and "real.rival" or r.heals and "healed.only" or S.live.level<60 and "real.low" or "real.only")..(hint and " "..hint or ""),12,w-44,2),F.dim,12,nil,2)
end
-- What he healed at level 60. What his mana could keep up stands beside it once he asks, never as a share of it: that is worked out as if
-- somebody was always hurt, and a fight decides how much there is to heal. Real healers give a third or a half of it (docs/MOTEUR.md).
-- That he could heal more is only said once it is known: a short fight leaves a lot of mana to who never waited (rest).
local function mended(ui,F,T,r,X,Y,w,h)
 F.well(ui,X,Y,w,h)
 local real=r.crowd and r.model and not r.bare and r.snapshot and S.beta.raiders(r.snapshot.sheet,true) or nil
 local part=r.left and math.floor(100*r.left+.5)
 local line,size=F.snug(part and T(part>=30 and (r.rest and r.left-r.rest>=.15 and "healed.rested" or "healed.left") or part>=10 and "healed.paced" or "healed.spent",part) or T("healed.what"),16,w-40,13)
 F.text(ui,X+20,Y+10,w-40,28,line,F.gold,size)
 where(ui,F,T,r,X+20,Y+38,w-126,length(r.duration),r.scenario or T("healed.counted"))
 S.share.button(ui,X+w-94,Y+37,function() return S.share.fight(r) end)
 local top=max(r.dps,r.model or 0,1)
 bars(ui,F,X,Y+66,w,{{T("real.you"),r.dps,"FFD94F"},{T("healed.mana"),r.model,"8FC7FF",r.bare}},top)
 ui.hit(X+16,Y+62,w-36,54,nil,T("healed.manaTip")..(r.bare and "\n"..T("real.blind") or held(r) and "\n"..held(r) or ""))
 local folk=T("folk."..S.class.key)
 if real then zone(ui,F,X,Y+118,w,T("beta.folk",folk),real,r.model,top,T("healed.among",real[1],folk)) end
 local y=Y+130+(real and 26 or 0)
 columns(ui,F,T,r,X,y,w)
 lines(ui,F,T,r,techniques(r,true),X,y+24,w,math.floor((h-268-(real and 26 or 0))/30))
 -- Two numbers instead of one ask for their reason first.
 local why,blind=r.warn,r.bare and T("real.blind")
 if why and not why:find("%.$") then why=why.."." end
 F.text(ui,X+20,Y+h-106,w-40,50,F.lay((blind and blind.." " or "")..(why and why.." " or "")..(blind and why and "" or T("healed.only"))..(real and not why and " "..T("healed.excess",folk,math.floor(100*real[5]+.5),math.floor(100*real[6]+.5)) or ""),12,w-44,3),F.dim,12,nil,3)
 F.button(ui,X+w-206,Y+h-50,190,38,T(S.busy and "action.stop" or r.model and "real.again" or "real.compare"),function() if S.busy then S.stop() else R.compare() end end,S.busy and "dark" or "red",T(r.snapshot and "healed.compareTip" or "healed.compareNow"),14)
end
-- The measures as text. The client lets a player copy out of a box, and nothing leaves by itself.
local function copying(ui,F,T,X,Y,w,h)
 F.well(ui,X,Y,w,h)
 local book=S.logbook
 local since=book.session()
 local text,n=book.text(R.every)
 F.text(ui,X+20,Y+14,w-40,28,T("log.copyTitle"),F.gold,18)
 -- What he wants to send is most often what he just did.
 if since then
  F.button(ui,X+w-310,Y+12,176,30,T("log.session",since),function() R.every=nil end,not R.every and "red" or "dark",T("log.sessionTip"),13)
  F.button(ui,X+w-126,Y+12,110,30,T("log.every",book.count()),function() R.every=true end,R.every and "red" or "dark",T("log.everyTip"),13)
 end
 local y=Y+50
 for j=1,3 do F.text(ui,X+20,y,w-40,54,F.lay(T("log.copy"..j),13,w-44,3),j==1 and F.ink or F.dim,13,nil,3);y=y+58 end
 F.input(ui,X+20,y,w-40,32,"exportLog",text,function() end)
 F.text(ui,X+20,y+36,w-40,20,T("log.size",n or 0,math.ceil(#text/1000)),F.dim,12)
 F.text(ui,X+20,y+72,w-40,22,T("log.where"),F.ink,14)
 F.input(ui,X+20,y+96,w-40,32,"exportPlace",book.PLACE,function() end)
 F.button(ui,X+w-206,Y+h-46,190,32,T(R.confirm=="book" and "real.sure" or "log.clear"),function()
  if R.confirm~="book" then R.confirm="book";return end
  book.clear();R.confirm,R.copy,R.whole=nil
 end,"dark",T("log.clearTip"),13)
end
function R.draw(ui,X,Y,w,h)
 local F,T=S.native,S.text
 -- The sum of the level is there as long as the book has fights of it.
 local r=R.whole and level() or current()
 if S.logbook.count()==0 then R.copy=nil end
 recent(ui,F,T,X,Y,h)
 local x,wide=X+LEFT+8,w-LEFT-8
 if R.copy then copying(ui,F,T,x,Y,wide,h)
 elseif R.form or not r then form(ui,F,T,x,Y,wide,h)
 elseif plays(r) and r.heals and not r.fights and not r.rival then mended(ui,F,T,r,x,Y,wide,h)
 elseif plays(r) and not r.rival and (not r.fights or S.beta.on()) then report(ui,F,T,r,x,Y,wide,h)
 else counted(ui,F,T,r,x,Y,wide,h) end
 if R.error then F.text(ui,x+20,Y+h-42,wide-240,34,F.lay(R.error,12,wide-244,2),F.tone.down,12,nil,2);ui.hit(x+20,Y+h-42,wide-240,34,nil,R.error) end
end
