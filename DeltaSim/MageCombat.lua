-- The Mage: arcane, fire, frost and frostfire. The clock is in CasterEngine.lua, the numbers in Casters.lua.
-- D.fight prepares a profile and leaves in `own` what the engine calls: the list of priorities, the start of the fight
-- and what each hit sets off. The lists are those of WoWSims Forever (ui/specs/mage/dps/apls), with the choices of the
-- player as conditions. docs/MAGE.md
local class=DeltaSimClasses and DeltaSimClasses.active
if not class or class.key~="MAGE" or not class.combat then return end
local D,X=class.combat,DeltaSimCasters.class
local min,max=math.min,math.max
local A,spells,V=X.auras,X.spells,D.V
-- Below level 60 his spells have the last rank that he learned (MageRanks.lua). Mage Armor is taught at level 34: before it, a Mage wears
-- one that gives no mana back.
D.ranks=DeltaSimCasterRanks
D.fires={arcaneMissiles="missile",blizzard="blizzardTick",flamestrike="flamestrikeTick"}
D.taught={arcaneBlast=true,arcaneWrath=true,pyroblast=true,iceLance=true,iceBarrier=true} -- the talents that teach a spell of their name
function D.value(T,b,p)
 return {int=V(T,"arcaneMind",1),pierce=-V(T,"arcaneSubtlety",2),hit=V(T,"precision"),crit=V(T,"arcaneInstability",3),
  casting=(V(T,"arcaneMeditation")+(p.level>=60 and A.mageArmor.e[1] or D.known(p,spells).mageArmor and A.mageArmor.e[1] or 0))/100}
