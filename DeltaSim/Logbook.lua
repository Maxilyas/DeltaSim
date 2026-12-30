-- The logbook: the fights of this character, kept when the player asks for it and only then. No fight is simulated below
-- level 60, because nobody has measured one there: these are the measures. A line holds what the character wore, what its
-- own sheet said, what each spell dealt and how often it was used. No name, no realm, no place, no date, and nothing of
-- anybody else. Nothing is sent: the player copies the text by himself (docs/CARNET.md).
-- The ten fights that Review.lua lists have their line too, whether the logbook is on or not: they go with the diagnosis (L.recent).
local S,M,C,db=DeltaSim,DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog
local L={KEPT=400,SHORT=4,VERSION=1,LIMIT=60000,SENT=8000,PLACE="https://github.com/Maxilyas/DeltaSim/issues/new?template=mesures.yml"}
S.logbook=L
local fmt,max=string.format,math.max
local function plain(v) if issecretvalue and issecretvalue(v) then return nil end return v end
local function ask(f,...)
 if type(f)~="function" then return end
 local ok,a,b,c,d,e=pcall(f,...)
 if ok then return plain(a),plain(b),plain(c),plain(d),plain(e) end
end
-- A number in as few letters as it needs: two decimals, without the zeros.
local function short(v)
 if type(v)~="number" or v~=v or v>=1e9 or v<=-1e9 then return end
 return (fmt("%.2f",v):gsub("%.?0+$",""))
end

