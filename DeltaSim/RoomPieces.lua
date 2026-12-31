-- First room of the workshop: one place of the character, what it holds, and everything that could
-- go there with what it brings. The numbers come from Bench.lua, what is on screen first.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local F,T,B,I,P,L,W=S.native,S.text,S.bench,S.insights,S.planner,S.loot,S.workshop
local R={slot=16,aspect="item",filter="all",query="",first=1,rows={}}
W.rooms.pieces=R
local LEFT,LINE=236,W.LINE
local hands={[16]="mh",[17]="oh"}
local aspects={"item","enchant","suffix","poison","imbue","stone"}
local filters={"all","easy","mine","wish",at={0,60,156,256},wide={56,92,96,78}}

-- The best rank of a poison that a Rogue of this level can brew: the instant one comes at level 20, with the quest of his
-- trainer, the deadly one at 30 (Tips.lua). Nil before.
local function brewed(kind) return S.tips.vial(kind,S.live and S.live.level or 60) end
local function brew(kind) local p=brewed(kind);return p and {kind=kind,rank=p.rank} end
-- ---- the choices of one place
local function fits(b,slot,aspect)
 local i=db.items[b.gear[slot]]
 if aspect=="item" then return true end
 if not i then return false end
 if aspect=="suffix" then return i.suffix~=nil end
 if aspect=="enchant" then
  for _,e in ipairs(db.enchants) do if M.enchantFits(e,i) then return true end end
  return false
 end
 if S.ep or not hands[slot] or not i.low then return false end
 if aspect=="poison" then return S.class.key=="ROGUE" and brewed("IP")~=nil end
 -- What a Shaman puts on his own weapon (ShamanProfiles.lua): one of four, beside an oil.
 if aspect=="imbue" then return S.mana~=nil and S.mana.imbues~=nil and slot==16 end
 for _,stone in pairs(db.consumes) do if M.stoneFits(i,stone) then return true end end
 return false
end
-- What the place holds: icon, name and what it brings, in the words of the catalog.
local function held(b,slot,aspect)
 local id=b.gear[slot]
 local i=db.items[id]
 if aspect=="item" then return i and {id=id,icon=i.icon,name=S.describe.name(id),color=i.q,text=i.ilvl and T("view.itemLevel",i.ilvl)} end
 if aspect=="suffix" then
  local s=db.suffixes[b.suffix[slot]]
  return s and {id=id,icon=i and i.icon,name=S.names.suffix(id,b.suffix[slot]),text=S.describe.suffix(i,s)}
 end
 if aspect=="enchant" then
  local e=M.enchant(b,slot)
  return e and {enchant=e,name=S.describe.enchant(e),text=S.describe.bonus(e)}
 end
 if aspect=="poison" then
  local p=b.poisons[hands[slot]]
  local one=p and S.describe.poison(p)
  return one and {id=one.id,name=one.name}
 end
 if aspect=="imbue" then return S.mana and S.mana.imbued and S.mana.imbued(b) end
 local stone=db.consumes[b.stones[slot]]
 return stone and {id=b.stones[slot],icon=stone.icon,name=S.describe.name(b.stones[slot]) or stone.name,text=S.describe.item(stone)}
end
-- Honor, reputation and raids ask for weeks. A piece with another source stays.
local function easy(id)
 for _,src in ipairs(I.where(id)) do
  local kind=src[1]
  if kind~=2 and kind~=7 and kind~=8 and kind~=9 then return true end
 end
 return false
end
local function owned()
 local mine={}
 for _,list in ipairs({L.bags,L.bank}) do for _,v in ipairs(list) do mine[v.key]=true end end
 for slot,id in pairs(S.live.gear) do mine[id.."/"..(S.live.suffix[slot] or 0)]=true end
 return mine
end
local function matches(...)
 local wanted=R.query:lower()
 if wanted=="" then return true end
 for _,text in ipairs({...}) do if tostring(text):lower():find(wanted,1,true) then return true end end
 return false
end
R.fits=fits
local builders={}
-- What the player follows, wherever it goes: one line for each place it fits.
function builders.wish(b)
 local rows={}
 local mine,sets,facts=owned(),M.setCounts(b.gear),S.facts.available()
 for id in pairs(S.state.wishes or {}) do
  local i=db.items[id]
  for _,slot in ipairs(i and M.slots or {}) do
   if M.fits(i,slot) and matches(i.name,S.describe.name(id),id,M.slotNames[slot]) then
    rows[#rows+1]={key=slot.."i"..id.."/0",id=id,slot=slot,info=i,mine=mine[id.."/0"],place=slot,order=facts and i.ilvl or P.priority({id=id,info=i},sets,slot),
     apply=function(sheet) local ok,err=M.equip(sheet,slot,id);if not ok then return err end end}
   end
  end
 end
 return rows
end
function builders.item(b,slot)
 local rows,side,phase,mine={},S.path.faction(),P.defaultPhase(),owned()
 local level=S.live.level
 local facts=S.facts.available()
 local sets=M.setCounts(b.gear)
 local function add(id,i,sid)
  local key=id.."/"..(sid or 0)
  if R.filter=="mine" and not mine[key] then return end
  local v={id=id,info=i,suffix=sid}
  -- lost: nobody knows where it comes from. It stands after the ones that he can go for.
  -- Where statistics answer, this order is only the one in which the pieces are read: read() weighs each of them.
  rows[#rows+1]={key=slot.."i"..key,id=id,slot=slot,info=i,suffix=sid,mine=mine[key],lost=not mine[key] and I.where(id)[1][1]==9 or nil,order=facts and i.ilvl or P.priority(v,sets,slot),
   apply=function(sheet)
    local ok,err=M.equip(sheet,slot,id)
    if not ok then return err end
    sheet.suffix[slot]=sid
   end}
 end
 for id,i in pairs(db.items) do
  if M.fits(i,slot) and P.fitsPhase(i,phase) and (not side or not i.faction or i.faction==side)
     and (R.filter~="easy" or S.facts.low() and (S.path.reach(id) or 99)<=level or not S.facts.low() and easy(id)) and (R.filter~="wish" or I.has(id))
     and (S.facts.low() and (not facts or (S.path.reach(id) or 99)<=level+S.path.ahead) or not S.facts.low() and not i.leveling) and (R.query=="" or matches(i.name,S.describe.name(id),id)) then
   if i.suffix then
    -- One suffix per piece, the best on paper. The others wait behind « Suffixe » once it is tried.
    local best,top=facts and S.path.finest(id) or nil
    for _,sid in ipairs(i.suffix) do
     if db.suffixes[sid] then
      if mine[id.."/"..sid] or id==b.gear[slot] and sid==b.suffix[slot] then add(id,i,sid) end
      local order=not facts and P.priority({id=id,info=i,suffix=sid},sets,slot)
      if order and (not top or order>top) then best,top=sid,order end
     end
    end
    if best and not mine[id.."/"..best] and not (id==b.gear[slot] and best==b.suffix[slot]) then add(id,i,best) end
   else add(id,i) end
  end
 end
 return rows
