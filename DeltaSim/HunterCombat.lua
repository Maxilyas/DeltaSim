-- Separate ranged, melee, global cooldown, pet and periodic clocks.
local class=DeltaSimClasses.active
if not class or class.key~="HUNTER" then return end
local D=class.combat
local min,max,huge,floor=math.min,math.max,math.huge,math.floor
-- A uniform draw of the stream that decides one kind of thing (Engine.lua).
local function rnd(f,src) return DeltaSimEngine.roll(f.rng,src) end
-- The reaction time of a look, 150 to 350 ms.
local function reaction(f,src) return .15+.2*rnd(f,src) end
local petPace
local function multiplier(f,school,mode)
 local m=f.damage
 if mode=="shot" or mode=="tick" and school=="Nature" then m=m*f.rangedDamage end
 return m
end
local function haste(f)
 return f.p.rangedSpeed*f.speed*(f.t<f.quick and 1.30 or 1)*(f.t<f.rapid and 1.4 or 1)
end
local function rapid(f)
 if f:spend(100) then f.rapid=f.t+15;petPace(f) end
 f:at("rapid",f.t+300-60*(f.T.rapidKilling or 0),rapid)
end
local function landed(f,amount,hand,white)
 if amount<=0 then return end
 if f.T.exposePrey and rnd(f,"prey "..hand)<.05*f.T.exposePrey then f.prey=f.t+10 end
 f:proc(hand,white,false)
end
local function shot(f,name,bonus,normalized)
 -- Damage is credited on impact. A shot still in flight at the end contributes nothing.
 -- The hybrid stands at the shooting spot after the pull. Other ranged profiles use 25 yd.
 local distance=f.dist or (f.melee and 12 or 25)
 local speed=name=="Multi-Shot" and 30 or name=="Sniper Shot" and 60 or 40
 if f.t+distance/speed>f.duration then
  local r=f:record(name);r.casts=r.casts+1
  return
 end
 local w=f.p.bow
 local damage=w.min+(w.max-w.min)*rnd(f,name.." damage")+w.speed*f.ammo+f.rap/14*(normalized and 2.8 or w.speed)+bonus
 local targets=name=="Multi-Shot" and min(3,f:targets()) or 1
 for i=1,targets do
 local hit=f:hit(name,damage*(name=="Multi-Shot" and (1+.05*(f.T.barrage or 0)) or 1),"shot",nil,0,f.critShot,nil,rnd(f,i>1 and name.." adds" or name))
 landed(f,hit,"bow",not normalized)
 end
 if targets>1 then local r=f:record(name);r.casts=r.casts-targets+1 end
end
local function shoot(f)
 -- The wind-up continues during other casts. The next shot is timed before this one lands: haste
 -- this shot procs (Quick Shots, an item) only speeds the shots after it (core/attack.go).
 local delay=f.p.bow.speed/haste(f)
 shot(f,"Auto Shot",0,false);f.lastShot=f.t
 if not f.melee and rnd(f,"quick shots")<.02*(f.T.deadlyAspects or 0) then f.quick=f.t+12 end
 if not f.melee then
  f:at("shoot",f.t+delay,shoot)
 end
end
local function sting(f,low,index)
 index=index or 1
 local name=low and "Serpent Sting (R4)" or "Serpent Sting"
 local r=f:record(name);r.casts=r.casts+1
 if rnd(f,index>1 and "sting adds" or name)*100<max(0,5+f.diff-f.p.rangedHit) then r.miss=r.miss+1;return end
 -- 40 yards/s: 25 yards at the pull, about 12 from the shooting spot afterwards. Rapid Recuperation
 -- starts when the sting lands and lasts 15 s, like the sting, which cannot be renewed before it ends.
 local travel=f.t<1 and .625 or .3
 if not (f.recuperate and f.recuperate>f.t) then f.recuperateFrom=f.t+travel end
 f.recuperate=f.t+travel+15
 if index==1 then f.stung=f.t+travel+15.000001 else f.secondary[index]=f.t+travel+15.000001 end
 local m=1+({[0]=0,.06,.13,.20})[f.T.improvedStings or 0]
 f:dot("sting"..index,5,3,function(s)
  if index>s:targets() then return end
  s:hit(name,((low and 26 or 100)+.05*s.rap)*m,"tick","Nature",s.p.rangedCrit-s.p.spellCrit-s.diff,s.critShot,nil,rnd(s,index>1 and "sting adds tick" or "sting tick"))
 end,travel)
end
local function bestial(f)
 if f:spend(206) then f.wrath=f.t+18 end
 f:at("wrath",f.t+120,bestial)
end
-- The pet's attack speed: its own Frenzy and Trickster's Dance, and its owner's melee haste, which Rapid
-- Fire raises for every style and Quick Strikes for the melee one (core/pet.go, dynamic melee speed).
local function petRate(f)
 return f.p.hasteMult*f.catSpeed*f.speed*(f.frenzy>f.t and 1.30 or 1)*(f.dance>f.t and 1.30 or 1)*(f.rapid>f.t and 1.4 or 1)*(f.melee and f.quick>f.t and 1.3 or 1)
end
local petSwing
-- A change of attack speed stretches or shortens what is left of the running swing (core/attack.go,
-- rescaleSwing). Called when one of these effects starts; it wakes up again when the next one ends.
petPace=function(f)
 if not f.petNext then return end
 local rate=petRate(f)
 if rate~=f.petRate then
  if f.petNext>f.t then f.petNext=f.t+(f.petNext-f.t)*f.petRate/rate;f:at("pet",f.petNext,petSwing) end
  f.petRate=rate
 end
 local soon=f.frenzy>f.t and f.frenzy or huge
 if f.dance>f.t and f.dance<soon then soon=f.dance end
 if f.rapid>f.t and f.rapid<soon then soon=f.rapid end
 if f.melee and f.quick>f.t and f.quick<soon then soon=f.quick end
 if soon<huge then f:at("pace",soon,petPace) end
