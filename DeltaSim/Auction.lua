-- The auction house of the game, with only what makes this character better: a box to tick under its list, and beside each price what the
-- piece brings, in the measure of his role. The player searches and buys: nothing is bought here, and nothing is asked from the house but
-- the rest of his own search, while the box is ticked.
-- The list of the game (Blizzard_AuctionHouseBrowseResultsFrame.lua) reads a plain table of results, that it fills itself. Ticked, this table
-- holds fewer of them. Unticked, it is the one of the game again. docs/FENETRE.md
local S,M,C=DeltaSim,DeltaSimProfiles,DeltaSimCharacter
local L,V,Q,F=S.loot,S.verdict,S.guess,S.facts
local T=S.text
local K={}
S.auction=K
local worker=CreateFrame("Frame")
local host,list,box
-- whole: what the game answered, in its order. mine: the table that its list reads since the last answer. answers: by piece and suffix, for the
-- character of `context`. old: those of just before, when only a better number is on its way.
local whole,mine,answers,old,context,base={},nil,{},{},nil,nil
local shown,settled=0,false
-- How often a piece was asked for in vain: what never gets an answer is left out, or the sorting would never end.
local tries,PATIENCE,asleep={},40,{}
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function secret(v) return issecretvalue~=nil and issecretvalue(v) or false end
local function clock() return debugprofilestop and debugprofilestop() or GetTime()*1000 end
local function full() local ok,v=pcall(C_AuctionHouse.HasFullBrowseResults);return not ok or v==true end
local function on() return DeltaSimDB~=nil and DeltaSimDB.auctionBetter==true end
-- Ticked, the biggest gain comes first, unless he asked the game for another order.
local function byGain() return DeltaSimDB.auctionGame~=true end
-- Without the box, the numbers of the lines on the screen follow the signs of the bags.
local function signs() return DeltaSimDB~=nil and DeltaSimDB.bagMarks~=false and DeltaSimDB.lootAuto==true end
local function known(key) return key and (answers[key] or old[key]) or nil end
local function keyOf(result)
 local k=type(result)=="table" and result.itemKey
 local id,suffix=k and k.itemID,k and k.itemSuffix
 if secret(id) or secret(suffix) or type(id)~="number" then return end
 return id.."/"..(type(suffix)=="number" and suffix or 0),id,type(suffix)=="number" and suffix or 0
end

