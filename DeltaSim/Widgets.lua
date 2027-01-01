-- Reuse regions and clickable areas across page changes.
local S=DeltaSim
local function extent() return S.view.size() end
S.extent=extent
-- The size the player chose for every window.
function S.ownScale() return math.max(.6,math.min(1.3,DeltaSimDB and tonumber(DeltaSimDB.windowScale) or 1)) end
local function scaled(w,h)
 return math.min(S.ownScale(),(UIParent:GetWidth()-14)/w,(UIParent:GetHeight()-14)/h)
end
local pools,counts={},{}
-- Each extra window keeps its own reusable regions.
local rollSet={pools={},counts={}}
local questSet={pools={},counts={}}
local remindSet={pools={},counts={}}
-- A few dozen colors serve every page: each one is read once.
local colors={}
local function rgb(hex)
 local c=colors[hex]
 if not c then c={tonumber(hex:sub(1,2),16)/255,tonumber(hex:sub(3,4),16)/255,tonumber(hex:sub(5,6),16)/255};colors[hex]=c end
 return c[1],c[2],c[3]
end
local pending,hover,activeTip
local preview,worn
local doll
local waiting={}
local function closeTip()
 pending=nil
 if worn then worn:Hide() end
 if activeTip then activeTip:Hide() end
 hover,activeTip=nil,nil
end
-- A list that is still counting keeps its lines in place under the mouse (W.steady), and takes its order once it left.
local settler=CreateFrame("Frame")
local function settle(self)
 if S.hovered() then return end
 self:SetScript("OnUpdate",nil)
 if S.held then S.held=nil;S.Draw() end
end
-- The area under the mouse. A click closes its tooltip, and the mouse is still there: the lines stay where they are.
local under
function S.hovered() return under~=nil and under.row==true end
function S.hold() S.held=true;settler:SetScript("OnUpdate",settle) end
local function leaveTip(b)
 if under==b then under=nil end
 if hover==b then closeTip() end
end
-- Use the native item renderer, but leave Blizzard's two comparison frames and
-- their anchors entirely to its comparison manager (including Shift comparison).
-- fresh: rewritten when a detail of the item arrives late, as the client does for its own tooltips. The script that does it
-- is not in the template (GameTooltip.xml).
-- That of the game lets a page show through its words. These have a ground of their own, and air between their lines.
local function itemTooltip(name,fresh)
 local tip=CreateFrame("GameTooltip",name,UIParent,"GameTooltipTemplate")
 tip.supportsItemComparison=false
 if tip.CreateTexture then
  local ground=tip:CreateTexture(nil,"BACKGROUND",nil,-8)
  ground:SetPoint("TOPLEFT",tip,"TOPLEFT",4,-4);ground:SetPoint("BOTTOMRIGHT",tip,"BOTTOMRIGHT",-4,4)
  ground:SetColorTexture(.04,.045,.075,.95)
 end
 if fresh and type(GameTooltip_OnUpdate)=="function" then tip:SetScript("OnUpdate",GameTooltip_OnUpdate) end
 return tip
end
local function attach(t,relative,left)
 t:ClearAllPoints()
 t:SetPoint(left and "TOPRIGHT" or "TOPLEFT",relative,left and "TOPLEFT" or "TOPRIGHT",left and -7 or 7,0)
end
-- A sentence of the client that goes on under itself, in the tooltips of the windows.
local function airy(t)
 local name=t.GetName and t:GetName()
 if not name or not t.NumLines then return end
 for j=1,t:NumLines() do
  local line=_G[name.."TextLeft"..j]
  if line and line.SetSpacing then line:SetSpacing(2) end
 end
end
local function placePair(b)
 local scale=b:GetEffectiveScale()/UIParent:GetEffectiveScale()
 local width=UIParent:GetWidth()
 local before=(b:GetLeft() or 0)*scale
 local after=width-(b:GetRight() or 0)*scale
 local left=before>after
 local near,far=math.max(before,after),math.min(before,after)
 local a,c=preview:GetWidth()+12,worn:GetWidth()+12
 local together=near/(a+c)
 local apart=math.min(near/a,far/c)
 -- Prefer adjacent tooltips. Split around the button if clamping the pair
 -- against the screen edge would push one tooltip over the other.
 local split=together<1 and apart>together
 local fit=math.min(1,math.max(together,apart),(UIParent:GetHeight()-12)/math.max(1,preview:GetHeight(),worn:GetHeight()))
 preview:SetScale(fit);worn:SetScale(fit)
 attach(preview,b,left)
 if split then attach(worn,b,not left) else attach(worn,preview,left) end
