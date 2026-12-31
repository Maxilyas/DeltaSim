-- Fights of the classes that cast spells. E.Run plays the series (Engine.lua); E.NewFight prepares a profile once and
-- returns the function that plays one fight. What is read often is a local of that function.
-- The class (MageCombat.lua) describes its spells and chooses the next one; `k` holds the functions it uses, `own` what
-- it answers. The order of things at the end of a cast follows WoWSims Forever: docs/MAGE.md.
local class=DeltaSimClasses and DeltaSimClasses.active
if not class or class.engine~="caster" then return end
local D,E,X=class.combat,DeltaSimEngine,DeltaSimCasters
local min,max,floor,huge=math.min,math.max,math.floor,math.huge
local MOD,MUL=E.MOD,E.MUL
-- What answers to a hit takes effect a hundredth of a second later. The next spell can be asked .4 s ahead.
local BATCH,QUEUE=.01,.4
-- A spell that waits for its cooldown goes a nanosecond after it, as in the reference: on a clock where everything falls
-- on the half second, that settles which of two equal times is the longer. Two times closer than SAME are one instant:
-- what was planned first goes first.
local LATE,SAME=1e-9,5e-10
-- How the list of the class is read: before the running cast lands; once it has landed, with the next spell already
-- chosen; free to act; while the global cooldown of an instant runs.
local BEFORE,AFTER,FREE,BUSY=1,2,3,4
D.BEFORE,D.AFTER,D.FREE,D.BUSY=BEFORE,AFTER,FREE,BUSY

