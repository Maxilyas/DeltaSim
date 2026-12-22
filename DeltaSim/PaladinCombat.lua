-- Paladin DPS. Judgement is off the global cooldown and leaves the current seal up.
local class=DeltaSimClasses.active
if not class or class.key~="PALADIN" then return end
local D=class.combat
local min,max=math.min,math.max
-- A uniform draw of the stream that decides one kind of thing (Engine.lua).
local function rnd(f,src) return DeltaSimEngine.roll(f.rng,src) end
local function multiplier(f,school,mode)
 if school and school~="Holy" and school~="Physical" then return 1 end
 local m=f.weaponMult
 if f.vengeanceUntil>f.t then m=m*(1+.01*(f.T.vengeance or 0)*f.stacks) end
 if school=="Holy" and f.ground>f.t then m=m*(1+.05*(f.T.consecratedGround or 0)) end
 return m
end
local function critical(f,school)
 if not f.T.vengeance then return end
 -- EV-0224: all child hits resolve against the prior Vengeance stacks.
 f.pendingCrit=(f.pendingCrit or 0)+1
end
local function holy(f,name,base,coef,mode,extra,u)
 local jotc=f.debuff>f.t and f.jotc or 0
 return f:hit(name,base+coef*jotc/multiplier(f,"Holy"),mode or "spell","Holy",extra,nil,nil,u)
end
local function sealHit(f,seal,echo,chain)
 local w=f.p.mh
 if seal=="command" then
  -- Swings, echoes and extra attacks each have their luck: one more of a kind never shifts the others.
  local kind=echo and "command echo" or chain and "command extra" or "command"
  local u,chance=rnd(f,kind),w.speed*7/60
  if u>=chance or not echo and f.t<f.commandCD then return end
  if not echo then f.commandCD=f.t+1 end
  local dmg=holy(f,"Seal of Command",.70*f.improved*(f:weapon(w,"Seal of Command")+.29*f.sp),.29,"special",nil,u/chance)
  if dmg>0 then f:proc("mh",false,chain) end
 else
  local hand=w.two and 1.20 or .85-.17*max(0,2-w.speed)
  -- Per-hit value of the top rank at level 60: 1786 base points plus the level gain (1880 in the reference).
  local damage=18.80*w.speed*hand+(w.two and .12 or .10)*(f.sp+(f.debuff>f.t and f.jotc or 0))
  f:hit("Seal of Righteousness",damage*f.improved,"critOnly","Holy")
  -- The seal's hit lacks Suppress Weapon Procs: the weapon's chance-on-hit effects roll on it too.
  f:proc("mh",false,true,true)
 end
end
local function crusader(f,seconds,src)
 if rnd(f,src)<seconds/60 then f:aura("crusader",{sp=65},10) end
end
local function spellcast(f,cost)
 if cost>0 then crusader(f,1.5,"crusader spell") end
end
local function swing(f,name,bonus,u)
 local extra=name~=nil
 local w=f.p.mh
 local dealt=f:hit(name or "Main Hand",f:weapon(w,name or "Main Hand",nil,bonus),extra and "special" or "white",nil,nil,nil,nil,u)
 if dealt>0 then
  if not extra and f.onCast then crusader(f,w.speed,"crusader swing") end
  f.debuff=f.t+40
  if f.sealUntil>f.t and extra then
   -- A Windfury Totem strike or an item's extra attack can trigger the active seal, but it neither
   -- stores nor uses an Echo (talents_retribution.go, EV-0136).
   sealHit(f,f.seal,false,extra)
  elseif f.sealUntil>f.t then
   if f.echoUntil<=f.t then f.echoes=0 end
   local saved=f.echoSeal~=f.seal and f.echoes or 0
   local old=f.echoSeal
   if f.twist then
    -- The rotation reads the stacks a reaction time late: keep what it saw before this swing.
    f.seenSeal,f.seenEchoes,f.echoAt=f.echoSeal,f.echoes,f.t
    f.echoes=min(3,f.echoes-saved+1)
    f.echoSeal=f.seal;f.echoUntil=f.t+15
   end
   sealHit(f,f.seal,false,extra)
   for i=1,saved do sealHit(f,old,true,extra) end
  end
  f:proc("mh",not extra,extra)
 end
 if not extra then f:at("main",f.t+w.speed/(f.p.hasteMult*f.speed),swing) end
