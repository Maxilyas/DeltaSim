-- Fifth room of the workshop: whole outfits against the worn one, the best one the bags can make,
-- and outfits that come from elsewhere or go there. Always under the same preparation and fight.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local F,T,B,W,D,O,P,L,X=S.native,S.text,S.bench,S.workshop,S.describe,S.outfit,S.planner,S.loot,S.exchange
local R={view="list",models=false,first=1,line=1,needs="sixty"}
W.rooms.sets=R
local parts={"gear","ench","suffix","talents","options"}
local views={"list","best","trade"}
local function saved() S.state.saved=S.state.saved or {};return S.state.saved end

-- Wear an outfit and keep the preparation: a stone or a poison leaves only with its weapon.
local function wear(b,o)
 for _,key in ipairs(parts) do if o[key] then b[key]=M.copy(o[key]) end end
 b.needsTalents,b.fallback=nil,nil
 for _,slot in ipairs({16,17}) do
  local i=db.items[b.gear[slot]]
  if not M.stoneFits(i,db.consumes[b.stones[slot]]) then b.stones[slot]=nil end
  local hand=slot==16 and "mh" or "oh"
  if not i or not i.low then b.poisons[hand]=nil elseif b.autoRaid and M.prepareHand and not S.mana then M.prepareHand(b,slot) end
 end
