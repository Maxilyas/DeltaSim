-- Event clock and combat table used by the two mana classes.
-- Keep E.Run's seeded trials, paired deltas, incremental cache and frame budget.
local class=DeltaSimClasses.active
local D=class and class.combat
if not D then return end
local E,I=DeltaSimEngine,DeltaSimItems
local F={};F.__index=F
function F:targets() return E.Targets(self.p.target,self.t) end
D.fight=F
local roll,min,max,floor=E.roll,math.min,math.max,math.floor
function F:at(key,when,fn)
 local e=self.events[key]
 if not e then e={};self.events[key]=e;self.list[#self.list+1]=e end
 e.time=max(self.t,when);e.fn=fn
 if self.held and self.held[key] then e.direct=true end
end
function F:record(key)
 local r=self.log[key]
 if not r then r={casts=0,miss=0,dodge=0,hits=0,crits=0,glance=0,ticks=0,dmg=0};self.log[key]=r end
 return r
end
function F:spend(amount)
 if self.mana<amount then return false end
 self.mana=self.mana-amount
 if amount>0 then self.lastSpent=self.t;if self.onCast then self:onCast(amount) end end
 return true
end
function F:manaGain(amount)
 self.mana=min(self.p.mana,self.mana+amount)
end
-- src names the stream of the attack: every technique, hand and extra attack has its own (Engine.lua).
function F:weapon(w,src,speed,extra)
 return (w.min+roll(self.rng,src.." damage")*(w.max-w.min)+(self.ap+(extra or 0))*(speed or w.speed)/14)/(self.active.juju and 1.03 or 1)
end
function F:armor()
 local p,t=self.p,self.t
 local a=p.target
 local major=a.exposeArmor and 2250 or 0
 if a.sunder then major=max(major,450*min(5,1+floor(t/1.5))) end
 local minor=max(a.faerieFire and 505 or 0,a.curseOfRecklessness and 505 or 0)
 for _,v in pairs(self.armorEffects) do
  if v.expires>t then
   if v.category=="minor" then minor=max(minor,v.total) else major=major+v.total end
  end
 end
 local armor=max(0,(a.armor or 3731)-major-minor-(a.armorReduction or 0)-p.armorPen-self.arp)
 return max(.25,5500/(5500+armor))
end
-- 'tick' already landed on application. 'pulse' checks spell hit every tick.
-- u: the roll that decides the outcome, when something else has drawn it: a stream of its own for one source
-- among several with this name, or what is left of the roll that triggered an effect.
function F:hit(name,amount,mode,school,extra,critMult,missMod,u)
 local p=self.p
 local r=self:record(name)
 local periodic=mode=="tick" or mode=="pulse" or mode=="bleed" or mode=="petTick"
 if periodic then r.ticks=r.ticks+1 else r.casts=r.casts+1 end
 if mode=="bleed" then r.dmg=r.dmg+amount;return amount,false end
 local off=mode=="oh" or mode=="ohSpecial"
 local pet=mode=="pet" or mode=="petSkill" or mode=="petSpell" or mode=="petTick"
 local white=mode=="white" or mode=="oh" or mode=="pet"
 local shot=mode=="shot"
 local magic=mode=="petSpell" or mode=="spell" or mode=="pulse" or mode=="tick"
 local weapon=shot and p.bow or off and p.oh or p.mh
 local diff=self.diff
 local skill=not pet and weapon and weapon.skill or 0
 local gap=diff*5-skill
 local miss,dodge,crit=0,0,0
 if mode=="petSpell" or mode=="petTick" then
  miss=mode=="petTick" and 0 or max(0,(diff>=3 and 17 or 4+diff)-p.rangedHit*17/8);crit=2*(p.talents.ferocity or 0)
 elseif magic then
  miss=mode=="tick" and 0 or max(0,(diff>=3 and 17 or 4+diff)+(missMod or 0)-p.spellHit-self.hitBuff-self.sh-(school=="Holy" and ((p.stats.holyHit or 0)+4*(p.talents.divinePrecision or 0)) or 0))
  crit=p.spellCrit+self.crit
 elseif mode=="critOnly" then crit=p.crit+self.crit-diff-(diff==3 and 1.8 or 0)
 elseif mode~="always" then
  local h=(shot or pet) and p.rangedHit or p.hit
  miss=max(0,5+gap*(gap>10 and .2 or .1)+(white and p.oh and not pet and 19 or 0)-h-self.hitBuff)
  if not shot and mode~="undodgeable" then dodge=max(0,5+.1*gap-p.expertise-self.exp) end
  crit=(pet and self.petCrit or shot and p.rangedCrit or p.crit)+self.crit-diff-(diff==3 and 1.8 or 0)
 end
 if mode=="spell" and self.unstable and not self.castingProc then self:spellStacks("unstable",-1) end
 -- One draw decides everything: misses and dodges take the bottom, critical strikes the top.
 u=(u or roll(self.rng,name))*100
 if u<miss then r.miss=r.miss+1;return 0,false end
 if u<miss+dodge then r.dodge=r.dodge+1;return 0,false end
 -- WoWSims calcDamageInternal: the target flat bonus follows the attacker's
 -- modifiers and precedes armor, glancing blows and critical strikes.
 local physical=not school or school=="Physical"
 if physical and not periodic and not pet then amount=amount+self.phys end
 if not pet then
  if self.multiplier then amount=amount*self:multiplier(school,mode) end
  if self.vsMob then amount=amount*1.05 end
 end
 if physical and not periodic and p.target.giftOfArthas then amount=amount+8 end
 local glance=white and (10+10*diff) or 0
 local critical=false
 if u<miss+dodge+glance then
  r.glance=r.glance+1
  local lo=max(.01,min(.91,1.3-.05*gap))
  amount=amount*(lo+roll(self.rng,name.." glance")*(min(.99,1.2-.03*gap)-lo))
 else
  -- A white crit is a share of all swings, any other crit a share of what lands.
  critical=u>=100-(white and 1 or 1-(miss+dodge)/100)*(crit+(extra or 0))
  if critical then
   amount=amount*(critMult or (magic and 1.5 or 2));r.crits=r.crits+1
  else r.hits=r.hits+1 end
 end
 if physical then
  amount=amount*self:armor()
 else -- Spell 1311680 uses mask 126, including Holy.
  amount=amount*(p.target.curseOfElements and 1.10 or 1)
 end
 r.dmg=r.dmg+amount
 if not pet and not periodic and not self.castingProc then
  if self.delivery then self:deliveryHit() end
  if self.ascend and not white then self:spellStacks("ascend",1) end
 end
 if mode=="spell" and self.c.spellProcs and not self.castingProc then
  self.castingProc=true;self:proc("spell",false,true);self.castingProc=nil
 end
 if critical and p.talents.resourcefulness and (mode=="special" or mode=="shot" and name~="Auto Shot") and roll(self.rng,"resourcefulness")<.5*p.talents.resourcefulness then self.resource=self.t+30 end
 if critical and self.onCrit and not pet and not periodic then self:onCrit(school,mode) end
 return amount,critical
end
function F:dot(key,count,interval,fn,travel)
 local function pulse(self)
  fn(self)
  count=count-1
  if count>0 then self:at(key,self.t+interval,pulse) end
 end
 self:at(key,self.t+interval+(travel or 0),pulse)
end
local function buff(self,stats,n)
 local p=self.p
 local str=(stats.str or 0)*p.primaryMult*(1+.02*(p.talents.divineStrength or 0))
 local agi=(stats.agi or 0)*p.primaryMult*(1+.03*(p.talents.lightningReflexes or 0))
 self.ap=self.ap+n*((stats.ap or 0)+(D.hunter and str+agi or 2*str))
 self.rap=self.rap+n*((stats.rap or stats.ap or 0)+2*agi)
 self.sp=self.sp+n*(stats.sp or 0)
 self.crit=self.crit+n*((stats.crit or 0)+(stats.cr or 0)/14+agi*(D.hunter and .0189 or .0506))
 self.arp=self.arp+n*(stats.arp or 0)
 self.exp=self.exp+n*(stats.exp or 0)
 self.hitBuff=self.hitBuff+n*(stats.hit or 0)
 self.phys=self.phys+n*(stats.phys or 0)
 self.sh=self.sh+n*(stats.spellHit or 0)
 self.speed=self.speed*(1+(stats.haste or 0)/100+(stats.speed or 0)/100)^n
end
function F:aura(id,stats,duration)
 if not self.active[id] then buff(self,stats,1);self.active[id]=true end
 self:at(id,self.t+duration,function(f) buff(f,stats,-1);f.active[id]=nil end)
end
function F:spellStacks(key,change)
 local aura=self[key]
 local count=max(0,min(aura.limit,aura.count+change))
 self.sp=self.sp+(count-aura.count)*aura.step
 aura.count=count
end
function F:deliveryHit()
 local mark=self.delivery
 if self.t>=mark.expires then self.delivery=nil;return end
 mark.left=mark.left-1
 if mark.left>0 then return end
 self.delivery=nil
 local distance=self.dist or (D.hunter and not self.melee and 25 or 5)
 self:at("delivery",self.t+max(mark.def.travel,distance/10),function(s)
  s.castingProc=true
  s:hit(mark.name,mark.def.damage,"spell","Fire",-200)
  s.castingProc=nil
  s:record(mark.name).casts=s:record(mark.name).casts-1
 end)
end
-- weaponOnly: the hit is itself a proc (Seal of Righteousness). Only the weapon's own "Chance on hit"
-- effects, enchant and oil roll on it; talents, trinkets and Windfury Totem do not hear it.
function F:proc(hand,white,chain,weaponOnly)
 local w=self.p[hand] or {speed=1.5}
 local key=hand..(white and "White" or "Special")
 local src=" "..hand
 local rng=self.rng
 for _,q in ipairs(self.c.procs) do
  local a=q.def
  local h=a.hears
  local hears=(h=="weapon" and hand==q.hand) or not weaponOnly and ((h=="spell" and hand=="spell") or (h=="both" and hand~="spell") or type(h)=="table" and (h[key] or hand=="bow" and a.kind=="damage" and h.mhSpecial))
  if h=="rangedAuto" then hears=hand=="bow" and white end
  if a.meleeOnly and hand=="bow" then hears=false end
  if a.onlyFamily and a.onlyFamily~=self.p.target.family or a.mob and a.mob~=self.p.target.mob then hears=false end
  -- Read the roll before the internal cooldown: hit k has the same luck in both profiles.
  local u,chance=hears and roll(rng,q.id..src),a.chance or q.ppm*w.speed/60
  if hears and u<chance and self.t>=(self.ready[q] or 0) then
   self.ready[q]=self.t+(a.icd or 0)
   -- Below its chance p, a roll over p is uniform again: it decides the outcome of the effect, so that one
   -- more or one less trigger never shifts the outcomes of the others.
   u=u/chance
   if a.kind=="damage" and (not a.enemyChance or u<a.enemyChance) then
    if a.enemyChance then u=u/a.enemyChance end
    local base=(a.min or 0)+roll(rng,q.id.." damage")*((a.max or a.min or 0)-(a.min or 0))
    if a.family and a.family==self.p.target.family then base=base*a.multiplier end
    local layers=a.torture and (self.tortureEnd or 0)>self.t and self.tortureStacks or 0
    local was=self.castingProc
    self.castingProc=true
    local hit=self:hit(q.name,base+layers,a.alwaysHits and "always" or a.magic and "spell" or "special",a.school or (a.magic and "Fire"),a.canCrit and 0 or -200,nil,nil,u)
    self.castingProc=was
    if a.torture and hit>0 then self.tortureStacks=min(a.stacks,1+layers);self.tortureEnd=self.t+a.dur end
    if a.dot and (hit>0 or a.min==0) and a.dot.period and a.dot.tick and a.dot.dur then
     local d=a.dot
     -- Item damage over time rolls a crit on every tick (Periodic Can Crit), with three exceptions.
     local still=E.noTickCrit[a.spell]
     self:dot(q,floor(d.dur/d.period),d.period,function(f)
      if a.school=="Physical" then
       local crit=not still and roll(f.rng,q.id.." tick")*100<f.p.crit+f.crit-f.diff-(f.diff==3 and 1.8 or 0)
       f:hit(q.name,d.tick*(crit and 2 or 1),"bleed",a.school)
      else f:hit(q.name,d.tick,"tick",a.school,still and -200 or 0,nil,nil,roll(f.rng,q.id.." tick")) end
     end)
    end
   elseif a.kind=="armor" then
    local v=self.armorEffects[a.spell] or {category=a.category,expires=0,total=0}
    v.total=min(a.amount*(a.stacks or 1),a.amount+(v.expires>self.t and v.total or 0))
    v.expires=self.t+a.dur;self.armorEffects[a.spell]=v
   elseif a.kind=="mana" then self:manaGain(a.amount*(self.p.target.family==4 and 3 or 1))
   elseif a.kind=="buff" then self:aura(q,a.versusDemon and self.p.target.mob==2 and {ap=120} or a.stats,a.dur)
   elseif a.kind=="extra" and not chain and self.extra then
    for i=1,(a.count or 1) do self:extra(q.name,0,i==1 and u or nil) end
   end
  end
 end
 if hand=="mh" or hand=="oh" then
  local oil=self.p.stones[hand=="mh" and 16 or 17]
  local u=(oil==3824 or oil==3829) and roll(rng,"oil"..src)
  if oil==3824 and u<.15 and (self.shadowReady or 0)<=self.t then
   self.shadowReady=self.t+10;self:hit("Shadow Oil",52.5+roll(rng,"oil damage")*8+.56*self.p.sp,"spell","Shadow",nil,nil,nil,u/.15)
  elseif oil==3829 and u<.10 then self:hit("Frost Oil",33.8+roll(rng,"oil damage")*4+.269*self.p.sp,"spell","Frost",nil,nil,nil,u/.10) end
  if self.p.buffs.flametongueTotem and hand=="mh" and white then self:hit("Flametongue Totem",13.63*w.speed,"spell","Fire") end
  u=self.p.consumes[12217] and not weaponOnly and roll(rng,"chili")
  if u and u<.05 then self:hit("Dragonbreath Chili",60+self.p.sp,"spell","Fire",nil,nil,nil,u/.05) end
 end
 local u=hand=="mh" and not chain and not weaponOnly and self.extra and self.p.buffs.windfuryTotem and roll(rng,"wind")
 if u and u<.20 and (self.wfReady or 0)<=self.t then
  self.wfReady=self.t+.1
  self:extra("Windfury",246,u/.20)
 end
end
function E.Prepare(p)
 local c={profile=p,procs={},uses={},effects={}}
 local copies={}
 local function effect(data,slot,id)
  if not data then return end
  local use=data.onUse
  if data.manaPotion then c.manaPotion=data.manaPotion end
  if use and (use.stats and use.dur or use.damage and use.custom or use.step or use.observed and p.rates["summon"..use.observed]) then
   c.uses[#c.uses+1]={id=id,def=use,name=data.name or use.label or ("#"..use.spell)};c.effects[#c.effects+1]=use.label or data.name
  end
  for _,a in ipairs(data.procs or {}) do
   local ppm=a.ppm or (a.rateKey and p.rates[a.rateKey]) or 0
   if (ppm>0 or a.chance) and ((a.kind=="damage" and (a.min or a.dot)) or a.kind=="mana" or (a.kind=="buff" and a.stats and a.dur) or a.kind=="extra" or a.kind=="armor") then
    if a.hears=="spell" then c.spellProcs=true end
    local name=a.label or data.name or ("#"..a.spell)
    local hand=slot==18 and "bow" or slot==17 and "oh" or "mh"
    -- The streams follow the effect and the hand that holds it, wherever the piece stands in this list.
    local id=tostring(a.spell or name)..(a.hears=="weapon" and hand or "")
    copies[id]=(copies[id] or 0)+1
    if copies[id]>1 then id=id.."#"..copies[id] end
    c.procs[#c.procs+1]={def=a,ppm=ppm,hand=hand,name=name,id=id}
    c.effects[#c.effects+1]=name
   end
  end
 end
 for _,s in ipairs(DeltaSimProfiles.slots) do
  effect(I.items[p.equipment[s]],s,p.equipment[s]);effect(I.enchants[p.ench[s]],s)
 end
 if DeltaSimUseOrder then DeltaSimUseOrder.sort(c.uses) end
 return c
end
local function activate(f,entry,start)
 local a,name=entry.def,entry.name
 local function use(self)
  if a.observed then
   local r=self:record(name);r.casts=r.casts+1
   r.dmg=r.dmg+self.p.rates["summon"..a.observed]*min(1,(self.duration-self.t)/a.dur)
  elseif a.custom=="delivery" then
   local r=self:record(name);r.casts=r.casts+1
   local divisor=self.p.target.snowy and 2 or 1
   local low,high=floor(a.low/divisor),floor(a.high/divisor)
   self.delivery={name=name,def=a,left=low+floor(roll(self.rng,name.." count")*(high-low+1)),expires=self.t+a.dur}
  elseif a.step then
   local r=self:record(name);r.casts=r.casts+1
   local key=a.custom
   self[key]={count=0,limit=a.limit,step=a.step}
   if key=="unstable" then self:spellStacks(key,a.limit) end
   self:at(a,self.t+a.dur,function(s) s:spellStacks(key,-a.limit);s[key]=nil end)
  elseif a.stats then self:aura(a,a.stats,a.dur)
  elseif a.custom=="eranikus" or a.custom=="periodic" then
   local key=name
   local base=a.damage*(a.family and a.family==self.p.target.family and a.multiplier or 1)
   self:record(key).casts=self:record(key).casts+1
   self:dot(a,a.ticks,a.period,function(s) for i=1,s:targets() do s:hit(key,base,"pulse","Nature",-200,nil,nil,roll(s.rng,i>1 and key.." adds" or key)) end end)
  elseif a.custom=="damage" then
   local hit=self:hit(name,a.damage+(a.width or 0)*(2*roll(self.rng,name.." damage")-1),"spell","Fire")
   if hit>0 and a.dot and a.period and a.dur then self:dot(a,floor(a.dur/a.period),a.period,function(s) s:hit(name,a.dot,"tick","Fire",-200,nil,nil,roll(s.rng,name.." tick")) end) end
  end
  if a.cd and a.cd>0 then self:at(use,self.t+a.cd,use) end
 end
 f:at(use,start,use)
end
function E.RunIteration(c)
 local p=c.profile
 local rng=c.rng
 local n=p.duration+(p.durationVariation>0 and (roll(rng,"duration")*2-1)*p.durationVariation or 0)
 local f=setmetatable({c=c,rng=rng,p=p,T=p.talents,O=p.options,t=0,duration=n,log={duration=n},events={},list={},active={},ready={},armorEffects={},phys=p.stats.phys or 0,sh=0,
  mana=p.mana,lastSpent=-10,ap=p.ap,rap=p.rap,sp=p.sp,arp=0,hitBuff=0,exp=0,crit=0,speed=1,
  diff=max(0,min(3,(p.target.level or 63)-60)),vsMob=p.race=="Troll" and p.target.mob==1},F)
 local start=D.hunter and 5 or 0
 for _,a in ipairs(c.uses) do activate(f,a,start);start=start+(a.def.categoryCd or 0) end
 if p.potion then
  local a=p.potion
  local function drink(self)
   local mana=D.potions[p.potionID]
   if mana then
    if self.mana>p.mana-mana[1] then self:at("potion",self.t+2,drink);return end
    self:manaGain((mana[1]+roll(rng,"mana potion")*(mana[2]-mana[1]))*(1+(c.manaPotion or 0)))
   elseif p.potionID==250951 then
    self:dot(a,12,1,function(s) s:hit(a.name,33,"tick","Nature",-200) end)
   elseif a.damage then self:hit(a.name,a.damage,"spell","Fire")
   elseif a.stats then self:aura(a,a.stats,a.duration or 30) end
   self:at("potion",self.t+max(1,a.cd or 120),drink)
  end
  f:at("potion",0,drink)
 end
 if p.bomb and p.bomb.damage then
  local function bomb(self)
   local a=p.bomb
   for i=1,self:targets() do
    -- The other targets share a second stream: reinforcements never shift the rolls of the main one.
    local src=i>1 and a.name.." adds" or a.name
    self:hit(a.name,a.damage*(1+(a.spread or 0)*(roll(rng,src.." damage")-.5)),"spell","Fire",nil,nil,nil,roll(rng,src))
   end
   self:at("bomb",self.t+max(1,a.cd or 60)+(a.cast or 0),bomb)
  end
  f:at("bomb",p.bomb.cast or 0,bomb)
 end
 if p.juju then
  local function juju(self) self:aura("juju",{speed=3},20);self:at(juju,self.t+60,juju) end
  f:at(juju,0,juju)
 end
 if p.consumes[8956] then f:dot("oil",floor(n/3),3,function(s) for i=1,s:targets() do s:hit("Oil of Immolation",50,"tick","Fire",-200,nil,nil,i>1 and roll(rng,"Oil of Immolation adds") or nil) end end) end
 D.start(f)
 local steps,lastTick=0,0
 local pause=p.target.pauseAt
 local held=pause and {cast=true,shoot=true,main=true,swing=true,off=true,action=true,execute=true}
 f.held=held
 if held then for key in pairs(held) do if f.events[key] then f.events[key].direct=true end end end
 while true do
  local event,at=nil,n+.000001
  for j=1,#f.list do
   local e=f.list[j]
   if e.time<at then at=e.time;event=e end
  end
  if not event then break end
  -- Credit only full 100 ms ticks, splitting the five-second rule at its boundary.
  local tick=floor(at*10+1e-7)*.1
  local regen=max(0,tick-max(lastTick,f.lastSpent+5,f.channelEnd or 0))
  local share=min(1,(f.castingRegen or 0)+(f.resource and f.resource>f.t and .5 or 0)+(f.recuperate and f.recuperate>f.t and f.t>=(f.recuperateFrom or 0) and .25*(f.T.rapidRecuperation or 0) or 0))
  local spirit=min(p.spirit,50)/4+max(0,p.spirit-50)/8
  local elapsed=tick-lastTick
  f:manaGain(elapsed*p.mp5/5+(regen+(elapsed-regen)*share)*spirit)
  lastTick=tick
  f.t=at;event.time=math.huge
  local back=event.direct and E.ReturnAt(p.target,at)
  if back then event.time=back
  else
   event.fn(f)
   if f.pendingCrit then
    f.stacks=min(5,(f.t>=f.vengeanceUntil and 0 or f.stacks)+f.pendingCrit)
    f.vengeanceUntil=f.t+30;f.pendingCrit=nil
   end
  end
  steps=steps+1
  if steps%16==0 and c.yieldFrame then c.yieldFrame() end
  if steps>500+150*n then error("Boucle de combat interrompue") end
 end
 return f.log
end
