-- Third room of the workshop: what the group, the bags and the raid bring, each with its worth.
-- Everything is measured against its absence, so that two potions can be read side by side.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local F,T,B,W,D=S.native,S.text,S.bench,S.workshop,S.describe
local R={part="group",kind="all",query="",first=1,needs="fights"}
W.rooms.prep=R
local parts={"group","drink","enemy"}
local kinds={{"all"},{"potion",1},{"elixir",2,11},{"food",3},{"other",0,4,5,6,7,12,13}}
-- The enemy: by family, and only one counts in each of the first two (Engine.lua, majorArmor and minorArmor).
local families={{"major","sunder","exposeArmor"},{"minor","curseOfRecklessness","faerieFire"},{"rest","curseOfElements","giftOfArthas"}}
local rival={sunder="exposeArmor",exposeArmor="sunder",curseOfRecklessness="faerieFire",faerieFire="curseOfRecklessness"}
local debuffs={{"sunder",7386},{"exposeArmor",8647},{"curseOfRecklessness",704},{"faerieFire",770},{"curseOfElements",1311680},{"giftOfArthas",11374}}
-- The curse has a new spell in this client. Its picture comes from there, this one stands for it before it answers.
DeltaSimSpellIcons[1311680]=DeltaSimSpellIcons[1311680] or "warlock_curse_shadow"
local function weapon(slot) local i=db.items[S.sheet.gear[slot]];return i and i.low and i.kind==13 end