end
local function sealCost(f,key)
 return (key=="command" and 210 or 200)*f.cost
end
local function judgement(f,swift)
 if f.sealUntil<=f.t or not swift and not f:spend(91*f.cost) then return false end
 local cost=sealCost(f,f.seal)
 local rank=f.T.sanctifiedJudgement or 0
 if rnd(f,"sanctified")<rank/3 then f:manaGain(cost*.20*rank) end
 if f.seal=="command" then
  -- Half of the stunned amount, 339 to 373 at level 60. A melee special with no active defense in the
  -- reference: it rolls to hit and to crit on the melee table and is never dodged (seal_of_command.go).
  local hit=holy(f,"Judgement of Command",(169.5+17*rnd(f,"Judgement damage")+.429*f.sp)*f.improved,.429,"undodgeable")
  if hit>0 then f:proc("mh",false,false) end
 else
  -- 170 to 187 at level 60. The tooltip's 186 to 203 are the points of level 65, the rank's last level.
  holy(f,"Judgement of Righteousness",(170+17*rnd(f,"Judgement damage")+.429*f.sp)*f.improved,.429,"undodgeable",-2*(f.T.conviction or 0))
 end
 if not swift then f.judge=f.t+f.judgementCD;f.judgedAt=f.t end
 return true
end
local function change(f,key)
 if not f:spend(sealCost(f,key)) then return false end
 -- When the seal it replaces went down, for the rotation's reaction-time read.
 if f.seal and f.seal~=key and f.sealUntil>f.t then f.wentDown[f.seal]=f.t end
 f.seal=key;f.sealUntil=f.t+30;return true
end
local function ground(f)
 -- A recast on cooldown comes with the last tick of the previous Consecration: that tick still lands.
 local last=f.events.consecration
 if last and last.time-f.t<.000001 then
  local tick=last.fn
  last.time=math.huge;tick(f)
 end
 f.ground=f.t+8.6;f.consecrate=f.t+8
 local r=f:record("Consecration");r.casts=r.casts+1
 f:dot("consecration",8,1,function(s)
  for i=1,s:targets() do
   if i==1 then holy(s,"Consecration",39+.042*s.sp,.042,"pulse")
   elseif i<=4 then s:hit("Consecration",39+.042*s.sp,"pulse","Holy",nil,nil,nil,rnd(s,"Consecration adds"))
   else
    local prev=s.ground;s.ground=0
    s:hit("Consecration",12,"pulse","Holy",nil,nil,nil,rnd(s,"Consecration adds"))
    s.ground=prev
   end
  end
 end)
end
local function strike(f)
 local w=f.p.mh
 -- 81 to 105 at level 60 (97 to 121 at level 65).
 local base=.50*(f:weapon(w,"Holy Strike",w.two and 3.3 or 2.4)+81+24*rnd(f,"Holy Strike damage")+.429*f.sp)
 local dmg=holy(f,"Holy Strike",base*(f.T.sacredArbiter and 1.20 or 1),.429,"special")
 if dmg>0 then
  if f.T.sacredArbiter then f.debuff=f.t+40 end
  f:proc("mh",false,false)
 end
 f.strike=f.t+(f.T.shieldsworn and 6 or 10)
end
local function hammer(f)
 local cast=max(0,1-.2*(f.T.championOfTheLight or 0))
 f.hammer=f.t+cast+6
 -- 474 to 522 at level 60. A ranged hit: Conviction's crit misses it, as it does Judgement of
 -- Righteousness (talents_retribution.go, EV-0249).
 f:at("execute",f.t+cast,function(s) holy(s,"Hammer of Wrath",474+48*rnd(s,"Hammer of Wrath damage")+.429*s.sp,.429,"undodgeable",-2*(s.T.conviction or 0)) end)
end
-- holy_shock.apl: Divine Favor goes out as soon as Holy Shock is off cooldown, paid for or not,
-- and waits for the next Holy Shock.
local function shock(f)
 if f.T.divineFavor and f.t>=f.favor and f:spend(60) then f.favor=f.t+120;f.favorUp=true end
 if not f:spend(325*f.cost) then return false end
 holy(f,"Holy Shock",334+28*rnd(f,"Holy Shock damage")+.429*f.sp,.429,"spell",f.favorUp and 100 or 0)
 f.favorUp=nil
 f.shock=f.t+10
 return true
