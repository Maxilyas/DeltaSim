-- Additional trinkets, oils, racial and consumable effects for single-target combat.
local E=DeltaSimEngine
local min,max,floor=math.min,math.max,math.floor
local items=DeltaSimItems.items
items[19949]={name="Zandalarian Hero Medallion",onUse={custom="medallion",cd=120,dur=20,category=1141,categoryCd=20}}
items[21670]={name="Badge of the Swarmguard",onUse={custom="badge",cd=180,dur=30}} -- it shares no cooldown with the other trinkets

items[19342]={name="Venomous Totem",onUse={custom="toxin",cd=300,dur=20,category=1141,categoryCd=20}}
items[19954]={name="Renataki's Charm of Trickery",onUse={custom="energy",energy=60,cd=180,category=1141,categoryCd=10}}
items[6622]={name="Sword of Zeal",procs={{spell=8191,label="Zeal",hears="weapon",ppm=2,kind="buff",stats={phys=10},dur=15,stacks=1}}}
function E.prepareExtras(c,p)
 local mob=p.target and p.target.mob
 c.mob=mob
 c.family=p.target and p.target.family
 c.rates=p.rates or {}
 c.snowy=p.target and p.target.snowy
 -- A custom build without either APL window would never use its active items.
 c.itemsOnReady=not c.useSnD and not c.mark and #c.onUse>0
 local gear=p.equipment or {}
 local ench=p.enchants or {}
 c.blackthorne=gear[8]==278501
 c.holyGloves=gear[10]==867
 c.cenarius=gear[11]==21190 or gear[12]==21190
 c.vsMob=mob==1 and (p.race=="Dwarf" or p.race=="Troll") or mob==4 and p.race and p.race:find("Skyborne")
 c.grave=p.race=="Undead" and p.maxHealth and .04*p.maxHealth
 c.flame=p.buffs and p.buffs.flametongueTotem and DeltaSimProfiles.part(p,"flametongueTotem","flame",13.63) -- for each second of his weapon
 c.extra=c.grave or c.flame
 c.sp=p.stats and p.stats.sp or 0
 -- Gift of Arthas: the target takes 8 more from any physical blow.
 c.gift=c.encounter.giftOfArthas and 8 or 0
 -- The critical chance of sharpening stones and the hit chance of Precision are bound to the blows of the weapon: the
 -- other effects of items that roll on the melee table do without them.
 c.itemTable=setmetatable({hit=(c.mhTable.hit or 0)-(p.talents and p.talents.Precision or 0)/100},{__index=c.mhTable})
 c.stoneCrit=0
 for _,hand in ipairs({16,17}) do
  local stone=DeltaSimCatalog.consumes[p.stones and p.stones[hand]]
  c.stoneCrit=c.stoneCrit+(stone and stone.stats.crit or 0)
 end
 c.bomb,c.juju,c.potionID=p.bomb,p.juju,p.potionID
 c.immolation=p.consumes and p.consumes[8956]
 c.extraCD=c.immolation or c.juju or c.bomb
end

-- The Forever data gives 120 strength and 20 s but no rate. Never infer one.
DeltaSimItems.enchants[7940]={name="Grand Crusader",procs={{spell=1231124,hears="weapon",rateKey="e7940",label="Grand Crusader",perHand=true,kind="buff",stats={str=120},dur=20}}}
DeltaSimItems.enchants[7942]={name="Grand Sorcerer",procs={}}
DeltaSimItems.enchants[7210]={name="Dismantle",procs={}}

