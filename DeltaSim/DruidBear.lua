-- What only a Druid who holds as a bear does in the fights of DruidCatCombat.lua, whose paw, totems, talents and pieces he shares with the
-- cat: his hide, his rage, his techniques, his list of priorities, and what a fight of a tank is worth. The blows of the boss are those of
-- Foe.lua. File names in the comments are those of the reference, github.com/wowsims/forever.
--
-- What he exposes, for the windows (docs/DRUIDE.md, « L'Ours »), is what Foe.lua says of every tank.
local class=DeltaSimClasses.active
if not class or class.key~="DRUID" or class.engine~="mana" then return end
local E,M,D,F,db,S=DeltaSimEngine,DeltaSimProfiles,class.combat,DeltaSimFoe,DeltaSimCatalog,DeltaSim
local min,max,floor,huge=math.min,math.max,math.floor,math.huge
local snap=E.snap

------------------------------------------------------------------------------
-- His preparation and his sheet
------------------------------------------------------------------------------
-- What the page of the reference drinks for him, one explosive at a time, then his group, where nobody strikes from the shadows
-- (ui/specs/druid/feralbear/presets.ts, defaults.siml).
local held={{},{arcaneIntellect=true,prayerOfSpirit=true,markOfTheWild=true,powerWordFortitude=true,strengthOfEarthTotem=true,graceOfAirTotem=true,windfuryTotem=true,
 battleShout=true,devotionAura=true,manaSpringTotem=true,retributionAura=true,greaterBlessingOfKings=true,greaterBlessingOfMight=true,thorns=true,judgementOfWisdom=true}}
for _,id in ipairs({274275,250068,10646,12460,8411,12451,21151,9088,250329,13452,3826,13455}) do held[1][id]=true end
F.join(D,held)
-- What the windows read of a cat and of a bear, whose engine is the same one: each role finds its own when it comes (Roles.lua). Nothing of
-- the last one stays. read, setTexts, steps, cooldowns: as in DruidCat.lua. Without a priority of his own, a bear tries first what the weights
-- of his page say (Planner.lua).
local mine={bear={key="DRUID.bear",read={[8345]=true,[23198]=true,[272428]=true,[279251]=true},cooldowns={},
 setTexts={[141]={[3]="bonus.141.3"},[142]={[2]="bonus.142.2"},[161]={[3]="bonus.161.3",[4]="bonus.161.4"},[185]={[5]="bonus.struck"},[479]={[3]="bonus.faerie"},[1667]={[4]="bonus.struck"},
  [2115]={[4]="bonus.demons"},[2136]={[5]="bonus.2136.5"}},
 steps={[161]={3},[185]={5},[261]={2},[479]={3},[1667]={4},[2115]={4}}},cat={}}
local words={"key","read","cooldowns","setTexts","steps","priority"}
for _,word in ipairs(words) do mine.cat[word]=D[word] end
local turn=D.turn
function D.turn()
 turn()
 local now=F.on() and mine.bear or mine.cat
 if D.key==now.key then return end
 for _,word in ipairs(words) do D[word]=now[word] end
 S.language.again()
end
S.language.follow(function()
 local out,tips,bear=DeltaSimEffectInfo.out,DeltaSimEffectInfo.tips,F.on()
 for id in pairs(mine.bear.read) do if not mine.cat.read[id] then out[id]=not bear or nil;if not bear then tips[id]=nil end end end
 for id in pairs(mine.cat.read) do if not mine.bear.read[id] then out[id]=bear and S.text("relic.feline") or nil;if bear then tips[id]=nil end end end
end)
local step=D.step
function D.step(id,n)
 local own=F.on() and mine.bear.setTexts[id]
 return own and own[n] and S.text(own[n]) or step(id,n)
end
-- What he chooses among the helps of a group and the drinks: whatever his weights count, armor, and what answers a blow.
local weights={}
for _,x in ipairs(class.profiles) do if x.role=="bear" then weights=x.weights end end
local function useful(stats)
 for word in pairs(stats or {}) do if weights[word] then return true end end
 return false
end
local helps={windfuryTotem=true,flametongueTotem=true,greaterBlessingOfKings=true,campFishBowl=true,thorns=true,retributionAura=true,stoneskinTotem=true}
local works={[3824]=true,[3829]=true,[8956]=true,[12217]=true,[250951]=true}
local help,drink,habits,icon=D.help,D.drink,D.habits,D.icon
function D.help(name)
 if not F.on() then return help(name) end
 return helps[name] or F.firm.buffs[name]~=nil or useful(db.buffs[name])
end
function D.drink(id,row)
 if not F.on() then return drink(id,row) end
 if class.barred[id] then return false end
 return works[id] or F.firm.consumes[id]~=nil or F.potions[id]~=nil or F.brew.id==id or row.rage~=nil or row.damage~=nil or row.flat~=nil or row.mobs~=nil or row.zone~=nil or useful(row.stats)
end
-- What he can leave to another of his group, or not play, and what his target is.
function D.habits(b,flag,words)
 if not F.on() then return habits(b,flag,words) end
 local t,o,out=b.talents,b.options,{}
 local function add(...) out[#out+1]=flag(...) end
 local target=M.copy(DeltaSimDB.target);F.helped(target)
 if not (target.curseOfRecklessness or target.faerieFire) then add("noFaerie",true,9907);out[#out].shared=true end
 if not (target.vindication or target.shout) then add("noRoar",true,9898);out[#out].shared=true end
 if t.lacerate and not o.bloodless then add("noLacerate",true,414647) end
 add("noEnrage",true,5229)
 if t.rendAndTear and not o.bloodless then add("bleeding",false,12162,true) end
 add("bloodless",false,9896,true)
 return out
end
local icons={Paw=9634,Maul=9881,["Primal Bite"]=1238070,Lacerate=414647,Swipe=9908,["Demoralizing Roar"]=9898}
function D.icon(name,b) return F.on() and icons[name] or icon(name,b) end
-- The statistics that the Combat page weighs for him (UI.lua, RS.variants): what keeps him alive, or what strikes.
local function more(word,n) return function(p) p.stats[word]=(p.stats[word] or 0)+n end end
local function strong(p)
 local n=50*p.primaryMult
 p.strength,p.ap=p.strength+n,p.ap+2*n
end
local function quick(p)
 local n=50*p.primaryMult
 p.agility=p.agility+n;p.agiCrit,p.crit=p.agiCrit+n*(p.perAgility or .05),p.crit+n*(p.perAgility or .05)
end
local lasts={{label="Endurance",unit="End",delta=50,change=function(p)
  p.maxHealth=p.maxHealth+50*p.primaryMult*(1+.04*(p.talents.heartOfTheWild or 0))*15*(p.race=="Tauren" and 1.05 or 1)
 end},
 {label="Armure",unit="armure",by=100,delta=1000,change=more("armorValue",1000)},{label="Défense",unit="déf",delta=20,change=more("def",20)},{label="Agilité",unit="Agi",delta=50,change=quick},
 {label="Esquive",unit="%",delta=2,change=more("dodgep",2)}}
local strikes={{label="Force",unit="For",delta=50,change=strong},{label="Agilité",unit="Agi",delta=50,change=quick},
 {label="Critique",unit="%",delta=2,change=function(p) p.crit,p.spellCrit=p.crit+2,p.spellCrit+2 end},{label="Toucher",unit="%",delta=2,change=function(p) p.hit,p.spellHit=p.hit+2,p.spellHit+2 end},
 {label="Expertise",unit="%",delta=2,change=function(p) p.expertise=p.expertise+2 end},{label="Hâte",unit="%",delta=3,change=function(p) p.hasteMult=p.hasteMult*1.03 end}}
function D.counts() return F.on() and (F.aim()=="hold" and lasts or strikes) or nil end
-- The health that his form gives, and what it multiplies the armor of the pieces by: Bear Form from level 10, Dire Bear Form from level 40
-- (forms.go, spells 1178 and 9635).
function D.thick(level) return level<40 and 20+18*(level-10) or 600+32*(level-40) end
local function hide(level) return level<40 and 2.8 or 4.6 end
-- What is left to read once DruidCat.lua has built his sheet.
function D.armed(p,b)
 p.enchants.chest,p.enchants.hands,p.enchants.back=b.ench[5],b.ench[10],b.ench[15] -- some absorb a blow, or change his threat
 p.options.aim=p.options.aim or F.aim(p.target)
 F.helped(p.target);F.dressed(p)
 if p.options.aim=="hold" and not p.target.front then F.calls(p) end
end

------------------------------------------------------------------------------
-- What strikes him, and what a fight is worth
------------------------------------------------------------------------------
-- Rage before the talents: Maul, Swipe, Primal Bite, Lacerate, Demoralizing Roar, Feral Charge (spells_auto_gen.go).
local COST={maul=15,swipe=20,bite=20,lacerate=15,roar=10}
local CHARGE=5
-- What each one deals beside the points of its rank (CatRanks.lua): the attack power that Swipe counts, and the share of a blow of each stack
-- of Lacerate (swipe.go, lacerate.go).
local REACH,STACK=.03,.2
-- What multiplies the threat of their damage over that of the form, then the threat of what deals none.
local LOUD={maul=1.2,bite=2.1,swipe=1.75,lacerate=1.5,tick=2.3}
local GLOW,ROAR=120,48
-- Every spell of a bear is 2.15 times as loud (forms.go, 21178). A point of rage that something gives him is five of threat (rage.go), a
-- landed blow four and a half for each second of his paw.
local FORM,FED,ANGER=2.15,5,4.5
-- A press is remembered during the last 0.4 s of a cooldown (spell_queueing.go). One of Maul holds 50 ms later (maul.go).
local QUEUE,PRESS=.4,.05
-- He dodges .9 % without Agility (base_stats_auto_gen.go), and Feral Swiftness gives him two points a rank. The armor of Thick Hide,
-- a point a rank for each of his levels and one for each point of defense, is multiplied as that of his pieces is.
local function brings(t,hide,level)
 return {dodge=.9+2*t"feralSwiftness"+2*t"naturalReaction",hide=hide,tough=hide*t"thickHide",skin=level*hide*t"thickHide"}
end
-- Before level 60 (Foe.lua, F.outlasts).
function F.brings(p)
 local level=p.level
 local own=brings(function(name) return p.talents[name] or 0 end,hide(level),level)
 own.hearty,own.grown=1+.04*(p.talents.heartOfTheWild or 0),D.thick(level)
 return own
end
function D.guard(c,p)
 local T,gear,sets=c.talents,p.equipment or {},p.sets or {}
 local function t(name) return T[name] or 0 end
 local idol=gear[18]
 c.tank=true
 local level,known=c.level,c.known
 local own=brings(t,hide(level),level)
 own.life,own.weakens=p.maxHealth,205
 c.creature=F.sheet(p,own)
 c.menace=FORM*F.arm(c,c.creature)
 local cheaper=t"ferocity"+(idol==23198 and 2 or 0)
 c.price={maul=COST.maul-cheaper,swipe=COST.swipe-cheaper,bite=COST.bite-t"ferocity",lacerate=COST.lacerate-t"shreddingAttacks",roar=COST.roar}
 c.anger=ANGER*c.mh.speed
 c.sweeps=1+.1*t"feralInstinct"
 c.hush=.1*t"subtlety" -- quieter spells of nature and of the arcane, those that he does not cast himself too (talents_restoration.go)
 c.instinct=.2*t"naturalReaction"
 c.twins=idol==279251 and .1 or 0 -- a Lacerate that lands makes Primal Bite ready again (item_idols.go)
 -- The Feralheart and the Wildheart: one blow received in thirty gives ten points of rage (items_sets.go).
 c.wild=(sets[1667] or 0)>=4 or (sets[185] or 0)>=5
 -- Before the pull: Enrage ten seconds sooner, its points at once and two a second, half as much again at once with the Wolfshead Helm, one
 -- more a second with the Enraged Idol (enrage.go). Then he charges, or runs without the talent or the rage for it (feral_charge.go).
 c.early=p.options.noEnrage and 0 or 10*(gear[1]==8345 and 1.5 or 1)+9*(idol==272428 and 3 or 2)
 c.lateRage=p.options.noEnrage and 0 or idol==272428 and 3 or 2
 c.charges=t"feralCharge">0 and c.early+c.lateRage>=CHARGE
 c.arrival=floor(20/((p.run or 7)*(c.charges and 3 or 1))*1000)/1000
 c.still=1.05*c.arrival -- his paw reaches the boss a yard before he stops, and nothing else goes until then (movement.go)
 -- Who fights one creature after the other lets Enrage, that a minute brings back, to who pulls, and weakens nobody: one roar in a minute is
 -- what real bears do of it (docs/AVANT-60.md). The creature comes to him.
 if level<60 then c.early,c.lateRage,c.charges,c.arrival,c.still=0,0,false,0,0 end
 c.maul,c.gore,c.swipe,c.tick=known.maul and known.maul[3],T.primalBite and known.gore and known.gore[3],known.swipe and known.swipe[3],T.lacerate and known.lacerate and known.lacerate[3]
 F.judge(c,p.options.aim or "hold",p.maxHealth)
end

------------------------------------------------------------------------------
-- The fight
------------------------------------------------------------------------------
-- K is what DruidCatCombat.lua asks. What a piece does for a bear alone is needed first, before anything is lent.
local SOFT={Nature=true,Arcane=true}
function D.rises(c)
 local K={}
 local wounds={}
 K.wounds=wounds
 -- One trigger of a piece, nil when both forms play it alike.
 function K.effect(pr,r)
  local def,kind=pr.def,pr.def.kind
  if SOFT[def.school] then c.called[r]=c.hush end
  if kind=="energy" or kind=="mana" then return function() end
  elseif kind=="rage" then return function() K.gain(def.amount,2);r.casts=r.casts+1 end
  elseif kind=="guard" then
   local size=pr.id.." size"
   return function() K.foe.use(def,def.spread and K.roll(size) or .5);r.casts=r.casts+1 end
  elseif kind=="taken" then
   -- Whoever wears it takes so much more from every physical blow (consumables_gift_of_arthas.go).
   local d={amount=def.amount};wounds[#wounds+1]=d
   local function heals(ev) K.f.thorn(-d.amount);d.ev=nil;ev.t=huge end
   return function()
    if d.ev then d.ev.t=snap(K.f.now()+def.dur);K.f.moved() else K.f.thorn(d.amount);d.ev=K.f.schedule(K.f.now()+def.dur,heals) end
    r.casts=r.casts+1
    K.adds(def.threat or 0)
   end
  end
 end
 return K
end
-- f is what the engine lends.
function D.stand(c,K,f)
 local p,x,price=c.profile,c.creature,c.price
 local O,T=p.options,c.talents
 local roll,record,now,targets,hears,schedule=f.roll,f.record,f.now,f.targets,f.hears,f.schedule
 K.f,K.roll=f,roll
 local rage,pressed,looking,arrived -- pressed: when the Maul that he asked for begins to hold the next swing
 local over,flat,fed -- the threat of his damage beyond the one of the form, that of what deals none, and the rage that he is given
 local biteAt,glowAt,roarUntil,potionAt
 local more=c.vsMob and 1.05 or 1

 -- ---- rage, and what it wakes
 local function wake()
  local t=now()
  if t<arrived then return end
  if not looking and f.look()<=t then K.look() end
  local at=floor((t+f.react())*1e6+.5)/1e6
  if at<f.look() then f.look(at) end
  if at==f.look() then f.mark(at) end
 end
 -- kind: 1 when its points are threat too, 2 when the form adds to it. What does not fit is none.
 local function gain(n,kind)
  if kind then fed=fed+min(n,100-rage)*(kind==2 and c.menace or 1) end
  rage=min(100,rage+n)
  wake()
 end
 K.gain=gain
 function K.adds(n) flat=flat+n end
 local frenzy=c.frenzy
 local function critical()
  if frenzy>0 and (frenzy>=1 or roll("frenzy")<frenzy) then gain(5,1) end
 end
 function K.struck(crit)
  gain(crit and 2*c.anger or c.anger)
  if crit then critical() end
 end

 -- ---- what a blow of the boss brings
 local buffs=p.buffs or {}
 local aura,thorns=buffs.retributionAura and record("Retribution Aura"),buffs.thorns and record("Thorns")
 if thorns then c.called[thorns]=c.hush end
 local part=DeltaSimProfiles.part
 local holy,spikes=part(p,"retributionAura","back",20),part(p,"thorns","back",18)
 for _,u in ipairs(c.onUse) do if u.def.breaks and SOFT[u.def.breaks.school] then c.called[record(u.def.breaks.label)]=c.hush end end
 local function met(what,raw)
  if what=="dodge" then
   if c.instinct>0 and roll("natural reaction")<c.instinct then gain(5,2) end
   return
  end
  gain(raw*x.rage*x.taken)
  -- What answers a blow rolls like a spell and is never critical (buffs/retribution_aura.go, buffs/thorns.go).
  if aura then f.spell(aura,holy,roll("aura"),false,true) end
  if thorns then f.spell(thorns,spikes,roll("thorns"),false,true) end
  if hears.struck[1] then f.hits(hears.struck) end
  if c.wild and roll("feralheart")<1/30 then gain(10,2) end
 end
 K.foe=F.fight(x,{roll=roll,schedule=schedule,targets=targets,crowd=f.crowd,met=met,now=now,moved=f.moved,busy=function() return f.casting()>now() end})

 -- ---- his techniques
 local function cost(n) return f.clear() and 0 or n end
 local function spend(n,free)
  if f.clear() then f.clear(true);n=0 end
  if rage<n then return end
  rage=rage-n
  if not free then f.gcd(snap(now()+1.5)) end
  return n
 end
 -- Rend and Tear, enemy by enemy (feral.go, targetIsBleeding): his own Lacerate opens one at a time, the bleed of somebody else all of them.
 local bleeds,apart={},not O.bleeding
 for j=1,min(2,f.crowd) do bleeds[j]={j=j} end
 local function rend(j)
  if apart and j and j>1 then return bleeds[j] and bleeds[j].untilT>now() and c.rend or 1 end
  return f.open() and c.rend or 1
 end
 -- What a landed technique deals: its points, what multiplies it, how loud it is, the enemy that it reaches, whether that one bled before.
 local function deals(r,crit,dmg,mult,loud,j,bled)
  dmg=((dmg*(bled or rend(j))+f.flat())*mult+f.thorn())*f.armor(j or 1)
  if crit then dmg=dmg*c.critMult end
  r.dmg=r.dmg+dmg
  over=over+(loud-1)*dmg
  if crit then critical() end
  K.aimed=j or 1
  f.landed(2,hears.mhSpecial)
  K.aimed=1
 end
 -- One blow of his paw. Four fifths of the price come back when it does not land (feral.go, refundOnMiss).
 local function strike(name,points,mult,loud)
  local r,outcome=record(name),f.special(0,nil,nil,nil,true)
  local hitRoll,damageRoll=name.." hit",name.." damage"
  return function(n)
   r.casts=r.casts+1
   local result=outcome(roll(hitRoll))
   r[result]=r[result]+1
   if result=="miss" or result=="dodge" then gain(.8*n);return end
   deals(r,result=="crits",f.paw(damageRoll)+points,mult,loud)
  end
 end
 local bitten,broad=c.gore,c.swipe
 local mauls,bites=strike("Maul",c.maul or 0,c.fury,LOUD.maul),strike("Primal Bite",bitten or 0,c.might,LOUD.bite)
 local function bite()
  local n=spend(price.bite)
  if not n then return false end
  biteAt=snap(now()+6)
  bites(n)
 end
 -- Lacerate: what is cast can miss, then a share of a blow for each stack, this one too, that no more than a critical strike can change.
 -- The bleed keeps its rhythm when another stack comes (lacerate.go).
 local torn,outcome=record("Lacerate"),f.special(0,false)
 local mult=c.might*c.genesis
 local function tick(ev)
  local one=ev.data
  -- It ends at its own time, that its rhythm may not meet: until then another stack still finds the others.
  if now()>one.untilT+1e-9 then ev.t=huge;one.ev,one.stacks=nil,0;return end
  if targets(now())>=one.j then
   local dmg=c.tick*one.stacks*rend(one.j)*mult
   if roll("Lacerate tick")<f.critical() then dmg=dmg*c.critMult end
   torn.ticks=torn.ticks+1;torn.dmg=torn.dmg+dmg
   over=over+(LOUD.tick-1)*dmg
   if hears.ticks[1] then f.hits(hears.ticks) end
  end
  ev.t=snap(now()+3)
 end
 local function lacerate(one)
  local n=spend(price.lacerate)
  if not n then return false end
  torn.casts=torn.casts+1
  K.aimed=one.j
  local result=outcome(roll("Lacerate hit"))
  K.aimed=1
  if result~="hits" then torn[result]=torn[result]+1;gain(.8*n);return end
  -- The first one finds no bleed (lacerate.go): in a short fight, one Lacerate in five.
  local bled=rend(one.j)
  local ended=now()>=one.untilT
  one.stacks=ended and 1 or min(5,one.stacks+1)
  one.untilT=snap(now()+15)
  if one.j==1 then f.wound(one.untilT) end
  local crit=roll("Lacerate crit")<f.critical()
  local word=crit and "crits" or "hits"
  torn[word]=torn[word]+1
  deals(torn,crit,f.paw("Lacerate damage")*STACK*one.stacks,c.might,LOUD.lacerate,one.j,bled)
  if bitten and c.twins>0 and roll("twins")<c.twins then biteAt=0 end
  if not one.ev then one.ev=schedule(now()+3,tick,one) elseif ended then one.ev.t=snap(now()+3);f.moved() end
 end
 local function first() return lacerate(bleeds[1]) end
 local function second() return lacerate(bleeds[2]) end
 -- Swipe: three enemies, and nothing comes back (swipe.go).
 local swept,sweeping=record("Swipe"),f.special(0)
 local function swipe()
  if not spend(price.swipe) then return false end
  swept.casts=swept.casts+1
  local dmg=broad+REACH*f.power()
  for j=1,min(3,targets(now())) do
   K.aimed=j
   local result=sweeping(roll(j==1 and "Swipe hit" or "Swipe others"))
   K.aimed=1
   swept[result]=swept[result]+1
   if result=="hits" or result=="crits" then deals(swept,result=="crits",dmg,c.fury*c.sweeps,LOUD.swipe,j) end
  end
 end
 local lit
 local function faerie()
  lit=lit or record("Faerie Fire")
  lit.casts=lit.casts+1
  f.gcd(snap(now()+1.5));glowAt=snap(now()+6)
  if f.missed(roll("Faerie Fire")) then lit.miss=lit.miss+1;return end
  f.glow(snap(now()+c.faerieTime))
  flat=flat+GLOW*(1-c.hush)
 end
 local shout
 local function roar()
  if not spend(price.roar) then return false end
  shout=shout or record("Demoralizing Roar")
  shout.casts=shout.casts+1
  for j=1,targets(now()) do
   if f.missed(roll(j==1 and "roar" or "roar others")) then shout.miss=shout.miss+1
   else
    shout.hits=shout.hits+1;flat=flat+ROAR
    K.foe.weaken(j,30)
    if j==1 then roarUntil=snap(now()+30) end
   end
  end
 end
 -- The tests follow him as they follow a cat, his rage before and after (DruidCatCombat.lua).
 local trace=E.trace
 if trace then
  local function seen(name,play)
   return function(n)
    local before=rage+(n or 0)
    local done=play(n)~=false
    trace.press(now(),name,done,before,rage)
    return done
   end
  end
  mauls,bite,first,second=seen("Maul",mauls),seen("Primal Bite",bite),seen("Lacerate",first),seen("Lacerate",second)
  swipe,faerie,roar=seen("Swipe",swipe),seen("Faerie Fire",faerie),seen("Demoralizing Roar",roar)
 end
 -- The next swing of his paw, or one more that a piece gives: Maul in its place when he asked for it and can still pay.
 function K.swing(u,white)
  if pressed and pressed<=now() then
   pressed=nil
   if rage>=cost(price.maul) then return mauls(spend(price.maul,true)) end
  end
  white(u)
 end

 -- ---- his list (ui/specs/druid/feralbear/apls/adaptive.apl.siml). What waits for a low life never goes: he is healed.
 local target=c.encounter
 local tears=c.tick and not O.noLacerate
 local dry=O.bloodless
 local young=c.level<60
 local glows=c.minorArmor==0 and c.glow>0 and not (young and c.noFaerie or O.noFaerie)
 -- He leaves the boss as weak as another one of his group makes it.
 local roars=not young and not O.noRoar and not (target.vindication or target.shout)
 local potion=c.potion
 local firm=potion and F.potions[p.rush]
 local drunk=potion and record(potion.name)
 local st=potion and potion.stats or {}
 local bonus=firm and {firm=firm} or {ap=st.ap,agi=st.agi,str=st.str,crit=st.crit,haste=st.speed}
 local function quaff(t)
  potionAt=snap(t+(potion.cd or 120))
  drunk.casts=drunk.casts+1
  if firm or next(bonus) then f.buff("potion",bonus,potion.duration or 30,1) end
  local strong=potion.rage
  if strong then gain(strong[1]+(strong[2]-strong[1])*roll("potion rage"),2) elseif not firm then f.drink(drunk) end
 end
 local function wanes(t,one) return one.stacks<5 or one.untilT-t<7 end
 -- The first line that can go. True when something went: he looks again at once.
 local function pass(t)
  f.pieces()
  if f.casting()>t then return end
  if potion and potionAt<=t and (not potion.rage or rage<20) then quaff(t) end
  local soon=t+QUEUE+1e-9
  if f.gcd()<=soon then
   if glows and f.lit()<=t and glowAt<=soon then return f.go(faerie,glowAt) end
   if roars and roarUntil<=t and rage>=cost(price.roar) then return f.go(roar,0) end
   if bitten and biteAt<=soon and rage>=cost(price.bite) then return f.go(bite,biteAt) end
   local n=targets(t)
   local tear,wide=tears and not dry and rage>=cost(price.lacerate),broad and rage>=cost(price.swipe)
   if tear and n>=2 then
    if wanes(t,bleeds[1]) then return f.go(first,0) end
    if n==2 and wanes(t,bleeds[2]) then return f.go(second,0) end
   end
   if wide and n>=3 then return f.go(swipe,0) end
   if tear then return f.go(first,0) end
   if wide and (not tears or dry and rage>=30) then return f.go(swipe,0) end
  end
  -- Maul goes when Primal Bite is far, or with rage enough for both.
  if not pressed and c.maul then
   local n=cost(price.maul)
   if rage>=n and (not bitten or biteAt-t>1.5 or rage-n>=cost(price.bite)) then pressed=snap(t+PRESS) end
  end
 end
 -- One look (apl.go, DoNextAction): the list again and again until nothing goes. While he runs to the boss he only waits.
 function K.look()
  local t,wait=now(),f.react()
  if f.casting()>t then f.look(f.casting());return end
  if t>=arrived then
   looking=true
   for _=1,9 do if not pass(t) then break end end
   looking=false
   if f.casting()>t then f.look(f.casting());return end
  end
  if f.look()<=t then
   local at,gcd=floor((t+wait)*1e6+.5)/1e6,f.gcd()
   f.look(gcd>t and gcd<at and gcd or at)
  end
 end
 -- What was kept for the end of a cooldown, then a look at once.
 function K.fire(play)
  looking=true
  play()
  looking=false
 end
 -- He looks as the swing leaves: at once if he was about to, else in the same instant, after it (attack.go). His own swing wakes nothing else.
 function K.before()
  local t=now()
  if t<arrived then return end
  if f.look()<=t then K.look() else f.look(t) end
 end

 -- ---- a fight
 function K.begin()
  rage=c.early
  pressed=rage>=price.maul and 0 or nil -- pressed a moment before the pull
  over,flat,fed=0,0,0
  biteAt,glowAt,roarUntil,potionAt,looking,arrived=0,0,0,0,false,c.still
  K.aimed=1
  for _,one in ipairs(bleeds) do one.stacks,one.untilT,one.ev=0,0,nil end
  for _,d in ipairs(K.wounds) do d.ev=nil end
  fed=fed+c.lateRage*c.menace
  rage=rage+c.lateRage-(c.charges and CHARGE or 0)
  K.foe.start()
 end
 function K.over() c.taken,c.loud=K.foe.taken(),(over*more+flat-c.lent())*c.menace+FED*fed end
end
