-- Paladin DPS. Judgement is off the global cooldown and leaves the current seal up.
-- D.fight prepares a profile for the engine (ManaEngine.lua, E.NewFight) and returns the function that starts a
-- fight. What a fight changes often is a local of D.fight. Appointments and attacks receive the time as `t`.
local class=DeltaSimClasses.active
if not class or class.key~="PALADIN" then return end
local D=class.combat
local min,max,huge,abs,floor,sqrt=math.min,math.max,math.huge,math.abs,math.floor,math.sqrt
-- Gloves and librams that change his spells (sim/paladin/item_armor.go, item_librams.go).
D.read={[16410]="crusader",[16471]="crusader",[23274]="crusader",[23203]="fervor",[249397]="undead",[249442]="seals",[272434]="swift",[272435]="law",[278278]="beasts",[279248]="shock",[278238]="effect.cheapSpells"}
DeltaSim.language.follow(function() for id,word in pairs(D.read) do DeltaSimEffectInfo.tips[id]=DeltaSim.texts["relic."..id] or DeltaSim.texts[word] or DeltaSim.text("relic."..word) end end)
-- What a piece casts without a level of its own: Revelation never rolls on it (common/forever/enchants.go, its level share).
local mute={}
for id in ("7712 7714 9057 9796 13519 13527 13897 13907 16400 16614 16898 18077 18081 20004 1265634 1291570 1292152 1292675 1292679 1293333 1293429 1293782 1294940 1302247 1306765 1306933 1312176 1312330 1315996 1316039 1317583 1318068 1318121 1318324 1319378 1320925 1322295"):gmatch("%d+") do mute[tonumber(id)]=true end
-- What his spells say at the level of these fights: for each one the last rank that this level can learn and that the client does not
-- call unknown (PaladinRanks.lua), nothing when there is none. A level above the one that teaches it adds its points to both ends of the
-- roll, until the last level that counts (sim/core/spelldata/effect.go). A talent teaches the first rank of its own spell whatever the
-- level: one player in three has his points up to five levels early, from the Legacy of his account (docs/AVANT-60.md).
local ladders,taught=DeltaSimPaladinRanks,{command="sealOfCommand",shock="holyShock",shield="holyShield"}
function D.known(p)
 local level,missing,taken,out=p.level,p.unlearned or {},p.talents or {},{}
 for word,list in pairs(ladders) do for j=type(list)=="table" and #list or 0,1,-1 do
  local q=list[j]
  -- Every Paladin is born with the first seal, under another number.
  if (q[2]<=level or j==1 and taught[word] and (taken[taught[word]] or 0)>0) and (not missing[q[1]] or word=="righteous" and j==1 and not missing[ladders.born]) then
   local more=max(0,min(level,q[4])-q[2])
   out[word]={spell=q[1],mana=q[3],low=q[5]+more*(q[7] or 0),width=q[6]}
   if word=="righteous" then out[word].hit=(q[8]+more*q[9])/100
   elseif word=="strike" then out[word].share=q[8]/100
   -- Half of what a stunned target takes: 339 to 373 at level 60 (seal_of_command.go).
   elseif word=="command" then out[word].low,out[word].width=out[word].low/2,q[6]/2
   -- What its judgement adds never grows, the attack power of the seal does (seal_of_the_crusader.go).
   elseif word=="crusader" then out[word].low,out[word].ap=q[5],floor(q[6]+more*q[7])
   -- To a hundredth of a point, as the fights of level 60 have it: 125.32 to 136.80.
   elseif word=="fury" then
    local whole=q[6]+max(0,min(level,q[10])-q[9])*q[7]
    out[word].hit,out[word].low,out[word].width=q[5],floor(100*whole*(1-q[8]/2)+.5)/100,floor(100*whole*q[8]+.5)/100
   elseif word=="shield" or word=="aura" then out[word].low=q[5] end
   break
  end
 end end
 -- At level 60 the fights keep the ends of the tooltip, 170 to 187, for a roll of 170.2 to 186.2.
 if level==60 and out.righteous and out.righteous.spell==20293 then out.righteous.low,out.righteous.width=170,17 end
 -- These two cost a share of the mana that his level gives, to the nearest point (core/mana.go, newManaCost).
 local judge=ladders.judgement
 out.judgement=level>=judge.level and not missing[20271] and floor(judge.percent*p.baseMana/100+.5) or nil
 out.favor=floor(ladders.favor.percent*p.baseMana/100+.5)
 return out
