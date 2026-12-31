-- What only a Protection Paladin does in the fights of ManaEngine.lua and PaladinCombat.lua, whose swings, seals, spells and pieces he
-- shares: Righteous Fury, Holy Shield, the Seal of Fury, his talents, his list of priorities, and what a fight of a tank is worth. The
-- blows of the boss are those of Foe.lua. File names in the comments are those of the reference, github.com/wowsims/forever.
--
-- What he exposes, for the windows (docs/VOLEUR-CHASSEUR-PALADIN.md, « Le Paladin Protection ») is what Foe.lua says of every tank.
local class=DeltaSimClasses.active
if not class or class.key~="PALADIN" then return end
local M,S,db,D,F=DeltaSimProfiles,DeltaSim,DeltaSimCatalog,class.combat,DeltaSimFoe
local min,max,huge,floor=math.min,math.max,math.huge,math.floor

------------------------------------------------------------------------------
-- His preparation and his sheet
------------------------------------------------------------------------------
-- What the page of the reference drinks for him, without the sapper charge: one explosive, as for everybody here. Then his group, where
-- nobody has the totem of Strength (ui/specs/paladin/protection/defaults.siml).
local held={{},{arcaneIntellect=true,prayerOfSpirit=true,markOfTheWild=true,powerWordFortitude=true,graceOfAirTotem=true,windfuryTotem=true,battleShout=true,
 leaderOfThePack=true,manaSpringTotem=true,thorns=true,greaterBlessingOfKings=true,greaterBlessingOfMight=true,greaterBlessingOfWisdom=true,judgementOfWisdom=true}}
for _,id in ipairs({13512,13935,12662,18588,21546,13454,250335,250341,13445,250350,13452,13455,12460}) do held[1][id]=true end
db.buffs.judgementOfWisdom=db.buffs.judgementOfWisdom or {}
D.tips={"judgementOfWisdom"}
function D.help(name) return name~="judgementOfWisdom" or F.on() end
local oil,detect=D.oil,D.detect
function D.oil(b) return F.on() and 20750 or oil(b) end
F.join(D,held)
local home=1
for i,x in ipairs(class.builds) do if x.role=="tank" then home=i;break end end
-- A tank is a role, not a tree (Roles.lua).
function D.detect(t) return F.on() and home or detect(t) end
-- The sheet says how he plays too. The two roles share an engine, so the sheet stays when one follows the other: only that word changes.
local turn=D.turn
function D.turn()
 turn()
 local b=S.state and S.state.sheet
 local o=b and b.engine==class.engine and b.options
 if o and o.style and (o.style=="tank")~=F.on() then o.style=class.builds[D.detect(b.talents)].style end
end
-- A rune gives between 900 and 1,500 mana, for some of his health that nothing here counts.
local RUNES={[12662]={900,1500,cd=120},[20520]={900,1500,cd=120}}
function D.drink(id,row) return row.kind~=12 or D.potions[id]~=nil or F.on() and RUNES[id]~=nil end
local STAMINA={Human=100,Dwarf=103,Undead=101} -- base_stats_auto_gen.go
-- What is left to read once ManaProfiles.lua has built his sheet.
function D.armed(p,b)
 local t,has=p.stats,p.talents
 local bare=p.level<60 and DeltaSimGrowth.bare(b.race,p.level)
 p.stamina=floor(((bare and bare.sta or STAMINA[b.race] or 100)+(t.sta or 0))*p.primaryMult*M.times(b,p.target).sta+1e-8)
 p.maxHealth=(bare and bare.hp or 1381)+20+(p.stamina-20)*15+(t.hp or 0)
 t.armorValue=(t.armorValue or 0)*(1+.02*(has.toughness or 0))
 -- The blessing of his page is without its talent: 36 mana every five seconds.
 if b.buffs.greaterBlessingOfWisdom==true then p.mp5=p.mp5-4 end
 p.enchants.chest,p.enchants.hands,p.enchants.back=b.ench[5],b.ench[10],b.ench[15] -- some absorb a blow, or change his threat
 for id,rune in pairs(RUNES) do if b.consumes[id] then p.rune=rune end end
 p.options.aim=p.options.aim or F.aim(p.target)
 for id,steps in pairs(F.setVersus) do for n,mobs in pairs(steps) do if (p.sets[id] or 0)>=n then p.ap=p.ap+(mobs[p.target.mob] or 0) end end end
 F.helped(p.target);F.dressed(p)
 if p.options.aim=="hold" and not p.target.front then F.calls(p) end
