-- Additional trinkets, oils, racial and consumable effects for single-target combat.
local E=DeltaSimEngine
local I,record,roll,snap=E.Iter,E.record,E.roll,E.snap
local items=DeltaSimItems.items
items[19949]={name="Zandalarian Hero Medallion",onUse={custom="medallion",cd=120,dur=20,category=1141,categoryCd=20}}
items[21670]={name="Badge of the Swarmguard",onUse={custom="badge",cd=180,dur=30,category=1141,categoryCd=20}}

items[19342]={name="Venomous Totem",onUse={custom="toxin",cd=300,dur=20,category=1141,categoryCd=20}}
items[19954]={name="Renataki's Charm of Trickery",onUse={custom="energy",energy=60,cd=180,category=1141,categoryCd=10}}
items[6622]={name="Sword of Zeal",procs={{spell=8191,label="Zeal",hears="weapon",ppm=2,kind="buff",stats={phys=10},dur=15,stacks=1}}}
local magic,periodic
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

-- Maintain each trinket independently. A later use starts from its own window.
function I:spellStacks(key,change)
 local aura=self[key]
 local count=math.max(0,math.min(aura.limit,aura.count+change))
 self.bonusSP=(self.bonusSP or 0)+(count-aura.count)*aura.step
 aura.count=count
end
function I:deliveryHit()
 local mark=self.delivery
 if self.t>=mark.expires then self.delivery=nil;return end
 mark.left=mark.left-1
 if mark.left>0 then return end
 self.delivery=nil
 self:schedule(self.t+mark.def.travel,function(it) magic(it,mark.r,mark.def.damage,roll(it.rng,"delivery"),false,true) end)
end
function I:useRelic(def,r,src)
 local key=def.custom
 if key=="observed" then
  local total=self.c.rates["summon"..def.observed]
  if total then r.dmg=r.dmg+total*math.min(1,(self.duration-self.t)/def.dur) end
  return
 elseif key=="delivery" then
  local divisor=self.c.snowy and 2 or 1
  local low,high=math.floor(def.low/divisor),math.floor(def.high/divisor)
  self.delivery={r=r,def=def,left=low+math.floor(roll(self.rng,src.." count")*(high-low+1)),expires=self.t+def.dur}
  return
 elseif key=="unstable" or key=="ascend" then
  self[key]={count=0,limit=def.limit,step=def.step}
  if key=="unstable" then self:spellStacks(key,def.limit) end
  self:schedule(self.t+def.dur,function(it) it:spellStacks(key,-def.limit);it[key]=nil end)
  return
 end
 if def.custom=="guardian" then self:summon(def.summon,def.dur,r);return end
 if def.custom=="eranikus" then
  local damage=def.damage*(def.family==self.c.family and def.multiplier or 1)
  self.cloud={at=snap(self.t+def.period),period=def.period,left=def.ticks,damage=damage*self.c.natureTaken,
              record=r}
  return
 end
 if def.custom=="periodic" then
  periodic(self,r,def.period,def.period,def.ticks,def.damage);return
 end
 if def.custom=="energy" then self:addEnergy(def.energy);return end
 if def.custom=="toxin" then self.totemUntil=self.t+def.dur;return end
 if def.custom=="damage" then
  local landed=magic(self,r,def.damage+(def.width or 0)*(2*roll(self.rng,src.." damage")-1),roll(self.rng,src.." hit"))
  if landed and def.dot and def.period and def.dur then
   periodic(self,r,def.period,def.period,math.floor(def.dur/def.period),def.dot)
  end
  return
 end
 self.relic=true
 if def.custom=="medallion" then
  self.medallion=40;self.flatPhysical=self.flatPhysical+40
  self:schedule(self.t+def.dur,function(it) it.flatPhysical=it.flatPhysical-it.medallion;it.medallion=nil end)
 else
  self.badge=0
  self:schedule(self.t+def.dur,function(it)
   it.buffArmorPen=it.buffArmorPen-it.badge*200
   it.badge=nil;it.armorCacheKey=nil
  end)
 end
end

-- Only one cloud can be active. It cannot proc other effects or change the rotation.
-- Each pulse rolls hit at its own time. Base rogue spell crit is zero for this spell.
-- The other targets share a second stream: reinforcements never shift the rolls of the main one.
function I:pulseCloud(limit)
 local cloud=self.cloud
 local r=cloud.record
 while cloud.at<=limit do
  for j=1,E.Targets(self.c.encounter,cloud.at) do
  if roll(self.rng,j==1 and "cloud" or "cloud adds")<self:spellMiss() then r.miss=r.miss+1
  else r.ticks=r.ticks+1;r.dmg=r.dmg+cloud.damage end
  end
  cloud.left=cloud.left-1
  if cloud.left==0 then self.cloud=nil;return end
  cloud.at=snap(cloud.at+cloud.period)
 end
end

