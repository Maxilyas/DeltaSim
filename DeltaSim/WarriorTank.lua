-- What only a Protection Warrior does in the fights of WarriorCombat.lua, whose swings, techniques, talents and pieces he shares:
-- Defensive Stance, his techniques, his list of priorities, and what a fight of a tank is worth. The blows of the boss are those of
-- Foe.lua. File names in the comments are those of the reference, github.com/wowsims/forever.
--
-- What he exposes, for the windows (docs/GUERRIER.md, « Protection »):
--   p.options.aim     what a piece is judged on: "hold" (the usual one), "threat" or "damage"
--   res.dps, samples  that measure: how many seconds he would hold without a healer, his threat a second, or his damage a second
--   res.beside        the others, and what he takes: hold, taken, threat, damage. Each has its mean and its samples (Engine.lua)
local class=DeltaSimClasses.active
if not class or class.key~="WARRIOR" then return end
local E,D=DeltaSimEngine,class.combat
local min,max,huge=math.min,math.max,math.huge
local snap=E.snap
-- What Defensive Stance multiplies (stances.go), and Defiance over it with a shield, by rank (talents_protection.go).
D.STANCE={dealt=.9,taken=.9,threat=1.8}
local DEFIANCE={[0]=1,1.07,1.13,1.2}
-- What a piece is judged on: the choice of the player, else how long he holds. measure: the word of it when it is not his damage,
-- for the unit and the sentences (Roles.lua).
D.aims={"hold","threat","damage"}
function D.aim() return DeltaSim.state and DeltaSim.state.aim or "hold" end
function D.measure()
 local now=DeltaSim.roles.now
 local aim=now and now.side=="hold" and D.aim()
 return aim and aim~="damage" and aim or nil
end
-- Rage before the talents, then the threat that a technique adds when it lands (spell_data_auto_gen.go). Revenge has 2.25 times that of
-- its damage, and a point of rage that a technique or his shield gives him five.
local COST={[23925]=20,[11601]=5,[11581]=20,[11556]=10,[2565]=10}
local SLAM,HEROIC,CLEAVE,SUNDER,SHOUT,REVENGE,FED=254,145,100,206,47,2.25,5
-- A press is remembered during the last 0.4 s of a cooldown (spell_queueing.go).
local QUEUE=.4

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
local both={label="Force",unit="For",delta=50,change=strong}
local lasts={{label="Endurance",unit="End",delta=50,change=function(p) p.maxHealth=p.maxHealth+50*p.primaryMult*15*(p.race=="Tauren" and 1.05 or 1) end},
 {label="Armure",unit="armure",by=100,delta=1000,change=more("armorValue",1000)},{label="Défense",unit="déf",delta=20,change=more("def",20)},{label="Agilité",unit="Agi",delta=50,change=quick},
 {label="Esquive",unit="%",delta=2,change=more("dodgep",2)},{label="Parade",unit="%",delta=2,change=more("parryp",2)},{label="Blocage",unit="%",delta=2,change=more("blockp",2)},
 {label="Valeur de blocage",unit="VB",delta=50,change=more("blockv",50)}}
local strikes={both,{label="Critique",unit="%",delta=2,change=function(p) p.crit,p.spellCrit=p.crit+2,p.spellCrit+2 end},
 {label="Toucher",unit="%",delta=2,change=function(p) p.hit,p.spellHit=p.hit+2,p.spellHit+2;if p.ohHit then p.ohHit=p.ohHit+2 end end},{label="Expertise",unit="%",delta=2,change=function(p) p.expertise=p.expertise+2 end},
 {label="Hâte",unit="%",delta=3,change=function(p) p.hasteMult=p.hasteMult*1.03 end},lasts[8]}
function D.counts()
 local now=DeltaSim.roles.now
 return now and now.side=="hold" and (D.aim()=="hold" and lasts or strikes) or nil
end

function D.guard(c,p,foe)
 local T,known,price=c.talents,c.known,c.price
 local function t(name) return T[name] or 0 end
 local shield=(DeltaSimCatalog.items[(p.equipment or {})[17]] or {}).wt=="Shield"
 c.tank,c.shielded,c.slams=true,shield,t"shieldSlam">0
 c.creature=foe(p,{taken=D.STANCE.taken,life=p.maxHealth,weakens=205,slows=1.2})
 local boss=c.creature.boss
 c.bastion=shield and 1+.02*t"bastion" or 1
 c.menace=D.STANCE.threat*(shield and DEFIANCE[t"defiance"] or 1)
 for id,n in pairs(COST) do price[id]=n-(id==2565 and 0 or t"focusedRage") end
 price[11581]=price[11581]-2*t"improvedThunderClap"
 price[11556]=price[11556]*(1-.05*t"boomingVoice")
 -- What this stance does not allow, and what his shield does. Nobody knows what the shout takes from a creature: he keeps it for a boss.
 for id,yes in pairs({[23925]=shield and c.slams,[2565]=shield,[11556]=boss,[11585]=false,[20662]=false,[7373]=false,[1310222]=false,[12723]=false,[18499]=false,[1719]=false}) do known[id]=yes end
 c.revenge=1+.2*t"improvedRevenge"
 c.counters=boss -- Retaliation, once in a quarter of an hour
 local aim=p.options.aim or "hold"
 local x,beside=c.creature,{}
 c.beside=beside
 -- loud: the threat of the fight that is not the damage of c.log, taken: what he took (D.stand).
 function c.worth(sum,d)
  local taken=c.taken/d
  local hold,threat,damage=x.life/max(1,taken),(sum*c.menace+c.loud)/d,sum/d
  beside.taken=taken
  if aim~="hold" then beside.hold=hold end
  if aim~="threat" then beside.threat=threat end
  if aim~="damage" then beside.damage=damage end
  return aim=="threat" and threat or aim=="damage" and damage or hold
 end
