-- The healers: what a caster who heals does not share with one who hurts. The clock is the same (CasterEngine.lua) and so is the sheet
-- (CasterProfiles.lua): a heal is a spell that healing power feeds, that never misses and that nobody resists. This file says what a piece
-- gives to heals, how a healer counts his mana, and which side of the class is in place. What he casts is in the file of his class
-- (PriestHeal.lua). docs/PRETRE.md, docs/CLASSES.md
--
-- What the pages can read:
--  S.mana.heals     this side is in place (S.mana is class.combat). S.unit is "HPS".
--  res.dps          the healing per second that he can keep up until the end of the fight, shields counted. Nobody says how much of it was
--                   needed: it is what his spells can heal, not what a meter would show.
--  res.beside.spell the healing of the spell that he fills with, its critical strikes counted: his strength, whatever his mana.
--  res.beside.lasts the seconds that his mana would last if he never waited, no more than ten minutes.
local class=DeltaSimClasses and DeltaSimClasses.active
local D=class and class.combat
if not D or not D.caster then return end
-- Only for a class with a healer who fights.
local fights
for _,role in ipairs(class.roles or {}) do fights=fights or role.side=="heal" end
if not fights then return end
local S,M,db,X=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimCasters
local min,max,floor=math.min,math.max,math.floor
local H={}
D.healer=H

