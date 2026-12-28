-- One fight of a Druid in cat form, or in that of a bear at level 60 (DruidBear.lua says what he alone does), at level 60 or, alone in front of a creature, from the level that teaches him this form (D.known,
-- docs/AVANT-60.md). E.Prepare and E.NewFight replace the Rogue's (Engine.lua, Abilities.lua) and are
-- built like the Warrior's: what a profile decides is settled once, everything a fight reads often is a local. The profile is
-- DruidCat.lua, unusual effects of items are in Extras.lua. File names in the comments are those of the reference,
-- github.com/wowsims/forever, the list of priorities its only one (ui/specs/druid/feralcat/apls/adaptive.apl.siml).
local class=DeltaSimClasses.active
if not class or class.key~="DRUID" or class.engine~="mana" then return end
local E,D=DeltaSimEngine,class.combat
local min,max,floor,huge=math.min,math.max,math.floor,math.huge
local MOD,MUL=E.MOD,E.MUL
local snap=E.snap
-- A press is remembered during the last 0.4 s of a cooldown (spell_queueing.go). A trigger acts 10 ms later (aura_helpers.go).
local QUEUE,LATER=.4,.01
-- What his techniques say at the level of these fights: for each one the last rank that this level can learn and that the client does not
-- call unknown (CatRanks.lua), nothing when there is none.
local ladders=DeltaSimStrikeRanks
function D.known(p)
 local level,missing,out=p.level or 60,p.unlearned or {},{}
 for word,list in pairs(ladders) do for j=#list,1,-1 do
  if list[j][2]<=level and not missing[list[j][1]] then out[word]=list[j];break end
 end end
 return out
end

-- In a fight of his own he does what he did there: casts, by spell, in so many fights (Beta.lua). Who strikes with Shred more than with
-- Claw had the back of the creature.
function D.played(p,casts,fights)
 local o=p.options
 local function count(word)
  local n=0
  for _,rank in ipairs(ladders[word]) do n=n+(casts[rank[1]] or 0) end
  return n
 end
 o.noRip,o.noRake,o.noFaerie=count"rip"<.5*fights,count"rake"<.5*fights,count"faerie"<.5*fights
 o.noShift=(casts[1322605] or 0)<.5*fights
 if count"shred">count"claw" then o.place=nil end
end

function E.Prepare(p)
 local T,O,tgt=p.talents or {},p.options or {},p.target or {}
 local function t(name) return T[name] or 0 end
 local gear,sets=p.equipment or {},p.sets or {}
 local c={profile=p,encounter=tgt,talents=T,race=p.race}
 local level=p.level or 60
 local low=level<60
 c.level=level
 -- A creature of a lower level is easier to strike (target.go). At level 60 the addon counts every enemy as one of his level at least.
 local diff=min(3,(tgt.level or 63)-level)
 if not low then diff=max(0,diff) end
 local known=D.known(p)
 c.known=known
 local function rank(word,k) return known[word] and known[word][k or 3] or 0 end
 c.targetLevel=tgt.level or 63
 local bear=D.bears(p)
 -- The paw is his main hand, and the skill of his form stands for that of a weapon (weapon_skill.go).
 c.mh,c.dw=p.mh,false
 local tbl=E.attackTable(diff,p.mh.skill)
 c.mhTable,c.ohTable=tbl,tbl
 tbl.hit,tbl.expertise=(p.hit or 0)/100,(p.expertise or 0)/100
 -- In front of him the boss also parries, 14 % of the time, and blocks one blow in twenty, which cannot be critical then
 -- (target.go, newAttackTableHand).
 local gap=5*diff
 local front=bear or O.place=="front"
 tbl.parry=front and max(0,.05+gap*(gap>10 and .006 or .001)-tbl.expertise) or 0
 tbl.block=front and min(.05,.05+(gap-p.mh.skill)*.001) or 0
 c.behind=not O.place -- where he stands: behind it, beside it, or in front of it
 c.auraCritSupp=diff>=3 and E.mech.auraCritSuppression or 0
 c.sheetCrit,c.agiCrit=p.crit,p.agiCrit
 c.perAgility=p.perAgility or .05
 c.armorConstant=400+85*level -- weighed against the level of who strikes (spell_resistances.go)
 c.spellMissBase,c.spellHit,c.spellCrit=E.mech.spellMissByLevelDiff[diff] or max(0,.04+.01*diff),(p.spellHit or 0)/100,(p.spellCrit or 0)/100
 c.plainCrit=(p.baseSpellCrit or 0)/100
 -- The target.
 c.targetArmor,c.armorReduction=tgt.armor or 3731,tgt.armorReduction or 0
 c.exposed=tgt.exposeArmor and true or false
 c.majorArmor=c.exposed and 2250 or 0
 c.minorArmor=(tgt.curseOfRecklessness or tgt.faerieFire) and 505 or 0
 c.sunder=tgt.sunder and not c.exposed
 c.armorPen,c.flatPhysical=p.armorPen or 0,p.stats.phys or 0
 c.thorn=tgt.giftOfArthas and 8 or 0
 c.magicTaken=tgt.curseOfElements and 1.1 or 1
 -- What the talents and the pieces change (talents_feral_combat.go, talents_restoration.go, talents_balance.go, item_idols.go).
 local idol=gear[18]
 local cheaper=t"ferocity"+(idol==22397 and 2 or 0)
 c.price={shred=60-6*t"shreddingAttacks",claw=45-cheaper,rake=40-cheaper,rip=30,bite=35,ravage=60}
 -- Their numbers (claw.go, shred.go, ravage.go, rake.go, rip.go, ferocious_bite.go). The last rank of the bite comes from a book.
 c.claw,c.shred,c.ravage,c.rake,c.scratch,c.rip,c.tear=rank"claw",rank"shred",rank"ravage",rank"rake",rank("rake",4),rank"rip",rank("rip",4)
 c.bite,c.biteSpread,c.biteEach,c.biteBurn=rank"bite",rank("bite",4),rank("bite",5),rank("bite",6)
 if O.bookBite and not low then c.bite,c.biteSpread,c.biteEach,c.biteBurn=102,.7317073,181,3.30 end
 c.glow,c.glowMana=rank"faerie",rank("faerie",4)
 c.poised=known.poised and 10 or 0
 c.might=1+.02*t"naturalist"
 -- The cloud of a trinket has no defense type: his class's own chance makes a tick half as strong again (spell_outcome.go).
 c.natureTaken=c.magicTaken*c.might*(1+.5*c.plainCrit)
 c.fury=c.might*(1+.05*t"savageFury")
 c.genesis=1+.02*t"genesis"
 c.rend=1+.03*t"rendAndTear"
 c.critMult=2+.1*t"naturalInstinct"
 c.frenzy=.5*t"bloodFrenzy"
 c.keeps=t"predatoryDiscipline">0
 c.shiftEnergy=40+(gear[1]==8345 and 5 or 0)
 c.shiftCD=8-(idol==272427 and .5 or 0)-((sets[2115] or 0)>=5 and 1 or 0)
 -- What his shapes and Innervate cost is a share of the mana that his level gives: 684 and 62 at level 60.
 c.shape=max(0,floor(.55*p.baseMana+.5)-(idol==263411 and 40 or 0))*(1-.1*t"naturalShapeshifter")
 c.innervate=known.innervate and floor(.05*p.baseMana+.5)
 c.furor=.2*t"furor"
 c.ripTime=idol==220606 and 14 or 12
 c.longer=idol==278969 and (tgt.mob==2 and 3 or 1) or 0
 c.faerieTime=40+((sets[479] or 0)>=3 and 5 or 0)
 c.unending=(sets[494] or 0)>=3
 -- Mana: Spirit counts whole five seconds after a paid spell, Reflection keeps a part of it before (mana.go).
 c.casting=({[0]=0,.17,.33,.5})[t"reflection"]
 local buffs=p.buffs or {}
 -- What a totem or a blessing gives by itself, that Innervate leaves alone (mana.go, multipliedManaRegen).
 c.given=0
 for _,name in ipairs({"manaSpringTotem","greaterBlessingOfWisdom"}) do if buffs[name] then c.given=c.given+DeltaSimProfiles.part(p,name,"mp5",DeltaSimCatalog.buffs[name].mp5 or 0)/5 end end
 -- Out of his form: no Agility nor anything of the form in his attack power, his Strength without Heart of the Wild.
 c.raw=D.raw(p)
 local wild,power,claws=D.shape(p)
 c.claws=claws
 -- A bonus of Strength, Agility or Intelligence is rounded down with all that the pieces give: how far it goes from here.
 local kings=p.primaryMult or 1
 c.strMult,c.agiMult,c.intMult=kings*wild,kings,kings*wild
 c.str,c.agi,c.int=floor(c.raw.str*c.strMult+1e-8),floor(c.raw.agi*kings+1e-8),floor(c.raw.int*c.intMult+1e-8)
 c.standing=p.ap-p.agility-power-2*(c.str-floor(c.raw.str*kings+1e-8))
 -- Twenty yards to run: Dash makes him sixty per cent faster (forms.go, dash.go).
 c.arrival=floor(20/((p.run or 7)*1.6)*1000)/1000
 if low then c.arrival=0 end -- alone, the creature is on him
 c.wind=buffs.windfuryTotem
 c.gust=c.wind and DeltaSimProfiles.part(p,"windfuryTotem","gust",246) -- the attack power of the blow that it adds
 c.wisdom=not bear and buffs.judgementOfWisdom -- a bear pays with nothing but his rage: his mana stays whole
 c.chili=p.consumes and p.consumes[12217]
 c.potion=DeltaSimCatalog.consumes[p.rush]
 -- The Alchemist's Stone makes a potion of mana give more, a rune the same (consumable_potion.go).
 c.moreMana=1+((gear[13]==13503 or gear[14]==13503) and DeltaSimItems.items[13503].manaPotion or 0)
 -- Unlike a Rogue he has a use for the mana that a blow gives back.
 c.mana=true
 -- What comes back in two minutes or more: who fights one creature after the other seldom has it. options.cooldowns says whether it is
 -- played, as for the Rogue (Abilities.lua).
 c.long=O.cooldowns
 if c.long==nil then c.long=not (low and (O.place=="front" or bear)) end
 -- Below level 30 one Cat in six gives the global cooldown to Faerie Fire, from there on more than half of them do (docs/AVANT-60.md).
 -- An option that says yes or no comes first.
 c.noFaerie=O.noFaerie
 if c.noFaerie==nil then c.noFaerie=level<30 end
 E.resolveItems(p,c,bear and DeltaSimFoe)
 if not c.long then for i=#c.onUse,1,-1 do if (c.onUse[i].def.cd or 0)>=120 then table.remove(c.onUse,i) end end end
 -- Left out: what no form allows, and a trinket that his next critical strike ends, too little to count.
 for i=#c.onUse,1,-1 do if class.barred[c.onUse[i].id] or c.onUse[i].def.spent then table.remove(c.onUse,i) end end
 -- What a weapon carries (its own chance on hit, its enchant, its oil) goes off on the swings of the paw alone. Auras hear his
 -- techniques too (aura_helpers.go, canProcFrom).
 for _,pr in ipairs(c.procs) do if pr.hand then pr.mhSpecial=false end end
 E.listeners(c)
 local counted=c.hears.mhCounted
 for i=#counted,1,-1 do if counted[i].pr.hand then table.remove(counted,i) end end
 if bear then D.guard(c,p) end
 E.prepareExtras(c,p)
 c.potionID=p.rush
 -- His explosive goes with the global cooldown, not before it (major_cooldown.go): the fight throws it itself. Most of them wait
 -- until he has left his form, which Innervate alone makes him do. Juju Flurry never goes in one.
 c.explosive,c.bomb,c.juju=c.bomb,nil,nil
 for id in pairs(p.consumes or {}) do
  local x=DeltaSimCatalog.consumes[id]
  if class.barred[id] and x and c.explosive and x.name==c.explosive.name then c.grounded=true end
 end
 c.extraCD=c.immolation
 c.duration,c.durationVariation=p.duration or 180,p.durationVariation or 0
 return c
