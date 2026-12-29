-- What a change of the sheet is worth before any fight of its own (docs/MOTEUR.md). The worth of each statistic is
-- measured once around the present profile, by pairs of fights that share their luck. Another profile is then read as
-- a sum of its differences with this one. The caps, the sets and the talents are already in the two profiles.
-- An effect counts the same way: the present profile with this one effect more, in a few fights.
-- An estimate has a guess mark and an honest error. It ranks and it announces, it is never a verdict. Whatever does
-- not add up is named instead (blind): a talent, another way to fight. A number that this file does not know is
-- measured as it is, the present profile with this one value.
local S,M=DeltaSim,DeltaSimProfiles
local I=DeltaSimItems
local Q={}
S.guess=Q
local abs,sqrt,log,max,min=math.abs,math.sqrt,math.log,math.max,math.min

-- ---- the statistics that a fight reads, with the step that measures them. Small enough to stay on the same slope,
-- large enough to be seen in a few fights. A cap bends the slope of hit and expertise: measured at one and at three.
local plain={ap=100,rap=100,sp=60,holy=60,fire=60,nature=60,frost=60,mp5=15,spirit=60,intellect=60,spellCrit=3,spellHit=3,wandHit=3,armorPen=300,flatPhysicalDamage=10,pierce=60,run=.56}
local sided={crit=3,rangedCrit=3,mana=500}
local capped={hit=true,rangedHit=true,expertise=true}
local rates={hasteMult=true,rangedSpeed=true,castSpeed=true}
local schools={arcane=60,fire=60,frost=60,holy=60,nature=60,shadow=60}
-- Raw statistics that an engine reads beside the profile.
local beside={rogue={sp=60},mana={phys=10,holyHit=3}}
-- The numbers of a profile that have steps of their own.
Q.fields={}
for _,list in ipairs({plain,sided,capped,rates}) do for word in pairs(list) do Q.fields[word]=true end end
-- Already inside the others, or not read by a fight.
local silent={strength=true,agility=true,agiCrit=true,maxHealth=true,stamina=true,score=true,level=true,primaryMult=true,key=true,cast=true}
-- Compared piece by piece below, or only words.
local apart={power=true,equipment=true,ench=true,enchants=true,sets=true,rates=true,mh=true,oh=true,bow=true,stats=true,warnings=true,partial=true,name=true,yieldFrame=true,error=true}
local hands={"mh","oh","bow"}
local slotOf={mh=16,oh=17,bow=18}

-- ---- one model for each profile, fight and seed. A step is {n,mean,var,apply}: the paired difference of the fights
-- with this one change. The fights of the present profile are played once for all of them, by its copy `play`: a
-- series marks the profile that it plays.
local models={}
local function same(a,b) return S.same(a,b) end
function Q.model(ref)
 S.seed=S.seed or math.floor((time() or 1)%100000)+1
 for j,m in ipairs(models) do
  if m.seed==S.seed and same(m.ref,ref) then
   if j>1 then table.remove(models,j);table.insert(models,1,m) end
   return m
  end
 end
 local m={ref=M.copy(ref),play=M.copy(ref),seed=S.seed,steps={},own={},homes={}}
 table.insert(models,1,m)
 while #models>4 do table.remove(models) end
 return m
end
function Q.forget() models={} end

local function step(m,name,apply)
 local s=m.steps[name]
 if not s then s={name=name,n=0,mean=0,var=0,use=0,count=0};m.steps[name]=s end
 s.apply=s.apply or apply
 return s
