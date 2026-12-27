-- The healers: what a caster who heals does not share with one who hurts. The clock is the same (CasterEngine.lua) and so is the sheet
-- (CasterProfiles.lua): a heal is a spell that healing power feeds, that never misses and that nobody resists. This file says what a piece
-- gives to heals, how a healer counts his mana, and which side of the class is in place. What he casts is in the file of his class
-- (PriestHeal.lua). docs/PRETRE.md, docs/CLASSES.md
--
-- What the pages can read:
--  S.mana.heals     this side is in place (S.mana is class.combat). S.unit is "HPS".
--  res.mean         the healing per second that he can keep up until the end of the fight, shields counted. Nobody says how much of it was
--                   needed: it is what his spells can heal, not what a meter would show.
--  res.beside.spell the healing of the spell that he fills with, its critical strikes counted: his strength, whatever his mana.
--  res.beside.lasts the seconds that his mana would last if he never waited, no more than ten minutes.
--  res.beside.waits the share of the fight, in per cent, that he spends waiting for his mana.
--  D.healer.plan    see below: what to cast while he has mana in advance, and what to cast when he is short.
local class=DeltaSimClasses and DeltaSimClasses.active
local D=class and class.combat
if not D or not D.caster then return end
local M,db,X=DeltaSimProfiles,DeltaSimCatalog,DeltaSimCasters
local min,max,floor=math.min,math.max,math.floor
local H={}
D.healer=H

