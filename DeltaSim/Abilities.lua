-- Rogue abilities and APL execution, level 60, single target from behind.
local E,D=DeltaSimEngine,DeltaSimData
local I,record,roll,snap=E.Iter,E.record,E.roll,E.snap
local min,max=math.min,math.max
local finish={[11198]=true,[11275]=true,[1325758]=true,[11300]=true,[6774]=true}
local discounted={[11281]=true,[11294]=true,[16511]=true,[14278]=true,[1241584]=true,[11300]=true,[1325758]=true}
local function count(it,name)
 local r=record(it,name);r.casts=r.casts+1;return r
end
function E.setupAbilities(c,p,val)
 local T,o=p.talents or {},p.options or {}
 local function v(k,i) return val(k,i or 1,T[k]) end
 c.talents=T;c.primaryMult=p.primaryMult or 1
 c.evisCP=o.evisCP;c.ruptureMode=o.ruptureMode
 c.backstab=o.backstab;c.stealth=o.stealth;c.ambush=o.ambush;c.expose=o.expose;c.prioSlice=o.prioSlice
 c.ambushVanish=o.ambushVanish;c.ambushGhost=o.ambushGhost
 c.hemo=T.Hemorrhage;c.ghost=T.GhostlyStrike;c.mark=T.DeathMark;c.premed=T.Premeditation
 c.boot=v("BootKnife")/100;c.initiative=v("Initiative")/100;c.opportunity=1+v("Opportunity")/100
 c.armorIgnore=c.armorIgnore+v("SerratedBlades")/100
 c.rupMult=1+v("SerratedBlades",2)/100
 c.rupExtra=v("BloodSplatter")/1000
 c.garroteDur=(c.garroteDur or 0)+v("BloodSplatter",2)/1000
 c.garroteCost=c.garroteCost+v("DirtyDeeds")
 c.vanishCD=c.vanishCD+v("Elusiveness")/1000
 c.markMult=1+v("CoupDeGrace",2)/100
 c.bsRank=o.backstabRank9 and 9 or 8
 c.bsCrit=v("PuncturingWounds");c.bsCP=v("PuncturingWounds",2)/100;c.mutiCrit=v("PuncturingWounds",3)
 c.ambushCrit=v("ImprovedAmbush")
 c.maxEnergy=c.maxEnergy*(p.race=="Gnome" and 1.05 or 1)
 c.wind=p.buffs and p.buffs.windfuryTotem
 c.chili=p.consumes and p.consumes[12217]
 c.potion=p.potion
 E.prepareExtras(c,p)
 c.tea=p.consumes and p.consumes[7676]
 local dagger=c.mh.type=="Dagger"
 c.known={[13877]=c.hasBF,[13750]=c.hasAR,[20572]=c.bloodFury,[14177]=c.hasCB,[1259799]=p.race=="NightElf",[1259812]=p.race=="Gnome",
  [1329549]=c.shankRank>0,[14183]=c.premed,[14278]=c.ghost,[14185]=T.Preparation,[16511]=c.hemo,[1241584]=T.Mutilate,
  [11269]=dagger,[11281]=dagger,[1325758]=c.mark,[11275]=true,[11300]=true,[11294]=true,[6774]=true,[11198]=true,
  [11290]=c.garroteRank>0,[1857]=c.useVanishGarrote,[7676]=c.tea,[-1]=c.potion}
 local R=D.ranks
 c.costs={[11269]=R.Ambush.cost[6],[11290]=c.garroteCost,[11281]=R.Backstab.cost[c.bsRank],[1241584]=R.Mutilate.cost[3],
  [16511]=R.Hemorrhage.cost[1]+v("EfficientStrikes"),[14278]=R.GhostlyStrike.cost[1],[11198]=R.ExposeArmor.cost[5]+v("ImprovedExposeArmor"),
  [1325758]=R.DeathMark.cost[4],[11275]=R.Rupture.cost[6],[11300]=c.evisCost,[11294]=c.ssCost,[6774]=c.sndCost,[13877]=c.bfCost,[1329549]=c.shankCost}
 for _,mod in ipairs(c.mods) do
  for _,spell in ipairs(mod.spells) do
   if spell=="Backstab" and mod.kind=="crit" then c.bsCrit=c.bsCrit+mod.value end
   if mod.kind=="cost" and (spell=="Rupture" or spell=="DeathMark") then
    local id=spell=="Rupture" and 11275 or 1325758
    c.costs[id]=max(0,c.costs[id]+mod.value)
   end
   if spell=="Rupture" and mod.kind=="dot" then c.rupMult=c.rupMult*(1+mod.value/100) end
  end
 end
