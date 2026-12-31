-- Event clock and combat table used by the two mana classes.
-- E.Run plays the series (Engine.lua). E.NewFight prepares a profile once and returns the function that plays a
-- fight, as for the Rogue (Abilities.lua): what the engine reads often is a local of that function. `f` holds
-- what the engine shares with HunterCombat.lua and PaladinCombat.lua, `k` the functions it lends them.
local class=DeltaSimClasses.active
local D=class and class.engine=="mana" and class.combat
if not D then return end
local E,I=DeltaSimEngine,DeltaSimItems
local min,max,floor,huge=math.min,math.max,math.floor,math.huge
local MOD,MUL=E.MOD,E.MUL
-- Kinds of effect that need no number to be played.
local played={extra=true,armor=true,taken=true,strike=true,whelp=true,shahram=true,mana=true,guardian=true,medallion=true,badge=true,infused=true,refocus=true,form=true,frail=true,guard=true}
-- Does his pet keep the creature busy? It looks at the pet then, and shows him its back or its side. Nobody has one before level 10.
local function baits(p) return D.hunter and (p.level or 60)>=10 and class.families[p.options.pet]~=nil end
function E.Prepare(p)
 local c={profile=p,procs={},uses={},effects={}}
 local F=p.options.style=="tank" and DeltaSimFoe or nil -- a tank stands in front of his boss
 c.front=F and true or p.target.front
 local seen=baits(p) and {} or F and c or p.target -- the side of the creature that his own effects meet
 local copies,pressed={},{}
 -- One aura whose statistics are in two tables, what it gives to all and what it gives to a tank, stays one effect.
 local function joined(a)
  for _,q in ipairs(c.procs) do if a.kind=="buff" and q.def.kind=="buff" and q.def.spell==a.spell then
   local one,stats={},{}
   for k,v in pairs(q.def) do one[k]=v end
   for _,from in ipairs({one.stats,a.stats}) do for k,v in pairs(from) do stats[k]=v end end
   one.stats,q.def=stats,one
   return true
  end end
 end
 local function effect(data,slot,id,more)
  if not data then return end
  local use=data.onUse
  if data.manaPotion then c.manaPotion=data.manaPotion end
  -- What is thrown from eight yards at least never is in melee, and what burns around its wearer reaches nobody from afar.
  local style=D.hunter and p.options.style
  if use and (use.minRange and (not style or style=="sv_melee") or use.near and style and style~="sv_melee" and (use.planted or style~="sv_weave")) then use=nil end
  if use and id and pressed[id] then use=nil end
  if use and (use.stats and use.dur or use.damage and use.custom or use.step or use.observed and p.rates["summon"..use.observed] or played[use.custom or 0]) then
   if id then pressed[id]=true end
   c.uses[#c.uses+1]={id=id,def=use,name=data.name or use.label or ("#"..use.spell)};c.effects[#c.effects+1]=use.label or data.name
   if use.custom=="guardian" then c.calls=true end
  end
  for _,own in ipairs(data.procs or {}) do
   local a=E.faced(own,seen)
   local ppm=a and (a.ppm or (a.rateKey and p.rates[a.rateKey])) or 0
   local slow=a and a.stats and (a.stats.haste or 0)<0 -- on the target
   if a and not slow and (ppm>0 or a.chance or a.foePpm) and not (more and joined(a)) and ((a.kind=="damage" and (a.min or a.dot)) or a.kind=="mana" or (a.kind=="buff" and a.stats and a.dur) or played[a.kind]) then
    if a.hears=="spell" then c.spellProcs=true elseif a.kind=="whelp" then c.calls=true end
    local name=a.label or data.name or ("#"..a.spell)
    local hand=slot==18 and "bow" or slot==17 and "oh" or "mh"
    -- The streams follow the effect and the hand that holds it, wherever the piece stands in this list.
    local id=tostring(a.spell or name)..(a.hears=="weapon" and hand or "")
    copies[id]=(copies[id] or 0)+1
    if copies[id]>1 then id=id.."#"..copies[id] end
    c.procs[#c.procs+1]={def=a,ppm=ppm,hand=hand,name=name,id=id}
    c.effects[#c.effects+1]=name
   end
  end
 end
 for _,s in ipairs(DeltaSimProfiles.slots) do
  effect(DeltaSimProfiles.itemEffect(p.equipment[s],p.target),s,p.equipment[s]);effect(I.enchants[p.ench[s]],s)
  if F then effect(F.pieces[p.equipment[s]],s,p.equipment[s],true);effect(F.enchants[p.ench[s]],s,nil,true) end
 end
 if F and p.consumes[F.brew.id] and not p.target.giftOfArthas then effect({procs={F.brew.row}}) end
 -- The bonuses that every class shares, always in the same order.
 local worn={}
 for id in pairs(p.sets or {}) do if I.sets[id] and I.sets[id].shared or F and F.setProcs[id] then worn[#worn+1]=id end end
 table.sort(worn)
 for _,id in ipairs(worn) do
  local own=F and F.setProcs[id]
  local bonuses=type(own)=="table" and own or DeltaSimProfiles.setEffect(id,p.target).bonuses
  for pieces=1,p.sets[id] do if bonuses[pieces] then effect(bonuses[pieces],16) end end
 end
 -- Touch of the Grave: a share of the health of the Undead, that nothing strengthens, on what he does himself and never on what
 -- his weapon or a piece sets off (core/racials.go).
 if p.race=="Undead" then
  local harm=.04*p.maxHealth/(p.target.curseOfElements and 1.10 or 1)
  local all={mhWhite=true,mhSpecial=true,ohWhite=true,ohSpecial=true,spellSpecial=true}
  c.procs[#c.procs+1]={def={spell=1260189,kind="damage",school="Shadow",magic=true,hears=all,chance=.2,icd=15,min=harm,max=harm},ppm=0,hand="mh",name="Touch of the Grave",id="1260189"}
  c.effects[#c.effects+1],c.spellProcs="Touch of the Grave",true
 end
 if DeltaSimUseOrder then DeltaSimUseOrder.sort(c.uses) end
 if F then D.guard(c,p) end
 return c
end
function E.NewFight(c)
 local p=c.profile
 local T,record=p.talents,c.record
 -- Levels of the target above his. At level 60 the addon offers none below: they count as his own there.
 local level=p.level or 60
 local diff=max(level<60 and -10 or 0,min(3,(p.target.level or 63)-level))
 -- What armor is weighed against, 5,500 at level 60 (core/spell_resistances.go).
 local constant=400+85*level
 local perAgility,perIntellect=p.perAgility or D.hunter and .0189 or .0506,p.perIntellect or D.hunter and .0165 or .0167
 -- What the levels, and the points of weapon skill that a hand lacks, take from its critical strikes: a fifth of a point each, a
 -- twenty-fifth back for each below. A target three levels above takes 1.8 more from what neither the class nor Agility gives
 -- (core/target.go): at level 60 nearly everybody has as much, but for a Hunter who strikes without a talent for it, and a judgement of
 -- a Paladin who holds, which Conviction forgets. Lower down, only what he has.
 local function dulled(behind) return behind>0 and behind/5 or behind/25 end
 local heavy=diff>=3 and 1.8 or 0
 local eased=heavy>0 and (level<60 or D.hunter and min(p.crit,p.rangedCrit)-p.agiCrit-p.baseCrit<heavy or c.tank and p.crit-p.agiCrit-p.baseCrit-2*(T.conviction or 0)<heavy) and function(crit,less) return max(0,min(heavy,crit-p.agiCrit-p.baseCrit-(less or 0))) end
 -- The creature in front of a Hunter (p.target.front) looks at the pet that holds it, or at him when he has none. And it never blocks a
 -- shot: none of 70,000 in real fights, where WoWSims has its bosses stop one in twenty (docs/AVANT-60.md).
 local archer,bait=D.hunter,baits(p)
 -- What comes back in two minutes or more, a talent, a power of his people or a worn piece: who fights one creature after the other seldom
 -- has it. options.cooldowns says whether it is played. Before level 60, in front of the target, it is not unless it says so.
 local long=p.options.cooldowns
 if long==nil then long=not (level<60 and p.target.front) end
 local R -- the streams of the running fight (Engine.lua)
 local function roll(name) local s=R[name]*MUL%MOD;R[name]=s;return s/MOD end
 -- Shared with the class: mana and stat bonuses of the moment, what its rotation tells the engine.
 -- furor: what Blood Fury makes of the attack power and of the spell power, those that come while it lasts included.
 local f={duration=0,mana=0,ap=0,rap=0,sp=0,crit=0,speed=1,swift=1,pack=1,marked=0,furor=1}
 local t=0
 -- Regeneration: the last mana spent, the end of a channel, Resourcefulness, Rapid Recuperation's window.
 local lastSpent,channelEnd,resourceUntil,recuperateFrom,recuperateUntil=-10,0,0,0,0
 local hitBuff,exp,phys,spellHit,arp=0,0,0,0,0
 -- `stats` changes with every buff: each attack keeps its table for one value of it.
 local stats,armor,armorUntil,bare,bite=0,1,-1,0,1 -- bite: the same multiplier for a pet
 local armorEffects,ready,active,fades={},{},{},{}
 local delivery,ascend,unstable,casting,juju
 local shadowReady,windReady,tortureEnd,tortureStacks=0,0,0,0
 -- What the class adds: scale(school, mode, name) its damage multiplier, onCrit, onCast, extra (an extra main-hand
 -- attack), distance() to the target, paced(t) when a buff changed the attack speed. For a tank (Foe.lua): foe, what strikes him,
 -- parried() when it parries him, hallows, the records of his Holy damage in the order they were made, adds(n) threat, fed(n) mana that is threat, bomb(blast, def)
 -- to throw his explosive himself, over() at the end.
 local own={}
 local spellProcs
 -- What the target takes more from every physical blow, what a buff adds to the critical strikes of spells, the two trinkets
 -- that count hits, the trinket that waits for a critical strike, the blade that strikes again after a miss.
 local thorn,keen,lone=0,0,0 -- lone: critical strikes that a pet does not share
 local frail=1 -- what the target takes more from every spell
 local medallion,badge,sharp,again,form
 local X -- the creatures that a piece calls (Extras.lua)
 local thirst,drinkAt=nil,0 -- the mana potion and the pieces that give mana back, and when the next one may be used

 ------------------------------------------------------------------------------
 -- Clocks. One slot per key, in the order of their first use in the fight: at one instant the first slot goes first.
 ------------------------------------------------------------------------------
 local count,times,plays,direct,slots=0,{},{},{},{}
 local moved=true -- an appointment changed: the earliest one has to be found again
 -- The looks of the rotation have a clock apart. A look that found nothing to do says when the next one can find
 -- something: not before `restUntil`, nor with less mana than `restMana`. Until then the clock looks for it.
 local lookAt,lookOrder,resting,restUntil,restMana,restCut,restRoll=huge,0,false,0,0,huge,nil
 local pauseAt=p.target.pauseAt or huge
 local pauseEnd=p.target.pauseAt and p.target.pauseAt+(p.target.pauseLen or 0) or huge
 local held={cast=true,shoot=true,main=true,swing=true,off=true,execute=true}
 -- play(t) runs at that time, not before now. A key has one appointment: a new one replaces it.
 local at
 at=function(key,when,play)
  local i=slots[key]
  if not i then
   i=count+1;count=i
   slots[key]=i
   direct[i]=held[key]
  end
  times[i]=when<t and t or when
  plays[i]=play;moved=true
 end
 -- The tests follow a fight through E.trace: attack(t, name, mode, amount, f, own), landed(t, name, mode, dealt, critical, f),
 -- spend(t, mana) and at(t, key, when, play). It is read here once: without it a fight costs nothing more.
 local trace=E.trace
 if trace and trace.at then
  local plain=at
  at=function(key,when,play) trace.at(t,key,when,play);plain(key,when,play) end
 end
 -- The next look of the rotation. At one instant it takes its turn like any other appointment.
 local function look(when)
  if lookOrder==0 then lookOrder=count+1;count=lookOrder;times[lookOrder]=huge end
  lookAt=when<t and t or when
 end
 -- Every look until then waits 250 ms, or a reaction drawn from the stream `src`, never past `cut`.
 local function rest(mana,till,cut,src)
  resting,restMana,restUntil,restCut,restRoll=true,mana,till,cut or huge,src
 end
 local function wake() resting=false end
 -- Changes the time of an appointment that was made before, and reads it.
 local function move(key,when) local i=slots[key];if i then times[i]=when;moved=true end end
 local function due(key) local i=slots[key];return i and times[i] end
 -- `n` pulses every `interval` seconds. Starting one again replaces the previous one.
 local dots={}
 local function dot(key,n,interval,play,travel)
  local d=dots[key]
  if not d then
   d={};dots[key]=d
   d.pulse=function(now)
    d.play(now)
    d.left=d.left-1
    if d.left>0 then at(key,now+d.interval,d.pulse) end
   end
  end
  d.left,d.interval,d.play=n,interval,play
  at(key,t+interval+(travel or 0),d.pulse)
 end
 local enc=p.target
 local crowd=enc.count and enc.count>=2 and min(8,floor(enc.count)) or 1
 local crowdFrom,crowdTo=enc.addStart or 0,enc.addEnd or huge
 local function targets()
  if crowd==1 or t<crowdFrom or t>=crowdTo then return 1 end
  return crowd
 end

 ------------------------------------------------------------------------------
 -- Mana and buffs
 ------------------------------------------------------------------------------
 local fullMana=p.mana
 local scarce=.06*fullMana -- under it, the bar looks empty (c.dry, read by E.Run)
 local function gain(amount)
  local mana=f.mana+amount
  f.mana=mana<fullMana and mana or fullMana
 end
 -- What a drink, a stone or a piece gives back: for a tank, what fits in the bar is threat too.
 local function fill(amount)
  local was=f.mana
  gain(amount)
  if own.fed then own.fed(f.mana-was) end
 end
 -- Mana comes back by tenths of a second, and up to the very moment when some is paid or when what brings it back changes
 -- (core/mana.go, creditManaTicks and creditManaRegen).
 local credit
 local credited=0
 local spend
 spend=function(amount)
  if f.mana<amount then return false end
  if amount>0 and t>credited then credit(t) end
  local mana=f.mana-amount
  f.mana=mana
  if mana<scarce and not c.dry then c.dry=t end
  if amount>0 then lastSpent=t;if own.onCast then own.onCast(amount) end end
  return true
 end
 if trace and trace.spend then
  local plain=spend
  spend=function(amount)
   if amount>0 and f.mana>=amount then trace.spend(t,amount) end
   return plain(amount)
  end
 end
 -- Spirit gives a quarter per second for the first fifty points, an eighth beyond.
 local spirit,wits,soul=0,0,0
 local function minds(int,spi)
  if t>credited then credit(t) end
  wits,soul=wits+int,soul+spi
  fullMana=p.mana+15*wits
  f.full=fullMana -- the rotation counts its share of mana with it
  local points=p.spirit+soul
  spirit=min(points,50)/4+max(0,points-50)/8
 end
 local function buff(st,n)
  if st.int or st.spi then
   -- What raises his own Intellect and Spirit raises these too, and all that he draws from Intellect follows.
   local int=n*(st.int or 0)*p.primaryMult*(1+.02*(T.divineIntellect or 0))
   minds(int,n*(st.spi or 0)*p.primaryMult*(p.race=="Human" and 1.1 or 1))
   if T.carefulAim then local aim=f.furor*.2*T.carefulAim*int;f.ap=f.ap+aim;f.rap=f.rap+aim end
   f.sp=f.sp+f.furor*.12*(T.championOfTheLight or 0)*int
   keen=keen+int*perIntellect
  end
  if st.fury then
   -- Not what a target gives to those who shoot at it: Hunter's Mark (f.mark).
   local to=n>0 and 1+st.fury or 1
   local by,mark=to/f.furor,f.mark or 0
   f.ap,f.rap,f.sp,f.furor=f.ap*by,(f.rap-mark)*by+mark,f.sp*by,to
  end
  local str=(st.str or 0)*p.primaryMult*(1+.02*(T.divineStrength or 0))
  local agi=(st.agi or 0)*p.primaryMult*(1+.03*(T.lightningReflexes or 0))
  f.ap=f.ap+f.furor*n*((st.ap or 0)+(D.hunter and str+agi or 2*str))
  f.rap=f.rap+f.furor*n*((st.rap or st.ap or 0)+2*agi)
  f.sp=f.sp+f.furor*n*(st.sp or 0)
  f.crit=f.crit+n*((st.crit or 0)+(st.cr or 0)/14+agi*perAgility)
  arp=arp+n*(st.arp or 0)
  exp=exp+n*(st.exp or 0)
  hitBuff=hitBuff+n*(st.hit or 0)
  phys=phys+n*(st.phys or 0)
  keen=keen+n*(st.sc or 0)
  spellHit=spellHit+n*(st.spellHit or 0)
  stats=stats+1;armorUntil=-1
  if st.haste or st.speed or st.mhaste then
   -- mhaste quickens the blows and leaves the shots alone, pack the pet too.
   if st.pack then f.pack=f.pack*(1+st.pack/100)^n end
   if st.mhaste and D.hunter then f.swift=f.swift*(1+st.mhaste/100)^n
   else f.speed=f.speed*(1+(st.haste or st.mhaste or 0)/100+(st.speed or 0)/100)^n end
   own.paced(t)
  end
  if own.foe then own.foe.apply(st,n) end
 end
 -- Blackhand's Breadth marks the target for its wearer's own hits (forever/items_trinkets.go).
 local function marks(id,on)
  if type(id)=="table" and id.spell==1318944 then f.marked=on and id.stats.crit or 0 end
  if id=="juju" then juju=on end
 end
 local function aura(id,st,duration)
  local fade=fades[id]
  if not fade then
   fade=function() buff(st,-1);active[id]=nil;marks(id) end
   fades[id]=fade
  end
  if not active[id] then buff(st,1);active[id]=true;marks(id,true) end
  at(id,t+duration,fade)
 end
 local function stack(one,change)
  local n=max(0,min(one.limit,one.count+change))
  f.sp=f.sp+f.furor*(n-one.count)*one.step
  one.count=n
 end
 -- Damage multiplier of the target's armor until `armorUntil`.
 local function setArmor()
  local till=huge
  local major=enc.exposeArmor and 2250 or 0
  if enc.sunder then
   local stacks=min(5,1+floor(t/1.5))
   major=max(major,450*stacks)
   if stacks<5 then till=stacks*1.5 end
  end
  local minor=max(enc.faerieFire and 505 or 0,enc.curseOfRecklessness and 505 or 0)
  for _,v in pairs(armorEffects) do
   if v.expires>t then
    if v.category=="minor" then minor=max(minor,v.total) else major=major+v.total end
    if v.expires<till then till=v.expires end
   end
  end
  bare=max(0,(enc.armor or 3731)-major-minor-(enc.armorReduction or 0))
  local a=max(0,bare-p.armorPen-arp)
  -- What the character ignores of an armor, his pet does not (core/spell_resistances.go).
  armor,armorUntil,bite=max(.25,constant/(constant+a)),till,max(.25,constant/(constant+bare))
 end
 -- An armor debuff on the target. Reapplied, it adds up to `most` while it lasts.
 local function weaken(id,amount,category,duration,most)
  local v=armorEffects[id]
  if not v then v={expires=0,total=0};armorEffects[id]=v end
  v.category=category
  v.total=most and min(most,amount+(v.expires>t and v.total or 0)) or amount
  v.expires=t+duration;armorUntil=-1
 end

 ------------------------------------------------------------------------------
 -- Attacks
 ------------------------------------------------------------------------------
 -- Damage of a weapon. `name` is the stream of the roll: every technique, hand and extra attack has its own.
 local function weapon(w,name,speed,extra)
  local s=R[name]*MUL%MOD;R[name]=s
  local damage=w.min+s/MOD*(w.max-w.min)+(f.ap+(extra or 0))*(speed or w.speed)/14
  if juju then return damage/1.03 end
  return damage
 end
 local function delivered()
  local d=delivery
  if t>=d.expires then delivery=nil;return end
  d.left=d.left-1
  if d.left>0 then return end
  delivery=nil
  local distance=own.distance and own.distance() or 5
  at("delivery",t+max(d.def.travel,distance/10),function()
   casting=true
   d.land(d.def.damage,-200)
   casting=nil
   d.log.casts=d.log.casts-1
  end)
 end
 -- One kind of attack. What its name, its mode and its school decide is settled here; it returns the function
 -- that plays one: hit(amount, extra crit, roll) gives the damage dealt and whether it was a critical strike.
 -- Modes: white, oh, pet (glancing blows); special, undodgeable, shot, petSkill; spell, pulse, petSpell (spell
 -- hit); tick, petTick (already landed); critOnly, always; plain, plainTick (an effect without a defense type in the
 -- game's files: it always lands, and crits at the class's base chance alone); dart, dartTick (the effect of a bow that
 -- rolls like a shot), aside (the same, that nothing strengthens as a shot); mixed (a spell that hits and crits like a
 -- shot); bleed adds its amount untouched.
 -- An amount of nil only asks whether it lands. The effects of items (casting) do without the flat damage of the
 -- character's own blows.
 -- One draw decides everything: misses and dodges take the bottom of the roll, critical strikes the top.
 local attack
 attack=function(name,mode,school,critMult,missMod)
  local r=record(name)
  local all=school=="Holy" and own.hallows
  if all and not all[r] then all[r]=true;all[#all+1]=r end
  if mode=="bleed" then return function(amount) r.ticks=r.ticks+1;r.dmg=r.dmg+amount;return amount,false end end
  local pet=mode=="pet" or mode=="petSkill" or mode=="petSpell" or mode=="petTick"
  local plain=mode=="plain" or mode=="plainTick"
  local periodic=mode=="tick" or mode=="pulse" or mode=="petTick" or mode=="plainTick" or mode=="dartTick"
  local white=mode=="white" or mode=="oh" or mode=="pet"
  local shot=mode=="shot" or mode=="dart" or mode=="dartTick" or mode=="aside"
  local magic=mode=="petSpell" or mode=="spell" or mode=="pulse" or mode=="tick"
  local w=shot and p.bow or mode=="oh" and p.oh or p.mh
  local gap=diff*5-(not pet and w and w.skill or 0)
  local behind=max(gap,diff*5) -- a point of skill above the most of his level does nothing more here
  local loss=dulled(behind)
  local physical=not school or school=="Physical"
  local direct=not pet and not periodic
  local heard=direct and not (own.hushed and own.hushed[name]) -- a tank's answers and the blows of his seal wake nothing
  local swings=mode=="white" or name=="Raptor Strike" -- it takes the place of the next swing
  local base=(shot or pet) and p.rangedHit or mode=="oh" and p.hit+(p.grip or 0) or p.hit
  local meleeMiss=5+gap*(gap>10 and .2 or .1)+(white and p.oh and not pet and 19 or 0)
  local spellMiss=diff>=3 and 17 or max(0,4+diff)
  local sure=own.sure and own.sure[name] or 0 -- a talent that names its spells
  local holy=(school=="Holy" and p.stats.holyHit or 0)+sure
  local mult=critMult or ((magic or mode=="plainTick" or mode=="mixed") and 1.5 or 2)
  local taken=not physical and (enc.curseOfElements and 1.10 or 1)
  local gift=physical and not periodic and enc.giftOfArthas and 8 or 0
  -- WoWSims calcDamageInternal: the target flat bonus follows the attacker's
  -- modifiers and precedes armor, glancing blows and critical strikes.
  local scale=not pet and own.scale and own.scale(school,mode,name)
  local moving=type(scale)=="function" and scale
  -- A Dwarf or a Troll hurts Beasts by a twentieth more, a Skyborne Elementals (core/racials.go).
  local race=not pet and p.race or ""
  local vsMob=enc.mob==1 and (race=="Dwarf" or race=="Troll") or enc.mob==4 and race:find("Skyborne")
  local odd=vsMob or gift~=0
  local glancing=white and max(0,10+2*behind) or 0
  local low=max(.01,min(.91,1.3-.05*gap))
  local span=max(.2,min(.99,1.2-.03*gap))-low
  local glanceRoll=name.." glance"
  local spell=mode=="spell"
  -- A wave of Volley is a triggered spell: its critical strikes wake no talent (hunter/volley.go).
  local resourceful=T.resourcefulness and (mode=="special" or mode=="shot" and name~="Auto Shot" and name~="Volley") and .5*T.resourcefulness
  -- A pulse of the oil or of a piece is a spell of its own: a critical one feeds Vengeance, that of a Consecration does not
  -- (talents_retribution.go).
  local onCrit=(direct or mode=="pulse" and name~="Consecration") and own.onCrit
  local lost=own.lost and own.lost[name] -- critical strikes of a talent that this spell never gets
  -- Face to face the target also parries, fourteen times in a hundred when it is three levels above, and blocks one blow in twenty:
  -- its shield takes so much from what the armor left (core/spell_outcome.go): one point, in 6,571 of the 6,605 blocks of real fights
  -- (docs/AVANT-60.md). A raid boss of WoWSims has 54. Neither happens to a judgement or a spell.
  local faced=c.front
  if archer then faced=faced and pet==bait and name~="Hawk" end
  local shield=faced and (white or mode=="special" or mode=="petSkill" or shot and not archer or own.blocked and own.blocked[name]) and max(0,min(5,5+.1*gap))
  local stops=enc.block or 1
  -- The table of the attack, in points: where misses, dodges and glancing blows end, the crit chance and the
  -- share of the rolls it applies to. A white crit is a share of all swings, any other crit of what lands.
  local function points()
   local miss,dodge,crit,parry=0,0,0,0 -- dodge: what is parried too
   if mode=="petSpell" or mode=="petTick" then
    if mode=="petSpell" then miss=max(0,spellMiss-p.rangedHit*17/8) end
    crit=2*(T.ferocity or 0)
   elseif magic then
    if mode~="tick" then miss=max(0,spellMiss+(missMod or 0)-p.spellHit-hitBuff-spellHit-holy) end
    crit=p.spellCrit+f.crit+keen
   elseif plain then crit=p.baseSpellCrit
   elseif mode=="mixed" then
    miss=max(0,spellMiss-p.rangedHit-hitBuff)
    crit=(p.rangedCrit or p.crit)+f.crit-loss-heavy
   elseif mode=="dartTick" then crit=(p.rangedCrit or p.crit)+f.crit-loss-heavy
   elseif mode=="critOnly" then crit=p.crit+f.crit;crit=crit-loss-(eased and eased(crit) or heavy)
   elseif mode~="always" then
    miss=max(0,meleeMiss+(missMod or 0)-base-hitBuff-sure)
    if not shot and mode~="undodgeable" then
     dodge=max(0,5+.1*gap-p.expertise-exp)
     if faced then parry=max(0,5+behind*(behind>10 and .6 or .1)-p.expertise-exp);dodge=dodge+parry end
    end
    crit=(pet and f.petCrit or shot and p.rangedCrit or p.crit)+f.crit
    crit=crit-loss-(eased and not pet and eased(crit,lost) or heavy)
   end
   if lone>0 and not pet and not plain and mode~="always" then crit=crit+lone end
   local land=miss+dodge
   return miss,land,land+glancing,crit,white and 1 or 1-land/100,land-parry
  end
  local seen,miss,land,glance,crit,share,ward
  local function hit(amount,extra,u)
   if periodic then r.ticks=r.ticks+1 else r.casts=r.casts+1 end
   if seen~=stats then
    seen=stats
    miss,land,glance,crit,share,ward=points()
   end
   if spell and unstable and not casting then stack(unstable,-1) end
   if form and swings then form() end
   if not u then
    local s=R[name]*MUL%MOD;R[name]=s
    u=s/MOD
   end
   u=u*100
   if u<miss then
    r.miss=r.miss+1
    if again and white and not casting then again(mode) end
    return 0,false
   end
   if u<land then
    r.dodge=r.dodge+1
    if u>=ward and own.parried then own.parried() end
    return 0,false
   end
   if not amount then return 1,false end
   if physical and direct and not casting then amount=amount+phys end
   if moving then amount=amount*moving(t) elseif scale then amount=amount*scale end
   if odd then amount=(vsMob and amount*1.05 or amount)+gift end
   if thorn>0 and physical and not periodic then amount=amount+thorn end
   local critical=false
   if u<glance then
    r.glance=r.glance+1
    local s=R[glanceRoll]*MUL%MOD;R[glanceRoll]=s
    amount=amount*(low+s/MOD*span)
   elseif u>=100-share*(crit+(extra or 0)) then
    critical=true
    amount=amount*mult;r.crits=r.crits+1
   else r.hits=r.hits+1 end
   if physical then
    if t>=armorUntil then setArmor() end
    amount=amount*(pet and bite or armor)
   else amount=amount*taken*frail end -- Spell 1311680 uses mask 126, including Holy.
   r.dmg=r.dmg+amount
   if heard and not casting then
    if delivery then delivered() end
    if ascend and not white then stack(ascend,1) end
    if spell and spellProcs then
     casting=true;spellProcs(t,true);casting=nil
    end
   end
   if critical then
    if sharp and direct then sharp() end
    if resourceful and not casting and roll("resourcefulness")<resourceful then resourceUntil=t+30 end
    if onCrit then onCrit(school,mode) end
   end
   return amount,critical
  end
  if not shield then return hit end
  -- The roll that decided the blow says whether the shield stopped it: right after the glancing blows for a white one, which is then
  -- not critical, in the same part of the critical strikes and of the others for any other one.
  return function(amount,extra,u)
   if not u then u=roll(name) end
   local dealt,critical=hit(amount,extra,u)
   if not amount or dealt<=0 or critical and white then return dealt,critical end
   local c=max(0,min(100,crit+(extra or 0)))
   local from=critical and 100-share*c or white and glance or land
   u=u*100
   if u<from or u>=from+shield*(white and 1 or critical and c/100 or 1-c/100) then return dealt,critical end
   local less=max(.001,dealt-stops) -- it lands all the same
   r.dmg=r.dmg-dealt+less
   return less,critical
  end
 end
 if trace and (trace.attack or trace.landed) then
  local plain=attack
  attack=function(name,mode,school,critMult,missMod)
   local hit=plain(name,mode,school,critMult,missMod)
   return function(amount,extra,u)
    if trace.attack then trace.attack(t,name,mode,amount,f,own) end
    local dealt,critical=hit(amount,extra,u)
    if trace.landed then trace.landed(t,name,mode,dealt,critical,f) end
    return dealt,critical
   end
  end
 end

 ------------------------------------------------------------------------------
 -- Item effects
 ------------------------------------------------------------------------------
 -- effect(q) returns the function that plays one trigger of the proc q: play(u, chain, white), u the rest of its roll.
 local wounds,listener=E.wounds
 local carried -- what the weapon of the main hand carries
 local function damageEffect(q)
  local a=q.def
  -- The wound that a weapon opens is a strike of the main hand (shared_utils.go, weaponProcStrikeMask): after a white swing of
  -- that hand it rolls once more what the hand carries. Some are thrown: never dodged, and no strike.
  local thrown=wounds.thrown[a.spell]
  local strike=a.hears=="weapon" and a.school=="Physical" and not thrown
  local fatal,share=wounds.fatal[a.spell],wounds.meets[a.spell]
  local direct=a.max and a.max>0
  local hit=attack(q.name,a.plain and "plain" or a.alwaysHits and (a.canCrit and "critOnly" or "always") or a.mixed and "mixed" or a.magic and "spell" or a.ranged and (a.aside and "aside" or "dart") or thrown and "undodgeable" or "special",a.school or (a.magic and "Fire"))
  local low,span=a.min or 0,(a.max or a.min or 0)-(a.min or 0)
  local family=a.family and a.family==enc.family and a.multiplier or a.versus and a.versus.mob==enc.mob and a.versus.times
  local extra=a.canCrit and 0 or -200
  local damageRoll,tickRoll=q.id.." damage",q.id.." tick"
  local d,enemy=a.dot,a.enemyChance
  -- A spell of a piece whose threat is not its damage (Thunderfury).
  local odd=own.foe and DeltaSimFoe.odd[a.spell]
  if odd then c.called[record(q.name)]=1-odd.share end
  local bleeds=d and d.period and d.tick and d.dur
  -- Item damage over time rolls a crit on every tick (Periodic Can Crit), with three exceptions.
  local steady=wounds.steady[a.spell] or a.steady
  local tick
  if bleeds and a.school=="Physical" then
   local bleed=attack(q.name,"bleed",a.school)
   local loss=dulled(5*diff+max(0,-(p.mh and p.mh.skill or 0)))
   -- What strengthens the physical damage of the character strengthens it too.
   local scale=own.scale and own.scale("Physical","bleed") or 1
   tick=function()
    local crit=not steady and roll(tickRoll)*100<p.crit+f.crit-loss-heavy
    local dmg=d.tick*(crit and 2 or 1)*(type(scale)=="function" and scale(t) or scale)
    -- Bleeds ignore armor, all but a few.
    if share then
     if t>=armorUntil then setArmor() end
     dmg=dmg/(1+share*(1-armor)/armor)
    end
    bleed(dmg)
   end
  elseif bleeds then
   local pulse=attack(q.name,a.plain and "plainTick" or a.ranged and "dartTick" or "tick",a.school)
   tick=function() pulse(d.tick,steady and -200 or 0,roll(tickRoll)) end
  end
  if strike and not carried then carried=listener("mh",false,true) end
  -- The other enemies that it reaches have rolls of their own, and a damage over time that ends by itself.
  local reach=E.reach[a.spell]
  local others,log=reach and q.id.." others",reach and record(q.name)
  local burning={{},{},{},{},{},{},{}}
  return function(u,_,white)
   if enemy then
    if u>=enemy then return end
    u=u/enemy
   end
   local base=direct and low+roll(damageRoll)*span
   if family and base then base=base*family end
   -- Deeper wounds under a quarter of the target's health, the last quarter of the fight.
   if fatal and t>=f.duration*.75 then base=base*fatal end
   if odd then own.adds(odd.adds*min(odd.most,targets())*(1-max(0,(diff>=3 and 17 or max(0,4+diff))-p.spellHit-hitBuff-spellHit)/100)) end
   local n=reach and E.reached(reach,targets()) or 1
   if n>1 and reach.split then base=base/n end
   local layers=a.torture and tortureEnd>t and tortureStacks or 0
   if layers>0 then base=base+layers end
   local was=casting
   casting=true
   local dealt,critical=hit(base or nil,extra,u)
   if a.magic and own.reveal and not critical then own.reveal(t,dealt,a.spell) end
   if n>1 then
    local kept=1
    for i=2,n do
     kept=kept*(reach.keep or 1)
     local amount=direct and (reach.split and base or (low+roll(others.." damage")*span)*(family or 1))
     local landed=hit(amount and amount*kept or nil,extra-f.marked,roll(others))>0
     log.casts=log.casts-1
     if landed and bleeds and not direct then dot(burning[i-1],floor(d.dur/d.period),d.period,tick) end
    end
   end
   casting=was
   if dealt<=0 then return end
   if a.torture then tortureStacks=min(a.stacks,1+layers);tortureEnd=t+a.dur end
   if a.wears then weaken(q,a.wears.amount,nil,a.wears.dur) end
   -- Damage over time lands with its blow, or rolls for itself without one. A new one starts the ticks again, but for the few
   -- that keep their time.
   if bleeds and not (d.keeps and (due(q) or huge)<huge) then dot(q,floor(d.dur/d.period),d.period,tick) end
   if strike and white then carried(t,true) end
  end
 end
 local function effect(q)
  local a=q.def
  if a.kind=="damage" then return damageEffect(q)
  elseif a.kind=="armor" then
   -- Puncture Armor is a blow of its own: the boss who parries one from a tank strikes sooner.
   local lands=own.foe and wounds.strikes[a.spell] and attack(q.name,"special")
   return function(u) if not lands or lands(nil,0,u)>0 then weaken(a.spell,a.amount,a.category,a.dur,a.amount*(a.stacks or 1)) end end
  elseif a.kind=="mana" then
   local amount=a.amount*(enc.family==4 and 3 or 1)
   return function() fill(amount) end
  elseif a.kind=="guard" then
   return function() own.foe.use(a,a.spread and roll(q.id.." size") or .5) end
  elseif a.kind=="buff" then
   -- Against a demon, sixty more for his blows alone, not for his shots (spell 1309318, A_MOD_MELEE_ATTACK_POWER_VERSUS).
   local st=a.versusDemon and enc.mob==2 and {ap=120,rap=60} or a.stats
   if a.versusMob and a.versusMob.mob==enc.mob then
    st={}
    for word,n in pairs(a.stats) do st[word]=n*a.versusMob.times end
   end
   if a.spirit then st={spi=0} end
   local function begins()
    -- A share of all the Spirit that he has now, or mana that comes with it.
    if a.spirit and not active[q] then st.spi=(p.spirit+soul)*a.spirit/p.primaryMult end
    aura(q,st,a.dur)
    if a.mana then fill(a.mana*(.875+.25*roll(q.id.." mana"))) end
   end
   -- 10 ms after the blow (aura_helpers.go, TriggerImmediately): what the same instant still brings is without it.
   return a.now and begins or function() at(begins,t+.01,begins) end
  elseif a.kind=="extra" then
   local extra=own.extra and own.extra(q.name,0,q)
   -- The swing that an effect grants never grants another of the same (ExtraAttackProc).
   return function(u,chain)
    if chain==q or not extra then return end
    extra(u)
    for _=2,(a.count or 1) do extra() end
   end
  elseif a.kind=="taken" then
   -- Each stack adds to the physical damage that the target takes, until they fall together (Mutilator).
   local lands,count=wounds.strikes[a.spell] and attack(q.name,"special"),0
   local function heals() thorn=thorn-count*a.amount;count=0 end
   q.clear=function() count=0 end
   return function(u)
    if lands and lands(nil,0,u)<=0 then return end
    if count<a.stacks then count=count+1;thorn=thorn+a.amount end
    if a.threat and own.adds then own.adds(a.threat) end
    at(heals,t+a.dur,heals)
   end
  elseif a.kind=="frail" then
   -- Every school but the physical one (Nightfall). It never misses, and does not add up.
   local function heals() frail=1 end
   local function opens() frail=a.times;at(heals,t+a.dur,heals) end
   return function() at(opens,t+.01,opens) end
  elseif a.kind=="whelp" then
   local r=record(q.name)
   return function() r.casts=r.casts+1;X.summon(13049,15,r) end
  elseif a.kind=="shahram" then
   -- The spirit casts one of its six spells: 34, 25, 10, 10, 11 and 10 times in a hundred. Two do nothing here, a curse and a
   -- stun (items_blackblade_of_shahram.go). Each Will fades at its own time, five at most.
   local r=record(q.name)
   local flames,will,fist=attack(q.name,"spell","Fire"),{str=50,agi=50,int=50,spi=50},{mhaste=30}
   local wills,turn={{},{},{},{},{}},0
   local function burn()
    casting=true
    for i=1,targets() do flames(125*(.72+.56*roll(q.id.." damage")),nil,roll(q.id..(i>1 and " others" or " flames"))) end
    casting=nil
   end
   if own.foe then c.called[record(q.name)]=1 end -- the threat of its flames is Shahram's (items_blackblade_of_shahram.go)
   local function bless() fill(50) end
   return function()
    local pick,after=roll(q.id.." pick")*100,t+2.03+.8*roll(q.id.." start")
    if pick<34 then at(burn,after,burn)
    else
     r.casts=r.casts+1
     if pick<59 then turn=turn%5+1;local one=wills[turn];at(one,after,function() aura(one,will,20) end)
     elseif pick<79 and pick>=69 then at(bless,after,function() dot(bless,4,5,bless) end)
     elseif pick>=90 then at(fist,after,function() aura(fist,fist,8) end) end
    end
   end
  end
  return function() end
 end
 -- A white swing of the hand that holds it misses: one time in two the blade strikes again (items_weapons.go, Rumination).
 -- Another one counts the swings of the main hand, those that are avoided too (Blade of Hanna).
 local function rethink()
  for _,q in ipairs(c.procs) do
   if q.def.kind=="form" and q.hand=="mh" then
    local a,count,hit=q.def,0,attack(q.name,"undodgeable")
    local function perfect()
     casting=true;hit(a.damage);casting=nil
     aura(a,a.stats,a.dur)
    end
    q.clear=function() count=0 end
    form=function() count=count+1;if count>=a.stacks then count=0;at(perfect,t+.001,perfect) end end
   elseif q.def.kind=="strike" then
    local a,main=q.def,q.hand=="mh"
    local w,hit,roll_,damageRoll,heard=main and p.mh or p.oh,attack(q.name,"special"),q.id.." again",q.id.." damage"
    local before=again
    again=function(mode)
     if (mode=="white")==main and mode~="pet" then
      local u=roll(roll_)
      if u<a.chance and t>=(ready[q] or 0) then
       ready[q]=t+a.icd
       heard=heard or listener(q.hand,false)
       if hit(weapon(w,damageRoll)*(main and 1 or .5),nil,u/a.chance)>0 then heard(t,false) end
      end
     end
     if before then before(mode) end
    end
   end
  end
 end
 -- Everything that listens to one kind of landed hit: a hand (mh, oh, bow, or spell), white or special.
 -- weaponOnly: the hit is itself a proc (Seal of Righteousness). Only the weapon's own "Chance on hit"
 -- effects, enchant and oil roll on it; talents, trinkets, Windfury Totem and what a weapon does at every blow (aura) do not
 -- hear it.
 -- judge: the Judgement of a Paladin lands as a spell of its own, whatever his seal does then. Seven pieces hear it (EV-0094).
 -- It returns heard(t, chain); chain says where the hit comes from: "wind" is Windfury Totem's strike, true a hit that this
 -- strike caused, a proc the swing that it granted.
 listener=function(hand,white,weaponOnly)
  local w=p[hand] or {speed=1.5}
  local key=hand..(white and "White" or "Special")
  local list={}
  for _,q in ipairs(c.procs) do
   local a=q.def
   local h=a.hears
   local hears=(h=="weapon" and hand==q.hand and not (a.aura and weaponOnly)) or not weaponOnly and ((h=="spell" and (hand=="spell" or hand=="judge" and a.judged)) or (h=="both" and hand~="spell" and hand~="judge") or type(h)=="table" and h[key])
   if h=="rangedAuto" then hears=hand=="bow" and white end
   if hand=="tick" then hears=a.ticks end -- the damage over time of the character himself
   if a.onlyFamily and a.onlyFamily~=enc.family or a.mob and a.mob~=enc.mob or a.kind=="strike" or a.kind=="form" then hears=false end
   if hears then list[#list+1]={q=q,chance=a.chance or q.ppm*w.speed/60,stream=q.id.." "..hand,icd=a.icd or 0} end
  end
  local melee=hand=="mh" or hand=="oh"
  local opens=white and hand=="mh"
  local oil=melee and p.stones[hand=="mh" and 16 or 17]
  if oil~=3824 and oil~=3829 then oil=nil end
  local oilHit=oil and attack(oil==3824 and "Shadow Oil" or "Frost Oil","spell",oil==3824 and "Shadow" or "Frost")
  local oilRoll=melee and "oil "..hand
  local flame=p.buffs.flametongueTotem and hand=="mh" and white and attack("Flametongue Totem","spell","Fire")
  local breath=melee and p.consumes[12217] and not weaponOnly and attack("Dragonbreath Chili","spell","Fire")
  local chili=breath and record("Dragonbreath Chili")
  local wind=hand=="mh" and not weaponOnly and own.extra and p.buffs.windfuryTotem and own.extra("Windfury",DeltaSimProfiles.part(p,"windfuryTotem","gust",246))
  local blow=hand~="spell" and hand~="tick" and hand~="judge" and not weaponOnly
  local counts=blow and "badge "..hand
  return function(now,chain)
   if blow then
    -- Two points less for each hit that lands, one more hole in the armor ten times a minute.
    if medallion and medallion>0 then medallion=medallion-2;phys=phys-2 end
    if badge and badge<6 and roll(counts)<w.speed/6 then badge=badge+1;arp=arp+200;armorUntil=-1 end
   end
   for i=1,#list do
    local l=list[i]
    -- Read the roll before the internal cooldown: hit k has the same luck in both profiles.
    local name=l.stream
    local s=R[name]*MUL%MOD;R[name]=s
    local u,chance=s/MOD,l.chance
    if u<chance and now>=(ready[l.q] or 0) then
     ready[l.q]=now+l.icd
     -- Below its chance p, a roll over p is uniform again: it decides the outcome of the effect, so that one
     -- more or one less trigger never shifts the outcomes of the others.
     l.q.play(u/chance,chain,opens)
    end
   end
   if oil then
    local u=roll(oilRoll)
    if oil==3824 then
     if u<.15 and shadowReady<=now then
      shadowReady=now+10
      oilHit(63.3+roll("oil damage")*8,nil,u/.15)
     end
    elseif u<.10 then oilHit(39.4+roll("oil damage")*4,nil,u/.10) end
   end
   if flame then flame(13.63*w.speed) end
   if breath then
    local u=roll("chili")
    if u<.05 and now>=(ready.chili or 0) then
     ready.chili=now+10
     breath(65,nil,u/.05)
     -- A cone: each of the others has its own hit and its own critical strike.
     for _=2,targets() do breath(65,-f.marked,roll("chili others"));chili.casts=chili.casts-1 end
    end
   end
   if wind and chain~=true and chain~="wind" then
    local u=roll("wind")
    if u<.20 and windReady<=now then
     windReady=now+.1
     wind(u/.20)
    end
   end
  end,#list
 end

 -- What answers a blow, or a block, for whoever is struck: `every` is the time between two of them.
 local function answers(what,every)
  local list={}
  for _,q in ipairs(c.procs) do
   local a=q.def
   if a.hears==what then list[#list+1]={q=q,chance=a.foePpm and a.foePpm*every/60 or a.chance or 1,stream=q.id.." "..what,icd=a.icd or 0} end
  end
  return function(now)
   for i=1,#list do
    local l=list[i]
    local u=roll(l.stream)
    if u<l.chance and now>=(ready[l.q] or 0) then ready[l.q]=now+l.icd;l.q.play(u/l.chance) end
   end
  end,#list
 end

 ------------------------------------------------------------------------------
 -- On-use items and consumables, as the fight starts and each time they come back
 ------------------------------------------------------------------------------
 local starters={} -- { key, time, play } in the order of the fight's first appointments
 -- What gives mana back goes with a look at the rotation, never while a spell holds the global cooldown, and not before all that it
 -- can give has room in the bar (consumable_potion.go, spell_data_on_use.go). Two pieces of one family wait for each other.
 local sources={}
 local function source(wait,room,play,family,shared,from)
  sources[#sources+1]={ready=0,from=from or 0,wait=wait,room=room,play=play,family=family,shared=shared}
  if thirst then return end
  starters[#starters+1]={"sources",0,function() drinkAt=0;for i=1,#sources do sources[i].ready=sources[i].from end end}
  thirst=function()
   drinkAt=huge
   for i=1,#sources do
    local one=sources[i]
    if one.ready<=t and one.room() then
     one.ready=t+one.wait
     if one.family then for j=1,#sources do local other=sources[j];if other~=one and other.family==one.family then other.ready=max(other.ready,t+one.shared) end end end
     one.play()
    end
    if one.ready<drinkAt then drinkAt=one.ready end
   end
  end
 end
 local function item(entry,start)
  local a,name=entry.def,entry.name
  local key=entry
  local play
  if a.observed then
   local r=record(name)
   play=function() r.casts=r.casts+1;r.dmg=r.dmg+p.rates["summon"..a.observed]*min(1,(f.duration-t)/a.dur) end
  elseif a.custom=="delivery" then
   local r,land=record(name),attack(name,"spell","Fire")
   local divisor=enc.snowy and 2 or 1
   local low,high=floor(a.low/divisor),floor(a.high/divisor)
   play=function()
    r.casts=r.casts+1
    delivery={def=a,left=low+floor(roll(name.." count")*(high-low+1)),expires=t+a.dur,log=r,land=land}
   end
  elseif a.step then
   local r=record(name)
   play=function()
    r.casts=r.casts+1
    local one={count=0,limit=a.limit,step=a.step}
    if a.custom=="unstable" then unstable=one;stack(one,a.limit) else ascend=one end
    at(a,t+a.dur,function()
     stack(one,-a.limit)
     if a.custom=="unstable" then unstable=nil else ascend=nil end
    end)
   end
  elseif a.stats and a.every then
   -- Jom Gabbar: a stack now, then one more every `every` seconds, all of them until the end.
   local keys,count,ends={},0,0
   for i=1,a.maxStacks do keys[i]={} end
   local function more()
    count=count+1
    aura(keys[count],a.stats,ends-t)
    if count<a.maxStacks and t+a.every<ends-1e-6 then at(more,t+a.every,more) end
   end
   play=function() count,ends=0,t+a.dur;more() end
  elseif a.custom=="mana" then
   local spread,count=a.spread or 0,a.count or 1
   local whole=a.mana*(1+spread/2)*count
   local function give() fill(spread>0 and a.mana*(1+spread*(roll(name.." mana")-.5)) or a.mana) end
   source(a.cd,function() return fullMana-f.mana>=whole end,function()
    if count>1 then dot(give,count,a.period,give) else give() end
    if a.stats then aura(a,a.stats,a.dur) end
   end,a.category,a.categoryCd)
   return
  elseif a.custom=="infused" then local r=record(name);play=function() if own.infuse then r.casts=r.casts+1;own.infuse(t+a.dur) end end
  elseif a.custom=="guard" then
   local r,broken=record(name),nil
   if a.breaks then
    local bursts=damageEffect({def=a.breaks,name=a.breaks.label,id="use"..entry.id})
    broken=function() bursts(roll(name.." breaks")) end
   end
   play=function() r.casts=r.casts+1;own.foe.use(a,a.spread and roll(name.." size") or .5,broken) end
  elseif a.custom=="guardian" then local r=record(name);play=function() r.casts=r.casts+1;X.summon(a.summon,a.dur,r) end
  elseif a.custom=="medallion" then
   local function fades() phys=phys-medallion;medallion=nil end
   play=function() medallion=40;phys=phys+40;at(a,t+a.dur,fades) end
  elseif a.custom=="badge" then
   local function fades() arp=arp-badge*200;badge=nil;armorUntil=-1 end
   play=function() badge=0;at(a,t+a.dur,fades) end
  elseif a.spent=="crit" then
   -- The critical strike that it waited for ends it.
   play=function() aura(a,a.stats,a.dur);sharp=function() sharp=nil;at(a,t+.01,fades[a]) end end
  elseif a.stats then play=function() aura(a,a.stats,a.dur) end
  elseif a.custom=="periodic" then
   -- A spell cast again at each pulse rolls its hit and its critical every time. A damage over time lands or misses once,
   -- then its ticks can be critical.
   local r,pulse=record(name),attack(name,a.plain and "plain" or a.pulses and "pulse" or "tick","Fire")
   local lands,again=not a.pulses and attack(name,"spell","Fire"),name.." pulse"
   local reach=E.reach[a.spell]
   local function beat()
    for j=1,E.reached(reach,targets()) do pulse(a.damage,j>1 and -f.marked or 0,roll(j>1 and again.." others" or again)) end
   end
   play=function()
    if lands then if lands()<=0 then return end else r.casts=r.casts+1 end
    dot(a,a.ticks,a.period,beat)
   end
  elseif a.custom=="eranikus" then
   local r,pulse=record(name),attack(name,"plainTick","Nature")
   local base=a.damage*(a.family and a.family==enc.family and a.multiplier or 1)
   local foes=1 -- the enemies of the moment it is used, none that comes later
   local function cloud()
    for i=1,min(foes,targets()) do pulse(base,0,roll(i>1 and name.." adds" or name)) end
   end
   play=function() r.casts=r.casts+1;foes=targets();dot(a,a.ticks,a.period,cloud) end
  elseif a.custom=="damage" then
   local hit,tick=attack(name,a.physical and "undodgeable" or "spell",a.physical and "Physical" or "Fire"),attack(name,"tick","Fire")
   local function burn() tick(a.dot,0,roll(name.." tick")) end
   local reach,log=E.reach[a.spell],record(name)
   play=function()
    local n=E.reached(reach,targets())
    local share=reach and reach.split and n or 1
    local amount=(a.damage+(a.width or 0)*(2*roll(name.." damage")-1))/share
    local dealt=hit(amount)
    for _=2,n do
     hit(share>1 and amount or a.damage+(a.width or 0)*(2*roll(name.." others damage")-1),-f.marked,roll(name.." others"))
     log.casts=log.casts-1
    end
    if dealt>0 and a.dot and a.period and a.dur then dot(a,floor(a.dur/a.period),a.period,burn) end
   end
  end
  local function use()
   if a.custom=="refocus" and own.refocus and not own.refocus(t) then at(key,t+.1,use);return end
   if a.restarts then own.restart(t) end
   if a.cast and own.casts then
    -- A piece that is cast goes just before a look, once the global cooldown is over, and holds the list until it lands.
    local goes,when=own.casts(t,a.cast)
    if goes then at(a,when,play) else at(key,when,use);return end
   elseif play then play() end
   -- What a tank presses is chosen while he fights, never at the last instant.
   if a.cd and a.cd>0 and not (own.foe and t+a.cd>=f.duration) then at(key,t+a.cd,use) end
  end
  starters[#starters+1]={key,start,use,a.cast and own.casts and 1e-9}
 end
 local function drinks()
  local a=p.potion
  local mana,hit=D.potions[p.potionID]
  if mana then
   hit=function() fill((mana[1]+roll("mana potion")*(mana[2]-mana[1]))*(1+(c.manaPotion or 0))) end
  elseif p.potionID==250951 then
   local tick=attack(a.name,"tick","Nature")
   local function burn() tick(33,-200) end
   hit=function() dot(a,12,1,burn) end
  elseif p.potionID==250953 then
   -- Dragonfire Potion always lands and never is critical, its ticks neither.
   local burst,tick=attack(a.name,"always","Fire"),attack(a.name,"tick","Fire")
   local function burn() tick(35,-200) end
   hit=function() burst(a.damage,-200);dot(a,4,2,burn) end
  elseif a.damage then
   local burst=attack(a.name,"spell","Fire")
   hit=function() burst(a.damage) end
  elseif a.stats then hit=function() aura(a,a.stats,a.duration or 30) end end
  if mana then
   -- The room for all that it can give, and for five seconds of what comes back while he casts (major_cooldown.go).
   local most=mana[2]*(1+(c.manaPotion or 0))
   source(max(1,a.cd or 120),function() return fullMana-f.mana-p.mp5-5*spirit*min(1,(f.castingRegen or 0)+(resourceUntil>t and .5 or 0))>=most end,hit)
   return
  end
  local function drink()
   if hit then hit() end
   at("potion",t+max(1,a.cd or 120),drink)
  end
  starters[#starters+1]={"potion",0,drink}
 end
 local function bombs()
  local a=p.bomb
  local hit=attack(a.name,a.plain and "plain" or "spell","Fire")
  local others=a.name.." adds"
  local function blast()
   if a.restarts then own.restart(t) end
   for i=1,targets() do
    -- The other targets share a second stream: reinforcements never shift the rolls of the main one.
    local src=i>1 and others or a.name
    hit(a.damage*(1+(a.spread or 0)*(roll(src.." damage")-.5)),i>1 and not a.plain and -f.marked or nil,roll(src))
   end
  end
  -- Who holds throws it with a look of his list, and nothing protects him meanwhile.
  if own.bomb then own.bomb(blast,a);return end
  local function bomb()
   blast()
   at("bomb",t+max(1,a.cd or 60)+(a.cast or 0),bomb)
  end
  starters[#starters+1]={"bomb",a.cast or 0,bomb}
 end
 local start=D.fight(c,f,own,{roll=roll,record=record,attack=attack,weapon=weapon,listener=listener,at=at,move=move,due=due,dulled=dulled,eased=eased,long=long,bait=bait,
  look=look,nextLook=function() return lookAt end,rest=rest,wake=wake,
  dot=dot,targets=targets,gain=gain,fill=fill,spend=spend,aura=aura,active=active,weaken=weaken,answers=answers,
  crowd=crowd,now=function() return t end,
  -- A spell that lands without hurting, as a trap that burns, wakes what hears a spell.
  lands=function() if spellProcs then casting=true;spellProcs(t,true);casting=nil end end,
  -- The same, for the trinket that counts what lands too.
  hears=function()
   if ascend then stack(ascend,1) end
   if spellProcs then casting=true;spellProcs(t,true);casting=nil end
  end,
  channel=function(till) if till then channelEnd=till end return channelEnd end,
  recuperate=function(from,till)
   if recuperateUntil<=t then recuperateFrom=from end
   recuperateUntil=till
  end,bonuses=function() return hitBuff,exp end,
  -- Plays an appointment that falls at this very instant before it is replaced.
  finish=function(key)
   local i=slots[key]
   if i and times[i]-t<.000001 then
    local play=plays[i]
    times[i]=huge;moved=true;play(t)
   end
  end})
 for _,q in ipairs(c.procs) do q.play=effect(q) end
 rethink()
 -- Creatures fight as they do for the Rogue and the Warrior. The squawk of the chicken is the only buff that one gives.
 if c.calls then
  local squawk={mhaste=5,pack=5}
  c.targetLevel,c.mob,c.gift=enc.level or 63,enc.mob,enc.giftOfArthas and 8 or 0
  c.magicTaken=enc.curseOfElements and 1.10 or 1;c.natureTaken,c.stoneCrit=c.magicTaken,0
  X=E.Extras(c,{roll=roll,record=record,targets=targets,now=function() return t end,special=function() end,
   schedule=function(when,run)
    local ev={t=when}
    -- Never twice at one instant: a wait that a rounding makes empty would never end.
    local function play() ev.t=huge;run(ev);if ev.t<huge then at(ev,max(ev.t,t+1e-9),play) end end
    at(ev,when,play)
    return ev
   end,
   move=function(ev,when) ev.t=when;move(ev,when) end,
   bare=function() if t>=armorUntil then setArmor() end return bare end,parried=own.parried,
   buff=function(key,_,dur) aura(key,squawk,dur) end})
 end
 if c.spellProcs then spellProcs=listener("spell",false) end
 do
  local first=D.hunter and not own.early and 5 or 0
  -- What his people gave him goes off with the trinkets, outside the global cooldown (core/racials.go).
  local gift=D.hunter and long and ({Orc={120,{fury=.1}},Troll={180,{haste=10}},NightElf={180,{crit=10}}})[p.race]
  if gift then
   local function call() aura("gift",gift[2],15);at(gift,t+gift[1],call) end
   starters[#starters+1]={gift,first,call}
  end
  -- Two pieces of one shared cooldown wait for each other, those of no family for nobody.
  local turn={}
  for _,entry in ipairs(c.uses) do if long or (entry.def.cd or 0)<120 then
   local family=entry.def.category or 0
   local start=family~=0 and turn[family] or first
   item(entry,start)
   if family~=0 then turn[family]=start+(entry.def.categoryCd or 0) end
  end end
  if p.potion then drinks() end
  -- A rune gives mana for some of his health, twice as often as a potion of its own (sim/common/shared/consumable_potion.go).
  local rune=p.rune
  if rune then source(rune.cd,function() return fullMana-f.mana>=rune[2] end,function() fill(rune[1]+roll("rune")*(rune[2]-rune[1])) end) end
  if p.bomb and p.bomb.damage then bombs() end
  if p.juju then
   local quick={speed=3}
   local function juju() aura("juju",quick,20);at(juju,t+60,juju) end
   starters[#starters+1]={juju,0,juju}
  end
 end
 if p.consumes[8956] and (not D.hunter or p.options.style=="sv_melee") then
  -- The oil casts its spell again every three seconds, on all that stands within five yards: each one rolls its hit and its critical.
  -- Another one goes with a look at the rotation once the last is burnt out (consumable_potion.go), and each starts the swings again:
  -- own.restart, a whole swing for the main hand and half of one for the other (core/attack.go, restartMeleeSwings; EV-0334).
  local pulse=attack("Oil of Immolation","pulse","Fire")
  local function burns()
   pulse(50,0)
   for _=2,targets() do pulse(50,-f.marked,roll("Oil of Immolation adds")) end
  end
  source(15,function() return true end,function() own.restart(t);dot(burns,5,3,burns) end,nil,nil,D.hunter and 5)
  -- The first look of a Paladin comes before the sources wake up: his first oil goes with it all the same.
  if not D.hunter then starters[#starters+1]={"oil",0,function() thirst() end} end
 end

 local nearly=D.low[p.equipment[8]]
 local function dying() lone=nearly.crit;stats=stats+1 end

 ------------------------------------------------------------------------------
 -- The clock
 ------------------------------------------------------------------------------
 local mp5,castingRegen,recuperation=p.mp5,f.castingRegen or 0,f.recuperation or 0
 credit=function(till)
  local from,elapsed=lastSpent+5,till-credited
  if channelEnd>from then from=channelEnd end
  local full=elapsed -- the seconds that count for Spirit, split at the end of the five-second rule
  if from>credited then
   full=till>from and till-from or 0
   -- What casting lets through: talents, then the two windows, each for the time it covers.
   local share=castingRegen
   if resourceUntil>t then share=share+.5 end
   if share>1 then share=1 end
   local busy=elapsed-full
   full=full+busy*share
   if recuperation>0 and share<1 then
    local a,b=recuperateFrom>credited and recuperateFrom or credited,recuperateUntil<credited+busy and recuperateUntil or credited+busy
    if b>a then full=full+(b-a)*(share+recuperation>1 and 1-share or recuperation) end
   end
  end
  local mana=f.mana+(elapsed*mp5/5+full*spirit)
  f.mana=mana<fullMana and mana or fullMana
  credited=till
 end
 local pausing=p.target.pauseAt~=nil
 local function play()
  local last=f.duration+.000001
  local steps,most=0,500+150*f.duration
  credited=0
  local play,soon,first,yieldFrame,times=own.look,last,nil,c.yieldFrame,times
  while true do
   if moved then
    soon,first,moved=last,nil,false
    for j=1,count do
     local one=times[j]
     if one<soon then soon=one;first=j end
    end
   end
   local when,i=soon,first
   if lookAt<when or lookAt==when and first and lookOrder<first then when=lookAt;i=0
   elseif not first then return end
   -- Only full ticks of 100 ms between two payments.
   local tick=floor(when*10+1e-7)*.1
   if tick>credited then credit(tick) end
   t=when
   local stopped=pausing and t>=pauseAt and t<pauseEnd
   -- What he would choose at the last instant waits a nanosecond for its cooldown (core/spell_queueing.go), out of the fight.
   if i==0 and when>=f.duration then lookAt=huge
   elseif i==0 then
    lookAt=huge
    -- First of the list, unless a spell chosen before the end of the global cooldown goes off without another look.
    if thirst and drinkAt<=when and not stopped and not (own.first and own.first(when)) then thirst() end
    if stopped then lookAt=pauseEnd
    elseif resting and when<restUntil and f.mana<restMana then
     if restRoll then
      local s=R[restRoll]*MUL%MOD;R[restRoll]=s
      lookAt=when+(.15+.2*(s/MOD))
      if restCut<lookAt then lookAt=restCut end
     else lookAt=when+.25 end
    else resting=false;play(when) end
   else
    times[i]=huge;moved=true
    if stopped and direct[i] then times[i]=pauseEnd else plays[i](when) end
   end
   steps=steps+1
   if steps%16==0 then
    if yieldFrame then yieldFrame() end
    if steps>most then error("Boucle de combat interrompue") end
   end
  end
 end
 return function()
  R=c.rng
  local n=p.duration+(p.durationVariation>0 and (roll("duration")*2-1)*p.durationVariation or 0)
  t=0
  f.duration,f.mana,f.ap,f.rap,f.sp,f.crit,f.speed,f.swift,f.pack,f.marked,f.furor=n,p.mana,p.ap,p.rap,p.sp,0,1,1,1,0,1
  c.dry=nil
  wits,soul=0,0;minds(0,0)
  lastSpent,channelEnd,resourceUntil,recuperateFrom,recuperateUntil=-10,0,0,0,0
  hitBuff,exp,phys,spellHit,arp=0,0,p.stats.phys or 0,0,0
  thorn,keen,lone,frail,medallion,badge,sharp=0,0,0,1,nil,nil,nil
  for i=1,#c.procs do local q=c.procs[i];if q.clear then q.clear() end end
  if X then X.clear() end
  if own.calm then own.calm() end
  stats=stats+1;armorUntil=-1
  delivery,ascend,unstable,casting,juju=nil,nil,nil,nil,nil
  shadowReady,windReady,tortureEnd,tortureStacks=0,0,0,0
  count,lookAt,lookOrder,resting,moved=0,huge,0,false,true
  for key in pairs(slots) do slots[key]=nil end
  for key in pairs(ready) do ready[key]=nil end
  for key in pairs(active) do active[key]=nil end
  for _,v in pairs(armorEffects) do v.expires,v.total=0,0 end
  if D.hunter then for i=1,#starters do local s=starters[i];at(s[1],s[2],s[3]) end end
  -- Boots that help against a target under a quarter of its health.
  if nearly then at(nearly,n*.75,dying) end
  start()
  -- The Paladin walks to his target: nothing is used before his first look at the rotation.
  if not D.hunter then for i=1,#starters do local s=starters[i];at(s[1],max(s[2],lookAt)-(s[4] or 0),s[3]) end end
  play()
  if own.over then own.over() end
  return n
 end
end
