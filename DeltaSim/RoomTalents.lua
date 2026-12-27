-- Second room of the workshop: the three trees, what each invested talent is worth, the search of the best ones, and
-- the known builds side by side. The worth of a talent is the damage lost without all its points.
local S,M,C=DeltaSim,DeltaSimProfiles,DeltaSimCharacter
local F,T,B,W=S.native,S.text,S.bench,S.workshop
local R={first=1,needs="simulation"}
W.rooms.talents=R
local trees=DeltaSimData.talentTrees
local function title(j) return T("tree."..S.class.key.."."..j) end
local MAX=51
local function auto(b)
 b.needsTalents,b.fallback=nil,nil
 b.options.backstab,b.options.useSnD=nil,nil
 if S.mana then S.mana.auto(b) end
end
local H=S.companion
local function label(v) return H.spell(v.spell,v.name) end
-- Below level 60 no fight measures a talent, nor ever for a class without an engine: the room shows the way to a
-- build instead.
local function walking() return S.live and (S.live.level<60 or not S.engine) end
R.walking=walking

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
 for _,b in ipairs(H.builds(true)) do model(b.name,b.code,b.talents,b.options) end
 return list
end
-- What the same character would do as another people. The class decides which ones exist.
function R.people(race) return S.texts["race."..race] or race end
local function races()
 local list={}
 for _,race in ipairs(M.races) do
  list[#list+1]={key="r"..race,race=race,name=R.people(race),text=race==S.live.race and T("talent.myRace") or "",code="",apply=function(b) b.race=race end}
 end
 return list
end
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
-- Four views at level 60: the trees, the best talents (Search.lua), the known builds, the races.
local tabs={{"trees","talent.trees","talent.treesTip"},{"best","seek.tab","seek.tabTip"},{"models","talent.models","talent.modelsTip"},{"races","talent.race"}}
local function current_view() return R.models and "models" or R.races and "races" or R.best and "best" or "trees" end
function R.show(key)
 if key~="best" then S.search.stop() end
 R.models,R.races,R.best,R.first=key=="models" or nil,key=="races" or nil,key=="best" or nil,1
end
function R.enter() R.models,R.races,R.best,R.view=nil,nil,nil,nil end
function R.leave() S.search.stop() end
local hints={best="seek.hint",models="talent.modelsHint",races="talent.racesHint"}
function R.hint() local key=not walking() and hints[current_view()];return key and T(key) end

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
 F.text(ui,x+12,y+4,w-90,24,title(j),F.gold,15)
 F.text(ui,x+w-80,y+4,70,24,T(S.many(M.points(b.talents,j)) and "talent.points" or "talent.point",M.points(b.talents,j)),F.dim,13,"RIGHT")
 local at=branches(ui,tr,b.talents,x,y,51)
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
   local text,shade=W.note(value)
   F.text(ui,p[1]-10,p[2]+ICON,ICON+20,15,text,shade,12,"CENTER")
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
  if value then area.answer=W.answer(value,{notes=(need and n==0 and T("talent.need",need).."\n" or "")..T("talent.how")},nil,nil,row.next and "talent.next" or "talent.worth") end
 end
end
local function code(ui,x,y,w)
 F.input(ui,x,y,w,30,"talents",current(),function(text)
  local talents=C.ParseTalentString(text)
  local ok,err=M.validTalents(talents)
  if not ok then S.message=err or T("talent.wrong");return end
  W.change(function(b) b.talents=talents;auto(b) end,T("talent.read"))
 end)
 F.help(ui,x+w+5,y+6,18,T("talent.codeTip"))
end
local function line(ui,row,x,y,w,full)
 local v=row.value
 local on=v and v.same
 if on then F.well(ui,x,y,w,W.LINE-3,true) end
 F.text(ui,x+14,y+2,w-300,22,F.fit(row.name,14,w-300),F.ink,14)
 F.text(ui,x+14,y+23,w-300,18,row.text,F.dim,12)
 if on then F.text(ui,x+w-200,y,190,W.LINE-4,T("talent.now"),"9FD8FF",13,"RIGHT")
 elseif not B.blocked then W.value(ui,v,x+w-8,y,W.LINE-4,full) end
 ui.hit(x,y,w,W.LINE-3,function() if not on then W.change(row.apply,T(row.race and "talent.raceTaken" or "talent.taken",row.name)) end end,row.name..(row.text~="" and "\n"..row.text or "")..(row.code~="" and "\n"..row.code or "")..(v and not on and "\n"..W.explain(v) or "")).answer=v and not on and W.answer(v,{notes=row.text..(row.code~="" and "\n"..row.code or "")}) or nil
end

-- ---- below level 60: where to arrive, and the next points on the way there
local CHECK="|TInterface\\AddOns\\DeltaSim\\Art\\tick.tga:13:13:0:0:64:64:0:64:0:64:16:36:18|t"
local NEXT=3
-- With the beta on, what the next point of a talent adds to the DPS of his level, from fights of its own (Beta.lua). Every talent that can
-- take a point today has its number, on the way or not: {delta, margin}, false until it is known, nil for those that wait.
local opened
-- He takes a point away from his build, or moves one: what these talents would do today instead of his, once they need no more points
-- than he has. A build for level 60 waits. Nil without a question, false until it is known.
local tried
local function trial(road)
 if not S.beta.on() or not road or not road.have or road.extra==0 or M.points(road.target.talents)>M.points(road.have)+(H.unspent() or 0) then return end
 local key=S.version.."|"..C.TalentString(road.have).."|"..road.target.code
 if not tried or tried.key~=key then
  local z=M.copy(S.loot.baseline());z.talents=M.copy(road.target.talents)
  tried={key=key,sheet=z}
 end
 return S.beta.tell(S.loot.baseline(),tried.sheet,16,"talent/plan") or false
end
R.trial=trial
local function worth(v,have)
 if not S.beta.on() then return end
 local key=S.version.."|"..C.TalentString(have)
 if not opened or opened.key~=key then opened={key=key,list={}} end
 local z=opened.list[v.key]
 if z==nil then
  z=M.copy(S.loot.baseline());z.talents=M.copy(have)
  if not M.rank(z,v,1) then z=false end
  opened.list[v.key]=z
 end
 return z and (S.beta.tell(S.loot.baseline(),z,16,"talent/"..v.key) or false) or nil
end
R.worth=worth
-- Three signs in a tree: a check for what is right, a numbered light for what comes next, amber for the
-- points that lead elsewhere. order gives the number of a talent.
local function way(ui,j,tr,x,y,w,h,have,goal,order)
 F.well(ui,x,y,w,h)
 F.text(ui,x+12,y+4,w-90,24,title(j),F.gold,15)
 -- What is already placed on the way: a point that leads elsewhere does not count.
 local n,all=0,M.points(goal,j)
 for _,v in ipairs(tr.talents) do n=n+(all>0 and math.min(have[v.key] or 0,goal[v.key] or 0) or have[v.key] or 0) end
 F.text(ui,x+w-80,y+4,70,24,all>0 and T("road.count",n,all) or T(S.many(n) and "talent.points" or "talent.point",n),F.dim,13,"RIGHT")
 local at=branches(ui,tr,next(goal) and goal or have,x,y,47)
 -- The word under a point that leads elsewhere leaves its corner to the sign of the talent just below.
 local function crowded(v)
  for _,q in ipairs(tr.talents) do
   if q.col==v.col and q.row==v.row+1 then return order[q.key]~=nil or (have[q.key] or 0)>0 and have[q.key]==goal[q.key] end
  end
 end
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
  elseif lost then F.text(ui,p[1]-10,p[2]+ICON-1,ICON+20,13,T("road.away"),F.tone.same,10,crowded(v) and "RIGHT" or "CENTER") end
  local name,need=label(v),DeltaSimPrereqs[v.key]
  local tip=name.."   "..own.."/"..v.max
  local gain=worth(v,have)
  if gain~=nil and not lost then
   -- On the corner of its picture, away from the lights of the way. Nothing to add, nothing to read.
   if not gain or math.abs(gain.delta)>=.05 then
    local text,wide=gain and W.number(gain.delta) or "…",30
    if gain and F.width(text,11)>27 then wide=math.ceil(F.width(text,11))+4 end
    F.stretch(ui,"skin6","plate",p[1]+ICON+3-wide,p[2]-4,wide,14)
    F.text(ui,p[1]+ICON+3-wide,p[2]-5,wide,15,text,gain and math.abs(gain.delta)>gain.margin and F.tone[gain.delta>0 and "up" or "down"] or F.dim,11,"CENTER")
   end
   if gain then tip=tip.."\n"..T("road.worth",S.facts.text(gain)) end
  end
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
 local gain=trial(road)
 if gain~=nil then
  local clear=gain and math.abs(gain.delta)>gain.margin
  F.text(ui,X+14,y+44,room,18,T("road.trial",gain and S.facts.text(gain) or "…"),clear and F.tone[gain.delta>0 and "up" or "down"] or F.dim,13)
 elseif road.have and not road.done then F.text(ui,X+14,y+44,room,18,T(road.measured and "road.measured" or "road.order")..(S.beta.on() and " "..T("road.points") or ""),F.dim,12) end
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
 -- The one that keeps the most of the points already placed, when a single one does and none is chosen yet.
 local near,twice
 for _,b in ipairs(target and {} or list) do
  if (b.common or 0)>0 and (not near or b.common>=near.common) then twice=near and near.common==b.common;near=b end
 end
 if twice then near=nil end
 W.window(ui,R,list,X,Y+50,w,h-90,function(b,x,y,wide)
  if b.on then F.well(ui,x,y,wide,W.LINE-3,true) end
  local function take() H.choose(b);R.view="trees";S.message=T("road.taken",b.name) end
  local text=b.common and spent>0 and T(b.common==spent and (spent>1 and "road.all" or "road.allOne") or "road.common",b.common,spent) or ""
  F.text(ui,x+14,y+2,wide-360,22,F.fit(b.name,15,wide-360),F.ink,15)
  local main,most=1,0
  for j=1,#trees do if M.points(b.talents,j)>most then main,most=j,M.points(b.talents,j) end end
  -- What each way asks for. The pieces offered to a Hunter follow the one that he chose (Path.lua).
  local style=b.options and b.options.style
  local weapon=b.talents.Mutilate and T("road.daggers") or b.options and b.options.backstab and T("road.dagger") or (style=="sv_melee" or style=="sv_weave") and T("road.strikes")
  F.text(ui,x+14,y+23,b==near and wide-300 or wide-118,18,H.split(b.talents).."   ·   "..T("road.main",title(main))..(weapon and "   ·   "..weapon or ""),F.dim,12)
  local tip=b.name.."\n"..T("road.pick").."\n"..b.code
  ui.hit(x,y,b.on and wide or wide-104,W.LINE-3,take,tip)
  if b.on then F.text(ui,x+wide-290,y,276,W.LINE-4,T("road.chosen"),F.gold,13,"RIGHT")
  else
   local all=b.common and b.common==spent
   F.text(ui,x+wide-338,y+3,228,20,text,(all or b==near) and F.tone.up or F.dim,13,"RIGHT")
   if b==near then F.text(ui,x+wide-282,y+23,172,18,T("road.near"),F.tone.up,12,"RIGHT") end
   F.button(ui,x+wide-98,y+8,88,28,T("road.take"),take,b==near and "red" or "dark",tip,13)
  end
 end)
end
local function walk(ui,X,Y,w,h)
 local road=H.road()
 local listed=R.view=="list" or R.view==nil and not road
 local y=Y+h-32
 F.button(ui,X,y,168,30,T(listed and "talent.trees" or road and "road.change" or "road.open"),function() R.view,R.first=listed and "trees" or "list",1 end,not listed and not road and "red" or "dark",T("road.openTip"),13)
 if road then F.button(ui,X+174,y,96,30,T("road.forget"),function() H.choose(nil);R.view="trees";S.message=nil end,"dark",T("road.forgetTip"),13) end
 F.input(ui,X+290,y,w-316,30,"road",road and road.target.code or "",function(text)
  if text=="" then H.choose(nil);return end
  local talents=C.ParseTalentString(text)
  local ok,err=M.validTalents(talents)
  if not ok or not next(talents) then S.message=err or T("talent.wrong");return end
  H.choose({name=T("road.own"),code=C.TalentString(talents)});R.view="trees";S.message=T("road.read")
 end,nil,T("road.code"))
 F.help(ui,X+w-21,y+6,18,T("road.codeTip"))
 if listed then destinations(ui,X,Y,w,h,road);return end
 local order,n={},0
 for _,step in ipairs(road and road.steps or {}) do
  if n<NEXT and not order[step.talent.key] then n=n+1;order[step.talent.key]=n end
 end
 local wide=(w-12)/3
 for j,tr in ipairs(trees) do way(ui,j,tr,X+(j-1)*(wide+6),Y,wide,364,road and road.have or H.learned() or {},road and road.target.talents or {},order) end
 band(ui,X,Y+368,w,road)
end

-- ---- the best talents: what the player keeps, then the answer as a list of moves
local LEFT,ROW=330,28
local function kept(ui,X,Y,w)
 local Q,b=S.search,S.sheet
 F.text(ui,X+14,Y+8,w-28,24,T("seek.keep"),F.gold,16)
 F.text(ui,X+14,Y+32,w-28,50,T("seek.keepText"),F.dim,12,nil,3)
 local seen,n,all={},0,0
 for _ in pairs(b.talents) do all=all+1 end
 local pitch=all>32 and 47 or 51
 for _,tr in ipairs(trees) do
  for _,v in ipairs(tr.talents) do
   local x=b.talents[v.key]
   if x then
    local px,py=X+14+n%8*38,Y+90+math.floor(n/8)*pitch
    local locked,row=Q.keep[v.key],R.by and R.by[v.key]
    local value=row and row.value
    n=n+1;seen[#seen+1]=row
    F.stretch(ui,"skin4","rim",px,py,34,34,locked and "9FD8FF" or x==v.max and F.gold or F.tone.up)
    ui.icon(px+3,py+3,28,nil,v.spell)
    if locked then F.stretch(ui,"skin6","plate",px-1,py+22,36,13);F.text(ui,px-2,py+21,38,14,T("seek.kept"),"9FD8FF",10,"CENTER") end
    if not B.blocked then
     local idle=value and math.abs(value.delta)<.05
     F.text(ui,px-3,py+34,40,14,idle and "=" or value and W.number(value.delta) or "…",idle and F.tone.same or value and value.n>=B.firm and F.tone[B.face(value)] or F.dim,idle and 13 or 11,"CENTER")
    end
    local tip=label(v).."   "..x.."/"..v.max..(value and "\n"..T(value.delta==0 and "seek.idle" or "talent.worth",W.explain(value)) or "").."\n"..T(locked and "seek.unlock" or "seek.lock")
    local area=ui.hit(px-2,py-1,38,50,function() Q.lock(v.key) end,tip,nil,nil,v.spell)
    area.nativeTip=tip:gsub("^[^\n]*\n","",1)
    if value and value.delta~=0 then area.answer=W.answer(value,{notes=T(locked and "seek.unlock" or "seek.lock")},nil,nil,"talent.worth") end
   end
  end
 end
 B.look(seen)
 return Y+90+math.ceil(n/8)*pitch
end
local function column(ui,list,x,y,w,shown,gain)
 F.text(ui,x,y,w,20,T(gain and "seek.in" or "seek.out"),F.gold,13)
 for j=0,shown-1 do
  local m=list[R.first+j]
  if not m then break end
  local top=y+22+j*ROW
  local v,k=m.talent,m.to-m.from
  F.stretch(ui,"skin4","rim",x,top,25,25,m.idle and not gain and F.tone.same or gain and F.gold or "8A8172")
  ui.icon(x+2,top+2,21,nil,v.spell,not gain and m.to==0)
  -- A long name takes two lines of smaller letters.
  local long,tone=F.width(label(v),13)>w-68,m.idle and (gain and F.dim or F.tone.same) or F.ink
  F.text(ui,x+31,top-(long and 1 or 0),w-66,long and 27 or 25,long and F.lay(label(v),11,w-68,2) or label(v),tone,long and 11 or 13,nil,long and 2 or nil)
  F.text(ui,x+w-34,top,30,25,(k>0 and "+" or "-")..math.abs(k),gain and F.gold or F.ink,15,"RIGHT")
  local tip=label(v).."\n"..T("seek.rank",m.to,v.max,m.from)..(m.idle and "\n"..T(gain and "seek.free" or "seek.lost") or "")
  ui.hit(x-2,top-1,w,ROW-1,nil,tip,nil,nil,v.spell).nativeTip=tip:gsub("^[^\n]*\n","",1)
 end
end
local function answer(ui,a,x,y,w,bottom)
 local out,into={},{}
 for _,m in ipairs(a.moves) do table.insert(m.to<m.from and out or into,m) end
 local shown=math.floor((bottom-y-22)/ROW)
 local most=math.max(#out,#into)
 R.first=math.max(1,math.min(R.first or 1,math.max(1,most-shown+1)))
 local half=(w-34)/2
 column(ui,out,x+14,y,half,shown,false);column(ui,into,x+20+half,y,half,shown,true)
 F.scroll(ui,x+w-7,y+22,shown*ROW-3,R.first,shown,most,function(step) R.first=R.first+step end)
end
local function best(ui,X,Y,w,h)
 local Q=S.search
 rows()
 local running,job=Q.running("talents"),Q.talents
 local found,on=Q.found("talents")
 if running then found=nil end
 F.well(ui,X,Y,LEFT,h)
 local free=kept(ui,X,Y,LEFT)+4
 local halted=not running and not found and Q.halted("talents")
 if running then
  F.text(ui,X+14,Y+h-96,LEFT-28,22,T("seek.trying",job.tried),F.gold,13)
  F.timer(ui,X+14,Y+h-70,LEFT-28,10,job.part)
 elseif B.blocked or job.reason and job.version==S.version then F.text(ui,X+14,Y+h-96,LEFT-28,40,B.blocked or job.reason,F.tone.same,13,nil,2) end
 F.button(ui,X+14,Y+h-50,LEFT-28,38,T(running and "action.stop" or found and "seek.again" or halted and "seek.resume" or "seek.start"),function()
  if running then Q.stop() else R.pick,R.first=nil,1;Q.start("talents") end
 end,(running or found) and "dark" or "red",T("seek.startTip"),15)
 local x,broad=X+LEFT+8,w-LEFT-8
 F.well(ui,x,Y,broad,h)
 local so=running and job.best
 if not so and not (found and #found.answers>0) then
  F.mark(ui,found and "same" or "none",x+broad/2,Y+150,44)
  F.text(ui,x+40,Y+190,broad-80,60,T(running and "seek.wait" or found and "seek.none" or halted and "seek.halted" or "seek.how"),F.ink,15,"CENTER",3)
  if found then F.text(ui,x+40,Y+252,broad-80,36,T("seek.noneText",found.tried),F.dim,13,"CENTER",2) end
  return
 end
 if so then
  local n=Q.moved(S.sheet.talents,so.q.talents)
  W.head(ui,x,Y,broad,so,T(S.many(n) and "seek.points" or "seek.point",n),nil,T("seek.soFar"),true)
  answer(ui,{moves=Q.moves(S.sheet.talents,so.q.talents)},x,Y+78,broad,Y+h-10);return
 end
 local top=Y
 local list=found.answers
 local pick=math.min(on or R.pick or #list,#list)
 if on and R.pick and list[R.pick] then pick=R.pick end
 local a=list[pick]
 if #list>1 then
  local wide=(broad-28-(#list-1)*6)/#list
  for j,q in ipairs(list) do
   local bx=x+14+(j-1)*(wide+6)
   F.button(ui,bx,Y+10,wide,40,"",function() R.pick,R.first=j,1 end,j==pick and "red" or "dark",T("seek.name."..q.name).."\n"..T("seek.name."..q.name.."Tip"))
   F.text(ui,bx+3,Y+11,wide-6,20,T("seek.name."..q.name),j==pick and "FFE28A" or "EFE8DA",12,"CENTER")
   F.text(ui,bx+3,Y+29,wide-6,18,W.number(q.delta).." "..S.unit,j==pick and "FFFFFF" or F.tone.up,12,"CENTER")
  end
  top=Y+48
 end
 W.head(ui,x,top,broad,a,T(S.many(a.points) and "seek.points" or "seek.point",a.points),nil,W.precise(a))
 local t=a.talents
 F.text(ui,x+broad-124,top+50,110,20,H.split(t),F.ink,12,"RIGHT")
 local why,close,most=S.verdict.because(a),nil,0
 for _,b in ipairs(H.builds(true)) do local n=MAX-Q.moved(b.talents,t);if n>most then close,most=b,n end end
 ui.hit(x+10,top+6,broad-20,66,nil,T("seek.about")..(why and "\n"..why or "")..(close and "\n"..T("seek.close",close.name,most,MAX) or "").."\n"..C.TalentString(t))
 answer(ui,a,x,top+78,broad,Y+h-54)
 -- What the two colours of the list mean, where there is room for it.
 local lost,spare=0,false
 for _,m in ipairs(a.moves) do if m.idle and m.to<m.from then lost=lost+m.from-m.to elseif m.idle then spare=true end end
 if lost>0 and free+34<=Y+h-54 then F.text(ui,X+14,free,LEFT-28,32,T(S.many(lost) and "seek.losts" or "seek.lostOne",lost),F.tone.same,12,nil,2);free=free+36 end
 if spare and free+34<=Y+h-54 then F.text(ui,X+14,free,LEFT-28,32,T("seek.spare"),F.dim,12,nil,2) end
 -- These talents are measured with the way to play that suits them best.
 local words={}
 for _,c in ipairs(a.habits) do words[#words+1]=T("tune.pair",c.name,c.to) end
 if #words>0 then
  local text=table.concat(words,", ")
  F.text(ui,x+14,Y+h-46,broad-206,18,T("seek.play"),F.gold,12);F.text(ui,x+14,Y+h-28,broad-206,18,F.fit(text,12,broad-208),F.ink,12)
  ui.hit(x+10,Y+h-46,broad-200,36,nil,T("seek.play").."\n"..table.concat(words,"\n").."\n"..T("seek.playTip"))
 end
 local there=on==pick
 F.button(ui,x+broad-184,Y+h-46,170,36,T(there and "seek.on" or "seek.put"),not there and function()
  W.change(function(b) b.talents=M.copy(a.talents);b.options=M.copy(a.options);b.needsTalents,b.fallback=nil,nil end,T("seek.done"))
 end or nil,there and "dark" or "red",T(there and "seek.onTip" or "seek.putTip"),14)
end
function R.draw(ui,X,Y,w,h)
 if walking() then walk(ui,X,Y,w,h);return end
 local now=current_view()
 for j,q in ipairs(tabs) do
  F.button(ui,X+(j-1)*176,Y,170,30,T(q[2]),function() R.show(q[1]) end,now==q[1] and "red" or "dark",q[3] and T(q[3]) or T("talent.raceTip",R.people(S.sheet.race)),13)
 end
 Y,h=Y+38,h-38
 if now=="best" then best(ui,X,Y,w,h);return end
 local list=rows()
 local y=Y+h-32
 local listed=R.models or R.races
 F.button(ui,X,y,112,30,T("talent.back"),function() W.change(function(b) b.talents=M.copy(S.live.talents);b.options=M.copy(S.live.options);auto(b);b.needsTalents=S.live.unreadable end) end,"dark",T("talent.backTip"),13)
 F.button(ui,X+118,y,72,30,T("talent.clear"),function() W.change(function(b) b.talents={};auto(b) end) end,"dark",nil,13)
 local spent=M.points(S.sheet.talents)
 F.text(ui,X+196,y,96,30,T("talent.spent",spent,MAX),spent==MAX and F.ink or F.tone.same,13,"CENTER")
 ui.hit(X+196,y,96,30,nil,T("talent.how"))
 code(ui,X+298,y,w-324)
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