-- ---- the choices
-- What was read on him (« Comme en ce moment ») keeps the number of its spell on the sheet, and its tile says what that one gives. Once taken off, a
-- buff of the group is again the one of level 60. A bonus of the world has no other: its tile stays to put it back (read), until everything changes.
local read={}
local function groupRows()
 local rows={}
 for k,on in pairs(S.sheet.buffs) do if DeltaSimAuras.world[on] then read[k]=on end end
 for _,q in ipairs(D.buffs) do
  local k=q[1]
  local held=S.sheet.buffs[k] or true -- true, or the number of a lower rank
  local text=S.mana and S.mana.help and not S.mana.help(k) and "" or D.buffTips[k] or D.worn("buffs",k,D.item({stats=M.gives({buffs={[k]=held},at=S.sheet.at},k) or {}}),held~=true and held or nil)
  -- One that changes nothing in this simulation only shows while an older sheet still holds it.
  if text~="" or S.sheet.buffs[k] then rows[#rows+1]={key="b"..k,buff=k,name=q[2],text=text,idle=text=="",
   base=function(b)
    if b.buffs[k] then M.toggleBuff(b,k) else M.toggleBuff(b,k);b.buffs[k]=nil end
   end,
   apply=function(b) b.buffs[k]=held end,
   run=function(b) M.toggleBuff(b,k) end} end
 end
 -- The bonuses of the world that he carries: only those that were read on him have a tile, nobody chooses them from here.
 local far={}
 for k,on in pairs(read) do far[#far+1]={k,on,S.names.spell(on) or T("prep.world")} end
 table.sort(far,function(x,y) return x[3]..x[1]<y[3]..y[1] end)
 for _,q in ipairs(far) do
  local k,on=q[1],q[2]
  rows[#rows+1]={key="b"..k..on,buff=k,spell=on,name=q[3],text=D.world(on),base=function(b) b.buffs[k]=nil end,apply=function(b) b.buffs[k]=on end,
   run=function(b) b.buffs[k]=not b.buffs[k] and on or nil end}
 end
 return rows
end
local function drinkRows()
 local rows={}
 local wanted=R.query:lower()
 local allowed
 for _,k in ipairs(kinds) do if k[1]==R.kind and k[2] then allowed={};for j=2,#k do allowed[k[j]]=true end end end
 for id,i in pairs(db.consumes) do
  local kind=i.kind or 0
  local text=not (S.mana and S.mana.drink and not S.mana.drink(id,i)) and D.consume(id,i) or nil
  local name=D.name(id) or i.name
  -- A stone that a Warlock makes joins the oil of his weapon: it has its place here, as the scroll of a Mage does.
  if (kind~=6 or i.made and S.mana) and (kind~=13 or S.mana and S.mana.scrolls) and not (S.mana and kind==12 and not S.mana.potions[id] and not (S.mana.drink and S.mana.drink(id,i))) and (not allowed or allowed[kind]) and (text or wanted~="")
     and (wanted=="" or name:lower():find(wanted,1,true) or i.name:lower():find(wanted,1,true) or tostring(id):find(wanted,1,true)) then
   rows[#rows+1]={key="c"..id,id=id,icon=i.icon,name=name,text=text or T("prep.nothing"),
    order=(M.food[id] and 1000 or 0)+(i.stats.ap or 0)+2*(i.stats.agi or 0)+(i.stats.str or 0)+(i.stats.sp or 0)+(i.damage or 0)/10+(S.mana and S.mana.potions[id] and 200 or 0),
    base=function(b)
     for _,other in ipairs(M.rivals(b,id)) do b.consumes[other]=nil end
     b.consumes[id]=nil
    end,
    apply=function(b) b.consumes[id]=true end,
    run=function(b)
     local ok,err=M.toggleFood(b,id)
     if not ok then return err end
    end}
  end
 end
 table.sort(rows,function(x,y) if x.order~=y.order then return x.order>y.order end return x.id<y.id end)
 return rows
end
local function enemyRows()
 local rows={}
 for _,q in ipairs(debuffs) do
  local k=q[1]
  if not (S.mana and S.mana.debuffs) or S.mana.debuffs[k] then rows[#rows+1]={key="d"..k,debuff=k,name=T("debuff."..k),spell=q[2],text=T("debuff."..k..".text"),
   base=function(_,fight) fight.target[k]=nil;if rival[k] then fight.target[rival[k]]=nil end end,
   apply=function(_,fight) fight.target[k]=true end} end
 end
 return rows
end
-- Two elixirs of the same statistic do not add up: said where the second one brings nothing.
local function brewed(row) local i=row.id and db.consumes[row.id];return i and M.brew(row.id,i) and "\n"..T("prep.brew") or "" end
local function active(row)
 if row.buff then return S.sheet.buffs[row.buff] and true or false end
 if row.debuff then return DeltaSimDB.target[row.debuff] and true or false end
 return S.sheet.consumes[row.id] and true or false
end
-- Many choices share one place: a click puts one in and takes another out. Beside a choice that waits, the number is
-- the one of that click, once both are measured.
local function replaced(row)
 if row.debuff then return not active(row) and rival[row.debuff] and DeltaSimDB.target[rival[row.debuff]] and {"d"..rival[row.debuff]} or nil end
 if active(row) or not row.run then return end
 local b,out=M.copy(S.sheet),{}
 row.run(b)
 local field=row.buff and "buffs" or "consumes"
 for k,on in pairs(S.sheet[field]) do if on and not b[field][k] then out[#out+1]=(row.buff and "b" or "c")..k end end
 return #out>0 and out or nil
end
local function click(row)
 local v=row.value
 if not v or not row.out or active(row) then return v end
 local names,delta,square,n={},v.delta,(v.margin or 0)^2,v.n
 for j,key in ipairs(row.out) do
  local other=R.by[key]
  if not other then return v end
  names[j]=other.name
  if not other.value then return nil,table.concat(names,", ") end
  delta,square,n=delta-other.value.delta,square+(other.value.margin or 0)^2,math.min(n,other.value.n)
 end
 return {delta=delta,margin=math.sqrt(square),n=n,note=v.note,floor=v.floor},table.concat(names,", ")
end
local function told(row)
 local v,names=click(row)
 if not row.value then return "" end
 return names and "\n"..T("prep.instead",names,v and W.explain(v) or "…") or "\n"..T("prep.brings",W.explain(row.value))
end
-- The same for its block. on: what a click would do, in words.
local function answer(row,on)
 local v,names=click(row)
 local o={from=(row.text or "")..brewed(row),notes=T(on and "prep.takeOff" or "prep.putOn")}
 if not row.value or names and not v then return end
 if names then return W.answer(v,o,nil,nil,"prep.instead",names) end
 return W.answer(row.value,o,nil,nil,"prep.brings")
end
-- What is on first, then from the biggest gain of a click to the biggest loss: the order of the numbers that are written. What
-- waits for its number, or brings nothing, keeps its rank after the gains.
local function sorted(rows)
 local at={}
 for j,row in ipairs(rows) do
  local v=click(row)
  local n=v and math.abs(v.delta)>=.05 and v.delta or 0
  at[row]={on=active(row) and 1 or 0,n=n,j=j}
 end
 table.sort(rows,function(x,y)
  local a,b=at[x],at[y]
  if a.on~=b.on then return a.on>b.on end
  if a.n~=b.n then return a.n>b.n end
  return a.j<b.j
 end)
 return rows
end
-- What the tiles of the group say hangs on the sheet, for a rank or a bonus that was read, and on the enemy, for what does nothing in a raid.
local function facts()
 if R.part~="group" then return "" end
 local out={D.raid() and "raid" or ""}
 for k,on in pairs(S.sheet.buffs) do if on and on~=true then out[#out+1]=k..on end end
 table.sort(out)
 return table.concat(out," ")
end
local function list()
 -- A cat and a healer of the same class do not drink the same things.
 local id="prep|"..(S.roles.now and S.roles.now.key or "").."|"..R.part.."|"..(R.part=="drink" and R.kind.."|"..R.query or "")
 local now=facts()
 local fresh=R.id~=id or R.told~=now
 if fresh then R.id,R.told,R.rows=id,now,(R.part=="group" and groupRows or R.part=="drink" and drinkRows or enemyRows)() end
 if fresh or not B.current(id) then
  B.show(id,R.rows);R.by={}
  for _,row in ipairs(R.rows) do R.by[row.key]=row end
  for _,row in ipairs(R.rows) do row.out=replaced(row) end
 end
 local rows=R.rows
 if R.part=="drink" then
  rows={}
  for _,row in ipairs(R.rows) do if not row.error then rows[#rows+1]=row end end
  W.steady(R,id,sorted(rows))
 elseif R.part=="group" and B.done==B.total then
  -- The buffs take their order once all of them have their number: tiles that move while they count cannot be read.
  rows={}
  for j,row in ipairs(R.rows) do rows[j]=row end
  W.steady(R,id,sorted(rows))
 end
 return rows
end
local function toggle(row)
 if row.debuff then W.fight(function(d)
  local t,k=d.target,row.debuff
  -- "false", never nothing: what is missing takes its first value back at the next login (UI.lua).
  t[k]=not t[k]
  if t[k] and rival[k] then t[rival[k]]=false end
 end)
 else W.change(row.run) end
end
R.toggle=toggle
-- What a raid puts on a boss when nobody chose anything (Profiles.lua, M.target), or nothing at all.
local function weaken(t,on) for _,q in ipairs(debuffs) do t[q[1]]=on and M.target[q[1]] or false end end
-- A whole raid, or nobody: the enemy goes with the rest, and comes back with it one step earlier.
local before=setmetatable({},{__mode="k"})
local function whole(on)
 local was,t={},DeltaSimDB.target
 for _,q in ipairs(debuffs) do was[q[1]]=t[q[1]] or false end
 local n=S.past[#S.past]
 read,R.id={},nil
 if not W.change(function(b) M.prepareRaid(b,on,S.state);weaken(t,on) end,T(on and "prep.raidDone" or "prep.noneDone")) then return end
 -- The sheet was already so, and the enemy was not: that is a step of its own.
 if S.past[#S.past]==n then
  local moved
  for _,q in ipairs(debuffs) do moved=moved or was[q[1]]~=(t[q[1]] or false) end
  if not moved then return end
  S.past[#S.past+1]=M.copy(S.sheet)
 end
 before[S.past[#S.past]]=was
end
function R.back(step)
 local was=before[step]
 if was then for _,q in ipairs(debuffs) do DeltaSimDB.target[q[1]]=was[q[1]] end end
end

-- ---- drawing
local function tiles(ui,rows,x,y,w,h)
 local columns,tall=3,36
 local lines=math.floor((h-4)/tall)
 local total=math.ceil(#rows/columns)
 R.first=math.max(1,math.min(R.first,math.max(1,total-lines+1)))
 local wide=math.floor((w-8-(columns-1)*6)/columns)
 local seen={}
 for j=1,lines*columns do
  local row=rows[(R.first-1)*columns+j]
  if row then
   seen[#seen+1]=row
   local on,v=active(row),row.value
   local note,color=W.note((click(row)))
   if not v and row.error then note="" end
   local tip=row.name..(row.text~="" and "\n"..row.text or "")..brewed(row)
   tip=tip..told(row)
   tip=tip.."\n"..T(on and "prep.takeOff" or "prep.putOn")
   local spell,item=row.spell or D.buffIcons[row.buff],D.buffItems[row.buff]
   local area=F.check(ui,x+(j-1)%columns*(wide+6),y+math.floor((j-1)/columns)*tall,wide,tall-4,row.name,on,function() toggle(row) end,tip,item and {id=item} or spell and {spell=spell} or nil,note,color)
   area.nativeTip,area.answer=tip:gsub("^[^\n]*\n","",1),answer(row,on)
  end
 end
 B.look(seen)
 F.scroll(ui,x+w-5,y,lines*tall-4,R.first,lines,total,function(step) R.first=R.first+step end)
end
-- What the raid puts on the enemy: a family on each line, what each one does, and how far this is from the usual raid.
local function enemy(ui,rows,x,y,w,h)
 local by,seen,more,less,any={},{},{},{},false
 for _,row in ipairs(rows) do by[row.debuff]=row end
 local wide,tall=math.floor((w-8)/2),50
 for _,family in ipairs(families) do
  local n=0
  for j=2,#family do
   local row=by[family[j]]
   if row then
    if n==0 then
     local title=T("prep.family."..family[1])
     F.text(ui,x+4,y,w-8,20,title,F.gold,14)
     F.text(ui,x+14+F.width(title,14),y,w-24-F.width(title,14),20,T("prep.family."..family[1]..".how"),F.dim,12)
     y=y+24
    end
    seen[#seen+1]=row
    local on,usual=active(row),M.target[row.debuff]
    local left=x+n*(wide+8)
    any=any or on
    if on and not usual then more[#more+1]=row.name elseif usual and not on then less[#less+1]=row.name end
    F.well(ui,left,y,wide,tall,on)
    ui.icon(left+7,y+7,36,nil,row.spell,not on)
    local note,color=W.note((click(row)))
    F.text(ui,left+52,y+4,wide-112,22,F.fit(row.name,14,wide-112),on and F.ink or F.dim,14)
    F.text(ui,left+52,y+25,wide-60,18,F.fit(row.text..(usual and "   ·   "..T("prep.usual") or ""),12,wide-60),F.dim,12)
    F.text(ui,left+wide-62,y+4,54,22,note or "",color or F.dim,13,"RIGHT")
    local tip=row.name.."\n"..row.text..told(row).."\n"..T(on and "prep.takeOff" or "prep.putOn")
    local area=ui.hit(left,y,wide,tall,function() toggle(row) end,tip,nil,nil,row.spell)
    area.nativeTip,area.answer=tip:gsub("^[^\n]*\n","",1),answer(row,on)
    n=n+1
   end
  end
  if n>0 then y=y+tall+12 end
 end
 B.look(seen)
 -- Where this stands beside what the addon takes when nobody chose anything, and the way back to it.
 local same=#more+#less==0
 local function named(list) local last=table.remove(list);return #list>0 and table.concat(list,", ")..T("tip.and")..last or last end
 local said={}
 if #less>0 then said[1]=T("prep.enemyLess",named(less)) end
 if #more>0 then said[#said+1]=T("prep.enemyMore",named(more)) end
 local text=same and T("prep.enemyUsual") or not any and T("prep.enemyNone") or
  T("prep.enemyChanged",table.concat(said,", "))
 local room=same and w-12 or w-220
 F.text(ui,x+6,y+4,room,40,F.lay(text,13,room,2),same and F.dim or F.tone.same,13,nil,2)
 if not same then F.button(ui,x+w-200,y+4,200,34,T("prep.enemyBack"),function() W.fight(function(d) weaken(d.target,true) end,T("prep.enemyBackDone")) end,"red",T("prep.enemyBackTip"),14) end
end
local function line(ui,row,x,y,w,full)
 local on=active(row)
 if on then F.well(ui,x,y,w,W.LINE-3,true) end
 W.picture(ui,row,x+5,y+3,37)
 local wide=w-300
 local size=F.width(row.name,14)<=wide and 14 or 12
 F.text(ui,x+50,y+2,wide,22,F.fit(row.name,size,wide),F.ink,size)
 F.text(ui,x+50,y+23,wide,18,F.fit(row.text,12,wide),F.dim,12)
 if on then F.text(ui,x+w-250,y,46,W.LINE-4,T("prep.active"),"9FD8FF",12) end
 W.value(ui,(click(row)),x+w-8,y,W.LINE-4,full)
 local tip=row.name.."\n"..row.text..brewed(row)..told(row).."\n"..T(on and "prep.takeOff" or "prep.putOn")
 local area=ui.hit(x,y,w,W.LINE-3,function() toggle(row) end,tip,row.id)
 area.nativeTip=tip:gsub("^[^\n]*\n","",1);area.row=true;area.answer=answer(row,on)
end
local function count(t) local n=0;for _,on in pairs(t) do if on then n=n+1 end end return n end
local function hand(ui,slot,x,y,w)
 local b=S.sheet
 local poison=D.poison(b.poisons[slot==16 and "mh" or "oh"])
 local stone=b.stones[slot]
 F.well(ui,x,y,w,46)
 F.text(ui,x+10,y+3,w-90,20,M.slotNames[slot],F.gold,13)
 local words={}
 if poison then words[1]=poison.name end
 if stone then words[#words+1]=D.name(stone) end
 F.text(ui,x+10,y+23,w-90,18,F.fit(#words>0 and table.concat(words,", ") or T("prep.bare"),12,w-92),#words>0 and F.ink or F.dim,12)
 local at=x+w-40
 for _,id in ipairs({stone or false,poison and poison.id or false}) do if id then ui.icon(at,y+8,30,{id=id});at=at-34 end end
 ui.hit(x,y,w,46,function() W.enter("pieces");W.rooms.pieces.pick(slot,S.class.key=="ROGUE" and "poison" or "stone") end,T("prep.hand",M.slotNames[slot]))
end
-- What he carries right now, read once.
local function now()
 if InCombatLockdown and InCombatLockdown() then S.message=T("prep.nowFight");return end
 local seen=S.present.read()
 local text,wears=S.present.say(seen,D.raid())
 if wears then read,R.id={},nil;W.change(function(b) S.present.wear(b,seen) end,text) else S.message=text end
end
function R.draw(ui,X,Y,w,h)
 for j,key in ipairs(parts) do
  F.button(ui,X+(j-1)*118,Y,113,30,T("prep."..key),function() R.part,R.first,R.query=key,1,"" end,R.part==key and "red" or "dark",T("prep."..key.."Tip"),13)
 end
 F.button(ui,X+w-419,Y,163,30,T("prep.now"),now,"dark",T("prep.nowTip"),13)
 F.button(ui,X+w-250,Y,122,30,T("prep.raid"),function() whole(true) end,"dark",T("prep.raidTip"),13)
 F.button(ui,X+w-122,Y,122,30,T("prep.none"),function() whole(false) end,"dark",T("prep.noneTip"),13)
 local rows=list()
 R.shown=rows
 local top=Y+38
 local arms=not S.ep and (weapon(16) or weapon(17)) and 54 or 0
 local tall=h-38-arms
 if R.part=="drink" then
  F.input(ui,X,top,196,30,"prep",R.query,function(text) R.query,R.first=text,1 end,function(text) R.query,R.first=text,1 end,T("slot.search"))
  for j,k in ipairs(kinds) do
   F.button(ui,X+204+(j-1)*116,top,110,30,T("prep.kind."..k[1]),function() R.kind,R.first=k[1],1 end,R.kind==k[1] and "red" or "dark",nil,13)
  end
  W.window(ui,R,rows,X,top+38,w,tall-38,function(...) line(ui,...) end)
 elseif R.part=="enemy" then enemy(ui,rows,X,top+4,w,tall)
 else tiles(ui,rows,X,top,w,tall) end
 if arms>0 then
  local wide=weapon(16) and weapon(17) and (w-8)/2 or w
  if weapon(16) then hand(ui,16,X,Y+h-46,wide) end
  if weapon(17) then hand(ui,17,weapon(16) and X+wide+8 or X,Y+h-46,wide) end
 end
end
function R.summary() return count(S.sheet.buffs),count(S.sheet.consumes) end