end
-- Blackhand's Breadth marks the target for its wearer's own hits (forever/items_trinkets.go). The pet and
-- the hawks inherit their owner's crit chance, which the mark is no part of.
local function marked(f)
 for id in pairs(f.active) do
  if type(id)=="table" and id.spell==1318944 then return id.stats.crit or 0 end
 end
 return 0
end
petSwing=function(f)
 if f.t>=f.petEnd then f.petNext=nil;return end
 local boost=f.wrath>f.t and 1.5 or 1
 -- The swing's own 20% spread, then two seconds of attack power (hunter/pets.go, petSwing). Charge's
 -- attack power is spent by the first swing.
 local base=(f.petSwing*(.80+.4*rnd(f,"Pet Attack damage"))+f.petPower+(f.active.howl and 83/7 or 0)+f.charge)*f.family*boost*.83
 f.charge=0
 local force=f.O.intimidation and f.T.intimidation and (f.intimidate or 0)<=f.t and f:spend(137)
 if force then f.intimidate=f.t+60 end
 local _,crit=f:hit("Pet Attack",base/f.catSpeed,"pet",nil,(force and 100 or 0)-marked(f))
 if crit and rnd(f,"frenzy swing")<.20*(f.T.frenzy or 0) then f.frenzy=f.t+8 end
 -- Timed after the hit: a Frenzy this attack starts already speeds the next one.
 f.petRate=petRate(f);f.petNext=f.t+2/f.petRate
 f:at("pet",f.petNext,petSwing)
 petPace(f)
