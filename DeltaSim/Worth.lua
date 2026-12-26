-- What the worn equipment is worth in the chosen fight, for whoever shows it: S.worth(). Never the character on trial.
-- The answer of the last session comes back at once. Out of combat and with the window closed, the fights that are
-- missing are played gently, then the goals search for better pieces (Goals.lua): nothing is left to wait for when the
-- window opens. The switch of that search, "goalsAuto", also governs this work.
local S,M,L=DeltaSim,DeltaSimProfiles,DeltaSim.loot
local W={first=60,firm=200,gentle=2}
S.worth=W
local worker=CreateFrame("Frame")
local watching={}
-- kept: {profile, play, seed, acc, value}. play is the copy that fights, value is {dps, stdev, n}. The last ones stay:
-- each kind of fight has its own, and going from one to the other costs nothing.
local kept,wake
local memory,read={},nil
local version,present,delay,running
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function clock() return debugprofilestop and debugprofilestop() or GetTime()*1000 end
local function allowed() return DeltaSimDB and DeltaSimDB.goalsAuto~=false end

-- The profile of the worn equipment, with the talents of the character. Read again when something changed.
local function current()
 if not S.engine or S.ep or not S.live or not S.sheet or S.stale or not S.beta.plays() then return end
 if version==S.version and present~=nil then return present or nil end
 local b=L.baseline()
 if not S.live.unreadable and next(S.live.talents) then b.talents=M.copy(S.live.talents) end
 local p=M.build(b,DeltaSimDB)
 version,present=S.version,not p.error and (next(b.talents) and p) or false
 return present or nil
end
local function tell()
 if S.dock and S.dock.tag then pcall(S.dock.tag) end
 for _,fn in ipairs(watching) do pcall(fn) end
