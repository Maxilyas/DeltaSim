-- Measures a list of variants of the sheet in idle frames: the pieces of a slot, enchants, buffs,
-- talents, whole outfits. What is on screen goes first. The sheet itself never changes here.
local S,M=DeltaSim,DeltaSimProfiles
local B={done=0,total=0,rows={}}
S.bench=B
-- A first idea, a number that can be read, a doubt settled. Measured on 960 replacements (docs/MOTEUR.md): the
-- margin is ± 7 to 12 DPS after 24 fights and ± 2 to 4 after 200. It was ± 14 to 20 after 60 fights before both sides
-- shared their luck.
B.first,B.firm,B.last=6,24,200
-- Rows measured without being asked for. The others wait until they come on screen.
B.limit=48
local worker=CreateFrame("Frame")
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function clock() return debugprofilestop and debugprofilestop() or GetTime()*1000 end

-- ---- one memory per sheet and fight, so that undoing a change brings its numbers back at once
local memories={}
local function conditions(base)
 local d=DeltaSimDB
 local b=M.copy(base)
 b.name,b.warnings,b.pendingLinks,b.level=nil,nil,nil,nil
 return {base=b,seed=S.seed,duration=d.duration,variation=d.durationVariation,target=M.copy(d.target),rates=M.copy(d.rates or {}),
  profile=S.ep and S.ep.profile().key}
end
B.conditions=conditions
local function memory(base)
 local now=conditions(base)
 for j,m in ipairs(memories) do
  if S.same(m.now,now) then table.remove(memories,j);table.insert(memories,1,m);return m end
 end
 local m={now=now,values={}}
 table.insert(memories,1,m)
 while #memories>8 do table.remove(memories) end
 return m
end

-- ---- the questions of a room. A row has a key and an apply(sheet,fight), which returns an error or
-- nothing. row.base(sheet,fight) prepares the other side for this row alone: what a potion brings is
-- measured against no potion, whatever the sheet drinks now.
local function finish(row,value) row.value=value;B.memory.values[row.key]=value end
local function fight()
 local d=DeltaSimDB
 return {duration=d.duration,durationVariation=d.durationVariation,target=M.copy(d.target),rates=M.copy(d.rates)}
end
local function profiles(row)
 local b,f=M.copy(B.base),fight()
 local ref=B.ref
 if row.base then
  row.base(b,f);ref=M.build(b,f)
  if ref.error then return nil,ref.error end
 end
 local z,g=M.copy(b),M.copy(f)
 local err=row.apply(z,g)
 if err then return nil,err end
 local p=M.build(z,g)
 if p.error then return nil,p.error end
 return ref,p
end
local function score(row)
 local ref,p=profiles(row)
 if not ref then row.error=p;return end
 local note,floor=S.ep.note(ref,p)
 finish(row,{n=0,delta=p.score-ref.score,base=ref.score,dps=p.score,note=note,floor=floor})
end
-- id names the list. The rows of the same list on the same sheet keep their numbers. ground: what these numbers
-- depend on, when it is less than the whole sheet (History.lua).
function B.show(id,rows,ground)
 B.close()
 if not S.seed and not S.ep then S.seed=math.floor(time()%100000)+1 end
 B.id,B.rows,B.version,B.seen,B.error=id,rows,S.version,{},nil
 B.base=M.copy(S.sheet)
 B.ref=M.build(B.base,DeltaSimDB)
 B.memory=memory(ground or B.base)
 B.blocked=(S.live.level~=60 or S.facts.available()) and S.text("reason.level") or B.base.needsTalents and not next(B.base.talents) and S.text("reason.talents") or B.ref.error or nil
 for _,row in ipairs(rows) do row.value=not row.fixed and B.memory.values[row.key] or row.fixed or nil end
 if S.ep and not B.blocked then for _,row in ipairs(rows) do if not row.value then score(row) end end end
 B.count()