end
-- The three most promising enchants of each place, for the whole character or for the places of only. Statistics say nothing
-- of an effect that triggers: all of those are measured. all: whatever the words of the search.
local function everywhere(b,only,all)
 local rows={}
 for _,slot in ipairs(only or M.slots) do
  local i=db.items[b.gear[slot]]
  local list,seen={},{}
  for _,e in ipairs(i and db.enchants or {}) do
   local worth=S.mana and S.mana.charm and not S.mana.charm(e) and 0 or e.proc and 1000 or e.flat and 4*e.flat or P.priority({id=0,info={stats=e.stats}},{},slot)
   if not seen[e.id] and worth>0 and M.enchantFits(e,i) and P.fitsPhase(e,P.defaultPhase()) and (all or matches(e.name,S.describe.enchant(e),M.slotNames[slot])) then
    seen[e.id]=true
    list[#list+1]={key=slot.."e"..e.id,enchant=e,slot=slot,place=slot,order=worth,apply=function(sheet) sheet.ench[slot]=e.id end}
   end
  end
  table.sort(list,function(x,y) if x.order~=y.order then return x.order>y.order end return x.key<y.key end)
  local plain=0
  for _,row in ipairs(list) do
   if not row.enchant.proc then plain=plain+1 end
   if plain<=3 then rows[#rows+1]=row end
  end
 end
 return rows
end
-- The enchants worth a fight on one place, for the advice about the pieces that have none (Tips.lua).
function R.charms(b,slot) return everywhere(b,{slot},true) end
-- The level that each scope asks for (warcraft.wiki.gg, Scope). The last one is made at level 60.
local scopes={[4405]=5,[4406]=10,[4407]=20,[10546]=30,[10548]=40}
function builders.enchant(b,slot)
 if R.whole then return everywhere(b,R.whole=="bare" and S.tips.bare() or nil) end
 local rows,seen={},{}
 local i=db.items[b.gear[slot]]
 for _,e in ipairs(db.enchants) do
  if not seen[e.id] and M.enchantFits(e,i) and P.fitsPhase(e,P.defaultPhase()) and matches(e.name,S.describe.enchant(e),e.id)
     and not (S.facts.low() and e.types[1]==14 and (scopes[e.product] or 60)>S.live.level) then
   seen[e.id]=true
   -- What counts for this character comes first: before level 60 in the order of the pieces (Path.lua), whose weights are
   -- not those of a raid.
   local worth
   if S.facts.available() then
    local role,list=S.roles.now,{}
    if e.flat and i.speed and i.speed>0 and (not role or S.roles.blow(role,slot)) then list[1]={key="dps",slot=slot,delta=e.flat/i.speed} end
    for word,n in pairs(e.stats or {}) do list[#list+1]={key=word,delta=n,neutral=not S.facts.counts(word) or nil} end
    worth=(S.path.balance(list))
   elseif S.engine then worth=(e.proc or e.flat or next(e.stats or {})) and 1 or 0
   else worth=P.priority({id=0,info={stats=e.stats or {}}},{},slot) end
   rows[#rows+1]={key=slot.."e"..e.id,enchant=e,order=worth,apply=function(sheet) sheet.ench[slot]=e.id end}
  end
 end
 rows[#rows+1]={key=slot.."e0",none=true,order=-1,apply=function(sheet) sheet.ench[slot]=nil end}
 return rows
end
function builders.suffix(b,slot)
 local rows={}
 local id=b.gear[slot]
 local i=db.items[id]
 local sets=M.setCounts(b.gear)
 for _,sid in ipairs(i.suffix or {}) do
  local s=db.suffixes[sid]
  if s and matches(s.name,S.names.suffix(id,sid),sid) then
   rows[#rows+1]={key=slot.."i"..id.."/"..sid,random=s,name=S.names.suffix(id,sid),info=i,order=P.priority({id=id,info=i,suffix=sid},sets,slot),apply=function(sheet) sheet.suffix[slot]=sid end}
  end
 end
 return rows
end
-- Both hands together: what a poison brings to one hand depends on the other one, and Deadly Poison is a single debuff,
-- five charges for the two of them. The ranks worth a look at level 60, then what the sheet holds.
local couples={{"DP",5,"IP",6},{"IP",6,"DP",5},{"DP",5,"DP",5},{"DP",4,"IP",6},{"IP",6,"DP",4},{"DP",4,"DP",4},{"IP",6,"IP",6}}
local function armed(b) local m,o=db.items[b.gear[16]],db.items[b.gear[17]];return m and m.low and o and o.low and true or false end
-- Charges on the target, averaged over the whole fight.
local function charges(r)
 local one=r.abilities["Deadly Poison"]
 return one and one.stacks and r.duration and one.stacks*DeltaSimData.ranks.DeadlyPoison.e[1].per/1000/r.duration or 0
end
local function told(a,c)
 local x,y=charges(a),charges(c)
 if x+y<.05 then return end
 local function one(v) return S.comma(string.format("%.1f",v)) end
 return T("poison.charges",one(x),one(y),DeltaSimData.ranks.DeadlyPoison.stack)
end
local function pair(m,o) return "pp"..(m and m.kind..m.rank or "0").."/"..(o and o.kind..o.rank or "0") end
local function together(b)
 local rows,seen={},{}
 local function add(m,o,order)
  local key=pair(m,o)
  if seen[key] then return end
  seen[key]=true
  local x,y=S.describe.poison(m),S.describe.poison(o)
  if not matches(x and x.name or "") and not matches(y and y.name or "") then return end
  rows[#rows+1]={key=key,couple={m or false,o or false},main=x,off=y,order=order,tell=told,shared=m and o and m.kind=="DP" and o.kind=="DP" or nil,
   apply=function(sheet) sheet.poisons.mh,sheet.poisons.oh=M.copy(m),M.copy(o) end}
 end
 if S.facts.low() then
  -- Before level 60, what he can brew today, in the order of the fights of level 60 that last as long as a monster does.
  for j,q in ipairs({{"DP","IP"},{"DP","DP"},{"IP","DP"},{"IP","IP"}}) do
   local m,o=brew(q[1]),brew(q[2])
   if m and o then add(m,o,-j) end
  end
 else for j,q in ipairs(couples) do add({kind=q[1],rank=q[2]},{kind=q[3],rank=q[4]},-j) end end
 add(b.poisons.mh,b.poisons.oh,-50)
 return rows
end
function builders.poison(b,slot)
 if armed(b) and not R.alone then return together(b) end
 local rows={}
 local hand=hands[slot]
 for j,p in ipairs(S.describe.poisons) do
  if matches(p.name) and (not S.facts.low() or p.rank<=(brew(p.kind) or {rank=0}).rank) then
   rows[#rows+1]={key=slot.."p"..p.kind..p.rank,poison=p,order=-j,apply=function(sheet) sheet.poisons[hand]={kind=p.kind,rank=p.rank} end}
  end
 end
 rows[#rows+1]={key=slot.."p0",none=true,order=-99,apply=function(sheet) sheet.poisons[hand]=nil end}
 return rows
end
function builders.imbue(b,slot)
 local rows={}
 for j,q in ipairs(S.mana.imbues()) do
  if matches(q.name,q.text) then rows[#rows+1]={key=slot.."im"..(q.value or "usual"),imbue=q,spell=q.spell,order=-j,apply=function(sheet) sheet.options.imbue=q.value end} end
 end
 return rows
end
-- The level that each stone and each oil asks for (tests/data_check.py reads it in the database).
local asks={[2862]=5,[2863]=5,[2871]=15,[7964]=25,[12404]=35,[18262]=50,[3239]=5,[3240]=5,[3241]=15,[7965]=25,[12643]=35,[3824]=24,[3829]=30,[20744]=5,[20745]=20,[20746]=30,[20747]=40,[20750]=40}
R.asks=asks
-- Two oils only bring mana back. The data of the Rogue forget that word (tools/generate.py): they would look like the oils
-- that have an effect.
local dry=S.class and S.class.key=="ROGUE" and {[20745]=true,[20747]=true} or {}
function builders.stone(b,slot)
 local rows={}
 local i=db.items[b.gear[slot]]
 local low,facts,role=S.facts.low(),S.facts.available(),S.roles.now
 for id,stone in pairs(db.consumes) do
  -- A stone that sharpens a blade is nothing to a spell.
  if M.stoneFits(i,stone) and not dry[id] and not (stone.made and S.mana) and not (low and (stone.level or asks[id] or 60)>S.live.level) and not (S.mana and S.mana.drink and not S.mana.drink(id,stone)) and matches(stone.name,S.describe.name(id),id) then
   local row={key=slot.."s"..id,id=id,stone=stone,order=stone.ilvl or 0,apply=function(sheet) sheet.stones[slot]=id end}
   -- Only what helps: a blade when this hand strikes, else a number that counts for this character.
   local strikes=(not role or S.roles.blow(role,slot)) and (stone.flat~=nil or not next(stone.stats or {}))
   local counts=strikes or not facts and not role
   for word in pairs(stone.stats or {}) do counts=counts or S.facts.counts(word) end
   if facts then
    -- What it adds to this weapon, in the words of a piece, and in grey what this role does not use.
    local list={}
    if stone.flat and i.speed and i.speed>0 then list[1]={key="dps",slot=slot,delta=stone.flat/S.roles.pace(i),neutral=not strikes or nil} end
    for word,n in pairs(stone.stats or {}) do list[#list+1]={key=word,delta=n,neutral=not S.facts.counts(word) or nil} end
    table.sort(list,function(x,y) return x.key<y.key end)
    row.change={list=list};row.order=(S.path.balance(list))
   end
   if counts then rows[#rows+1]=row end
  end
 end
 rows[#rows+1]={key=slot.."s0",none=true,order=-1,apply=function(sheet) sheet.stones[slot]=nil end}
 return rows
end
-- Is this row what the sheet holds already?
local function current(b,row)
 local slot=row.slot or R.slot
 if R.aspect=="item" then return b.gear[slot]==row.id and b.suffix[slot]==row.suffix end
 if R.aspect=="enchant" then return b.ench[slot]==(row.enchant and row.enchant.id) end
 if R.aspect=="suffix" then return db.suffixes[b.suffix[slot]]==row.random end
 if R.aspect=="stone" then return b.stones[slot]==row.id end
 if R.aspect=="imbue" then return b.options.imbue==row.imbue.value end
 if row.couple then
  local function same(p,q) return not p and not q or p and q and p.kind==q.kind and p.rank==q.rank or false end
  return same(b.poisons.mh,row.couple[1]) and same(b.poisons.oh,row.couple[2])
 end
 local p=b.poisons[hands[slot]]
 return not p and row.none or p and row.poison and p.kind==row.poison.kind and p.rank==row.poison.rank or false
end

-- Below level 60: what each piece changes, and in which order it is worth looking at: what clearly brings more than it
-- takes, then the rest. The order never becomes a number. For who holds a shield, a two-handed weapon comes last, and the
-- shields that wait for a one-handed one are in the order of what they give.
local FIRST=60
-- A hand has six hundred pieces, a fifth of a millisecond each: read at once, they held one image for a tenth of a second and more.
-- What is on screen is read first, then the rest a few milliseconds for each image. A line that waits has its name and no number.
-- R.plain: what the statistics alone said of these pieces, and their order then. Other fights change nothing of it, nor does another seed: only the
-- lines that the fights speak of are read again.
local reader=CreateFrame("Frame")
local function clock() return debugprofilestop and debugprofilestop() or GetTime()*1000 end
local function before(x,y)
 if (x.rank or 7)~=(y.rank or 7) then return (x.rank or 7)<(y.rank or 7) end
 if x.lost~=y.lost then return y.lost end
 if x.order~=y.order then return x.order>y.order end
 return x.key<y.key
end
local function resume(self)
 if not R.reading or not (S.frame and S.frame:IsShown()) or not B.current(R.id) then self:SetScript("OnUpdate",nil);return end
 local ok,done=pcall(R.reading,8)
 if ok and not done then return end
 R.reading=nil;self:SetScript("OnUpdate",nil)
 if not ok then S.lastDrawError=done else R.known=R.asked;S.Draw() end
end
local function read(b)
 local whole=S.facts.total(b)
 local shield=S.roles.now and S.roles.shield(S.roles.now)
 local item={slots={}} -- one for all of them: a row of Facts.lua keeps nothing of it
 local function one(row)
  local slot=row.slot or R.slot
  item.id,item.info,item.suffix,item.key,item.slots[1]=row.id,row.info,row.suffix,row.key,slot
  local r=S.facts.row(b,whole,item,slot)
  row.change,row.told=r,nil
  local up,down,more=S.path.balance(r.list)
  local steps=slot==18 and S.path.relic(row.id,b.gear[slot])
  row.rank=row.fixed and 0 or r.error and 6 or shield and row.info.hand==4 and 3 or (steps or r.hands or S.path.useful(r,slot)) and 1 or 2
  -- The fights of his level already play the speed and the effect of a weapon (Beta.lua).
  if not (r.list and r.list.fights and not r.list.fights.side) then more=more+S.path.extra(row.id,slot,true)-S.path.extra(b.gear[slot],slot,true) end
  row.order=steps or r.code=="hands" and S.path.measure(row.id,row.suffix,slot) or up-down+more
  -- Under this level or above it: the next ones are shown, and say so.
  local reach=S.facts.low() and S.path.reach(row.id)
  row.later=reach and reach>S.live.level and reach or nil
 end
 -- What the fights of his level say costs a third of a millisecond for each piece, and a hand has six hundred of them: the first ones
 -- in the order of the statistics ask for it, the others when they are drawn.
 local of=S.auto.inputs()
 of.fights,of.seed,of.sheet,of.on=nil,nil,M.copy(b),S.beta.on()
 local plain=R.plain
 if not plain or plain.rows~=R.rows or not S.same(plain.of,of) then plain,R.plain=nil,nil end
 -- A trainer taught him plate: the client says it of each piece, and nothing of it is on the sheet.
 for _,row in ipairs(plain and R.rows or {}) do if row.change and row.change.armor and S.facts.wearable(row) then plain,R.plain=nil,nil;break end end
 local list,rest,here={},{},{}
 if plain then for _,row in ipairs(R.rows) do if row.told then list[#list+1]=row end end
 else
  for _,row in ipairs(R.rows) do here[row],row.change=true,nil end
  for j=R.first,R.first+15 do local row=(R.shown or {})[j];if row and here[row] then list[#list+1],here[row]=row,nil end end
  for _,row in ipairs(R.rows) do if here[row] then rest[#rest+1]=row end end
  table.sort(rest,before)
  for _,row in ipairs(rest) do list[#list+1]=row end
 end
 local top,at
 at=0
 -- One slice of the reading. True once everything is known.
 local function go(limit)
  local start=clock()
  if not top then
   S.beta.quiet=GetTime() -- for this frame at most, whatever happens
   while at<#list do at=at+1;one(list[at]);if at%8==0 and at<#list and clock()-start>=limit then S.beta.quiet=nil;return end end
   S.beta.quiet=nil
   if not S.beta.on() then return true end
   if not plain then
    plain={of=of,rows=R.rows,top={}}
    for j,row in ipairs(R.rows) do plain.top[j]=row end
    table.sort(plain.top,before);R.plain=plain
   end
   top,at=plain.top,0
  end
  while at<math.min(FIRST,#top) do if clock()-start>=limit then return end;at=at+1;one(top[at]) end
  return true
 end
 R.tell=S.beta.on() and function(row)
  if row.told or not row.change or row.change.error or row.change.list.fights then return end
  local rank,order=row.rank,row.order
  -- A weapon that no sum of statistics can say plays its own fights, while it is on screen.
  S.facts.near=row.asked and row.key or nil
  one(row)
  S.facts.near=nil
  row.asked,row.rank,row.order=true,rank,order
  row.told=row.change.list and row.change.list.fights~=nil
 end or nil
 R.reading=not go(12) and go or nil
end
-- ---- the list follows the place, the filter and the words. Its numbers follow the sheet.
local function list()
 local b=S.sheet
 -- Somebody who levels looks for a piece to wear today, somebody at level 60 for any piece of the game.
 local low=S.facts.low()
 if R.low~=low then R.low,R.filter=low,low and R.filter=="all" and "easy" or not low and R.filter=="easy" and "all" or R.filter end
 if R.whole and (R.aspect~="enchant" or S.facts.available() or S.ep) then R.whole=nil end
 -- Every piece has its enchant by now: the list opens to the whole character.
 if R.whole=="bare" and #S.tips.bare()==0 then R.whole=true end
 if not R.whole and not fits(b,R.slot,R.aspect) then R.aspect="item" end
 -- Followed pieces are few: all of them are listed, whatever the place.
 local followed=R.aspect=="item" and R.filter=="wish"
 local bags=""
 if R.filter=="mine" then for key in pairs(owned()) do bags=bags..key end end
 local wishes=0
 if R.filter=="wish" then for _ in pairs(S.state.wishes or {}) do wishes=wishes+1 end end
 local id=table.concat({R.slot,R.aspect,R.aspect=="item" and R.filter or "",R.query,P.defaultPhase(),R.aspect~="item" and b.gear[R.slot] or "",R.whole=="bare" and "bare "..table.concat(S.tips.bare()," ") or R.whole and "whole" or "",R.aspect=="poison" and ((R.alone or not armed(b)) and "alone" or pair(b.poisons.mh,b.poisons.oh)) or "",S.ep and S.ep.profile().key or "",S.roles.now and S.roles.now.key or "",S.live.level,#bags,wishes},"|")
 if R.id~=id then
  R.id,R.known,R.rows=id,nil,(followed and builders.wish or builders[R.aspect])(b,R.slot)
  table.sort(R.rows,function(x,y) if x.order~=y.order then return x.order>y.order end return x.key<y.key end)
 end
 if not B.current(id) then
  for _,row in ipairs(R.rows) do row.fixed=current(b,row) and {n=0,delta=0,margin=0,same=true} or nil;row.error=nil end
  B.show(id,R.rows)
  R.reading=nil
  if S.facts.available() and R.aspect=="item" then
   -- He only looked at another page: hundreds of pieces have their answer already, as long as nothing moved.
   R.asked={version=S.version,fights=S.beta.turns,inputs=S.auto.inputs()}
   if not R.known or not S.same(R.known,R.asked) then
    R.known=nil;read(b)
    if not R.reading then R.known=R.asked end
   end
  end
 end
 if R.reading then reader:SetScript("OnUpdate",resume) end
 -- Without a number to rank it, the piece of the player has nothing to do in the list: it stands above.
 local shown,above={},S.facts.available() and R.aspect=="item" and not followed and S.live.gear[R.slot]
 for _,row in ipairs(R.rows) do if not row.error and not (above and row.id==above and (row.suffix or 0)==(S.live.suffix[R.slot] or 0)) then shown[#shown+1]=row end end
 if S.facts.available() then
  if R.aspect=="item" then
   table.sort(shown,before)
  end
 else
  -- What is measured or estimated first, from the biggest gain to the biggest loss. The rest keeps its rank.
  local gold=R.whole and R.gold
  if gold then for _,row in ipairs(shown) do local cost=I.cost(row.enchant);local v=row.value or row.guess;row.rate=cost and cost>0 and v and v.delta/cost or nil end end
  table.sort(shown,function(x,y)
   local u,v=x.value or x.guess,y.value or y.guess
   if gold and (x.rate~=y.rate) then if x.rate and y.rate then return x.rate>y.rate end return x.rate~=nil end
   if (u~=nil)~=(v~=nil) then return u~=nil end
   if x.lost~=y.lost and u and u.delta>0 and v.delta>0 then return y.lost end
   if u and u.delta~=v.delta then return u.delta>v.delta end
   if x.order~=y.order then return x.order>y.order end
   return x.key<y.key
  end)
 end
 -- The order of a list that is still being read is not one to keep under the mouse.
 if R.reading and R.steady~=id then return shown end
 return W.steady(R,id,shown)
end
-- Another place keeps the question: the poison of a hand, then the one of the other. list() goes back to the pieces
-- when the place has nothing of the kind.
function R.pick(slot,aspect)
 if R.slot~=slot then R.first,R.query,R.whole=1,"",nil end
 R.slot,R.aspect=slot,aspect or R.aspect or "item"
end

-- ---- drawing
local function picture(ui,q,x,y,size,color)
 W.picture(ui,{spell=q.spell,id=q.id or q.poison and q.poison.id,icon=q.icon or q.info and q.info.icon or q.stone and q.stone.icon,enchant=q.enchant},x,y,size,color)
end
local function card(ui,X,Y,h)
 local b,slot=S.sheet,R.slot
 local live=S.live
 F.well(ui,X,Y,LEFT,h)
 F.text(ui,X+14,Y+8,LEFT-28,26,M.slotNames[slot],F.gold,17)
 local worn=not W.tried(slot)
 F.text(ui,X+14,Y+32,LEFT-28,18,T(not b.gear[slot] and "slot.empty" or worn and "slot.worn" or "slot.tried"),worn and F.dim or "9FD8FF",12)
 local y=Y+58
 for _,aspect in ipairs(aspects) do
  if fits(b,slot,aspect) then
   local q,on=held(b,slot,aspect),R.aspect==aspect
   F.well(ui,X+8,y,LEFT-16,54,on)
   picture(ui,q or {},X+16,y+8,38,q and q.color and ui.qcolor[q.color] or nil)
   local name=q and q.name or T(aspect=="item" and b.gear[slot] and "slot.unknown" or "aspect.none")
   local up=F.width(name,12)>LEFT-80 and 3 or 0
   F.text(ui,X+62,y+5-up,LEFT-78,18,T("aspect."..aspect),on and F.gold or F.dim,12)
   F.text(ui,X+62,y+22-up,LEFT-78,28,F.lay(name,12,LEFT-80,2),q and q.color and ui.qcolor[q.color] or q and F.ink or F.dim,12,nil,2)
   local tip=T("aspect."..aspect)..(q and "\n"..q.name..(q.text and "\n"..q.text or "") or "")
   local area=ui.hit(X+8,y,LEFT-16,54,function() R.aspect,R.first,R.query=aspect,1,"" end,tip,q and aspect~="enchant" and q.id or nil,nil,q and q.enchant and q.enchant.apply or nil)
   area.nativeTip=q and q.text or ""
   y=y+59
  end
 end
 -- An effect whose frequency nobody knows: the player gives it, or it stays out of the numbers.
 local q=held(b,slot,R.aspect)
 local what=q and (R.aspect=="item" and q.id or R.aspect=="enchant" and q.enchant.id)
 local key=what and M.rateKey(what,R.aspect=="enchant")
 if key and y<=Y+h-150 then
  local seconds=DeltaSimEffectInfo.observed[what]
  local d=DeltaSimDB
  d.rates=d.rates or {}
  F.text(ui,X+14,y+4,LEFT-28,32,seconds and T("rate.summon",seconds) or T("rate.proc"),"FFC04D",12,nil,2)
  F.input(ui,X+14,y+38,100,28,"rate"..key,d.rates[key] or 0,function(text)
   local n=tonumber((text:gsub(",",".")))
   if not n or n<0 or n>(seconds and 10000000 or 60) then S.message=T("rate.wrong");return end
   W.fight(function() d.rates[key]=n>0 and n or nil end)
  end)
  ui.hit(X+122,y+38,LEFT-136,28,nil,T(seconds and "rate.summonTip" or "rate.procTip"))
 end
 -- Everything on trial, wherever it is, with the way back.
 local at=Y+h-38
 local list=W.changes()
 local room=math.floor((at-y-32)/25)
 if #list>0 and room>0 then
  local shown=#list>room and room-1 or #list
  F.text(ui,X+14,y+2,LEFT-28,22,T("work.trials"),F.gold,13)
  for j=1,shown do
   local c=list[j]
   local line=y+26+(j-1)*25
   if c.enchant then ui.icon(X+14,line+1,20,{icon=c.enchant.icon},c.enchant.apply).product=c.enchant.product
   elseif c.id then ui.icon(X+14,line+1,20,{id=c.id,icon=(db.items[c.id] or {}).icon})
   else ui.add("fill",X+14,line+1,20,20,{color="2A261F"}) end
   F.text(ui,X+40,line,LEFT-76,22,F.fit(c.name,12,LEFT-78),"9FD8FF",12)
   if c.slot then ui.hit(X+12,line,LEFT-46,23,function() R.pick(c.slot,c.aspect) end,M.slotNames[c.slot].."\n"..c.name,c.id) end
   F.button(ui,X+LEFT-32,line+1,20,20,"×",function() W.change(c.run) end,"dark",T("work.trialBack"),13)
  end
  if shown<#list then F.text(ui,X+14,y+26+shown*25,LEFT-28,22,T("work.trialsMore",#list-shown),F.dim,12) end
 end
 -- Several pieces of this place against each other, together with those of another one.
 if R.aspect=="item" and S.combos.able() then
  local text,size=F.snug(T("combo.door"),12,LEFT-134,10)
  F.button(ui,X+10,at+2,LEFT-122,26,text,function() S.combos.open(slot) end,"dark",T("sets.view.combosTip"),size)
 end
 -- Rarely wanted, and easy to hit by mistake: small, in the corner.
 if b.gear[slot] then
  F.button(ui,X+LEFT-106,at+2,96,26,T("slot.remove"),function()
   W.change(function(z) local ok,err=M.equip(z,slot,nil);if not ok then return err end end,T("slot.removed",M.slotNames[slot]))
  end,"dark",T("slot.removeTip"),12)
 end
end
-- The piece of the player stays above the list, whatever the filter and the words: one click brings it back.
local OWN=50
local changes
local function own(ui,x,y,w)
 local slot,live=R.slot,S.live
 local id=live.gear[slot]
 local i=db.items[id]
 if not i then return 0 end
 local tried=W.tried(slot)
 F.well(ui,x,y,w,OWN-6)
 local color=ui.qcolor[i.q] or F.ink
 W.picture(ui,{id=id,icon=i.icon},x+5,y+4,36,color)
 local button=tried and 156 or 0
 local value,against,change
 if tried then
  local list,r=W.changes(),not S.ep and S.results
  for _,c in ipairs(list) do if c.slot==slot then against=against or c.name end end
  for _,row in ipairs(R.rows) do if row.id==id and row.suffix==live.suffix[slot] then value,change=row.value and not row.value.same and row.value or nil,row.change and row end end
  -- One change alone: going back costs what the bar says that it brings.
  if #list==1 and against and r and r.gain then value={delta=-r.gain,margin=r.gainMargin,n=r.iterations} end
  F.button(ui,x+w-button-4,y+5,button,OWN-16,T("action.mine"),function() W.back(slot) end,"red",T("action.mineTip"),14)
 end
 local wide=w-60-button-(change and 118 or value and 74 or 0)
 local name=live.suffix[slot] and S.names.suffixed(id,live.suffix[slot]) or S.describe.name(id)
 F.text(ui,x+50,y+2,wide,22,F.fit(name,14,wide),color,14)
 F.text(ui,x+50,y+23,wide,17,F.fit(T("slot.own")..(tried and "" or ". "..T("slot.ownTip")),12,wide),F.dim,12)
 if change then changes(ui,change,x+w-button-118,y,104) elseif value then W.value(ui,value,x+w-button-14,y,OWN-6,1,0) end
 ui.hit(x,y,w-button-8,OWN-6,tried and function() W.back(slot) end or nil,name.."\n"..T(tried and "action.mineTip" or "slot.ownTip"),id).inventory=slot
 -- Every number of the list is against what is on trial, not against his piece.
 if against then F.text(ui,x+2,y+OWN-5,w-4,20,F.fit(T("slot.against",against),13,w-4),"9FD8FF",13) end
 return OWN+(against and 20 or 0)
end
local function title(row)
 if row.none then return T("aspect.none"),"" end
 if row.enchant then return S.describe.enchant(row.enchant),S.describe.bonus(row.enchant) end
 if row.random then return row.name,S.describe.suffix(row.info,row.random) end
 if row.poison then return row.poison.name,"" end
 if row.couple then return M.slotNames[16]..": "..(row.main and row.main.name or T("aspect.none")).."\n"..M.slotNames[17]..": "..(row.off and row.off.name or T("aspect.none")),"" end
 -- The first sentence is enough here: the tooltip has them all.
 if row.imbue then return row.imbue.name,(row.imbue.text:match("^.-%.%f[ %z]") or row.imbue.text) end
 if row.stone then return S.describe.name(row.id) or row.stone.name,row.stone.made and T("stone.made") or S.describe.item(row.stone) end
 local src=I.where(row.id)[1]
 -- A suffix has its own price, that nobody gives by the number of the piece.
 local price=not row.suffix and I.price(row.id)
 return row.suffix and S.names.suffixed(row.id,row.suffix) or S.describe.name(row.id),I.label(src)..(price and "   ·   "..I.gold(price) or "")
end
-- Below level 60 a piece shows what it changes instead of a number: what counts, else what changes all the same, in grey.
function changes(ui,row,x,y,w)
 if R.tell then R.tell(row) end
 local r=row.change
 local n=0
 -- His DPS at his level first, in the colour of the answer (Beta.lua).
 local fights=r and r.list and r.list.fights
 if fights then
  F.text(ui,x,y+3,w,20,F.word(S.facts.cell(fights),12,w),F.tone[S.verdict.shade({tilt=r.tilt,facts=r.list,direction=r.direction,open=r.open})],12,"RIGHT")
  n=1
 end
 for _,grey in ipairs({false,true}) do
  local left=n==0 and 2 or grey and 0 or 2-n
  for _,fact in ipairs(r and r.list or {}) do
   local cell=S.facts.cell(fact)
   if left>0 and fact.delta and (cell.tone=="neutral")==grey then
    local text=F.word(cell,12,w)
    F.text(ui,x,y+3+n*20,w,20,text,grey and F.dim or cell.tone=="gain" and F.tone.up or F.tone.down,12,"RIGHT")
    -- What the effect of the weapon adds counts in the order of this list (Path.lua): it stands beside its damage.
    local worth=n==0 and fact.key=="dps" and S.facts.effect(row.id)
    local free=w-F.width(text,12)-12
    local trait=worth and T("cell.effectOf",S.facts.number(worth))
    if trait and F.width(trait,12)<=free then F.text(ui,x,y+3,free,20,trait,F.dim,12,"RIGHT") end
    n,left=n+1,left-1
   end
  end
 end
 -- A piece that only has an effect says it (Path.lua).
 local tells=n==0 and not (r and r.error) and S.texts["relic."..(row.id or 0)]
 if tells then F.text(ui,x,y,w,LINE-4,F.lay(tells,11,w,2),F.dim,11,"RIGHT",2)
 elseif n==0 then F.text(ui,x,y,w,LINE-4,F.fit(r and r.error or T(row.stone and "cell.effect" or "fact.none"),12,w),F.dim,12,"RIGHT") end
end
local function line(ui,row,x,y,w,full)
 local v=row.value
 local on=v and v.same
 local name,text=title(row)
 local slot=row.slot or R.slot
 -- The golden frame is for what is on trial.
 local tried=false
 for _,c in ipairs(on and W.changes() or {}) do tried=tried or c.slot==slot and c.aspect==(R.aspect=="enchant" and "enchant" or "item") end
 if on then F.well(ui,x,y,w,LINE-3,tried) end
 -- The place and the price come first: an effect can be long, and its tooltip says it whole.
 local before={}
 if row.place then before[1]=M.slotNames[slot] end
 before[#before+1]=row.enchant and I.priced(row.enchant)
 if row.later then before[#before+1]=T("view.level",row.later) end
 if text~="" then before[#before+1]=text end
 text=table.concat(before,"   ·   ")
 -- A long line keeps its words rather than its spaces.
 if F.width(text,12)>w-270 then text=text:gsub("   ·   "," · ") end
 local color=row.info and not row.random and ui.qcolor[row.info.q] or F.ink
 if row.couple then
  -- Two pictures, two lines: each hand, then what it throws.
  local label=math.ceil(math.max(F.width(M.slotNames[16],12),F.width(M.slotNames[17],12)))+12
  for j,q in ipairs({row.main or false,row.off or false}) do
   if q then W.picture(ui,{id=q.id},x+5+(j-1)*34,y+7,30) else F.empty(ui,x+5+(j-1)*34,y+7,30) end
   F.text(ui,x+78,y+3+(j-1)*19,label,20,M.slotNames[15+j],F.dim,12)
   local free,what=w-264-label,q and q.name or T("aspect.none")
   local size=F.width(what,13)<=free and 13 or 12
   F.text(ui,x+78+label,y+3+(j-1)*19,free,20,F.fit(what,size,free),q and F.ink or F.dim,size)
  end
 else picture(ui,row,x+5,y+3,37,row.info and color or nil) end
 -- Without a fight, the answer stands on the picture: better, worse or uncertain, like on the character.
 local r=not on and R.aspect=="item" and S.facts.available() and row.change
 if r and r.list and not r.untrained and r.direction~="equal" and r.open~="aside" then F.mark(ui,S.verdict.badge({facts=r.list,direction=r.direction,open=r.open}),x+40,y+7,16) end
 local star=R.aspect=="item"
 local right=x+w-(star and 32 or 8)
 local wide=w-270
 local size=F.width(name,14)<=wide and 14 or 12
 if not row.couple then
  F.text(ui,x+50,y+2,wide,22,F.fit(name,size,wide),color,size)
  F.text(ui,x+50,y+23,wide,18,F.fit(text,12,wide),row.later and "D9A441" or F.dim,12)
 end
 if on then
  F.text(ui,right-190,y,190,LINE-4,T(tried and "slot.tried" or R.aspect=="item" and "slot.own" or "slot.now"),tried and "9FD8FF" or F.dim,13,"RIGHT")
 elseif S.facts.available() then if row.change then changes(ui,row,right-190,y,190) end
 elseif v then
  W.value(ui,v,right,y,LINE-4,full,row.couple and 96 or nil)
 else W.value(ui,nil,right,y,LINE-4,full,row.couple and 96 or nil,row.guess) end
 if row.imbue then text=row.imbue.text end
 local tip,more=name.."\n"..text,""
 local function also(line) tip=tip.."\n"..line;more=more..(more~="" and "\n" or "")..line end
 if v and not on then tip=tip.."\n"..W.explain(v)
 elseif row.guess then tip=tip.."\n≈ "..W.number(row.guess.delta).." "..S.unit.."   ·   "..T("answer.guessNote") end
 if row.id and S.texts["relic."..row.id] then also(S.texts["relic."..row.id]) end
 if row.shared then also(T("poison.shared")) end
 -- The piece takes the enchant of this place, when it can hold it.
 if R.aspect=="item" and not on and row.id then
  local slot=row.slot or R.slot
  local id,lost=L.enchant(S.sheet,row,slot)
  local e=lost or id and M.enchant(S.sheet,slot)
  if e then also(T(lost and "tip.enchantLost" or "tip.enchant",S.describe.enchant(e))) end
 end
 if row.enchant then
  local cost,lines=I.cost(row.enchant)
  if cost then also(T("slot.cost",S.comma(string.format("%.2f",cost))).."\n"..lines) end
 end
 if star then
  local sets=S.describe.preview(S.sheet.gear,M.setCounts(S.sheet.gear),slot,row.id):gsub("^\n","")
  if sets~="" then also(sets) end
 end
 tip=tip.."\n"..T(on and "slot.same" or "slot.try")
 local area=ui.hit(x,y,w-(star and 30 or 0),LINE-3,function() if not on then W.change(row.apply) end end,tip,not row.enchant and row.id or nil,star and slot or nil,row.enchant and row.enchant.apply or nil)
 area.nativeTip=tip:gsub("^[^\n]*\n","",1);area.row=true
 if not on and (v or row.guess) then
  area.answer=W.answer(v,{from=text,more=more,notes=T("slot.try")},star and slot or nil,star and S.sheet.gear[slot] or nil)
  if not v then area.answer.row={slot=star and slot or nil,guess=row.guess,reasons={T("answer.guessNote")}} end
  if star then area.answer.why=function() return B.differs(row,S.sheet.gear[slot]) end end
 elseif star and r and (r.list or r.error) then
  -- Before level 60: the same words as in the bags, the other outfits too.
  local item={id=row.id,info=row.info,suffix=row.suffix,key=row.key,slots={slot}}
  area.answer={item=item,verdict=S.verdict.item(item,{facts={rows={r},level=UnitLevel("player")}},S.verdict.env(),S.facts.required(item)),from=text,notes=(more~="" and more.."\n" or "")..T("slot.try")}
 end
 if row.suffix then area.previewLink="item:"..row.id..string.rep(":",12).."1:"..row.suffix end
 if row.enchant then area.item=row.enchant.product end
 if star then
  ui.art(I.has(row.id) and "pinned" or "star",x+w-24,y+13,17,17,I.has(row.id) and F.gold or "8C857A")
  ui.hit(x+w-30,y,28,LINE-3,function() I.toggle(row.id) end,T("slot.favorite"))
 end
end
function R.draw(ui,X,Y,w,h)
 local rows=list()
 R.shown=rows
 card(ui,X,Y,h)
 local x,wide=X+LEFT+10,w-LEFT-10
 local tabs=R.aspect=="enchant" and not S.ep and not S.facts.available() and (#S.tips.bare()>0 and {false,"bare",true} or {false,true})
 local box=tabs and #tabs>2 and 150 or 190
 F.input(ui,x,Y,box,30,"pieces",R.query,function(text) R.query=text;R.first=1 end,function(text) R.query=text;R.first=1 end,T("slot.search"))
 if R.aspect=="item" then
  for j,key in ipairs(filters) do
   local word="filter."..(key=="easy" and S.facts.low() and "now" or key)
   F.button(ui,x+198+filters.at[j],Y,filters.wide[j],30,T(word),function() R.filter,R.first=key,1 end,R.filter==key and "red" or "dark",T(word.."Tip"),13)
  end
 elseif tabs then
  local at=x+box+6
  for _,all in ipairs(tabs) do
   local on=(R.whole or false)==all
   local label=all=="bare" and T("slot.bare") or all and T(#tabs>2 and "slot.everywhere" or "slot.whole") or M.slotNames[R.slot]
   local long=math.min(148,math.ceil(F.width(label,13))+18)
   F.button(ui,at,Y,long,30,label,function() R.whole,R.first=all or nil,1 end,on and "red" or "dark",T(all=="bare" and "slot.bareTip" or all and "slot.wholeTip" or "slot.oneTip"),13)
   at=at+long+4
  end
  if R.whole and Auctionator then F.button(ui,x+wide-72,Y,72,30,T("slot.byGold"),function() R.gold,R.first=not R.gold or nil,1 end,R.gold and "red" or "dark",T("slot.byGoldTip"),13) end
 elseif R.aspect=="poison" and armed(S.sheet) then
  for j,alone in ipairs({false,true}) do
   F.button(ui,x+198+(j-1)*152,Y,alone and 108 or 148,30,alone and M.slotNames[R.slot] or T("poison.both"),function() R.alone,R.first=alone or nil,1 end,(R.alone or false)==alone and "red" or "dark",T(alone and "poison.aloneTip" or "poison.bothTip"),13)
  end
 else F.text(ui,x+206,Y,wide-210,30,T("aspect."..R.aspect).."   ·   "..M.slotNames[R.slot],F.gold,14) end
 local top=Y+38
 if R.aspect=="item" and R.filter~="wish" then top=top+own(ui,x,top,wide) end
 W.window(ui,R,rows,x,top,wide,Y+h-top,function(...) line(ui,...) end)
 -- What a player asks first about two Deadly Poisons. Before level 60 no fight answers: what each vial does, at his rank.
 if rows[1] and rows[1].couple and #rows*LINE<Y+h-top-56 then
  local text=S.facts.low() and S.tips.vials(S.live.level) or T("poison.note")
  F.text(ui,x+16,Y+h-52,wide-32,44,F.lay(text,12,wide-34,2),F.dim,12,nil,2)
 end
 if B.blocked and not S.facts.available() then S.message=S.message or B.blocked end
end
