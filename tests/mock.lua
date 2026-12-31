-- Minimal WoW UI and inventory surface, intentionally no C_Item or C_Spell.
UIParent={GetWidth=function()return 1920 end,GetHeight=function()return 1080 end}
-- The tests expect French. One that sets mockLocale before the addon loads gets another client.
function GetLocale()return mockLocale or "frFR" end
UISpecialFrames={};SlashCmdList={};STANDARD_TEXT_FONT="test"
mockFrames={}
-- The client reads "|x" as a code: "[on|raid]" loses its bar and its r. Only whole codes and "||" may be written.
function mockWritten(text)
 if type(text)~="string" or not text:find("|",1,true) then return end
 local rest=text:gsub("||",""):gsub("|T[^|]*|t",""):gsub("|c%x%x%x%x%x%x%x%x(.-)|r","%1"):gsub("|H[^|]*|h(.-)|h","%1")
 if rest:find("|",1,true) then error("The client reads a code in: "..text,3) end
end
do
 local write=print
 function print(...) for i=1,select("#",...) do mockWritten((select(i,...))) end;write(...) end
end
Enum={TooltipDataType={Item=0},BagIndex={CharacterBankTab_1=6,CharacterBankTab_2=7,AccountBankTab_1=15}}
TooltipDataProcessor={AddTooltipPostCall=function(kind,fn)assert(kind==0);mockItemTooltip=fn end}
local methods={}
function methods:SetUnit(name) self.unit=name;self.preview={} end
function methods:TryOn(link,slot) self.preview[slot or link]=link end
function methods:UndressSlot(slot) self.hiddenSlot=slot end
function methods:SetPortraitZoom(z) self.zoom=z end
function methods:SetRotation(a) self.angle=a end
function methods:SetCamDistanceScale(s) self.distance=s end
for key in ("SetWidth SetVertexColor SetFrameStrata SetSize SetPoint SetMovable EnableMouse SetClampedToScreen RegisterForDrag StartMoving StopMovingOrSizing EnableMouseWheel SetScale SetAllPoints SetColorTexture SetFont SetTextColor SetJustifyH SetJustifyV SetWordWrap SetTexture SetTexCoord SetDesaturated RegisterForClicks ClearAllPoints SetCursorPosition SetAutoFocus SetMaxLetters HighlightText"):gmatch("%S+") do methods[key]=function()end end
function methods:SetPoint(anchor,parent,relative,x,y)
 if anchor=="TOPLEFT" and relative=="TOPLEFT" then self.x=x;self.y=-y end
end
function methods:SetSize(w,h)
 assert(type(w)=="number" and type(h)=="number" and w>0 and h>0,"Invalid widget dimensions")
 self.w=w;self.h=h
end
function methods:SetScript(event,fn) self.scripts[event]=fn end
function methods:RegisterEvent(e) self.events[e]=true end
function methods:RegisterUnitEvent(e) self.events[e]=true end
function methods:UnregisterEvent(e) self.events[e]=nil end
function methods:CreateTexture()return CreateFrame("Texture")end
function methods:CreateFontString()return CreateFrame("FontString")end
function methods:IsShown()return self.shown end
function methods:Show()self.shown=true end
function methods:Hide()self.shown=false end
function methods:SetText(text) if self.kind~="EditBox" then mockWritten(text) end;self.text=text end
function methods:GetText()return self.text end
-- mockWidth gives the width of a text to the tests that draw one, in letters of twelve units: those of a tooltip. A text that was given
-- another size is as much wider, with the letters of the window: tests/ui.py checks a page with them (GAME, 1.16 against 1.06 there).
function methods:SetFont(_,size)self.letters=size end
function methods:GetStringWidth()
 if not mockWidth then return nil end
 return mockWidth(self.text)*(self.letters and self.letters/12*1.16/1.06 or 1)