magic=function(it,r,base,u,always,noCrit)
 local outcome=it:rollSpell(u,always,not noCrit)
 r[outcome]=r[outcome]+1
 if outcome=="miss" then return false end
 r.dmg=r.dmg+base*it.c.magicTaken*(outcome=="crits" and 1.5 or 1)
 return true
end
function I:extraSpell(name,base,u)
 local r=record(self,name);r.casts=r.casts+1
 magic(self,r,base,u)
end
function I:extraHits(hand,special)
 local c,t=self.c,self.t
 if self.medallion and self.medallion>0 then self.medallion=self.medallion-2;self.flatPhysical=self.flatPhysical-2 end
 if self.badge and self.badge<6 and roll(self.rng,"badge "..hand)<(hand=="mh" and c.mh or c.oh).speed/6 then
  self.badge=self.badge+1;self.buffArmorPen=self.buffArmorPen+200;self.armorCacheKey=nil
 end
 if c.grave and roll(self.rng,"grave")<.2 and (self.graveReady or 0)<=t then
  self.graveReady=t+15
  local r=record(self,"Touch of the Grave")
  r.hits=r.hits+1;r.casts=r.casts+1;r.dmg=r.dmg+c.grave
 end
 if c.flame and hand=="mh" and not special then self:extraSpell("Flametongue Totem",13.63*c.mh.speed,roll(self.rng,"flametongue")) end
 local id=c.oil[hand]
 local bonus=c.sp+(self.bonusSP or 0)+(self.spUntil and self.spUntil>t and self.potionSP or 0)
 local u=(id==3824 or id==3829) and roll(self.rng,"oil "..hand)
 if id==3824 and u<.15 and (self.shadowReady or 0)<=t then
  self.shadowReady=t+10
  self:extraSpell("Shadow Oil",52.5+roll(self.rng,"oil damage")*8+.56*bonus,u/.15)
  if self.unstable then self:spellStacks("unstable",-1) end
 elseif id==3829 and u<.1 then
  self:extraSpell("Frost Oil",33.8+roll(self.rng,"oil damage")*4+.269*bonus,u/.1)
  if self.unstable then self:spellStacks("unstable",-1) end
 end
end
periodic=function(it,r,delay,period,n,base,spread,src)
 it:schedule(it.t+delay,function(obj,ev)
  r.ticks=r.ticks+1
  r.dmg=r.dmg+base*obj.c.magicTaken*(spread and 1+spread*(roll(obj.rng,src)-.5) or 1)
  n=n-1
  if n>0 then ev.t=snap(obj.t+period) end
 end)
end
function I:drink(r)
 local c=self.c
 if c.potionID==250951 then
  periodic(self,r,1.5,1,12,33,.10,"potion tick")
 elseif c.potionID==250953 then
  magic(self,r,280,roll(self.rng,"potion"),true);periodic(self,r,2,2,4,35)
 elseif c.potion.damage then magic(self,r,c.potion.damage,roll(self.rng,"potion"))
 elseif c.potion.stats.sp then
  self.spUntil=self.t+(c.potion.duration or 30);self.potionSP=c.potion.stats.sp
 end
end
function I:extraCooldowns()
 local t,c=self.t,self.c
 if c.juju and (self.jujuReady or 0)<=t then
  self.jujuReady=t+60;self.jujuUntil=t+20
  self:buff("juju",{haste=3},20,1)
  local r=record(self,"Juju Flurry");r.casts=r.casts+1
 end
 if c.immolation and (self.oilReady or 0)<=t then
  self.oilReady=t+15
  local r=record(self,"Oil of Immolation");r.casts=r.casts+1
  periodic(self,r,3,3,5,50)
 end
 local bomb=c.bomb
 if bomb and (self.bombReady or 0)<=t and (not bomb.cast or self.gcdUntil<=t) then
  local r=record(self,bomb.name);r.casts=r.casts+1
  self.bombReady=t+(bomb.cast or 0)+(bomb.cd or 60)
  local function impact(it) for j=1,E.Targets(c.encounter,it.t) do
   local src=j==1 and "bomb" or "bomb adds"
   magic(it,r,bomb.damage*(1+(bomb.spread or 0)*(roll(it.rng,src.." damage")-.5)),roll(it.rng,src))
  end end
  if bomb.cast then self.gcdUntil=snap(t+bomb.cast);self:schedule(self.gcdUntil,impact);return true end
  impact(self)
 end
end

-- The Forever data gives 120 strength and 20 s but no rate. Never infer one.
DeltaSimItems.enchants[7940]={name="Grand Crusader",procs={{spell=1231124,hears="weapon",rateKey="e7940",label="Grand Crusader",perHand=true,kind="buff",stats={str=120},dur=20}}}
DeltaSimItems.enchants[7942]={name="Grand Sorcerer",procs={}}
DeltaSimItems.enchants[7210]={name="Dismantle",procs={}}

