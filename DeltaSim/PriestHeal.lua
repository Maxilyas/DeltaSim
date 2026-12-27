-- The Priest who heals, of Discipline or Holy, at level 60: the numbers of his heals and the way he casts them. What every healer shares is
-- in Healers.lua, the clock in CasterEngine.lua, his numbers against an enemy in PriestCombat.lua. The numbers are those of WoWSims Forever
-- a04b1478e8bd6305b8d318d51195fcb369f7fe2c (MIT); tests/heals.py compares them with the spell rows of that revision, and
-- tests/heal_check.py the fights with its own. docs/PRETRE.md
local class=DeltaSimClasses and DeltaSimClasses.active
if not class or class.key~="PRIEST" or not class.combat or not class.combat.healer then return end
local D,X=class.combat,DeltaSimCasters
local H,C,V=D.healer,X.class,D.V
local min,max,floor,ceil=math.min,math.max,math.floor,math.ceil
-- The same layout as C.spells. The first rank of Greater Heal keeps .85 of its healing power (core.HealCoefficientShare). A Prayer of Mending
-- heals .87 s after its cast, then jumps every 1.55 s. Penance is a channel, whose three bolts are another spell.
C.heals={
greaterHeal={id=10965,name="Greater Heal",school="holy",base=1782,gain=15,spread=.1093586,coef=.857,cost=655,cast=3,gcd=1.5},
greaterHeal3={id=10964,name="Greater Heal (R3)",school="holy",base=1403,gain=33,spread=.112935,coef=.857,cost=545,cast=3,gcd=1.5},
greaterHeal2={id=10963,name="Greater Heal (R2)",school="holy",base=1099,gain=29,spread=.1148482,coef=.857,cost=455,cast=3,gcd=1.5},
greaterHeal1={id=2060,name="Greater Heal (R1)",school="holy",base=844,gain=25.5,spread=.1192469,coef=.72845,cost=370,cast=3,gcd=1.5},
greaterHealBook={id=25314,name="Greater Heal",school="holy",base=1960,spread=.1096154,coef=.857,cost=710,cast=3,gcd=1.5},
flashHeal={id=10917,name="Flash Heal",school="holy",base=825,gain=16.8,spread=.1649718,coef=.429,cost=380,cast=1.5,gcd=1.5},
prayerOfHealing={id=10961,name="Prayer of Healing",school="holy",base=583,spread=.05388601,coef=.286,cost=1030,cast=3,gcd=1.5},
prayerOfHealingBook={id=25316,name="Prayer of Healing",school="holy",base=649,spread=.05420561,coef=.286,cost=1070,cast=3,gcd=1.5},
renew={id=10929,name="Renew",school="holy",dot={tick=134,coef=.2,period=3,count=5},cost=365,gcd=1.5},
renewBook={id=25315,name="Renew",school="holy",dot={tick=166,coef=.2,period=3,count=5},cost=410,gcd=1.5},
prayerOfMending={id=1240827,name="Prayer of Mending",school="holy",base=413,coef=.429,cost=390,gcd=1.5,cd=10,category=1181,first=.87,every=1.55,count=5},
penance={id=1316995,name="Penance",school="holy",cost=385,gcd=1.5,cd=12,category=2414,every=1,dur=2},
penanceBolt={id=1316991,name="Penance",school="holy",base=850,coef=.19,speed=40},
powerWordShield={id=10901,name="Power Word: Shield",school="holy",base=928,coef=.1,cost=500,gcd=1.5,cd=4,category=56,dur=30},
}
-- What each talent changes, the lower ranks and the pages of the books like the usual one.
local great={direct={spiritualHealing=1},crit={holySpecialization=1},cast={divineFury=1},cost={improvedHealing=1}}
for _,key in ipairs({"greaterHeal","greaterHeal3","greaterHeal2","greaterHeal1","greaterHealBook"}) do C.heals[key].talents=great end
C.heals.flashHeal.talents={direct={spiritualHealing=1},crit={holySpecialization=1}}
C.heals.prayerOfHealing.talents=C.heals.flashHeal.talents;C.heals.prayerOfHealingBook.talents=C.heals.flashHeal.talents
C.heals.renew.talents={direct={improvedRenew=1,spiritualHealing=2,twinDisciplines=2},crit={holySpecialization=1},cost={mentalAgility=1}}
C.heals.renewBook.talents=C.heals.renew.talents
C.heals.prayerOfMending.talents={direct={spiritualHealing=1,twinDisciplines=1},crit={holySpecialization=1},cost={improvedHealing=1,mentalAgility=1}}
C.heals.penance.talents={cost={improvedHealing=1}}
C.heals.penanceBolt.talents={direct={spiritualHealing=1,twinDisciplines=1},crit={holySpecialization=1}}
C.heals.powerWordShield.talents={direct={improvedPowerWordShield=1},cost={mentalAgility=1,soulWarding=2},cd={soulWarding=1}}
-- Effects of the talents that only a healer reads. Spiritual Guidance has two: the second is for heals.
for name,points in pairs({
 divineAegis={{5,10,15}},improvedHealing={{-5,-10,-15}},improvedPowerWordShield={{7,14,20}},improvedRenew={{5,10,15}},holyBinding={{50}},
 litanyOfLight={{5,10}},renewedHope={{2,4,6,8,10},{-1000,-2000,-3000,-4000,-5000}},soulWarding={{-4000},{-60}},spiritualHealing={{3,7,10},{3,7,10}},
}) do C.talents[name]=C.talents[name] or points end