end
-- Level 60 points of the damaging skills, low and high (spell data: base points, points a level up to
-- the rank's last level, spread). The catalog's base points miss Lava Breath's 0.442 a level.
local ROLL={Bite={81,99},Claw={43,59},LavaBreath={122.868,136.868},LightningBreath={86,98},DemoralizingScreech={24,42}}
-- A skill with no direct damage still rolls to land: a melee special for Scorpid Poison, a ranged one
-- for Web (hunter/pets.go, hitOutcome).
local function applied(f,r,ranged,src)
 local gap=5*f.diff
 local miss=max(0,5+gap*(gap>10 and .2 or .1)-f.p.rangedHit-f.hitBuff)
 local dodge=ranged and 0 or max(0,5+.1*gap-f.p.expertise-f.exp)
 local u=rnd(f,src)*100
 if u<miss then r.miss=r.miss+1;return false end
 if u<miss+dodge then r.dodge=r.dodge+1;return false end
 return true
end
-- Forever pets make one autocast decision every 800 ms. A successful cast skips a step.
local function petSkill(f)
 if f.t>=f.petEnd then return end
 local rate=10*(1+.10*(f.T.bestialDiscipline or 0))*(not f.melee and f.quick>f.t and 1.30 or 1)*(f.rapid>f.t and 1.4 or 1)
 f.focus=min(100,f.focus+(f.t-f.focusTime)*rate);f.focusTime=f.t
 local able,n={},0
 for _,key in ipairs(f.pet.skills) do
  local a=class.petSkills[key]
  if a.cost<=f.focus and f.t>=(f.petCD[key] or 0) and (key~="DustCloud" or (f.dust or 0)<=f.t) then
   n=n+1;able[n]=key
  end
 end
 -- One draw for every decision, among the skills that are ready.
 local selected=able[floor(rnd(f,"pet choice")*n)+1]
 if not selected then f:at("focus",f.t+.8,petSkill);return end
 local a=class.petSkills[selected]
 f.focus=f.focus-a.cost;f.petCD[selected]=f.t+a.cd
 if selected=="FuriousHowl" then
  if not f.p.buffs.furiousHowl then f:aura("howl",{ap=83,rap=0},a.dur) end
 elseif selected=="DustCloud" then
  f.dust=f.t+a.dur
  f.armorEffects[a.id]={total=-a.base,category="minor",expires=f.dust}
 elseif selected=="TrickstersDance" then f.dance=f.t+a.dur;petPace(f)
 elseif a.period>0 then
  local poison=selected=="ScorpidPoison"
  local r=f:record(a.name);r.casts=r.casts+1
  if applied(f,r,not poison,a.name) then
   if poison then
    f.poisonStacks=min(5,1+((f.poisonEnd or 0)>f.t and f.poisonStacks or 0))
    f.poisonEnd=f.t+a.dur
   end
   -- Both poisons state Periodic Can Crit and are no magic defense: a tick rolls the pet's melee crit
   -- and doubles (spelldata/spell.go, TickOutcome). The family's damage is physical only. Scorpid
   -- Poison's tick reads the stacks, which are gone at the tick that falls with the poison's end.
   f:dot(a.name,a.dur/a.period,a.period,function(s)
    if poison and s.t>s.poisonEnd-.001 then return end
    local m=poison and s.poisonStacks or 1
    local crit=s.petCrit+s.crit-s.diff-(s.diff==3 and 1.8 or 0)-marked(s)-2*(s.T.ferocity or 0)
    s:hit(a.name,a.base*s.petMagic*m*(s.wrath>s.t and 1.5 or 1),"petTick","Nature",crit,2,nil,rnd(s,a.name.." tick"))
   end)
  end
 else
  local magic=a.school~=1
  local school=magic and (a.school==4 and "Fire" or "Nature") or nil
  local range,u=ROLL[selected],rnd(f,a.name.." damage")
  local base=(range and range[1]+(range[2]-range[1])*u or a.base*(.88+.24*u))*(magic and f.petMagic or f.family)*(f.wrath>f.t and 1.5 or 1)
  local _,crit=f:hit(a.name,base,magic and "petSpell" or "petSkill",school,not magic and -marked(f) or nil)
  if crit and rnd(f,"frenzy skill")<.20*(f.T.frenzy or 0) then f.frenzy=f.t+8;petPace(f) end
 end
 f:at("focus",f.t+1.6,petSkill)
end
local function hawk(f)
 local name="Summon Hawk"
 local damage=f:hit(name,(81+.04*f.rap)*(1+.03*(f.T.unleashedFury or 0)),"shot",nil,2*(f.T.ferocity or 0),f.critShot)
 if damage==0 then return end
 landed(f,damage,"bow",false)
 local power=.8*(f.rap+14*(f.p.stats.bow or 0))
 local base=(.125*72.5435+power/112)*2.5/(1.15*1.02)*(1+.03*(f.T.unleashedFury or 0))*(1+.01*(f.T.focusedFire or 0))
 local stop=f.t+18
 -- A hawk stays 18 s and comes at most every 6 s: five clocks are enough for all of them.
 f.flown=(f.flown or 0)%5+1
 local key="hawk"..f.flown
 local function peck(s)
  s:hit("Hawk",base*(.78+.44*rnd(s,"Hawk damage")),"pet",nil,-marked(s))
  local t=s.t+2.5/(s.melee and s.p.rangedSpeed or haste(s))
  if t<stop then s:at(key,t,peck) end
 end
 f:at(key,f.t+.5,peck)
end
local function extra(f,name,bonus,u)
 -- The totem's strike is a main-hand special: no glancing blow, no dual-wield penalty (buffs/drivers.go).
 local dmg=f:hit(name,f:weapon(f.p.mh,name,nil,bonus),name=="Windfury" and "special" or "white",nil,nil,nil,nil,u)
 if dmg>0 then
  -- An extra attack opens the Expose Prey window like any other hit (reference logs).
  if f.T.exposePrey and rnd(f,"prey extra")<.05*f.T.exposePrey then f.prey=f.t+10 end
  f:proc("mh",true,true)
 end
end
local function melee(f,off)
 local w=off and f.p.oh or f.p.mh
 -- The weave arms Raptor Strike at a look of its rotation; the next main-hand swing takes it.
 local armed=not f.weave or f.raptorQueued
 if not off then f.raptorQueued=false end
 local strike=not off and armed and f.raptor<=f.t and f:spend(100*f.meleeCost)
 local dmg
 if strike then
  f.raptor=f.t+6
  dmg=f:hit("Raptor Strike",f:weapon(w,"Raptor Strike")+70,"special",nil,f.savage,1+(1+f.edge)^2)
 else
  -- Predator's Edge raises the critical damage of melee abilities (spell modifier 15), not of auto attacks.
  local name=off and "Off Hand" or "Main Hand"
  dmg=f:hit(name,f:weapon(w,name)*(off and .5*(1+.10*(f.T.predatorsEdge or 0)) or 1),off and "oh" or "white")
  if f.melee and dmg>0 and rnd(f,off and "quick strikes off" or "quick strikes")<.02*(f.T.deadlyAspects or 0) then f.quick=f.t+12;petPace(f) end
 end
 landed(f,dmg,off and "oh" or "mh",not strike)
end
local function swing(f)
 melee(f,false)
 -- Rapid Fire speeds melee swings as well as shots, on top of Quick Strikes (reference logs).
 f:at("swing",f.t+f.p.mh.speed/(f.p.hasteMult*f.speed*(f.t<f.quick and 1.30 or 1)*(f.t<f.rapid and 1.4 or 1)),swing)
end
local function swingOH(f)
 melee(f,true)
 f:at("off",f.t+f.p.oh.speed/(f.p.hasteMult*f.speed*(f.t<f.quick and 1.30 or 1)*(f.t<f.rapid and 1.4 or 1)),swingOH)
end
local volley
-- Rank 3 (14317 / 14315 / 1334709). The trap arms after 0.8 s and is checked every 0.4 s (traps.go).
local function armingDelay(f)
 return .8+.4*rnd(f,"trap arming")+(rnd(f,"trap arming")<.24 and .4 or 0)
end
local function explosive(f)
 local T=f.T
 local r=f:record("Explosive Trap");r.casts=r.casts+1
 local m=1+.15*(T.cleverTraps or 0)
 local miss=-8.5*(T.survivalTactics or 0)
 local delay=armingDelay(f)
 f:at("blast",f.t+delay,function(s)
  for i=1,s:targets() do
   local src=i>1 and "Explosive Trap adds" or "Explosive Trap"
   s:hit("Explosive Trap",(236.2*(1+.2445*(rnd(s,src.." damage")-.5))+.10*s.rap)*m,"spell","Fire",0,nil,miss,rnd(s,src))
   r.casts=r.casts-1
  end
  s:dot("blastArea",10,2,function(z)
   for i=1,z:targets() do z:hit("Explosive Trap",33*m,"tick","Fire",nil,nil,nil,rnd(z,i>1 and "blast adds" or "blast")) end
  end)
 end)
end
-- Resourcefulness lowers the cost of traps, Survivalist's Discipline their shared cooldown.
local function trapTimes(f)
 local T=f.T
 return 1-.30*(T.resourcefulness or 0),30*(1-.20*(T.survivalistsDiscipline or 0))-((f.p.sets[2101] or 0)>=3 and 3 or 0)
end
local function normal(w) return w.two and 3.3 or w.type=="Dagger" and 1.7 or 2.4 end
local function immolate(f)
 local T=f.T
 local r=f:record("Immolation Trap");r.casts=r.casts+1
 -- Both traps use the same arming clock. Roll the debuff only when it springs.
 f:at("armImmolation",f.t+armingDelay(f),function(z)
  if rnd(z,"Immolation Trap")*100<max(0,17-z.p.spellHit-8.5*(T.survivalTactics or 0)) then r.miss=r.miss+1;return end
  z:dot("trap",5,3,function(s) s:hit("Immolation Trap",(138+.02*s.rap)*(1+.15*(T.cleverTraps or 0)),"tick","Fire",nil,nil,nil,rnd(s,"Immolation Trap tick")) end)
 end)
end
local function bite(f)
 local w=f.p.mh
 f.biteReady=f.t+5
 local dmg=f:hit("Mongoose Bite",f:weapon(w,"Mongoose Bite",normal(w))+57,"special",nil,f.savage,2+f.edge)
 landed(f,dmg,"mh",false)
 -- The bite closes the window after its hit, so that hit cannot reopen it (mongoose_bite.go).
 f.prey=0
 if dmg>0 and f.T.laceratingStrikes then
  -- The bleed's ticks can crit like the bite itself (reference log: 36 and 83 from one bite).
  f:dot("lacerate",7,3,function(s)
   local crit=rnd(s,"Lacerating Strikes")*100<s.p.crit+s.crit-s.diff-(s.diff==3 and 1.8 or 0)
   s:hit("Lacerating Strikes",dmg*.4/7*(crit and 2+s.edge or 1),"bleed")
  end)
 end
end
local function kick(f)
 local w=f.p.mh
 -- The kick's run speed lasts 3 s (aura 1317257).
 f.kick=f.t+8-f.setCD;f.kickUp=f.t+3
 landed(f,f:hit("Strider Kick",f:weapon(w,"Strider Kick",normal(w)),"special",nil,0,2+f.edge),"mh",false)
end
local function arcane(f)
 f.hawks=0;f.arcane=f.t+6-.3*(f.T.improvedArcaneShot or 0)
 landed(f,f:hit("Arcane Shot",196+.105*f.rap,"shot","Arcane",0,f.critShot),"bow",false)
end
-- Time to cover a distance from a given moment: at Strider Kick's 30 % while its aura lasts (it outbids
-- the boot enchant), at the boots' speed afterwards.
local function trip(f,from,yards)
 local fast=7*1.3
 local covered=max(0,f.kickUp-from)*fast
 if covered>=yards then return yards/fast end
 return max(0,f.kickUp-from)+(yards-covered)/f.p.run