end

-- The fight. K is what WarriorCombat.lua asks, f what it lends.
function D.stand(c,K,f)
 local now,rage,roll,gain,record,schedule,targets=f.now,f.rage,f.roll,f.gain,f.record,f.schedule,f.targets
 local known,price,cost,foe=c.known,c.price,c.costs,K.foe
 local shield,maxRage,more=c.shielded,c.maxRage,c.vsMob and 1.05 or 1
 local revAt,clapAt,blockAt,clapUntil,shoutUntil,opUntil,blocks,counters
 local flat,fed -- the threat of what lands, and of the rage that he is given
 local ends -- the end of Shield Block

 -- ---- what a blow of the boss brings
 -- A dodge, a parry or a block opens Revenge for five seconds (revenge.go).
 function K.opens()
  opUntil=snap(now()+5)
 end
 function K.blocks()
  K.opens()
  if blocks>0 then
   blocks=blocks-1
   if blocks==0 then foe.shield(0) end
  end
 end
 -- Retaliation: a blow of the weapon for each one that lands (retaliation.go).
 local answer
 do
  local r,try=K.technique("Retaliation","Retaliation",c.mhTable,c.mhCritBonus)
  answer=function()
   counters=counters-1;r.casts=r.casts+1
   local result=try()
   if result=="miss" or result=="dodge" then return end
   local dmg=((f.weapon("retaliation damage")+f.flat())*f.force()+f.thorn())*f.armor()
   if result=="crits" then dmg=dmg*c.impale end
   r.dmg=r.dmg+dmg
   f.landed(true,3,result=="crits",f.hears.mhSpecial)
  end
 end
 function K.answers() if counters>0 and now()<13.5 then answer() end end
 -- Rage that a technique or his shield gives him: what fits in the bar is threat (rage.go).
 function K.fed(n) fed=fed+min(n,maxRage-rage()) end
 function K.adds(n) flat=flat+n end
 function K.sunders() flat=flat+SUNDER+.05*f.power() end
 K.heroic=c.heroic>138 and 150 or HEROIC
 K.cleave=CLEAVE

 -- ---- his techniques
 K.strike(23925,"Shield Slam",f.slam,1.5,0,nil,function() return 640.0285714+29.9428571*roll("slam damage")+2*foe.value() end,nil,function() f.slam(snap(now()+6)) end,true,9)
 K.strike(11601,"Revenge",function() return revAt end,1.5,0,function() return opUntil>now() end,function()
  return (109.0704225+23.8591549*roll("revenge damage")+.25*f.power()+f.flat())*c.revenge-f.flat()
 end,nil,function() revAt,opUntil=snap(now()+5),now() end,true)
 local revenge,slams=record("Revenge"),record("Shield Slam")
 local slammed=0 -- those of the fights before
 -- Thunder Clap: four targets, on the table of spells, against their armor. A fifth less speed (thunder_clap.go).
 local clap=record("Thunder Clap")
 K.spellbook(11581,function() return clapAt end,1.5,nil,function()
  clapAt=snap(now()+6);clap.casts=clap.casts+1
  for j=1,min(4,targets(now())) do
   if f.spell(clap,103+.07*f.power(),roll(j==1 and "clap" or "clap others"),false,false,true) then
    foe.slow(j,30)
    if j==1 then clapUntil=snap(now()+30) end
   end
  end
 end)
 local shout=record("Demoralizing Shout")
 K.spellbook(11556,nil,1.5,nil,function()
  shout.casts=shout.casts+1
  for j=1,targets(now()) do
   if f.missed(roll(j==1 and "shout" or "shout others")) then shout.miss=shout.miss+1
   else
    shout.hits=shout.hits+1;flat=flat+SHOUT
    foe.weaken(j,45)
    if j==1 then shoutUntil=snap(now()+45) end
   end
  end
 end)
 -- Shield Block: 75 % more for seven seconds or two blocks, beside the global cooldown (shield_block.go).
 K.simple(2565,"Shield Block",function() return blockAt end,nil,nil,function()
  local t=now()
  blockAt,blocks=snap(t+5),2
  foe.shield(75)
  if ends then ends.t=snap(t+7);f.moved() else ends=schedule(t+7,function() ends=nil;if blocks>0 then blocks=0;foe.shield(0) end end) end
 end)

 -- ---- his list (ui/specs/warrior/protection/apls/default.apl.json), read as those of WarriorRotation.lua are. 0 stands for worn
 -- pieces, racials and explosives, -1 for the potion. What waits for a low life (Last Stand, Shield Wall) never goes: he is healed.
 do
  local dual,exposed,own,plain,strong=c.dw,c.exposed,not c.raidShout,c.plainPotion and known[-1],c.ragePotion and known[-1]
  -- He raises his shield with rage to spare, or when Revenge will soon need the block. The list asks whether Revenge is open
  -- already, of an aura that is not there: the reference drops the question.
  local function guards(t,soon,rage_) return shield and blockAt<=soon and rage_>=cost[2565] and (rage_>=40 or revAt-t<=1.5) end
  local function free(t,soon,gcd,rage_,left,_,foes,_,_,_,_,react,slamAt,_,_,_,_,_,_,wishAt,_,_,bloodAt,_,swingsAt,cdsAt,potAt,ownUntil,_,_,rendUntil,seen,sunderUntil,press)
   local delay=slamAt-t>=1.5 -- there is room before the next Shield Slam
   if cdsAt<=t and gcd<=t then return 0 end
   if plain and (left<=c.potionLasts or left>120+c.potionLasts/2) and gcd<=t and potAt<=soon then return -1 end
   if known[1329555] and swingsAt<=soon then return 1329555 end
   if strong and rage_<=30 and gcd<=t and potAt<=soon then return -1 end
   if known[12328] and (left<=30 or left>195) and gcd<=t and wishAt<=soon and rage_>=cost[12328] then return 12328 end
   if guards(t,soon,rage_) then return 2565 end
   local clap_=clapAt<=soon and rage_>=cost[11581]
   if foes>2 and clap_ then return 11581 end
   if opUntil>t and revAt<=soon and rage_>=cost[11601] then return 11601 end
   if known[23925] and slamAt<=soon and rage_>=cost[23925] then return 23925 end
   if known[23894] and slamAt<=soon and rage_>=cost[23894] then return 23894 end
   if known[21553] and slamAt<=soon and rage_>=cost[21553] then return 21553 end
   if clap_ and (foes>1 or clapUntil-t<=6) then return 11581 end
   local bare=not exposed and rage_>=cost[11597]
   if bare and f.sunders()<5 then return 11597 end
   if known[11556] and shoutUntil-t<=6 and rage_>=cost[11556] then return 11556 end
   if own and ownUntil-t<=3 and rage_>=cost[11551] then return 11551 end
   if rendUntil+react<=t and (delay or dual) and rage_>=cost[11574] then return 11574 end
   if bare and (seen<5 or delay and sunderUntil-t<=10) then return 11597 end
   if press and foes==1 and rage_>=max(20,cost[11567]) then return 11567 end
   if press and foes>1 and rage_>=max(40,cost[20569]) then return 20569 end
   if rage_<90 and gcd<=t and bloodAt<=soon then return 2687 end
   if (delay or dual) and rage_>=cost[11597] then return 11597 end
  end
  -- What goes beside the global cooldown.
  local function locked(t,soon,_,rage_,_,_,foes,_,_,_,_,react,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,press)
   if guards(t,soon,rage_) then return 2565 end
   if press and foes==1 and rage_>=max(20,cost[11567]) then return 11567 end
   if press and foes>1 and rage_>=max(40,cost[20569]) then return 20569 end
  end
  local function may(rage_,press,_,_,foes)
   local t=now()
   return press and rage_>=(foes>1 and max(40,cost[20569]) or max(20,cost[11567])) or guards(t,t+QUEUE+1e-9,rage_)
  end
  K.turn(free,locked,function() end,may)
 end

 -- ---- a fight
 -- Before the pull: Bloodrage at -6 s and a point a second after it, Battle Shout at -5.
 function K.pull()
  local r=10*c.bloodrage+c.bloodrage
  if not c.raidShout then r=r-price[11551] end
  return min(maxRage,max(0,r)+4*c.bloodrage)
 end
 function K.begin()
  revAt,clapAt,blockAt,clapUntil,shoutUntil,opUntil,blocks,ends=0,0,0,0,0,0,0,nil
  counters=c.counters and 30 or 0
  flat,fed=0,0
  if K.quaff then K.quaff(1.5) end
 end
 function K.over()
  local n=slams.hits+slams.crits
  c.taken,c.loud=foe.taken(),(revenge.dmg*(REVENGE-1)*more+flat+(n-slammed)*SLAM+FED*fed)*c.menace
  slammed=n
 end
end
