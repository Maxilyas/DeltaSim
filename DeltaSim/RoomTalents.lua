-- Second room of the workshop: the three trees, what each invested talent is worth, and the known
-- builds side by side. The worth of a talent is the damage lost without all its points.
local S,M,C=DeltaSim,DeltaSimProfiles,DeltaSimCharacter
local F,T,B,W=S.native,S.text,S.bench,S.workshop
local R={first=1,needs="simulation"}
W.rooms.talents=R
local trees=DeltaSimData.talentTrees
local names=S.mana and S.mana.trees or {"Assassinat","Combat","Finesse"}
local MAX=51
local function auto(b)
 b.needsTalents,b.fallback=nil,nil
 b.options.backstab,b.options.useSnD=nil,nil
 if S.mana then S.mana.auto(b) end
end
local H=S.companion
local function label(v) return H.spell(v.spell,v.name) end
-- Below level 60 no fight measures a talent: the room shows the way to a build instead.
local function walking() return S.live and S.live.level<60 end

-- ---- what is measured
local function pointRows()
 local rows,by={},{}
 local b=S.sheet
 local free=M.points(b.talents)<MAX
 for _,tr in ipairs(trees) do
  for _,v in ipairs(tr.talents) do
   local n=b.talents[v.key]
   local row
   if n and n>0 then
    -- A tree with a hole in it is not legal, but it can be fought with: that is the question.
    row={key="t"..v.key..n,base=function(z) z.loose=true;z.talents[v.key]=nil end,apply=function(z) z.talents[v.key]=n end}
   elseif free then
    local z=M.copy(b)
    if M.rank(z,v,1) then row={key="n"..v.key,next=true,apply=function(q) q.talents[v.key]=1 end} end
   end
   if row then rows[#rows+1]=row;by[v.key]=row end
  end
 end
 return rows,by
end
local function models()
 local list={}
 local function model(name,code,talents,options)
  list[#list+1]={key="m"..code..(options and options.style or ""),name=name,text=H.split(talents),code=code,talents=talents,
   apply=function(b) b.talents=M.copy(talents);auto(b);if options then b.options=M.copy(options) end end}
 end
 local live=S.live
 if live and next(live.talents or {}) and not live.unreadable and M.validTalents(live.talents) then model(T("talent.mine"),C.TalentString(live.talents),live.talents) end
 for _,b in ipairs(H.builds()) do model(b.name,b.code,b.talents,b.options) end
 return list
end
-- What the same character would do as another people. The class decides which ones exist.
local peoples={Human="Humain",Dwarf="Nain",NightElf="Elfe de la nuit",Gnome="Gnome",Orc="Orc",Undead="Mort-vivant",Troll="Troll",
 HighOrderSkyborne="Skyborne du Haut Ordre",WindshaperSkyborne="Skyborne Forgevent"}
local function races()
 local list={}
 for _,race in ipairs(M.races) do
  list[#list+1]={key="r"..race,race=race,name=peoples[race] or race,text=race==S.live.race and T("talent.myRace") or "",code="",apply=function(b) b.race=race end}
 end
 return list
end
R.people=function(race) return peoples[race] or race end
local function current() return C.TalentString(S.sheet.talents) end
local function rows()
 if R.races then
  local id="talents|races"
  if not B.current(id) then
   R.id,R.rows=id,races()
   for _,row in ipairs(R.rows) do row.fixed=row.race==S.sheet.race and {n=0,delta=0,margin=0,same=true} or nil end
   B.show(id,R.rows)
  end
  return R.rows
 end
 if R.models then
  local id="talents|models"
  if R.id~=id or R.stamp~=#(S.state.saved or {}) then R.id,R.stamp,R.rows=id,#(S.state.saved or {}),models() end
  if not B.current(id) then
   for _,row in ipairs(R.rows) do row.fixed=row.code==current() and {n=0,delta=0,margin=0,same=true} or nil;row.error=nil end
   B.show(id,R.rows)
  end
  return R.rows
 end
 local id="talents|points|"..current()
 if R.id~=id then R.id=id;R.rows,R.by=pointRows() end
 if not B.current(id) then B.show(id,R.rows) end
 return R.rows
end
function R.enter() R.models,R.races,R.view=nil,nil,nil end

-- ---- drawing
local CELL,ICON=60,36
-- Where each talent stands in its tree, and what leads from one to the other.
local function branches(ui,tr,talents,x,y,step)
 local at={}
 for _,v in ipairs(tr.talents) do at[v.key]={x+14+v.col*CELL,y+32+v.row*step} end
 for _,v in ipairs(tr.talents) do
  local from,to=at[DeltaSimPrereqs[v.key]],at[v.key]
  if from then
   local color=(talents[v.key] or 0)>0 and "A08A55" or "4A4338"
   -- Under the number of the first talent, then down to the second one.
   local top=from[2]+ICON+15
   if from[1]~=to[1] then
    ui.add("fill",math.min(from[1],to[1])+ICON/2,to[2]+ICON/2-1,math.abs(to[1]-from[1]),2,{color=color})
    ui.add("fill",from[1]+ICON/2-1,top,2,math.max(1,to[2]+ICON/2-top),{color=color})
   else ui.add("fill",from[1]+ICON/2-1,top,2,math.max(1,to[2]-top),{color=color}) end
  end
 end
 return at
end
local function tree(ui,j,tr,x,y,w,h)
 local b=S.sheet
 F.well(ui,x,y,w,h)
 F.text(ui,x+12,y+4,w-90,24,names[j],F.gold,15)
 F.text(ui,x+w-80,y+4,70,24,T(M.points(b.talents,j)>1 and "talent.points" or "talent.point",M.points(b.talents,j)),F.dim,13,"RIGHT")
 local at=branches(ui,tr,b.talents,x,y,52)
 for _,v in ipairs(tr.talents) do
  local p=at[v.key]
  local n=b.talents[v.key] or 0
  local color=n==v.max and F.gold or n>0 and F.tone.up or "5F574A"
  F.stretch(ui,"skin4","rim",p[1],p[2],ICON,ICON,color)
  ui.icon(p[1]+3,p[2]+3,ICON-6,nil,v.spell,n==0)
  F.stretch(ui,"skin6","plate",p[1]+13,p[2]+24,24,13)
  F.text(ui,p[1]+13,p[2]+23,24,14,n.."/"..v.max,n>0 and color or F.dim,10,"CENTER")
  local row=R.by and R.by[v.key]
  local value=row and row.value
  if row and not row.error and not B.blocked then
   local text=value and (math.abs(value.delta)<.05 and "=" or W.number(value.delta)) or "…"
   local face=B.face(value)
   F.text(ui,p[1]-10,p[2]+ICON,ICON+20,15,text,value and value.n>=B.firm and math.abs(value.delta)>=.05 and F.tone[face] or F.dim,12,"CENTER")
  end
  local name=label(v)
  local need=DeltaSimPrereqs[v.key]
  local tip=name.."   "..n.."/"..v.max
  if value then tip=tip.."\n"..T(row.next and "talent.next" or "talent.worth",W.explain(value)) end
  if need and n==0 then tip=tip.."\n"..T("talent.need",need) end
  tip=tip.."\n"..T("talent.how")
  local area=ui.hit(p[1]-4,p[2]-2,ICON+8,ICON+4,function(button)
   local z=M.copy(b)
   local ok,err=M.rank(z,v,button=="RightButton" and -1 or 1)
   if ok then W.change(function(q) M.rank(q,v,button=="RightButton" and -1 or 1);q.needsTalents,q.fallback=nil,nil;if S.mana then S.mana.auto(q) end end) else S.message=err end
  end,tip,nil,nil,v.spell)
  area.nativeTip=tip:gsub("^[^\n]*\n","",1)
 end
end
local function code(ui,x,y,w)
 F.input(ui,x,y,w,30,"talents",current(),function(text)
  local talents=C.ParseTalentString(text)
  local ok,err=M.validTalents(talents)
  if not ok then S.message=err or T("talent.wrong");return end
  W.change(function(b) b.talents=talents;auto(b) end,T("talent.read"))
 end)
 ui.hit(x+w+2,y,22,30,nil,T("talent.codeTip"))
 F.text(ui,x+w+2,y,22,30,"?",F.gold,15,"CENTER")
end
local function line(ui,row,x,y,w,full)
 local v=row.value
 local on=v and v.same
 if on then F.well(ui,x,y,w,W.LINE-3,true) end
 F.text(ui,x+14,y+2,w-300,22,F.fit(row.name,14,w-300),F.ink,14)
 F.text(ui,x+14,y+23,w-300,18,row.text,F.dim,12)
 if on then F.text(ui,x+w-200,y,190,W.LINE-4,T("talent.now"),"9FD8FF",13,"RIGHT")
 elseif not B.blocked then W.value(ui,v,x+w-8,y,W.LINE-4,full) end
 ui.hit(x,y,w,W.LINE-3,function() if not on then W.change(row.apply,T(row.race and "talent.raceTaken" or "talent.taken",row.name)) end end,row.name..(row.text~="" and "\n"..row.text or "")..(row.code~="" and "\n"..row.code or "")..(v and not on and "\n"..W.explain(v) or ""))
end

-- ---- below level 60: where to arrive, and the next points on the way there
local CHECK="|TInterface\\AddOns\\DeltaSim\\Art\\tick.tga:13:13:0:0:64:64:0:64:0:64:16:36:18|t"
local NEXT=3
-- Three signs in a tree: a check for what is right, a numbered light for what comes next, amber for the
-- points that lead elsewhere. order gives the number of a talent.
local function way(ui,j,tr,x,y,w,h,have,goal,order)
 F.well(ui,x,y,w,h)
 F.text(ui,x+12,y+4,w-90,24,names[j],F.gold,15)
 -- What is already placed on the way: a point that leads elsewhere does not count.
 local n,all=0,M.points(goal,j)
 for _,v in ipairs(tr.talents) do n=n+(all>0 and math.min(have[v.key] or 0,goal[v.key] or 0) or have[v.key] or 0) end
 F.text(ui,x+w-80,y+4,70,24,all>0 and T("road.count",n,all) or T(n>1 and "talent.points" or "talent.point",n),F.dim,13,"RIGHT")
 local at=branches(ui,tr,next(goal) and goal or have,x,y,47)
 for _,v in ipairs(tr.talents) do
  local p=at[v.key]
  local own,aim,turn=have[v.key] or 0,goal[v.key] or 0,order[v.key]
  local lost=own>aim and next(goal)~=nil
  local right=own>0 and own==aim
  if turn then F.stretch(ui,"skin4","select",p[1]-9,p[2]-9,ICON+18,ICON+18,nil,turn==1 and 1 or .45) end
  F.stretch(ui,"skin5","rim",p[1],p[2],ICON,ICON,lost and F.tone.same or right and F.tone.up or turn and F.gold or (aim>0 or own>0) and "C4BCAE" or "3F3A31")
  ui.icon(p[1]+3,p[2]+3,ICON-6,nil,v.spell,own==0 and aim==0)
  if own>0 or aim>0 then
   F.stretch(ui,"skin6","plate",p[1]+13,p[2]+24,24,13)
   F.text(ui,p[1]+13,p[2]+23,24,14,own.."/"..(lost and v.max or aim>0 and aim or v.max),lost and F.tone.same or right and F.tone.up or F.ink,10,"CENTER")
  end
  if turn or right then
   F.stretch(ui,"skin6","disc",p[1]-8,p[2]-8,18,18,right and "4FD35C" or "FFD21A")
   F.text(ui,p[1]-8,p[2]-8,18,18,right and CHECK or turn,"1C1916",12,"CENTER").shadow=false
  elseif lost then F.text(ui,p[1]-10,p[2]+ICON-1,ICON+20,13,T("road.away"),F.tone.same,10,"CENTER") end
  local name,need=label(v),DeltaSimPrereqs[v.key]
  local tip=name.."   "..own.."/"..v.max
  if turn==1 then tip=tip.."\n"..T("road.isNext") end
  if aim>0 then tip=tip.."\n"..T(aim>1 and "road.aims" or "road.aim",aim) elseif lost then tip=tip.."\n"..T("road.isAway") end
  if need and own==0 then tip=tip.."\n"..T("talent.need",need) end
  tip=tip.."\n"..T("road.edit")
  local area=ui.hit(p[1]-4,p[2]-2,ICON+8,ICON+4,function(button) S.message=H.edit(v,button=="RightButton" and -1 or 1) end,tip,nil,nil,v.spell)
  area.nativeTip=tip:gsub("^[^\n]*\n","",1)
 end
end
-- One sentence for the way, and what is still open.
local function band(ui,X,y,w,road)
 F.well(ui,X,y,w,66,road~=nil)
 local free=H.unspent()
 local right=free and free>0 and T(free>1 and "road.frees" or "road.free",free) or nil
 local room=w-28-(right and 150 or 0)
 if right then F.text(ui,X+w-160,y,146,66,right,F.gold,15,"RIGHT") end
 if not road then
  F.text(ui,X+14,y+9,room,24,T(H.lost() and "road.lost" or "road.none"),F.ink,15)
  F.text(ui,X+14,y+34,room,18,T("road.noneText"),F.dim,13)
  return
 end
 F.text(ui,X+14,y+3,room,24,F.fit(T("road.to",road.target.name)..(road.extra>0 and "   |cff"..F.tone.same:lower()..T(road.extra>1 and "road.extras" or "road.extra",road.extra).."|r" or ""),15,room),F.ink,15)
 local text
 if not road.have then text=T("road.unread")
 elseif road.done then text=T("road.done")
 else text=T("road.next",table.concat(H.upcoming(road,8),", ")) end
 F.text(ui,X+14,y+26,room,18,F.fit(text,13,room),"E4DCCB",13)
 if road.have and not road.done then F.text(ui,X+14,y+44,room,18,T("road.order"),F.dim,12) end
end
local function destinations(ui,X,Y,w,h,road)
 local list,have=H.builds(),H.learned()
 local target=H.target()
 for _,b in ipairs(list) do
  b.key=b.code..(b.options and b.options.style or "")
  local common=0
  for key,n in pairs(have or {}) do common=common+math.min(n,b.talents[key] or 0) end
  b.common=have and common or nil
  b.on=target and target.code==b.code and target.name==b.name or nil
 end
 if target then
  local known=false
  for _,b in ipairs(list) do known=known or b.on end
  if not known then table.insert(list,1,{name=target.name,code=target.code,talents=target.talents,options=target.options,on=true,key="mine"}) end
 end
 F.text(ui,X+4,Y,w-8,26,T("road.question"),F.gold,16)
 F.text(ui,X+4,Y+24,w-8,20,T("road.questionText"),F.dim,13)
 local spent=have and M.points(have) or 0
 W.window(ui,R,list,X,Y+50,w,h-90,function(b,x,y,wide)
  if b.on then F.well(ui,x,y,wide,W.LINE-3,true) end
  local text=b.common and spent>0 and T(b.common==spent and (spent>1 and "road.all" or "road.allOne") or "road.common",b.common,spent) or ""
  F.text(ui,x+14,y+2,wide-300,22,F.fit(b.name,15,wide-300),F.ink,15)
  local main,most=1,0
  for j=1,#trees do if M.points(b.talents,j)>most then main,most=j,M.points(b.talents,j) end end
  local weapon=b.talents.Mutilate and T("road.daggers") or b.options and b.options.backstab and T("road.dagger")
  F.text(ui,x+14,y+23,wide-300,18,H.split(b.talents).."   ·   "..T("road.main",names[main])..(weapon and "   ·   "..weapon or ""),F.dim,12)
  F.text(ui,x+wide-290,y,276,W.LINE-4,b.on and T("road.chosen") or text,b.on and F.gold or b.common==spent and F.tone.up or F.dim,13,"RIGHT")
  ui.hit(x,y,wide,W.LINE-3,function() H.choose(b);R.view="trees";S.message=T("road.taken",b.name) end,b.name.."\n"..T("road.pick").."\n"..b.code)
 end)
end
local function walk(ui,X,Y,w,h)
 local road=H.road()
 local listed=R.view=="list" or R.view==nil and not road
 local y=Y+h-32
 F.button(ui,X,y,168,30,T(listed and "talent.trees" or road and "road.change" or "road.open"),function() R.view,R.first=listed and "trees" or "list",1 end,(listed or not road) and "red" or "dark",T("road.openTip"),13)
 if road then F.button(ui,X+174,y,96,30,T("road.forget"),function() H.choose(nil);R.view="trees";S.message=nil end,"dark",T("road.forgetTip"),13) end
 F.input(ui,X+290,y,w-316,30,"road",road and road.target.code or "",function(text)
  if text=="" then H.choose(nil);return end
  local talents=C.ParseTalentString(text)
  local ok,err=M.validTalents(talents)
  if not ok or not next(talents) then S.message=err or T("talent.wrong");return end
  H.choose({name=T("road.own"),code=C.TalentString(talents)});R.view="trees";S.message=T("road.read")
 end,nil,T("road.code"))
 ui.hit(X+w-24,y,22,30,nil,T("road.codeTip"))
 F.text(ui,X+w-24,y,22,30,"?",F.gold,15,"CENTER")
 if listed then destinations(ui,X,Y,w,h,road);return end
 local order,n={},0
 for _,step in ipairs(road and road.steps or {}) do
  if n<NEXT and not order[step.talent.key] then n=n+1;order[step.talent.key]=n end
 end
 local wide=(w-12)/3
 for j,tr in ipairs(trees) do way(ui,j,tr,X+(j-1)*(wide+6),Y,wide,364,road and road.have or H.learned() or {},road and road.target.talents or {},order) end
 band(ui,X,Y+368,w,road)
end
function R.draw(ui,X,Y,w,h)
 if walking() then walk(ui,X,Y,w,h);return end
 local list=rows()
 local y=Y+h-32
 local listed=R.models or R.races
 F.button(ui,X,y,112,30,T(R.models and "talent.trees" or "talent.models"),function() R.models,R.races,R.first=not R.models or nil,nil,1 end,R.models and "red" or "dark",T("talent.modelsTip"),13)
 F.button(ui,X+118,y,72,30,T("talent.race"),function() R.races,R.models,R.first=not R.races or nil,nil,1 end,R.races and "red" or "dark",T("talent.raceTip",R.people(S.sheet.race)),13)
 F.button(ui,X+196,y,102,30,T("talent.back"),function() W.change(function(b) b.talents=M.copy(S.live.talents);b.options=M.copy(S.live.options);auto(b);b.needsTalents=S.live.unreadable end) end,"dark",T("talent.backTip"),13)
 F.button(ui,X+304,y,64,30,T("talent.clear"),function() W.change(function(b) b.talents={};auto(b) end) end,"dark",nil,13)
 local spent=M.points(S.sheet.talents)
 -- One point a level from the tenth on: a leveling character prepares its last tree.
 local owned=math.max(0,S.live.level-9)
 F.text(ui,X+374,y,96,30,T("talent.spent",spent,MAX),spent==MAX and F.ink or F.tone.same,13,"CENTER")
 ui.hit(X+374,y,96,30,nil,T(owned<MAX and "talent.owned" or "talent.how",S.live.level,owned))
 code(ui,X+474,y,w-500)
 if listed then
  local sorted={}
  for _,row in ipairs(list) do if not row.error then sorted[#sorted+1]=row end end
  table.sort(sorted,function(a,b)
   local u,v=a.value,b.value
   if (u~=nil)~=(v~=nil) then return u~=nil end
   if u and u.delta~=v.delta then return u.delta>v.delta end
   return a.key<b.key
  end)
  R.shown=sorted
  F.text(ui,X+4,Y,w-8,26,T(R.races and "talent.racesNote" or "talent.modelsNote"),F.dim,13)
  W.window(ui,R,sorted,X,Y+30,w,h-70,function(...) line(ui,...) end)
 else
  R.shown=list
  local wide=(w-12)/3
  for j,tr in ipairs(trees) do tree(ui,j,tr,X+(j-1)*(wide+6),Y,wide,h-40) end
  B.look(list)
 end
end
