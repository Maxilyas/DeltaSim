-- The Priest who heals, of Discipline or Holy, at level 60: the numbers of his heals and the way he casts them. What every healer shares is
-- in Healers.lua, the clock in CasterEngine.lua, his numbers against an enemy in PriestCombat.lua. The numbers are those of WoWSims Forever
-- a04b1478e8bd6305b8d318d51195fcb369f7fe2c (MIT); tests/heals.py compares them with the spell rows of that revision, and
-- tests/heal_check.py the fights with its own. docs/PRETRE.md
local class=DeltaSimClasses and DeltaSimClasses.active
if not class or class.key~="PRIEST" or not class.combat or not class.combat.healer then return end
local D,X=class.combat,DeltaSimCasters
local H,C,V=D.healer,X.class,D.V
local min,max,floor,ceil=math.min,math.max,math.floor,math.ceil
-- The same layout as C.spells. Only the last rank and the page of a book, and Renew of rank 7: it keeps its whole coefficient at level 60
-- (EV-0243 of the reference) for two thirds of the price. A lower rank of Greater Heal never wins by more than 1.2 per cent, even with a thousand
-- points of healing power, and one of Flash Heal or Prayer of Healing by more than half a per cent (docs/PRETRE.md). A Prayer of Mending
-- heals .87 s after its cast, then jumps every 1.55 s. Penance is a channel, whose three bolts are another spell.
C.heals={
greaterHeal={id=10965,name="Greater Heal",school="holy",base=1782,gain=15,spread=.1093586,coef=.857,cost=655,cast=3,gcd=1.5},
greaterHealBook={id=25314,name="Greater Heal",school="holy",base=1960,spread=.1096154,coef=.857,cost=710,cast=3,gcd=1.5},
flashHeal={id=10917,name="Flash Heal",school="holy",base=825,gain=16.8,spread=.1649718,coef=.429,cost=380,cast=1.5,gcd=1.5},
prayerOfHealing={id=10961,name="Prayer of Healing",school="holy",base=583,spread=.05388601,coef=.286,cost=1030,cast=3,gcd=1.5},
prayerOfHealingBook={id=25316,name="Prayer of Healing",school="holy",base=649,spread=.05420561,coef=.286,cost=1070,cast=3,gcd=1.5},
renew={id=10929,name="Renew",school="holy",dot={tick=134,coef=.2,period=3,count=5},cost=365,gcd=1.5},
renewSeven={id=10927,name="Renew",school="holy",dot={tick=74,coef=.2,period=3,count=5},cost=250,gcd=1.5},
renewBook={id=25315,name="Renew",school="holy",dot={tick=166,coef=.2,period=3,count=5},cost=410,gcd=1.5},
prayerOfMending={id=1240827,name="Prayer of Mending",school="holy",base=413,coef=.429,cost=390,gcd=1.5,cd=10,category=1181,first=.87,every=1.55,count=5},
penance={id=1316995,name="Penance",school="holy",cost=385,gcd=1.5,cd=12,category=2414,every=1,dur=2},
penanceBolt={id=1316991,name="Penance",school="holy",base=850,coef=.19,speed=40},
powerWordShield={id=10901,name="Power Word: Shield",school="holy",base=928,coef=.1,cost=500,gcd=1.5,cd=4,category=56,dur=30},
}
-- What each talent changes, the pages of the books like the usual rank.
local great={direct={spiritualHealing=1},crit={holySpecialization=1},cast={divineFury=1},cost={improvedHealing=1}}
C.heals.greaterHeal.talents=great;C.heals.greaterHealBook.talents=great
C.heals.flashHeal.talents={direct={spiritualHealing=1},crit={holySpecialization=1}}
C.heals.prayerOfHealing.talents=C.heals.flashHeal.talents;C.heals.prayerOfHealingBook.talents=C.heals.flashHeal.talents
C.heals.renew.talents={direct={improvedRenew=1,spiritualHealing=2,twinDisciplines=2},crit={holySpecialization=1},cost={mentalAgility=1}}
C.heals.renewBook.talents=C.heals.renew.talents;C.heals.renewSeven.talents=C.heals.renew.talents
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
 -- Inner Focus: the next heal is free and critical more often. Its cooldown starts once it is spent. A heal that was already on its way
 -- spends it as it lands: a jump of Prayer of Mending, a bolt of Penance.
 local focused=false
 local function unfocus() focused=false;S.innerFocus.clock.at=now()+S.innerFocus.cd end
 -- Revelation, the enchant: the next heal is critical, Renew and Prayer of Mending aside, and a Penance until its last bolt.
 local sure,surely=C.auras.innerFocus.e[2],{dur=15}
 own.sure=function(dur) k.wear(surely,dur) end
 local function focus() return surely.on and 100 or focused and sure or 0 end
 local function both() return focus()+hopeful() end
 own.free=function() return focused end
 -- Eureka! of a Gnome: his casts heal more and cost less, not what stays on somebody nor what jumps (core/racials.go).
 local bright,cheap=1,1
 local function shine() return bright end
 local function price() return cheap end
 -- Hazza'rah's Charm of Healing: Greater Heal takes 40 % less time, and every heal but Penance and Prayer of Mending costs 5 % less.
 local rapid,spared=1,1
 local charm={dur=15,start=function() rapid,spared=.6,.95 end,fade=function() rapid,spared=1,1 end}
 own.item=function() k.wear(charm) end
 local function brisk() return rapid end
 local function spare() return cheap*spared end
 -- Dormant Heart of the Mountain: each Greater Heal gives healing power to the next ones.
 local heart=(p.equipment[13]==249473 or p.equipment[14]==249473) and {stats={heal=40},dur=15}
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
  if focused and (one==S.prayerOfMending or one==S.penanceBolt) then unfocus() end
 end
 -- Litany of Light: a heal that is not the one before gives back a share of its price, its rank aside. A shield is not a heal.
 local litany,last=V(T,"litanyOfLight")/100,nil
 own.done=function(one)
  if one.kind then
   if last and last~=one.kind and litany>0 then k.gain(one.raw*litany) end
   last=one.kind
  end
  if focused and one.raw>0 then unfocus() end
  if surely.on and (one==S.greaterHeal or one==S.flashHeal or one==S.prayerOfHealing) then k.shed(surely) end
  if heart and one==S.greaterHeal then k.wear(heart) end
 end

 -- ---- the heals
 local function heal(key,how)
  local book=o[books[key]] and C.heals[key.."Book"]
  S[key]=k.spell(book or C.heals[key],how)
  return S[key]
 end
 heal("greaterHeal",{kind="greater",sure=both,scale=shine,price=spare,quick=brisk,done=shorten})
 heal("flashHeal",{kind="flash",sure=both,scale=shine,price=spare,done=shorten})
 heal("prayerOfHealing",{kind="prayer",sure=focus,scale=shine,price=spare,act=function() for _=1,people do k.send(S.prayerOfHealing) end end})
 if p.equipment[16]==18608 then for _,key in ipairs({"greaterHeal","flashHeal","prayerOfHealing"}) do S[key].critStatic=S[key].critStatic+2 end end -- Benediction
 -- Renew, on each of them, one at a time: the last rank, or the seventh that heals more for its mana. On one person alone it changes nothing.
 local renews,ranks,aim={},{},1
 local function renewal(key)
  local one
  one=heal(key,{kind="renew",price=function() return spared end,act=function() ranks[aim]=one;renews[aim].start() end})
  if wears(525,2) then one.cost=one.cost*.88 end
  return one
 end
 local renew,seven=renewal("renew"),people>1 and renewal("renewSeven") or nil
 local dot,ticks=renew.row.dot,renew.row.dot.count+(wears(507,5) and 1 or 0)
 local function tick(one) return (one.row.dot.tick+one.row.dot.coef*k.spellPower("holy"))*one.mult*k.ticks() end
 for i=1,people do
  renews[i]=k.burn(dot.period,ticks,{name=renew.name,stream=i>1 and renew.name.." "..i or nil,critMult=renew.critMult,crit=function() return renew.critStatic end,tick=function() return tick(ranks[i]) end})
 end
 -- Prayer of Mending jumps after each blow that somebody takes: five heals in a party, only the first one for a single person.
 if T.prayerOfMending then
  local row=C.heals.prayerOfMending
  local jump=k.pulses(function() k.send(S.prayerOfMending) end)
  heal("prayerOfMending",{kind="mending",act=function() jump(people>1 and row.count or 1,row.every,row.first) end})
 end
 if T.penance then
  local row=C.heals.penance
  local bolt=heal("penanceBolt",{sure=both,scale=shine,harmful=false})
  local function throw() k.send(bolt) end
  local function over() k.shed(surely) end
  heal("penance",{kind="penance",channeled=true,price=price,done=shorten,act=function(paid)
   k.send(bolt)
   k.start(S.penance,row.every,row.dur/row.every,throw,over,paid>0)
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
 if p.equipment[2]==19594 then shield.base=shield.base+35 end

 -- ---- what costs no turn, or gives mana back
 if T.innerFocus then S.innerFocus=k.spell(C.spells.innerFocus,{harmful=false,act=function() focused=true end}) end
 if T.powerInfusion then
  local a=C.auras.powerInfusion
  local toll,might=floor(a.share*p.baseMana/100+.5)*(1+V(T,"mentalAgility")/100),{mods={direct=1+a.e[1]/100,ticks=1+a.e[1]/100},dur=a.dur}
  k.major({name="Power Infusion",cd=a.cd,fits=function() return k.left()>=toll end,play=function() k.pay(toll);k.wear(might) end})
  -- The one of another Priest waits for the end of his own.
  if k.take("powerInfusions") then k.major({name="Power Infusion",cd=a.cd,fits=function() return not might.on end,play=function() k.wear(might) end}) end
 end
 local springs,blood=H.springs(k),nil
 if p.race=="Undead" then
  local row,each=C.spells.darkSacrifice,C.auras.darkSacrifice.mana[1]
  local n=row.dur/row.every
  local drink=k.pulses(function() k.gain(each+k.spirit()/n) end)
  blood=function() return each*n+k.spirit() end
  S.darkSacrifice=k.spell(row,{harmful=false,act=function() drink(n,row.every) end})
  springs[#springs+1]={name=row.name,m=S.darkSacrifice.clock,gives=blood()}
 end

 -- ---- the list: what each heal gives, costs and takes, on average, says which ones are fast and which ones are thrifty (H.plan).
 local plan
 local function count()
  local instant=max(1,k.hasted(1.5))
  local options={}
  local function put(one,all,how)
   how=how or {}
   how.spell,how.heal,how.mana=one,all,one.cost-(how.back and one.kind and litany*one.raw or 0)
   how.time=how.time or max(instant,k.castTime(one))
   options[#options+1]=how
  end
  local function direct(one,n)
   local chance=max(0,k.crit()+one.critStatic)/100
   local all=k.expect(one)
   return n*(all+chance*min(20*p.level,aegis*one.critMult*all/(1+chance*(one.critMult-1))))
  end
  put(S.greaterHeal,direct(S.greaterHeal,1))
  put(S.flashHeal,direct(S.flashHeal,1)+binding*k.expect(S.flashHeal))
  if people>1 then put(S.prayerOfHealing,direct(S.prayerOfHealing,people)) end
  local function bare() for i=1,people do if renews[i].left==0 then aim=i;return true end end end
  for _,one in ipairs({renew,seven}) do
   put(one,ticks*tick(one)*(1+max(0,k.crit()+one.critStatic)/100*(one.critMult-1)),{back=true,hits=ticks,first=dot.period,every=dot.period,open=bare})
  end
  if S.prayerOfMending then
   local row=C.heals.prayerOfMending
   local n=people>1 and row.count or 1
   put(S.prayerOfMending,direct(S.prayerOfMending,n),{back=true,hits=n,first=row.first,every=row.every})
  end
  if S.penance then
   local row=C.heals.penance
   local n=1+row.dur/row.every
   put(S.penance,direct(S.penanceBolt,n),{back=true,time=row.dur+.2,hits=n,first=f.distance/S.penanceBolt.flight,every=row.every})
  end
  put(shield,k.expect(shield),{back=true,open=function() for i=1,people do if weak[i]<=now() then bear=i;return true end end end})
  return H.plan(options,p,k,springs)
 end
 local function usher(one) local at=one and usable(one);if at then return one,at end end
 own.list=function(mode)
  if mode==BUSY then return end
  if mode~=BEFORE then
   if k.others() then return true end
   if S.darkSacrifice and k.full()-k.left()>=blood() then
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
  local waits=plan.springs.ready(now())
  local list=k.left()+waits>=plan.pace*remain and plan.fast or (waits>0 or k.left()/k.full()>=remain/f.duration) and plan.rich or plan.poor
  repeat
   for _,one in ipairs(list) do
    if remain>=one.least and (not one.open or one.open()) then
     local at=usable(one.spell);if at then return one.spell,at end
     if k.ready(one.spell) then break end -- the best one is worth waiting for its mana
    end
   end
   -- Not enough left for a big heal: a cheap one still goes.
   list=list==plan.fast and plan.rich
  until not list
 end
 local beside={}
 c.beside=beside
 own.reset=function()
  focused,bright,cheap,rapid,spared,last=false,1,1,1,1,nil
  for i=1,people do weak[i]=0 end
  k.regen()
  plan=plan or count()
  beside.spell,beside.lasts=plan.heal,floor(plan.lasts+.5)
 end
end

-- ---- what the pages ask: the same words as for the other side of the class (PriestCombat.lua), read by who heals. Whom he heals is a fact, not
-- a habit to look for: nobody picks the wounded.
H.own(D,"habits",function(b,flag,words)
 local text=DeltaSim.text
 local out={words("group",{{nil,text("play.groupOne")},{5,text("play.groupFive")}},nil,nil,true)}
 out[1].spell=10961
 for _,key in ipairs({"greaterHeal","prayerOfHealing","renew"}) do out[#out+1]=flag(books[key],false,D.books[books[key]],true) end
 return out
end)
local icons,learned={["Greater Heal"]=10965,["Flash Heal"]=10917,["Prayer of Healing"]=10961,Renew=10929,["Prayer of Mending"]=1240827,Penance=1316995,["Power Word: Shield"]=10901,
 ["Divine Aegis"]=431622,["Holy Binding"]=1328569,["Inner Focus"]=14751,["Power Infusion"]=10060,["Dark Sacrifice"]=1277328},{["Greater Heal"]=books.greaterHeal,["Prayer of Healing"]=books.prayerOfHealing,Renew=books.renew}
H.own(D,"icon",function(name,b) return learned[name] and b.options[learned[name]] and D.books[learned[name]] or icons[name] end)
H.own(D,"fight",H.fight)
H.own(D,"finish",function(p) H.settle(p,V(p.talents,"spiritualGuidance",2)/100) end)
