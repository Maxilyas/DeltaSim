-- Separate ranged, melee, global cooldown, pet and periodic clocks.
-- D.fight prepares a profile for the engine (ManaEngine.lua, E.NewFight) and returns the function that starts a
-- fight. What a fight changes often is a local of D.fight. Appointments and attacks receive the time as `t`.
local class=DeltaSimClasses.active
if not class or class.key~="HUNTER" then return end
local D=class.combat
local min,max,huge,floor,abs=math.min,math.max,math.huge,math.floor,math.abs
-- Level 60 points of the damaging pet skills, low and high (spell data: base points, points a level up to
-- the rank's last level, spread). The catalog's base points miss Lava Breath's 0.442 a level.
local RANGE={Bite={81,99},Claw={43,59},LavaBreath={122.868,136.868},LightningBreath={86,98},DemoralizingScreech={24,42}}
local function normal(w) return w and (w.two and 3.3 or w.type=="Dagger" and 1.7) or 2.4 end
-- Melee weave: the shooting spot, the melee stop, the edge of melee, the edge of shot range, the pull.
local SPOT,CLOSE,EDGE,REACH,PULL=13.19,4.99,5,5+8-4/3,25
local POLL=.25
-- Pieces of the class that change one of his spells or his pet (sim/hunter/item_armor.go, item_sets.go, item_trinkets.go).
D.read={[16403]="arcane",[16530]="arcane",[16463]="multi",[16571]="multi",[22862]="multi",[23279]="multi",[272495]="multi",[272536]="multi",[272715]="multi",[272772]="multi",
 [18355]="collar",[226883]="claws",[278238]="effect.cheapSpells"}
DeltaSim.language.follow(function() for id,word in pairs(D.read) do DeltaSimEffectInfo.tips[id]=DeltaSim.texts["relic."..id] or DeltaSim.texts[word] or DeltaSim.text("relic."..word) end end)
function D.fight(c,f,own,k)
 local p=c.profile
 local T,O=p.talents,p.options
 local roll,record,attack,weapon,listener,at,move,due=k.roll,k.record,k.attack,k.weapon,k.listener,k.at,k.move,k.due
 local nextLook=k.look
 local dot,targets,spend,aura,active=k.dot,k.targets,k.spend,k.aura,k.active

 ------------------------------------------------------------------------------
 -- What the profile decides
 ------------------------------------------------------------------------------
 -- A hybrid without a ranged weapon has nothing to weave around: it stays in melee.
 local weave=O.style=="sv_weave" and p.bow~=nil
 local melee=O.style=="sv_melee" or O.style=="sv_weave" and not p.bow
 local mh,oh,bow=p.mh,p.oh,p.bow
 local pet=class.families[O.pet]
 local diff=max(0,min(3,(p.target.level or 63)-60))
 local cost,meleeCost=1-.03*(T.efficiency or 0),1-.30*(T.resourcefulness or 0)
 -- Thornrot Treads: his spells of a school of magic. Aimed Shot, Multi-Shot, Sniper Shot, a hawk and a kick are physical.
 local light=D.read[p.equipment[8] or 0] and .99 or 1
 local magicCost=cost*light
 -- Resourcefulness lowers the cost of traps, Survivalist's Discipline their shared cooldown.
 local trapCost,trapCD=light*(1-.30*(T.resourcefulness or 0)),30*(1-.20*(T.survivalistsDiscipline or 0))-((p.sets[2101] or 0)>=3 and 3 or 0)
 local edge,savage=.06*(T.predatorsEdge or 0),2*(T.savageStrikes or 0)
 local critShot=2+.06*(T.mortalShots or 0)
 local setCD=(p.sets[2101] or 0)>=5 and 1 or 0
 local gloves=D.read[p.equipment[10] or 0]
 local collar=(p.equipment[13]==18355 or p.equipment[14]==18355) and 1.02 or 1
 local shotCost=(189-(gloves=="arcane" and 15 or 0))*magicCost
 local ammo=O.ammo or 17.5
 local expose=T.exposePrey and .05*T.exposePrey
 local deadly=T.deadlyAspects and .02*T.deadlyAspects
 local rapidCD=300-60*(T.rapidKilling or 0)
 local damage=(pet and 1+.01*(T.focusedFire or 0) or T.loneWolf and 1.15 or 1)
 -- Nobody tracks a machine (talents_survival.go).
 local creature=p.target.mob or 0
 if creature>0 and creature~=7 then damage=damage*(1+.01*(T.improvedTracking or 0)) end
 local rangedDamage=1+.01*(T.rangedWeaponSpecialization or 0)
 local noRapid,noTrap,noVolley,noSting,noArcane,noAimed,noMulti=O.noRapid,O.noTrap,O.noVolley,O.noSting,O.noArcane,O.noAimed,O.noMulti
 local hasHawk,hasKick,hasSniper=T.summonHawk,T.striderKick,T.sniperShot
 local crowd=k.crowd
 -- Hunter's Mark, in ranged attack power: it is on the first target alone, like the mark of a trinket (f.marked).
 f.mark=90
 f.castingRegen=.25*(T.bestialDiscipline or 0)
 f.recuperation=.25*(T.rapidRecuperation or 0)
 f.petCrit=max(p.crit,p.rangedCrit)+2*(T.ferocity or 0)+(gloves=="claws" and 2 or 0)

 ------------------------------------------------------------------------------
 -- What a fight changes
 ------------------------------------------------------------------------------
 local rapidUntil,quickUntil,casting,stung,hawks,flown=0,0,0,0,0,0
 local aimed,multi,arcane,raptor,prey,kick,biteReady,trap,volleyReady,markReady,sniper=0,0,0,0,0,0,0,0,0,0,huge
 local lastMelee,lastShot,rapidAt,arrival,reach,kickUp,gcdAt,resume=0,0,0,0,0,0,0,0
 local secondary={}
 local castShot,castCost
 -- When the weapon of each hand is next ready, and the melee haste these times were counted with.
 local mhAt,ohAt,swingRate=0,0,1
 -- The weave: where the hunter stands, what it waits for.
 local dist,moveFrom,moveStart,moveEnd,gcd,blocked,windEnd,natural,reactUntil,pauseUntil
 local takeWindow,swung,raptorQueued,queue,second
 -- The pet.
 local petNext,petRate,petEnd,frenzy,wrath,dance,focus,focusTime,charge,intimidate,dust,poisonStacks,poisonEnd=nil,1,0,0,0,0,0,0,0,0,0,0,0
 local petCD={}

 -- What the bow deals: the shots, the stings, and the effects of the weapon that roll like a shot.
 own.scale=function(_,mode,name)
  local bow=mode=="shot" or mode=="dart" or mode=="dartTick" or name and name:find("^Serpent Sting")
  return bow and damage*rangedDamage or damage
 end
 own.distance=function() return dist or not melee and 25 or 5 end
 -- The reaction time of a look, 150 to 350 ms.
 local function reaction(src) return .15+.2*roll(src) end
 local function haste(t)
  return p.rangedSpeed*f.speed*(t<quickUntil and 1.30 or 1)*(t<rapidUntil and 1.4 or 1)
 end
 -- Rapid Fire speeds melee swings as well as shots, on top of Quick Strikes (reference logs).
 local function meleeHaste(t)
  return p.hasteMult*f.speed*f.swift*(melee and t<quickUntil and 1.30 or 1)*(t<rapidUntil and 1.4 or 1)
 end

 ------------------------------------------------------------------------------
 -- Landed hits
 ------------------------------------------------------------------------------
 local mhWhite
 -- The totem's strike is a main-hand special: no glancing blow, no dual-wield penalty (buffs/drivers.go).
 own.extra=function(name,bonus,from)
  local hit=attack(name,name=="Windfury" and "special" or "white")
  local damageRoll=name.." damage"
  return function(u)
   if hit(weapon(mh,damageRoll,nil,bonus),nil,u)>0 then
    local t=k.now()
    -- An extra attack opens the Expose Prey window like any other hit (reference logs), and wakes Quick Strikes like any
    -- swing, the totem's strike too (hunter/aspects.go, EV-0136).
    if expose and roll("prey extra")<expose then prey=t+10;k.wake() end
    if melee and deadly and roll("quick strikes extra")<deadly then quickUntil=t+12;own.paced(t) end
    mhWhite(t,from or "wind")
   end
  end
 end
 mhWhite=listener("mh",true)
 local mhSpecial,ohWhite=listener("mh",false),listener("oh",true)
 local bowWhite,bowSpecial=listener("bow",true),listener("bow",false)
 local bowOwn,bears=listener("bow",false,true) -- what the bow itself carries, and how many effects that is
 local ticked,wakes=listener("tick",false) -- what a tick of the sting or of a trap wakes
 local function landed(t,amount,stream,heard)
  if amount<=0 then return end
  -- Expose Prey asks for Hunter's Mark: only what lands on the first target opens it (hunter/mongoose_bite.go).
  if expose and roll(stream)<expose then prey=t+10;k.wake() end
  heard(t,false)
 end

 ------------------------------------------------------------------------------
 -- Shots
 ------------------------------------------------------------------------------
 local function shot(name,bonus,normalized)
  local r,hit=record(name),attack(name,"shot",nil,critShot)
  local flight=name=="Multi-Shot" and 30 or name=="Sniper Shot" and 60 or 40
  local spread=name=="Multi-Shot"
  local mult=spread and (1+.05*(T.barrage or 0))*(gloves=="multi" and 1.04 or 1) or 1
  local damageRoll,others=name.." damage",name.." adds"
  local heard=normalized and bowSpecial or bowWhite
  return function(t)
   -- Damage is credited on impact. A shot still in flight at the end contributes nothing.
   -- The hybrid stands at the shooting spot after the pull. Whoever shoots walks from 25 yards to 12 in the first two seconds.
   local distance=dist or 12
   if t+distance/flight>f.duration then r.casts=r.casts+1;return end
   local base=bow.min+(bow.max-bow.min)*roll(damageRoll)+bow.speed*ammo+f.rap/14*(normalized and 2.8 or bow.speed)+bonus
   local n=spread and min(3,targets()) or 1
   for i=1,n do
    if i==1 then landed(t,hit(base*mult,0),"prey bow",heard)
    elseif hit(base*mult,-f.marked,roll(others))>0 then heard(t,false) end
   end
   if n>1 then r.casts=r.casts-n+1 end
  end
 end
 local autoShot,multiShot,sniperShot=shot("Auto Shot",0,false),shot("Multi-Shot",9,true),shot("Sniper Shot",590,true)
 local aimedShot,aimedLow=shot("Aimed Shot",359,true),shot("Aimed Shot (R1)",49,true)
 local function shoot(t)
  -- The wind-up continues during other casts. The next shot is timed before this one lands: haste
  -- this shot procs (Quick Shots, an item) only speeds the shots after it (core/attack.go).
  local delay=bow.speed/haste(t)
  autoShot(t);lastShot=t
  if melee then return end
  if deadly and roll("quick shots")<deadly then quickUntil=t+12 end
  at("shoot",t+delay,shoot)
 end
 local function landCast(t)
  if spend(castCost) then castShot(t) end
 end
 local function cast(t,play,seconds,amount)
  casting=t+seconds/haste(t)
  castShot,castCost=play,amount*cost
  at("cast",casting,landCast)
 end
 -- Haste shortens the global cooldown of a spell: a sting, a trap, the mark. A shot or a blow always holds a second and a half
 -- (core/cast.go, IgnoreHaste).
 local quick,holds=max(1,1.5/p.castHaste),1.5
 local sting
 do
  local mult=1+({[0]=0,.06,.13,.20})[T.improvedStings or 0]
  -- A tick rolls the ranged crit of a shot, what a boss takes from it included (spell_outcome.go, OutcomeTickPhysicalCrit).
  local extra=p.rangedCrit-p.spellCrit-diff-(diff==3 and 1.8 or 0)
  local stings={}
  -- One sting on target `index`, at the top rank or at rank 4 when mana is short.
  -- The miss of a shot, as the target's level and the skill with the bow make it.
  local gap=5*diff-(bow and bow.skill or 0)
  local flies=5+gap*(gap>10 and .2 or .1)
  local function make(low,index)
   local name=low and "Serpent Sting (R4)" or "Serpent Sting"
   local r,tick=record(name),attack(name,"tick","Nature",critShot)
   local hitRoll,tickRoll=index>1 and "sting adds" or name,index>1 and "sting adds tick" or "sting tick"
   local key,points="sting"..index,low and 26 or 100
   local function pulse(t)
    if index>targets() then return end
    if index==1 then tick((points+.05*f.rap)*mult,extra,roll(tickRoll))
    else tick((points+.05*(f.rap-f.mark))*mult,extra-f.marked,roll(tickRoll)) end
    if wakes>0 then ticked(t) end
   end
   return function(t)
    r.casts=r.casts+1
    if roll(hitRoll)*100<max(0,flies-p.rangedHit-(k.bonuses())) then r.miss=r.miss+1;return end
    -- 40 yards/s. The hunter stands 25 yards away at the pull, walks in 0.8 s later, or once his opening Volley is over, and
    -- shoots from 12 yards after that, 13.19 for the weave. Rapid Recuperation starts when the sting lands and lasts 15 s,
    -- like the sting, which cannot be renewed before it ends.
    local travel=(t<.8 or melee and t<f.opened+.3) and .625 or t<f.opened+2 and .51 or weave and .33 or .3
    k.recuperate(t+travel,t+travel+15)
    if index==1 then stung=t+travel+15.000001 else secondary[index]=t+travel+15.000001 end
    dot(key,5,3,pulse,travel)
    -- It deals nothing as it lands: only what the bow itself carries hears it (reference logs). Heard as it leaves, a third
    -- of a second early: one more appointment would only move the ticks of the mana.
    if bears>0 then bowOwn(t) end
   end
  end
  sting=function(t,low,index)
   holds=quick
   index=index or 1
   local key=low and -index or index
   local play=stings[key]
   if not play then play=make(low,index);stings[key]=play end
   play(t)
  end
 end

 ------------------------------------------------------------------------------
 -- The pet
 ------------------------------------------------------------------------------
 local petPace,petSwing,petSkill=nil,nil,nil
 local catSpeed=(O.pet=="Cat" and 1.25 or 1)*(O.cobra and 1.30 or 1)
 if pet then
  -- The swing before attack power, then two seconds of the pet's attack power: its own and a tenth of
  -- its owner's, kept from the summon (hunter/pets.go).
  local base=2*.7*72.5435
  local power=2*(.3*72.5435+.1*max(p.ap,p.rap)/14)
  -- Command: the pet of an Orc deals a twentieth more, not his hawks (core/racials.go).
  local family=(p.petBonus or 1)*(p.race=="Orc" and 1.05 or 1)*collar*1.25*(1+pet.bonus/100)*(1+.01*(T.focusedFire or 0))*(1+.03*(T.unleashedFury or 0))/(T.loneWolf and 1.15 or 1)
  -- Tamed Pet Passive raises physical damage alone (school mask 1): breaths and poisons go without it.
  local magicMult=family/(1+pet.bonus/100)
  local frenzyChance=.20*(T.frenzy or 0)
  -- The pet's attack speed: its own Frenzy and Trickster's Dance, and its owner's melee haste, which Rapid
  -- Fire raises for every style and Quick Strikes for the melee one (core/pet.go, dynamic melee speed).
  local function speed(t)
   return p.hasteMult*catSpeed*f.speed*f.pack*(frenzy>t and 1.30 or 1)*(dance>t and 1.30 or 1)*(rapidUntil>t and 1.4 or 1)*(melee and quickUntil>t and 1.3 or 1)
  end
  -- A change of attack speed stretches or shortens what is left of the running swing (core/attack.go,
  -- rescaleSwing). Called when one of these effects starts; it wakes up again when the next one ends.
  petPace=function(t)
   if not petNext then return end
   local rate=speed(t)
   if rate~=petRate then
    if petNext>t then petNext=t+(petNext-t)*petRate/rate;at("pet",petNext,petSwing) end
    petRate=rate
   end
   local soon=frenzy>t and frenzy or huge
   if dance>t and dance<soon then soon=dance end
   if rapidUntil>t and rapidUntil<soon then soon=rapidUntil end
   if melee and quickUntil>t and quickUntil<soon then soon=quickUntil end
   if soon<huge then at("pace",soon,petPace) end
  end
  local swingHit=attack("Pet Attack","pet")
  -- The pet and the hawks inherit their owner's crit chance, which Blackhand's mark (f.marked) is no part of.
  petSwing=function(t)
   if t>=petEnd then petNext=nil;return end
   local boost=wrath>t and 1.5 or 1
   -- The swing's own 20% spread, then two seconds of attack power (hunter/pets.go, petSwing). Charge's
   -- attack power is spent by the first swing.
   local amount=(base*(.80+.4*roll("Pet Attack damage"))+power+(active.howl and 83/7 or 0)+charge)*family*boost*.83
   charge=0
   local force=O.intimidation and T.intimidation and intimidate<=t and spend(137)
   if force then intimidate=t+60 end
   local _,crit=swingHit(amount/catSpeed,(force and 100 or 0)-f.marked)
   if crit and roll("frenzy swing")<frenzyChance then frenzy=t+8 end
   -- Timed after the hit: a Frenzy this attack starts already speeds the next one.
   petRate=speed(t);petNext=t+2/petRate
   at("pet",petNext,petSwing)
   petPace(t)
  end
  -- A skill with no direct damage still rolls to land: a melee special for Scorpid Poison, a ranged one
  -- for Web (hunter/pets.go, hitOutcome).
  local function applied(r,ranged,src)
   local gap=5*diff
   local hitBuff,exp=k.bonuses()
   local miss=max(0,5+gap*(gap>10 and .2 or .1)-p.rangedHit-hitBuff)
   local dodge=ranged and 0 or max(0,5+.1*gap-p.expertise-exp)
   local u=roll(src)*100
   if u<miss then r.miss=r.miss+1;return false end
   if u<miss+dodge then r.dodge=r.dodge+1;return false end
   return true
  end
  -- What each skill of this family does once it is paid for.
  local uses={}
  for _,key in ipairs(pet.skills) do
   local a=class.petSkills[key]
   if key=="FuriousHowl" then
    local howl={ap=83,rap=0}
    uses[key]=function() if not p.buffs.furiousHowl then aura("howl",howl,a.dur) end end
   elseif key=="DustCloud" then
    uses[key]=function(t) dust=t+a.dur;k.weaken(a.id,-a.base,"minor",a.dur) end
   elseif key=="TrickstersDance" then uses[key]=function(t) dance=t+a.dur;petPace(t) end
   elseif a.period>0 then
    -- A wound is physical: the family's damage raises it, no armor stops it.
    local poison,wound=key=="ScorpidPoison",a.school==1
    local r,tick,tickRoll=record(a.name),wound and attack(a.name,"bleed") or attack(a.name,"petTick","Nature",2),a.name.." tick"
    -- Both poisons state Periodic Can Crit and are no magic defense: a tick rolls the pet's melee crit
    -- and doubles (spelldata/spell.go, TickOutcome). The family's damage is physical only. Scorpid
    -- Poison's tick reads the stacks, which are gone at the tick that falls with the poison's end.
    local function pulse(t)
     if poison and t>poisonEnd-.001 then return end
     local crit,u=f.petCrit+f.crit-diff-(diff==3 and 1.8 or 0)-f.marked,roll(tickRoll)
     if wound then return tick(a.base*family*(wrath>t and 1.5 or 1)*(u*100<crit and 2 or 1)) end
     tick(a.base*magicMult*(poison and poisonStacks or 1)*(wrath>t and 1.5 or 1),crit-2*(T.ferocity or 0),u)
    end
    uses[key]=function(t)
     r.casts=r.casts+1
     if not applied(r,not poison and not wound,a.name) then return end
     if poison then
      poisonStacks=min(5,1+(poisonEnd>t and poisonStacks or 0))
      poisonEnd=t+a.dur
     end
     dot(a.name,a.dur/a.period,a.period,pulse)
    end
   else
    local magic=a.school~=1
    local school=magic and (a.school==4 and "Fire" or "Nature") or nil
    local hit,damageRoll,range=attack(a.name,magic and "petSpell" or "petSkill",school),a.name.." damage",RANGE[key]
    local from,wide=a.base*(1-(a.spread or .12)),2*a.base*(a.spread or .12)
    if range then from,wide=range[1],range[2]-range[1] end
    -- The others that it strikes have rolls of their own.
    local r,others,othersDamage=record(a.name),a.name.." others",a.name.." others damage"
    uses[key]=function(t)
     for i=1,a.hits and min(a.hits,targets()) or 1 do
      local amount=(from+wide*roll(i>1 and othersDamage or damageRoll))*(magic and magicMult or family)*(wrath>t and 1.5 or 1)
      local _,crit=hit(amount,not magic and -f.marked or nil,i>1 and roll(others) or nil)
      if i>1 then r.casts=r.casts-1 end
      if crit and roll("frenzy skill")<frenzyChance then frenzy=t+8;petPace(t) end
     end
    end
   end
  end
  local able,costs,cooldowns,plays,several={},{},{},{},{}
  local cloud -- Dust Cloud waits until the last one has settled
  local skills=#pet.skills
  for i,key in ipairs(pet.skills) do
   local a=class.petSkills[key]
   costs[i],cooldowns[i],plays[i],several[i]=a.cost,a.cd,uses[key],a.several
   if key=="DustCloud" then cloud=i end
  end
  local focusRate=10*(1+.10*(T.bestialDiscipline or 0))
  -- Forever pets make one autocast decision every 800 ms. A successful cast skips a step.
  petSkill=function(t)
   if t>=petEnd then return end
   local rate=focusRate*(not melee and quickUntil>t and 1.30 or 1)*(rapidUntil>t and 1.4 or 1)
   focus=min(100,focus+(t-focusTime)*rate);focusTime=t
   local n=0
   for i=1,skills do
    if costs[i]<=focus and t>=petCD[i] and (i~=cloud or dust<=t) and (not several[i] or targets()>1) then n=n+1;able[n]=i end
   end
   -- One draw for every decision, among the skills that are ready.
   local u=roll("pet choice")
   if n==0 then at("focus",t+.8,petSkill);return end
   local i=able[floor(u*n)+1]
   focus=focus-costs[i];petCD[i]=t+cooldowns[i]
   plays[i](t)
   at("focus",t+1.6,petSkill)
  end
 else petPace=function() end end
 -- The hunter's own swings follow the same rule: every change of the attack speed comes through here, and it wakes up when
 -- the next effect ends.
 local pace=petPace
 if melee or weave then
  pace=function(t)
   petPace(t)
   local rate=meleeHaste(t)
   if rate~=swingRate then
    local left=swingRate/rate
    swingRate=rate
    if mhAt>t then
     mhAt=t+(mhAt-t)*left
     if (due("swing") or huge)<huge then move("swing",mhAt) end
    end
    if ohAt>t then
     ohAt=t+(ohAt-t)*left
     if (due("off") or huge)<huge then move("off",ohAt) end
    end
   end
   local soon=rapidUntil>t and rapidUntil or huge
   if melee and quickUntil>t and quickUntil<soon then soon=quickUntil end
   if soon<huge then at("swing pace",soon,pace) end
  end
 end
 own.paced=pace
 own.restart=function(t)
  local rate=meleeHaste(t)
  if mh then mhAt=t+mh.speed/rate;if (due("swing") or huge)<huge then move("swing",mhAt) end end
  if oh then ohAt=t+oh.speed/rate/2;if (due("off") or huge)<huge then move("off",ohAt) end end
 end
 -- Without the mana for it, it waits for the first look that can pay it, as after a potion.
 local function bestial(t)
  local paid=spend(206)
  if paid then wrath=t+18 end
  at("wrath",t+(paid and 120 or .25),bestial)
 end
 -- A hawk comes one second after the cast at any distance, strikes at once and stays 18 seconds. There are two: a third one
 -- takes the place of the one that would leave first (hunter/summon_hawk.go, EV-0127).
 local hawk
 if hasHawk then
  -- The dive cannot miss (OutcomeRangedCritOnly). Unleashed Fury and Ferocity add points to its first effect, 3 and 2 a rank,
  -- nothing to its critical chance. Mortal Shots does not name it: its critical strikes do double.
  local dive,summonHit,peckHit=record("Summon Hawk"),attack("Summon Hawk","shot",nil,nil,-100),attack("Hawk","pet")
  local points=81+3*(T.unleashedFury or 0)+2*(T.ferocity or 0)
  local scale=2.5/(1.15*1.02)*(1+.03*(T.unleashedFury or 0))*(1+.01*(T.focusedFire or 0))
  -- What the weapon of the right hand adds to the attack power that a hawk reads: 14 for a point of its damage per second,
  -- 7 with bare hands (EV-0073).
  local blade=mh and 14*(mh.min+mh.max)/2/mh.speed or 7
  -- It strikes at the pace of what speeds up shots alone: the quiver, an enchant, Quick Shots, which a melee Hunter does not
  -- have, and Rapid Fire. Neither haste rating nor attack speed reaches it (core/pet.go, EV-0302).
  local pace=2.5/((O.noQuiver and 1 or 1.15)*1.01^(p.stats.rspeed or 0))
  local stops,pecks={0,0},{}
  for i=1,2 do
   local key="hawk"..i
   pecks[i]=function(t)
    -- Its own roll, then four fifths of its owner's ranged attack power as it stands now. Hunter's Mark, 90 points, is left
    -- out: the target carries it, for shots only (core/spell_result.go, RangedAttackPower).
    peckHit((.125*72.5435*(.78+.44*roll("Hawk damage"))+.8*(f.rap-f.mark+blade)/112)*scale,-f.marked)
    local nextPeck=t+pace/((not melee and t<quickUntil and 1.30 or 1)*(t<rapidUntil and 1.4 or 1))
    if nextPeck<stops[i] then at(key,nextPeck,pecks[i]) end
   end
  end
  local function land(t) flown=flown%2+1;stops[flown]=t+18;pecks[flown](t) end
  hawk=function(t)
   if t+1>f.duration then dive.casts=dive.casts+1;return end
   landed(t,(summonHit(points+.04*f.rap)),"prey bow",bowSpecial)
   at("dive",t+1,land)
  end
 end

 ------------------------------------------------------------------------------
 -- Melee
 ------------------------------------------------------------------------------
 local strike
 do
  local raptorHit,mainHit,offHit=attack("Raptor Strike","special",nil,1+(1+edge)^2),attack("Main Hand","white"),oh and attack("Off Hand","oh")
  -- Predator's Edge raises the critical damage of melee abilities (spell modifier 15), not of auto attacks.
  local offMult=.5*(1+.10*(T.predatorsEdge or 0))
  strike=function(t,off)
   -- The weave arms Raptor Strike at a look of its rotation; the next main-hand swing takes it.
   local armed=not weave or raptorQueued
   if not off then raptorQueued=false end
   if not off and armed and raptor<=t and spend(100*meleeCost) then
    raptor=t+6
    landed(t,raptorHit(weapon(mh,"Raptor Strike damage")+70,savage),"prey mh",mhSpecial)
    return
   end
   local amount
   if off then amount=offHit(weapon(oh,"Off Hand damage")*offMult) else amount=mainHit(weapon(mh,"Main Hand damage")) end
   if melee and amount>0 and deadly and roll(off and "quick strikes off" or "quick strikes")<deadly then quickUntil=t+12;pace(t) end
   if off then landed(t,amount,"prey oh",ohWhite) else landed(t,amount,"prey mh",mhWhite) end
  end
 end
 local function swing(t)
  strike(t,false)
  mhAt=t+mh.speed/meleeHaste(t)
  at("swing",mhAt,swing)
 end
 local function swingOH(t)
  strike(t,true)
  ohAt=t+oh.speed/meleeHaste(t)
  at("off",ohAt,swingOH)
 end
 -- In reach of the target: the main hand strikes as soon as it is ready, the off hand no sooner than half a swing later.
 local function engage(t)
  if oh then
   ohAt=max(ohAt,t+oh.speed/meleeHaste(t)/2)
   at("off",ohAt,swingOH)
  end
  at("swing",max(t,mhAt),swing)
 end
 -- Rank 3 (14317 / 14315 / 1334709). The trap arms after 0.8 s and is checked every 0.4 s (traps.go).
 local function armingDelay()
  return .8+.4*roll("trap arming")+(roll("trap arming")<.24 and .4 or 0)
 end
 local explosive,immolate
 do
  local mult=1+.15*(T.cleverTraps or 0)
  local r=record("Explosive Trap")
  local blast,burn=attack("Explosive Trap","spell","Fire",nil,-8.5*(T.survivalTactics or 0)),attack("Explosive Trap","tick","Fire")
  local function area(t)
   for i=1,targets() do
    if i==1 then burn(33*mult,nil,roll("blast")) else burn(33*mult,-f.marked,roll("blast adds")) end
    if wakes>0 then ticked(t) end
   end
  end
  local function spring()
   for i=1,targets() do
    local src,power,extra="Explosive Trap",f.rap,0
    if i>1 then src,power,extra="Explosive Trap adds",f.rap-f.mark,-f.marked end
    blast((236.2*(1+.2445*(roll(src.." damage")-.5))+.10*power)*mult,extra,roll(src))
    r.casts=r.casts-1
   end
   dot("blastArea",10,2,area)
  end
  explosive=function(t)
   holds=quick
   r.casts=r.casts+1
   at("blast",t+armingDelay(),spring)
  end
  local fire,tick=record("Immolation Trap"),attack("Immolation Trap","tick","Fire")
  local function pulse(t)
   tick((138+.02*f.rap)*mult,nil,roll("Immolation Trap tick"))
   if wakes>0 then ticked(t) end
  end
  -- Both traps use the same arming clock. Roll the debuff only when it springs.
  local function armed()
   if roll("Immolation Trap")*100<max(0,(diff==3 and 17 or 4+diff)-p.spellHit-8.5*(T.survivalTactics or 0)) then fire.miss=fire.miss+1;return end
   k.lands()
   dot("trap",5,3,pulse)
  end
  immolate=function(t)
   holds=quick
   fire.casts=fire.casts+1
   at("armImmolation",t+armingDelay(),armed)
  end
 end
 local bite,striderKick,arcaneShot,clip
 do
  local pace=normal(mh)
  local biteHit,bleed=attack("Mongoose Bite","special",nil,2+edge),attack("Lacerating Strikes","bleed")
  local wound
  -- The bleed's ticks can crit like the bite itself (reference log: 36 and 83 from one bite).
  local function lacerate()
   local crit=roll("Lacerating Strikes")*100<p.crit+f.crit-diff-(diff==3 and 1.8 or 0)
   bleed(wound*.4/7*(crit and 2+edge or 1))
  end
  bite=function(t)
   biteReady=t+5
   local amount=biteHit(weapon(mh,"Mongoose Bite damage",pace)+57,savage)
   landed(t,amount,"prey mh",mhSpecial)
   -- The bite closes the window after its hit, so that hit cannot reopen it (mongoose_bite.go).
   prey=0
   if amount>0 and T.laceratingStrikes then wound=amount;dot("lacerate",7,3,lacerate) end
  end
  local kickHit,clipHit=attack("Strider Kick","special",nil,2+edge),attack("Wing Clip","special",nil,2+edge)
  striderKick=function(t)
   -- The kick's run speed lasts 3 s (aura 1317257).
   kick=t+8-setCD;kickUp=t+3
   landed(t,kickHit(weapon(mh,"Strider Kick damage",pace),0),"prey mh",mhSpecial)
  end
  clip=function(t) landed(t,clipHit(50,0),"prey mh",mhSpecial) end
  local arcaneHit=attack("Arcane Shot","shot","Arcane",critShot)
  local infused,blast=0,nil
  -- The gem waits ten seconds for an Arcane Shot, and bursts among the enemies around its target.
  own.infuse=function(till) infused=till end
  arcaneShot=function(t)
   hawks=0;arcane=t+6-.3*(T.improvedArcaneShot or 0)
   local amount=arcaneHit(196+.105*f.rap,0)
   landed(t,amount,"prey bow",bowSpecial)
   if infused>t and amount>0 then
    infused=0
    blast=blast or attack("Arcane Infused Gem","spell","Arcane")
    for i=1,targets() do blast(200*(.925+.15*roll(i>1 and "gem damage adds" or "gem damage")),i>1 and -f.marked or 0,roll(i>1 and "gem adds" or "gem")) end
   end
  end
  own.calm=function() infused=0 end
 end
 local volley
 do
  local r,hit=record("Volley"),attack("Volley","shot","Arcane",critShot)
  local delay=1/p.hasteMult
  local function rain(t)
   if DeltaSimEngine.ReturnAt(p.target,t) then k.channel(0);return end
   if k.channel()==0 then return end
   for i=1,targets() do
    if i==1 then hit(112+.03*f.rap,0,roll("Volley")) else hit(112+.03*(f.rap-f.mark),-f.marked,roll("Volley adds")) end
    r.casts=r.casts-1;r.ticks=r.ticks+1
   end
  end
  local function hold(key)
   local when=due(key)
   if when and when<casting then move(key,casting) end
  end
  volley=function(t)
   r.casts=r.casts+1
   volleyReady=t+30;casting=t+6*delay;k.channel(casting)
   if t<1 then f.opened=casting end -- the hunter has not walked yet
   hold("shoot");hold("swing");hold("off")
   dot("volley",6,delay,rain)
  end
 end
 -- Time to cover a distance from a given moment: at Strider Kick's 30 % while its aura lasts (it outbids
 -- the boot enchant), at the boots' speed afterwards.
 local function trip(from,yards)
  local fast=7*1.3
  local covered=max(0,kickUp-from)*fast
  if covered>=yards then return yards/fast end
  return max(0,kickUp-from)+(yards-covered)/p.run
 end
 local function runSting(t) if spend(230*magicCost) then sting(t,false) end end
 -- melee.apl: with Strider Kick's run speed up, Serpent Sting down and over 30% mana, the hunter runs out
 -- past the dead zone (5 to 13.19 yards), takes the Auto Shot that is due, stings once the global cooldown
 -- allows and runs back in. The swings wait for the return.
 local function sortie(t)
  local out=t+trip(t,8.19)
  local release=out+reaction("sortie")+.5/haste(t)
  local stingAt=max(out,gcdAt)
  -- Back after the shot and the sting: the rotation waits one look for each.
  local back=max(release,stingAt)+reaction("sortie")
  back=max(back,stingAt+.3+.4*roll("sortie"))
  back=back+trip(back,8.19)
  at("shoot",release,autoShot)
  at("sortie",stingAt,runSting)
  move("swing",huge);move("off",huge)
  at("engage",back,engage)
  -- The rotation waits for the return, whichever look scheduled its next action.
  resume=max(back,stingAt+quick)
  if k.nextLook()<resume then nextLook(resume) end
  k.wake()
 end
 -- The rule is read at every look while the kick's aura lasts: a sting that runs out during those 3 s
 -- sends the hunter out a look later (reference traces at two targets: kick at 14.99 s, sting at 16.76 s).
 local function leave(t)
  if kickUp>t and stung<=t and f.mana>.3*f.full then sortie(t) end
 end
 -- Returns true after a cast, false when nothing can be paid for, or the wait until a skill that comes off
 -- cooldown within the 400 ms queue window: it is queued, and nothing below it is cast in its place.
 local function closeSkill(t)
  local n=crowd==1 and 1 or targets()
  local soon=t+.4
  local mana=f.mana
  if n>=2 and not noTrap and trap<=soon and mana>=520*trapCost then
   if trap>t then return trap-t end
   spend(520*trapCost);trap=t+trapCD;explosive(t)
  elseif n>=5 and bow and not noVolley and volleyReady<=soon and mana>=490*magicCost then
   if volleyReady>t then return volleyReady-t end
   spend(490*magicCost);volley(t)
  elseif not noTrap and trap<=soon and mana>=245*trapCost then
   if trap>t then return trap-t end
   spend(245*trapCost);trap=t+trapCD;immolate(t)
  elseif prey>t and biteReady<=t and mana>=65*meleeCost then spend(65*meleeCost);bite(t)
  elseif biteReady>t and biteReady<=soon and prey>biteReady and mana>=65*meleeCost then return biteReady-t
  elseif hasKick and kick<=soon and mana>=100*meleeCost then
   if kick>t then return kick-t end
   spend(100*meleeCost)
   striderKick(t)
   gcdAt=t+1.5
   if melee and bow and not noSting and f.mana>.3*f.full then
    if stung<=t then sortie(t)
    elseif stung<kickUp then at("leave",stung+reaction("leave")*roll("leave"),leave) end
   end
  elseif hasHawk and bow and arcane<=soon and mana>=189*cost then
   if arcane>t then return arcane-t end
   spend(189*cost);hawk(t);arcane=t+6
  elseif mana>=80*meleeCost then spend(80*meleeCost);clip(t)
  else return false end
  return true
 end

 ------------------------------------------------------------------------------
 -- Melee weave, ported from weave_common.apl.siml and default.apl.siml of the reference. The hunter shoots
 -- from 13.19 yards, walks to 4.99 once Auto Shot has gone off, swings, and walks back out. The rotation
 -- looks every reaction time (150-350 ms) and a spell can be queued up to 400 ms before it comes ready.
 ------------------------------------------------------------------------------
 local restMana,restUntil
 local function option(t,ready,price)
  if ready>t then
   if ready<restUntil then restUntil=ready end
  elseif price<restMana then restMana=price end
 end
 local look
 if weave then
  local loose
  local function where(t)
   if t>=moveEnd then return dist end
   return moveFrom+(dist-moveFrom)*(t-moveStart)/(moveEnd-moveStart)
  end
  local function wind(t)
   windEnd=t+.5/haste(t)
   if natural==0 then natural=windEnd end
   at("shoot",windEnd,loose)
  end
  -- Auto Shot winds up a full ranged swing after the last shot or melee swing, never on the move, and a
  -- reaction after a walk that ended with the shot overdue (core/attack.go).
  local function aim(t)
   if windEnd>0 then return end
   if t<moveEnd or dist<REACH then move("shoot",huge);return end
   at("shoot",max(natural-.5/haste(t),reactUntil,pauseUntil),wind)
  end
  loose=function(t)
   windEnd=0
   natural=t+bow.speed/haste(t)
   autoShot(t);lastShot=t
   -- Weaves Made: one window in ten is not taken.
   takeWindow=roll("weave window")>=.10
   if deadly and roll("quick shots")<deadly then quickUntil=t+12 end
   aim(t)
   if t>=blocked and k.nextLook()>t+.35 then nextLook(t+reaction("after shot")) end
  end
  local function swingOff(t)
   if where(t)>EDGE then return end
   ohAt=t+oh.speed/meleeHaste(t)
   strike(t,true)
   at("off",ohAt,swingOff)
  end
  local function swingMain(t)
   if where(t)>EDGE then return end
   mhAt=t+mh.speed/meleeHaste(t)
   lastMelee=t;swung=true
   -- A melee swing restarts the ranged auto: the next shot goes off a full ranged swing after it.
   windEnd=0;natural=t+bow.speed/haste(t);aim(t)
   strike(t,false)
   at("swing",mhAt,swingMain)
   -- The swing wakes the rotation at once, unless a wait holds it.
   if t>=blocked then look(t) end
  end
  local function arrive(t)
   if oh then
    ohAt=max(ohAt,t+oh.speed/meleeHaste(t)/2)
    at("off",ohAt,swingOff)
   end
   at("swing",max(t,mhAt),swingMain)
  end
  local function halt(t)
   if dist>=REACH then
    if natural-.5/haste(t)<=t then reactUntil=t+reaction("halt") end
    aim(t)
   end
  end
  local function walk(t,to)
   local from=where(t)
   moveFrom,dist,moveStart=from,to,t
   moveEnd=t+floor(abs(to-from)/p.run*1000)/1000
   -- Moving cancels a running wind-up: the shot waits for the walk to end.
   windEnd=0;aim(t)
   at("stop",moveEnd,halt)
   if to<=EDGE and from>EDGE then at("edge",t+(from-EDGE)/p.run+.000001,arrive) end
  end
  -- The line of default.apl the rotation would press now and when it can go off: now, or within the queue
  -- window. 'only' asks about one line, for the spell queued earlier.
  local function choose(t,d,only)
   local g,soon=gcd>t and gcd or t,t+.4
   if g>soon then return end
   local near,far,still=d<=EDGE,d>=REACH,t>=moveEnd
   local n=crowd==1 and 1 or targets()
   local mana=f.mana
   if (not only or only==1) and t>=markReady and mana>=60 then return 1,g end
   if near then
    if (not only or only==2) and n>=2 and not noTrap and trap<=soon and mana>=520*trapCost then return 2,max(g,trap) end
    if (not only or only==4) and hasKick and kick<=soon and mana>=100*meleeCost then return 4,max(g,kick) end
    if (not only or only==5) and prey>t and biteReady<=soon and mana>=65*meleeCost then return 5,max(g,biteReady) end
    if (not only or only==6) and not noTrap and trap<=soon and mana>=245*trapCost then return 6,max(g,trap) end
    if (not only or only==7) and (not hasKick or kick-t>1.5) and mana>=80*meleeCost then return 7,g end
   end
   if not far then return end
   if (not only or only==3) and n>=5 and still and not noVolley and volleyReady<=soon and mana>=490*magicCost then return 3,max(g,volleyReady) end
   if (not only or only==8) and n>=2 and still and not noMulti and multi<=soon and mana>=239*cost then return 8,max(g,multi) end
   if mana>=230*magicCost and not noSting then
    if (not only or only==9) and stung<=t then return 9,g end
    if (not only or only==10) and n>1 and mana>.5*f.full then
     for i=2,min(n,3) do if (secondary[i] or 0)<=t then second=i;return 10,g end end
    end
   end
   if mana>=shotCost and arcane<=soon then
    if (not only or only==11) and hasHawk and hawks<2 and mana>=189*cost then return 11,max(g,arcane) end
    if (not only or only==12) and not noArcane then return 12,max(g,arcane) end
   end
   if not still then return end
   -- Raptor Strike ready: the half-second Multi-Shot, so the walk in waits for nothing. Otherwise Aimed
   -- Shot, which shares its cooldown.
   local spread=not noMulti and multi<=soon and mana>=239*cost
   if (not only or only==13) and spread and raptor<=t then return 13,max(g,multi) end
   if (not only or only==14) and not noAimed and aimed<=soon and mana>=310*cost then return 14,max(g,aimed) end
   if (not only or only==15) and spread then return 15,max(g,multi) end
  end
  local function press(t,line)
   gcd=t+((line<=2 or line==6 or line==9 or line==10) and quick or 1.5)
   if line==1 then spend(60);markReady=t+120
   elseif line==2 then spend(520*trapCost);trap=t+trapCD;explosive(t)
   elseif line==3 then
    spend(490*magicCost);volley(t)
    windEnd=0;pauseUntil=casting;aim(t)
   elseif line==4 then spend(100*meleeCost);striderKick(t)
   elseif line==5 then spend(65*meleeCost);bite(t)
   elseif line==6 then spend(245*trapCost);trap=t+trapCD;immolate(t)
   elseif line==7 then spend(80*meleeCost);clip(t)
   elseif line==9 then spend(230*magicCost);sting(t,false)
   elseif line==10 then spend(230*magicCost);sting(t,false,second)
   elseif line==11 then spend(189*cost);hawk(t);arcane=t+6;hawks=hawks+1
   elseif line==12 then spend(shotCost);arcaneShot(t)
   elseif line==14 then cast(t,aimedShot,2,310);aimed=casting+6-setCD;multi=aimed
   else cast(t,multiShot,.5,239);multi=casting+6-setCD;aimed=multi end
  end
  local function fire(t)
   local line=queue;queue=nil
   if line and t>=casting then
    local same,when=choose(t,where(t),line)
    if same and when<=t then press(t,same) end
   end
   -- The rotation goes on from a queued spell at once.
   look(t)
  end
  -- On the move between melee and shot range, nothing but Hunter's Mark, Rapid Fire and Raptor Strike can be
  -- pressed: the looks find nothing until the hunter crosses one of these lines.
  local function restMoving(t)
   local line=dist>moveFrom and REACH or EDGE
   restMana=huge
   restUntil=moveStart+(line-moveFrom)/(dist-moveFrom)*(moveEnd-moveStart)-1e-6
   local cut=gcd>t and gcd or huge
   if cut<restUntil then restUntil=cut end
   option(t,markReady,60)
   if not noRapid then option(t,max(5,rapidAt),100) end
   if not raptorQueued then option(t,raptor,100*meleeCost) end
   k.rest(restMana,restUntil,cut,"look")
  end
  look=function(t)
   k.wake()
   -- A cast or a channel holds the rotation until it ends.
   if t<casting then nextLook(casting+.000000001);return end
   local wait=reaction("look")
   local d=where(t)
   -- A major cooldown goes out with the global cooldown ready.
   if not noRapid and d>EDGE and t>=5 and t>=rapidAt and t>=gcd and spend(100) then
    rapidUntil=t+15;rapidAt=t+rapidCD;pace(t)
    aim(t);at("rapidEnd",rapidUntil,aim)
   end
   -- Raptor Strike is armed from anywhere, so the first swing on arrival takes it.
   if not raptorQueued and raptor<=t and f.mana>=100*meleeCost then raptorQueued=true end
   local line,when=choose(t,d)
   if line then
    if when<=t then press(t,line) else queue=line;at("queue",when+.000000001,fire) end
    if t<casting then nextLook(casting+.000000001);return end
   end
   local moving=t<moveEnd
   local near=d<=EDGE
   local after=t+wait
   local held=false
   if not swung and d~=SPOT then
    -- The walk in at the pull: to the spot between Auto Shots, a wait after each look.
    local soon=d>=REACH and (windEnd>0 or natural-.5/haste(t)-t<=wait or t-lastShot<wait)
    if moving then
     if dist==SPOT and soon then dist=d;moveEnd=t;move("stop",huge);halt(t) end
    elseif not soon then walk(t,SPOT) end
    held=true
   elseif not moving then
    local left=gcd-t
    local toKick=max(left,kick-t)
    if near and left>0 and left<=.4 then
     -- In melee with the global cooldown about to end: wait, so the melee key goes out before leaving.
     after=gcd;held=true
    elseif near and hasKick and toKick>0 and toKick<=.4 and f.mana>=100*meleeCost then
     after=t+toKick;held=true
    elseif lastShot<lastMelee then
     if d~=SPOT then walk(t,SPOT) end
    elseif takeWindow and d~=CLOSE then walk(t,CLOSE) end
   end
   if held then blocked=after
   elseif gcd>t and gcd<after then after=gcd end
   nextLook(after)
   if moving and not held and not line and d<REACH and d>EDGE then restMoving(t) end
  end
  own.pull=function()
   dist,moveFrom,moveStart,moveEnd=PULL,PULL,0,0
   gcd,blocked,windEnd,natural,reactUntil,pauseUntil=0,0,0,0,0,0
   lastShot,lastMelee=-1,-2
   takeWindow=true
   aim(0)
  end
 end

 ------------------------------------------------------------------------------
 -- Ranged and melee rotations
 ------------------------------------------------------------------------------
 -- melee.apl "Walk in": from 25 yards into melee between Auto Shots, with a look every reaction time. The
 -- hunter stands still while a wind-up is close or running and for a reaction after each shot, as long as
 -- the target is in shot range. Returns when it arrives and when it leaves shot range.
 local walkShots,nWalk,walked={},0,0 -- the shots of the walk in, one after the other
 local function walkShot(t)
  walked=walked+1
  if walked<nWalk then at("walk",walkShots[walked+1],walkShot) end
  autoShot(t)
 end
 local function approach(from)
  nWalk,walked=0,0
  -- A walk that starts after 5 s, behind an opening Volley, starts with Rapid Fire: the rotation presses it
  -- at that same look. The shot already winding up keeps its length, the following ones are timed with the
  -- 40 %, so the walk stops for a shot every 1.4 s and not every 2 s (reference traces at eight targets).
  local fast=(from>=5 and not noRapid and f.mana>=100) and 1.4 or 1
  local run,wound,period=p.run,.5/haste(0),bow.speed/(haste(0)*fast)
  local again=wound/fast
  local t,d,moving=from,PULL,false
  local windAt,release,last=from,from+wound,-9
  local out=0
  at("shoot",release,shoot)
  for _=1,200 do
   local r=reaction("approach")
   if not moving then
    if not release and windAt<=t and d>=REACH then release=t+again end
    if release and release<=t then
     if release>from+wound then nWalk=nWalk+1;walkShots[nWalk]=release;if nWalk==1 then at("walk",release,walkShot) end end
     last=release;windAt=release+period-again;release=nil
    end
   end
   local soon=d>=REACH and (release~=nil or windAt-t<=r or t-last<r)
   if moving and soon then
    moving=false
    release=max(windAt,t)+again
   elseif not moving and not soon then moving=true end
   if moving then
    local way=run*r
    if d>=REACH and d-way<REACH then out=t+(d-REACH)/run end
    if d-way<=EDGE then return t+(d-EDGE)/run,out end
    d=d-way
   end
   t=t+r
  end
  return t,out
 end
 local stingCost,arcaneCost=230*magicCost,189*cost
 -- After a look that found nothing: when the next one can find something, with how much mana. A cooldown ends the rest
 -- 0.4 s early: a spell can be chosen that long before it comes back (the queue of the client, SpellQueueWindow).
 local crowdFrom,crowdTo=p.target.addStart or 0,p.target.addEnd or huge
 local function restFrom(t)
  restMana,restUntil=huge,huge
  local early=.4+1e-9
  option(t,markReady,60)
  if not noRapid then option(t,max(5,rapidAt),100) end
  -- Reinforcements count from the moment they are there: the look at that moment comes back here.
  local n=crowd==1 and 1 or targets()
  if crowd>1 then
   if crowdFrom>t then restUntil=min(restUntil,crowdFrom) end
   if crowdTo>t then restUntil=min(restUntil,crowdTo) end
  end
  if melee then
   if not noTrap then option(t,trap-early,245*trapCost);if n>1 then option(t,trap,520*trapCost) end end
   if n>=5 and bow and not noVolley then option(t,volleyReady,490*magicCost) end
   if prey>t then option(t,biteReady-early,65*meleeCost) end
   if hasKick then option(t,kick-early,100*meleeCost) end
   if hasHawk and bow then option(t,arcane-early,arcaneCost) end
   option(t,0,80*meleeCost)
  else
   if n>=4 and not noVolley then option(t,volleyReady-early,490*magicCost) end
   if n>1 and not noMulti or O.multi then option(t,multi-early,239*cost) end
   if not noSting then
    option(t,stung,80*magicCost)
    if n>1 then option(t,secondary[2] or 0,stingCost);option(t,secondary[3] or 0,stingCost) end
   end
   option(t,arcane-early,shotCost)
   option(t,aimed-early,75*cost)
   if hasSniper then option(t,sniper-early,365*cost) end
  end
  k.rest(restMana,restUntil,nil,"look")
 end
 local function priority(t)
  local wait=1.5
  holds=1.5
  local idle
  -- What comes back within 0.4 s is chosen now and goes as it comes back: nothing below it on the list goes first.
  local soon=t+.4
  local n=crowd==1 and 1 or targets()
  local other
  -- Serpent Sting on up to three targets: at range, and on the melee hunter's way in while mana is above half.
  if n>1 and not noSting and (not melee or t<reach and f.mana>.5*f.full) then
   for i=2,min(n,3) do if (secondary[i] or 0)<=t then other=i;break end end
  end
  local mana=f.mana
  local behind=mana/f.full<1-t/f.duration-.20
  -- The cooldowns go out from 5 s on, with the global cooldown ready: a look, never the middle of a cast.
  if not noRapid and t>=5 and t>=rapidAt and spend(100) then
   rapidUntil=t+15;rapidAt=t+rapidCD;pace(t)
   mana=f.mana
  end
  if t>=markReady and mana>=60 then
   -- Hunter's Mark lasts two minutes and was cast 22 s before the pull: one global cooldown to renew it.
   spend(60);markReady=t+120;holds=quick
  elseif melee and t<arrival then
   -- Instants on the way in, while the target is still in shot range.
   if t<reach and not noSting and stung<=t and mana>=stingCost then spend(stingCost);sting(t,false)
   elseif other and mana>=stingCost then spend(stingCost);sting(t,false,other)
   elseif t<reach and not noArcane and arcane<=t and mana>=shotCost then spend(shotCost);arcaneShot(t)
   else wait=min(POLL,arrival-t) end
  elseif melee then
   local done=closeSkill(t)
   if not done then wait,idle=POLL,true elseif done~=true then wait=done end
  elseif n>=4 and not noVolley and volleyReady<=soon and mana>=490*magicCost then
   if volleyReady>t then wait=volleyReady-t else spend(490*magicCost);volley(t) end
  elseif (n>1 and not noMulti or n==1 and O.multi) and multi<=soon and mana>=239*cost then
   if multi>t then wait=multi-t else cast(t,multiShot,.5,239);multi=casting+6-setCD;aimed=multi end
  elseif not noSting and stung<=t and mana>=stingCost then spend(stingCost);sting(t,false)
  elseif other and mana>=stingCost then spend(stingCost);sting(t,false,other)
  elseif not noSting and stung<=t and mana>=80*magicCost then spend(80*magicCost);sting(t,true)
  elseif hasHawk and arcane<=soon and hawks<2 and mana>=arcaneCost then
   if arcane>t then wait=arcane-t else spend(arcaneCost);hawk(t);arcane=t+6;hawks=hawks+1 end
  elseif not noArcane and arcane<=soon and mana>=shotCost then
   if arcane>t then wait=arcane-t else spend(shotCost);arcaneShot(t) end
  elseif not noAimed and aimed<=soon and not behind and mana>=310*cost then
   if aimed>t then wait=aimed-t else cast(t,aimedShot,2,310);aimed=casting+6-setCD;multi=aimed end
  elseif not noAimed and aimed<=soon and mana>=75*cost then
   if aimed>t then wait=aimed-t else cast(t,aimedLow,2,75);aimed=casting+6-setCD;multi=aimed end
  elseif hasSniper and sniper<=soon and mana>=365*cost then
   if sniper>t then wait=sniper-t else cast(t,sniperShot,4,365);sniper=casting+15 end
  else
   -- Nothing is affordable or ready: look again after a reaction time, as the reference rotation does.
   -- Its length is drawn at each look, and that matters at low mana: Aimed Shot (R1) can be paid for a fifth of a second
   -- before the sting, and a fixed wait would find it there for a minute on end.
   wait,idle=reaction("look"),true
  end
  if wait==1.5 then wait=holds;gcdAt=t+holds end
  -- A sortie holds the rotation until the hunter is back in melee.
  local back=resume
  resume=0
  nextLook(max(casting+.000001,t+wait,back))
  if idle then restFrom(t) end
 end

 ------------------------------------------------------------------------------
 -- The pull
 ------------------------------------------------------------------------------
 local function summon()
  dance,petEnd=0,f.duration*(O.uptime or 1)
  for i=1,#pet.skills do petCD[i]=0 end
  intimidate,dust,poisonStacks,poisonEnd=0,0,0,0
  -- The pet starts where the hunter stands (5 yards for the melee style, 12 otherwise) and runs in at
  -- 8 yards a second. Dash or Dive (20 focus, +80%) opens for every family but two: the Boar charges
  -- (35 focus, +290%, 490 attack power for its first swing) and the Core Hound has Bestial Swiftness
  -- alone (+30%, which an opener replaces). Its rotation looks again every reaction time on the way and
  -- autocast starts at the first look in reach. Under the opener's 1.5 s global cooldown, one or two
  -- 800 ms steps pass before the first skill (hunter/pets.go).
  local opener=not melee and (O.pet=="Boar" and 3.9 or O.pet~="CoreHound" and 1.8)
  local arrive=melee and .1 or 7/(8*(opener or 1+.3*(T.bestialSwiftness or 0)))
  frenzy,wrath,focusTime=0,0,0
  focus=opener==3.9 and 65 or opener and 80 or 100
  charge=opener==3.9 and 490/7 or 0
  local first=0
  if not melee then
   while first<arrive do first=first+reaction("pet start") end
   if opener then first=first+(first+.8>=1.5 and .8 or 1.6) end
  end
  petNext,petRate=0,1
  at("pet",arrive,petSwing);at("focus",first,petSkill)
  if T.bestialWrath then at("wrath",5,bestial) end
 end
 own.look=weave and look or priority
 own.early=weave -- the list of the weave uses his cooldowns from the pull, the others after five seconds
 -- A step of the hawks' sequence, chosen in the last 0.4 s of a wait, goes off before the list is read again: the mana potion comes
 -- after it. Any other shot chosen that way lets the potion go first (apl.go, apl_actions_sequences.go).
 if hasHawk and not weave and not melee then
  own.first=function(t)
   return arcane<=t+.4 and markReady>t and (noSting or stung>t) and (crowd==1 or multi>t+.4) and f.mana>=(hawks<2 and arcaneCost or shotCost)
  end
 end
 -- Renataki's Charm: Aimed Shot, Multi-Shot, Volley and Arcane Shot are ready again. It waits until one of them is not.
 own.refocus=function(t)
  if max(aimed,multi,arcane,volleyReady)<=t then return false end
  aimed,multi,arcane,volleyReady=0,0,0,0
  k.wake()
  return true
 end
 return function()
  f.rap=f.rap+f.mark+(melee and 0 or 110)
  if melee then f.ap=f.ap+110 end
  rapidUntil,quickUntil,casting,stung,hawks,flown,f.opened=0,0,0,0,0,0,0
  aimed,multi,arcane,raptor,prey,kick,biteReady,trap,volleyReady,markReady,sniper=0,0,0,0,0,0,0,0,0,98,huge
  lastMelee,lastShot,rapidAt,arrival,reach,kickUp,gcdAt,resume=-1,0,0,0,0,0,0,0
  secondary[2],secondary[3]=nil,nil
  mhAt,ohAt,swingRate=0,0,meleeHaste(0)
  dist,raptorQueued,queue,swung=nil,nil,nil,nil
  if hasSniper and not melee and spend(365*cost) then sniperShot(0);sniper=15 end
  if weave then own.pull()
  elseif melee then
   -- The walk in from 25 yards: straight in without a ranged weapon, between Auto Shots with one.
   arrival=(PULL-EDGE)/p.run
   if bow then
    -- Five or more targets: melee.apl opens with Volley from the pull range, then walks in.
    local from=0
    if targets()>=5 and not noVolley and spend(490*magicCost) then volley(0);from=casting end
    arrival,reach=approach(from)
   end
   at("engage",arrival,engage)
  elseif bow then at("shoot",.5/haste(0),shoot) end
  if pet then summon() end
  -- An opening Volley holds the rotation until its channel ends: nothing is cast under it.
  nextLook(casting)
 end
end