function I:holyGloves()
 local u=roll(self.rng,"holy gloves")
 if u>=.15 or self.t<(self.gloveReady or 0) then return end
 self.gloveReady=self.t+20
 local r=record(self,"Gloves of Holy Might");r.casts=r.casts+1
 local outcome=self:rollSpecial(u/.15,self.c.mhTable,0,true,true)
 r[outcome]=r[outcome]+1
 if outcome~="miss" then
  r.dmg=r.dmg+112*(.9+.2*roll(self.rng,"gloves damage"))*(outcome=="crits" and 2 or 1)*(self.c.mob==8 and 3 or 1)*self.c.magicTaken
 end
end
-- Instant poison and the initial application of Deadly Poison are harmful spell hits.
-- Do not feed periodic damage or a proc's own triggered damage back into this listener.
function I:poisonHit()
 local c,t=self.c,self.t
 if self.delivery then self:deliveryHit() end
 if self.ascend then self:spellStacks("ascend",1) end
 if c.holyGloves then self:holyGloves() end
 if c.grandSorcerer and roll(self.rng,"sorcerer")<.07 and (self.sorcReady or 0)<=t then
  self.sorcReady=t+.1
  self:buff("sorcerer",{sp=70},20,1,"Grand Sorcerer")
 end
 if c.cenarius and roll(self.rng,"cenarius")<.05 then self:buff("cenarius",{sp=132},10,1,"Wrath of Cenarius") end
 if c.emblem and roll(self.rng,"emblem")<.08 then self:buff("emblem",{sp=c.mob==3 and 70 or 35},10,1,"Draconic Infused Emblem") end
 local u=c.dismantle and roll(self.rng,"dismantle")
 if u and u<.3 and (self.dismantleReady or 0)<=t then
  self.dismantleReady=t+12
  self:extraSpell("Dismantle",60+roll(self.rng,"dismantle damage")*30,u/.3)
 end
 if c.spellProcs then
  for _,pr in ipairs(c.spellProcs) do
   -- The charged eye also reacts to damaging poison impacts, unlike melee-only effects.
   local v=roll(self.rng,pr.id.." poison")
   if v<pr.spellChance and t>=(self.procReady[pr.index] or 0) then
    self.procReady[pr.index]=t+pr.icd;self:fireProc(pr,"mh",v/pr.spellChance)
   end
  end
 end
end

-- Approximate guardians at five yards. Timers and creature damage use the
-- measurements in sim/common/forever/item_guardians.go and its per-item files.
-- Each loop of a creature reads one stream: every pass uses the same number of rolls.
function I:summon(id,duration,r)
 local start,stop=self.t,self.t+duration
 local c,rng=self.c,self.rng
 local function hit() return roll(rng,id.." hit") end
 local function skill() return roll(rng,id.." skill") end
 local function burst() return roll(rng,id.." burst") end
 local function loop(first,step)
  self:schedule(start+first,function(it,ev)
   if it.t>stop then return end
   local wait=step(it)
   if wait and it.t+wait<=stop then ev.t=snap(it.t+wait) end
  end)
 end
 local function landed(amount,u,spell)
  if u<(spell and c.spellMissBase or .05+.015*(c.targetLevel-60)) then r.miss=r.miss+1;return end
  r.hits=r.hits+1
  if spell then r.dmg=r.dmg+amount*c.magicTaken
  else
   local armor=math.max(0,c.targetArmor-c.armorReduction-c.minorArmor-(c.sunder and 2250 or c.majorArmor))
   r.dmg=r.dmg+amount*5500/(5500+armor)
  end
  return true
 end
 if id==6251 then
  loop(1+skill()*.8,function()
   r.hits=r.hits+1
   r.dmg=r.dmg+112*(.76+.48*skill())*(c.mob==8 and 2 or 1)*c.magicTaken
   return 1.6+.04*skill()
  end)
 elseif id==13166 then
  loop(skill()*15,function(it) it:buff("squawk",{haste=5},240,1,"Battle Squawk") end)
  loop(.1,function() landed(1,hit());return 2 end)
 elseif id==17490 then
  loop(.1,function() landed(2*72.543495*(.86+.28*hit()),hit());return 2 end)
 elseif id==13049 then
  loop(3+1.8*skill(),function() landed(4.38523*68.327675*(1+.293*(skill()-.5)),skill(),true);return 3.2+skill()*3.3 end)
  loop(.1,function() landed(2*.73*68.327675*(.86+.28*hit())*(.01+.17*hit()),hit());return 4 end)
 elseif id==19804 then
  local stacks,busy=0,0
  loop(.1,function(it) if it.t<busy then return busy-it.t end;landed(115,hit());return 2 end)
  loop(6+18*skill(),function(it)
   busy=it.t+2.2
   it:schedule(busy,function(actor)
    if actor.t<=stop and landed((60+stacks*60)*(.95+skill()*.1),skill(),true) then stacks=math.min(5,stacks+1) end
   end)
   return 9.2+13*skill()
  end)
  loop(2+63*burst(),function(it)
   if it.t<busy then return busy-it.t end
   busy=it.t+1.7
   it:schedule(busy,function(actor) if actor.t<=stop then landed(300+60*stacks,burst(),true) end end)
   return 41.7+20*burst()
  end)
 end
end