end
-- What he casts on himself before a fight gives what its rank says.
function D.gives(p,name) local rank=name=="arcaneIntellect" and D.known(p,spells).arcaneIntellect;return rank and {int=rank.given} or nil end
-- Below level 60 the list follows the role of the page (b.role, Beta.lua), else the tree that holds the most points, Frost when none does:
-- half of the Mages who level are there (docs/AVANT-60.md).
-- At level 60 it follows what the talents bring to each list, about one point for one percent of its damage, as measured on characters of
-- all kinds who played the five of them: the points of the trees alone do not say whether Frostbolt or Fire has been fed (docs/MAGE.md).
local follow=D.style
local function has(T,key) return T[key] or 0 end
-- The fight weighs in too. The dear lists, Arcane Blast first of all, win while the mana lasts, and the cheap ones after that: he has
-- 12,000 of his own, a group that feeds him gives 73 a second, a dear list asks for 160. Whoever has half of these is fed.
local feeds={"judgementOfWisdom","greaterBlessingOfWisdom","manaSpringTotem","manaTideTotems","prayerOfSpirit","greaterBlessingOfKings","markOfTheWild","darkInspiration"}
local function owed(seconds,fed) return max(0,1-(12000/seconds+(fed and 73 or 0))/160) end
local usual=owed(180,true)
-- How much more of the fight he cannot pay for than in three minutes with a raid, where the points below were measured, and how much of a
-- minute the fight lacks. It is the length that the player asked for, never the one that is drawn around it.
local function pace(b,seconds)
 local n=0
 seconds=seconds or DeltaSimDB and DeltaSimDB.duration or 180
 for _,name in ipairs(feeds) do if b.buffs and b.buffs[name] then n=n+1 end end
 return owed(seconds,not b.buffs or n>=#feeds/2)-usual,max(0,1-seconds/60)
end
local function better(list,most,other,points) if points>most then return other,points end;return list,most end
local function carried(T,dry,short,more)
 local arcane,fire,ice=DeltaSimProfiles.points(T,1),DeltaSimProfiles.points(T,2),DeltaSimProfiles.points(T,3)
 local barrage=has(T,"missileBarrage")
 local cold=3*has(T,"improvedFrostbolt")+3*has(T,"wintersChill")+15*has(T,"iceBarrier")+6*has(T,"fingersOfFrost")+2*has(T,"iceShards")+more
 local hot=10+fire/3+5*has(T,"improvedScorch")+12*has(T,"heatingUp")+2*has(T,"ignite")+2*has(T,"firePower")+has(T,"accelerant")+4*barrage
 -- Arcane Blast feeds the lists that cast it with the points of its own tree.
 if T.arcaneBlast then
  hot=hot+6+arcane/3+2*barrage
  local deep,blasts=fire>=arcane,T.arcaneWrath and T.missileBarrage and not T.pyroblast
  local list,most=better("fire",hot-(deep and 0 or 8)+(blasts and 0 or arcane)*dry,"arcane",hot-(deep and 8 or 0)-(blasts and 0 or 4)+10*short)
  list,most=better(list,most,"arcaneFire",hot-(deep and 8 or 0)-(blasts and 4 or 0)+(T.pyroblast and 6 or 0)*short)
  return (better(list,most,"frost",cold+2.5*ice*dry))
 end
 -- Without it there is no Arcane Wrath either, and the Arcane list fills its time with Frostbolt.
 local mixed=8+2*has(T,"improvedFrostbolt")+3*has(T,"fingersOfFrost")+has(T,"iceShards")+6*barrage+30*barrage*max(0,dry)
 cold=cold+ice*dry
 hot=hot-50*has(T,"heatingUp")*dry
 -- Frostfire Bolt asks for nearly all that Frost can give it, and Scorch replaces Fireball when Heating Up makes a Pyroblast of its blows.
 local both=has(T,"iceShards")+2*has(T,"fingersOfFrost")+has(T,"shatter")+has(T,"frostChanneling")>13
 local quick=5*has(T,"heatingUp")+has(T,"incineration")/2>has(T,"accelerant")+6*barrage
 local list,most=better("frostfire",hot-(both and 0 or 8),"arcaneFire",hot-(quick and not both and 0 or 4)-20*short)
 list,most=better(list,most,"fire",hot-((quick or both) and 4 or 0)-2*ice*dry)
 if cold>most and cold>=mixed then return "frost" end
 return mixed>most and "arcane" or list
end
-- Blizzard strikes them all and Flamestrike asks for a new cast each time the ground is out: each enemy after the third gives eight points
-- to Frost, as measured up to five. Its mana does not go like the one of a single enemy either: who plays Frost for three minutes keeps it.
local function listed(T,b,seconds,target)
 target=target or DeltaSimDB and DeltaSimDB.target or {}
 local count=target.addStart and 1 or target.count or 1
 local more,dry,short=8*max(0,min(count,5)-3),pace(b,seconds)
 return count>2 and carried(T,0,0,more)=="frost" and "frost" or carried(T,dry,short,more)
end
-- seconds, target: those of the fight that is built (CasterProfiles.lua), else of the settings.
function D.style(b,seconds,target)
 if b.options and b.options.style then return b.options.style end
 if not b.at or b.at>=60 then
  local style=listed(b.talents or {},b,seconds,target)
  return style=="frost" and follow(b)=="frostMana" and "frostMana" or style
 end
 if b.role then return b.role end
 local best,most="frost",DeltaSimProfiles.points(b.talents or {},3)
 for j,name in ipairs({"arcane","fire"}) do local n=DeltaSimProfiles.points(b.talents or {},j);if n>most then best,most=name,n end end
 return best
end
-- The wand ends the creature: how many seconds of a fight, by level. A whole creature, with the walk to the next one, the water and the
-- food, takes the least time when the wand has the last fifth of its life, where half of the real Mages hold it too, and its last half
-- below level 20 (docs/AVANT-60.md).
local function ending(level) return level<20 and 8 or level<40 and 5 or 4 end
function D.finish(p) if p.level<60 then p.options.finishing=p.bow and (p.options.finishing or ending(p.level)) or 0 end end
-- What his own fight shows (Beta.lua): the seconds that his wand shot, and the spells that he does without.
local shown={noFireBlast="fireBlast",noCone="coneOfCold",noLance="iceLance",noBarrier="iceBarrier"}
function D.played(p,casts,fights)
 if p.bow then p.options.finishing=(casts[5019] or 0)*p.bow.speed/p.castSpeed/fights end
 for key,word in pairs(shown) do
  local n=0
  for _,row in ipairs(D.ranks[word]) do n=n+(casts[row[1]] or 0) end
  p.options[key]=n<.5*fights
 end
end
-- The scroll that the page of each build puts on its staff: Precision, Greater Flame, Greater Frost.
D.scrolls={arcane=277502,arcaneFire=277502,fire=277500,frostfire=277500,frost=277501,frostMana=277501}
-- A Mage empties its mana fast: an Innervate comes at forty percent.
D.innervateAt=function(full) return .4*full end
-- The list whose school feeds his spells: without Arcane Blast, the one of Arcane and Fire throws Scorch and the one of Arcane Frostbolt.
local school={arcaneFire="fire",arcane="frost"}
function D.heart(b)
 local style=D.style(b)
 return not (b.at and b.at<60) and not (b.talents or {}).arcaneBlast and school[style] or style
end
-- The share of the damage that each school makes, list by list: what a piece for one school is worth.
D.uses={arcane={arcane=.85,fire=.15},arcaneFire={arcane=.6,fire=.4},fire={arcane=.1,fire=.9},frostfire={fire=1},frost={frost=1},frostMana={frost=1}}

-- ---- what the player can decide (RoomTarget.lua): the list, then the spells that it may do without
local ways={"arcane","arcaneFire","fire","frostfire","frost"}
local needs={arcane=function(T) return T.arcaneBlast or T.arcaneWrath end,arcaneFire=function(T) return T.arcaneBlast and T.pyroblast end,
 fire=function(T) return T.pyroblast or T.improvedScorch end,frostfire=function(T) return T.ignite and T.iceShards end,frost=function(T) return T.iceShards or T.improvedFrostbolt end}
-- The lists that these talents can play, the one that they carry first of all: the others have nothing to live on.
function D.lists(T,b)
 local out,own={},listed(T,b or {})
 for _,name in ipairs(ways) do if name==own or needs[name](T) then out[#out+1]=name end end
 return out
end
local bare={arcane="frostArcane",arcaneFire="scorch"} -- their names without Arcane Blast
function D.habits(b,flag,words)
 local T,text=b.talents,DeltaSim.text
 local lists={{nil,text("play.auto")}}
 for _,name in ipairs(D.lists(T,b)) do lists[#lists+1]={name,text("play.list."..(not T.arcaneBlast and bare[name] or name))} end
 local style=D.style(b)
 -- One list only is no choice, unless an older sheet still names another one.
 local out={(#lists>2 or b.options.style) and words("style",lists) or nil}
 local function add(...) out[#out+1]=flag(...) end
 local cold=style=="frost" or style=="frostMana"
 if style=="fire" or style=="frostfire" then add("noScorch",true,10207) end
 if not cold then add("noFireBlast",true,10199) end
 if style=="fire" and T.arcaneBlast then add("noBlast",true,1239700) end
 if not cold and style~="fire" and style~="frostfire" and T.presenceOfMind then add("noMind",true,12043) end
 if cold then
  if T.wintersChill then add("noCone",true,10161) end
  if T.iceLance then add("noLance",true,1240047) end
  if T.iceBarrier then add("noBarrier",true,13033) end
  if (DeltaSimDB.target.count or 1)>2 then add("noBlizzard",true,10187) end
 elseif (DeltaSimDB.target.count or 1)>2 then add("noFlamestrike",true,10216) end
 add("noEvocation",true,12051);add("noGems",true,10058)
 -- The last rank of three spells comes from a book.
 if style=="fire" then add("bookFire",false,25306,true) end
 if cold then add("bookFrost",false,25304,true) end
 if style=="arcane" or style=="arcaneFire" or (T.missileBarrage or 0)>0 and not cold then add("bookMissiles",false,25345,true) end
 return out
end
-- The spell that names each technique (Icons.lua), and the ones that the damage meter counts under another number
-- (Review.lua).
D.books={bookFire=25306,bookFrost=25304,bookMissiles=25345}
local learned={Fireball="bookFire",["Fireball burn"]="bookFire",Frostbolt="bookFrost",["Arcane Missiles"]="bookMissiles"}
local icons={Shoot=5019,["Arcane Blast"]=1239700,["Arcane Missiles"]=10212,["Arcane Wrath"]=1326082,["Fire Blast"]=10199,Fireball=10151,["Fireball burn"]=10151,Pyroblast=18809,["Pyroblast burn"]=18809,
 Scorch=10207,Ignite=412538,["Frostfire Bolt"]=1237313,["Frostfire Bolt burn"]=1237313,Frostbolt=10181,["Cone of Cold"]=10161,["Ice Lance"]=1240047,Blizzard=10187,Flamestrike=10216,["Flamestrike burn"]=10216,["Ice Barrier"]=13033,
 Blink=1953,Evocation=12051,["Arcane Power"]=12042,["Presence of Mind"]=12043,Combustion=11129,["Cold Snap"]=12472,["Read Leyline"]=1259705,["Mana gem"]=10058}
function D.icon(name,b) return learned[name] and b.options[learned[name]] and D.books[learned[name]] or icons[name] end
function D.meter(name,b) return name=="Arcane Missiles" and (b.options.bookMissiles and 25346 or 10274) or name=="Blizzard" and 1279949 or name=="Flamestrike burn" and 1279990 or nil end
-- What a review of a real fight looks for: the spell, and the talent that gives it.
D.cooldowns={{12042,"arcanePower"},{11129,"combustion"},{12043,"presenceOfMind"}}

function D.fight(c,f,own,k)
 local p=c.profile
 local T,o=p.talents,p.options
 local rows=D.known(p,spells)
 local low=p.level<60
 local BEFORE,AFTER,FREE,BUSY=D.BEFORE,D.AFTER,D.FREE,D.BUSY
 local style=o.style
 local roll,now,soon,record=k.roll,k.now,k.soon,k.record
 local stack,count,set,raise,seen,seenUp=k.stack,k.count,k.set,k.raise,k.seen,k.seenUp
 local wear,shed,usable,ready,others,left,cost,shorter=k.wear,k.shed,k.usable,k.ready,k.others,k.left,k.cost,k.shorter
 local full=p.mana
 local crowd=k.crowd
 local manaflare=(p.sets[2098] or 0)>=5
 local book={fireball=o.bookFire,frostbolt=o.bookFrost,missile=o.bookMissiles,arcaneMissiles=o.bookMissiles}
 if style=="frostMana" then style="frost" end

 -- ---- states
 local charges=stack(A.arcaneCharge.stacks,A.arcaneCharge.dur)
 local barrage=stack(1,A.missileBarrage.dur)
 local clear=stack(1,A.clearcasting.dur)
 local heat=stack(A.heatingUp.stacks,A.heatingUp.dur)
 local fingers=stack(max(1,V(T,"fingersOfFrost",1)),A.fingersOfFrost.dur)
 local chill=stack(A.wintersChill.stacks,A.wintersChill.dur)
 local scorched=stack(A.fireVulnerability.stacks,A.fireVulnerability.dur)
 local grants=0 -- how many times Fingers of Frost came: a use can tell whether it came again meanwhile
 local mindful=false -- Presence of Mind
 local combustion,crits=0,0 -- points of crit gathered, critical strikes left

 -- ---- Arcane Charge: spell power from Intellect, for 18 s from the first
 local step=A.arcaneCharge.e[1]/100*p.intellect
 local held=0
 local more={sp=step}
 local charging={dur=A.arcaneCharge.dur,fade=function() k.buff(more,-held);held=0;set(charges,0) end,reset=function() held=0 end}
 -- Intellect that comes or goes moves the charges with it.
 own.wits=function(points)
  points=A.arcaneCharge.e[1]/100*points
  if held>0 then k.buff({sp=points},held) end
  step=step+points;more.sp=step
 end
 local function charge()
  if held==0 then wear(charging) end
  if held<4 then held=held+1;k.buff(more,1) end
  raise(charges,1,true)
 end

 -- ---- multipliers of the moment
 local vulnerable=A.fireVulnerability.e[1]/100
 local power=V(T,"firePower")/100
 local burning={} -- the fire effects that Fire Power counts, besides the debuff of Scorch
 local function fire()
  local n=count(scorched)
  local m=1+vulnerable*n
  if power>0 then
   n=n>0 and 1 or 0
   for i=1,#burning do if burning[i].left>0 then n=n+1 end end
   if n>4 then n=4 end
   m=m*(1+power*n)
  end
  return m
 end
 own.bolt=function(school) return school=="fire" and 1+vulnerable*count(scorched) or 1 end
 local shield,frigid={dur=A.iceBarrier.dur},{dur=A.frigidPower.dur}
 local barrierUp,frigidUp=1+A.iceBarrier.e[1]/100,1+A.frigidPower.e[1]/100
 local function frost() return (shield.on and barrierUp or 1)*(frigid.on and frigidUp or 1) end
 local shatter=V(T,"shatter")
 -- Fingers of Frost: the next spells find a frozen target.
 local function frozen() return count(fingers)>0 end
 -- Revelation: the next spell strikes critically. Arcane Missiles keep it until one of them has struck, or until they
 -- end when it came while they were flying.
 local surely={dur=15}
 local shooting,came=false,false
 own.sure=function(dur) if not surely.on then came=shooting end;wear(surely,dur) end
 local function spent() shed(surely) end
 local potency=0 -- Hazza'rah's Charm of Magic
 local charm={dur=A.arcanePotency.dur,start=function() potency=1 end,fade=function() potency=0 end,reset=function() potency=0 end}
 own.item=function(key) if key=="arcanePotency" then wear(charm) end end
 local function sureOf(fiery,frozenToo)
  return function()
   if surely.on then return 100 end
   return (fiery and combustion or 0)+(frozenToo and shatter>0 and count(fingers)>0 and shatter or 0)
  end
 end
 local coldCrit,fireCrit=sureOf(false,true),sureOf(true,true)
 local arcaneCrit=coldCrit

 -- ---- Clearcasting: one roll for each spell that lands, at most one per second
 local free=V(T,"arcaneConcentration")/100
 local freeAt,freeSpell,freeTime=0,nil,-1
 own.free=free>0 and function() return count(clear)>0 end or nil
 local function clearing() raise(clear,1) end
 local function concentrate(S,part)
  local t=now()
  if S==freeSpell and t==freeTime then return end
  freeSpell,freeTime=S,t
  if roll("clearcasting")<free*(part or 1) and t>=freeAt then freeAt=t+1;soon(clearing) end
 end

 -- ---- Missile Barrage, Heating Up, Master of Elements
 local barrageChance=V(T,"missileBarrage")/100
 -- It rolls as the cast ends, whether the spell hits or not.
 local function barrages(chance) if barrageChance>0 and roll("barrage")<chance then raise(barrage,1) end end
 local function halfBarrage() barrages(barrageChance/2) end
 local elements=V(T,"masterOfElements")/100
 local refund=0
 local function refunded() k.gain(refund);refund=0 end
 -- Of two critical strikes at one instant, the first alone gives mana back.
 local function element(S) if elements>0 and refund==0 then refund=S.raw*elements;soon(refunded) end end
 local heats=0
 local function heated() raise(heat,heats);heats=0 end
 local function warm(n) if T.heatingUp then if heats==0 then soon(heated) end;heats=heats+n end end

 -- ---- Ignite: a share of each critical strike of fire, over four seconds, added to what was still to burn. Each enemy has its own.
 local ember=V(T,"ignite")/100*DeltaSimEngine.Made(p.target.level)
 local ignites,flames={},{}
 local function ignite(i) flames[i]=0;ignites[i]=k.burn(2,2,{name="Ignite",stream=i>1 and "Ignite "..i or nil,tick=function() return flames[i] end}) end
 if ember>0 then ignite(1) end
 local function kindle(amount,i)
  local one=ignites[i]
  if not one then return end
  flames[i]=((one.left>0 and flames[i]*one.left or 0)+amount*ember)/2
  one.start()
 end

 -- ---- Combustion: ten points of crit for each fire spell that lands, until three critical strikes
 local burnout,most=nil,A.combustion.stacks+(manaflare and 1 or 0)
 local function combust(critical)
  if crits==0 then return end
  if combustion<100 then combustion=combustion+10 end
  if critical then
   crits=crits-1
   if crits==0 then combustion=0;burnout.at=now()+burnout.wait;burnout.clock.at=max(burnout.clock.at,now()+burnout.wait) end
  end
 end
 -- What any spell of fire does as it lands.
 local function blaze(S,amount,critical)
  combust(critical)
  if critical then kindle(amount,S.foe or 1);element(S) end
 end

 -- ---- Fingers of Frost and Winter's Chill
 local fingerChance=T.fingersOfFrost and V(T,"fingersOfFrost",2)/100+(manaflare and A.manaflare.e[3]/100 or 0) or 0
 local bite=fingerChance>0 and V(T,"frostbite")/100 or 0
 if bite>0 then fingerChance=max(0,(fingerChance-bite)/(1-bite)) end
 local given=nil -- the spell that gave the charges as it was cast uses none
 local function grant(S)
  if S and S.flight==0 then given=S end
  raise(fingers,2);set(fingers,min(fingers.limit,2));grants=grants+1
 end
 local function chills(S)
  if fingerChance>0 and roll("fingers of frost")<fingerChance then grant(S) end
 end
 local function bites(S) if bite>0 and roll("frostbite")<bite then given=S or given;grant() end end
 local cold=V(T,"wintersChill",2)/100
 local function chilled() raise(chill,1) end
 local known={} -- the charges that the running batch takes: how many grants each had seen
 local function thaw()
  if table.remove(known,1)==grants then set(fingers,max(0,count(fingers)-1)) end
 end

 -- ---- the spells. Below level 60 one that no rank offers is not there.
 local S={}
 local function spell(key,how)
  local row=rows[not low and book[key] and key.."Book" or key]
  S[key]=row and k.spell(row,how) or nil
  return S[key]
 end
 if T.arcaneBlast then
  spell("arcaneBlast",{before=charge,price=function() return 1+count(charges) end,sure=arcaneCrit,done=function() barrages(barrageChance) end})
 end
 spell("missile",{name="Arcane Missiles",sure=function() return arcaneCrit()+5*potency end,harmful=false,
  leave=function() if count(fingers)>0 then set(fingers,max(0,count(fingers)-1)) end end,
  land=function(_,critical) if critical and shooting and surely.on then soon(spent) end end})
 local missiles=S.missile
 local plainCrit=missiles and missiles.critMult
 local function shoot()
  if potency>0 then missiles.critMult=plainCrit+.25 else missiles.critMult=plainCrit end
  k.send(missiles)
  k.cast(missiles)
 end
 local volley=missiles and rows.arcaneMissiles.dur/rows.arcaneMissiles.every -- three missiles at the first rank, four at the second
 if missiles then missiles.part=1/6 end
 -- leaves: what follows a channel is damage over time for the reference, that Touch of the Grave hears as it starts.
 spell("arcaneMissiles",{name="Arcane Missiles",channeled=true,leaves=true,price=function() return count(barrage)>0 and 0 or 1 end,
  act=function(paid)
   k.landed(S.arcaneMissiles,0,false,true)
   shooting=true
   k.start(S.arcaneMissiles,count(barrage)>0 and .5 or 1,volley,shoot,function() shooting=false;if came and surely.on then shed(surely) end end,paid>0)
  end,
  done=function() if count(barrage)>0 then set(barrage,0) end end})
 if missiles then S.arcaneMissiles.part=1/6 end
 if T.arcaneWrath then
  local share=A.arcaneWrath.e[1]/100*full
  spell("arcaneWrath",{sure=arcaneCrit,power=function() return share end,quick=function() return mindful and 0 or 1 end,
   done=halfBarrage})
 end
 local function still() return mindful and 0 or 1 end
 local cursed=p.target.curseOfElements and 1.10 or 1
 -- Damage over time of a fire spell: no spell power for Fireball nor Frostfire Bolt, and it can strike critically.
 local function trail(key,name,scale)
  if not S[key] then return end
  local row,base=S[key].row,S[key]
  local d=row.dot
  local mult=1
  for talent,effect in pairs(row.talents.ticks or {}) do mult=mult*(1+V(T,talent,effect)/100) end
  mult=mult*cursed*(p.steadyMult or 1)
  return k.burn(d.period,d.count,{name=name,critMult=base.critMult,crit=function() return base.critStatic+(combustion or 0) end,
   tick=function() return ((d.tick+(d.coef or 0)*k.spellPower("fire"))*mult*scale()+(d.coef or 0)*k.taken()*cursed*fire()) end})
 end
 spell("scorch",{sure=fireCrit,scale=fire,weak=fire,quick=still,land=function(amount,critical)
  if roll("improved scorch")*100<V(T,"improvedScorch") then raise(scorched,1) end
  blaze(S.scorch,amount,critical)
  if critical then warm(1) end
 end})
 spell("fireBlast",{sure=fireCrit,scale=fire,weak=fire,land=function(amount,critical) blaze(S.fireBlast,amount,critical);warm(critical and 2 or 1) end})
 local trails,ash,rime
 spell("fireball",{sure=fireCrit,scale=fire,weak=fire,quick=still,land=function(amount,critical)
  blaze(S.fireball,amount,critical);trails.start()
  if critical then warm(1) end
 end,done=halfBarrage})
 trails=trail("fireball","Fireball burn",function() return k.ticks()*fire() end)
 if T.pyroblast then
  local quicker=A.heatingUp.e[1]/100
  spell("pyroblast",{sure=fireCrit,scale=fire,weak=fire,quick=function() return mindful and 0 or 1+quicker*count(heat) end,
   land=function(amount,critical) blaze(S.pyroblast,amount,critical);ash.start() end,
   done=function() if not mindful then set(heat,0) end end})
  ash=trail("pyroblast","Pyroblast burn",function() return k.ticks()*fire()*(1+k.pierced()) end)
 end
 if ignites[1] then burning[#burning+1]=ignites[1] end
 if trails then burning[#burning+1]=trails end
 if ash then burning[#burning+1]=ash end
 spell("frostfireBolt",{sure=fireCrit,scale=function() return fire()*frost() end,weak=fire,quick=still,leave=function() bites(S.frostfireBolt) end,
  land=function(amount,critical)
   blaze(S.frostfireBolt,amount,critical);rime.start();chills(S.frostfireBolt)
   if critical then warm(1) end
  end,done=halfBarrage})
 rime=trail("frostfireBolt","Frostfire Bolt burn",function() return frost()*fire()*(1+k.pierced()) end)
 spell("frostbolt",{sure=coldCrit,scale=frost,quick=still,leave=function() bites(S.frostbolt) end,
  land=function(amount,critical)
   chills(S.frostbolt)
   if cold>0 and roll("winter's chill")<cold then soon(chilled) end
   if critical then element(S.frostbolt) end
  end,done=halfBarrage})
 if T.iceLance then
  local shards=1+A.iceLance.e[1]/100
  spell("iceLance",{sure=coldCrit,still=true,scale=function() return frost()*(frozen() and shards or 1) end,
   leave=function() if cold>0 and frozen() and roll("winter's chill lance")<cold then soon(chilled) end end,
   land=function(amount,critical) if critical then element(S.iceLance) end end})
 end
 local colder,deeper=A.wintersChill.e[1]/100,A.wintersChill.e[2]/100
 spell("coneOfCold",{sure=coldCrit,scale=function(main) return frost()*(main and 1+colder*count(chill) or 1) end,
  weak=function(main) return main and 1+colder*count(chill) or 1 end,
  more=function(main) return main and deeper*count(chill) or 0 end,act=function() k.sweep(S.coneOfCold) end,
  land=function(amount,critical,main)
   bites(S.coneOfCold);chills(S.coneOfCold)
   if critical then element(S.coneOfCold) end
   if main and count(chill)>0 then set(chill,0) end
  end})
 -- Each second is a spell of its own: Revelation, Insight and Wrath of Cenarius hear it, the other pieces do not (echo).
 spell("blizzardTick",{name="Blizzard",scale=frost,harmful=false,proc=true,echo=true,sure=function() return surely.on and 100 or 0 end,land=function() if T.improvedBlizzard then bites();chills() end end})
 spell("blizzard",{name="Blizzard",channeled=true,leaves=true,act=function(paid)
  for i=1,k.targets() do k.landed(S.blizzard,0,false,i==1,1) end
  k.start(S.blizzard,1,8,function() if k.sweep(S.blizzardTick) and surely.on then spent() end end,nil,paid>0)
 end})
 -- Flamestrike, for the lists that strike a single enemy: a blow on each, then the ground burns them every two seconds. What hears a hit
 -- hears those too. Fire Power counts what burns on the enemy that is struck.
 local ground=0 -- until when it burns
 local useStrike=crowd>=3 and style~="frost" and not low and not o.noFlamestrike
 if useStrike then
  if ember>0 then for i=2,crowd do ignite(i) end end
  local function among(key) return function(main)
   if main then return fire() end
   local one=ignites[S[key].foe]
   return one and one.left>0 and 1+power or 1
  end end
  local function scorches(key) return function(amount,critical) blaze(S[key],amount,critical) end end
  -- Revelation does not name the burns: they neither gain from it nor use it.
  spell("flamestrikeTick",{name="Flamestrike burn",harmful=false,unpierced=true,sure=function() return combustion end,scale=among("flamestrikeTick"),weak=among("flamestrikeTick"),land=scorches("flamestrikeTick")})
  local burns=k.pulses(function() k.sweep(S.flamestrikeTick) end)
  spell("flamestrike",{sure=fireCrit,scale=among("flamestrike"),weak=among("flamestrike"),quick=still,land=scorches("flamestrike"),
   act=function() k.sweep(S.flamestrike);ground=now()+8;burns(4,2) end})
 end
 if T.iceBarrier then
  spell("iceBarrier",{harmful=false,act=function() wear(shield);wear(frigid) end})
 end
 spell("blink",{harmful=false,act=function() f.distance=0 end})
 spell("evocation",{harmful=false,act=function()
  k.regen(1,1+A.evocation.e[1]/100)
  own.hold=function() return left()>=.99*full end
  k.start(S.evocation,1,8,function() end,function() k.regen() end,false)
 end})
 if S.evocation and (p.sets[526] or 0)>=2 then S.evocation.cd=S.evocation.cd+A.evocationSet.e[1]/1000 end
 -- Read Leyline: half a second for half more mana back during fifteen. Innervate ends it and keeps it from coming.
 local energized={dur=15,start=function() k.boost(1.5) end,fade=function() k.boost(1/1.5) end}
 if p.race=="HighOrderSkyborne" and D.quick(p,120) then
  S.leyline=k.spell({id=1259705,name="Read Leyline",school="arcane",cast=.5,gcd=1.5,cd=120},{harmful=false,act=function() wear(energized) end})
  own.innervated=function() shed(energized) end
 end

 -- ---- what every spell does as it starts, as it lands, as it is over
 own.begins=function(one)
  -- Missiles that Missile Barrage pays for keep Clearcasting.
  if count(clear)>0 and not (one==S.arcaneMissiles and count(barrage)>0) then set(clear,0) end
 end
 own.landed=function(one) if free>0 and not one.proc then concentrate(one,one.part) end end
 own.done=function(one)
  if one.castTime>0 and mindful then mindful=false;own.mind.at=now()+A.presenceOfMind.cd;own.mind.clock.at=max(own.mind.clock.at,own.mind.at) end
  if one.harmful then
   if surely.on and not one.channeled then shed(surely) end
   if given==one then given=nil
   elseif not one.channeled and count(fingers)>0 then known[#known+1]=grants;soon(thaw) end
  end
 end

 -- ---- the abilities beside the spells
 local category=k.clock(1151)
 local slow=D.quick(p,180) -- is what comes back in three minutes and more played?
 if T.presenceOfMind and slow then
  own.mind={at=0,clock=category}
  if style~="arcane" and style~="arcaneFire" then
   k.major({name="Presence of Mind",category=1151,categoryCd=0,fits=function() return not mindful and own.mind.at<=now() end,play=function() mindful=true end})
  end
 end
 local function mindReady() local one=own.mind;return one and not o.noMind and not mindful and one.at<=now() and one.clock.at<=now() end
 local might={mods={direct=1.3,ticks=1.3,price=1.3},dur=A.arcanePower.dur}
 if T.arcanePower and slow then k.major({name="Arcane Power",cd=A.arcanePower.cd+(manaflare and A.manaflare.e[1]/1000 or 0),play=function() wear(might) end}) end
 if T.combustion and slow then
  burnout=k.major({name="Combustion",category=1151,categoryCd=0,fits=function() return crits==0 end,play=function() crits,combustion=most,10 end})
  burnout.wait=A.combustion.cd
 end
 -- One gem of each kind, the best first.
 local gems,used={"ruby","citrine","jade","agate"},0
 if not o.noGems and not low then
  for i,key in ipairs(gems) do
   local a=A[key]
   k.major({name="Mana gem",category=1153,categoryCd=120,fits=function() return used==i-1 and left()+a.mana[2]<=full end,
    play=function() used=i;k.gain(a.mana[1]+(a.mana[2]-a.mana[1])*roll("gem")) end})
  end
 end
 local snap={at=0,r=T.coldSnap and slow and record("Cold Snap")}
 local function coldSnap()
  snap.at=now()+A.coldSnap.cd
  S.coneOfCold.clock.at=0
  if S.iceBarrier then S.iceBarrier.clock.at=0 end
  snap.r.casts=snap.r.casts+1
 end

 -- ---- the lists of priorities
 local line=0 -- where the spell that waits was chosen
 local after -- a spell that follows another: Evocation after Read Leyline
 -- Evocation, once Read Leyline has begun for those who have it. It never goes before the running cast has landed.
 local function restore(mode)
  if o.noEvocation then return end
  local one=S.leyline
  if one and energized.on~=true then
   local at=mode~=AFTER and mode~=BUSY and not (own.innervate and own.innervate.on) and usable(one)
   if at then line=0;after=S.evocation;return one,at end
   if ready(one) then return end
  end
  if mode==BEFORE or mode==BUSY then return end
  local at=usable(S.evocation)
  if at then return S.evocation,at end
 end
 local function follow(mode)
  if mode==BEFORE or mode==BUSY then return end
  local one=after
  after=nil
  local at=usable(one)
  if at then return one,at end
 end
 local function go(one,mode,at)
  if mode==AFTER or mode==BUSY or not one then return end
  local when=usable(one)
  if when then line=at;return one,when end
 end
 local function share() return left()/full end
 local useBlast=not o.noFireBlast
 local wrath=S.arcaneWrath
 -- Presence of Mind and Arcane Wrath go together, ahead of a spell chosen lower in the list. Without that talent Arcane Wrath goes alone
 -- there, before the charges of Arcane Blast.
 local function sudden(mode,at)
  if not T.presenceOfMind then return go(wrath,mode,at) end
  if mode==BEFORE or mode==BUSY or mode==AFTER and line<=at or not wrath or not mindReady() then return end
  local when=ready(wrath)
  if not when then return end
  mindful=true
  record("Presence of Mind").casts=record("Presence of Mind").casts+1
  if usable(wrath) then return wrath,when end
 end
 -- Flamestrike goes first when it lands on a ground that burns no more.
 local function strew(mode)
  local one=S.flamestrike
  if not useStrike or k.casting()==one or k.targets()<3 or shorter(k.castTime(one),ground-now()) then return end
  return go(one,mode,1)
 end
 local lists={}
 function lists.arcane(mode)
  local one,at
  if after then one,at=follow(mode);if one then return one,at end end
  one,at=strew(mode);if one then return one,at end
  if share()<=.10 then one,at=restore(mode);if one then return one,at end end
  local blast,wave=seenUp(barrage),wrath and ready(wrath)
  if (mode==AFTER or mode==FREE) and (blast or wave or not wrath and barrageChance==0) and others() then return true end
  if blast then one,at=go(S.arcaneMissiles,mode,3);if one then return one,at end end
  if wave then one,at=sudden(mode,4);if one then return one,at end end
  one,at=go(wrath,mode,5);if one then return one,at end
  if useBlast then one,at=go(S.fireBlast,mode,6);if one then return one,at end end
  return go(S.arcaneBlast or S.frostbolt,mode,7)
 end
 function lists.arcaneFire(mode)
  local one,at
  if after then one,at=follow(mode);if one then return one,at end end
  one,at=strew(mode);if one then return one,at end
  local running=k.casting()
  if T.heatingUp and seen(heat)==3 and running~=S.pyroblast then one,at=go(S.pyroblast,mode,1);if one then return one,at end end
  if useBlast and ready(S.fireBlast,.2) then one,at=go(S.fireBlast,mode,2);if one then return one,at end end
  if share()<=.10 then one,at=restore(mode);if one then return one,at end end
  local blast,wave=seenUp(barrage),wrath and ready(wrath)
  if (mode==AFTER or mode==FREE) and (blast or wave or not wrath and barrageChance==0) and others() then return true end
  if blast then one,at=go(S.arcaneMissiles,mode,5);if one then return one,at end end
  if wave then one,at=sudden(mode,6);if one then return one,at end end
  if mode==AFTER or mode==BUSY then return end
  local n=count(charges)
  local AB=S.arcaneBlast
  if AB and (n<3 or shorter(charging.till-now(),k.castTime(AB)) or running~=AB and n<4) then one,at=go(AB,mode,7);if one then return one,at end end
  one,at=go(wrath,mode,8);if one then return one,at end
  if AB and share()>=.20+.013*(f.duration-now()) then one,at=go(AB,mode,9);if one then return one,at end end
  return go(S.scorch,mode,10)
 end
 -- The debuff of Scorch is kept at five, and renewed before its last five seconds.
 local function scorching(running)
  if V(T,"improvedScorch")==0 or o.noScorch then return false end
  local n=count(scorched)
  return (n<5 or shorter(scorched.till-now(),5)) and (n<4 or running~=S.scorch)
 end
 local function ripe() return V(T,"improvedScorch")==0 or o.noScorch or seen(scorched)==5 end
 function lists.fire(mode)
  local one,at
  if after then one,at=follow(mode);if one then return one,at end end
  one,at=strew(mode);if one then return one,at end
  local running=k.casting()
  local pyro=S.pyroblast
  if left()<cost(pyro or S.fireball) then one,at=restore(mode);if one then return one,at end end
  if T.heatingUp and pyro and count(heat)==3 and running~=pyro then one,at=go(pyro,mode,2);if one then return one,at end end
  if useBlast and ready(S.fireBlast,.2) then one,at=go(S.fireBlast,mode,3);if one then return one,at end end
  if scorching(running) then one,at=go(S.scorch,mode,4);if one then return one,at end end
  if (mode==AFTER or mode==FREE) and ripe() and others() then return true end
  if mode==AFTER or mode==BUSY then return end
  local AB=S.arcaneBlast
  if AB and not o.noBlast and running~=AB and (count(charges)==0 or shorter(charging.till-now(),k.castTime(AB))) then one,at=go(AB,mode,6);if one then return one,at end end
  if barrageChance>0 and seenUp(barrage) then one,at=go(S.arcaneMissiles,mode,7);if one then return one,at end end
  if not useBlast or not shorter(S.fireBlast.clock.at-now(),k.castTime(S.fireball)) then one,at=go(S.fireball,mode,8);if one then return one,at end end
  return go(S.scorch,mode,9)
 end
 function lists.frostfire(mode)
  local one,at
  if after then one,at=follow(mode);if one then return one,at end end
  one,at=strew(mode);if one then return one,at end
  local running=k.casting()
  local pyro=S.pyroblast
  if left()<cost(pyro or S.frostfireBolt) then one,at=restore(mode);if one then return one,at end end
  if scorching(running) then one,at=go(S.scorch,mode,2);if one then return one,at end end
  if (mode==AFTER or mode==FREE) and ripe() and others() then return true end
  if T.heatingUp and pyro and count(heat)==3 and running~=pyro then one,at=go(pyro,mode,4);if one then return one,at end end
  if useBlast and seen(fingers)<2 then one,at=go(S.fireBlast,mode,5);if one then return one,at end end
  return go(S.frostfireBolt,mode,6)
 end
 -- The cooldown of Cone of Cold is wiped once it has started. Cold Snap needs neither turn nor mana, but it waits for
 -- the running cast.
 local gifted=fingerChance>0 or bite>0
 local function snapping(mode,rest)
  if not snap.r or mode==BEFORE or mode==AFTER or snap.at>now() or shorter(S.coneOfCold.clock.at-now(),rest) then return false end
  coldSnap()
  return true
 end
 local useCone,useLance,useBarrier=not o.noCone,not o.noLance,not o.noBarrier
 function lists.frost(mode)
  local one,at
  if after then one,at=follow(mode);if one then return one,at end end
  if share()<=.05 then one,at=restore(mode);if one then return one,at end end
  if (mode==AFTER or mode==FREE) and (not gifted or seenUp(fingers)) and others() then return true end
  if mode==AFTER then return end
  if crowd>=3 and not o.noBlizzard and k.targets()>=3 then
   local gift=seen(fingers)>=1
   if gift then
    one,at=go(S.coneOfCold,mode,3);if one then return one,at end
    one,at=go(S.iceLance,mode,3);if one then return one,at end
   end
   if snapping(mode,5) then return true end
   if S.iceBarrier and useBarrier and not shield.on then one,at=go(S.iceBarrier,mode,3);if one then return one,at end end
   one,at=go(S.blizzard,mode,3);if one then return one,at end
  end
  if snapping(mode,7) then return true end
  if useCone and seen(chill)==5 then one,at=go(S.coneOfCold,mode,5);if one then return one,at end end
  if useLance and S.iceLance and count(fingers)==1 and k.casting()==S.frostbolt then one,at=go(S.iceLance,mode,6);if one then return one,at end end
  if S.iceBarrier and useBarrier and (not frigid.on or not shorter(3,frigid.till-now())) then one,at=go(S.iceBarrier,mode,7);if one then return one,at end end
  return go(S.frostbolt,mode,8)
 end
 own.list=lists[style=="arcaneFire" and "arcaneFire" or style=="arcane" and "arcane" or style=="fire" and "fire" or style=="frostfire" and "frostfire" or "frost"]

 -- ---- below level 60: what real Mages cast at one creature (docs/AVANT-60.md), by the tree that holds the most talents. What a list does
 -- without: anything that comes back in two minutes or more, Evocation, the gems. The wand goes on when the mana is short.
 local opening
 if low then
  local wand=k.wand(1+V(T,"wandSpecialization")/100)
  local finishing=wand and o.finishing or 0
  local AB=S.arcaneBlast
  local build=o.charges or 2 -- how many charges are gathered before the other spells
  -- The spell between the others, then the one that leaves first. Arcane: a volley of missiles, that he pays for when no Missile Barrage
  -- does: five or six a minute in the logs, and hardly a bolt. Fire: Scorch for who has Improved Scorch. Each one takes less time on a whole
  -- creature than the bolt it replaces.
  local bolt,ball=S.frostbolt or S.fireball,S.fireball or S.frostbolt
  local main,first=bolt,bolt
  if style=="arcane" or style=="arcaneFire" then main,first=S.arcaneMissiles or bolt,wrath or AB or bolt
  elseif style~="frost" then main,first=V(T,"improvedScorch")>0 and S.scorch or ball,ball end
  local function low60(own)
   return function(mode)
    if (mode==AFTER or mode==FREE) and others() then return true end
    if mode==AFTER or mode==BUSY then return end
    local one,at
    if finishing>0 and f.duration-now()<=finishing then return go(wand,mode,1) end
    if barrageChance>0 and S.arcaneMissiles and seenUp(barrage) then one,at=go(S.arcaneMissiles,mode,2);if one then return one,at end end
    one,at=own(mode);if one then return one,at end
    one,at=go(main,mode,8);if one then return one,at end
    return go(wand,mode,9)
   end
  end
  local early={}
  -- A Mage of Frost sends an Ice Lance behind a Frostbolt that finds the target frozen, once a single charge is left. Until level 30 his
  -- Fire Blast helps too: half of them cast it, and a creature takes up to six per cent less time.
  early.frost=low60(function(mode)
   local one,at
   if useCone and S.coneOfCold and seen(chill)==5 then one,at=go(S.coneOfCold,mode,3);if one then return one,at end end
   if useLance and S.iceLance and count(fingers)==1 and k.casting()==S.frostbolt then one,at=go(S.iceLance,mode,4);if one then return one,at end end
   if S.iceBarrier and useBarrier and (not frigid.on or not shorter(3,frigid.till-now())) then one,at=go(S.iceBarrier,mode,5);if one then return one,at end end
   if p.level<30 and useBlast and S.fireBlast and ready(S.fireBlast,.2) then return go(S.fireBlast,mode,6) end
  end)
  early.fire=low60(function(mode)
   local one,at
   local pyro=S.pyroblast
   if T.heatingUp and pyro and count(heat)==3 and k.casting()~=pyro then one,at=go(pyro,mode,3);if one then return one,at end end
   if useBlast and S.fireBlast and ready(S.fireBlast,.2) then return go(S.fireBlast,mode,4) end
  end)
  early.arcane=low60(function(mode)
   local one,at
   if AB and (count(charges)+(k.casting()==AB and 1 or 0)<build or count(charges)>0 and shorter(charging.till-now(),k.castTime(AB))) then one,at=go(AB,mode,3);if one then return one,at end end
   one,at=go(wrath,mode,4);if one then return one,at end
   if useBlast and S.fireBlast and ready(S.fireBlast,.2) then return go(S.fireBlast,mode,5) end
  end)
  own.list=early[style] or early[style=="frostfire" and "fire" or style=="arcaneFire" and "arcane" or "frost"]
  -- The first long spell leaves as the fight begins. The creature runs to him: five yards away on the average of twenty seconds, slowed or
  -- not, within the reach of Cone of Cold.
  opening=function()
   f.distance=5
   if first then k.open(first) end
  end
 end

 -- ---- the start. The first long spell ends as the fight begins; a frost Mage is shielded, sends a Frostbolt and
 -- blinks to the enemy, where Cone of Cold reaches.
 own.reset=function()
  shooting,came=false,false
  step=A.arcaneCharge.e[1]/100*p.intellect;more.sp=step
  held,grants,mindful,combustion,crits,refund,heats,ground,used,potency,given,after,line=0,0,false,0,0,0,0,0,0,0,nil,nil,0
  freeAt,freeSpell,freeTime=0,nil,-1
  snap.at=0
  if own.mind then own.mind.at=0 end
  for i=#known,1,-1 do known[i]=nil end
  k.regen()
  if opening then opening()
  elseif own.list==lists.frost then own.prologue()
  else k.open(own.list==lists.arcane and (wrath or S.frostbolt) or own.list==lists.arcaneFire and (wrath or S.scorch) or S.pyroblast or S.fireball) end
 end
 local bolt=S.frostbolt
 local scene=0
 local reset=own.reset
 if own.list==lists.frost then
  own.reset=function()
   scene=0
   reset()
  end
 end
 own.prologue=function()
  scene=scene+1
  local lead=k.castTime(bolt)+20/bolt.flight
  if scene==1 then
   k.from(S.iceBarrier and useBarrier and -(lead+1.5) or -lead+.05)
   if not (S.iceBarrier and useBarrier) then scene=2 end
  elseif scene==2 then k.begin(S.iceBarrier);k.look(-lead+.05)
  elseif scene==3 then k.begin(bolt)
  elseif scene==4 then k.begin(S.blink) end
 end
end