end
local function add(terms,s,times)
 if times==0 then return end
 terms[#terms+1]={step=s,times=times}
 s.use,s.count=max(s.use,abs(times)),s.count+1
end
local function shift(k,d) return function(p) p[k]=p[k]+d end end
-- Piercing that takes back less than one per cent of a resistance takes nothing back: five points or fewer at level 60 (CasterEngine.lua,
-- ShamanStrikes.lua).
local function serves(points,level) return points/(points+8*(level or 60)+19)>=.01 and points or 0 end
-- Pieces that a class reads by their number (PaladinCombat.lua, WarriorCombat.lua), then the effects of its engine.
local LIBRAM=23203
-- What a piece, an enchant or a step of a set does for a tank alone (Foe.lua).
local function guards(kind,id) local F=DeltaSimFoe;return F~=nil and F.on() and F[kind]~=nil and F[kind][id]~=nil end
local function effectOf(p,slot)
 local id=p.equipment[slot]
 if not id then return end
 if S.engine=="caster" then
  local X,class=DeltaSimCasters,S.class.key
  local use,other=X.uses[id],I.items[id] and I.items[id].onUse
  return (X.procs[id] or X.low[id] or X.read[id] or use and (not use.only or use.only==class) or not use and other and other.observed and p.rates["summon"..other.observed]) and id or nil
 end
 local less=S.engine=="rage" and (slot==2 or slot==10) and S.class.hamstring and S.class.hamstring[id]
 local read=S.mana and S.mana.read
 return (M.itemEffect(id,p.target)~=nil or guards("pieces",id) or S.engine=="mana" and slot==18 and id==LIBRAM or less or read and read[id]) and id or nil
end
-- The shield of a tank, whatever it does by itself: he blocks with it, and some of his techniques need one.
local function guarded(p,slot)
 if slot~=17 or not (DeltaSimFoe and DeltaSimFoe.on()) or not S.roles.shield(S.roles.now) then return end
 local id=p.equipment[17]
 return id and (DeltaSimCatalog.items[id] or {}).wt=="Shield" and id or nil
end
-- Does this enchant fight? Its statistics are in the profile already.
local function charm(id) return id and ((S.engine=="caster" and DeltaSimCasters or I).enchants[id]~=nil or guards("enchants",id)) or false end
-- The bonuses that fight, for so many pieces of a set.
local function bonuses(p,id,n)
 if S.engine=="caster" then
  local steps={}
  for k in pairs(DeltaSimCasters.bonuses[id] or {}) do if n>=k then steps[#steps+1]=k end end
  local mine=DeltaSimCasters.class and DeltaSimCasters.class.steps
  for k in pairs(mine and mine[id] or {}) do if n>=k then steps[#steps+1]=k end end
  table.sort(steps);return table.concat(steps,",")
 end
 local set=I.sets[id] and M.setEffect(id,p.target)
 local list=""
 if set then for k=1,10 do if set.bonuses[k] and n>=k then list=list..k.."," end end end
 return list
end
-- Sets whose bonuses are written in the class files, by number of pieces.
local written={[2101]={3,5},[2106]={5},[1673]={4},[188]={5},[2098]={5},[526]={2},[501]={3},[502]={3},[527]={2,4},[2111]={5},
 -- those of the Warlock (WarlockCombat.lua)
 [345]={4},[346]={4},[391]={3},[392]={3},[541]={4},[547]={4},[481]={3,5},[499]={3,5},[500]={3},[529]={4},[2100]={5}}
local function crossed(id,a,b)
 for _,word in ipairs({"sets","setProcs"}) do
  local steps=guards(word,id) and DeltaSimFoe[word][id]
  if type(steps)=="table" then for k in pairs(steps) do if (a>=k)~=(b>=k) then return true end end end
 end
 for _,k in ipairs(S.mana and S.mana.steps and S.mana.steps[id] or written[id] or {}) do if (a>=k)~=(b>=k) then return true end end
 return false
end

-- From one hand to two, or back: the same weapon held the other way, without the off hand that it pushes out, with the
-- list of the class that follows the grip (WarriorProfiles.lua). Seen once for all the weapons of that type: a dagger has a pace of its
-- own, that the other hand hides (normalized speeds).
local function grip(ref,p)
 if not ref.mh or not p.mh or (ref.mh.two or false)==(p.mh.two or false) or p.oh and not ref.oh then return end
 for k,v in pairs(p.options) do if k~="style" and not same(v,ref.options[k]) then return end end
 for k in pairs(ref.options) do if k~="style" and p.options[k]==nil then return end end
 return function(q)
  q.options.style,q.mh.two,q.mh.type=p.options.style,p.mh.two,p.mh.type
  if not p.oh then
   q.oh,q.equipment[17],q.enchants.oh=nil,p.equipment[17],nil
   if q.ench then q.ench[17]=nil end
  end
 end
end
-- The same differences asked once more: their steps count for one question more.
function Q.again(terms) for _,t in ipairs(terms) do local s=t.step;s.use,s.count=max(s.use,abs(t.times)),s.count+1 end end
-- The same without asking for any fight: what is not measured yet stays unknown.
function Q.glance(m,p)
 local uses={};for name,s in pairs(m.steps) do uses[name]={s.use,s.count} end
 local terms,blind=Q.read(m,p)
 for name,s in pairs(m.steps) do local u=uses[name];if u then s.use,s.count=u[1],u[2] else m.steps[name]=nil end end
 return terms,blind
end
-- The differences between the present profile and p, as steps with a number of times. The second value names what no
-- step can say: those profiles fight.
function Q.read(m,p)
 local ref,terms,blind=m.ref,{},nil
 local quiet=S.mana and S.mana.silent or silent -- a field that a class counts in others
 local reads=DeltaSimFoe and DeltaSimFoe.on() and DeltaSimFoe.read() or {} -- what only the blows that strike him read
 local function dark(why) blind=blind or {};blind[#blind+1]=why end
 -- Only a weapon that strikes or shoots in the fight changes its rhythm: the blade of who shoots is read by his hawk, and by nothing else.
 local fights=S.class and S.class.combat
 local arms=fights and fights.arms and table.concat(fights.arms(p)," ")
 local function swings(h) return not arms or arms:find(h,1,true)~=nil end
 local held=grip(ref,p)
 local empty=held and ref.oh and not p.oh
 if held then
  add(terms,step(m,"grip "..(p.mh.two and "two " or "one ")..tostring(p.mh.type)..(empty and " alone" or ""),held),1)
  terms.held=swings("mh")
 end
 -- The pet of a Hunter takes the better of his two chances of a critical strike: what moves both counts once for it.
 local both=0
 if S.mana and S.mana.hunter and ref.crit and ref.rangedCrit then
  local close,far=p.crit-ref.crit,p.rangedCrit-ref.rangedCrit
  if close*far>0 then
   both=close>0 and min(close,far) or max(close,far)
   local by=both>0 and 3 or -3
   add(terms,step(m,"crits"..(by>0 and "+" or "-"),function(q) q.crit,q.rangedCrit=q.crit+by,q.rangedCrit+by end),both/by)
  end
 end
 for k,v in pairs(p) do
  local old=ref[k]
  if both~=0 and (k=="crit" or k=="rangedCrit") then old=old+both end
  if reads[k]==false then
  elseif reads[k] and k~="stats" and old and old~=v then add(terms,step(m,k.."+",shift(k,reads[k])),(v-old)/reads[k])
  elseif apart[k] or silent[k] or quiet[k] or old==v or both~=0 and (k=="crit" or k=="rangedCrit") and abs(v-old)<1e-9 then
  elseif schools[k] and p.power and old then
   -- The engine of the spells reads its schools in a table of their own.
   add(terms,step(m,k.."+",function(q) q[k],q.power[k]=q[k]+60,(q.power[k] or 0)+60 end),(v-old)/60)
  elseif k=="pierce" and old then add(terms,step(m,k.."+",shift(k,60)),(serves(v,ref.level)-serves(old,ref.level))/(serves(old+60,ref.level)-serves(old,ref.level)))
  elseif plain[k] and old and not (k=="spellHit" and S.engine=="caster") then add(terms,step(m,k.."+",shift(k,plain[k])),(v-old)/plain[k])
  elseif sided[k] and old then
   -- Five hundred points of mana are more than half of what a character of level 20 has: a twelfth of it stays on the same slope.
   local size=k=="mana" and ref.level and ref.level<60 and max(20,math.floor(old/12)) or sided[k]
   local by=v>old and size or -size
   add(terms,step(m,k..(by>0 and "+" or "-"),shift(k,by)),(v-old)/by)
  elseif (capped[k] or k=="spellHit" and S.engine=="caster") and old then
   local by=v>old and 1 or -1
   local d=(v-old)*by
   local sign=by>0 and "+" or "-"
   local near=step(m,k..sign.."1",shift(k,by))
   near.rare=S.engine=="caster"
   if d<=1 then add(terms,near,d)
   else
    local far=step(m,k..sign,shift(k,3*by))
    far.rare=near.rare
    add(terms,near,1.5-d/2);add(terms,far,(d-1)/2)
   end
  elseif rates[k] and old then add(terms,step(m,k.."+",function(q) q[k]=q[k]*1.04 end),(v/old-1)/.04)
  elseif type(v)=="table" then if not same(old,v) and not (held and k=="options") then dark(k) end
  elseif type(old)=="table" then dark(k)
  else add(terms,step(m,k.."="..tostring(v),function(q) q[k]=v end),1) end
 end
 for k,v in pairs(ref) do
  if p[k]==nil and not apart[k] and not silent[k] and not quiet[k] then
   if type(v)=="table" then dark(k) else add(terms,step(m,k.."=nil",function(q) q[k]=nil end),1) end
  end
 end
 for _,words in ipairs({beside[S.engine] or {},reads.stats}) do for k,by in pairs(words) do
  local d=(p.stats[k] or 0)-(ref.stats[k] or 0)
  if d~=0 then add(terms,step(m,"stats."..k,function(q) q.stats[k]=(q.stats[k] or 0)+by end),d/by) end
 end end
 -- A weapon: the one in hand stretched to the new speed, its damage per second unchanged, then the damage that is
 -- missing. Half of a blow counts by swing and half by second. A wand only shoots: all of it counts by shot.
 for _,h in ipairs(hands) do
  local a,b=ref[h],p[h]
  if a and b then
   local ratio=b.speed/a.speed
   if (abs(ratio-1)>.02 or a.type~=b.type) and swings(h) then terms.loose=true end
   if abs(ratio-1)>1e-6 then
    local by=ratio>1 and 1.35 or .75
    add(terms,step(m,h..(ratio>1 and " slow" or " fast"),function(q) local w=q[h];w.speed,w.min,w.max=w.speed*by,w.min*by,w.max*by end),log(ratio)/log(by))
   end
   local missing=(b.min+b.max-(a.min+a.max)*ratio)/2
   if abs(missing)>1e-6 then
    add(terms,step(m,h.." damage",function(q) local w=q[h];w.min,w.max=w.min+15,w.max+15 end),missing/15*(a.type=="Wand" and 1/ratio or .5+.5/ratio))
   end
   local skill=(b.skill or 0)-(a.skill or 0)
   if skill~=0 then add(terms,step(m,h.." skill",function(q) q[h].skill=(q[h].skill or 0)+3 end),skill/3) end
   if b.type~=a.type and not (held and h=="mh") then local kind=b.type;add(terms,step(m,h.." type "..tostring(kind),function(q) q[h].type=kind end),1) end
   if b.school~=a.school then local kind=b.school;add(terms,step(m,h.." school "..tostring(kind),function(q) q[h].school=kind end),1) end -- a wand
   if (b.two or false)~=(a.two or false) and not held then dark(h.." two") end
  elseif (a or b) and not (h=="oh" and empty) then dark(h) end
 end
 -- What a piece holds can leave with it: seen once. What it would bring fights.
 local function holds(e,f,name,bare)
  if charm(f) then dark(name.." enchant") elseif charm(e) then add(terms,step(m,name.." bare",bare),1) end
 end
 if S.engine=="mana" or S.engine=="caster" then
  for _,slot in ipairs(M.slots) do if ref.ench[slot]~=p.ench[slot] and not (slot==17 and empty) then
   holds(ref.ench[slot],p.ench[slot],"slot "..slot,function(q)
    q.ench[slot]=nil
    for h,at in pairs(slotOf) do if at==slot then q.enchants[h]=nil end end
   end)
  end end
 else
  for _,h in ipairs(hands) do if ref.enchants[h]~=p.enchants[h] and not (h=="oh" and empty) then holds(ref.enchants[h],p.enchants[h],h,function(q) q.enchants[h]=nil;if q.ench then q.ench[slotOf[h]]=nil end end) end end
 end
 for _,slot in ipairs(M.slots) do
  if ref.equipment[slot]~=p.equipment[slot] and not (slot==17 and empty) then
   local worn,new=effectOf(ref,slot),effectOf(p,slot)
   local had,has=guarded(ref,slot),guarded(p,slot)
   if (had==nil)~=(has==nil) and not held then worn,new=worn or had,new or has end
   -- The statistics are summed already: without its name the worn piece only loses its effect.
   local function without(at) return step(m,"without "..at,function(q) q.equipment[at]=nil end) end
   if new then
    -- A ring or a trinket does the same in both places: seen once, less what it replaced there.
    local home=slot>=11 and slot<=14 and (m.homes[new] or slot) or slot
    m.homes[new]=home
    local rates=p.rates
    local s=step(m,"effect "..new..(home==slot and slot>14 and " "..slot or ""),function(q)
     q.equipment[home]=new
     for k,v in pairs(rates or {}) do if q.rates[k]==nil then q.rates[k]=v end end
    end)
    s.light=true
    add(terms,s,1)
    if home~=slot then
     if effectOf(ref,home) then add(terms,without(home),-1) end
     if worn then add(terms,without(slot),1) end
    end
   elseif worn then add(terms,without(slot),1) end
  end
 end
 for id,n in pairs(p.sets) do
  local old=ref.sets[id] or 0
  if old~=n and (bonuses(ref,id,old)~=bonuses(p,id,n) or crossed(id,old,n)) then add(terms,step(m,"set "..id.." "..n,function(q) q.sets[id]=n end),1) end
 end
 for id,old in pairs(ref.sets) do
  if not p.sets[id] and (bonuses(ref,id,old)~="" or crossed(id,old,0)) then add(terms,step(m,"set "..id.." 0",function(q) q.sets[id]=nil end),1) end
 end
 return terms,blind
end

-- ---- the measure
-- The same length of fighting for every step, whatever the length of a fight.
function Q.first() return max(6,min(24,math.floor(1080/max(10,DeltaSimDB.duration)+.5))) end
-- An effect more leaves the rest of the fight as it was: a third is enough to see it. One spell in a hundred that lands
-- or not shows up a dozen times in the usual number of fights: it takes three times as many (rare).
local function least(s,first) return s.light and math.ceil(first/3) or s.rare and 3*first or first end
-- What the present profile does, from the fights of the steps.
function Q.dps(m)
 if m.dps then return m.dps end
 local sum,n=0,m.own.n or 0
 for i=1,n do sum=sum+m.own.samples[i] end
 return n>0 and sum/n or 0
end
local function note(m,s)
 local a,b=m.own.samples,s.held.samples
 local n=min(#a,#b)
 local sum,square,own=0,0,0
 for i=1,n do local d=b[i]-a[i];sum=sum+d;square=square+d*d;own=own+a[i] end
 -- In the unit of the gaps (UI.lua).
 local by=S.measure=="hold" and 100*n/own or 1
 sum,square=sum*by,square*by*by
 s.n,s.mean=n,sum/n
 -- Two or three fights that agree by accident prove little: the spread is read with a small reserve.
 s.var=max(0,square/n-(sum/n)^2)/max(1,n-1)*(1+3/n)
 if s.light then s.var=max(s.var,((.3*s.mean)^2+(.005*S.scale(Q.dps(m)))^2)/n) end
end
-- Plays the missing fights of a step. run(jobs,n,kept) is the caller's, which knows when to give way.
function Q.measure(m,s,n,run)
 local jobs,kept={},{}
 if (m.own.n or 0)<n then jobs[1],kept[1]=m.play,m.own end
 s.held=s.held or {}
 if (s.held.n or 0)<n then
  local p=M.copy(m.ref);s.apply(p)
  jobs[#jobs+1],kept[#kept+1]=p,s.held
 end
 if #jobs>0 then run(jobs,n,kept) end
 m.turn=(m.turn or 0)+1;s.turn=m.turn
 -- What each technique did weighs ten times what the fights are worth, and nobody asks it of a step.
 s.held.agg=nil
 note(m,s)
end
-- The step whose fights would help the most: the one that most questions wait for, then the largest part of the
-- doubt that is left. cost: fights that a step may have in all. only: the steps that these questions need.
function Q.next(m,first,cost,enough,only)
 local pick,best
 for _,s in pairs(m.steps) do
  if s.use>0 and (only and only[s] or not only and not s.idle) then
   local worth
   if s.n<least(s,first) then worth=(s.light and 1e9 or 2e9)+s.count
   elseif s.n<(s.rare and 3*cost or cost) and not s.light then worth=sqrt(s.var)*min(s.use,1.5) end
   if worth and (not best or worth>best or worth==best and s.name<pick.name) then pick,best=s,worth end
  end
 end
 if not pick or best<1e9 and best<(enough or 1) then return end
 local n=least(pick,first)
 return pick,pick.n<n and n or min(pick.rare and 3*cost or cost,pick.n*2)
end
-- The sum: {guess,delta,margin}. The margin has what the steps leave open, and what a sum leaves out: nearly nothing
-- for statistics, a share of the damage for a weapon that changes the rhythm of the fight: the few blows of a
-- two-hander fall in or out of a fight, those of two blades even out (docs/MOTEUR.md).
-- partly: with what is measured so far, for a piece whose effect is still to be seen. The half of a point that is always left is
-- one of level 60: a leveling character has less of everything (Beta.lua). size: all that moves, added without its signs.
-- v: an earlier estimate of the same thing, written over.
local loose={rogue=.012,rage=.02,mana=.025}
function Q.value(m,terms,partly,v)
 local delta,var,size=0,0,0
 for _,t in ipairs(terms) do
  if t.step.n==0 and not partly then return end
  delta=delta+t.times*t.step.mean
  var=var+t.times^2*t.step.var
  size=size+abs(t.times*t.step.mean)
 end
 local low=m.ref.level and m.ref.level<60 and min(1,Q.dps(m)/600) or 1
 v=v or {guess=true,n=0}
 v.delta,v.size,v.margin=delta,size,sqrt(4*var+(.5*low*S.grain+.06*size)^2+((terms.held and 2 or terms.loose and 1 or 0)*(loose[S.engine] or 0)*S.scale(Q.dps(m)))^2)
 return v
end
-- The most that an effect unknown to the estimate was seen to bring, as a share of the damage: a piece used on
-- cooldown fills a short fight (docs/MOTEUR.md).
function Q.most() return .025+6/max(15,DeltaSimDB.duration) end
-- Nothing that a fight reads separates both. A few fights that end the same on both sides do not say so: with a quarter of a hundredth more of
-- critical strikes, twenty-four of them see no blow change one time in ten.
function Q.alike(ref,p) local terms,blind=Q.read({ref=ref,steps={},homes={}},p);return #terms==0 and not blind end
-- Everything at once, for a profile whose steps are measured already. Nil and the reasons when it has to fight.
function Q.tell(ref,p)
 local m=Q.model(ref)
 local terms,blind=Q.read(m,p)
 if blind then return nil,blind end
 return Q.value(m,terms)
end
-- What the next session needs to answer without a fight.
function Q.save(m)
 local steps={}
 for name,q in pairs(m.steps) do if q.n>0 then steps[name]={q.n,q.mean,q.var} end end
 return {dps=Q.dps(m),steps=steps}
end
function Q.load(m,saved)
 if type(saved)~="table" or type(saved.steps)~="table" or next(m.steps) then return end
 m.dps=type(saved.dps)=="number" and saved.dps or nil
 for name,q in pairs(saved.steps) do
  if type(q)=="table" and type(q[1])=="number" and type(q[2])=="number" and type(q[3])=="number" then m.steps[name]={name=name,n=q[1],mean=q[2],var=q[3],use=0,count=0} end
 end
end
