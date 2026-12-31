-- Statistics, presets and preparation of the classes that fight with spells. A sheet goes in, a profile comes out, with
-- the same fields as for the other classes: the pages and the comparisons do not know which engine answers.
-- What belongs to one class is in its own file (MageCombat.lua). docs/MAGE.md
local class=DeltaSimClasses and DeltaSimClasses.active
if not class or class.engine~="caster" then return end
local M,C,db,I,X=DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog,DeltaSimItems,DeltaSimCasters
local min,max,floor,concat=math.min,math.max,math.floor,table.concat
local function T(...) return DeltaSim.text(...) end
local D={caster=true}
class.combat=D;class.mode="simulation";class.unit="DPS"
DeltaSimPresets=class.builds
-- A comparison by points keeps the functions that were there (EquipmentPoints.lua). Before level 60 statistics answer
-- (Facts.lua), and these profiles only serve the fights to come at level 60 (Companion.lua).
local plain={live=M.live,build=M.build,stoneFits=M.stoneFits,rateKey=M.rateKey,partialItem=M.partialItem,partialEnchant=M.partialEnchant}
local function points() return DeltaSim.ep end

-- ---- the bare character at level 60: Intellect, Spirit, Stamina, mana, health, critical strikes, their share of a
-- point of Intellect (base_stats.go, base_stats_auto_gen.go).
local bare=({
 MAGE={125,120,45,1213,1370,.2,.0168},PRIEST={120,125,50,1376,1397,.8,.0168},WARLOCK={110,115,65,1373,1414,1.7,.0165},
 SHAMAN={87,100,95,1520,1280,2.3,.0169},PALADIN={70,75,100,1512,1381,3.5,.0167},DRUID={100,110,70,1244,1483,1.8,.0167}})[class.key]
local races={Human={0,0,0},Orc={-3,3,2},Dwarf={-1,-1,3},NightElf={0,0,-1},Undead={-2,5,1},Tauren={-5,2,2},Gnome={3,0,-1},Troll={-4,1,1},
 HighOrderSkyborne={4,-3,-1},WindshaperSkyborne={-1,3,0}}
-- The mana that totems and blessings give comes by itself: an Innervate does not raise it.
D.energizes={greaterBlessingOfWisdom=true,manaSpringTotem=true,campManaWell=true,atieshDruid=true}
D.schools={"arcane","fire","frost","holy","nature","shadow"}
-- Few blows, heavy ones: one spell that no longer misses moves all that follows it, and a few paired fights differ far more than
-- the others. The margin of a comparison leaves room for two and a half of them, not one and a half (UI.lua, docs/MOTEUR.md).
D.reserve=2.5

-- ---- what the tables of the Rogue do not say of a caster
for name,stats in pairs(X.buffs) do
 local row=M.copy(db.buffs[name] or {})
 for _,word in ipairs({"int","spi","sp","sc","mp5","sta"}) do row[word]=stats[word] end
 db.buffs[name]=row
end
db.buffs.judgementOfWisdom=db.buffs.judgementOfWisdom or {}
for id,row in pairs(X.consumes) do
 local mine=not row.only
 for _,key in ipairs(row.only or {}) do mine=mine or key==class.key end
 if mine then
  local old=db.consumes[id]
  if old then
   old.stats=M.copy(old.stats or {})
   for word,v in pairs(row.stats) do old.stats[word]=v end
  elseif row.name then db.consumes[id]=row end
 end
end
db.sets=X.sets
D.potions={}
for id,row in pairs(X.mana) do D.potions[id]={row.low,row.high} end
M.raid={arcaneIntellect=true,markOfTheWild=true,powerWordFortitude=true,prayerOfSpirit=true,moonkinAura=true,greaterBlessingOfKings=true,
 greaterBlessingOfWisdom=true,manaSpringTotem=true,manaTideTotems=true,darkInspiration=true,judgementOfWisdom=true}
