-- The pieces that the player ticks, every way to wear them together, from the best to the worst (docs/ATELIER.md, « Combinaisons »).
-- Asked by players who know such a page for another version of the game. The best outfit (Outfit.lua, Ideal.lua) looks for its pieces
-- by itself; here he picks them, those that he has and those that he only dreams of, and nothing else moves.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local P,L,A,T=S.planner,S.loot,S.auto,S.text
local fmt,max,min=string.format,math.max,math.min
-- limit: beyond so many, the first look alone would take minutes. amounts: how many fights settle the first ones.
local C={slot=13,limit=500,amounts={1000,5000},amount=1000,first=1,line=1}
S.combos=C
-- Two rings and two trinkets share their places: one list for both.
local twin,pair={[12]=11,[14]=13},{[11]=12,[13]=14}
function C.family(slot) return twin[slot] or slot end
local function key(id,suffix) return id.."/"..(suffix or 0) end
C.key=key
local function parse(k)
 local id,suffix=k:match("^(%d+)/(%d+)$")
 id,suffix=tonumber(id),tonumber(suffix)
 return id,suffix~=0 and suffix or nil
end

-- ---- what is ticked. Kept with the character: S.state.picks, by place then by piece. What he wears is ticked until he says no.
local function picks(f) return S.state and S.state.picks and S.state.picks[f] end
local function worn(f)
 local t,b={},S.live
 for _,slot in ipairs({f,pair[f]}) do if b.gear[slot] then t[key(b.gear[slot],b.suffix[slot])]=true end end
 return t
end
function C.on(f,k,mine)
 local said=(picks(f) or {})[k]
 if said==nil then return (mine or worn(f))[k] or false end
 return said
end
-- turn: what is ticked changed.
local function forget() C.results,C.reason,C.first,C.pick,C.turn=nil,nil,1,nil,(C.turn or 0)+1 end
function C.stop() if P.running and P.task and P.task.kind=="combos" then P.stop() end end
function C.toggle(f,k)
 if not S.state then return end
 C.stop();forget()
 local mine=worn(f)
 local all=S.state.picks or {};S.state.picks=all
 local list=all[f] or {};all[f]=list
 local on=not C.on(f,k,mine)
 if on==(mine[k] or false) then list[k]=nil else list[k]=on end
 if not next(list) then all[f]=nil end
 if not next(all) then S.state.picks=nil end
end
function C.clear(f)
 local all=S.state and S.state.picks
 if not all then return end
 C.stop();forget()
 if f then all[f]=nil else for k in pairs(all) do all[k]=nil end end
 if not next(all) then S.state.picks=nil end
end