-- ---- what is kept
-- on: asked for. sheets: what the character was, by number. rows: one text for each fight, the oldest first, with an "s" before those that
-- he healed. levels, heals: what all the fights of a level come to, struck or healed, which stays when the oldest ones leave.
-- from: how many there were when he last logged in and fought, a number and no date. A book of before 0.48.1 has none: it begins at its next fight.
-- A damaged file is read once and loses what cannot be read.
local function owner(row) return tonumber(row:match("^s?(%d+)")) end
local checked=setmetatable({},{__mode="k"})
local function book()
 local b=S.state and S.state.log
 if type(b)~="table" then return end
 if not checked[b] or checked[b]~=b.rows then
  if type(b.sheets)~="table" then b.sheets={} end
  for id,text in pairs(b.sheets) do if type(id)~="number" or type(text)~="string" or not text:find("^%d+;") then b.sheets[id]=nil end end
  local rows={}
  for _,text in ipairs(type(b.rows)=="table" and b.rows or {}) do
   local r=L.read(text)
   if r and b.sheets[r.sheet] then rows[#rows+1]=text end
  end
  for id in pairs(b.sheets) do b.last=max(tonumber(b.last) or 0,id) end
  for _,part in ipairs({"levels","heals"}) do
   local levels={}
   for level,q in pairs(type(b[part])=="table" and b[part] or {}) do
    local sound=type(level)=="number" and level>=1 and level<=60 and type(q)=="table"
    for j=1,8 do sound=sound and type(q[j])=="number" and q[j]>=0 end
    if sound and q[1]>0 and q[2]>0 then levels[level]=q end
   end
   b[part]=levels
  end
  b.rows=rows
  b.from=type(b.from)=="number" and b.from>=0 and math.min(math.floor(b.from),#rows) or nil
  checked[b]=rows
 end
 return b
end
function L.on() local b=book();return b and b.on and true or false end
function L.set(on)
 if not S.state then return end
 local b=book()
 if not b then b={sheets={},rows={},levels={},heals={}};S.state.log=b end
 b.on=on and true or nil
 L.known=nil
end
function L.count() local b=book();return b and #b.rows or 0 end
function L.clear() local b=book();if b then b.sheets,b.rows,b.levels,b.heals,b.last,b.from={},{},{},{},nil,nil;checked[b]=b.rows;L.known=nil end end

-- ---- what the client says of the character
-- The numbers of its own sheet, buffs included. The client hides them in some fights: what it hides is left out. seen: what he carried as the
-- fight began (Present.lua), by the numbers of the spells that the simulation counts, "-" for nothing.
local function numbers(seen)
 local out={}
 local function add(key,text) if text and text~="0" then out[#out+1]=key.."="..text end end
 for i,key in ipairs({"str","agi","sta","int","spi"}) do add(key,short((select(2,ask(UnitStat,"player",i))))) end
 local function power(f) local a,b,c=ask(f,"player");return a and short(a+(b or 0)+(c or 0)) end
 add("ap",power(UnitAttackPower));add("rap",power(UnitRangedAttackPower))
 add("crit",short(ask(GetCritChance)));add("rcrit",short(ask(GetRangedCritChance)))
 -- Hit is the sum of two answers, as on the sheet of the game (Camelot/PaperDollFrameStats.lua): what the ratings give and
 -- what the talents give. Main hand, off hand, shots, spells.
 for _,q in ipairs({{"hit",6,GetHitModifier},{"ohit",6,GetOffhandHitModifier},{"rhit",7,GetRangedHitModifier},{"sh",8,GetSpellHitModifier}}) do
  local rating,own=ask(GetCombatRatingBonus,q[2]),ask(q[3])
  if type(rating)=="number" and type(own)=="number" then add(q[1],short(rating+own)) end
 end
 add("exp",short(ask(GetExpertise)))
 -- The six schools of magic, from Holy to Arcane. The critical strike is the same for all of them.
 local damage,some={},false
 for school=2,7 do
  damage[#damage+1]=short(ask(GetSpellBonusDamage,school)) or "?"
  some=some or damage[#damage]~="0" and damage[#damage]~="?"
 end
 if some then add("sp",table.concat(damage,"/")) end
 add("heal",short(ask(GetSpellBonusHealing)))
 add("sc",short(ask(GetSpellCritChance)))
 -- A weapon as the sheet shows it: its blow with the attack power, and the seconds between two.
 local low,high,left,right=ask(UnitDamage,"player")
 local main,off=ask(UnitAttackSpeed,"player")
 local function weapon(key,a,b,speed) if a and b and speed then add(key,short(a).."-"..short(b).."/"..short(speed)) end end
 weapon("mh",low,high,main);weapon("oh",left,right,off)
 local speed,near,far=ask(UnitRangedDamage,"player")
 if speed and speed>0 then weapon("bow",near,far,speed) end
 for _,hand in ipairs({{16,"smh"},{17,"soh"},{18,"sbow"}}) do
  local item=S.live and db.items[S.live.gear[hand[1]]]
  local skill=item and item.low and S.facts.skill(item)
  if type(skill)=="table" then add(hand[2],short(skill.rank).."/"..short(skill.max)) end
 end
 add("mana",short((ask(UnitPowerMax,"player",0))))
 -- The stance of a Warrior, the form of a Druid or of a Priest: the numbers above are those of it.
 add("form",short((ask(GetShapeshiftFormID))))
 add("on",seen and (seen.told~="" and seen.told or "-"))
 -- What he puts on himself and had not (Beta.lua, B.off): absent when the start of the fight does not say.
 add("off",seen and seen.off and (seen.off[1] and table.concat(seen.off,"/") or "-"))
 return table.concat(out,",")
end
-- What it wore, read from the client itself: the window may not have looked since a piece was changed.
local function worn()
 local o={gear={},ench={},suffix={}}
 for _,slot in ipairs(M.slots) do
  local link=ask(GetInventoryItemLink,"player",slot)
  if link then o.gear[slot],o.ench[slot],o.suffix[slot]=C.LinkParts(link) end
 end
 return S.exchange.pack(o)
end
-- Poisons, stones and oils, by the number of the enchantment.
local function coats()
 local ok,main,off=pcall(C.TemporaryEnchants)
 if not ok then return "" end
 local function one(v) return v and v>0 and short(v) or "" end
 local a,b=one(main),one(off)
 return (a..b=="") and "" or a.."/"..b
end
local function sheet(ctx)
 local live=S.live
 local talents=live.talents and next(live.talents) and C.TalentString(live.talents) or ""
 local way=S.roles.now and S.roles.now.key or S.mana and S.sheet and S.sheet.options and S.sheet.options.style or ""
 return table.concat({live.level or 0,way,worn(),talents,coats(),numbers(ctx.seen)},";")
end

-- ---- during a fight. Review.lua opens it, tells the casts and closes it: one listener for both.
-- The target, by its level, its rank and its number: a player is never written down, and neither is the fight.
-- Who heals looks at a friend: his foe is then the one that this friend looks at. Out of a dungeon or a raid, a fight is only kept once a creature
-- was seen: nothing else tells that he did not fight a player.
function L.target(ctx)
 if not ctx.foes then return end
 local unit="target"
 if ask(UnitExists,unit) and ask(UnitCanAttack,"player",unit)==false then unit="targettarget" end
 if not ask(UnitExists,unit) or ask(UnitCanAttack,"player",unit)==false then return end
 if ask(UnitIsPlayer,unit) or ask(UnitPlayerControlled,unit) then ctx.player=true;return end
 ctx.creature=true
 local id=ask(UnitGUID,unit)
 if type(id)=="string" and not ctx.foes[id] then ctx.foes[id]=true;ctx.count=ctx.count+1 end
 if ctx.foe then return end
 local level=ask(UnitLevel,unit)
 if not level then return end
 local rank=ask(UnitClassification,unit)
 local creature=type(id)=="string" and id:match("^Creature%-%d+%-%d+%-%d+%-%d+%-(%d+)") or ""
 ctx.foe=table.concat({level,type(rank)=="string" and rank:match("^%a+$") or "",creature},";")
end
function L.open(ctx)
 ctx.foes,ctx.count={},0
 -- Where players fight each other, he may look at his friends alone.
 local _,place=ask(IsInInstance)
 ctx.player=(place=="pvp" or place=="arena") or nil
 ctx.creature=(place=="party" or place=="raid") or nil
 L.target(ctx)
end
-- The fight is over and the meter was read: r is the row that Review.lua made of it.
-- Eight sums are enough for an average and its margin: fights, seconds, damage, their squares and their product, then the
-- lowest and the highest fight.
local function tally(q,seconds,total)
 q=q or {0,0,0,0,0,0,1e9,0}
 q[1],q[2],q[3]=q[1]+1,q[2]+seconds,q[3]+total
 q[4],q[5],q[6]=q[4]+seconds*seconds,q[5]+total*total,q[6]+seconds*total
 q[7],q[8]=math.min(q[7],total/seconds),max(q[8],total/seconds)
 return q
end
-- All the damage over all the seconds, and how far this may be from what many more fights would say, nineteen times out
-- of twenty. Nothing is said of a margin before three fights.
local function average(q)
 local n,dps=q[1],q[3]/q[2]
 local spread=n>2 and n/(n-1)*max(0,q[5]-2*dps*q[6]+dps*dps*q[4])
 return {fights=n,duration=q[2],total=q[3],dps=dps,margin=spread and 1.96*math.sqrt(spread)/q[2] or nil,least=q[7],most=q[8]}
end
local function write(r,ctx)
 if not ctx or not ctx.foes or ctx.player or not ctx.creature or r.manual or r.duration<L.SHORT or not S.live then return end
 local spells={}
 for id in pairs(r.spells) do spells[#spells+1]=id end
 table.sort(spells)
 for j,id in ipairs(spells) do
  local times=id~=0 and ctx.casts[id]
  spells[j]=id.."="..short(r.spells[id])..(times and "/"..times or "")
 end
 -- Used without a hit, as far as the meter tells: a miss is worth knowing too.
 local idle={}
 for id,times in pairs(ctx.casts) do if not r.spells[id] then idle[#idle+1]=id.."=0/"..times end end
 table.sort(idle)
 for _,text in ipairs(idle) do spells[#spells+1]=text end
 -- What its pet did, apart: "p" before the number of the spell.
 local others={}
 for id,total in pairs(r.pet or {}) do local times=ctx.petCasts[id];others[#others+1]="p"..id.."="..short(total)..(times and "/"..times or "") end
 table.sort(others)
 for _,text in ipairs(others) do spells[#spells+1]=text end
 local now=sheet(ctx)
 local group=ask(IsInGroup) and (ask(GetNumGroupMembers) or 2) or 1
 local line=table.concat({ctx.foe or ";;",ctx.count,group,short(r.duration),short(r.total),table.concat(spells,","),
  ctx.swings[0].."/"..ctx.swings[1].."/"..ctx.swings[2]..(r.busy and "/"..short(r.busy)..(r.petBusy and "/"..short(r.petBusy) or "") or "")},";")
 r.worn,r.line=now,line
 local b=book()
 if not b or not b.on then return end
 local at
 for id,text in pairs(b.sheets) do if text==now then at=id;break end end
 if not at then at=(b.last or 0)+1;b.last=at;b.sheets[at]=now end
 if L.fresh or not b.from then b.from,L.fresh=#b.rows,nil end
 b.rows[#b.rows+1]=(r.heals and "s" or "")..at..";"..line
 local level,sums=S.live.level,r.heals and b.heals or b.levels
 if level then sums[level]=tally(sums[level],r.duration,r.total) end
 if #b.rows>L.KEPT then
  repeat table.remove(b.rows,1);b.from=b.from and max(0,b.from-1) until #b.rows<=L.KEPT
  local used={};for _,row in ipairs(b.rows) do used[owner(row)]=true end
  for id in pairs(b.sheets) do if not used[id] then b.sheets[id]=nil end end
 end
 L.known=nil
end
-- Beside what the window does, never in its way.
function L.add(r,ctx) local ok,why=pcall(write,r,ctx);if not ok then L.lastError=why end end

-- ---- read again
local function split(text,by)
 local out={}
 for part in (text..by):gmatch("(.-)"..by) do out[#out+1]=part end
 return out
end
-- One line of the book, or nothing when a damaged file holds something else.
function L.read(text)
 local q=type(text)=="string" and split(text,";") or {}
 local heals,at=(q[1] or ""):match("^(s?)(%d+)$")
 local r={sheet=tonumber(at),heals=heals=="s" or nil,level=tonumber(q[2]),rank=q[3],creature=tonumber(q[4]),count=tonumber(q[5]),group=tonumber(q[6]),
  duration=tonumber(q[7]),total=tonumber(q[8]),spells={},casts={},swings={},pet={},petCasts={}}
 if #q~=10 or not r.sheet or not r.duration or r.duration<=0 or not r.total then return end
 for _,one in ipairs(split(q[9],",")) do
  local pet,id,total,times=one:match("^(p?)(%d+)=([%d%.]+)/?(%d*)$")
  id=tonumber(id)
  if id and pet=="p" then r.pet[id],r.petCasts[id]=tonumber(total),tonumber(times)
  elseif id then r.spells[id],r.casts[id]=tonumber(total),tonumber(times) end
 end
 -- The blows of both hands, the shots, then how long he fought and how long his pet did (Review.lua, acting), when it is known.
 local last=split(q[10],"/")
 for j=1,3 do if last[j] then r.swings[j-1]=tonumber(last[j]) or 0 end end
 r.busy,r.petBusy=tonumber(last[4]),tonumber(last[5])
 return r
end
-- What the fights of one level come to: a row like those of Review.lua, made of all those that are kept, and what each
-- weapon of the right hand came to at this level. healed: those that he healed, the others without it.
function L.level(level,healed)
 local b=book()
 if not b or #b.rows==0 then return end
 L.known=L.known or {}
 local key=healed and -level or level
 if L.known[key]~=nil then return L.known[key] or nil end
 local at,blade,on,off={},{},{},{}
 for id,text in pairs(b.sheets) do
  local q=split(text,";")
  on[id]=(","..(q[6] or "")):match(",on=([%d/:%-]+)") or ""
  off[id]=(","..(q[6] or "")):match(",off=([%d/%-]+)")
  at[id],blade[id]=tonumber(q[1]),tonumber((","..(q[3] or "")):match(",16=(%d+)"))
 end
 local all
 local sum={heals=healed or nil,spells={},casts={},pet={},petCasts={},swings={[0]=0,[1]=0,[2]=0},weapons={}}
 local by,had={},{}
 local timed,busy,pets=0,0,0
 local asked,gone,list=0,{},{}
 for _,text in ipairs(b.rows) do
  local r=L.read(text)
  if r and at[r.sheet]==level and r.heals==(healed or nil) then
   all=tally(all,r.duration,r.total)
   local id=not healed and blade[r.sheet]
   if id then by[id]=tally(by[id],r.duration,r.total) end
   had[on[r.sheet]]=(had[on[r.sheet]] or 0)+r.duration
   if off[r.sheet] then
    asked=asked+1
    for word in off[r.sheet]:gmatch("%d+") do local id=tonumber(word);if not S.beta.renewed(id,r.casts) then gone[id]=(gone[id] or 0)+1 end end
   end
   if r.busy then timed,busy,pets=timed+r.duration,busy+r.busy,pets+(r.petBusy or r.duration) end
   for _,part in ipairs({"spells","casts","pet","petCasts"}) do
    for spell,n in pairs(r[part]) do sum[part][spell]=(sum[part][spell] or 0)+n end
   end
   for hand,n in pairs(r.swings) do sum.swings[hand]=(sum.swings[hand] or 0)+n end
  end
 end
 if not all then L.known[key]=false;return end
 for key,v in pairs(average(all)) do sum[key]=v end
 sum.level=level
 -- How long he fought in all, once nine tenths of these seconds say it: the others are taken for alike.
 if timed>=.9*sum.duration then sum.busy,sum.petBusy=busy*sum.duration/timed,pets*sum.duration/timed end
 -- In how many of those that say it a buff of his own was off: {spell=fights}, out of so many.
 for id in pairs(gone) do list[#list+1]=id end
 table.sort(list);sum.off,sum.offIn,sum.asked=list,gone,asked
 -- What he carried in them, and for how many seconds: {what, seconds}, the longest first. "" for a fight of before 0.44.1, which does not say.
 sum.had={}
 for what,seconds in pairs(had) do sum.had[#sum.had+1]={what,seconds} end
 table.sort(sum.had,function(a,c) if a[2]~=c[2] then return a[2]>c[2] end return a[1]<c[1] end)
 -- Five fights at least: one of them can be anything.
 for id,q in pairs(by) do if q[1]>=5 then local one=average(q);one.id=id;sum.weapons[#sum.weapons+1]=one end end
 table.sort(sum.weapons,function(a,c) if a.dps~=c.dps then return a.dps>c.dps end return a.id<c.id end)
 L.known[key]=sum
 return sum
end
-- Which of the two ways is told: what he heals, once two levels of it make a way, or when his blows make none either. Who grows up alone heals nobody.
local function two(levels) local first=next(levels);return first~=nil and next(levels,first)~=nil end
function L.heals() local b=book();return b and S.review.heals() and (two(b.heals) or next(b.heals)~=nil and not two(b.levels)) or false end
-- The way of the character by its real fights: one average for each level where it kept some.
function L.levels()
 local b,list=book(),{}
 for level,q in pairs(b and b[L.heals() and "heals" or "levels"] or {}) do local one=average(q);one.level=level;list[#list+1]=one end
 table.sort(list,function(x,y) return x.level<y.level end)
 return list
end

-- The level of today: what he heals for who heals, once three fights tell something or when he struck in none.
function L.today()
 local level=S.live and S.live.level
 if not level then return end
 local healed,struck=S.review.heals() and L.level(level,true) or nil,L.level(level)
 return healed and (healed.fights>2 or not struck) and healed or struck
end
function L.here() local sum=L.today();return sum and sum.fights>2 and sum or nil end

-- ---- the text to copy
-- As many fights as the limit holds, the last ones, and none before `least`. One line without a space inside its parts: a box of the client may lose the ends of lines.
local function written(rows,sheets,limit,least)
 if #rows==0 then return "",0 end
 local race=M.people(S.live and S.live.race or S.sheet and S.sheet.race) or ""
 local size,first=200,#rows+1
 local seen={}
 for j=#rows,least or 1,-1 do
  local id=owner(rows[j])
  local more=#rows[j]+3+(seen[id] and 0 or #(sheets[id] or "")+8)
  if size+more>limit then break end
  size,first,seen[id]=size+more,j,true
 end
 local out={table.concat({"DeltaSim-carnet-"..L.VERSION,S.auto.build,S.class.key,race,#rows-first+1},";")}
 local told={}
 for j=first,#rows do
  local id=owner(rows[j])
  if not told[id] then told[id]=true;out[#out+1]="T"..id..";"..(sheets[id] or "") end
  out[#out+1]=rows[j]:find("^s") and "S"..rows[j]:sub(2) or "C"..rows[j]
 end
 return table.concat(out," "),#rows-first+1
end
-- Those since he logged in, or of the time before when he did not fight yet. Nil when they are all of them: a player had 211 fights in a text that he
-- copied for the 27 of one dungeon (29 December 2026). A reload of the window is no new login.
function L.session() local b=book();local n=b and b.from and #b.rows-b.from or 0;return n>0 and n<#b.rows and n or nil end
-- These, or all of them, as far as a request on GitHub goes.
function L.text(all)
 local b=book()
 local n=not all and L.session()
 return written(b and b.rows or {},b and b.sheets or {},L.LIMIT,n and #b.rows-n+1 or nil)
end
-- Those that go with the diagnosis (Checkup.lua), in the same words: the ten of the list, which everybody has, or more of them from the book of who
-- asked for it.
function L.recent()
 local rows,sheets,at={},{},{}
 local list=S.state and S.state.reviews or {}
 for j=#list,1,-1 do
  local worn,line=list[j].worn,list[j].line
  if type(worn)=="string" and worn:find("^%d+;") and type(line)=="string" and L.read("1;"..line) then
   if not at[worn] then sheets[#sheets+1]=worn;at[worn]=#sheets end
   rows[#rows+1]=(list[j].heals and "s" or "")..at[worn]..";"..line
  end
 end
 if L.on() and L.count()>=#rows then rows,sheets=book().rows,book().sheets end
 return written(rows,sheets,L.SENT)
end
-- The first argument says that he comes from the list of his characters, not from a loading screen nor from /reload.
local door=CreateFrame("Frame")
door:RegisterEvent("PLAYER_ENTERING_WORLD")
door:SetScript("OnEvent",function(_,_,first) if first==true then L.fresh=true end end)
