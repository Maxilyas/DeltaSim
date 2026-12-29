-- Which pieces exist today, in which order they are worth trying, and the one worker of the long searches, spread
-- over frames: the best outfit (Outfit.lua, Ideal.lua), the best talents and habits (Search.lua). Every other
-- background work looks at P.running and waits. Nothing here writes an inventory slot.
local S,M,D,db=DeltaSim,DeltaSimProfiles,DeltaSimSources,DeltaSimCatalog
local L,A,I=S.loot,S.auto,S.insights
local release=D.release
local P={phase=release.current,done=0,total=0,skipped=0}
S.planner=P
local worker=CreateFrame("Frame")
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function clock() return debugprofilestop and debugprofilestop() or GetTime()*1000 end
local function refresh() if S.workshop.open() then S.Draw() end end
-- Phase 0 is an explicit opt-in to the whole catalogue. The unknown enum
-- in WoWSims is a marker, not a phase that a numeric cap can unlock.
function P.defaultPhase()
 return S.state and S.state.showUnreleased and 0 or release.current
end
function P.fitsPhase(item,cap)
 cap=cap or P.phase
 return item and (cap==0 or release.phases[item.phase] and item.phase<=cap)
end
local function score(t,scale)
 if not t then return 0 end
 return ((t.agi or 0)*1.8+(t.str or 0)+(t.ap or 0)+(t.hr or 0)*1.6+(t.cr or 0)*1.35+(t.er or 0)*1.4+(t.haste or 0)*1.5+(t.arp or 0)*.3+(t.phys or 0)*6)*(scale or 1)
end
-- A cheap ordering for the shortlist only. Scores never become displayed DPS.
-- The second number leaves out what a set or an effect is supposed to add.
function P.priority(v,sets,slot)
 local bare
 if S.ep then bare=S.ep.priority(v,slot);return bare,bare end
 if not S.engine then bare=S.class.ep.priority(v,slot);return bare,bare end
 local set=v.info.set and sets[v.info.set]
 if S.mana and S.mana.priority then bare=S.mana.priority(v);return bare+(set and 40 or 0),bare end
 if S.mana then bare=S.class.ep.priority(v,slot);return bare+(v.info.effects and 35 or 0)+(set and 40 or 0),bare end
 local i=v.info
 local value=score(i.stats)+score(i.mobs and i.mobs[DeltaSimDB.target.mob])
 if i.areas then M.areaStats(i,M.areas(DeltaSimDB.target),function(stats) value=value+score(stats) end) end
 local suffix=db.suffixes[v.suffix]
 if suffix then value=value+score(suffix.stats,(i.points or 0)/10000)+score(suffix.extra) end
 if i.speed and i.speed>0 and i.low then value=value+6*(i.low+i.high)/i.speed end
 value=value+(i.ilvl or 0)*.1+(i.skills and 25 or 0)
 return value+(i.effects and 28 or 0)+(set and 24 or 0)+(I.has(v.id) and 5000 or 0),value
end
function P.stop(reason)
 if not P.running then return end
 P.preparing,P.yielded,P.running,P.task=nil,nil,nil,nil
 worker:SetScript("OnUpdate",nil)
 P.message=reason
 A.collect()
end
-- Another sheet, another fight or other bags: the best outfit has to be searched again.
local function forget()
 local O=S.outfit
 if O then O.best,O.complete,O.reason,O.results=nil,nil,nil,{} end
 if not P.task then P.stop() end
 P.context=nil
end
function P.invalidate()
 if P.task and not (S.live and S.sheet and not S.stale and P.task.holds()) then P.stop() end
 if not P.context or S.live and S.sheet and not S.stale and S.same(P.context,A.inputs()) then return end
 forget()
end
P.forget=forget
local snapshots={}
function P.inventory(list,bank)
 local ids={}
 for j,v in ipairs(list) do ids[j]=v.key.."@"..v.where end
 local signature=table.concat(ids,":")
 local name=bank and "bank" or "bag"
 if snapshots[name]~=signature then
  snapshots[name]=signature
  if P.context and not P.preparing then forget() end
 end
end
local function search(work,task)
 local cycles,began=0,clock()
 local function pause()
  cycles=cycles+1
  if (cycles%20==0 or P.total>0) and (not debugprofilestop or clock()-began>=2) then coroutine.yield();began=clock() end
 end
 if task then task.search(work,pause);return end
 P.preparing=true
 L.scanBags(false,false,pause)
 if L.bankOpen then L.scanBags(false,true,pause) end
 P.preparing=nil
 local O=S.outfit
 O.following=nil
 O.search(work,pause)
 if O.whole and O.complete then S.search.follow(work,pause) end
end
-- What is left of this frame for the fights, after the profiles that had to be built.
function P.left() return math.max(.5,(DeltaSimDB.budget or 5)-math.abs(clock()-(P.began or 0))) end
local function tick(_,dt)
 if combat() or not S.workshop.open() then P.stop();return end
 P.elapsed=P.elapsed+dt
 -- A drawing has a frame of its own: on top of a slice of fights it would be felt.
 if P.moved and P.elapsed>=.35 then P.elapsed,P.moved=0,nil;refresh();return end
 P.moved,P.began=true,clock()
 local ok,why=coroutine.resume(P.running)
 if not ok then
  P.lastError=tostring(why)
  if P.task then P.task.fail(S.text("best.failed")) else S.outfit.reason=S.text("best.failed") end
  P.stop();refresh();return
 end
 if coroutine.status(P.running)=="dead" then P.stop();refresh() end
end
-- task: a search over something else than outfits. base is the sheet it starts from, search(work,pause) does the
-- work, holds() says whether that sheet is still the one on screen, fail(text) receives what stopped it.
function P.run(task)
 if not S.engine or combat() or (not S.live or S.stale) and not S.read() then return end
 if S.busy then S.stop() end
 P.stop();S.message=nil
 local base=task and task.base or L.baseline()
 local ref=M.build(base,DeltaSimDB)
 if S.live.level~=60 or base.needsTalents and not next(base.talents) or ref.error then
  local why=ref.error or S.text("reason.talents")
  if task then task.fail(why) else S.outfit.reason=why end
  return
 end
 S.seed=S.seed or math.floor(time()%100000)+1
 if task then P.task=task else P.context=A.inputs() end
 P.lastError,P.elapsed,P.done,P.total,P.skipped,P.candidates=nil,0,0,0,0,0
 A.preempt()
 if S.goals then S.goals.preempt() end
 if S.bench then S.bench.preempt() end
 local work={base=base,ref=ref}
 if task then P.total=1 end
 P.running=coroutine.create(function() search(work,task) end)
 worker:SetScript("OnUpdate",tick)
end
