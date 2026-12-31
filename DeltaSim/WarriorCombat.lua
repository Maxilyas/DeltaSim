-- One fight of a Warrior who deals damage, from behind at level 60: Fury with two weapons, Fury with a two-hander, Arms. Below level
-- 60 he plays what he has learned with a list of his own, "solo" (p.level, docs/AVANT-60.md). Alone in front of a creature
-- (p.target.front) it parries, and it strikes him: that gives him rage, and what he parries himself brings his next swing forward.
-- E.Prepare and E.NewFight replace the Rogue's (Engine.lua, Abilities.lua) and are built like them: what a profile
-- decides is settled once, everything a fight reads often is a local. The list of priorities is WarriorRotation.lua,
-- unusual effects are in Extras.lua. File names in the comments are those of the reference, github.com/wowsims/forever.
local class=DeltaSimClasses.active
if not class or class.key~="WARRIOR" then return end
local E,D=DeltaSimEngine,class.combat
local min,max,floor,huge=math.min,math.max,math.floor,math.huge
local MOD,MUL=E.MOD,E.MUL
local snap=E.snap
-- Rage of each technique before the talents (spell_data_auto_gen.go).
local COST={[23894]=30,[21553]=30,[1680]=25,[11567]=15,[20569]=20,[20662]=15,[11585]=5,[11605]=15,[11574]=10,[7373]=10,
 [11597]=15,[11551]=10,[12328]=10,[12723]=30}
-- What a Gnome's Eureka! makes cheaper and stronger (its class mask, spells_auto_gen.go).
local BRIGHT={[23894]=true,[21553]=true,[1680]=true,[11567]=true,[20569]=true,[20662]=true,[11585]=true,[11605]=true,[7373]=true}
-- What the reference does by itself (the switches of its lists): Overpower, Rend and Hamstring, stances changed as
-- needed, Recklessness kept for harder fights. Sunder Armor (options.sunder) is put up until five are there; "keep"
-- renews it, "none" leaves it to others.
D.usual={overpower=true,rend=true,hamstring=true,dance=true,recklessness=false,thunder=true,demo=true}
-- For each technique the last rank that this level can learn and that the client does not call unknown (WarriorRanks.lua), nothing
-- when there is none. A technique keeps the number of its last rank everywhere, whatever the one that he plays. A talent teaches the first
-- rank of its own technique whatever the level: one player in three has his points up to five levels early (docs/AVANT-60.md).
local ladders,taught=DeltaSimWarriorRanks,{mortal="mortalStrike",thirst="bloodthirst",bash="shieldSlam"}
function D.known(p)
 local level,missing,taken,out=p.level or 60,p.unlearned or {},p.talents or {},{}
 for word,list in pairs(ladders) do for j=#list,1,-1 do
  if (list[j][2]<=level or j==1 and taught[word] and (taken[taught[word]] or 0)>0) and not missing[list[j][1]] then out[word]=list[j];break end
 end end
 return out
end
local LAST={heroic=11567,cleave=20569,execute=20662,rend=11574,hamstring=7373,overpower=11585,slam=11605,sunder=11597,shout=11551,whirlwind=1680,bloodrage=2687,fury=18499,
 reckless=1719,berserker=2458}
-- What strikes him, and what he makes of it (Foe.lua): the creature in front of a Warrior who fights alone, the boss of a tank.
function D.facing(p,own)
 local T=p.talents or {}
 local shield=(DeltaSimCatalog.items[(p.equipment or {})[17]] or {}).wt=="Shield"
 own.def,own.parry,own.block=4*(T.anticipation or 0),T.deflection or 0,shield and (T.shieldSpecialization or 0) or nil
 return own,T,shield
end
local function foe(p,own)
 local _,T,shield=D.facing(p,own)
 local x=DeltaSimFoe.sheet(p,own)
 -- Five points of rage: Shield Specialization when he blocks, Master of Defense when he dodges or parries behind a shield.
 x.blocks,x.avoids=shield and .2*(T.shieldSpecialization or 0) or 0,shield and .5*(T.masterOfDefense or 0) or 0
 return x
end
-- The run to the boss: 25 yards at 21 yards a second from 0.9 s before the pull. Melee range at 5 yards, the end of the
-- run half a yard later: nothing is thrown before (movement.go).
local ARRIVAL,STILL=.052381,.076191
-- A press is remembered during the last 0.4 s of a cooldown. A trigger acts 10 ms later (spell_queueing.go,
-- aura_helpers.go). Heroic Strike answers 0.25 s after the press (queueDelay).
local QUEUE,LATER,PRESS=.4,.01,.25

function E.Prepare(p)
 local T=p.talents or {}
 local function t(name) return T[name] or 0 end
 local tgt=p.target or {}
 local c={profile=p,encounter=tgt,talents=T,race=p.race}
 local style=p.options and p.options.style or D.style(T,p.mh.two)
 local level=p.level or 60
 local low=level<60
 local tank=style=="tank"
 c.level,c.style,c.front=level,tank and style or low and "solo" or style,tank or tgt.front
 local ranks=D.known(p)
 local function rank(word,k) return ranks[word] and ranks[word][k or 3] or 0 end
 -- Weapons and tables, one per hand.
 c.mh,c.oh=p.mh,p.oh
 c.dw=p.oh~=nil and (p.oh.speed or 0)>0 and not p.mh.two
 local function normal(w) return w.type=="Dagger" and 1.7 or w.two and 3.3 or 2.4 end
 c.mhNorm,c.ohNorm=normal(p.mh),c.dw and normal(p.oh)
 -- A creature of a lower level is easier to strike (target.go). At level 60 the addon counts every enemy as one of his level at least.
 local gap=min(3,(tgt.level or 63)-level)
 local diff=low and gap or max(0,gap)
 c.targetLevel=tgt.level or 63
 c.mhTable=E.attackTable(diff,p.mh.skill or 0)
 c.ohTable=c.dw and E.attackTable(diff,p.oh.skill or 0) or c.mhTable
 c.mhTable.hit,c.mhTable.expertise=(p.hit or 0)/100,(p.expertise or 0)/100
 if c.dw then
  -- Furious Precision only helps the off hand, its techniques included.
  c.ohTable.hit=((p.ohHit or p.hit or 0)+(({4,7,10})[t"furiousPrecision"] or 0))/100
  c.ohTable.expertise=(p.expertise or 0)/100
 end
 c.auraCritSupp=diff>=3 and E.mech.auraCritSuppression or 0
 c.sheetCrit,c.agiCrit,c.critPerAgi=p.crit or 0,p.agiCrit or 0,p.perAgility or .05
 c.cruelty=t"cruelty"
 -- A spell looks at the levels alone, whatever the skill of the weapon (target.go).
 c.spellMissBase,c.spellHit,c.spellCrit=E.mech.spellMissByLevelDiff[diff] or max(0,.04+.01*diff),(p.spellHit or 0)/100,(p.spellCrit or 0)/100
 c.ap,c.primaryMult=p.ap,p.primaryMult or 1
 -- Weaponmaster: critical strikes with axes and polearms, armor ignored with a mace or a staff in hand, a swing more
 -- with swords.
 local master=t"weaponmaster"
 local function crit(w) return w and (w.type=="Axe" or w.type=="Polearm") and master or 0 end
 c.mhCritBonus,c.ohCritBonus=crit(p.mh),c.dw and crit(p.oh) or 0
 local function blunt(w) return w and (w.type=="Mace" or w.type=="Staff") end
 c.armorIgnore=(blunt(p.mh) or c.dw and blunt(p.oh)) and .03*master or 0
 c.mhSword,c.ohSword=p.mh.type=="Sword" and master>0,c.dw and p.oh.type=="Sword" and master>0
 c.swordChance=.01*master
 c.bastion=1 -- the shield of a tank (WarriorTank.lua)
 c.twoHand=p.mh.two and 1+.02*t"twohandedWeaponSpecialization" or 1
 c.ohMult=1+.05*t"dualWieldSpecialization"
 c.impale=1+(1+.1*t"impale")
 -- The target. Its armor is weighed against the level of who strikes (spell_resistances.go).
 c.targetArmor=tgt.armor or 3731
 c.armorConstant=400+85*level
 c.enrage,c.enrageCrit=1+.02*t"enrage",1+.05*t"enrage"
 c.armorReduction=tgt.armorReduction or 0
 c.exposed=tgt.exposeArmor and true or false
 c.majorArmor=c.exposed and 2250 or 0
 c.minorArmor=(tgt.curseOfRecklessness or tgt.faerieFire) and 505 or 0
 c.sunder=tgt.sunder and not c.exposed
 c.armorPen=p.armorPen or 0
 c.flatPhysical=p.flatPhysicalDamage or 0
 c.thorn=tgt.giftOfArthas and 8 or 0
 c.slayer=(p.slayer or 1)*(tank and D.STANCE.dealt or 1)
 c.natureTaken=(tgt.curseOfElements and 1.1 or 1)*c.slayer
 c.magicTaken=c.natureTaken
 -- Speed and rage. A landed swing gives rage by the speed of its weapon, twice as much on a critical one (rage.go).
 c.baseHaste=p.hasteMult or 1
 c.maxRage=100*(p.race=="Gnome" and 1.05 or 1)
 c.mhRage=(c.mhNorm==3.3 and 4.5 or 3.46)*p.mh.speed
 c.ohRage=c.dw and 3.46/2*p.oh.speed*(1+.1*t"dualWieldSpecialization") or 0
 c.keep=rank"tactics"+5*t"improvedTacticalMastery"
 -- Costs, cooldowns and what the talents add.
 local gear=p.equipment or {}
 local costs={}
 c.price,c.costs=costs,{}
 -- Focused Rage helps every technique but the shout (talents_protection.go, its class mask).
 for id,n in pairs(COST) do costs[id]=n-(id==11551 and 0 or t"focusedRage") end
 costs[11567]=costs[11567]-t"improvedHeroicStrike"
 costs[20662]=costs[20662]-(({3,5})[t"improvedExecute"] or 0)
 costs[11597]=costs[11597]-t"improvedSunderArmor"
 costs[11551]=10*(1-.05*t"boomingVoice")
 costs[7373]=costs[7373]-(class.hamstring[gear[10]] or 0)-(class.hamstring[gear[2]] or 0)
 c.wwCD=10-t"improvedWhirlwind"
 c.closest=1+.15*t"improvedWhirlwind"
 c.slamCast,c.slamCD=1.5-.25*t"improvedSlam",15-2.5*t"improvedSlam"
 c.bloodrage=1+.25*t"improvedBloodrage"
 c.berserkRage=5*t"improvedBerserkerRage"
 c.chargeRage=ranks.charge and rank"charge"+3*t"improvedCharge" or 0
 c.rendMult=1+(({.12,.23,.35})[t"improvedRend"] or 0)
 c.overpowerCrit=25*t"improvedOverpower"
 c.deepWounds=.2*t"deepWounds"
 c.wrathChance=.12*t"unbridledWrath"
 c.flurry=1+.1*t"flurry"
 c.thrill=.1*t"bloodthrill"
 c.bloodCD=60
 local O=p.options or {}
 -- The player's own ways: each switch of the list, unless he leaves it as the reference has it.
 local habits={sunder=O.sunder~="none",sunderKeep=O.sunder=="keep"}
 for k,v in pairs(D.usual) do habits[k]=v;if O[k]~=nil then habits[k]=O[k] end end
 -- Whirlwind holds Fury in Berserker Stance, from the level that teaches it on.
 if low then habits.zerk,habits.recklessness,habits.rend=style~="arms" and ranks.berserker~=nil and ranks.whirlwind~=nil,false,habits.rend and not O.noRend end
 c.habits=habits
 -- The two ranks that a book teaches are for level 60.
 c.shout=not low and O.shoutRank7 and 139 or ranks.shout and floor(rank"shout"+rank("shout",4)*(min(level,rank("shout",5))-rank("shout",2))+1e-6) or 0
 c.heroic=not low and O.heroicRank9 and 157 or rank"heroic"
 c.cleave,c.execute,c.executeRage,c.hamstring=rank"cleave",rank"execute",rank("execute",4),rank"hamstring"
 c.rend,c.rendLasts,c.overpower,c.slam,c.mortal,c.thirst,c.sunderArmor=rank"rend",rank("rend",4),rank"overpower",rank"slam",rank"mortal",rank"thirst",rank"sunder"
 -- What comes back in two minutes or more, talents, powers of a people and worn pieces: who fights one creature after the other
 -- seldom has it. options.cooldowns says whether it is played, as for the Rogue (Abilities.lua).
 c.long=O.cooldowns
 if c.long==nil then c.long=not (low and c.front) end
 local buffs=p.buffs or {}
 c.wind=buffs.windfuryTotem
 c.gust=c.wind and DeltaSimProfiles.part(p,"windfuryTotem","gust",246) -- the attack power of the blow that it adds
 c.raidShout=buffs.battleShout or buffs.battleShout2 or false
 c.chili=p.consumes and p.consumes[12217]
 c.potion=p.potion
 c.ragePotion=p.potion and p.potion.rage
 c.plainPotion=p.potion and not p.potion.rage
 c.potionLasts=p.potion and (p.potion.duration or 0)
 c.known={[23894]=t"bloodthirst">0,[21553]=t"mortalStrike">0,[1310222]=t"spearingStrike">0,[12328]=t"deathWish">0,
  [12723]=t"sweepingStrikes">0,[1329555]=t"recklessSwings">0,[-1]=p.potion~=nil}
 if low then
  for word,id in pairs(LAST) do c.known[id]=ranks[word]~=nil end
  c.known[21553],c.known[23894]=c.known[21553] and ranks.mortal~=nil,c.known[23894] and ranks.thirst~=nil
  c.known[12328],c.known[11551]=c.known[12328] and c.long,ranks.shout~=nil and not c.raidShout
 end
 -- Bloodrage comes back once a minute: a fight of twenty seconds finds it ready one time in three.
 c.bloodShare=min(1,(p.duration or 180)/60)
 if tank then D.guard(c,p,foe,ranks) elseif tgt.front and tgt.strikes~=false then c.creature=foe(p,{}) end
 c.angry=t"angerManagement">0
 E.resolveItems(p,c,tank and DeltaSimFoe)
 if not c.long then for i=#c.onUse,1,-1 do if (c.onUse[i].def.cd or 0)>=120 then table.remove(c.onUse,i) end end end
 -- The bleed of a weapon has the weapon's name: Rend is one of his techniques.
 for _,pr in ipairs(c.procs) do if pr.label=="Rend" then pr.label=pr.source end end
 E.listeners(c)
 if tank then c.menace=c.menace*DeltaSimFoe.arm(c,c.creature) end
 for _,m in ipairs(c.mods) do D.setBonus(c,m) end
 E.prepareExtras(c,p)
 c.duration,c.durationVariation=p.duration or 180,p.durationVariation or 0
 -- When the target falls under a fifth of its health. At level 60 the last fifth of the fight, as the reference counts it. Below, an
 -- eighth: whoever has Execute empties the end of a creature faster, and the logs count 12 % of 7,400 seconds there.
 c.lowFrom=low and .88 or .8
 return c