end

-- The statistics that the Combat page weighs for him (UI.lua, RS.variants): what keeps him alive, or what strikes.
local function more(word,n) return function(p) p.stats[word]=(p.stats[word] or 0)+n end end
local function strong(p)
 local n=50*p.primaryMult*(1+.02*(p.talents.divineStrength or 0))
 p.strength,p.ap=p.strength+n,p.ap+2*n
end
local function quick(p)
 local n=50*p.primaryMult
 p.agility=p.agility+n;p.agiCrit,p.crit=p.agiCrit+n*p.perAgility,p.crit+n*p.perAgility
end
local lasts={{label="Endurance",unit="End",delta=50,change=function(p) p.maxHealth=p.maxHealth+50*p.primaryMult*15 end},
 {label="Armure",unit="armure",by=100,delta=1000,change=more("armorValue",1000)},{label="Défense",unit="déf",delta=20,change=more("def",20)},{label="Agilité",unit="Agi",delta=50,change=quick},
 {label="Esquive",unit="%",delta=2,change=more("dodgep",2)},{label="Parade",unit="%",delta=2,change=more("parryp",2)},{label="Blocage",unit="%",delta=2,change=more("blockp",2)},
 {label="Valeur de blocage",unit="VB",delta=50,change=more("blockv",50)}}
local strikes={{label="Force",unit="For",delta=50,change=strong},{label="Dégâts des sorts",unit="DS",delta=50,change=function(p) p.sp=p.sp+50 end},
 {label="Intelligence",unit="Int",delta=50,change=function(p) local n=50*p.primaryMult;p.intellect,p.mana,p.spellCrit=p.intellect+n,p.mana+15*n,p.spellCrit+n*p.perIntellect end},
 {label="Mana / 5 s",unit="mp5",delta=20,change=function(p) p.mp5=p.mp5+20 end},
 {label="Critique",unit="%",delta=2,change=function(p) p.crit,p.spellCrit=p.crit+2,p.spellCrit+2 end},{label="Toucher",unit="%",delta=2,change=function(p) p.hit,p.spellHit=p.hit+2,p.spellHit+2 end},
 {label="Expertise",unit="%",delta=2,change=function(p) p.expertise=p.expertise+2 end},{label="Hâte",unit="%",delta=3,change=function(p) p.hasteMult,p.castHaste=p.hasteMult*1.03,p.castHaste*1.03 end}}
function D.counts()
 local now=S.roles.now
 return now and now.side=="hold" and (F.aim()=="hold" and lasts or strikes) or nil
end

------------------------------------------------------------------------------
-- What strikes him, and what a fight is worth
------------------------------------------------------------------------------
-- Righteous Fury: 1.8 times the threat of all that he does, 1.9 times more for what is Holy (righteous_fury.go).
local FURY,HOLY=1.8,1.9
local function shielded(p) return (db.items[(p.equipment or {})[17]] or {}).wt=="Shield" end
local function brings(t,shield)
 return {dodge=.7,parry=t"deflection",block=shield and 0 or nil,def=4*t"anticipation",taken=1-.04*t"improvedRighteousFury",value=1+.15*t"shieldSpecialization",might=1+.02*t"divineStrength"}
end
-- Before level 60 (Foe.lua, F.outlasts). A real Paladin blocks as often as his shield says, thirteen blows in a hundred more with the
-- five points of Redoubt, ten more again with Holy Shield (docs/AVANT-60.md).
function F.brings(p)
 local function t(name) return p.talents[name] or 0 end
 local own=brings(t,shielded(p))
 own.raised,own.hide=.027*t"redoubt"+.1*t"holyShield",1+.02*t"toughness"
 return own
