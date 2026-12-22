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
local over={label=true,icon=true,mini=true,art=true,decal=true,badge=true,skin6=true,skin7=true}
-- out holds the commands of the page. X, Y are the corner of the panel, docked: the character of the
-- game stands beside it.
function Z.draw(ui,out,X,Y,docked)
 local s=steps[Z.step]
 if not s then return end
 local wide,high=S.extent()
 local x,y,w,h=X+s.x,Y+s.y,s.w,s.h
 if s.key=="fight" and low() then x,w=X+14,788 end
 local text=T("tour."..s.key..(s.key=="sheet" and docked and "Docked" or low() and S.texts["tour."..s.key.."Low"] and "Low" or "Text"))
 -- The words never cover what they speak about: beside it, else under it, else above it.
 local BW=math.min(400,x-X-22)
 local beside=BW>=300
 if not beside then BW=400 end
 local lines=F.rows(text,14,BW-40,7)
 local BH=98+lines*18
 local bx,by=x-BW-14,math.min(y+40,Y+580-BH)
 if not beside then
  bx=math.max(X+8,math.min(x+w-BW,x+w/2-BW/2))
  by=y+h+14
  if by+BH>high-10 then by=y-BH-14 end
 end
 -- Nothing of the page shows through the words.
 for j=#out,1,-1 do
  local c=out[j]
  local under=c.x<bx+BW and c.x+c.w>bx and c.y<by+BH and c.y+c.h>by
  if c.k=="hit" or c.k=="input" or under and over[c.k] then table.remove(out,j)
  elseif c.k=="label" and (c.x+c.w/2<x or c.x+c.w/2>x+w or c.y+c.h/2<y or c.y+c.h/2>y+h) then
   c.color,c.shadow=dim(c.color or "FFFFFF"),nil
   c.text=c.text:gsub("|cff%x%x%x%x%x%x",""):gsub("|r","")
  elseif c.k=="icon" and (c.x<x or c.x>x+w or c.y<y or c.y>y+h) then c.dim=true end
 end
 local function veil(a,b,c,d) if c>.5 and d>.5 then F.stretch(ui,"skin7","gloss",a,b,c,d,"0A0908",.62) end end
 veil(0,0,wide,y);veil(0,y+h,wide,high-y-h);veil(0,y,x,h);veil(x+w,y,wide-x-w,h)
 for _,q in ipairs({{x,y,w,2},{x,y+h-2,w,2},{x,y,2,h},{x+w-2,y,2,h}}) do F.stretch(ui,"skin7","gloss",q[1],q[2],q[3],q[4],"FFD21A") end
 ui.add("badge",bx,by,BW,BH,{color="14110E"})
 for _,q in ipairs({{bx,by,BW,2},{bx,by+BH-2,BW,2},{bx,by,2,BH},{bx+BW-2,by,2,BH}}) do F.stretch(ui,"skin7","gloss",q[1],q[2],q[3],q[4],"A08A55") end
 F.text(ui,bx+20,by+12,BW-100,28,T("tour."..s.key),F.gold,18)
 F.text(ui,bx+BW-80,by+12,60,28,T("tour.step",Z.step,#steps),F.dim,13,"RIGHT")
 F.text(ui,bx+20,by+42,BW-40,lines*18,text,F.ink,14,nil,lines)
 local function button(a,b,label,fn,kind)
  F.stretch(ui,"skin7",kind=="red" and "button_red" or "button_dark",a,by+BH-46,b,32)
  F.text(ui,a+4,by+BH-46,b-8,32,label,kind=="red" and "FFE28A" or "EFE8DA",14,"CENTER")
  ui.hit(a,by+BH-46,b,32,fn,label)
 end
 local slim=BW<370
 local onward=slim and 104 or 120
 button(bx+(slim and 16 or 20),slim and 84 or 110,T("tour.leave"),Z.stop)
 if Z.step>1 then button(bx+BW-(slim and 206 or 250),slim and 80 or 100,T("tour.back"),function() go(-1) end) end
 button(bx+BW-onward-(slim and 16 or 20),onward,T(Z.step==#steps and "tour.finish" or "tour.next"),function() go(1) end,"red")
end
