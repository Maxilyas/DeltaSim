-- One worn reference and the current sheet's rotation. Comparisons are independent
-- substitutions and never write inventory slots or invoke an equipment manager.
local S,M,D,db=DeltaSim,DeltaSimProfiles,DeltaSimSources,DeltaSimCatalog
local L,A,I=S.loot,S.auto,S.insights
local release=D.release
local P={mode=1,slot=0,source=0,phase=release.current,availability=0,zone=0,query="",rows={},zones={},duos={},cache={},known={},entries=0}
S.planner=P
local worker=CreateFrame("Frame")
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function clock() return debugprofilestop and debugprofilestop() or GetTime()*1000 end
local function refresh() if S.tab==8 then S.Draw() end end
local function possible(v) return v and (not v.info.suffix or v.suffix) end
local function key(id,suffix) return id.."/"..(suffix or 0) end
local function bagPool()
 local list={}
 for _,group in ipairs({L.bags,L.bank}) do
  for _,v in ipairs(group) do if possible(v) then list[#list+1]=v end end
 end
 return list
end
-- Phase 0 is an explicit opt-in to the whole catalogue. The unknown enum
-- in WoWSims is a marker, not a phase that a numeric cap can unlock.
function P.defaultPhase()
 return S.state and S.state.showUnreleased and 0 or release.current
end
function P.fitsPhase(item,cap)
 cap=cap or P.phase
 return item and (cap==0 or release.phases[item.phase] and item.phase<=cap)
end
local earliest={}
local function zoneList()
 local zones,seen={},{}
 for id,sources in pairs(D.items) do
  local item=db.items[id]
  for _,s in ipairs(sources) do
   local z=s[2]
   if z~=0 and s[1]<=2 then
    if not seen[z] then zones[#zones+1]=z;seen[z]=true end
    if item and release.phases[item.phase] and (not earliest[z] or earliest[z]>item.phase) then
     earliest[z]=item.phase
    end
   end
  end
 end
 table.sort(zones,function(a,b)return (D.zones[a] or "")<(D.zones[b] or "") end)
 table.insert(zones,1,0)
 return zones
end
P.zoneList=zoneList()
function P.zoneAllowed(z)
 return z==0 or P.phase==0 or earliest[z] and earliest[z]<=P.phase
end
function P.stop(reason)
 if not P.running then return end
 P.preparing=nil;P.yielded=nil
 P.running=nil;worker:SetScript("OnUpdate",nil)
 P.message=reason or "Analyse arrêtée. Les résultats terminés restent visibles."
 A.collect()
end
local function clear()
 if S.outfit then S.outfit.best=nil;S.outfit.complete=nil;S.outfit.reason=nil end
 P.stop();P.rows={};P.zones={};P.all={};P.message=nil;P.done=0;P.total=0;S.planPage=1
end
local function rerun()
 if S.tab~=8 or not S.frame or not S.frame:IsShown() then return end
 local wait=.35
 worker:SetScript("OnUpdate",function(self,dt)
  if S.tab~=8 or combat() or not S.frame:IsShown() then self:SetScript("OnUpdate",nil);return end
  wait=wait-dt
  if wait<=0 and not S.busy then self:SetScript("OnUpdate",nil);P.run();refresh() end
 end)
end
function P.invalidate()
 if not P.context then return end
 if S.live and S.sheet and not S.stale and S.same(P.context,A.inputs()) then return end
 clear();P.context=nil;P.cache={};P.duos={};P.known={};P.entries=0;rerun()
 P.message="Conditions modifiées. Relance l’analyse."
end
local snapshots={}
function P.inventory(list,bank)
 local ids={}
 for j,v in ipairs(list) do ids[j]=v.key.."@"..v.where end
 local signature=table.concat(ids,":")
 local name=bank and "bank" or "bag"
 if snapshots[name]~=signature then
  snapshots[name]=signature
  P.duos={}
  if P.context and not P.preparing and P.mode~=3 and (P.mode==2 or P.availability==1 or P.availability==2 or S.tab==8) then
   clear();P.message="Inventaire modifié.";rerun()
  end
 end
end
function P.favoritesChanged()
 if P.mode==4 and S.tab==8 then P.run() end
end
-- Summary only for combinations already evaluated. A matching set pair is a
-- suggestion until its own fight series completes.
function P.hint(v,expand)
 local best=P.duos[v.key]
 if best and best.delta>0 then
  return string.format("Duo avec %s   ·   %+.1f %s%s",best.name,best.delta,S.unit,best.delta<=best.margin and " ?" or "")
 end
 if not expand or not v.info.set then return end
 for _,group in ipairs({L.bags,L.bank}) do
  for _,other in ipairs(group) do
   if other.id~=v.id and other.info.set==v.info.set and other.info.kind~=v.info.kind then
    return "Duo à tester   ·   "..other.name
   end
  end
 end
end
local function accountFaction()
 local f=UnitFactionGroup and UnitFactionGroup("player")
 return f=="Alliance" and 1 or f=="Horde" and 2 or nil
end
local function match(s)
 return P.query=="" or tostring(s):lower():find(P.query:lower(),1,true)
end
local function displayName(id,i)
 if C_Item and C_Item.GetItemNameByID and (not C_Item.IsItemDataCachedByID or C_Item.IsItemDataCachedByID(id)) then
  local ok,name=pcall(C_Item.GetItemNameByID,id)
  if ok and name and not (issecretvalue and issecretvalue(name)) then return name end
 end
 return i.name
end
local function sourceFilter(i,id,faction,instance)
 local out={}
 local number=tonumber(P.query)
 if number and number~=id then return out end
 local byName=number or match(i.name) or match(displayName(id,i))
 for _,src in ipairs(I.where(id)) do
  local kind,z,label,side=unpack(src)
  if (not instance or kind<=2) and (P.source==0 or kind==P.source)
     and (P.zone==0 or z==P.zone) and (not faction or side==0 or side==faction)
     and (byName or match(label) or match(D.zones[z] or "") or match(I.zone(z) or "")) then
   out[#out+1]=src
  end
 end
 return out
end
local function catalogItem(id,i,sid)
 local suffix=sid and db.suffixes[sid]
 return {id=id,info=i,icon=i.icon,name=displayName(id,i)..(suffix and " "..suffix.name or ""),key=key(id,sid),suffix=sid,
   link=sid and ("item:"..id..string.rep(":",12).."1:"..sid) or nil}
end
-- A cheap ordering for the shortlist only. Scores never become displayed DPS.
local function priority(v,sets,slot)
 if S.ep then return S.ep.priority(v,slot) end
 if S.mana then return S.class.ep.priority(v,slot)+(v.info.effects and 35 or 0)+(v.info.set and sets[v.info.set] and 40 or 0) end
 local i=v.info
 local function score(t,scale)
  local q=t or {}
  return ((q.agi or 0)*1.8+(q.str or 0)+(q.ap or 0)+(q.hr or 0)*1.6+(q.cr or 0)*1.35+(q.er or 0)*1.4+(q.haste or 0)*1.5+(q.arp or 0)*.3+(q.phys or 0)*6)*(scale or 1)
 end
 local value=score(i.stats)+score(i.mobs and i.mobs[DeltaSimDB.target.mob])
 local suffix=db.suffixes[v.suffix]
 if suffix then value=value+score(suffix.stats,(i.points or 0)/10000)+score(suffix.extra) end
 if i.speed and i.speed>0 and i.low then value=value+6*(i.low+i.high)/i.speed end
 return value+(i.ilvl or 0)*.1+(i.skills and 25 or 0)+(i.effects and 28 or 0)+(i.set and sets[i.set] and 24 or 0)+(I.has(v.id) and 5000 or 0)
end
P.priority=priority
local function keyFor(v,slot) return slot.."="..v.key end
local function offer(work,v,slot,other,second,tag)
 if P.slot~=0 and P.slot~=slot and P.slot~=second then return end
 if other and ((v.info.hand==4 and second==17) or (other.info.hand==4 and slot==17)) then return end
 local base=work.base
 if v.id==base.gear[slot] and v.suffix==base.suffix[slot] then return end
 if other and other.id==base.gear[second] and other.suffix==base.suffix[second] then return end
 local id=keyFor(v,slot)
 if other then
  local secondKey=keyFor(other,second)
  id=slot<second and id.."+"..secondKey or secondKey.."+"..id
 end
 if work.seen[id] then return end
 work.seen[id]=true
 local q={v=v,slot=slot,other=other,second=second,tag=tag,key=id,order=priority(v,work.ref.sets,slot)}
 if other then q.order=q.order+priority(other,work.ref.sets,second)+(tag=="Ensemble" and 2500 or 0) end
 local limit=other and 12 or P.mode==5 and 3 or P.slot~=0 and 24 or 4
 if P.deep or P.mode==4 or P.availability==2 or (P.query~="" and not other and P.mode~=5) then limit=math.huge end
 work.found=work.found+1
 local function put(family)
  local bucket=work.buckets[family] or {}
  work.buckets[family]=bucket
  if limit==math.huge then bucket[#bucket+1]=q;return end
  local n=#bucket+1
  if n>limit and bucket[limit].order>=q.order then return end
  while n>1 and bucket[n-1].order<q.order do bucket[n]=bucket[n-1];n=n-1 end
  bucket[n]=q
  if #bucket>limit then bucket[limit+1]=nil end
 end
 if P.mode==5 and limit<math.huge then
  local seen={}
  for _,where in ipairs(v.sources) do
   local zone=where[2]
   if zone~=0 and not seen[zone] then seen[zone]=true;put("z"..zone) end
  end
 else put(other and tag or slot) end
end
local function catalog(work,pause)
 local owned,variants={},{}
 for _,v in ipairs(bagPool()) do
  owned[v.key]=true
  if v.suffix then variants[v.id]=variants[v.id] or {};variants[v.id][v.suffix]=true end
 end
 for slot,id in pairs(work.base.gear) do owned[key(id,work.base.suffix[slot])]=true end
 local faction=accountFaction()
 for id,i in pairs(db.items) do
  if (P.mode~=4 or I.has(id)) and P.fitsPhase(i) and (not faction or not i.faction or i.faction==faction) and (P.slot==0 or M.fits(i,P.slot)) then
   local src=sourceFilter(i,id,faction,P.mode==5)
   if #src>0 then
    local function add(sid)
     local v=catalogItem(id,i,sid)
     if P.availability==1 and owned[v.key] or P.availability==2 and not owned[v.key] or P.availability==3 and not D.items[id] then return end
     v.sources=src;v.owned=owned[v.key]
     for _,slot in ipairs(M.slots) do
      if M.fits(i,slot) and M.canEquip(work.base.gear,slot,id) then
       local old=work.base.gear[slot]
       if old==id and work.base.suffix[slot]==sid and P.mode==4 then
        local k="worn"..slot
        work.buckets[k]={{v=v,slot=slot,key=k,order=1e5,worn=true}};work.found=work.found+1
       else offer(work,v,slot) end
      end
     end
    end
    if i.suffix then
     for _,sid in ipairs(i.suffix) do
      local suf=db.suffixes[sid]
      if suf and (P.deep or P.mode==4 or variants[id] and variants[id][sid] or S.ep and (suf.stats.rap or suf.stats.int or suf.stats.holy or suf.stats.sp) or suf.stats.agi or suf.stats.str or suf.stats.ap) then add(sid) end
     end
    else add() end
   end
  end
  pause()
 end
end
local function pairType(a,b)
 local x,y=a.info,b.info
 if x.set and x.set==y.set then return "Ensemble" end
 if x.kind==y.kind then
  if x.kind==11 then return "Anneaux" end
  if x.kind==12 then return "Bijoux" end
  if x.kind==13 then return "Armes" end
 end
 if x.skills and y.kind==13 or y.skills and x.kind==13 then return "Compétence" end
 if x.stats.hr or y.stats.hr then return "Toucher" end
 if P.deep then return "Autre duo" end
end
local function pairsScan(work,pause)
 local pool=bagPool()
 if P.focus and possible(P.focus) then
  local found=false
  for _,v in ipairs(pool) do if v==P.focus or v.where and v.where==P.focus.where and v.key==P.focus.key then found=true end end
  if not found and not P.focus.where then pool[#pool+1]=P.focus end
 end
 for j,a in ipairs(pool) do
  for k=j+1,#pool do
   local b=pool[k]
   local tag=pairType(a,b)
   if tag and (not P.focus or a.key==P.focus.key or b.key==P.focus.key)
      and (match(a.name) or match(b.name) or match(a.id) or match(b.id) or match(tag)) then
    for _,s in ipairs(a.slots) do for _,t in ipairs(b.slots) do
     if s~=t then offer(work,a,s,b,t,tag) end
    end end
   end
   pause()
  end
 end
end
local function enchants(work,pause)
 for _,slot in ipairs(M.slots) do
  local id=work.base.gear[slot]
  local i=db.items[id]
  if i and (P.slot==0 or P.slot==slot) then
   local seen={}
   for _,e in ipairs(db.enchants) do
    local s=e.stats
    local useful=e.proc or e.flat or s.ap or s.agi or s.str or s.hr or s.cr or s.er or s.haste or s.phys or s.crit or s.hit or s.sp or DeltaSimItems.enchants[e.id]
    if S.ep then useful=e.flat or next(e.stats) elseif S.mana then useful=e.flat or next(e.stats) or DeltaSimItems.enchants[e.id] end
    if useful and not seen[e.id] and M.enchantFits(e,i) and e.id~=work.base.ench[slot] and
        P.fitsPhase(e) and (match(e.name) or match(e.id) or match(i.name)) then
     seen[e.id]=true
     local cost,mats=I.cost(e)
     local k="e"..slot.."/"..e.apply
     work.buckets[k]={{v=catalogItem(id,i,work.base.suffix[slot]),slot=slot,ench=e,prior=M.enchant(work.base,slot),cost=cost,mats=mats,key=k,order=work.base.ench[slot] and 1 or 2}}
     work.found=work.found+1
    end
    pause()
   end
  end
 end
end
local function apply(base,q)
 local b=M.copy(base)
 if q.ench then
  b.ench[q.slot]=q.ench.id
  if not M.enchant(b,q.slot) then return nil,"Enchantement incompatible" end
 else
  if q.other then b.gear[q.slot]=nil;b.gear[q.second]=nil end
  local auto=b.autoRaid
  if q.other then b.autoRaid=nil end
  local issue=L.swap(b,q.v,q.slot,q.applied)
  if not issue and q.other then issue=L.swap(b,q.other,q.second,q.applied2) end
  if issue then return nil,issue end
  b.autoRaid=auto
 end
 return b
end
local function variant(work,q)
 if not q.ench and not q.other and not S.ep then
  return L.replacement(work.base,q.v,q.slot)
 end
 for _,slot in ipairs({q.slot,q.second}) do
  local old=work.base.gear[slot]
  if work.base.pendingLinks and work.base.pendingLinks[slot] or old and not db.items[old] or work.base.ench[slot] and not M.enchant(work.base,slot) then
   return nil,"Pièce portée incomplète"
  end
 end
 local b,why=apply(work.base,q)
 if not b then return nil,why end
 local p=M.build(b,DeltaSimDB)
 if p.error then return nil,p.error end
 return p
end
local function changes(old,new)
 local out,seen={},{}
 for _,p in ipairs({old,new}) do
  for _,id in pairs(p.equipment) do
   local i=db.items[id]
   if i and i.set and not seen[i.set] then
    seen[i.set]=true
    local a,b=old.sets[i.set] or 0,new.sets[i.set] or 0
    if a~=b then out[#out+1]=db.setNames[i.set].."   "..a.." → "..b end
   end
  end
 end
 return out
end
local function evaluate(work,q,n)
 -- Both paths use the same random stream. Yield to an external hover only
 -- between two complete series, when no fight could be interrupted.
 while A.focused() do P.yielded=true;coroutine.yield() end
 P.yielded=nil
 if q.worn then q.value={delta=0,margin=0,n=0,details={},sets={}};return end
 q.applied=work.base.gear[q.slot] and work.base.ench[q.slot]
 if q.second then q.applied2=work.base.ench[q.second] end
 local cached=P.cache[q.key]
 if cached and (S.ep or cached.n>=n) then
  q.value=cached
  if q.other and cached.firstSlot~=q.slot then
   -- The same two items can be encountered in reverse order after bag sorting.
   q.value=M.copy(cached)
   q.value.firstSlot=q.slot
   q.value.solo1,q.value.solo2=cached.solo2,cached.solo1
  end
  return
 end
 local p,reason=variant(work,q)
 if not p then q.error=reason;return end
 local profiles={work.ref,p}
 local single={}
 if q.other then
  for j,one in ipairs({{v=q.v,slot=q.slot,applied=q.applied},{v=q.other,slot=q.second,applied=q.applied2}}) do
   local solo=variant(work,one)
   if solo then profiles[#profiles+1]=solo;single[j]=#profiles end
  end
 end
 if S.ep then
  local val={n=0,base=work.ref.score,score=p.score,delta=p.score-work.ref.score,margin=0,firstSlot=q.slot,
   note=S.ep.note(work.ref,p),details=S.ep.explain(work.ref,p),sets={}}
  for j,index in pairs(single) do val["solo"..j]=profiles[index].score-work.ref.score end
  q.value=val
  if not q.other and not q.ench and not val.note then P.known[q.key]={id=q.v.id,n=0,delta=val.delta,margin=0} end
  if P.entries<600 then P.cache[q.key]=val;P.entries=P.entries+1 end
  return
 end
 -- 24 fights choose the pieces worth more, others give their number.
 local fresh=n>24
 local early=fresh and cached and cached.n>24 and cached.n or nil
 local advance=S.makeSeries(profiles,n,early,nil,early~=nil,fresh)
 local res
 repeat
  local ok,values=advance(3)
  if not ok then error(values) end
  res=values
  if not res then coroutine.yield() end
 until res
 -- Match loot even when the other hand is outside the visible filter.
 -- Validate the alternate loadout without simulating any extra fights.
 local dual=false
 if not q.other and not q.ench then
  work.dual=work.dual or {}
  dual=work.dual[q.v.key]
  if dual==nil then
   dual=false
   for _,slot in ipairs(M.slots) do
    if slot~=q.slot and M.fits(q.v.info,slot) and L.replacement(work.base,q.v,slot) then
     dual=true;break
    end
   end
   work.dual[q.v.key]=dual
  end
 end
 local delta,margin=L.itemDiff(res[1].samples,res[2].samples,n,dual)
 local val={n=n,delta=delta,margin=margin,base=res[1].dps,dps=res[2].dps,
  details=I.explain(work.ref,p,work.base.gear[q.slot],q.v.id),sets=changes(work.ref,p),
  note=work.ref.warnings[1] or p.warnings[1]}
 if not q.ench then
  for _,slot in ipairs({q.slot,q.second}) do
   local prior=db.items[work.base.gear[slot]]
   local now=db.items[p.equipment[slot]]
   for _,line in ipairs(L.mobNotes(prior,now,p.target) or {}) do val.details[#val.details+1]=line end
  end
 end
 if q.other then
  val.firstSlot=q.slot
  for j,index in pairs(single) do val["solo"..j]=S.pairedDiff(res[1].samples,res[index].samples) end
 end
 q.value=val
 if not q.other and not q.ench and not val.note then
  P.known[q.key]={id=q.v.id,n=n,delta=delta,margin=margin}
 end
 if P.entries<600 or cached then
  if not cached then P.entries=P.entries+1 end
  P.cache[q.key]=val
 end
end
local function better(a,b)
 if a.worn~=b.worn then return not a.worn end
 local x,y=a.value,b.value
 if x and y and (not not x.note)~=(not not y.note) then return not x.note end
 local u,v=x and x.delta or -math.huge,y and y.delta or -math.huge
 if P.mode==3 and P.efficiency then
  u=a.cost and a.cost>0 and u>0 and u/a.cost or -math.huge
  v=b.cost and b.cost>0 and v>0 and v/b.cost or -math.huge
 end
 if u~=v then return u>v end
 if x and y and x.delta~=y.delta then return x.delta>y.delta end
 return a.key<b.key
end
function P.sort()
 local rows,unique,areas,duos={},{},{},{}
 for _,q in ipairs(P.all or {}) do
  local v=q.value
  if v and (not P.positive or v.delta>0 or P.mode==4) then
   if q.other and not v.note then
    for _,pair in ipairs({{q.v,q.other},{q.other,q.v}}) do
     local k=pair[1].key
     if not duos[k] or duos[k].delta<v.delta then duos[k]={name=pair[2].name,delta=v.delta,margin=v.margin} end
    end
   end
   if P.mode==5 then
    for _,src in ipairs(q.v.sources) do
     local z=src[2]
     if z~=0 then
      local a=areas[z] or {ids={},count=0}
      areas[z]=a
      if not a.ids[q.v.id] and v.delta>0 and not v.note then a.count=a.count+1;a.ids[q.v.id]=true end
      if not a.best or better(q,a.best) then a.best=q end
     end
    end
   elseif P.mode==4 and not P.variants then
    if not unique[q.v.id] or better(q,unique[q.v.id]) then unique[q.v.id]=q end
   elseif P.mode==3 and not P.variants then
    if not unique[q.slot] or better(q,unique[q.slot]) then unique[q.slot]=q end
   else rows[#rows+1]=q end
  elseif q.error and P.mode==4 then rows[#rows+1]=q end
 end
 for _,q in pairs(unique) do rows[#rows+1]=q end
 for zone,a in pairs(areas) do
  local best=a.best
  rows[#rows+1]={area=zone,count=a.count,best=best,value=best.value,key=zone,slot=best.slot,v=best.v}
 end
 table.sort(rows,better)
 P.rows=rows
 if P.mode==2 then P.duos=duos end
end
local function process(work,precise)
 if precise then
  evaluate(work,precise,1000);P.done=1
  return
 end
 local cycles,began=0,clock()
 local function pause()
  cycles=cycles+1
  if (cycles%20==0 or P.total>0) and (not debugprofilestop or clock()-began>=2) then coroutine.yield();began=clock() end
 end
 P.preparing=true
 L.scanBags(false,false,pause)
 if L.bankOpen then L.scanBags(false,true,pause) end
 P.preparing=nil
 if P.mode==6 then S.outfit.search(work,pause);return end
 if P.mode==2 then pairsScan(work,pause)
 elseif P.mode==3 then enchants(work,pause)
 else catalog(work,pause) end
 P.candidates=work.found
 local jobs,added={},{}
 for _,bucket in pairs(work.buckets) do
  for _,q in ipairs(bucket) do
   if not added[q.key] then jobs[#jobs+1]=q;added[q.key]=true end
  end
 end
 work.buckets=nil;work.seen=nil
 table.sort(jobs,function(a,b) if a.order==b.order then return a.key<b.key end;return a.order>b.order end)
 P.total=#jobs
 P.message="Comparaisons à équipement porté identique"
 for j,q in ipairs(jobs) do
  evaluate(work,q,24)
  P.done=j
  if q.error then P.skipped=P.skipped+1 end
  P.all[#P.all+1]=q
  pause()
 end
 if S.ep then P.sort();return end
 -- A noisy candidate can move onto the first page after an earlier leader
 -- is checked. Re-rank twice more, with a bound on the extra work.
 P.message="Vérification des premiers résultats"
 for round=1,3 do
  P.sort()
  local finalists,seen={},{}
  local cap=(round==1 and P.mode==3) and 17 or 6
  for j=1,math.min(cap,#P.rows) do
   local row=P.rows[j].best or P.rows[j]
   if row.value and not row.worn and row.value.n<200 and not seen[row.key] then
    finalists[#finalists+1]=row;seen[row.key]=true
   end
  end
  if #finalists==0 then break end
  P.total=P.total+#finalists
  for _,q in ipairs(finalists) do
   evaluate(work,q,200)
   P.done=P.done+1
   pause()
  end
 end
end
-- A change of display alone does not stop an analysis: the tab left behind comes back with it.
local function left() return S.tab~=8 and S.display.expertTab~=8 end
local function tick(self,dt)
 if combat() or left() or not S.frame or not S.frame:IsShown() then P.stop();return end
 local ok,why=coroutine.resume(P.running)
 P.elapsed=P.elapsed+dt
 if not ok then
  P.lastError=tostring(why);P.stop("Analyse interrompue. Vérifie les pièces sélectionnées.");refresh();return
 end
 local done=coroutine.status(P.running)=="dead"
 if done or P.elapsed>=.35 then
  P.elapsed=0;P.sort()
  if done then
   P.stop()
   P.message=P.mode==6 and (S.outfit.reason or "Recherche terminée") or #P.rows==0 and "Aucun résultat avec ces filtres." or "Analyse terminée"
   A.refresh()
  end
  refresh()
 end
end
function P.run(precise)
 if combat() then return end
 if (not S.live or S.stale) and not S.read() then return end
 if S.busy then S.message="Termine le calcul en cours avant de lancer l’analyse.";return end
 P.stop()
 S.message=nil
 if not precise then
  clear()
 end
 local base=L.baseline()
 local ref=M.build(base,DeltaSimDB)
 if S.live.level~=60 or base.needsTalents and not next(base.talents) or ref.error then
  P.message=ref.error or "Vérifie ton niveau et tes talents.";return
 end
 P.restore()
 if not S.ep then S.seed=S.seed or math.floor(time()%100000)+1 end
 local context=A.inputs()
 if not S.same(P.context,context) then
  P.cache={};P.entries=0;P.duos={};P.known={};P.context=context
 end
 P.lastError=nil;P.elapsed=0;P.done=0;P.total=precise and 1 or 0;P.skipped=0
 if not precise then P.candidates=0 end
 P.message=precise and "Calcul sur 1 000 combats" or "Sélection des pièces"
 local work={base=base,ref=ref,buckets={},seen={},found=0}
 A.preempt()
 if S.goals then S.goals.preempt() end
 P.running=coroutine.create(function() process(work,precise) end)
 worker:SetScript("OnUpdate",tick)
end
function P.select(mode,focus)
 if mode==6 and S.ep then return end
 P.mode=mode;P.focus=focus;P.picker=nil;P.previousZone=nil;P.zoneType=nil
 P.query="";P.zone=0;P.slot=0;P.source=0;P.phase=P.defaultPhase();P.availability=mode==1 and 3 or 0;P.deep=false;P.positive=false;P.variants=false;P.efficiency=false
 S.tab=8;S.editSlot=nil;S.message=nil
 if S.busy and not S.comparing then S.stop() end
 if S.busy then clear() end
 P.run()
end
function P.open(mode,focus)
 P.select(mode or 1,focus)
 S.open()
end
-- Only plain numeric/string values are saved. A name, target, seed, talent,
-- rate, item, suffix, enchant or preparation change invalidates this snapshot.
function P.restore()
 if not S.state or not S.state.plannerMemo or not S.live or not S.sheet then return end
 local m=S.state.plannerMemo
 S.state.plannerMemo=nil
 if not m.context or not m.context.seed or type(m.results)~="table" then return end
 local context=A.inputs();context.seed=context.seed or m.context.seed
 if not S.same(m.context,context) then return end
 S.seed=context.seed;P.context=context
 P.cache=m.results;P.known=m.known or {};P.entries=0
 for _ in pairs(P.cache) do P.entries=P.entries+1 end
end
worker:RegisterEvent("PLAYER_LOGOUT")
worker:SetScript("OnEvent",function()
 if S.ep or not S.state or not P.context or S.stale or not S.same(P.context,A.inputs()) then return end
 local results,known={},{}
 local count=0
 for _,threshold in ipairs({200,24}) do
  for k,v in pairs(P.cache) do
   if not v.note and not results[k] and v.n>=threshold and count<180 then
    results[k]=v;known[k]=P.known[k];count=count+1
   end
  end
 end
 S.state.plannerMemo={results=results,known=known,context=P.context}
end)
function P.try(q)
 if not q or q.worn or q.error then return end
 P.stop()
 local b,err=apply(S.sheet,q)
 if not b then S.message=err;return end
 local p=M.build(b,DeltaSimDB)
 if p.error then S.message=p.error;return end
 S.replace(b);S.tab=1;S.editSlot=nil;S.simulate(false,true,true)
end
