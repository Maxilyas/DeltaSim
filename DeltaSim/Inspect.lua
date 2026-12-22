-- What another player wears, read when the player asks. The client answers for one inspected player at a time, within
-- reach, with INSPECT_READY, and its server drops the requests that come too fast (docs/ATELIER.md gives the lines of
-- the client source). So nothing is asked in combat, nor a second time by itself, nor while a window of the game shows
-- somebody else. What is read stays in memory until the logout: no name goes to the saved file from here.
local S,M,C,db=DeltaSim,DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog
local T=S.text
local K={seen={}}
S.inspect=K
-- Seconds: between two requests, for the answer, then for the links of pieces that the client had never met.
local SLOW,PATIENCE,LATE,STEP=2,5,3,.25
-- Outfits of a session. Reading the same player again replaces the first one.
local KEPT=6
local frame=CreateFrame("Frame")
local last,badge,signing
local function now() return GetTime and GetTime() or time() end
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
-- One question to the client: its first two answers, none when it fails, and true when it hides them from addons.
local function ask(f,...)
 if type(f)~="function" then return end
 local r={pcall(f,...)}
 if not r[1] then return end
 for j=2,3 do if issecretvalue and issecretvalue(r[j]) then return nil,nil,true end end
 return r[2],r[3]
end
-- The unit that a window of the game inspects. open: only a window on screen. The game writes the unit as soon as it
-- asks, before the window shows (Blizzard_InspectUI.lua, InspectFrame_Show).
local function inspected(open)
 for _,q in ipairs({{InspectFrame or false,"unit"},{PlayerSpellsFrame or false,"inspectUnit"}}) do
  local f=q[1]
  if type(f)=="table" and f[q[2]] and (not open or f:IsShown()) then return f[q[2]] end
 end
end
-- Who stands behind a unit, and the first reason why this outfit cannot be compared. In combat the client refuses some of
-- these questions to addons, and tells the player: none is asked.
function K.look(unit)
 if combat() or type(unit)~="string" or not ask(UnitExists,unit) or not ask(UnitIsPlayer,unit) then return nil,"none" end
 local guid=ask(UnitGUID,unit)
 local label,token=ask(UnitClass,unit)
 if not guid or not token then return nil,"hidden" end
 local who={unit=unit,guid=guid,name=ask(UnitName,unit) or T("other.someone"),class=label or token,level=ask(UnitLevel,unit)}
 if guid==ask(UnitGUID,"player") then return who,"self" end
 if token~=S.class.key then return who,"class" end
 if ask(UnitCanAttack,"player",unit) then return who,"enemy" end
 local open=inspected(true)
 if open and ask(UnitGUID,open)~=guid then return who,"open" end
 -- The menu of the game closes this door to a dead player too (UnitPopupSharedButtonMixins.lua).
 if ask(UnitIsDeadOrGhost,"player") then return who,"refused" end
 if not open and not ask(CanInspect,unit) then return who,ask(CheckInteractDistance,unit,1)==false and "far" or "refused" end
 return who
end

-- ---- reading. Every place as the client gives it now. The second value counts what it names without its whole link
-- yet: the enchant and the suffix are in the link, and it comes a moment after the answer for an unknown piece.
local function pieces(unit,first)
 local o={gear={},ench={},suffix={},miss={},read=0,bare=0}
 local late=0
 for _,slot in ipairs(M.slots) do
  local id,_,hidden=ask(GetInventoryItemID,unit,slot)
  local link=ask(GetInventoryItemLink,unit,slot)
  local linked,ench,suffix
  if type(link)=="string" then linked,ench,suffix=C.LinkParts(link) end
  id=type(id)=="number" and id or linked
  local i=id and db.items[id]
  if id and (linked~=id or i and i.suffix and not suffix) then
   late=late+1
   if first then ask(C_Item and C_Item.RequestLoadItemDataByID,id) end
  end
  if i and M.fits(i,slot) and (suffix or not i.suffix) then
   o.read=o.read+1
   o.gear[slot],o.ench[slot],o.suffix[slot]=id,ench,suffix
   -- An enchant that never came, or that the data do not know, counts for nothing. It is told.
   if linked~=id or ench and not M.enchant(o,slot) then o.ench[slot]=nil;o.bare=o.bare+1 end
  elseif id or hidden then o.miss[slot]=type(link)=="string" and link:match("|h%[(.-)%]|h") or true end
 end
 return o,late
end
local function stop(self) (self or frame):SetScript("OnUpdate",nil) end
local function done(why,o)
 local w=K.wait
 K.wait=nil
 -- The client follows an inspected player until it is told that nobody looks any more. Never while the game does.
 if w.mine and not inspected() then ask(ClearInspectPlayer) end
 if why then K.failed={why=why,who=w.who}
 else
  o.name,o.guid=w.who.name,w.who.guid
  for j=#K.seen,1,-1 do if K.seen[j].guid==o.guid then table.remove(K.seen,j) end end
  table.insert(K.seen,1,o);K.seen[KEPT+1]=nil
  S.workshop.rooms.sets.meet(o)
 end
 if S.frame and S.frame:IsShown() then S.Draw() end