end
function B.current(id) return B.id==id and B.version==S.version end
-- More questions for the list on screen: what stands behind the line that the player chose.
function B.join(rows)
 for _,row in ipairs(rows) do
  row.value=B.memory.values[row.key]
  if S.ep and not B.blocked and not row.value then score(row) end
  B.rows[#B.rows+1]=row
 end
 B.count()
end
function B.count()
 local done,total=0,0
 for j,row in ipairs(B.rows) do
  if j<=B.limit or row.value then total=total+1;if row.value or row.error then done=done+1 end end
 end
 B.done,B.total=done,total
end
-- The rows on screen, in reading order.
function B.look(rows) B.seen=rows or {} end

-- The answer as a sign, with the same rule as everywhere: a gap inside its margin is not a gain.
function B.face(v)
 if not v then return "none" end
 if v.same or v.margin and math.abs(v.delta)<=v.margin or math.abs(v.delta)<(S.engine and .05 or S.roles.least) then return "same" end
 local face=v.delta>0 and "up" or "down"
 if v.note and v.floor~=(face=="up" and "gain" or "loss") then return "same" end
 return face
end

-- ---- fights
local function run(jobs,n)
 while S.auto and S.auto.focused() do B.yielded=true;coroutine.yield() end
 -- A tooltip that closed leaves its series in the middle of a fight. It is lost: the next fight has other luck.
 if B.yielded then S.auto.preempt() end
 B.yielded,B.holding=nil,true
 local advance=S.makeSeries(jobs,n)
 local res
 repeat
  local ok,values=advance(math.max(.5,B.deadline-clock()))
  if not ok then error(values,0) end
  res=values
  if not res then coroutine.yield() end
 until res
 B.holding=nil
 return res
end
local function measure(row,n)
 local ref,p=profiles(row)
 if not ref then row.error=p;return end
 local res=run({ref,p},n)
 local delta,margin=S.pairedDiff(res[1].samples,res[2].samples,n)
 local note,floor=S.loot.limits(ref,p,row.id,row.slot and B.base.gear[row.slot])
 finish(row,{n=n,delta=delta,margin=margin,base=res[1].dps,dps=res[2].dps,note=note,floor=floor,causes=S.loot.causes(res[1],res[2])})
end
local function open(row,n) return not row.error and not row.fixed and (not row.value or row.value.n<n) end
local function doubtful(v) return math.abs(v.delta)<=v.margin and v.margin>.5 end
-- What to measure next: a first idea of what the player sees, then of the likely best, then firm
-- numbers for both, then the doubts among the leaders.
local function todo()
 for _,row in ipairs(B.seen) do if open(row,B.first) then return row,B.first end end
 for j,row in ipairs(B.rows) do
  if j>B.limit then break end
  if open(row,B.first) then return row,B.first end
 end
 for _,row in ipairs(B.seen) do if open(row,B.firm) then return row,B.firm end end
 -- wanted: the lines whose numbers the player came for get the margin of a settled one.
 for _,row in ipairs(B.seen) do if row.wanted and open(row,B.last) then return row,B.last end end
 local best={}
 for _,row in ipairs(B.rows) do if row.value and not row.fixed and not row.error then best[#best+1]=row end end
 table.sort(best,function(a,b)
  if a.value.delta~=b.value.delta then return a.value.delta>b.value.delta end
  return a.key<b.key
 end)
 for j=1,math.min(12,#best) do if open(best[j],B.firm) then return best[j],B.firm end end
 for j=1,math.min(4,#best) do if open(best[j],B.last) and doubtful(best[j].value) then return best[j],B.last end end
 for _,row in ipairs(B.seen) do if open(row,B.last) and doubtful(row.value) then return row,B.last end end
end
local function work()
 while true do
  local row,n=todo()
  if not row then return end
  measure(row,n);B.count()
  if clock()>=B.deadline then coroutine.yield() end
 end
end

-- ---- idle frames
local function wanted()
 return B.id and not B.blocked and not S.ep and S.frame and S.frame:IsShown() and S.live and not S.stale and not combat() and B.version==S.version
end
local function rest() B.awake=nil;worker:SetScript("OnUpdate",nil) end
-- Another addon can set this clock back (debugprofilestart): the time gone by has no sign.
local function due() return math.abs(clock()-(B.drawn or 0))>=250 end
local function redraw() B.drawn=clock();S.Draw() end
-- The player asked for something else: the series in progress is lost, what is finished stays.
function B.preempt() B.running,B.holding,B.yielded=nil,nil,nil end
function B.close() B.preempt();rest();B.id=nil end
local function tick()
 if not wanted() then B.preempt();rest();return end
 if S.busy or S.planner and S.planner.running then return end
 if B.yielded and S.auto.focused() then return end
 -- A drawing has a frame of its own: on top of a slice of fights it would be felt.
 if B.running and B.moved and due() then B.moved=nil;redraw();return end
 B.moved=true
 B.running=B.running or coroutine.create(work)
 B.deadline=clock()+(DeltaSimDB.budget or 5)
 local ok,why=coroutine.resume(B.running)
 if not ok then B.error=tostring(why);B.preempt();rest();redraw();return end
 if coroutine.status(B.running)=="dead" then B.preempt();rest();redraw() end
end
-- Called after each drawing: costs one look at the list when everything is known.
function B.wake()
 if B.awake or not wanted() or B.error or not todo() then return end
 if S.auto then S.auto.preempt() end
 B.awake=true;worker:SetScript("OnUpdate",tick)
end
