-- Measures a list of variants of the sheet in idle frames: the pieces of a slot, enchants, buffs,
-- talents, whole outfits. What is on screen goes first. The sheet itself never changes here.
-- Every row that Estimate.lua can read has an estimate before the first fight: row.guess, {delta, margin}. It orders the
-- list and it is written in grey. row.value is a number that fought, and the only one that can be better or worse.
local S,M=DeltaSim,DeltaSimProfiles
local B={done=0,total=0,rows={}}
S.bench=B
-- A first idea, a number that can be read, a doubt settled. Measured on 960 replacements (docs/MOTEUR.md): the
-- margin is ± 7 to 12 DPS after 24 fights and ± 2 to 4 after 200. It was ± 14 to 20 after 60 fights before both sides
-- shared their luck.
B.first,B.firm,B.last=6,24,200
-- Rows without an estimate that are measured without being asked for. The others wait until they come on screen.
B.limit=48
local worker=CreateFrame("Frame")
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function clock() return debugprofilestop and debugprofilestop() or GetTime()*1000 end

-- ---- one memory per sheet and fight, so that undoing a change brings its numbers back at once
local memories={}
local kept={} -- the lists read last, see readings()
-- What a number measures is one of them: a tank turns from how long he holds to his threat, a Priest from healing to striking.
local function conditions(base)
 local d=DeltaSimDB
 local b=M.copy(base)
 b.name,b.warnings,b.pendingLinks,b.level=nil,nil,nil,nil
 return {base=b,seed=S.seed,duration=d.duration,variation=d.durationVariation,target=M.copy(d.target),rates=M.copy(d.rates or {}),
  profile=S.ep and S.ep.profile().key,role=S.roles.now and S.roles.now.key,measure=S.measure}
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
 local z,g=M.copy(B.base),fight()
 local ref=B.ref
 if row.base then
  row.base(z,g);ref=M.build(z,g)
  if ref.error then return nil,ref.error end
  z,g=M.copy(z),M.copy(g)
 end
 local err=row.apply(z,g)
 if err then return nil,err end
 local p=M.build(z,g)
 if p.error then return nil,p.error end
 return ref,p
end
-- What a row changes on the sheet, in words (Insights.lua). Two builds: only for the row under the mouse.
function B.differs(row,old)
 local ref,p=profiles(row)
 return ref and S.insights.explain(ref,p,old,row.id) or nil
end
local function score(row)
 local ref,p=profiles(row)
 if not ref then row.error=p;return end
 local note,floor=S.ep.note(ref,p)
 finish(row,{n=0,delta=p.score-ref.score,base=ref.score,dps=p.score,note=note,floor=floor})
end
-- The estimate being read: hundreds of lines, one after the other.
local spare={}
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
 B.guessed=nil
 -- After a change of the sheet or of the fight, a line keeps its last number as an estimate until its new fights: grey, with the
 -- sign of "about". The list stays readable and in its order. A number of another measure says nothing here.
 local means=(S.measure or "").."/"..(S.roles.now and S.roles.now.key or "")
 for _,row in ipairs(rows) do
  local old=(row.means or means)==means and (row.value or row.guess) or nil
  row.means=means
  row.fights=nil
  row.value,row.guess=not row.fixed and B.memory.values[row.key] or row.fixed or nil,nil
  if not row.value and not S.ep and old and not old.same and old.delta and old.n~=0 then row.guess={delta=old.delta,margin=old.margin,old=true} end
 end
 -- A list that was read on this very sheet has its estimates back at once, whatever happened in between.
 local read
 for _,one in ipairs(kept) do if one.memory==B.memory and one.id==id then read=one end end
 if read then
  local model=S.guess.model(B.ref)
  local byKey={}
  for _,row in ipairs(rows) do byKey[row.key]=row end
  for _,one in ipairs(read.list) do
   one.row=byKey[one.row.key] or one.row
   local v=S.guess.value(model,one.terms,nil,spare)
   if v then one.row.guess={delta=v.delta,margin=v.margin} end
  end
 end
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
  local guess=row.guess and not row.guess.old
  if j<=B.limit or row.value or guess then total=total+1;if row.value or row.error or guess then done=done+1 end end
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
local function run(jobs,n,kept,extend)
 while S.auto and S.auto.focused() do B.yielded=true;coroutine.yield() end
 -- A tooltip that closed leaves its series in the middle of a fight. It is lost: the next fight has other luck.
 if B.yielded then S.auto.preempt() end
 B.yielded,B.holding=nil,true
 local advance=S.makeSeries(jobs,n,n-1,nil,extend,nil,kept)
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
-- A row goes on from the fights that it has. The other side has the same ones for the whole list, that S.makeSeries remembers.
local function measure(row,n)
 local ref,p=profiles(row)
 if not ref then row.error=p;return end
 row.fights=row.fights or {}
 local res,delta,margin
 -- A doubt gets two hundred fights, unless sixty end it by far. Otherwise these sixty are shown to nobody: each look at a series
 -- announces a little more by mistake.
 for _,upto in ipairs(n==B.last and not row.wanted and {60,n} or {n}) do
  res=run({ref,p},upto,{[2]=row.fights},true)
  delta,margin=S.pairedDiff(res[1].samples,res[2].samples,upto)
  n=upto
  if math.abs(delta)>1.25*margin then break end
 end
 local apart=delta==0 and margin==0 and not S.guess.alike(ref,p) or nil
 local note,floor=S.loot.limits(ref,p,row.id,row.slot and B.base.gear[row.slot])
 finish(row,{n=n,delta=delta,margin=margin,apart=apart,base=res[1].dps,dps=res[2].dps,note=note,floor=floor,causes=S.loot.causes(res[1],res[2]),more=row.tell and row.tell(res[1],res[2]) or nil})
