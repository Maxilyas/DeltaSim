-- Fifth room of the workshop: whole outfits against the worn one, the one of another player among them, the best one
-- the bags can make, and outfits that come from elsewhere or go there. Always under the same preparation and fight.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local F,T,B,W,D,O,P,L,X=S.native,S.text,S.bench,S.workshop,S.describe,S.outfit,S.planner,S.loot,S.exchange
local R={view="list",first=1,line=1,needs="sixty"}
W.rooms.sets=R
local parts={"gear","ench","suffix","talents","options"}
local views={"list","best","combos","trade"}
local function alike(a,b)
 for _,part in ipairs({"gear","ench","suffix","talents"}) do if not S.same(a[part] or {},b[part] or {}) then return false end end
 return true
end
-- The first versions could keep one outfit several times under the same name: one of them is enough.
local read
local function saved()
 S.state.saved=S.state.saved or {}
 local list=S.state.saved
 if read~=list then
  read=list
  for j=#list,2,-1 do for k=1,j-1 do if list[k].name==list[j].name and alike(list[k],list[j]) then table.remove(list,j);break end end end
 end
 return list
end
-- The known builds are listed until there is an outfit to compare, of the player or just read on somebody else: among
-- fifteen raid builds nobody would find it. The button decides from then on.
function R.open() if R.models==nil then return #saved()==0 and #S.inspect.seen==0 end return R.models end

-- Wear an outfit and keep the preparation: a stone or a poison leaves only with its weapon.
local function wear(b,o)
 for _,key in ipairs(parts) do if o[key] then b[key]=M.copy(o[key]) end end
 b.needsTalents,b.fallback=nil,nil
 for _,slot in ipairs({16,17}) do
  if not M.hold(b,slot) and b.autoRaid and not S.mana then M.prepareHand(b,slot) end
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
-- The outfit of another player on this character: what the catalogue does not know, or that never came, keeps the
-- piece that is worn there. It weighs nothing on either side, and the room says how many there are.
local function borrowed(o,real)
 local z={gear=M.copy(o.gear),ench=M.copy(o.ench),suffix=M.copy(o.suffix)}
 local function mine(slot) z.gear[slot],z.ench[slot],z.suffix[slot]=real.gear[slot],real.ench[slot],real.suffix[slot] end
 for slot in pairs(o.miss) do mine(slot) end
 if o.miss[16] and (db.items[z.gear[16]] or {}).hand==4 then mine(17) end
 return z
end
-- One that was kept for the other way to play of a class with two engines leaves its talents there.
local function pieces(o) return S.roles.foreign(o) and {gear=M.copy(o.gear),ench=M.copy(o.ench or {}),suffix=M.copy(o.suffix or {})} or o end
-- "La tenue de Kaelis", "La tenue d’Élara".
local vowels={}
for c in ("AEIOUÀÁÂÃÄÅÆÈÉÊËÌÍÎÏÒÓÔÕÖØÙÚÛÜ"):gmatch("[%z\1-\127\194-\244][\128-\191]*") do vowels[c]=true end
local function belongs(name) return T(vowels[name:match("^[%z\1-\127\194-\244][\128-\191]*")] and "other.nameOf" or "other.name",name) end
-- Rings and trinkets have no side: the ones that both outfits wear face each other.
local function facing(o,real)
 local z={gear=M.copy(o.gear),ench=M.copy(o.ench or {}),suffix=M.copy(o.suffix or {}),talents=o.talents,options=o.options}
 for a=11,13,2 do
  local b=a+1
  local function common(x,y) return (z.gear[x]==real.gear[a] and 1 or 0)+(z.gear[y]==real.gear[b] and 1 or 0) end
  if common(b,a)>common(a,b) then for _,t in ipairs({z.gear,z.ench,z.suffix}) do t[a],t[b]=t[b],t[a] end end
 end
 return z
