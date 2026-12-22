-- A character without any help: nothing comes back by itself, every page draws, and a page that breaks
-- leaves its tabs. The clicks go through the button frames on screen, not through another layout.
local S,M=DeltaSim,DeltaSimProfiles
local W,E,T=S.workshop,S.essential,S.texts
local R=W.rooms.pieces
local function find(tip)
 for _,f in ipairs(mockFrames) do if f.shown and f.kind=="Button" and f.action and f.tip and f.tip:sub(1,#tip)==tip then return f end end
end
local function click(tip,broken)
 local f=assert(find(tip),"no button on screen: "..tip)
 f.scripts.OnClick(f,"LeftButton")
 assert(not S.drawing and S.frame:IsShown())
 if not broken then assert(not S.lastDrawError,S.lastDrawError) end
end
-- Everything drawn is usable: sizes and colours are real numbers, inside the window.
local function sound()
 local w,h=S.extent()
 for _,cmd in ipairs(S.layout()) do
  assert(cmd.w>0 and cmd.h>0 and cmd.x>=0 and cmd.y>=0 and cmd.x+cmd.w<=w+.01 and cmd.y+cmd.h<=h+.01,cmd.k)
  if cmd.k=="fill" or cmd.k=="edge" or cmd.k=="badge" then assert(#cmd.color==6 and tonumber(cmd.color,16)) end
 end
end
local function empty() for _,k in ipairs({"buffs","consumes","poisons","stones"}) do assert(not next(S.sheet[k]),k) end end
DeltaSimDB.iterations=60;DeltaSimDB.duration=15;DeltaSimDB.durationVariation=0;S.changed()
-- Taken off in the middle of a calculation, by both ways out of the room.
for j,way in ipairs({T["tab.gear"],T["room.piecesTip"]}) do
 E.lab("prep");S.Draw();S.newSeed();S.simulate(false,true);advance();assert(S.busy)
 click(T["prep.noneTip"]);empty()
 click(way);sound();empty()
 assert(not find(T["prep.noneTip"]) and not find(T["prep.raidTip"]),"a control of the last room stayed on screen")
 mockDrain(60000);empty()
 assert(S.results and S.results.dps>0 and not S.lastDrawError)
 local bare=S.results.dps
 E.lab("prep");S.Draw();click(T["prep.raidTip"]);mockDrain(60000)
 assert(S.sheet.poisons.mh and S.sheet.stones[17] and next(S.sheet.buffs) and S.results.dps>bare)
end
-- Every combination of poisons and stones on the two weapons.
local base=M.copy(S.sheet)
for mask=0,15 do
 local z=M.copy(base)
 for bit,pair in ipairs({{"poisons","mh"},{"poisons","oh"},{"stones",16},{"stones",17}}) do
  if math.floor(mask/2^(bit-1))%2==0 then z[pair[1]][pair[2]]=nil end
 end
 S.replace(z)
 for _,view in ipairs({{"prep"},{"pieces",16,"poison"},{"pieces",17,"stone"}}) do
  W.enter(view[1]);if view[2] then R.pick(view[2],view[3]) end
  S.Draw();sound()
 end
 E.navigate(1);S.Draw();sound();E.lab("prep")
end
-- A page interrupted halfway: the tabs are drawn again, nothing of the page stays, and a click repairs it.
E.navigate(1);S.Draw()
local texture;for _,f in ipairs(mockFrames) do if f.kind=="Texture" and f.shown and f.SetTexCoord then texture=f;break end end
local method=texture.SetTexCoord
texture.SetTexCoord=function(self,...) self.SetTexCoord=method;error("expected test interruption") end
click(T["tab.work"],true)
assert(S.lastDrawError and printed[#printed]:find("expected test interruption",1,true))
assert(find(T["tab.gear"]) and find(T["tab.fight"]) and find(T["tab.settings"]) and not find(T["prep.raidTip"]) and not find(T["room.setsTip"]))
click(T["tab.gear"]);sound();assert(E.page==1)
click(T["tab.work"]);sound();assert(E.page==5 and find(T["room.setsTip"]))
-- A page that fails at each drawing, while its numbers come in, says it once.
local view,lines=S.essentialView,#printed
S.essentialView=function(ui,v) if v.page~=0 then error("expected test failure") end;return view(ui,v) end
for i=1,5 do S.Draw() end
assert(#printed==lines+1 and find(T["tab.gear"]),#printed-lines);S.essentialView=view;S.Draw();sound()
echo("Empty preparation, both ways out, 16 weapon coatings on every view, redraw after a broken page OK")
