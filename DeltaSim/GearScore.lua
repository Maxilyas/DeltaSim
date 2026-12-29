-- The GearScore of what the player wears, at the bottom left of the character window of the game. Players ask each other for it to
-- make a group: it is only worth something when it is the number of the other addons. So the formula is the public one of
-- GearScoreLite, by Mirrikat45, that they say they use, and the level, the rarity and the place of each piece come from the client,
-- never from our catalogue. No answer of DeltaSim reads it. The client is only asked while its page is on screen.
local S,M=DeltaSim,DeltaSimProfiles
local T=S.text
local K={}
S.gearscore=K
-- A piece is worth (level - from) / per, times its place, SCALE and its rarity: whole, and never below zero. from and per of an
-- uncommon, a rare and an epic piece, up to the level HIGH, then above it. The other rarities follow one of these lines, times a part.
local SCALE,HIGH=1.8618,120
local LINES={[2]={8,2,73,1},[3]={.75,1.8,81.375,.8125},[4]={26,1.2,91.45,.65}}
local LIKE={[0]={2,.005},[1]={2,.005},[5]={4,1.3}}
local PLACES={}
for weight,names in pairs({[1]="HEAD CHEST ROBE LEGS WEAPON WEAPONMAINHAND WEAPONOFFHAND SHIELD HOLDABLE",[2]="2HWEAPON",
 [.75]="SHOULDER HAND WAIST FEET",[.5625]="NECK CLOAK WRIST FINGER TRINKET",[.3164]="RANGED RANGEDRIGHT THROWN RELIC"}) do
 for name in names:gmatch("%S+") do PLACES["INVTYPE_"..name]=weight end
end
-- What a Hunter holds counts another way, once the piece itself is rounded: both hands, then what he shoots with.
local HUNTER={[16]=.3164,[17]=.3164,[18]=5.3224}
local function secret(v) return issecretvalue and issecretvalue(v) end

-- Nothing for a rarity or a place that the formula does not know.
function K.piece(level,quality,place)
 local like=LIKE[quality]
 local line,part=LINES[like and like[1] or quality],PLACES[place]
 if not line or not part then return end
 local j=level>HIGH and 2 or 0
 return math.max(0,math.floor((level-line[1+j])/line[2+j]*part*SCALE*(like and like[2] or 1)))
end
-- The pieces that the client has not told yet.
local late={}
-- The whole number, or nothing while one piece is unknown or hidden: a part of the total would be a wrong one. The shirt and the
-- tabard are not among our slots, and count for nothing there.
function K.total()
 for id in pairs(late) do late[id]=nil end
 local ask=C_Item and C_Item.GetItemInfo
 if not ask then return end
 local hunter=select(2,UnitClass("player"))=="HUNTER"
 local sum,whole=0,true
 for _,slot in ipairs(M.slots) do
  local id,link=GetInventoryItemID("player",slot),GetInventoryItemLink("player",slot)
  if secret(id) or secret(link) then return end
  if id or link then
   local _,_,quality,level,_,_,_,_,place=ask(link or id)
   if secret(quality) or secret(level) or secret(place) then return end
   local n=quality and level and place and K.piece(level,quality,place)
   if n then sum=sum+n*(hunter and HUNTER[slot] or 1) else whole=false;if id then late[id]=true end end
  end
 end
 return whole and math.floor(sum) or nil
end

-- Another addon that writes it on the same window, by the name of its folder: two numbers at one place would serve nobody. The plugins
-- of Titan Panel write in their own bar. Every addon is there before the first window opens, so the list is read once.
local other
function K.other()
 if other==nil then
  other=false
  local A=C_AddOns
  for i=1,A and A.GetNumAddOns and A.GetNumAddOns() or 0 do
   local name=A.GetAddOnInfo(i)
   local low=type(name)=="string" and name:lower() or ""
   if (low:find("gearscore",1,true) and not low:find("^titan") or low:find("tacotip",1,true)) and A.IsAddOnLoaded(i)==true then other=name;break end
  end
 end
 return other or nil
end
local function wanted() return DeltaSimDB and DeltaSimDB.gearScore~=false and not K.other() end

-- ---- on the page of the equipment
local plate,ears
local function make(host)
 local b=S.area(host)
 -- Known at once: half built by an error, it must not be made again at each opening.
 plate=b;b:Hide()
 -- The only empty corner of this page: under the wrists, left of the weapons and level with their feet (Camelot/PaperDollFrame.xml).
 b:SetPoint("BOTTOMLEFT",host,"BOTTOMLEFT",14,30);b:SetSize(90,16)
 b.back=S.dock.piece(b,"plate",0,90,16)
 b.word=b:CreateFontString(nil,"OVERLAY")
 b.word:SetFont(STANDARD_TEXT_FONT,11,"");b.word:SetTextColor(1,1,1);b.word:SetPoint("CENTER",b,"CENTER",0,0)
 b.tip=T("gearscore.tip")
 -- It is only read: a click, a drag that turns the character or a piece dropped on it stay to the game.
 if b.SetMouseClickEnabled then b:SetMouseClickEnabled(false) end
end
local function draw()
 local n=wanted() and K.total() or nil
 plate:SetShown(n~=nil)
 if not n or n==plate.score then return end
 plate.score=n
 local text=T("gearscore.value",n)
 local wide=math.ceil(S.native.width(text,11))+8
 plate:SetSize(wide,16);plate.back:SetSize(wide,16)
 plate.word:SetText(text)
end
local function safely(fn,...)
 local ok,err=pcall(fn,...)
 K.lastError=not ok and err or nil
 if not ok and plate then plate:Hide() end
end
local signals={"PLAYER_EQUIPMENT_CHANGED","GET_ITEM_INFO_RECEIVED"}
-- Listens while the page is on screen, and only then.
local function open(self) for _,e in ipairs(signals) do self:RegisterEvent(e) end;safely(draw) end
local function close(self) for _,e in ipairs(signals) do self:UnregisterEvent(e) end end
local function begin(host)
 if not plate then make(host) end
 local f=CreateFrame("Frame",nil,host)
 f:SetScript("OnShow",open);f:SetScript("OnHide",close)
 f:SetScript("OnEvent",function(_,e,id)
  if e=="GET_ITEM_INFO_RECEIVED" and (secret(id) or not late[id]) then return end
  safely(draw)
 end)
 ears=f
end
-- When the character window opens, and when the player changes the setting. Its page of the equipment also leaves for the one of the
-- pet: a child of it follows. As for every sign on this window, nothing is made in combat.
function K.show()
 local host=PaperDollItemsFrame
 if not host or not CharacterFrame or not CharacterFrame:IsShown() then return end
 if not ears then
  if InCombatLockdown() or UnitAffectingCombat("player") or not wanted() then return end
  safely(begin,host)
  if ears and ears:IsVisible() then open(ears) end
 elseif ears:IsVisible() then safely(draw) end
end
