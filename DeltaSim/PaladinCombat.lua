-- Paladin DPS. Judgement is off the global cooldown and leaves the current seal up.
-- D.fight prepares a profile for the engine (ManaEngine.lua, E.NewFight) and returns the function that starts a
-- fight. What a fight changes often is a local of D.fight. Appointments and attacks receive the time as `t`.
local class=DeltaSimClasses.active
if not class or class.key~="PALADIN" then return end
local D=class.combat
local min,max,huge,abs=math.min,math.max,math.huge,math.abs
-- Gloves and librams that change his spells (sim/paladin/item_armor.go, item_librams.go).
D.read={[16410]="crusader",[16471]="crusader",[23274]="crusader",[23203]="fervor",[249397]="undead",[249442]="seals",[272434]="swift",[272435]="law",[278278]="beasts",[279248]="shock",[278238]="effect.cheapSpells"}
DeltaSim.language.follow(function() for id,word in pairs(D.read) do DeltaSimEffectInfo.tips[id]=DeltaSim.texts["relic."..id] or DeltaSim.texts[word] or DeltaSim.text("relic."..word) end end)
-- What a piece casts without a level of its own: Revelation never rolls on it (common/forever/enchants.go, its level share).
local mute={}
for id in ("7712 7714 9057 9796 13519 13527 13897 13907 16400 16614 16898 18077 18081 20004 1265634 1291570 1292152 1292675 1292679 1293333 1293429 1293782 1294940 1302247 1306765 1306933 1312176 1312330 1315996 1316039 1317583 1318068 1318121 1318324 1319378 1320925 1322295"):gmatch("%d+") do mute[tonumber(id)]=true end
function D.fight(c,f,own,k)
 local p=c.profile
 local T,O=p.talents,p.options
 local roll,record,attack,weapon,listener=k.roll,k.record,k.attack,k.weapon,k.listener
 local at,dot,targets,spend,aura,now=k.at,k.dot,k.targets,k.spend,k.aura,k.now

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
 local crusaderPower=O.noCrusader and 0 or 161+(libram=="fervor" and 33 or 0)+(D.read[p.equipment[10] or 0]=="crusader" and 20 or 0)
 local primary=T.sealOfCommand and O.seal~="righteous" and "command" or "righteous"
 local twist=T.unsealedWrath and primary=="command" and not O.seal
 local useShock=T.holyShock and not O.noShock
 local judgementCD=10-(T.improvedJudgement or 0)-((p.sets[2106] or 0)>=5 and .5 or 0)
 local sanctified=T.sanctifiedJudgement or 0
 local conviction=-2*(T.conviction or 0)
 local exorcismCD=15*(1-({[0]=0,.17,.33})[T.purifyingPower or 0])
 local thrift=libram=="seals" and .95*cost or cost
 local sealCost={command=210*thrift,righteous=200*thrift}
 local law,wild,swiftCD=libram=="law" and 1.04 or 1,libram=="beasts" and mob==1,libram=="swift" and 50 or 60
 local groundCost,exorcismCost,hammerCost=565*conduit*cost,345*conduit*cost,425*conduit*light
 local strikeCost,judgeCost,shockCost=20*cost,91*cost,325*cost
 local noGround,noHammer,swift=O.noConsecration,O.noHammer,T.swiftJudgement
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
 -- A Holy attack: Judgement of the Crusader adds its spell power after the attacker's multipliers.
 local function holy(name,coef,mode)
  local hit=attack(name,mode or "spell","Holy")
  return function(t,base,extra,u)
   return hit(base+coef*(debuffUntil>t and crusaderPower or 0)/holyMult(t),extra,u)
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
 local function sealHit(t,which,echo,chain)
  if which=="command" then
   -- Swings, echoes and extra attacks each have their luck: one more of a kind never shifts the others.
   local u=roll(echo and "command echo" or chain and "command extra" or "command")
   if u>=commandChance or not echo and t<commandReady then return end
   if not echo then commandReady=t+1 end
   if commandHit(t,.70*improved*(weapon(w,"Seal of Command damage")+.29*f.sp),nil,u/commandChance)>0 then mhSpecial(t,chain==true) end
  else
   -- Per-hit value of the top rank at level 60: 1786 base points plus the level gain (1880 in the reference).
   local damage=18.80*w.speed*handed+(w.two and .12 or .10)*(f.sp+(debuffUntil>t and crusaderPower or 0))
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
   if hit(weapon(w,damageRoll,nil,bonus),nil,u)<=0 then return end
   local t=now()
   debuffUntil=t+40
   -- A Windfury Totem strike or an item's extra attack can trigger the active seal, but it neither
   -- stores nor uses an Echo (talents_retribution.go, EV-0136).
   if sealUntil>t then moreSeal,moreFrom=seal,from or true;at(more,t+STRIKE,more) end
   if from then mhWhite(t,from) else mhSpecial(t,"wind") end
  end
 end
 mhWhite,mhSpecial,mhSeal=listener("mh",true),listener("mh",false),listener("mh",false,true)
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

 ------------------------------------------------------------------------------
 -- Abilities
 ------------------------------------------------------------------------------
 -- Half of the stunned amount, 339 to 373 at level 60. A melee special with no active defense in the
 -- reference: it rolls to hit and to crit on the melee table and is never dodged (seal_of_command.go).
 local commandJudge=holy("Judgement of Command",.429,"undodgeable")
 -- Revelation, an enchant of the weapon: a Holy Shock or an Exorcism that hurts without a critical strike may wake it. For fifteen
 -- seconds the judgements, Hammer of Wrath and the next Holy Shock, which ends it, are critical strikes (common/forever/enchants.go).
 -- What a piece casts may wake it as well.
 local reveals,sure=p.enchants.mh==8217,0
 local function reveal(t,dealt,critical)
  if reveals and dealt>0 and not critical and roll("Revelation")<.08 then sure=t+15 end
 end
 own.reveal=reveals and function(t,dealt,spell) if not mute[spell] then reveal(t,dealt) end end
 -- 170 to 187 at level 60. The tooltip's 186 to 203 are the points of level 65, the rank's last level.
 local righteousJudge=holy("Judgement of Righteousness",.429,"undodgeable")
 local function judgement(t,swift)
  if sealUntil<=t or not swift and not spend(judgeCost) then return false end
  if roll("sanctified")<sanctified/3 then k.gain(sealCost[seal]*.20*sanctified) end
  local base=(seal=="command" and 169.5 or 170)+17*roll("Judgement damage")+.429*f.sp
  if seal=="command" then
   if commandJudge(t,base*improved*law,sure>t and 100 or 0)>0 then mhSpecial(t,false) end
  else righteousJudge(t,base*improved*law,sure>t and 100 or conviction) end
  if wild then strikeReady=strikeReady-1 end
  if not swift then judgeReady=t+judgementCD;judgedAt=t end
  return true
 end
 local function change(t,key)
  if not spend(sealCost[key]) then return false end
  -- When the seal it replaces went down, for the rotation's reaction-time read.
  if seal and seal~=key and sealUntil>t then
   if seal=="command" then downCommand=t else downRighteous=t end
  end
  seal=key;sealUntil=t+30;return true
 end
 local groundLog,groundHit=record("Consecration"),holy("Consecration",.042,"pulse")
 local groundOther=attack("Consecration","pulse","Holy")
 local function groundPulse(t)
  for i=1,targets() do
   if i==1 then groundHit(t,39+.042*f.sp)
   elseif i<=4 then groundOther(39+.042*f.sp,-f.marked,roll("Consecration adds")) -- the mark of a trinket is on the first target
   else
    local before=groundUntil;groundUntil=0
    groundOther(12,-f.marked,roll("Consecration adds"))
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
 local function strike(t)
  -- 81 to 105 at level 60 (97 to 121 at level 65).
  local base=.50*(weapon(w,"Holy Strike damage",strikeSpeed)+81+24*roll("Holy Strike damage")+.429*f.sp)
  if strikeHit(t,base*(T.sacredArbiter and 1.20 or 1))>0 then
   if T.sacredArbiter then debuffUntil=t+40 end
   mhSpecial(t,false)
  end
  strikeReady=t+(T.shieldsworn and 6 or 10)
 end
 -- 474 to 522 at level 60. A ranged hit: Conviction's crit misses it, as it does Judgement of
 -- Righteousness (talents_retribution.go, EV-0249).
 local hammerHit,hammerCast=holy("Hammer of Wrath",.429,"undodgeable"),max(0,1-.2*(T.championOfTheLight or 0))
 local function hammerLands(t) hammerHit(t,474+48*roll("Hammer of Wrath damage")+.429*f.sp,sure>t and 100 or conviction) end
 local function hammer(t)
  hammerReady=t+hammerCast+6
  at("execute",t+hammerCast,hammerLands)
 end
 -- holy_shock.apl: Divine Favor goes out as soon as Holy Shock is off cooldown, paid for or not,
 -- and waits for the next Holy Shock.
 local shockHit=holy("Holy Shock",.429,"spell")
 local function shock(t)
  if T.divineFavor and t>=favor and spend(60) then favor=t+120;favorUp=true end
  if not spend(shockCost) then return false end
  local certain=favorUp or sure>t
  favorUp=nil
  if sure>t then sure=0 end
  reveal(t,shockHit(t,334+28*roll("Holy Shock damage")+.429*f.sp,certain and 100 or libram=="shock" and 6 or 0))
  shockReady=t+10
  return true
 end
 local exorcismHit=holy("Exorcism",.429)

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
  if useShock then option(t,shockReady,T.divineFavor and favor<=t and 60 or shockCost) end
  local till=cut
  if useShock then
   if T.divineFavor and favor>t and favor<till then till=favor end
   if sealUntil-10>t then till=min(till,sealUntil-10-1e-9) else mana=min(mana,sealCost[primary]) end
  else
   if t-judgedAt<.36 or t-echoAt<.36 then return end
   if twist then
    if t-(seal=="command" and sealUntil<=t and sealUntil or downCommand)<.36 or t-(seal=="righteous" and sealUntil<=t and sealUntil or downRighteous)<.36 then return end
    local swingDue=k.due("main")
    if echoUntil>t then till=min(till,echoUntil) end
    if abs(judgeReady-swingDue-quick)<1e-6 then return end
    if swap then mana=min(mana,sealCost.righteous) end
   else mana=min(mana,sealCost[primary]) end
  end
  if sealUntil>t then till=min(till,sealUntil) end
  if swift then till=min(till,swiftReady) end
  if not noHammer then
   local ready=max(late,hammerReady)
   if ready>t then till=min(till,ready) else mana=min(mana,hammerCost) end
  end
  k.rest(mana,till,cut,"look")
 end
 local function act(t)
  if t>=judgeReady then judgement(t) end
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
  local finish=t>=late and t>=hammerReady and not noHammer
  local wait=quick
  -- The spell queue of the reference: a spell that comes off cooldown within 400 ms and can be paid for is
  -- queued, and nothing below it in the priority list is cast in its place (core/spell_queueing.go).
  local window=t+.4
  local fires=queued and t>=queuedAt and queued
  queued=nil
  if t<gcd then
   wait=gcd-t
  elseif fires=="ground" and spend(groundCost) then ground(t)
  elseif fires=="strike" and spend(strikeCost) then strike(t);wait=1.5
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
   reveal(t,exorcismHit(t,475+54*roll("Exorcism damage")+.429*f.sp)) -- 475 to 529 at level 60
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
 local arrival,reach=20/speed,15/speed
 local spirit=min(p.spirit,50)/4+max(0,p.spirit-50)/8
 return function()
  f.sp=f.sp+p.holy
  late=f.duration*.80
  seal,sealUntil,debuffUntil,groundUntil=nil,0,40,0
  commandReady,echoes,echoUntil,echoSeal,stacks,vengeanceUntil,waiting=0,0,0,nil,0,0,0
  seenEchoes,seenSeal,echoAt,judgedAt,downCommand,downRighteous=0,nil,-9,-9,-9,-9
  favor,favorUp,gcd,hammerReady,strikeReady,shockReady,groundReady,swiftReady,sure=0,nil,0,0,0,0,0,0,0
  exorcismReady,queued=(p.target.mob==8 or p.target.mob==2) and 0 or huge,nil
  -- On his way in he looks at his list every 150 to 350 ms: the first look within reach casts the Judgement, and the seal
  -- follows a reaction later, at once with Holy Shock (default.apl and holy_shock.apl, Move to melee).
  local start=0
  repeat start=start+.15+.2*roll("start") until start>=reach
  local sealed=useShock and start or start+.15+.2*roll("start")
  judgeReady=0
  if not O.noCrusader then
   -- Seal before the pull, judge at range and refresh the offensive seal on approach.
   spend((160+91)*cost)
   -- Seal of the Crusader goes out 1.5 s before the pull; mana regenerates until the fight starts.
   k.gain(1.5*(p.mp5/5+min(1,f.castingRegen)*spirit))
   if sanctified>0 and roll("sanctified")<sanctified/3 then k.gain(160*cost*.20*sanctified) end
   judgeReady=start+judgementCD
  end
  change(0,primary)
  -- That seal lasts from the moment he casts it: on his way in, right after the judgement, or before the pull without one.
  sealUntil=(O.noCrusader and -1.5 or sealed)+30
  swingRate=p.hasteMult*f.speed
  at("main",arrival,swing);k.look(O.noCrusader and arrival or sealed+quick)
 end
end
