-- Five steps the first time the window opens, each on the real page. Any click outside does nothing:
-- the player reads, goes on, or leaves for good. The settings can start it again.
local S=DeltaSim
local F,T=S.native,S.text
local Z={}
S.tour=Z
-- What each step shows: a page, and the rectangle it speaks about inside the panel (0,0 is its corner).
local steps={
 {key="sheet",page=1,x=14,y=60,w=788,h=62},
 {key="answer",page=1,x=348,y=124,w=458,h=456},
 {key="try",page=1,x=348,y=516,w=458,h=64},
 {key="goals",page=2,x=14,y=60,w=788,h=294},
 {key="fight",page=1,x=300,y=582,w=506,h=48},
}
Z.count=#steps
function Z.start()
 Z.step=1;S.essential.navigate(1);S.essential.enter(1)
end
function Z.stop()
 Z.step=nil;DeltaSimDB.tour=nil
 -- The card of a level waited behind the steps.
 if S.reminders then S.reminders.draw() end
end
-- A character that DeltaSim cannot answer yet would only see empty boxes.
function Z.opening()
 if DeltaSimDB and DeltaSimDB.tour and not Z.step and S.live and S.sheet then Z.start() end
end
-- Below level 60 the bar holds one sentence instead of the three fights: the frame takes it whole. The roles, for a
-- character that nothing fights for, are there at any level.
local function low() return S.facts.available() and S.engine~=nil end
local function go(way)
 local n=Z.step+way
 if n<1 then return elseif n>#steps then Z.stop();S.essential.navigate(1);return end
 Z.step=n;S.essential.navigate(steps[n].page);S.essential.enter(steps[n].page)
end
-- Texts lie above every texture: they are dimmed one by one, the rest goes under a veil.
local function dim(color)
 local out=""
 for i=1,5,2 do out=out..string.format("%02X",math.floor(tonumber(color:sub(i,i+1),16)*.32)) end
 return out
end
-- out holds the commands of the page. X, Y are the corner of the panel. The page only shows what the words speak about:
-- they stand in a window of their own, over the character, and hide nothing.
function Z.draw(ui,out,X,Y)
 local s=steps[Z.step]
 if not s then return end
 local wide,high=S.extent()
 local x,y,w,h=X+s.x,Y+s.y,s.w,s.h
 if s.key=="fight" and low() then x,w=X+14,788 end
 for j=#out,1,-1 do
  local c=out[j]
  if c.k=="hit" or c.k=="input" then table.remove(out,j)
  elseif c.k=="label" and (c.x+c.w/2<x or c.x+c.w/2>x+w or c.y+c.h/2<y or c.y+c.h/2>y+h) then
   c.color,c.shadow=dim(c.color or "FFFFFF"),nil
   c.text=c.text:gsub("|cff%x%x%x%x%x%x",""):gsub("|r","")
  elseif c.k=="icon" and (c.x<x or c.x>x+w or c.y<y or c.y>y+h) then c.dim=true end
 end
 local function veil(a,b,c,d) if c>.5 and d>.5 then F.stretch(ui,"skin7","gloss",a,b,c,d,"0A0908",.62) end end
 veil(0,0,wide,y);veil(0,y+h,wide,high-y-h);veil(0,y,x,h);veil(x+w,y,wide-x-w,h)
 for _,q in ipairs({{x,y,w,2},{x,y+h-2,w,2},{x,y,2,h},{x+w-2,y,2,h}}) do F.stretch(ui,"skin7","gloss",q[1],q[2],q[3],q[4],"FFD21A") end
end
-- The words: always the same window at the same place, so that "Suivant" never moves away from the mouse.
local WIDE,TALL,EDGE=388,356,16
Z.size={WIDE,TALL}
function Z.words()
 return S.compose(function(ui)
  local s=steps[Z.step]
  local out=EDGE
  local w=WIDE-2*out
  F.window(ui,out,out,w,TALL-2*out,T("tour."..s.key),T("tour.step",Z.step,#steps))
  -- Under each piece of a role that nothing fights for stands its item level too.
  local early=low() or s.key=="sheet" and S.facts.available()
  local text=T("tour."..s.key..(S.beta.on() and S.texts["tour."..s.key.."Beta"] and "Beta" or early and S.texts["tour."..s.key.."Low"] and "Low" or "Text"))
  local hint=s.key=="answer" and S.beta.hint()
  if hint then text=text.."\n"..hint end
  -- One block for each idea, from the top.
  local at=out+72
  for part in text:gmatch("[^\n]+") do
   local rows=F.rows(part,15,w-46,8)
   F.text(ui,out+22,at,w-44,rows*19,F.lay(part,15,w-46,rows),F.ink,15,nil,rows);at=at+rows*19+14
  end
  local y=TALL-out-52
  local last=Z.step==#steps
  if not last then F.button(ui,out+18,y,96,34,T("tour.leave"),Z.stop,"dark") end
  if Z.step>1 then F.button(ui,out+w-238,y,96,34,T("tour.back"),function() go(-1) end,"dark") end
  F.button(ui,out+w-136,y,118,34,T(last and "tour.finish" or "tour.next"),function() go(1) end,"red")
 end)
end