-- The effects of this file for one prepared profile. `f` reads and changes the running fight (Abilities.lua, E.NewFight):
-- these effects are rare, a function call is cheap enough. clear() starts a fight.
-- `restarts`, on a row, says that using it starts the swings again (tools/source_rows.py): f.restart() gives the main hand a whole
-- swing to wait and the off hand half of one, as if they had just struck (core/attack.go, restartMeleeSwings; EV-0334).
function E.Extras(c,f)
 local X={}
 local roll,record,now=f.roll,f.record,f.now
 -- own: what the wearer's talents add to everything he deals, his pieces included. A creature that he calls has none of it.
 local magicTaken=c.magicTaken
 local own=magicTaken*(c.might or 1)
 -- On-use effects: hits that build or use up stacks, packages, clouds.
 local delivery,unstable,ascend,cloud,medallion,badge
 local graveReady,gloveReady,oilReady,jujuReady,bombReady
 -- One spell of an effect, cast or triggered: roll u decides it.
 local function spell(name,base,u)
  local r=record(name);r.casts=r.casts+1
  f.spell(r,base,u)
 end
 -- crit: the stream that makes a tick critical, for the spells that allow it.
 local function periodic(r,delay,period,n,base,spread,src,crit)
  f.schedule(now()+delay,function(ev)
   r.ticks=r.ticks+1
   r.dmg=r.dmg+base*own*(spread and 1+spread*(roll(src)-.5) or 1)*(crit and f.critical(roll(crit)) and 1.5 or 1)
   n=n-1
   if n>0 then ev.t=E.snap(now()+period) end
  end)
 end
 -- A spell cast again at each pulse: every one rolls its own hit and critical. plain: no defense type in the game's files.
 -- It always lands and crits at the class's base chance alone, zero for a Rogue and a Warrior.
 local function pulses(r,period,n,base,src,plain,reach)
  f.schedule(now()+period,function(ev)
   for j=1,E.reached(reach,f.targets(now())) do f.spell(r,base,roll(j>1 and src.." others" or src),plain,plain) end
   n=n-1
   if n>0 then ev.t=E.snap(now()+period) end
  end)
 end
 -- Maintain each trinket independently. A later use starts from its own window.
 local function stack(aura,change)
  local count=max(0,min(aura.limit,aura.count+change))
  f.power((count-aura.count)*aura.step)
  aura.count=count
 end
 local function watch() f.watch(delivery~=nil or ascend~=nil) end
 local function delivered()
  local d=delivery
  if now()>=d.expires then delivery=nil;watch();return end
  d.left=d.left-1
  if d.left>0 then return end
  delivery=nil;watch()
  f.schedule(now()+d.def.travel,function() f.spell(d.r,d.def.damage,roll("delivery"),false,true) end)
 end
 -- A landed hit while one of these two is active.
 function X.landed(yellow)
  if delivery then delivered() end
  if ascend and yellow then stack(ascend,1) end
 end
 -- A spell is over: the Zandalarian Hero Charm loses one of its twelve parts. Only an engine whose spells it hears calls this.
 function X.fade() if unstable then stack(unstable,-1) end end
 function X.use(def,r,src)
  local key,t=def.custom,now()
  if def.restarts then f.restart() end
  if key=="observed" then
   local total=c.rates["summon"..def.observed]
   if total then r.dmg=r.dmg+total*min(1,f.left()/def.dur) end
  elseif key=="delivery" then
   local divisor=c.snowy and 2 or 1
   local low,high=floor(def.low/divisor),floor(def.high/divisor)
   delivery={r=r,def=def,left=low+floor(roll(src.." count")*(high-low+1)),expires=t+def.dur}
   watch()
  elseif key=="unstable" or key=="ascend" then
   local aura={count=0,limit=def.limit,step=def.step}
   if key=="unstable" then unstable=aura;stack(aura,def.limit) else ascend=aura;watch() end
   f.schedule(t+def.dur,function()
    stack(aura,-def.limit)
    if key=="unstable" then unstable=nil else ascend=nil;watch() end
   end)
  elseif key=="guardian" then X.summon(def.summon,def.dur,r)
  elseif key=="eranikus" then
   local damage=def.damage*(def.family==c.family and def.multiplier or 1)
   -- It holds the enemies of the moment it is used, none that comes later.
   cloud={at=E.snap(t+def.period),period=def.period,left=def.ticks,damage=damage*c.natureTaken,record=r,foes=f.targets(t)}
   f.cloud(cloud.at)
  elseif key=="periodic" then
   if def.pulses then pulses(r,def.period,def.ticks,def.damage,src.." pulse",def.plain,E.reach[def.spell])
   elseif f.missed(roll(src.." hit")) then r.miss=r.miss+1
   else periodic(r,def.period,def.period,def.ticks,def.damage,nil,nil,src.." tick") end
  elseif key=="energy" then f.gain(def.energy)
  elseif key=="toxin" then f.totem(t+def.dur)
  elseif key=="damage" then
   -- What bursts reaches the others too, or shares its damage between them (Engine.lua, E.reach).
   local reach=E.reach[def.spell]
   local n=E.reached(reach,f.targets(t))
   local share=reach and reach.split and n or 1
   local amount=(def.damage+(def.width or 0)*(2*roll(src.." damage")-1))/share
   for _=2,n do
    f.spell(r,share>1 and amount or def.damage+(def.width or 0)*(2*roll(src.." others damage")-1),roll(src.." others"),false,false,def.physical and "others")
   end
   local landed=f.spell(r,amount,roll(src.." hit"),false,false,def.physical)
   if landed and def.dot and def.period and def.dur then periodic(r,def.period,def.period,floor(def.dur/def.period),def.dot,nil,nil,src.." tick") end
  elseif key=="medallion" then
   f.listen()
   medallion=40;f.flat(40)
   f.schedule(t+def.dur,function() f.flat(-medallion);medallion=nil end)
  else
   f.listen()
   badge=0
   f.schedule(t+def.dur,function() f.pierce(-badge*200);badge=nil end)
  end
 end
 -- Only one cloud can be active. It cannot proc other effects or change the rotation.
 -- Its pulses have no defense type: they always land, and the base spell crit of a Rogue and of a Warrior is zero.
 function X.pulse(limit)
  local r=cloud.record
  while cloud.at<=limit do
   local n=min(cloud.foes,f.targets(cloud.at))
   r.ticks=r.ticks+n;r.dmg=r.dmg+n*cloud.damage
   cloud.left=cloud.left-1
   if cloud.left==0 then cloud=nil;f.cloud(math.huge);return end
   cloud.at=E.snap(cloud.at+cloud.period)
  end
  f.cloud(cloud.at)
 end
 -- quiet: a technique without damage of its own as it lands (Abilities.lua, landed). The badge hears it, and Touch of the Grave when it
 -- leaves damage over time (aura_helpers.go, RequireDamageComponent).
 function X.hits(main,yellow,quiet)
  local t=now()
  if medallion and medallion>0 and not quiet then medallion=medallion-2;f.flat(-2) end
  if badge and badge<6 and roll(main and "badge mh" or "badge oh")<(main and c.mh or c.oh).speed/6 then
   badge=badge+1;f.pierce(200)
  end
  if quiet and quiet~="dot" then return end
  if c.grave and roll("grave")<.2 and graveReady<=t then
   graveReady=t+15
   local r=record("Touch of the Grave")
   r.casts=r.casts+1
   -- A spell that can miss (racials.go, OutcomeMagicHit): one in six against a boss.
   if f.missed(roll("grave hit")) then r.miss=r.miss+1 else r.hits=r.hits+1;r.dmg=r.dmg+c.grave end
  end
  if c.flame and main and not yellow then spell("Flametongue Totem",c.flame*c.mh.speed,roll("flametongue")) end
 end
 function X.drink(r)
  local potion=c.potion
  if c.potionID==250951 then periodic(r,1.5,1,12,33,.10,"potion tick")
  elseif c.potionID==250953 then f.spell(r,280,roll("potion"),true,true);periodic(r,2,2,4,35)
  elseif potion.damage then f.spell(r,potion.damage,roll("potion"))
  elseif potion.stats.sp then f.buff("elixir",{sp=potion.stats.sp},potion.duration or 30,1) end
 end
 local bomb,quick,haste5=c.bomb,{haste=3},{haste=5}
 -- Consumables with a cooldown of their own. True when a cast takes the global cooldown.
 -- busy: the global cooldown runs, only a bomb can go.
 function X.cooldowns(busy)
  local t=now()
  if c.juju and jujuReady<=t and not busy then
   jujuReady=t+60;f.juju(t+20)
   f.buff("juju",quick,20,1)
   local r=record("Juju Flurry");r.casts=r.casts+1
  end
  if c.immolation and oilReady<=t and not busy then
   oilReady=t+15
   f.restart()
   local r=record("Oil of Immolation");r.casts=r.casts+1
   pulses(r,3,5,50,"immolation",nil,{}) -- it burns everybody around him (spells_auto_gen.go, 11350)
  end
  if bomb and bombReady<=t and (not bomb.cast or f.gcd()<=t) then
   local r=record(bomb.name);r.casts=r.casts+1
   bombReady=t+(bomb.cast or 0)+(bomb.cd or 60)
   -- No swing leaves during a cast that starts them again.
   if bomb.restarts then f.restart(t+bomb.cast) end
   local function impact()
    if bomb.restarts then f.restart() end
    for j=1,f.targets(now()) do
     local src=j==1 and "bomb" or "bomb adds"
     f.spell(r,bomb.damage*(1+(bomb.spread or 0)*(roll(src.." damage")-.5)),roll(src),bomb.plain,bomb.plain)
    end
   end
   if bomb.cast then f.schedule(f.gcd(E.snap(t+bomb.cast)),impact);return true end
   impact()
  end
 end
 -- The earliest of these cooldowns before `at`.
 function X.wake(at)
  local t=now()
  if oilReady>t and oilReady<at then at=oilReady end
  if jujuReady>t and jujuReady<at then at=jujuReady end
  if bombReady>t and bombReady<at then at=bombReady end
  return at
 end
 local gloves=f.special(-c.stoneCrit,true,true)
 function X.gloves()
  local u=roll("holy gloves")
  if u>=.15 or now()<gloveReady then return end
  gloveReady=now()+20
  local r=record("Gloves of Holy Might");r.casts=r.casts+1
  local outcome=gloves(u/.15)
  r[outcome]=r[outcome]+1
  if outcome~="miss" then
   r.dmg=r.dmg+112*(.9+.2*roll("gloves damage"))*(outcome=="crits" and 2 or 1)*(c.mob==8 and 3 or 1)*own
  end
 end
 local function named(key,st,dur,label)
  f.buff(key,st,dur,1)
  local r=record(label);r.casts=r.casts+1
 end
 -- A poison is a proc of the weapon (spell data, no "Not a Proc"): no trinket, enchant or set hears it, except Wrath of
 -- Cenarius, which can proc from procs and rolls on each one that lands (aura_helpers.go, canProcFrom; proc_types.go).
 local cenarius={sp=132}
 function X.poison()
  if roll("cenarius")<.05 then named("cenarius",cenarius,10,"Wrath of Cenarius") end
 end
 -- Creatures that an item calls (sim/common/forever/item_guardians.go and its per-item files, measured in logs). Each
 -- fights on the table of its own level, the one of its owner but for the whelp, without any hit, critical or expertise, at
 -- five yards from its target.
 -- Each loop of a creature reads one stream: every pass uses the same number of rolls.
 function X.summon(id,duration,r)
  if c.called then c.called[r]=1 end
  local start,stop,level=now(),now()+duration,id==13049 and 57 or c.level or 60
  local function hit() return roll(id.." hit") end
  local function skill() return roll(id.." skill") end
  local function burst() return roll(id.." burst") end
  local function loop(first,step)
   return f.schedule(start+first,function(ev)
    if now()>stop then return end
    local wait=step()
    if wait then ev.t=E.snap(now()+wait) end
   end)
  end
  local diff=max(0,min(3,c.targetLevel-level))
  local tbl,miss=E.attackTable(diff,0),E.mech.spellMissByLevelDiff[diff]
  local glance,low,high=tbl.glance,tbl.glanceMin,tbl.glanceMax
  -- It stands where its owner does: a target that he faces parries it too, and strikes sooner for it (pet.go, NewPet).
  local avoids=tbl.dodge+(f.parried and tbl.parry or 0)
  if id==13049 then
   -- The whelp's blows all glance off a boss.
   glance=max(0,min(1,(5*c.targetLevel-250)*.02));low=c.targetLevel>60 and .01 or .02
   high=c.targetLevel>61 and .18 or c.targetLevel>60 and .29 or .45
  end
  local function swing(amount)
   local u=hit()
   if u<tbl.miss then r.miss=r.miss+1;return end
   u=u-tbl.miss
   if u<tbl.dodge then r.dodge=r.dodge+1;return end
   if u<avoids then r.dodge=r.dodge+1;f.parried();return end
   local armor=f.bare()
   amount=amount+c.gift
   if u<avoids+glance then amount=amount*(low+(high-low)*hit());r.glance=r.glance+1 else r.hits=r.hits+1 end
   r.dmg=r.dmg+amount*(1-armor/(armor+400+85*level))
  end
  local function lands(amount)
   if skill()<miss then r.miss=r.miss+1;return end
   r.hits=r.hits+1;r.dmg=r.dmg+amount*magicTaken
   return true
  end
  -- Its swings, `quick` times faster than their two seconds. A change of speed shortens what is left of the running one,
  -- a spell that it has to cast starts it again at the end.
  local beat,quick,busy=nil,1,0
  local function swings(amount)
   beat=loop(0,function() swing(amount());return 2/quick end)
  end
  local function pace(k)
   quick=quick*k
   if now()<=stop then f.move(beat,now()+(beat.t-now())/k) end
  end
  local function casts(first,length,wait,effect)
   loop(first,function()
    if now()<busy then return busy-now() end
    busy=now()+length;f.move(beat,busy+2/quick)
    f.schedule(busy,function() if now()<=stop then effect() end end)
    return length+wait()
   end)
  end
  if id==6251 then
   -- Each ball strikes everybody there (items_cannonball_runner.go).
   loop(1+skill()*.8,function()
    for _=1,f.targets(now()) do
     r.hits=r.hits+1
     r.dmg=r.dmg+112*(.76+.48*skill())*(c.mob==8 and 2 or 1)*magicTaken
    end
    return 1.6+.04*skill()
   end)
  elseif id==13166 then
   -- One damage a swing, but every 15 to 30 seconds the Battle Chicken gets furious: ten seconds at twice the speed with a
   -- hundred more. Its squawk quickens both of them by 5 %.
   local fury=0
   swings(function() return 1+fury end)
   loop(skill()*15,function() named("squawk",haste5,240,"Battle Squawk");pace(1.05) end)
   loop(skill()*30,function()
    fury=100;pace(2)
    f.schedule(now()+10,function() fury=0;pace(.5) end)
    return 15+15*skill()
   end)
  elseif id==17490 then
   -- What a creature of its level strikes for in a second (CreatureStatsByLevel). The book asks for level 58.
   local dps=({[58]=69.637924,[59]=71.05822})[level] or 72.543495
   swings(function() return 2*dps*(.86+.28*hit()) end)
  elseif id==13049 then
   swings(function() return 2*.73*68.327675*(.86+.28*hit()) end)
   casts(1.8*skill(),3,function() return .2+3.3*skill() end,function() lands(4.38523*68.327675*(1+.293*(skill()-.5))) end)
  elseif id==19804 then
   -- Each Flame Buffet that lands leaves 80 more damage for the fire spells that a bonus strengthens: its own, and the
   -- breath of a Dragonbreath Chili.
   -- Its two spells grow with it, a point a level and five (spells 9658 and 8873): 80 and 305 at level 60.
   local ends,buffet,flames=nil,20+level,5+5*level
   swings(function() return 115 end)
   casts(6+18*skill(),2.2,function() return 7+13*skill() end,function()
    if lands(buffet*(.95+skill()*.1)+X.fire) then
     X.fire=min(5*buffet,X.fire+buffet)
     if ends then f.move(ends,now()+45)
     else ends=f.schedule(now()+45,function() X.fire=0;ends=nil end) end
    end
   end)
   -- Its breath reaches every enemy, and only the first one bears what the buffet leaves.
   casts(2+63*burst(),1.7,function() return 40+20*burst() end,function() lands(flames+X.fire);for _=2,f.targets(now()) do lands(flames) end end)
  end
 end
 function X.clear()
  delivery,unstable,ascend,cloud,medallion,badge=nil,nil,nil,nil,nil,nil
  graveReady,gloveReady,oilReady,jujuReady,bombReady=0,0,0,0,0
  X.fire=0
 end
 return X
end