-- ---- two sides of one class. Each table and each function that a healer reads in another way is changed for his own when his role comes
-- (Roles.lua), and comes back with the other one.
local sides={}
function H.own(owner,word,value) sides[#sides+1]={owner,word,value} end
function D.turn(heals)
 heals=heals or nil
 if D.heals==heals then return false end
 D.heals=heals
 local food,raid,b=M.food,M.raid,S.state and S.state.sheet
 for _,q in ipairs(sides) do local owner,word=q[1],q[2];q[3],owner[word]=owner[word],q[3] end
 -- What only a healer uses says nothing to the others.
 if not heals then for id in pairs(H.uses) do if not X.uses[id] then DeltaSimEffectInfo.tips[id]=nil end end end
 -- A preparation that nobody touched becomes the one of this role.
 if b and S.same(b.consumes,food) and S.same(b.buffs,raid) then M.prepareRaid(b,true) end
 return true
end

-- Whom he heals is a fact, not a habit to look for: nobody picks the wounded. It stays when he learns other talents (CasterProfiles.lua), and when
-- he comes back from a role that another engine plays (S.state.people, Roles.lua).
function H.people(words,spell)
 local text=S.text
 local row=words("group",{{nil,text("play.groupOne")},{5,text("play.groupFive")}},nil,nil,true)
 row.spell=spell
 return row
end

-- ---- what a piece gives to heals, in the layout of Casters.lua. The rows of that file hold what an effect gives to blows.
-- What a drink, an oil or a blessing adds to heals (tools/heal_bench.go, the statistics of a character who takes it alone).
for id,n in pairs({[20744]=8,[20745]=10,[20746]=16,[20747]=20,[20750]=24,[22239]=44,[23211]=44,[249865]=2,[249866]=7,[249867]=11,[249868]=22,[249869]=33,[249870]=44,
 [250330]=10,[250331]=20,[250332]=30,[250333]=40}) do
 local row=db.consumes[id]
 if row then row.stats=M.copy(row.stats or {});row.stats.heal=n end
end
for name,n in pairs({atieshPriest=62,atieshWarlock=33}) do db.buffs[name].heal=n end
-- The page of a healer in WoWSims (ui/specs/priest/healer/builds): who is with him, what he drinks. A Shaman brings his own totem.
H.own(M,"raid",{arcaneIntellect=true,markOfTheWild=true,powerWordFortitude=true,prayerOfSpirit=true,greaterBlessingOfKings=true,greaterBlessingOfWisdom=true,manaSpringTotem=class.key~="SHAMAN" or nil})
H.own(M,"food",{[12662]=true,[13444]=true,[249869]=true,[250328]=true,[250333]=true,[250337]=true,[250338]=true,[250341]=true,[250351]=true})
H.own(D,"oil",20747)
-- Pieces and enchants, in the layout of Casters.lua: what a heal sets off in WoWSims, and what it gives to a heal. What hurts somebody, a mirror
-- or a seed that points to a flower give nothing (idle). What helps and that nothing measures is said (open): spells that cost less mana
-- (940, 11832), more healing received (278208), a shield for each heal (21625), and the pieces that heal by themselves (1713, 8346, 18637, 19990, 266153, 280065).
H.open={[940]=true,[1713]=true,[8346]=true,[11832]=true,[18637]=true,[19990]=true,[21625]=true,[266153]=true,[278208]=true,[280065]=true}
local uses,procs,idle={},{},M.copy(X.idle)
for _,list in ipairs({X.uses,X.procs,X.low}) do for id in pairs(list) do idle[id]=true end end
for _,id in ipairs({867,5198,7734,9492,10455,10725,10844,13353,13382,16022,17067,18082,269741,274647,274759,274760,277844,277910,278990,286014}) do idle[id]=true end
for id,row in pairs(X.uses) do if row.mana then uses[id]=row end end
for _,id in ipairs({19339,270226,272438,272439,284042}) do uses[id]=X.uses[id] end
local function gives(id,row) uses[id]=setmetatable(row,{__index=X.uses[id]}) end
gives(18820,{stats={heal=175}});gives(19950,{step=34});gives(22678,{step=75,lands=true});gives(23046,{stats={heal=130}})
uses[20636]={spell=24998,dur=15,cd=90,stats={heal=350}}
uses[23047]={spell=28780,dur=30,cd=120,stats={heal=450},casts=5}
uses[19958]={spell=24546,dur=15,cd=180,only="PRIEST",key="rapidHealing"}
procs[19288]=X.procs[19288]
H.own(X,"uses",uses);H.own(X,"procs",procs);H.own(X,"low",{});H.own(X,"idle",idle)
H.own(X,"enchants",{[7941]=setmetatable({stats={heal=140}},{__index=X.enchants[7941]}),[7942]=setmetatable({stats={heal=70}},{__index=X.enchants[7942]}),[8216]=X.enchants[8216],[8217]=X.enchants[8217]})
-- Every set gives what its spells say (Armory.lua), and some of them give mana to who casts. Vestments of Faith: 24 mana every 5 seconds, for
-- 30 seconds. A shield after a critical heal, a share of a heal for himself and more healing over time are not counted: unread.
H.own(X,"sets",db.setGives);H.own(db,"sets",db.setGives);H.own(X,"against",{})
H.bonuses={[181]=X.bonuses[181],[182]=X.bonuses[182],[1675]={[4]=X.bonuses[182][5]},[525]={[8]={id=28802,on="cast",chance=.05,kind="buff",spell=28804,stats={mp5=24},dur=30}}}
H.unread={[507]={[3]=true},[525]={[4]=true},[2133]={[4]=true,[5]=true}}
H.own(X,"bonuses",H.bonuses);H.own(X,"unread",H.unread)
H.idle,H.uses=idle,uses
-- ---- what the pages ask, in the words of a healer (CasterProfiles.lua has those of who hurts). His numbers are healing per second (S.measure).
H.own(D,"measure",function() return "heal" end)
H.own(D,"key",class.key..".heal") -- his name where each engine has its own: UseOrder.lua, Proof.lua, the pages of Exchange.lua
-- A healer's fights are alike, and one heal more before the end is worth more than what sets them apart: a few paired fights may not have met
-- it. The margin keeps room for five of them (UI.lua, docs/MOTEUR.md).
H.own(D,"reserve",5)
-- Nobody knows to the half minute how long a fight will last, and the end of his mana hangs on it: a potion that comes back five seconds before
-- the end is lost. So his fights last up to a fifth more or less, unless he asked for more: with five seconds, 17 answers in 288 turned the
-- other way round when the fight was thirty seconds longer, and none with a fifth (docs/PRETRE.md).
H.own(D,"around",function(seconds,asked) return max(asked or 0,floor(seconds*.2+.5)) end)
H.own(D,"aims",{"spell","lasts"}) -- what a comparison writes beside its answer (Loot.lua, Verdict.lua)
H.own(D,"rough",{heal=1,int=.8,spi=.7,mp5=1.5,sc=11,cr=.8,cast=8,haste=.8,mana=.04,sta=.01})
H.own(D,"lines",{{"sp","fact.heal"},{"spellCrit","sc",true},{"cast","cast",true},{"intellect","fact.int"},{"spirit","fact.spi"},{"mana","mana",false,"intellect"},{"mp5","fact.mp5"}})
local function helps(row) for word in pairs(row or {}) do if word~="sta" and D.rough[word] then return true end end return false end
local given={greaterBlessingOfKings=true,campFishBowl=true,darkInspiration=true,manaTideTotems=true,innervates=true,powerInfusions=true}
H.own(D,"help",function(name) return given[name] or helps(db.buffs[name]) end)
H.own(D,"drink",function(id,row) return D.potions[id]~=nil or helps(row.stats) end)
H.own(D,"debuffs",{});H.own(D,"cooldowns",{})
local weights={{label="Puissance de soin",unit="soins",delta=50,change=D.weights[1].change}}
for _,row in ipairs(D.weights) do if row.label~="Puissance des sorts" and row.label~="Toucher des sorts" then weights[#weights+1]=row end end
H.own(D,"weights",weights)
-- Nothing to reach: a heal never misses. What he has already is all there is to say.
H.own(D,"caps",function(p)
 local list={{S.text("caps.spellCrit"),p.spellCrit}}
 if p.castSpeed>1 then list[2]={S.text("caps.cast"),100*(p.castSpeed-1)} end
 return list
end)
-- The profile of who heals: his power is that of heals, with what a talent makes of his Spirit (guidance); nothing misses, nothing resists.
function H.settle(p,guidance)
 p.heals=true
 p.guidance=guidance or 0
 p.sp=(p.stats.heal or 0)+p.guidance*p.spirit
 p.spellHit,p.pierce=100,0
 p.durationVariation=D.around(p.duration,p.durationVariation)
 for word in pairs(p.power) do p.power[word],p[word]=0,0 end
 p.buffs.judgementOfWisdom,p.target.curseOfElements,p.bomb=nil,nil,nil
end

-- The mana that a heal cast again and again takes each second, what comes back meanwhile taken off.
function H.burn(mana,time,p,k)
 local spirit=min(k.spirit(),50)/4+max(0,k.spirit()-50)/8 -- as in CasterEngine.lua
 return mana/time-p.mp5/5-min(1,p.castingRegen)*spirit
end
-- ---- how a healer counts his mana, unless his class has a way of its own (PaladinHeal.lua). When it is enough for the end of the fight, or nearly (two thirds of it, a potion that waits included),
-- he casts what heals the fastest (fast). Otherwise he keeps a pace: while the share of his mana that is left is above the share of the fight
-- that is left, or while a potion waits, he casts what heals the most for its mana (rich); below it, only the best heal among those that come
-- back on their own (poor), and he waits. So a short fight is all strength, and a long one spares itself.
-- options: {spell=, heal=, mana=, time=, back=, open=, first=, every=, hits=}. back: this heal comes back on its own (a cooldown, a Renew that
-- ends), when open says that somebody can receive it; without it, it can go again and again. hits, first and every: the heals that follow
-- each other in it. The answer: the three lists, whose entries say how long the fight must still last (least); strong, the fastest heal of
-- those that he can repeat; pace, the mana that he needs for each second left to cast at full speed.
function H.plan(options,p,k,springs)
 local strong,thrift
 for _,one in ipairs(options) do
  one.fast,one.thrifty=one.heal/one.time,one.heal/one.mana
  if not one.back then
   if not strong or one.fast>strong.fast then strong=one end
   if not thrift or one.thrifty>thrift.thrifty then thrift=one end
  end
 end
 -- What comes back and beats the one that he fills with, which goes last.
 local function list(word,filler)
  local out={}
  for _,one in ipairs(options) do if one.back and one[word]>filler[word] then out[#out+1]=one end end
  table.sort(out,function(a,b) return a[word]>b[word] end)
  out[#out+1]=filler
  return out
 end
 local plan={springs=springs,strong=strong.spell,heal=strong.heal,fast=list("fast",strong),rich=list("thrifty",thrift)}
 plan.poor={plan.rich[1]}
 for _,one in ipairs(options) do
  -- The heals that must still land for it to beat the one that he fills with.
  local need=one.back and one.hits and math.ceil(one.hits*max(strong.fast*one.time,strong.thrifty*one.mana)/one.heal-1e-9)
  one.least=need and one.first+(min(need,one.hits)-1)*one.every or 0
 end
 local burn=max(1e-6,H.burn(strong.mana,strong.time,p,k))
 plan.pace,plan.lasts=burn*2/3,min(600,k.left()/burn)
 return plan
end
-- The mana that waits for him at that instant: a potion, a rune, an item that gives some. It only goes once there is room for it.
function H.springs(k)
 local out={}
 for _,m in ipairs(k.majors) do if m.gives then out[#out+1]={name=m.name,m=m,gives=m.gives} end end
 function out.ready(t)
  local n=0
  for i=1,#out do
   local m=out[i].m
   if m.at<=t and (not m.clock or m.clock.at<=t) then n=n+out[i].gives end
  end
  return n
 end
 return out
end