end
-- melee.apl: with Strider Kick's run speed up, Serpent Sting down and over 30% mana, the hunter runs out
-- past the dead zone (5 to 13.19 yards), takes the Auto Shot that is due, stings once the global cooldown
-- allows and runs back in. The swings wait for the return: the main hand lands on arrival, the off hand
-- half a swing later.
local function sortie(f)
 local t=f.t
 local out=t+trip(f,t,8.19)
 local release=out+reaction(f,"sortie")+.5/haste(f)
 local stingAt=max(out,f.gcdAt)
 -- Back after the shot and the sting: the rotation waits one look for each.
 local back=max(release,stingAt)+reaction(f,"sortie")
 back=max(back,stingAt+.3+.4*rnd(f,"sortie"))
 back=back+trip(f,back,8.19)
 f:at("shoot",release,function(s) shot(s,"Auto Shot",0,false) end)
 f:at("sortie",stingAt,function(s) if s:spend(230*s.cost) then sting(s,false) end end)
 local e=f.events.swing
 if e then e.time=max(e.time,back) end
 e=f.events.off
 if e then e.time=max(e.time,back+f.p.oh.speed/(f.p.hasteMult*f.speed*(back<f.quick and 1.30 or 1)*(back<f.rapid and 1.4 or 1))/2) end
 -- The rotation waits for the return, whichever look scheduled its next action.
 f.resume=max(back,stingAt+1.5)
 e=f.events.action
 if e and e.time<f.resume then e.time=f.resume end
end
-- The rule is read at every look while the kick's aura lasts: a sting that runs out during those 3 s
-- sends the hunter out a look later (reference traces at two targets: kick at 14.99 s, sting at 16.76 s).
local function leave(f)
 if f.kickUp>f.t and f.stung<=f.t and f.mana>.3*f.p.mana then sortie(f) end
end
local function clip(f)
 landed(f,f:hit("Wing Clip",50,"special",nil,0,2+f.edge),"mh",false)
end
-- Returns true after a cast, false when nothing can be paid for, or the wait until a skill that comes off
-- cooldown within the 400 ms queue window: it is queued, and nothing below it is cast in its place.
local function closeSkill(f)
 local t,T=f.t,f.T
 local n=f:targets()
 local trapCost,trapCD=trapTimes(f)
 local soon=t+.4
 if n>=2 and not f.O.noTrap and t>=f.trap and f:spend(520*trapCost) then
  f.trap=t+trapCD;explosive(f)
 elseif n>=5 and f.p.bow and not f.O.noVolley and t>=f.volley and f:spend(490*f.cost) then volley(f)
 elseif not f.O.noTrap and t>=f.trap and f:spend(245*trapCost) then
  f.trap=t+trapCD;immolate(f)
 elseif not f.O.noTrap and f.trap>t and f.trap<=soon and f.mana>=245*trapCost then return f.trap-t
 elseif f.prey>t and f.biteReady<=t and f:spend(65*f.meleeCost) then bite(f)
 elseif f.biteReady>t and f.biteReady<=soon and f.prey>f.biteReady and f.mana>=65*f.meleeCost then return f.biteReady-t
 elseif T.striderKick and f.kick<=t and f:spend(100*f.meleeCost) then
  kick(f)
  f.gcdAt=t+1.5
  if f.melee and f.p.bow and not f.O.noSting and f.mana>.3*f.p.mana then
   if f.stung<=t then sortie(f)
   elseif f.stung<f.kickUp then f:at("leave",f.stung+reaction(f,"leave")*rnd(f,"leave"),leave) end
  end
 elseif T.striderKick and f.kick>t and f.kick<=soon and f.mana>=100*f.meleeCost then return f.kick-t
 elseif T.summonHawk and f.arcane<=t and f.p.bow and f:spend(189*f.cost) then
  hawk(f);f.arcane=t+6
 elseif T.summonHawk and f.p.bow and f.arcane>t and f.arcane<=soon and f.mana>=189*f.cost then return f.arcane-t
 elseif f:spend(80*f.meleeCost) then clip(f)
 else return false end
 return true