-- ---- what can be ticked in this place: {key,id,suffix,info,origin,count,worn}. What he has first, then what he follows and what he ticked.
function C.owned(f)
 local list,at={},{}
 local function add(id,suffix,origin,mine)
  local i=db.items[id]
  if not i or i.suffix and not suffix or not M.fits(i,f) then return end
  local k=key(id,suffix)
  local one=at[k]
  if one then one.count=one.count+(mine and 1 or 0);return one end
  one={key=k,id=id,suffix=suffix,info=i,origin=origin,count=mine and 1 or 0,own=mine or nil}
  at[k]=one;list[#list+1]=one
  return one
 end
 local b=S.live
 for _,slot in ipairs(M.slots) do
  if b.gear[slot] then
   -- A ring of the other hand is in the same list; a blade of the other hand can change hands.
   local one=add(b.gear[slot],b.suffix[slot],T("biome.worn"),true)
   if one and C.family(slot)==f then one.worn=true end
  end
 end
 for _,v in ipairs(L.bags) do add(v.id,v.suffix,v.origin,true) end
 if L.bankOpen then for _,v in ipairs(L.bank) do add(v.id,v.suffix,v.origin,true) end end
 for id in pairs(S.state and S.state.wishes or {}) do add(id,nil,T("best.followed")) end
 for k in pairs(picks(f) or {}) do local id,suffix=parse(k);if id then add(id,suffix,T("combo.dream")) end end
 return list,at
end
-- What the player types: a name of the game or of the client, or a number. A piece with a suffix comes with the best one on paper.
C.most=40
function C.find(f,query)
 local wanted=(query or ""):lower():gsub("^%s+",""):gsub("%s+$","")
 local list={}
 if #wanted<2 then return list end
 local _,mine=C.owned(f)
 local side,phase=S.path.faction(),P.defaultPhase()
 local sets=M.setCounts(S.live.gear)
 for id,i in pairs(db.items) do
  if M.fits(i,f) and not i.leveling and P.fitsPhase(i,phase) and (not side or not i.faction or i.faction==side)
   and (tostring(id)==wanted or (i.name or ""):lower():find(wanted,1,true) or (S.describe.name(id) or ""):lower():find(wanted,1,true)) then
   local suffix,top
   for _,sid in ipairs(i.suffix or {}) do
    local order=db.suffixes[sid] and P.priority({id=id,info=i,suffix=sid},sets,f)
    if order and (not top or order>top) then suffix,top=sid,order end
   end
   if not i.suffix or suffix then
    local k=key(id,suffix)
    list[#list+1]=mine[k] or {key=k,id=id,suffix=suffix,info=i,origin=T("combo.dream"),count=0,order=P.priority({id=id,info=i,suffix=suffix},sets,f)}
   end
  end
 end
 local function order(o) return o.own and 1e9 or o.order or 0 end
 table.sort(list,function(a,b) local x,y=order(a),order(b);if x~=y then return x>y end;return a.key<b.key end)
 for j=#list,C.most+1,-1 do list[j]=nil end
 return list
end

-- ---- every way to wear them
-- The choices of one place, or of two that go together: a list of {[slot]=piece}. Nil when nothing but the worn piece is ticked.
local function choices(f)
 local list,at=C.owned(f)
 local mine,ticked,other=worn(f),{},false
 for _,o in ipairs(list) do if C.on(f,o.key,mine) then ticked[#ticked+1]=o;other=other or not o.worn end end
 local dropped=false
 for k in pairs(mine) do dropped=dropped or not C.on(f,k,mine) end
 if #ticked==0 or not other and not dropped then return nil,#ticked end
 local out,b,g={},S.live,pair[f]
 if not g then for _,o in ipairs(ticked) do out[#out+1]={[f]=o} end;return out,#ticked end
 local first=b.gear[f] and key(b.gear[f],b.suffix[f])
 local second=b.gear[g] and key(b.gear[g],b.suffix[g])
 -- A piece that he wears stays on its side.
 local function both(x,y) if x.key==second or y.key==first then x,y=y,x end;out[#out+1]={[f]=x,[g]=y} end
 if #ticked==1 then
  -- Alone, it takes the place of one or of the other, and of both when he has it twice.
  local o=ticked[1]
  if not o.worn then
   out[1]={[f]=o}
   if first or second then out[2]={[g]=o} end
   if o.count>1 and not o.info.unique and not o.info.limit then both(o,o) end
  end
  return out[1] and out or nil,1
 end
 for j=1,#ticked do
  for k=j+1,#ticked do both(ticked[j],ticked[k]) end
  local o=ticked[j]
  if o.count>1 and not o.info.unique and not o.info.limit then both(o,o) end
 end
 return out,#ticked
end
-- Places that take part, in the order of the character: {{slot=,list=}}.
local function parts()
 local list={}
 for _,slot in ipairs(M.slots) do
  if C.family(slot)==slot then
   local ways=choices(slot)
   if ways then list[#list+1]={slot=slot,list=ways} end
  end
 end
 return list
end
-- Is there anything to compare with what he wears?
function C.ready() return parts()[1]~=nil end
-- How many outfits that makes, before the few that the game would refuse: a blade for two hands has none beside it.
function C.count()
 local n,hands,main=1,nil,nil
 for _,p in ipairs(parts()) do
  if p.slot==16 then main=p elseif p.slot==17 then hands=p else n=n*#p.list end
 end
 if main then
  local wide=0
  for _,way in ipairs(main.list) do if way[16].info.hand==4 then wide=wide+1 end end
  n=n*(wide+(#main.list-wide)*(hands and #hands.list or 1))
 elseif hands then n=n*#hands.list end
 return n
end
function C.ticked(f)
 local list=C.owned(f)
 local mine,n=worn(f),0
 for _,o in ipairs(list) do if C.on(f,o.key,mine) then n=n+1 end end
 return n
end

-- What a piece moves on a sheet is copied, the rest is shared: hundreds of outfits are made here.
local shared={talents=true,options=true,buffs=true,consumes=true}
local function light(b)
 local z={}
 for k,v in pairs(b) do z[k]=type(v)=="table" and not shared[k] and M.copy(v) or v end
 return z
end
local function wide(b) return (db.items[b.gear[16]] or {}).hand==4 end
local function put(base,b,slot,o)
 if slot==17 and wide(b) then return false end
 if L.swap(b,o,slot,(L.enchant(base,o,slot))) then return false end
 -- What he holds in the other hand leaves with a weapon for two.
 if slot==16 and wide(b) then b.gear[17],b.suffix[17]=nil,nil end
 return true
end
-- The outfits themselves: {base,key}. The places that move are emptied first, so that a unique ring can go from one hand to the other.
local function outfits(base,list,pause)
 local rows,seen,refused={},{},0
 local start=light(base)
 for _,p in ipairs(list) do for _,slot in ipairs({p.slot,pair[p.slot]}) do
  local alone=true
  for _,way in ipairs(p.list) do alone=alone and way[slot]~=nil end
  -- When one piece looks for its place, the other side keeps its own.
  if alone then start.gear[slot],start.suffix[slot]=nil,nil end
 end end
 local function walk(b,j)
  pause()
  local p=list[j]
  if not p then
   local t={}
   for _,slot in ipairs(M.slots) do t[#t+1]=(b.gear[slot] or 0)..":"..(b.suffix[slot] or 0) end
   local k=table.concat(t,";")
   if not seen[k] then seen[k]=true;rows[#rows+1]={base=b,key=k} end
   return
  end
  if p.slot==17 and wide(b) then if j>1 and list[j-1].slot==16 then walk(b,j+1) else refused=refused+1 end;return end
  for _,way in ipairs(p.list) do
   local z,fine=light(b),true
   for _,slot in ipairs({p.slot,pair[p.slot]}) do if way[slot] then
    if z.gear[slot] then z.gear[slot],z.suffix[slot]=nil,nil end
    fine=fine and put(base,z,slot,way[slot])
   end end
   if fine then walk(z,j+1) else refused=refused+1 end
  end
 end
 walk(start,1)
 return rows,refused
end
C.outfits=function(base) return outfits(base,parts(),function() end) end

-- ---- the fights. Every outfit gets a first look, and those that another one clearly beats stop there: their fights would only tell by how much.
-- What is left is played again on fights that did not choose it, as many as the player asked for.
local function changes(a,b)
 local list={}
 for _,slot in ipairs(M.slots) do if a.gear[slot]~=b.gear[slot] or a.suffix[slot]~=b.suffix[slot] then list[#list+1]=slot end end
 return list
end
local function search(work,pause)
 local base,ref=work.base,work.ref
 local rows,refused=outfits(base,parts(),pause)
 C.refused=refused
 -- Only the other hand was ticked, and his weapon needs both.
 if #rows<1 then C.reason=T(refused>0 and wide(base) and "combo.hands" or "combo.few");return end
 local done,todo=0,0
 local own,fresh={},false
 local function play(list,n)
  for _,q in ipairs(list) do
   local p=M.build(q.base,DeltaSimDB)
   if p.error then q.error=p.error;q.acc=nil else
    q.note=p.warnings[1] or ref.warnings[1]
    q.acc=q.acc or {}
    local from=q.acc.n or 0
    C.step={done=done,more=n-from,todo=todo}
    local delta,margin=S.outfit.trial(ref,p,n,fresh,{own,q.acc})
    q.delta,q.margin,q.n=delta,margin,n
    done=done+n-from
   end
   C.step={done=done,more=0,todo=todo}
   pause()
  end
 end
 -- slack: how far beyond its margin a gap has to be. Few fights give a poor idea of their own margin.
 local function sift(list,n,slack)
  local top,kept
  for _,q in ipairs(list) do if not q.error and (not top or q.delta>top.delta) then top=q end end
  kept={}
  for _,q in ipairs(list) do
   if q==top then kept[#kept+1]=q
   elseif not q.error then
    local gap,around=S.pairedDiff(q.acc.samples,top.acc.samples,n)
    if gap>slack*around then q.behind,q.gap,q.around,q.acc=top,gap,around,nil else kept[#kept+1]=q end
   end
  end
  return kept
 end
 -- Few outfits: each one can be told closely, down to the last of the table.
 local look=#rows>250 and 12 or #rows>100 and 24 or #rows>30 and 60 or 200
 todo=#rows*look+(look<60 and min(#rows,60)*36 or 0)+min(#rows,20)*200+min(#rows,6)*C.amount
 C.total=#rows
 play(rows,look)
 local left=sift(rows,look,look<60 and 1.6 or 1.2)
 if look<60 then
  todo=done+#left*(60-look)+min(#left,20)*200+min(#left,6)*C.amount
  play(left,60)
  left=sift(left,60,1.2)
 end
 -- The best of many is flattered by the few fights that chose it.
 own,fresh={},true
 for _,q in ipairs(left) do q.acc=nil end
 todo=done+#left*200+min(#left,8)*(C.amount-200)
 play(left,200);left=sift(left,200,1.1)
 for _,n in ipairs(C.amounts) do
  if n<=C.amount then
   todo=done+#left*(C.amount-(left[1].n or 0))
   play(left,n)
   if n<C.amount then left=sift(left,n,1) end
  end
 end
 -- What stopped on the way is known twice, beside what he wears and beside the one that beat it: the closer of the two speaks. Never above that one.
 local function value(q)
  if q.behind then
   local top=value(q.behind)
   local margin=math.sqrt(top.margin^2+q.around^2)
   if margin<q.margin then q.delta,q.margin=top.delta-q.gap,margin end
   q.delta,q.behind=min(q.delta,top.delta),nil
  end
  return q
 end
 local best
 for _,q in ipairs(rows) do if not q.error then value(q) end end
 for _,q in ipairs(left) do if not q.error and (not best or q.delta>best.delta) then best=q end end
 local out,mine={},false
 for _,q in ipairs(rows) do
  if q.error then C.refused=C.refused+1 else
   local moved=changes(base,q.base)
   local gap,around=1,0
   if q~=best and q.acc and best.acc then gap,around=S.pairedDiff(q.acc.samples,best.acc.samples,min(q.n,best.n)) end
   mine=mine or #moved==0
   out[#out+1]={base=q.base,delta=q.delta,margin=q.margin,n=q.n,note=q.note,changes=moved,worn=#moved==0 or nil,tied=q==best or gap<=around or nil}
  end
 end
 -- What he wears stands among them, so that every number has something to stand beside.
 if not mine then out[#out+1]={base=base,delta=0,margin=0,n=C.amount,changes={},worn=true} end
 table.sort(out,function(a,b) if a.delta~=b.delta then return a.delta>b.delta end;return #a.changes<#b.changes end)
 local ties=0
 for _,q in ipairs(out) do if q.tied then ties=ties+1 end end
 C.ties=ties
 -- The places where they differ: the ones that a line shows.
 local moving={}
 for _,slot in ipairs(M.slots) do
  local one=out[1].base
  for _,q in ipairs(out) do if q.base.gear[slot]~=one.gear[slot] or q.base.suffix[slot]~=one.suffix[slot] then moving[#moving+1]=slot;break end end
 end
 C.moving,C.results,C.step,C.first,C.pick=moving,out,nil,1,1
end
function C.start()
 if not S.state or not S.live then return end
 C.stop();forget()
 local n=C.count()
 if not C.ready() then C.reason=T("combo.few");return end
 if n>C.limit then C.reason=T("combo.many",S.whole(n),C.limit);return end
 local base=L.baseline()
 local now=A.inputs()
 C.part,C.step,C.now,C.total=0,nil,now,n
 P.run({kind="combos",base=base,holds=function() return S.same(now,A.inputs()) end,fail=function(text) C.reason=text end,search=search})
end
-- How far it is, from nothing to one. It never goes back, though what is left is only guessed until the last fights.
function C.progress()
 local s=C.step
 if s then C.part=min(.99,max(C.part or 0,(s.done+s.more*(S.outfit.fraction or 0))/max(1,s.todo))) end
 return C.part or 0
end
function C.running() return P.running~=nil and P.task~=nil and P.task.kind=="combos" end
-- Another outfit, another fight or another preparation: the table said something of the old one.
local seen
function C.follow()
 if C.results and seen~=S.version then
  seen=S.version
  if not S.same(C.now,A.inputs()) then forget() end
 end
end
