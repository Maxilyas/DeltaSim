-- The card of a level. First the pieces already owned that read better than the worn ones: named when
-- a level makes them wearable, and counted once at login. Then what Companion.lua adds: the points to
-- place, the techniques to learn, a dungeon within reach. Nothing is ever done from here.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local L,F,V,T=S.loot,S.facts,S.verdict,S.text
local R={rows={},others={},lines={},limit=5}
S.reminders=R
local frame,worker=CreateFrame("Frame"),CreateFrame("Frame")
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function clock() return debugprofilestop and debugprofilestop() or GetTime()*1000 end
-- The card comes by itself for who asked for it. For the others it is ready all the same: a button at the head of the window opens it.
local function wanted() return DeltaSimDB and DeltaSimDB.reminders==true end
local function say(text) print("|cffffd100DeltaSim|r "..text) end

-- What the bank held when it was last open, as plain links. Below level 60 only.
function R.remember(list)
 local state=S.state
 if not state or not S.live then return end
 if S.live.level>=60 then state.bankSeen=nil;return end
 local seen={}
 for _,v in ipairs(list) do
  if #seen>=150 then break end
  if type(v.link)=="string" then seen[#seen+1]={link=v.link,origin=v.origin} end
 end
 state.bankSeen=seen
end
-- Bags first. A piece taken out of the bank since then is only listed once.
local function owned()
 local list,seen={},{}
 local function add(item,where)
  if item and not seen[item.key] then seen[item.key]=true;list[#list+1]={item=item,where=where} end
 end
 for _,item in ipairs(L.bags) do add(item,"bag") end
 if L.bankOpen then for _,item in ipairs(L.bank) do add(item,"bank") end
 elseif S.live.level<60 then
  for _,old in ipairs(S.state and S.state.bankSeen or {}) do
   local item=L.parse(old.link)
   if item then item.origin=old.origin;add(item,"bank") end
  end
 end
 return list
end
-- A worn piece of the same weapon or armor type proves the type is learned. Otherwise a plain
-- "no" from the client is enough to stay silent, never to call the piece unusable.
local function allowed(item,slot)
 if F.wearable(item)~=false then return true end
 local worn=db.items[S.live.gear[slot]]
 if item.info.low then return worn~=nil and worn.wt==item.info.wt and worn.ranged==item.info.ranged end
 local heavy=DeltaSimHeavyArmor[item.id]
 return heavy~=nil and F.proven(S.live,heavy)
end
-- Below level 60: the reading of the tooltip. White armor counts only where nothing is worn.
local function reading(entry,base,before,pause)
 local item=entry.item
 local best
 for _,slot in ipairs(item.slots) do
  if not (base.gear[slot]==item.id and base.suffix[slot]==item.suffix) then
   local row=F.row(base,before,item,slot)
   local kind
   if not row.error and allowed(item,slot) then
    if row.direction=="gain" and (row.open~="guard" or not base.gear[slot]) then kind="gain"
    elseif S.path.useful(row,slot) then kind="trade" end
   end
   local up,down=S.path.balance(row.list)
   local gap=up-down
   if kind and (not best or kind=="gain" and best.kind=="trade" or kind==best.kind and gap>best.gap) then
    best={kind=kind,row=row,slot=slot,gap=gap,list=row.list,plain=row.plain}
   end
   pause()
  end
 end
 return best
end
-- At level 60: only a finished comparison whose whole interval is above zero.
local function simulated(entry)
 local item=entry.item
 local v=V.of(item,item.result or S.auto and S.auto.cached(item.key))
 local row=v.rows[v.best or 1]
 if row and row.delta and row.direction=="gain" and not row.partial and row.settled then
  return {kind="gain",slot=row.slot,gap=row.delta,verdict=v,shown=row}
 end
end
-- Pure ordering. Newly wearable first, then gains, then the widest gap. A piece that another one
-- beats on every number in the same slot is left out. One piece for each place, two for the rings and the trinkets: the second list
-- has the ones that come after, only counted.
function R.order(found,dominates)
 local kept={}
 for i,a in ipairs(found) do
  local beaten=false
  for j,b in ipairs(found) do
   if i~=j and a.kind=="gain" and b.kind=="gain" and a.list and b.list and dominates(b,a) then beaten=true end
  end
  if not beaten then kept[#kept+1]=a end
 end
 table.sort(kept,function(a,b)
  if (a.new or false)~=(b.new or false) then return a.new or false end
  if a.kind~=b.kind then return a.kind=="gain" end
  if a.gap~=b.gap then return a.gap>b.gap end
  return a.key<b.key
 end)
 local first,others,held={},{},{}
 for _,e in ipairs(kept) do
  local place=e.slot==12 and 11 or e.slot==14 and 13 or e.slot
  held[place]=(held[place] or 0)+1
  local list=held[place]>((place==11 or place==13) and 2 or 1) and others or first
  list[#list+1]=e
 end
 return first,others
end
local function search(from,pause)
 local level=S.live.level
 local ignored=S.state and S.state.reminded or {}
 local facts=F.available()
 local base=L.baseline()
 local before=facts and F.total(base)
 local found={}
 for _,entry in ipairs(owned()) do
  local item=entry.item
  local required=F.required(item)
  if not ignored[item.key] and (required or 0)<=level then
   local best
   if facts then best=reading(entry,base,before,pause) else best=simulated(entry) end
   if best then
    best.new=from~=nil and required~=nil and required>from or nil
    -- A trade-off is worth an interruption only the day it becomes possible.
    if best.kind=="gain" or best.new then
     best.key,best.item,best.where,best.required=item.key,item,entry.where,required
     found[#found+1]=best
    end
   end
  end
  pause()
 end
 local first,others=R.order(found,S.quests.dominates)
 -- The fields drawn by a line of the quest window.
 for _,list in ipairs({first,others}) do for _,e in ipairs(list) do
  local item=e.item
  local v=e.verdict or V.of(item,{facts={level=level,rows={e.row}}})
  e.verdict,e.row=v,e.shown or v.rows[1]
  e.id,e.link,e.name,e.quality,e.usable=item.id,item.link,item.name,item.info.q,true
  -- The container is enough on the line, the exact place is on the tooltip.
  e.place=item.origin and item.origin:match("^(.-)   ·") or item.origin or ""
  if e.where=="bank" and not e.place:find("^"..T("remind.bank")) then e.place=T("remind.bank") end
  e.kind="read"
 end end
 return first,others
end
-- Never over the five steps of the first opening (Tour.lua).
local function visible()
 local touring=S.tour and S.tour.step and S.frame and S.frame:IsShown()
 return R.active and #R.rows+#R.lines>0 and (wanted() or R.asked) and not combat() and not touring and not (R.aside and S.frame and S.frame:IsShown())
end
-- What a level brought, told by nobody yet: the level, or nil.
function R.news() return R.active and not R.asked and not wanted() and #R.rows+#R.lines>0 and not combat() and (R.to or S.live and S.live.level) or nil end
function R.read() R.asked=true;R.aside=nil;R.draw();S.Draw() end
function R.draw() if S.paintReminder then S.paintReminder(visible() and R.rows or nil) end end
function R.counts()
 local new=0
 for _,list in ipairs({R.rows,R.others}) do for _,e in ipairs(list) do if e.new then new=new+1 end end end
 return #R.rows+#R.others,new
end
local function finish(rows,others,mode)
 R.rows,R.others=rows,others
 -- A card that came by itself carries the button that stops it.
 if mode=="level" then R.came,R.asked=true,nil elseif mode=="ask" then R.came,R.asked=nil,true end
 local total,new=R.counts()
 if mode=="login" then
  if total>0 then say(T(total>1 and "remind.logins" or "remind.login",total)) end
  return
 end
 local H=S.companion
 if mode=="level" then
  -- Old pieces only follow a new one. Without anything new the level stays silent.
  if new==0 then R.rows,R.others={},{} end
  local from,to,token=R.from,S.live.level,{}
  R.to,R.token,R.lines=to,token,{}
  H.lines(from,to,function(lines)
   if R.token~=token then return end
   R.lines=lines
   R.active=#R.rows+#lines>0 or nil
   R.draw()
   if R.news() and S.frame and S.frame:IsShown() then S.Draw() end
  end)
  return
 end
 R.lines=H.refresh(R.lines,R.from or S.live.level,R.to or S.live.level)
 if mode=="ask" then R.active=total+#R.lines>0;if not R.active then say(T("remind.nothing")) end
 else
  if R.bare then R.rows,R.others={},{} end
  if #R.rows+#R.lines==0 then R.active=nil end
 end
 R.draw()
end
-- A point placed or a destination chosen while the card is open.
function R.update()
 if not R.active or combat() or not S.live or S.stale then return end
 R.lines=S.companion.refresh(R.lines,R.from or S.live.level,R.to or S.live.level)
 if #R.rows+#R.lines==0 then R.active=nil end
 R.draw()
end
function R.run(mode,from)
 if combat() or not S.live or S.stale then return false end
 if mode~="ask" or from then R.from=from end
 -- A card without any piece stays without the forgotten ones.
 R.bare=mode=="refresh" and #R.rows==0
 L.scanBags()
 local deadline,checks=clock()+(DeltaSimDB.budget or 5),0
 local function pause() checks=checks+1;if checks%8==0 and clock()>=deadline then coroutine.yield() end end
 local job=coroutine.create(function() return search(from,pause) end)
 worker:SetScript("OnUpdate",function(self)
  if combat() then self:SetScript("OnUpdate",nil);R.again={mode,from};return end
  deadline=clock()+(DeltaSimDB.budget or 5)
  local ok,rows,others=coroutine.resume(job)
  if not ok then self:SetScript("OnUpdate",nil);R.error=rows;return end
  if rows then self:SetScript("OnUpdate",nil);finish(rows,others,mode) end
 end)
 return true
end
-- Wait for the end of the fight, for the new reading of the character, and leave the level
-- animation of the game alone for a moment.
local function tick(self,dt)
 local due=R.due
 if not due or combat() then self:SetScript("OnUpdate",nil);return end
 -- Without the automatic comparisons, nothing else may have read the character yet.
 if not S.live and not S.read() then self:SetScript("OnUpdate",nil);return end
 if S.stale or S.live.level<due.to then return end
 due.wait=due.wait-dt
 if due.wait>0 then return end
 -- At level 60 the simulations of the bags come first. Auto.lua calls back when they are done.
 if not F.available() and DeltaSimDB.lootAuto then
  self:SetScript("OnUpdate",nil);due.idle=true
  -- They can already be finished when the bags hold almost nothing.
  if S.auto and S.auto.done>=S.auto.total then R.idle() end
  return
 end
 R.due=nil;self:SetScript("OnUpdate",nil)
 R.run("level",due.from)
end
-- Every comparison of the bags is finished.
function R.idle()
 if not S.live or combat() then return end
 local due=R.due
 if due and due.idle and S.live.level>=60 then R.due=nil;R.greeted=true;R.run("level",due.from)
 elseif R.refresh and R.active then R.refresh=nil;R.run("refresh",R.from)
 elseif not due and not R.greeted then R.greeted=true;if wanted() then R.run("login") end end
end
function R.close() R.active,R.aside,R.asked=nil,nil,nil;R.draw() end
-- A line that opens the window: the card would hide the character on which the page shows what changes. It steps aside, and
-- comes back when the window closes, for its other lines.
function R.follow(line)
 if line.run then line.run() end
 R.aside=S.frame and S.frame:IsShown() or nil
 R.draw()
end
function R.back() if R.aside then R.aside=nil;R.draw() end end
-- The small button of the card. The settings page brings it back.
function R.silence() DeltaSimDB.reminders=false;R.active=nil;say(T("card.offSaid"));R.draw() end
function R.refuse(line)
 if line.refuse then line.refuse() end
 for j=#R.lines,1,-1 do if R.lines[j]==line then table.remove(R.lines,j) end end
 if #R.rows+#R.lines==0 then R.active=nil end
 R.draw()
end
function R.ignore(e)
 if not S.state then return end
 S.state.reminded=S.state.reminded or {}
 S.state.reminded[e.key]=true
 for j=#R.rows,1,-1 do if R.rows[j].key==e.key then table.remove(R.rows,j) end end
 -- The next one of this place takes the line.
 for j,o in ipairs(R.others) do if o.slot==e.slot then R.rows[#R.rows+1]=table.remove(R.others,j);break end end
 if #R.rows+#R.lines==0 then R.active=nil end
 R.draw()
end
function R.open(e)
 if combat() then return end
 if e.where=="bank" and not L.bankOpen then L.record(e.item,e.item.origin or T("remind.bank"));L.open(2,nil,e.item)
 else L.open(e.where=="bank" and 3 or 1,nil,e.item) end
 R.aside=S.frame and S.frame:IsShown() or nil
 R.draw()
end
function R.command(arg)
 if arg=="on" or arg=="off" then
  DeltaSimDB.reminders=arg=="on"
  if arg=="off" then R.active,R.asked=nil,nil end
  say(T(wanted() and "remind.on" or "remind.off"));R.draw()
  return
 end
 if (arg=="tout" or arg=="all") and S.state then S.state.reminded,S.state.refused=nil,nil end
 if not F.available() then
  -- Level 60 answers come from the automatic comparisons. Without them, silence would read as "nothing".
  if not DeltaSimDB.lootAuto then say(T("remind.needAuto"));return end
  if S.auto.total>S.auto.done then say(T("remind.busy"));return end
 end
 R.run("ask",R.from)
end
-- The worn equipment changed: the open list must not keep a piece that is now worn.
function R.invalidate()
 if R.active and not combat() and S.live and not S.stale then R.refresh=true;frame:SetScript("OnUpdate",function(self)
  if R.due then self:SetScript("OnUpdate",tick);return end
  if S.stale or combat() then return end
  self:SetScript("OnUpdate",nil);R.refresh=nil
  -- At level 60 the new comparisons have to finish first.
  if F.available() then R.run("refresh",R.from) else R.refresh=true end
 end) end
end
for _,event in ipairs({"PLAYER_LEVEL_UP","PLAYER_REGEN_DISABLED","PLAYER_REGEN_ENABLED"}) do frame:RegisterEvent(event) end
-- A visit to the trainer with the card open: what was just learned leaves it.
pcall(frame.RegisterEvent,frame,"LEARNED_SPELL_IN_SKILL_LINE")
frame:SetScript("OnEvent",function(self,event,level)
 if not S.supported() or not DeltaSimDB then return end
 if event=="LEARNED_SPELL_IN_SKILL_LINE" then R.update();return end
 if event=="PLAYER_LEVEL_UP" then
  if type(level)~="number" or issecretvalue and issecretvalue(level) then return end
  -- Several levels can arrive before the end of one fight.
  -- A card still open was not read yet: it covers its levels too.
  local from=R.due and R.due.from or R.active and R.came and R.from or level-1
  R.due={from=math.min(from,level-1),to=level,wait=2}
  if not combat() then self:SetScript("OnUpdate",tick) end
 elseif event=="PLAYER_REGEN_DISABLED" then R.draw()
 else
  if R.due then self:SetScript("OnUpdate",tick) end
  if R.again then local mode,from=unpack(R.again,1,2);R.again=nil;R.run(mode,from) end
  R.draw()
 end
end)