end
local function cast(f,name,seconds,bonus,cost)
 local finish=f.t+seconds/haste(f)
 f.casting=finish
 f:at("cast",finish,function(s)
  if s:spend(cost*s.cost) then shot(s,name,bonus,true) end
 end)
end
function volley(f)
 local delay=1/f.p.hasteMult
 local r=f:record("Volley");r.casts=r.casts+1
 f.volley=f.t+30;f.casting=f.t+6*delay;f.channelEnd=f.casting
 for _,key in ipairs({"shoot","swing","off"}) do
  local e=f.events[key];if e then e.time=max(e.time,f.casting) end
 end
 f:dot("volley",6,delay,function(s)
  if DeltaSimEngine.ReturnAt(s.p.target,s.t) then s.channelEnd=0;return end
  if s.channelEnd==0 then return end
  for i=1,s:targets() do
   s:hit("Volley",112+.03*s.rap,"shot","Arcane",0,s.critShot,nil,rnd(s,i>1 and "Volley adds" or "Volley"))
   r.casts=r.casts-1;r.ticks=r.ticks+1
  end
 end)
end
-- Melee weave, ported from weave_common.apl.siml and default.apl.siml of the reference. The hunter shoots
-- from 13.19 yards, walks to 4.99 once Auto Shot has gone off, swings, and walks back out. The rotation
-- looks every reaction time (150-350 ms) and a spell can be queued up to 400 ms before it comes ready.
local SPOT,CLOSE,EDGE,REACH,PULL=13.19,4.99,5,5+8-4/3,25
local look,loose
local function where(f)
 if f.t>=f.moveEnd then return f.dist end
 return f.moveFrom+(f.dist-f.moveFrom)*(f.t-f.moveStart)/(f.moveEnd-f.moveStart)
end
local function wind(f)
 f.windEnd=f.t+.5/haste(f)
 if f.natural==0 then f.natural=f.windEnd end
 f:at("shoot",f.windEnd,loose)
end
-- Auto Shot winds up a full ranged swing after the last shot or melee swing, never on the move, and a
-- reaction after a walk that ended with the shot overdue (core/attack.go).
local function aim(f)
 if f.windEnd>0 then return end
 if f.t<f.moveEnd or f.dist<REACH then
  if f.events.shoot then f.events.shoot.time=math.huge end
  return
 end
 f:at("shoot",max(f.natural-.5/haste(f),f.reactUntil,f.pauseUntil),wind)
end
function loose(f)
 f.windEnd=0
 f.natural=f.t+f.p.bow.speed/haste(f)
 shot(f,"Auto Shot",0,false);f.lastShot=f.t
 -- Weaves Made: one window in ten is not taken.
 f.takeWindow=rnd(f,"weave window")>=.10
 if rnd(f,"quick shots")<.02*(f.T.deadlyAspects or 0) then f.quick=f.t+12 end
 aim(f)
 local e=f.events.action
 if f.t>=f.blocked and e.time>f.t+.35 then e.time=f.t+reaction(f,"after shot") end
end
-- Rapid Fire speeds melee swings too. A swing takes the speed of the moment it starts.
local function quickness(f) return f.p.hasteMult*f.speed*(f.t<f.rapid and 1.4 or 1) end
local function swingOff(f)
 if where(f)>EDGE then return end
 f.ohAt=f.t+f.p.oh.speed/quickness(f)
 melee(f,true)
 f:at("off",f.ohAt,swingOff)
end
local function swingMain(f)
 if where(f)>EDGE then return end
 f.mhAt=f.t+f.p.mh.speed/quickness(f)
 f.lastMelee=f.t;f.swung=true
 -- A melee swing restarts the ranged auto: the next shot goes off a full ranged swing after it.
 f.windEnd=0;f.natural=f.t+f.p.bow.speed/haste(f);aim(f)
 melee(f,false)
 f:at("swing",f.mhAt,swingMain)
 -- The swing wakes the rotation at once, unless a wait holds it.
 if f.t>=f.blocked then look(f) end
end
local function arrive(f)
 -- The off hand's next swing comes no sooner than half a swing after the attack starts.
 if f.p.oh then
  f.ohAt=max(f.ohAt,f.t+f.p.oh.speed/quickness(f)/2)
  f:at("off",f.ohAt,swingOff)
 end
 f:at("swing",max(f.t,f.mhAt),swingMain)
end
local function halt(f)
 if f.dist>=REACH then
  if f.natural-.5/haste(f)<=f.t then f.reactUntil=f.t+reaction(f,"halt") end
  aim(f)
 end
end
local function walk(f,to)
 local from=where(f)
 f.moveFrom,f.dist,f.moveStart=from,to,f.t
 f.moveEnd=f.t+math.floor(math.abs(to-from)/f.p.run*1000)/1000
 -- Moving cancels a running wind-up: the shot waits for the walk to end.
 f.windEnd=0;aim(f)
 f:at("stop",f.moveEnd,halt)
 if to<=EDGE and from>EDGE then f:at("edge",f.t+(from-EDGE)/f.p.run+.000001,arrive) end
