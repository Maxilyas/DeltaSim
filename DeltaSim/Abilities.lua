-- One fight of a Rogue, at any level, from behind or in front. The rotation is Rotation.lua, unusual effects are in Extras.lua.
-- A technique keeps the number of its last rank everywhere, whatever the rank that this character has learned (c.rank): one that he
-- has not learned is not in c.known, and the fight goes on without it.
-- E.NewFight prepares a profile once and returns the function that plays a fight. Everything a fight reads often
-- is a local of that function: plain Lua reaches a local or an upvalue about five times faster than a field.
-- What a profile decides (weapons, talents, listeners) is settled there, what a fight changes starts in `begin`.
-- File names in the comments are those of the reference, github.com/wowsims/forever.
local E,D=DeltaSimEngine,DeltaSimData
local min,max,floor,ceil,huge=math.min,math.max,math.floor,math.ceil,math.huge
local MOD,MUL=E.MOD,E.MUL
local snap=E.snap
local finish={[11198]=true,[11275]=true,[1325758]=true,[11300]=true,[6774]=true}
local discounted={[11281]=true,[11294]=true,[16511]=true,[14278]=true,[1241584]=true,[11300]=true,[1325758]=true}
-- WoWSims checks non-reactive major cooldowns (including Thistle Tea) at a GCD-ready look.
local off={[20572]=true,[14177]=true,[1259799]=true,[1259812]=true,[14183]=true,[-1]=true}
local unseen={[6774]=true,[13877]=true,[13750]=true,[14185]=true,[1857]=true} -- keep Stealth
E.offGCD=off
E.finishers=finish
function E.setupAbilities(c,p,val)
 local T,o,low=p.talents or {},p.options or {},(p.level or 60)<60
 local function v(k,i) return val(k,i or 1,T[k]) end
 c.talents=T;c.primaryMult=p.primaryMult or 1
 c.evisCP=o.evisCP;c.ruptureMode=o.ruptureMode
 c.backstab=o.backstab;c.stealth=o.stealth;c.ambush=o.ambush;c.expose=o.expose;c.prioSlice=o.prioSlice
 c.ambushVanish=o.ambushVanish;c.ambushGhost=o.ambushGhost
 -- Facing the target (p.target.front), as who fights alone: it parries and blocks, Backstab and Ambush cannot be placed (backstab.go,
 -- ambush.go), and a Vanish would end the fight. Who opens from stealth has come from behind: it turns to him once he has struck.
 c.front=p.target and p.target.front
 c.parries=c.front and p.target.strikes~=false and DeltaSimGrowth.parry(p,(p.target.level or 63)-(p.level or 60)) or nil
 -- Alone, who vanishes loses the creature. In front of one that somebody else holds, Dirty Deeds still finds its throat.
 if c.front and (p.target.strikes~=false or (T.DirtyDeeds or 0)==0) or c.rank("Vanish")==0 then c.useVanishGarrote=false end
 if c.front then c.backstab,c.ambushVanish,c.ambushGhost=nil,nil,nil end
 if low then
  local daggers=c.mh.type=="Dagger" and c.dw and c.oh.type=="Dagger"
  T={}
  for key,n in pairs(c.talents) do
   -- Ghostly Strike opens the way to a Garrote: from the front it takes both points of Dirty Deeds, and the list leaves it out
   -- without them. It is then as if he did not have it: Hemorrhage would wait for that Garrote. Mutilate takes two daggers.
   if not (key=="GhostlyStrike" and c.front and (c.talents.DirtyDeeds or 0)<2 or key=="Mutilate" and not daggers) then T[key]=n end
  end
  c.talents=T
  -- A habit chosen for level 60 that this level cannot follow would hold the whole list: what he has not learned is not one, nor is
  -- Slice and Dice before everything for who does not play it.
  if c.rank("Backstab")==0 then c.backstab=nil end
  if c.rank("ExposeArmor")==0 then c.expose=nil end
  if c.rank("Ambush")==0 then c.ambush,c.ambushVanish,c.ambushGhost=nil,nil,nil end
  if c.sndRank==0 then c.useSnD=false end
  if not c.useSnD then c.prioSlice=nil end
 end
 c.hemo=T.Hemorrhage;c.ghost=T.GhostlyStrike;c.mark=T.DeathMark;c.premed=T.Premeditation
 -- What comes back in two minutes or more, talents, powers of a people and worn pieces: who fights one creature after the other
 -- seldom has it. options.cooldowns says whether it is played. Below level 60, in front of the target, it is not unless he says so.
 local long=o.cooldowns
 if long==nil then long=not (low and c.front) end
 c.long=long
 if not long then
  c.hasBF,c.hasAR,c.hasCB,c.premed,c.bloodFury,c.berserking=false,false,false,nil,false,false
  for i=#c.onUse,1,-1 do if (c.onUse[i].def.cd or 0)>=120 then table.remove(c.onUse,i) end end
 end
 -- The list keeps the powers that are left for Slice and Dice or Death Mark: a fight without either would never use them.
 c.openly=low and not c.useSnD and not c.mark
 c.boot=v("BootKnife")/100;c.initiative=v("Initiative")/100;c.opportunity=1+v("Opportunity")/100
 c.armorIgnore=c.armorIgnore+v("SerratedBlades")/100
 c.rupMult=1+v("SerratedBlades",2)/100
 c.rupExtra=v("BloodSplatter")/1000
 c.garroteDur=(c.garroteDur or 0)+v("BloodSplatter",2)/1000
 c.garroteCost=c.garroteCost+v("DirtyDeeds")
 c.vanishCD=c.vanishCD+v("Elusiveness")/1000
 c.markMult=1+v("CoupDeGrace",2)/100
 -- The list keeps Eviscerate for a bleeding target when he has Serrated Blades, and gives Rupture to who has Blood Splatter or
 -- Hemorrhage. On the way to level 60 many have the first without the others, or no Rupture yet: five points would wait for ever.
 -- And a bleeding of 16 s beside Death Mark takes more points than a short fight gives: 2 to 6 % less damage in 20 s in this engine
 -- from level 45 on, as much either way around 35 s, more beyond.
 if low and (c.rank("Rupture")==0 or c.ruptureMode==nil and not T.FlawlessExecution and (T.DeathMark and c.duration<35
  or T.SerratedBlades and not (T.BloodSplatter or T.Hemorrhage))) then c.ruptureMode=2 end
 -- The ceiling of Death Mark reads the critical chance that the sheet of the character shows, the stone of his main hand included and not the
 -- one of the other hand (death_mark.go).
 c.markCrit=p.crit or 0
 local stone=p.stones and p.stones[17]
 local stats=stone and DeltaSimCatalog.consumes[stone].stats
 c.markCrit=c.markCrit-(stats and stats.crit or 0)
 -- The ranks that he has learned. A talent gives the first one of its own technique.
 local rank=c.rank
 c.bsRank=o.backstabRank9 and 9 or rank("Backstab")
 c.ambushRank,c.rupRank,c.exposeRank=rank("Ambush"),rank("Rupture"),rank("ExposeArmor")
 c.mutiRank,c.markRank=T.Mutilate and max(1,rank("Mutilate")),T.DeathMark and max(1,rank("DeathMark"))
 c.bsCrit=v("PuncturingWounds");c.bsCP=v("PuncturingWounds",2)/100;c.mutiCrit=v("PuncturingWounds",3)
 c.ambushCrit=v("ImprovedAmbush")
 c.maxEnergy=c.maxEnergy*(p.race=="Gnome" and 1.05 or 1)
 -- What Eureka! takes off a cost: the reference keeps the half points (spell.go, ApplyCostModifiers), level 60 rounds them down.
 c.whole=low and function(n) return n end or floor
 c.wind=p.buffs and p.buffs.windfuryTotem
 c.gust=c.wind and DeltaSimProfiles.part(p,"windfuryTotem","gust",246) -- the attack power of the blow that it adds
 c.chili=p.consumes and p.consumes[12217]
 c.potion=p.potion
 E.prepareExtras(c,p)
 c.tea=p.consumes and p.consumes[7676]
 local dagger=c.mh.type=="Dagger"
 c.known={[13877]=c.hasBF,[13750]=c.hasAR,[20572]=c.bloodFury,[14177]=c.hasCB,[1259799]=long and p.race=="NightElf",[1259812]=long and p.race=="Gnome",
  [1329549]=c.shankKnown,[14183]=c.premed,[14278]=c.ghost,[14185]=long and T.Preparation,[16511]=c.hemo,[1241584]=T.Mutilate,
  [11269]=dagger and c.ambushRank>0,[11281]=dagger and c.bsRank>0,[1325758]=c.mark,[11275]=c.rupRank>0,[11300]=c.evisRank>0,
  [11294]=c.ssRank>0,[6774]=c.sndRank>0,[11198]=c.exposeRank>0,[11290]=c.garroteRank>0,[1857]=c.useVanishGarrote,
  [7676]=c.tea,[-1]=c.potion}
 local R=D.ranks
 -- What a rank costs. One that he does not have costs like the last one: a set can still make it cheaper.
 local function cost(name,n) local list=R[name].cost;return n and list[n] or list[#list] end
 c.costs={[11269]=cost("Ambush",c.ambushRank),[11290]=c.garroteCost,[11281]=cost("Backstab",c.bsRank),[1241584]=cost("Mutilate",c.mutiRank),
  [16511]=R.Hemorrhage.cost[1]+v("EfficientStrikes"),[14278]=R.GhostlyStrike.cost[1],[11198]=cost("ExposeArmor",c.exposeRank)+v("ImprovedExposeArmor"),
  [1325758]=cost("DeathMark",c.markRank),[11275]=cost("Rupture",c.rupRank),[11300]=c.evisCost,[11294]=c.ssCost,[6774]=c.sndCost,[13877]=c.bfCost,[1329549]=c.shankCost}
 -- What the text of Death Mark says of its ceiling, so many points and so many more for each combo point. Those of its first
 -- ranks, and how far apart two Eviscerates of one rank are: RogueRanks.lua.
 c.markCap=low and c.markRank and R.DeathMark.cap[c.markRank] or {156,245}
 c.evisSpread=low and R.Eviscerate.spread[c.evisRank] or R.Eviscerate.e[1].var
 c.exposeArmor=c.exposeRank>0 and -5*R.ExposeArmor.e[1].ppr[c.exposeRank] or 0 -- five points, as the reference (expose_armor.go)
 c.mutiPoints=c.mutiRank and R.MutilateTriggered.e[1][({1,3,4})[c.mutiRank]] -- each hand
 for _,mod in ipairs(c.mods) do
  for _,spell in ipairs(mod.spells) do
   if spell=="Backstab" and mod.kind=="crit" then c.bsCrit=c.bsCrit+mod.value end
   if mod.kind=="cost" and (spell=="Rupture" or spell=="DeathMark") then
    local id=spell=="Rupture" and 11275 or 1325758
    c.costs[id]=max(0,c.costs[id]+mod.value)
   end
   if spell=="Rupture" and mod.kind=="dot" then c.rupMult=c.rupMult*(1+mod.value/100) end
   if mod.kind=="headRush" then c.headRush=mod.value elseif mod.kind=="flaw" then c.flaw=mod.value/100 end
  end
 end
end

function E.NewFight(c)
 local record=c.record
 local known,costs=c.known,c.costs
 local R -- the streams of the running fight (Engine.lua)
 local function roll(name) local s=R[name]*MUL%MOD;R[name]=s;return s/MOD end

 ------------------------------------------------------------------------------
 -- What the profile decides
 ------------------------------------------------------------------------------
 local mhT,ohT,dual=c.mhTable,c.ohTable,c.dw
 local mhLow,mhSpan,mhSpeed,mhNorm=c.mh.min,c.mh.max-c.mh.min,c.mh.speed,c.mhNorm
 local ohSpeed,ohMult=dual and c.oh.speed,c.ohMult
 local baseAP,maxEnergy=c.ap,c.maxEnergy
 local poisonMH,poisonOH=c.mhPoison,c.ohPoison
 local venomChance,wind,chili,magicTaken=c.venomChance,c.wind,c.chili,c.magicTaken
 local hackMH,hackOH,hackChance=c.mhExtraAttacks,c.ohExtraAttacks,c.hsExtraChance
 local uses=c.onUse
 -- Targets: the main one, and the others inside their window. A pause stops the character's own attacks.
 local enc=c.encounter
 local crowd=enc.count and enc.count>=2 and min(8,floor(enc.count)) or 1
 local crowdFrom,crowdTo=enc.addStart or 0,enc.addEnd or huge
 local pauseAt=enc.pauseAt or huge
 local pauseEnd=enc.pauseAt and enc.pauseAt+(enc.pauseLen or 0) or huge

 ------------------------------------------------------------------------------
 -- What a fight changes
 ------------------------------------------------------------------------------
 local t,duration,energy,regen,cp,poised,coldBlood,stealth,savedMH,savedOH,cost
 local mhNext,ohNext,tickNext,dpNext,garroteNext -- clocks
 local gcdUntil,sndUntil,bfUntil,arUntil,venomUntil,bloodFuryUntil,berserkUntil,totemUntil,jujuUntil
 local dpUntil,dpStacks,garroteUntil,hemoUntil,ghostUntil,markUntil,ruptureUntil,exposeUntil,bootUntil,eluneUntil,eurekaUntil
 local shankReady,bfReady,arReady,cbReady,vanishReady,ruthReady,bloodFuryReady,berserkReady,hackReady,markReady,ghostReady
 local prepReady,premedReady,sealReady,windReady,chiliReady,teaReady,potReady,eurekaReady,eluneReady
 local markCP,stored,itemsAt,cloudAt
 local flawed,rushReady -- Bonescythe Armor: a sure critical strike waits, when the next one can give energy
 local front -- he faces the target, for one who has opened from stealth: from then on
 local buffAP,buffCrit,buffAgiCrit,buffSpellCrit,buffHit,buffExpertise,buffArmorPen,buffHaste,buffSpellHit,bonusSP,flat
 local minorDebuff,majorDebuff,armorDebuff,tortureEnd,tortureStacks
 local bareArmor -- what is left of the target's armor before the character's own penetration
 -- When the rotation looks again: a time, a cooldown, or an amount of energy.
 local recheck,cooldownAt,needEnergy
 -- `watch`: an on-use effect counts hits. `extraHits`: something in Extras.lua hears every hit.
 local watch,extraHits
 -- Cached values. `stats` changes with every buff: each attack keeps its table for one value of it.
 local stats,armor,armorUntil=0
 local spellStats,spellMiss,spellCrit,spellTop
 -- Slow clocks: the earliest of everything but swings, item effects and energy. Found again when one moves.
 local slowAt,slowKind,slowWins,slowMoved
 -- Timed events of item effects (buff ends, damage over time, ramps) in a short list: { t, fn }.
 local events,spare,eventsMoved={},{},false
 local landed,X -- defined below

 local function targets(at)
  if crowd==1 or at<crowdFrom or at>=crowdTo then return 1 end
  return crowd
 end
 -- A handler keeps its event by moving its time. An event at `huge` leaves the list and is used again.
 local function schedule(at,fn,data)
  local ev=spare[#spare]
  if ev then spare[#spare]=nil else ev={} end
  ev.t,ev.fn,ev.data=snap(at),fn,data
  events[#events+1]=ev;eventsMoved=true
  return ev
 end
 local function gain(n)
  energy=energy+n
  if energy>maxEnergy then energy=maxEnergy end
 end
 local function points(n)
  cp=cp+n
  if cp>5 then cp=5 end
 end

 ------------------------------------------------------------------------------
 -- Speed, power and tables
 ------------------------------------------------------------------------------
 local haste
 do
  local base,snd,bf=c.baseHaste,c.sndHaste,c.bfHaste
  haste=function()
   local h=base*buffHaste
   if berserkUntil>t then h=h*1.1 end
   if sndUntil>t then h=h*snd end
   if bfUntil>t then h=h*bf end
   return h
  end
 end
 -- A haste change scales what is left of each swing by old / new speed (attack.go UpdateSwingTimers).
 local function rescale(old,new)
  if new==old then return end
  local f=old/new
  if mhNext>t then mhNext=snap(t+(mhNext-t)*f) end
  if dual and ohNext>t then ohNext=snap(t+(ohNext-t)*f) end
 end
 -- The creature in front of him strikes back every two seconds: a blow that he parries brings his next swing sooner.
 if c.parries then
  local function struckBack(ev)
   ev.t=snap(t+2)
   if roll("foe hit")<c.parries and mhNext>t then mhNext=snap(t+DeltaSimGrowth.sooner(mhNext-t,mhSpeed/haste())) end
  end
  c.meet=function() schedule(roll("foe start")*2,struckBack) end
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
 -- Crit chance against the boss of a melee hit with `bonus` extra crit points, on the hand's table (spell_result.go).
 -- Crit from Agility is never suppressed; all other crit counts as aura crit, suppressed up to 1.8 points.
 local sheetCrit,agiCrit,auraSupp=c.sheetCrit,c.agiCrit,c.auraCritSupp
 local function meleeCrit(tbl,bonus)
  local pct=sheetCrit+buffCrit+bonus
  local aura=max(0,min(auraSupp,(pct-agiCrit-buffAgiCrit)/100))
  return pct/100-(tbl.critSupp+aura)
 end
 -- Yellow special: miss > dodge, then a separate crit chance of what lands (spell_outcome.go). One draw serves
 -- both: once landed, it is uniform above the misses and dodges, and its top share is the crit chance.
 -- Spells the game files flag "no active defense" cannot be dodged. `sure` is Cold Blood.
 -- From the front, what the target parries counts with the dodges. blocks: a blow of the weapon that it blocks lands whole and
 -- cannot be critical (OutcomeMeleeWeaponSpecialHitAndCrit). Eviscerate and the effects of items roll that apart.
 local function special(tbl,bonus,canCrit,noDefense,blocks)
  local seen,miss,land,room,top
  return function(u,sure)
   if seen~=stats then
    seen=stats
    miss=max(0,tbl.miss-tbl.hit-buffHit/100)
    land=noDefense and miss or miss+max(0,tbl.dodge-tbl.expertise-buffExpertise/100)
    if front and not noDefense then land=land+max(0,tbl.parry-tbl.expertise-buffExpertise/100) end
    room=1-land
    if front and blocks and not noDefense then room=room-tbl.block end
    top=canCrit==false and 2 or 1-room*min(1,meleeCrit(tbl,bonus))
   end
   if u<miss then return "miss" elseif u<land then return "dodge" end
   if u>=top or sure and canCrit~=false and u>=1-room*min(1,meleeCrit(tbl,bonus+100)) then return "crits" end
   return "hits"
  end
 end
 -- Damage multiplier of the target's armor until `armorUntil` (spell_resistances.go). In each category only the
 -- strongest debuff counts (debuffs_auto_gen.go); item debuffs of no category add.
 local function setArmor()
  local major,till=c.majorArmor,huge
  if exposeUntil>t then major=max(c.exposeArmor,major);till=exposeUntil end
  if c.sunder then
   -- One application every 1.5 s from the pull.
   local stacks=t<6 and min(5,floor(t/1.5)+1) or 5
   major=max(major,450*stacks)
   if stacks<5 then till=min(till,stacks*1.5) end
  end
  local reduction=c.armorReduction+max(c.minorArmor,minorDebuff)+max(major,majorDebuff)+armorDebuff
  local a=max(0,c.targetArmor-reduction)
  bareArmor=a
  a=a*(1-c.armorIgnore)
  a=max(0,a-c.armorPen-buffArmorPen)
  armor,armorUntil=max(E.mech.minArmorMult,1-a/(a+c.armorConstant)),till
 end
 -- A harmful spell: a miss chance, then a separate crit chance of what lands. One draw, as above.
 local function spellTable()
  spellStats=stats
  spellMiss=max(0,c.spellMissBase-c.spellHit-(buffHit+buffSpellHit)/100)
  spellCrit=c.spellCrit+buffSpellCrit/100
  spellTop=1-(1-spellMiss)*spellCrit
 end
 -- physical: a spell of the melee school, which rolls the same way and meets the armor instead.
 local function spell(r,base,u,always,noCrit,physical)
  if spellStats~=stats then spellTable() end
  if not always and u<spellMiss then r.miss=r.miss+1;return false end
  if physical then
   if t>=armorUntil then setArmor() end
   base=base*armor
  else base=base*magicTaken end
  if not noCrit and u>=(always and 1-spellCrit or spellTop) then
   r.crits=r.crits+1;r.dmg=r.dmg+base*1.5
  else r.hits=r.hits+1;r.dmg=r.dmg+base end
  return true
 end
 ------------------------------------------------------------------------------
 -- Stat buffs of item effects
 ------------------------------------------------------------------------------
 -- Adds (k = 1) or removes (k = -1) a buff's stats. Strength and Agility each give one attack power;
 -- Agility gives crit too, which the boss never suppresses.
 local function apply(st,k)
  local old,primary=haste(),c.primaryMult
  if st.sp then bonusSP=bonusSP+k*st.sp end
  if st.oilPower then bonusSP=bonusSP+k*st.oilPower end
  if st.spellHit then buffSpellHit=buffSpellHit+k*st.spellHit end
  if st.phys then flat=flat+st.phys*k end
  local agi=st.agi or 0
  buffAP=buffAP+k*((st.ap or 0)+((st.str or 0)+agi)*primary)
  local crit=agi*primary*c.critPerAgi
  buffCrit=buffCrit+k*((st.crit or 0)+crit)
  buffAgiCrit=buffAgiCrit+k*crit
  buffSpellCrit=buffSpellCrit+k*(st.crit or 0)
  buffHit=buffHit+k*(st.hit or 0)
  buffExpertise=buffExpertise+k*(st.expertise or 0)
  buffArmorPen=buffArmorPen+k*(st.armorPen or 0)
  stats=stats+1;armorUntil=-1
  if st.haste then
   buffHaste=buffHaste*(1+st.haste/100)^k
   rescale(old,haste())
  end
 end
 -- Puts up (or refreshes) a timed stat buff; stacking buffs add a stack up to their maximum.
 local buffs={}
 local function fade(ev)
  local b=ev.data
  apply(b.stats,-b.stacks)
  b.stacks=0;b.ev=nil;ev.t=huge
 end
 local function buff(key,st,dur,most)
  local b=buffs[key]
  if not b then b={stacks=0};buffs[key]=b end
  if b.stacks==0 or most and most>1 and b.stacks<most then
   apply(st,1);b.stacks=b.stacks+1
  end
  if b.ev then b.ev.t=snap(t+dur);eventsMoved=true
  else b.stats=st;b.ev=schedule(t+dur,fade,b) end
 end

 ------------------------------------------------------------------------------
 -- Damage shared by every attack
 ------------------------------------------------------------------------------
 local flurryLog,made=record("Blade Flurry"),E.Made((c.encounter or {}).level)
 -- Blade Flurry copies one landed melee hit, white or special, onto the next target (talents_combat.go).
 -- Identical armor there, no recursion into poisons, combo points or other triggers. The wound that a weapon opens is a
 -- melee hit too; the other effects of items and periodic damage are not.
 local function flurry(dmg)
  if bfUntil>t and targets(t)>1 then flurryLog.hits=flurryLog.hits+1;flurryLog.dmg=flurryLog.dmg+dmg*made end
 end
 local mark
 do
  local most,each=c.markCap[1],c.markCap[2]
  mark=function(dmg,bleed)
   local n=markCP
   local cap=(most+each*n+0.04*n*power())*(1+(c.markCrit+buffCrit)/100)*c.markMult*1.5
   if stored<cap then stored=min(cap,stored+dmg*.12*n*c.markMult*(bleed and 2 or 1)) end
  end
 end
 local hits
 local ticks=c.hears.ticks -- who hears the ticks of any damage over time
 -- One kind of white attack: a hand's swing, or the extra main-hand attack an effect grants. It returns the
 -- function that plays one, given its roll. Miss > dodge > glance > hit > crit. In front, a parry comes after the dodge and a
 -- block before the critical strikes: it takes the room of a plain hit.
 -- Off-hand damage is halved, then Dual Wield Specialization applies (attack.go).
 local gift=c.gift
 local function attack(label,main,src,from)
  local r=record(label)
  local tbl=main and mhT or ohT
  local w=main and c.mh or c.oh
  local low,span,speed=w.min,w.max-w.min,w.speed
  local bonus=main and c.mhCritBonus or c.ohCritBonus
  local half,mult=main and 1 or .5,main and 1 or ohMult
  local glanceLow,glanceSpan=tbl.glanceMin,tbl.glanceMax-tbl.glanceMin
  local damageRoll,glanceRoll=src.." damage",src.." glance"
  local list=main and c.hears.mhWhite or c.hears.ohWhite
  local missed=main and c.hears.mhMiss or c.hears.ohMiss
  local seen,miss,dodge,glance,top
  return function(u)
   r.casts=r.casts+1
   if seen~=stats then
    seen=stats
    miss=max(0,tbl.miss+E.mech.dualWieldMissPenalty*(dual and 1 or 0)-tbl.hit-buffHit/100)
    dodge=miss+max(0,tbl.dodge-tbl.expertise-buffExpertise/100)
    if front then dodge=dodge+max(0,tbl.parry-tbl.expertise-buffExpertise/100) end
    glance=dodge+tbl.glance
    -- Crits take the top of the roll: a change of hit chance never turns one into another outcome.
    top=1-meleeCrit(tbl,bonus)
    if front then top=max(top,glance+tbl.block) end
   end
   if u<miss then
    r.miss=r.miss+1
    if missed[1] then hits(main,missed,from) end
    return
   elseif u<dodge then r.dodge=r.dodge+1;return end
   local s=R[damageRoll]*MUL%MOD;R[damageRoll]=s
   local ap=baseAP+buffAP
   if bloodFuryUntil>t then ap=ap*1.1 end
   local dmg=low+s/MOD*span+ap/14*speed
   if jujuUntil>t then dmg=dmg/1.03 end
   -- The character's own flat damage takes the attacker's modifiers. What the target takes more (Gift of Arthas) lands
   -- after them, before armor (spell_result.go, CalcDamage).
   if t>=armorUntil then setArmor() end
   dmg=((dmg*half+flat)*mult+gift)*armor
   if u<glance then
    r.glance=r.glance+1
    s=R[glanceRoll]*MUL%MOD;R[glanceRoll]=s
    dmg=dmg*(glanceLow+s/MOD*glanceSpan)
   elseif u>=top then r.crits=r.crits+1;dmg=dmg*2
   else r.hits=r.hits+1 end
   if bfUntil>t then flurry(dmg) end
   if markUntil>t then mark(dmg) end
   r.dmg=r.dmg+dmg
   landed(main,false,list,from)
  end
 end

 ------------------------------------------------------------------------------
 -- Procs of a landed melee hit
 ------------------------------------------------------------------------------
 local ipChance,dpChance=c.ipChance,c.dpChance
 local instantPoison,deadlyPoison,deadlyTick
 do
 local instantLog,deadlyLog=record("Instant Poison"),record("Deadly Poison")
 -- Poisons proc off landed melee hits of the hand carrying them (poisons.go, procs.go). What is left of the
 -- triggering roll decides the outcome (Engine.lua).
 instantPoison=function(u,main)
  local r=instantLog
  r.casts=r.casts+1
  if spellStats~=stats then spellTable() end
  if u<spellMiss then r.miss=r.miss+1;return end
  if c.cenarius then X.poison() end
  local name=main and "poison damage mh" or "poison damage oh"
  local s=R[name]*MUL%MOD;R[name]=s
  local dmg=((main and c.mhPoisonBase or c.ohPoisonBase)+D.measured.instantPoisonAp*power())*(1+c.ipVar*(s/MOD-0.5))*c.ipMult*c.natureTaken
  if venomUntil>t then dmg=dmg*c.venomIP end
  if u>=spellTop then r.crits=r.crits+1;dmg=dmg*1.5 else r.hits=r.hits+1 end
  r.dmg=r.dmg+dmg
 end
 -- Each landed application refreshes the duration and adds a stack; the 3 s tick grid stays (poisons.go).
 deadlyPoison=function(u)
  local r=deadlyLog
  r.casts=r.casts+1
  if spellStats~=stats then spellTable() end
  if u<spellMiss then r.miss=r.miss+1;return end
  if c.cenarius then X.poison() end
  r.hits=r.hits+1
  if dpUntil>t then dpStacks=min(c.dpMaxStack,dpStacks+1)
  else dpStacks=1;dpNext=snap(t+c.dpPeriod);slowMoved=true end
  dpUntil=snap(t+c.dpDur)
 end
 deadlyTick=function()
  local dmg=dpStacks*(c.dpTick+D.measured.deadlyPoisonApPerTickStack*power())*c.dpMult*c.natureTaken*(venomUntil>t and c.venomDP or 1)
  if spellStats~=stats then spellTable() end
  if c.dpTickCrit and roll("deadly tick")<spellCrit then dmg=dmg*1.5 end
  deadlyLog.ticks=deadlyLog.ticks+1;deadlyLog.dmg=deadlyLog.dmg+dmg
  deadlyLog.stacks=(deadlyLog.stacks or 0)+dpStacks
  if ticks[1] then hits(true,ticks) end
 end
 end
 -- Every item effect that listens to this hit (Engine.lua sorts them by kind of hit). `from` is the proc whose
 -- swing this is, which never hears its own swing (ExtraAttackProc). `white`: a swing of the main hand, from which the
 -- wound of a weapon rolls what the weapon carries once more.
 hits=function(main,list,from,white)
  for i=1,#list do
   local l=list[i]
   local pr=l.pr
   if pr~=from then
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
 local ohYellow=hears.ohSpecial
 do
 local hack=hackChance>0 and attack("Extra Attack: Hack and Slash",true,"hack")
 local chiliLog,windLog=chili and record("Dragonbreath Chili"),wind and record("Windfury Totem")
 local windRoll=special(mhT,c.mhCritBonus,nil,nil,true)
 local function windfury(u)
  local r=windLog
  windReady=snap(t+.1);r.casts=r.casts+1
  local result=windRoll(u)
  r[result]=r[result]+1
  if result=="hits" or result=="crits" then
   local base=weapon(mhLow,mhSpan,mhSpeed,"wind damage")
   if t>=armorUntil then setArmor() end
   local dmg=(base+c.gust/14*mhSpeed+flat+gift)*armor
   if result=="crits" then dmg=dmg*2 end
   r.dmg=r.dmg+dmg
   -- A main-hand special for Blade Flurry, but Death Mark's store leaves it out (death_mark.go).
   if bfUntil>t then flurry(dmg) end
   -- Item effects that hear white hits count this strike too.
   landed(true,true,hears.mhCounted,nil,true)
  end
 end
 local function breath(u)
  chiliReady=t+10
  local r=chiliLog
  r.casts=r.casts+1
  if spellStats~=stats then spellTable() end
  -- The breath is a cone: every other target rolls its own hit and crit, on a second stream.
  local dmg=65*magicTaken
  for j=1,targets(t) do
   if j>1 then u=roll("chili adds") end
   if u<spellMiss then r.miss=r.miss+1
   elseif u>=spellTop then r.crits=r.crits+1;r.dmg=r.dmg+dmg*1.5
   else r.hits=r.hits+1;r.dmg=r.dmg+dmg end
  end
 end
 -- The poison on that hand, Hack and Slash's extra swing, the items, then the raid.
 -- quiet: a blow that is not a hit for everybody (aura_helpers.go, canProcFrom). The caller gives the list that hears it.
 --   "dot"    Garrote and Rupture as they are applied: no damage yet. The poison and what the weapon carries roll, most
 --            trinkets do not (Flame Lash 0 in 133, counted over twelve reference fights).
 --   "bare"   Expose Armor: no damage at all.
 --   "mark"   Death Mark, which also carries Suppress Weapon Procs: no poison either (0 in 151).
 --   "wound"  what a weapon's wound wakes up after a white swing of the main hand: only what this weapon carries.
 landed=function(main,yellow,list,from,noWind,quiet)
  if watch and not quiet then X.landed(yellow) end
  if quiet~="mark" then
   local kind=poisonOH
   if main then kind=poisonMH end
   if kind then
    local name=main and "poison mh" or "poison oh"
    local s=R[name]*MUL%MOD;R[name]=s
    local u=s/MOD
    local venom=venomUntil>t and venomChance or 0
    if totemUntil>t then venom=venom+.30 end
    if kind=="DP" then
     local chance=dpChance+venom
     if u<chance then deadlyPoison(u/chance) end
    elseif kind=="IP" then
     local chance=ipChance+venom
     if u<chance then instantPoison(u/chance,main) end
    elseif u<.10 then
     local r=record("Instant Toxin")
     r.casts=r.casts+1
     spell(r,19+12*roll(main and "poison damage mh" or "poison damage oh"),u/.10)
    end
   end
  end
  if (main and hackMH or not main and hackOH) and quiet~="wound" then
   local u=roll(main and "hack mh" or "hack oh")
   if u<hackChance and t>=hackReady then
    hackReady=snap(t+c.hsICD)
    hack(u/hackChance)
   end
  end
  if list[1] then hits(main,list,from,main and not yellow) end
  if quiet~="wound" then
   if extraHits and quiet~="bare" then X.hits(main,yellow,quiet) end
   if not quiet then
    if c.holyGloves then X.gloves() end
    if chili then
     local s=R.chili*MUL%MOD;R.chili=s
     if s/MOD<.05 and t>=chiliReady then breath(s/MOD/.05) end
    end
   end
  end
  if wind and not noWind and (main or yellow) then
   local s=R.wind*MUL%MOD;R.wind=s
   if s/MOD<.20 and t>=windReady then windfury(s/MOD/.20) end
  end
 end
 end

 ------------------------------------------------------------------------------
 -- Item effects: pr.fire(u, main) plays one trigger
 ------------------------------------------------------------------------------
 local debuffs,dots={},{}
 do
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
  armorDebuff,minorDebuff,majorDebuff=total,minor,major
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
 -- by a weapon is a strike of the main hand (shared_utils.go, weaponProcStrikeMask): Hack and Slash's daggers help it,
 -- Blade Flurry copies it, and after a white swing of that hand it rolls what the hand carries once more, poison
 -- included. The other effects do none of that. None of them takes the flat damage of the character's own blows.
 local wounds=E.wounds
 local function damageEffect(pr,def,r)
  local direct=def.min and def.max and def.max>0
  local low,span=def.min or 0,(def.max or 0)-(def.min or 0)
  local family=def.family and def.family==c.family and def.multiplier
  local physical=def.school=="Physical"
  local damageRoll,tickRoll=pr.id.." damage",pr.id.." tick"
  local always,canCrit,torture,power=def.alwaysHits,def.canCrit,def.torture,def.power
  -- plain: no defense type in the game's files. It lands without a roll and crits at the class's base chance alone, zero here.
  local fatal,steady,share=wounds.fatal[def.spell],wounds.steady[def.spell] or def.plain,wounds.meets[def.spell]
  local thrown=wounds.thrown[def.spell]
  local strike=pr.hand and physical and not thrown
  local bonus=strike and c.mhCritBonus or -c.stoneCrit
  local outcome=not def.magic and special(strike and mhT or c.itemTable,bonus,canCrit,always or thrown)
  local wears=def.wears and wearing(pr.key,def.wears)
  local dot=def.dot
  local d=dot and (dots[pr.key] or {untilT=0})
  if d then dots[pr.key]=d end
  local base=dot and dot.tick*(def.magic and magicTaken or 1)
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
     if physical then if t>=armorUntil then setArmor() end;dmg=(dmg+c.gift)*armor else dmg=dmg*magicTaken end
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
    r.dmg=r.dmg+base*(not steady and roll(others.." tick")<spellCrit and 1.5 or 1)
   end
   ev.t=snap(t+dot.period)
   if ev.t>ev.one.untilT+1e-9 then ev.t=huge;ev.one.ev=nil end
  end
  local function tick(ev)
   local dmg=base
   if not steady then
    if def.magic then
     if spellStats~=stats then spellTable() end
     if roll(tickRoll)<spellCrit then dmg=dmg*1.5 end
    elseif roll(tickRoll)<meleeCrit(mhT,bonus) then dmg=dmg*2 end
   end
   -- Bleeds ignore armor, all but a few.
   if share then
    if t>=armorUntil then setArmor() end
    dmg=dmg/(1+share*(1-armor)/armor)
   end
   r.ticks=r.ticks+1
   r.dmg=r.dmg+dmg
   if physical and markUntil>t then mark(dmg) end
   if strike and ticks[1] then hits(true,ticks) end
   ev.t=snap(t+dot.period)
   if ev.t>d.untilT+1e-9 then ev.t=huge;d.ev=nil end
  end
  return function(u,_,white)
   local result="hits"
   r.casts=r.casts+1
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
    if power then dmg=dmg+power*(c.sp+bonusSP) end
    if torture then dmg=dmg+(tortureEnd>t and tortureStacks or 0) end
    if outcome then
     -- A blow that always lands can still be critical.
     if always then if u>=1-meleeCrit(mhT,bonus) then result="crits" end else result=outcome(u) end
     if physical then
      if t>=armorUntil then setArmor() end
      -- Deeper wounds under a quarter of the target's health, the last quarter of the fight.
      if fatal and t>=duration*.75 then dmg=dmg*fatal end
      dmg=(dmg+c.gift)*armor
     else dmg=dmg*magicTaken end
     if result=="crits" then dmg=dmg*2 end
    else
     if spellStats~=stats then spellTable() end
     if not always and u<spellMiss then result="miss"
     elseif canCrit and u>=(always and 1-spellCrit or spellTop) then result="crits";dmg=dmg*1.5 end
     dmg=dmg*magicTaken
    end
    r[result]=r[result]+1
    if torture and result=="hits" then
     tortureStacks=min(def.stacks,1+(tortureEnd>t and tortureStacks or 0))
     tortureEnd=t+def.dur
    end
    if result~="miss" and result~="dodge" then
     r.dmg=r.dmg+dmg
     if strike and bfUntil>t then flurry(dmg) end
     if physical and markUntil>t then mark(dmg) end
    end
   elseif outcome then result=outcome(u)
   elseif not always then
    if spellStats~=stats then spellTable() end
    if u<spellMiss then result="miss" end
   end
   -- Damage over time lands with its blow, or rolls for itself without one.
   if result=="miss" or result=="dodge" then
    if not direct then r[result]=r[result]+1 end
    return
   end
   if wears then wears() end
   -- A new application ends the old one: the ticks start again (dot.go, Apply).
   if d then
    d.untilT=snap(t+dot.dur)
    if d.ev then d.ev.t=snap(t+dot.period);eventsMoved=true else d.ev=schedule(t+dot.period,tick) end
   end
   if strike and white then landed(true,true,hears.mhOwn,nil,true,"wound") end
  end
 end
 -- Rumination: the strike with the hand's weapon, on the special table (items_weapons.go).
 local function strikeEffect(pr,r)
  local mhRoll,ohRoll=special(mhT,c.mhCritBonus,nil,nil,true),dual and special(ohT,c.ohCritBonus,nil,nil,true)
  local damageRoll=pr.id.." damage"
  return function(u,main)
   r.casts=r.casts+1
   local result=(main and mhRoll or ohRoll)(u)
   r[result]=r[result]+1
   if result=="miss" or result=="dodge" then return end
   local w=main and c.mh or c.oh
   local dmg=weapon(w.min,w.max-w.min,w.speed,damageRoll)
   if main then dmg=dmg+flat else dmg=(dmg*.5+flat)*ohMult end
   if t>=armorUntil then setArmor() end
   dmg=(dmg+gift)*armor
   if result=="crits" then dmg=dmg*2 end
   if bfUntil>t then flurry(dmg) end
   if markUntil>t then mark(dmg) end
   r.dmg=r.dmg+dmg
   landed(main,true,main and hears.mhSpecial or ohYellow,pr)
  end
 end
 local function effect(pr)
  local def,kind=pr.def,pr.def.kind
  local r=record(pr.label)
  if kind=="whelp" then return function() r.casts=r.casts+1;X.summon(13049,15,r) end
  elseif kind=="extra" then
   local swing=attack("Extra Attack: "..pr.label,true,pr.id,pr)
   local count,again=def.count or 1,pr.id.." hit"
   return function(u)
    swing(u)
    for _=2,count do swing(roll(again)) end
   end
  elseif kind=="damage" then return damageEffect(pr,def,r)
  elseif kind=="buff" then
   local key,st,dur,most=pr.key,def.versusDemon and c.mob==2 and {ap=120} or def.stats,def.dur,def.stacks
   local function begins() buff(key,st,dur,most);r.casts=r.casts+1 end
   -- 10 ms after the blow (aura_helpers.go, TriggerImmediately): what the same instant still brings, Windfury Totem's
   -- strike or a technique, is without it. Felstriker alone starts with the blow, and lasts these 10 ms more.
   return def.now and begins or function() schedule(t+.01,begins) end
  elseif kind=="energy" then
   local function fills() gain(def.amount);r.casts=r.casts+1 end
   if not def.period then return function() schedule(t+.01,fills) end end
   -- A little every second: another one starts it again.
   local d={untilT=0}
   dots[pr.key]=d
   local function drip(ev)
    gain(def.amount);r.ticks=r.ticks+1
    ev.t=snap(t+def.period)
    if ev.t>d.untilT+1e-9 then ev.t=huge;d.ev=nil end
   end
   return function()
    r.casts=r.casts+1;d.untilT=snap(t+def.dur)
    if d.ev then d.ev.t=snap(t+def.period);eventsMoved=true else d.ev=schedule(t+def.period,drip) end
   end
  elseif kind=="armor" then
   local wears=wearing(pr.key,def)
   local strike=pr.hand and wounds.strikes[def.spell] and special(mhT,c.mhCritBonus,false)
   return function(u,_,white)
    local result=strike and strike(u)
    if result=="miss" or result=="dodge" then r[result]=r[result]+1;return end
    wears();r.casts=r.casts+1
    if strike and white then landed(true,true,hears.mhOwn,nil,true,"wound") end
   end
  elseif kind=="strike" then return strikeEffect(pr,r) end
  return function() end
 end
 for _,pr in ipairs(c.procs) do
  local fire,enemy=effect(pr),pr.def.enemyChance
  pr.fire=enemy and function(u,main) if u<enemy then fire(u/enemy,main) end end or fire
 end
 end

 ------------------------------------------------------------------------------
 -- Abilities
 ------------------------------------------------------------------------------
 local poisedReduction=c.poisedReduction
 local function price(id)
  local n=costs[id] or 0
  if bootUntil>t and finish[id] then n=n-10 end
  if poised then n=n-poisedReduction end
  if eurekaUntil>t and discounted[id] then n=c.whole(n*.9) end
  return n>0 and n or 0
 end
 -- A regen change grants the part of the tick elapsed so far and restarts the 100 ms grid (energy.go).
 local function regenChanged()
  local elapsed=.1-(tickNext-t)
  if elapsed>1e-9 and elapsed<.1 then gain(regen*elapsed/.1) end
  tickNext=snap(t+.1)
 end
 local function bleeding() return hemoUntil>t and 1.4 or 1 end
 -- A technique whose cooldown ends within 0.4 s is kept for that moment, and nothing below it in the list goes before
 -- (spell_queueing.go, MaxSpellQueueWindow): `kept` tells the pass to stop there.
 local able,cast,kept={},{},false
 local held -- the second of a sequence, while it waits for its cooldown
 local waited=-1 -- until when the last one was kept
 do
 -- One spell the character knows: ready() is when its cooldown ends, play(paid) what it does once paid for.
 local function spellbook(id,ready,play,allowed)
  if not known[id] then return end
  local base,free,ends,cheaper,quiet=costs[id] or 0,off[id],finish[id],discounted[id],off[id] or unseen[id]
  local function can()
   local at=ready and ready() or 0
   if at>t+.4 or not free and t<gcdUntil or ends and cp<1 or allowed and not allowed() then return false end
   local n=base
   if ends and bootUntil>t then n=n-10 end
   if poised then n=n-poisedReduction end
   if cheaper and eurekaUntil>t then n=c.whole(n*.9) end
   if n<0 then n=0 end
   cost=n
   if energy>=n then
    kept=at>t
    if kept then waited=at end
    return not kept
   end
   if n<needEnergy then needEnergy=n end
   return false
  end
  able[id]=can
  cast[id]=function()
   if not can() then return kept end
   if stealth and not quiet then
    stealth=false
    if c.front then front=true;stats=stats+1 end
    if savedMH then
     mhNext,ohNext=max(t,savedMH),max(t,savedOH)
     savedMH,savedOH=nil,nil
    end
   end
   play(cost)
   return true
  end
 end
 -- Pays with energy, using Poised if it is up. A finisher also spends Boot Knife's discount.
 local function pay(n) energy=energy-n;poised=false end
 local function lock(seconds) gcdUntil=snap(t+seconds);slowMoved=true end
 local function seal()
  if c.sealFate>0 and roll("seal fate")<c.sealFate and t>=sealReady then points(1);sealReady=t+.5 end
 end
 -- Relentless Strikes and Ruthlessness, after a finisher lands (rogue.go ApplyFinisher).
 local function finisher(n)
  cp=0
  if c.relentless>0 and roll("relentless")<c.relentless*n then gain(D.measured.relentlessStrikesEnergy) end
  if c.ruthlessness>0 and roll("ruthlessness")<c.ruthlessness and t>=ruthReady then
   ruthReady=snap(t+c.ruthICD);points(1)
  end
 end
 local function deal(r,dmg)
  if bfUntil>t then flurry(dmg) end
  if markUntil>t then mark(dmg) end
  r.dmg=r.dmg+dmg
 end
 -- Bonescythe Armor (item_sets.go): 5 energy for a critical Sinister Strike, Backstab or Hemorrhage, twice a second at
 -- most. `strike`: one of these three, that a revealed flaw makes critical.
 local function rushes() gain(c.headRush) end
 local function rush()
  if c.headRush and t>=rushReady then rushReady=snap(t+.5);schedule(t+.01,rushes) end
 end
 -- The record of a main-hand technique and the function that rolls one cast.
 local function technique(name,src,bonus,canCrit,noDefense,cold,strike,blocks)
  local r=record(name)
  local outcome=special(mhT,bonus,canCrit,noDefense,blocks)
  local hitRoll=src.." hit"
  return r,function()
   r.casts=r.casts+1
   local s=R[hitRoll]*MUL%MOD;R[hitRoll]=s
   local result=outcome(s/MOD,cold and coldBlood or strike and flawed)
   if strike then flawed=false end
   r[result]=r[result]+1
   return result
  end
 end
 do
  local r,try=technique("Sinister Strike","sinister",c.mhCritBonus+c.ssCritBonus,nil,nil,true,true,true)
  local points0,ssMult,critMult,refund=D.ranks.SinisterStrike.e[1][c.ssRank],c.ssMult,c.ssCritMult,c.ssRefund
  spellbook(11294,nil,function(paid)
   energy=energy-paid;poised=false
   gcdUntil=snap(t+1);slowMoved=true
   local result=try()
   if result=="miss" or result=="dodge" then gain(paid*refund);return end
   coldBlood=false
   local dmg=(points0+weapon(mhLow,mhSpan,mhNorm,"sinister damage")+flat)*ssMult
   if eurekaUntil>t then dmg=dmg*1.1 end
   if t>=armorUntil then setArmor() end
   dmg=(dmg+gift)*armor
   if result=="crits" then dmg=dmg*critMult;seal();rush() end
   if bfUntil>t then flurry(dmg) end
   if markUntil>t then mark(dmg) end
   r.dmg=r.dmg+dmg
   points(1)
   landed(true,true,hears.mhSpecial)
  end)
 end
 do
  local r,try=technique("Eviscerate","eviscerate",c.mhCritBonus+c.evisCritBonus,nil,nil,true)
  local e=D.ranks.Eviscerate.e[1]
  local b,spread,per,scale=e[c.evisRank],c.evisSpread,e.ppr[c.evisRank],D.measured.eviscerateApPerCP
  spellbook(11300,nil,function(paid)
   local n=cp
   pay(paid);bootUntil=-1
   lock(1)
   local result=try()
   if result=="miss" or result=="dodge" then gain(paid*c.evisRefund);return end
   coldBlood=false
   -- The roll spreads the base points alone; per-point damage and attack power add on top (eviscerate.go).
   local base=b+b*spread*(roll("eviscerate damage")-0.5)+per*n+scale*n*power()
   local dmg=(base+flat)*c.evisMult
   if eurekaUntil>t then dmg=dmg*1.1 end
   if t>=armorUntil then setArmor() end
   dmg=(dmg+gift)*armor
   if result=="crits" then dmg=dmg*2 end
   deal(r,dmg)
   if c.flaw and roll("flaw")<c.flaw*n then flawed=true end
   finisher(n)
   landed(true,true,hears.mhSpecial)
  end)
 end
 -- Shank: half the off hand's damage, gives energy. It cannot miss or be dodged (OutcomeMeleeSpecialCritOnly). Without an
 -- off hand it is never cast, but the list still finds it known and ready, and keeps Preparation.
 if c.shankRank==0 then spellbook(1329549,nil,function() end,function() return false end)
 else
  local r,w=record("Shank"),c.oh
  local bonus,mult=c.ohCritBonus+c.shankCritBonus,c.shankWeapon*ohMult*c.shankMult
  spellbook(1329549,function() return shankReady end,function(paid)
   pay(paid);lock(1)
   shankReady=snap(t+c.shankCD)
   if c.hasVenom then venomUntil=snap(t+c.venomDur) end
   r.casts=r.casts+1
   local crit=roll("shank hit")<meleeCrit(ohT,bonus)
   local base=weapon(w.min,w.max-w.min,w.speed,"shank damage")
   if t>=armorUntil then setArmor() end
   local dmg=(mult*(base*.5+flat)+gift)*armor
   if crit then dmg=dmg*2;r.crits=r.crits+1 else r.hits=r.hits+1 end
   deal(r,dmg)
   gain(c.shankEnergy)
   if c.boot>0 and roll("boot knife")<c.boot then points(2);bootUntil=t+10 end
   -- A weapon that counts hits hears Shank from the main hand (Items.lua, torture).
   ohYellow=hears.shank
   landed(false,true,ohYellow)
   ohYellow=hears.ohSpecial
  end)
 end
 do
  local r=record("Slice and Dice")
  spellbook(6774,nil,function(paid)
   local n=cp
   pay(paid);bootUntil=-1
   lock(1)
   r.casts=r.casts+1
   local old=haste()
   sndUntil=snap(t+(c.sndBase+3*n)*c.sndDurationMult)
   finisher(n)
   rescale(old,haste())
  end)
 end
 local function simple(id,name,ready,play)
  if not known[id] then return end
  local r=record(name)
  spellbook(id,ready,function(paid) play(paid);r.casts=r.casts+1 end)
 end
 simple(13877,"Blade Flurry",function() return bfReady end,function(paid)
  pay(paid);lock(1)
  bfReady=snap(t+c.bfCD)
  local old=haste()
  bfUntil=snap(t+c.bfDur)
  rescale(old,haste())
 end)
 simple(13750,"Adrenaline Rush",function() return arReady end,function()
  lock(1)
  arReady=snap(t+c.arCD)
  regenChanged()
  regen=regen+c.arRegen
  arUntil=snap(t+c.arDur)
 end)
 -- Orc: +10% attack power for 15 s every 2 minutes, off the GCD (racials.go).
 simple(20572,"Blood Fury",function() return bloodFuryReady end,function() bloodFuryReady,bloodFuryUntil=snap(t+120),snap(t+15) end)
 simple(14177,"Cold Blood",function() return cbReady end,function() cbReady=snap(t+c.cbCD);coldBlood=true end)
 local elune={crit=10}
 simple(1259799,"Elune's Light",function() return eluneReady end,function() eluneReady,eluneUntil=t+180,t+15;buff("elune",elune,15,1) end)
 simple(1259812,"Eureka!",function() return eurekaReady end,function() eurekaReady,eurekaUntil=t+120,t+8 end)
 simple(14183,"Premeditation",function() return premedReady end,function() points(2);premedReady=t+120 end)
 simple(14185,"Preparation",function() return prepReady end,function()
  lock(1);prepReady=t+600
  cbReady,vanishReady,premedReady,ghostReady,shankReady,bfReady,arReady=0,0,0,0,0,0,0
 end)
 simple(7676,"Thistle Tea",function() return teaReady end,function() teaReady=t+300;gain(100) end)
 -- Vanish is a major cooldown: the reference presses it at a look with the global cooldown ready, where
 -- a Garrote the Ghostly Strike window allows goes first. Pressed during the global cooldown, it was
 -- spent for nothing and the spare Vanish was missing when a Ghostly Strike was dodged.
 if known[1857] then
  local r=record("Vanish")
  spellbook(1857,function() return vanishReady end,function()
   savedMH,savedOH=mhNext,ohNext;mhNext,ohNext=huge,huge
   stealth=true;vanishReady=t+c.vanishCD;r.casts=r.casts+1
  end,function() return not stealth end)
 end
 if c.potion then
  local r,st=record(c.potion.name),c.potion.stats
  local bonus={ap=st.ap,agi=st.agi,str=st.str,crit=st.crit,haste=st.speed}
  spellbook(-1,function() return potReady end,function()
   potReady=t+(c.potion.cd or 120)
   buff("potion",bonus,c.potion.duration or 30,1)
   r.casts=r.casts+1
   X.drink(r)
  end)
 end
 -- What asks for stealth asks for the back of the target too.
 local function hidden(anywhere) return (stealth or ghostUntil>t) and (anywhere or not front) end
 local function opens() if c.initiative>0 and roll("initiative")<c.initiative then points(1) end end
 -- Garrote lands as a main-hand special (garrote.go): poisons and weapon procs can follow.
 if known[11290] then
  local r,try=technique("Garrote","Garrote",c.mhCritBonus,false,true)
  spellbook(11290,nil,function(paid)
   pay(paid);lock(1);ghostUntil=-1
   local result=try()
   if result=="miss" then gain(paid*.8);return end
   garroteUntil=snap(t+c.garroteDur);garroteNext=snap(t+c.garrotePeriod);slowMoved=true
   points(1);opens()
   landed(true,true,hears.bled,nil,nil,"dot")
  end,c.front and c.talents.DirtyDeeds and function() return hidden(true) end or hidden) -- Dirty Deeds: from the front too (garrote.go)
 end
 -- Rupture, Expose Armor and Death Mark all land as main-hand specials (rupture.go, death_mark.go).
 -- Death Mark alone carries Suppress Weapon Procs in the spell data. A trinket that listens to Expose Armor hears no
 -- damage over time in it, unlike the two others.
 local function debuffFinisher(id,name,noDefense,ready,play)
  if not known[id] then return end
  local r,try=technique(name,name,c.mhCritBonus,false,noDefense)
  local list,quiet=hears.bled,"dot"
  if id==1325758 then list,quiet=hears.marked,"mark" elseif id==11198 then list,quiet=hears.bared,"bare" end
  spellbook(id,ready,function(paid)
   pay(paid);bootUntil=-1
   lock(1)
   if ready then markReady=t+10 end
   local result=try()
   if result=="miss" or result=="dodge" then gain(paid*.8);return end
   local n=cp
   finisher(n)
   play(n,r)
   landed(true,true,list,nil,nil,quiet)
  end)
 end
 -- A bleeding ends with its last tick, and what ends at an instant goes before the rest of it, the oldest first (aura.go,
 -- advance; dot.go, OnExpire): Death Mark still takes the last tick of a bleeding that ends with it.
 local wound -- the next tick of Rupture
 debuffFinisher(11275,"Rupture",false,nil,function(n,r)
  local e,rank=D.ranks.Rupture.e[1],c.rupRank
  ruptureUntil=snap(t+6+2*n+c.rupExtra)
  local expires=ruptureUntil
  wound=schedule(t+2,function(ev)
   local dmg=(e[rank]+e.ppr[rank]*n+power()*.01*min(3,n)*1.175)*c.rupMult*bleeding()
   if roll("rupture tick")<meleeCrit(mhT,0) then dmg=dmg*2 end
   r.dmg=r.dmg+dmg;r.ticks=r.ticks+1
   if markUntil>t or markUntil==t and expires==t then mark(dmg,true) end
   if ticks[1] then hits(true,ticks) end
   if snap(t+2)<=expires then ev.t=snap(t+2) else wound=nil end
  end)
 end)
 debuffFinisher(1325758,"Death Mark",true,function() return markReady end,function(n,r)
  markUntil=snap(t+6);markCP=n;stored=0
  schedule(t+6,function()
   if wound and wound.t==t and ruptureUntil==t then
    local ev=wound
    ev.fn(ev);ev.t=huge
   end
   r.dmg=r.dmg+stored;r.ticks=r.ticks+1
   if ticks[1] and stored>0 then hits(true,ticks) end
  end)
 end)
 debuffFinisher(11198,"Expose Armor",false,nil,function(n)
  exposeUntil=snap(t+30);armorUntil=-1
  if n==5 then points(c.talents.ImprovedExposeArmor or 0) end
 end)
 if known[1241584] then
  local r,try=technique("Mutilate","Mutilate",c.mhCritBonus,false)
  local mh,oh,points0=c.mh,c.oh or c.mh,c.mutiPoints
  spellbook(1241584,nil,function(paid)
   pay(paid);lock(1)
   local result=try()
   if result=="miss" or result=="dodge" then gain(paid*.8);return end
   r.hits=r.hits-1 -- each hand counts its own hit
   points(2)
   local mult=c.opportunity*(dpUntil>t and 1.5 or 1)*(eurekaUntil>t and 1.1 or 1)
   for k=1,2 do
    local main=k==1
    local w=main and mh or oh
    local crit=roll(main and "mutilate mh hit" or "mutilate oh hit")<min(1,meleeCrit(main and mhT or ohT,(main and c.mhCritBonus or c.ohCritBonus)+c.mutiCrit+(coldBlood and 100 or 0)))*(front and 1-(main and mhT or ohT).block or 1)
    local base=points0+weapon(w.min,w.max-w.min,1.7,main and "mutilate mh damage" or "mutilate oh damage")*(main and 1 or .5)
    if t>=armorUntil then setArmor() end
    local dmg=((base+flat)*mult*(main and 1 or ohMult)+gift)*armor
    if crit then dmg=dmg*c.ssCritMult;r.crits=r.crits+1;seal() else r.hits=r.hits+1 end
    deal(r,dmg)
    landed(main,true,main and hears.mhSpecial or hears.ohSpecial,nil,not main)
   end
   coldBlood=false
  end)
 end
 -- The other strikes of the main hand. base(damage) turns the weapon's damage, with the character's flat bonus, into
 -- the technique's.
 local function yellow(id,name,bonus,ready,base,allowed,noDefense,cold)
  if not known[id] then return end
  local ambush,strike,damageRoll=id==11269,id==11281 or id==16511,name.." damage"
  local r,try=technique(name,name,bonus,nil,noDefense,cold,strike,true)
  spellbook(id,ready,function(paid)
   pay(paid);lock(1)
   if ready then ghostReady=t+20 end
   if ambush then ghostUntil=-1 end
   local result=try()
   if result=="miss" or result=="dodge" then gain(paid*.8);return end
   local dmg=base(weapon(mhLow,mhSpan,mhNorm,damageRoll)+flat)
   if cold then coldBlood=false end
   if not ambush and eurekaUntil>t then dmg=dmg*1.1 end
   if t>=armorUntil then setArmor() end
   dmg=(dmg+gift)*armor
   if result=="crits" then
    dmg=dmg*(ambush and 2 or c.ssCritMult);seal()
    if strike then rush() end
   end
   deal(r,dmg)
   points(1)
   landed(true,true,hears.mhSpecial,nil,ambush)
  end,allowed)
 end
 local dagger=c.mh.type=="Dagger"
 yellow(16511,"Hemorrhage",c.mhCritBonus,nil,function(d) hemoUntil=snap(t+15);return d*(dagger and 2.1 or 1.45) end)
 yellow(14278,"Ghostly Strike",c.mhCritBonus,function() return ghostReady end,function(d) ghostUntil=snap(t+7);return d*(dagger and 1.8 or 1.25) end)
 yellow(11281,"Backstab",c.mhCritBonus+c.bsCrit,nil,function(d)
  d=(d+D.ranks.Backstab.e[1][c.bsRank])*1.5*c.opportunity
  if c.bsCP>0 and roll("puncturing")<c.bsCP then points(1) end
  return d
 end,nil,nil,true)
 yellow(11269,"Ambush",c.mhCritBonus+c.ambushCrit,nil,function(d)
  opens()
  return (d+D.ranks.Ambush.e[1][c.ambushRank])*2.5*c.opportunity
 end,hidden,true,true)
 end
 local function garroteTick()
  local dmg=(c.garroteTick+D.measured.garroteApPerTick*power())*c.opportunity*bleeding() -- bleeds ignore armor
  if c.garroteTickCrit and roll("garrote tick")<meleeCrit(mhT,0) then dmg=dmg*2 end
  local r=record("Garrote")
  r.ticks=r.ticks+1
  if markUntil>t or markUntil==t and garroteUntil==t then mark(dmg,true) end
  r.dmg=r.dmg+dmg
  if ticks[1] then hits(true,ticks) end
 end

 ------------------------------------------------------------------------------
 -- Cooldowns outside the rotation: worn items, racials, consumables
 ------------------------------------------------------------------------------
 local shared={} -- the cooldown a category of items shares
 -- When item u can be used. One that gives energy waits until none would be lost.
 local function readyAt(u,ignoreEnergy)
  local def=u.def
  if def.energy and not ignoreEnergy and maxEnergy-energy<def.energy then return huge end
  local at=u.ready
  if def.category and def.category~=0 then at=max(at,shared[def.category] or 0) end
  return at
 end
 local useItems
 do
 -- An on-use item: its buff, its own cooldown and the cooldown its category shares (shared_utils.go OnUseCast).
 local function useItem(u)
  local def=u.def
  u.ready=snap(t+def.cd)
  if def.category and def.category~=0 then shared[def.category]=snap(t+(def.categoryCd or 0)) end
  local r=u.log
  r.casts=r.casts+1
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
 useItems=function()
  for i=1,#uses do
   local u=uses[i]
   if readyAt(u)<=t then useItem(u) end
  end
  itemsAt=huge
  for i=1,#uses do itemsAt=min(itemsAt,readyAt(uses[i],true)) end
 end
 end
 local berserkLog=c.berserking and record("Berserking")
 -- busy: the global cooldown runs. The reference then presses none of them, except an explosive (major_cooldown.go).
 local function cooldowns(busy)
  if c.extraCD and X.cooldowns(busy) then return true end
  if busy then return end
  -- Troll: +10% attack speed for 15 s every 3 minutes, off the GCD.
  if berserkLog and berserkReady<=t then
   local old=haste()
   berserkReady,berserkUntil=snap(t+180),snap(t+15);slowMoved=true
   rescale(old,haste())
   berserkLog.casts=berserkLog.casts+1
  end
  if t>=itemsAt then useItems() end
  local flurryCast=cast[13877]
  if flurryCast and not c.bloodFury and flurryCast() then return true end
 end

 ------------------------------------------------------------------------------
 -- The rotation
 ------------------------------------------------------------------------------
 local look
 do
 -- Two techniques in a row (apl_actions_sequences.go). The first one starts it whatever the second costs: short of energy, the
 -- second is lost. One whose cooldown is about to end is waited for, and nothing goes between the two.
 local function sequence(a,b)
  if not able[a]() then return kept end
  cast[a]()
  if able[b]() then cast[b]() elseif kept then held=b end
  kept=false
  return true
 end
 local free,locked=DeltaSimAPL(c,cast,sequence,price,cooldowns)
 -- Nothing to wait for: the powers go at once, Adrenaline Rush when there is room for its energy.
 if c.openly then
  local function open(list)
   return function(t,en,cp,left,cold,snd,bf,_,...) return list(t,en,cp,left,cold,en<=50 and huge or snd,bf,huge,...) end
  end
  free,locked=open(free),open(locked)
 end
 -- The earliest cooldown still to come back that the rotation could use.
 local hasShank,hasVanish=c.shankRank>0,c.useVanishGarrote
 local function nextCooldown()
  local w=huge
  if hasShank and shankReady>t then w=shankReady end
  if c.hasBF and bfReady>t and bfReady<w then w=bfReady end
  if c.hasAR and arReady>t and arReady<w then w=arReady end
  if c.hasCB and cbReady>t and cbReady<w then w=cbReady end
  if hasVanish and vanishReady>t and vanishReady<w then w=vanishReady end
  if c.bloodFury and bloodFuryReady>t and bloodFuryReady<w then w=bloodFuryReady end
  if berserkLog and berserkReady>t and berserkReady<w then w=berserkReady end
  for i=1,#uses do
   local at=readyAt(uses[i])
   if at>t and at<w then w=at end
  end
  if c.ghost and ghostReady>t and ghostReady<w then w=ghostReady end
  if c.mark and markReady>t and markReady<w then w=markReady end
  if c.premed and premedReady>t and premedReady<w then w=premedReady end
  if c.potion and potReady>t and potReady<w then w=potReady end
  return w
 end
 -- After an unsuccessful pass the rotation can only change at a time boundary,
 -- at a cooldown, or when the next affordable cast/energy condition is reached.
 -- Keep APL conditions on their original event grid, including fractional energy.
 local tea,race,garroteWindow=c.tea,c.race,c.ghost or c.tea
 local restless=c.ambushGhost or c.ambushVanish
 local function plan()
  local at,target=cooldownAt,needEnergy
  if gcdUntil>t and at>gcdUntil then at=gcdUntil end
  if t<1 and at>1 then at=1 end
  if t<duration-6 and at>duration-6 then at=duration-6 end
  if tea then
   if teaReady>t and at>teaReady then at=teaReady end
   if t<duration-20 and at>duration-20 then at=duration-20 end
  end
  if c.prioSlice and sndUntil-2>t and at>sndUntil-2 then at=sndUntil-2 end
  if sndUntil>t and at>sndUntil then at=sndUntil end
  if bfUntil>t and at>bfUntil then at=bfUntil end
  if bootUntil>t and at>bootUntil then at=bootUntil end
  if ruptureUntil>t then
   if at>ruptureUntil then at=ruptureUntil end
   if ruptureUntil-5>t and at>ruptureUntil-5 then at=ruptureUntil-5 end
  end
  if markUntil>t and at>markUntil then at=markUntil end
  if ghostUntil>t and at>ghostUntil then at=ghostUntil end
  if hemoUntil>t and at>hemoUntil then at=hemoUntil end
  if c.expose and exposeUntil-16>t and at>exposeUntil-16 then at=exposeUntil-16 end
  if garroteUntil>t then
   if at>garroteUntil then at=garroteUntil end
   if garroteWindow then
    if garroteUntil-5>t and at>garroteUntil-5 then at=garroteUntil-5 end
    if garroteUntil-4>t and at>garroteUntil-4 then at=garroteUntil-4 end
   end
  end
  if hasVanish and vanishReady<=t and not stealth then
   local n=price(c.ambushVanish and 11269 or 11290)
   if n>energy and target>n then target=n end
  end
  if energy<75 and target>75 then target=75 end
  if c.hasCB and cbReady<=t and cp>=4 then
   local n=price(11300)
   if n>energy and target>n then target=n end
  end
  if eluneUntil>t and at>eluneUntil then at=eluneUntil end
  if race=="NightElf" and eluneReady>t and at>eluneReady then at=eluneReady end
  if c.extraCD then at=X.wake(at) end
  -- Pooling and combined opener conditions include strict inequalities.
  if race=="Gnome" then
   if eurekaReady>t and at>eurekaReady then at=eurekaReady end
   if eurekaUntil>t and at>eurekaUntil then at=eurekaUntil end
   if arReady-120>t and at>arReady-120 then at=arReady-120 end
   if arUntil>t and at>arUntil then at=arUntil end
   if energy<90 and target>90 then target=90 end
  end
  if restless or c.prioSlice and sndUntil-t<=2 then at=t end
  needEnergy,recheck=target,at
 end
 local dormant=not c.bloodFury and not c.berserking and race~="Gnome" and race~="NightElf" and #uses==0
 -- The APL issues an off-GCD ability and can immediately follow it with another.
 look=function()
  -- The last instant of a fight still takes a technique. What waited for its own cooldown goes a nanosecond after it
  -- (spell_queueing.go, QueueSpell), too late by then.
  if t>=duration and (t>duration or waited==t) then return end
  if c.itemsOnReady and t>=itemsAt then useItems() end
  -- A normal energy tick cannot affect this decision while all eligible abilities are locked.
  if dormant and t>0 and (gcdUntil>t or energy<10) and t<vanishReady and not (c.premed and premedReady<=t)
   and not (tea and teaReady<=t) and not (c.potion and potReady<=t) and not (c.hasCB and cbReady<=t) then
   cooldownAt=nextCooldown();slowMoved=true
   recheck=min(cooldownAt,gcdUntil>t and gcdUntil or huge,tea and teaReady or huge)
   needEnergy=gcdUntil>t and huge or 10
   return
  end
  for _=1,24 do
   needEnergy,kept=huge,false
   if held then
    if able[held]() then cast[held]() end
    if not kept then held=nil end
   end
   if kept or not (gcdUntil>t and locked or free)(t,energy,cp,duration-t,coldBlood,sndUntil,bfUntil,markUntil,exposeUntil,garroteUntil,
     ruptureUntil,hemoUntil,ghostUntil,arUntil,eluneUntil,eurekaUntil,bfReady,arReady,bloodFuryReady,eluneReady,eurekaReady,shankReady,
     cbReady,premedReady,ghostReady) or kept then
    cooldownAt=nextCooldown();slowMoved=true
    plan()
    return
   end
  end
  error("Boucle de rotation interrompue")
 end
 end

 ------------------------------------------------------------------------------
 -- The clock
 ------------------------------------------------------------------------------
 -- Kinds of events: 1 main hand, 2 off hand, 3 energy, 4 Deadly Poison, 5 Garrote, 6 global cooldown,
 -- 7 and 8 the end of a haste effect, 9 the end of Adrenaline Rush, 10 a cooldown, 11 an item effect.
 -- At one instant the last of 5, 7, 8 and 9 goes first, otherwise the first of the list.
 local function slowClock()
  local at,kind,wins=dpNext,4,false
  if garroteNext<=at then at,kind,wins=garroteNext,5,true end
  if gcdUntil>t and gcdUntil<at then at,kind,wins=gcdUntil,6,false end
  if sndUntil>t and sndUntil<=at then at,kind,wins=sndUntil,7,true end
  if bfUntil>t and bfUntil<=at then at,kind,wins=bfUntil,8,true end
  if berserkUntil>t and berserkUntil<=at then at,kind,wins=berserkUntil,8,true end
  -- A cooldown coming back wakes the rotation, as WoWSims' APL does within its 10 ms reaction time.
  if arUntil>t and arUntil<=at then at,kind,wins=arUntil,9,true end
  if cooldownAt>t and cooldownAt<at then at,kind,wins=cooldownAt,10,false end
  slowAt,slowKind,slowWins,slowMoved=at,kind,wins,false
 end
 local mainHand,offHand=attack("Main Hand",true,"mh"),dual and attack("Off Hand",false,"oh")
 local function play()
  local yieldFrame=c.yieldFrame
  local ev,evAt,steps=nil,huge,0
  while true do
   if slowMoved or t>=slowAt then slowClock() end
   local at,kind=mhNext,1
   if ohNext<at then at,kind=ohNext,2 end
   if slowAt<at or slowWins and slowAt==at then at,kind=slowAt,slowKind end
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
   if evAt<at or evAt==at and kind~=9 and kind~=7 and kind~=8 and not (kind==5 and garroteUntil==at) then at,kind=evAt,11 end
   -- Merge idle 100 ms ticks, without crossing a swing, a cost threshold or an
   -- aura boundary. A tick tied with an event keeps its original priority.
   local first=tickNext
   if first<at then
    local limit=at
    if recheck<limit then limit=recheck end
    if first<limit and energy+regen<needEnergy then
     local skip=ceil((limit-first)*10-1e-7)
     if needEnergy<huge then skip=min(skip,ceil((needEnergy-energy)/regen)-1) end
     energy=min(maxEnergy,energy+skip*regen)
     first=floor((first+skip*.1)*1e6+.5)/1e6
     tickNext=first
    end
   end
   if first<at or first==at and (kind==4 or kind==6 or kind==10) then at,kind=first,3 end
   -- Count passive pulses up to this boundary without waking the APL before a tied swing.
   if cloudAt<=at then X.pulse(min(at,duration)) end
   if at>duration then return end
   steps=steps+1
   if yieldFrame and steps%16==0 then yieldFrame() end
   if kind==7 or kind==8 then
    -- A haste aura ends: rescale the swings with it still counted.
    local old=haste()
    t=at
    rescale(old,haste())
   else t=at end
   local back=t>=pauseAt and t<pauseEnd and pauseEnd
   if kind==1 then
    if back then mhNext=back
    else
     local s=R["mh hit"]*MUL%MOD;R["mh hit"]=s
     mainHand(s/MOD)
     mhNext=floor((t+mhSpeed/haste())*1e6+.5)/1e6
    end
   elseif kind==2 then
    if back then ohNext=back
    else
     local s=R["oh hit"]*MUL%MOD;R["oh hit"]=s
     offHand(s/MOD)
     ohNext=floor((t+ohSpeed/haste())*1e6+.5)/1e6
    end
   elseif kind==3 then
    gain(regen)
    tickNext=snap(t+.1)
   elseif kind==11 then
    eventsMoved=true
    ev.fn(ev)
    if ev.t==evAt then ev.t=huge end -- a handler that did not move its event is done with it
   elseif kind==4 then
    -- A tick past the end of the poison never comes.
    if dpUntil>=t-1e-9 then deadlyTick();dpNext=snap(t+c.dpPeriod) else dpNext=huge end
    slowMoved=true
   elseif kind==5 then
    garroteTick()
    garroteNext=snap(t+c.garrotePeriod);slowMoved=true
    if garroteNext>garroteUntil+1e-9 then garroteNext=huge end
   elseif kind==9 then
    if tickNext==t then gain(regen) end
    regenChanged()
    regen=regen-c.arRegen
   end
   if not back and (t>=recheck or t>=cooldownAt or energy>=needEnergy) and garroteNext>t and (not ev or ev.t>t) then look() end
  end
 end

 ------------------------------------------------------------------------------
 -- A new fight. Two functions: Lua gives a function sixty outer variables at most.
 ------------------------------------------------------------------------------
 local function clearCombat()
  flat=c.profile.flatPhysicalDamage or 0
  buffAP,buffCrit,buffAgiCrit,buffSpellCrit,buffHit,buffExpertise,buffArmorPen,buffSpellHit,bonusSP=0,0,0,0,0,0,0,0,0
  buffHaste=1
  minorDebuff,majorDebuff,armorDebuff,tortureEnd,tortureStacks=0,0,0,0,0
  stats=stats+1;armorUntil,totemUntil,jujuUntil=-1,-1,-1
  watch,extraHits,cloudAt=false,c.extra,huge
  for i=#events,1,-1 do spare[#spare+1]=events[i];events[i]=nil end
  eventsMoved=true
  for _,b in pairs(buffs) do b.stacks=0;b.ev=nil end
  for _,d in pairs(dots) do d.ev=nil end
  for _,d in pairs(debuffs) do d.stacks=0;d.ev=nil end
  for _,pr in ipairs(c.procs) do pr.ready=0 end
  for k in pairs(shared) do shared[k]=nil end
  for i=1,#uses do uses[i].ready=0 end
  itemsAt=#uses>0 and 0 or huge
  dpUntil,dpStacks,garroteUntil,hemoUntil,ghostUntil,markUntil,ruptureUntil,exposeUntil=-1,0,-1,-1,-1,-1,-1,-1
  bootUntil,eluneUntil,eurekaUntil,sndUntil,arUntil,venomUntil,bloodFuryUntil,berserkUntil=-1,-1,-1,-1,-1,-1,-1,-1
 end
 local function clearClocks()
  t,energy,regen,cp,poised,coldBlood,savedMH,savedOH=0,maxEnergy,1,0,c.poised,false,nil,nil
  gcdUntil,shankReady,arReady,cbReady,vanishReady,ruthReady,bloodFuryReady,berserkReady,hackReady=0,0,0,0,0,0,0,0,0
  markReady,ghostReady,prepReady,premedReady,sealReady,windReady,chiliReady,teaReady,potReady,eurekaReady,eluneReady=0,0,0,0,0,0,0,0,0,0,0
  -- Prepull: Blade Flurry three seconds before the pull, the energy refilled and Poised back up by then.
  bfUntil,bfReady=-1,0
  if c.hasBF then bfUntil,bfReady=c.bfDur-3,c.bfCD-3 end
  -- attack.go: the first swings come within the reaction time, 10 ms, the off hand's half a base swing later.
  mhNext=floor(roll("first swing")*10)*.001
  ohNext=dual and mhNext+ohSpeed/2 or huge
  dpNext,garroteNext,slowMoved,cooldownAt=huge,huge,true,0
  recheck,needEnergy=0,0
  flawed,rushReady=false,0
  stealth,held,waited=c.stealth,nil,-1
  front=c.front and not stealth
 end
 X=E.Extras(c,{
  -- What a piece deals of physical damage to the marked target feeds Death Mark like his own blows (death_mark.go).
  spell=function(r,base,u,always,noCrit,physical)
   local before=r.dmg
   local landed=spell(r,base,u,always,noCrit,physical)
   if landed and physical==true and markUntil>t then mark(r.dmg-before) end
   return landed
  end,
  roll=roll,schedule=schedule,buff=buff,apply=apply,targets=targets,gain=gain,record=record,
  now=function() return t end,left=function() return duration-t end,
  missed=function(u) if spellStats~=stats then spellTable() end return u<spellMiss end,
  critical=function(u) if spellStats~=stats then spellTable() end return u<spellCrit end,
  special=function(...) return special(c.itemTable,...) end,
  flat=function(n) flat=flat+n end,
  pierce=function(n) buffArmorPen=buffArmorPen+n;armorUntil=-1 end,
  bare=function() if t>=armorUntil then setArmor() end return bareArmor end,
  move=function(ev,at) ev.t=snap(at);eventsMoved=true end,
  power=function(n) bonusSP=bonusSP+(n or 0);return bonusSP end,
  totem=function(at) totemUntil=at end,juju=function(at) jujuUntil=at end,
  gcd=function(at) if at then gcdUntil=at;slowMoved=true end return gcdUntil end,
  restart=function(at)
   local from,h=at or t,haste()
   local main,off=snap(from+mhSpeed/h),dual and snap(from+ohSpeed/h/2) or huge
   if savedMH then savedMH,savedOH=main,off else mhNext,ohNext=main,off end
  end,
  cloud=function(at) cloudAt=at end,
  watch=function(on) watch=on end,listen=function() extraHits=true end,
 })
 return function()
  R=c.rng
  duration=c.duration+(c.durationVariation>0 and (roll("duration")*2-1)*c.durationVariation or 0)
  clearCombat();clearClocks();X.clear()
  tickNext=snap(roll("first energy")*.1)
  if c.premed then
   premedReady=118;points(2)
   local r=record("Premeditation");r.casts=r.casts+1
  end
  if c.blackthorne then schedule(duration*.75,function() apply({crit=6},1) end) end
  if c.meet then c.meet() end
  if pauseAt>0 or pauseEnd<=0 then look() end
  play()
  return duration
 end
end