end
function I:startAbilities()
 self.hemoUntil,self.ghostUntil,self.markUntil,self.ruptureUntil,self.exposeUntil=-1,-1,-1,-1,-1
 self.bootUntil,self.eluneUntil,self.eurekaUntil=-1,-1,-1
 self.markReady,self.ghostReady,self.prepReady,self.premedReady,self.sealReady=0,0,0,0,0
 self.windReady,self.chiliReady,self.teaReady,self.potReady,self.eurekaReady,self.eluneReady=0,0,0,0,0,0
 self.stealth=self.c.stealth
 if self.c.premed then self.premedReady=118;self:addCP(2);count(self,"Premeditation") end
end
function I:price(id)
 local n=self.c.costs[id] or 0
 if self.bootUntil>self.t and finish[id] then n=n-10 end
 if self.poisedUp then n=n-self.c.poisedReduction end
 if self.eurekaUntil>self.t and discounted[id] then n=math.floor(n*.9) end
 return max(0,n)
end
function I:pay(id)
 local n=self:price(id)
 self.energy=self.energy-n;self.poisedUp=false
 if finish[id] then self.bootUntil=-1 end
 return n
end
function I:eureka() return self.eurekaUntil>self.t and 1.1 or 1 end
function I:bleedBonus() return self.hemoUntil>self.t and 1.4 or 1 end
-- Blade Flurry copies one landed melee hit, white or special, onto the next target
-- (talents_combat.go). Identical armor there, no recursion into poisons, combo points
-- or other triggers. Item damage procs and periodic damage are not melee hits.
function I:flurry(dmg)
 if self.bfUntil>self.t and E.Targets(self.c.encounter,self.t)>1 then
  local r=record(self,"Blade Flurry")
  r.hits=r.hits+1;r.dmg=r.dmg+dmg
 end
end
function I:storeMark(dmg,bleed,proc)
 if not bleed and not proc then self:flurry(dmg) end
 if self.markUntil<=self.t then return end
 local cp,c=self.markCP,self.c
 local cap=(156+245*cp+0.04*cp*self:ap())*(1+(c.sheetCrit+self.buffCrit)/100)*c.markMult*1.5
 if self.stored<cap then self.stored=min(cap,self.stored+dmg*.12*cp*c.markMult*(bleed and 2 or 1)) end
