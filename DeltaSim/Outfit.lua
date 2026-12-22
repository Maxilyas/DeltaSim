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
local function trial(a,b,n)
 while A.focused() do P.yielded=true;coroutine.yield() end
 P.yielded=nil
 local nextFrame=S.makeSeries({a,b},n)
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
local function differs(base,b,s)
 return b.gear[s]~=base.gear[s] or b.suffix[s]~=base.suffix[s]
end
function O.search(work,pause)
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
   O.reason="Données incomplètes · "..M.slotNames[s];return
  end
  if id then add(id,base.suffix[s],"Équipé") end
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
 P.candidates=0;P.message=O.exact and "Toutes les combinaisons" or "Recherche progressive par emplacement"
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
 local function score(b,n,keep)
  if keep then arrange(b) end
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
  if keep and seen[k] then return seen[k] end
  local p=M.build(b,DeltaSimDB)
  if p.error then P.skipped=P.skipped+1;return end
  local delta,margin,a,d=trial(ref,p,n)
  local row={base=b,key=k,delta=delta,margin=margin,old=a,dps=d,n=n,note=p.warnings[1] or ref.warnings[1],changes={}}
  for _,s in ipairs(M.slots) do if differs(base,b,s) then row.changes[#row.changes+1]=s end end
  if keep then
   seen[k]=row;P.candidates=P.candidates+1;P.done=P.done+1
   leaders[#leaders+1]=row;table.sort(leaders,better)
   if #leaders>12 then leaders[13]=nil end
   O.best=leaders[1];P.total=max(P.total,P.done+1)
  end
  pause()
  return row
 end
 local function put(b,s,o)
  if s==17 and (db.items[b.gear[16]] or {}).hand==4 then return not o.id end
  if not o.id then return M.equip(b,s,nil) end
  local issue=L.swap(b,o,s,base.ench[s])
  if issue then P.skipped=P.skipped+1;return false end
  return true
 end
 local n=O.deep and 36 or 12
 if O.exact then
  P.total=combinations
  -- Clear future choices so unique rings, trinkets and weapons can trade places.
  local first=M.copy(base)
  for _,slot in ipairs(slots) do first.gear[slot.s]=nil end
  local function walk(b,j)
   pause()
   local slot=slots[j]
   if not slot then score(b,n,true);return end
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
   score(b,n,true);pause()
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
      if put(b,16,a) and put(b,17,o) then tried=tried+1;score(b,n,true) end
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
      if put(b,slot.s,o) then score(b,n,true) end
      pause()
     end
    end
   end
  end
 end
 local final=min(#leaders,O.deep and 10 or 5)
 O.finalCount=final
 P.total=P.done+final;P.message="Vérification des meilleures tenues"
 for j=1,final do
  O.fraction=0
  local r=score(leaders[j].base,O.deep and 1000 or 200,false)
  if r then O.results[#O.results+1]=r end
  P.done=P.done+1
 end
 table.sort(O.results,better);O.best=O.results[1];O.complete=true
 O.original=base
end
function O.apply()
 local r=O.complete and O.results[O.index]
 if not r or P.running or not S.same(P.context,A.inputs()) then S.message="Relance la recherche.";return end
 S.replace(M.copy(r.base));S.tab=1;S.editSlot=nil;S.simulate(false,true,true)
end
function O.view(u)
 local box,txt,btn=u.box,u.txt,u.btn
 local teal,ink,muted,gold="54F2DC","F0F7FF","9CB2CA","B3A3FF"
 local row=O.complete and O.results[O.index] or O.best
 box(22,157,273,465,"0F1B2D");u.art("school2",22,157,273,50)
 u.title(38,171,230,"TENUE COMPLÈTE")
 txt(38,220,239,24,"Porté  +  "..#L.bags.." pièces en sacs",ink,15)
 txt(38,246,236,23,L.bankOpen and #L.bank.." pièces en banque" or "Banque fermée · exclue",muted,13)
 u.check(37,284,241,"Recherche approfondie",O.deep,function() O.deep=not O.deep;P.run() end,"Augmente le nombre de variantes, puis vérifie jusqu’à dix tenues sur 1 000 combats.")
 txt(38,331,236,23,"Enchantement de la pièce portée",teal,13)
 txt(38,356,236,23,"Talents et buffs de la fiche",muted,13)
 txt(38,385,242,22,O.exact and "Parcours exhaustif" or "Sélection progressive",gold,14)
 txt(38,409,245,21,"Classement estimé par simulation",muted,12)
 txt(38,441,241,24,(P.candidates or 0).." tenues comparées",ink,14)
 if P.running then
  if O.finalCount and O.finalCount>0 then
   local done=P.done-P.candidates
   local fraction=(done+(O.fraction or 0))/O.finalCount
   txt(38,479,238,24,fmt("Vérification   %d / %d    ·    %d %%",done+1,O.finalCount,math.floor(100*fraction)),teal,14)
   box(38,509,238,4,"273F54")
   box(38,509,max(1,math.floor(238*fraction)),4,teal)
  else
   txt(38,479,238,24,"Première sélection en cours…",teal,14)
  end
  txt(38,530,238,24,fmt("Calcul   ·   %d ms par image",DeltaSimDB.budget or 5),muted,13)
  u.hit(38,530,238,24,nil,"Règle le temps de calcul par image dans Combat. Une valeur basse privilégie la fluidité.")
 end
 if O.complete and #O.results>1 then
  btn(38,481,40,30,"<",function() O.index=max(1,O.index-1);O.page=1 end)
  txt(80,481,155,30,O.index.." / "..#O.results,ink,14,"CENTER")
  btn(236,481,40,30,">",function() O.index=min(#O.results,O.index+1);O.page=1 end)
 end
 if O.complete and row then btn(38,558,238,41,"Essayer sur la fiche",O.apply,"main","Remplace la tenue simulée. Annuler rétablit la fiche précédente. Aucun objet ne sera équipé en jeu.") end
 box(305,157,705,465,"0F1B2D");u.art("meter",305,157,705,82)
 if not row then
  txt(324,180,655,34,O.reason or (P.running and "Simulation en cours…" or "Aucune autre tenue compatible"),ink,18)
  txt(324,271,652,24,"Ouvre ta banque pour inclure son contenu dans la recherche.",muted,14);return
 end
 local result=row.note and "Calcul partiel" or math.abs(row.delta)<=row.margin and "Incertain" or row.delta>0 and "Gain estimé" or "Perte estimée"
 txt(324,163,400,40,fmt("%.1f   →   %.1f DPS",row.old,row.dps),ink,22)
 txt(681,163,306,40,fmt("%+.1f ± %.1f DPS",row.delta,row.margin),row.delta>0 and "88E2A6" or "FF948B",19,"RIGHT")
 txt(324,201,660,28,(O.complete and result or P.running and "Provisoire" or "Interrompu").."   ·   "..row.n.." combats   ·   "..#row.changes.." changements",gold,13)
 if row.note then u.hit(324,201,660,28,nil,row.note) end
 local offset=((O.page or 1)-1)*7
 for j=1,7 do
  local s=row.changes[offset+j]
  if s then
   local o=O.pool[key(row.base.gear[s],row.base.suffix[s])]
   local y=244+47*(j-1)
   box(318,y,678,43,"182941")
   if o then u.icon(322,y+3,37,o.info) end
   txt(370,y+1,428,23,o and o.info.name or "Main gauche libérée",o and u.qcolor[o.info.q] or muted,14)
   txt(370,y+22,428,20,M.slotNames[s].."   ·   "..(o and o.origin or "Arme à deux mains"),muted,12)
   local old=db.items[S.live.gear[s]]
   txt(791,y,191,42,old and old.name or "Vide",muted,12,"RIGHT")
   u.hit(318,y,678,43,nil,"Remplace "..(old and old.name or "un emplacement vide"),o and o.id,s).suffix=o and o.suffix
  end
 end
 if #row.changes>7 then
  btn(325,582,40,28,"<",function() O.page=max(1,O.page-1) end)
  txt(470,582,390,28,O.page.." / "..math.ceil(#row.changes/7),ink,13,"CENTER")
  btn(947,582,40,28,">",function() O.page=min(math.ceil(#row.changes/7),O.page+1) end)
 end
end