end
-- An item tooltip is tall. Opened beside its button it hides the pieces that the player compares: it stands beside the
-- page instead, at the height of the button, when the screen has room there. side: that one only.
local function aside(b,one,two,side)
 local f=S.frame
 if not f or b.home~=f or not f.GetLeft or not f:GetLeft() or not b.GetTop or not b:GetTop() then return false end
 local screen=UIParent:GetEffectiveScale()
 local scale=f:GetEffectiveScale()/screen
 local width=one:GetWidth()+8+(two and two:GetWidth()+8 or 0)
 local from,till=(f:GetLeft()+(S.paneX or 0))*scale,UIParent:GetWidth()-f:GetRight()*scale
 local left=side~="right" and from>=width
 if not left and (side=="left" or till<width) then return false end
 one:ClearAllPoints()
 one:SetPoint(left and "TOPRIGHT" or "TOPLEFT",UIParent,"BOTTOMLEFT",left and from-6 or f:GetRight()*scale+6,b:GetTop()*b:GetEffectiveScale()/screen)
 if two then attach(two,one,left) end
 return true
end
-- A few words open beside what they are about, as everywhere in the game. Along an edge of the page they go outside of it: the page
-- stays whole.
local EDGE=40
local function outside(b,t)
 local f=S.frame
 if not f or b.home~=f or not f.GetLeft or not f:GetLeft() or not b.GetLeft or not b:GetLeft() then return false end
 local page,own=f:GetEffectiveScale(),b:GetEffectiveScale()
 local side=f:GetRight()*page-b:GetRight()*own<EDGE*page and "right" or b:GetLeft()*own-(f:GetLeft()+(S.paneX or 0))*page<EDGE*page and "left"
 return side and aside(b,t,nil,side)
end
local function showItem(t,id,link)
 if link and t.SetHyperlink then return t:SetHyperlink(link) end
 if t.SetItemByID then return t:SetItemByID(id) end
 if t.SetHyperlink then return t:SetHyperlink("item:"..id) end
end
-- The client breaks a line of a tooltip at about this width, in the letter of its title. A line of several facts goes to the next
-- one between two of them: no point is left alone at its end.
local ROOM,JOIN=220,"   ·   "
-- The color that a text leaves open: the next line goes on with it.
local function open(text)
 local color,at=nil,1
 while true do
  local i=text:find("|",at,true)
  if not i then return color end
  local code=text:sub(i+1,i+1)
  if code=="c" then color,at=text:sub(i,i+9),i+10 else if code=="r" then color=nil end;at=i+2 end
 end