end
R.facing=facing
-- pick is what the player chose, key what is measured, against what: two outfits kept under one name are two questions.
-- read: the outfit as it was read on somebody else, with what it could not tell.
local function rows()
 local real=W.real()
 local list,against={},X.sign(real)
 local function add(pick,name,o,more)
  local row={pick="set"..pick,key="set"..X.sign(o).."<"..against,order=#list,name=name,outfit=o,base=function(b) wear(b,real) end,apply=function(b) wear(b,o) end}
  for k,v in pairs(more or {}) do row[k]=v end
  row.shown=facing(o,real)
  row.diff=changes(real,row.shown);row.talents=o.talents and not S.same(o.talents,real.talents) or nil
  list[#list+1]=row
 end
 add("worn",T("sets.worn"),real,{fixed={n=0,delta=0,margin=0,same=true},worn=true})
 if W.trying() then add("trial",T("sets.trial"),M.copy(S.sheet),{trial=true}) end
 for _,o in ipairs(S.inspect.seen) do add("seen"..o.guid,belongs(o.name),borrowed(o,real),{seen=o,read=o}) end
 for j,o in ipairs(saved()) do if o.gear then add("saved"..j.."/"..(o.name or ""),o.name or "?",o.miss and borrowed(o,real) or pieces(o),{saved=j,read=o.other and o or nil}) end end
 if R.open() then
  for j,p in ipairs(DeltaSimPresets) do
   -- A class that has roles only sees the outfits of its own, and some of its builds come without one.
   local mine=not S.roles.now or p.gear and p.role==S.roles.now.key
   local o=mine and M.preset(j,false,S.sheet.race)
   -- "Combat SS · BiS" in the words of the rooms.
   local build,when=p.name:match("^(.-) · (.+)$")
   build=build or p.name:gsub("  "," ")
   when=(p.tier=="pre" or when=="Pré-raid") and "sets.pre" or (p.tier=="bis" or when=="BiS") and "sets.bis" or nil
   if o then add("model"..j,(S.texts["build."..build] or build)..(when and "  ·  "..T(when) or ""),o,{model=j}) end
  end
 end
 return list
end
local fights={"solo","dungeon","raid"}
-- The chosen outfit in the three named fights: a choice that only holds in one of them shows here.
-- A tank who chose no aim holds in a raid and strikes alone (Foe.lua): the three answer here for the aim in place, the one of the unit.
local function elsewhere(row)
 local list={}
 local aim=S.roles.now and S.roles.now.side=="hold" and S.mana and S.mana.aim and S.mana.aim() or nil
 local function aimed(b) if aim then b.options=b.options or {};b.options.aim=aim end end
 for _,key in ipairs(fights) do
  list[#list+1]={key=row.key.."@"..key,where=key,
   base=function(b,fight) row.base(b);S.context.fight(key,fight);aimed(b) end,apply=function(b) row.apply(b);aimed(b) end}
 end
 return list
end
local function both(o) return (db.items[o.gear[16]] or {}).hand==4 end
-- What makes the difference: each place that changes, alone on the worn outfit, then the talents. Both hands change
-- together when one of them cannot follow alone: a two-handed weapon, or the same unique blade in the other hand.
local function parts(row)
 local real,o,list=W.real(),row.shown,{}
 local against="<"..X.sign(real)
 local function put(b,slots)
  for _,slot in ipairs(slots) do b.gear[slot],b.ench[slot],b.suffix[slot]=o.gear[slot],o.ench[slot],o.suffix[slot] end
  return b
 end
 local function alone(slots) return put({gear=M.copy(real.gear),ench=M.copy(real.ench),suffix=M.copy(real.suffix)},slots) end
 local function add(z,q)
  q.key,q.order,q.base,q.apply="part"..X.sign(z)..against,#list,row.base,function(b) wear(b,z) end
  list[#list+1]=q
 end
 local hands,done=both(real)~=both(o)
 for _,slot in ipairs({16,17}) do hands=hands or o.gear[slot]~=real.gear[slot] and not M.canEquip(alone({slot}).gear,slot,o.gear[slot]) end
 for _,c in ipairs(row.diff) do
  local pair=hands and (c.slot==16 or c.slot==17)
  if not pair or not done then
   local slots=pair and {16,17} or {c.slot}
   add(alone(slots),{slot=pair and 16 or c.slot,pair=pair or nil,piece=c.piece,try=function(b) wear(b,put({gear=M.copy(b.gear),ench=M.copy(b.ench),suffix=M.copy(b.suffix)},slots)) end})
   done=done or pair
  end
 end
 if row.talents then
  add({gear=real.gear,ench=real.ench,suffix=real.suffix,talents=o.talents,options=o.options},{talents=true,try=function(b) wear(b,{talents=o.talents,options=o.options}) end})
 end
 return list
end
local function ahead(a,b)
 local u,v=a.value,b.value
 if (u~=nil)~=(v~=nil) then return u~=nil end
 if u and u.delta~=v.delta then return u.delta>v.delta end
 return a.order<b.order
end
local function list()
 local id="sets|"..tostring(R.open()).."|"..#saved().."|"..(R.stamp or 0)
 if not B.current(id) then
  R.rows=rows()
  local all={}
  for _,row in ipairs(R.rows) do all[#all+1]=row end
  -- Only what is on screen is measured in the other fights.
  for _,row in ipairs(R.rows) do if not row.worn then row.places=elsewhere(row);for _,q in ipairs(row.places) do all[#all+1]=q end end end
  B.show(id,all)
 end
 local shown={}
 for _,row in ipairs(R.rows) do shown[#shown+1]=row end
 table.sort(shown,ahead)
 R.picked=nil
 for _,row in ipairs(shown) do if row.pick==R.key then R.picked=row end end
 if not R.picked then
  for _,row in ipairs(shown) do if row.trial or not R.picked and not row.worn then R.picked=row end end
  R.picked=R.picked or shown[1]
 end
 if not R.picked.worn and not R.picked.parts then R.picked.parts=parts(R.picked);B.join(R.picked.parts) end
 for _,row in ipairs(shown) do row.wanted=row==R.picked or nil end
 return shown
end
local function summary(row)
 if row.worn then return T("sets.wornText") end
 if row.error then return row.error end
 local n=#row.diff
 local text=n==0 and T("sets.same") or T(n>1 and "sets.diffs" or "sets.diff",n)
 return row.outfit.talents and text.."   ·   "..split(row.outfit.talents) or T("other.yours",text)
end
local function line(ui,row,x,y,w,full)
 local on=R.picked==row
 if on then F.well(ui,x,y,w,W.LINE-3,true) end
 local size=F.width(row.name,14)<=w-160 and 14 or 12
 F.text(ui,x+12,y+2,w-160,22,F.fit(row.name,size,w-160),row.worn and F.gold or row.trial and "9FD8FF" or F.ink,size)
 F.text(ui,x+12,y+23,w-160,18,F.fit(summary(row),12,w-160),F.dim,12)
 if row.worn then F.text(ui,x+w-110,y,100,W.LINE-4,T("sets.reference"),F.dim,12,"RIGHT")
 elseif not row.error and not B.blocked then W.value(ui,row.value,x+w-8,y,W.LINE-4,full,60) end
 ui.hit(x,y,w,W.LINE-3,function() R.key,R.line,R.sure=row.pick,1,nil end,row.name.."\n"..summary(row)..(row.value and not row.worn and "\n"..W.explain(row.value) or "")).answer=row.value and not row.worn and W.answer(row.value,{notes=summary(row)}) or nil
end
-- One change of the chosen outfit, with what it brings by itself.
local function change(ui,row,q,x,y,w)
 local v=#row.parts==1 and row.value or q.value
 local text=q.error and "?" or not v and "…" or math.abs(v.delta)<.05 and "=" or W.number(v.delta)
 F.text(ui,x+w-58,y,58,36,text,v and not q.error and (v.n>0 and v.n<B.firm and F.dim or F.tone[B.face(v)]) or F.dim,15,"RIGHT")
 local wide,tip,id=w-102
 local try=not row.trial and function() W.change(q.try,T("sets.triedPart")) end or nil
 if q.talents then
  F.text(ui,x,y,w-62,18,T("room.talents"),F.dim,12)
  F.text(ui,x,y+17,w-62,20,split(row.outfit.talents),F.ink,13)
  tip=T("room.talents").."   "..split(row.outfit.talents)
 else
  local o=row.shown
  id=o.gear[q.slot]
  local i=db.items[id]
  if id then F.slot(ui,x,y+2,32,{id=id,icon=i and i.icon},i and ui.qcolor[i.q]) else F.empty(ui,x,y+2,32) end
  local e=M.enchant(o,q.slot)
  local name=id and D.name(id) or T("aspect.none")
  local where=q.pair and T("sets.hands") or M.slotNames[q.slot]
  F.text(ui,x+40,y,wide,20,F.fit(name,13,wide),i and ui.qcolor[i.q] or F.dim,13)
  F.text(ui,x+40,y+19,wide,17,F.fit(where..(q.piece and "" or "   ·   "..(e and D.enchant(e) or T("work.noEnchant"))),11,wide),F.dim,11)
  tip=where..(q.pair and o.gear[17] and "\n"..(D.name(o.gear[17]) or "?") or "")..(e and "\n"..D.enchant(e) or "")
 end
 tip=tip.."\n"..(q.error or T("sets.part").."\n"..W.explain(v))..(try and "\n"..T("sets.partTry") or "")
 local area=ui.hit(x-4,y,w+8,38,try,tip,id,q.slot)
 if v and not q.error then area.answer=W.answer(v,{notes=T("sets.part")..(try and "\n"..T("sets.partTry") or "")},q.slot,not q.pair and S.live.gear[q.slot] or nil) end
end
-- What the chosen outfit changes, place by place.
local function detail(ui,row,X0,Y,w,h)
 F.well(ui,X0,Y,w,h)
 if not row then return end
 local told=S.share.ready(row.value) and not row.worn
 local free=w-28-(told and 84 or 0)
 -- A long name takes two lines rather than losing its end.
 local size=F.width(row.name,16)<=free and 16 or F.width(row.name,13)<=free and 13 or 12
 local two=size==12 and F.width(row.name,12)>free
 F.text(ui,X0+14,Y+(two and 3 or 6),free,two and 30 or 24,two and F.lay(row.name,12,free,2) or row.name,F.gold,size,nil,two and 2 or nil)
 if told then S.share.button(ui,X0+w-86,Y+8,function() return S.share.outfit(row) end) end
 local y=Y+34
 if row.worn then F.text(ui,X0+14,y,w-28,60,T("sets.wornHow"),F.dim,13,nil,3);return end
 -- Does it hold elsewhere?
 if row.places and not S.ep and not B.blocked then
  local wide=(w-28)/3
  for j,q in ipairs(row.places) do
   local v=q.value
   local x=X0+14+(j-1)*wide
   F.text(ui,x,y,wide-6,18,T("context."..q.where),F.dim,12,"CENTER")
   F.text(ui,x,y+17,wide-6,24,v and (math.abs(v.delta)<.05 and "=" or W.number(v.delta)) or "…",v and (v.n<B.firm and F.dim or F.tone[B.face(v)]) or F.dim,17,"CENTER")
   ui.hit(x,y,wide-6,42,S.share.shift(function() return S.share.outfit(row,q) end),T("context."..q.where).."\n"..W.explain(v)..(S.share.ready(v) and "\n"..T("share.shift") or "")).answer=v and W.answer(v,{notes=S.share.ready(v) and T("share.shift") or nil}) or nil
  end
  y=y+50
 end
 local note=row.read and S.inspect.note(row.read)
 if note then
  local two=F.width(note,12)>w-28
  F.text(ui,X0+14,y-4,w-28,two and 32 or 18,F.lay(note,12,w-28,two and 2 or 1),F.tone.same,12,nil,two and 2 or nil)
  y=y+(two and 32 or 18)
 end
 local LINE=40
 local bottom=Y+h-46
 local all={}
 for _,q in ipairs(row.parts) do all[#all+1]=q end
 table.sort(all,ahead)
 if #all==0 then F.text(ui,X0+14,y+10,w-28,40,T("sets.same"),F.dim,13,nil,2)
 else
  F.text(ui,X0+14,y-2,w-28,20,T(#all>1 and "sets.parts" or "items.changes"),F.gold,13)
  y=y+20
 end
 local shown=math.floor((bottom-y)/LINE)
 R.line=math.max(1,math.min(R.line,math.max(1,#all-shown+1)))
 for j=0,shown-1 do
  local q=all[R.line+j]
  if not q then break end
  change(ui,row,q,X0+14,y+j*LINE,w-32)
 end
 F.scroll(ui,X0+w-7,y,shown*LINE-4,R.line,shown,#all,function(step) R.line=R.line+step end)
 local at=Y+h-38
 if row.trial then
  F.button(ui,X0+10,at,w-20,30,T("sets.keep"),function() R.keep() end,"red",T("sets.keepTip"),14)
 else
  local second=row.saved or row.seen
  F.button(ui,X0+10,at,second and w-128 or w-20,30,T("sets.try"),function() W.change(function(b) wear(b,row.outfit) end,T("sets.tried",row.name)) end,"red",T("sets.tryTip"),14)
  if row.seen then F.button(ui,X0+w-112,at,102,30,T("other.keep"),function() R.adopt(row) end,"dark",T("other.keepTip"),12)
  elseif row.saved then
   F.button(ui,X0+w-112,at,102,30,T(R.sure==row.pick and "sets.sure" or "sets.drop"),function()
    if R.sure==row.pick then table.remove(saved(),row.saved);R.sure,R.key=nil,nil;R.stamp=(R.stamp or 0)+1 else R.sure=row.pick end
   end,"dark",T("sets.dropTip"),12)
  end
 end
end
-- Two outfits never share a name, and the same one is not kept twice under it.
local function keep(o)
 local wanted,n,twin,at=o.name,1
 repeat
  twin=nil
  for j,q in ipairs(saved()) do if q.name==o.name then twin,at=q,j end end
  if twin then
   if alike(twin,o) then
    R.name,R.key,R.reveal=nil,"setsaved"..at.."/"..o.name,true
    S.message=T("sets.already",o.name)
    return
   end
   n=n+1;o.name=wanted.." ("..n..")"
  end
 until not twin
 table.insert(saved(),1,o)
 -- The list goes to the line of the new one, wherever its number puts it.
 R.name,R.key,R.stamp,R.reveal=nil,"setsaved1/"..o.name,(R.stamp or 0)+1,true
 S.message=T("sets.kept",o.name)
end
function R.keep(name)
 local b=M.copy(S.sheet)
 b.name=name or R.name and R.name:find("%S") and R.name or T("sets.default",date and date(T("sets.date")) or #saved()+1)
 keep(b)
end
-- An outfit that was just read (Inspect.lua): the list opens on it.
function R.meet(o)
 R.view,R.key,R.first,R.line,R.sure,R.reveal="list","setseen"..o.guid,1,1,nil,true
 R.stamp=(R.stamp or 0)+1
end
-- The player keeps the outfit of somebody else, as it was read: the places that nobody could read stay mine. From here
-- on, and only from here, this name is in the saved file. other tells the chat that it is a sentence already.
function R.adopt(row)
 for j=#S.inspect.seen,1,-1 do if S.inspect.seen[j]==row.seen then table.remove(S.inspect.seen,j) end end
 local o,miss=row.seen
 for slot in pairs(o.miss) do miss=miss or {};miss[slot]=true end
 keep({name=row.name,other=true,miss=miss,bare=o.bare>0 and o.bare or nil,gear=M.copy(o.gear),ench=M.copy(o.ench),suffix=M.copy(o.suffix),dpsVersion=S.mana and 1 or nil})
end
-- Under the list, the outfit of somebody else: who is targeted, why it can or cannot be read, and the button that does.
local STRIP=54
local function strip(ui,X0,Y,w)
 local who,why,open=S.inspect.view()
 local free=w-24-(open and 126 or 0)
 local title=who and (who.level and who.level>0 and T("other.who",who.name,who.class,who.level) or who.name) or T("other.title")
 F.well(ui,X0,Y,w,STRIP)
 local size=F.width(title,14)<=free and 14 or 12
 F.text(ui,X0+12,Y+3,free,20,F.fit(title,size,free),F.gold,size)
 F.text(ui,X0+12,Y+22,free,30,F.lay(T("other."..(why or "ready"),T("class."..S.class.key)),12,free,2),F.dim,12,nil,2)
 if open then F.button(ui,X0+w-128,Y+11,118,32,T(why=="again" and "other.reread" or "other.read"),function() S.inspect.read(who.unit) end,why and "dark" or "red",T("other.readTip"),14) end
end
local function compare(ui,X0,Y,w,h)
 local shown=list()
 R.shown=shown
 -- The outfit on trial has one number on the whole page: the one of the bar below.
 local r=S.results
 -- So has the same outfit kept under a name. The one of another player is worn with the talents of the character.
 local real=W.real()
 local function tried(o)
  for _,part in ipairs({"gear","ench","suffix","talents"}) do if not S.same(o[part] or part=="talents" and real.talents or {},S.sheet[part] or {}) then return false end end
  return true
 end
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
 local trial=W.trying()
 F.button(ui,X0+left-262,Y,128,30,T(trial and "sets.keepShort" or "sets.keepMine"),function() R.keep() end,"dark",T(trial and "sets.keepTip" or "sets.keepMineTip"),13)
 F.button(ui,X0+left-128,Y,128,30,T("sets.models"),function() R.models=not R.open();R.first=1 end,R.open() and "red" or "dark",T("sets.modelsTip"),13)
 if R.reveal then
  for j,row in ipairs(shown) do if row==R.picked then R.first=j-2 end end
  if R.picked.value then R.reveal=nil end
 end
 W.window(ui,R,shown,X0,Y+38,left,h-44-STRIP,function(...) line(ui,...) end)
 strip(ui,X0,Y+h-STRIP,left)
 -- All the changes of the chosen outfit, on screen or under the scroll: the biggest ones have to be found.
 local seen=B.seen
 for _,q in ipairs(R.picked.places or {}) do seen[#seen+1]=q end
 for _,q in ipairs(R.picked.parts or {}) do seen[#seen+1]=q end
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
 -- A clear gap with an effect that is not counted has to be looked at: neither a gain nor "already the best".
 local open=row.note and row.delta>(row.margin or 0)
 local none=not extra and (#row.changes==0 or O.complete and face~="up" and not open)
 W.head(ui,x,Y,broad,value,none and T("best.already") or #row.changes==0 and T("best.sameGear") or T(#row.changes>1 and "best.moves" or "best.move",#row.changes),none,
  O.complete and W.precise(row)..(open and face~="up" and "  "..T("best.open") or "") or T("best.soFar"))
 if open and face~="up" and O.complete then ui.hit(x+10,Y+48,broad-20,22,nil,row.note) end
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
  -- The numbers of this outfit are without an enchant that the new piece cannot hold: the line says so before its origin.
  local gone=id and row.from and not row.base.ench[slot] and M.enchant(row.from,slot)
  F.text(ui,x+58,y+20,broad-76,18,F.fit(M.slotNames[slot].."   ·   "..(gone and T("best.lost").."   ·   " or "")..(o and o.origin or T("best.twoHands")),12,broad-78),F.dim,12)
  ui.hit(x+10,y-2,broad-28,LINE-2,nil,M.slotNames[slot]..(o and "\n"..o.origin or "")..(gone and "\n"..T("tip.enchantLost",S.describe.enchant(gone)) or ""),id,slot)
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
 F.text(ui,X0+4,Y,w-300,24,T("trade.out"),F.gold,16)
 -- At level 60 the whole fight can leave too: what WoWSims needs to find this DPS again, when a page there plays this character.
 local all=S.engine and not S.ep and S.live.level==60 and not S.profile().error and not (S.mana and S.mana.homeless and S.mana.homeless(S.sheet))
 if all then
  for j,kind in ipairs({"outfit","fight"}) do
   F.button(ui,X0+w-292+(j-1)*148,Y-3,144,27,T("trade."..kind),function() R.whole=kind=="fight" or nil end,(R.whole or false)==(kind=="fight") and "red" or "dark",T("trade."..kind.."Tip"),13)
  end
  all=R.whole
 end
 F.text(ui,X0+4,Y+24,w-8,20,T(all and "trade.fightText" or "trade.outText"),F.dim,13)
 local text=all and X.fight(S.sheet,DeltaSimDB) or X.export(S.sheet)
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
function R.leave() S.ideal.stop();S.combos.stop() end
function R.draw(ui,X0,Y,w,h)
 local wide=170
 local n=0
 for _,key in ipairs(views) do
  if key~="best" and key~="combos" or not S.ep then
   F.button(ui,X0+n*(wide+6),Y,wide,30,T("sets.view."..key),function() if R.view~=key then R.leave();R.view,R.first,R.line,R.report=key,1,1,nil end end,R.view==key and "red" or "dark",T("sets.view."..key.."Tip"),13);n=n+1
  end
 end
 local draw=R.view=="best" and best or R.view=="combos" and S.combos.draw or R.view=="trade" and trade or compare
 -- Only when the list leaves: closed under its own drawing, it would start again at every frame.
 if draw~=compare and B.id and B.id:find("^sets|") then B.close() end
 draw(ui,X0,Y+38,w,h-38)
end