-- ---- two sides of one class. Each table and each function that a healer reads in another way is changed for his own when his role comes
-- (Roles.lua), and comes back with the other one.
local sides={}
function H.own(owner,word,value) sides[#sides+1]={owner,word,value} end
function D.turn(heals)
 heals=heals==true and H.fights==true or nil
 if D.heals==heals then return false end
 D.heals=heals
 for _,q in ipairs(sides) do local owner,word=q[1],q[2];q[3],owner[word]=owner[word],q[3] end
 return true
end

-- ---- what a piece gives to heals, in the layout of Casters.lua. The rows of that file hold what an effect gives to blows.
-- What a drink, an oil or a blessing adds to heals (tools/heal_bench.go, the statistics of a character who takes it alone).
for id,n in pairs({[20744]=8,[20745]=10,[20746]=16,[20747]=20,[20750]=24,[22239]=44,[23211]=44,[249865]=2,[249866]=7,[249867]=11,[249868]=22,[249869]=33,[249870]=44,
 [250330]=10,[250331]=20,[250332]=30,[250333]=40}) do
 local row=db.consumes[id]
 if row then row.stats=M.copy(row.stats or {});row.stats.heal=n end
end
for name,n in pairs({atieshPriest=62,atieshWarlock=33}) do db.buffs[name].heal=n end
-- The page of a healer in WoWSims (ui/specs/priest/healer/builds): who is with him, what he drinks.
H.own(M,"raid",{arcaneIntellect=true,markOfTheWild=true,powerWordFortitude=true,prayerOfSpirit=true,greaterBlessingOfKings=true,greaterBlessingOfWisdom=true,manaSpringTotem=true})
H.own(M,"food",{[12662]=true,[13444]=true,[249869]=true,[250328]=true,[250333]=true,[250337]=true,[250338]=true,[250341]=true,[250351]=true})
H.own(D,"oil",20747)
-- Every set gives what its spells say (Armory.lua).
H.own(X,"sets",db.setGives);H.own(db,"sets",db.setGives);H.own(X,"against",{})
-- The profile of who heals: his power is that of heals, with what a talent makes of his Spirit (guidance); nothing misses, nothing resists.
function H.settle(p,guidance)
 p.heals=true
 p.guidance=guidance or 0
 p.sp=(p.stats.heal or 0)+p.guidance*p.spirit
 p.spellHit,p.pierce=100,0
 for word in pairs(p.power) do p.power[word],p[word]=0,0 end
 p.buffs.judgementOfWisdom,p.target.curseOfElements,p.bomb=nil,nil,nil
end

-- ---- how a healer counts his mana. In a short fight it holds, and only the strongest heals matter. In a long one it runs out: he then has
-- to choose between what heals fast and what heals much for its price, and to wait at times. One number settles all of it: what a point of
-- mana is worth in healing. A heal is worth what it heals, less its mana at that price, by second of cast. The right price is the one that
-- empties his bar as the fight ends.
-- options: {spell=, heal=, time=, mana=, most=}: most is how many times it can go in the fight, nothing for what he can cast again and again.
-- Two lists come out, on each side of that price: rich, for when he has more mana than time left, and poor. strong: the heal that he fills
-- with. least: how long the fight must still last for a heal that takes its time to be worth its turn.
local function weigh(options,seconds,price)
 local rate,filler=0,nil
 for _,one in ipairs(options) do
  if not one.most then
   local v=(one.heal-price*one.mana)/one.time
   if v>rate then rate,filler=v,one end
  end
 end
 local order={}
 for _,one in ipairs(options) do
  if one.most and (one.heal-price*one.mana)/one.time>rate then order[#order+1]=one end
 end
 table.sort(order,function(a,b) return (a.heal-price*a.mana)/a.time>(b.heal-price*b.mana)/b.time end)
 local left,spent=seconds,0
 for _,one in ipairs(order) do
  local n=min(one.most,left/one.time)
  left,spent=left-n*one.time,spent+n*one.mana
 end
 if filler then spent=spent+left/filler.time*filler.mana;order[#order+1]=filler end
 return spent,order,filler,rate
end
-- What comes back each second to who casts all the time, as in CasterEngine.lua.
local function regen(p,spirit) return p.mp5/5+min(1,p.castingRegen)*(min(spirit,50)/4+max(0,spirit-50)/8) end
function H.plan(options,p,k,springs)
 local seconds=p.duration
 local back=regen(p,k.spirit())
 local have=k.left()+back*seconds
 for _,spring in ipairs(springs) do if seconds>=20 then have=have+spring.gives*(1+floor((seconds-20)/spring.cd)) end end
 local low,high=0,20 -- no heal gives twenty points for one of mana
 local spent,_,strong=weigh(options,seconds,0)
 local plan={free=spent<=have,lasts=min(600,k.left()/max(1e-6,spent/seconds-back))}
 if plan.free then high=0
 else
  for _=1,30 do
   local price=(low+high)/2
   if weigh(options,seconds,price)>have then low=price else high=price end
  end
 end
 local function list(price)
  local _,order,filler,rate=weigh(options,seconds,price)
  local out={}
  for i,one in ipairs(order) do
   -- The heals that must still land for it to beat the one that he fills with.
   local need=one.hits and math.ceil(one.hits*(rate*one.time+price*one.mana)/one.heal-1e-9)
   out[i]={spell=one.spell,open=one.open,least=need and one.first+(need-1)*one.every or 0}
  end
  return out,filler
 end
 plan.poor=list(high)
 plan.rich,strong=list(low)
 -- When the spells that come back would already take all his mana, the heal that gives the most for its price takes what they leave.
 if not strong then
  for _,one in ipairs(options) do if not one.most and (not strong or one.heal/one.mana>strong.heal/strong.mana) then strong=one end end
  plan.rich[#plan.rich+1]={spell=strong.spell,open=strong.open,least=0}
 end
 plan.strong,plan.heal,plan.price=strong.spell,strong.heal,high
 H.last=plan
 return plan
end
-- Where mana still waits: a potion, a rune, an item that gives some. While one of them is ready he does not spare himself: it only goes once
-- there is room for it.
function H.springs(k)
 local out={}
 for _,m in ipairs(k.majors) do if m.gives then out[#out+1]={m=m,cd=m.cd or m.categoryCd,gives=m.gives} end end
 function out.ready(t)
  for i=1,#out do
   local m=out[i].m
   if m.at<=t and (not m.clock or m.clock.at<=t) then return true end
  end
  return false
 end
 return out
end
-- What the pages show beside the healing per second (see above). own.rested: when a channel ended. The answer starts a new fight.
function H.beside(c,f,own,k)
 local beside,idle={},0
 c.beside=beside
 own.starts=function()
  local gap=k.now()-max(k.gcd(),own.rested or 0)
  if gap>0 then idle=idle+gap;beside.waits=100*idle/f.duration end
 end
 return function(plan)
  idle,own.rested=0,0
  beside.spell,beside.lasts,beside.waits=plan.heal,plan.lasts,0
 end
end
