-- The way of a character, one step for each change of outfit. At level 60 the saved file keeps what was worn and when,
-- never a number: a DPS only compares with another of the same calculation, the same preparation and the same fight. So
-- the old outfits fight again today (Bench.lua), all by the rules of today, in the fight chosen under the page. An
-- update of DeltaSim or a setting never passes for progress.
-- Before level 60 no DPS is computed: one step for each level, with the average level of the pieces that the game itself
-- writes on the character sheet. It is a landmark and no answer, and the page says so. Who keeps his fights (Logbook.lua)
-- has a second line there: the DPS that the game really counted at each level.
local S,M,C,db=DeltaSim,DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog
local F,T,B,W,D,X,Z=S.native,S.text,S.bench,S.workshop,S.describe,S.exchange,S.workshop.rooms.sets
local H={}
S.history=H
-- One point an hour at most, two dozen in all. The first outfit stays: the way is counted from there.
local HOUR,KEPT=3600,24
-- The character sheet of the game shows the level of the pieces from level 10 on (Camelot/PaperDollFrame.lua).
local FROM=10

-- What this character can see here: its DPS, the level of its pieces, or nothing.
function H.kind()
 local level=S.live and S.live.level
 if level==60 then return S.engine and not S.ep and "dps" or nil end
 return level and level<60 and (level>=FROM and type(GetAverageItemLevel)=="function" or #S.logbook.levels()>1) and "level" or nil
end

-- Two lines can tell the levels: the pieces, and the DPS of the real fights. The one on the page.
local levels
local function second() local n=#S.logbook.levels();return n>1 and (H.real or #levels()<2) end
-- Who heals reads what he heals: the same keys, HPS for DPS.
local function word(key,...) return T(S.logbook.heals() and (key:gsub("([dD])ps",{d="hps",D="Hps"})) or key,...) end
-- The line under the title of the page.
function H.sub() return word((H.kind()=="level" or H.before) and (second() and "history.subDps" or "history.subLevel") or "history.sub") end

-- ---- what is kept
-- The saved lists, without what a damaged file could hold. Reading them writes nothing.
local function sound(q) return type(q)=="table" and type(q.o)=="string" and q.o:find("^%d+=%d") end
local function stored()
 local list,saved={},S.state and S.state.history
 for _,q in ipairs(type(saved)=="table" and saved or {}) do if sound(q) and type(q.at)=="number" then list[#list+1]=q end end
 return list
end
-- Rings and trinkets have no side: the same pieces in the other order are the same outfit.
local function sorted(o)
 local z={gear=M.copy(o.gear),ench=M.copy(o.ench or {}),suffix=M.copy(o.suffix or {}),talents=o.talents}
 for a=11,13,2 do
  if (z.gear[a+1] or math.huge)<(z.gear[a] or math.huge) then for _,t in ipairs({z.gear,z.ench,z.suffix}) do t[a],t[a+1]=t[a+1],t[a] end end
 end
 return z
end
local function code(talents) return talents and next(talents) and C.TalentString(talents) or nil end
local function silent() return not S.state or not S.live or S.live.pendingLinks or InCombatLockdown() end
-- An outfit already on the list is not added again: going back and forth between two of them is no way.
local function note()
 if H.kind()~="dps" or S.stale or silent() then return end
 local o=sorted(W.real())
 local text,talents=X.pack(o),code(o.talents)
 local list,now=stored(),time()
 for _,q in ipairs(list) do if q.o==text and q.t==talents then return end end
 local last=list[#list]
 if text=="" or last and now-last.at>=0 and now-last.at<HOUR then return end
 list[#list+1]={at=now,o=text,t=talents}
 if #list>KEPT then table.remove(list,2) end
 S.state.history=list
end
-- One outfit for each level, the last one that was worn there.
local function level()
 if silent() or H.kind()~="level" then return end
 local ok,_,worn=pcall(GetAverageItemLevel)
 if not ok or issecretvalue and issecretvalue(worn) or type(worn)~="number" or worn<1 then return end
 local text=X.pack(sorted(S.live))
 if text=="" then return end
 local all=type(S.state.levels)=="table" and S.state.levels or {}
 all[S.live.level]={i=math.floor(worn),o=text}
 S.state.levels=all
end
-- Called beside what the window does, never in its way: when a total is settled, and when the character was read (UI.lua).
local function aside(f) return function() local ok,why=pcall(f);if not ok then H.lastError=why end end end
H.note,H.level=aside(note),aside(level)
-- The game counts the level of the pieces a moment after they change.
local listener=CreateFrame("Frame")
listener:RegisterEvent("PLAYER_AVG_ITEM_LEVEL_UPDATE")
listener:SetScript("OnEvent",H.level)

-- ---- the outfits of the page, oldest first
-- A piece that the data do not know has no number. The last one that they knew at this place fights instead of it, or
-- the next one when there was none: nothing is counted until a known piece comes. Both hands, both rings, both trinkets
-- go together: a pair is one that was really worn.
local groups,member={{1},{2},{3},{15},{5},{9},{10},{6},{7},{8},{11,12},{13,14},{16,17},{18}},{}
for _,group in ipairs(groups) do for _,slot in ipairs(group) do member[slot]=group end end
local function lost(id,slot) return id and not M.fits(db.items[id],slot) or nil end
local function complete(list)
 for _,p in ipairs(list) do p.fight=M.copy(p.outfit) end
 for _,group in ipairs(groups) do
  local function known(p) for _,slot in ipairs(group) do if lost(p.fight.gear[slot],slot) then return false end end return true end
  local function take(p,from) for _,slot in ipairs(group) do for _,part in ipairs({"gear","ench","suffix"}) do p.fight[part][slot]=from.fight[part][slot] end end end
  local first=1
  while list[first] and not known(list[first]) do first=first+1 end
  if list[first] then for j,p in ipairs(list) do if not known(p) then take(p,list[j<first and first or j-1]) end end end
 end
end
-- Worn under the preparation of today. Other talents bring back the way of playing that goes with them.
local function dress(b,o)
 local real=W.real()
 Z.wear(b,{gear=o.gear,ench=o.ench,suffix=o.suffix,talents=o.talents or real.talents,options=real.options})
 if not o.talents or S.same(o.talents,real.talents) then return end
 if S.mana then S.mana.auto(b)
 else for _,key in ipairs({"useSnD","backstab","ambush","ambushVanish","ambushGhost"}) do b.options[key]=nil end end
end
-- The rules of today can refuse an old outfit: talents that ask for two daggers, a weapon of another class. It has no
-- number, and the steps go around it.
local tested={}
local function fights(p)
 if tested.version~=S.version then tested={version=S.version} end
 if tested[p.key]==nil then
  local b=M.copy(S.sheet)
  dress(b,p.fight);tested[p.key]=not M.build(b,DeltaSimDB).error
 end
 return tested[p.key]
end
-- The one that is worn ends the list, kept already or not.
local function outfits()
 local list={}
 for _,q in ipairs(stored()) do
  local o=X.unpack(q.o)
  if q.t then o.talents=C.ParseTalentString(q.t);if not M.validTalents(o.talents) then o.talents=nil end end
  list[#list+1]={at=q.at,outfit=o,key=q.o.."|"..(q.t or "")}
 end
 local real=sorted(W.real())
 local key=X.pack(real).."|"..(code(real.talents) or "")
 if #list==0 or list[#list].key~=key then list[#list+1]={outfit=real,key=key.."|now",now=true} end
 complete(list)
 for j=#list-1,1,-1 do if not fights(list[j]) then table.remove(list,j) end end
 return list
end
function levels()
 local list,saved={},S.state and S.state.levels
 for n=FROM,59 do
  local q=type(saved)=="table" and saved[n]
  if sound(q) and type(q.i)=="number" then list[#list+1]={level=n,value=q.i,outfit=X.unpack(q.o),key=n} end
 end
 return list
end
-- All that the old outfits take from today. The pieces of today are no part of it: after a new one, only its own step
-- has to be measured.
local function ground()
 local g,real=M.copy(S.sheet),W.real()
 g.gear,g.ench,g.suffix,g.talents,g.options=nil,nil,nil,real.talents,real.options
 return g
end
-- What changed between two outfits, place by place, then the talents.
local function changes(a,b)
 local new=Z.facing(b,a)
 local list={}
 for _,c in ipairs(Z.changes(a,new)) do list[#list+1]={slot=c.slot,piece=c.piece,id=new.gear[c.slot],old=a.gear[c.slot],enchant=M.enchant(new,c.slot)} end
 if b.talents and a.talents and not S.same(a.talents,b.talents) then list[#list+1]={talents=b.talents} end
 return list
end
-- The same for a step that is measured: what fought, then what could not.
local function measured(a,b)
 local list,told=changes(a.fight,b.fight),{}
 for _,c in ipairs(list) do if c.slot then c.unknown,told[member[c.slot]]=lost(c.id,c.slot) or c.piece and lost(c.old,c.slot),true end end
 for _,c in ipairs(changes(a.outfit,b.outfit)) do if c.slot and not told[member[c.slot]] then c.unknown=true;list[#list+1]=c end end
 return list
end
-- One question for each step, and one for the whole way: that one first, then the chosen step. All of them end with as
-- many fights: the steps then add up to the whole way, to the last bit.
local function measure(list,picked)
 local keys={}
 for j,p in ipairs(list) do keys[j]=p.key end
 local id="history|"..table.concat(keys,"|")
 if not B.current(id) then
  local rows={}
  local function ask(a,b) return {key="step"..X.sign(a.fight)..">"..X.sign(b.fight),base=function(z) dress(z,a.fight) end,apply=function(z) dress(z,b.fight) end} end
  for j=2,#list do rows[#rows+1]=ask(list[j-1],list[j]) end
  if #list>2 then rows[#rows+1]=ask(list[1],list[#list]) end
  for _,row in ipairs(rows) do row.wanted=true end
  B.show(id,rows,ground())
 end
 local seen={B.rows[#B.rows],B.rows[picked-1]}
 for _,row in ipairs(B.rows) do seen[#seen+1]=row end
 B.look(seen)
 return B.rows
end

-- ---- words
local function when(p)
 if p.level then return T("history.level",p.level) end
 if p.now or type(date)~="function" then return T("history.now") end
 local t=date("*t",p.at)
 local month=T("month."..t.month)
 return t.day==1 and T("history.first",month) or T("history.day",t.day,month)
end
local function split(t) return M.points(t,1).." / "..M.points(t,2).." / "..M.points(t,3) end
-- An old piece can have left the data: the client gives its name, a moment later when it has to look for it.
local function name(id) S.names.ask(id);return D.name(id) or "…" end
local function called(c)
 if c.talents then return T("history.talents",split(c.talents)) end
 if not c.piece then return c.enchant and D.enchant(c.enchant) or T("work.noEnchant") end
 return c.id and name(c.id) or T("history.without",name(c.old))
end
local function near(v) return S.around(v.margin) end
local function inside(v) return math.abs(v.delta)<=v.margin or math.abs(v.delta)<.05 end
-- "+31 DPS, à 4 près". A gap inside its margin is told as one that cannot be told, and an effect that the calculation
-- leaves out is told too, unless it can only make the answer surer.
local function result(row,list)
 local v=row.value
 if row.error then return row.error,"none" end
 if not v then return "…","none" end
 local counted=#list==0
 for _,c in ipairs(list) do counted=counted or not c.unknown end
 if not counted then return T("history.unknown"),"none" end
 if v.delta==0 and v.margin==0 then return T("history.equal"),"same" end
 local face,gap=B.face(v),W.number(v.delta).." "..S.unit
 if inside(v) then return T("history.close",gap,near(v)),face end
 return T(not v.note and "items.near" or face=="same" and "history.partial" or "history.least",gap,near(v)),face
end
-- "21 déc. : Hache du tonnerre, +31 DPS, à 4 près"
local function told(p,list,text)
 local names={}
 for j,c in ipairs(list) do if j<=2 then names[j]=called(c) end end
 if #list>2 then names[2]=names[2].." "..T(S.many(#list-2) and "history.others" or "history.other",#list-2) end
 names[#names+1]=text
 return T("history.tip",when(p),table.concat(names,", "))
end

-- ---- the drawing
-- A line in steps, one column for each point: it is as wide as another, whatever the time between two of them. points:
-- {value=,label=,note=,face=,tip=,run=}. Round numbers on the left, never a scale so fine that a doubt looks like a leap.
local LEFT,FOOT=54,28
local function stairs(ui,X,Y,w,h,points,picked,unit,foot)
 F.well(ui,X,Y,w,h)
 local top,base=Y+34,Y+h-FOOT-8
 local low,high=math.huge,-math.huge
 for _,p in ipairs(points) do low,high=math.min(low,p.value),math.max(high,p.value) end
 local span=math.max(high-low,high*.06,4)
 local middle=(low+high)/2
 low,high=math.max(0,math.min(low,middle-span/2)),math.max(high,middle+span/2)
 local step=10^math.floor(math.log10(span/4))
 for _,k in ipairs({1,2,5,10}) do if span/(step*k)<=4.6 then step=step*k;break end end
 local from,to=math.floor(low/step),math.ceil(high/step)
 local function at(value) return base-(value/step-from)/(to-from)*(base-top) end
 for k=from,to do
  local y=at(k*step)
  F.stretch(ui,"skin4","gloss",X+LEFT,y,w-LEFT-12,1,"6B6152",.45)
  F.text(ui,X+4,y-9,LEFT-12,18,S.whole(k*step),F.dim,11,"RIGHT")
 end
 F.text(ui,X+8,Y+3,160,18,unit,F.dim,11)
 if foot then F.text(ui,X+4,base+10,LEFT-12,20,foot,F.dim,11,"RIGHT") end
 -- On whole units: the areas of two columns touch and never share one.
 local function edge(j) return X+LEFT+math.floor(j*(w-LEFT-12)/#points+.5) end
 local function middleOf(j) return (edge(j-1)+edge(j))/2 end
 for j,p in ipairs(points) do
  local x,y=edge(j-1),at(p.value)
  local wide=edge(j)-x
  if j==picked then F.stretch(ui,"skin4","gloss",x,Y+4,wide,h-8,F.gold,.10) end
  ui.add("edge",x,y-1,wide,2,{color=F.gold})
  local before=points[j-1] and at(points[j-1].value)
  if before and math.abs(before-y)>1 then ui.add("edge",x-1,math.min(before,y)-1,2,math.abs(before-y)+2,{color=F.gold}) end
  local size=math.min(wide-2,j==picked and 12 or 9)
  F.stretch(ui,"skin5","dot",x+wide/2-size/2-2,y-size/2-2,size+4,size+4,"0B0A09")
  F.stretch(ui,"skin6","dot",x+wide/2-size/2,y-size/2,size,size,j==picked and F.ink or F.gold)
  ui.hit(x,Y+2,wide,h-4,p.run,p.tip)
 end
 -- The names under the line that have room, from today backwards. Then the clear steps, the biggest ones first.
 local free=X+w
 for j=#points,1,-1 do
  local p=points[j]
  local size=F.width(p.label,11)+2
  local x=math.min(middleOf(j)-size/2,X+w-size-4)
  if x+size<=free and x>=X+(foot and LEFT-4 or 4) then F.text(ui,x,base+10,size,20,p.label,j==picked and F.gold or F.dim,11,"CENTER");free=x-8 end
 end
 local order,taken={},{}
 for j,p in ipairs(points) do if p.note then order[#order+1]=j end end
 table.sort(order,function(a,b) if points[a].weight~=points[b].weight then return points[a].weight>points[b].weight end return a>b end)
 for _,j in ipairs(order) do
  local p=points[j]
  local size=F.width(p.note,13)+2
  local x,y=middleOf(j)-size/2,at(p.value)-29
  local clear=x>=X+LEFT and x+size<=X+w-6
  for k,q in ipairs(points) do
   local line=at(q.value)
   if k~=j and edge(k-1)<x+size and edge(k)>x and line>y-4 and line<y+26 then clear=false end
  end
  for _,o in ipairs(taken) do if x<o[1]+o[3]+4 and o[1]<x+size+4 and y<o[2]+20 and o[2]<y+20 then clear=false end end
  if clear then F.text(ui,x,y,size,20,p.note,F.tone[p.face] or F.ink,13,"CENTER");taken[#taken+1]={x,y,size} end
 end
end
-- One change of the chosen step: the piece that left, the one that came.
local function cell(ui,c,x,y,w)
 if c.talents then
  F.text(ui,x,y,w,20,T("room.talents"),F.dim,12);F.text(ui,x,y+18,w,20,split(c.talents),F.ink,13);return
 end
 local function picture(id,px)
  local i=db.items[id]
  if id then F.slot(ui,px,y+3,30,{id=id,icon=i and i.icon},i and ui.qcolor[i.q]) else F.empty(ui,px,y+3,30) end
 end
 picture(c.old,x)
 F.text(ui,x+31,y+3,16,30,">",F.dim,14,"CENTER")
 picture(c.id,x+48)
 local i=db.items[c.id]
 local text=w-90
 F.text(ui,x+86,y,text,20,F.fit(called(c),13,text),c.piece and i and ui.qcolor[i.q] or F.ink,13)
 F.text(ui,x+86,y+18,text,18,F.fit(M.slotNames[c.slot]..(c.unknown and "   ·   "..T("history.notKnown") or ""),12,text),c.unknown and F.tone.same or F.dim,12)
 local tip=M.slotNames[c.slot]..(c.piece and c.old and c.id and "\n"..T("history.instead",name(c.old)) or "")..(c.enchant and "\n"..D.enchant(c.enchant) or "")..(c.unknown and "\n"..T("history.notKnownTip") or "")
 ui.hit(x-2,y,w,38,nil,tip,c.id)
end
local function chosen(ui,X,Y,w,h,p,list,text,color)
 F.well(ui,X,Y,w,h)
 F.text(ui,X+16,Y+8,150,26,when(p),F.gold,16)
 if not list then
  F.text(ui,X+16,Y+42,w-32,40,T(p.dps and "history.dpsStart" or p.level and "history.startLevel" or "history.start"),F.ink,14,nil,2)
  if p.dps then F.text(ui,X+170,Y+8,w-186,26,text,color,16,"RIGHT") end
  return
 end
 F.text(ui,X+170,Y+8,w-186,26,text,color,16,"RIGHT")
 if #list==0 then F.text(ui,X+16,Y+42,w-32,40,T("sets.same"),F.dim,14,nil,2);return end
 local shown,total=2,math.ceil(#list/2)
 H.line=math.max(1,math.min(H.line or 1,math.max(1,total-shown+1)))
 for j=0,2*shown-1 do
  local c=list[2*(H.line-1)+1+j]
  if c then cell(ui,c,X+16+j%2*(w/2-8),Y+42+math.floor(j/2)*41,w/2-32) end
 end
 F.scroll(ui,X+w-8,Y+42,shown*41-6,H.line,shown,total,function(step) H.line=H.line+step end)
end
local HEAD,CHART,GAP=60,306,8
-- The answer above the line: a number, two short lines, how it was counted. A character that grew with DeltaSim can
-- look at both parts of its way.
-- other: the second line of the same levels.
local function low() return #levels()>1 or #S.logbook.levels()>1 end
local function head(ui,X,Y,w,number,color,first,second,how,other)
 F.well(ui,X,Y,w,HEAD)
 F.help(ui,X+w-36,Y+20,20,how)
 local right=X+w-50
 local function button(label,run) right=right-156;F.button(ui,right,Y+16,156,28,label,run,"dark",nil,13);right=right-8 end
 if H.kind()=="dps" and low() then button(T(H.before and "history.after" or "history.before"),function() H.before,H.key,H.line=not H.before or nil,nil,1 end) end
 if other then button(other.label,other.run) end
 local size=F.width(number,28)+4
 local room=right-X-size-30
 F.text(ui,X+16,Y+8,size,44,number,color,28)
 F.text(ui,X+26+size,Y+9,room,22,first,F.ink,15)
 F.text(ui,X+26+size,Y+32,room,20,second,F.dim,12)
end
local function alone(ui,X,Y,w,h,title,text)
 F.well(ui,X,Y,w,h)
 F.mark(ui,"none",X+w/2,Y+150,44)
 F.text(ui,X+120,Y+186,w-240,30,title,F.gold,17,"CENTER")
 F.text(ui,X+120,Y+220,w-240,60,text,F.ink,14,"CENTER",3)
end
local function pick(list) for j,p in ipairs(list) do if p.key==H.key then return j end end return #list end
local function choose(p) return function() H.key,H.line=p.key,1 end end

-- The DPS of the real fights, level after level, and the pieces that changed meanwhile when they were noted.
local function dealt(ui,X,Y,w,h,list,worn,other)
 local at={}
 for _,q in ipairs(worn) do at[q.level]=q.outfit end
 local n,digits=#list,S.review.digits
 for _,p in ipairs(list) do p.key=p.level end
 local picked=pick(list)
 local steps,points={},{}
 for j,p in ipairs(list) do
  local before=list[j-1]
  steps[j]=before and at[before.level] and at[p.level] and changes(at[before.level],at[p.level]) or nil
  p.text=T("history.dpsLine",p.margin and T(S.logbook.heals() and "log.nearHeal" or "log.near",digits(p.dps),digits(math.max(.1,p.margin))) or digits(p.dps)..(S.logbook.heals() and " HPS" or " DPS"),p.fights,digits(p.least),digits(p.most))
  -- A step is only written when it is beyond both margins: two or three fights say nothing.
  local up=before and p.margin and before.margin and p.dps-before.dps
  local clear=up and math.abs(up)>math.sqrt(p.margin^2+before.margin^2)
  points[j]={value=p.dps,label=tostring(p.level),tip=T("history.level",p.level)..T("history.colon")..p.text,note=clear and (up>0 and "+" or "-")..digits(math.abs(up)) or nil,face=clear and (up>0 and "up" or "down") or nil,
   weight=clear and math.abs(up) or 0,run=choose(p)}
 end
 head(ui,X,Y,w,digits(list[n].dps),F.ink,word("history.dpsNow",list[n].level),T("history.dpsThen",digits(list[1].dps),list[1].level),word("history.howDps"),other)
 stairs(ui,X,Y+HEAD+GAP,w,CHART,points,picked,word("history.dpsUnit"),T("history.levelFoot"))
 local y=HEAD+CHART+2*GAP
 chosen(ui,X,Y+y,w,h-y,list[picked],steps[picked],list[picked].text,F.ink)
end
local function levelling(ui,X,Y,w,h)
 local list,real=levels(),S.logbook.levels()
 local n=#list
 local other=n>1 and #real>1 and {label=word(H.real and "history.itemView" or "history.dpsView"),run=function() H.real,H.key,H.line=not H.real or nil,nil,1 end} or nil
 if second() then dealt(ui,X,Y,w,h,real,list,other);return end
 if n<2 then alone(ui,X,Y,w,h,T(n==1 and "history.oneLevel" or "history.noLevel",n==1 and list[1].value),T("history.oneLevelText"));return end
 local picked=pick(list)
 local steps,points={},{}
 for j,p in ipairs(list) do
  local up=j>1 and p.value-list[j-1].value
  steps[j]=j>1 and changes(list[j-1].outfit,p.outfit) or nil
  p.text=T("history.average",p.value)..(up and ", "..(up>0 and "+" or "")..up or "")
  points[j]={value=p.value,label=tostring(p.level),tip=told(p,steps[j] or {},p.text),note=up and up>0 and "+"..up or nil,weight=up or 0,run=choose(p)}
 end
 head(ui,X,Y,w,tostring(list[n].value),F.ink,T("history.averageNow"),T("history.averageThen",list[1].value,list[1].level),T("history.howLevel"),other)
 stairs(ui,X,Y+HEAD+GAP,w,CHART,points,picked,T("history.averageUnit"),T("history.levelFoot"))
 local y=HEAD+CHART+2*GAP
 chosen(ui,X,Y+y,w,h-y,list[picked],steps[picked],list[picked].text,F.ink)
end
function H.draw(ui,X,Y,w,h)
 if H.kind()=="level" or H.before and low() then levelling(ui,X,Y,w,h);return end
 local list=outfits()
 local n=#list
 if n<2 then alone(ui,X,Y,w,h,T(list[1].now and "history.soon" or "history.one"),T("history.oneText"));return end
 local picked=pick(list)
 local rows=measure(list,picked)
 if B.blocked then alone(ui,X,Y,w,h,T("history.stopped"),B.blocked);return end
 local whole=rows[#rows]
 local ready=not whole.error
 for _,row in ipairs(rows) do ready=ready and (row.value or row.error) and true end
 local v=whole.value
 if v then
  local c,face=S.context.current(),B.face(v)
  local close=inside(v)
  local under=T("history.near",near(v),T("tip.in."..(c and c.key or "custom")))
  if v.note and not close then under=under.." "..T(face=="same" and "tip.partial" or "tip.least") end
  head(ui,X,Y,w,close and "=" or W.number(v.delta),v.n<B.firm and F.dim or F.tone[face],T(close and "history.sinceClose" or "history.since",when(list[1])),under,T("history.how"))
  ui.hit(X+12,Y+4,w-224,HEAD-8,nil,T("history.whole").."\n"..W.explain(v)).answer=W.answer(v)
 else F.well(ui,X,Y,w,HEAD);F.text(ui,X+16,Y+8,w-32,44,whole.error or T("history.wait"),F.dim,14) end
 local top=S.results and (S.results.gain and S.before(S.results.dps,S.results.gain) or S.results.dps) or v and v.dps
 local y=Y+HEAD+GAP
 local steps,texts={},{}
 for j=2,n do steps[j]=measured(list[j-1],list[j]);texts[j]={result(rows[j-1],steps[j])} end
 if ready and top then
  local points,value={},top
  for j=n,1,-1 do
   local p,q=list[j],j>1 and rows[j-1].value
   local text,face=unpack(texts[j] or {})
   local why=q and S.verdict.because(q)
   points[j]={value=value,label=when(p),tip=text and told(p,steps[j],text)..(why and "\n"..why or "")..(q and q.note and "\n"..q.note or "") or when(p).."\n"..T("history.start"),
    face=face,note=q and (face=="up" or face=="down") and W.number(q.delta) or nil,weight=q and math.abs(q.delta) or 0,run=choose(p)}
   if q then value=S.before(value,q.delta) end
  end
  stairs(ui,X,y,w,CHART,points,picked,S.whose())
 else
  F.well(ui,X,y,w,CHART)
  F.text(ui,X+100,y+100,w-200,40,T("history.measuring"),F.ink,15,"CENTER",2)
  F.timer(ui,X+w/2-150,y+150,300,10,B.total>0 and B.done/B.total or 0)
 end
 y=y+CHART+GAP
 local text,face=unpack(texts[picked] or {})
 chosen(ui,X,y,w,Y+h-y,list[picked],steps[picked],text,F.tone[face])
end