-- ---- one piece. "up" when it makes him better today, "check" when an effect that nobody counts stands in the way, "none" for all the
-- others. Nil while the fights that say it are not over: it is asked again.
-- A first idea of thirty fights a statistic settles what is far from nothing: most pieces, for who is well equipped. The others wait for two hundred
-- of them, six hundred when it seldom acts: with thirty, a healer read ten gains out of twenty-five.
local FEW,FAR=30,1.5
local function fine(step) return step.n>=(step.rare and 600 or 200) end
-- What a piece changes is read once, and kept as long as it waits: {model, open, {slot, terms}}.
local reads={}
local function level60(item,ref)
 local model,best,wait,few=Q.model(ref),nil,nil,nil
 local read=reads[item.key]
 if not read or read.model~=model then
  read={model=model}
  for _,slot in ipairs(item.slots) do
   local p=L.replacement(base,item,slot)
   if p then
    local terms,blind=Q.read(model,p)
    if blind then read.open=true else read[#read+1]={slot=slot,terms=terms} end
   end
  end
  reads[item.key]=read
 end
 for _,one in ipairs(read) do
  local rough,bare
  for _,t in ipairs(one.terms) do if t.step.n<FEW then bare=true elseif not fine(t.step) then rough=true end end
  if bare then few=few or {};for _,t in ipairs(one.terms) do if t.step.n<FEW then few[#few+1]=t.step end end
  else
   local value=Q.value(model,one.terms)
   if value then
    value.slot,value.base=one.slot,S.scale(Q.dps(model))
    -- Far under nothing: no more fights for it.
    if not rough or value.delta+FAR*value.margin>0 then
     if rough then
      wait=wait or {};for _,t in ipairs(one.terms) do if not fine(t.step) then wait[#wait+1]=t.step end end
      if value.delta<=FAR*value.margin then value=nil end
     end
     if value and (not best or value.delta>best.delta) then best=value end
    end
   end
  end
 end
 -- Asked for again only when nobody measures any more: a change of outfit can have thrown the question away.
 local late=few or wait
 if late and (not read.asked or read.asked~=(few and "few" or "wait") or S.auto.idle()) then read.asked=few and "few" or "wait";S.auto.weigh(late,on(),few and FEW or nil) end
 if few then return nil end
 local least=S.engine and .05 or S.roles.least or .05
 if best and best.delta>=least and best.delta>best.margin then
  return {face="up",delta=best.delta,text=(S.deltaDisplay(best.delta,V.digits(best)):gsub("[.,]0( ?%%?)$","%1")),rough=wait and true or nil}
 end
 if wait then return nil end
 reads[item.key]=nil
 return {face=(read.open or M.partialItem(item.id)) and "check" or "none"}
end
-- The pieces whose own fights count here: those whose tooltip he read, and below level 60 the gains on his screen. The list and the tooltip say the same
-- number. The others keep their estimate: a house has thousands of them.
local near,nears,CLOSE={},0,40
-- What a tooltip answered already.
local function read(item,r)
 local v=V.of(item,r)
 local best=v.rows[v.best or 1]
 local face=best and not best.cause and V.answer(best) or "none"
 if face=="up" then return {face="up",delta=best.delta or 0,text=best.delta and (S.deltaDisplay(best.delta,V.digits(best)):gsub("[.,]0( ?%%?)$","%1")) or nil} end
 return {face=(best and not best.cause and (best.unread or best.open=="effect") or not S.ep and M.partialItem(item.id)) and "check" or "none"}
end
-- What sorts two gains that no number says, never shown (Essential.lua).
local function gap(row) local up,down=S.path.balance(row.facts or {});return up-down end
local function early(item)
 local rows,before={},F.total(base)
 F.near=near[item.key] and item.key or nil
 for _,slot in ipairs(item.slots) do rows[#rows+1]=F.row(base,before,item,slot) end
 F.near=nil
 local v=V.of(item,{facts={level=S.live.level,rows=rows}})
 local best=v.rows[v.best or 1]
 if not best then return {face="none"} end
 local fights=best.facts and best.facts.fights
 if best.facts and not fights and S.beta.on() and S.beta.awake then return nil end
 local face=V.answer(best)
 if best.cause or face=="none" or face=="down" then return {face="none"} end
 if face=="up" then return {face="up",delta=fights and fights.delta or 0,text=fights and math.abs(fights.delta)>=.05 and F.gap(fights) or nil,gap=not fights and gap(best) or nil} end
 return {face=(best.unread or best.open=="effect") and "check" or "none"}
end
-- Points in place of fights (EquipmentPoints.lua): the count of the tooltip.
local function points(item)
 local r,jobs=L.plan(item)
 if jobs then S.ep.scoreLoot(r,jobs) end
 return read(item,r)
end
local function judge(id,suffix,ref)
 local item=L.parse("item:"..id.."::::::"..(suffix~=0 and suffix or "")..":")
 if not item or not item.slots or not item.slots[1] then return {face="none"} end
 if S.live.gear[item.slots[1]]==id and (S.live.suffix[item.slots[1]] or 0)==suffix then return {face="none"} end
 -- What he cannot put on today is no purchase of today.
 local level=F.required(item)
 if level and level>S.live.level then return {face="none",later=level} end
 -- A green piece whose suffix the house does not tell.
 if item.info.suffix and suffix==0 then return {face="check"} end
 if S.ep then return points(item) end
 if F.available() then return early(item) end
 local r=S.auto.cached(item.key)
 if r and r.best and not r.preview then return read(item,r) end
 return level60(item,ref)
end
function K.answer(id,suffix) return known(id.."/"..(suffix or 0)) end
-- He waits for the list: it can use what the window uses (Auto.lua).
function K.busy() return on() and K.todo and host~=nil and host:IsVisible() or false end

-- ---- the list
-- The sign before the price, the number at the end of the line, before the star, that begins 19 pixels from its end. A price of three figures leaves
-- 27 pixels before it and a long name none after it, but the column of the quantity, one for a piece, always has forty of them. Bare: the tooltip of the line says the rest. One text for
-- each line that ever carried one, written on nothing of the game.
K.margin,K.size=22,11
local marks=setmetatable({},{__mode="k"})
local function paint()
 if not list or not list.ScrollBox or not list.ScrollBox.ForEachFrame then return end
 local visible=on() or signs()
 list.ScrollBox:ForEachFrame(function(line)
  local key=keyOf(line.rowData)
  local a=visible and known(key) or nil
  local m=marks[line]
  if not a or a.face=="none" then if m then m.sign:Hide();m.word:Hide() end;return end
  if not m then
   m={sign=line:CreateTexture(nil,"OVERLAY",nil,3),word=line:CreateFontString(nil,"OVERLAY")}
   m.sign:SetTexture("Interface\\AddOns\\DeltaSim\\Art\\native.tga")
   m.sign:SetSize(13,14);m.sign:SetPoint("LEFT",line,"LEFT",3,0)
   m.word:SetFont(STANDARD_TEXT_FONT,K.size,"");m.word:SetPoint("RIGHT",line,"RIGHT",-K.margin,0)
   marks[line]=m
  end
  local p=DeltaSimNative["mark_"..a.face]
  m.sign:SetTexCoord(p[1],p[2],p[3],p[4]);m.sign:Show()
  m.word:SetText(a.text or "")
  if a.face=="up" then m.word:SetTextColor(.27,.9,.31) else m.word:SetTextColor(1,.75,.3) end
  m.word:Show()
 end)
end
-- Under a mouse that moves nothing changes its place: the lines that are there stay, new ones come after them, and the order waits until he leaves the
-- list, or stops on it once everything was read (tick).
local function over() return type(list.IsMouseOver)=="function" and list:IsMouseOver()==true end
-- The biggest gain first, then the cheapest of two that are worth the same. An effect to read has no number: after them.
local function ranked(kept)
 local place,value,gap={},{},{}
 for j,result in ipairs(kept) do
  local a=known(keyOf(result))
  place[result],value[result],gap[result]=j,a and (a.face=="up" and (a.delta or 0) or a.face=="check" and -1) or -2,a and a.gap or 0
 end
 local function price(r) local v=r.minPrice;return not secret(v) and type(v)=="number" and v or math.huge end
 local function before(a,b)
  if value[a]~=value[b] then return value[a]>value[b] end
  if gap[a]~=gap[b] then return gap[a]>gap[b] end
  local x,y=price(a),price(b)
  if x~=y then return x<y end
  return place[a]<place[b]
 end
 table.sort(kept,before)
 K.waits=nil
 if K.free or not over() or host.browseResults~=mine then return kept end
 local out,there={},{}
 for _,result in ipairs(mine) do if place[result] then out[#out+1]=result;there[result]=true end end
 for _,result in ipairs(kept) do if not there[result] then out[#out+1]=result end end
 for j=1,#kept do if out[j]~=kept[j] then K.waits=true;break end end
 return out
end
-- A line that turns out to be no gain leaves with his mouse, not under it.
local function remain(kept)
 if K.free or not over() or host.browseResults~=mine then return end
 local there,more={},nil
 for _,result in ipairs(kept) do there[result]=true end
 for _,result in ipairs(mine) do if not there[result] then kept[#kept+1]=result;more=true end end
 if more and not byGain() then
  local at={}
  for j,result in ipairs(whole) do at[result]=j end
  table.sort(kept,function(a,b) return (at[a] or 0)<(at[b] or 0) end)
 end
 return more
end
-- What the table of the game holds: everything, or the pieces that make him better. The same lines as before are not given again: the game would lay
-- them all out anew.
local function sift()
 if not host then return end
 local kept=whole
 if on() then
  kept={}
  for _,result in ipairs(whole) do
   local key=keyOf(result)
   local a=known(key)
   if a and (a.face=="up" or a.face=="check" and DeltaSimDB.auctionRead) then kept[#kept+1]=result end
  end
  local stays=remain(kept)
  if byGain() then kept=ranked(kept) else K.waits=nil end
  K.waits=K.waits or stays
 else K.waits=nil end
 shown=#kept
 local now=host.browseResults
 local alike=type(now)=="table" and #now==#kept
 if alike then for j=1,#kept do if now[j]~=kept[j] then alike=false;break end end end
 if alike then mine=now;K.dirty=true;return end
 host.browseResults,mine=kept,kept
 list:DirtyScrollFrame()
end
-- Its list asks for the next part by itself when its end is near, at each drawing and without a look at how often. With three lines the end is always
-- near: ticked, the parts are asked for here, once a second at most, and never before the last one came.
local function hold()
 if type(list.SetRefreshCallback)~="function" then return end
 if on() then if list.refreshCallback then K.given=list.refreshCallback;list:SetRefreshCallback(nil) end
 elseif K.given then
  if not full() then list:SetRefreshCallback(K.given) end
  K.given=nil
 end
end
-- Nothing on the list yet, or nothing at all: said in its place, where the game would say that nobody sells anything.
local function empty()
 if not on() or shown>0 or #whole==0 then K.said=nil;return end
 local text=settled and (K.blocked or T("auction.nothing")) or T("auction.sorting")
 if text~=K.said and type(list.SetCustomError)=="function" then K.said=text;list:SetCustomError(text) end
end
local function label()
 if not box then return end
 local text=T("auction.only")
 if on() and #whole>0 then text=text.."   "..T(settled and "auction.count" or "auction.wait",shown,#whole) end
 box.word:SetText(text)
end
local function same()
 local now,was=S.auto.inputs(),context
 if was and S.same(was,now) then return true end
 -- Below level 60 each statistic that was measured asks for all of them again (Beta.lua): once, when every line was read and the last one is over, or
 -- a house of thousands of lines would begin thirty times. The answers of before stay on the screen meanwhile.
 local kept={}
 if was then
  local fights=was.fights
  was.fights=now.fights
  if S.same(was,now) then
   if S.beta.awake or not K.through then was.fights,K.again=fights,true;return true end
   for _,list in ipairs({old,answers}) do for key,a in pairs(list) do kept[key]=a end end
  end
 end
 K.again,K.through=nil,nil
 context,base,answers,old,tries,reads,asleep=now,L.baseline(),{},kept,{},{},{}
 if not next(kept) then near,nears={},0 end
 return false
end
local job,drawn,asked=nil,0,0
-- Another search began: the game emptied its table and waits.
local function anew()
 if host.browseResults~=mine then whole,mine,job,shown,settled,K.todo,K.waits={},host.browseResults,nil,0,true,nil,nil;return true end
end
-- The lines on the screen first, then the others in the order of the game. A slice of a frame, never in a fight.
local function run()
 local ref=not F.available() and not S.ep and M.build(base,DeltaSimDB) or nil
 K.blocked=ref and (base.needsTalents and not next(base.talents) and T("reason.talents") or ref.error) or nil
 if K.blocked then return end
 -- Nobody measures when this reading begins: whatever is still missing was asked for in vain.
 local late,idle,look=nil,S.auto.idle(),K.look
 K.look=nil
 local function one(result,seen)
  local key,id,suffix=keyOf(result)
  local had=key and answers[key]
  -- In its place and on his screen: its own fights, where its estimate does not settle it (Beta.lua).
  if seen and look and had and had.face=="up" and not near[key] and nears<CLOSE then near[key],nears,had.rough=true,nears+1,true end
  if not key or had and not had.rough then return end
  -- Below level 60, what waits for a statistic is read again when the last one is measured, not at each pass.
  if asleep[key] and (S.beta.awake or not K.through) then late=true;return end
  local ok,a=pcall(judge,id,suffix,ref)
  if not ok then K.lastError=a;a={face="none"} end
  if not a then
   if idle then tries[key]=(tries[key] or 0)+1 end
   if (tries[key] or 0)>=PATIENCE then a={face="none"} end
  end
  -- A first number is shown while the better one is on its way, or takes it back.
  if a then
   if not had or had.text~=a.text or had.face~=a.face then K.news=true end
   answers[key]=a;late=late or a.rough
  else
   if had then answers[key]=nil;K.news=true end
   late=true;asleep[key]=S.beta.awake and F.available() or nil
  end
  if clock()>=K.deadline then coroutine.yield() end
 end
 if list.ScrollBox.ForEachFrame then
  local seen={}
  list.ScrollBox:ForEachFrame(function(line) seen[#seen+1]=line.rowData end)
  for _,result in ipairs(seen) do one(result,true) end
 end
 if on() and not look then for j=1,#whole do one(whole[j]) end end
 return late,look
end
local function rest() worker:SetScript("OnUpdate",nil);K.awake=nil end
-- Below level 60 the lines on the screen are read once more, with their own fights. A scroll brings others.
local function closer() if F.available() and not S.ep and not S.beta.answers() and not K.waits and not K.todo then K.look,K.todo=true,true end end
local function tick()
 if not host or not host:IsVisible() then rest();return end
 if anew() then label() end
 -- The lines have their results since the image before.
 if K.dirty then K.dirty=nil;paint() end
 if K.waits then
  local x,y=GetCursorPosition()
  if x~=K.x or y~=K.y then K.x,K.y,K.still=x,y,GetTime() end
  if not over() or settled and not K.hold and GetTime()-K.still>=1 then K.free=true;sift();K.free=nil end
 end
 if not K.todo then if not K.waits then rest() end;return end
 if combat() or not S.live or not S.sheet or S.stale or S.engaged() then return end
 local now=GetTime()
 if now<(K.pause or 0) then return end
 if not job then
  if not same() then
   settled=false;K.news=true
   -- Another outfit, another role: nothing of the list of before stays, even under his mouse.
   if on() and not next(old) then K.free=true;sift();K.free=nil end
  end
  job=coroutine.create(run)
 end
 -- The fights that it waits for have the rest of what the player allows (Auto.lua).
 K.deadline=clock()+(F.available() and 4 or 2)
 local ok,late,look=coroutine.resume(job)
 if not ok then K.lastError=late;job=nil;settled=true;K.todo=nil;label();return end
 local done=coroutine.status(job)=="dead"
 if done then
  job,K.through=nil,true
  settled=not late and not K.again
  -- The house gives its answer in parts. Ticked, the rest of the same search is asked for: a list with three lines would never ask for more.
  if on() and #whole>0 and not late and not K.blocked and not full() then
   settled=false
   local free=C_AuctionHouse.IsThrottledMessageSystemReady
   if now-asked>=(K.sent and 5 or 1) and (not free or free()) then asked,K.sent=now,true;pcall(C_AuctionHouse.RequestMoreBrowseResults) end
  end
  if settled then K.todo=nil else K.pause=now+.25 end
  -- Once the list is in its order: the gains that he sees.
  if settled and not look then closer() end
 end
 if done or now-drawn>=.3 then
  drawn=now
  if K.news then K.news=nil;if on() then sift() else K.dirty=true end end
  empty();label()
 end
end
local function up() if not K.awake then K.awake=true;worker:SetScript("OnUpdate",tick) end end
-- Something new to sort.
function K.wake()
 if not host then return end
 job,K.pause,K.look,K.todo=nil,nil,nil,on() or signs() or nil;up()
end
-- The fights of one piece are over, or its tooltip has its answer (Beta.lua, Auto.lua): the list says the same. The order waits until his mouse leaves:
-- he may be reading that very line.
function K.heard(key)
 if not host or not host:IsVisible() or not known(key) then return end
 near[key]=true
 if answers[key] then answers[key].rough=true end
 K.hold=over() or nil
 K.wake()
end
-- The list was drawn again, or it moved: other lines, whose numbers have to follow. Without the box, only the lines on the screen are read.
local function moved()
 K.dirty=true
 if not on() and signs() then K.todo=true elseif on() and settled then closer() end
 up()
end
-- After the game filled its table: a new search, or the next part of the one on the screen.
local function filled(self,added)
 -- Unticked since, the list of the game is `whole` itself: the game has added the part already.
 if not added then whole={};for j,result in ipairs(self.browseResults or {}) do whole[j]=result end
 elseif self.browseResults~=whole then for _,result in ipairs(added) do whole[#whole+1]=result end end
 mine,settled,K.sent,K.given,K.said,K.hold=self.browseResults,false,nil,nil,nil,nil
 hold()
 -- A new list has no line of before to keep in its place.
 K.free=not added or nil
 if on() then sift();empty() else shown=#whole end
 K.free=nil
 label();K.wake();K.dirty=true
end
local function begin()
 local window=AuctionHouseFrame
 host=type(window)=="table" and window.BrowseResultsFrame or nil
 list=host and host.ItemList
 if type(host)~="table" or type(list)~="table" or type(host.UpdateBrowseResults)~="function" or type(list.DirtyScrollFrame)~="function" then host,list=nil,nil;return end
 hooksecurefunc(host,"UpdateBrowseResults",filled)
 if type(list.CallRefreshCallback)=="function" then hooksecurefunc(list,"CallRefreshCallback",moved) end
 -- Under the list, right of the gold: the only place that nothing uses while he browses.
 local function check(point,x,key,tip,click)
  local b=CreateFrame("CheckButton",nil,host,"UICheckButtonTemplate")
  b:SetSize(24,24);b:SetPoint("BOTTOMLEFT",window,"BOTTOMLEFT",x,3)
  b.word=b:CreateFontString(nil,"OVERLAY","GameFontHighlightSmall")
  b.word:SetPoint("LEFT",b,"RIGHT",2,1)
  b:SetScript("OnClick",function(self) click(self:GetChecked() and true or false);local waits=anew();settled=waits or false;hold();sift();empty();label();K.wake() end)
  b:SetScript("OnEnter",function(self)
   GameTooltip:SetOwner(self,"ANCHOR_TOPLEFT")
   GameTooltip:SetText(T(key),1,.82,0)
   for line in tip():gmatch("[^\n]+") do GameTooltip:AddLine(line,1,1,1,true) end
   GameTooltip:Show()
  end)
  b:SetScript("OnLeave",function() GameTooltip:Hide() end)
  return b
 end
 box=check("BOTTOMLEFT",178,"auction.only",function() return T("auction.tip",S.roles.now and S.roles.now.name or T("auction.dps")) end,function(v) DeltaSimDB.auctionBetter=v;K.more:SetShown(v);K.first:SetShown(v) end)
 box:SetChecked(on())
 K.first=check("BOTTOMLEFT",512,"auction.first",function() return T("auction.firstTip") end,function(v) DeltaSimDB.auctionGame=not v or nil end)
 K.first:SetChecked(byGain());K.first.word:SetText(T("auction.first"));K.first:SetShown(on())
 -- A column of the game asks for its own order: the list follows the last thing that he clicked.
 if type(host.SetSortOrder)=="function" then hooksecurefunc(host,"SetSortOrder",function() if on() then DeltaSimDB.auctionGame=true;K.first:SetChecked(false) end end) end
 K.more=check("BOTTOMLEFT",618,"auction.read",function() return T("auction.readTip") end,function(v) DeltaSimDB.auctionRead=v end)
 K.more:SetChecked(DeltaSimDB.auctionRead==true);K.more.word:SetText(T("auction.read"));K.more:SetShown(on())
 host:HookScript("OnShow",function() K.wake() end)
 K.box=box
 for j,result in ipairs(host.browseResults or {}) do whole[j]=result end
 mine=host.browseResults;hold()
 label();K.wake()
end
-- The window of the house is a part of the game that only loads when he speaks to an auctioneer.
worker:RegisterEvent("ADDON_LOADED")
worker:SetScript("OnEvent",function(self,_,name)
 if host or type(AuctionHouseFrame)~="table" or name~="Blizzard_AuctionHouseUI" then return end
 self:UnregisterEvent("ADDON_LOADED")
 local ok,why=pcall(begin)
 if not ok then K.lastError=why;host,list=nil,nil end
end)
