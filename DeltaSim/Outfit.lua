-- DeltaSim 0.16. Search physical copies, not bag links. No in-game equip calls.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local P,L,A=S.planner,S.loot,S.auto
local O={};S.outfit=O
local fmt,min,max=string.format,math.min,math.max
local function key(id,suf) return (id or 0).."/"..(suf or 0) end
local function better(a,b)
 if a.delta==b.delta then return a.key<b.key end
 return a.delta>b.delta
end
local function trial(a,b,n,fresh,kept)
 while A.focused() do P.yielded=true;coroutine.yield() end
 P.yielded=nil
 local nextFrame=S.makeSeries({a,b},n,nil,nil,nil,fresh,kept)
 repeat
  -- Tenue is a foreground request. Use the player's Combat setting like the sheet.
  local ok,res,progress=nextFrame(DeltaSimDB.budget or 5)
  O.fraction=progress
  if not ok then error(res) end
  if res then
   local delta,margin=S.pairedDiff(res[1].samples,res[2].samples)
   return delta,margin,res[1].dps,res[2].dps
  end
  coroutine.yield()
 until false
end
O.trial=trial
local function differs(base,b,s)
 return b.gear[s]~=base.gear[s] or b.suffix[s]~=base.suffix[s]
end
function O.search(work,pause)
 -- Beyond the bags, the search is another one (Ideal.lua).
 if O.scope then return S.ideal.search(work,pause) end
 local base,ref=work.base,work.ref
 local pool,qty,slots,sets={},{},{},{}
 O.best=nil;O.index=1;O.complete=false;O.page=1;O.results={};O.reason=nil
 O.finalCount=nil;O.fraction=0
 O.bank=L.bankOpen and #L.bank or 0
 local function add(id,suffix,where)
  local i=db.items[id]
  if not i or (i.suffix and not suffix) then P.skipped=P.skipped+1;return end
  local k=key(id,suffix);qty[k]=(qty[k] or 0)+1
  if pool[k] then return end
  pool[k]={id=id,suffix=suffix,info=i,origin=where,key=k}
  if i.set then sets[i.set]=(sets[i.set] or 0)+1 end
 end
 for _,s in ipairs(M.slots) do
  local id=base.gear[s];local i=db.items[id]
  if id and (not i or (i.suffix and not base.suffix[s]) or base.pendingLinks and base.pendingLinks[s] or base.ench[s] and not M.enchant(base,s)) then
   O.reason=S.text("best.incomplete",M.slotNames[s]);return
  end
  if id then add(id,base.suffix[s],S.text("biome.worn")) end
 end
 for _,v in ipairs(L.bags) do add(v.id,v.suffix,v.origin) end
 if L.bankOpen then for _,v in ipairs(L.bank) do add(v.id,v.suffix,v.origin) end end
 -- The followed pieces, as if the player already had them.
 if O.wishes then for id in pairs(S.state.wishes or {}) do if db.items[id] and not pool[key(id)] then add(id,nil,S.text("best.followed")) end end end
 -- Rings and trinkets with the same slot enchant are interchangeable: {A,B} and {B,A} are one outfit.
 local mirror={}
 for _,pair in ipairs({{11,12},{13,14}}) do
  if base.ench[pair[1]]==base.ench[pair[2]] then mirror[pair[1]]=pair[2] end
 end
 local combinations,sizes=1,{}
 for _,s in ipairs(M.slots) do
  local list={}
  local held=O.locked and O.locked[s]
  for k,o in pairs(pool) do if M.fits(o.info,s) and (not held or k==key(base.gear[s],base.suffix[s])) then list[#list+1]=o end end
  local start=key(base.gear[s],base.suffix[s])
  table.sort(list,function(a,b)
   if a.key==b.key then return false end
   if a.key==start or b.key==start then return a.key==start end
   return a.key<b.key
  end)
  if not base.gear[s] then if held then list={} end;table.insert(list,1,{key="0/0"}) end
  sizes[s]=#list
  if #list>1 then slots[#slots+1]={s=s,list=list} end
  pause()
 end
 for _,slot in ipairs(slots) do
  local s,n=slot.s,#slot.list
  local twin
  for a,b in pairs(mirror) do if b==s and sizes[a]>1 then twin=a end end
  if mirror[s] and sizes[mirror[s]]>1 then
   -- Unordered pairs, plus one per model owned twice.
   local doubles=0
   for _,o in ipairs(slot.list) do if o.id and qty[o.key]>1 and not o.info.unique and not o.info.limit then doubles=doubles+1 end end
   n=max(1,n*(max(n,sizes[mirror[s]])-1)/2+doubles)
  elseif twin then n=1 end
  combinations=min(10000000,combinations*n)
 end
 O.exact=combinations<=(O.deep and 800 or 160)
 O.pool=pool
 P.candidates=0
 local seen,leaders={},{}
 local baseline={key="",base=base,delta=0,margin=0}
 local function same(b,s,ref,t) return b.gear[s]==ref.gear[t] and b.suffix[s]==ref.suffix[t] end
 local function arrange(b)
  for s1,s2 in pairs(mirror) do
   local kept=(same(b,s1,base,s1) and 1 or 0)+(same(b,s2,base,s2) and 1 or 0)
   local turned=(same(b,s1,base,s2) and 1 or 0)+(same(b,s2,base,s1) and 1 or 0)
   if turned>kept or turned==kept and key(b.gear[s1],b.suffix[s1])>key(b.gear[s2],b.suffix[s2]) and base.gear[s1] and base.gear[s2] then
    b.gear[s1],b.gear[s2]=b.gear[s2],b.gear[s1]
    b.suffix[s1],b.suffix[s2]=b.suffix[s2],b.suffix[s1]
   end
  end
 end
 local function score(b,n)
  arrange(b)
  local ids,uses={},{}
  for _,s in ipairs(M.slots) do
   local id=b.gear[s]
   if id then
    local k=key(id,b.suffix[s]);uses[k]=(uses[k] or 0)+1
    if uses[k]>(qty[k] or 0) or not M.canEquip(b.gear,s,id) then return end
   end
   if differs(base,b,s) then ids[#ids+1]=s.."="..key(id,b.suffix[s]) end
  end
  if #ids==0 then return baseline end
  local k=table.concat(ids,";")
  if seen[k] then return seen[k] end
  local p=M.build(b,DeltaSimDB)
  if p.error then P.skipped=P.skipped+1;return end
  local delta,margin,a,d=trial(ref,p,n)
  local row={base=b,from=base,key=k,delta=delta,margin=margin,old=a,dps=d,n=n,note=p.warnings[1] or ref.warnings[1],changes={}}
  for _,s in ipairs(M.slots) do if differs(base,b,s) then row.changes[#row.changes+1]=s end end
  seen[k]=row;P.candidates=P.candidates+1;P.done=P.done+1
  leaders[#leaders+1]=row;table.sort(leaders,better)
  if #leaders>12 then leaders[13]=nil end
  O.best=leaders[1];P.total=max(P.total,P.done+1)
  pause()
  return row
 end
 local function put(b,s,o)
  if s==17 and (db.items[b.gear[16]] or {}).hand==4 then return not o.id end
  if not o.id then return M.equip(b,s,nil) end
  local issue=L.swap(b,o,s,(L.enchant(base,o,s)))
  if issue then P.skipped=P.skipped+1;return false end
  return true
 end
 local n=O.deep and 24 or 8
 if O.exact then
  P.total=combinations
  -- Clear future choices so unique rings, trinkets and weapons can trade places.
  local first=M.copy(base)
  for _,slot in ipairs(slots) do first.gear[slot.s]=nil end
  local function walk(b,j)
   pause()
   local slot=slots[j]
   if not slot then score(b,n);return end
   if slot.s==17 and (db.items[b.gear[16]] or {}).hand==4 then walk(b,j+1);return end
   for _,o in ipairs(slot.list) do
    local z=M.copy(b)
    if put(z,slot.s,o) then walk(z,j+1) end
   end
  end
  walk(first,1)
 else
  -- Seed full sets before pruning, even when each individual part loses DPS.
  local order={}
  for id,num in pairs(sets) do if num>=2 then order[#order+1]=id end end
  table.sort(order)
  for _,id in ipairs(order) do
   local b=M.copy(base)
   for _,slot in ipairs(slots) do
    for _,o in ipairs(slot.list) do
     if o.info and o.info.set==id then
      local z=M.copy(b);if put(z,slot.s,o) then b=z;break end
     end
    end
   end
   score(b,n);pause()
  end
  -- Hands are judged together: a lone one-hander never beats a two-hander, the pair might.
  local main,other
  for _,slot in ipairs(slots) do
   if slot.s==16 then main=slot elseif slot.s==17 then other=slot end
  end
  local tried=0
  if main and other then
   for _,a in ipairs(main.list) do
    for _,o in ipairs(other.list) do
     if tried<24 and a.id and o.id and a.key~=key(base.gear[16],base.suffix[16]) and o.key~=key(base.gear[17],base.suffix[17]) then
      local b=M.copy(base)
      -- Free the off hand first so the two worn weapons can trade places.
      b.gear[17]=nil;b.suffix[17]=nil
      if put(b,16,a) and put(b,17,o) then tried=tried+1;score(b,n) end
      pause()
     end
    end
   end
  end
  -- Keep the equipped state as a control even if the beam is all partial sets.
  local width=O.deep and 5 or 2
  for pass=1,(O.deep and 2 or 1) do
   for j=1,#slots do
    local slot=slots[pass==1 and j or #slots+1-j]
    local parents={baseline}
    for l=1,min(#leaders,width) do parents[#parents+1]=leaders[l] end
    for _,par in ipairs(parents) do
     for _,o in ipairs(slot.list) do
      local b=M.copy(par.base)
      if put(b,slot.s,o) then score(b,n) end
      pause()
     end
    end
   end
  end
 end
 local final=min(#leaders,O.deep and 10 or 5)
 -- Two looks at each.
 O.finalCount=2*final
 P.total=P.done+2*final
 -- The outfits kept are measured again on fights that did not serve to choose them. The ones that the best clearly beats stop at sixty.
 local own,rivals,left={},{},{}
 for j=1,final do rivals[j]={row=M.copy(leaders[j]),profile=M.build(leaders[j].base,DeltaSimDB),acc={}} end
 local function play(list,n)
  for _,q in ipairs(list) do
   O.fraction=0
   local r=q.row
   r.delta,r.margin,r.old,r.dps=trial(ref,q.profile,n,true,{own,q.acc})
   r.n=n;P.done=P.done+1
   pause()
  end
 end
 play(rivals,60)
 local top=rivals[1]
 for _,q in ipairs(rivals) do if q.row.delta>top.row.delta then top=q end end
 for _,q in ipairs(rivals) do
  local gap,around=0,0
  if q~=top then gap,around=S.pairedDiff(q.acc.samples,top.acc.samples,60) end
  if gap<=around then left[#left+1]=q end
 end
 P.done=P.done+final-#left
 play(left,O.deep and 1000 or 200)
 for j,q in ipairs(rivals) do O.results[j]=q.row end
 table.sort(O.results,function(a,b) if a.n~=b.n then return a.n>b.n end return better(a,b) end)
 O.best=O.results[1];O.complete=true
 O.original=base
end