end
-- Every row as a difference with the sheet: {list of {row, terms}}, kept with the numbers of this sheet, for the last
-- three lists only: five hundred pieces weigh a quarter of a megabyte. The rows that prepare another side fight.
local function readings()
 local m=B.memory
 for _,one in ipairs(kept) do if one.memory==m and one.id==B.id then return one end end
 local list={}
 for _,row in ipairs(B.rows) do
  if not row.fixed and not row.base then
   local ref,p=profiles(row)
   if ref then
    local terms,blind=S.guess.read(S.guess.model(B.ref),p)
    if not blind then list[#list+1]={row=row,terms=terms} end
   end
   if clock()>=B.deadline then coroutine.yield() end
  end
 end
 table.insert(kept,1,{memory=m,id=B.id,list=list});kept[4]=nil
 return kept[1]
end
-- The estimates in three times: what the statistics say, the effects that could reach the top of the list, then, once
-- the lines on screen are settled, the other effects. stage: 1, 2 or 3.
local function estimate(stage)
 local Q,list=S.guess,readings().list
 local model,first,only=Q.model(B.ref),Q.first(),{}
 local bar=-math.huge
 if stage==2 then
  local known={}
  for _,one in ipairs(list) do local v=Q.value(model,one.terms,nil,spare);if v then known[#known+1]=v.delta-v.margin end end
  table.sort(known,function(a,b) return a>b end)
  bar=known[12] or bar
 end
 for _,one in ipairs(list) do
  local value=stage==2 and Q.value(model,one.terms,true,spare)
  local wanted=stage~=2 or value.delta+value.margin+Q.most()*S.scale(Q.dps(model))>=bar
  for _,t in ipairs(one.terms) do if wanted and (stage>1 or not t.step.light) then only[t.step]=true end end
 end
 while true do
  local s,n=Q.next(model,first,first,nil,only)
  if not s then break end
  Q.measure(model,s,n,run)
  if clock()>=B.deadline then coroutine.yield() end
 end
 local news
 for _,one in ipairs(list) do
  local v=(not one.row.guess or one.row.guess.old) and Q.value(model,one.terms,nil,spare)
  if v then one.row.guess,news={delta=v.delta,margin=v.margin},true end
 end
 B.guessed=stage
 if news then B.count();B.moved,B.drawn=true,0;coroutine.yield() end
end
local function open(row,n) return not row.error and not row.fixed and (not row.value or row.value.n<n) end
-- apart: its fights ended the same on both sides, and something separates both.
local function doubtful(v) return v.apart or math.abs(v.delta)<=v.margin and v.margin>.5*S.grain end
-- What to measure next: a first idea of what the player sees and of the rows that no estimate knows, then firm
-- numbers for what he sees and for the likely best, then the doubts among the leaders.
local function todo(quick)
 for _,row in ipairs(B.seen) do if open(row,B.first) then return row,B.first end end
 if quick then return end
 for j,row in ipairs(B.rows) do
  if j>B.limit then break end
  if open(row,B.first) and (not row.guess or row.guess.old) then return row,B.first end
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
 -- What quickens a weapon moves every blow of a fight: its margin is three times the one of a statistic, and its estimate can be far too
 -- low. Such a line fights as soon as it could be one of these twelve, and two hundred times when it could be one of the first four. Not in
 -- the list of a hand: hundreds of weapons are all as vague, and it would take minutes.
 local function vague(v) return v and not v.old and v.margin>S.grain and v.margin>.5*math.abs(v.delta) end
 for _,at in ipairs(#B.rows<=B.limit and {12,4} or {}) do
  local bar=best[math.min(at,#best)]
  for _,row in ipairs(bar and B.rows or {}) do
   local v,guess=row.value,row.guess
   if at==12 and open(row,B.first) and vague(guess) and guess.delta+guess.margin>bar.value.delta then return row,B.firm end
   if at==4 and v and open(row,B.last) and vague(v) and (v.n<60 or doubtful(v)) and not (guess and not vague(guess)) and v.delta+v.margin>bar.value.delta then return row,B.last end
  end
 end
 for j=1,math.min(4,#best) do if open(best[j],B.last) and doubtful(best[j].value) then return best[j],B.last end end
 for _,row in ipairs(B.seen) do if open(row,B.last) and doubtful(row.value) then return row,B.last end end
end
local function work()
 -- A handful of questions fights as fast as it is read.
 local stage=#B.rows>8 and (B.guessed or 0) or 3
 while true do
  local row,n=todo(stage<2)
  if row then measure(row,n);B.count()
  elseif stage<3 then stage=stage+1;estimate(stage)
  else return end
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
 if S.engaged() or S.planner and S.planner.running or S.worth.holding then return end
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
 if B.awake or not wanted() or B.error or not todo() and (#B.rows<=8 or B.guessed==3) then return end
 if S.auto then S.auto.preempt() end
 B.awake=true;worker:SetScript("OnUpdate",tick)
end