end
local function gather()
 local w=K.wait
 local unit=w.who.unit
 -- Another target meanwhile: the same player can still be in the group, or in front of us.
 if ask(UnitGUID,unit)~=w.who.guid then unit=ask(UnitTokenFromGUID,w.who.guid) end
 if not unit then done("gone");return end
 local o,late=pieces(unit,not w.tried)
 w.tried=true
 if (late>0 or o.read==0) and w.age<LATE then return end
 done(o.read==0 and "empty" or nil,o)
end
local function attempt()
 local ok,err=pcall(gather)
 if not ok then K.lastError=err;if K.wait then done("silent") end end
end
local sign
local function tick(self,dt)
 if signing then signing=nil;local ok,err=pcall(sign);if not ok then K.lastError=err;if badge then badge:Hide() end end end
 local w=K.wait
 if not w then stop(self);return end
 if combat() then K.wait=nil;stop(self);return end
 w.age,w.next=w.age+dt,w.next-dt
 if w.next>0 then return end
 w.next=STEP
 if w.ready then attempt() elseif w.age>=PATIENCE then done("silent") end
end
-- unit is a target, or the player that the window of the game shows: the pieces are there already then.
function K.read(unit)
 if combat() or K.wait then return false end
 local who,why=K.look(unit)
 if why then return false end
 local mine=not inspected(true)
 if mine and last and math.abs(now()-last)<SLOW then K.failed={why="slow",who=who};return false end
 K.failed=nil
 K.wait={who=who,mine=mine,ready=not mine or nil,age=0,next=STEP}
 frame:SetScript("OnUpdate",tick)
 -- What a window of the game shows is there now, and may not be once it closes.
 if mine then last=now();ask(NotifyInspect,unit) else attempt() end
 return true
end
-- What the outfit of somebody could not tell. Nil when everything was read.
function K.note(o)
 local n,bare=0,o.bare or 0
 for _ in pairs(o.miss or {}) do n=n+1 end
 local text=n>0 and T(S.many(n) and "other.misses" or "other.miss",n) or nil
 if bare>0 then text=(text and text.." " or "")..T(S.many(bare) and "other.bares" or "other.bare",bare) end
 return text
end
-- What the room says before any click: who is there, why this outfit can or cannot be read, and whether to offer it.
-- Nothing tells when somebody comes closer: the button stays, and the click looks again.
local again={far=true,refused=true,slow=true,silent=true,empty=true,again=true}
function K.view()
 local w,f=K.wait,K.failed
 if w then return w.who,"reading" end
 local who,why=K.look("target")
 -- The last answer belongs to one player. Somebody who left has nothing to click on any more.
 if f and who and who.guid==f.who.guid then why=f.why elseif f and f.why=="gone" then return f.who,"gone" end
 if who and not why then for _,o in ipairs(K.seen) do if o.guid==who.guid then why="again" end end end
 return who,why,who and (not why or again[why]) or false
end

-- ---- our button beside the inspect window of the game, for a player of the same class. It is a child of that window,
-- which shows, hides and moves it. Nothing of the window is written to, nor hooked.
function K.open()
 local unit=inspected(true)
 if combat() or not unit or (not S.live or S.stale) and not S.read() or S.live.level~=60 or not S.workshop.useful("sets") then return end
 S.display.opening()
 S.essential.lab("sets");S.workshop.rooms.sets.view="list"
 K.read(unit)
 S.open();S.total()
end
function sign()
 local f=InspectFrame
 if type(f)~="table" or not f:IsShown() then return end
 local who,why=K.look(f.unit)
 -- Whole outfits are compared by fights or by points: without either of them there is nothing to offer here.
 local wanted=who and not why and not combat() and (S.live and S.live.level or ask(UnitLevel,"player"))==60 and (S.engine or S.ep)~=nil
 if wanted and not badge then
  badge=S.area(f)
  S.dock.face(badge)
  badge.tip,badge.action=T("other.badge"),K.open
 end
 if not badge then return end
 if wanted then S.dock.foot(badge,f,230);badge:Show() else badge:Hide() end
end
for _,event in ipairs({"INSPECT_READY","PLAYER_TARGET_CHANGED","PLAYER_REGEN_DISABLED"}) do frame:RegisterEvent(event) end
frame:SetScript("OnEvent",function(self,event,guid)
 if event=="PLAYER_REGEN_DISABLED" then K.wait,K.failed,signing=nil,nil,nil;stop();if badge then badge:Hide() end;return end
 if combat() or not S.supported() then return end
 if event=="PLAYER_TARGET_CHANGED" then
  K.failed=nil
  if S.workshop.open() and S.workshop.room=="sets" then S.Draw() end
  return
 end
 local w=K.wait
 if w and not w.ready and not (issecretvalue and issecretvalue(guid)) and guid==w.who.guid then w.ready,w.age,w.next=true,0,0 end
 -- The window of the game opens in answer to this same event: one image later it is there.
 signing=true
 self:SetScript("OnUpdate",tick)
end)