-- The two later pages of a book and the option that says that he learned them (CasterProfiles.lua, D.books).
local books={greaterHeal="bookGreaterHeal",prayerOfHealing="bookPrayerOfHealing",renew="bookRenew"}
D.books={bookGreaterHeal=25314,bookPrayerOfHealing=25316,bookRenew=25315}

-- ---- the fight. One person to heal, or a party of five (options.group): the one who takes the blows first, himself last.
function H.fight(c,f,own,k)
 local p=c.profile
 local T,o=p.talents,p.options
 local BEFORE,AFTER,BUSY=D.BEFORE,D.AFTER,D.BUSY
 local now,usable,record=k.now,k.usable,k.record
 local people=o.group or 1
 local function wears(id,pieces) return (p.sets[id] or 0)>=pieces end
 local S={}

 -- ---- what the talents do around a heal. Weakened Soul keeps a second shield away for fifteen seconds. With Renewed Hope a heal is
 -- critical more often on who bears it, then shortens it (sim/priest/renewed_hope.go).
 local weak={}
 local hope,shorter=V(T,"renewedHope"),-V(T,"renewedHope",2)/1000
 local function hopeful() return now()<weak[1] and hope or 0 end
 local function shorten() if now()<weak[1] then weak[1]=weak[1]-shorter end end
 -- Inner Focus: the next heal is free and critical more often. Its cooldown starts once it is spent.
 local focused=false
 local sure=C.auras.innerFocus.e[2]
 local function focus() return focused and sure or 0 end
 local function both() return focus()+hopeful() end
 own.free=function() return focused end
 -- Eureka! of a Gnome: his casts heal more and cost less, not what stays on somebody nor what jumps (core/racials.go).
 local bright,cheap=1,1
 local function shine() return bright end
 local function price() return cheap end
 if p.race=="Gnome" and f.racial then
  local e=C.auras.eureka.e
  local one={dur=8,start=function() bright,cheap=1+e[2]/100,1+e[1]/100 end,fade=function() bright,cheap=1,1 end}
  f.racial.play=function() k.wear(one) end
 end
 -- Divine Aegis: a critical heal leaves a shield worth a share of it, no more than twenty points per level. Holy Binding: half of a Flash Heal
 -- on somebody else heals him too, which serves nobody when he only looks after one person.
 local aegis,ward=V(T,"divineAegis")/100,record("Divine Aegis")
 local binding,bound=people>1 and V(T,"holyBinding")/100 or 0,record("Holy Binding")
 own.landed=function(one,amount,critical)
  if critical and aegis>0 then ward.dmg=ward.dmg+min(20*p.level,amount*aegis) end
  if one==S.flashHeal and binding>0 then bound.dmg=bound.dmg+amount*binding end
 end
 -- Litany of Light: a heal that is not the one before gives back a share of its price, its rank aside. A shield is not a heal.
 local litany,last=V(T,"litanyOfLight")/100,nil
 own.done=function(one)
  if one.kind then
   if last and last~=one.kind and litany>0 then k.gain(one.raw*litany) end
   last=one.kind
  end
  if focused and one.raw>0 then focused=false;S.innerFocus.clock.at=now()+S.innerFocus.cd end
 end

 -- ---- the heals
 local function heal(key,how)
  local book=o[books[key]] and C.heals[key.."Book"]
  S[key]=k.spell(book or C.heals[key],how)
  return S[key]
 end
 for _,key in ipairs({"greaterHeal","greaterHeal3","greaterHeal2","greaterHeal1"}) do heal(key,{kind="greater",sure=both,scale=shine,price=price,done=shorten}) end
 heal("flashHeal",{kind="flash",sure=both,scale=shine,price=price,done=shorten})
 heal("prayerOfHealing",{kind="prayer",sure=focus,scale=shine,price=price,act=function() for _=1,people do k.send(S.prayerOfHealing) end end})
 -- Renew, on each of them.
 local renews,aim={},1
 local renew=heal("renew",{kind="renew",act=function() renews[aim].start() end})
 local dot,ticks=renew.row.dot,renew.row.dot.count+(wears(507,5) and 1 or 0)
 if wears(525,2) then renew.cost=renew.cost*.88 end
 local function tick() return (dot.tick+dot.coef*k.spellPower("holy"))*renew.mult*k.ticks() end
 for i=1,people do
  renews[i]=k.burn(dot.period,ticks,{name=renew.name,stream=i>1 and renew.name.." "..i or nil,critMult=renew.critMult,crit=function() return renew.critStatic end,tick=tick})
 end
 -- Prayer of Mending jumps after each blow that somebody takes: five heals in a party, only the first one for a single person.
 if T.prayerOfMending then
  local row=C.heals.prayerOfMending
  local jump=k.pulses(function() k.send(S.prayerOfMending) end)
  heal("prayerOfMending",{kind="mending",act=function() jump(people>1 and row.count or 1,row.every,row.first) end})
 end
 if T.penance then
  local row,over=C.heals.penance,nil
  local bolt=heal("penanceBolt",{sure=both,scale=shine,harmful=false,proc=true})
  heal("penance",{kind="penance",channeled=true,price=price,done=shorten,act=function(paid)
   k.send(bolt)
   k.start(S.penance,row.every,row.dur/row.every,function() k.send(bolt) end,function() own.rested=now() end,paid>0)
  end})
 end
 for _,key in ipairs({"penance","prayerOfMending"}) do if S[key] and wears(2104,5) then S[key].cd=S[key].cd-1 end end
 -- A shield absorbs what its row says, whatever raises heals, Power Infusion aside. It never strikes critically.
 local bear=1
 local shield=heal("powerWordShield",{act=function()
  local r=S.powerWordShield.r
  weak[bear]=now()+15
  r.hits,r.dmg=r.hits+1,r.dmg+k.expect(S.powerWordShield)
 end})
 shield.critMult=1
 if p.equipment[13]==19594 or p.equipment[14]==19594 then shield.base=shield.base+35 end

 -- ---- what costs no turn, or gives mana back
 if T.innerFocus then S.innerFocus=k.spell(C.spells.innerFocus,{harmful=false,act=function() focused=true end}) end
 if T.powerInfusion then
  local a=C.auras.powerInfusion
  local toll,might=floor(a.share*p.baseMana/100+.5)*(1+V(T,"mentalAgility")/100),{mods={direct=1+a.e[1]/100,ticks=1+a.e[1]/100},dur=a.dur}
  k.major({name="Power Infusion",cd=a.cd,fits=function() return k.left()>=toll end,play=function() k.pay(toll);k.wear(might) end})
 end
 local springs=H.springs(k)
 if p.race=="Undead" then
  local row,each=C.spells.darkSacrifice,C.auras.darkSacrifice.mana[1]
  local n=row.dur/row.every
  local drink=k.pulses(function() k.gain(each+k.spirit()/n) end)
  S.darkSacrifice=k.spell(row,{harmful=false,act=function() drink(n,row.every) end})
  springs[#springs+1]={m=S.darkSacrifice.clock,cd=row.cd,gives=each*n+p.spirit}
 end

 -- ---- the list. What each heal gives and costs says which ones are worth their time and their mana in a fight of this length (H.plan).
 local plan
 local function count()
  local instant=max(1,k.hasted(1.5))
  local options={}
  -- one: the spell. all: what a whole cast heals. how: most, how many times at most; hits, the heals that follow each other in it, first and
  -- every; open, whether somebody can receive it.
  local function put(one,all,how)
   how=how or {}
   how.spell,how.heal=one,all
   how.time=how.time or max(instant,k.castTime(one))
   how.mana=one.cost-(how.most and one.kind and litany*one.raw or 0)
   options[#options+1]=how
  end
  local function direct(one,n)
   local chance=max(0,k.crit()+one.critStatic)/100
   local all=k.expect(one)
   return n*(all+chance*min(20*p.level,aegis*one.critMult*all/(1+chance*(one.critMult-1))))
  end
  local seconds=p.duration
  put(S.greaterHeal,direct(S.greaterHeal,1));put(S.greaterHeal3,direct(S.greaterHeal3,1));put(S.greaterHeal2,direct(S.greaterHeal2,1));put(S.greaterHeal1,direct(S.greaterHeal1,1))
  put(S.flashHeal,direct(S.flashHeal,1)+binding*k.expect(S.flashHeal))
  if people>1 then put(S.prayerOfHealing,direct(S.prayerOfHealing,people)) end
  put(renew,ticks*tick()*(1+max(0,k.crit()+renew.critStatic)/100*(renew.critMult-1)),{most=people*seconds/(ticks*dot.period),hits=ticks,first=dot.period,every=dot.period,
   open=function() for i=1,people do if renews[i].left==0 then aim=i;return true end end end})
  if S.prayerOfMending then
   local row=C.heals.prayerOfMending
   local n=people>1 and row.count or 1
   put(S.prayerOfMending,direct(S.prayerOfMending,n),{most=seconds/S.prayerOfMending.cd,hits=n,first=row.first,every=row.every})
  end
  if S.penance then
   local row=C.heals.penance
   local n=1+row.dur/row.every
   put(S.penance,direct(S.penanceBolt,n),{time=row.dur+.2,most=seconds/S.penance.cd,hits=n,first=f.distance/S.penanceBolt.flight,every=row.every})
  end
  -- Fifteen seconds after a shield somebody can receive another one, sooner when a Penance shortens that.
  local wait=15/(1+(S.penance and people==1 and shorter/S.penance.cd or 0))
  put(shield,k.expect(shield),{most=seconds/max(shield.cd,wait/people),open=function() for i=1,people do if weak[i]<=now() then bear=i;return true end end end})
  return H.plan(options,p,k,springs)
 end
 local function usher(one) local at=one and usable(one);if at then return one,at end end
 own.list=function(mode)
  if mode==BUSY then return end
  if mode~=BEFORE then
   if k.others() then return true end
   if S.darkSacrifice and k.full()-k.left()>=springs[#springs].gives then
    local one,at=usher(S.darkSacrifice);if one then return one,at end
   end
   if mode==AFTER then return end
  end
  if focused then return usher(plan.strong) end
  if S.innerFocus and S.innerFocus.clock.at<=now() then
   if mode==BEFORE then return end -- once the running cast is over
   return S.innerFocus,now()
  end
  local remain=f.duration-now()
  local rich=plan.free or k.left()/k.full()>=remain/f.duration or springs.ready(now())
  for _,one in ipairs(rich and plan.rich or plan.poor) do
   if remain>=one.least and (not one.open or one.open()) then
    local at=usable(one.spell);if at then return one.spell,at end
   end
  end
 end
 local watch=H.beside(c,f,own,k)
 own.reset=function()
  focused,bright,cheap,last=false,1,1,nil
  for i=1,people do weak[i]=0 end
  k.regen()
  plan=plan or count()
  watch(plan)
 end
end

-- ---- what the pages ask: the same words as for the other side of the class (PriestCombat.lua), read by who heals
H.fights=true
H.own(D,"fight",H.fight)
H.own(D,"finish",function(p) H.settle(p,V(p.talents,"spiritualGuidance",2)/100) end)