end
local function act(f)
 local t=f.t
 local judged=t>=f.judge and judgement(f)
 if f.T.swiftJudgement and (f.swift or 0)<=t and judgement(f,true) then f.swift=t+60 end
 local swingDue=f.events.main.time
 local need=f.sealUntil<=swingDue
 if f.useShock then
  -- holy_shock.apl: recast a missing seal, or from 10 s left while Consecration, Holy Shock,
  -- Holy Strike and Exorcism are all on cooldown. Cooldowns only: an unaffordable spell still counts as ready.
  local busy=f.consecrate-t>=1.5 and f.shock-t>=1.5 and f.strike-t>=1.5 and (f.exorcism==math.huge or f.exorcism-t>=1.5)
  need=f.sealUntil<=t or f.sealUntil-t<=10 and busy
 end
 local idle
 local swap
 -- default.apl presses Holy Strike and the seals no sooner than a reaction after Judgement (judge realism
 -- protection). holy_shock.apl has no such rule.
 local react=f.useShock and 0 or .15+.2*rnd(f,"look")
 local realism=t-f.judgedAt>=react
 if f.twist then
  -- default.apl, Unsealed Wrath without a weapon swap. Seal of Command returns once a swing under
  -- Righteousness has stored its Echo, or when neither seal nor a full Echo is left. Seal of
  -- Righteousness follows three stored Echoes of Command, and while Command is still up only if
  -- Judgement stays on cooldown past the next swing and a global cooldown. Holy Strike comes first.
  -- The rotation reads auras and stacks a reaction time late (include_reaction_time): a seal counts as
  -- down once it has been down that long, the Echoes as they stood before a swing younger than that.
  local up=f.sealUntil>t
  local command,righteous=up and f.seal=="command",up and f.seal=="righteous"
  local seen=t-f.echoAt>=react
  local seal,stored=seen and f.echoSeal or f.seenSeal,seen and f.echoes or f.seenEchoes
  if f.echoUntil<=t then stored=0 end
  local echoC=seal=="command" and stored or 0
  local echoR=seal=="righteous" and stored or 0
  local function down(key,active)
   if active then return false end
   local since=f.seal==key and f.sealUntil or f.wentDown[key]
   return t-since>=react
  end
  local commandDown,righteousDown=down("command",command),down("righteous",righteous)
  local toSwing=swingDue-t
  if not realism then
   -- Wait out the reaction.
  elseif commandDown and (echoR>=1 or righteousDown and echoC<3) then swap="command"
  elseif righteousDown and echoC>=3 and (not command or f.judge-t>=toSwing+1.5) then swap="righteous" end
  need=false
 end
 local finish=t>=f.duration*.80 and t>=f.hammer and not f.O.noHammer
 local gcd=1.5
 -- The spell queue of the reference: a spell that comes off cooldown within 400 ms and can be paid for is
 -- queued, and nothing below it in the priority list is cast in its place (core/spell_queueing.go).
 local window=t+.4
 local ground565=565*f.conduit*f.cost
 if t<f.gcd then
  gcd=f.gcd-t
 elseif f.judge>t and f.judge<=window and f.sealUntil>f.judge and f.mana>=91*f.cost then idle=true
 elseif f.useShock and not f.O.noConsecration and t>=f.consecrate and f:spend(ground565) then ground(f)
 elseif f.useShock and not f.O.noConsecration and f.consecrate<=window and f.mana>=ground565 then idle=true
 -- Hammer of Wrath starts a global cooldown of 1 s (spell 24239).
 elseif finish and not f.useShock and f:spend(425*f.conduit) then hammer(f);gcd=1
 elseif need and realism and change(f,swap or f.primary) then
  -- Refresh before the next swing.
 elseif realism and t>=f.strike and f:spend(20*f.cost) then strike(f)
 elseif realism and f.strike>t and f.strike<=window and f.mana>=20*f.cost then idle=true
 elseif swap and change(f,swap) then
  -- Echoes fire on the next landed swing, not on changing seals.
 elseif f.useShock and t>=f.shock and shock(f) then
  -- Cast.
 elseif f.useShock and f.shock<=window and f.shock>t and f.mana>=325*f.cost then idle=true
 elseif finish and f:spend(425*f.conduit) then hammer(f);gcd=1
 elseif not f.useShock and not f.O.noConsecration and t>=f.consecrate and f.mana>=.10*f.p.mana and f:spend(ground565) then ground(f)
 elseif not f.useShock and not f.O.noConsecration and f.consecrate<=window and f.mana>=.10*f.p.mana and f.mana>=ground565 then idle=true
 elseif f.exorcism<=t and f.mana>=.10*f.p.mana and f:spend(345*f.conduit*f.cost) then
  holy(f,"Exorcism",475+54*rnd(f,"Exorcism damage")+.429*f.sp,.429) -- 475 to 529 at level 60
  f.exorcism=t+15*(1-({[0]=0,.17,.33})[f.T.purifyingPower or 0])
 -- Nothing affordable or ready: look again after a reaction time, as the reference rotation does.
 -- At low mana the cheaper spell is then cast as soon as it can be paid for.
 else idle=true end
 local nextAction
 if idle then
  -- Waiting is not a global cooldown: wake exactly when a cooldown ends, and after a reaction
  -- time when the spell that is ready cannot be paid for. The reaction is drawn at each look, 150 to
  -- 350 ms (core/gcd.go): a fixed 250 ms would put every out-of-mana cast on one grid, where a seal's
  -- 30 s end at the very instant a Judgement of 7.5 s comes up.
  nextAction=t+(f.useShock and .15+.2*rnd(f,"look") or react)
  for _,v in ipairs({f.judge,f.strike,f.shock,f.consecrate,f.exorcism,f.judgedAt+react}) do if v>t then nextAction=min(nextAction,v) end end
 else
  f.gcd=t+gcd
  nextAction=f.gcd
  if f.judge>t then nextAction=min(nextAction,f.judge) end
 end
 -- Queued spells go off the instant the global cooldown or their own cooldown ends.
 f:at("action",max(t+.000001,nextAction),act)
