-- What another addon can ask: bags, loot windows, tooltips. Read only, finished answers only: a call
-- never starts a fight, and nil means that nothing is known yet.
--   DeltaSimAPI.GetAnswer(link) -> "up", "same" or "down", then gap, margin, unit, slot. The gap is nil
--     below level 60, where statistics are compared without a common number.
--   DeltaSimAPI.IsUpgrade(link) -> true, false, or nil while nothing is known
--   DeltaSimAPI.OnChanged(fn)   -> fn() runs when new answers are ready, at most once a frame
local S=DeltaSim
local V,A,L=S.verdict,S.auto,S.loot
local listeners={}
local frame=CreateFrame("Frame")
DeltaSimAPI={version=1}
local function read(link)
 if type(link)~="string" or issecretvalue and issecretvalue(link) then return end
 if not S.live or not S.sheet or S.stale or not DeltaSimDB or not DeltaSimDB.lootAuto then return end
 local item=L.parse(link)
 local plan=item and A.cached(item.key)
 if not plan then return end
 local v=V.of(item,plan)
 local face=V.answer(v)
 if face=="none" then return end
 return face,v.delta,v.margin,v.unit,v.slot
end
function DeltaSimAPI.GetAnswer(link)
 local ok,face,gap,margin,unit,slot=pcall(read,link)
 if ok then return face,gap,margin,unit,slot end
end
function DeltaSimAPI.IsUpgrade(link)
 local face=DeltaSimAPI.GetAnswer(link)
 if face then return face=="up" end
end
function DeltaSimAPI.OnChanged(fn) if type(fn)=="function" then listeners[#listeners+1]=fn end end
-- Called by Auto.lua each time the list of answers moves.
function S.announce()
 if #listeners==0 then return end
 frame:SetScript("OnUpdate",function(self)
  self:SetScript("OnUpdate",nil)
  for _,fn in ipairs(listeners) do pcall(fn) end
 end)
end
-- Baganator draws its own bags and takes upgrade plugins. Its functions are checked before use: when
-- they are not there, or refuse, nothing happens.
local bags=CreateFrame("Frame")
bags:RegisterEvent("PLAYER_ENTERING_WORLD")
bags:SetScript("OnEvent",function(self)
 self:UnregisterEvent("PLAYER_ENTERING_WORLD")
 local api=type(Baganator)=="table" and Baganator.API
 if type(api)~="table" or type(api.RegisterUpgradePlugin)~="function" then return end
 local ok=pcall(api.RegisterUpgradePlugin,"DeltaSim","deltasim",function(link) return DeltaSimAPI.IsUpgrade(link) end)
 if ok and type(api.RequestItemButtonsRefresh)=="function" then DeltaSimAPI.OnChanged(function() api.RequestItemButtonsRefresh() end) end
end)