end
local none={mana=huge,low=0,width=0,share=0,hit=0} -- a spell that he does not have yet is never paid for
function D.fight(c,f,own,k)
 local p=c.profile
 local T,O=p.talents,p.options
 local roll,record,attack,weapon,listener=k.roll,k.record,k.attack,k.weapon,k.listener
 local at,dot,targets,spend,aura,now=k.at,k.dot,k.targets,k.spend,k.aura,k.now
 local known=D.known(p)
 local function rank(word) return known[word] or none end
 local K=O.style=="tank" and {} or nil -- what only a tank does (PaladinTank.lua), nothing for the others
 if K then own.hallows={} end

 ------------------------------------------------------------------------------
 -- What the profile decides
 ------------------------------------------------------------------------------
 local w=p.mh
 local libram=D.read[p.equipment[18] or 0]
 local mob=p.target.mob
 local weaponMult=(w.two and (1+.02*(T.twohandedWeaponSpecialization or 0)) or 1)*(libram=="undead" and mob==8 and 1.01 or 1)
 local vengeanceMult,groundMult=.01*(T.vengeance or 0),1+.05*(T.consecratedGround or 0)
 -- Thornrot Treads: every spell of his bar is Holy.
 local light=D.read[p.equipment[8] or 0] and .99 or 1
 local cost,conduit=light*(1-.02*(T.benediction or 0)),1-.2*(T.holyConduit or 0)
 local improved=1+.03*(T.improvedSeals or 0)
 local crusader=not O.noCrusader and known.judgement and known.crusader or nil
 -- What a people adds against a kind of creature leaves out what the judgement adds to a blow (core/racials.go).
 local race=mob==1 and (p.race=="Dwarf" or p.race=="Troll") and 1.05 or 1
 local crusaderPower=not crusader and 0 or crusader.low+(libram=="fervor" and 33 or 0)+(D.read[p.equipment[10] or 0]=="crusader" and 20 or 0)
 local crusaderTaken=crusaderPower/race
 local primary=T.sealOfCommand and known.command and O.seal~="righteous" and "command" or known.righteous and "righteous" or nil
 local twist=T.unsealedWrath and primary=="command" and known.righteous and not O.seal
 local useShock=T.holyShock and known.shock and not O.noShock
 local judgementCD=10-(T.improvedJudgement or 0)-((p.sets[2106] or 0)>=5 and .5 or 0)
 local shockCD=10+(K and DeltaSimFoe.set(p,"shock")/1000 or 0)
 local sanctified=T.sanctifiedJudgement or 0
 local conviction=-2*(T.conviction or 0)
 local exorcismCD=15*(1-({[0]=0,.17,.33})[T.purifyingPower or 0])
 local thrift=libram=="seals" and .95*cost or cost
 local sealCost={command=rank("command").mana*thrift,righteous=rank("righteous").mana*thrift}
 local primaryCost=primary and sealCost[primary] or huge
 local law,wild,swiftCD=libram=="law" and 1.04 or 1,libram=="beasts" and mob==1,libram=="swift" and 50 or 60
 local groundCost,exorcismCost,hammerCost=rank("ground").mana*conduit*cost,rank("exorcism").mana*conduit*cost,rank("hammer").mana*conduit*light
 local strikeCost,judgeCost,shockCost,favorCost=rank("strike").mana*cost,(known.judgement or huge)*cost,rank("shock").mana*cost,known.favor
 local noGround,noHammer,swift=O.noConsecration or not known.ground,O.noHammer or not known.hammer,T.swiftJudgement
 f.castingRegen=.15*(T.reverence or 0)

 ------------------------------------------------------------------------------
 -- What a fight changes
 ------------------------------------------------------------------------------
 local seal,sealUntil,debuffUntil,groundUntil=nil,0,0,0
 local commandReady,echoes,echoUntil,echoSeal,stacks,vengeanceUntil=0,0,0,nil,0,0
 local seenEchoes,seenSeal,echoAt,judgedAt=0,nil,-9,-9
 local downCommand,downRighteous=-9,-9
 local favor,favorUp,gcd,hammerReady,strikeReady,shockReady,groundReady,judgeReady,exorcismReady,swiftReady=0,nil,0,0,0,0,0,0,0,0

 -- The multiplier of Holy and physical damage; other schools take none.
 local function physicalMult(t)
  if vengeanceUntil>t then return weaponMult*(1+vengeanceMult*stacks) end
  return weaponMult
 end
 local function holyMult(t)
  local m=weaponMult
  if vengeanceUntil>t then m=m*(1+vengeanceMult*stacks) end
  if groundUntil>t then m=m*groundMult end
  return m
 end
 -- Divine Precision names its spells: Holy Strike is one of them, the seals, the judgements, Hammer of Wrath and what a piece
 -- throws are not (the class mask of spell 1310904).
 local precise=4*(T.divinePrecision or 0)
 own.sure={["Holy Strike"]=precise,Consecration=precise,["Holy Shock"]=precise,Exorcism=precise}
 -- What Conviction does not give to two of them, and the one of the ranged table that a shield can still stop (EV-0249).
 own.lost={["Judgement of Righteousness"]=-conviction,["Hammer of Wrath"]=-conviction,["Judgement of Fury"]=-conviction}
 own.blocked={["Hammer of Wrath"]=true}
 if K then own.hushed={["Seal of Fury"]=true,["Seal of Righteousness"]=true,Shieldsworn=true} end
 own.scale=function(school,mode)
  if school=="Holy" then return holyMult end
  if not school or school=="Physical" then return physicalMult end
  -- What a weapon does at every blow is a blow too: the talent of two-handed weapons raises its frost (reference logs).
  return mode=="critOnly" and weaponMult or 1
 end
 -- What a blow sets off comes 10 ms after it (aura_helpers.go, TriggerImmediately): first the buffs, then the strikes of the
 -- seal, which have them, then the stack of Vengeance, which these strikes do not have yet (EV-0224).
 local STRIKE,STACK=.010001,.010002
 local due,waiting={},0
 if T.vengeance then
  local function add(t)
   stacks=min(5,(t>=vengeanceUntil and 0 or stacks)+1)
   vengeanceUntil=t+30
   waiting=waiting-1
   for i=1,waiting do due[i]=due[i+1] end
   if waiting>0 then at(add,due[1],add) end
  end
  own.onCrit=function()
   waiting=waiting+1;due[waiting]=now()+STACK
   if waiting==1 then at(add,due[1],add) end
  end
 end
 local onCast
 if (p.sets[1673] or 0)>=4 or (p.sets[188] or 0)>=5 then
  local power={sp=65}
  local function crusader(seconds,src)
   if roll(src)<seconds/60 then aura("crusader",power,10) end
  end
  onCast=function() crusader(w.speed,"crusader swing") end
  own.onCast=function() crusader(1.5,"crusader spell") end
 end
 -- A Holy attack: Judgement of the Crusader adds its spell power after the multipliers of the Paladin. Consecrated Ground is a mark on
 -- the enemy (consecration.go): it raises that share too.
 local function holy(name,coef,mode)
  local hit=attack(name,mode or "spell","Holy")
  return function(t,base,extra,u)
   return hit(base+coef*(debuffUntil>t and crusaderTaken or 0)/physicalMult(t),extra,u)
  end
 end

 ------------------------------------------------------------------------------
 -- Swings and seals
 ------------------------------------------------------------------------------
 local mhWhite,mhSpecial,mhSeal
 local commandHit=holy("Seal of Command",.29,"special")
 local righteousHit=attack("Seal of Righteousness","critOnly","Holy")
 local handed=w.two and 1.20 or .85-.17*max(0,2-w.speed)
 local commandChance=w.speed*7/60
 local swingHoly=rank("righteous").hit -- of a landed swing, for each second of the weapon: 18.80 at level 60
 local function sealHit(t,which,echo,chain)
  if which=="command" then
   -- Swings, echoes and extra attacks each have their luck: one more of a kind never shifts the others.
   local u=roll(echo and "command echo" or chain and "command extra" or "command")
   if u>=commandChance or not echo and t<commandReady then return end
   if not echo then commandReady=t+1 end
   if commandHit(t,.70*improved*(weapon(w,"Seal of Command damage")+.29*f.sp),nil,u/commandChance)>0 then mhSpecial(t,chain==true) end
  else
   local damage=swingHoly*w.speed*handed+(w.two and .12 or .10)*(f.sp+(debuffUntil>t and crusaderPower or 0))
   righteousHit(damage*improved)
   -- The seal's hit lacks Suppress Weapon Procs: the weapon's chance-on-hit effects roll on it too.
   mhSeal(t,true)
  end
 end
 local moreSeal,moreFrom
 local function more(t) sealHit(t,moreSeal,false,moreFrom) end
 -- from: the effect of an item that grants a swing. Without one it is the strike of Windfury Totem, a special attack.
 own.extra=function(name,bonus,from)
  local hit,damageRoll=attack(name,from and "white" or "special"),name.." damage"
  return function(u)
   local dealt=hit(weapon(w,damageRoll,nil,bonus),nil,u)
   if K then K.swung(now(),from) end
   if dealt<=0 then return end
   local t=now()
   debuffUntil=t+40
   -- A Windfury Totem strike or an item's extra attack can trigger the active seal, but it neither
   -- stores nor uses an Echo (talents_retribution.go, EV-0136).
   if K then K.lands(t) elseif sealUntil>t then moreSeal,moreFrom=seal,from or true;at(more,t+STRIKE,more) end
   if from then mhWhite(t,from) else mhSpecial(t,"wind") end
  end
 end
 mhWhite,mhSpecial,mhSeal=listener("mh",true),listener("mh",false),listener("mh",false,true)
 local lands,ears=listener("judge",false)
 lands=ears>0 and lands
 local late=0 -- when Hammer of Wrath opens
 local swingHit=attack("Main Hand","white")
 local struck,echoed,saved
 local function strikes(t)
  for _=1,saved do sealHit(t,echoed,true,false) end
  sealHit(t,struck,false,false)
 end
 local swingRate=1
 -- What is left of the running swing stretches or shortens with the attack speed (core/attack.go, rescaleSwing).
 own.paced=function(t)
  local rate=p.hasteMult*f.speed
  local when=k.due("main") or huge
  if when<huge and when>t then k.move("main",t+(when-t)*swingRate/rate);k.wake() end
  swingRate=rate
 end
 local function swing(t)
  if swingHit(weapon(w,"Main Hand damage"))>0 then
   if onCast then onCast() end
   debuffUntil=t+40
   if sealUntil>t then
    if echoUntil<=t then echoes=0 end
    struck,echoed,saved=seal,echoSeal,echoSeal~=seal and echoes or 0
    if twist then
     -- The rotation reads the stacks a reaction time late: keep what it saw before this swing.
     seenSeal,seenEchoes,echoAt=echoSeal,echoes,t
     echoes=min(3,echoes-saved+1)
     echoSeal=seal;echoUntil=t+15
    end
    at(strikes,t+STRIKE,strikes)
   end
   mhWhite(t,false)
  end
  swingRate=p.hasteMult*f.speed
  at("main",t+w.speed/swingRate,swing)
  k.wake() -- the seal to keep up and the Echoes depend on the swing
 end
 -- The creature in front of him strikes back every two seconds: a blow that he parries brings his next swing sooner.
 local parries=p.target.front and p.target.strikes~=false and DeltaSimGrowth.parry(p,(p.target.level or 63)-(p.level or 60)) or 0
 local function struckBack(t)
  at("foe",t+2,struckBack)
  if roll("foe hit")>=parries then return end
  local when=k.due("main")
  if when and when<huge and when>t then k.move("main",t+DeltaSimGrowth.sooner(when-t,w.speed/swingRate));k.wake() end
 end

 ------------------------------------------------------------------------------
 -- Abilities
 ------------------------------------------------------------------------------
 -- A melee special with no active defense in the reference: it rolls to hit and to crit on the melee table and is never dodged
 -- (seal_of_command.go).
 local commandJudge=holy("Judgement of Command",.429,"undodgeable")
 -- Revelation, an enchant of the weapon: a Holy Shock or an Exorcism that hurts without a critical strike may wake it. For fifteen
 -- seconds the judgements, Hammer of Wrath and the next Holy Shock, which ends it, are critical strikes (common/forever/enchants.go).
 -- What a piece casts may wake it as well.
 local reveals,sure=p.enchants.mh==8217,0
 local function reveal(t,dealt,critical)
  if reveals and dealt>0 and not critical and roll("Revelation")<.08 then sure=t+15 end
 end
 own.reveal=reveals and function(t,dealt,spell) if not mute[spell] then reveal(t,dealt) end end
 local righteousJudge=holy("Judgement of Righteousness",.429,"undodgeable")
 local judged={command=rank("command"),righteous=rank("righteous")}
 local function judgement(t,swift)
  if sealUntil<=t or not swift and not spend(judgeCost) then return false end
  if roll("sanctified")<sanctified/3 then k.gain(sealCost[seal]*.20*sanctified) end
  if lands then lands(t) end
  local j=judged[seal]
  local base=j.low+j.width*roll("Judgement damage")+.429*f.sp
  if seal=="command" then
   if commandJudge(t,base*improved*law,sure>t and 100 or 0)>0 then mhSpecial(t,false) end
  else righteousJudge(t,base*improved*law,sure>t and 100 or conviction) end
  if wild then strikeReady=strikeReady-1 end
  if not swift then judgeReady=t+judgementCD;judgedAt=t end
  return true
 end
 local function change(t,key)
  if not key or not spend(sealCost[key]) then return false end
  -- When the seal it replaces went down, for the rotation's reaction-time read.
  if seal and seal~=key and sealUntil>t then
   if seal=="command" then downCommand=t else downRighteous=t end
  end
  seal=key;sealUntil=t+30;return true
 end
 local groundLog,groundHit=record("Consecration"),holy("Consecration",.042,"pulse")
 local groundOther=attack("Consecration","pulse","Holy")
 local groundFirst,groundRest=rank("ground").low,rank("ground").width -- the first four enemies, the others
 local function groundPulse(t)
  for i=1,targets() do
   if i==1 then groundHit(t,groundFirst+.042*f.sp)
   elseif i<=4 then groundOther(groundFirst+.042*f.sp,-f.marked,roll("Consecration adds")) -- the mark of a trinket is on the first target
   else
    local before=groundUntil;groundUntil=0
    groundOther(groundRest,-f.marked,roll("Consecration adds"))
    groundUntil=before
   end
  end
 end
 local function ground(t)
  -- A recast on cooldown comes with the last tick of the previous Consecration: that tick still lands.
  k.finish("consecration")
  groundUntil=t+8.6;groundReady=t+8
  groundLog.casts=groundLog.casts+1
  dot("consecration",8,1,groundPulse)
 end
 local strikeHit,strikeSpeed=holy("Holy Strike",.429,"special"),w.two and 3.3 or 2.4
 local strikeShare,strikeLow,strikeWidth=rank("strike").share,rank("strike").low,rank("strike").width
 local function strike(t)
  local base=strikeShare*(weapon(w,"Holy Strike damage",strikeSpeed)+strikeLow+strikeWidth*roll("Holy Strike damage")+.429*f.sp)
  if strikeHit(t,base*(T.sacredArbiter and 1.20 or 1))>0 then
   if T.sacredArbiter then debuffUntil=t+40 end
   mhSpecial(t,false)
  end
  strikeReady=t+(T.shieldsworn and 6 or 10)
 end
 -- A ranged hit: Conviction's crit misses it, as it does Judgement of Righteousness (talents_retribution.go, EV-0249).
 local hammerHit,hammerCast=holy("Hammer of Wrath",.429,"undodgeable"),max(0,1-.2*(T.championOfTheLight or 0))
 local hammerLow,hammerWidth=rank("hammer").low,rank("hammer").width
 -- Without the whole of Champion of the Light it takes time to throw. The swing waits, then starts again in full (core/cast.go, ResetsSwing):
 -- the lists only throw it in the two tenths of a second that follow a swing.
 local heavy=hammerCast>0
 if heavy then hammerCast=hammerCast/p.castHaste end
 -- It flies five yards at 35 a second: one thrown as the fight ends hurts nobody. At level 60 the fights with the whole talent stay as
 -- they were: they stand closer to the reference without that.
 local flight=(heavy or p.level<60) and 5/35 or 0
 local function hammerLands(t)
  if heavy then k.move("main",t+w.speed/swingRate) end
  if t+flight>f.duration then return end
  hammerHit(t,hammerLow+hammerWidth*roll("Hammer of Wrath damage")+.429*f.sp,sure>t and 100 or conviction)
 end
 local function hammer(t)
  hammerReady=t+hammerCast+6
  if heavy then k.move("main",t+hammerCast+w.speed/swingRate) end
  at("execute",t+hammerCast,hammerLands)
 end
 -- holy_shock.apl: Divine Favor goes out as soon as Holy Shock is off cooldown, paid for or not,
 -- and waits for the next Holy Shock.
 local shockHit=holy("Holy Shock",.429,"spell")
 local shockLow,shockWidth=rank("shock").low,rank("shock").width
 local function shock(t)
  if T.divineFavor and t>=favor and spend(favorCost) then favor=t+120;favorUp=true end
  if not spend(shockCost) then return false end
  local certain=favorUp or sure>t
  favorUp=nil
  if sure>t then sure=0 end
  local dealt,critical=shockHit(t,shockLow+shockWidth*roll("Holy Shock damage")+.429*f.sp,certain and 100 or libram=="shock" and 6 or 0)
  reveal(t,dealt,critical)
  shockReady=t+shockCD
  return true,dealt>0
 end
 local exorcismHit=holy("Exorcism",.429)
 local exorcismLow,exorcismWidth=rank("exorcism").low,rank("exorcism").width
 -- A tank has his own list, and more to do with the same blows. What a fight changes here is his too: he starts it with open().
 if K then
  return D.stand(c,f,own,k,K,{w=w,holy=holy,improved=improved,law=law,wild=wild,refund=.20*sanctified,often=sanctified/3,noGround=noGround,useShock=useShock,swift=swift,swiftCD=swiftCD,exorcismCD=exorcismCD,
   judgementCD=judgementCD,conviction=conviction,precise=precise,cost=cost,thrift=thrift,costs={judge=judgeCost,ground=groundCost,shock=shockCost,strike=strikeCost,exorcism=exorcismCost},
   crusader=crusader,mhWhite=mhWhite,mhSpecial=mhSpecial,mhSeal=mhSeal,onCast=onCast,shock=shock,ground=ground,sealHit=sealHit,
   sure=function(t) return sure>t end,
   exorcise=function(t)
    local dealt,critical=exorcismHit(t,exorcismLow+exorcismWidth*roll("Exorcism damage")+.429*f.sp)
    reveal(t,dealt,critical)
    return dealt>0
   end,
   strike=function(t) return strikeHit(t,strikeShare*(weapon(w,"Holy Strike damage",strikeSpeed)+strikeLow+strikeWidth*roll("Holy Strike damage")+.429*f.sp)*(T.sacredArbiter and 1.20 or 1)) end,
   lands=lands,
   judged=function(t) return righteousJudge(t,(judged.righteous.low+judged.righteous.width*roll("Judgement damage")+.429*f.sp)*improved*law,sure>t and 100 or conviction) end,
   bless=function(t) if favor<=t and spend(favorCost) then favor=t+120;favorUp=true end return favor end,
   struck=function(t) debuffUntil=t+40 end,marked=function(t) return groundUntil>t end,
   ready=function() return groundReady,shockReady end,
   open=function()
    f.sp=f.sp+p.holy
    sealUntil,debuffUntil,groundUntil,stacks,vengeanceUntil,waiting,favor,favorUp,shockReady,groundReady,sure=0,crusader and 40 or 0,0,0,0,0,0,nil,0,0,0
   end})
 end

 ------------------------------------------------------------------------------
 -- The rotation
 ------------------------------------------------------------------------------
 -- After a look that found nothing: when the next one can find something, with how much mana. Reactions are drawn
 -- for every look and matter for 350 ms after a Judgement, a swing or a seal that went down: no rest until then.
 local mana,cut -- the least mana that pays for something ready, the first cooldown to end
 -- Haste shortens the global cooldown of a spell. Holy Strike is physical: always a second and a half (core/cast.go, IgnoreHaste).
 local quick=max(1,1.5/p.castHaste)
 -- What a look queued: it goes as its cooldown ends, without another look at the list (core/spell_queueing.go).
 local queued,queuedAt=nil,0
 local struckAt,thrown=-9,huge -- for a hammer that takes time to throw: the last swing, and when the one that waits goes
 local function option(t,ready,price)
  if ready>t then
   if ready<cut then cut=ready end
  elseif price<mana then mana=price end
 end
 local function restFrom(t,swap)
  if swift and swiftReady<=t then return end
  mana,cut=huge,huge
  option(t,judgeReady,judgeCost)
  option(t,strikeReady,strikeCost)
  option(t,groundReady,noGround and huge or groundCost)
  option(t,exorcismReady,exorcismCost)
  if useShock then option(t,shockReady,T.divineFavor and favor<=t and favorCost or shockCost) end
  local till=cut
  if strikeReady>t then till=min(till,strikeReady-.4) end -- a look can queue it from then on
  if useShock then
   if T.divineFavor and favor>t and favor<till then till=favor end
   if sealUntil-10>t then till=min(till,sealUntil-10-1e-9) else mana=min(mana,primaryCost) end
  else
   if t-judgedAt<.36 or t-echoAt<.36 then return end
   if twist then
    if t-(seal=="command" and sealUntil<=t and sealUntil or downCommand)<.36 or t-(seal=="righteous" and sealUntil<=t and sealUntil or downRighteous)<.36 then return end
    local swingDue=k.due("main")
    if echoUntil>t then till=min(till,echoUntil) end
    if abs(judgeReady-swingDue-quick)<1e-6 then return end
    if swap then mana=min(mana,sealCost.righteous) end
   else mana=min(mana,primaryCost) end
  end
  if sealUntil>t then till=min(till,sealUntil) end
  if swift then till=min(till,swiftReady) end
  if not noHammer then
   local ready=max(late,hammerReady)
   if ready>t then till=min(till,ready) else mana=min(mana,hammerCost) end
  end
  k.rest(mana,till,cut,"look")
 end
 -- Judgement goes first, but not before a queued spell that leaves by itself at this instant: the mana may only have come since.
 local function sentence(t) if t>=judgeReady and not (queued and t>=queuedAt and t>=gcd) then judgement(t) end end
 local function act(t)
  sentence(t)
  if swift and swiftReady<=t and judgement(t,true) then swiftReady=t+swiftCD end
  local swingDue=k.due("main")
  local need=sealUntil<=swingDue
  if useShock then
   -- holy_shock.apl: recast a missing seal, or from 10 s left while Consecration, Holy Shock,
   -- Holy Strike and Exorcism are all on cooldown. Cooldowns only: an unaffordable spell still counts as ready.
   local busy=groundReady-t>=quick and shockReady-t>=quick and strikeReady-t>=quick and (exorcismReady==huge or exorcismReady-t>=quick)
   need=sealUntil<=t or sealUntil-t<=10 and busy
  end
  local idle,swap
  -- default.apl presses Holy Strike and the seals no sooner than a reaction after Judgement (judge realism
  -- protection). holy_shock.apl has no such rule.
  local react=useShock and 0 or .15+.2*roll("look")
  local realism=t-judgedAt>=react
  if twist then
   -- default.apl, Unsealed Wrath without a weapon swap. Seal of Command returns once a swing under
   -- Righteousness has stored its Echo, or when neither seal nor a full Echo is left. Seal of
   -- Righteousness follows three stored Echoes of Command, and while Command is still up only if
   -- Judgement stays on cooldown past the next swing and a global cooldown. Holy Strike comes first.
   -- The rotation reads auras and stacks a reaction time late (include_reaction_time): a seal counts as
   -- down once it has been down that long, the Echoes as they stood before a swing younger than that.
   if realism then
    local up=sealUntil>t
    local command,righteous=up and seal=="command",up and seal=="righteous"
    local seen=t-echoAt>=react
    local which,stored=seenSeal,seenEchoes
    if seen then which,stored=echoSeal,echoes end
    if echoUntil<=t then stored=0 end
    local echoC=which=="command" and stored or 0
    local echoR=which=="righteous" and stored or 0
    local commandDown=not command and t-(seal=="command" and sealUntil or downCommand)>=react
    local righteousDown=not righteous and t-(seal=="righteous" and sealUntil or downRighteous)>=react
    if commandDown and (echoR>=1 or righteousDown and echoC<3) then swap="command"
    elseif righteousDown and echoC>=3 and (not command or judgeReady-t>=swingDue-t+quick) then swap="righteous" end
   end -- otherwise wait out the reaction
   need=false
  end
  local mana=f.mana
  local finish=t>=late and t>=hammerReady and not noHammer and (not heavy or struckAt>t-.2)
  local wait=quick
  -- The spell queue of the reference: a spell that comes off cooldown within 400 ms and can be paid for is
  -- queued, and nothing below it in the priority list is cast in its place (core/spell_queueing.go).
  local window=t+.4
  local fires=queued and t>=queuedAt and queued
  queued=nil
  if t<gcd then
   wait=gcd-t
  elseif fires=="ground" and spend(groundCost) then ground(t)
  elseif fires=="strike" and spend(strikeCost) then
   strike(t);wait=1.5
   if t>=judgeReady then judgement(t) end -- the list is read again at once
  elseif judgeReady>t and judgeReady<=window and sealUntil>judgeReady and mana>=judgeCost then idle=true
  elseif useShock and not noGround and groundReady<=window and mana>=groundCost then
   if t>=groundReady then spend(groundCost);ground(t) else idle=true end
  -- Hammer of Wrath starts a global cooldown of 1 s (spell 24239).
  elseif finish and not useShock and spend(hammerCost) then hammer(t);wait=1
  elseif need and realism and change(t,swap or primary) then
   -- Refresh before the next swing.
  elseif realism and strikeReady<=window and mana>=strikeCost then
   if t>=strikeReady then spend(strikeCost);strike(t);wait=1.5 else idle=true;queued,queuedAt="strike",strikeReady end
  elseif swap and change(t,swap) then
   -- Echoes fire on the next landed swing, not on changing seals.
  elseif useShock and t>=shockReady and shock(t) then
   -- Cast.
  elseif useShock and shockReady<=window and shockReady>t and f.mana>=shockCost then idle=true
  elseif finish and spend(hammerCost) then hammer(t);wait=1
  elseif not useShock and not noGround and groundReady<=window and mana>=.10*f.full and mana>=groundCost then
   if t>=groundReady then spend(groundCost);ground(t) else idle=true;queued,queuedAt="ground",groundReady end
  elseif exorcismReady<=t and (useShock or f.mana>=.10*f.full) and spend(exorcismCost) then -- only default.apl keeps a tenth of the mana
   reveal(t,exorcismHit(t,exorcismLow+exorcismWidth*roll("Exorcism damage")+.429*f.sp))
   exorcismReady=t+exorcismCD
  -- Nothing affordable or ready: look again after a reaction time, as the reference rotation does.
  -- At low mana the cheaper spell is then cast as soon as it can be paid for.
  else idle=true end
  local nextAction
  if idle then
   -- Waiting is not a global cooldown: wake exactly when a cooldown ends, and after a reaction
   -- time when the spell that is ready cannot be paid for. The reaction is drawn at each look, 150 to
   -- 350 ms (core/gcd.go): a fixed 250 ms would put every out-of-mana cast on one grid, where a seal's
   -- 30 s end at the very instant a Judgement of 7.5 s comes up.
   nextAction=t+(useShock and .15+.2*roll("look") or react)
   if judgeReady>t and judgeReady<nextAction then nextAction=judgeReady end
   if strikeReady>t and strikeReady<nextAction then nextAction=strikeReady end
   if shockReady>t and shockReady<nextAction then nextAction=shockReady end
   if groundReady>t and groundReady<nextAction then nextAction=groundReady end
   if exorcismReady>t and exorcismReady<nextAction then nextAction=exorcismReady end
  else
   gcd=t+wait
   nextAction=gcd
   if judgeReady>t and judgeReady<nextAction then nextAction=judgeReady end
  end
  -- Queued spells go off the instant the global cooldown or their own cooldown ends.
  k.look(max(t+.000001,nextAction))
  if idle then restFrom(t,swap) end
 end

 ------------------------------------------------------------------------------
 -- The pull
 ------------------------------------------------------------------------------
 local speed=7*(1+({[0]=0,.08,.15})[T.pursuitOfJustice or 0])
 own.look=act
 if heavy and not noHammer then
  -- The list passes over such a hammer but in the two tenths of a second that follow a swing (default.apl, holy_shock.apl).
  -- A look picks what a cooldown still holds for four tenths of a second at most: it goes off as that cooldown ends, unless a later
  -- look finds something else (core/spell_queueing.go). alone: its own cooldown held it, not the global one.
  local hit,alone=swing,false
  local function judged(t) return judgeReady>t and judgeReady-t<=.4 and sealUntil>judgeReady and f.mana>=judgeCost end
  local function pick(t)
   local when=max(gcd,hammerReady)
   if t<late or struckAt<=t-.2 or when<=t or when-t>.4 or f.mana<hammerCost or judged(t) then return end
   -- Holy Shock's list has more above it.
   if useShock and (not noGround and groundReady-t<=.4 or strikeReady-t<=.4 or shockReady-t<=.4 or sealUntil-t<=10) then return end
   thrown,alone=when,hammerReady>gcd
   return true
  end
  -- He goes on looking through a global cooldown, every 150 to 350 ms (core/apl.go), and a swing brings a look a reaction later when
  -- none comes before (core/gcd.go, ReactToEvent). It falls anywhere between two looks, more often in a long wait than in a short one.
  swing=function(t)
   hit(t);struckAt=t
   if t+.2<late or max(gcd,hammerReady)>t+.6 then return end
   local seen=t+.15+.2*roll("weave")
   if gcd>t then seen=min(seen,t+sqrt(.0225+.1*roll("weave"))*roll("weave")) end
   if seen<k.nextLook() then k.look(seen) end
  end
  own.look=function(t)
   sentence(t)
   if t>=thrown and t>=gcd then
    -- The end of a global cooldown brings one more look, just before the hammer: a judgement about to come takes its place, and with a
    -- swing older than two tenths what the list finds, now or in four tenths, goes instead.
    local goes=alone or not judged(t)
    local again=goes and not alone and t>=struckAt+.2
    thrown=huge
    if again then
     act(t)
     goes=gcd<=t and not queued and not (useShock and shockReady>t and shockReady-t<=.4)
    end
    if goes and spend(hammerCost) then
     hammer(t);gcd=t+1;k.wake()
     k.look(judgeReady>t and judgeReady<gcd and judgeReady or gcd)
    elseif not again then act(t) end
   elseif pick(t) then
    k.wake() -- and nothing else goes in this look
    local after=gcd>t and gcd or min(thrown,t+.15+.2*roll("look"))
    k.look(judgeReady>t and judgeReady<after and judgeReady or after)
   else
    local held=gcd
    act(t)
    if gcd>held+1e-6 or queued or judged(t) then thrown=huge
    elseif thrown<k.nextLook() then k.wake();k.look(thrown) end
   end
  end
 end
 local arrival,reach=20/speed,15/speed
 own.restart=function(t)
  swingRate=p.hasteMult*f.speed
  k.move("main",max(arrival,t+w.speed/swingRate));k.wake()
 end
 -- A piece that he casts: may it go now, and when, or until when it holds his list. His swings go on (core/cast.go, EV-0334).
 -- Divine Favor asks for no global cooldown: at the end of the cast it goes before the spell that waits (core/spell_queueing.go).
 local function bless(t) if favor<=t and shockReady<=t and spend(favorCost) then favor=t+120;favorUp=true end end
 own.casts=function(t,seconds)
  if gcd>t+1e-8 then return false,gcd-1e-9 end
  gcd=t+seconds/p.castHaste
  if judgeReady>t then judgeReady=max(judgeReady,gcd) end
  if useShock and T.divineFavor then at("favor",gcd-1e-9,bless) end
  return true,gcd
 end
 local spirit=min(p.spirit,50)/4+max(0,p.spirit-50)/8
 -- Without the Judgement of the Crusader he judges the seal that he fights with on his way in, and looks at his list again as he arrives
 -- (default.apl, move3). With Holy Shock the ground comes first, from its eight yards, and the list after it (holy_shock.apl, move to melee 2).
 local plain,distant=not crusader,useShock and not noGround
 local function opening(t)
  if not useShock then judgement(t) elseif spend(groundCost) then ground(t) end
 end
 local function begin()
  f.sp=f.sp+p.holy
  late=f.duration*.80
  seal,sealUntil,debuffUntil,groundUntil=nil,0,40,0
  commandReady,echoes,echoUntil,echoSeal,stacks,vengeanceUntil,waiting=0,0,0,nil,0,0,0
  seenEchoes,seenSeal,echoAt,judgedAt,downCommand,downRighteous,struckAt,thrown=0,nil,-9,-9,-9,-9,-9,huge
  favor,favorUp,gcd,hammerReady,strikeReady,shockReady,groundReady,swiftReady,sure=0,nil,0,0,known.strike and 0 or huge,0,noGround and huge or 0,0,0
  exorcismReady,queued=(p.target.mob==8 or p.target.mob==2) and known.exorcism and 0 or huge,nil
  -- On his way in he looks at his list every 150 to 350 ms: the first look within reach casts the Judgement, and the seal
  -- follows a reaction later, at once with Holy Shock (default.apl and holy_shock.apl, Move to melee).
  local start=0
  repeat start=start+.15+.2*roll("start") until start>=reach
  local sealed=useShock and start or start+.15+.2*roll("start")
  judgeReady=known.judgement and 0 or huge
  if crusader then
   -- Seal before the pull, judge at range and refresh the offensive seal on approach.
   spend((crusader.mana+known.judgement)*cost)
   -- Seal of the Crusader goes out 1.5 s before the pull; mana regenerates until the fight starts.
   k.gain(1.5*(p.mp5/5+min(1,f.castingRegen)*spirit))
   if sanctified>0 and roll("sanctified")<sanctified/3 then k.gain(crusader.mana*cost*.20*sanctified) end
   judgeReady=start+judgementCD
  end
  change(0,primary)
  -- That seal lasts from the moment he casts it: on his way in, right after the judgement, or before the pull without one, and mana
  -- regenerates until the fight starts.
  local early=not useShock and seal=="command" and 3 or 1.5
  sealUntil=seal and (crusader and sealed or -early)+30 or 0
  if plain and seal then k.gain(early*(p.mp5/5+min(1,f.castingRegen)*spirit)) end
  swingRate=p.hasteMult*f.speed
  local look=crusader and sealed+quick or arrival
  if plain then
   local there=distant and 17/speed or arrival
   look=start
   while look<there do look=look+.15+.2*roll("start") end
   if distant then at("opening",look,opening);look=look+quick;gcd=look elseif not useShock then at("opening",start,opening) end
  end
  at("main",arrival,swing);k.look(look)
 end
 if parries==0 then return begin end
 return function() begin();at("foe",roll("foe start")*2,struckBack) end
end
