-- Background comparisons use the same profiles, simulator and paired samples as Sacs & butin.
local S,L=DeltaSim,DeltaSim.loot
local I,M=DeltaSim.insights,DeltaSimProfiles
local A={total=0,done=0}
S.auto=A
-- The version, also shown in the windows. An addon update forgets the memorized comparisons.
A.build="0.48.0"
local frame=CreateFrame("Frame")
local update
local cache,groups,queue,extra={},{},{},{}
local watching={}
local asked={}
local job,focus,dirty,scan,scanDelay,delay,context
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function enabled() return A.started and DeltaSimDB and DeltaSimDB.lootAuto end
-- calm: the pieces have their answer of today. What is left are fights for the level to come.
local awake,calm=false,false
-- What cannot wait for the end of a fight: the piece under the mouse, then those put to the dice, that have a few minutes at most.
local function pressing()
 if not enabled() or not S.live or S.stale then return end
 if focus then return focus.item end
 for _,r in ipairs(L.rolls) do if r.item and not cache[r.item.key] then return r.item end end
end
local function wake()
 if not combat() or pressing() then if not awake then calm=false end;awake=true;frame:SetScript("OnUpdate",update) end
end
function A.press() if combat() then wake() end end
-- From level 50 on, the same pieces also fight as if the character were level 60 (Companion.lua).
local needsPrecision
-- Something to compute for that level: a first answer, or more fights for the piece under the mouse.
local function ahead(item,close)
 local H=S.companion
 if not H then return false end
 local r=H.value(item)
 return H.missing(item) or close and r and needsPrecision(r) or false
end
local function sleep() awake=false;frame:SetScript("OnUpdate",nil) end
-- Is the answer of level 60 on its way for this piece?
function A.reads(item)
 if not A.started or not DeltaSimDB.lootAuto then return false end
 local r=S.companion.value(item)
 return ahead(item) or r and A.further(r)~=nil or false
end
-- Nothing left to compare in the background.
function A.idle() return not awake or calm end
-- A first idea for the pieces that wait for their fights: {[key]={[slot]={delta, margin}}}. The steps behind it are
-- those of the goals (Estimate.lua). It is for the pages alone: no sign, no reminder, no verdict comes from it.
local guesses,gauge,vague={},nil,false
local lacking,aims={},{} -- the steps that wait for who asks what a statistic is worth: how often each was asked for, and for how many fights
function A.guess(item) return enabled() and not cache[item.key] and guesses[item.key] or nil end
local function clock() return debugprofilestop and debugprofilestop() or GetTime()*1000 end
local function shown() return S.frame and S.frame:IsShown() and true or false end
local function redraw()
 if S.bags then S.bags.refresh() end
 if S.tracker then S.tracker.draw() end
 if S.frame and S.frame:IsShown() and S.essential and S.essential.watching() then S.Draw() end
end
-- An answer without a fight takes an instant: the bags have thirty of them at once. They are drawn four times a second, and with the
-- last one.
local painted=0
local function drawAnswer()
 for _,v in ipairs(queue) do if not cache[v.key] then
  if math.abs(clock()-painted)<250 then return end
  break
 end end
 painted=clock();redraw()
end
function A.cached(key) return enabled() and cache[key] or nil end
function A.collect()
 if enabled() then dirty=true;calm=false;wake() end
end
-- The engine has one random stream. A foreground action always takes precedence.
-- A cancelled iteration is discarded and starts again from its own seed.
function A.preempt()
 if job or gauge then job,gauge=nil,nil;A.collect() end
end
local function usable(v)
 return not (issecretvalue and issecretvalue(v))
end
local function allowed(t)
 return (t==GameTooltip or t==ItemRefTooltip or t==AtlasLootTooltip) and not (t.IsForbidden and t:IsForbidden())
end
-- What the player looks at can use what he allows: the window, or the bags that wait for their signs. Under a tooltip, never more than
-- the normal share. The rest of the time the work stays gentle, as during a fight.
function A.pace()
 if combat() then return 2 end
 if S.auction and S.auction.busy() then return DeltaSimDB.budget end
 if shown() or S.bags and S.bags.open() then return DeltaSimDB.budget end
 for t in pairs(watching) do if allowed(t) and t:IsShown() then return math.min(5,DeltaSimDB.budget) end end
 return 2
end
local function itemLink(t,data,info)
 if data and not usable(data.id) then return end
 if t.GetItem then
  local ok,title,link=pcall(t.GetItem,t)
  if ok and usable(link) and link then return link,title end
 end
 if data and usable(data.hyperlink) and data.hyperlink then return data.hyperlink end
 if data and usable(data.guid) and data.guid and C_Item and C_Item.GetItemLinkByGUID then
  local link=C_Item.GetItemLinkByGUID(data.guid)
  if usable(link) and link then return link end
 end
 -- The client can expose the source a little earlier than the final hyperlink.
 local args=info and info.getterArgs
 if not args or not usable(args[1]) or not usable(args[2]) then return end
 local k=info.getterName
 if k=="GetBagItem" and C_Container and C_Container.GetContainerItemLink then
  return C_Container.GetContainerItemLink(args[1],args[2])
 elseif k=="GetLootRollItem" and GetLootRollItemLink then return GetLootRollItemLink(args[1])
 elseif k=="GetLootItem" and GetLootSlotLink then return GetLootSlotLink(args[1])
 elseif k=="GetQuestItem" and GetQuestItemLink then return GetQuestItemLink(args[1],args[2])
 elseif k=="GetQuestLogItem" and GetQuestLogItemLink then return GetQuestLogItemLink(args[1],args[2],args[3])
 elseif k=="GetHyperlink" then return args[1] end