end
function I:raidProcs(hand,special,noWind,windOnly,src)
 local c=self.c
 if (c.extra or self.relic) and not windOnly then self:extraHits(hand,special,src) end
 if c.chili and not windOnly and roll(self.rng,"chili "..src)<.05 and self.t>=self.chiliReady then
  self.chiliReady=self.t+10
  local r=count(self,"Dragonbreath Chili")
  -- The breath is a cone: every other target rolls its own hit and crit, on a second stream.
  for j=1,E.Targets(c.encounter,self.t) do
   local result=self:rollSpell(j==1 and "chili" or "chili adds",false,true)
   r[result]=r[result]+1
   if result~="miss" then r.dmg=r.dmg+65*c.magicTaken*(result=="crits" and 1.5 or 1) end
  end
 end
 if c.wind and not noWind and (hand=="mh" or special) and roll(self.rng,"wind "..src)<.20 and self.t>=self.windReady then
  self.windReady=snap(self.t+.1)
  local r=count(self,"Windfury Totem")
  local result=self:rollSpecial(c.mhTable,c.mhCritBonus,nil,nil,"wind")
  r[result]=r[result]+1
  if result=="hits" or result=="crits" then
   local dmg=(self:weaponDamage(c.mh,nil,"wind")+246/14*c.mh.speed+self.flatPhysical)*self:armor()*(result=="crits" and 2 or 1)
   r.dmg=r.dmg+dmg
   -- A main-hand special for Blade Flurry, but Death Mark's store leaves it out (death_mark.go).
   self:flurry(dmg)
   self:afterMeleeLanded("mh",true,nil,"windfury",nil,"extra")
  else self:skip("wind","mh","extra") end
 end
end
function I:seal()
 if self.c.sealFate>0 and roll(self.rng,"seal fate")<self.c.sealFate and self.t>=self.sealReady then
  self:addCP(1);self.sealReady=self.t+.5
 end
end
local names={[11269]="Ambush",[11281]="Backstab",[16511]="Hemorrhage",[14278]="Ghostly Strike",[1241584]="Mutilate",[11290]="Garrote",
 [11275]="Rupture",[1325758]="Death Mark",[11198]="Expose Armor"}