end
R.wear=wear
local function split(t) return M.points(t,1).." / "..M.points(t,2).." / "..M.points(t,3) end
-- The places where two outfits differ, in the order of the character.
local function changes(a,b)
 local list={}
 for _,slot in ipairs(M.slots) do
  local piece=a.gear[slot]~=b.gear[slot] or a.suffix[slot]~=b.suffix[slot]
  if piece or a.ench[slot]~=b.ench[slot] then list[#list+1]={slot=slot,piece=piece} end
 end
 return list
end
R.changes=changes

-- ---- the list
local function rows()
 local real=W.real()
 local list={}
 local function add(key,name,o,more)
  local row={key="set"..key,name=name,outfit=o,base=function(b) wear(b,real) end,apply=function(b) wear(b,o) end}
  for k,v in pairs(more or {}) do row[k]=v end
  row.diff=changes(real,o);row.talents=not S.same(o.talents or {},real.talents)
  list[#list+1]=row
 end
 add("worn",T("sets.worn"),real,{fixed={n=0,delta=0,margin=0,same=true},worn=true})
 if W.trying() then add("trial",T("sets.trial"),M.copy(S.sheet),{trial=true}) end
 for j,o in ipairs(saved()) do if o.gear then add("saved"..j.."/"..(o.name or ""),o.name or "?",o,{saved=j}) end end
 if R.models then
  for j=1,#DeltaSimPresets do
   local o,p=M.preset(j,false,S.sheet.race),DeltaSimPresets[j]
   -- "Combat SS · BiS" in the words of the rooms.
   local build,when=p.name:match("^(.-) · (.+)$")
   build=build or p.name:gsub("  "," ")
   when=(p.tier=="pre" or when=="Pré-raid") and "sets.pre" or (p.tier=="bis" or when=="BiS") and "sets.bis" or nil
   add("model"..j,(S.texts["build."..build] or build)..(when and "  ·  "..T(when) or ""),o,{model=j})
  end
 end
 return list
end
local fights={"solo","dungeon","raid"}
-- The chosen outfit in the three named fights: a choice that only holds in one of them shows here.
local function elsewhere(row)
 local list={}
 for _,key in ipairs(fights) do
  list[#list+1]={key=row.key.."@"..key,where=key,
   base=function(b,fight) row.base(b);S.context.fight(key,fight) end,apply=function(b) row.apply(b) end}
 end
 return list
end
local function list()
 local id="sets|"..tostring(R.models).."|"..#saved().."|"..(R.stamp or 0)
 if not B.current(id) then
  R.rows=rows()
  local all={}
  for _,row in ipairs(R.rows) do all[#all+1]=row;if not row.worn then row.places=elsewhere(row);for _,q in ipairs(row.places) do all[#all+1]=q end end end
  -- Only what is on screen is measured in the other fights.
  table.sort(all,function(a,b) if (a.where~=nil)~=(b.where~=nil) then return not a.where end return a.key<b.key end)
  B.show(id,all)
 end
 local shown={}
 for _,row in ipairs(R.rows) do shown[#shown+1]=row end
 table.sort(shown,function(a,b)
  local u,v=a.value,b.value
  if (u~=nil)~=(v~=nil) then return u~=nil end
  if u and u.delta~=v.delta then return u.delta>v.delta end
  return a.key<b.key
 end)
 R.picked=nil
 for _,row in ipairs(shown) do if row.key==R.key then R.picked=row end end
 if not R.picked then
  for _,row in ipairs(shown) do if row.trial or not R.picked and not row.worn then R.picked=row end end
  R.picked=R.picked or shown[1]
 end
 return shown
end
local function summary(row)
 if row.worn then return T("sets.wornText") end
 if row.error then return row.error end
 local n=#row.diff
 return (n==0 and T("sets.same") or T(n>1 and "sets.diffs" or "sets.diff",n)).."   ·   "..split(row.outfit.talents or {})
end
local function line(ui,row,x,y,w,full)
 local on=R.picked==row
 if on then F.well(ui,x,y,w,W.LINE-3,true) end
 local size=F.width(row.name,14)<=w-160 and 14 or 12
 F.text(ui,x+12,y+2,w-160,22,F.fit(row.name,size,w-160),row.worn and F.gold or row.trial and "9FD8FF" or F.ink,size)
 F.text(ui,x+12,y+23,w-160,18,F.fit(summary(row),12,w-160),F.dim,12)
 if row.worn then F.text(ui,x+w-110,y,100,W.LINE-4,T("sets.reference"),F.dim,12,"RIGHT")
 elseif not row.error and not B.blocked then W.value(ui,row.value,x+w-8,y,W.LINE-4,full,60) end
 ui.hit(x,y,w,W.LINE-3,function() R.key,R.line,R.sure=row.key,1,nil end,row.name.."\n"..summary(row)..(row.value and not row.worn and "\n"..W.explain(row.value) or ""))
end
-- What the chosen outfit changes, place by place.
local function detail(ui,row,X0,Y,w,h)
 F.well(ui,X0,Y,w,h)
 if not row then return end
 local size=F.width(row.name,16)<=w-28 and 16 or 13
 F.text(ui,X0+14,Y+6,w-28,24,F.fit(row.name,size,w-28),F.gold,size)
 local y=Y+34
 if row.worn then F.text(ui,X0+14,y,w-28,60,T("sets.wornHow"),F.dim,13,nil,3);return end
 -- Does it hold elsewhere?
 if row.places and not S.ep and not B.blocked then
  local wide=(w-28)/3
  for j,q in ipairs(row.places) do
   local v=q.value
   local x=X0+14+(j-1)*wide
   F.text(ui,x,y,wide-6,18,T("context."..q.where),F.dim,12,"CENTER")
   F.text(ui,x,y+17,wide-6,24,v and W.number(v.delta) or "…",v and (v.n<B.firm and F.dim or F.tone[B.face(v)]) or F.dim,17,"CENTER")
   ui.hit(x,y,wide-6,42,nil,T("context."..q.where).."\n"..W.explain(v))
  end
  y=y+50
 end
 local LINE=40
 local bottom=Y+h-46
 local all={}
 for _,c in ipairs(row.diff) do all[#all+1]=c end
 if row.talents then all[#all+1]={talents=true} end
 local shown=math.floor((bottom-y)/LINE)
 R.line=math.max(1,math.min(R.line,math.max(1,#all-shown+1)))
 for j=0,shown-1 do
  local c=all[R.line+j]
  if not c then break end
  local top=y+j*LINE
  if c.talents then
   F.text(ui,X0+14,top,w-28,18,T("room.talents"),F.dim,12)
   F.text(ui,X0+14,top+17,w-28,20,split(row.outfit.talents),F.ink,13)
  else
   local id=row.outfit.gear[c.slot]
   local i=db.items[id]
   if id then F.slot(ui,X0+14,top+2,32,{id=id,icon=i and i.icon},i and ui.qcolor[i.q]) else F.empty(ui,X0+14,top+2,32) end
   local e=M.enchant(row.outfit,c.slot)
   F.text(ui,X0+54,top,w-68,20,F.fit(id and D.name(id) or T("aspect.none"),13,w-70),i and ui.qcolor[i.q] or F.dim,13)
   F.text(ui,X0+54,top+19,w-68,17,F.fit(M.slotNames[c.slot]..(c.piece and "" or "   ·   "..(e and D.enchant(e) or T("work.noEnchant"))),11,w-70),F.dim,11)
   ui.hit(X0+10,top,w-24,LINE-2,nil,M.slotNames[c.slot]..(e and "\n"..D.enchant(e) or ""),id,c.slot)
  end
 end
 F.scroll(ui,X0+w-7,y,shown*LINE-4,R.line,shown,#all,function(step) R.line=R.line+step end)
 if #all==0 then F.text(ui,X0+14,y+10,w-28,40,T("sets.same"),F.dim,13,nil,2) end
 local at=Y+h-38
 if row.trial then
  F.button(ui,X0+10,at,w-20,30,T("sets.keep"),function() R.keep() end,"red",T("sets.keepTip"),14)
 else
  F.button(ui,X0+10,at,row.saved and w-128 or w-20,30,T("sets.try"),function() W.change(function(b) wear(b,row.outfit) end,T("sets.tried",row.name)) end,"red",T("sets.tryTip"),14)
  if row.saved then
   F.button(ui,X0+w-112,at,102,30,T(R.sure==row.key and "sets.sure" or "sets.drop"),function()
    if R.sure==row.key then table.remove(saved(),row.saved);R.sure,R.key=nil,nil;R.stamp=(R.stamp or 0)+1 else R.sure=row.key end
   end,"dark",T("sets.dropTip"),12)
  end
 end
end
function R.keep(name)
 local b=M.copy(S.sheet)
 b.name=name or R.name and R.name:find("%S") and R.name or T("sets.default",date and date(T("sets.date")) or #saved()+1)
 table.insert(saved(),1,b)
 R.name,R.key=nil,"setsaved1/"..b.name
 R.stamp=(R.stamp or 0)+1
 S.message=T("sets.kept",b.name)
end
local function compare(ui,X0,Y,w,h)
 local shown=list()
 R.shown=shown
 -- The outfit on trial has one number on the whole page: the one of the bar below.
 local r=S.results
 -- So has the same outfit kept under a name.
 local function tried(o) for _,part in ipairs({"gear","ench","suffix","talents"}) do if not S.same(o[part] or {},S.sheet[part] or {}) then return false end end return true end
 local now=(S.context.current() or {}).key
 for _,row in ipairs(shown) do
  if r and r.gain and not r.preview and not row.worn and (row.trial or tried(row.outfit)) then row.value={delta=r.gain,margin=r.gainMargin,n=r.iterations} end
  -- And the fight of the bar is one of the three on the right: the same question, so the same number.
  for _,q in ipairs(row.places or {}) do
   if now==q.where and row.value and (not q.value or q.value.n<row.value.n) then q.value=row.value end
  end
 end
 local left=w-336
 F.input(ui,X0,Y,left-268,30,"setname",R.name or "",function(text) R.name=text end,function(text) R.name=text end,T("sets.name"))
 F.button(ui,X0+left-262,Y,128,30,T("sets.keepShort"),function() R.keep() end,"dark",T("sets.keepTip"),13)
 F.button(ui,X0+left-128,Y,128,30,T("sets.models"),function() R.models=not R.models;R.first=1 end,R.models and "red" or "dark",T("sets.modelsTip"),13)
 W.window(ui,R,shown,X0,Y+38,left,h-38,function(...) line(ui,...) end)
 local seen=B.seen
 for _,q in ipairs(R.picked and R.picked.places or {}) do seen[#seen+1]=q end
 detail(ui,R.picked,X0+left+8,Y,328,h)
end

-- ---- the best outfit of the bags
local function locks(ui,x,y,w)
 O.locked=O.locked or {}
 for j,slot in ipairs(M.slots) do
  local id=S.live.gear[slot]
  local px=x+(j-1)%9*34
  local py=y+math.floor((j-1)/9)*36
  local i=db.items[id]
  if id then F.slot(ui,px,py,31,{id=id,icon=i and i.icon},i and ui.qcolor[i.q]) else F.empty(ui,px,py,31) end
  if O.locked[slot] then F.stretch(ui,"skin6","gloss",px,py,31,31,"0A0908",.55);F.mark(ui,"none",px+16,py+16,20) end
  ui.hit(px,py,33,34,function() O.locked[slot]=not O.locked[slot] or nil end,M.slotNames[slot].."\n"..T(O.locked[slot] and "best.locked" or "best.lock"),id)
 end
end
local function best(ui,X0,Y,w,h)
 local N,G=S.ideal,S.goals
 N.follow()
 local left=330
 local wide=N.scope~="mine"
 F.well(ui,X0,Y,left,h)
 F.text(ui,X0+14,Y+8,left-28,24,T("best.title"),F.gold,16)
 for j,key in ipairs(N.scopes) do
  F.button(ui,X0+14+(j-1)*102,Y+38,98,30,T("best.in."..key),function() N.choose(key);R.line=1 end,N.scope==key and "red" or "dark",T("best.in."..key.."Tip"),13)
 end
 F.text(ui,X0+14,Y+76,left-28,36,wide and T("best.in."..N.scope.."Tip") or T(L.bankOpen and "best.withBank" or "best.noBank",#L.bags,#L.bank),F.dim,12,nil,2)
 F.text(ui,X0+14,Y+118,left-28,20,T("best.keepThese"),F.ink,13)
 locks(ui,X0+12,Y+142,left-24)
 local y=Y+224
 if not wide then
  F.check(ui,X0+14,y,left-28,32,T("best.wishes"),O.wishes,function() O.wishes=not O.wishes or nil end,T("best.wishesTip"));y=y+38
 end
 if wide then
  F.check(ui,X0+14,y,left-28,32,T("best.ranks"),N.ranks,function() N.withRanks(not N.ranks) end,T("best.ranksTip"));y=y+38
 end
 F.check(ui,X0+14,y,left-28,32,T("best.deep"),O.deep,function() O.deep=not O.deep or nil end,T("best.deepTip"));y=y+38
 -- One search or three: the answer on screen is for the question that was asked.
 F.check(ui,X0+14,y,left-28,32,T("best.whole"),O.whole,function() N.stop();O.whole=not O.whole or nil;P.forget() end,T("best.wholeTip"))
 local running=P.running or N.waiting
 y=Y+338
 if N.waiting then
  F.text(ui,X0+14,y,left-28,22,T("best.measuring"),F.gold,13)
  F.timer(ui,X0+14,y+26,left-28,10,G.total>0 and G.done/G.total or 0)
 elseif running and O.following then
  F.text(ui,X0+14,y,left-28,22,T("best.following"),F.gold,13)
  local q=O.following
  F.timer(ui,X0+14,y+26,left-28,10,q.from+q.wide*q.part)
 elseif running then
  local final=O.finalCount and O.finalCount>0
  local part=final and ((P.done-(P.candidates or 0))+(O.fraction or 0))/O.finalCount or O.exact and P.total>0 and P.done/P.total or (O.bound or 0)>0 and O.steps/O.bound or nil
  F.text(ui,X0+14,y,left-28,22,final and T("best.checking") or T("best.trying",P.candidates or 0),F.gold,13)
  if part then F.timer(ui,X0+14,y+26,left-28,10,part) end
 elseif O.reason then F.text(ui,X0+14,y,left-28,40,O.reason,F.tone.same,13,nil,2) end
 F.button(ui,X0+14,Y+h-50,left-28,38,T(running and "action.stop" or O.complete and "best.again" or "best.start"),function()
  if running then N.stop() else N.start() end
 end,running and "dark" or "red",T("best.startTip"),15)
 -- The answer is a list of moves, not a table of outfits.
 local x,broad=X0+left+8,w-left-8
 F.well(ui,x,Y,broad,h)
 local row=O.complete and O.results[O.index] or O.best
 if not row then
  F.mark(ui,"none",x+broad/2,Y+150,44)
  F.text(ui,x+40,Y+190,broad-80,60,T(running and "best.wait" or wide and "best.howIdeal" or "best.how"),F.ink,15,"CENTER",3);return
 end
 local value={delta=row.delta,margin=row.margin,n=row.n,note=row.note}
 local face=B.face(value)
 local extra=row.extra
 local none=not extra and (#row.changes==0 or O.complete and face~="up")
 W.head(ui,x,Y,broad,value,none and T("best.already") or #row.changes==0 and T("best.sameGear") or T(#row.changes>1 and "best.moves" or "best.move",#row.changes),none,O.complete and W.precise(row) or T("best.soFar"))
 -- The talents and the habits found for this outfit, and their part of the number.
 local LINE,top=44,Y+76
 if extra then
  local parts={}
  if extra.points>0 then parts[1]=T(S.many(extra.points) and "best.extraPoints" or "best.extraPoint",extra.points) end
  if extra.habits>0 then parts[#parts+1]=T(S.many(extra.habits) and "best.extraHabits" or "best.extraHabit",extra.habits) end
  local text=T("best.extra",W.number(extra.delta),table.concat(parts,T("tip.and")))
  F.text(ui,x+14,Y+72,broad-28,20,F.fit(text,13,broad-30),"9FD8FF",13)
  ui.hit(x+10,Y+72,broad-20,20,nil,text.."\n"..T("best.extraTip"))
  top=Y+98
 end
 local shown=math.floor((Y+h-52-top)/LINE)
 R.line=math.max(1,math.min(R.line,math.max(1,#row.changes-shown+1)))
 for j=0,shown-1 do
  local slot=row.changes[R.line+j]
  if not slot then break end
  local y=top+j*LINE
  local id,sid=row.base.gear[slot],row.base.suffix[slot]
  local o=O.pool and O.pool[(id or 0).."/"..(sid or 0)]
  local i=db.items[id]
  if id then F.slot(ui,x+14,y,36,{id=id,icon=i and i.icon},i and ui.qcolor[i.q]) else F.empty(ui,x+14,y,36) end
  F.text(ui,x+58,y,broad-76,20,F.fit(id and D.name(id) or T("best.free"),14,broad-78),i and ui.qcolor[i.q] or F.dim,14)
  F.text(ui,x+58,y+20,broad-76,18,F.fit(M.slotNames[slot].."   ·   "..(o and o.origin or T("best.twoHands")),12,broad-78),F.dim,12)
  ui.hit(x+10,y-2,broad-28,LINE-2,nil,M.slotNames[slot]..(o and "\n"..o.origin or ""),id,slot)
 end
 F.scroll(ui,x+broad-7,top,shown*LINE-6,R.line,shown,#row.changes,function(step) R.line=R.line+step end)
 if O.complete then
  local n,at=#O.results,Y+h-46
  if n>1 then
   F.button(ui,x+14,at+2,28,32,"<",function() O.index=math.max(1,O.index-1);R.line=1 end,"dark",T("best.others"),15)
   F.text(ui,x+42,at+2,54,32,T("best.rank",O.index,n),F.dim,12,"CENTER")
   F.button(ui,x+96,at+2,28,32,">",function() O.index=math.min(n,O.index+1);R.line=1 end,"dark",T("best.others"),15)
  end
  if #row.changes>0 or extra then
   F.button(ui,x+broad-162,at,148,36,T("best.wear"),function() W.change(function(b) wear(b,row.base) end,T("best.worn")) end,O.scope and "dark" or "red",T("sets.tryTip"),13)
   if O.scope and not none and #row.changes>0 then
    local kept=N.current() and S.same(N.current().gear,row.base.gear)
    F.button(ui,x+broad-318,at,150,36,T(kept and "best.unaim" or "best.aim"),function() if kept then N.drop() else N.keep(row,O.scope) end end,kept and "dark" or "red",T("best.aimTip"),13)
   end
  end
 end
end

-- ---- text in, text out
local function trade(ui,X0,Y,w,h)
 F.text(ui,X0+4,Y,w-8,24,T("trade.out"),F.gold,16)
 F.text(ui,X0+4,Y+24,w-8,20,T("trade.outText"),F.dim,13)
 local text=X.export(S.sheet)
 F.input(ui,X0,Y+50,w,32,"export",text,function() end)
 F.text(ui,X0+4,Y+104,w-8,24,T("trade.in"),F.gold,16)
 F.text(ui,X0+4,Y+128,w-8,20,T("trade.inText"),F.dim,13)
 F.input(ui,X0,Y+154,w,32,"import","",function(typed)
  if not typed:find("%S") then return end
  local got,why=X.import(typed)
  if not got then R.report=why;return end
  local parts={T(got.read>1 and "trade.pieces" or "trade.piece",got.read)}
  if got.unknown>0 then parts[#parts+1]=T(got.unknown>1 and "trade.unknowns" or "trade.unknown",got.unknown) end
  if got.enchants>0 then parts[#parts+1]=T(got.enchants>1 and "trade.enchants" or "trade.enchant",got.enchants) end
  parts[#parts+1]=T(got.talents and "trade.talents" or "trade.noTalents")
  R.report=table.concat(parts,", ").."."
  W.change(function(b) wear(b,{gear=got.gear,ench=got.ench,suffix=got.suffix,talents=got.talents});if got.talents and S.mana then S.mana.auto(b) end end,R.report)
 end,nil,T("trade.paste"))
 if R.report then F.text(ui,X0+4,Y+192,w-8,40,R.report,F.ink,14,nil,2) end
 F.text(ui,X0+4,Y+234,w-8,24,T("trade.pawn"),F.gold,16)
 F.text(ui,X0+4,Y+258,w-8,20,T("trade.pawnText"),F.dim,13)
 local line=not S.ep and X.pawn(S.fight.weights())
 if line then F.input(ui,X0,Y+284,w,32,"exportPawn",line,function() end)
 elseif not S.ep then F.button(ui,X0,Y+284,220,32,T("trade.weigh"),function() S.essential.navigate(3) end,"dark",T("trade.weighTip"),13) end
 for j=1,3 do F.text(ui,X0+4,Y+338+(j-1)*22,w-8,20,T("trade.how"..j),F.dim,12) end
end
function R.enter() R.view="list" end
function R.leave() S.ideal.stop() end
function R.draw(ui,X0,Y,w,h)
 local wide=170
 local n=0
 for _,key in ipairs(views) do
  if key~="best" or not S.ep then
   F.button(ui,X0+n*(wide+6),Y,wide,30,T("sets.view."..key),function() if R.view~=key then R.leave();R.view,R.first,R.line,R.report=key,1,1,nil end end,R.view==key and "red" or "dark",T("sets.view."..key.."Tip"),13);n=n+1
  end
 end
 if R.view~="list" and B.id and B.id:find("^sets|") then B.close() end
 local draw=R.view=="best" and best or R.view=="trade" and trade or compare
 draw(ui,X0,Y+38,w,h-38)
end