end
function D.guard(c,p)
 local T=p.talents or {}
 local function t(name) return T[name] or 0 end
 local shield=shielded(p)
 c.tank,c.shielded=true,shield
 -- He dodges .7 % without Agility (base_stats_auto_gen.go). weakens: his own Vindication, from which the raid's stronger one takes nothing.
 local own=brings(t,shield)
 own.life,own.weakens=p.maxHealth,t"vindication">0 and 68*t"vindication" or nil
 c.creature=F.sheet(p,own)
 local two=p.mh and p.mh.two and t"twohandedWeaponSpecialization" or 0
 c.menace=FURY*({[0]=1,.93,.86,.8})[two]*F.arm(c,c.creature)
 F.judge(c,p.options.aim or "hold",p.maxHealth)
end

------------------------------------------------------------------------------
-- The fight
------------------------------------------------------------------------------
-- Mana before the talents: Righteous Fury, Templar's Bulwark (spell_data_auto_gen.go). Those of his ranks: PaladinRanks.lua.
local COST={fury=454,bulwark=110}
local none={mana=huge,low=0,width=0,hit=0}
-- A press is remembered during the last 0.4 s of a cooldown (spell_queueing.go). A trigger acts 10 ms later (aura_helpers.go).
local QUEUE,LATER,STRIKE=.4,.01,.010001
local SCROLLS=19343
-- s holds what PaladinCombat.lua shares with him.
function D.stand(c,f,own,k,K,s)
 local p,x=c.profile,c.creature
 local T,O=p.talents,p.options
 local roll,record,attack,weapon,at,now,spend,gain,fill,holy=k.roll,k.record,k.attack,k.weapon,k.at,k.now,k.spend,k.gain,k.fill,s.holy
 local function rank(name) return T[name] or 0 end
 local w,shield,costs=s.w,c.shielded,s.costs
 local known,young=D.known(p),p.level<60
 local holds,furious,spines=known.shield or none,known.fury or none,known.aura
 local mine=(O.seal=="righteous" or not known.fury) and "righteous" or "fury"
 local sealCost={fury=furious.mana*s.thrift,righteous=known.righteous and known.righteous.mana*s.thrift or huge,crusader=s.crusader and s.crusader.mana*s.thrift or huge}
 local shieldCost,bulwarkCost,furyCost=holds.mana*s.cost,young and huge or COST.bulwark*s.cost, -- once in five minutes: for a boss
  COST.fury*s.cost
 local sworn=T.shieldsworn and shield
 local steadfast=(F.pieces[p.equipment[18] or 0] or {}).shieldValue or 1
 local eternal=F.set(p,"eternal")
 local gap=min(3,(p.target.level or 63)-(p.level or 60))

 local flat,fed=0,0 -- threat that is no damage, and mana that is threat
 own.adds=function(n) flat=flat+n end
 own.fed=function(n) fed=fed+n end
 -- The trinket that quickens his casts too shortens their global cooldown: no other one does (forever/stat_bonus_cds_auto_gen.go).
 local quickCast,usual=max(1,1.5/p.castHaste),max(1,1.5/p.castHaste)
 local scrolls=((p.equipment[13]==SCROLLS or p.equipment[14]==SCROLLS) and DeltaSimItems.items[SCROLLS] or {}).onUse

 ---- his own state
 local gcd,seal,sealUntil,judgeReady,swiftReady,strikeReady,shieldReady,bulwarkReady,exorcismReady,opened
 local queued,queuedAt
 local castUntil=0 -- nothing is avoided while something is cast, an explosive (gcd.go)
 local blast,blasts,blastReady
 own.bomb=function(play,a) blast,blasts=play,a end
 local shieldUntil,charges,redoubt,stored,owed -- Holy Shield and its charges, the blows of Redoubt, the swings of Reckoning
 local hands=1 -- what quickens the running swing

 ---- mana
 -- Judgement of Wisdom, that another Paladin of his group keeps up: one landed blow in two (buffs/paladin.go).
 local wisdom=p.buffs.judgementOfWisdom
 local function wise()
  if wisdom and roll("wisdom")<.5 then
   local was=f.mana
   gain(59);fed=fed+f.mana-was
  end
 end
 local restReady=0
 -- Shield Specialization gives him 4 % of his mana, three seconds apart when he blocks (talents_protection.go).
 local function rested(free)
  if not T.shieldSpecialization or not free and now()<restReady then return end
  if roll(free and "sworn mana" or "shield mana")<.5*rank"shieldSpecialization" then
   if not free then restReady=now()+3 end
   gain(.04*f.full)
  end
 end

 ---- what his swings set off
 local bubble={absorb=0,dur=30,under=2}
 local furyHit,furyJudge=holy("Seal of Fury",.082,"critOnly"),holy("Judgement of Fury",.352,"undodgeable")
 local pending=0
 local made=DeltaSimEngine.Made(p.target.level)
 local function unleash(t)
  local n=pending
  pending=0
  for _=1,n do
   if seal=="fury" then
    local dealt=furyHit(t,(furious.hit+.082*f.sp)*s.improved)
    if shield and dealt>0 then bubble.absorb=dealt*made;own.foe.use(bubble,.5) end
    s.mhSeal(t,true)
   elseif seal=="righteous" then s.sealHit(t,"righteous",false,nil) end
  end
 end
 -- Vindication lies on who he strikes five times a minute (talents_retribution.go).
 local wears,vindicated=rank"vindication">0,w.speed*5/60
 local function resisted() return max(0,(gap>=3 and 17 or max(0,4+gap))-p.spellHit-k.bonuses())/100 end
 -- A blow of the weapon landed.
 function K.lands(t)
  if sealUntil>t and seal~="crusader" then pending=pending+1;if pending==1 then at(unleash,t+STRIKE,unleash) end end
  wise()
  if wears and roll("vindication")<vindicated and roll("vindication hit")>=resisted() then own.foe.weaken(1,30) end
 end
 -- Reckoning: the next swing of the main hand, one that misses too, brings those that he has stored. The strike of the totem of the
 -- winds spends them for nothing (talents_protection.go).
 local again=attack("Reckoning","white")
 local function reckon(t)
  local n=owed
  owed=0
  for _=1,n do
   if again(weapon(w,"Reckoning damage"))>0 then s.struck(t);K.lands(t);s.mhWhite(t,false) end
  end
 end
 function K.swung(t,from)
  if stored==0 then return end
  if from then owed=stored;at(reckon,t,reckon) end
  stored=0
 end
 local swingHit=attack("Main Hand","white")
 local function swing(t)
  local dealt=swingHit(weapon(w,"Main Hand damage"))
  K.swung(t,true)
  if dealt>0 then
   if s.onCast then s.onCast() end
   s.struck(t);K.lands(t);s.mhWhite(t,false)
  end
  hands=p.hasteMult*f.speed
  at("main",t+w.speed/hands,swing)
 end
 own.paced=function(t)
  local rate=p.hasteMult*f.speed
  local when=k.due("main") or huge
  if when<huge and when>t then k.move("main",t+(when-t)*hands/rate) end
  hands=rate
 end
 own.restart=function(t) k.move("main",t+w.speed/hands) end

 ---- what a blow of the boss brings
 local schedule,moved,forget=F.clock(at,k.move,now)
 local struck,blocked=k.answers("struck",x.every),k.answers("blocked",x.every)
 -- What answers a blow rolls like a spell, is never critical and wakes nothing (buffs/retribution_aura.go, buffs/thorns.go).
 local aura,thorns=attack("Retribution Aura","pulse","Holy"),p.buffs.thorns and attack("Thorns","pulse","Nature")
 local spikes=DeltaSimProfiles.part(p,"thorns","back",18)
 local function answer()
  if spines then aura(spines.low+.06*f.sp,-200) end
  if thorns then thorns(spikes,-200) end
 end
 local raised=6*rank"redoubt"
 local function guard()
  local up=charges>0
  own.foe.shield((up and 30 or 0)+(redoubt>0 and raised or 0),up and steadfast or 1)
 end
 local function crumbles() redoubt=0;guard() end
 local function lowers() charges=0;guard() end
 local shieldHit,shieldOther=holy("Holy Shield",.065,"pulse"),attack("Holy Shield","pulse","Holy") -- his judgement only lies on the first
 local swornHit=holy("Shieldsworn",.065,"spell")
 local function store() stored=min(4,stored+1) end
 local storeReady=0
 local function redoubts() redoubt=5;guard();at(crumbles,now()+10,crumbles) end
 local eye,mirror=.05*rank"eyeForAnEye",record("Eye for an Eye")
 local function missed()
  if raised>0 and roll("redoubt")<.1 then at(redoubts,now()+LATER,redoubts) end
 end
 local function met(what,raw,_,j)
  local t=now()
  if what=="dodge" or what=="parry" then
   if what=="parry" then
    local when=k.due("main")
    if when and when<huge and when>t then k.move("main",t+F.sooner(when-t,w.speed/hands)) end
   end
   return missed()
  end
  if what=="block" then
   if redoubt>0 then redoubt=redoubt-1;if redoubt==0 then guard() end end
   if charges>0 then
    if j==1 then shieldHit(t,holds.low+.065*f.sp,-200) else shieldOther(holds.low+.065*f.sp,-200) end
    charges=charges-1
    if charges==0 then guard() end
   end
   rested()
   if t>=storeReady and roll("reckoning")<.08*rank"reckoning" then storeReady=t+1.5;at(store,t+LATER,store) end
   blocked(t)
  elseif what=="crit" then
   if roll("reckoning crit")<.2*rank"reckoning" then at(store,t+LATER,store) end
   if eye>0 then
    local back=min(own.foe.through(raw)*eye,p.maxHealth/2)
    mirror.hits,mirror.dmg=mirror.hits+1,mirror.dmg+back
   end
  end
  at(answer,t+LATER,answer)
  struck(t)
  missed()
 end
 own.foe=F.fight(x,{roll=roll,schedule=schedule,moved=moved,now=now,targets=k.targets,crowd=k.crowd,met=met,missed=missed,busy=function() return castUntil>now() end})
 own.parried=own.foe.parried
 if scrolls then
  local apply=own.foe.apply
  own.foe.apply=function(st,n)
   if st==scrolls.stats then quickCast=n>0 and max(1,1.5/p.castHaste/(1+st.haste/100)) or usual end
   apply(st,n)
  end
 end

 ---- his spells
 local function judgement(t,swift)
  if not swift and not spend(costs.judge) then return false end
  if roll("sanctified")<s.often then gain(sealCost[seal]*s.refund) end
  if eternal>0 and not swift and roll("eternal")<.2 then fill(eternal) end -- item_sets.go
  if s.lands then s.lands(t) end
  if seal=="fury" then
   if furyJudge(t,(furious.low+furious.width*roll("Judgement damage")+.352*f.sp)*s.improved*s.law,s.sure(t) and 100 or s.conviction)>0 then wise() end
  elseif seal=="righteous" then if s.judged(t)>0 then wise() end end
  if swift then swiftReady=t+s.swiftCD else judgeReady=t+s.judgementCD end
  if s.wild then strikeReady=strikeReady-1 end
  return true
 end
 local wall={absorb=p.maxHealth,dur=8,under=1}
 local walls=record("Templar's Bulwark")
 -- What goes by itself, beside the global cooldown, before all the rest (autocast_other_cooldowns): once that one is over, but for an
 -- explosive, which goes while it runs, when it leaves room for the throw (major_cooldown.go). True when he throws one.
 local function presses(t)
  if gcd>t then
   local cast=blast and blastReady<=t and (blasts.cast or 0)
   if cast and (gcd-t>=cast-1e-9 or cast>1) then
    castUntil=t+cast
    blastReady=castUntil+max(1,blasts.cd or 60)
    at(blast,castUntil,blast)
    return true
   end
   return
  end
  if T.templarsBulwark and bulwarkReady<=t and spend(bulwarkCost) then
   walls.casts=walls.casts+1
   bulwarkReady=t+300-30*rank"sacredDuty"
   own.foe.use(wall,.5)
  end
  if T.divineFavor and s.useShock then s.bless(t) end
 end
 local shields=record("Holy Shield")
 local creed=rank"ironCreed"
 local function eased() own.foe.eased(1-.02*creed,6) end
 local play={}
 function play.seal(t) if spend(sealCost[mine]) then seal,sealUntil=mine,t+30;return quickCast end end
 function play.ground(t)
  if not spend(costs.ground) then return end
  s.ground(t)
  -- The ground lands on each enemy as a spell of its own: that wakes the Judgement of Wisdom and his pieces, its ticks do not
  -- (consecration.go).
  local lost=max(0,resisted()-s.precise/100-(p.stats.holyHit or 0)/100)
  for _=1,k.targets() do if roll("ground lands")>=lost then wise();k.hears() end end
  return quickCast
 end
 function play.shock(t)
  local cast,landed=s.shock(t)
  if landed then wise() end
  return cast and quickCast
 end
 function play.shield(t)
  if not spend(shieldCost) then return end
  shields.casts=shields.casts+1
  shieldReady,shieldUntil,charges=t+10,t+10,4
  guard();at(lowers,t+10,lowers)
  return quickCast
 end
 function play.strike(t)
  if not spend(costs.strike) then return end
  strikeReady=t+(T.shieldsworn and 6 or 10)
  local dealt=s.strike(t)
  if creed>0 then at(eased,t+LATER,eased) end
  if dealt>0 then
   if T.sacredArbiter then s.struck(t) end
   if sworn then
    rested(true)
    if charges>0 and shieldUntil>t then swornHit(t,holds.low+.065*f.sp) end
   end
   wise()
   if wears and roll("vindication")<vindicated and roll("vindication hit")>=resisted() then own.foe.weaken(1,30) end
   s.mhSpecial(t,sworn) -- a blow of the shield never wakes the totem of the winds (attack.go, StrikesWithShield)
  end
  return 1.5
 end
 function play.exorcism(t)
  if not spend(costs.exorcism) then return end
  exorcismReady=t+s.exorcismCD
  if s.exorcise(t) then wise() end
  return quickCast
 end

 ---- his list (ui/specs/paladin/protection/apls/default.apl.siml)
 -- The first spell of the list that he can pay and that comes back within the last instants of its cooldown, and when.
 local function pick(t)
  local soon,mana=t+QUEUE,f.mana
  local groundReady,shockReady=s.ready()
  if (seal~=mine or sealUntil<=t) and mana>=sealCost[mine] then return "seal",t end
  if not s.noGround and groundReady<=soon and mana>=costs.ground then return "ground",groundReady end
  if s.useShock and shockReady<=soon and mana>=costs.shock and (not T.consecratedGround or s.marked(t)) then return "shock",shockReady end
  if T.holyShield and shield and shieldReady<=soon and mana>=shieldCost then return "shield",shieldReady end
  if strikeReady<=soon and mana>=costs.strike then return "strike",strikeReady end
  if exorcismReady<=soon and mana>=costs.exorcism then return "exorcism",exorcismReady end
 end
 -- Until when a look finds nothing more, with how much mana.
 local least,first
 local function option(t,ready,price) if ready>t then first=min(first,ready-QUEUE) else least=min(least,price) end end
 local function rest(t)
  local groundReady,shockReady=s.ready()
  least,first=huge,huge
  if sealUntil>t then option(t,judgeReady,costs.judge);first=min(first,sealUntil);if s.swift then option(t,swiftReady,0) end end
  if seal~=mine or sealUntil<=t then least=min(least,sealCost[mine]) end
  if not s.noGround then option(t,groundReady,costs.ground) end
  if s.useShock then option(t,shockReady,costs.shock) end
  if T.holyShield and shield then option(t,shieldReady,shieldCost) end
  option(t,strikeReady,costs.strike);option(t,exorcismReady,costs.exorcism)
  if T.templarsBulwark then option(t,bulwarkReady,bulwarkCost) end
  if T.divineFavor and s.useShock then least=0 end
  if first>t then k.rest(least,first,nil,"look") end
 end
 local function act(t)
  -- His pieces go first, at the very start of the fight (ManaEngine.lua, starters).
  if not opened then opened=true;k.look(t+1e-9);return end
  if castUntil>t then k.look(castUntil);return end
  local react=.15+.2*roll("look")
  if queued and t>=queuedAt then
   local one=queued
   queued=nil
   if one=="judge" then if sealUntil>t then judgement(t) end
   elseif one=="swift" then if sealUntil>t then judgement(t,true) end
   elseif gcd<=t then local wait=play[one](t);if wait then gcd=t+wait end end
  end
  queued=nil
  local more
  repeat
   more=false
   if presses(t) then k.look(castUntil);return end
   local live=sealUntil>t
   if live and judgeReady<=t and judgement(t) then more=true
   elseif live and judgeReady>t and judgeReady-t<=QUEUE and f.mana>=costs.judge then queued,queuedAt="judge",judgeReady
   elseif live and s.swift and judgeReady-t<=s.judgementCD-react and swiftReady<=t then more=judgement(t,true)
   elseif live and s.swift and judgeReady-t<=s.judgementCD-react and swiftReady-t<=QUEUE then queued,queuedAt="swift",swiftReady
   elseif gcd<=t then
    local one,when=pick(t)
    if one and when<=t then
     local wait=play[one](t)
     if wait then gcd=t+wait;more=true end
    elseif one then queued,queuedAt=one,when end
   end
  until not more
  local next
  if gcd>t then
   -- A judgement whose cooldown ends meanwhile brings a look a hundredth of a second later (judgement.go).
   next=gcd
   if judgeReady>t then next=min(next,judgeReady+LATER) end
   if s.swift and swiftReady>t then next=min(next,swiftReady+LATER) end
  else next=t+react end
  if queued then next=min(next,queuedAt) end
  k.look(max(t+1e-6,next))
  if gcd<=t and not queued then rest(t) end
 end
 own.look=act
 own.casts=function(t,seconds)
  if gcd>t+1e-8 then return false,gcd-1e-9 end
  gcd=t+seconds/p.castHaste
  castUntil,queued=gcd,nil
  k.look(gcd)
  return true,gcd
 end

 ---- a fight
 -- Before the pull: Righteous Fury at -20 s, his aura at -18.5, the Seal of the Crusader at -1.5. Spirit works again from -15 on.
 local spirit=min(p.spirit,50)/4+max(0,p.spirit-50)/8
 local early=min(p.mana,p.mana-furyCost+18.5*p.mp5/5+(13.5+5*min(1,f.castingRegen))*spirit)
 local function begin()
  s.open();forget()
  gcd,judgeReady,swiftReady,strikeReady,shieldReady,bulwarkReady,blastReady,exorcismReady,opened=0,0,0,0,0,0,0,(p.target.mob==8 or p.target.mob==2) and costs.exorcism<huge and 0 or huge,nil
  queued,queuedAt,castUntil,shieldUntil,charges,redoubt,stored,owed,pending,restReady,storeReady=nil,0,0,0,0,0,0,0,0,0,0
  flat,fed=0,0
  local mana=young and p.mana or early
  seal,sealUntil=nil,0
  -- One fight after the other, his aura and Righteous Fury never went down: his seal alone is new.
  if young and sealCost[mine]<huge then mana=mana-sealCost[mine];seal,sealUntil=mine,28.5 end
  if s.crusader then mana=mana-sealCost.crusader;seal,sealUntil="crusader",28.5 end
  f.mana=min(p.mana,mana+1.5*(p.mp5/5+min(1,f.castingRegen)*spirit))
  hands,quickCast=p.hasteMult*f.speed,usual
  own.foe.start()
  -- The boss is there: he strikes within a quarter of a second, the reaction of his page (attack.go, RandomizeMeleeTiming). The Seal of
  -- the Crusader hurries him by 40 %, and the one that takes its place at once stretches what is left (seal_of_the_crusader.go).
  at("main",floor(roll("first swing")*250)/1000*(seal=="crusader" and 1.4 or 1),swing)
  k.look(0)
 end
 local strike,sent=record("Holy Strike"),record("Shieldsworn")
 own.over=function()
  local all=0
  for _,r in ipairs(own.hallows) do all=all+r.dmg end
  c.taken=own.foe.taken()
  c.loud=((HOLY-1)*(all+mirror.dmg)+HOLY*(.1*creed*strike.dmg+.2*(shields.dmg+sent.dmg))-c.lent()+flat)*c.menace+.5*fed
 end
 return begin
end