end
-- Keep bag scans short. Spend extra iterations only while a noisy result
-- actually stays on screen, without hiding the 60-fight result in the meantime.
-- Sixty fights can name the wrong slot of a trinket or a ring, and show a number that is too
-- low for the right one. A gap within both margins, wide enough to be read, asks for more fights.
local function slotUnclear(r)
 local a,b=r.rows[1],r.rows[2]
 if not (a and b and a.delta and b.delta and a.margin and b.margin) then return false end
 local margin=math.sqrt(a.margin^2+b.margin^2)
 return margin>3*S.grain and math.abs(a.delta-b.delta)<=margin
end
-- Twenty-four fights are an answer when nothing can turn it round: the best place is known and gains half more than its margin, or each
-- of them loses as much. The bags stop there. The number itself goes on to sixty fights under the mouse.
local function clear(r)
 if r.best.delta>1.5*r.best.margin then return not slotUnclear(r) end
 for _,row in ipairs(r.rows) do if row.delta and row.delta>=-1.5*row.margin then return false end end
 return true
end
function needsPrecision(r)
 if not r or r.preview or r.interrupted or r.final or not r.best then return false end
 if r.n==24 then return 60 end
 if r.n==200 then
  if slotUnclear(r) then return 600 end
  for _,row in ipairs(r.rows) do
   if row.margin and row.margin>.5*S.grain and math.abs(row.delta)<=row.margin then return 600 end
  end
  return false
 end
 if r.n~=60 then return false end
 if slotUnclear(r) then return 200 end
 for _,row in ipairs(r.rows) do
  if row.apart or row.margin and row.margin>1.5*S.grain and math.abs(row.delta)<1.5*row.margin then return 200 end
 end
 return false
end
-- Two lines, and a small one under the first tooltips. The role they answer for, fifteen times for each role of a character: the
-- same piece is not worth the same to a healer. How to see the rest, until Shift was pressed on one of them. Then, for who never
-- opened the window (the tour still waits), that there is one.
local HINTS=15
-- Who changes his role by hand keeps no outfit in the game, or does not know that each one would have its line (Wardrobe.lua).
-- Told on eight pieces, counted once each: the line stays while the answer of the same piece is drawn again.
local OUTFITS,tallied=8,nil
local function lonely(key)
 local d=DeltaSimDB
 if S.roles.why~="chosen" or not S.wardrobe.none() or tallied~=key and (d.outfits or 0)>=OUTFITS then return false end
 if tallied~=key then tallied,d.outfits=key,(d.outfits or 0)+1 end
 return true
end
local function told()
 local now,s=S.roles.now,S.state
 if not now or not s then return end
 if type(s.told)~="table" or s.told.role~=now.key then s.told={role=now.key,n=0} end
 return s.told,now
end
-- The game fills a tooltip again five times a second under a mouse that rests: one piece counts once, and keeps its line until another.
local counted={}
-- The unit of a role speaks for it: nobody else reads "% survie". Its name is only missing there when the talents say another one.
local function spoken(role)
 if S.measure==nil then return false end
 local base,why=S.roles.base()
 return role==base and why~="first"