end
-- The line of default.apl the rotation would press now and when it can go off: now, or within the queue
-- window. 'only' asks about one line, for the spell queued earlier.
local function choose(f,only)
 local t,T,O=f.t,f.T,f.O
 local g,soon=max(f.gcd,t),t+.4
 if g>soon then return end
 local d=where(f)
 local near,far,still=d<=EDGE,d>=REACH,t>=f.moveEnd
 local n=f:targets()
 local mana=f.mana
 local trapCost=trapTimes(f)
 if (not only or only==1) and t>=f.mark and mana>=60 then return 1,g end
 if near then
  if (not only or only==2) and n>=2 and not O.noTrap and f.trap<=soon and mana>=520*trapCost then return 2,max(g,f.trap) end
  if (not only or only==4) and T.striderKick and f.kick<=soon and mana>=100*f.meleeCost then return 4,max(g,f.kick) end
  if (not only or only==5) and f.prey>t and f.biteReady<=soon and mana>=65*f.meleeCost then return 5,max(g,f.biteReady) end
  if (not only or only==6) and not O.noTrap and f.trap<=soon and mana>=245*trapCost then return 6,max(g,f.trap) end
  if (not only or only==7) and (not T.striderKick or f.kick-t>1.5) and mana>=80*f.meleeCost then return 7,g end
 end
 if not far then return end
 if (not only or only==3) and n>=5 and still and not O.noVolley and f.volley<=soon and mana>=490*f.cost then return 3,max(g,f.volley) end
 if (not only or only==8) and n>=2 and still and not O.noMulti and f.multi<=soon and mana>=239*f.cost then return 8,max(g,f.multi) end
 if mana>=230*f.cost and not O.noSting then
  if (not only or only==9) and f.stung<=t then return 9,g end
  if (not only or only==10) and n>1 and mana>.5*f.p.mana then
   for i=2,min(n,3) do if (f.secondary[i] or 0)<=t then f.second=i;return 10,g end end
  end
 end
 if mana>=189*f.cost and f.arcane<=soon then
  if (not only or only==11) and T.summonHawk and f.hawks<2 then return 11,max(g,f.arcane) end
  if (not only or only==12) and not O.noArcane then return 12,max(g,f.arcane) end
 end
 if not still then return end
 -- Raptor Strike ready: the half-second Multi-Shot, so the walk in waits for nothing. Otherwise Aimed
 -- Shot, which shares its cooldown.
 local multi=not O.noMulti and f.multi<=soon and mana>=239*f.cost
 if (not only or only==13) and multi and f.raptor<=t then return 13,max(g,f.multi) end
 if (not only or only==14) and not O.noAimed and f.aimed<=soon and mana>=310*f.cost then return 14,max(g,f.aimed) end
 if (not only or only==15) and multi then return 15,max(g,f.multi) end
end
local function press(f,line)
 local t,T=f.t,f.T
 local trapCost,trapCD=trapTimes(f)
 f.gcd=t+1.5
 if line==1 then f:spend(60);f.mark=t+120
 elseif line==2 then f:spend(520*trapCost);f.trap=t+trapCD;explosive(f)
 elseif line==3 then
  f:spend(490*f.cost);volley(f)
  f.windEnd=0;f.pauseUntil=f.casting;aim(f)
 elseif line==4 then f:spend(100*f.meleeCost);kick(f)
 elseif line==5 then f:spend(65*f.meleeCost);bite(f)
 elseif line==6 then f:spend(245*trapCost);f.trap=t+trapCD;immolate(f)
 elseif line==7 then f:spend(80*f.meleeCost);clip(f)
 elseif line==9 then f:spend(230*f.cost);sting(f,false)
 elseif line==10 then f:spend(230*f.cost);sting(f,false,f.second)
 elseif line==11 then f:spend(189*f.cost);hawk(f);f.arcane=t+6;f.hawks=f.hawks+1
 elseif line==12 then f:spend(189*f.cost);arcane(f)
 elseif line==14 then cast(f,"Aimed Shot",2,359,310);f.aimed=f.casting+6-f.setCD;f.multi=f.aimed
 else cast(f,"Multi-Shot",.5,9,239);f.multi=f.casting+6-f.setCD;f.aimed=f.multi end
end
local function fire(f)
 local line=f.queue;f.queue=nil
 if line and f.t>=f.casting then
  local same,at=choose(f,line)
  if same and at<=f.t then press(f,same) end
 end
 -- The rotation goes on from a queued spell at once.
 look(f)
end
function look(f)
 local t,T,O=f.t,f.T,f.O
 -- A cast or a channel holds the rotation until it ends.
 if t<f.casting then f:at("action",f.casting+.000000001,look);return end
 local wait=reaction(f,"look")
 local d=where(f)
 -- A major cooldown goes out with the global cooldown ready.
 if not O.noRapid and d>EDGE and t>=5 and t>=f.rapidAt and t>=f.gcd and f:spend(100) then
  f.rapid=t+15;f.rapidAt=t+300-60*(T.rapidKilling or 0);petPace(f)
  aim(f);f:at("rapidEnd",f.rapid,aim)
 end
 -- Raptor Strike is armed from anywhere, so the first swing on arrival takes it.
 if not f.raptorQueued and f.raptor<=t and f.mana>=100*f.meleeCost then f.raptorQueued=true end
 local line,at=choose(f)
 if line then
  if at<=t then press(f,line) else f.queue=line;f:at("queue",at+.000000001,fire) end
  if t<f.casting then f:at("action",f.casting+.000000001,look);return end
 end
 local moving=t<f.moveEnd
 local near=d<=EDGE
 local after=t+wait
 local held=false
 if not f.swung and d~=SPOT then
  -- The walk in at the pull: to the spot between Auto Shots, a wait after each look.
  local due=d>=REACH and (f.windEnd>0 or f.natural-.5/haste(f)-t<=wait or t-f.lastShot<wait)
  if moving then
   if f.dist==SPOT and due then f.dist=d;f.moveEnd=t;f.events.stop.time=math.huge;halt(f) end
  elseif not due then walk(f,SPOT) end
  held=true
 elseif not moving then
  local left=f.gcd-t
  local toKick=max(left,f.kick-t)
  if near and left>0 and left<=.4 then
   -- In melee with the global cooldown about to end: wait, so the melee key goes out before leaving.
   after=f.gcd;held=true
  elseif near and T.striderKick and toKick>0 and toKick<=.4 and f.mana>=100*f.meleeCost then
   after=t+toKick;held=true
  elseif f.lastShot<f.lastMelee then
   if d~=SPOT then walk(f,SPOT) end
  elseif f.takeWindow and d~=CLOSE then walk(f,CLOSE) end
 end
 if held then f.blocked=after
 elseif f.gcd>t and f.gcd<after then after=f.gcd end
 f:at("action",after,look)