end
local function parted(text,size)
 if not text:find(JOIN,1,true) then return text end
 local out={}
 local function long(line) return S.native.width(line,size)>ROOM end
 for line in (text.."\n"):gmatch("(.-)\n") do
  if not long(line) then out[#out+1]=line
  else
   local now,color
   local function put() now=(color or "")..now;color=open(now);out[#out+1]=now..(color and "|r" or "") end
   for part in (line..JOIN):gmatch("(.-)"..JOIN) do
    local both=now and now..JOIN..part or part
    if now and long(both) then put();now=part else now=both end
   end
   put()
  end
 end
 return table.concat(out,"\n")
end
S.parted=parted
-- A number never leaves its sign or its unit at the end of a line.
local function bound(text) return (text:gsub("± (%d)","±\194\160%1"):gsub("(%d) ([%a%%])","%1\194\160%2")) end
-- The room that the text of the game takes, between the two edges of its tooltip: the bar goes from one to the other.
local function width(t)
 local w=t.GetWidth and t:GetWidth()
 return type(w)=="number" and not (issecretvalue and issecretvalue(w)) and w>40 and math.floor(w-21) or nil
end
S.tipRoom=width
-- What the answer of a button said when its tooltip was written. The table itself is new each time that a page is drawn.
local function heard(a)
 local v=a and (a.row or a.verdict and (a.verdict.rows[a.verdict.best or 1] or a.verdict))
 if not v then return end
 local g=v.guess or v.facts and v.facts.fights
 return table.concat({v.status or "",v.delta or "",v.samples or "",v.n or "",g and g.delta or "",g and g.margin or ""},"|")
end
-- The description of a spell opens beside it, that of an item beside the page.
local function place(b,t,native)
 if native and not b.spellID then aside(b,t) else outside(b,t) end
end
local function tooltip(b)
 if not b.tip then return end
 closeTip()
 -- The words of a button are already on it.
 if b.echo then hover=b;return end
 local compare=not b.inventory and b.slot and b.itemID and S.live and S.live.gear[b.slot]
 -- That of the game would add both equipped weapons, even to the worn weapon itself.
 preview=preview or itemTooltip("DeltaSimPreviewTooltip",true)
 local t=preview
 t:SetScale(1)
 if compare then
  worn=worn or itemTooltip("DeltaSimWornTooltip")
  t:SetOwner(b,"ANCHOR_NONE");attach(t,b,false)
 else
  local left=b.GetCenter and (b:GetCenter() or 0)*b:GetEffectiveScale()/UIParent:GetEffectiveScale()>UIParent:GetWidth()*.6
  t:SetOwner(b,left and "ANCHOR_LEFT" or "ANCHOR_RIGHT")
 end
 hover,activeTip=b,t
 if t.ClearLines then t:ClearLines() end
 local native=false
 if b.inventory and t.SetInventoryItem then
  native=pcall(t.SetInventoryItem,t,"player",b.inventory) and (not t.NumLines or t:NumLines()>0)
 elseif b.itemID then
  local ready=not C_Item or not C_Item.IsItemDataCachedByID or C_Item.IsItemDataCachedByID(b.itemID)
  if ready then
   native=pcall(showItem,t,b.itemID,b.previewLink or b.link) and (not t.NumLines or t:NumLines()>0)
  elseif C_Item.RequestLoadItemDataByID then
   pending=b;C_Item.RequestLoadItemDataByID(b.itemID)
  end
 elseif b.spellID and t.SetSpellByID then
  native=pcall(t.SetSpellByID,t,b.spellID) and (not t.NumLines or t:NumLines()>0)
 end
 -- What the addon says has the same clothes as under a piece of the bags (Hover.lua).
 local function ours()
  for _,line in ipairs(S.verdict.block(b.answer,b.nativeTip or b.tip,width(t))) do t:AddLine(line,1,1,1,false) end
 end
 if not native then
  local title,rest=b.tip:match("^([^\n]*)\n(.+)$")
  if t.AddLine and (b.answer or b.itemID or b.spellID) then t:SetText(bound(title or b.tip),1,1,1,1,true);if rest then t:Show();ours() end
  elseif t.AddLine and title and title~="" then
   t:SetText(bound(title),1,.82,.10,1,true)
   for line in parted(rest,12):gmatch("[^\n]+") do t:AddLine(bound(line),.92,.89,.82,true) end
  else t:SetText(bound(parted(b.tip,14)),1,1,1,1,true) end
 elseif t.AddLine and (b.answer or b.nativeTip~="") then
  t:Show();ours()
  -- The client writes a spell or an item again when one of its details arrives: its own lines only, unless this
  -- function adds the others (TooltipDataHandler.lua, rebuildPostCall).
  local info=t.GetPrimaryTooltipInfo and t:GetPrimaryTooltipInfo()
  if info then info.rebuildPostCall=function() if hover==b then ours();airy(t);t:Show();if not compare then place(b,t,true) end end end end
 end
 airy(t);t:Show()
 if not compare then place(b,t,native) end
 if compare then
  worn:SetOwner(b,"ANCHOR_NONE");worn:SetScale(1);attach(worn,t,false)
  worn:ClearLines()
  if pcall(worn.SetInventoryItem,worn,"player",b.slot) and worn:NumLines()>0 then
   worn:Show()
   for _,line in ipairs(S.verdict.block(nil,S.text("tip.worn",DeltaSimProfiles.slotNames[b.slot]),width(worn))) do worn:AddLine(line,1,1,1,false) end
   airy(worn);worn:Show()
   if not aside(b,preview,worn) then placePair(b) end
  else worn:Hide() end
 end
end
local listener=CreateFrame("Frame")
listener:RegisterEvent("GET_ITEM_INFO_RECEIVED")
listener:RegisterEvent("ITEM_DATA_LOAD_RESULT")
local function dressed(self) self:SetScript("OnUpdate",nil);S.Draw() end
listener:SetScript("OnEvent",function(self,_,id,ok)
 if ok and waiting[id] and doll and doll:IsShown() then
  waiting[id]=nil
  doll.key=nil
  -- The pieces of an outfit answer together: one drawing for all of them.
  if not S.drawing then self:SetScript("OnUpdate",dressed) end
 end
 if ok and pending and pending.itemID==id and pending:IsShown() and pending:IsMouseOver() and
  (not C_Item or not C_Item.IsItemDataCachedByID or C_Item.IsItemDataCachedByID(id)) then tooltip(pending) end
end)
-- Only the client's preview model receives TryOn. The inventory is read-only.
local function rotate(m)
 if m.turn and GetCursorPosition then
  local x=GetCursorPosition()
  m.angle=m.angle+(x-m.turn)*.014;m.turn=x;m:SetRotation(m.angle)
 end
end
local function newModel(f)
 local ok,m=pcall(CreateFrame,"DressUpModel",nil,f)
 if not ok or not m.SetUnit or not m.TryOn then
  if ok and m and m.Hide then m:Hide() end
  return f:CreateTexture(nil,"ARTWORK")
 end
 doll=m;m.angle=0;m.zoom=0
 m:EnableMouse(true);m:EnableMouseWheel(true)
 m:SetScript("OnMouseDown",function(self,button)
  if button=="RightButton" then self.angle=0;self.zoom=0;self:SetPortraitZoom(0);self:SetRotation(0)
  elseif GetCursorPosition then self.turn=GetCursorPosition();self:SetScript("OnUpdate",rotate) end
 end)
 m:SetScript("OnMouseUp",function(self) self.turn=nil;self:SetScript("OnUpdate",nil) end)
 m:SetScript("OnHide",function(self) self.key=nil;self.turn=nil;self:SetScript("OnUpdate",nil) end)
 m:SetScript("OnMouseWheel",function(self,d)
  self.zoom=math.max(0,math.min(.9,self.zoom+d*.09))
  self:SetPortraitZoom(self.zoom)
 end)
 return m
end
local visible={1,3,5,6,7,8,9,10,15,16,17}
local function dress(m,gear,asset)
 if m~=doll then
  m:SetTexture("Interface\\AddOns\\DeltaSim\\Art\\"..(asset or "native_hero")..".tga");return
 end
 local key=""
 for _,slot in ipairs(visible) do key=key.."/"..(gear[slot] or 0)..":"..(S.live.gear[slot] or 0) end
 if m.key==key then return end
 m.key=key;waiting={}
 if not pcall(m.SetUnit,m,"player") then m.key=nil;return end
 if m.Dress then pcall(m.Dress,m) end
 for _,slot in ipairs(visible) do
  local id=gear[slot]
  if id~=S.live.gear[slot] then
   if m.UndressSlot then pcall(m.UndressSlot,m,slot) end
   if id then
    local hand=slot==16 and "MAINHANDSLOT" or slot==17 and "SECONDARYHANDSLOT" or nil
    if C_Item and C_Item.IsItemDataCachedByID and not C_Item.IsItemDataCachedByID(id) and C_Item.RequestLoadItemDataByID then
     waiting[id]=true;C_Item.RequestLoadItemDataByID(id)
    end
    local link
    if C_Item and C_Item.GetItemInfo then link=select(2,C_Item.GetItemInfo(id)) end
    pcall(m.TryOn,m,link or ("item:"..id),hand)
   end
  end
 end
 if m.SetCamDistanceScale then pcall(m.SetCamDistanceScale,m,1.08) end
 if m.SetRotation then m:SetRotation(m.angle) end
 if m.SetPortraitZoom then m:SetPortraitZoom(m.zoom) end
end
-- The material of the windows, from the shadow under the stone to the signs on top. Every kind of drawing has its own
-- place, written here alone: the pictures of tests/ui.py read this table, so they stack like the client does. Two
-- drawings of one kind over each other come in no promised order.
local layers={skin1={"BACKGROUND",-7},skin2={"BACKGROUND",-4},under={"BACKGROUND",1},skin3={"BACKGROUND",2},fill={"BACKGROUND",3},glow={"BACKGROUND",4},
 art={"BORDER",0},skin4={"BORDER",1},edge={"BORDER",3},skin5={"BORDER",5},
 icon={"ARTWORK",0},skin6={"ARTWORK",1},badge={"ARTWORK",2},decal={"ARTWORK",3},mini={"ARTWORK",4},skin7={"ARTWORK",5}}
S.layers=layers
-- The ones cut in the atlas of the addon, and the ones that are a single color.
local skins,plain={glow=true},{under=true,fill=true,edge=true,badge=true}
for j=1,7 do skins["skin"..j]=true end
-- A piece carried by the cursor and dropped on the main window, or clicked there: DeltaSim answers, the game keeps it.
local function dropped()
 if not GetCursorInfo or not ClearCursor or not S.frame:IsShown() then return false end
 local kind,id,link=GetCursorInfo()
 if kind~="item" or not S.live then return false end
 ClearCursor();closeTip()
 S.loot.drop(type(link)=="string" and link or "item:"..tostring(id));S.Draw()
 return true
end
local function create(k,f)
 if layers[k] then return f:CreateTexture(nil,layers[k][1],nil,layers[k][2]) end
 if k=="model" then
  -- The natural place to put a piece on: the character itself.
  local m=newModel(f)
  if m==doll then m:SetScript("OnReceiveDrag",dropped) end
  return m
 end
 if k=="label" then return f:CreateFontString(nil,"OVERLAY") end
 if k=="input" then
  local e=CreateFrame("EditBox",nil,f)
  e:SetAutoFocus(false);e:SetFont(STANDARD_TEXT_FONT,14,"")
  e:SetTextColor(1,1,1);e:SetMaxLetters(80)
  e:SetScript("OnEnterPressed",function(self) self:ClearFocus() end)
  e:SetScript("OnEscapePressed",function(self) self:SetText(self.initial); self:ClearFocus() end)
  e:SetScript("OnEditFocusGained",function(self) self:HighlightText() end)
  e:SetScript("OnEditFocusLost",function(self)
   if self.commit and self.initial~=self:GetText() and not S.drawing then self.commit(self:GetText()); S.Draw() end
  end)
  e:SetScript("OnTextChanged",function(self,user)
   -- Applied at each letter: nothing is left to do when the focus goes. The client takes it at the press of a mouse
   -- button, before the click: a list that went back to its top then would be clicked on another line.
   if self.update and user and not S.drawing then self.initial=self:GetText();self.update(self.initial);S.Draw() end
  end)
  return e
 end
 local b=CreateFrame("Button",nil,f)
 b.deltaSimButton,b.home=true,f
 b:RegisterForClicks("LeftButtonUp","RightButtonUp")
 local hi=b:CreateTexture(nil,"HIGHLIGHT");hi:SetAllPoints();hi:SetColorTexture(1,1,1,.09)
 b:SetScript("OnEnter",function(self) under=self;tooltip(self) end)
 b:SetScript("OnLeave",leaveTip)
 b:SetScript("OnHide",leaveTip)
 -- New numbers can put another line under the mouse before the button is released: the one that was pressed answers.
 b:SetScript("OnMouseDown",function(self) self.pressed=self.action end)
 b:SetScript("OnClick",function(self,button)
  if self.itemID and IsModifiedClick and IsModifiedClick() and C_Item and C_Item.GetItemInfo and HandleModifiedItemClick then
   local _,link=C_Item.GetItemInfo(self.itemID)
   if (self.link or link) and HandleModifiedItemClick(self.link or link) then return end
  end
  if f==S.frame and dropped() then return end
  local fn=self.pressed or self.action
  self.pressed=nil
  for _,e in ipairs(pools.input or {}) do if e:HasFocus() then e:ClearFocus() end end
  closeTip()
  if fn then fn(button);S.Draw() end
 end)
 if f==S.frame then b:SetScript("OnReceiveDrag",dropped) end
 return b
end
-- A box with all its text chosen, ready for Ctrl+C: the client copies for nobody but itself (CopyToClipboard, OsDocumentation.lua).
function S.select(key)
 for _,e in ipairs(pools.input or {}) do if e.field==key and e:IsShown() then e:SetFocus() end end
end
-- The same clickable area, tooltip included, on another frame than our windows (Dock.lua).
function S.area(parent) return create("hit",parent) end
local function region(k,x,y,w,h,popup)
 local f,sizes,regions=S.frame,counts,pools
 if popup then f,sizes,regions=popup.frame,popup.counts,popup.pools end
 local n=(sizes[k] or 0)+1;sizes[k]=n
 regions[k]=regions[k] or {}
 local v=regions[k][n] or create(k,f);regions[k][n]=v
 v:ClearAllPoints();v:SetPoint("TOPLEFT",f,"TOPLEFT",x,-y);v:SetSize(w,h);v:Show()
 return v
end
-- Every bar that follows the running calculation between two drawings, with its full width.
local live={}
local function widget(v,popup)
 local z=region(v.k,v.x,v.y,v.w,v.h,popup)
 live[z]=v.progressBar and (tonumber(v.progressBar) or 988) or nil
 if plain[v.k] then
  z:SetColorTexture(rgb(v.color))
 elseif skins[v.k] then
  z:SetTexture("Interface\\AddOns\\DeltaSim\\Art\\"..(v.asset or "native")..".tga",v.wrap and "REPEAT" or "CLAMP",v.wrap and "REPEAT" or "CLAMP")
  z:SetTexCoord(v.crop[1],v.crop[2],v.crop[3],v.crop[4])
  local r,g,b=rgb(v.color or "FFFFFF")
  z:SetVertexColor(r,g,b,v.alpha or 1)
 elseif v.k=="model" then dress(z,v.gear,v.asset)
 elseif v.k=="art" or v.k=="decal" then
  local asset="Interface\\AddOns\\DeltaSim\\Art\\"..v.asset..".tga"
  if v.file then
   local ok,set=pcall(z.SetTexture,z,v.file)
   if not ok or set==false then z:SetTexture(asset) end
  else z:SetTexture(asset) end
  if v.crop then z:SetTexCoord(unpack(v.crop)) else z:SetTexCoord(0,1,0,1) end
  z:SetVertexColor(rgb(v.color or "FFFFFF"))
 elseif v.k=="label" then
  z:SetFont(STANDARD_TEXT_FONT,v.size,"");z:SetTextColor(rgb(v.color))
  z:SetJustifyH(v.align or "LEFT");z:SetJustifyV(v.top and "TOP" or "MIDDLE");z:SetWordWrap(v.lines and true or false)
  if z.SetMaxLines then z:SetMaxLines(v.lines or 0) end
  -- The client leaves nothing between two lines of a paragraph: a fifth of a letter keeps them apart.
  if z.SetSpacing then z:SetSpacing(v.lines and v.lines>1 and math.floor(v.size*.2+.5) or 0) end
  if z.SetShadowOffset then
   z:SetShadowColor(0,0,0,v.shadow and .9 or 0);z:SetShadowOffset(v.shadow and 1 or 0,v.shadow and -1 or 0)
  end
  -- French signs stay with their word when a line breaks.
  z:SetText((tostring(v.text):gsub(" ([:;!?»%%])","\194\160%1"):gsub("« ","«\194\160")))
  if v.progress then S.progressText=z end
 elseif v.k=="hit" then
  local again=hover==z and (z.tip~=v.tip or z.echo~=v.echo or z.itemID~=v.item or z.slot~=v.slot or z.link~=v.link or z.previewLink~=v.previewLink or z.inventory~=v.inventory or z.spellID~=v.spell or heard(z.answer)~=heard(v.answer))
  if again then closeTip() end
  z.action=v.fn;z.tip=v.tip;z.itemID=v.item;z.link=v.link;z.previewLink=v.previewLink;z.spellID=v.spell;z.slot=v.slot;z.inventory=v.inventory;z.nativeTip=v.nativeTip;z.echo=v.echo;z.row=v.row;z.answer=v.answer
  -- The mouse did not move: the client sends no OnEnter for the new text under it.
  if again and z.IsMouseOver and z:IsMouseOver() then pcall(tooltip,z) end
 elseif v.k=="icon" or v.k=="mini" then
  local tex
  if v.product and C_Item and C_Item.GetItemIconByID then tex=C_Item.GetItemIconByID(v.product) end
  if (not tex or tex==134400 or tex==0) and v.spell and C_Spell and C_Spell.GetSpellTexture then tex=C_Spell.GetSpellTexture(v.spell) end
  if (not tex or tex==0 or tex==134400) and v.item and C_Item and C_Item.GetItemIconByID then tex=C_Item.GetItemIconByID(v.item) end
  if tex==0 or tex==134400 then tex=nil end
  z:SetTexture(tex or ("Interface\\Icons\\"..(v.icon or "INV_Misc_QuestionMark")))
  z:SetTexCoord(.07,.93,.07,.93);z:SetDesaturated(v.dim or false)
 else
  z.commit=v.fn;z.update=v.update
  if z.SetMaxLetters then z:SetMaxLetters((v.key=="import" or v.key:find("^export")) and 0 or 80) end
  if not z:HasFocus() or z.field~=v.key then
   if z:HasFocus() then z:ClearFocus() end
   z.field=v.key;z.initial=v.text;z:SetText(v.text);z:SetCursorPosition(0)
  end
 end
end
function S.updateProgress(p)
 for bar,width in pairs(live) do bar:SetWidth(math.max(1,width*p)) end
 if S.progressText then S.progressText:SetText(S.text(S.comparing and "progress.compare" or "progress.run",math.floor(p*100))) end
end
local function paint(recovering)
 S.progressText=nil;live={};counts={}
 local commands=S.layout(recovering)
 -- Hanging on the character window, or letting go of it, changes what the page shows.
 if S.dock.follow() then commands=S.layout(recovering) end
 local w,h=S.extent()
 S.frame:SetSize(w,h);if not S.dock.active() then S.frame:SetScale(scaled(w,h)) end
 for _,v in ipairs(commands) do widget(v) end
 S.recycle(commands)
 for k,p in pairs(pools) do for j=(counts[k] or 0)+1,#p do p[j]:Hide() end end
end
function S.Draw()
 if not S.frame or not S.frame:IsShown() or S.drawing then return end
 S.drawing=true
 local ok,err=pcall(paint,false)
 -- A failed pass may have reused only part of the previous tab. Rebuild the
 -- navigation alone and hide every unused region before accepting clicks.
 local recovered=ok or pcall(paint,true)
 S.drawing=nil
 -- A failed page is drawn again with each new number: its error is told once.
 local told=S.lastDrawError==err
 S.lastDrawError=err
 -- The signs belong to the page: none beside one that failed.
 S.dock.paint(ok and S.dockSlots or nil)
 if not ok then
  if not recovered then S.frame:Hide() end
  if not told then print("|cffff948bDeltaSim|r  "..tostring(err)) end
 else S.goals.wake();S.bench.wake();S.paintTour() end
end
-- Two windows at one level of the screen mix their pictures and their texts. The last one opened or clicked stands whole in
-- front of the others.
local function front(f)
 if not f.SetToplevel or not f.Raise then return end
 f:SetToplevel(true);f:Raise()
end
function S.open()
 S.native.measure()
 if not S.frame then
  local f=CreateFrame("Frame","DeltaSimWindow",UIParent)
  S.frame=f;f:SetFrameStrata("DIALOG");f:SetSize(extent());f:SetPoint("CENTER");f:SetMovable(true);f:EnableMouse(true)
  f:SetClampedToScreen(true);f:RegisterForDrag("LeftButton")
  f:SetScript("OnDragStart",function(self) if not S.dock.active() then self.moved=true;self:StartMoving() end end)
  f:SetScript("OnDragStop",function(self) self:StopMovingOrSizing() end)
  f:SetScript("OnReceiveDrag",dropped);f:SetScript("OnMouseUp",dropped)
  f:EnableMouseWheel(true);f:SetScript("OnMouseWheel",function(_,d) if S.wheel then closeTip();S.wheel(d);S.Draw() end end)
  -- Hidden with the whole interface (Alt+Z), it is still open and still hangs.
  f:SetScript("OnHide",function(self) closeTip();S.paintTour();S.unload();S.planner.stop();if not self:IsShown() then S.dock.detach();S.reminders.back();S.quests.back() end end)
  table.insert(UISpecialFrames,"DeltaSimWindow")
 end
 -- Closed while the interface was hidden, it sent no OnHide.
 if not S.frame:IsShown() then
  S.dock.detach()
  -- It had gone aside for a window of the game (Dock.lua): that one may be closed.
  if S.frame.aside and not S.frame.moved then S.frame:ClearAllPoints();S.frame:SetPoint("CENTER") end
  S.frame.aside=nil
 end
 S.dock.attach()
 S.frame:Show();front(S.frame);S.Draw();S.dock.aside()
end

-- Separate movable windows keep the game's own loot and quest windows accessible.
local function window(set,name,w,h)
 local f=CreateFrame("Frame",name,UIParent)
 set.frame=f
 f:SetFrameStrata("DIALOG");f:SetSize(w,h)
 f:SetClampedToScreen(true);f:SetMovable(true);f:EnableMouse(true)
 f:RegisterForDrag("LeftButton")
 f:SetScript("OnDragStart",function(self) self.moved=true;self:StartMoving() end)
 f:SetScript("OnDragStop",function(self) self:StopMovingOrSizing() end)
 -- The client creates it shown: its first drawing opens it, like the others.
 f:Hide()
 return f
end
local function show(set,commands,w,h)
 local f=set.frame
 f:SetScale(scaled(w,h))
 set.counts={}
 for _,v in ipairs(commands) do widget(v,set) end
 S.recycle(commands)
 for k,p in pairs(set.pools) do for j=(set.counts[k] or 0)+1,#p do p[j]:Hide() end end
 local new=not f:IsShown()
 f:Show()
 -- The followed goal is a text on the ground, not a window.
 if new and not set.flat then front(f) end
end
-- The words of the guided tour, over the character that the page hangs on, or over the one it draws.
local tourSet={pools={},counts={}}
local function renderTour()
 local w,h=S.tour.size[1],S.tour.size[2]
 local f=S.tourFrame or window(tourSet,"DeltaSimTourWindow",w,h)
 S.tourFrame=f
 f:SetFrameStrata("FULLSCREEN")
 show(tourSet,S.tour.words(),w,h)
 f:SetScale(S.frame.GetScale and S.frame:GetScale() or 1)
 if not f.moved then
  f:ClearAllPoints()
  if S.dock.active() then f:SetPoint("TOPRIGHT",S.frame,"TOPLEFT",(S.paneX or 0)-4,-130) else f:SetPoint("TOPLEFT",S.frame,"TOPLEFT",30,-130) end
 end
end
function S.paintTour()
 if not S.tour.step or not S.frame or not S.frame:IsShown() then if S.tourFrame then S.tourFrame:Hide() end;return end
 local ok,err=pcall(renderTour)
 if ok then return end
 -- Without its words the veil would only hide the page.
 S.tour.step=nil;if S.tourFrame then S.tourFrame:Hide() end
 print("|cffff948bDeltaSim|r "..tostring(err));S.Draw()
end
local function renderRoll(roll)
 if not S.rollFrame then
  S.rollFrame=window(rollSet,"DeltaSimLootWindow",S.rollSize[1],S.rollSize[2])
  S.rollFrame:SetPoint("TOPRIGHT",UIParent,"TOPRIGHT",-60,-165)
 end
 show(rollSet,S.rollLayout(roll),S.rollSize[1],S.rollSize[2])
end
function S.paintRoll(roll)
 if not roll then if S.rollFrame then S.rollFrame:Hide() end;return end
 local ok,err=pcall(renderRoll,roll)
 if not ok then
  if S.rollFrame then S.rollFrame:Hide() end
  if S.rollError~=err then print("|cffff948bDeltaSim|r "..tostring(err)) end
 end
 S.rollError=err
end
-- Beside the quest window of the game until the player moves it.
local function renderQuest(entries)
 local w,h=S.quests.size(#entries)
 local f=S.questFrame or window(questSet,"DeltaSimQuestWindow",w,h)
 S.questFrame=f
 f:SetSize(w,h)
 if not f.moved then
  f:ClearAllPoints()
  -- The client shows the portrait of some quests on that same side.
  local function open(frame) return frame and frame.IsShown and frame:IsShown() end
  local beside=open(QuestFrame) and (open(QuestModelScene) and QuestModelScene or QuestFrame)
  if beside then f:SetPoint("TOPLEFT",beside,"TOPRIGHT",8,-12)
  else f:SetPoint("LEFT",UIParent,"LEFT",420,40) end
 end
 show(questSet,S.questLayout(entries),w,h)
end
-- At the place of the group loot window, or beside it when both are open.
local function renderReminder(rows)
 local w,h=S.reminders.size(#rows)
 local f=S.reminderFrame or window(remindSet,"DeltaSimReminderWindow",w,h)
 S.reminderFrame=f
 f:SetSize(w,h)
 if not f.moved then
  local taken=S.rollFrame and S.rollFrame:IsShown()
  f:ClearAllPoints();f:SetPoint("TOPRIGHT",UIParent,"TOPRIGHT",taken and -70-S.rollSize[1] or -60,-165)
 end
 show(remindSet,S.reminderLayout(rows),w,h)
end
function S.paintReminder(rows)
 if not rows then if S.reminderFrame then S.reminderFrame:Hide() end;return end
 local ok,err=pcall(renderReminder,rows)
 if not ok then
  if S.reminderFrame then S.reminderFrame:Hide() end
  if S.reminderError~=err then print("|cffff948bDeltaSim|r "..tostring(err)) end
 end
 S.reminderError=err
end
function S.paintQuest(entries)
 if not entries then if S.questFrame then S.questFrame:Hide() end;return end
 local ok,err=pcall(renderQuest,entries)
 if not ok then
  if S.questFrame then S.questFrame:Hide() end
  if S.questError~=err then print("|cffff948bDeltaSim|r "..tostring(err)) end
 end
 S.questError=err
end
-- The followed goal is text, under the windows of the game. Tracker.lua says where and when.
local goalSet={pools={},counts={},flat=true}
local function renderTracker(goal)
 local list,w,h=S.trackerLayout(goal)
 local f=S.trackerFrame
 if not f then
  f=window(goalSet,"DeltaSimTracker",w,h);S.trackerFrame=f
  f:SetFrameStrata("LOW")
 end
 f:SetSize(w,h)
 show(goalSet,list,w,h)
 S.tracker.ready(f,goalSet.pools.hit[1])
end
function S.paintTracker(goal)
 if not goal then if S.trackerFrame then S.trackerFrame:Hide() end;return end
 local ok,err=pcall(renderTracker,goal)
 if not ok then
  if S.trackerFrame then S.trackerFrame:Hide() end
  if S.trackerError~=err then print("|cffff948bDeltaSim|r "..tostring(err)) end
 end
 S.trackerError=err
end