end
-- What the sets of the class change in his techniques (tools/warrior_effects.py).
function D.setBonus(c,m)
 for _,spell in ipairs(m.spells) do
  if m.kind=="cooldown" and spell=="Bloodrage" then c.bloodCD=c.bloodCD+m.value
  elseif m.kind=="cost" and spell=="Whirlwind" then c.price[1680]=c.price[1680]+m.value
  elseif m.kind=="costPct" and spell=="BattleShout" then c.price[11551]=c.price[11551]*(1+m.value/100)
  elseif m.kind=="hit" then c.surer=m.value end
 end
end

function E.NewFight(c)
 local record=c.record
 local known,cost=c.known,c.costs
 local R -- the streams of the running fight (Engine.lua)
 local function roll(name) local s=R[name]*MUL%MOD;R[name]=s;return s/MOD end

 ------------------------------------------------------------------------------
 -- What the profile decides
 ------------------------------------------------------------------------------
 local mhT,ohT,dual=c.mhTable,c.ohTable,c.dw
 local mhLow,mhSpan,mhSpeed,mhNorm=c.mh.min,c.mh.max-c.mh.min,c.mh.speed,c.mhNorm
 local ohSpeed,ohMult=dual and c.oh.speed,c.ohMult
 local baseAP,maxRage,keep=c.ap,c.maxRage,c.keep
 local magicTaken,impale,front,solo=c.magicTaken,c.impale,c.front,c.style=="solo"
 local mhBleed=c.deepWounds*(c.mh.min+c.mh.max)/2
 -- Targets: the main one, and the others inside their window. A pause stops the character's own attacks.
 local crowd,targets,pauseAt,pauseEnd
 do
  local enc=c.encounter
  local from,to=enc.addStart or 0,enc.addEnd or huge
  crowd=enc.count and enc.count>=2 and min(8,floor(enc.count)) or 1
  targets=function(at)
   if crowd==1 or at<from or at>=to then return 1 end
   return crowd
  end
  pauseAt=enc.pauseAt or huge
  pauseEnd=enc.pauseAt and enc.pauseAt+(enc.pauseLen or 0) or huge
 end

 ------------------------------------------------------------------------------
 -- What a fight changes
 ------------------------------------------------------------------------------
 local t,duration,rage
 local lowAt -- when the target falls under 20 % of its health
 local mhNext,ohNext,mhLast -- the swings
 -- The rotation: when it looks next, the reaction of this instant, the technique queued for the end of a cooldown
 -- and the one that a stance was taken for.
 local lookAt,reaction,reactedAt,looking,queued,queueAt,queuedOn,holding
 local gcdUntil,castUntil
 local btAt,wwAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,bloodAt,zerkAt,swingsAt,cdsAt,potAt
 local form,battle,berserk,berserkFrom,auraAt -- the stance taken, and the bonus that follows it 10 ms later
 local opFrom,opUntil,rendUntil,shoutUntil,wishUntil,reckUntil,flurryUntil,flurryLeft,charges,chargesUntil,sweeps,sweepUntil
 local pressAt,pressReady,pressing,nextSwing -- Heroic Strike or Cleave: pressed, then waiting for the next swing
 local sunders
 -- What is read rarely waits in a table: Sunder Armor (when the last one landed, how many before it, when they fall),
 -- the bonuses of the moment, the armor that pieces remove, two internal cooldowns.
 local rare={}
 -- Clocks of the bleeds and of the rage that comes by itself.
 local rendNext,woundNext,woundLeft,woundBank,bloodNext,bloodLeft,angerNext
 local bloodFuryUntil,berserkingUntil,brightUntil,jujuUntil
 local buffAP,buffCrit,buffAgiCrit,buffHaste,phys
 local cloudAt
 -- Physical damage dealt: the two-hander's talent, Death Wish. The techniques' own also has a Gnome's Eureka!.
 local might,force
 local thorn -- added to every physical hit by what weakens the target: Gift of Arthas, Mutilator
 -- `watch`: an on-use effect counts hits. `extraHits`: something in Extras.lua hears every hit.
 local watch,extraHits
 -- Cached values. `stats` changes with every buff: each attack keeps its table for one value of it.
 local stats,armor,armorUntil=0
 local spellStats,spellMiss,spellCrit,spellTop
 -- Slow clocks: the earliest of everything but swings, looks and item effects. Found again when one moves.
 local slowAt,slowKind,slowMoved
 -- Triggers wait 10 ms, first come first served: when, and what (a number of lateEvent, or the function of a buff).
 local lateAt,lateKind,lateHead,lateTail={},{},1,0
 -- What follows the current event in the same instant: a Windfury strike (0) or one more swing (its proc).
 local thenKind,thenRoll,thenCount={},{},0
 -- Timed events of item effects (buff ends, damage over time, ramps) in a short list: { t, fn }.
 local events,spare,eventsMoved={},{},false
 local landed,look,X -- defined below
 local K=c.tank and {} -- what only a tank does (WarriorTank.lua), nothing for the others

 -- A handler keeps its event by moving its time. An event at `huge` leaves the list and is used again.
 local function schedule(at,fn,data)
  local ev=spare[#spare]
  if ev then spare[#spare]=nil else ev={} end
  ev.t,ev.fn,ev.data=snap(at),fn,data
  events[#events+1]=ev;eventsMoved=true
  return ev
 end
 -- The times written most often are snapped in place (Engine.lua, snap): a call costs more than the sum.
 local function later(kind) lateTail=lateTail+1;lateAt[lateTail],lateKind[lateTail]=floor((t+LATER)*1e6+.5)/1e6,kind end
 local function follow(kind,u) thenCount=thenCount+1;thenKind[thenCount],thenRoll[thenCount]=kind,u end
 -- The reaction of a player, drawn once for each instant. The look that an event set reads the reaction that set it and
 -- draws none: what the event brought is seen then (gcd.go, drawReactionTime, since 21 December 2026).
 local function react()
  if reactedAt==t then return end
  reactedAt=t
  if t==rare.eventLook then reaction=rare.eventReaction;return end
  local s=R.reaction*MUL%MOD;R.reaction=s
  reaction=.15+.2*s/MOD
 end
 -- What happens wakes the rotation (gcd.go, ReactToEvent): it looks now if it was about to, otherwise after the
 -- player's reaction.
 local function stir(after)
  if not looking and lookAt<=t then look() end
  if after then
   react()
   local at=floor((t+reaction)*1e6+.5)/1e6
   if at<lookAt then lookAt=at end
   if at==lookAt then rare.eventLook,rare.eventReaction=at,reaction end
  elseif t<lookAt then lookAt=t end
 end
 local stirred -- the last instant that brought rage: the rotation was woken with it
 -- made: a tank's rage that is threat too, 1 for its points alone, 2 when his stance adds to them (WarriorTank.lua).
 local function gain(n,made)
  if made and K then K.fed(n,made==2) end
  rage=rage+n
  if rage>maxRage then rage=maxRage end
  stirred=t;stir(true)
 end

 ------------------------------------------------------------------------------
 -- Speed, power and tables
 ------------------------------------------------------------------------------
 local flurry=c.flurry
 local function haste()
  local h=c.baseHaste*buffHaste
  if flurryLeft>0 then h=h*flurry end
  if berserkingUntil>t then h=h*1.1 end
  return h
 end
 -- A haste change scales what is left of each swing by old / new speed (attack.go UpdateSwingTimers).
 local function rescale(old,new)
  if new==old then return end
  local f=old/new
  if mhNext>t then mhNext=snap(t+(mhNext-t)*f) end
  if dual and ohNext>t then ohNext=snap(t+(ohNext-t)*f) end
 end
 local function power()
  local ap=baseAP+buffAP
  if bloodFuryUntil>t then return ap*1.1 end
  return ap
 end
 -- Damage of a weapon for one of its two attack power factors.
 local function weapon(low,span,speed,name)
  local s=R[name]*MUL%MOD;R[name]=s
  local damage=low+s/MOD*span+power()/14*speed
  if jujuUntil>t then return damage/1.03 end
  return damage
 end
 -- Crit chance of a melee hit with `bonus` extra crit points, on the hand's table (spell_result.go). Crit from
 -- Agility is never suppressed; all other crit counts as aura crit, suppressed up to 1.8 points.
 local function meleeCrit(tbl,bonus)
  local pct=c.sheetCrit+buffCrit+bonus
  local aura=max(0,min(c.auraCritSupp,(pct-c.agiCrit-buffAgiCrit)/100))
  return pct/100-(tbl.critSupp+aura)
 end
 -- Yellow special: miss > dodge, then a separate crit chance of what lands (spell_outcome.go). One draw serves
 -- both: once landed, it is uniform above the misses and dodges, and its top share is the crit chance.
 -- aside: a blow on another target than the first, where the mark of Blackhand's Breadth is not.
 -- Faced, the target also parries, which counts with the dodges and gives a second value, and blocks: a blow of the weapon that
 -- it blocks lands whole and is no critical strike. through: a technique that states its damage can still be one.
 local function special(tbl,bonus,canCrit,noDefense,surer,aside,through)
  local seen,miss,land,top,stop
  return function(u)
   if seen~=stats then
    seen=stats
    miss=max(0,tbl.miss-tbl.hit-(rare.hit+(surer or 0))/100)
    land=noDefense and miss or miss+max(0,tbl.dodge-tbl.expertise-rare.expertise/100)
    stop=land
    if front and not noDefense then land=land+max(0,tbl.parry-tbl.expertise-rare.expertise/100) end
    local crit=meleeCrit(tbl,bonus-(aside and t<rare.markUntil and rare.mark or 0))
    top=canCrit==false and 2 or 1-(front and (1-land-((noDefense or through) and 0 or tbl.block))*min(1,crit) or (1-land)*crit)
   end
   if u<miss then return "miss" elseif u<land then return "dodge",u>=stop end
   return u>=top and "crits" or "hits"
  end
 end
 -- Damage multiplier of the target's armor (spell_resistances.go). In each category only the strongest debuff
 -- counts (debuffs_auto_gen.go); item debuffs of no category add.
 local function setArmor()
  local major=max(c.majorArmor,c.sunderArmor*sunders)
  local a=max(0,c.targetArmor-c.armorReduction-max(c.minorArmor,rare.minor)-max(major,rare.major)-rare.item)
  rare.bare=a -- before his own penetration
  a=max(0,a*(1-c.armorIgnore)-c.armorPen-rare.pen)
  armor,armorUntil=max(E.mech.minArmorMult,1-a/(a+c.armorConstant)),huge
 end
 -- A harmful spell: a miss chance, then a separate crit chance of what lands. One draw, as above.
 local function spellTable()
  spellStats=stats
  spellMiss=max(0,c.spellMissBase-c.spellHit-(rare.hit+rare.spellHit)/100)
  spellCrit=c.spellCrit+rare.spellCrit/100
  spellTop=1-(1-spellMiss)*spellCrit
 end
 -- physical: a spell of the melee school, which rolls the same way and meets the armor instead.
 local function spell(r,base,u,always,noCrit,physical)
  if spellStats~=stats then spellTable() end
  if not always and u<spellMiss then r.miss=r.miss+1;return false end
  if physical then
   if armorUntil<0 then setArmor() end
   base=base*armor*might
  else base=base*magicTaken end
  if not noCrit and u>=(always and 1-spellCrit or spellTop) then
   r.crits=r.crits+1;r.dmg=r.dmg+base*1.5
  else r.hits=r.hits+1;r.dmg=r.dmg+base end
  return true
 end
 -- Costs and damage of the moment, once Death Wish, Eureka! or Enrage begins or ends.
 local function strength()
  might=c.twoHand*c.slayer*c.bastion*(wishUntil>t and 1.2 or 1)*(rare.enraged or 1)
  local bright=brightUntil>t
  force=might*(bright and 1.1 or 1)
  if c.race=="Gnome" then for id,n in pairs(c.price) do cost[id]=n*(bright and BRIGHT[id] and .9 or 1) end end
 end
 local function sundered(n,stays)
  rare.sundersBefore,sunders,rare.sunderAt=sunders,min(5,n),t
  rare.sunderUntil=stays and huge or snap(t+30)
  armorUntil,slowMoved,rare.begun=-1,true,true
 end

 ------------------------------------------------------------------------------
 -- Stat buffs of item effects
 ------------------------------------------------------------------------------
 -- Adds (k = 1) or removes (k = -1) a buff's stats: Strength gives two attack power, Agility crit that the boss
 -- never suppresses.
 local function apply(st,k)
  local old,primary=haste(),c.primaryMult
  if st.sp then rare.sp=rare.sp+k*st.sp end
  if st.oilPower then rare.sp=rare.sp+k*st.oilPower end
  if st.spellHit then rare.spellHit=rare.spellHit+k*st.spellHit end
  if st.phys then phys=phys+st.phys*k end
  buffAP=buffAP+k*((st.ap or 0)+2*(st.str or 0)*primary)
  local crit=(st.agi or 0)*primary*c.critPerAgi
  buffCrit=buffCrit+k*((st.crit or 0)+crit)
  buffAgiCrit=buffAgiCrit+k*crit
  rare.spellCrit=rare.spellCrit+k*(st.crit or 0)
  rare.hit=rare.hit+k*(st.hit or 0)
  rare.expertise=rare.expertise+k*(st.expertise or 0)
  rare.pen=rare.pen+k*(st.armorPen or 0)
  stats=stats+1;armorUntil=-1
  if K then K.foe.apply(st,k) end
  if st.haste then
   buffHaste=buffHaste*(1+st.haste/100)^k
   rescale(old,haste())
  end
 end
 -- Puts up (or refreshes) a timed stat buff; stacking buffs add a stack up to their maximum.
 local buffs={}
 local buff
 do
 local function fade(ev)
  local b=ev.data
  apply(b.stats,-b.stacks)
  b.stacks=0;b.ev=nil;ev.t=huge
 end
 buff=function(key,st,dur,most)
  local b=buffs[key]
  if not b then b={stacks=0};buffs[key]=b end
  if b.stacks==0 or most and most>1 and b.stacks<most then
   apply(st,1);b.stacks=b.stacks+1
  end
  if b.ev then b.ev.t=snap(t+dur);eventsMoved=true
  else b.stats=st;b.ev=schedule(t+dur,fade,b) end
 end
 end

 ------------------------------------------------------------------------------
 -- What a hit brings: bleeding, Flurry, rage, triggers
 ------------------------------------------------------------------------------
 local woundLog,rendLog=record("Deep Wounds"),record("Rend")
 local wounds={} -- the bleeds of the other targets
 local wound,hits
 local ticks=c.hears.ticks -- who hears the ticks of Rend and of a weapon's wound. Deep Wounds has no proc mask
 do
 local function woundTick(ev)
  local w=ev.data
  local dmg=w.bank/w.left
  w.bank,w.left=w.bank-dmg,w.left-1
  woundLog.ticks=woundLog.ticks+1;woundLog.dmg=woundLog.dmg+dmg
  if w.left>0 then ev.t=snap(t+3) else w.ev=nil end
 end
 -- Deep Wounds: a share of the weapon's own damage over 12 s. A new critical strike adds what was left and spreads
 -- the sum over four ticks, without moving the next one (talents_arms.go).
 wound=function(bleed,foe)
  woundLog.casts=woundLog.casts+1
  if foe then
   local w=wounds[foe]
   if not w then w={left=0,bank=0};wounds[foe]=w end
   if w.left>0 then w.bank=w.bank+bleed else w.bank=bleed;w.ev=schedule(t+3,woundTick,w) end
   w.left=4
   return
  end
  if woundLeft>0 then woundBank=woundBank+bleed
  else woundBank=bleed;woundNext=snap(t+3);slowMoved=true end
  woundLeft=4
 end
 end
 -- Flurry: three swings at full speed after a critical strike. A swing that does not crit uses one, missed or not.
 local function raging(crit,uses)
  if crit then
   flurryUntil=snap(t+15)
   if flurryLeft==0 then
    slowMoved,rare.begun=true,true -- refreshed later, it is looked at again when this date passes
    if mhNext>t then mhNext=snap(t+(mhNext-t)/flurry) end
    if dual and ohNext>t then ohNext=snap(t+(ohNext-t)/flurry) end
   end
   flurryLeft=3
  elseif uses and flurryLeft>0 then
   flurryLeft=flurryLeft-1
   if flurryLeft==0 then
    if mhNext>t then mhNext=snap(t+(mhNext-t)*flurry) end
    if dual and ohNext>t then ohNext=snap(t+(ohNext-t)*flurry) end
   end
  end
 end
 -- A dodge opens Overpower for five seconds; the rotation sees it a reaction later (overpower.go).
 local function opening()
  if opUntil<=t then opFrom=t end
  opUntil=snap(t+5)
 end
 -- What the target does of a blow that never lands: a dodge opens Overpower, a parry brings its own next strike forward.
 local avoided=opening
 do
 local x=c.creature
 if x then
  local enrage,strong -- the end of Enrage, whether a critical strike started it
  local foe
  local function five() gain(5,1) end
  local function spared() if x.avoids>0 and roll("foe avoided")<x.avoids then five() end end
  avoided=function(parried) if parried then foe.parried() else opening() end end
  local function calm(ev) enrage,ev.t,rare.enraged=nil,huge,nil;strength() end
  -- Three landed blows in ten start it, a critical one always. One that a critical strike gave is not replaced by a weaker one
  -- while it has three seconds left (talents_fury.go).
  local function enraging(critical)
   if strong and enrage and not critical and enrage.t-t>=3 then return end
   strong,rare.enraged=critical,critical and c.enrageCrit or c.enrage
   if enrage then enrage.t=snap(t+12);eventsMoved=true else enrage=schedule(t+12,calm) end
   strength()
  end
  local function met(what,raw,whole)
   if what=="dodge" then
    if K then K.opens() end
    spared();return
   elseif what=="parry" then
    if K then K.opens() end
    -- His next swing comes sooner. The logs show it: a parry inside a swing of two hands leaves three quarters of it.
    if mhNext>t then mhNext=snap(t+DeltaSimFoe.sooner(mhNext-t,mhSpeed/haste())) end
    spared();return
   end
   local shielded
   if what=="block" then
    if K then K.blocks();hits(false,c.hears.blocked) end
    shielded=x.blocks>0 and roll("foe blocked")<x.blocks
   end
   if K then K.answers();hits(false,c.hears.struck) end
   if whole then if shielded then five() end return end
   if c.enrage>1 and (what=="crit" or roll("enrage")<.3) then enraging(what=="crit") end
   -- What makes him take more damage gives him more rage: Berserker Stance, Death Wish.
   gain(raw*x.rage*x.taken*(berserk and 1.1 or 1)*(wishUntil>t and 1.05 or 1))
   -- After the rage of the blow: a bar that it has filled takes nothing more, and what does not fit is no threat.
   if shielded then five() end
  end
  foe=DeltaSimFoe.fight(x,{roll=roll,schedule=schedule,targets=targets,crowd=crowd,met=met,
   now=function() return t end,busy=function() return castUntil>t or rare.thrown>t end,moved=function() eventsMoved=true end})
  if K then K.foe=foe end
  c.meet=function()
   rare.enraged,enrage,strong=nil,nil,nil
   foe.start()
  end
 end
 end
 -- Every item effect that listens to this hit (Engine.lua sorts them by kind of hit). `from` is the proc whose
 -- swing this is, which never hears its own swing (extra_attack.go). `white`: a swing of the main hand, from which a
 -- wound can open another one. `foe`: everything but what the weapon carries.
 hits=function(main,list,from,white,foe)
  for i=1,#list do
   local l=list[i]
   local pr=l.pr
   if pr~=from and not (foe and pr.hand) then
    -- Read the roll before the internal cooldown: hit k has the same luck in both profiles.
    local name=l.stream
    local s=R[name]*MUL%MOD;R[name]=s
    local u,chance=s/MOD,l.chance
    if u<chance and t>=pr.ready then
     if pr.icd>0 then pr.ready=snap(t+pr.icd) end
     pr.fire(u/chance,main,white)
    end
   end
  end
 end
 local hears=c.hears
 do
  local wrathChance,thrill,wind,chili=c.wrathChance,c.thrill,c.wind,c.chili
  local ohBleed=dual and c.deepWounds*(c.oh.min+c.oh.max)/2
  local swordChance,mhSword,ohSword=c.swordChance,c.mhSword,c.ohSword
  local swords,holyGloves=mhSword or ohSword,c.holyGloves
  local r=chili and record("Dragonbreath Chili")
  local function breath(u)
   rare.chiliReady=t+10
   r.casts=r.casts+1
   -- A cone: every other target rolls its own hit and crit, on a second stream.
   for j=1,targets(t) do
    if j>1 then u=roll("chili adds") end
    spell(r,65,u)
   end
  end
 -- kind: 1 a swing, 2 Heroic Strike or Cleave (4 on a second target, 7 when the first one was missed), 3 another
 -- technique, 5 Windfury, 6 the strike of Sweeping Strikes, which never starts Flurry, 8 Whirlwind, 9 a technique that strikes
 -- with the shield: neither the totem nor what the weapon carries hears it (attack.go, StrikesWithShield).
 -- quiet, for a technique without damage of its own, whose list says who hears it (Engine.lua, listeners): "dot" when it
 -- leaves a bleed, "bare" otherwise, "all" for the attack that Execute makes first.
 landed=function(main,kind,crit,list,from,foe,quiet)
  if watch and not quiet then X.landed(kind~=1) end
  if crit then
   if mhBleed>0 then wound(main and mhBleed or ohBleed,foe) end
   if flurry>1 and kind~=6 then raging(true) end
  elseif kind<=2 and flurry>1 then raging(false,true) end
  if kind~=3 and kind~=6 and kind<8 then
   -- Unbridled Wrath, Reckless Swings and Bloodthrill hear swings, Heroic Strike and Cleave.
   if wrathChance>0 then
    local name=main and "wrath mh" or "wrath oh"
    local s=R[name]*MUL%MOD;R[name]=s
    if s/MOD<wrathChance then later(1) end
   end
   if charges>0 and kind~=4 then later(2) end
   if main and rendUntil>t and thrill>0 and kind~=5 and not foe then
    local s=R.bloodthrill*MUL%MOD;R.bloodthrill=s
    if s/MOD<thrill then later(3) end
   end
  end
  -- Weaponmaster's swords (talents_arms.go): Cleave rolls once, a Whirlwind grants one swing at most, the strikes of
  -- Sweeping Strikes none.
  if swords and kind~=4 and kind~=6 and (main and mhSword or not main and ohSword) then
   if roll(main and "sword mh" or "sword oh")<swordChance and from~="sword" and (kind~=8 or rare.grantAt~=t) then
    follow("sword",0)
    if kind==8 then rare.grantAt=t end
   end
  end
  if list[1] and quiet~="all" then hits(main,list,from,main and kind==1,kind==9) end
  if holyGloves and not quiet then X.gloves() end
  -- Touch of the Grave also hears a technique that lands without damage of its own but leaves some (aura_helpers.go,
  -- RequireDamageComponent).
  if extraHits and (not quiet or quiet=="dot") then X.hits(main,kind~=1,quiet) end
  if chili and not quiet then
   local s=R.chili*MUL%MOD;R.chili=s
   if s/MOD<.05 and t>=rare.chiliReady then breath(s/MOD/.05) end
  end
  if wind and main and kind~=5 and kind<9 then
   local s=R.wind*MUL%MOD;R.wind=s
   if s/MOD<.20 and t>=rare.windReady then rare.windReady=snap(t+.1);follow("wind",s/MOD/.20) end
  end
 end
 end

 ------------------------------------------------------------------------------
 -- Swings
 ------------------------------------------------------------------------------
 local sweepLog,made=known[12723] and record("Sweeping Strikes"),E.Made(c.targetLevel)
 local sweepStrike
 -- Sweeping Strikes: the hit again on the next target, always, with the attacker's bonuses once more except the
 -- one of the weapon (talents_arms.go).
 local function sweep(dmg)
  if sweeps>0 and sweepUntil>t and targets(t)>1 then
   sweeps=sweeps-1
   sweepLog.hits=sweepLog.hits+1;sweepLog.dmg=sweepLog.dmg+dmg*might/c.twoHand*made
   if hears.mhSpecial[1] then hits(true,hears.mhSpecial,nil,false,true) end
   if extraHits then X.hits(true,true) end
  end
 end
 -- One kind of white attack: a hand's swing, or the extra main-hand attack an effect grants. It returns the function
 -- that plays one, given its roll. Miss > dodge > glance > hit > crit (from behind: no parry, no block).
 -- Off-hand damage is halved, then Dual Wield Specialization applies (attack.go).
 local function attack(label,main,src,from)
  local r=record(label)
  local tbl=main and mhT or ohT
  local w=main and c.mh or c.oh
  local low,span,speed=w.min,w.max-w.min,w.speed
  local bonus=main and c.mhCritBonus or c.ohCritBonus
  local glanceLow,glanceSpan=tbl.glanceMin,tbl.glanceMax-tbl.glanceMin
  local damageRoll,glanceRoll=src.." damage",src.." glance"
  local list=main and hears.mhWhite or hears.ohWhite
  local missed=main and hears.mhMiss or hears.ohMiss
  local given=main and c.mhRage or c.ohRage
  local seen,miss,dodge,glance,top
  local stop=huge -- where the parries of a target that he faces begin, among the dodges
  return function(u)
   r.casts=r.casts+1
   if main and rare.form then rare.form() end
   if seen~=stats then
    seen=stats
    miss=max(0,tbl.miss+(dual and E.mech.dualWieldMissPenalty or 0)-tbl.hit-rare.hit/100)
    dodge=miss+max(0,tbl.dodge-tbl.expertise-rare.expertise/100)
    if front then stop=dodge;dodge=dodge+max(0,tbl.parry-tbl.expertise-rare.expertise/100) end
    glance=dodge+tbl.glance
    -- Crits take the top of the roll: a change of hit chance never turns one into another outcome.
    top=1-meleeCrit(tbl,bonus)
    if front then top=max(top,glance+tbl.block) end -- what it blocks lands whole and is not critical
   end
   if u<dodge then
    if u<miss then
     r.miss=r.miss+1
     if missed[1] then hits(main,missed,from) end
    else r.dodge=r.dodge+1;avoided(u>=stop) end
    if flurryLeft>0 then raging(false,true) end
    return
   end
   local s=R[damageRoll]*MUL%MOD;R[damageRoll]=s
   local ap=baseAP+buffAP
   if bloodFuryUntil>t then ap=ap*1.1 end
   local dmg=low+s/MOD*span+ap/14*speed
   if jujuUntil>t then dmg=dmg/1.03 end
   if not main then dmg=dmg*.5 end
   if armorUntil<0 then setArmor() end
   -- A flat damage-taken bonus (Gift of Arthas) lands after the attacker's modifiers, before armor.
   dmg=((dmg+phys)*(main and might or might*ohMult)+thorn)*armor
   local crit=u>=top
   if u<glance then
    r.glance=r.glance+1
    s=R[glanceRoll]*MUL%MOD;R[glanceRoll]=s
    dmg=dmg*(glanceLow+s/MOD*glanceSpan);crit=false
   elseif crit then r.crits=r.crits+1;dmg=dmg*2
   else r.hits=r.hits+1 end
   r.dmg=r.dmg+dmg
   local paid=sweeps==0 -- the swing whose rage pays for Sweeping Strikes is not one that it strikes again
   gain(crit and 2*given or given)
   if sweeps>0 and not paid then sweep(dmg) end
   landed(main,1,crit,list,from)
  end
 end
 local windfury
 do
  local r=c.wind and record("Windfury Totem")
  local outcome,given=special(mhT,c.mhCritBonus),c.mhRage
  windfury=function(u)
   r.casts=r.casts+1
   local result,parried=outcome(u)
   r[result]=r[result]+1
   if result=="miss" then return elseif result=="dodge" then avoided(parried);return end
   local base=weapon(mhLow,mhSpan,mhSpeed,"wind damage")
   if armorUntil<0 then setArmor() end
   local dmg=((base+c.gust/14*mhSpeed+phys)*might+thorn)*armor
   local crit=result=="crits"
   if crit then dmg=dmg*2 end
   r.dmg=r.dmg+dmg
   -- It counts as a swing for the rage and for what listens to swings.
   gain(crit and 2*given or given)
   if sweeps>0 then sweep(dmg) end
   landed(true,5,crit,hears.mhCounted)
  end
 end

 ------------------------------------------------------------------------------
 -- Item effects: pr.fire(u, main) plays one trigger (as in Abilities.lua)
 ------------------------------------------------------------------------------
 local clearItems
 do
 local debuffs,dots,wounded={},{},{}
 clearItems=function()
  thorn=c.thorn
  for _,d in ipairs(wounded) do d.stacks=0;d.ev=nil end
  for _,d in pairs(dots) do d.ev=nil end
  for _,d in pairs(debuffs) do d.stacks=0;d.ev=nil end
  for _,pr in ipairs(c.procs) do pr.ready=0 end
 end
 local function countDebuffs()
  local total,minor,major=0,0,0
  for _,d in pairs(debuffs) do
   if d.stacks>0 then
    local amount=d.def.amount*d.stacks
    if d.def.category=="minor" then minor=max(minor,amount)
    elseif d.def.category=="major" then major=max(major,amount)
    else total=total+amount end
   end
  end
  rare.item,rare.minor,rare.major=total,minor,major
  armorUntil=-1
 end
 local function debuffEnds(ev)
  local d=ev.data
  if t+1e-9<d.untilT then ev.t=d.untilT;return end
  d.stacks=0;d.ev=nil
  countDebuffs();ev.t=huge
 end
 -- Armor taken from the target for a while, by an effect of its own or with the blow that lands.
 local function wearing(key,def)
  local d=debuffs[key] or {stacks=0}
  debuffs[key]=d;d.def=def
  return function()
   d.stacks=min(def.stacks or 1,d.stacks+1)
   d.untilT=snap(t+def.dur)
   countDebuffs()
   if d.ev then d.ev.t=d.untilT;eventsMoved=true else d.ev=schedule(d.untilT,debuffEnds,d) end
  end
 end
 -- Item damage: a magic spell rolls spell hit and spell crit, a physical one the melee table and armor. A wound opened
 -- by a weapon is a strike of the main hand (shared_utils.go, weaponProcStrikeMask): Cruelty and the talent for axes
 -- help it, and after a white swing of that hand it rolls the effects of the hand once more. Neither reaches the rest.
 -- A blow of another school (Warblade of Caer Darrow) takes what the target adds to that school and the talent for
 -- two-handed weapons, and those that always hit can only crit.
 local function damageEffect(pr,def,r)
  local direct=def.min and def.max and def.max>0
  local low,span=def.min or 0,(def.max or 0)-(def.min or 0)
  local family=def.family and def.family==c.family and def.multiplier
  local fatal=E.wounds.fatal[def.spell]
  local physical=def.school=="Physical"
  local damageRoll,tickRoll=pr.id.." damage",pr.id.." tick"
  local always,canCrit,torture,power=def.alwaysHits,def.canCrit,def.torture,def.power
  local shot=E.wounds.thrown[def.spell]
  local strike=pr.hand and physical and not shot
  local bonus=strike and c.mhCritBonus or -c.cruelty-c.stoneCrit
  local outcome=not def.magic and special(mhT,bonus,not def.plain and canCrit,always or shot,always and 100,nil,true)
  local wears=def.wears and wearing(pr.key,def.wears)
  local other=magicTaken*c.twoHand
  local dot=def.dot
  local d=dot and (dots[pr.key] or {untilT=0})
  if d then dots[pr.key]=d end
  -- plain: no defense type in the game's files. It lands without a roll and crits at the class's base chance alone, zero here.
  local steady,share=E.wounds.steady[def.spell] or def.plain,E.wounds.meets[def.spell]
  -- The other enemies that it reaches have rolls of their own, and a damage over time that ends by itself.
  local reach=E.reach[def.spell]
  local others,burning=reach and pr.id.." others",reach and dot and {{},{},{},{},{},{},{}}
  for i,one in ipairs(burning or {}) do dots[others..i]=one end
  -- One of them: the outcome, then the damage if it has any.
  local function another(kept,amount)
   local u,result=roll(others),"hits"
   local dmg=amount or direct and (low+span*roll(others.." damage"))*(family or 1)*kept
   if outcome then
    result=outcome(u)
    if dmg then
     if physical then if armorUntil<0 then setArmor() end;dmg=(dmg*might+thorn)*armor else dmg=dmg*other end
     if result=="crits" then dmg=dmg*2 end
    end
   else
    if spellStats~=stats then spellTable() end
    if not always and u<spellMiss then result="miss"
    elseif dmg and canCrit and u>=(always and 1-spellCrit or spellTop) then result="crits";dmg=dmg*1.5 end
    if dmg then dmg=dmg*magicTaken end
   end
   if result=="miss" or result=="dodge" then r[result]=r[result]+1;return false end
   if dmg then r[result]=r[result]+1;r.dmg=r.dmg+dmg end
   return true
  end
  local function burns(ev)
   if targets(t)>1 then
    if spellStats~=stats then spellTable() end
    r.ticks=r.ticks+1
    r.dmg=r.dmg+dot.tick*magicTaken*(not steady and roll(others.." tick")<spellCrit and 1.5 or 1)
   end
   ev.t=snap(t+dot.period)
   if ev.t>ev.one.untilT+1e-9 then ev.t=huge;ev.one.ev=nil end
  end
  local function tick(ev)
   local dmg=dot.tick*(def.magic and magicTaken or physical and might or 1)
   if not steady then
    if def.magic then
     if spellStats~=stats then spellTable() end
     if roll(tickRoll)<spellCrit then dmg=dmg*1.5 end
    elseif roll(tickRoll)<meleeCrit(mhT,bonus) then dmg=dmg*2 end
   end
   if share then
    if armorUntil<0 then setArmor() end
    dmg=dmg/(1+share*(1-armor)/armor)
   end
   r.ticks=r.ticks+1
   r.dmg=r.dmg+dmg
   if strike and ticks[1] then hits(true,ticks) end
   ev.t=snap(t+dot.period)
   if ev.t>d.untilT+1e-9 then ev.t=huge;d.ev=nil end
  end
  return function(u,_,white)
   local result,parried="hits"
   local n=reach and E.reached(reach,targets(t)) or 1
   local part=n>1 and reach.split and (low+span*roll(damageRoll))/n
   if n>1 then
    local kept=1
    for i=2,n do
     kept=kept*(reach.keep or 1)
     if another(kept,part) and burning then
      local one=burning[i-1]
      one.untilT=snap(t+dot.dur)
      if one.ev then one.ev.t=snap(t+dot.period);eventsMoved=true else one.ev=schedule(t+dot.period,burns);one.ev.one=one end
     end
    end
   end
   if direct then
    local s=R[damageRoll]*MUL%MOD;R[damageRoll]=s
    local dmg=part or low+s/MOD*span
    if family then dmg=dmg*family end
    if power then dmg=dmg+power*(c.sp+rare.sp) end
    if torture then dmg=dmg+(rare.tortureEnd>t and rare.tortureStacks or 0) end
    if outcome then
     result,parried=outcome(u)
     if physical then
      if armorUntil<0 then setArmor() end
      dmg=(dmg*(fatal and t>=duration*.75 and might*fatal or might)+thorn)*armor
     else dmg=dmg*other end
     if result=="crits" then dmg=dmg*2 end
    else
     if spellStats~=stats then spellTable() end
     if not always and u<spellMiss then result="miss"
     elseif canCrit and u>=(always and 1-spellCrit or spellTop) then result="crits";dmg=dmg*1.5 end
     if physical then
      if armorUntil<0 then setArmor() end
      dmg=dmg*might*armor
     else dmg=dmg*magicTaken end
    end
    r[result]=r[result]+1
    if torture and result=="hits" then
     rare.tortureStacks=min(def.stacks,1+(rare.tortureEnd>t and rare.tortureStacks or 0))
     rare.tortureEnd=t+def.dur
    end
    if result~="miss" and result~="dodge" then r.dmg=r.dmg+dmg end
   elseif outcome then result,parried=outcome(u)
   elseif not always then
    if spellStats~=stats then spellTable() end
    if u<spellMiss then result="miss" end
   end
   -- Damage over time lands with its blow, or rolls for itself without one.
   if result=="miss" or result=="dodge" then
    if not direct then r[result]=r[result]+1 end
    if parried and c.creature then avoided(true) end
    return
   end
   if wears then wears() end
   -- A new application ends the old one: the ticks start again (dot.go, Apply). Sul'thraze waits for its lash to end.
   if d and not (dot.keeps and d.ev) then
    d.untilT=snap(t+dot.dur)
    if d.ev then d.ev.t=snap(t+dot.period);eventsMoved=true else d.ev=schedule(t+dot.period,tick) end
   end
   if strike and white then hits(true,hears.mhOwn) end
  end
 end
 -- Rumination: the strike with the hand's weapon, on the special table (items_weapons.go).
 local function strikeEffect(pr,r)
  local mhRoll,ohRoll=special(mhT,c.mhCritBonus),dual and special(ohT,c.ohCritBonus)
  local damageRoll=pr.id.." damage"
  return function(u,main)
   r.casts=r.casts+1
   local result,parried=(main and mhRoll or ohRoll)(u)
   r[result]=r[result]+1
   if result=="miss" then return elseif result=="dodge" then avoided(parried);return end
   local w=main and c.mh or c.oh
   local dmg=weapon(w.min,w.max-w.min,w.speed,damageRoll)
   if not main then dmg=dmg*.5 end
   if armorUntil<0 then setArmor() end
   dmg=((dmg+phys)*(main and might or might*ohMult)+thorn)*armor
   if result=="crits" then dmg=dmg*2 end
   r.dmg=r.dmg+dmg
   if sweeps>0 then sweep(dmg) end
   landed(main,3,result=="crits",main and hears.mhSpecial or hears.ohSpecial,pr)
  end
 end
 local function effect(pr)
  local def,kind=pr.def,pr.def.kind
  local r=record(pr.label)
  if kind=="whelp" then return function() r.casts=r.casts+1;X.summon(13049,15,r) end
  elseif kind=="extra" then
   -- The swings come once the hit that granted them is over. A queued Heroic Strike takes the first.
   pr.swing=attack("Extra Attack: "..pr.label,true,pr.id,pr)
   local count,again=def.count or 1,pr.id.." hit"
   return function(u)
    follow(pr,u)
    for _=2,count do follow(pr,roll(again)) end
   end
  elseif kind=="damage" then
   local fire,odd=damageEffect(pr,def,r),K and DeltaSimFoe.odd[def.spell]
   if not odd then return fire end
   c.called[r]=1-odd.share
   return function(u,main,white)
    if spellStats~=stats then spellTable() end
    K.adds(odd.adds*min(odd.most,targets(t))*(1-spellMiss))
    fire(u,main,white)
   end
  elseif kind=="buff" then
   local key,st,dur,most=pr.key,def.versusDemon and c.mob==2 and {ap=120} or def.stats,def.dur,def.stacks
   -- 10 ms after the hit: the Windfury strike of the same instant is without it.
   local function begins() buff(key,st,dur,most);r.casts=r.casts+1 end
   return def.now and begins or function() later(begins) end
  elseif kind=="rage" then return function() gain(def.amount,2);r.casts=r.casts+1 end
  elseif kind=="armor" then
   local wears=wearing(pr.key,def)
   local strike=pr.hand and E.wounds.strikes[def.spell] and special(mhT,c.mhCritBonus,false)
   return function(u,_,white)
    local result,parried
    if strike then result,parried=strike(u) end
    if result=="miss" or result=="dodge" then r[result]=r[result]+1;if parried and c.creature then avoided(true) end;return end
    wears();r.casts=r.casts+1
    if strike and white then hits(true,hears.mhOwn) end
   end
  elseif kind=="taken" then
   -- Each stack adds to the physical damage that the target takes, until they fall together.
   local d={stacks=0};wounded[#wounded+1]=d
   local function heals(ev)
    if t+1e-9<d.untilT then ev.t=d.untilT;return end
    thorn=thorn-d.stacks*def.amount;d.stacks=0;d.ev=nil;ev.t=huge
   end
   local strike=pr.hand and E.wounds.strikes[def.spell] and special(mhT,c.mhCritBonus,false)
   return function(u,_,white)
    local result,parried
    if strike then result,parried=strike(u) end
    if result=="miss" or result=="dodge" then r[result]=r[result]+1;if parried and c.creature then avoided(true) end;return end
    if strike and white then hits(true,hears.mhOwn) end
    if d.stacks<def.stacks then d.stacks=d.stacks+1;thorn=thorn+def.amount end
    d.untilT=snap(t+def.dur)
    if not d.ev then d.ev=schedule(d.untilT,heals) end
    r.casts=r.casts+1
    if def.threat then K.adds(def.threat) end
   end
  elseif kind=="guard" then
   local size=pr.id.." size"
   return function() K.foe.use(def,def.spread and roll(size) or .5);r.casts=r.casts+1 end
  elseif kind=="strike" then return strikeEffect(pr,r)
  elseif kind=="shahram" then
   if K then c.called[r]=1 end -- the threat of its flames is Shahram's (items_blackblade_of_shahram.go)
   -- 34, 25 and 10 times in a hundred: flames, will, fist. The other three do nothing for him, or stun (ManaEngine.lua). Each will
   -- fades at its own time, five at most.
   local will,fist,turn={str=50,agi=50},{haste=30},0
   local pickRoll,startRoll,damageRoll=pr.id.." pick",pr.id.." start",pr.id.." damage"
   return function()
    r.casts=r.casts+1
    local pick,after=roll(pickRoll)*100,t+2.03+.8*roll(startRoll)
    if pick<34 then
     schedule(after,function() for i=1,targets() do spell(r,125*(.72+.56*roll(damageRoll)),roll(pr.id..(i>1 and " others" or " flames"))) end end)
    elseif pick<59 then turn=turn%5+1;local key=pr.key..turn;schedule(after,function() buff(key,will,20,1) end)
    elseif pick>=90 then schedule(after,function() buff(pr.key.."fist",fist,8,1) end) end
   end
  elseif kind=="form" then
   -- Blade of Hanna counts the swings of the main hand, with those that are avoided and those that Heroic Strike replaces.
   local count,lands=0,special(mhT,c.mhCritBonus,nil,true)
   local function perfect()
    r.casts=r.casts+1
    local result=lands(roll(pr.id.." hit"))
    r[result]=r[result]+1
    if result~="miss" and result~="dodge" then
     if armorUntil<0 then setArmor() end
     r.dmg=r.dmg+(def.damage*might+thorn)*armor*(result=="crits" and 2 or 1)
    end
    buff(pr.key,def.stats,def.dur,1)
   end
   rare.form=function() count=count+1;if count>=def.stacks then count=0;schedule(t,perfect) end end
   rare.formed=function() count=0 end
  end
  return function() end
 end
 for _,pr in ipairs(c.procs) do
  local fire,enemy=effect(pr),pr.def.enemyChance
  pr.fire=enemy and function(u,main) if u<enemy then fire(u/enemy,main) end end or fire
 end
 -- What a bubble does when a blow empties it.
 for _,u in ipairs(c.onUse) do
  local def=u.def.breaks
  if def then
   local id="use"..u.id
   local strikes=damageEffect({id=id,key=id,def=def},def,record(def.label))
   u.broken=function() strikes(roll(id)) end
  end
 end
 end

 ------------------------------------------------------------------------------
 -- Techniques
 ------------------------------------------------------------------------------
 -- can[id]: what the technique itself asks for. press[id]: uses it now, or keeps it for the end of a cooldown when
 -- it answers false.
 local can,press={},{}
 local heroic,cleave,slam
 do
 local function spellbook(id,ready,gcd,allowed,play)
  if known[id]==false then return end
  local free=not c.price[id]
  can[id]=function() return (free or rage>=cost[id]) and (not allowed or allowed()) end
  press[id]=function()
   local at=ready and ready() or 0
   if gcd and gcdUntil>at then at=gcdUntil end
   if at>t then queued,queueAt,queuedOn,slowMoved=id,at+1e-6,t,true;return false end
   if gcd then
    if queued then queued,slowMoved=nil,true end
    gcdUntil=snap(t+gcd);lookAt=gcdUntil
   end
   if not free then rage=rage-cost[id] end
   play()
   return true
  end
 end
 -- The record of a technique and the function that rolls one of its hits. A dodge opens Overpower.
 local function technique(name,src,tbl,bonus,canCrit,noDefense,surer,aside,through)
  local r=record(name)
  local outcome=special(tbl,bonus,canCrit,noDefense,surer,aside,through)
  local hitRoll=src.." hit"
  return r,function()
   local s=R[hitRoll]*MUL%MOD;R[hitRoll]=s
   local result,parried=outcome(s/MOD)
   r[result]=r[result]+1
   if result=="dodge" then avoided(parried) end
   return result
  end
 end
 -- The strikes of the main hand on the boss: base() is the damage before the attacker's bonuses.
 local function strike(id,name,ready,gcd,bonus,allowed,base,noDefense,before,through,kind)
  if known[id]==false then return end
  -- The set that never misses with Heroic Strike and Sunder Armor names these two as well (spell 28842).
  local r,try=technique(name,name,mhT,c.mhCritBonus+bonus,nil,noDefense,(id==23925 or id==11601) and c.surer or nil,nil,through)
  local paid=c.price[id]
  spellbook(id,ready,gcd,allowed,function()
   r.casts=r.casts+1
   if before then before() end
   local result=try()
   if result=="miss" or result=="dodge" then if paid then gain(cost[id]*.8) end return end
   if armorUntil<0 then setArmor() end
   local dmg=((base()+phys)*force+thorn)*armor
   local crit=result=="crits"
   if crit then dmg=dmg*impale end
   r.dmg=r.dmg+dmg
   if sweeps>0 then sweep(dmg) end
   landed(true,kind or 3,crit,hears.mhSpecial)
  end)
 end
 local thirst,mortal,over,cut=c.thirst,c.mortal,c.overpower,c.hamstring -- what the rank of each adds
 strike(23894,"Bloodthirst",function() return btAt end,1.5,0,nil,function() return thirst+.45*power() end,nil,function() btAt=snap(t+6) end,true)
 strike(21553,"Mortal Strike",function() return btAt end,1.5,0,nil,function()
  return 1.5*(mortal+weapon(mhLow,mhSpan,mhNorm,"mortal damage"))
 end,nil,function() btAt=snap(t+6) end)
 strike(11585,"Overpower",function() return opAt end,1.5,c.overpowerCrit,function() return form==1 and opUntil>t end,function()
  return over+weapon(mhLow,mhSpan,mhNorm,"overpower damage")
 end,true,function() opAt=snap(t+5);opUntil=t end)
 strike(7373,"Hamstring",nil,1.5,0,function() return form~=2 end,function() return cut end,nil,nil,true)
 local double=(c.mob==3 or c.mob==5) and 2 or 1
 strike(1310222,"Spearing Strike",function() return spearAt end,1.5,0,function() return form==1 end,function()
  return .75*double*weapon(mhLow,mhSpan,mhNorm,"spearing damage")
 end,nil,function() spearAt=snap(t+15);gain(15) end)
 -- Slam: 1.5 s of casting, less with its talent, which also keeps the swings running. Without it both hands wait for the end of the
 -- cast, then the main one starts a full swing and the off hand half of one (attack.go, restartMeleeSwings; EV-0334). A blow received
 -- never sets it back (attributes.go).
 do
  local r,try=technique("Slam","Slam",mhT,c.mhCritBonus)
  local added=c.slam
  spellbook(11605,function() return slamAt end,c.slamCast,nil,function()
   rage=rage+cost[11605] -- paid when it lands
   castUntil=snap(t+c.slamCast);slowMoved=true
  end)
  slam=function()
   if rage<cost[11605] then return end
   rage=rage-cost[11605];slamAt=snap(t+c.slamCD)
   if c.slamCast==1.5 then
    local h=haste()
    mhNext=snap(t+mhSpeed/h)
    if dual then ohNext=snap(t+ohSpeed/h/2) end
   end
   r.casts=r.casts+1
   local result=try()
   if result=="miss" or result=="dodge" then gain(cost[11605]*.8);return end
   if armorUntil<0 then setArmor() end
   local dmg=((added+weapon(mhLow,mhSpan,mhSpeed,"slam damage")+phys)*force+thorn)*armor
   local crit=result=="crits"
   if crit then dmg=dmg*impale end
   r.dmg=r.dmg+dmg
   if sweeps>0 then sweep(dmg) end
   landed(true,3,crit,hears.mhSpecial)
  end
 end
 -- Execute: an attack that always lands and deals nothing, then the damage. The rest of the rage only goes with a hit.
 do
  local r,try=technique("Execute","Execute",mhT,c.mhCritBonus,nil,nil,nil,nil,true)
  local start,each=c.execute,c.executeRage
  spellbook(20662,nil,1.5,function() return form~=2 and t>=lowAt end,function()
   r.casts=r.casts+1
   landed(true,3,false,hears.mhSpecial,nil,nil,"all")
   local extra=min(rage,maxRage-cost[20662])
   local result=try()
   if result=="miss" or result=="dodge" then return end
   rage=rage-extra
   if armorUntil<0 then setArmor() end
   local dmg=((start+each*extra+phys)*force+thorn)*armor
   local crit=result=="crits"
   if crit then dmg=dmg*impale end
   r.dmg=r.dmg+dmg
   if sweeps>0 and sweepUntil>t and targets(t)>1 then sweepStrike() end
   landed(true,3,crit,hears.mhSpecial)
  end)
 end
 -- Whirlwind: up to four targets, both weapons. The closest one takes more with Improved Whirlwind.
 do
  local r,try=technique("Whirlwind","Whirlwind",mhT,c.mhCritBonus)
  local _,ohTry,adds,ohAdds
  if dual then _,ohTry=technique("Whirlwind","Whirlwind oh",ohT,c.ohCritBonus) end
  if crowd>1 then
   _,adds=technique("Whirlwind","Whirlwind adds",mhT,c.mhCritBonus,nil,nil,nil,true)
   if dual then _,ohAdds=technique("Whirlwind","Whirlwind oh adds",ohT,c.ohCritBonus,nil,nil,nil,true) end
  end
  local function round(main,base,first,others,factor,list)
   local hitOne=false
   for j=1,min(4,targets(t)) do
    local result=(j==1 and first or others)()
    if result=="hits" or result=="crits" then
     hitOne=true
     if armorUntil<0 then setArmor() end
     local dmg=((base+phys)*factor+thorn)*armor
     local crit=result=="crits"
     if crit then dmg=dmg*impale end
     if j==1 then dmg=dmg*c.closest end
     r.dmg=r.dmg+dmg
     landed(main,8,crit,list,nil,j>1 and j)
    end
   end
   return hitOne
  end
  spellbook(1680,function() return wwAt end,1.5,function() return form==3 end,function()
   wwAt=snap(t+c.wwCD)
   r.casts=r.casts+1
   local any=round(true,weapon(mhLow,mhSpan,mhNorm,"whirlwind damage"),try,adds,force,hears.mhSpecial)
   if any and sweeps>0 and sweepUntil>t and targets(t)>1 then sweepStrike() end
   if dual then round(false,.5*weapon(c.oh.min,c.oh.max-c.oh.min,c.ohNorm,"whirlwind oh damage"),ohTry,ohAdds,force*ohMult,hears.ohSpecial) end
  end)
 end
 -- What Sweeping Strikes adds to a Whirlwind or to an Execute below 20 %: one normalized strike that cannot miss.
 if known[12723] then
  sweepStrike=function()
   sweeps=sweeps-1
   local base=weapon(mhLow,mhSpan,mhNorm,"sweep damage")
   if armorUntil<0 then setArmor() end
   local dmg=((base+phys)*might+thorn)*armor
   local crit=roll("sweep crit")<meleeCrit(mhT,c.mhCritBonus-(t<rare.markUntil and rare.mark or 0))
   if crit then dmg=dmg*2;sweepLog.crits=sweepLog.crits+1 else sweepLog.hits=sweepLog.hits+1 end
   sweepLog.dmg=sweepLog.dmg+dmg
   landed(true,6,crit,hears.mhSpecial,nil,2)
  end
  spellbook(12723,function() return sweepAt end,nil,function() return form==1 end,function()
   sweepAt,sweepUntil,sweeps=snap(t+30),snap(t+20),5
   sweepLog.casts=sweepLog.casts+1
  end)
 end
 -- Heroic Strike and Cleave take the place of the next swing of the main hand and give no rage.
 do
  local r,try=technique("Heroic Strike","Heroic Strike",mhT,c.mhCritBonus,nil,nil,c.surer)
  heroic=function()
   rage=rage-cost[11567]
   r.casts=r.casts+1
   if rare.form then rare.form() end
   local result=try()
   if result=="miss" or result=="dodge" then
    if flurryLeft>0 then raging(false,true) end
    gain(cost[11567]*.8);return
   end
   if armorUntil<0 then setArmor() end
   local dmg=((c.heroic+weapon(mhLow,mhSpan,mhSpeed,"heroic damage")+phys)*force+thorn)*armor
   local crit=result=="crits"
   if crit then dmg=dmg*impale end
   r.dmg=r.dmg+dmg
   if sweeps>0 then sweep(dmg) end
   if K then K.adds(K.heroic) end
   landed(true,2,crit,hears.mhSpecial)
  end
 end
 if crowd>1 then
  local r,try=technique("Cleave","Cleave",mhT,c.mhCritBonus)
  local _,other=technique("Cleave","Cleave adds",mhT,c.mhCritBonus,nil,nil,nil,true)
  cleave=function()
   rage=rage-cost[20569]
   r.casts=r.casts+1
   if rare.form then rare.form() end
   local base,hitOne=c.cleave+weapon(mhLow,mhSpan,mhSpeed,"cleave damage"),false
   for j=1,min(2,targets(t)) do
    local result=(j==1 and try or other)()
    if result=="miss" or result=="dodge" then
     if j==1 and flurryLeft>0 then raging(false,true) end
    else
     if armorUntil<0 then setArmor() end
     local dmg=((base+phys)*force+thorn)*armor
     local crit=result=="crits"
     if crit then dmg=dmg*impale end
     r.dmg=r.dmg+dmg
     if sweeps>0 then sweep(dmg) end
     landed(true,j==1 and 2 or hitOne and 4 or 7,crit,hears.mhSpecial,nil,j>1 and j)
     hitOne=true
    end
   end
   if K and hitOne then K.adds(K.cleave) end
  end
 end
 for _,id in ipairs({11567,20569}) do
  press[id]=function() pressing,pressAt,pressReady,slowMoved=id,snap(t+PRESS),snap(t+PRESS),true;return true end
 end
 -- Techniques that land without damage of their own.
 do
  local _,try=technique("Rend","Rend",mhT,c.mhCritBonus,false)
  spellbook(11574,nil,1.5,function() return form~=3 end,function()
   rendLog.casts=rendLog.casts+1
   local result=try()
   if result~="hits" then gain(cost[11574]*.8);return end
   rendLog.hits=rendLog.hits-1 -- its ticks are what counts
   rendUntil,rendNext,slowMoved=snap(t+c.rendLasts),snap(t+3),true
   landed(true,3,false,hears.bled,nil,nil,"dot")
  end)
  local r,hit=technique("Sunder Armor","Sunder Armor",mhT,c.mhCritBonus,false,nil,c.surer)
  spellbook(11597,nil,1.5,nil,function()
   r.casts=r.casts+1
   local result=hit()
   if result~="hits" then gain(cost[11597]*.8);return end
   if not c.exposed then sundered(sunders+1,c.sunder) end
   if K then K.sunders() end
   landed(true,3,false,hears.bared,nil,nil,"bare")
  end)
 end
 -- What the Warrior does to himself.
 local function simple(id,name,ready,gcd,allowed,play)
  if known[id]==false then return end
  local r=record(name)
  spellbook(id,ready,gcd,allowed,function() r.casts=r.casts+1;play() end)
 end
 simple(12328,"Death Wish",function() return wishAt end,1.5,nil,function()
  wishAt,wishUntil,slowMoved,rare.begun=snap(t+180),snap(t+30),true,true;strength()
 end)
 simple(1719,"Recklessness",function() return reckAt end,1.5,function() return form==3 end,function()
  reckAt,reckUntil,slowMoved,rare.begun=snap(t+1800),snap(t+15),true,true
  buffCrit,rare.spellCrit,stats=buffCrit+100,rare.spellCrit+100,stats+1
 end)
 simple(18499,"Berserker Rage",function() return zerkAt end,1.5,function() return form==3 end,function()
  zerkAt=snap(t+30)
  if c.berserkRage>0 then gain(c.berserkRage) end
 end)
 simple(1329555,"Reckless Swings",function() return swingsAt end,1.5,nil,function()
  swingsAt,chargesUntil,charges,slowMoved,rare.begun=snap(t+15),snap(t+8),4,true,true
 end)
 simple(2687,"Bloodrage",function() return bloodAt end,nil,nil,function()
  bloodAt=snap(t+c.bloodCD)
  bloodNext,bloodLeft,slowMoved=snap(t+1),10,true
  gain(10*c.bloodrage,1)
 end)
 simple(11551,"Battle Shout",nil,1.5,nil,function()
  if shoutUntil<=t then buffAP=buffAP+c.shout end
  shoutUntil,slowMoved,rare.begun=snap(t+180),true,true
 end)
 -- A stance keeps little rage. Its bonus follows 10 ms later: the technique of the same moment still has the old one.
 for id,shape in pairs({[2457]=1,[2458]=3}) do
  simple(id,shape==1 and "Battle Stance" or "Berserker Stance",function() return stanceAt end,nil,function() return form~=shape end,function()
   if rage>keep then rage=keep end
   form,stanceAt,auraAt,slowMoved=shape,snap(t+1),snap(t+LATER),true
  end)
 end
 if K then K.spellbook,K.technique,K.strike,K.simple=spellbook,technique,strike,simple end
 if c.potion then
  local r,st=record(c.potion.name),c.potion.stats
  local bonus={ap=st.ap,agi=st.agi,str=st.str,crit=st.crit,haste=st.speed}
  local strong=c.potion.rage
  -- early: how long before the pull a tank drinks it.
  local function quaff(early)
   potAt=t+(c.potion.cd or 120)-early
   buff("potion",bonus,(c.potion.duration or 30)-early,1)
   r.casts=r.casts+1
  end
  if K and not strong and next(bonus) then K.quaff=quaff end
  spellbook(-1,function() return potAt end,nil,nil,function()
   quaff(0)
   if strong then gain(strong[1]+(strong[2]-strong[1])*roll("potion rage"),2) else X.drink(r) end
  end)
 end
 end

 ------------------------------------------------------------------------------
 -- Cooldowns outside the list: worn pieces, racials, consumables
 ------------------------------------------------------------------------------
 local cooldowns,lastLine,clearUses
 do
 local uses=c.onUse
 -- The lists of the reference name the pieces that they press first: what gives statistics, and these. The others go with their very last
 -- line, when nothing else can (autocastOtherCooldowns): a creature that a piece calls, a bomb, a brew. His list below level 60 presses
 -- them all as they come.
 local first={[10725]=true,[13965]=true,[21670]=true,[21891]=true,[274759]=true}
 local tanks={[21670]=true,[22954]=true,[23041]=true,[272440]=true,[272437]=true,[13965]=true,[10725]=true}
 for _,u in ipairs(uses) do if K then u.waits=not tanks[u.id] else u.waits=not solo and u.def.custom~=nil and not first[u.id] end end
 local shared={} -- the cooldown a category of items shares
 -- When something that lasts `lasts` can be used again: at once if it comes back before the end, otherwise with the
 -- end of the fight (apl_values_spell.go, Can use CD multiple times).
 local function worthIt(at,cd,lasts)
  if solo then return at end -- his list below level 60 presses them as they come
  local left=duration-at
  if left>cd+lasts/2 or left<=lasts then return at end
  return duration-lasts
 end
 -- With Recklessness kept for the end, a critical strike bonus of its own waits beside it, never on top: it goes in the
 -- last `last` seconds but not in those of Recklessness, or early if it comes back in time (the two lists).
 local reckless=c.habits.recklessness and (c.style~="arms" or c.habits.dance)
 local function beside(at,early,last)
  if duration-at<=early and duration-at>last then at=duration-last end
  if reckUntil>at then at=reckUntil end
  return duration-at>15 and at or huge
 end
 local racial,racialAt=nil,0
 local function racialTime(at)
  if racial.crit and reckless then return beside(at,195,30) end
  return worthIt(at,racial[1],racial[4] or 15)
 end
 do
  local elune={crit=10}
  local r
  if not c.long then -- each comes back in two minutes or three
  elseif c.race=="Orc" then r=record("Blood Fury");racial={120,function() bloodFuryUntil=snap(t+15) end}
  elseif c.race=="Troll" then
   r=record("Berserking")
   racial={180,function()
    local old=haste()
    berserkingUntil,slowMoved,rare.begun=snap(t+15),true,true
    rescale(old,haste())
   end}
  elseif c.race=="NightElf" then r=record("Elune's Light");racial={180,function() buff("elune",elune,15,1) end,crit=true}
  elseif c.race=="Gnome" then r=record("Eureka!");racial={120,function() brightUntil,slowMoved,rare.begun=snap(t+8),true,true;strength() end,nil,8} end
  if racial then racial[3]=r end
 end
 local function readyAt(u)
  local def=u.def
  local at=u.ready
  if def.category and def.category~=0 then at=max(at,shared[def.category] or 0) end
  -- The Gnomish Battle Chicken fights the end of the fight (his lists, Can use CD multiple times).
  if u.id==10725 then return worthIt(at,def.cd,def.dur) end
  -- Blackhand's Breadth waits for the end when the fight does not leave room for a second use.
  if u.id==13965 and not K then
   if reckless then return beside(at,320,35) end
   if duration-at<=310 and duration-at>20 then return duration-20 end
  end
  return at
 end
 -- An on-use item: its buff, its own cooldown and the cooldown its category shares (shared_utils.go OnUseCast).
 local function useItem(u)
  local def=u.def
  u.ready=snap(t+def.cd)
  if def.category and def.category~=0 then shared[def.category]=snap(t+(def.categoryCd or 0)) end
  local r=u.log
  r.casts=r.casts+1
  if def.custom=="rage" then gain(def.rage,2);return end
  if def.custom=="guard" then K.foe.use(def,def.spread and roll(u.key) or .5,u.broken);return end
  if u.id==13965 then rare.mark,rare.markUntil=def.stats.crit,snap(t+def.dur) end
  if def.custom then X.use(def,r,"use"..u.id);return end
  if def.every then
   -- Jom Gabbar: a stack now, then one more every `every` seconds up to its maximum, for its duration.
   buff(u.key,def.stats,def.dur,def.maxStacks)
   local stacked=1
   schedule(t+def.every,function(ev)
    stacked=stacked+1
    local b=buffs[u.key]
    if stacked<=def.maxStacks and b.stacks>0 then
     apply(def.stats,1)
     b.stacks=b.stacks+1
     ev.t=snap(t+def.every)
     if ev.t>b.ev.t then ev.t=huge end
    else ev.t=huge end
   end)
  else buff(u.key,def.elemental and c.mob==4 and {agi=66} or def.stats,def.dur,1) end
 end
 for i,u in ipairs(uses) do u.log=record(u.label);u.key="use"..i end
 -- Rage is only drunk when there is room for it.
 local function ready(u) return readyAt(u)<=t and (u.def.custom~="rage" or rage+u.def.rage<=maxRage) end
 -- The very last line: the oil and the juju, then the pieces that wait.
 lastLine=function()
  if c.extraCD then X.cooldowns() end
  for i=1,#uses do local u=uses[i];if u.waits and ready(u) then useItem(u) end end
 end
 -- Everything that is ready, then the moment of the next one.
 cooldowns=function()
  local busy=c.extraCD and X.cooldowns(not solo)
  if racial and racialAt<=t then
   racial[2]();racial[3].casts=racial[3].casts+1
   racialAt=racialTime(snap(t+racial[1]))
  end
  for i=1,#uses do
   local u=uses[i]
   if not u.waits and ready(u) then useItem(u) end
  end
  cdsAt=racial and racialAt or huge
  for i=1,#uses do if not uses[i].waits then cdsAt=min(cdsAt,readyAt(uses[i])) end end
  if c.extraCD then cdsAt=min(X.wake(cdsAt),t<STILL and STILL or huge) end
  if cdsAt<=t then cdsAt=snap(t+.5) end
  return busy
 end
 clearUses=function()
  for k in pairs(shared) do shared[k]=nil end
  for i=1,#uses do uses[i].ready=0 end
  racialAt=racial and racialTime(0) or huge
  cdsAt=0
 end
 end

 ------------------------------------------------------------------------------
 -- The rotation
 ------------------------------------------------------------------------------
 do
 local free,locked,majors,may
 if K then K.turn=function(...) free,locked,majors,may=... end else free,locked,majors,may=D.rotation[c.style](c) end
 local function ask(list,gcd,picking)
  local seen=t-rare.sunderAt>=reaction and sunders or rare.sundersBefore
  return list(t,t+QUEUE+1e-9,gcd,rage,duration-t,t>=lowAt,crowd==1 and 1 or targets(t),form,battle,berserk,berserkFrom,reaction,btAt,wwAt,btAt,opAt,
   picking and huge or slamAt,spearAt,picking and huge or stanceAt,wishAt,reckAt,sweepAt,bloodAt,zerkAt,swingsAt,cdsAt,potAt,shoutUntil,opFrom,opUntil,
   rendUntil,seen,rare.sunderUntil,not picking and not pressing and not nextSwing and t>=pressReady,mhNext,mhLast,ohNext,picking)
 end
 -- One look (apl.go, DoNextAction): the first line of the list that can be pressed, again and again until none can.
 look=function(only)
  if reactedAt~=t then react() end
  if castUntil>t then lookAt=castUntil;return end
  -- Most looks fall while the global cooldown runs: a short question comes before the long one.
  if gcdUntil-t>QUEUE+1e-9 and not holding and not only and not may(rage,not pressing and not nextSwing and t>=pressReady,form,battle,crowd==1 and 1 or targets(t),t>=lowAt) then
   if lookAt<=t then lookAt=gcdUntil end
   return
  end
  looking=true
  for _=1,40 do
   -- The technique that a stance was taken for holds the rotation until it goes or cannot go any more.
   if holding then
    if can[holding]() then
     local id=holding
     if gcdUntil<=t then holding=nil end
     if not press[id]() then lookAt=queueAt;break end
    else holding=nil end
   end
   if not holding then
    if queuedOn==t then break end
    local list=only and majors or gcdUntil-t<=QUEUE+1e-9 and free or locked
    if list==locked and not may(rage,not pressing and not nextSwing and t>=pressReady,form,battle,crowd==1 and 1 or targets(t),t>=lowAt) then break end
    local id,follower=ask(list,gcdUntil)
    if not id then if gcdUntil<=t and not solo then lastLine() end;break end
    if id==0 then cooldowns()
    else
     if follower then holding=follower end
     -- Nothing goes beside a cast, not even a stance or a press for the next swing.
     if not press[id]() or castUntil>t then break end
    end
   end
  end
  looking=false
  if lookAt<=t and not only then lookAt=gcdUntil>t and gcdUntil or snap(t+reaction) end
 end
 -- The end of Slam's cast: what follows is chosen before it lands, and goes right after (gcd.go, pickAtCastEnd).
 c.landSlam=function()
  react()
  queued=nil
  local id=ask(free,huge,true)
  castUntil=0
  local was=lookAt
  lookAt=huge -- the cast lands before the rotation looks
  slam()
  lookAt=was
  -- Only a choice already made lets the major cooldowns go first.
  if id then
   look(true)
   if can[id]() then press[id]() end
  end
  look()
 end
 end

 ------------------------------------------------------------------------------
 -- The clock
 ------------------------------------------------------------------------------
 -- Slow kinds: 1 the queued technique, 2 the end of a cast, 3 a press takes effect, 4 Deep Wounds, 5 Rend,
 -- 6 Bloodrage, 7 Anger Management, 8 the stance's bonus, 9 the raid's Sunder Armor, 10 something ends.
 local play,slowClock,slowEvent,after
 do
 -- What only ends has a clock of its own: it is found again when one of these begins (rare.begun) or when it rings.
 local endsAt=0
 local function endClock()
  local at=huge
  if flurryLeft>0 and flurryUntil<at then at=flurryUntil end
  if wishUntil>0 and wishUntil<at then at=wishUntil end
  if brightUntil>0 and brightUntil<at then at=brightUntil end
  if reckUntil>0 and reckUntil<at then at=reckUntil end
  if shoutUntil>0 and shoutUntil<at then at=shoutUntil end
  if charges>0 and chargesUntil<at then at=chargesUntil end
  if berserkingUntil>0 and berserkingUntil<at then at=berserkingUntil end
  if sunders>0 and rare.sunderUntil<at then at=rare.sunderUntil end
  endsAt,rare.begun=at,false
 end
 slowClock=function()
  local at,kind=woundNext,4
  if rendNext<at then at,kind=rendNext,5 end
  if bloodNext<at then at,kind=bloodNext,6 end
  if angerNext<at then at,kind=angerNext,7 end
  if auraAt<at then at,kind=auraAt,8 end
  if rare.rampAt<at then at,kind=rare.rampAt,9 end
  if pressing and pressAt<at then at,kind=pressAt,3 end
  if castUntil>0 and castUntil<at then at,kind=castUntil,2 end
  if queued and queueAt<at then at,kind=queueAt,1 end
  if rare.begun or endsAt<=t then endClock() end
  if endsAt<at then at,kind=endsAt,10 end
  slowAt,slowKind,slowMoved=at,kind,false
 end
 local function ends()
  if flurryLeft>0 and flurryUntil<=t then flurryLeft=1;raging(false,true) end
  if wishUntil>0 and wishUntil<=t then wishUntil=0;strength() end
  if brightUntil>0 and brightUntil<=t then brightUntil=0;strength() end
  if reckUntil>0 and reckUntil<=t then
   reckUntil=0;buffCrit,rare.spellCrit,stats=buffCrit-100,rare.spellCrit-100,stats+1
  end
  if shoutUntil>0 and shoutUntil<=t then shoutUntil=0;buffAP=buffAP-c.shout end
  if charges>0 and chargesUntil<=t then charges=0 end
  if berserkingUntil>0 and berserkingUntil<=t then
   berserkingUntil=huge
   local old=haste()
   berserkingUntil=0
   rescale(old,haste())
  end
  if sunders>0 and rare.sunderUntil<=t then sundered(0) end
 end
 slowEvent=function(kind)
  slowMoved=true
  if kind==1 then
   local id=queued
   queued=nil
   if id==holding then holding=nil end
   if can[id]() then press[id]() end
   if castUntil<=t then lookAt=t end
  elseif kind==2 then c.landSlam()
  elseif kind==3 then nextSwing,pressing=pressing,nil
  elseif kind==4 then
   local dmg=woundBank/woundLeft
   woundBank,woundLeft=woundBank-dmg,woundLeft-1
   woundLog.ticks=woundLog.ticks+1;woundLog.dmg=woundLog.dmg+dmg
   woundNext=woundLeft>0 and snap(t+3) or huge
  elseif kind==5 then
   local dmg=(c.rend+.02*power())*c.rendMult*might
   if roll("rend tick")<meleeCrit(mhT,c.mhCritBonus) then dmg=dmg*impale end
   rendLog.ticks=rendLog.ticks+1;rendLog.dmg=rendLog.dmg+dmg
   if ticks[1] then hits(true,ticks) end
   rendNext=t+3<=rendUntil+1e-9 and snap(t+3) or huge
  elseif kind==6 then
   bloodLeft=bloodLeft-1
   bloodNext=bloodLeft>0 and snap(t+1) or huge
   gain(c.bloodrage,2)
  elseif kind==7 then angerNext=snap(t+5);gain(1.5,2)
  elseif kind==8 then
   auraAt=huge
   local was=berserk
   battle,berserk=form==1,form==3
   if berserk and not was then berserkFrom=t;buffCrit,rare.spellCrit=buffCrit+3,rare.spellCrit+3
   elseif was and not berserk then buffCrit,rare.spellCrit=buffCrit-3,rare.spellCrit-3 end
   stats=stats+1
  elseif kind==9 then
   sundered(sunders+1,true)
   rare.rampAt=t<5.9 and snap(t+1.5) or huge
  else ends() end
 end
 local function lateEvent()
  local kind=lateKind[lateHead]
  lateHead=lateHead+1
  if lateHead>lateTail then lateHead,lateTail=1,0 end
  if kind==1 then gain(1,1)
  elseif kind==2 then
   if charges>0 then charges=charges-1;gain(5,2) end
  elseif kind==3 then opening()
  else kind() end
 end
 local swing=attack("Main Hand",true,"mh")
 local offHand=dual and attack("Off Hand",false,"oh")
 local holds=c.slamCast==1.5 and c.style=="arms" -- the only list that casts Slam
 local stops=holds or pauseAt<huge
 local more=(c.mhSword or c.ohSword) and attack("Extra Attack: Weaponmaster",true,"sword","sword")
 -- The main hand's next swing, or one more: a queued Heroic Strike or Cleave goes in its place if the rage is there.
 -- A swing that leaves during the cast of Slam loses it (heroic_strike_cleave.go, TryHSOrCleave).
 local function replaced()
  local id=nextSwing
  if not id then return false end
  nextSwing=nil
  if rage<cost[id] or castUntil>t then return false end
  if id==11567 then heroic() else cleave() end
  return true
 end
 after=function()
  local i=1
  while i<=thenCount do
   local kind,u=thenKind[i],thenRoll[i]
   if kind=="wind" then windfury(u)
   elseif not replaced() then
    if kind=="sword" then more(roll("sword hit")) else kind.swing(u) end
   end
   i=i+1
  end
  thenCount=0
 end
 play=function()
  local yieldFrame=c.yieldFrame
  local ev,evAt,steps=nil,huge,0
  while true do
   if slowMoved then slowClock() end
   if eventsMoved then
    ev,evAt,eventsMoved=nil,huge,false
    local i=1
    while i<=#events do
     local one=events[i]
     if one.t==huge then
      events[i]=events[#events];events[#events]=nil
      spare[#spare+1]=one
     else
      if one.t<evAt then ev,evAt=one,one.t end
      i=i+1
     end
    end
   end
   -- At one instant: what runs by itself, the triggers, the item effects, the swings, then the rotation.
   local at,kind=slowAt,1
   if lateHead<=lateTail and lateAt[lateHead]<at then at,kind=lateAt[lateHead],2 end
   if evAt<at then at,kind=evAt,3 end
   if mhNext<at then at,kind=mhNext,4 end
   if ohNext<at then at,kind=ohNext,5 end
   if lookAt<at or lookAt==at and kind==1 and slowKind==1 then at,kind=lookAt,6 end
   if cloudAt<=at then X.pulse(min(at,duration)) end
   if at>duration then return end
   if yieldFrame then
    steps=steps+1
    if steps%16==0 then yieldFrame() end
   end
   t=at
   local back=stops and (t>=pauseAt and t<pauseEnd and pauseEnd or holds and castUntil>t and castUntil)
   if kind==4 then
    if back then mhNext=back
    else
     -- The rotation can still press something before the swing leaves (attack.go). What starts the swings again keeps this one.
     stir(false)
     if mhNext<=t then
      mhLast,mhNext=t,floor((t+mhSpeed/haste())*1e6+.5)/1e6
      if not replaced() then
       local s=R["mh hit"]*MUL%MOD;R["mh hit"]=s
       swing(s/MOD)
      end
      if stirred~=t and not K then stir(true) end -- a tank does not look after his own swings (gcd.go, ReactToEvent)
     end
    end
   elseif kind==5 then
    if back then ohNext=back
    else
     ohNext=floor((t+ohSpeed/haste())*1e6+.5)/1e6
     local s=R["oh hit"]*MUL%MOD;R["oh hit"]=s
     offHand(s/MOD)
     if stirred~=t then stir(true) end
    end
   elseif kind==6 then
    if back then lookAt=back else look() end
   elseif kind==2 then lateEvent()
   elseif kind==3 then
    eventsMoved=true
    ev.fn(ev)
    if ev.t==evAt then ev.t=huge end -- a handler that did not move its event is done with it
   else slowEvent(slowKind) end
   if thenCount>0 then after() end
  end
 end
 end

 ------------------------------------------------------------------------------
 -- A new fight. Two functions: Lua gives a function sixty outer variables at most.
 ------------------------------------------------------------------------------
 local function clearCombat()
  phys=c.flatPhysical
  buffAP,buffCrit,buffAgiCrit,rare.spellCrit,rare.hit,rare.expertise,rare.pen,rare.spellHit,rare.sp=0,0,0,0,0,0,0,0,0
  if rare.formed then rare.formed() end
  rare.mark,rare.markUntil=0,0
  buffHaste=1
  rare.minor,rare.major,rare.item,rare.tortureEnd,rare.tortureStacks=0,0,0,0,0
  stats=stats+1;armorUntil=-1
  watch,extraHits,cloudAt=false,c.extra,huge
  for i=#events,1,-1 do spare[#spare+1]=events[i];events[i]=nil end
  eventsMoved=true
  for _,b in pairs(buffs) do b.stacks=0;b.ev=nil end
  for _,w in pairs(wounds) do w.left,w.bank,w.ev=0,0,nil end
  clearItems()
  lateHead,lateTail,thenCount=1,0,0
  rare.grantAt=-1
  rare.windReady,rare.chiliReady,bloodFuryUntil,berserkingUntil,brightUntil,jujuUntil=0,0,0,0,0,0
  woundNext,woundLeft,woundBank,rendNext,rendUntil=huge,0,0,huge,0
  sunders,rare.sundersBefore,rare.sunderAt,rare.sunderUntil=0,0,-9,0
  rare.rampAt=c.sunder and 0 or huge
  angerNext=c.angry and 5 or huge
 end
 -- The pull. Before it: Berserker Rage at -4.5 s, for Arms the Battle Stance at -4, Bloodrage and Battle Shout at
 -- -3, Reckless Swings at -1.5, then Intercept or Charge at -0.9 (the prepull of the three lists).
 local arms=c.style=="arms" or solo
 -- Below level 60: a Charge opens the fight, Battle Shout is still there from the one before, and Bloodrage as often as it comes back.
 local function clearSolo()
  rage=min(maxRage,c.chargeRage)
  btAt,wwAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,potAt,zerkAt=0,0,0,0,0,0,0,0,0,0,0
  bloodAt,bloodNext,bloodLeft=roll("bloodrage")<c.bloodShare and 0 or huge,huge,0
  swingsAt,charges,chargesUntil=0,0,0
  shoutUntil=not c.raidShout and c.shout>0 and 177 or 0
  if shoutUntil>0 then buffAP=buffAP+c.shout end
 end
 -- A tank: Bloodrage at -6 s, Battle Shout at -5, Retaliation at -1.5 in Battle Stance, then his own (his list's prepull).
 local function clearGuard()
  local low=c.level<60
  rage=low and 0 or K.pull()
  btAt=c.slams and 0 or huge -- as above: with the talent and no shield, it is always ready and never goes
  wwAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,potAt,zerkAt=0,0,0,0,0,0,0,0,0,0
  bloodAt,bloodNext,bloodLeft=c.bloodCD-6,0,5
  if low then bloodAt,bloodNext,bloodLeft=roll("bloodrage")<c.bloodShare and 0 or huge,huge,0 end -- one fight after the other, as above
  swingsAt,charges,chargesUntil=0,0,0
  shoutUntil=c.raidShout and 0 or 175
  if not c.raidShout then buffAP=buffAP+c.shout end
 end
 local function clearRage()
  if solo then clearSolo();return elseif K then clearGuard();return end
  rage=min(maxRage,50+c.berserkRage)
  if arms then rage=min(rage,keep) end
  rage=min(maxRage,rage+10*c.bloodrage)-c.price[11551]
  rage=min(maxRage,rage+2*c.bloodrage)
  if arms then rage=min(maxRage,rage+c.chargeRage) else rage=rage-10 end
  wwAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,potAt=0,0,0,0,0,0,0,0,0
  -- The lists wait for the main technique before a lesser one. The reference drops that question without the talent.
  btAt=known[arms and 21553 or 23894] and 0 or huge
  zerkAt,bloodAt,bloodNext,bloodLeft=25.5,c.bloodCD-3,0,8
  swingsAt,charges,chargesUntil=0,0,0
  if known[1329555] then
   swingsAt,charges,chargesUntil=13.5,4,6.5
  end
  shoutUntil=c.raidShout and 0 or 177
  if not c.raidShout then buffAP=buffAP+c.shout end
 end
 local function clearClocks()
  t,gcdUntil,castUntil,rare.thrown=0,0,0,0
  form=K and 2 or arms and 1 or 3
  battle,berserk,berserkFrom,auraAt=form==1,form==3,-9,huge
  if berserk then buffCrit,rare.spellCrit=buffCrit+3,rare.spellCrit+3 end
  opFrom,opUntil,wishUntil,reckUntil,flurryUntil,flurryLeft,sweeps,sweepUntil=0,0,0,0,0,0,0,0
  pressing,nextSwing,pressAt,pressReady=nil,nil,0,0
  queued,queueAt,queuedOn,holding,looking=nil,0,-1,nil,false
  reactedAt,reaction,lookAt=-1,.25,0
  rare.eventLook=nil
  mhNext,mhLast,ohNext=ARRIVAL,-9,dual and ohSpeed/2 or huge
  clearUses()
  slowMoved,rare.begun=true,true
 end
 X=E.Extras(c,{
  roll=roll,schedule=schedule,spell=spell,buff=buff,apply=apply,targets=targets,gain=function() end,record=record,
  parried=front and c.creature and function() avoided(true) end,
  now=function() return t end,left=function() return duration-t end,
  missed=function(u) if spellStats~=stats then spellTable() end return u<spellMiss end,
  critical=function(u) if spellStats~=stats then spellTable() end return u<spellCrit end,
  special=function(...) return special(c.itemTable,...) end,
  flat=function(n) phys=phys+n end,
  pierce=function(n) rare.pen=rare.pen+n;armorUntil=-1 end,
  bare=function() if armorUntil<0 then setArmor() end return rare.bare end,
  move=function(ev,at) ev.t=snap(at);eventsMoved=true end,
  power=function(n) rare.sp=rare.sp+(n or 0);return rare.sp end,
  totem=function() end,juju=function(at) jujuUntil=at end,
  -- Throwing an explosive takes a moment and loses the attack kept for the next swing. Until then he avoids no blow (Foe.lua, busy).
  gcd=function(at)
   if at then gcdUntil,lookAt,rare.thrown=at,at,at;nextSwing,pressing=nil,nil;pressReady=max(pressReady,at) end
   return t<STILL and huge or gcdUntil
  end,
  restart=function(at)
   local from,h=at or t,haste()
   mhNext=snap(from+mhSpeed/h)
   if dual then ohNext=snap(from+ohSpeed/h/2) end
  end,
  cloud=function(at) cloudAt=at end,
  watch=function(on) watch=on end,listen=function() extraHits=true end,
 })
 if K then
  D.stand(c,K,{roll=roll,schedule=schedule,gain=function(n) gain(n) end,record=record,targets=targets,special=special,spell=spell,power=power,landed=landed,hears=hears,
   now=function() return t end,rage=function() return rage end,sunders=function() return sunders end,
   weapon=function(name) return weapon(mhLow,mhSpan,mhSpeed,name) end,
   flat=function() return phys end,
   armor=function() if armorUntil<0 then setArmor() end return armor end,force=function() return force end,thorn=function() return thorn end,
   slam=function(at) if at then btAt=at end return btAt end,
   missed=function(u) if spellStats~=stats then spellTable() end return u<spellMiss end,
   moved=function() eventsMoved=true end})
 end
 -- The tests follow a fight through E.trace: press(t, technique, done, rage before, rage after), done being false when
 -- it waits for the end of a cooldown, and rage(t, gained, rage).
 local trace=E.trace
 if trace then
  for id,play_ in pairs(press) do press[id]=function() local at,before=t,rage;local done=play_();trace.press(at,id,done,before,rage);return done end end
  local plain=gain
  gain=function(n,made) plain(n,made);trace.rage(t,n,rage) end
 end
 -- Techniques of the weapon that the run to the boss still keeps out of reach at the first look.
 local far=K and {} or {23894,21553,11585,20662,11574,7373,11597}
 -- Slam is cast: the first swing leaves while he still runs, and only what is instant can follow it.
 local function stands() slamAt=0 end
 return function()
  R=c.rng
  duration=c.duration+(c.durationVariation>0 and (roll("duration")*2-1)*c.durationVariation or 0)
  lowAt=duration*c.lowFrom
  clearCombat();clearRage();clearClocks();X.clear()
  if c.meet then c.meet() end
  if K then K.begin() end
  if c.blackthorne then schedule(duration*.75,function() apply({crit=6},1) end) end
  for id,n in pairs(c.price) do cost[id]=n end
  strength()
  for i=1,#far do cost[far[i]]=huge end
  spearAt,slamAt=1,1
  slowClock();if slowAt<=0 then slowEvent(slowKind) end
  slowClock();if slowAt<=0 then slowEvent(slowKind) end
  if pauseAt>0 or pauseEnd<=0 then look() end
  if thenCount>0 then after() end
  for i=1,#far do cost[far[i]]=c.price[far[i]] end
  strength()
  spearAt,slamAt=0,0
  if solo and c.slam>0 then slamAt=1;schedule(STILL,stands) end
  if K then mhNext=snap(roll("first swing")*reaction) end -- the boss is there: he strikes with his first reaction (attack.go)
  play()
  if K then K.over() end
  return duration
 end
end