end
-- melee.apl "Walk in": from 25 yards into melee between Auto Shots, with a look every reaction time. The
-- hunter stands still while a wind-up is close or running and for a reaction after each shot, as long as
-- the target is in shot range. Returns when it arrives and when it leaves shot range.
local function approach(f,from)
 -- A walk that starts after 5 s, behind an opening Volley, starts with Rapid Fire: the rotation presses it
 -- at that same look. The shot already winding up keeps its length, the following ones are timed with the
 -- 40 %, so the walk stops for a shot every 1.4 s and not every 2 s (reference traces at eight targets).
 local fast=(from>=5 and not f.O.noRapid and f.mana>=100) and 1.4 or 1
 local run,wound,period=f.p.run,.5/haste(f),f.p.bow.speed/(haste(f)*fast)
 local again=wound/fast
 local t,d,moving=from,PULL,false
 local windAt,release,last=from,from+wound,-9
 local reach=0
 f:at("shoot",release,shoot)
 for look=1,200 do
  local r=reaction(f,"approach")
  if not moving then
   if not release and windAt<=t and d>=REACH then release=t+again end
   if release and release<=t then
    if release>from+wound then
     local at=release
     f:at("shoot"..look,at,function(s) shot(s,"Auto Shot",0,false) end)
    end
    last=release;windAt=release+period-again;release=nil
   end
  end
  local due=d>=REACH and (release~=nil or windAt-t<=r or t-last<r)
  if moving and due then
   moving=false
   release=max(windAt,t)+again
  elseif not moving and not due then moving=true end
  if moving then
   local step=run*r
   if d>=REACH and d-step<REACH then reach=t+(d-REACH)/run end
   if d-step<=EDGE then return t+(d-EDGE)/run,reach end
   d=d-step
  end
  t=t+r
 end
 return t,reach
end
local poll=.25
local function priority(f)
 local t,T=f.t,f.T
 local gcd=1.5
 local n=f:targets()
 local second
 -- Serpent Sting on up to three targets: at range, and on the melee hunter's way in while mana is above half.
 if n>1 and not f.O.noSting and (not f.melee or t<f.reach and f.mana>.5*f.p.mana) then
  for i=2,min(n,3) do if (f.secondary[i] or 0)<=t then second=i;break end end
 end
 local behind=f.mana/f.p.mana<1-t/f.duration-.20
 -- melee.apl sends the cooldowns out from 5 s on, with the global cooldown ready.
 if f.melee and not f.O.noRapid and t>=5 and t>=f.rapidAt and f:spend(100) then
  f.rapid=t+15;f.rapidAt=t+300-60*(T.rapidKilling or 0);petPace(f)
 end
 if t>=f.mark and f:spend(60) then
  -- Hunter's Mark lasts two minutes and was cast 22 s before the pull: one global cooldown to renew it.
  f.mark=t+120
 elseif f.melee and t<f.arrival then
  -- Instants on the way in, while the target is still in shot range.
  if t<f.reach and not f.O.noSting and f.stung<=t and f:spend(230*f.cost) then sting(f,false)
  elseif second and f:spend(230*f.cost) then sting(f,false,second)
  elseif t<f.reach and not f.O.noArcane and f.arcane<=t and f:spend(189*f.cost) then arcane(f)
  else gcd=min(poll,f.arrival-t) end
 elseif f.melee then
  local done=closeSkill(f)
  if not done then gcd=poll elseif done~=true then gcd=done end
 elseif n>=4 and not f.melee and not f.O.noVolley and t>=f.volley and f:spend(490*f.cost) then volley(f)
 elseif (n>1 and not f.O.noMulti or n==1 and f.O.multi) and not f.melee and f.multi<=t and f.mana>=239*f.cost then
  cast(f,"Multi-Shot",.5,9,239);f.multi=f.casting+6-f.setCD;f.aimed=f.multi
 elseif not f.O.noSting and f.stung<=t and f:spend(230*f.cost) then sting(f,false)
 elseif second and f:spend(230*f.cost) then sting(f,false,second)
 elseif not f.O.noSting and f.stung<=t and not f.melee and f:spend(80*f.cost) then sting(f,true)
 elseif T.summonHawk and f.arcane<=t and f.hawks<2 and f:spend(189*f.cost) then
  hawk(f);f.arcane=t+6;f.hawks=f.hawks+1
 elseif not f.O.noArcane and f.arcane<=t and f:spend(189*f.cost) then arcane(f)
 elseif not f.O.noAimed and f.aimed<=t and not behind and f.mana>=310*f.cost then
  cast(f,"Aimed Shot",2,359,310);f.aimed=f.casting+6-f.setCD;f.multi=f.aimed
 elseif not f.O.noAimed and f.aimed<=t and f.mana>=75*f.cost then
  cast(f,"Aimed Shot (R1)",2,49,75);f.aimed=f.casting+6-f.setCD;f.multi=f.aimed
 elseif T.sniperShot and t>=f.sniper and f.mana>=365*f.cost then
  cast(f,"Sniper Shot",4,590,365);f.sniper=f.casting+15
 else
  -- Nothing is affordable or ready: look again after a reaction time, as the reference rotation does.
  -- Polling this finely matters at low mana, where Aimed Shot (R1) becomes affordable just before the sting.
  gcd=poll
  -- A cooldown is taken the moment it ends; only the sting waits for the next look.
  for _,v in ipairs({f.arcane,f.aimed,f.sniper}) do if v>t then gcd=min(gcd,v-t) end end
 end
 if gcd==1.5 then f.gcdAt=t+1.5 end
 -- A sortie holds the rotation until the hunter is back in melee.
 local resume=f.resume or 0
 f.resume=nil
 f:at("action",max(f.casting+.000001,t+gcd,resume),priority)