function I:useStrike(id)
 local c,t=self.c,self.t
 local r=count(self,names[id])
 local paid=self:pay(id)
 self.gcdUntil=snap(t+1)
 local ghost,ambush,bs,muti=id==14278,id==11269,id==11281,id==1241584
 if ghost then self.ghostReady=t+20 end
 if id==1325758 then self.markReady=t+10 end
 if ambush or id==11290 then self.ghostUntil=-1 end
 local bonus=c.mhCritBonus+(bs and c.bsCrit or ambush and c.ambushCrit or 0)
 local crittable=not (muti or finish[id] or id==11290)
 local outcome=self:rollSpecial(c.mhTable,bonus+(self.coldBlood and (bs or ambush) and 100 or 0),crittable,ambush or id==11290 or id==1325758,names[id])
 if outcome=="miss" or outcome=="dodge" then
  r[outcome]=r[outcome]+1;self:addEnergy(paid*.8)
  if not muti and not finish[id] then self:skip(names[id],"mh","mhS") end
  return
 end
 if not muti then r[outcome]=r[outcome]+1 end
 if id==11290 then
  self.garroteUntil=snap(t+c.garroteDur);self.garroteNext=snap(t+c.garrotePeriod)
  self:addCP(1)
  if c.initiative>0 and roll(self.rng,"initiative")<c.initiative then self:addCP(1) end
  -- A landed main-hand special in the reference (garrote.go): poisons and weapon procs can follow.
  self:afterMeleeLanded("mh",true,nil,nil,"weapon",names[id])
 elseif finish[id] then
  local cp=self.cp
  self:applyFinisher(cp)
  if id==11275 then
   self.ruptureUntil=snap(t+6+2*cp+c.rupExtra)
   local expires=self.ruptureUntil
   self:schedule(t+2,function(it,ev)
    local e=D.ranks.Rupture.e[1]
    local dmg=(e[6]+e.ppr[6]*cp+it:ap()*.01*min(3,cp)*1.175)*c.rupMult*it:bleedBonus()
    if roll(it.rng,"rupture tick")<it:meleeCrit(c.mhTable,0) then dmg=dmg*2 end
    r.dmg=r.dmg+dmg;r.ticks=r.ticks+1;it:storeMark(dmg,true)
    if snap(it.t+2)<=expires then ev.t=snap(it.t+2) end
   end)
  elseif id==1325758 then
   self.markUntil=snap(t+6);self.markCP=cp;self.stored=0
   self:schedule(t+6,function(it) r.dmg=r.dmg+it.stored;r.ticks=r.ticks+1 end)
  else
   self.exposeUntil=snap(t+30)
   if cp==5 then self:addCP(c.talents.ImprovedExposeArmor or 0) end
  end
  -- Rupture, Expose Armor and Death Mark all land as main-hand specials (rupture.go, death_mark.go).
  -- Death Mark alone carries Suppress Weapon Procs in the spell data.
  self:afterMeleeLanded("mh",true,nil,nil,id==1325758 and "mark" or "weapon",names[id])
 elseif muti then
  self:addCP(2)
  local mult=c.opportunity*(self.dpUntil>t and 1.5 or 1)*self:eureka()
  for k=1,2 do
   local main=k==1
   local w=main and c.mh or c.oh
   local src=main and "mutilate mh" or "mutilate oh"
   local crit=roll(self.rng,src.." hit")<self:meleeCrit(main and c.mhTable or c.ohTable,(main and c.mhCritBonus or c.ohCritBonus)+c.mutiCrit+(self.coldBlood and 100 or 0))
   local base=88+self:weaponDamage(w,1.7,src)*(main and 1 or .5)
   local dmg=(base*mult*(main and 1 or c.ohMult)+self.flatPhysical)*self:armor()
   if crit then dmg=dmg*c.ssCritMult;r.crits=r.crits+1;self:seal() else r.hits=r.hits+1 end
   r.dmg=r.dmg+dmg;self:storeMark(dmg,false);self:afterMeleeLanded(main and "mh" or "oh",true,nil,not main,nil,src)
  end
  self.coldBlood=false
 else
  local dagger=c.mh.type=="Dagger"
  local base=self:weaponDamage(c.mh,c.mhNorm,names[id])
  if bs then
   base=(base+D.ranks.Backstab.e[1][c.bsRank])*1.5*c.opportunity
   if c.bsCP>0 and roll(self.rng,"puncturing")<c.bsCP then self:addCP(1) end
  elseif ambush then
   base=(base+D.ranks.Ambush.e[1][6])*2.5*c.opportunity
   if c.initiative>0 and roll(self.rng,"initiative")<c.initiative then self:addCP(1) end
  elseif ghost then base=base*(dagger and 1.8 or 1.25);self.ghostUntil=snap(t+7)
  else base=base*(dagger and 2.1 or 1.45);self.hemoUntil=snap(t+15) end
  if bs or ambush then self.coldBlood=false end
  local dmg=(base*(ambush and 1 or self:eureka())+self.flatPhysical)*self:armor()
  if outcome=="crits" then dmg=dmg*(ambush and 2 or c.ssCritMult); self:seal() end
  r.dmg=r.dmg+dmg;self:storeMark(dmg,false);self:addCP(1)
  self:afterMeleeLanded("mh",true,nil,ambush,nil,names[id])
 end
end

local ready={[13877]="bfReady",[13750]="arReady",[20572]="bloodFuryReady",[14177]="cbReady",[1259799]="eluneReady",[1259812]="eurekaReady",
 [1329549]="shankReady",[14183]="premedReady",[14278]="ghostReady",[14185]="prepReady",[1325758]="markReady",[1857]="vanishReady",[7676]="teaReady",[-1]="potReady"}
-- WoWSims checks non-reactive major cooldowns (including Thistle Tea) at a GCD-ready look.
local off={[20572]=true,[14177]=true,[1259799]=true,[1259812]=true,[14183]=true,[1857]=true,[-1]=true}
function I:can(id)
 if not self.c.known[id] then return false end
 if self.t<self.gcdUntil and not off[id] then return false end
 if ready[id] and self[ready[id]]>self.t then return false end
 if finish[id] and self.cp<1 then return false end
 if (id==11269 or id==11290) and not self.stealth and self.ghostUntil<=self.t then return false end
 -- Vanish is a major cooldown: the reference presses it at a look with the global cooldown ready, where
 -- a Garrote the Ghostly Strike window allows goes first. Pressed during the global cooldown, it was
 -- spent for nothing and the spare Vanish was missing when a Ghostly Strike was dodged.
 if id==1857 and (self.stealth or self.t<self.gcdUntil) then return false end
 local price=self:price(id)
 if self.energy>=price then return true end
 if price<self.needEnergy then self.needEnergy=price end
 return false
