-- Exercise the button frames currently shown, not another call to layout().
local S=DeltaSim
local function find(kind,x,y)
 for _,f in ipairs(mockFrames) do
  if f.shown and f.kind==kind and f.x==x and f.y==y then return f end
 end
end
local function click(x,y,expectFailure)
 local f=assert(find("Button",x,y),"Missing button at "..x..","..y)
 f.scripts.OnClick(f,"LeftButton")
 assert(not S.drawing and S.frame:IsShown())
 if not expectFailure then assert(not S.lastDrawError,S.lastDrawError) end
end
local function checkSheet()
 assert(S.tab==1 and not S.editSlot and not S.drawing and not S.lastDrawError,S.lastDrawError)
 assert(not find("Button",234,111) and not find("EditBox",642,195))
 assert(find("Button",869,441))
 for _,cmd in ipairs(S.layout()) do
  assert(type(cmd.w)=="number" and type(cmd.h)=="number")
  assert(cmd.w>0 and cmd.h>0 and cmd.w+cmd.x<=1032 and cmd.h+cmd.y<=694)
  if cmd.k=="fill" or cmd.k=="edge" or cmd.k=="badge" then
   assert(type(cmd.color)=="string" and #cmd.color==6 and tonumber(cmd.color,16))
  end
 end
end
local function empty()
 for _,k in ipairs({"buffs","consumes","poisons","stones"}) do assert(not next(S.sheet[k]),k) end
end
-- Remove everything during an ongoing calculation. Both ways back must
-- keep the raid settings empty and retire all controls from Preparation.
S.newSeed();S.simulate(false,true)
for j=1,2 do
 click(351,60);assert(S.tab==4 and find("EditBox",642,195))
 click(234,111);empty();assert(not S.busy)
 if j==1 then click(22,60) else click(559,646) end
 checkSheet();empty()
 click(750,646)
 while advance() do end
 assert(S.results and S.results.dps>0 and not S.lastDrawError)
 click(869,441);click(22,111);click(22,60)
 checkSheet();assert(S.sheet.poisons.mh and S.sheet.stones[17])
end
local M=DeltaSimProfiles
local base=M.copy(S.sheet)
for mask=0,15 do
 local z=M.copy(base)
 for bit,pair in ipairs({{"poisons","mh"},{"poisons","oh"},{"stones",16},{"stones",17}}) do
  if math.floor(mask/2^(bit-1))%2==0 then z[pair[1]][pair[2]]=nil end
 end
 S.replace(z);S.Draw();checkSheet()
 click(351,60);click(22,60);checkSheet()
end
-- Interrupt a render halfway through. A fresh header must still permit clicks.
click(351,60)
local texture=assert(find("Texture",22,153))
local method=texture.SetColorTexture
texture.SetColorTexture=function(self,...)
 self.SetColorTexture=method
 error("expected test interruption")
end
local output=print
local logged
print=function(t) logged=t end
click(22,60,true)
print=output
assert(S.lastDrawError and logged and logged:find("expected test interruption",1,true))
assert(not find("Button",234,111) and not find("EditBox",642,195))
click(351,60);click(22,60);checkSheet()
print("Empty preparation, both return buttons, 16 weapon coating combinations and redraw recovery OK")