end
function D.start(f)
 local p,T,O=f.p,f.T,f.O
 -- A hybrid without a ranged weapon has nothing to weave around: it stays in melee.
 f.weave=O.style=="sv_weave" and p.bow~=nil
 f.melee=O.style=="sv_melee" or O.style=="sv_weave" and not p.bow
 local pet=class.families[O.pet];f.pet=pet
 f.damage=(pet and 1+.01*(T.focusedFire or 0) or T.loneWolf and 1.15 or 1)
 if (p.target.mob or 0)>0 then f.damage=f.damage*(1+.01*(T.improvedTracking or 0)) end
 f.multiplier=multiplier;f.extra=extra
 f.rangedDamage=1+.01*(T.rangedWeaponSpecialization or 0)
 f.cost=1-.03*(T.efficiency or 0);f.meleeCost=1-.30*(T.resourcefulness or 0)
 f.castingRegen=.25*(T.bestialDiscipline or 0)
 f.edge=.06*(T.predatorsEdge or 0);f.savage=2*(T.savageStrikes or 0)
 f.critShot=2+.06*(T.mortalShots or 0)
 f.setCD=(p.sets[2101] or 0)>=5 and 1 or 0
 f.ammo=O.ammo or 17.5
 f.rap=f.rap+90+(f.melee and 0 or 110)
 if f.melee then f.ap=f.ap+110 end
 f.rapid,f.quick,f.casting,f.stung,f.hawks=0,0,0,0,0
 f.aimed,f.multi,f.arcane,f.raptor,f.prey,f.kick,f.biteReady,f.trap=0,0,0,0,0,0,0,0
 f.lastMelee=-1;f.volley=0;f.secondary={};f.mark=98
 f.sniper=math.huge
 if not O.noRapid and not f.weave and not f.melee then f:at("rapid",5,rapid) end
 f.rapidAt,f.arrival,f.reach,f.kickUp,f.gcdAt=0,0,0,0,0
 if T.sniperShot and not f.melee and f:spend(365*f.cost) then
  shot(f,"Sniper Shot",590,true);f.sniper=15
 end
 if f.weave then
  f.dist,f.moveFrom,f.moveStart,f.moveEnd=PULL,PULL,0,0
  f.gcd,f.blocked,f.windEnd,f.natural,f.reactUntil,f.pauseUntil=0,0,0,0,0,0
  f.mhAt,f.ohAt,f.lastShot,f.lastMelee=0,0,-1,-2
  f.takeWindow=true
  aim(f)
 elseif f.melee then
  -- The walk in from 25 yards: straight in without a ranged weapon, between Auto Shots with one.
  f.arrival=(PULL-EDGE)/p.run
  if p.bow then
   -- Five or more targets: melee.apl opens with Volley from the pull range, then walks in.
   local from=0
   if f:targets()>=5 and not O.noVolley and f:spend(490*f.cost) then volley(f);from=f.casting end
   f.arrival,f.reach=approach(f,from)
  end
  f:at("swing",f.arrival,swing)
  -- The off hand's first swing comes half a swing after the attack starts.
  if p.oh then f:at("off",f.arrival+p.oh.speed/(p.hasteMult*f.speed)/2,swingOH) end
 elseif p.bow then f:at("shoot",.5/haste(f),shoot) end
 f.petCrit=max(p.crit,p.rangedCrit)+2*(T.ferocity or 0)
 if pet then
  -- The swing before attack power, then two seconds of the pet's attack power: its own and a tenth of
  -- its owner's, kept from the summon (hunter/pets.go).
  f.petSwing=2*.7*72.5435
  f.petPower=2*(.3*72.5435+.1*max(p.ap,p.rap)/14)
  f.family=(p.petBonus or 1)*1.25*(1+pet.bonus/100)*(1+.01*(T.focusedFire or 0))*(1+.03*(T.unleashedFury or 0))/(T.loneWolf and 1.15 or 1)
  -- Tamed Pet Passive raises physical damage alone (school mask 1): breaths and poisons go without it.
  f.petMagic=f.family/(1+pet.bonus/100)
  f.catSpeed=(O.pet=="Cat" and 1.25 or 1)*(O.cobra and 1.30 or 1)
  f.dance=0;f.petCD={};f.petEnd=f.duration*(O.uptime or 1)
  -- The pet starts where the hunter stands (5 yards for the melee style, 12 otherwise) and runs in at
  -- 8 yards a second. Dash or Dive (20 focus, +80%) opens for every family but two: the Boar charges
  -- (35 focus, +290%, 490 attack power for its first swing) and the Core Hound has Bestial Swiftness
  -- alone (+30%, which an opener replaces). Its rotation looks again every reaction time on the way and
  -- autocast starts at the first look in reach. Under the opener's 1.5 s global cooldown, one or two
  -- 800 ms steps pass before the first skill (hunter/pets.go).
  local opener=not f.melee and (O.pet=="Boar" and 3.9 or O.pet~="CoreHound" and 1.8)
  local arrive=f.melee and .1 or 7/(8*(opener or 1+.3*(T.bestialSwiftness or 0)))
  f.frenzy,f.wrath,f.focusTime=0,0,0
  f.focus=opener==3.9 and 65 or opener and 80 or 100
  f.charge=opener==3.9 and 490/7 or 0
  local first=0
  if not f.melee then
   while first<arrive do first=first+reaction(f,"pet start") end
   if opener then first=first+(first+.8>=1.5 and .8 or 1.6) end
  end
  f.petNext,f.petRate=0,1
  f:at("pet",arrive,petSwing);f:at("focus",first,petSkill)
  if T.bestialWrath then f:at("wrath",5,bestial) end
 end
 -- An opening Volley holds the rotation until its channel ends: nothing is cast under it.
 f:at("action",f.casting,f.weave and look or priority)
end