end
local function hint(whole,key)
 local d,words=DeltaSimDB,{}
 local t,role=told()
 local mine=counted.key==key and counted.role==(role and role.key) and counted or {}
 local first=S.roles.why=="first"
 -- From the tenth level on, a role that no talent names is a doubt: it is said as long as it lasts.
 if t and not spoken(role) and (t.n-(mine.told or 0)<HINTS or first and S.live and (S.live.level or 0)>=10) then words[1]=S.text(first and "tip.roleFirst" or "tip.role",role.name) end
 local n=(d.hinted or 0)-(mine.hinted or 0)
 if whole then n=2*HINTS end
 if n<HINTS then words[#words+1]=S.text("tip.shift") elseif n<2*HINTS and d.tour then words[#words+1]=S.text("tip.window") end
 return words[1] and "|cff"..S.native.dim..table.concat(words,"   ·   ").."|r"
end
local function hinted(key)
 local d,t,role=DeltaSimDB,told()
 if role and spoken(role) then t=nil end
 role=role and role.key
 if counted.key==key and counted.role==role then return end
 counted={key=key,role=role}
 if (d.hinted or 0)<(d.tour and 2 or 1)*HINTS then d.hinted,counted.hinted=(d.hinted or 0)+1,1 end
 if t and t.n<HINTS then t.n,counted.told=t.n+1,1 end
end
-- Does he read the whole of it?
local function deep() local d=DeltaSimDB;return d.detailed or IsShiftKeyDown and IsShiftKeyDown() or d.tips end
-- wide: the width of what is written. room: the one of the tooltip, for a rule and a bar that go from side to side.
local function paintText(v,r,room)
 local d,whole=DeltaSimDB,deep()
 local verdict=S.verdict.of(v,r)
 local lines,at,wide=S.verdict.lines(v,verdict,whole,nil,room)
 local known=verdict.rows[1] and (verdict.rows[1].delta or verdict.rows[1].facts)
 if known and whole==true then
  -- Everything was read, the role too.
  local t=told()
  if t then t.n=HINTS end
  if not d.detailed then d.hinted=math.max(d.hinted or 0,HINTS) end
  counted.told,counted.hinted=nil,nil
 elseif known then
  -- Under the bar that it speaks of, above the lines of the other outfits.
  local text=hint(whole,v.key)
  if text then table.insert(lines,at or #lines+1,text) end
  if lonely(v.key) then lines[#lines+1]="|cff"..S.native.dim..S.text("tip.outfits").."|r" end
 end
 return lines,wide
end
local function lineAt(t,n)
 if t.GetLeftLine then return t:GetLeftLine(n) end
 local name=t.GetName and t:GetName()
 return name and _G[name.."TextLeft"..n]
end
-- Never clear, re-anchor or reconstruct a tooltip owned by the game. Change only
-- our own lines, and only while they are still attached to the same item.
local function current(t,w)
 if not allowed(t) or not t:IsShown() or (t.GetOwner and t:GetOwner()~=w.owner) then return false end
 if t:NumLines()<(w.index[#w.texts] or 0) then return false end
 if w.data and t.GetPrimaryTooltipData and t:GetPrimaryTooltipData()~=w.data then
  local link=itemLink(t,t:GetPrimaryTooltipData(),t.GetPrimaryTooltipInfo and t:GetPrimaryTooltipInfo())
  if not usable(link) or link~=w.link then return false end
 end
 for j,text in ipairs(w.texts) do
  local line=lineAt(t,w.index[j])
  if not line or line~=w.lines[j] then return false end
  local old=line:GetText()
  if not usable(old) or (old or '')~=text then return false end
 end
 return true
end
-- Does somebody wait for an answer during a fight? A roll is open, or a piece is under the mouse: what its number lacks is measured (Beta.lua).
function A.waited()
 if not enabled() or not S.live or S.stale then return false end
 for _,r in ipairs(L.rolls) do if r.item then return true end end
 for t,w in pairs(watching) do local ok,yes=pcall(current,t,w);if ok and yes then return true end end
 return false
end
local function replace(t,w,r,clear)
 if not current(t,w) then watching[t]=nil;return end
 local texts,wide=paintText(w.item,r,w.room)
 w.wide,w.at=wide,nil
 -- Another addon may have added prices or inventory details below us.
 -- Append at the current end and only edit verified lines at their own indices.
 if not clear then
  for j=#w.lines+1,#texts do
   w.index[j]=t:NumLines()+1
   t:AddLine(texts[j],1,1,1,false)
   w.lines[j]=lineAt(t,w.index[j])
  end
 end
 for j=#texts,#w.lines+1,-1 do texts[j]=nil end
 for j,line in ipairs(w.lines) do
  texts[j]=not clear and texts[j] or ""
  line:SetText(texts[j])
 end
 w.texts=texts
 if t:IsShown() then t:Show() end
end
-- The lines of the game can be longer than ours. Its width is only known once it is on the screen: read once, never followed, or the
-- tooltip would grow with what is written in it.
-- A link of the chat leaves room for the cross that closes it (ItemRef.lua).
local BESIDE=21
local function fit(t,w)
 if combat() or watching[t]~=w or w.room or not t.GetWidth or not current(t,w) then return end
 local wide,pad=t:GetWidth(),t.GetPadding and t:GetPadding() or 0
 if not usable(wide) or type(wide)~="number" or not usable(pad) then return end
 wide=wide-BESIDE-(tonumber(pad) or 0)
 if wide<(w.wide or 0)+3 then return end
 w.room=math.floor(wide)
 local k=w.item.key
 replace(t,w,cache[k] or (job and not job.ahead and job.item.key==k and job.result.best and job.result),false)
end
local function notify(key,r,clear)
 if combat() and not (key and r) and not S.stale then return end
 for t,w in pairs(watching) do
  if not key or w.item.key==key then
   if not pcall(replace,t,w,r,clear) then watching[t]=nil end
  end
 end
end
function A.refresh()
 if not enabled() then return end
 for t,w in pairs(watching) do
  local k=w.item.key
  local r=cache[k] or (job and not job.ahead and job.item.key==k and job.result.best and job.result)
  if not pcall(replace,t,w,r,false) then watching[t]=nil end
 end
end
-- A tooltip on the screen that has no answer yet. The one of the mouse first, then a link of the chat, that the game never fills again.
local function attend()
 for t,w in pairs(watching) do
  if not cache[w.item.key] and (not focus or t==GameTooltip) then
   local ok,valid=pcall(current,t,w)
   if ok and valid then focus={item=w.item,t=t,delay=.08} end
  end
 end
end
-- One piece is read again, wherever it is shown (Beta.lua): its own fights are over.
function A.renew(key)
 if not enabled() or not cache[key] then return end
 cache[key]=nil
 for _,v in ipairs(groups[key] or {}) do v.result=nil end
 for t,w in pairs(watching) do if w.item.key==key then focus={item=w.item,t=t,delay=0} end end
 A.collect()
end
-- An equippable item that the catalog does not know is not worth zero. Say that it is unread, unless his class can never wear it.
local unread={}
local function unknown(t,link)
 local text=S.text("fact.unknown").."|r"
 text=S.verdict.sign.." |cff"..S.native.dim..text
 local last=unread[t]
 if last and last.link==link and t:NumLines()>=last.index and lineAt(t,last.index)==last.line and last.line:GetText()==text then return end
 local index=t:NumLines()+1
 t:AddLine(text,1,1,1,false)
 unread[t]={link=link,index=index,line=lineAt(t,index)}
end
local function onItem(t,data)
 local fighting=combat()
 if not allowed(t) or (not enabled() and not (S.state and S.state.wishes)) then return end
 local owner=t.GetOwner and t:GetOwner()
 if owner and owner.deltaSimButton then return end
 local info=t.GetProcessingTooltipInfo and t:GetProcessingTooltipInfo()
 if info and (info.append or info.excludeLines) then return end
 if info and info.getterName=="GetInventoryItem" then
  -- What he wears has no answer. What another player wears does (Blizzard_InspectUI).
  local unit,slot=info.getterArgs and info.getterArgs[1],info.getterArgs and info.getterArgs[2]
  if not usable(unit) or not usable(slot) or type(slot)~="number" or slot<=19 and unit=="player" then return end
 end
 local link,title=itemLink(t,data,info)
 if usable(link) and not link and data and usable(data.id) and type(data.id)=="number" and
    (t==AtlasLootTooltip or info and info.getterName=="GetItemByID") then link="item:"..data.id end
 if not usable(link) or type(link)~="string" then return end
 local v=L.parse(link,title)
 if fighting and not (v and enabled() and S.live and not S.stale) then return end
 if not v and enabled() and S.live and S.facts.available() and S.facts.equippable(link) and S.facts.taught(link)~=false then unknown(t,link) end
 if not v or (data and data.id and data.id~=v.id) then return end
 if info and info.getterName=="GetBagItem" and L.mine(v.key) then return end
 if not enabled() then
  if I.has(v.id) then t:AddLine("|cffffd27a"..S.text("wish.tip").."|r",1,1,1,false) end
  return
 end
 if v.info.suffix and not v.suffix then
  -- Some tooltip providers shorten GetItem(). Prefer a specific link from the
  -- same tooltip, keeping its original link for stale-tooltip checks.
  local function recover(other)
   if not usable(other) or type(other)~="string" or other==link then return end
   local full=L.parse(other)
   if full and full.id==v.id and full.suffix then v=full end
  end
  if data then recover(data.hyperlink) end
  if not v.suffix then recover(itemLink({},nil,info)) end
 end
 local prior=watching[t]
 if prior and prior.item.key==v.key and current(t,prior) then return end
 local r=cache[v.key] or (job and not job.ahead and job.item.key==v.key and job.result.best and job.result)
 local w={owner=owner,data=t.GetPrimaryTooltipData and t:GetPrimaryTooltipData() or data,item=v,link=link,lines={},index={}}
 -- Five times a second, the client empties the tooltip under a mouse that rests, and fills it again. The width that was read holds as
 -- long as the mouse is on the same piece, or the bar would shrink and grow each time.
 local same=prior and prior.item.key==v.key and prior.owner==owner
 if same then w.room=prior.room end
 -- Nor does it say another thing within a second: a new answer writes it by itself (notify).
 w.of,w.whole,w.version=r,deep(),S.version
 if same and prior.at and math.abs(GetTime()-prior.at)<1 and prior.of==r and prior.whole==w.whole and prior.version==w.version then w.texts,w.wide,w.at=prior.texts,prior.wide,prior.at
 else w.texts,w.wide=paintText(v,r,w.room);w.at=GetTime() end
 for j,text in ipairs(w.texts) do
  w.index[j]=t:NumLines()+1
  t:AddLine(text,1,1,1,false)
  w.lines[j]=lineAt(t,w.index[j])
 end
 watching[t]=w
 hinted(v.key)
 if not fighting and w.wide and not w.room and C_Timer and C_Timer.After then C_Timer.After(0,function() pcall(fit,t,w) end) end
 -- A fight gives a piece its first answer, and no more (skirmish).
 if not cache[v.key] or not fighting and (needsPrecision(cache[v.key]) or ahead(v,true)) then
  if not focus or focus.item.key~=v.key or focus.t~=t then focus={item=v,t=t,delay=.08} end
  wake()
 end
end
local function post(t,data)
 if t~=GameTooltip and t~=ItemRefTooltip and t~=AtlasLootTooltip then return end
 local ok,err=pcall(onItem,t,data)
 if not ok then A.lastTipError=err end
end
if TooltipDataProcessor and TooltipDataProcessor.AddTooltipPostCall and Enum and Enum.TooltipDataType then
 TooltipDataProcessor.AddTooltipPostCall(Enum.TooltipDataType.Item,post)
elseif GameTooltip and GameTooltip.HookScript then
 pcall(GameTooltip.HookScript,GameTooltip,"OnTooltipSetItem",post)
end

-- A change to a hypothetical item alone cannot change the worn reference.
local function inputs()
 local d=DeltaSimDB
 local base=L.baseline()
 -- What his weapon lacks is written on the sheet by the last profile made from it (Beta.lua), sometimes a level late: his level and his skills say it.
 base.lack=nil
 -- Before level 60, what weighs in an answer without being on the sheet: his own talents while the Workshop tries others, where they go, the
 -- second weapon that a trainer taught him.
 local facts=S.facts.available()
 return {build=A.build,comparisonVersion=3,class=S.class and S.class.key,profile=S.ep and S.ep.profile().key,role=S.roles and S.roles.now and S.roles.now.key,measure=S.measure,base=base,level=S.live.level,seed=S.seed,
  duration=d.duration,variation=d.durationVariation,
  target=DeltaSimProfiles.copy(d.target),rates=DeltaSimProfiles.copy(d.rates),skills=facts and S.facts.skills() or nil,
  learned=facts and S.live.talents or nil,strikes=facts and S.path.strikes() or nil,dagger=facts and S.path.dagger() or nil,dual=facts and S.facts.dual() or nil,
  company=facts and (S.facts.company(S.live) or {}).id or nil,fights=S.beta.on() and S.beta.stamp or nil,answer=S.beta.answer()}
end
A.inputs=inputs
-- Persist only compact completed comparisons. Never persist frames, profiles with
-- callbacks or a pointer to a row a second time. Validate every simulation input.
local function saveMemo()
 if S.ep or not enabled() or not S.state or not context or not A.keep() then return end
 local memo={context=M.copy(context),rows={}}
 local count=0
 local function save(k)
  local r=cache[k]
  if count>=96 or memo.rows[k] or not r or not r.best or r.preview or r.interrupted or #r.notes>0 then return end
  local copy=M.copy(r)
  for j,row in ipairs(r.rows) do if r.best==row then copy.best=j end end
  memo.rows[k]=copy;count=count+1
 end
 for _,v in ipairs(queue) do save(v.key) end
 for j=#extra,1,-1 do save(extra[j]) end
 S.state.lootMemo=memo
end
local function restoreMemo()
 local memo=S.state and S.state.lootMemo
 if S.state then S.state.lootMemo=nil end
 if not memo or type(memo.context)~="table" or type(memo.rows)~="table" or not memo.context.seed then return end
 local seen=inputs()
 seen.seed=seen.seed or memo.context.seed
 if not S.same(seen,memo.context) then return end
 S.seed=seen.seed
 for k,r in pairs(memo.rows) do
  if type(r)=="table" and r.rows and r.rows[r.best] and r.n and r.n>=24 then
   r.best=r.rows[r.best];cache[k]=r
   if #extra<64 then extra[#extra+1]=k;extra[k]=true end
  end
 end
end
function A.keep()
 return enabled() and context and S.live and S.sheet and not S.stale and S.same(context,inputs())
end
local function rebuild()
 if not context then restoreMemo() end
 if S.companion then S.companion.sync() end
 context=inputs()
 dirty=nil
 queue={};groups={};A.done=0
 local function add(v)
  local k=v.key
  if not groups[k] then
   groups[k]={}
   queue[#queue+1]=v
   if cache[k] then A.done=A.done+1 end
  end
  local list=groups[k]
  list[#list+1]=v
  if cache[k] and S.comparing~=v then v.result=cache[k] end
 end
 for _,roll in ipairs(L.rolls) do if roll.item then add(roll.item) end end
 for _,list in ipairs({L.recent,L.bags,L.bank}) do for _,v in ipairs(list) do add(v) end end
 A.total=#queue
 -- Retain the current inventory plus a small history for other links.
 for k in pairs(cache) do
  if not groups[k] and not extra[k] then cache[k]=nil end
 end
 if S.companion then S.companion.prune(function(k) return groups[k] or extra[k] end) end
 if job and not groups[job.item.key] and not (focus and focus.item.key==job.item.key) then job=nil end
 vague=false
 for _,v in ipairs(queue) do if not cache[v.key] and not guesses[v.key] then vague=true;break end end
 redraw()
end
-- What one statistic is worth is asked under the mouse, for a piece that is not in the bags (Shares.lua): its few steps are measured like theirs.
-- wanted: he asked for it himself, with the box of the auction house (Auction.lua): the comparisons that go alone may be off.
-- few: so many fights are enough for a first idea.
function A.weigh(steps,wanted,few)
 if not (enabled() or wanted and A.started) then return end
 for _,s in ipairs(steps) do
  lacking[s]=(lacking[s] or 0)+1
  aims[s]=math.max(aims[s] or 0,few or s.rare and 600 or 200)
 end
 vague=true;wake()
end
-- Reads the waiting pieces as differences with the worn equipment, then measures what is not known of them yet.
local function estimate()
 local Q,base=S.guess,L.baseline()
 local ref=S.engine and not S.ep and S.live.level==60 and not S.facts.available() and M.build(base,DeltaSimDB) or nil
 if not ref or ref.error or base.needsTalents and not next(base.talents) then return end
 local model,list,only=Q.model(ref),{},{}
 local function rest(force) if force or clock()>=gauge.deadline then coroutine.yield() end end
 for _,v in ipairs(queue) do
  if not cache[v.key] and not (v.info.suffix and not v.suffix) then
   for _,slot in ipairs(v.slots) do
    local p=L.replacement(base,v,slot)
    if p then
     local terms,blind=Q.read(model,p)
     if not blind then
      list[#list+1]={key=v.key,slot=slot,terms=terms}
      for _,t in ipairs(terms) do only[t.step]=true end
     end
    end
    rest()
   end
  end
 end
 local function fights(jobs,n,kept)
  local advance=S.makeSeries(jobs,n,nil,nil,nil,nil,kept)
  while true do
   local ok,res=advance(math.max(.5,gauge.deadline-clock()))
   if not ok then error(res,0) end
   if res then return end
   rest(true)
  end
 end
 -- A step asked for before a change of outfit belongs to the profile of that outfit: measured with this one, it would spoil it for good.
 local function ours(s) return model.steps[s.name]==s end
 for s in pairs(lacking) do if ours(s) then if aims[s]>30 then only[s]=true end else lacking[s],aims[s]=nil,nil end end
 local first=Q.first()
 while true do
  for _,one in ipairs(list) do
   local value=Q.value(model,one.terms)
   if value then guesses[one.key]=guesses[one.key] or {};guesses[one.key][one.slot]={delta=value.delta,margin=value.margin} end
  end
  local step,n=Q.next(model,first,first,nil,only)
  if not step then break end
  Q.measure(model,step,n,fights)
  if math.abs(clock()-(gauge.drawn or 0))>=250 then gauge.drawn=clock();redraw() end
  rest()
 end
 local some=next(lacking)
 -- First ideas before the rest, then the one that the most pieces wait for (Auction.lua).
 while next(lacking) do
  local s,most
  for one,times in pairs(lacking) do
   local rank=times-1000*(aims[one] or 0)
   if not s or rank>most or rank==most and one.name<s.name then s,most=one,rank end
  end
  local n=aims[s] or 200
  if ours(s) and s.n<n then Q.measure(model,s,n,fights) end
  if (aims[s] or 0)<=n then lacking[s],aims[s]=nil,nil end
  rest()
 end
 -- The client fills the tooltip of the mouse again, never a link of the chat.
 if some then A.refresh() end
end
function A.publish(item,r)
 if S.bags then S.bags.refresh() end
 if not enabled() then return end
 if context and not context.seed then context.seed=S.seed end
 local k=item.key
 local previous=cache[k]
 if previous and (previous.n or 0)>(r.n or 0) then return end
 if not r.preview and not r.interrupted and (not r.n or r.n>=60 or r.fast) then
  if groups[k] then
   if not previous then A.done=A.done+1 end
   for _,v in ipairs(groups[k]) do if S.comparing~=v then v.result=r end end
  elseif not extra[k] then
   if #extra>=64 then
    local old=table.remove(extra,1)
    extra[old]=nil
    if not groups[old] then cache[old]=nil end
   end
   extra[#extra+1]=k;extra[k]=true
  end
  cache[k]=r
 end
 notify(k,r)
end
-- The answer for level 60 joins the one of today. It never replaces it. basis is the memory it was
-- made for: another destination or another fight has a new one, and an old series has no place there.
local function foresee(v,r,basis)
 if basis==S.companion.memory() then S.companion.keep(v,r) end
 notify(v.key,cache[v.key])
 L.draw()
end
local function start(v,refine,later)
 if later then
  local r,jobs=S.companion.plan(v)
  local basis=S.companion.memory()
  if not jobs or #jobs==1 then foresee(v,r,basis);redraw();return end
  if refine then job={item=v,result=r,n=refine,ahead=basis,advance=S.makeSeries(jobs,refine,S.companion.value(v).n,nil,true)}
  else job={item=v,result=r,profiles=jobs,n=24,ahead=basis,advance=S.makeSeries(jobs,24,12)} end
  return
 end
 local r,jobs=L.plan(v)
 if S.ep and jobs then S.ep.scoreLoot(r,jobs);jobs=nil end
 if not jobs or #jobs==1 then
  A.publish(v,r)
  if groups[v.key] then drawAnswer() else redraw() end
  return
 end
 local function preview(results,n)
  L.score(r,results,n,60)
  notify(v.key,r)
 end
 if refine then
  job={item=v,result=r,n=refine,advance=S.makeSeries(jobs,refine,cache[v.key].n,nil,true)}
 else
  job={item=v,result=r,profiles=jobs,n=24,advance=S.makeSeries(jobs,24,12,preview)}
 end
end
-- The same rule for a window that stays open by itself. It stops earlier than a tooltip, which
-- only works while the player keeps pointing at the item.
local LIMIT=600
function A.further(r)
 local n=needsPrecision(r)
 if n then n=math.min(n,LIMIT);if r.n<n then return n end end
end
-- One comparison that another window keeps on screen. It runs in the background, after a
-- tooltip and before the bags, and the finished answer stays readable meanwhile.
-- owner is "roll" or "quest". A roll has a time limit: it goes first when both are open.
function A.improve(owner,item,n)
 if not item then asked[owner]=nil;return end
 if not enabled() then return false end
 if not cache[item.key] then
  local r=item.result
  if not r or r.preview or r.interrupted or not r.best then return false end
  A.publish(item,r)
  if not cache[item.key] then return false end
 end
 asked[owner]={item=item,n=n};wake()
 return true
end
local function wantedNow()
 for _,owner in ipairs({"roll","quest"}) do
  local v=asked[owner]
  if v and (cache[v.item.key] or {n=0}).n>=v.n then asked[owner]=nil;v=nil end
  if v then return v,owner end
 end
end
function A.improving(key)
 local v=enabled() and wantedNow()
 return v and v.item.key==key or false
end
-- The most precise finished answer for this item. The entry keeps it.
function A.latest(item)
 local r=item.result
 local better=r and r.best and not r.preview and A.cached(item.key)
 if better and not better.preview and (better.n or 0)>(r.n or 0) then item.result=better;return better,true end
 return r,false
end
function A.focused() return enabled() and focus~=nil end
-- Pieces of the bags still wait for their estimate, a matter of an instant.
function A.guessing() return enabled() and awake and (vague or dirty) or false end
local play
local function work(dt)
 local planner=S.planner
 local goals=S.goals
 local bench=S.bench
 if S.engaged() or planner.running and not (planner.yielded and focus) or goals and (goals.holding or goals.urgent() and not focus) or S.worth.holding or S.worth.urgent and not focus or bench and (bench.holding or bench.awake and not focus) then return end
 -- The goals just drew the page: what the bags bring has the next frame.
 if goals and goals.fresh then goals.fresh=nil;return end
 if not S.live or S.stale then
  if not S.read() then sleep() end
  return
 end
 if delay then delay=delay-dt;if delay>0 then return end;delay=nil end
 if dirty then rebuild() end
 if focus then
  local w=watching[focus.t]
  local ok,valid=false,false
  if w then ok,valid=pcall(current,focus.t,w) end
  local saved=cache[focus.item.key]
  if not w or not ok or not valid or w.item.key~=focus.item.key or (saved and not needsPrecision(saved) and not ahead(focus.item,true)) then focus=nil;attend()
  else
   local r=saved and S.companion and S.companion.value(focus.item) or saved
   if r and focus.refine~=needsPrecision(r) then
    focus.refine=needsPrecision(r);focus.delay=r.n==200 and 1.5 or r.n==60 and .65 or .2
   end
   focus.delay=focus.delay-dt
   if focus.delay>0 then return end
   if job and job.item.key~=focus.item.key then job=nil end
  end
 end
 if planner.running and not focus then job=nil;return end
 if job and job.ahead and job.ahead~=S.companion.memory() then job=nil end
 -- Below level 60 an answer takes no fight: it never waits behind those of the level to come.
 if job and job.ahead and not focus then
  for _,candidate in ipairs(queue) do if not cache[candidate.key] then start(candidate);return end end
 end
 local wanted,owner
 if not focus then wanted,owner=wantedNow() end
 if job and job.n>60 and (not focus or not focus.refine) and not (wanted and wanted.item.key==job.item.key and wanted.n==job.n) and not (job.asked and S.quests.active) then job=nil end
 if wanted and job and job.item.key~=wanted.item.key then job=nil end
 -- Every waiting piece has its estimate before the first of them fights.
 if vague and not job and not focus and not wanted then
  gauge=gauge or {co=coroutine.create(estimate)}
  gauge.deadline=clock()+A.pace()
  local ok,why=coroutine.resume(gauge.co)
  if not ok then A.lastGuessError=tostring(why) end
  if gauge and (not ok or coroutine.status(gauge.co)=="dead") then gauge,vague=nil,false;redraw() end
  return
 end
 -- A tooltip takes the engine: what was measured stays, the rest is asked again after it.
 gauge=nil
 if not job then
  local v=focus and focus.item or wanted and wanted.item
  local later=focus and cache[v.key] and ahead(v,true) or false
  if not v then
   for _,candidate in ipairs(queue) do if not cache[candidate.key] then v=candidate;break end end
  end
  if not v and not scan and not scanDelay and not calm then
   calm=true
   if S.reminders then S.reminders.idle() end
   -- The answer to that call can ask for another reading of the bags.
   if dirty then return end
  end
  local more
  if not v and S.companion then v,more=S.companion.next(queue);later=v~=nil end
  if not v then
   if not scan and not scanDelay then sleep() end
   return
  end
  if wanted and not cache[v.key] then asked[owner]=nil;return end
  start(v,focus and focus.refine or wanted and wanted.n or more,later)
  if job and more then job.asked=true end
  if not job then return end
 end
 play((focus or wanted) and math.min(5,DeltaSimDB.budget) or A.pace())
end
-- The comparison goes on for so many milliseconds. Over, everybody has its answer.
function play(budget)
 local ok,res=job.advance(budget)
 if not ok then
  A.lastError=res
  if job.n>60 then
   -- Keep the finished answer, and do not start the same failure again.
   local saved=job.ahead and S.companion.value(job.item) or cache[job.item.key]
   if saved then saved.final=true end
   job=nil;focus=nil;asked={};return
  end
  job.result={rows={},notes={},error=S.text("reason.engine"),code="engine"}
 elseif not res then return
 else
  L.score(job.result,res,job.n,job.n)
  -- The same end on both sides, and something separates both: too few fights to have seen it (Estimate.lua).
  for _,row in ipairs(job.profiles and job.result.rows or {}) do
   if row.index and row.delta==0 and row.margin==0 then row.apart=not S.guess.alike(job.profiles[1],job.profiles[row.index]) or nil end
  end
  if job.n==24 then
   local r=job.result
   if clear(r) then r.fast=true
   else
    job.n=60;job.advance=S.makeSeries(job.profiles,60,24,nil,true)
    r.preview=true;if not job.ahead then notify(job.item.key,r) end
    return
   end
  end
 end
 if job.ahead then foresee(job.item,job.result,job.ahead) else A.publish(job.item,job.result) end
 job=nil
 redraw()
end
-- During a fight: the first answer of what cannot wait, the same as after it, and nothing else. Below level 60 it takes a millisecond, once. At
-- level 60 its fights take two of each image. Who held the engine has let it go when the fight began.
local function skirmish(dt)
 local v=pressing()
 if not v then sleep();return end
 if S.engaged() or S.planner.running or S.goals.holding or S.worth.holding or S.bench.holding or S.beta.holding then return end
 if focus then
  local w=watching[focus.t]
  local ok,valid=false,false
  if w then ok,valid=pcall(current,focus.t,w) end
  if not ok or not valid or w.item.key~=v.key or cache[v.key] then focus=nil;attend();return end
  focus.delay=focus.delay-dt
  if focus.delay>0 then return end
 end
 if job and (job.item.key~=v.key or job.ahead) then job=nil end
 if not job then start(v) end
 if job then play(A.pace()) end
 -- The bags are not read before the end: the roll takes its answer from here.
 if cache[v.key] then for _,r in ipairs(L.rolls) do if r.item and r.item.key==v.key then r.item.result=cache[v.key] end end end
end
local function requestScan(afterLoad)
 if not enabled() and not (L.bankOpen and L.source==3 and S.frame and S.frame:IsShown()) then return end
 scan=nil;scanDelay=afterLoad and .05 or .16
 A.afterLoad=afterLoad
 wake()
end
function A.scanBank()
 if L.bankOpen then requestScan() end
end
local function startScan()
 local bank=L.bankOpen
 local after=A.afterLoad
 scan=coroutine.create(function()
  local n=0
  local function pause()
   n=n+1
   if n%25==0 then coroutine.yield() end
  end
  if enabled() then L.scanBags(after,false,pause) end
  if bank and L.bankOpen then L.scanBags(after,true,pause) end
 end)
end
local function tick(self,dt)
 if combat() then skirmish(dt);return end
 if scanDelay then
  scanDelay=scanDelay-dt
  if scanDelay<=0 then scanDelay=nil;startScan() end
 end
 if scan then
  local running=scan
  local ok,err=coroutine.resume(running)
  if not ok then error(err) end
  -- The answer to a request can arrive inside the scan, and ask for another one after it.
  if coroutine.status(running)=="dead" then
   if scan==running then scan=nil end
   dirty=true;redraw()
  end
  if not focus then return end
 end
 -- What he asked for himself goes on without them (A.weigh).
 if not enabled() and not next(lacking) then
  if not scan and not scanDelay then sleep() end
 elseif not scanDelay or focus or job then work(dt) end
end
update=function(self,dt)
 local ok,err=pcall(tick,self,dt)
 if not ok then
  A.lastError=err;job=nil;gauge=nil;scan=nil
  sleep()
 end
end
function A.reset()
 job=nil;gauge=nil;guesses={};focus=nil;asked={};context=nil;cache={};extra={};A.done=0;A.lastError=nil
 if enabled() then
  notify(nil,nil)
  attend()
  delay=.25;A.collect()
 end
 if S.auction then S.auction.wake() end
 if S.bags then S.bags.refresh() end
end
local function startSession()
 if not S.supported() then
  -- Nothing else would say that no comparison is coming.
  if DeltaSimArmory.refused and not A.told then A.told=true;print("|cffffd100DeltaSim|r "..S.unable()) end
  return
 end
 A.started=true
 if enabled() then requestScan();A.collect() end
end
function A.set(on)
 DeltaSimDB.lootAuto=on and true or false
 if on then A.lastError=nil;startSession()
 else
  notify(nil,nil,true)
  if S.state then S.state.lootMemo=nil end
  watching={};cache={};extra={};queue={};groups={}
  job=nil;gauge=nil;guesses={};context=nil;scan=nil;scanDelay=nil;focus=nil;asked={};dirty=nil;delay=nil
  A.done=0;A.total=0;sleep()
 end
 redraw()
end
for _,event in ipairs({"PLAYER_ENTERING_WORLD","PLAYER_LOGOUT","MODIFIER_STATE_CHANGED","BAG_UPDATE_DELAYED","BANKFRAME_OPENED","BANKFRAME_CLOSED",
 "PLAYERBANKSLOTS_CHANGED",
 "ITEM_DATA_LOAD_RESULT","PLAYER_REGEN_DISABLED","PLAYER_REGEN_ENABLED"}) do frame:RegisterEvent(event) end
-- These two events are absent on clients using legacy bank bags.
for _,event in ipairs({"PLAYER_ACCOUNT_BANK_TAB_SLOTS_CHANGED","BANK_TABS_CHANGED"}) do
 pcall(frame.RegisterEvent,frame,event)
end
frame:SetScript("OnEvent",function(self,event,id,ok)
 if event=="PLAYER_ENTERING_WORLD" then startSession();return end
 if event=="MODIFIER_STATE_CHANGED" then
  if id=="LSHIFT" or id=="RSHIFT" then A.refresh() end
  return
 end
 if event=="PLAYER_LOGOUT" then saveMemo();if S.companion then S.companion.save() end;return end
 if not A.started then return end
 if event=="PLAYER_REGEN_DISABLED" then
  sleep();job=nil;gauge=nil;focus=nil;asked={};scan=nil
  -- What was on the screen already keeps waiting: the game never fills a link of the chat again.
  if enabled() then attend();if focus then wake() end end
 elseif event=="BANKFRAME_OPENED" then
  L.bankOpen=true;requestScan()
 elseif event=="BANKFRAME_CLOSED" then
  L.bankOpen=nil;scan=nil;if S.planner then S.planner.inventory({},true) end;L.bank={};L.bankWaiting=nil
  if L.source==3 then L.setSource(1) end
  A.collect();redraw()
 elseif event=="ITEM_DATA_LOAD_RESULT" then
  if ok and usable(id) and ((L.waiting and L.waiting[id]) or (L.bankWaiting and L.bankWaiting[id])) then requestScan(true) end
 elseif event=="BAG_UPDATE_DELAYED" or event=="PLAYER_REGEN_ENABLED" or L.bankOpen then
  if event=="PLAYER_REGEN_ENABLED" and enabled() then attend() end
  requestScan()
 end
end)