function E.Prepare(p)
 local c={profile=p,cast={},hit={},damage={},miss={},tick={},low={},uses={},effects={}}
 local db,copies=DeltaSimCatalog,{}
 -- A stream follows the effect, wherever the piece that holds it is worn.
 local function add(rule,name)
  local id="proc"..rule.id
  copies[id]=(copies[id] or 0)+1
  if copies[id]>1 then id=id.."#"..copies[id] end
  local list=c[rule.on]
  local one={rule=rule,id=id,name=name}
  list[#list+1]=one
  if rule.ticks then c.tick[#c.tick+1]=one end
  c.effects[#c.effects+1]=name
 end
 for _,slot in ipairs(DeltaSimProfiles.slots) do
  local id=p.equipment[slot]
  if id then
   local name=db.items[id] and db.items[id].name or tostring(id)
   for _,rule in ipairs(X.procs[id] or {}) do if not rule.mob or rule.mob==p.target.mob then add(rule,name) end end
   if X.low[id] then c.low[#c.low+1]=X.low[id];c.effects[#c.effects+1]=name end
   local use=X.uses[id]
   local other=not use and DeltaSimItems.items[id] and DeltaSimItems.items[id].onUse
   if other and other.observed and p.rates["summon"..other.observed] and not p.heals then use={cd=other.cd,category=other.category,categoryCd=other.categoryCd,summon=p.rates["summon"..other.observed],dur=other.dur or 1} end
   if use and (not use.only or use.only==class.key) and D.quick(p,use.cd) then c.uses[#c.uses+1]={id=id,def=use,name=name};c.effects[#c.effects+1]=name end
  end
  local enchant=X.enchants[p.ench[slot]]
  if enchant then add(enchant,db.enchants and db.enchants[p.ench[slot]] and db.enchants[p.ench[slot]].name or tostring(p.ench[slot])) end
 end
 local worn={}
 for id in pairs(p.sets) do if X.bonuses[id] then worn[#worn+1]=id end end
 table.sort(worn)
 for _,id in ipairs(worn) do
  for step,rule in pairs(X.bonuses[id]) do if p.sets[id]>=step then add(rule,db.setNames[id] or tostring(id)) end end
 end
 -- Touch of the Grave: a share of the health of the Undead, that only piercing raises. A spell that only leaves damage over time sets
 -- it off as well (core/racials.go, RequireDamageComponent).
 if p.race=="Undead" and not p.heals then
  local harm=.04*p.maxHealth
  add({id=1260201,on="damage",dots=true,shots=true,chance=.3,icd=15,kind="bolt",bare=true,bolts={{school="shadow",min=harm,max=harm}}},"Touch of the Grave")
 end
 if DeltaSimUseOrder then DeltaSimUseOrder.sort(c.uses) end
 local mob=p.target.mob
 c.vsMob=not p.heals and (mob==1 and (p.race=="Dwarf" or p.race=="Troll") or mob==4 and p.race and p.race:find("Skyborne"))
 return c
end

function E.NewFight(c)
 local p=c.profile
 local record=c.record
 local R -- the streams of the running fight (Engine.lua)
 local function roll(name) local s=R[name]*MUL%MOD;R[name]=s;return s/MOD end
 local enc=p.target
 local cursed=enc.curseOfElements and 1.10 or 1
 local above=D.above(p)
 local resisted=above==3 and 17 or 4+above -- the points of misses before any hit
 local wall=8*p.level+19 -- what piercing is weighed against, 499 at level 60 (core/spell_resistances.go)
 local wants=-99 -- the hit that his spells still lack before any buff, the one that lacks the most
 local crowd=enc.count and enc.count>=2 and min(8,floor(enc.count)) or 1
 local crowdFrom,crowdTo=enc.addStart or 0,enc.addEnd or huge
 local pauseAt=enc.pauseAt or huge
 local pauseEnd=enc.pauseAt and enc.pauseAt+(enc.pauseLen or 0) or huge
 local trace=E.trace
 local own={}
 -- Shared with the class: the length of the fight and the distance to the target.
 -- after: below level 60 nothing starts before the fight, so ticks and casts share their instants all along. What was planned in one instant
 -- goes in the order of the reference: the tick, then the next look at the list.
 local f={duration=0,distance=20,less=0,after=p.level<60 and 1e-8 or 0}
 local t=0

 ------------------------------------------------------------------------------
 -- What buffs change. `version` moves with them: each spell keeps its table of the hit for one value of it.
 ------------------------------------------------------------------------------
 local version=0
 local sp,crit,hit,speed,pierce,fury,taken=0,0,0,1,0,1,0
 local marked=0 -- the part of `crit` that is a mark on the first target: Blackhand's Breadth (items_trinkets.go)
 local power={}
 local feeds=p.heals and "heal" or "sp" -- the power that his spells read (Healers.lua)
 local direct,ticks,price=1,1,1
 local schools=D.schools
 local stock,mods={},{}

 -- ---- mana. Spirit gives a quarter per second for the first fifty points, an eighth beyond. It stops for five
 -- seconds after each payment, save the share that talents and armors let through. Credited every tenth of a second.
 local mana,full,steady,energized=0,p.mana,0,0
 local spirit,doubled,flow,surge,share,boost=0,1,0,1,0,1
 local lastTick,paidAt,restAt=0,-10,-10
 -- whole: up to this very instant, when the rate changes or when a spell is paid after five seconds of rest (core/mana.go).
 local function credit(now,whole)
  local tick=whole and now or floor(now*10+1e-6)*.1
  local elapsed=tick-lastTick
  if elapsed<=0 then return end
  local count=elapsed
  if restAt>lastTick then
   count=tick>restAt and tick-restAt or 0
   count=count+(elapsed-count)*share
  end
  lastTick=tick
  mana=mana+(elapsed*steady+count*flow*surge)*boost
  if mana>full then mana=full end
 end
 local function gain(amount)
  mana=mana+amount
  if mana>full then mana=full end
  if trace and trace.gain then trace.gain(t,amount,mana) end
 end
 local guide,guided=p.guidance or 0,0 -- the share of Spirit that becomes spell power
 local function flows()
  local points=spirit*doubled
  flow=min(points,50)/4+max(0,points-50)/8
  if guide>0 then sp=sp+guide*(points-guided);guided=points end
 end
 local function buff(st,n)
  if st.spi or st.spirit or st.mp5 then
   credit(t,true)
   spirit=spirit+n*(st.spi or 0)*p.spiMult
   if st.spirit then if n>0 then doubled=doubled*(1+st.spirit/100) else doubled=doubled/(1+st.spirit/100) end end
   steady=steady+n*(st.mp5 or 0)/5
   flows()
  end
  sp=sp+n*(st[feeds] or 0)
  crit=crit+n*((st.sc or 0)+(st.cr or 0)/14)
  if st.int then
   local points=st.int*p.intMult
   crit=crit+n*points*p.critPerInt
   if own.wits then own.wits(n*points) end
   full=full+n*points*15*p.manaMult
   if mana>full then mana=full end
  end
  hit=hit+n*((st.sh or 0)+(st.hr or 0)/10)
  pierce=pierce+n*(st.pierce or 0)
  taken=taken+n*(st.taken or 0)
  if st.less then f.less=f.less+n*st.less end
  for i=1,#schools do local word=schools[i];if st[word] then power[word]=power[word]+n*st[word] end end
  if st.cast then if n>0 then speed=speed*(1+st.cast/100) else speed=speed/(1+st.cast/100) end end
  if st.fury then fury=n>0 and 1+st.fury/100 or 1 end
  version=version+1
 end
 -- Multipliers of direct hits, of ticks and of the price of spells, while something lasts. Made again from scratch each
 -- time: a product taken away leaves a rounding behind.
 local function modify(id,m)
  if stock[id]==nil then mods[#mods+1]=id end
  stock[id]=m or false
  direct,ticks,price=1,1,1
  for i=1,#mods do
   local one=stock[mods[i]]
   if one then direct,ticks,price=direct*(one.direct or 1),ticks*(one.ticks or 1),price*(one.price or 1) end
  end
 end
 -- What the character wears for a time: a={stats=, mods=, start=, fade=}. Worn again, it lasts from now.
 local worn,fading={},huge
 local function drop(a)
  a.on=false
  if a.stats then buff(a.stats,-1) end
  if a.mods then modify(a,nil) end
  if a.fade then a.fade() end
 end
 local function wear(a,dur)
  if not a.on then
   if not a.known then worn[#worn+1]=a;a.known=true end
   a.on=true
   if a.stats then buff(a.stats,1) end
   if a.mods then modify(a,a.mods) end
   if a.start then a.start() end
  end
  a.till=t+(dur or a.dur)
  if a.till<fading then fading=a.till end
 end
 local function shed(a) if a.on then drop(a) end end
 local function expire(now)
  fading=huge
  for i=1,#worn do
   local a=worn[i]
   if a.on then
    if a.till<=now then
     t=a.till
     drop(a)
    elseif a.till<fading then fading=a.till end
   end
  end
 end
 -- Effects of the next batch, in order.
 local soonAt,soonPlay,waiting={},{},0
 local function soon(play) waiting=waiting+1;soonAt[waiting]=t+BATCH;soonPlay[waiting]=play end
 local function flush(now)
  local i=1
  while i<=waiting do
   if soonAt[i]<=now then
    if soonAt[i]>=fading then expire(soonAt[i]) end
    t=soonAt[i]
    soonPlay[i]()
    i=i+1
   else break end
  end
  local left=waiting-i+1
  for j=1,left do soonAt[j],soonPlay[j]=soonAt[i+j-1],soonPlay[i+j-1] end
  waiting=left
 end

 -- ---- what the player sees. Between two instants of attention a person takes 150 to 350 ms to react.
 local reaction,drawn=.25,-huge
 local function react()
  if drawn~=t then drawn=t;reaction=.15+.2*roll("reaction") end
  return reaction
 end
 -- A counted aura. `was` is its count before the last change, what the player still sees during a reaction.
 local stacks={}
 local function stack(limit,dur)
  local a={limit=limit,dur=dur,n=0,was=0,till=0,from=0,changed=-huge,gone=-huge}
  stacks[#stacks+1]=a
  return a
 end
 local function count(a)
  if a.n>0 and t>=a.till then
   if a.till-a.changed>=reaction then a.was=a.n end
   a.changed,a.gone,a.n=a.till,a.till,0
  end
  return a.n
 end
 local function set(a,n)
  if n==count(a) then return end
  if t-a.changed>=reaction then a.was=a.n end
  if a.n==0 then a.from=t elseif n==0 then a.gone=t end
  a.changed,a.n=t,n
 end
 -- n more, lasting from now unless it keeps the end it had.
 local function raise(a,n,keep)
  local old=count(a)
  if old==0 or not keep then a.till=t+a.dur end
  set(a,min(a.limit,old+n))
 end
 local function seen(a)
  local n=count(a)
  return t-a.changed>=react() and n or a.was
 end
 local function seenUp(a) return count(a)>0 and t-a.from>=react() end
 local function seenDown(a) return count(a)==0 and t-a.gone>=react() end

 ------------------------------------------------------------------------------
 -- Spells
 ------------------------------------------------------------------------------
 local clocks={}
 local function clock(category)
  local one=clocks[category]
  if not one then one={at=0};clocks[category]=one end
  return one
 end
 local talent=D.V
 -- The number that the talents add to a field of a spell, or the product of what each multiplies.
 local function added(row,field)
  local sum=0
  for name,effect in pairs(row.talents and row.talents[field] or {}) do sum=sum+talent(p.talents,name,effect) end
  return sum
 end
 local function multiplied(row,field)
  local product,names=1,{}
  for name in pairs(row.talents and row.talents[field] or {}) do names[#names+1]=name end
  table.sort(names)
  for _,name in ipairs(names) do product=product*(1+talent(p.talents,name,row.talents[field][name])/100) end
  return product
 end
 local always=p.steadyMult or 1 -- what a set adds against one kind of creature
 -- row: Casters.lua. how: harmful (true unless said), act (what the cast does instead of one hit), and functions that
 -- answer for the moment: power, more (coefficient), scale, weak (the part of scale that is the target's), sure (points
 -- of crit), quick (share of the cast time), price, before, done (once the cast is over), land(amount, critical, main).
 local function spell(row,how)
  how=how or {}
  local S={row=row,name=how.name or row.name,school=row.school,gcd=row.gcd or 0,castTime=row.cast and row.cast+added(row,"cast")/1000 or 0,
   base=row.base,gain=row.gain or 0,spread=row.spread or 0,coef=row.coef or 0,flight=row.speed or 0,binary=row.binary,paid=1.5,
   raw=row.cost or row.share and floor(row.share*p.baseMana/100+.5) or 0,
   mult=multiplied(row,"direct")*cursed*always,critStatic=added(row,"crit"),critMult=1+.5*(1+added(row,"bonus")/100),hitStatic=added(row,"hit"),
   harmful=how.harmful~=false,still=how.still}
  for word,v in pairs(how) do S[word]=v end
  S.cost=S.raw*multiplied(row,"cost")
  S.cd=row.cd and row.cd+added(row,"cd")/1000
  S.clock=row.cd and clock(row.category or S.name) or {at=0}
  if row.category and not row.cd then S.clock={at=0} end
  S.r=record(S.name)
  S.main={hit=S.name,roll=S.name.." damage"}
  S.adds={hit=S.name.." adds",roll=S.name.." adds damage"}
  if S.harmful then wants=max(wants,resisted-p.spellHit-S.hitStatic) end
  return S
 end
 -- A partial resistance is worth its mean: the share that piercing takes back.
 local function pierced()
  local points=p.pierce+pierce
  local part=points/(points+wall)
  return part>=.01 and part or 0,points
 end
 local function weigh(S)
  S.seen=version
  local part,points=pierced()
  if S.dull then part,points=0,0 end -- the blow of a totem takes nothing from piercing
  local miss=resisted-p.spellHit-hit-S.hitStatic
  if S.binary then miss=miss-points/6 end
  S.whole=S.unpierced and S.mult or S.mult*(1+part)
  if miss<0 then miss=0 end
  S.miss,S.room,S.chance=miss,1-miss/100,p.spellCrit+crit+S.critStatic
 end
 -- One spell on one enemy, settled as it leaves: the damage and whether it is critical, nothing on a miss. One draw
 -- decides both, misses at the bottom and critical strikes at the top.
 local function strike(S,w)
  local s=R[w.hit]*MUL%MOD;R[w.hit]=s
  local u=s/MOD*100
  s=R[w.roll]*MUL%MOD;R[w.roll]=s
  if S.seen~=version then weigh(S) end
  if u<S.miss then return end
  local v=1+S.spread*(s/MOD-.5)
  local coef=S.more and S.coef+S.more(w==S.main) or S.coef
  local amount=floor(S.base*v+.5)+S.gain+coef*(S.still and 1 or v)*((sp+power[S.school])*fury+(S.power and S.power() or 0))
  amount=amount*S.whole*direct
  if S.scale then amount=amount*S.scale(w==S.main) end
  if taken>0 then amount=amount+coef*taken*cursed*(S.weak and S.weak(w==S.main) or 1) end
  if u>=100-S.room*(S.chance-(w==S.main and 0 or marked)+(S.sure and S.sure() or 0)) then return amount*S.critMult,true end
  return amount,false
 end
 -- What a spell is worth on the average once it lands, its critical strikes counted: some lists choose with that.
 local function expect(S)
  if S.seen~=version then weigh(S) end
  local amount=(S.base+S.gain+S.coef*((sp+power[S.school])*fury+(S.power and S.power() or 0)))*S.whole*direct
  if S.scale then amount=amount*S.scale(true) end
  return amount*(1+max(0,S.chance+(S.sure and S.sure() or 0))/100*(S.critMult-1))
 end

 -- ---- effects of pieces, enchants, sets and races, and Judgement of Wisdom
 local wise=p.buffs.judgementOfWisdom and X.wisdom or nil
 local function wisdom() gain(wise) end
 local onCast,onHit,onDamage,onMiss,onTick={},{},{},{},{}
 local onTrail={} -- those of onDamage that hear a spell which only leaves damage over time (S.leaves, dots)
 local onPrice={} -- of onCast, what any spell with a price sets off, even one that hurts nobody
 local brief={} -- what the next spell that lands takes with it
 local spenders={} -- what each damaging cast changes: a trinket that grows or fades with them
 local climbers={} -- the same for each blow that lands
 -- once: a spell that hits several enemies counts for one, the first that it lands on. noCrit: a critical strike does not count.
 -- any: the copy of a spell (S.echo) counts too. levels: a low rank keeps S.worth of the chance.
 local function hear(list,S,area,critical)
  for i=1,#list do
   local l=list[i]
   local first=not l.once or l.of~=S or l.at~=t
   if l.once then l.of,l.at=S,t end
   if first and not (critical and l.noCrit) and (l.any or not S.echo) then
    local name=l.id
    local s=R[name]*MUL%MOD;R[name]=s
    local chance=l.chance or l.rate*(area or S.paid)
    if l.levels and S.worth then chance=chance*S.worth end
    if area and l.area then chance=l.rate*l.area end
    s=s/MOD
    -- Below its chance p, a roll over p is uniform again: it decides the outcome of the effect.
    if s<chance and t>=l.ready then l.ready=t+l.icd;l.play(s/chance) end
   end
  end
 end
 -- A damaging spell lands on one enemy. `area`: the seconds it counts for the effects priced by the minute.
 -- What a channel does by itself (proc) sets nothing off.
 local function landed(S,amount,critical,main,area)
  if not S.proc then
   for i=1,#climbers do if climbers[i].on then soon(climbers[i].climb) end end
   for i=1,#brief do shed(brief[i]) end
   if wise then
    local s=R.wisdom*MUL%MOD;R.wisdom=s
    if s/MOD<.5 then soon(wisdom) end
   end
   if #onHit>0 then hear(onHit,S,area,critical) end
   if amount>0 then
    if #onDamage>0 then hear(onDamage,S,area,critical) end
    if critical and own.crit then own.crit() end
   elseif S.leaves and #onTrail>0 then hear(onTrail,S,area,critical) end
  elseif S.echo then
   if #onHit>0 then hear(onHit,S,area,critical) end
   if #onDamage>0 and amount>0 then hear(onDamage,S,area,critical) end
  end
  if S.land then S.land(amount,critical,main) end
  if own.landed then own.landed(S,amount,critical,main) end
 end
 -- A damaging spell has been cast. Each arcane missile counts as one.
 local function cast(S)
  for i=1,#spenders do spenders[i]() end
  if #onCast>0 then hear(onCast,S,nil,false) end
 end
 local function deal(S,amount,critical,main)
  local r=S.r
  r.dmg=r.dmg+amount
  if critical then r.crits=r.crits+1 else r.hits=r.hits+1 end
  if trace and trace.landed then trace.landed(t,S.name,amount,critical) end
  landed(S,amount,critical,main)
 end
 -- A spell that only leaves something on the enemy: does it land? One draw, like the others.
 local function touch(S)
  local s=R[S.main.hit]*MUL%MOD;R[S.main.hit]=s
  if S.seen~=version then weigh(S) end
  if s/MOD*100>=S.miss then return true end
  S.r.miss=S.r.miss+1
  if #onMiss>0 then hear(onMiss,S,nil,false) end
  return false
 end
 -- One tick of a channel that hurts by itself. It was aimed once, as the channel began: it can only be critical.
 local function wave(S,amount,points)
  local r=S.r
  local s=R[S.main.roll]*MUL%MOD;R[S.main.roll]=s
  local critical=s/MOD*100<p.spellCrit+crit+points
  if critical then amount=amount*S.critMult;r.crits=r.crits+1 end
  r.ticks=r.ticks+1;r.dmg=r.dmg+amount
  if #onTick>0 then hear(onTick,S,nil,false) end
  if trace and trace.landed then trace.landed(t,S.name,amount,critical) end
  return critical
 end
 -- Spells on their way.
 local flying,arriveAt,arriving,arriveDamage,arriveCrit,sent=0,{},{},{},{},{}
 local function send(S,w)
  local amount,critical=strike(S,w or S.main)
  if not amount then
   S.r.miss=S.r.miss+1
   if #onMiss>0 then hear(onMiss,S,nil,false) end
   return
  end
  if S.leave then S.leave(critical) end
  if S.flight>0 then
   flying=flying+1
   arriveAt[flying],arriving[flying],arriveDamage[flying],arriveCrit[flying],sent[flying]=t+f.distance/S.flight,S,amount,critical,t
  else deal(S,amount,critical,true) end
 end
 local function targets()
  if crowd==1 or t<crowdFrom or t>=crowdTo then return 1 end
  return crowd
 end
 -- The same spell on every enemy, at once.
 -- True when it struck somebody critically. S.foe: the one that it is hitting.
 local function sweep(S)
  local struck=false
  for i=1,targets() do
   S.foe=i
   local amount,critical=strike(S,i==1 and S.main or S.adds)
   if amount then deal(S,amount,critical,i==1);struck=struck or critical
   else
    S.r.miss=S.r.miss+1
    if #onMiss>0 and not S.proc then hear(onMiss,S,nil,false) end
   end
  end
  return struck
 end

 ------------------------------------------------------------------------------
 -- Appointments: damage over time and what comes back at fixed times
 ------------------------------------------------------------------------------
 local dates,times,plays,since=0,{},{},{}
 local function date(play) dates=dates+1;times[dates]=huge;since[dates]=0;plays[dates]=play;return dates end
 -- A damage over time effect on the target. how: tick(d) the damage of one tick, name, mult, crit (points, nothing
 -- when it never strikes), critMult, stream when another target has the name already. Applied again, it starts over.
 local burns={}
 local function burn(period,ticksCount,how)
  local d={left=0,r=record(how.name)}
  burns[#burns+1]=d
  local r,name=d.r,(how.stream or how.name).." tick"
  local i
  i=date(function()
   d.left=d.left-1
   times[i]=d.left>0 and (d.left==1 and d.short or t+period) or huge
   since[i]=t
   local amount=how.tick(d)
   r.ticks=r.ticks+1
   if how.crit then
    local s=R[name]*MUL%MOD;R[name]=s
    if s/MOD*100<p.spellCrit+crit-(how.stream and marked or 0)+how.crit() then amount=amount*how.critMult;r.crits=r.crits+1 end
   end
   r.dmg=r.dmg+amount
   if #onTick>0 then hear(onTick,d,nil,false) end
   if trace and trace.landed then trace.landed(t,how.name,amount,false) end
  end)
  d.paid=1.5
  -- A tick due at this very instant still counts.
  function d.start()
   if d.left>0 and times[i]-t<SAME then plays[i]() end
   d.left=ticksCount;times[i]=t+period;since[i]=t;d.short=nil
  end
  -- Some seconds more, never beyond a new one, on the same clock: an end between two ticks still deals a whole one.
  function d.extend(seconds)
   if d.left==0 then return end
   local last=d.left==1 and times[i] or d.short or times[i]+(d.left-1)*period
   local last2=min(last+seconds,t+ticksCount*period)
   local beyond=(last2-times[i])/period
   local whole=floor(beyond+1e-6)
   d.short=nil
   if beyond-whole>1e-6 then d.short,whole=last2,whole+1 end
   d.left=whole+1
  end
  function d.stop() d.left=0;times[i]=huge end
  function d.ends() return times[i]+(d.left-1)*period end
  d.period,d.count=period,ticksCount
  return d
 end
 -- The spell power that a tick reads, with its coefficient.
 local function spellPower(school) return (sp+power[school])*fury end
 -- play() every `period` seconds, `n` times, the first one sooner or later on request. The second answer stops it.
 local function pulses(play)
  local left,period,i=0,1,nil
  i=date(function()
   left=left-1
   times[i]=left>0 and t+period or huge
   since[i]=t
   play()
  end)
  return function(n,every,first) left,period=n,every;times[i]=t+(first or every);since[i]=t end,function() left=0;times[i]=huge end
 end

 ------------------------------------------------------------------------------
 -- Casts. One spell at a time: a cast, a channel, or the global cooldown of an instant.
 ------------------------------------------------------------------------------
 local lookAt,gcdAt=0,0
 local lookFrom=0 -- when the next look was planned
 local casting,castEnd,castCost -- the running cast
 local channel,beat,beats,pace,onBeat,onOver,paying,clip -- the running channel
 local pick,pickAt,kept -- the spell that waits for its turn
 local function cost(S)
  local n=S.cost
  if n==0 then return 0 end
  -- Mana taken off the price of every spell, before any percentage (EV-0347).
  if f.less>0 and S.raw>0 then n=n-min(f.less,S.raw)*n/S.raw end
  if S.harmful then
   if own.free and own.free(S) then return 0 end
   n=n*price
  end
  if S.price then n=n*S.price() end
  return n
 end
 local function left() return casting and mana-castCost or mana end
 local function hasted(seconds) return floor(seconds/speed*1000+.5)/1000 end
 local function castTime(S) return hasted(S.castTime*(S.quick and S.quick() or 1)) end
 -- The time from which the spell can go, its price aside: nothing when it is more than `window` away. The cooldown of
 -- the running cast starts as it lands.
 local function ready(S,window)
  local at=S.clock.at
  if casting and casting.cd and casting.clock==S.clock then at=castEnd+casting.cd end
  if at>t+(window or QUEUE) then return end
  return at>t and at or t
 end
 local function usable(S)
  local at=ready(S)
  if at and cost(S)<=left() then return at end
 end
 local function pay(amount)
  credit(t,restAt<t)
  mana=mana-amount;paidAt=t;restAt=t+5
  -- Under that the bar looks empty (c.dry, read by E.Run). Who turns health into mana (D.toll) fills it again.
  if mana<.06*full and not c.dry and not D.toll then c.dry=t end
  if trace and trace.spend then trace.spend(t,amount,mana) end
 end
 -- The cast is over: it is paid, then it acts.
 local function complete(S)
  local n=cost(S)
  if n>mana then return end
  if n>0 then pay(n) end
  if S.cd then S.clock.at=t+S.cd end
  S.r.casts=S.r.casts+1
  if trace and trace.cast then trace.cast(t,S.name,n) end
  if S.harmful and own.begins then own.begins(S) end
  if S.before then S.before() end
  if S.act then S.act(n) else send(S) end
  if S.harmful then cast(S) elseif S.raw>0 and #onPrice>0 then hear(onPrice,S,nil,false) end
  if S.done then S.done() end
  if own.done then own.done(S) end
 end
 -- Starts a spell now. False when the mana is short.
 local function begin(S)
  local n=cost(S)
  if n>mana then return false end
  if own.starts then own.starts(S) end
  local wait=S.castTime>0 and castTime(S) or 0
  local lock=S.gcd>0 and max(1,hasted(S.gcd*(own.brisk and own.brisk(S) or 1))) or 0
  gcdAt=t+max(wait,lock)
  S.paid=max(wait,1.5)
  if wait>0 then
   casting,castEnd,castCost=S,t+wait,n
   lookAt=castEnd
  else
   complete(S)
   lookAt=gcdAt
   if channel then lookAt=own.hold and gcdAt or huge end
  end
  return true
 end
 -- A channel of `n` ticks. While it was paid with mana, Spirit stays as it is while casting.
 local function start(S,period,n,tick,over,paid)
  channel,beat,beats,pace,onBeat,onOver,paying=S,t+period,n,period,tick,over,paid
  clip=.1+.15*roll("clip")
  if paid then restAt=huge end
 end
 local function stop()
  local over=onOver
  credit(t)
  if paying then restAt=max(paidAt+5,t) end
  channel,onOver,own.hold=nil,nil,nil
  if over then over() end
  lookAt=t>=gcdAt and t+clip or gcdAt
 end
 local list
 -- Reads the list, and plays the first thing that can go until a spell starts or nothing is left.
 local function look()
  local S,at
  repeat S,at=list(FREE) until S~=true or casting
  if casting then return end -- an item that takes its time
  if S then
   if at and at>t then
    pick,pickAt,kept=S,at+LATE,false
    while list(AFTER)==true do if casting then return end end
    lookAt=min(t+react(),pickAt)
    return
   end
   pick=nil
   if begin(S) then
    if not casting and not channel then while list(BUSY)==true and not casting do end end
    return
   end
  end
  lookAt=t+react()
 end
 -- A spell waits for its turn. What uses no turn goes ahead of it, and mana above all.
 local function serve()
  local S,at
  repeat S,at=list(AFTER) until S~=true or casting
  if casting then return end
  if S then
   pick,pickAt,kept=S,at and at>t and at+LATE or t,true
  end
  if pickAt<=t then
   local one=pick
   pick=nil
   if not begin(one) then look() end
  else lookAt=min(t+react(),pickAt) end
 end
 local function turn()
  credit(t)
  if t>=pauseAt and t<pauseEnd then
   -- No enemy to cast at: the running spell is lost.
   casting,pick=nil,nil
   if channel then stop() end
   gcdAt=pauseEnd;lookAt=pauseEnd
  elseif casting then
   local S,holds=casting,gcdAt<=castEnd
   local after,at
   if holds and t>=0 then after,at=list(BEFORE) end
   casting=nil
   pick=nil
   complete(S)
   if t<0 then own.prologue()
   elseif not holds then lookAt=gcdAt
   elseif after then pick,pickAt,kept=after,at and at>t and at+LATE or t,true;serve()
   else look() end
  elseif channel then
   if own.hold and own.hold() then stop() else lookAt=huge end
  elseif t<0 then own.prologue()
  elseif pick and kept then serve()
  elseif pick and t>=pickAt then
   local one=pick
   pick=nil
   if not begin(one) then look() end
  else look() end
 end
 local function drum()
  beats=beats-1
  beat=t+pace
  onBeat()
  if beats==0 then stop()
  elseif own.hold then credit(t);if own.hold() then stop() end end
 end

 ------------------------------------------------------------------------------
 -- Trinkets, potions, racial abilities: whatever goes with the spells when the list calls for it. The first that came
 -- back goes first.
 ------------------------------------------------------------------------------
 local majors={}
 local function major(m) m.at,m.r=0,m.r or record(m.name);m.clock=m.category and clock(m.category);majors[#majors+1]=m;return m end
 -- The list of a class can name one of them: it leaves this pile, and the class says when it goes.
 local function take(key)
  for i=1,#majors do if majors[i].key==key then return table.remove(majors,i) end end
 end
 local function others()
  local first,when=nil,huge
  for i=1,#majors do
   local m=majors[i]
   local at=m.clock and max(m.at,m.clock.at) or m.at
   if at<=t and at<when and (not m.fits or m.fits()) then first,when=m,at end
  end
  if not first then return false end
  if first.cd then first.at=t+first.cd end
  if first.clock then first.clock.at=max(first.clock.at,t+first.categoryCd) end
  first.r.casts=first.r.casts+1
  if trace and trace.major then trace.major(t,first.name) end
  first.play()
  return true
 end
 local function room(most) return function() return mana+most<=full end end
 -- A potion or a rune also leaves room for what comes back in five seconds. A list that names them drinks under a share of
 -- the mana instead (D.thirst).
 local function thirst(most,key)
  local under=D.thirst and D.thirst[key]
  if under then return function() return mana<under*full end end
  return function() return full-mana-(steady+flow*surge*min(share,1))*boost*5>=most end
 end

 -- A blow that is not magic meets the armor of the enemy, after the 8 points of Gift of Arthas (core/spell_resistances.go).
 local function armored(amount)
  local e=p.target
  local gone=max(e.exposeArmor and 2250 or 0,e.sunder and 450*min(5,1+floor(t/1.5)) or 0)+((e.faerieFire or e.curseOfRecklessness) and 505 or 0)+(e.armorReduction or 0)
  local constant=400+85*p.level -- 5,500 at level 60
  return (amount+(e.giftOfArthas and 8 or 0))*max(.25,constant/(constant+max(0,(e.armor or 3731)-gone)))
 end
 -- One blow of an item: no spell power, no talent. u is the rest of the roll that set it off.
 local function bolt(q,rule,b)
  local r=record(q.name)
  local low,span=b.min,b.max-b.min
  local name=q.id.." "..b.school
  local worth=1
  local v=rule.versus
  if v then
   for _,id in ipairs(v.mobs or {}) do if enc.mob==id then worth=v.times end end
   for _,id in ipairs(v.families or {}) do if enc.family==id then worth=v.times end end
  end
  local magic=b.school~="physical"
  if not rule.bare and magic then worth=worth*cursed end
  -- No defense type in the game's files: it always lands, and crits for double at the class's base chance alone.
  if b.plain then
   return function(u)
    local amount=(low+span*roll(name.." damage"))*worth*(1+pierced())*(own.bolt and own.bolt(b.school) or 1)
    if u>=1-p.baseSpellCrit/100 then r.crits=r.crits+1;r.dmg=r.dmg+amount*2 else r.hits=r.hits+1;r.dmg=r.dmg+amount end
   end
  end
  return function(u)
   local miss=max(0,resisted-p.spellHit-hit)
   u=u*100
   if u<miss then r.miss=r.miss+1;return end
   if b.speed and t+f.distance/b.speed>f.duration then return end
   local amount=(low+span*roll(name.." damage"))*worth
   if rule.bare then amount=amount*(1+pierced())
   else
    amount=amount*(own.bolt and own.bolt(b.school) or 1)
    amount=magic and amount*(1+pierced()) or armored(amount)
    if u>=100-(1-miss/100)*(p.spellCrit+crit) then r.crits=r.crits+1;r.dmg=r.dmg+amount*1.5;return end
   end
   r.hits=r.hits+1;r.dmg=r.dmg+amount
  end
 end
 local function effect(q)
  local rule=q.rule
  local l={id=q.id,chance=rule.chance,rate=rule.ppm and rule.ppm/60,icd=rule.icd or 0,ready=0,area=rule.area,once=rule.once,noCrit=rule.noCrit,any=rule.any,levels=rule.levels,shots=rule.shots}
  local low,span=rule.mana and rule.mana[1] or 0,rule.mana and rule.mana[2]-rule.mana[1] or 0
  local play
  if rule.kind=="buff" then
   local st=rule.stats
   if rule.against and rule.against.mob==enc.mob then st=DeltaSimProfiles.copy(st);for word,v in pairs(rule.against) do if word~="mob" then st[word]=(st[word] or 0)+v end end end
   if rule.spirit then st={spirit=rule.spirit} end
   local a={stats=st,dur=rule.dur}
   if rule.spent=="hit" then brief[#brief+1]=a end
   play=function(u) wear(a);if low>0 then gain(low+u*span) end end
   if rule.stacks then
    -- Each time one more, and the whole pile lasts from then.
    local n=0
    local pile={dur=rule.dur,fade=function() buff(st,-n);n=0 end,reset=function() n=0 end}
    play=function() wear(pile);if n<rule.stacks then n=n+1;buff(st,1) end end
   end
  elseif rule.kind=="mana" then play=function(u) gain(low+u*span) end
  elseif rule.kind=="sure" then play=function() if own.sure then own.sure(rule.dur) end end
  else
   local first=bolt(q,rule,rule.bolts[1])
   local second=rule.bolts[2] and bolt(q,rule,rule.bolts[2])
   local other=q.id.." second"
   if rule.either then play=function(u) if u<.5 then first(2*u) else second(2*u-1) end end
   else play=function(u) first(u);if second then second(roll(other)) end;if low>0 then gain(low+span*u) end end end
  end
  if rule.share then
   local strikes=play
   play=function(u) if u<rule.share then strikes(u/rule.share) end end
  end
  if rule.now or rule.kind=="bolt" then l.play=play
  else
   local kept=0
   local function later() play(kept) end
   l.play=function(u) kept=u;soon(later) end
  end
  return l
 end
 -- Some places double an effect.
 local function placed(a)
  for area,more in pairs(a.areas or {}) do
   if enc.biomes and enc.biomes[area] then
    local b={}
    for word,v in pairs(a) do b[word]=v end
    if b.dur then b.dur=b.dur*(more.dur or 1) end
    if a.stats then b.stats={};for word,v in pairs(a.stats) do b.stats[word]=v*more.times end end
    if a.mana then b.mana={a.mana[1]*more.times,a.mana[2]*more.times} end
    return b
   end
  end
  return a
 end
 -- An item that takes its time is cast like a spell, without a turn of its own: the list is read again as it ends.
 local function thrown(name,seconds,play)
  local S={name=name,castTime=0,gcd=0,cost=0,raw=0,clock={at=0},r={casts=0},harmful=false,act=play}
  return function() casting,castEnd,castCost,pick=S,t+hasted(seconds),0,nil;gcdAt=max(gcdAt,castEnd);lookAt=castEnd end
 end
 local function use(entry)
  local a,name=placed(entry.def),entry.name
  local m={name=name,cd=a.cd,category=a.category,categoryCd=a.categoryCd or 0,r=record(name)}
  if a.summon then
   m.play=function() m.r.dmg=m.r.dmg+a.summon*min(1,(f.duration-t)/a.dur) end
  elseif a.mana then
   local n,low,span=a.count or 1,a.mana[1],a.mana[2]-a.mana[1]
   m.fits,m.gives=room(a.mana[2]*n),(low+span*.5)*n
   if a.every then
    local go=pulses(function() gain(low+span*.5) end)
    local toll=a.stats and {stats=a.stats,dur=a.dur}
    m.play=function() go(n,a.every);if toll then wear(toll) end end
   else m.play=function() gain(low+span*roll(name)) end end
  elseif a.bolt then
   local strike=bolt({name=name,id=name},a,a.bolt)
   -- What has a reach bursts around him: every enemy takes it, each with a roll of its own.
   local function go() strike(roll(name));if a.reach then for _=2,targets() do strike(roll(name.." others")) end end end
   if a.every then
    local volley=pulses(go)
    m.play=function() volley(a.count,a.every) end
   else m.play=go end
  elseif a.step then
   -- Grows or fades with each damaging cast.
   local n=0
   local st={[feeds]=a.step}
   local one
   one={dur=a.dur,start=function() if a.falls then n=a.count;for _=1,n do buff(st,1) end end end,fade=function() for _=1,n do buff(st,-1) end;n=0 end,reset=function() n=0 end}
   one.climb=function()
    if not one.on then return end
    if a.falls then if n>0 then n=n-1;buff(st,-1) end
    elseif n<a.count then n=n+1;buff(st,1) end
   end
   if a.lands then climbers[#climbers+1]=one else spenders[#spenders+1]=one.climb end
   m.play=function() wear(one) end
  elseif a.key then m.play=function() if own.item then own.item(a.key,a.dur) end end
  else
   local times=1
   for _,id in ipairs(a.versus and a.versus.families or {}) do if enc.family==id then times=a.versus.times end end
   local st={}
   for word,v in pairs(a.stats) do st[word]=v*times end
   local one={stats=st,dur=a.dur}
   -- What only gives hit stays aside while no spell can miss, as against a creature of his level: another one of its family goes instead.
   if next(st)=="sh" and next(st,"sh")==nil then m.fits=function() return wants>hit end end
   if a.spell==1318944 then one.start=function() marked=st.sc end;one.fade=function() marked=0 end end
   if a.spent then
    local before=own.crit
    own.crit=function() if before then before() end;if one.on and not one.going then one.going=true;soon(function() one.going=nil;shed(one) end) end end
   end
   -- Only the next casts have it.
   if a.casts then
    local n
    one.start=function() n=a.casts end
    spenders[#spenders+1]=function() if one.on then n=n-1;if n==0 then shed(one) end end end
   end
   m.play=function() wear(one) end
  end
  if a.cast then m.play=thrown(name,a.cast,m.play) end
  if a.reach or a.from then
   local fits,most,least=m.fits,a.reach or huge,a.from or 0
   m.fits=function() return f.distance<=most and f.distance>=least and (not fits or fits()) end
  end
  major(m)
 end
 local function racial()
  local race=p.race
  if race=="Troll" then f.racial=major({name="Berserking",key="berserking",cd=180,play=function() wear(f.berserk) end});f.berserk={stats={cast=10},dur=15}
  elseif race=="Orc" then f.racial=major({name="Blood Fury",key="bloodFury",cd=120,play=function() wear(f.fury) end});f.fury={stats={fury=10},dur=15}
  elseif race=="Gnome" then f.racial=major({name="Eureka!",cd=120,play=function() wear(f.eureka) end});f.eureka={mods={direct=1.1,price=.9},dur=8}
  elseif race=="NightElf" then f.racial=major({name="Elune's Light",cd=180,play=function() wear(f.elune) end});f.elune={stats={sc=10},dur=15} end
 end
 if D.quick(p,120) then racial() end
 for _,entry in ipairs(c.uses) do use(entry) end
 for _,key in ipairs({"potion","rune"}) do
  local id=p[key]
  local a=id and X.mana[id]
  if a then
   local name=DeltaSimCatalog.consumes[id].name
   major({name=name,key=key,category=a.category,categoryCd=a.cd,gives=(a.low+a.high)/2,fits=thirst(a.high,key),play=function() gain(a.low+(a.high-a.low)*roll(key)) end})
  end
 end
 if p.drink then
  local a=DeltaSimCatalog.consumes[p.drink]
  local one={stats=a.stats,dur=a.duration or 30}
  major({name=a.name,category=a.category or 4,categoryCd=a.cd or 120,play=function() wear(one) end})
 end
 if p.buffs.powerInfusions then
  local one={mods={direct=1.2,ticks=1.2},dur=15}
  major({name="Power Infusion",key="powerInfusions",cd=180,play=function() wear(one) end})
 end
 if p.buffs.manaTideTotems then
  local one={stats={mp5=605},dur=13}
  local from=min(p.duration/2,40)
  major({name="Mana Tide Totem",cd=300,fits=function() return t>=from end,play=function() wear(one) end})
 end
 if p.buffs.innervates or D.innervates then
  -- Everything but what totems and blessings give comes back five times faster, casting or not. A class that casts its own
  -- (D.innervates) wears it with own.innervate.
  -- part: the share of it that comes back to who gives it to somebody else (own.flood).
  local function flood(part)
   local before
   return {dur=20,start=function() credit(t,true);before=share;share=min(1,before+part);surge=surge*(1+4*part);steady=steady+4*part*(p.mp5-energized)/5;if own.innervated then own.innervated() end end,
    fade=function() credit(t,true);share=before;surge=surge/(1+4*part);steady=steady-4*part*(p.mp5-energized)/5 end}
  end
  local one=flood(1)
  own.innervate,own.flood=one,flood
  local low=D.innervateAt or function() return 1000 end
  -- Two of them never add up: somebody else's waits for the end of his own, or of the share that he keeps (own.share).
  if p.buffs.innervates then major({name="Innervate",cd=360,fits=function() return mana<=low(full) and not one.on and not (own.share and own.share.on) end,play=function() wear(one) end}) end
 end
 local bomb=p.bomb and p.bomb.damage and p.bomb
 local lit
 if bomb then
  -- It leaves the hand while the global cooldown of an instant runs.
  lit={at=0,r=record(bomb.name)}
  local others2=bomb.name.." adds"
  -- What a talent adds to every school counts for a bomb too (own.blast).
  lit.play=function()
   lit.at=t+max(1,bomb.cd or 60)
   lit.r.casts=lit.r.casts+1
   for i=1,targets() do
    local src=i>1 and others2 or bomb.name
    local miss=bomb.plain and 0 or max(0,resisted-p.spellHit-hit)
    local u=roll(src)*100
    if u<miss then lit.r.miss=lit.r.miss+1
    else
     local amount=bomb.damage*(1+(bomb.spread or 0)*(roll(src.." damage")-.5))*cursed*(own.blast and own.blast() or 1)
     if u>=100-(1-miss/100)*(bomb.plain and p.baseSpellCrit or p.spellCrit+crit) then
      lit.r.crits=lit.r.crits+1;amount=amount*(bomb.plain and 2 or 1.5)
     else lit.r.hits=lit.r.hits+1 end
     lit.r.dmg=lit.r.dmg+amount
    end
   end
  end
 end

 -- ---- the wand: a channel that costs no turn (core/wand.go, common/shared/wand_shoot.go). Its first shot leaves half a second later at the
 -- soonest, and a whole pace after the last cast, channel or shot. Before each shot the list is asked again: anything else that it finds
 -- takes the place. A shot has no spell power, pierces nothing and sets off what a blow would, not what a spell does; what the target takes more
 -- of its school counts (own.bolt). mult: what the talents of the class make of it.
 local function wand(mult)
  local w=p.bow
  if not w then return end
  local gap=5*min(3,(enc.level or 63)-p.level)-(w.skill or 0)
  local miss=max(0,5+gap*(gap>10 and .2 or .1)-p.wandHit)
  local solid=w.school=="physical"
  local heard -- the effects that a shot sets off too
  local shot={name="Shoot",proc=true,r=record("Shoot")}
  shot.land=function()
   if not heard then heard={};for i=1,#onDamage do if onDamage[i].shots then heard[#heard+1]=onDamage[i] end end end
   if #heard>0 then hear(heard,shot,nil,false) end
  end
  local low,span=w.min,w.max-w.min
  local r,again=shot.r,-huge -- again: when its clock last started
  mult=(solid and 1 or (mult or 1)*cursed)*always
  local one
  local function shoot()
   again=t
   r.casts=r.casts+1
   if trace and trace.cast then trace.cast(t,"Shoot",0) end
   local u=roll("wand")*100
   if u<miss then r.miss=r.miss+1;return end
   local amount=(low+span*roll("wand damage"))*mult
   if solid then amount=armored(amount) elseif own.bolt then amount=amount*own.bolt(w.school) end
   local critical=u>=100-(1-miss/100)*(p.spellCrit+crit)
   flying=flying+1
   arriveAt[flying],arriving[flying],arriveDamage[flying],arriveCrit[flying],sent[flying]=t+f.distance/20,shot,critical and amount*1.5 or amount,critical,t
  end
  one=spell({name="Shoot",school="arcane"},{harmful=false,act=function()
   r.casts=r.casts-1 -- the shots are counted, not the hand that takes the wand
   channel,beats,pace,onOver,paying=one,huge,hasted(w.speed),nil,false
   beat=max(t+.5,again+pace)
   onBeat=function()
    local S
    credit(t)
    repeat S=list(FREE) until S~=true or casting
    if casting or S and S~=one then channel=nil;lookAt=casting and castEnd or max(t,gcdAt) else shoot() end
   end
  end})
  local finish,halt=complete,stop
  complete=function(S) finish(S);if S~=one then again=t end end
  stop=function() halt();again=t end
  local reset=c.ready
  c.ready=function() again=-huge;if reset then reset() end end
  return one
 end

 D.fight(c,f,own,{roll=roll,record=record,spell=spell,burn=burn,miss=function(S) if S.seen~=version then weigh(S) end return S.miss end,spellPower=spellPower,sweep=sweep,strike=strike,landed=landed,deal=deal,send=send,cast=cast,targets=targets,
  touch=touch,wave=wave,pulses=pulses,pay=pay,spirit=function() return spirit*doubled end,crit=function() return p.spellCrit+crit end,speed=function() return speed end,
  wear=wear,shed=shed,soon=soon,stack=stack,count=count,set=set,raise=raise,seen=seen,seenUp=seenUp,seenDown=seenDown,react=react,
  ready=ready,usable=usable,cost=cost,castTime=castTime,begin=begin,wand=wand,start=start,hasted=hasted,major=major,take=take,others=others,room=room,gain=gain,clock=clock,buff=buff,
  -- Whether a is shorter than b, two equal times aside.
  shorter=function(a,b) return a<b-SAME end,
  now=function() return t end,left=left,full=function() return full end,casting=function() return casting end,held=function() return pick end,
  pierced=pierced,taken=function() return taken end,direct=function() return direct end,ticks=function() return ticks end,crowd=crowd,
  -- For a class with effects and companions that follow a clock of their own: an appointment is a place in `times`, and of two at
  -- one instant the smaller `since` goes first. ticked: what a tick sets off. applied: what a spell sets off besides `landed` when it
  -- lands without a blow and leaves damage over time. majors: the abilities that `others` plays.
  -- sheet: spell damage, points of critical strike, hit, casting speed and Spirit of the moment, buffs included.
  date=date,times=times,since=since,majors=majors,expect=expect,
  ticked=function(S) if #onTick>0 then hear(onTick,S,nil,false) end end,
  applied=function(S) if #onTrail>0 then hear(onTrail,S,nil,false) end end,
  marked=function() return marked end,
  sheet=function() return sp*fury,p.spellCrit+crit,p.spellHit+hit,speed,spirit*doubled end,
  version=function() return version end, -- moves with the statistics
  -- What a tick reads: the power of a school, the points of critical strike, what multiplies it.
  moment=function(school) return (sp+power[school])*fury,p.spellCrit+crit,ticks end,
  -- A cast that ends as the fight begins, or a script that starts before it.
  open=function(S) casting,castEnd,castCost,gcdAt,lookAt=S,0,cost(S),0,0;S.paid=max(castTime(S),1.5) end,
  from=function(when) t=when;lastTick=floor(when*10+1e-6)*.1;lookAt=when end,
  look=function(when) lookAt=when end,gcd=function() return gcdAt end,
  -- The share of Spirit while casting, and what multiplies all of it for a time.
  regen=function(casts,times) credit(t,true);share=casts or min(1,p.castingRegen);surge=times or 1 end,
  boost=function(times) credit(t,true);boost=boost*times end,
 })
 list=own.list
 for _,q in ipairs(c.cast) do onCast[#onCast+1]=effect(q);if q.rule.every then onPrice[#onPrice+1]=onCast[#onCast] end end
 for _,q in ipairs(c.hit) do onHit[#onHit+1]=effect(q) end
 for _,q in ipairs(c.damage) do onDamage[#onDamage+1]=effect(q) end
 for _,q in ipairs(c.miss) do onMiss[#onMiss+1]=effect(q) end
 for name in pairs(p.buffs) do if D.energizes[name] and p.buffs[name] then energized=energized+DeltaSimProfiles.part(p,name,"mp5",DeltaSimCatalog.buffs[name].mp5 or 0) end end
 for _,q in ipairs(c.tick) do for _,l in ipairs(onDamage) do if l.id==q.id then onTick[#onTick+1]=l end end end
 for i,q in ipairs(c.damage) do if q.rule.dots then onTrail[#onTrail+1]=onDamage[i] end end
 local procs={onCast,onHit,onDamage,onMiss}
 -- What helps against a target that is low lasts until the end.
 local lows={}
 for i,a in ipairs(c.low) do
  local one={stats=a.stats,dur=huge}
  local at
  at=date(function() times[at]=huge;wear(one) end)
  lows[i]={under=a.under,at=at}
 end

 ------------------------------------------------------------------------------
 -- The clock
 ------------------------------------------------------------------------------
 local function play()
  local last=f.duration+.000001
  local steps,most,yieldFrame=0,500+150*f.duration,c.yieldFrame
  local times,since=times,since
  while true do
   local when,what,first=lookAt,0,lookFrom
   if channel and beat<=when then when,what,first=beat,-1,beat-pace end
   local edge=when+SAME
   for i=1,flying do
    local at=arriveAt[i]
    if at<edge and (at<when-SAME or sent[i]<first) then when,what,first,edge=at,i,sent[i],at+SAME end
   end
   for i=1,dates do
    local at=times[i]
    if at<edge and (at<when-SAME or since[i]<first) then when,what,first,edge=at,-1-i,since[i],at+SAME end
   end
   if when>last then return end
   if waiting>0 and soonAt[1]<=when then flush(when) end
   if when>=fading then expire(when) end
   t=when
   if what==0 then
    lookFrom=t+f.after
    turn()
    if lit and lit.at<=t and not casting and not channel and gcdAt>t and t>=0 then lit.play() end
   elseif what==-1 then
    if t>=pauseAt and t<pauseEnd then turn() else drum() end
   elseif what<0 then plays[-1-what]()
   else
    local S,amount,critical=arriving[what],arriveDamage[what],arriveCrit[what]
    -- The others keep their order.
    for i=what,flying-1 do arriveAt[i],arriving[i],arriveDamage[i],arriveCrit[i],sent[i]=arriveAt[i+1],arriving[i+1],arriveDamage[i+1],arriveCrit[i+1],sent[i+1] end
    flying=flying-1
    deal(S,amount,critical,true)
   end
   steps=steps+1
   if steps%16==0 then
    if yieldFrame then yieldFrame() end
    if steps>most then error("Boucle de combat interrompue") end
   end
  end
 end
 return function()
  R=c.rng
  local n=p.duration+(p.durationVariation>0 and (roll("duration")*2-1)*p.durationVariation or 0)
  f.duration,f.distance=n,20
  t=0
  -- What the last fight left behind.
  for i=1,#worn do local a=worn[i];a.on=false;a.going=nil;if a.reset then a.reset() end end
  for i=1,#mods do stock[mods[i]]=false end
  for i=1,#stacks do local a=stacks[i];a.n,a.was,a.till,a.from,a.changed,a.gone=0,0,0,0,-huge,-huge end
  for _,one in pairs(clocks) do one.at=0 end
  for i=1,#majors do majors[i].at=0 end
  for i=1,#procs do for j=1,#procs[i] do local l=procs[i][j];l.ready,l.of=0,nil end end
  for i=1,dates do times[i]=huge end
  for i=1,#burns do burns[i].left=0 end
  if lit then lit.at=0 end
  for i=1,#lows do times[lows[i].at],since[lows[i].at]=n*(1-lows[i].under),0 end
  version=version+1
  sp,crit,hit,speed,pierce,fury,taken,marked,f.less=p.sp,0,0,p.castSpeed,0,1,0,0,0
  for i=1,#schools do power[schools[i]]=p.power[schools[i]] end
  direct,ticks,price=1,1,1
  full=p.mana
  mana,steady,spirit,doubled,surge,share,boost=full*(p.begins or 1),p.mp5/5,p.spirit,1,1,min(1,p.castingRegen),1 -- begins: the part of his mana that he has as the fight starts, all of it unless a measure says otherwise
  guided=p.spirit
  flows()
  lastTick,paidAt,restAt=0,-10,-10
  fading,waiting,flying,reaction,drawn=huge,0,0,.25,-huge
  lookAt,gcdAt,casting,channel,pick,own.hold,c.dry=0,0,nil,nil,nil,nil,nil
  if c.ready then c.ready() end
  own.reset()
  play()
  return n
 end
end
