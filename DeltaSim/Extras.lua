-- Additional trinkets, oils, racial and consumable effects for single-target combat.
local E=DeltaSimEngine
local min,max,floor=math.min,math.max,math.floor
local items=DeltaSimItems.items
items[19949]={name="Zandalarian Hero Medallion",onUse={custom="medallion",cd=120,dur=20,category=1141,categoryCd=20}}
items[21670]={name="Badge of the Swarmguard",onUse={custom="badge",cd=180,dur=30,category=1141,categoryCd=20}}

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
 c.emblem=gear[13]==22268 or gear[14]==22268
 c.cenarius=gear[11]==21190 or gear[12]==21190
 c.grandSorcerer=ench.mh==7942 or ench.oh==7942
 c.dismantle=mob==7 and (ench.mh==7210 or ench.oh==7210)
 c.poisonEvents=gear[13]==274760 or gear[14]==274760 or gear[13]==22678 or gear[14]==22678 or c.spellProcs or c.emblem or c.cenarius or c.grandSorcerer or c.dismantle or c.holyGloves
 c.vsMob=mob==1 and (p.race=="Dwarf" or p.race=="Troll") or mob==4 and p.race and p.race:find("Skyborne")
 c.grave=p.race=="Undead" and p.maxHealth and .04*p.maxHealth
 c.flame=p.buffs and p.buffs.flametongueTotem
 c.oil={mh=p.stones and p.stones[16],oh=p.stones and p.stones[17]}
 local function isOil(id) return id==3824 or id==3829 end
 c.extra=isOil(c.oil.mh) or isOil(c.oil.oh) or c.grave or c.flame
 c.sp=p.stats and p.stats.sp or 0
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
function E.Extras(c,f)
 local X={}
 local roll,record,now=f.roll,f.record,f.now
 local magicTaken=c.magicTaken
 -- On-use effects: hits that build or use up stacks, packages, clouds.
 local delivery,unstable,ascend,cloud,medallion,badge
 local graveReady,shadowReady,gloveReady,sorcererReady,dismantleReady,oilReady,jujuReady,bombReady,elixirUntil,elixir
 -- One spell of an effect, cast or triggered: roll u decides it.
 local function spell(name,base,u)
  local r=record(name);r.casts=r.casts+1
  f.spell(r,base,u)
 end
 local function periodic(r,delay,period,n,base,spread,src)
  f.schedule(now()+delay,function(ev)
   r.ticks=r.ticks+1
   r.dmg=r.dmg+base*magicTaken*(spread and 1+spread*(roll(src)-.5) or 1)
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
 function X.use(def,r,src)
  local key,t=def.custom,now()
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
   cloud={at=E.snap(t+def.period),period=def.period,left=def.ticks,damage=damage*c.natureTaken,record=r}
   f.cloud(cloud.at)
  elseif key=="periodic" then periodic(r,def.period,def.period,def.ticks,def.damage)
  elseif key=="energy" then f.gain(def.energy)
  elseif key=="toxin" then f.totem(t+def.dur)
  elseif key=="damage" then
   local landed=f.spell(r,def.damage+(def.width or 0)*(2*roll(src.." damage")-1),roll(src.." hit"))
   if landed and def.dot and def.period and def.dur then periodic(r,def.period,def.period,floor(def.dur/def.period),def.dot) end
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
 -- Each pulse rolls hit at its own time. Base rogue spell crit is zero for this spell.
 -- The other targets share a second stream: reinforcements never shift the rolls of the main one.
 function X.pulse(limit)
  local r=cloud.record
  while cloud.at<=limit do
   for j=1,f.targets(cloud.at) do
    if f.missed(roll(j==1 and "cloud" or "cloud adds")) then r.miss=r.miss+1
    else r.ticks=r.ticks+1;r.dmg=r.dmg+cloud.damage end
   end
   cloud.left=cloud.left-1
   if cloud.left==0 then cloud=nil;f.cloud(math.huge);return end
   cloud.at=E.snap(cloud.at+cloud.period)
  end
  f.cloud(cloud.at)
 end
 function X.hits(main,yellow)
  local t=now()
  if medallion and medallion>0 then medallion=medallion-2;f.flat(-2) end
  if badge and badge<6 and roll(main and "badge mh" or "badge oh")<(main and c.mh or c.oh).speed/6 then
   badge=badge+1;f.pierce(200)
  end
  if c.grave and roll("grave")<.2 and graveReady<=t then
   graveReady=t+15
   local r=record("Touch of the Grave")
   r.hits=r.hits+1;r.casts=r.casts+1;r.dmg=r.dmg+c.grave
  end
  if c.flame and main and not yellow then spell("Flametongue Totem",13.63*c.mh.speed,roll("flametongue")) end
  local id=c.oil[main and "mh" or "oh"]
  if id~=3824 and id~=3829 then return end
  local bonus=c.sp+f.power()+(elixirUntil>t and elixir or 0)
  local u=roll(main and "oil mh" or "oil oh")
  if id==3824 and u<.15 and shadowReady<=t then
   shadowReady=t+10
   spell("Shadow Oil",52.5+roll("oil damage")*8+.56*bonus,u/.15)
   if unstable then stack(unstable,-1) end
  elseif id==3829 and u<.1 then
   spell("Frost Oil",33.8+roll("oil damage")*4+.269*bonus,u/.1)
   if unstable then stack(unstable,-1) end
  end
 end
 function X.drink(r)
  local potion=c.potion
  if c.potionID==250951 then periodic(r,1.5,1,12,33,.10,"potion tick")
  elseif c.potionID==250953 then f.spell(r,280,roll("potion"),true);periodic(r,2,2,4,35)
  elseif potion.damage then f.spell(r,potion.damage,roll("potion"))
  elseif potion.stats.sp then elixirUntil=now()+(potion.duration or 30);elixir=potion.stats.sp end
 end
 local bomb,quick,haste5=c.bomb,{haste=3},{haste=5}
 -- Consumables with a cooldown of their own. True when a cast takes the global cooldown.
 function X.cooldowns()
  local t=now()
  if c.juju and jujuReady<=t then
   jujuReady=t+60;f.juju(t+20)
   f.buff("juju",quick,20,1)
   local r=record("Juju Flurry");r.casts=r.casts+1
  end
  if c.immolation and oilReady<=t then
   oilReady=t+15
   local r=record("Oil of Immolation");r.casts=r.casts+1
   periodic(r,3,3,5,50)
  end
  if bomb and bombReady<=t and (not bomb.cast or f.gcd()<=t) then
   local r=record(bomb.name);r.casts=r.casts+1
   bombReady=t+(bomb.cast or 0)+(bomb.cd or 60)
   local function impact()
    for j=1,f.targets(now()) do
     local src=j==1 and "bomb" or "bomb adds"
     f.spell(r,bomb.damage*(1+(bomb.spread or 0)*(roll(src.." damage")-.5)),roll(src))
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
 local gloves=f.special(0,true,true)
 function X.gloves()
  local u=roll("holy gloves")
  if u>=.15 or now()<gloveReady then return end
  gloveReady=now()+20
  local r=record("Gloves of Holy Might");r.casts=r.casts+1
  local outcome=gloves(u/.15)
  r[outcome]=r[outcome]+1
  if outcome~="miss" then
   r.dmg=r.dmg+112*(.9+.2*roll("gloves damage"))*(outcome=="crits" and 2 or 1)*(c.mob==8 and 3 or 1)*magicTaken
  end
 end
 local sorcerer,cenarius,emblem={sp=70},{sp=132},{sp=c.mob==3 and 70 or 35}
 local function named(key,st,dur,label)
  f.buff(key,st,dur,1)
  local r=record(label);r.casts=r.casts+1
 end
 -- Instant poison and the initial application of Deadly Poison are harmful spell hits.
 -- Do not feed periodic damage or a proc's own triggered damage back into this listener.
 function X.poison()
  local t=now()
  if delivery then delivered() end
  if ascend then stack(ascend,1) end
  if c.holyGloves then X.gloves() end
  if c.grandSorcerer and roll("sorcerer")<.07 and sorcererReady<=t then
   sorcererReady=t+.1
   named("sorcerer",sorcerer,20,"Grand Sorcerer")
  end
  if c.cenarius and roll("cenarius")<.05 then named("cenarius",cenarius,10,"Wrath of Cenarius") end
  if c.emblem and roll("emblem")<.08 then named("emblem",emblem,10,"Draconic Infused Emblem") end
  local u=c.dismantle and roll("dismantle")
  if u and u<.3 and dismantleReady<=t then
   dismantleReady=t+12
   spell("Dismantle",60+roll("dismantle damage")*30,u/.3)
  end
  if c.spellProcs then
   for _,pr in ipairs(c.spellProcs) do
    -- The charged eye also reacts to damaging poison impacts, unlike melee-only effects.
    local v=roll(pr.id.." poison")
    if v<pr.spellChance and t>=pr.ready then
     pr.ready=t+pr.icd;pr.fire(v/pr.spellChance,true)
    end
   end
  end
 end
 -- Approximate guardians at five yards. Timers and creature damage use the
 -- measurements in sim/common/forever/item_guardians.go and its per-item files.
 -- Each loop of a creature reads one stream: every pass uses the same number of rolls.
 function X.summon(id,duration,r)
  local start,stop=now(),now()+duration
  local function hit() return roll(id.." hit") end
  local function skill() return roll(id.." skill") end
  local function burst() return roll(id.." burst") end
  local function loop(first,step)
   f.schedule(start+first,function(ev)
    if now()>stop then return end
    local wait=step()
    if wait and now()+wait<=stop then ev.t=E.snap(now()+wait) end
   end)
  end
  local function landed(amount,u,magic)
   if u<(magic and c.spellMissBase or .05+.015*(c.targetLevel-60)) then r.miss=r.miss+1;return end
   r.hits=r.hits+1
   if magic then r.dmg=r.dmg+amount*magicTaken
   else
    local armor=max(0,c.targetArmor-c.armorReduction-c.minorArmor-(c.sunder and 2250 or c.majorArmor))
    r.dmg=r.dmg+amount*5500/(5500+armor)
   end
   return true
  end
  if id==6251 then
   loop(1+skill()*.8,function()
    r.hits=r.hits+1
    r.dmg=r.dmg+112*(.76+.48*skill())*(c.mob==8 and 2 or 1)*magicTaken
    return 1.6+.04*skill()
   end)
  elseif id==13166 then
   loop(skill()*15,function() named("squawk",haste5,240,"Battle Squawk") end)
   loop(.1,function() landed(1,hit());return 2 end)
  elseif id==17490 then
   loop(.1,function() landed(2*72.543495*(.86+.28*hit()),hit());return 2 end)
  elseif id==13049 then
   loop(3+1.8*skill(),function() landed(4.38523*68.327675*(1+.293*(skill()-.5)),skill(),true);return 3.2+skill()*3.3 end)
   loop(.1,function() landed(2*.73*68.327675*(.86+.28*hit())*(.01+.17*hit()),hit());return 4 end)
  elseif id==19804 then
   local stacks,busy=0,0
   loop(.1,function() if now()<busy then return busy-now() end;landed(115,hit());return 2 end)
   loop(6+18*skill(),function()
    busy=now()+2.2
    f.schedule(busy,function()
     if now()<=stop and landed((60+stacks*60)*(.95+skill()*.1),skill(),true) then stacks=min(5,stacks+1) end
    end)
    return 9.2+13*skill()
   end)
   loop(2+63*burst(),function()
    if now()<busy then return busy-now() end
    busy=now()+1.7
    f.schedule(busy,function() if now()<=stop then landed(300+60*stacks,burst(),true) end end)
    return 41.7+20*burst()
   end)
  end
 end
 function X.clear()
  delivery,unstable,ascend,cloud,medallion,badge=nil,nil,nil,nil,nil,nil
  graveReady,shadowReady,gloveReady,sorcererReady,dismantleReady,oilReady,jujuReady,bombReady,elixirUntil=0,0,0,0,0,0,0,0,0
 end
 return X
end