end
function I:sequence(a,b)
 if self:can(a) and self:can(b) then self:cast(a);return self:cast(b) end
end
function I:autoCooldowns()
 local t=self.t
 if self.c.extraCD and self:extraCooldowns() then return true end
 if self.c.berserking and self.berserkReady<=t then self:castBerserking() end
 for i=1,#self.c.onUse do if self:onUseReadyAt(i)<=t then self:useItem(i) end end
 if not self.c.bloodFury and self:cast(13877) then return true end
end
function I:cast(id)
 if not self:can(id) then return false end
 local c,t=self.c,self.t
 if self.stealth and not off[id] and id~=6774 and id~=13877 and id~=13750 and id~=14185 then
  self.stealth=false
  if self.savedMH then
   self.mhNext=max(t,self.savedMH);self.ohNext=max(t,self.savedOH)
   self.savedMH,self.savedOH=nil,nil
  end
 end
 if id==11294 then self:castSS()
 elseif id==1329549 then self:castShank()
 elseif id==11300 then self:castEviscerate()
 elseif id==6774 then self:castSnD()
 elseif id==13877 then self:castBF()
 elseif id==13750 then self:castAR()
 elseif id==20572 then self:castBloodFury()
 elseif id==14177 then self:castColdBlood()
 elseif id==1259799 then self.eluneReady=t+180;self.eluneUntil=t+15;self:buff("elune",{crit=10},15,1);count(self,"Elune's Light")
 elseif id==1259812 then self.eurekaReady=t+120;self.eurekaUntil=t+8;count(self,"Eureka!")
 elseif id==1857 then self.savedMH,self.savedOH=self.mhNext,self.ohNext;self.mhNext,self.ohNext=math.huge,math.huge;self.stealth=true;self.vanishReady=t+c.vanishCD;count(self,"Vanish")
 elseif id==14183 then self:addCP(2);self.premedReady=t+120;count(self,"Premeditation")
 elseif id==14185 then
  self.gcdUntil=snap(t+1);self.prepReady=t+600
  self.cbReady,self.vanishReady,self.premedReady,self.ghostReady,self.shankReady,self.bfReady,self.arReady=0,0,0,0,0,0,0
  count(self,"Preparation")
 elseif id==7676 then self.teaReady=t+300;self:addEnergy(100);count(self,"Thistle Tea")
 elseif id==-1 then
  self.potReady=t+(c.potion.cd or 120);local st=c.potion.stats
  self:buff("potion",{ap=st.ap,agi=st.agi,str=st.str,crit=st.crit,haste=st.speed},c.potion.duration or 30,1)
  self:drink(count(self,c.potion.name))
 else self:useStrike(id) end
 return true