end
function D.start(f)
 local T,p,O=f.T,f.p,f.O
 if (p.sets[1673] or 0)>=4 or (p.sets[188] or 0)>=5 then f.onCast=spellcast end
 f.extra=swing;f.multiplier=multiplier;f.onCrit=critical
 f.weaponMult=p.mh.two and (1+.02*(T.twohandedWeaponSpecialization or 0)) or 1
 f.castingRegen=.15*(T.reverence or 0)
 f.sp=f.sp+p.holy
 f.improved=1+.03*(T.improvedSeals or 0)
 f.jotc=O.noCrusader and 0 or 161+(p.equipment[18]==23203 and 33 or 0)
 f.debuff=40;f.cost=1-.02*(T.benediction or 0);f.conduit=1-.2*(T.holyConduit or 0)
 f.primary=T.sealOfCommand and O.seal~="righteous" and "command" or "righteous"
 f.twist=T.unsealedWrath and f.primary=="command" and not O.seal
 f.useShock=T.holyShock and not O.noShock
 f.judgementCD=10-(T.improvedJudgement or 0)-((p.sets[2106] or 0)>=5 and .5 or 0)
 f.commandCD,f.echoes,f.echoUntil,f.stacks,f.vengeanceUntil=0,0,0,0,0
 f.seenEchoes,f.echoAt,f.judgedAt=0,-9,-9
 f.wentDown={command=-9,righteous=-9}
 f.favor,f.gcd,f.hammer,f.strike,f.ground,f.shock,f.consecrate=0,0,0,0,0,0,0
 f.exorcism=(p.target.mob==8 or p.target.mob==2) and 0 or math.huge
 local speed=7*(1+({[0]=0,.08,.15})[T.pursuitOfJustice or 0])
 local arrival,release=20/speed,15/speed+.05
 local start=release+.15+.2*rnd(f,"start")
 f.judge=0
 if not O.noCrusader then
  -- Seal before the pull, judge at range and refresh the offensive seal on approach.
  f:spend((160+91)*f.cost)
  -- Seal of the Crusader goes out 1.5 s before the pull; mana regenerates until the fight starts.
  f:manaGain(1.5*(p.mp5/5+min(1,f.castingRegen)*(min(p.spirit,50)/4+max(0,p.spirit-50)/8)))
  local rank=T.sanctifiedJudgement or 0
  if rank>0 and rnd(f,"sanctified")<rank/3 then f:manaGain(160*f.cost*.20*rank) end
  f.judge=(f.useShock and start or release)+f.judgementCD
 end
 change(f,f.primary)
 f:at("main",arrival,swing);f:at("action",O.noCrusader and arrival or start+1.5,act)
end
