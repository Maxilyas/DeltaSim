-- The smallest honest fight of a Rogue at any level: white blows of both hands, Sinister Strike or Backstab, Eviscerate,
-- Slice and Dice, Shank from level 24, instant poison. For the study of a DPS before level 60 (study.py). The addon does not
-- load this file, and it borrows nothing from its engine but the ranks (Data.lua) and the streams of luck (E.Streams).
-- Each rule names where it was read. "sim/" is WoWSims Forever a7ab36f, "client" the interface code of the game 1.60.1.
local D,E=DeltaSimData,DeltaSimEngine
local min,max,floor,ceil,huge=math.min,math.max,math.floor,math.ceil,math.huge
local F={}
-- What nobody measured below level 60, each with a switch of its own: study.py moves them one at a time.
-- share: the part of the attack power that Eviscerate and the poison take, beside what the last ranks take at level 60.
-- dual: what a second weapon costs to white blows. glance: how often, against a creature of the same level.
-- regen: energy a second. creature: its armor beside the table of its level.
F.unknown={share=1,poisonShare=1,dual=19,glance=10,regen=10,poison=.2,creature=1,skill=.1}
F.measured=D.measured

-- ---- rules that only read a level
-- The last rank of a technique that this level can learn. Ranks learned from a book are left out (book_ranks.go).
local BOOK={Eviscerate=8,Backstab=8}
function F.known(name,level)
 local l,best=D.ranks[name],0
 for i=1,min(#l.ids,BOOK[name] or 99) do if l.lvl[i]<=level then best=i end end
 return best
end
-- What armor leaves of a blow: 400 + 85 a level of the attacker, three quarters taken at most (sim/core/spell_resistances.go).
function F.armorConstant(level) return 400+85*level end
function F.armorLeft(armor,level) return max(.25,1-armor/(armor+F.armorConstant(level))) end
-- Attack power over 14, for each second of the weapon (client, ATTACK_POWER_MAGIC_NUMBER).
function F.blow(ap,speed) return ap/14*speed end
-- One hand against a creature `diff` levels above. skill: points of the weapon beside five a level (sim/core/target.go; the
-- client writes the same dodges, 5, 5.5, 6 and 6.5 %, for any level of the player).
function F.table(diff,skill)
 diff=max(0,min(3,diff))
 local u=F.unknown
 local levels,lack=5*diff,-min(skill or 0,0)
 local over=max(skill or 0,0)
 -- A point that lacks costs a tenth of a percent for the reference, 0.04 for the page Skills of the client.
 local gap=levels+lack*u.skill/.1-over
 local base=levels+lack
 return {
  miss=5+gap*(gap>10 and .2 or .1),dodge=5+.1*gap,parry=5+base*(base>10 and .6 or .1),
  glance=max(0,min(100,u.glance+2*base)),glanceLow=max(.01,min(.91,1.3-.05*gap)),glanceHigh=max(.2,min(.99,1.2-.03*gap)),
  critLoss=base>0 and .2*base or .04*base,aura=diff>=3 and 1.8 or 0,
  spellMiss=({[0]=4,5,6,17})[diff],
 }
end
-- Crit of one point of Agility, by level: the tables of Season of Discovery, whose level 60 is the one of Forever for the nine
-- classes. In the game the client gives it (GetCritChanceFromStat). Agility for one percent grows in a straight line.
local AGILITY={{25,1/.0952},{40,1/.0556},{50,1/.0427},{60,1/.0345}}
local BARE={{1,21,23},{25,40,57},{40,55,84},{50,67,106},{60,80,130}}
local function between(list,level,k)
 local a,b=list[1],list[2]
 for i=2,#list do a,b=list[i-1],list[i];if level<=b[1] then break end end
 return a[k]+(b[k]-a[k])*(level-a[1])/(b[1]-a[1])
end
function F.critPerAgi(level) return 1/between(AGILITY,level,2) end
-- A bare Human: Strength, Agility, attack power before them (two a level less twenty).
function F.bare(level) return floor(between(BARE,level,2)+.5),floor(between(BARE,level,3)+.5),2*level-20 end

-- ---- one fight
-- p: level, targetLevel, armor, front, duration, variation, ap, crit (percent, Agility's included), agiCrit, spellCrit, hit,
-- ohHit, spellHit, expertise, haste, armorPen, phys, mh and oh {min,max,speed,type,skill}, poison {mh=rank,oh=rank}, talents,
-- snd, builder ("ss" or "bs"), stealth no.
local function points(name,talents,e) local r=talents[name] or 0;return r>0 and D.ranks[name].e[e or 1][r] or 0 end
function F.prepare(p)
 local level,T,u=p.level,p.talents or {},F.unknown
 local function t(name,e) return points(name,T,e) end
 local c={p=p}
 local diff=(p.targetLevel or level)-level
 local left={}
 local ignore=((p.mh.type=="Mace") or p.oh and p.oh.type=="Mace") and t("HackAndSlash",2)/100 or 0
 local armor=max(0,(p.armor or 0)*u.creature*(1-ignore)-(p.armorPen or 0))
 c.armor=F.armorLeft(armor,level)
 -- Yellow and white tables of both hands. In front of the creature, it parries too.
 local function hand(w,hit)
  local h=F.table(diff,w.skill or 0)
  local crit=(p.crit or 0)+((w.type=="Dagger" or w.type=="Fist") and t("HackAndSlash",1) or 0)
  local loss=h.critLoss+max(0,min(h.aura,crit-(p.agiCrit or 0)))
  h.crit=function(bonus) return max(0,crit+(bonus or 0)-loss)/100 end
  h.avoid=max(0,h.dodge-(p.expertise or 0))/100+(p.front and max(0,h.parry-(p.expertise or 0))/100 or 0)
  h.yellow=max(0,h.miss-hit)/100
  h.white=max(0,h.miss+(p.oh and u.dual or 0)-hit)/100
  h.glance=h.glance/100
  h.low,h.span,h.speed=w.min+F.blow(p.ap,w.speed),w.max-w.min,w.speed
  h.normal=w.min+F.blow(p.ap,w.type=="Dagger" and 1.7 or 2.4)
  h.sword=(w.type=="Sword" or w.type=="Axe") and t("HackAndSlash",3)/100 or 0
  return h
 end
 c.mh=hand(p.mh,p.hit or 0)
 c.oh=p.oh and hand(p.oh,p.ohHit or p.hit or 0)
 c.ohMult=.5*(1+t("DualWieldSpecialization")/100)
 local R=D.ranks
 local aggression=1+t("Aggression")/100
 -- Builder.
 local back=p.builder=="bs"
 local name=back and "Backstab" or "SinisterStrike"
 local rank=F.known(name,level)
 c.build={cost=R[name].cost[rank]+(back and 0 or t("EfficientStrikes")),points=R[name].e[1][rank],mult=back and 1.5*(1+t("Opportunity")/100) or aggression,
  crit=back and t("PuncturingWounds") or 0,more=back and t("PuncturingWounds",2)/100 or 0,times=2+t("Lethality")/100}
 rank=F.known("Eviscerate",level)
 local e=R.Eviscerate.e[1]
 c.evis={cost=R.Eviscerate.cost[rank],points=e[rank],var=e.var,per=e.ppr[rank],share=F.measured.eviscerateApPerCP*u.share,mult=aggression*(1+t("CoupDeGrace")/100)}
 rank=F.known("SliceAndDice",level)
 c.slice=rank>0 and p.snd~=false and {cost=R.SliceAndDice.cost[rank],haste=1+R.SliceAndDice.e[2][rank]/100,mult=1+t("ImprovedSliceAndDice")/100}
 rank=p.oh and p.shank~=false and F.known("Shank",level) or 0
 c.shank=rank>0 and {cost=R.Shank.cost[rank],gain=R.Shank.e[2][rank]+t("FlashOfSteel",1),cd=(R.Shank.cd[rank]+t("FlashOfSteel",2))/1000,mult=R.Shank.e[1][rank]/100}
 c.poison={}
 for side,r in pairs(p.poison or {}) do
  if r and r>0 and (side=="mh" or p.oh) then c.poison[side]=(R.InstantPoison.e[1][r]+F.measured.instantPoisonAp*u.poisonShare*p.ap)*(1+t("VilePoisons",1)/100) end
 end
 c.poisonChance=u.poison+t("ImprovedPoisons",1)/100
 c.poisonVar=R.InstantPoison.e[1].var
 c.poisonMiss=max(0,F.table(diff,0).spellMiss-(p.spellHit or 0))/100
 c.poisonCrit=(p.spellCrit or 0)/100
 c.ruth,c.relentless=t("Ruthlessness")/100,t("RelentlessStrikes")/100
 c.energy=100+t("Vigor")
 c.poised=level>=18 and F.measured.poisedReduction-t("Composure") or 0
 c.haste=p.haste or 1
 c.finish=back and 4 or 5
 return c
end
-- Plays one fight with the streams R. Returns the damage and the time; `log`, when given, receives the damage by technique.
function F.play(c,R,log)
 local p,mh,oh=c.p,c.mh,c.oh
 local roll=E.roll
 local duration=(p.duration or 20)+((p.variation or 0)>0 and (roll(R,"duration")*2-1)*p.variation or 0)
 local total,t=0,0
 local phys=p.phys or 0
 local energy,cp,poised,slice,shankAt,gcd=c.energy,0,c.poised,-1,0,0 -- slice: when Slice and Dice ends, -1 without it
 local regen,tick=F.unknown.regen/100,roll(R,"first energy")*.1 -- one tick every tenth of a second
 local mhAt,ohAt=0,oh and p.oh.speed/2 or huge -- the second hand starts half a blow late (sim/core/attack.go)
 local swordAt=0
 local function deal(name,n) total=total+n;if log then log[name]=(log[name] or 0)+n;log["#"..name]=(log["#"..name] or 0)+1 end end
 local function fill(at) -- energy up to this instant
  if at>=tick then
   local n=floor((at-tick)/.1+1e-6)+1
   energy=min(c.energy,energy+n*regen*10);tick=tick+n*.1
  end
 end
 local function venom(side)
  local base=c.poison[side]
  if not base then return end
  local s=roll(R,"poison "..side)
  if s>=c.poisonChance then return end
  local out=roll(R,"venom "..side)
  if out<c.poisonMiss then return end
  local dmg=base*(1+c.poisonVar*(roll(R,"dose "..side)-.5))
  deal("Instant Poison",out>=1-(1-c.poisonMiss)*c.poisonCrit and dmg*1.5 or dmg)
 end
 local white
 local function sword(side,h)
  if h.sword>0 and roll(R,"sword "..side)<h.sword and t>=swordAt then swordAt=t+.2;white("mh",mh,"Extra Attack",1) end
 end
 white=function(side,h,name,mult)
  local x,s=roll(R,name),roll(R,name.." damage")
  if x<h.white+h.avoid then return end
  local dmg=((h.low+s*h.span)*mult+phys)*c.armor
  if x<h.white+h.avoid+h.glance then dmg=dmg*(h.glanceLow+roll(R,name.." glance")*(h.glanceHigh-h.glanceLow))
  elseif x>=1-h.crit() then dmg=dmg*2 end
  deal(name,dmg);venom(side);sword(side,h)
 end
 -- A technique of the main hand: missed or avoided, it gives back four fifths of its energy.
 local function strike(name,h,bonus)
  local x=roll(R,name)
  local land=h.yellow+h.avoid
  if x<land then return end
  return x>=1-(1-land)*h.crit(bonus) and 2 or 1
 end
 local function pay(cost) cost=max(0,cost-poised);poised=0;energy=energy-cost;gcd=t+1;return cost end
 local function haste() return c.haste*(slice>0 and c.slice.haste or 1) end
 local function stretch(old,new)
  if old==new then return end
  if mhAt>t then mhAt=t+(mhAt-t)*old/new end
  if oh and ohAt>t then ohAt=t+(ohAt-t)*old/new end
 end
 -- One look: the first thing worth doing. Returns when to look again.
 local function look()
  fill(t)
  local rest=duration-t
  local want=huge
  local function able(cost) cost=max(0,cost-poised);if energy>=cost then return true end;want=min(want,cost) end
  local k=c.shank
  if k and shankAt<=t and energy<=80 and able(k.cost) then
   pay(k.cost);shankAt=t+k.cd
   local x,s=roll(R,"Shank"),roll(R,"Shank damage")
   local dmg=((oh.low+s*oh.span)*k.mult*c.ohMult+phys)*c.armor
   deal("Shank",x<oh.crit() and dmg*2 or dmg);energy=min(c.energy,energy+k.gain);venom("oh");sword("oh",oh)
   return gcd
  end
  k=c.slice
  if k and slice<0 and cp>=1 and rest>6 and able(k.cost) then
   local n=cp
   pay(k.cost)
   local old=haste();slice=t+(6+3*n)*k.mult;stretch(old,haste())
   cp=0
   if c.relentless>0 and roll(R,"relentless")<c.relentless*n then energy=min(c.energy,energy+F.measured.relentlessStrikesEnergy) end
   if c.ruth>0 and roll(R,"ruthless")<c.ruth then cp=1 end
   if log then log["#Slice and Dice"]=(log["#Slice and Dice"] or 0)+1 end
   return gcd
  end
  k=c.evis
  if (cp>=c.finish or rest<=6 and cp>=3) and able(k.cost) then
   local n,paid=cp,pay(k.cost)
   local hit,s=strike("Eviscerate",mh,0),roll(R,"Eviscerate damage")
   if not hit then energy=min(c.energy,energy+.8*paid);return gcd end
   deal("Eviscerate",((k.points*(1+k.var*(s-.5))+k.per*n+k.share*n*p.ap)*k.mult+phys)*c.armor*hit)
   cp=0
   if c.relentless>0 and roll(R,"relentless")<c.relentless*n then energy=min(c.energy,energy+F.measured.relentlessStrikesEnergy) end
   if c.ruth>0 and roll(R,"ruthless")<c.ruth then cp=1 end
   venom("mh");sword("mh",mh)
   return gcd
  end
  k=c.build
  if cp<5 and able(k.cost) then
   local paid=pay(k.cost)
   local hit,s=strike("Builder",mh,k.crit),roll(R,"Builder damage")
   if not hit then energy=min(c.energy,energy+.8*paid);return gcd end
   deal("Builder",((k.points+mh.normal+s*mh.span)*k.mult+phys)*c.armor*(hit==2 and k.times or 1))
   cp=min(5,cp+1+(k.more>0 and roll(R,"wound")<k.more and 1 or 0))
   venom("mh");sword("mh",mh)
   return gcd
  end
  -- Nothing can be paid for: wait for the energy, for Shank, for the end of Slice and Dice or for the last six seconds.
  local at=want<huge and tick+(ceil((want-energy)/(regen*10)-1e-9)-1)*.1 or huge
  if c.shank and shankAt>t then at=min(at,shankAt) end
  if slice>t then at=min(at,slice) end
  if rest>6 then at=min(at,duration-6) end
  return max(at,t+1e-6)
 end
 local lookAt=0
 while true do
  local at=min(mhAt,ohAt,lookAt)
  if slice>0 and slice<=at then
   -- It ends before anything else of the same instant: the running blows slow down.
   t=slice;stretch(c.haste*c.slice.haste,c.haste);slice=-1
  else
   if at>duration then return total,duration end
   t=at
   if at==mhAt then white("mh",mh,"Main Hand",1);mhAt=t+mh.speed/haste()
   elseif at==ohAt then white("oh",oh,"Off Hand",c.ohMult);ohAt=t+oh.speed/haste()
   else lookAt=look() end
  end
 end
end
-- n fights with the luck of this seed: the mean, its standard error, the samples and what each technique did.
function F.run(p,n,seed)
 local c=F.prepare(p)
 local R,log,samples,sum,sq
 log,samples,sum,sq={},{},0,0
 local time=0
 for i=1,n do
  R=E.Streams((seed or 1)*7919+i,R)
  local dmg,d=F.play(c,R,log)
  local dps=dmg/d
  samples[i]=dps;sum=sum+dps;sq=sq+dps*dps;time=time+d
 end
 local mean=sum/n
 local by={}
 for name,v in pairs(log) do by[name]=name:sub(1,1)=="#" and v/n or v/time end
 return {dps=mean,sd=math.sqrt(max(0,sq/n-mean*mean)),samples=samples,by=by,time=time/n}
end
-- The same fights with another profile: the gain, and its standard error, over shared luck.
function F.gain(a,b)
 local n,sum,sq=#a.samples,0,0
 for i=1,n do local d=b.samples[i]-a.samples[i];sum=sum+d;sq=sq+d*d end
 local mean=sum/n
 return mean,math.sqrt(max(0,sq/n-mean*mean)/n)
end
DeltaSimBelow60=F
return F