end
-- fn is called without argument each time the answer changes.
function W.watch(fn) watching[#watching+1]=fn end
local function matches(p) return kept and S.same(kept.profile,p) end
-- The numbers of the last session, once for each character.
local function restore()
 if read==S.state or not S.state then return end
 read,memory=S.state,{}
 local old=S.state.worth
 for _,q in ipairs(type(old)=="table" and old.build==S.auto.build and type(old.list)=="table" and old.list or {}) do
  if type(q)=="table" and type(q.profile)=="table" and type(q.dps)=="number" and type(q.stdev)=="number" and type(q.n)=="number" then
   memory[#memory+1]={profile=q.profile,play=M.copy(q.profile),acc={},value={dps=q.dps,stdev=q.stdev,n=q.n},tips=type(q.tips)=="table" and q.tips or nil}
  end
 end
end
-- The same profile, but for the last digits of its numbers: the client writes about sixteen of them in the saved file, and
-- some need seventeen. An exact comparison would forget the total of the last session.
local function alike(a,b)
 if a==b then return true end
 if type(a)=="number" and type(b)=="number" then return math.abs(a-b)<=1e-12*math.max(1,math.abs(a)) end
 if type(a)~="table" or type(b)~="table" then return false end
 for k,v in pairs(a) do if not alike(v,b[k]) then return false end end
 for k in pairs(b) do if a[k]==nil then return false end end
 return true
end
-- What is known of this profile: the fights in memory, else the number of the last session.
local function recall()
 local p=current()
 if not p then return end
 restore()
 if matches(p) and read==S.state then return p end
 for j,q in ipairs(memory) do
  if alike(q.profile,p) then
   kept=table.remove(memory,j);table.insert(memory,1,kept)
   -- The exact numbers from now on: they are compared all the time.
   if not S.same(kept.profile,p) then kept.profile,kept.play=M.copy(p),M.copy(p) end
   return p
  end
 end
 kept={profile=M.copy(p),play=M.copy(p),acc={}}
 table.insert(memory,1,kept);memory[7]=nil
 return p
end
local function save()
 local list={}
 for _,q in ipairs(memory) do if q.value and #list<4 then list[#list+1]={profile=q.profile,dps=q.value.dps,stdev=q.value.stdev,n=q.value.n,tips=q.tips} end end
 if S.state then S.state.worth={build=S.auto.build,list=list} end
end
-- A number replaces one that had fewer fights.
local function learn(dps,stdev,n)
 if kept.value and kept.value.n>=n then return end
 kept.value={dps=dps,stdev=stdev,n=n};save();tell()
end
-- {dps, margin, n, rough, fight}. fight is the short name of the chosen fight, rough says that the number still moves.
-- Nil when there is nothing honest to say: below level 60, in points, before the first fights.
local function now()
 local value=recall() and kept.value
 if not value then return end
 local key=S.context.current().key
 return {dps=value.dps,margin=1.96*value.stdev/math.sqrt(value.n),n=value.n,rough=value.n<W.firm or nil,fight=S.text("context."..(key=="custom" and "own" or key)),beta=key=="beta" or nil}
end
setmetatable(W,{__call=now})
-- What is held for the worn equipment, for the changes that need no new piece (Tips.lua).
function W.record() return recall() and kept or nil end
-- The total of the window goes on from the fights played here, and gives its own back.
function W.fights(p,n)
 return kept and kept.seed==S.seed and (kept.acc.n or 0)>0 and kept.acc.n<=n and S.same(kept.profile,p) and kept.acc or nil
end
function W.take(p,result)
 if recall() and matches(p) then learn(result.dps,result.stdev,result.iterations) end
end

-- ---- the work, in short series: any other calculation waits for the end of six fights at most. The first sixty fights
-- go before the bags and the goals (W.urgent), a tooltip and the total of the window before them.
local function others()
 local G,B=S.goals,S.bench
 if S.engaged() or S.planner.running or G and G.holding or B and B.holding or S.auto.focused() then return true end
 if not W.urgent then return not S.auto.idle() end
 S.auto.preempt()
end
local function rest() W.awake,W.urgent,running,W.holding=nil,nil,nil,nil;worker:SetScript("OnUpdate",nil) end
function W.preempt() running,W.holding=nil,nil end
local function series(p,n)
 S.seed=S.seed or math.floor((time() or 1)%100000)+1
 if kept.seed~=S.seed then kept.seed,kept.acc=S.seed,{} end
 local acc=kept.acc
 local upto=math.min(n,(acc.n or 0)+6)
 return S.makeSeries({kept.play},upto,nil,nil,nil,nil,{acc}),upto
end
local function turn(dt)
 -- After a login the game has other things to do, unless the player is already looking.
 if delay then delay=delay-(dt or 0);if delay>0 and not (S.frame and S.frame:IsShown()) then return end;delay=nil end
 if combat() or not allowed() or not S.supported() then rest();return end
 if not S.live or S.stale then if not S.read() then rest() end;return end
 if not recall() then rest();return end
 if not running then
  local n=kept.value and kept.value.n or 0
  -- The total of the window plays the same fights: while it does, nobody waits for these.
  W.urgent=n<W.first and not S.engaged() or nil
  if others() then return end
  local shown=S.frame and S.frame:IsShown()
  -- A first number, then the search, then a number that will not move any more.
  local target=n<W.first and W.first or not shown and S.goals.ahead() and 0 or n<W.firm and W.firm or nil
  if target==0 then return end
  local job,upto
  if not target then
   if S.live.level~=60 then rest();return end
   -- Then what the character could do with what it has, when nothing else is waiting.
   job,upto=S.tips.next(kept)
   if not job then rest();return end
   if S.goals.awake and not S.goals.later or S.bench.awake then return end
  end
  if job then
   S.seed=S.seed or math.floor((time() or 1)%100000)+1
   local advance,n=S.tips.series(kept,job,upto)
   running={job=job,upto=n,advance=advance}
  else running={advance=series(kept.profile,target)} end
  W.holding=true
 end
 local ok,res=running.advance(S.frame and S.frame:IsShown() and DeltaSimDB.budget or W.gentle)
 if not ok then W.lastError=tostring(res);rest();return end
 if not res then return end
 local job,upto=running.job,running.upto
 running,W.holding=nil,nil
 if job then
  if S.tips.learn(kept,job,res[1],res[2],upto) then save();tell() end
  return
 end
 local r=res[1]
 if r.iterations==12 or r.iterations==24 or r.iterations%60==0 or r.iterations>=W.firm then learn(r.dps,r.stdev,r.iterations) end
end
-- An error stops the work until something changes, and the diagnostic names it: never one more at every frame.
local function tick(_,dt)
 local ok,why=pcall(turn,dt)
 if not ok then W.lastError=tostring(why);rest() end
end
function wake(wait)
 if combat() or not allowed() then return end
 delay=wait or delay
 if not W.awake then W.awake=true;worker:SetScript("OnUpdate",tick) end
end
-- The character, its fight or its preparation changed: the old number leaves with its profile.
function W.stir()
 local before=kept
 if S.live and S.sheet and not S.stale and before and not combat() then recall();if kept~=before then tell() end end
 wake(.5)
end
-- Anything that ends can leave something to do here.
W.wake=function() wake() end
for _,event in ipairs({"PLAYER_ENTERING_WORLD","PLAYER_REGEN_ENABLED","PLAYER_REGEN_DISABLED"}) do worker:RegisterEvent(event) end
worker:SetScript("OnEvent",function(_,event)
 if event=="PLAYER_REGEN_DISABLED" then rest() elseif DeltaSimDB then wake(event=="PLAYER_ENTERING_WORLD" and 4 or 1) end
end)