-- Buffs that give the same thing: the strongest alone counts.
for _,group in ipairs({{"greaterBlessingOfWisdom","campManaWell"},{"prayerOfSpirit","campFactionBanner"}}) do M.buffGroups[#M.buffGroups+1]=group end
-- What the character casts on itself before a fight, with or without a group.
D.own=class.key=="MAGE" and {arcaneIntellect=true} or {}
M.food={[13512]=true,[13933]=true,[13454]=true,[250348]=true,[250341]=true,[13444]=true}
if class.key=="MAGE" then M.food[277493]=true end -- the cat that he calls
function M.stoneFits(i,stone)
 if not i or not i.speed or not stone or stone.kind~=6 then return false end
 local k=({Axe=i.hand==4 and 1 or 0,Mace=i.hand==4 and 5 or 4,Sword=i.hand==4 and 8 or 7,Polearm=6,Staff=10,Fist=13,Dagger=15})[i.wt]
 return k and (not stone.mask or floor(stone.mask/2^k)%2==1)
end
-- A scroll goes on the weapon beside the oil, one at a time, and only on a staff.
local bits={Staff=1024,Dagger=32768}
function D.imbue(b)
 local i=db.items[b.gear[16]]
 for id in pairs(b.consumes) do
  local row=db.consumes[id]
  if row and row.group=="Imbue" and i and bits[i.wt] and row.mask==bits[i.wt] then return row end
 end
end

-- ---- which build
-- "MAGE.arcaneFire" plays the list "arcaneFire".
local function style(build) return build.name:match("%.(%w+)$") or build.name end
-- A class can have another engine for some of its roles (class.engines): their builds are none of these.
local function fights(role) return not class.engines or class.engines[role]=="caster" end
-- The known build that shares the most points with these talents. Who heals is compared with who heals (Healers.lua), and who hurts with
-- the others.
local sides={}
for _,role in ipairs(class.roles or {}) do sides[role.key]=role.side=="heal" end
local known
function D.detect(talents)
 if not known then
  known={[true]={},[false]={}}
  for j,build in ipairs(class.builds) do
   if build.tier~="bis" and fights(build.role) then local list=known[sides[build.role] or false];list[#list+1]={j,C.ParseTalentString(build.code) or {}} end
  end
 end
 local best,most=1,-1
 for _,one in ipairs(known[D.heals or false]) do
  local n=0
  for word,rank in pairs(one[2]) do n=n+min(rank,talents[word] or 0) end
  if n>most then best,most=one[1],n end
 end
 return best
end
-- The list of priorities follows the talents, unless the player chose one (options.style).
function D.style(b) return b.options and b.options.style or style(class.builds[D.detect(b.talents or {})]) end
-- What the character has learned from a book is a fact, and so is whom he heals (Healers.lua): it stays.
function D.auto(b)
 local learned={group=D.heals and b.options and b.options.group}
 for key in pairs(D.books or {}) do learned[key]=b.options and b.options[key] or nil end
 b.options=learned
end
local function knows(id)
 local ask=C_SpellBook and C_SpellBook.IsSpellKnown
 if type(ask)~="function" then return false end
 local ok,yes=pcall(ask,id)
 return ok and not (issecretvalue and issecretvalue(yes)) and yes==true
end
function D.choose(b,j)
 b.talents=C.ParseTalentString(class.builds[j].code)
 b.options={}
 b.fallback=nil;b.needsTalents=nil;b.dpsVersion=1
end
function M.raidMode(b,enable)
 b.buffs=M.copy(enable and M.raid or D.own)
 b.consumes={};b.stones={};b.poisons={};b.kept=nil;b.autoRaid=enable
end
-- The whole preparation of the reference's page: its drinks as well, an oil on the weapon and the scroll of the build.
function M.prepareRaid(b,enable)
 M.raidMode(b,enable)
 if not enable then return end
 b.consumes=M.copy(M.food)
 local oil=D.oil or 20750
 if M.stoneFits(db.items[b.gear[16]],db.consumes[oil]) then b.stones[16]=oil end
 local scroll=D.scrolls and D.scrolls[(D.heart or D.style)(b)]
 if scroll then b.consumes[scroll]=true end
end
function M.preset(j,raid,race)
 local build=class.builds[j]
 local b={gear=M.copy(build.gear or {}),ench=M.copy(build.ench or {}),suffix=M.copy(build.suffix or {}),name=build.name,level=60,race=race or "Human"}
 D.choose(b,j);M.raidMode(b,raid)
 return b
end
-- found: the role that was just read, when the class has two engines and this one takes its place (UI.lua).
function M.live(state,found)
 local b=plain.live(state)
 if b.race=="Scourge" then b.race="Undead" end
 local talents=C.Talents(state)
 b.bare=not talents and (b.level or 60)<60 and C.untouched(b.level) or nil
 b.talents,b.unreadable=talents or {},not talents and not b.bare or nil
 b.dpsVersion=1
 b.fallback=nil -- the mark of the stand-in that ManaProfiles.lua just put says nothing of who casts
 if b.bare or next(b.talents) and M.validTalents(b.talents) then D.auto(b)
 elseif b.level==60 then
  -- Talents that nobody could read: a known build stands in, of the role that the player chose, else of the usual one.
  local role=state and state.role or found or class.first
  if fights(role) then
   local first=1
   for j,build in ipairs(class.builds) do if build.role==role and build.tier~="bis" then first=j;break end end
   D.choose(b,first);b.fallback=true
  end
 end
 for key,id in pairs(D.books or {}) do if knows(id) then b.options[key]=true end end
 if D.heals and state then
  local own=state.sheet
  if own and own.engine==class.engine and own.options then b.options.group=own.options.group else b.options.group=state.people end
 end
 return b
end
function D.migrate(b,live)
 M.migrate(b,live,function() b.talents=M.copy(live.talents);b.options=M.copy(live.options);b.fallback=live.fallback end)
end

-- ---- what is counted. A caster never swings: "chance on hit" does nothing for it, in the reference as in the game.
local silent=DeltaSimEffectInfo
local worth={["Mana ou incantation"]=true,["Mana ou esprit"]=true}
function D.effect(id)
 local list,use=X.procs[id],X.uses[id]
 if list or use then return list,use end
 local other=I.items[id]
 other=other and other.onUse
 if other and other.observed then return nil,other end
end
function M.rateKey(id,enchant)
 if points() then return plain.rateKey(id,enchant) end
 if not enchant and silent.observed[id] and not D.heals then return "summon"..id end
end
local function swings(id)
 local rules=I.items[id]
 if not rules or rules.onUse then return false end
 for _,rule in ipairs(rules.procs or {}) do if rule.hears=="spell" or rule.hears=="both" then return false end end
 return rules.procs~=nil
end
function M.partialItem(id)
 if points() then return plain.partialItem(id) end
 local i=db.items[id]
 if D.heals and D.healer.open[id] then return true elseif silent.observed[id] then return not D.heals end
 if not i or not i.special or X.procs[id] or X.uses[id] or X.low[id] or X.idle[id] or id==13503 or id==13937 or id==22589 then return false end
 return not (swings(id) or silent.out[id] and not worth[silent.out[id]])
end
function M.partialEnchant(e) if points() then return plain.partialEnchant(e) end;return false end
-- A number to sort a list with, never one to show: what a point is roughly worth to any of these builds. A school counts
-- for the share of the damage it makes in the list that is played (D.uses).
D.rough={sp=1,int=.45,spi=.2,mp5=.6,hr=1.1,sh=11,cr=.75,sc=10,haste=.7,cast=7,pierce=.3,mana=.02,sta=.01}
function D.priority(v)
 local score=0
 local sheet=DeltaSim.sheet
 local uses=D.uses and D.uses[sheet and (D.heart or D.style)(sheet)] or {}
 local function add(stats,scale)
  for word,n in pairs(stats or {}) do score=score+(D.rough[word] or uses[word] or 0)*(scale and n*scale/10000 or n) end
 end
 add(v.info.stats)
 M.areaStats(v.info,M.areas(DeltaSimDB and DeltaSimDB.target),add)
 local suffix=db.suffixes[v.suffix]
 if suffix then add(suffix.stats,v.info.points);add(suffix.extra) end
 if X.uses[v.id] or X.procs[v.id] or X.read[v.id] then score=score+30 end
 return score
end
-- ---- an effect in words, from the numbers that the engine plays
local function amount(q) return q[1]==q[2] and floor(q[1]+.5) or T("effect.between",floor(q[1]+.5),floor(q[2]+.5)) end
local function gains(stats)
 local l={}
 for _,word in ipairs({"heal","sp","arcane","fire","frost","shadow","sc","sh","cast","pierce","int","spi","mp5"}) do
  local n=stats[word]
  if n then l[#l+1]=DeltaSim.count((n>0 and "+" or "")..n,T("fact."..word)) end
 end
 return concat(l,", ")
end
local function bolts(e)
 local l={}
 for _,b in ipairs(e.bolts or {e.bolt}) do l[#l+1]=DeltaSim.count(amount({b.min,b.max}),T("fact."..(b.school=="physical" and "phys" or b.school))) end
 return concat(l,e.either and ", "..T("effect.or").." " or ", ")
end
local function wait(s) return s<=90 and T("effect.seconds",s) or T("effect.minutes",DeltaSim.comma((("%.1f"):format(s/60):gsub("%.0$","")))) end
-- turn: the time between two uses, said with the time that the effect lasts.
local function told(e,turn)
 if e.key then return T("effect.turn",T("effect."..e.key),e.dur,turn) elseif e.kind=="sure" then return T("effect.sure") elseif e.spirit then return T("effect.spirit",e.dur) end
 local l={}
 if e.bolt or e.bolts then l[1]=bolts(e) end
 if e.mana then l[#l+1]=T("effect.mana",amount(e.mana)) end
 if e.every then l={T("effect.times",e.count,concat(l,", "))} end
 local text=e.stats and gains(e.stats) or e.step and T(e.falls and "effect.falls" or "effect.climbs",e.falls and e.step*e.count or e.step,e.falls and e.step or e.count)
 if e.stats and e.stats.less then text=T("effect.cheaper",e.stats.less) end
 if text and turn and not l[1] and e.dur and not e.spent then return T("effect.turn",text,e.dur,turn) end
 if e.mob==2 then l[1]=l[1].." "..T("effect.demons") end
 if text then l[#l+1]=e.dur and T(e.spent=="crit" and "effect.untilCrit" or "effect.during",text,e.dur) or text end
 return turn and T("effect.use",concat(l,", "),turn) or concat(l,", ")
end
function D.tell(id,enchant)
 local list={}
 for _,e in ipairs(enchant and {X.enchants[id]} or X.procs[id] or {}) do
  list[#list+1]=e.chance and T("effect.chance",floor(100*e.chance+.5),told(e)) or T("effect.rate",DeltaSim.comma(tostring(e.ppm)),told(e))
 end
 local use=not enchant and X.uses[id]
 if use then list[#list+1]=told(use,wait(use.cd)) end
 if use and use.reach then list[#list+1]=T("effect.reach",use.reach) end
 local late=not enchant and X.low[id]
 if late then list[#list+1]=T("effect.low",gains(late.stats),100*late.under) end
 return list[1] and concat(list,"   ·   ")
end
DeltaSim.language.follow(function()
 for _,list in ipairs({X.procs,X.uses,X.low}) do for id in pairs(list) do silent.tips[id]=D.tell(id) end end
 for id in pairs(X.enchants) do silent.enchTips[id]=D.tell(id,true) end
 silent.tips[278970]=T("relic.278970")
end)
-- What a comparison says of two profiles: field, word of Texts.lua (diff.), percentage, and the field that says it already.
D.lines={{"sp","sp"},{"arcane","fact.arcane"},{"fire","fact.fire"},{"frost","fact.frost"},{"holy","holy"},{"nature","fact.nature"},{"shadow","fact.shadow"},
 {"spellCrit","sc",true},{"spellHit","sh",true},{"cast","cast",true},{"pierce","fact.pierce"},{"intellect","fact.int"},{"spirit","fact.spi"},{"mana","mana",false,"intellect"},{"mp5","fact.mp5"}}
D.scrolls=class.key=="MAGE"
-- What the room of the preparation shows (RoomPrep.lua): a buff or a drink that changes something for a caster.
D.tips={"darkInspiration","judgementOfWisdom","manaTideTotems","innervates","powerInfusions"}
local helps={greaterBlessingOfKings=true,campFishBowl=true}
for _,name in ipairs(D.tips) do helps[name]=true end
function D.help(name) return helps[name] or X.buffs[name]~=nil end
-- The only one of the raid that opens an enemy to spells: the others lower armor.
D.debuffs={curseOfElements=true}
-- The schools that the class hurts with, all of them until it says so: an elixir of another one is not shown.
D.hurts=class.key=="MAGE" and {arcane=true,fire=true,frost=true} or nil
function D.drink(id,row)
 if D.potions[id] or row.damage then return true end
 for word in pairs(row.stats or {}) do
  if word~="sta" and D.rough[word] then return true end
  for _,school in ipairs(D.schools) do if word==school then return not D.hurts or D.hurts[school]==true end end
 end
 return row.mobs~=nil or row.zone~=nil
end
function D.charm(e) return X.enchants[e.id]~=nil or D.drink(0,e) end
-- One more of each statistic, to see what the next piece should bring (UI.lua). name and unit are those of its row.
D.weights={
 {label="Puissance des sorts",unit="PS",delta=50,change=function(p) p.sp=p.sp+50 end},
 {label="Toucher des sorts",unit="%",delta=2,change=function(p) p.spellHit=p.spellHit+2 end},
 {label="Critique des sorts",unit="%",delta=2,change=function(p) p.spellCrit=p.spellCrit+2 end},
 {label="Hâte des sorts",unit="%",delta=3,change=function(p) p.castSpeed=p.castSpeed*1.03 end},
 {label="Intelligence",unit="Int",delta=50,change=function(p)
  local n=50*p.intMult
  p.intellect=p.intellect+n;p.spellCrit=p.spellCrit+n*p.critPerInt;p.mana=p.mana+15*n*p.manaMult
 end},
 {label="Esprit",unit="Esp",delta=50,change=function(p)
  local n=50*p.spiMult
  p.spirit=p.spirit+n;p.sp=p.sp+n*(p.guidance or 0) -- what a talent makes of it (Spiritual Guidance)
 end},
 {label="Mana par 5 s",unit="mp5",delta=20,change=function(p) p.mp5=p.mp5+20 end},
}
-- What comes back in two minutes or more is not kept for one creature: below level 60 it is only played for who says so,
-- at level 60 it is unless a fight of his own says that he kept it (Review.lua).
function D.quick(p,cd)
 if cd<120 then return true end
 local said=p.options and p.options.cooldowns
 if said~=nil then return said end
 return p.level>=60
end
-- The levels of the target above his. A spell misses four times in a hundred at the same level, one more for each level above, seventeen from
-- the third on, one less for each level below (core/target.go, spellMissChance). At level 60 the addon offers no target below: they count as
-- his own there.
function D.above(p) return max((p.level or 60)<60 and -4 or 0,min(3,(p.target.level or 63)-(p.level or 60))) end
-- What is left to gain against this target (Encounter.lua): misses, then what the character already has.
function D.caps(p)
 local level=D.above(p)
 local miss=(level==3 and 17 or 4+level)-p.spellHit
 local list={{T("caps.spells"),max(0,miss)},{T("caps.spellCrit"),p.spellCrit}}
 if p.castSpeed>1 then list[#list+1]={T("caps.cast"),100*(p.castSpeed-1)} end
 if p.pierce>0 then list[#list+1]={T("caps.pierce"),100*p.pierce/(p.pierce+8*(p.level or 60)+19)} end
 return list
end

-- ---- the profile
-- What a wand shoots: one of the schools, or a blow that armor stops (tools/caster_ranks.py).
local schools
local function shoots(id)
 if not schools then
  schools={}
  for school,list in pairs(D.ranks and D.ranks.wands or {}) do for _,wand in ipairs(list) do schools[wand]=school end end
 end
 return schools[id]
end
-- b.at: the level where the fights are played, 60 when it says nothing. Below it the bare character is the one of Growth.lua, every
-- spell has the last rank that this level can learn (D.known), and the wand joins the fight. b.unlearned: the ranks that the client
-- says he has not learned, by spell. b.lack[18]: the points of skill that he lacks with a wand.
function M.build(b,settings)
 if points() then return plain.build(b,settings) end
 settings=settings or {}
 local level=b.at or 60
 local low=level<60 and DeltaSimGrowth.bare(b.race,level) or nil
 local p={level=level,unlearned=b.unlearned,key=class.key,race=b.race,target=M.copy(settings.target or M.target),duration=settings.duration or 180,durationVariation=settings.durationVariation or 5,
  talents=M.share(b.talents or {}),options=M.copy(b.options or {}),buffs=M.copy(b.buffs or {}),consumes=M.share(b.consumes or {}),stones=M.copy(b.stones or {}),
  equipment=M.copy(b.gear),ench=M.copy(b.ench or {}),sets=M.setCounts(b.gear),enchants={},poisons={},partial={},warnings={},stats={},rates=M.copy(settings.rates or {})}
 local here=M.areas(p.target)
 p.target.biomes=next(here) and here or nil;p.target.snowy=here[3]
 local t,V=p.stats,p.talents
 local function warn(text) p.warnings[#p.warnings+1]=text end
 local function add(stats,scale)
  for word,v in pairs(stats or {}) do t[word]=(t[word] or 0)+(scale and floor(v*scale/10000+.5) or v) end
 end
 local hunts={}
 for _,slot in ipairs(M.slots) do
  local id=b.gear[slot]
  if id then
   local i=db.items[id]
   if not i or not M.fits(i,slot) then p.partial[slot]=T("part.item")
   else
    add(i.stats)
    if i.mobs then add(i.mobs[p.target.mob]) end
    M.areaStats(i,here,add)
    local suffix=i.suffix and db.suffixes[(b.suffix or {})[slot]]
    if suffix then add(suffix.stats,i.points);add(suffix.extra) end
    local e=M.enchant(b,slot)
    if e then
     add(e.stats);add(M.hunt(e,p.target,hunts))
     if slot==16 then p.enchants.mh=e.id end
    end
    local stone=M.stone(p.stones[slot])
    if M.stoneFits(i,stone) then add(stone.stats) else p.stones[slot]=nil end
    local key=M.rateKey(id)
    if i.suffix and not suffix then p.partial[slot]=T("part.suffix")
    elseif p.ench[slot] and not e then p.partial[slot]=T("part.enchant")
    elseif key then p.partial[slot]=T("warn.about",i.name,p.rates[key] and T("warn.assumedDamage",p.rates[key]) or T("warn.unmeasured"))
    elseif M.partialItem(id) then p.partial[slot]=T("part.effect") end
   end
   if p.partial[slot] then warn(M.slotNames[slot].."   ·   "..p.partial[slot]) end
  end
 end
 p.options.style=D.style(b,p.duration,p.target)
 add(b.more) -- Shares.lua
 for id,n in pairs(p.sets) do
  -- Below level 60 the statistics of the other sets are read from the spells of their bonuses, as where nothing fights (Armory.lua): only
  -- a bonus that does something else is left out, and said.
  local given,open=X.sets[id],false
  if low and not given and db.setGives[id] then
   given=db.setGives[id]
   for step in pairs(db.setOpen[id]) do open=open or n>=step and not (X.bonuses[id] and X.bonuses[id][step]) end
  end
  for step,stats in pairs(given or {}) do if n>=step then add(M.setStats(id,step,stats,here)) end end
  if open then warn(T("warn.set",db.setNames[id] or T("warn.anySet"))) end
  for step,row in pairs(X.against[id] or {}) do
   if n>=step and row.mob==p.target.mob then add(row.stats);p.steadyMult=(p.steadyMult or 1)*(row.times or 1) end
  end
  for step in pairs(X.unread[id] or {}) do if n>=step then warn(T("warn.set",db.setNames[id] or T("warn.anySet")));break end end
 end
 -- These leggings give what they give to spells and to heals twice to somebody who does not walk, from before the pull (items_armor.go).
 if b.gear[7]==278970 then add({sp=15,heal=44}) end
 -- 13937 is used before every fight, and two of them in a group give their Intellect once (items_party_test.go). Atiesh gives its
 -- wearer what it gives the group.
 if b.gear[16]==13937 and not p.buffs.headmastersCharge then add(X.buffs.headmastersCharge) end
 if b.gear[16]==22589 then add({sc=2}) end
 for name,on in pairs(p.buffs) do if on then add(low and on==true and D.gives and D.gives(p,name) or M.gives(b,name,p.target)) end end
 add(M.brews(p))
 if D.brings then add(D.brings(p)) end -- the companion of the character
 for id in pairs(p.consumes) do
  local a=db.consumes[id]
  if a and not M.brew(id,a) then
   if X.mana[id] then
    if X.mana[id].category==4 then p.potion=id else p.rune=id end
   elseif a.kind==1 then
    if a.stats and next(a.stats) then p.drink=id else warn(T("warn.potion",a.name)) end
   elseif a.group~="Imbue" and a.kind~=6 and a.kind~=5 and a.kind~=12 then add(a.stats) end
   if a.kind==5 and a.damage and ((id~=13180 and id~=22151) or p.target.mob==8) then p.bomb=a end
   if a.mobs then add(a.mobs[p.target.mob]) end
   for _,z in ipairs(a.zone or {}) do for _,zone in ipairs(z.zoneIds) do if zone==p.target.zone then add(z.stats) end end end
  end
 end
 local scroll=D.imbue(b)
 if scroll then add(scroll.stats) end
 if b.fallback then warn(T("warn.model",DeltaSim.modelName(class.key.."."..(p.options.style or "")))) end
 if (db.items[b.gear[16]] or {}).hand==4 and b.gear[17] then p.error=T("error.offHand") end
 if b.level and b.level~=60 and not b.at or low and not D.ranks then p.error=T("error.level") end
 if not b.loose and not M.validTalents(V) then p.error=T("error.ranks") end

 -- One floor at the end: the multipliers of a statistic act on what is not rounded yet.
 local race=races[b.race] or races.Human
 local times=M.times(b,p.target)
 local kings=(p.buffs.greaterBlessingOfKings and 1.10 or p.buffs.campFishBowl and 1.08 or 1)*times.all
 if times.hurt~=1 then p.hurt=times.hurt end -- all that he deals (Engine.lua, E.Run)
 local v=D.value(V,b,p)
 p.intMult=kings*(1+(v.int or 0)/100)*times.int
 p.spiMult=kings*(1+(v.spi or 0)/100)*(b.race=="Human" and 1.1 or 1)*(p.buffs.darkInspiration and 1.15 or 1)*times.spi
 local function stat(base,word,mult) return floor((base+(t[word] or 0))*mult+1e-8) end
 p.intellect=stat(low and low.int or bare[1]+race[1],"int",p.intMult) -- a bare character already has what his people adds
 p.spirit=stat(low and low.spi or bare[2]+race[2],"spi",p.spiMult)
 p.stamina=stat(low and low.sta or bare[3]+race[3],"sta",kings*(1+(v.sta or 0)/100)*times.sta)
 p.manaMult=(b.race=="Gnome" and (class.key=="MAGE" or class.key=="PRIEST" or class.key=="WARLOCK") and 1.05 or 1)*(1+(v.mana or 0)/100)
 p.baseMana=low and low.mana or bare[4]
 p.mana=(p.baseMana+20+(p.intellect-20)*15+(t.mana or 0))*p.manaMult
 p.maxHealth=((low and low.hp or bare[5])+20+(p.stamina-20)*15+(t.hp or 0))*(b.race=="Tauren" and 1.05 or 1)
 p.mp5=t.mp5 or 0
 p.sp=t.sp or 0
 p.power={}
 for _,school in ipairs(D.schools) do p.power[school]=t[school] or 0;p[school]=p.power[school] end
 p.pierce=(t.pierce or 0)+(v.pierce or 0)
 p.spellHit=(t.hr or 0)/10+(t.sh or 0)+(v.hit or 0)
 p.critPerInt=low and DeltaSimGrowth.intellect(max(10,level)) or bare[7] -- the line of Growth.lua means nothing for a caster below level 10
 p.baseSpellCrit=bare[6]
 p.spellCrit=bare[6]+p.intellect*p.critPerInt+(t.cr or 0)/14+(t.sc or 0)+(v.crit or 0)+(b.race=="Human" and 1 or 0)
 p.castSpeed=(1+(t.haste or 0)/1000)*1.01^(t.cast or 0)*(b.race:find("Skyborne") and 1.02 or 1)*times.quick
 p.cast=100*(p.castSpeed-1)
 if times.quick*times.swift~=1 then p.quick=times.quick*times.swift end -- the blows of a demon too (WarlockCombat.lua)
 p.castingRegen=v.casting or 0
 -- The wand: its shots miss as those of a bow do, hit of spells aside (core/spell_outcome.go, OutcomeRangedHitAndMagicCrit). At level 60
 -- no list of the reference takes it in hand.
 local wand=low and db.items[b.gear[18]]
 if wand and wand.ranged==5 and M.fits(wand,18) and wand.low and (wand.speed or 0)>0 then
  p.bow={type="Wand",speed=wand.speed,min=wand.low,max=wand.high,skill=-(b.lack and b.lack[18] or 0),school=shoots(b.gear[18])}
  p.wandHit=(t.hr or 0)/10+(t.hit or 0)+(t.rhit or 0)+(v.arms or 0)
 end
 if D.finish then D.finish(p,b,warn) end
 return p
end
-- The rows of the spells at the level of these fights: those of level 60 (Casters.lua), with the numbers of the last rank that this level
-- can learn and that the client does not call unknown (MageRanks.lua, D.ranks). No row when there is none. A talent teaches the first rank of
-- its spell whatever the level (D.taught): a talent of the account gives the points of a tree up to five levels early, and a rank under its
-- level has its plain points. A channel gives its cost and its pace to its own row, and the points of a hit to the row of what it fires
-- (D.fires).
function D.known(p,spells)
 if p.level>=60 then return spells end
 local out,missing,taken={},p.unlearned or {},p.talents or {}
 for word,list in pairs(D.ranks) do for j=#list,1,-1 do
  local q,row=list[j],spells[word]
  if (q[2]<=p.level or j==1 and D.taught and D.taught[word] and (taken[word] or 0)>0) and not missing[q[1]] then
   local grown=max(0,min(p.level,q[4])-q[2])
   local one={id=q[1],cost=q[3]>=0 and q[3] or false,share=q[3]<0 and -q[3] or nil}
   local fired=D.fires and D.fires[word]
   if fired then
    one.every,one.dur=q[5],q[5]*q[6]
    out[fired]=setmetatable({base=q[7],gain=grown*q[8],coef=q[9]},{__index=spells[fired]})
   elseif q[9] then
    one.cast,one.base,one.gain,one.spread,one.coef=row.cast and q[5],q[6],grown*q[7],q[8],q[9]
    if q[12] then one.dot={tick=q[10]+(q[13] or 0)*grown,coef=q[11],period=row.dot.period,count=q[12]} end
   else one.given=q[5] and q[5]+(q[6] or 0)*grown end
   out[word]=row and setmetatable(one,{__index=row}) or one
   break
  end
 end end
 return out
end
-- What the talents of the class give outside of a fight: int, spi, sta, mana in per cent, pierce, hit, crit in points, arms the hit of
-- weapons and wands, casting the share of the Spirit that goes on while casting. The file of the class fills it.
function D.value() return {} end
-- The points of an effect of a talent at the rank learned, 0 without it (class.talents of Casters.lua).
function D.V(T,name,effect)
 local rank=T[name] or 0
 return rank>0 and X.class.talents[name][effect or 1][rank] or 0
end
-- What the pages ask of a class, until its own file answers: one list of priorities, no habit, no burst to look for.
function D.lists(T) return {D.style({talents=T})} end
function D.habits() return {} end
D.cooldowns={}
