-- The best talents and the best habits for the sheet as it is: its outfit, its preparation and its fight. Both
-- searches run on the worker of Planner.lua. Nothing is learned in game: the answer goes on the character on trial
-- when the player asks for it, and can be undone.
local S,M,C,db=DeltaSim,DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog
local P,B,T=S.planner,S.bench,S.text
local trees,MAX=DeltaSimData.talentTrees,51
local max,min,abs=math.max,math.min,math.abs
local Q={talents={tried=0,part=0},habits={tried=0,part=0}}
S.search=Q
local function each(fn) for j,tr in ipairs(trees) do for _,v in ipairs(tr.talents) do fn(v,j) end end end

-- ---- the best legal trees when every rank of every talent has a worth. Exact, not a guess: two milliseconds.
-- A row opens with five points above it for each row, so a tree is filled row after row, and the best way to
-- spend every number of points is kept. low and high are the ranks allowed.
local function fill(list,low,high,worth)
 local best,top,steps,i={[0]=0},0,{},1
 while list[i] do
  -- The best way to spend k points in this row alone.
  local row,first,spent,most,picks=list[i].row,i,{[0]=0},0,{}
  while list[i] and list[i].row==row do
   local sum,far,pick,gain={},-1,{},worth[list[i].key]
   for k=0,most do
    if spent[k] then
     for r=low[i],high[i] do
      local v=spent[k]+gain[r]
      if not sum[k+r] or v>sum[k+r] then sum[k+r],pick[k+r],far=v,r,max(far,k+r) end
     end
    end
   end
   spent,most,picks[i]=sum,far,pick
   i=i+1
  end
  -- Then on top of every number of points spent above it.
  local sum,far,take={},-1,{}
  for s=0,top do
   if best[s] then
    for k=0,min(most,MAX-s) do
     if spent[k] and (k==0 or s>=5*row) then
      local v=best[s]+spent[k]
      if not sum[s+k] or v>sum[s+k] then sum[s+k],take[s+k],far=v,k,max(far,s+k) end
     end
    end
   end
  end
  if far<0 then return {},-1 end
  best,top=sum,far
  steps[#steps+1]={first=first,last=i-1,picks=picks,take=take}
 end
 return best,top,steps
end
-- One tree. A talent that asks for another one is tried twice: left out, and taken on its complete root. The last
-- ones first, because a root can have a root of its own.
local function grow(list,worth,floor)
 local at,links,low,high={},{},{},{}
 for i,v in ipairs(list) do at[v.key]=i;low[i],high[i]=floor[v.key] or 0,v.max end
 for i=#list,1,-1 do
  local root=at[DeltaSimPrereqs[list[i].key]]
  if root then links[#links+1]={i,root} end
 end
 local best,ways={},{}
 local function branch(j)
  if not links[j] then
   for i in ipairs(list) do if low[i]>high[i] then return end end
   local sum,top,steps=fill(list,low,high,worth)
   for s=0,top do if sum[s] and (not best[s] or sum[s]>best[s]) then best[s],ways[s]=sum[s],steps end end
   return
  end
  local leaf,root=links[j][1],links[j][2]
  local a,b,c=low[leaf],high[leaf],low[root]
  if a==0 then high[leaf]=0;branch(j+1);high[leaf]=b end
  local gain,useful=worth[list[leaf].key],a>0
  for r=1,b do useful=useful or gain[r]>gain[0] end
  if useful then low[leaf],low[root]=max(1,a),list[root].max;branch(j+1);low[leaf],low[root]=a,c end
 end
 branch(1)
 return best,function(s,out)
  local steps=ways[s]
  for j=#steps,1,-1 do
   local step=steps[j]
   local k=step.take[s]
   s=s-k
   for i=step.last,step.first,-1 do
    local r=step.picks[i][k]
    if r>0 then out[list[i].key]=r end
    k=k-r
   end
  end
 end
end
-- worth[key][rank], from rank 0. floor[key]: what stays whatever happens. Every point is spent.
function Q.solve(worth,floor)
 local sums,read={},{}
 for j,tr in ipairs(trees) do sums[j],read[j]=grow(tr.talents,worth,floor or {}) end
 local pair,split={},{}
 for a,x in pairs(sums[1]) do
  for b,y in pairs(sums[2]) do
   local s=a+b
   if s<=MAX and (not pair[s] or x+y>pair[s] or x+y==pair[s] and a<split[s]) then pair[s],split[s]=x+y,a end
  end
 end
 local best,at
 for s=0,MAX do
  local v=pair[s] and sums[3][MAX-s] and pair[s]+sums[3][MAX-s]
  if v and (not best or v>best) then best,at=v,s end
 end
 if not best then return end
 local talents={}
 read[1](split[at],talents);read[2](at-split[at],talents);read[3](MAX-at,talents)
 return talents,best
end

-- ---- what is tried: talents and a way to play them, on the sheet of the search. The fights already fought stay
-- with it, and a search that was interrupted finds them again.
local last
local function name(talents,options)
 local list={}
 for k,v in pairs(options) do list[#list+1]=k.."="..tostring(v) end
 table.sort(list)
 return C.TalentString(talents).."/"..table.concat(list,",")
end
local function try(talents,options)
 local key=name(talents,options)
 local q=last.tries[key]
 if not q then q={key=key,talents=talents,options=options,acc={}};last.tries[key]=q end
 return q
end
local function sheet(q)
 local z={}
 for k,v in pairs(last.base) do z[k]=v end
 -- A tree with a hole in it is not legal, but it can be fought with: that is how the worth of a point is measured.
 z.talents,z.options,z.loose=q.talents,q.options,true
 return z
end
-- Brings each try to n fights. They share the luck of the whole workshop, and give way to a tooltip every few tries.
local function fight(job,list,n)
 local jobs,held={},{}
 local function go()
  while S.auto.focused() do P.yielded=true;coroutine.yield() end
  P.yielded=nil
  local advance=S.makeSeries(jobs,n,nil,nil,nil,nil,held)
  repeat
   local ok,res=advance(P.left())
   if not ok then error(res,0) end
   if not res then coroutine.yield() end
  until res
  -- The damage of each technique is not read here.
  for _,acc in ipairs(held) do acc.agg=nil end
  jobs,held={},{}
 end
 for _,q in ipairs(list) do
  if not q.error and (q.acc.n or 0)<n then
   local p=M.build(sheet(q),DeltaSimDB);job.pause()
   if p.error then q.error=p.error else jobs[#jobs+1],held[#held+1]=p,q.acc;job.tried=job.tried+1;if job.step then job.step() end end
   if #jobs==8 then go() end
  end
 end
 if #jobs>0 then go() end
end
local function gain(a,b,n) return S.pairedDiff(a.acc.samples,b.acc.samples,n) end
local function mean(q,n) local sum=0;for j=1,n do sum=sum+q.acc.samples[j] end;return sum/n end
local function alike(a,b,n) for j=1,n do if a.acc.samples[j]~=b.acc.samples[j] then return false end end return true end
-- Points to move from one build to the other.
local function moved(a,b)
 local more,less=0,0
 for k,r in pairs(b) do more=more+max(0,r-(a[k] or 0)) end
 for k,r in pairs(a) do less=less+max(0,r-(b[k] or 0)) end
 return max(more,less)
end
Q.moved=moved
local function holds(talents,floor) for k,r in pairs(floor) do if (talents[k] or 0)<r then return false end end return true end

-- ---- the worth of every point around a build. A talent already taken is fought without its points, another one
-- with all its ranks: a whole talent is easier to measure than one point. A short look first: a talent that changes
-- nothing at all gives the same fights, to the last digit.
local function worths(job,cur,floor,n)
 local asked,list,look={},{cur},max(3,math.ceil(n/3))
 local function with(key,rank) local t=M.copy(cur.talents);t[key]=rank>0 and rank or nil;return try(t,cur.options) end
 each(function(v)
  local x,kept,one=cur.talents[v.key] or 0,floor[v.key] or 0,{}
  if x>kept then one.less=with(v.key,kept);list[#list+1]=one.less end
  if x<v.max then one.more=with(v.key,v.max);list[#list+1]=one.more end
  asked[v.key]=one
 end)
 fight(job,list,look)
 local rest={}
 for _,q in ipairs(list) do if not q.error and (q==cur or not alike(cur,q,look)) then rest[#rest+1]=q end end
 fight(job,rest,n)
 local worth={}
 each(function(v)
  local x,kept,one=cur.talents[v.key] or 0,floor[v.key] or 0,asked[v.key]
  local function per(q,points)
   if not q then return 0 end
   -- Two daggers for Mutilate, for example: out of reach with this outfit.
   if q.error then return -1000 end
   return q.acc.n<n and 0 or (gain(cur,q,n))/points
  end
  local down,up=-per(one.less,x-kept),per(one.more,v.max-x)
  local gains={}
  for r=0,v.max do gains[r]=r<x and (r-x)*down or (r-x)*up end
  worth[v.key]=gains
 end)
 return worth
end
-- The builds these worths allow, from a few points moved to all of them: every point that stays where toward has it
-- earns a small bonus, a larger one each time. A point that brings nothing goes where the closest known build has it.
local bonuses={.00001,.0005,.001,.002,.004,.008}
local function candidates(job,cur,worth,floor,toward,dps)
 local list,seen,guide,most={},{[cur.key]=true},{},0
 for _,b in ipairs(job.known) do local n=MAX-moved(b.talents,cur.talents);if n>most then guide,most=b.talents,n end end
 for _,k in ipairs(bonuses) do
  local bent={}
  for key,gains in pairs(worth) do
   local x,y,line=toward[key] or 0,guide[key] or 0,{}
   for r=0,#gains do line[r]=gains[r]+dps*(k*min(r,x)+.000001*min(r,y)) end
   bent[key]=line
  end
  local talents=Q.solve(bent,floor);job.pause()
  local q=talents and try(talents,cur.options)
  if q and not seen[q.key] then seen[q.key]=true;list[#list+1]=q end
 end
 return list
end
-- Better than the build on the sheet: what the page shows while the search goes on.
local function publish(job,q)
 local own=job.own
 local n=min(own.acc.n or 0,q.acc.n or 0)
 if q==own or n<job.look then return end
 local delta,margin=gain(own,q,n)
 if delta>0 and (not job.best or delta>job.best.delta) then job.best={q=q,delta=delta,margin=margin,n=n} end
end
-- From one build to a better one until nothing brings more: worths, the legal builds they allow, then real fights
-- between these. limit: the points that may move at all.
local function climb(job,q,floor,n,limit)
 for _=1,6 do
  local legal=holds(q.talents,floor)
  local worth=worths(job,q,floor,n)
  local list={}
  for _,z in ipairs(candidates(job,q,worth,floor,q.talents,mean(q,n))) do
   if not limit or moved(job.own.talents,z.talents)<=limit then list[#list+1]=z end
  end
  fight(job,list,n)
  local best,top
  for _,z in ipairs(list) do local d=not z.error and gain(q,z,n);if d and (not top or d>top) then best,top=z,d end end
  if not best then break end
  fight(job,{q,best},3*n)
  local delta,margin=gain(q,best,3*n)
  if legal and delta<=.3*margin then break end
  q=best;publish(job,q)
 end
 return q
end

-- ---- how a set of talents is played. What the room of the habits calls automatic follows the talents, so every
-- build is tried in each of these ways. The rest of the habits stay those of the sheet.
local function settled(base)
 local o=M.copy(base.options)
 if not S.mana then
  if o.useSnD==nil then o.useSnD=(base.talents.ImprovedSliceAndDice or 0)>=3 end
  o.backstab=M.build(base,DeltaSimDB).options.backstab and true or false
 elseif S.mana.lists then o.style=S.mana.style(base) end
 return o
end
local function ways(talents,options,free)
 local list,base={},last.base
 local function add(change) local o=M.copy(options);for k,v in pairs(change) do o[k]=v end;list[#list+1]=try(talents,o) end
 if not S.mana then
  local i=db.items[base.gear[16]]
  for _,slice in ipairs({true,false}) do
   add({useSnD=slice,backstab=false})
   if i and i.wt=="Dagger" and not talents.Mutilate then add({useSnD=slice,backstab=true}) end
  end
  return list
 end
 -- A class that casts: each list of priorities that these talents can play.
 if S.mana.lists then
  for _,name in ipairs(S.mana.lists(talents,base)) do if free or name==options.style then add({style=name}) end end
  if #list==0 then add({style=S.mana.style({talents=talents,buffs=base.buffs})}) end
  return list
 end
 -- The Warrior's list follows the talents and the weapon by itself (WarriorProfiles.lua), that of a tank his role (ManaProfiles.lua).
 if S.mana.warrior or DeltaSimFoe and DeltaSimFoe.on() then add({});return list end
 local known=S.class.builds[S.mana.detect(talents)]
 if not S.mana.hunter then add({style=known.style});return list end
 -- Lone Wolf is worth something without a pet only, the other builds with one.
 local R,own,pets=S.workshop.rooms.target,base.options.pet,{}
 if own=="PetNone" then own=S.live.options.pet~="PetNone" and S.live.options.pet or known.pet~="PetNone" and known.pet or "Cat" end
 if talents.loneWolf then pets[1]="PetNone" end
 if not talents.loneWolf or base.options.pet~="PetNone" then pets[#pets+1]=own end
 for _,where in ipairs({"ranged","weave","melee"}) do
  if free or where==R.place(base) then
   local z={talents=talents,options={}};R.stand(z,where)
   for _,pet in ipairs(pets) do add({style=z.options.style,pet=pet}) end
  end
 end
 return list
end
local function played(job,q,n,free)
 local best,top
 local list=ways(q.talents,q.options,free)
 fight(job,list,n)
 for _,z in ipairs(list) do local v=not z.error and mean(z,n);if v and (not top or v>top) then best,top=z,v end end
 return best,top
end
-- A climb, then the other ways to play what it found, as long as that changes something.
local function explore(job,q,floor,n,free,limit)
 for _=1,3 do
  q=climb(job,q,floor,n,limit)
  local z=played(job,q,3*n,free)
  if not z or z.key==q.key then break end
  fight(job,{q},3*n) -- a climb that found nothing left it with fewer
  if gain(q,z,3*n)<=0 then break end
  q=z;publish(job,q)
 end
 return q
end

-- ---- the talents. Three answers at most: a few points moved, the best build that keeps the points of the player, and
-- the best one that keeps nothing.
Q.few=10
Q.keep={}
-- Fights of a first look: as many seconds of simulated combat whatever the fight, never fewer than five fights, three
-- when each one lasts more than five minutes.
Q.seconds=540
local function amount() local d=DeltaSimDB.duration;return max(d>300 and 3 or 5,min(24,math.ceil(Q.seconds/d))) end
-- What stays: the talents the player locked, and those that change nothing in this fight. The simulation cannot say what
-- they are for, so it does not throw them away. sure: the locked ones alone.
local function floors(job,n)
 local kept,sure={},{}
 local list={}
 for key,x in pairs(last.base.talents) do
  if Q.keep[key] then kept[key],sure[key]=x,x
  else
   local t=M.copy(last.base.talents);t[key]=nil
   list[#list+1]={key=key,rank=x,q=try(t,job.own.options)}
  end
 end
 table.sort(list,function(a,b) return a.key<b.key end)
 local tries={job.own}
 for _,one in ipairs(list) do tries[#tries+1]=one.q end
 fight(job,tries,n)
 for _,one in ipairs(list) do if not one.q.error and alike(job.own,one.q,n) then kept[one.key]=one.rank end end
 return kept,sure
end
-- Among builds as good as the best one, the closest to the talents of the player: a point is only moved for something.
local function simplest(job,q,floor,n)
 fight(job,{q},12*n)
 local dps=S.scale(mean(q,12*n))
 local list=candidates(job,q,worths(job,q,floor,n),floor,job.own.talents,dps)
 fight(job,list,6*n)
 table.sort(list,function(a,b) local x,y=moved(job.own.talents,a.talents),moved(job.own.talents,b.talents);if x~=y then return x<y end return a.key<b.key end)
 for _,z in ipairs(list) do
  if not z.error and moved(job.own.talents,z.talents)<moved(job.own.talents,q.talents) and gain(q,z,6*n)>=-.001*dps then
   fight(job,{z},12*n)
   if gain(q,z,12*n)>=-.001*dps then return z end
  end
 end
 return q
end
-- The number of an answer comes from fights that did not serve to choose it: two hundred, six hundred when a doubt is
-- left. All of them share these fights. Returns one result for each profile, then the number of fights.
local function fresh(job,jobs)
 local function go(n,from)
  while S.auto.focused() do P.yielded=true;coroutine.yield() end
  P.yielded,job.step=nil,nil
  local advance=S.makeSeries(jobs,n,from,nil,from~=nil,true)
  repeat
   local ok,res,part=advance(P.left())
   if not ok then error(res,0) end
   job.part=max(job.part,.9+.1*(part or 0)*n/600)
   if res then return res end
   coroutine.yield()
  until false
 end
 local n,res=200,go(200)
 for j=2,#jobs do
  local delta,margin=S.pairedDiff(res[1].samples,res[j].samples,n)
  if n==200 and margin>.5*S.grain and abs(delta)<=1.5*margin then n=600;res=go(600,200);break end
 end
 return res,n
end
-- What changes from one build to another, in the order of the trees. idle: a point that changes nothing in this fight.
function Q.moves(from,to,idle)
 local list={}
 each(function(v,j)
  local a,b=from[v.key] or 0,to[v.key] or 0
  if a~=b then list[#list+1]={talent=v,tree=j,from=a,to=b,idle=idle and idle[v.key] or nil} end
 end)
 return list
end
local function idle(job,q,other)
 local out,list={},{}
 for key in pairs(q.talents) do
  if (other.talents[key] or 0)<q.talents[key] then
   local t=M.copy(q.talents);t[key]=nil
   list[#list+1]={key=key,q=try(t,q.options)}
  end
 end
 table.sort(list,function(a,b) return a.key<b.key end)
 local tries={q}
 for _,one in ipairs(list) do tries[#tries+1]=one.q end
 fight(job,tries,job.look)
 for _,one in ipairs(list) do if not one.q.error and alike(q,one.q,job.look) then out[one.key]=true end end
 return out
end
local function profiles(list) local out={};for j,q in ipairs(list) do out[j]=M.build(sheet(q),DeltaSimDB) end;return out end
-- The options to write on the sheet. A choice that the talents make by themselves stays automatic.
local function automatic(q)
 local o=M.copy(q.options)
 if not S.mana then
  if o.useSnD==((q.talents.ImprovedSliceAndDice or 0)>=3) then o.useSnD=nil end
  local z=sheet({talents=q.talents,options=M.copy(o)});z.options.backstab=nil
  if o.backstab==(M.build(z,DeltaSimDB).options.backstab and true or false) then o.backstab=nil end
 elseif S.mana.lists and o.style==S.mana.style({talents=q.talents,buffs=last.base.buffs}) then o.style=nil end
 return o
end
local function answers(job,list)
 local tries,seen={job.own},{}
 for _,one in ipairs(list) do if not seen[one.q.key] and moved(job.own.talents,one.q.talents)>0 then seen[one.q.key]=true;tries[#tries+1]=one.q;one.at=#tries end end
 if #tries==1 then return {} end
 local gone={}
 for j=2,#tries do gone[j]={idle(job,job.own,tries[j]),idle(job,tries[j],job.own)} end
 local res,n=fresh(job,profiles(tries))
 local out={}
 for _,one in ipairs(list) do
  local r=one.at and res[one.at]
  if r then
   local delta,margin=S.pairedDiff(res[1].samples,r.samples,n)
   local lost,spare=gone[one.at][1],gone[one.at][2]
   for key in pairs(lost) do spare[key]=true end
   out[#out+1]={name=one.name,talents=M.copy(one.q.talents),options=automatic(one.q),delta=delta,margin=margin,n=n,dps=r.dps,base=res[1].dps,
    causes=S.loot.causes(res[1],r),points=moved(job.own.talents,one.q.talents),moves=Q.moves(job.own.talents,one.q.talents,spare),
    habits=S.workshop.rooms.target.compare(sheet(job.own),sheet(one.q)),samples=r.samples}
  end
 end
 return out
end
-- only: the best build alone, for the search of the outfit.
local function talents(job,only)
 local n,base=job.look,last.base
 local own=try(base.talents,settled(base))
 job.own,job.known=own,S.companion.builds(true)
 fight(job,{own},n)
 if own.error then job.reason=own.error;return end
 local kept,sure=floors(job,2*n)
 job.kept=kept
 local loose=not only and (not S.same(kept,sure) or S.mana and S.mana.hunter) or false
 local steps,done=loose and 8 or 6,0
 -- About a hundred tries a step: the bar moves between two of them.
 local mark=0
 job.step=function() job.part=max(job.part,min(.9,.9*(done+min(.9,(job.tried-mark)/120))/steps)) end
 local function step() done,mark=done+1,job.tried;job.step() end
 local function best(list,m)
  fight(job,list,m)
  local pick,top
  for _,q in ipairs(list) do local v=mean(q,m);if not top or v>top then pick,top=q,v end end
  return pick,top
 end
 -- A few points around the build of the player: the first useful answer.
 local near=only and own or explore(job,own,kept,n,false,Q.few);step()
 -- Then the whole trees, from there and from the known builds, the best one first: a search that goes up from one side
 -- only can stop on a hill.
 local ends,starts={explore(job,near,sure,n,true)},{};step()
 -- Two specialisations of a caster have no spell in common, so no luck in common either: they ask for more fights. A
 -- Hunter who shoots and one who strikes are as far apart.
 local first,last_look=n,6*n
 if S.mana and (S.mana.caster or S.mana.hunter) then first,last_look=8*n,24*n end
 for _,b in ipairs(job.known) do
  if not S.same(b.talents,base.talents) then
   local z,v=played(job,try(b.talents,own.options),first,true)
   if z then starts[#starts+1]={q=z,v=v} end
  end
 end
 table.sort(starts,function(a,b) if a.v~=b.v then return a.v>b.v end return a.q.key<b.q.key end)
 -- Another start is worth its time when it can still catch up with what the last ones gained.
 local lift=0
 for j=1,3 do
  local one=starts[j]
  local _,top=best(ends,first)
  if one and (j==1 or one.v+max(1.5*lift,.04*top)>top) then
   local z=explore(job,one.q,sure,n,true)
   fight(job,{z},first);lift=max(lift,mean(z,first)-one.v)
   ends[#ends+1]=z
  end
  step()
 end
 -- The best of them with more fights, then without the points moved for nothing.
 local top=climb(job,(best(ends,last_look)),sure,3*n)
 local list={{name="best",q=simplest(job,top,sure,n)}}
 if not only then table.insert(list,1,{name="few",q=simplest(job,near,kept,n)}) end
 step()
 if loose then
  -- The same search with the points that change nothing in this fight: from both sides again.
  local held={explore(job,near,kept,n,false),explore(job,top,kept,n,false)};step()
  list[3]={name="kept",q=simplest(job,climb(job,(best(held,last_look)),kept,3*n),kept,n)};step()
 end
 -- An answer is a gain beyond its margin, never less. From the one that asks the least to the one that asks the most:
 -- each has to do clearly better than the one before it, on the same fights.
 local by,out={},{}
 for _,a in ipairs(answers(job,list)) do if a.delta>a.margin then by[a.name]=a end end
 for _,key in ipairs({"few","kept","best"}) do
  local a,before=by[key],out[#out]
  if a and before then local d,m=S.pairedDiff(before.samples,a.samples,a.n);if d<=m then a=nil end end
  if a then out[#out+1]=a end
 end
 if #out>1 and out[1].name=="few" and out[1].points>=out[#out].points then table.remove(out,1) end
 for j,a in ipairs(out) do a.samples=nil;if j==#out then a.name="best" end end
 return out
end

-- ---- the habits. One change at a time, then two together among the most promising, until nothing brings more. From
-- the way the player plays, then from what the talents ask for.
local function habits(job)
 local n,base,R=job.look,last.base,S.workshop.rooms.target
 local own=try(base.talents,M.copy(base.options))
 job.own=own
 fight(job,{own},n)
 if own.error then job.reason=own.error;return end
 local choices,start={},{talents=base.talents,options=M.copy(base.options)}
 for _,o in ipairs(R.switches(base)) do
  if not o.plain and not o.pets and not (o.shared and o.on(base)) then
   for _,v in ipairs(o.values or {{true},{false}}) do choices[#choices+1]={option=o,value=v[1]} end
   if o.key=="stand" then R.stand(start,R.place({options={style=S.class.builds[S.mana.detect(base.talents,base)].style}})) else start.options[o.key]=nil end
  end
 end
 local function has(q,one) local z=sheet(q);if one.option.values then return one.option.read(z)==one.value end return one.option.on(z)==one.value end
 local function put(q,one)
  local z={talents=q.talents,options=M.copy(q.options)}
  if one.option.values then one.option.write(z,one.value) else one.option.put(z,one.value) end
  return try(z.talents,z.options)
 end
 local function order(a,b) if a.v~=b.v then return a.v>b.v end return a.q.key<b.q.key end
 local function judge(q,list,look)
  local tries={q}
  for j,one in ipairs(list) do tries[j+1]=one.q end
  fight(job,tries,look)
  for j=#list,1,-1 do if list[j].q.error then table.remove(list,j) else list[j].v,list[j].m=gain(q,list[j].q,look) end end
  table.sort(list,order)
 end
 local function tune(q)
  local look=n
  for _=1,8 do
   local list={}
   for _,one in ipairs(choices) do if not has(q,one) then list[#list+1]={q=put(q,one),one=one} end end
   judge(q,list,look)
   local pairs2={}
   if look==n then
    for j=1,min(7,#list) do for k=j+1,min(7,#list) do
     if list[j].one.option~=list[k].one.option then pairs2[#pairs2+1]={q=put(list[j].q,list[k].one)} end
    end end
    judge(q,pairs2,look)
   end
   for _,one in ipairs(pairs2) do list[#list+1]=one end
   table.sort(list,order)
   local tries,best,top={q}
   for _,one in ipairs(list) do if #tries<=(look==n and 3 or 6) and one.v+(look==n and 0 or one.m)>0 then tries[#tries+1]=one.q end end
   fight(job,tries,4*look)
   for j=2,#tries do local d,m=gain(q,tries[j],4*look);if d>.3*m and (not top or d>top) then best,top=tries[j],d end end
   if best then q=best;publish(job,q)
   -- A habit worth less than a hundredth hides in the luck of a first look. Each one alone, with four times the fights,
   -- then sixteen times for those that may still be worth something.
   elseif look==n then look=4*n
   else break end
  end
  return q
 end
 local list={tune(own)};job.part=.45
 local second=try(start.talents,start.options)
 fight(job,{second},n)
 if not second.error then list[2]=tune(second) end
 job.part=.85
 fight(job,list,8*n)
 local q=list[2] and mean(list[2],8*n)>mean(list[1],8*n)+.001*mean(own,n) and list[2] or list[1]
 -- A habit that brings nothing on its own goes back to what the player does.
 local dps=S.scale(mean(q,n))
 for _,one in ipairs(choices) do
  if has(own,one) and not has(q,one) then
   local z=put(q,one)
   fight(job,{z},8*n)
   if not z.error and gain(q,z,8*n)>=-.001*dps then q=z end
  end
 end
 local changed=R.compare(sheet(own),sheet(q))
 if #changed==0 then return {} end
 -- Written as changes of the sheet: what the player never touched stays automatic.
 local z={talents=base.talents,options=M.copy(base.options)}
 for _,one in ipairs(choices) do if has(q,one) and not has(own,one) then if one.option.values then one.option.write(z,one.value) else one.option.put(z,one.value) end end end
 if #R.compare(sheet(z),sheet(q))>0 then z.options=M.copy(q.options) end
 local res,m=fresh(job,profiles({own,q}))
 local delta,margin=S.pairedDiff(res[1].samples,res[2].samples,m)
 if delta<=margin then return {} end
 return {{name="best",talents=base.talents,options=z.options,delta=delta,margin=margin,n=m,dps=res[2].dps,base=res[1].dps,causes=S.loot.causes(res[1],res[2]),habits=changed}}
end

-- ---- after the best outfit (Outfit.lua, Ideal.lua): the talents, then the habits, that suit it best. One round is
-- enough: with them, the search of the outfit finds the same one again, or one worth 0.3 % more (docs/ATELIER.md).
function Q.follow(work,pause)
 local O=S.outfit
 local row=O.results[1]
 -- No outfit does clearly better than the worn one: that one is kept.
 if not row or row.delta<=row.margin then row={base=work.base,delta=0,margin=0,n=0,changes={}} end
 -- from and wide place the bar of each of the two on a single one.
 local function job(from,wide) last.tries={};O.following={look=amount(),tried=0,part=0,keep=M.copy(Q.keep),pause=pause,from=from,wide=wide};return O.following end
 local base=M.copy(row.base)
 last={base=base,now=B.conditions(base),tries={}}
 local first=job(0,.85)
 local found=talents(first,true)
 local a=found and found[1]
 local extra={points=0,habits=0}
 if a then
  -- The room of the talents can show them, once this outfit is on the character on trial.
  Q.remember("talents",last.now,found,first)
  base.talents,base.options=M.copy(a.talents),M.copy(a.options);extra.points,extra.habits=a.points,#a.habits
 end
 local second=job(.85,.15)
 local b=habits(second)
 b=b and b[1]
 if b then base.options=M.copy(b.options);extra.habits=extra.habits+#b.habits end
 if a or b then
  -- One number for the whole, from fights that chose neither.
  local with=M.build(base,DeltaSimDB)
  local res,n=fresh(second,{work.ref,M.build(row.base,DeltaSimDB),with})
  local delta,margin=S.pairedDiff(res[1].samples,res[3].samples,n)
  extra.delta,extra.margin=S.pairedDiff(res[2].samples,res[3].samples,n)
  if extra.delta>extra.margin then
   row.base,row.delta,row.margin,row.old,row.dps,row.n,row.extra=base,delta,margin,res[1].dps,res[3].dps,n,extra
   row.note=with.warnings[1] or work.ref.warnings[1]
   O.results[1],O.best,O.index=row,row,1
  end
 end
 O.following=nil
end

-- ---- the controls, and the last answers: undoing a change or going back to another fight finds them again.
local memory={}
-- The conditions of a search, its talents and its habits apart: an answer still holds once it is on the sheet.
local function apart(now)
 local z=M.copy(now)
 local t,o=z.base.talents,z.base.options
 z.base.talents,z.base.options=nil,nil
 return z,t,o
end
function Q.remember(kind,now,found,job)
 local around,t,o=apart(now)
 table.insert(memory,1,{kind=kind,around=around,talents=t,options=o,answers=found,keep=job.keep,kept=job.kept,tried=job.tried})
 while #memory>8 do table.remove(memory) end
end
function Q.running(kind) return P.task~=nil and P.task.kind==kind end
function Q.stop() if P.task then P.stop() end end
-- Stopped before its end, and nothing changed since: it goes on from the fights already fought.
function Q.halted(kind)
 local job=Q[kind]
 return job.pause~=nil and job.part<1 and not Q.running(kind) and not job.reason and last~=nil and S.same(job.keep,Q.keep) and S.same(last.now,B.conditions(S.sheet))
end
function Q.lock(key) Q.stop();Q.keep[key]=not Q.keep[key] or nil end
function Q.start(kind)
 if not S.engine or S.ep or not S.live or not S.sheet then return end
 S.seed=S.seed or math.floor(time()%100000)+1
 local base=M.copy(S.sheet)
 local now=B.conditions(base)
 if not last or not S.same(last.now,now) then last={base=base,now=now,tries={}} end
 local job={kind=kind,look=amount(),tried=0,part=0,keep=M.copy(Q.keep),version=S.version}
 Q[kind]=job
 P.run({kind=kind,base=base,holds=function() return S.same(now,B.conditions(S.sheet)) end,fail=function(text) job.reason=text end,
  search=function(_,pause)
   job.pause=pause
   local found=(kind=="talents" and talents or habits)(job)
   job.best,job.part=nil,1
   if found then
    Q.remember(kind,now,found,job)
    -- Finished: the fights of the search are not needed any more.
    last.tries={}
   end
  end})
end
-- The answers for the sheet on screen, found from it or already on it. The second value is the one in place.
function Q.found(kind)
 local around,t,o=apart(B.conditions(S.sheet))
 for _,m in ipairs(memory) do
  if m.kind==kind and (kind~="talents" or S.same(m.keep,Q.keep)) and S.same(m.around,around) then
   if S.same(m.talents,t) and S.same(m.options,o) then return m end
   for j,a in ipairs(m.answers) do if S.same(a.talents,t) and S.same(a.options,o) then return m,j end end
  end
 end
end