end
-- After an unsuccessful pass the rotation can only change at a time boundary,
-- at a cooldown, or when the next affordable cast/energy condition is reached.
-- Keep APL conditions on their original event grid, including fractional energy.
local huge=math.huge
function I:planWake()
 local t,c,en=self.t,self.c,self.energy
 local at=self.cooldownAt
 local target=self.needEnergy
 if self.gcdUntil>t and at>self.gcdUntil then at=self.gcdUntil end
 if t<1 then at=min(at,1) end
 if t<self.duration-6 then at=min(at,self.duration-6) end
 if c.tea and self.teaReady>t then at=min(at,self.teaReady) end
 if c.tea and t<self.duration-20 then at=min(at,self.duration-20) end
 if c.prioSlice and self.sndUntil-2>t then at=min(at,self.sndUntil-2) end
 if self.sndUntil>t then at=min(at,self.sndUntil) end
 if self.bfUntil>t then at=min(at,self.bfUntil) end
 if self.bootUntil>t then at=min(at,self.bootUntil) end
 if self.ruptureUntil>t then
  at=min(at,self.ruptureUntil)
  if self.ruptureUntil-5>t then at=min(at,self.ruptureUntil-5) end
 end
 if self.markUntil>t then at=min(at,self.markUntil) end
 if self.ghostUntil>t then at=min(at,self.ghostUntil) end
 if self.hemoUntil>t then at=min(at,self.hemoUntil) end
 if c.expose and self.exposeUntil-16>t then at=min(at,self.exposeUntil-16) end
 if self.garroteUntil>t then
  at=min(at,self.garroteUntil)
  if c.ghost or c.tea then
   if self.garroteUntil-5>t then at=min(at,self.garroteUntil-5) end
   if self.garroteUntil-4>t then at=min(at,self.garroteUntil-4) end
  end
 end
 if c.useVanishGarrote and self.vanishReady<=t and not self.stealth then
  local n=self:price(c.ambushVanish and 11269 or 11290)
  if n>en and target>n then target=n end
 end
 if en<75 and target>75 then target=75 end
 if c.hasCB and self.cbReady<=t and self.cp>=4 then
  local n=self:price(11300)
  if n>en and target>n then target=n end
 end
 if self.eluneUntil>t then at=min(at,self.eluneUntil) end
 if c.race=="NightElf" and self.eluneReady>t then at=min(at,self.eluneReady) end
 if c.extraCD then
  if self.oilReady and self.oilReady>t then at=min(at,self.oilReady) end
  if self.jujuReady and self.jujuReady>t then at=min(at,self.jujuReady) end
  if self.bombReady and self.bombReady>t then at=min(at,self.bombReady) end
 end
 -- Pooling and combined opener conditions include strict inequalities.
 if c.race=="Gnome" then
  if self.eurekaReady>t then at=min(at,self.eurekaReady) end
  if self.eurekaUntil>t then at=min(at,self.eurekaUntil) end
  if self.arReady-120>t then at=min(at,self.arReady-120) end
  if self.arUntil>t then at=min(at,self.arUntil) end
  if en<90 and target>90 then target=90 end
 end
 if c.ambushGhost or c.ambushVanish or (c.prioSlice and self.sndUntil-t<=2) then at=t end
 self.needEnergy,self.recheck=target,at
end
function I:act()
 -- The APL issues an off-GCD ability and can immediately follow it with another.
 local c,t=self.c,self.t
 if c.itemsOnReady then
  for i=1,#c.onUse do if self:onUseReadyAt(i)<=t then self:useItem(i) end end
 end
 -- A normal energy tick cannot affect this decision while all eligible abilities are locked.
 if t>0 and (self.gcdUntil>t or self.energy<10) and t<self.vanishReady
  and (not c.premed or self.premedReady>t) and (not c.tea or self.teaReady>t)
  and (not c.potion or self.potReady>t) and (not c.hasCB or self.cbReady>t)
  and not c.bloodFury and not c.berserking and c.race~="Gnome" and c.race~="NightElf" and #c.onUse==0 then
   self.cooldownAt=self:nextCooldown()
   self.recheck=min(self.cooldownAt,self.gcdUntil>t and self.gcdUntil or huge,c.tea and self.teaReady or huge)
   self.needEnergy=self.gcdUntil>t and huge or 10
   return
 end
 for i=1,24 do
  self.needEnergy=huge
  if not DeltaSimAPL(self) then
   self.cooldownAt=self:nextCooldown()
   self:planWake()
   return
  end
 end
 error("Boucle de rotation interrompue")
end