end

function E.NewFight(c)
 local record,p=c.record,c.profile
 local O=p.options or {}
 local R -- the streams of the running fight (Engine.lua)
 local function roll(name) local s=R[name]*MUL%MOD;R[name]=s;return s/MOD end

 ------------------------------------------------------------------------------
 -- What the profile decides
 ------------------------------------------------------------------------------
 local K=c.tank and D.rises(c) -- what only a bear does (DruidBear.lua), nothing for the others
 local tbl,price=c.mhTable,c.price
 local might,fury,rend,critMult=c.might,c.fury,c.rend,c.critMult
 local magicTaken=c.magicTaken
 local bleeding,bloodless=O.bleeding and not O.bloodless,O.bloodless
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
 local t,duration
 local energy,ticked,phase,cp -- energy, the tenths of a second already counted, when they fall, combo points
 local mana,full,breathed,paidUntil,flowUntil=0,0,0,0,0 -- mana, the bar, until when it is counted, the five-second rule, Innervate
 local form,low,span,speed,baseAP,sheetCrit -- his form, and what it strikes with
 local mhNext,gcdUntil,castUntil
 -- The rotation: when it looks next, the reaction of this instant, the technique kept for the end of a cooldown.
 local lookAt,reaction,reactedAt,queued,queueAt
 local clearFrom,clearUntil,omenAt,discount
 local rakeNext,rakeUntil,ripNext,ripUntil,ripBase,ripPoints
 local shiftAt,faerieAt,faerieUntil
 local buffAP,buffCrit,buffAgiCrit,buffHaste,phys=0,0,0,1,0
 local thorn -- added to every physical blow by what weakens the target
 local cloudAt
 local watch,extraHits -- an on-use effect counts hits; something in Extras.lua hears every hit
 -- What is read rarely waits in a table.
 local rare={}
 -- Cached values. `stats` changes with every buff: each attack keeps its table for one value of it.
 local stats,armor,armorUntil=0
 local spellStats,spellMiss,spellCrit,spellTop
 -- What follows the current event in the same instant: a Windfury strike or one more swing (its proc).
 local thenKind,thenRoll,thenCount={},{},0
 -- Timed events of item effects in a short list: { t, fn }.
 local events,spare,eventsMoved={},{},false
 local X
 local function schedule(at,fn,data)
  local ev=spare[#spare]
  if ev then spare[#spare]=nil else ev={} end
  ev.t,ev.fn,ev.data=snap(at),fn,data
  events[#events+1]=ev;eventsMoved=true
  return ev
 end
 local function follow(kind,u) thenCount=thenCount+1;thenKind[thenCount],thenRoll[thenCount]=kind,u end
 -- One point of energy every tenth of a second, counted when somebody looks (energy.go).
 local function credit()
  local n=floor((t-phase)*10+1e-6)
  if n>ticked then
   energy=energy+n-ticked;ticked=n
   if energy>100 then energy=100 end
  end
 end
 local function gain(n) credit();energy=energy+n;if energy>100 then energy=100 end end
 -- The reaction of a player, drawn once for each instant. The look that a swing set reads the reaction that set it (gcd.go).
 local function react()
  if reactedAt==t then return end
  reactedAt=t
  if t==rare.eventLook then reaction=rare.eventReaction;return end
  local s=R.reaction*MUL%MOD;R.reaction=s
  reaction=.15+.2*s/MOD
 end

 ------------------------------------------------------------------------------
 -- Mana
 ------------------------------------------------------------------------------
 local breathe
 do
 local points,kings=p.spirit or 0,p.primaryMult or 1
 local own,given=p.mp5/5-c.given,c.given
 -- Seconds under the five-second rule, seconds out of it, and Innervate: five times his own regeneration, all of it (mana.go).
 local function pour(from,till,flows)
  local busy=min(till,max(from,paidUntil))-from
  local rest=till-from-busy
  local n=points+rare.spirit*kings
  local spirit=min(n,50)/4+max(0,n-50)/8
  local sum
  if flows then sum=(till-from)*((own+spirit)*5+given)
  else sum=busy*(own+spirit*c.casting+given)+rest*(own+spirit+given) end
  mana=mana+sum
  if mana>full then mana=full end
 end
 -- Tenths of a second, or until now when the pace changes.
 breathe=function(now)
  local till=now and t or floor(t*10+1e-6)*.1
  if till<=breathed then return end
  local from=breathed;breathed=till
  if flowUntil>from then
   local stop=min(till,flowUntil)
   pour(from,stop,true)
   if stop>=till then return end
   from=stop
  end
  pour(from,till)
 end
 end
 -- What came back until this very moment counts first, then five seconds go without it (mana.go, SpendCost).
 local function pay(n)
  if n<=0 then return end
  if paidUntil<t then breathe(true) end
  mana,paidUntil=mana-n,t+5
 end
 local function refill(n) breathe();mana=min(full,mana+n) end

 ------------------------------------------------------------------------------
 -- Speed, power and tables
 ------------------------------------------------------------------------------
 local function haste() return c.profile.hasteMult*buffHaste end
 local function rescale(f) if mhNext>t then mhNext=snap(t+(mhNext-t)*f) end end
 -- Crit chance of a blow with `bonus` more points (spell_result.go): that of Agility and of the class is never lowered by the
 -- level of a boss, all other loses up to 1.8 points.
 local function meleeCrit(bonus)
  local pct=sheetCrit+buffCrit+bonus
  local aura=max(0,min(c.auraCritSupp,(pct-c.agiCrit-buffAgiCrit)/100))
  return pct/100-(tbl.critSupp+aura)
 end
 -- A technique: miss, dodge, parry, then a separate crit chance of what lands (spell_outcome.go). One draw serves both: its
 -- top share is the crit chance. weapon: a blocked blow of a weapon is never critical. A boss that parries a bear strikes him sooner.
 local function special(bonus,canCrit,noDefense,surer,weapon)
  local seen,miss,land,top,parry
  return function(u)
   if seen~=stats then
    seen=stats
    miss=max(0,tbl.miss-tbl.hit-(rare.hit+(surer or 0))/100)
    parry=noDefense and 0 or max(0,tbl.parry-rare.expertise/100)
    land=noDefense and miss or miss+max(0,tbl.dodge-tbl.expertise-rare.expertise/100)+parry
    top=canCrit==false and 2 or 1-(1-land-(weapon and not noDefense and tbl.block or 0))*meleeCrit(bonus)
   end
   if u<miss then return "miss" elseif u<land then
    if K and u>=land-parry then K.foe.parried(K.aimed) end
    return "dodge"
   end
   return u>=top and "crits" or "hits"
  end
 end
 -- Damage multiplier of the target's armor until `armorUntil` (spell_resistances.go). In each category only the strongest
 -- debuff counts; those of items that have none add up. The raid's Sunder Armor lands a stack every second and a half.
 local function setArmor()
  local till,major,minor=huge,c.majorArmor,max(c.minorArmor,rare.minor)
  if c.sunder then
   local stacks=min(5,1+floor(t/1.5+1e-9))
   major=max(major,450*stacks)
   if stacks<5 then till=snap(stacks*1.5) end
  end
  if faerieUntil>t then minor=max(minor,c.glow);till=min(till,faerieUntil) end
  local a=max(0,c.targetArmor-c.armorReduction-minor-max(major,rare.major)-rare.item)
  rare.bare=a -- before his own penetration
  a=max(0,a-c.armorPen-rare.pen)
  armor,armorUntil=max(E.mech.minArmorMult,1-a/(a+c.armorConstant)),till
  if K then
   -- His Faerie Fire lies on the first enemy alone.
   local b=max(0,c.targetArmor-c.armorReduction-max(c.minorArmor,rare.minor)-max(major,rare.major)-rare.item-c.armorPen-rare.pen)
   rare.others=max(E.mech.minArmorMult,1-b/(b+c.armorConstant))
  end
 end
 -- A harmful spell: a miss chance, then a separate crit chance of what lands.
 local function spellTable()
  spellStats=stats
  spellMiss=max(0,c.spellMissBase-c.spellHit-(rare.hit+rare.spellHit)/100)
  spellCrit=(sheetCrit-c.sheetCrit)/100+c.spellCrit+rare.spellCrit/100
  spellTop=1-(1-spellMiss)*spellCrit
 end
 -- always and noCrit together: no defense type in the game's files. It lands and crits at the class's base chance alone.
 local function spell(r,base,u,always,noCrit,physical)
  if spellStats~=stats then spellTable() end
  if always and noCrit then
   base=base*magicTaken*might
   if u>=1-c.plainCrit then r.crits=r.crits+1;base=base*2 else r.hits=r.hits+1 end
   r.dmg=r.dmg+base
   return true
  end
  if not always and u<spellMiss then r.miss=r.miss+1;return false end
  if physical then
   if t>=armorUntil then setArmor() end
   base=base*armor*might
  else base=base*magicTaken*might end
  if not noCrit and u>=(always and 1-spellCrit or spellTop) then
   r.crits=r.crits+1;r.dmg=r.dmg+base*1.5
  else r.hits=r.hits+1;r.dmg=r.dmg+base end
  return true
 end

 ------------------------------------------------------------------------------
 -- Stat buffs of item effects
 ------------------------------------------------------------------------------
 -- Adds (k = 1) or removes (k = -1) a buff's stats. An attribute is rounded down once multiplied: Strength gives two attack
 -- power, Agility one and critical strikes that no boss lowers.
 local plainAP,moreStr,moreAgi,moreInt=0,0,0,0
 local function apply(st,k)
  if st.sp then rare.sp=rare.sp+k*st.sp end
  if st.oilPower then rare.sp=rare.sp+k*st.oilPower end
  if st.spellHit then rare.spellHit=rare.spellHit+k*st.spellHit end
  if st.phys then phys=phys+st.phys*k end
  plainAP=plainAP+k*(st.ap or 0)
  if st.str or st.agi then
   moreStr,moreAgi=moreStr+k*(st.str or 0),moreAgi+k*(st.agi or 0)
   rare.strAP=2*(floor((c.raw.str+moreStr)*c.strMult+1e-6)-c.str)
   rare.agi=floor((c.raw.agi+moreAgi)*c.agiMult+1e-6)-c.agi
  end
  buffAP=plainAP+rare.strAP+(K and 0 or rare.agi)
  rare.crit=rare.crit+k*(st.crit or 0)
  buffAgiCrit=c.perAgility*rare.agi
  buffCrit=rare.crit+buffAgiCrit
  rare.spellCrit=rare.spellCrit+k*(st.crit or 0)
  rare.hit=rare.hit+k*(st.hit or 0)
  rare.expertise=rare.expertise+k*(st.expertise or 0)
  rare.pen=rare.pen+k*(st.armorPen or 0)
  stats=stats+1;armorUntil=-1
  if st.spi then breathe(true);rare.spirit=rare.spirit+k*st.spi end
  if st.int then
   -- More Intelligence is room in the bar, not mana (unit.go, followMaxResource).
   breathe()
   moreInt=moreInt+k*st.int
   full=p.mana+15*(floor((c.raw.int+moreInt)*c.intMult+1e-6)-c.int)
   if mana>full then mana=full end
  end
  local quick=st.haste or st.mhaste
  if quick then
   local f=(1+quick/100)^k
   buffHaste=buffHaste*f
   rescale(1/f)
  end
  if K then K.foe.apply(st,k) end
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
 -- What a blow brings: Omen of Clarity, the raid's mana, triggers
 ------------------------------------------------------------------------------
 local hears=c.hears
 -- Every item effect that listens to this blow (Engine.lua sorts them by kind). `from` is the proc whose swing this is, which
 -- never hears its own swing (extra_attack.go).
 local function hits(list,from)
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
     pr.fire(u/chance)
    end
   end
  end
 end
 local landed,wise,omen
 do
 local wind,chili,wisdom=c.wind,c.chili,c.wisdom
 local r=chili and record("Dragonbreath Chili")
 local function breath(u)
  rare.chiliReady=t+10
  r.casts=r.casts+1
  -- A cone: every other target rolls its own hit and crit, on a second stream.
  for j=1,targets(t) do
   if j>1 then u=roll("chili adds") end
   spell(r,65+X.fire,u)
  end
 end
 -- Judgement of Wisdom: one blow in two that lands, damage or not (buffs/paladin.go).
 wise=function()
  local s=R.wisdom*MUL%MOD;R.wisdom=s
  if s/MOD<.5 then refill(59) end
 end
 -- Omen of Clarity, twice a minute and once in ten seconds: a chance for each second of what lands, one for his paw, the speed of
 -- his weapon out of his form, one and a half for a spell (omen_of_clarity.go, omenSpeed).
 omen=function(seconds)
  local s=R.omen*MUL%MOD;R.omen=s
  if s/MOD<seconds/30 and t>=omenAt and c.known.omen then omenAt=snap(t+10);clearFrom,clearUntil=snap(t+LATER),snap(t+LATER+15) end
 end
 -- kind: 1 a swing, 2 a technique, 3 one that lands without damage, 4 the strike of Windfury Totem.
 landed=function(kind,list,from)
  if watch and kind~=3 then X.landed(kind~=1) end
  if list[1] then hits(list,from) end
  if extraHits then X.hits(true,kind~=1,kind==3 and "dot") end
  if chili and kind~=3 then
   local s=R.chili*MUL%MOD;R.chili=s
   if s/MOD<.05 and t>=rare.chiliReady then breath(s/MOD/.05) end
  end
  if kind~=4 then
   if wind then
    local s=R.wind*MUL%MOD;R.wind=s
    if s/MOD<.20 and t>=rare.windReady then rare.windReady=snap(t+.1);rare.blown=K and K.aimed or 1;follow("wind",s/MOD/.20) end
   end
   omen(speed)
  end
  if wisdom then wise() end
 end
 end
 -- Does the target bleed? A bleed's last tick no longer finds its own (feral.go, targetIsBleeding).
 local function open() return not bloodless and (bleeding or rakeUntil>t or ripUntil>t or rare.woundUntil>t) end

 ------------------------------------------------------------------------------
 -- Swings
 ------------------------------------------------------------------------------
 -- One kind of white attack: the paw, or the swing that an effect grants. It returns the function that plays one, given its roll.
 -- Miss, dodge, parry, glance, block, crit, hit, in this order (spell_outcome.go).
 local function attack(label,src,from)
  local r=record(label)
  local glanceLow,glanceSpan=tbl.glanceMin,tbl.glanceMax-tbl.glanceMin
  local damageRoll,glanceRoll=src.." damage",src.." glance"
  local list,missed=hears.mhWhite,hears.mhMiss
  local seen,miss,dodge,glance,block,top,parry
  return function(u)
   r.casts=r.casts+1
   if seen~=stats then
    seen=stats
    miss=max(0,tbl.miss-tbl.hit-rare.hit/100)
    parry=max(0,tbl.parry-rare.expertise/100)
    dodge=miss+max(0,tbl.dodge-tbl.expertise-rare.expertise/100)+parry
    glance=dodge+tbl.glance
    block=glance+tbl.block
    -- Crits take the top of the roll: a change of hit chance never turns one into another outcome.
    top=1-meleeCrit(0)
   end
   if u<dodge then
    if u<miss then
     r.miss=r.miss+1
     if missed[1] then hits(missed,from) end
    else r.dodge=r.dodge+1;if K and u>=dodge-parry then K.foe.parried(K.aimed) end end
    return
   end
   local s=R[damageRoll]*MUL%MOD;R[damageRoll]=s
   local dmg=low+s/MOD*span+(baseAP+buffAP)/14*speed
    if t>=armorUntil then setArmor() end
   -- A flat damage-taken bonus (Gift of Arthas) lands after the attacker's modifiers, before armor.
   dmg=((dmg+phys)*might+thorn)*armor
   if u<glance then
    r.glance=r.glance+1
    s=R[glanceRoll]*MUL%MOD;R[glanceRoll]=s
    dmg=dmg*(glanceLow+s/MOD*glanceSpan)
   elseif u>=top and u>=block then r.crits=r.crits+1;dmg=dmg*2
   else r.hits=r.hits+1 end
   r.dmg=r.dmg+dmg
   if K then K.struck(u>=top and u>=block) end
   landed(1,list,from)
  end
 end
 local windfury
 if c.wind then
  local r,outcome=record("Windfury Totem"),special(0,nil,nil,nil,true)
  windfury=function(u)
   r.casts=r.casts+1
   -- On the enemy whose blow called it (drivers.go).
   local on=rare.blown
   if K then K.aimed=on end
   local result=outcome(u)
   if K then K.aimed=1 end
   r[result]=r[result]+1
   if result=="miss" or result=="dodge" then return end
   local s=R["wind damage"]*MUL%MOD;R["wind damage"]=s
   local dmg=low+s/MOD*span+(baseAP+buffAP+c.gust)/14*speed
    if t>=armorUntil then setArmor() end
   dmg=((dmg+phys)*might+thorn)*(on>1 and rare.others or armor)
   if result=="crits" then dmg=dmg*2 end
   r.dmg=r.dmg+dmg
   if K then K.struck(result=="crits") end
   landed(4,hears.mhCounted)
  end
 end

 ------------------------------------------------------------------------------
 -- Item effects: pr.fire(u) plays one trigger (as in WarriorCombat.lua, for one hand). No weapon, leather or idol of a Druid has
 -- the other kinds: tests/cat.py looks at every piece that he can wear.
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
 -- Item damage: a magic spell rolls spell hit and spell crit, a physical one the melee table and armor. In a form the wound that
 -- a weapon opens never rolls the effects of this weapon again.
 local function damageEffect(pr,def,r)
  local direct=def.min and def.max and def.max>0
  local least,wide=def.min or 0,(def.max or 0)-(def.min or 0)
  local family=def.family and def.family==c.family and def.multiplier or def.versus and def.versus.mob==c.mob and def.versus.times
  local fatal=E.wounds.fatal[def.spell]
  local physical=def.school=="Physical"
  local damageRoll,tickRoll=pr.id.." damage",pr.id.." tick"
  local always,canCrit,torture,power=def.alwaysHits,def.canCrit,def.torture,def.power
  -- What is thrown or shot is never dodged, and a stone on the weapon adds nothing to its critical strikes.
  local shot=E.wounds.thrown[def.spell] or def.ranged
  local outcome=not def.magic and special(def.ranged and -c.stoneCrit or 0,canCrit,always or shot,always and 100)
  local wears=def.wears and wearing(pr.key,def.wears)
  local dot=def.dot
  local d=dot and (dots[pr.key] or {untilT=0})
  if d then dots[pr.key]=d end
  local steady,share=E.wounds.steady[def.spell] or def.plain,E.wounds.meets[def.spell]
  -- The other enemies that it reaches have rolls of their own, and a damage over time that ends by itself.
  local reach=E.reach[def.spell]
  local others,burning=reach and pr.id.." others",reach and dot and {{},{},{},{},{},{},{}}
  for i,one in ipairs(burning or {}) do dots[others..i]=one end
  -- One of them: the outcome, then the damage if it has any.
  local function another(kept,amount)
   local u,result=roll(others),"hits"
   local dmg=amount or direct and (least+wide*roll(others.." damage"))*(family or 1)*kept
   if outcome then
    result=outcome(u)
    if dmg then
     if physical then if t>=armorUntil then setArmor() end;dmg=(dmg*might+thorn)*armor else dmg=dmg*magicTaken*might end
     if result=="crits" then dmg=dmg*2 end
    end
   elseif def.plain then
    if dmg then dmg=dmg*magicTaken*might;if u>=1-c.plainCrit then result="crits";dmg=dmg*2 end end
   else
    if spellStats~=stats then spellTable() end
    if not always and u<spellMiss then result="miss"
    elseif dmg and canCrit and u>=(always and 1-spellCrit or spellTop) then result="crits";dmg=dmg*1.5 end
    if dmg then dmg=dmg*magicTaken*might end
   end
   if result=="miss" or result=="dodge" then r[result]=r[result]+1;return false end
   if dmg then r[result]=r[result]+1;r.dmg=r.dmg+dmg end
   return true
  end
  local function burns(ev)
   if targets(t)>1 then
    if spellStats~=stats then spellTable() end
    r.ticks=r.ticks+1
    r.dmg=r.dmg+dot.tick*might*magicTaken*(not steady and roll(others.." tick")<spellCrit and 1.5 or 1)
   end
   ev.t=snap(t+dot.period)
   if ev.t>ev.one.untilT+1e-9 then ev.t=huge;ev.one.ev=nil end
  end
  local function tick(ev)
   local dmg=dot.tick*might*(def.magic and magicTaken or 1)
   if not steady then
    if def.magic then
     if spellStats~=stats then spellTable() end
     if roll(tickRoll)<spellCrit then dmg=dmg*1.5 end
    elseif roll(tickRoll)<meleeCrit(0) then dmg=dmg*2 end
   end
   if share then
    if t>=armorUntil then setArmor() end
    dmg=dmg/(1+share*(1-armor)/armor)
   end
   r.ticks=r.ticks+1
   r.dmg=r.dmg+dmg
   ev.t=snap(t+dot.period)
   if ev.t>d.untilT+1e-9 then ev.t=huge;d.ev=nil end
  end
  return function(u)
   local result="hits"
   local n=reach and E.reached(reach,targets(t)) or 1
   local part=n>1 and reach.split and (least+wide*roll(damageRoll))/n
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
    local dmg=part or least+s/MOD*wide
    if family then dmg=dmg*family end
    if power then dmg=dmg+power*(c.sp+rare.sp) end
    if torture then dmg=dmg+(rare.tortureEnd>t and rare.tortureStacks or 0) end
    if outcome then
     result=outcome(u)
     if physical then
      if t>=armorUntil then setArmor() end
      dmg=(dmg*(fatal and t>=duration*.75 and might*fatal or might)+thorn)*armor
     else dmg=dmg*magicTaken*might end
     if result=="crits" then dmg=dmg*2 end
    elseif def.plain then
     -- No defense type in the game's files: it lands without a roll and crits at the class's base chance alone.
     dmg=dmg*magicTaken*might
     if u>=1-c.plainCrit then result="crits";dmg=dmg*2 end
    else
     if spellStats~=stats then spellTable() end
     if not always and u<spellMiss then result="miss"
     elseif canCrit and u>=(always and 1-spellCrit or spellTop) then result="crits";dmg=dmg*1.5 end
     dmg=dmg*magicTaken*might
    end
    r[result]=r[result]+1
    if torture and result=="hits" then
     rare.tortureStacks=min(def.stacks,1+(rare.tortureEnd>t and rare.tortureStacks or 0))
     rare.tortureEnd=t+def.dur
    end
    if result~="miss" and result~="dodge" then r.dmg=r.dmg+dmg end
   elseif outcome then result=outcome(u)
   elseif not always and not def.plain then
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
   if d and not (dot.keeps and d.ev) then
    d.untilT=snap(t+dot.dur)
    if physical then rare.woundUntil=max(rare.woundUntil,d.untilT) end
    if d.ev then d.ev.t=snap(t+dot.period);eventsMoved=true else d.ev=schedule(t+dot.period,tick) end
   end
  end
 end
 -- Energy, at once or a little every second: a new one starts the seconds again (items_sets.go, wildheartEnergize).
 local function energyEffect(def,r)
  if not def.period then return function() gain(def.amount);r.casts=r.casts+1 end end
  local d={}
  wounded[#wounded+1]=d
  local function drop(ev)
   d.left=d.left-1
   if form then gain(def.amount) end
   if d.left>0 then ev.t=snap(t+def.period) else ev.t=huge;d.ev=nil end
  end
  -- 10 ms after the blow. His paw strikes once a second: the second that ends at this very moment still gives its energy.
  local function begins()
   r.casts=r.casts+1
   if d.ev and d.ev.t<=t and form then gain(def.amount) end
   d.left=floor(def.dur/def.period+.5)
   local at=snap(t+def.period)
   if d.ev then d.ev.t=at;eventsMoved=true else d.ev=schedule(at,drop) end
  end
  return function() schedule(t+LATER,begins) end
 end
 local function effect(pr)
  local def,kind=pr.def,pr.def.kind
  local r=record(pr.label)
  local own=K and K.effect(pr,r)
  if own then return own end
  if kind=="extra" then
   pr.swing=attack("Extra Attack: "..pr.label,pr.id,pr)
   local count,again=def.count or 1,pr.id.." hit"
   return function(u)
    follow(pr,u)
    for _=2,count do follow(pr,roll(again)) end
   end
  elseif kind=="damage" then return damageEffect(pr,def,r)
  elseif kind=="energy" then return energyEffect(def,r)
  elseif kind=="mana" then return function() refill(def.amount);r.casts=r.casts+1 end
  elseif kind=="buff" then
   local key,st,dur,most=pr.key,def.versusDemon and c.mob==2 and {ap=120} or def.stats,def.dur,def.stacks
   -- 10 ms after the hit: the Windfury strike of the same instant is without it.
   local function begins() buff(key,st,dur,most);r.casts=r.casts+1 end
   return def.now and begins or function() schedule(t+LATER,begins) end
  elseif kind=="armor" then
   local wears=wearing(pr.key,def)
   local strike=pr.hand and E.wounds.strikes[def.spell] and special(0,false)
   return function(u)
    local result=strike and strike(u)
    if result=="miss" or result=="dodge" then r[result]=r[result]+1;return end
    wears();r.casts=r.casts+1
   end
  end
  return function() end
 end
 for _,pr in ipairs(c.procs) do
  local fire,enemy=effect(pr),pr.def.enemyChance
  pr.fire=enemy and function(u) if u<enemy then fire(u/enemy) end end or fire
 end
 -- What a bubble does when a blow empties it.
 for _,u in ipairs(K and c.onUse or {}) do
  local def=u.def.breaks
  if def then
   local id="use"..u.id
   local strikes=damageEffect({id=id,key=id,def=def},def,record(def.label))
   u.broken=function() strikes(roll(id)) end
  end
 end
 end

 ------------------------------------------------------------------------------
 -- Techniques. Each answers false when it cannot go any more.
 ------------------------------------------------------------------------------
 local shred,claw,ravage,rake,rip,bite,shift,faerie,innervate,shape
 local tickRake,tickRip
 -- What a shape and Shifting Power cost: nothing for a while with the Rune of Metamorphosis.
 local function fare() return rare.freeUntil>t and 0 or c.shape end
 do
 -- What one costs now: nothing with Clearcasting, ten less for the first one of a fight (Poised, poised.go).
 local function cost(base)
  if clearUntil>t and clearFrom<=t then return 0 end
  return base>discount and base-discount or 0
 end
 -- Pays for a technique: Clearcasting goes with it and keeps Poised for the next one (poised.go).
 local function spend(base)
  local n=cost(base)
  if energy<n then return end
  energy=energy-n
  if clearUntil>t and clearFrom<=t then clearUntil=0 else discount=0 end
  gcdUntil=snap(t+1)
  return n
 end
 -- Four fifths of the price come back when it does not land (attributes.go, MissRefund).
 local function back(n) energy=energy+.8*n;if energy>100 then energy=100 end end
 local frenzy=c.frenzy
 -- A blow that lands gives a combo point, a critical one often two (talents_feral_combat.go, applyBloodFrenzy).
 local function point(crit)
  cp=cp+1
  if crit and frenzy>0 and (frenzy>=1 or roll("frenzy")<frenzy) then cp=cp+1 end
  if cp>5 then cp=5 end
 end
 -- The strikes of the paw (claw.go, shred.go, ravage.go).
 local function strike(name,base,flat,percent,mult,noDefense,extend)
  local r=record(name)
  local outcome=special(0,nil,noDefense,nil,true)
  local hitRoll,damageRoll=name.." hit",name.." damage"
  return function()
   local n=spend(base)
   if not n then return false end
   r.casts=r.casts+1
   local s=R[hitRoll]*MUL%MOD;R[hitRoll]=s
   local result=outcome(s/MOD)
   r[result]=r[result]+1
   if result=="miss" or result=="dodge" then back(n);return end
   s=R[damageRoll]*MUL%MOD;R[damageRoll]=s
   local dmg=low+s/MOD*span+(baseAP+buffAP)/14*speed
    if t>=armorUntil then setArmor() end
   dmg=(((dmg+flat)*percent*(open() and rend or 1)+phys)*mult+thorn)*armor
   local crit=result=="crits"
   if crit then dmg=dmg*critMult end
   r.dmg=r.dmg+dmg
   point(crit)
   if extend then extend() end
   landed(2,hears.mhSpecial)
  end
 end
 local longer=c.longer
 -- The idol of Primal Attraction: a Shred makes his Rake last longer, never longer than a new one (item_idols.go).
 -- The seconds between two ticks go on: an end between two of them deals a whole one (dot.go, ExtendExpiry).
 local function extend()
  if rakeUntil>t then rakeUntil=min(rakeUntil+longer,snap(t+9));rakeNext=min(rare.rakeBeat,rakeUntil) end
 end
 shred=strike("Shred",price.shred,c.shred,2,fury,nil,longer>0 and extend)
 claw=strike("Claw",price.claw,c.claw,1.4,fury)
 ravage=strike("Ravage",price.ravage,c.ravage,4.35,might,true)
 -- Rake: a blow that no armor stops, then three ticks that read the attack power of their moment (rake.go).
 do
  local r,outcome=record("Rake"),special(0)
  local mult,hurt,bleed=fury*c.genesis,c.rake,c.scratch
  rake=function()
   local n=spend(price.rake)
   if not n then return false end
   r.casts=r.casts+1
   local result=outcome(roll("Rake hit"))
   r[result]=r[result]+1
   if result=="miss" or result=="dodge" then back(n);return end
   local dmg=(hurt+.065*(baseAP+buffAP))*(open() and rend or 1)*fury+thorn
   local crit=result=="crits"
   if crit then dmg=dmg*critMult end
   r.dmg=r.dmg+dmg
   rakeUntil,rakeNext=snap(t+9),snap(t+3);rare.rakeBeat=rakeNext
   point(crit)
   landed(2,hears.mhSpecial)
  end
  tickRake=function()
   local dmg=(bleed+.065*(baseAP+buffAP))*(open() and rend or 1)*mult
   if roll("Rake tick")<meleeCrit(0) then dmg=dmg*critMult end
   r.ticks=r.ticks+1;r.dmg=r.dmg+dmg
   rare.rakeBeat=snap(t+3)
   rakeNext=rakeUntil>t and min(rare.rakeBeat,rakeUntil) or huge
   if hears.ticks[1] then hits(hears.ticks) end
  end
 end
 -- The Symbols of Unending Life: thirty points of energy for a finisher that does not land (item_sets.go).
 local function unending() if c.unending then gain(30) end end
 -- Rip: a tick every two seconds. The points settle its base, the attack power counts up to four of them (rip.go).
 do
  local r,outcome=record("Rip"),special(0,false)
  local mult,first,each=might*c.genesis,c.rip,c.tear
  rip=function()
   if cp<1 then return false end
   local n=spend(price.rip)
   if not n then return false end
   r.casts=r.casts+1
   local result=outcome(roll("Rip hit"))
   if result~="hits" then r[result]=r[result]+1;back(n);unending();return end
   ripBase,ripPoints=first+each*cp,min(cp,4)
   ripUntil,ripNext=snap(t+c.ripTime),snap(t+2)
   cp=0
   landed(3,hears.bled)
  end
  tickRip=function()
   local dmg=(ripBase+.0114*ripPoints*(baseAP+buffAP))*(open() and rend or 1)*mult
   if roll("Rip tick")<meleeCrit(0) then dmg=dmg*critMult end
   r.ticks=r.ticks+1;r.dmg=r.dmg+dmg
   ripNext=ripUntil>t and snap(t+2) or huge
   if hears.ticks[1] then hits(hears.ticks) end
  end
 end
 -- Ferocious Bite: more for each point and for the energy that is left, which Predatory Discipline keeps (ferocious_bite.go).
 do
  local r,outcome=record("Ferocious Bite"),special(0)
  local least,wide,each,burn=c.bite*(1-c.biteSpread/2),c.bite*c.biteSpread,c.biteEach,c.biteBurn
  bite=function()
   if cp<1 then return false end
   local n=spend(price.bite)
   if not n then return false end
   r.casts=r.casts+1
   local result=outcome(roll("Bite hit"))
   r[result]=r[result]+1
   if result=="miss" or result=="dodge" then back(n);unending();return end
   if t>=armorUntil then setArmor() end
   local dmg=least+roll("Bite damage")*wide+each*cp+energy*burn+.037*cp*(baseAP+buffAP)
   dmg=((dmg*(open() and rend or 1)+phys)*might+thorn)*armor
   if result=="crits" then dmg=dmg*critMult end
   r.dmg=r.dmg+dmg
   if not c.keeps then energy=0 end
   cp=0
   landed(2,hears.mhSpecial)
  end
 end
 -- Shifting Power: his price in mana, never with a full bar of energy (shifting_power.go).
 do
  local r=record("Shifting Power")
  shift=function()
   breathe()
   local price=fare()
   if energy>=100 or mana<price or shiftAt>t then return false end
   pay(price)
   gcdUntil,shiftAt=snap(t+1),snap(t+c.shiftCD)
   gain(c.shiftEnergy)
   r.casts=r.casts+1
  end
 end
 -- Faerie Fire: free in his form, where it waits six seconds (faerie_fire.go). Clearcasting is not for it.
 do
  local r
  faerie=function()
   r=r or record("Faerie Fire")
   if not form then
    breathe()
    if mana<c.glowMana then return false end
    pay(c.glowMana)
   end
   r.casts=r.casts+1
   gcdUntil,faerieAt=snap(t+(form and 1 or max(1,1.5/p.castSpeed))),form and snap(t+6) or t
   if spellStats~=stats then spellTable() end
   if roll("Faerie Fire")<spellMiss then r.miss=r.miss+1;return end
   faerieUntil,armorUntil=snap(t+c.faerieTime),-1
   if not form then omen(1.5) end
   if c.wisdom then wise() end
  end
 end
 -- Innervate asks him to leave his form (cast.go, AutoUnshift): his weapon strikes the blow that the paw had begun, then he pays
 -- to come back, with the energy that Furor kept (forms.go).
 local function stand(on)
  form=on
  if on then low,span,speed,baseAP,sheetCrit=c.mh.min,c.mh.max-c.mh.min,c.mh.speed,p.ap,p.crit
  else
   local w=c.mh.held or c.mh
   low,span,speed,baseAP,sheetCrit=w.min,w.max-w.min,w.speed,c.standing,p.crit-c.claws
  end
  stats=stats+1
 end
 rare.stand=stand
 do
  local r,again=record("Innervate"),record("Cat Form")
  innervate=function()
   breathe()
   if mana<c.innervate then return false end
   credit()
   rare.stored,rare.leftAt=energy,t
   stand(false)
   breathe(true)
   pay(c.innervate)
   flowUntil=snap(t+20)
   rare.innervateAt=t+360
   gcdUntil=snap(t+max(1,1.5/p.castSpeed))
   r.casts=r.casts+1
  end
  shape=function()
   breathe()
   local price=fare()
   if mana<price then return false end
   pay(price)
   gcdUntil=snap(t+max(1,1.5/p.castSpeed))
   credit()
   energy=c.furor*min(rare.stored+10*(t-rare.leftAt),100)
   stand(true)
   again.casts=again.casts+1
  end
 end
 end

 -- The tests follow a fight through E.trace: press(t, technique, done, energy before and after, combo points, mana), done being
 -- false when it could not go, then tick(t, technique) and swing(t).
 local trace=E.trace
 if trace then
  local function seen(name,play)
   return function()
    credit()
    local before=energy
    local done=play()~=false
    trace.press(t,name,done,before,energy,cp,mana)
    return done
   end
  end
  shred,claw,ravage,rake,rip,bite=seen("Shred",shred),seen("Claw",claw),seen("Ravage",ravage),seen("Rake",rake),seen("Rip",rip),seen("Ferocious Bite",bite)
  shift,faerie,innervate,shape=seen("Shifting Power",shift),seen("Faerie Fire",faerie),seen("Innervate",innervate),seen("Cat Form",shape)
  local tear,scratch=tickRip,tickRake
  tickRip=function() trace.tick(t,"Rip");tear() end
  tickRake=function() trace.tick(t,"Rake");scratch() end
 end

 ------------------------------------------------------------------------------
 -- Cooldowns outside the list: worn pieces, explosives, consumables
 ------------------------------------------------------------------------------
 local majors,explode,clearUses
 do
 local uses=c.onUse
 local shared={} -- the cooldown a category of items shares
 local cdsAt=0
 local function readyAt(u)
  local at,category=u.ready,u.def.category
  if category and category~=0 then at=max(at,shared[category] or 0) end
  return at
 end
 -- An on-use item: its buff, its own cooldown and the cooldown its category shares (shared_utils.go OnUseCast).
 local function useItem(u)
  local def=u.def
  u.ready=snap(t+def.cd)
  if def.category and def.category~=0 then shared[def.category]=snap(t+(def.categoryCd or 0)) end
  local r=u.log
  r.casts=r.casts+1
  if u.id==13965 then rare.mark,rare.markUntil=def.stats.crit,snap(t+def.dur) end
  if def.custom=="mana" then
   -- At once, or a little every second (ManaProfiles.lua, springs).
   local left=def.count
   if left then schedule(t+def.period,function(ev) refill(def.mana);left=left-1;ev.t=left>0 and snap(t+def.period) or huge end)
   else refill(def.mana*(1+(def.spread or 0)*(def.spread and roll("use"..u.id)-.5 or 0))) end
   if def.stats then buff(u.key,def.stats,def.dur,1) end
   return
  elseif def.custom=="shapes" then rare.freeUntil=snap(t+def.dur);return
  elseif def.custom=="guard" then K.foe.use(def,def.spread and roll(u.key) or .5,u.broken);return
  elseif def.custom then X.use(def,r,"use"..u.id);return end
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
 for i,u in ipairs(uses) do
  local def=u.def
  u.log=record(u.label);u.key="use"..i
  -- All that it can give: it waits until this much is missing.
  u.whole=def.custom=="mana" and def.mana*(1+(def.spread or 0)/2)*(def.count or 1)
 end
 -- Everything that is ready, then the moment of the next one. Only with the global cooldown ready (major_cooldown.go).
 majors=function()
  if t<cdsAt then return end
  if c.extraCD then X.cooldowns() end
  for i=1,#uses do
   local u=uses[i]
   -- A trinket of mana waits until all that it gives fits in the bar (spell_data_energize.go).
   if u.whole then breathe() end
   if readyAt(u)<=t and (not u.whole or full-mana>=u.whole) then useItem(u) end
  end
  cdsAt=huge
  for i=1,#uses do cdsAt=min(cdsAt,readyAt(uses[i])) end
  if c.extraCD then cdsAt=X.wake(cdsAt) end
 end
 -- An explosive goes while the global cooldown runs, one that takes a moment to throw at its very start.
 local bomb=c.explosive
 if bomb then
  local r=record(bomb.name)
  local function impact()
   for j=1,targets(t) do
    local src=j==1 and "bomb" or "bomb adds"
    local dmg,u=bomb.damage*(1+(bomb.spread or 0)*(roll(src.." damage")-.5)),roll(src)
    if bomb.plain then
     local crit=u>=1-c.plainCrit
     r[crit and "crits" or "hits"]=r[crit and "crits" or "hits"]+1;r.dmg=r.dmg+dmg*magicTaken*might*(crit and 2 or 1)
    else
     -- The mark of Blackhand's Breadth is on the first target alone: the others take fewer critical strikes, no more misses.
     if j>1 and rare.markUntil>t then
      if spellStats~=stats then spellTable() end
      if u>=spellMiss then u=max(spellMiss,u-rare.mark/100*(1-spellMiss)) end
     end
     spell(r,dmg,u)
    end
   end
  end
  local function lands(ev) impact();ev.t=huge end
  explode=function()
   if rare.bombAt>t or gcdUntil-t<(bomb.cast or 0) or c.grounded and form then return end
   rare.bombAt=snap(t+(bomb.cd or 60))
   r.casts=r.casts+1
   if bomb.cast then castUntil=snap(t+bomb.cast);schedule(castUntil+.35,lands) else impact() end
  end
 end
 clearUses=function()
  for k in pairs(shared) do shared[k]=nil end
  for i=1,#uses do uses[i].ready=0 end
  cdsAt=0
 end
 end

 ------------------------------------------------------------------------------
 -- What he drinks, and the light of a Night Elf: between two techniques, with the global cooldown ready
 ------------------------------------------------------------------------------
 local early,later
 do
 local named=DeltaSimCatalog.consumes
 local tea=p.rune==7676
 local drinks,rush,rune=D.potions[p.manaPotion],c.potion,not tea and D.potions[p.rune]
 local st=rush and rush.stats
 local bonus=rush and {ap=st.ap,agi=st.agi,str=st.str,crit=st.crit,haste=st.speed}
 local plain=rush and (rush.damage or not next(st))
 local rushLog,manaLog,runeLog=rush and record(rush.name),drinks and record(named[p.manaPotion].name),p.rune and record(named[p.rune].name)
 local elune=c.race=="NightElf" and c.long and record("Elune's Light")
 local light={crit=10}
 -- Above the first Ferocious Bite of the list: a potion of mana under 1400 points, when all of it fits.
 early=function()
  majors()
  if drinks and rare.potionAt<=t then
   breathe()
   if full-mana>=2250 and mana<1400 and duration-t>=15 then
    rare.potionAt=snap(t+120);manaLog.casts=manaLog.casts+1
    mana=min(full,mana+(drinks[1]+(drinks[2]-drinks[1])*roll("mana potion"))*c.moreMana)
   end
  end
  if elune and rare.eluneAt<=t then rare.eluneAt=snap(t+180);buff("elune",light,15,1);elune.casts=elune.casts+1 end
 end
 -- Under Shifting Power: the tea with no more than 15 points of energy, a rune when it fits and he can bear it, the potion that
 -- helps his blows. Both potions share their cooldown, a rune and the tea too.
 later=function()
  if tea and energy<=15 and rare.runeAt<=t then rare.runeAt=snap(t+300);runeLog.casts=runeLog.casts+1;gain(100) end
  if rune and rare.runeAt<=t then
   breathe()
   if full-mana>=1500 and rare.health>2000 then
    rare.runeAt=snap(t+120);runeLog.casts=runeLog.casts+1
    mana=min(full,mana+rune[1]+(rune[2]-rune[1])*roll("rune"))
    rare.health=rare.health-800*might
   end
  end
  if rush and rare.potionAt<=t then
   rare.potionAt=snap(t+(rush.cd or 120));rushLog.casts=rushLog.casts+1
   if plain then X.drink(rushLog) else buff("potion",bonus,rush.duration or 30,1) end
  end
 end
 end

 ------------------------------------------------------------------------------
 -- The rotation
 ------------------------------------------------------------------------------
 local look,fire,settle,go
 do
 local T=c.talents
 local sa,bf,pd,sp=(T.shreddingAttacks or 0)>0,T.bloodFrenzy or 0,c.keeps,(T.shiftingPower or 0)>0
 local behind=c.behind
 -- The list has settings of its own for two idols, without the two talents of Shred.
 local ferocious=bf==0 and not sa and pd and sp and (p.equipment or {})[18]==22397
 local least=bf>0 and 4 or 5
 local enough=bf==0 and 75 or bf==1 and 85 or 65
 local known,glow=c.known,c.glowMana
 -- What he has not learned is not in his list.
 local useFaerie=c.minorArmor==0 and not c.noFaerie and known.faerie
 local useRip,useRake,useBite,useClaw=not O.noRip and not bloodless and known.rip,not O.noRake and not bloodless and known.rake,known.bite,known.claw
 local useShift,useInnervate=sp and not O.noShift,not O.noInnervate and c.innervate
 behind=behind and known.shred and true
 local patient=bf>=2 and not sp -- Rip at four points, whatever comes next
 local spare,ceiling,pooling -- what the length of the fight decides
 settle=function()
  local short=not sa and not ferocious and duration<=60
  local howling=not sa and bf==0 and sp and c.shiftCD<8 and not short
  spare=bf==0 and short and 2 or 4
  ceiling=howling and 48 or 53
  pooling=howling and 70 or ferocious and 65 or 60
 end
 -- Uses a technique now, or keeps it for the end of a cooldown. A new choice replaces the one that waits (spell_queueing.go).
 go=function(play,at)
  if gcdUntil>at then at=gcdUntil end
  if at<=t then queued,queueAt=nil,huge;play();return true end
  queued,queueAt=play,snap(at)+1e-6
 end
 -- One look at the list, from top to bottom: the first line that can go, goes.
 local function pass()
  credit()
  local free,left=gcdUntil<=t,duration-t
  if useFaerie and faerieUntil<=t and faerieAt<=t+QUEUE+1e-9 and (form or mana>=glow) then return go(faerie,faerieAt) end
  if not form then
   breathe()
   if mana>=fare() then return go(shape,0) end
  end
  local clear=clearUntil>t and clearFrom<=t
  local biteCost=clear and 0 or price.bite-discount
  if form and left<=1 and cp>=2 and useBite and energy>=biteCost then return go(bite,0) end
  if free then early() end
  if not form then return end
  -- Ferocious Bite while Rip has time left, with enough energy to spare.
  local window=pd and cp>=least and ripUntil-t>=spare and useBite
  local waits=false
  if window then
   if clear then waits=energy<45 else waits=energy<enough and (energy<60 or cp<5 and (bf<2 or sa)) end
   if not waits and energy>=biteCost then return go(bite,0) end
  end
  if bloodless and cp>=5 and energy>=95 and useBite then return go(bite,0) end
  if useShift and energy<=ceiling and shiftAt<=t+QUEUE+1e-9 then
   breathe()
   if mana>=fare() then return go(shift,shiftAt) end
  end
  if free then later() end
  if cp>=5 and left<8 and useBite and (pd or energy<=55) and energy>=biteCost then return go(bite,0) end
  if clear and behind then return go(shred,0) end
  local less=clear and 100 or discount
  local ripCost,shredCost,clawCost=max(0,price.rip-less),max(0,price.shred-less),max(0,price.claw-less)
  -- Rip at five points, at four when the energy for one more builder and for Rip would not be there in time.
  if useRip and cp>=4 and left>=8 and t-ripUntil>=reaction and energy>=ripCost and (cp>=5 or patient or left<9
   or not (sa and behind and energy>=shredCost and energy+10>=shredCost+ripCost or not sa and energy>=clawCost and energy+10>=clawCost+ripCost)) then return go(rip,0) end
  if useRake and left>3 and t-rakeUntil>=reaction and energy>=price.rake-less then return go(rake,0) end
  if not (bloodless and cp>=5) then
   if not waits and (cp<4 or energy>=pooling) then
    if sa then
     if behind and energy>=shredCost then return go(shred,0) end
    elseif energy>=clawCost and useClaw then return go(claw,0) end
   end
   -- Claw where Shred cannot land.
   if not behind and useClaw and energy>=shredCost and (clear or not waits) and energy>=clawCost then return go(claw,0) end
  end
  if useInnervate and free and energy<=30 and not clear and left>=15 and rare.innervateAt<=t+QUEUE then
   breathe()
   if mana<1400 and mana>=c.innervate then return go(innervate,0) end
  end
 end
 -- One look (apl.go, DoNextAction). During the global cooldown he keeps looking, a reaction after another: only what falls in the
 -- last 0.4 s can choose something.
 look=function()
  react()
  if castUntil>t then lookAt=castUntil;return end
  if t>=rare.arrival then
   -- With Clearcasting ready and somebody's Faerie Fire on the target, he came unseen and opens with Ravage.
   if rare.sneaks then
    rare.sneaks,mhNext=false,t
    if behind and known.ravage then ravage() end
   end
   if gcdUntil-t<=QUEUE+1e-9 then pass() end
   if explode and gcdUntil>t then explode();if castUntil>t then lookAt=castUntil;return end end
  elseif t==0 and useFaerie then
   -- Thirty yards: Faerie Fire goes before the run.
   faerie();lookAt=gcdUntil;return
  end
  lookAt=floor((t+reaction)*1e6+.5)/1e6
  if gcdUntil>t and gcdUntil<lookAt then lookAt=gcdUntil end
 end
 -- What was kept for the end of a cooldown goes if it still can, and the rotation looks again at once.
 fire=function()
  local play=queued
  queued,queueAt=nil,huge
  credit()
  if gcdUntil<=t then if K then K.fire(play) else play() end end
  lookAt=t
 end
 end

 ------------------------------------------------------------------------------
 -- The clock
 ------------------------------------------------------------------------------
 local play
 do
 local swing=attack("Paw","mh")
 local stops=pauseAt<huge
 if trace then
  local blow=swing
  swing=function(u) trace.swing(t);blow(u) end
 end
 local function after()
  local i=1
  while i<=thenCount do
   local kind,u=thenKind[i],thenRoll[i]
   if kind=="wind" then windfury(u) elseif K then K.swing(u,kind.swing) else kind.swing(u) end
   i=i+1
  end
  thenCount=0
 end
 play=function()
  local yieldFrame=c.yieldFrame
  local ev,evAt,steps=nil,huge,0
  while true do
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
   -- At one instant: the swing, the bleeds, what items do, then the rotation (sim.go, Step).
   local at,kind=mhNext,1
   if ripNext<at then at,kind=ripNext,2 end
   if rakeNext<at then at,kind=rakeNext,3 end
   if evAt<at then at,kind=evAt,4 end
   if lookAt<at then at,kind=lookAt,5 end
   if queueAt<at then at,kind=queueAt,6 end
   if cloudAt<=at then X.pulse(min(at,duration)) end
   if at>duration then return end
   if yieldFrame then
    steps=steps+1
    if steps%16==0 then yieldFrame() end
   end
   t=at
   local back=stops and t>=pauseAt and t<pauseEnd and pauseEnd
   if kind==5 then
    if back then lookAt=back else look() end
   elseif kind==1 then
    if back then mhNext=back
    elseif K then
     K.before()
     mhNext=floor((t+speed/haste())*1e6+.5)/1e6
     local s=R["mh hit"]*MUL%MOD;R["mh hit"]=s
     K.swing(s/MOD,swing)
    else
     mhNext=floor((t+speed/haste())*1e6+.5)/1e6
     local s=R["mh hit"]*MUL%MOD;R["mh hit"]=s
     swing(s/MOD)
     -- A swing wakes the rotation: it looks now if it was about to, otherwise after his reaction (attack.go, ReactToEvent).
     if lookAt<=t then look() end
     if castUntil<=t then
      react()
      local soon=floor((t+reaction)*1e6+.5)/1e6
      if soon<lookAt then lookAt=soon end
      if soon==lookAt then rare.eventLook,rare.eventReaction=soon,reaction end
     end
    end
   elseif kind==2 then tickRip()
   elseif kind==3 then tickRake()
   elseif kind==4 then
    eventsMoved=true
    ev.fn(ev)
    if ev.t==evAt then ev.t=huge end -- a handler that did not move its event is done with it
   elseif back then queueAt=back
   else fire() end
   if thenCount>0 then after() end
  end
 end
 end

 ------------------------------------------------------------------------------
 -- A new fight. Two functions: Lua gives a function sixty outer variables at most.
 ------------------------------------------------------------------------------
 local function clearCombat()
  phys=c.flatPhysical
  buffAP,buffCrit,buffAgiCrit,buffHaste=0,0,0,1
  plainAP,moreStr,moreAgi,moreInt=0,0,0,0
  rare.strAP,rare.agi,rare.crit,rare.spellCrit,rare.hit,rare.expertise,rare.pen,rare.spellHit,rare.sp,rare.spirit=0,0,0,0,0,0,0,0,0,0
  rare.mark,rare.markUntil,rare.woundUntil=0,0,0
  rare.minor,rare.major,rare.item,rare.tortureEnd,rare.tortureStacks=0,0,0,0,0
  armorUntil=-1
  watch,extraHits,cloudAt=false,c.extra,huge
  for i=#events,1,-1 do spare[#spare+1]=events[i];events[i]=nil end
  eventsMoved=true
  for _,b in pairs(buffs) do b.stacks=0;b.ev=nil end
  clearItems()
  thenCount=0
  rare.windReady,rare.chiliReady,rare.freeUntil=0,0,0
  rare.stand(true)
 end
 local function clearClocks()
  t,gcdUntil,castUntil=0,0,0
  energy,cp,phase=100,0,.1*roll("energy")
  ticked=floor(-phase*10+1e-6)
  full=p.mana
  mana,breathed,paidUntil,flowUntil=full,0,0,0
  queued,queueAt,reactedAt,reaction,lookAt=nil,huge,-1,.25,0
  rare.eventLook=nil
  rare.sneaks=not K and O.ready and c.encounter.faerieFire
  rare.arrival=rare.sneaks and floor(c.arrival/.7*1000)/1000 or c.arrival
  mhNext=rare.sneaks and huge or c.arrival
  -- Already there, the first swing leaves within a quarter of a second, the reaction of his page (attack.go, RandomizeMeleeTiming).
  if mhNext==0 then mhNext=floor(roll("first swing")*250)/1000 end
  clearFrom,clearUntil,omenAt,discount=0,0,0,c.poised
  -- Clearcasting got before the pull, a global cooldown earlier (feralcat.go).
  if O.ready and not K then clearUntil,omenAt=13.5,8.5 end
  rakeNext,rakeUntil,ripNext,ripUntil=huge,-9,huge,-9
  shiftAt,faerieAt,faerieUntil=0,0,0
  rare.innervateAt,rare.potionAt,rare.runeAt,rare.eluneAt,rare.bombAt=0,0,0,0,0
  rare.health=p.maxHealth
  clearUses()
 end
 X=E.Extras(c,{
  roll=roll,schedule=schedule,spell=spell,buff=buff,apply=apply,targets=targets,gain=gain,record=record,
  parried=K and function() K.foe.parried() end,
  now=function() return t end,left=function() return duration-t end,
  missed=function(u) if spellStats~=stats then spellTable() end return u<spellMiss end,
  critical=function(u) if spellStats~=stats then spellTable() end return u<spellCrit end,
  special=function(...) return special(...) end,
  flat=function(n) phys=phys+n end,
  pierce=function(n) rare.pen=rare.pen+n;armorUntil=-1 end,
  bare=function() if t>=armorUntil then setArmor() end return rare.bare end,
  move=function(ev,at) ev.t=snap(at);eventsMoved=true end,
  power=function(n) rare.sp=rare.sp+(n or 0);return rare.sp end,
  totem=function() end,juju=function() end,
  gcd=function(at) if at then gcdUntil=at end return gcdUntil end,
  restart=function() mhNext=snap(t+speed/haste()) end,
  cloud=function(at) cloudAt=at end,
  watch=function(on) watch=on end,listen=function() extraHits=true end,
 })
 if K then
  D.stand(c,K,{
   roll=roll,record=record,schedule=schedule,targets=targets,crowd=crowd,special=special,spell=spell,landed=landed,hits=hits,hears=hears,buff=buff,react=function() react();return reaction end,
   go=go,pieces=function() early();if explode then explode() end end,drink=function(r) X.drink(r) end,open=open,
   now=function() return t end,casting=function() return castUntil end,moved=function() eventsMoved=true end,
   missed=function(u) if spellStats~=stats then spellTable() end return u<spellMiss end,critical=function() return meleeCrit(0) end,
   paw=function(name) return low+roll(name)*span+(baseAP+buffAP)/14*speed end,power=function() return baseAP+buffAP end,flat=function() return phys end,
   armor=function(j) if t>=armorUntil then setArmor() end return j>1 and rare.others or armor end,
   thorn=function(n) thorn=thorn+(n or 0);return thorn end,
   -- Until when: the global cooldown, the next look, Faerie Fire, his own bleed. Clearcasting: is it there, or it goes.
   gcd=function(at) if at then gcdUntil=at end return gcdUntil end,
   look=function(at) if at then lookAt=at end return lookAt end,mark=function(at) rare.eventLook,rare.eventReaction=at,reaction end,
   lit=function() return faerieUntil end,glow=function(at) faerieUntil,armorUntil=at,-1 end,wound=function(at) rare.woundUntil=max(rare.woundUntil,at) end,
   clear=function(gone) if gone then clearUntil=0 end return clearUntil>t and clearFrom<=t end,
  })
  look=K.look
 end
 return function()
  R=c.rng
  duration=c.duration+(c.durationVariation>0 and (roll("duration")*2-1)*c.durationVariation or 0)
  t=0
  clearCombat();clearClocks();X.clear();settle()
  if K then K.begin() end
  if c.blackthorne then schedule(duration*.75,function() apply({crit=6},1) end) end
  play()
  if K then K.over() end
  return duration
 end
end