end
function methods:HasFocus()return self.focus end
function methods:ClearFocus()self.focus=false end
function methods:SetFocus()self.focus=true end
function CreateFrame(kind,name)
 if kind=="GameTooltip" then
  local t=setmetatable({},{__index=function(_,k)return GameTooltip[k] or methods[k] end})
  if name then _G[name]=t end
  return t
 end
 local f=setmetatable({scripts={},events={},shown=true,kind=kind},{__index=methods})
 mockFrames[#mockFrames+1]=f
 if name then _G[name]=f end
 return f
end
-- The client loads the saved variables just before ADDON_LOADED. Without mockSavedAsIs the file
-- comes from 0.23 and had chosen the nine tabs of that time: it must behave like any other. A test
-- that sets it gives the addon the exact file it prepared, or none for a first install.
function mockEvent(e,...)
 local loaded=e=="ADDON_LOADED" and ...=="DeltaSim" and not mockSimple
 if loaded and DeltaSimDB then DeltaSimDB.simple=1 end
 if e=="ADDON_LOADED" and ...=="DeltaSim" and not mockSavedAsIs then
  DeltaSimDB=DeltaSimDB or {}
  if DeltaSimDB.displayDefault==nil then DeltaSimDB.displayDefault,DeltaSimDB.sanctuary="expert","told" end
 end
 for _,f in ipairs(mockFrames) do if f.events[e] then f.scripts.OnEvent(f,e,...) end end
 -- Most tests read the windows that open by themselves, the statistics of a tooltip and the levels without a DPS. What a new player has
 -- is the subject of tests/simple.py: it sets mockSimple. The pictures show his tooltips: mockBrief.
 if loaded then
  for _,k in ipairs({"questPopup","lootPopup","reminders"}) do if DeltaSimDB[k]==nil then DeltaSimDB[k]=true end end
  if DeltaSimDB.beta==nil then DeltaSimDB.beta=false end
  DeltaSimDB.tips,DeltaSimDB.hinted=DeltaSimDB.tips or not mockBrief and "stats" or nil,99
 end
 -- The search of the goals page would add thousands of fights to every other test.
 if e=="ADDON_LOADED" and ...=="DeltaSim" and not mockGoals and DeltaSimDB.goalsAuto==nil then DeltaSimDB.goalsAuto=false end
 -- The guided tour covers the page: only its own test starts it.
 if e=="ADDON_LOADED" and ...=="DeltaSim" and not mockTour then DeltaSimDB.tour=nil end
end
function advance()
 local running=false
 for _,f in ipairs(mockFrames) do if f.scripts.OnUpdate then running=true;f.scripts.OnUpdate(f,.017) end end
 return running
end
-- Images until `over` says that it is. A slow machine needs more of them, so their number proves nothing: it fails when nobody works any more, or never stops.
function mockUntil(over,what)
 for i=1,400000 do
  if over() then return i-1 end
  if not advance() then break end
 end
 assert(over(),what or "it never comes")
end
function UnitClass()return "Voleur","ROGUE" end
function UnitRace()return "Humain","Human" end
function UnitLevel()return 60 end
function UnitGUID()return "Mock-1" end
function UnitName()return "Voleur" end
function UnitStat()return 0,338 end
function UnitAttackPower()return 680,0,0 end
function GetInventoryItemID(unit,s) return DeltaSimPresets[3].gear[s] end
function GetInventoryItemLink(unit,s)
 local p=DeltaSimPresets[3]
 if p.gear[s] then return "item:"..p.gear[s]..":"..(p.ench[s] or 0)..":0:0:0:0:0" end
end
function time() return 1337 end
-- DELTASIM_CLOCK=8 plays a test as on a machine eight times slower, 0.1 as on one ten times faster: the addon does less, or more, in one image.
do
 local slow=os.getenv("DELTASIM_CLOCK") or "";slow=slow=="" and 1 or tonumber(slow)
 assert(slow and slow>0,"DELTASIM_CLOCK is a number above zero: 8, or 0.1")
 function debugprofilestop()return os.clock()*1000*slow end
end
-- The clock moves by so much each time that the addon looks at it, and only then: an image holds the same work on every machine. For a test that
-- stops something in the middle, which a fast machine would have finished already. Zero: a work begun ends in the same image.
function mockTicks(ms) local t=debugprofilestop();function debugprofilestop() t=t+ms;return t end end
function InCombatLockdown()return mockCombat end
function UnitAffectingCombat()return mockCombat end
function clickAt(x,y,button)
 for _,e in ipairs(DeltaSim.layout()) do
  if e.k=="hit" and x>=e.x and x<e.x+e.w and y>=e.y and y<e.y+e.h and e.fn then
   e.fn(button or "LeftButton");DeltaSim.Draw();return
  end
 end
 error("No button at "..x..","..y)
end
-- The window open on a level 60 Rogue in a known outfit, its bags not read.
function initMock()
 local S=DeltaSim
 DeltaSimDB=DeltaSimDB or {};DeltaSimDB.lootAuto=false;DeltaSimDB.characters={}
 mockEvent("ADDON_LOADED","DeltaSim")
 local p=DeltaSimPresets[3]
 DeltaSimDB.talentString=p.code
 DeltaSimDB.poisonMH={kind="DP",rank=4}
 DeltaSimDB.poisonOH={kind="IP",rank=6}
 SlashCmdList.DELTASIM("")
 assert(S.live.gear[16]==p.gear[16] and S.live.ench[1]==1508)
 assert(S.live.talents.AdrenalineRush==1)
 assert(S.busy);S.stop();S.Draw()
end
