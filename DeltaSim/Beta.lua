-- A DPS before level 60, in beta (docs/AVANT-60.md): the engine of the class plays at the level of the character, alone and face
-- to face with a creature of that level. On from the first day; the settings turn it off (DeltaSimDB.beta).
-- It does not replace the comparison of statistics, it completes it. Facts.lua hands every exchange to B.tell, and the balance of
-- Path.lua takes what the fights say in the place of the weights of the class for all that kills. What helps to hold on, an effect
-- that nobody reads and an hour of practice keep their part in it.
-- An answer comes at once from the worth of each statistic (Estimate.lua), measured around the worn equipment. What does not add up,
-- and what stays too close to call, fights for itself.
local S,M,L=DeltaSim,DeltaSimProfiles,DeltaSim.loot
local Q,G=S.guess,DeltaSimGrowth
local B={}
S.beta=B
-- The first level where the fights of the nine classes were checked.
local FROM=10
-- What real players did beside the same estimate, in dungeons (docs/AVANT-60.md): how many outfits, then the share of the estimate that a
-- quarter of them does not reach, half of them, three quarters. The estimate counts the bonuses that they got in the world, a half of
-- them had one, and their time is that of the game: Review.lua, acting.
B.real={PALADIN={126,.84,.97,1.07},ROGUE={201,.72,.79,.86},WARRIOR={34,.67,.77,.92},MAGE={143,.65,.76,.88},HUNTER={161,.74,.84,.93},
 ["SHAMAN.enhancement"]={44,.61,.68,.78},["DRUID.cat"]={23,.63,.70,.81},["DRUID.bear"]={27,.77,.83,.95},["WARRIOR.tank"]={140,.65,.73,.82},["PALADIN.tank"]={71,.67,.74,.83},PRIEST={23,.69,.72,.84},DRUID={20,.65,.73,.85},WARLOCK={111,.64,.74,.86}}
-- Their name in B.real and in the texts: the class, or the role of a class that has two engines. A role that was read apart has its own too
-- (PriestCombat.lua).
function B.who()
 local D=S.class and S.class.combat
 return S.class and (D and (D.key or D.who and D.who(S.sheet)) or S.class.key..(S.fought and S.fought.side=="hold" and ".tank" or ""))
end
function B.among() return B.real[B.who() or ""] end
-- The longest pause between two gestures of who still fights, in seconds, as those players were timed (tools/below60/logs.py, pause): what his weapon
-- takes from one blow to the next, then a second and a half for a step or a spell. A long cast takes three seconds and a half, and so does a tank who
-- turns from one creature to the next. swing: the slowest weapon that struck in this fight, his haste counted.
local STEP=1.5
function B.pause(swing)
 if S.engine=="caster" then return 3.5+STEP end
 return math.max(S.roles.now and S.roles.now.side=="hold" and 3.5 or 2,swing or 0)+STEP
end
-- What goes on by itself once it is cast: {the seconds, by the number of the spell}. Nobody hears a tick in the game: these seconds are fought too.
local goes,of
function B.lasting()
 local D=S.class and S.class.combat or {}
 if goes and of==D then return goes end
 goes,of={},D
 local rows=DeltaSimCasters and DeltaSimCasters["class"] and DeltaSimCasters["class"].spells or {}
 for word,list in pairs(D.ranks or {}) do for _,q in ipairs(type(list)=="table" and type(list[1])=="table" and list or {}) do
  local row=rows[word]
  local n=row and (row.dot and (q[12] or row.dot.count) and (q[12] or row.dot.count)*(row.dot.period or 0) or row.every and row.dur)
  if n and n>0 then goes[q[1]]=n end
 end end
 for word,n in pairs({sting=15,volley=6,immolation=15,explosive=20}) do for _,q in ipairs((DeltaSimHunterRanks or {})[word] or {}) do goes[q[1]]=n end end
 return goes
end
-- Where a share of the estimate stands among them: "top", "high", "mid" or "low", with their table. Nothing for an Elemental Shaman: only
-- seven of them were read, which is no crowd.
function B.place(ratio,r)
 if r==nil then r=B.among() end
 if r then return ratio>=r[4] and "top" or ratio>=r[3] and "high" or ratio>=r[2] and "mid" or "low",r end
end
-- The same at level 60, on a boss of a raid who stands alone (docs/MOTEUR.md), by the tree that holds most of the talents: how many
-- raiders, the three shares of the fight simulated with what they had on them, then those of the whole preparation of a raid. hold: the tanks
-- who held that boss from one end to the other (tools/raid_tanks.py). heal, or the tree of a Priest: those who healed a raid, whatever the
-- boss, by what the meter counts of them; then the half in the middle of what fell on somebody already healed (tools/heal_raids.py).
B.raid={DRUID={heal={176,.28,.37,.46,.36,.55},hold={29,.56,.64,.72,.43,.51,.61},[1]={57,.65,.74,.83,.53,.67,.76},[2]={74,.54,.69,.82,.42,.55,.65}},
 HUNTER={[1]={51,.73,.81,.86,.63,.73,.8},[2]={52,.78,.85,.9,.68,.75,.81},[3]={27,.63,.79,.88,.53,.68,.75}},
 MAGE={[1]={86,.68,.78,.88,.54,.65,.71},[2]={50,.7,.77,.81,.61,.68,.73},[3]={26,.54,.61,.67,.48,.53,.64}},
 PALADIN={heal={143,.37,.45,.55,.17,.37},hold={48,.7,.73,.84,.54,.6,.66},[3]={89,.71,.8,.9,.56,.63,.71}},
 PRIEST={[1]={60,.42,.54,.68,.15,.3},[2]={144,.4,.52,.62,.21,.41},[3]={58,.71,.8,.88,.63,.71,.83}},
 ROGUE={[1]={48,.69,.79,.87,.56,.66,.74},[2]={51,.63,.76,.83,.51,.62,.69},[3]={86,.72,.79,.89,.6,.64,.76}},
 SHAMAN={heal={213,.29,.36,.47,.2,.4},[1]={50,.7,.78,.85,.63,.71,.81},[2]={81,.66,.78,.89,.49,.61,.69}},
 WARLOCK={[1]={87,.76,.86,.93,.71,.78,.87}},
 WARRIOR={hold={96,.59,.67,.76,.49,.56,.63},[1]={54,.58,.67,.83,.51,.58,.72},[2]={89,.58,.66,.75,.46,.53,.62}}}
for key in pairs(B.raid) do if not S.class or key~=S.class.key then B.raid[key]=nil end end
-- The bosses where they were read: Ancient of Decay and Chillhowl. The Well of Sorrow hurries who fights it, twice the strikes of
-- anywhere else: 78 raiders in 100 pass the simulation there, 4 in 100 on the two others. The end of the number that names a boss.
local LONE={[3344]=true,[3491]=true}
function B.lone(boss) return boss and LONE[boss%10000] or false end
-- healed: of those who heal, for a page that asks.
function B.raiders(b,healed)
 local side=S.roles.now and S.roles.now.side
 local list=S.class and (side=="heal")==(healed or false) and B.raid[S.class.key]
 if not list or not b or b.at or not b.talents or B.on() then return nil end
 if side=="hold" then return list.hold elseif healed and list.heal then return list.heal end
 local best,most
 for j,tree in ipairs(DeltaSimData.talentTrees or {}) do
  local n=0
  for _,v in ipairs(tree.talents) do n=n+(tonumber(b.talents[v.key]) or 0) end
  if not most or n>most then best,most=j,n end
 end
 local row=list[best]
 return row and (#row==6)==(healed or false) and row or nil
end
-- What the half in the middle would do in the place of the player, whose number is given: one sentence for every place that shows it.
function B.crowd(dps,brief)
 local on=B.on()
 local fight=not on and S.sheet and S.sheet.autoRaid and S.context.current()
 local r=on and B.among() or fight and fight.key=="raid" and not S.measure and B.raiders(S.sheet) -- a tank reads it beside his damage alone
 if not r or not dps then return nil end
 return S.text(on and "beta.real" or brief and "raid.brief" or "raid.real",S.text("folk."..B.who()),S.whole(dps*r[on and 2 or 5]),S.whole(dps*r[on and 4 or 7]))
end
-- One creature, the time that it lasts.
local LONG,AROUND=20,5
-- Fights of a step, at first and at most, then those of an exchange. They are short: a thousand of them cost what sixty do in a raid.
local FIRST,MOST=100,400
local TRIES={200,600,1500}
-- What the rules that nobody measured at these levels can still move, beside chance (docs/AVANT-60.md): a share of what a piece
-- changes, and a share of all the damage for another weapon, whose speed decides how often everything happens.
local DOUBT,ARMED=.15,.005
-- How much of his spells is Shadow, or Fire: what separates this from 304 real players, told twice (docs/AVANT-60.md). The first number is
-- for who mixes two schools, the second for who casts one alone. Nobody has a doubt there but a Druid: without Eclipse, some cast Wrath.
local SCHOOL,OTHERS,ONLY={WARLOCK={.1,0},DRUID={.1,.9}},{.17,0},.97
-- The spells of a tank Paladin strike as many creatures as there are: from one alone to three, a point of spell damage is worth so much less
-- or more than with two.
local MANY=.45
local magic={["arcane+"]=true,["fire+"]=true,["frost+"]=true,["holy+"]=true,["nature+"]=true,["shadow+"]=true}
local worker=CreateFrame("Frame")
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
-- A fight of his stops the work, but for the piece that he looks at or that is put to the dice (Auto.lua).
local function hushed() return combat() and not S.auto.waited() end
local function clock() return debugprofilestop and debugprofilestop() or GetTime()*1000 end
local function plain(v) return not (issecretvalue and issecretvalue(v)) end

-- Can he fight at his level? Then: does his role? One of them can need more levels than the other: a cat has no form before level 20
-- (DruidCat.lua).
local function first(role)
 role=role or S.roles.now
 return math.max(FROM,(not role or role.side~="hold") and S.class.combat and S.class.combat.first or 0)
end
local function reached(role)
 local level=S.live and S.live.level
 return level~=nil and S.class~=nil and S.class.engine~=nil and level>=first(role) and level<60 or false
end
local function kills() return not S.roles.now or S.roles.early() end
function B.possible() return reached() and kills() or false end
local function wanted() return DeltaSimDB~=nil and DeltaSimDB.beta~=false end
function B.on() return wanted() and B.possible() end
-- A role that does not kill has an answer of its own at these levels, by its side. It is worked out at once, without a fight, and B.on stays
-- false: no DPS stands anywhere. The fact that it gives says its side: it takes the place of what this side counts (Path.lua), as the fights
-- take that of all that kills.
B.sides={hold=DeltaSimFoe and DeltaSimFoe.outlasts,heal=DeltaSimDungeon and DeltaSimDungeon.answer}
-- Not when he asked what he strikes for: his fights say it (Roles.lua, R.aim). either: whatever he asked.
function B.answers(either)
 local level=S.live and S.live.level
 return level~=nil and level>=FROM and level<60 and S.roles.now~=nil and B.sides[S.roles.now.side]~=nil and (either or S.fought~=S.roles.now)
end
-- Its side, unless the player turned the beta off.
function B.answer() return B.answers() and wanted() and S.roles.now.side or nil end
-- Before the role of the character is known (Roles.lua).
function B.level(role) return wanted() and reached(role) end
-- Why no DPS stands there, in one sentence: it waits for a click, or for a level. Nothing for a role that does not kill, nor once it is on.
function B.hint()
 local level=S.live and S.live.level
 if not level or level>=60 or not S.class or not S.class.engine or not kills() or B.on() then return end
 return level<first() and S.text("beta.soon",first()) or S.text("beta.hint")
end
-- Level 60 or the beta: is there a DPS for the worn equipment?
function B.plays() return S.live~=nil and (S.live.level==60 or B.on()) end

-- ---- what fights
-- Ranks that this level allows and that the client does not know. It is believed only where it knows another rank of the same
-- technique: a client that answers no to everything says nothing.
local ranks=DeltaSimPaladinRanks or DeltaSimWarriorRanks or DeltaSimCasterRanks or DeltaSimHunterRanks or {}
local function ladders()
 local out={}
 -- Those of a Rogue are in the data that every class reads.
 for _,ladder in pairs(S.class and S.class.key=="ROGUE" and DeltaSimData and DeltaSimData.ranks or {}) do out[#out+1]=ladder end
 -- A Shaman or a Druid has a second table: what he strikes with (tools/striker_ranks.py).
 for _,own in ipairs({ranks,DeltaSimStrikeRanks}) do for word,rows in pairs(own) do
  if type(rows)=="table" and type(rows[1])=="table" then
   -- Every Paladin is born with the first rank of this one, under another number.
   local ladder=word=="righteous" and {ids={ranks.born},lvl={1}} or {ids={},lvl={}}
   for _,row in ipairs(rows) do ladder.ids[#ladder.ids+1]=row[1];ladder.lvl[#ladder.lvl+1]=row[2] end
   out[#out+1]=ladder
  end
 end end
 return out
end
-- What the pet of a Hunter has learned, asked of its own book. Its master teaches it each skill, often late: a real pet is one or two
-- ranks behind. As soon as it knows one skill of its class, those that it does not know are missing. While it is away, what the last one
-- lacked still counts, as its family does (UI.lua).
local function hers(ask) return ranks.pet and ask~=IsSpellKnown and Enum and Enum.SpellBookSpellBank and Enum.SpellBookSpellBank.Pet or nil end
local late
local function untaught(ask,missing)
 local bank=hers(ask)
 if not bank then return end
 local none,any={},false
 for _,rows in pairs(ranks.pet) do for _,row in ipairs(rows) do if row[2]<=S.live.level then
  local ok,has=pcall(ask,row[1],bank)
  if ok and plain(has) and has==true then any=true elseif ok and plain(has) and has==false then none[#none+1]=row[1] end
 end end end
 if any then late=none
 else
  local ok,there=pcall(UnitExists,"pet")
  if ok and plain(there) and there then late=nil end
 end
 for _,id in ipairs(late or {}) do missing[id]=true end
end
local missing,seen
local function unlearned()
 if missing and seen==S.version then return missing end
 missing,seen={},S.version
 local ask=C_SpellBook and C_SpellBook.IsSpellKnown or IsSpellKnown
 if type(ask)~="function" then return missing end
 for _,ladder in ipairs(ladders()) do
  local none,any={},false
  for i,id in ipairs(ladder.ids or {}) do
   if (ladder.lvl and ladder.lvl[i] or 0)<=S.live.level then
    local ok,has=pcall(ask,id)
    if ok and plain(has) and has==true then any=true elseif ok and plain(has) and has==false then none[#none+1]=id end
   end
  end
  if any then for _,id in ipairs(none) do missing[id]=true end end
 end
 untaught(ask,missing)
 return missing
end
-- The ranks of a technique that a level opens, and the place of the last one that is known: 0 when none is.
local function climbed(ask,ladder,level,bank)
 local open,last={},0
 for i,id in ipairs(ladder.ids or {}) do if (ladder.lvl and ladder.lvl[i] or 0)<=level then
  open[#open+1]=id
  local ok,has=pcall(ask,id,bank)
  if ok and plain(has) and has==true then last=#open end
 end end
 return open,last
end
-- The best rank of each technique that he knows at a lower one, once his level opens it: {id, ids: all that he lacks up to it, pet: its word in
-- the book of his pet, which has a level of its own}. A technique of which he knows no rank is a choice, or a talent: no rank waits for him.
function B.waiting()
 local ask=C_SpellBook and C_SpellBook.IsSpellKnown or IsSpellKnown
 local out,told={},{}
 if not S.live or type(ask)~="function" then return out end
 local gone=unlearned()
 local function add(ladder,level,bank,word)
  local open,last=climbed(ask,ladder,level,bank)
  local top=open[#open]
  if last==0 or last==#open or told[top] then return end
  local one={id=top,ids={},pet=word}
  for i=last+1,#open do if not gone[open[i]] then return end;one.ids[open[i]]=true end
  told[top]=true;out[#out+1]=one
 end
 for _,ladder in ipairs(ladders()) do add(ladder,S.live.level) end
 local bank=hers(ask)
 local ok,level=pcall(UnitLevel,"pet")
 if bank and ok and plain(level) and type(level)=="number" then for word,rows in pairs(ranks.pet) do
  local ladder={ids={},lvl={}}
  for j,row in ipairs(rows) do ladder.ids[j],ladder.lvl[j]=row[1],row[2] end
  add(ladder,level,bank,word)
 end end
 table.sort(out,function(x,y) return x.id<y.id end)
 return out
end
-- For the diagnostic (Checkup.lua): how many ranks of this level he has learned, out of how many, those above the last one that he knows and
-- what his pet lacks, and the first one of each technique of which he knows none. The client
-- forgets the lower ranks of an aura.
function B.ranks()
 local ask=C_SpellBook and C_SpellBook.IsSpellKnown or IsSpellKnown
 local known,all,list,never=0,0,{},{}
 if not S.live or type(ask)~="function" then return known,all,list,never end
 for _,ladder in ipairs(ladders()) do
  local open,last=climbed(ask,ladder,S.live.level)
  known,all=known+last,all+#open
  if last==0 then never[#never+1]=open[1] else for i=last+1,#open do list[#list+1]=open[i] end end
 end
 local pet={}
 untaught(ask,pet)
 for id in pairs(pet) do list[#list+1]=id end
 table.sort(list);table.sort(never)
 return known,all,list,never
end
-- Does he know this spell? Nil when the client does not answer.
function B.knows(id)
 local ask=C_SpellBook and C_SpellBook.IsSpellKnown or IsSpellKnown
 if type(ask)~="function" then return nil end
 local ok,has=pcall(ask,id)
 if ok and plain(has) then return has==true end
end
-- The spells of his class that he knows, by their numbers: what he can cast (Review.lua). Empty when the client does not answer.
function B.learned()
 local ask,out=C_SpellBook and C_SpellBook.IsSpellKnown or IsSpellKnown,{}
 for _,ladder in ipairs(type(ask)=="function" and ladders() or {}) do for _,id in ipairs(ladder.ids or {}) do
  local ok,has=pcall(ask,id)
  if ok and plain(has) and has==true then out[#out+1]=id end
 end end
 return out
end
-- ---- what he puts on himself, that lasts longer than a fight, and that the estimate counts from the first blow to the last: the aspect and the
-- aura of a Hunter, the shout of a Warrior, the mark of a Druid, the intellect of a Mage, what a Shaman puts on his weapon. Each one: the word
-- of its ranks, then the name of the buff on a sheet, where somebody else can give it too. worn: the sheet itself carries it.
local lasts=({HUNTER={{"aspect"},{"trueshot","trueshotAura"}},WARRIOR={{"shout","battleShout"}},DRUID={{"markOfTheWild","markOfTheWild",worn=true}},
 MAGE={{"arcaneIntellect","arcaneIntellect",worn=true}},SHAMAN={{"windfury",weapon=true},{"flametongue",weapon=true},{"rockbiter",weapon=true}}})[S.class and S.class.key] or {}
local function rows(q) return ranks[q[1]] or (DeltaSimStrikeRanks or {})[q[1]] or {} end
local function whose(id) for _,q in ipairs(lasts) do for _,row in ipairs(rows(q)) do if row[1]==id then return q end end end end
-- Those that he knows and that were not there, by the number of their first rank, whatever the one that he has. seen: what was read on him
-- (Present.lua).
function B.off(seen)
 local out,on={},{}
 for _,id in ipairs(seen.spells) do on[id]=true end
 for _,q in ipairs(lasts) do
  local known,there=false,q.weapon and not seen.bare or q[2] and (seen.buffs[q[2]] or seen.buffs[q[2].."2"]) -- 2: the last rank of the shout
  for _,row in ipairs(rows(q)) do known,there=known or B.knows(row[1]),there or on[row[1]] end
  if known and not there then out[#out+1]=rows(q)[1][1] end
  if known and q.weapon then break end
 end
 return out
end
-- Was it put on during the fight? casts: how often, by spell. Another one on the same weapon is as good.
function B.renewed(id,casts)
 local own=whose(id)
 for _,q in ipairs(own and lasts or {}) do if q==own or q.weapon then for _,row in ipairs(rows(q)) do if casts[row[1]] then return true end end end end
 return false
end
-- The same sheet without it.
function B.without(b,id)
 local q=whose(id)
 if not q then return end
 if q.weapon then b.options.imbue="none"
 elseif q.worn then b.buffs[q[2]]=nil
 else
  b.taught=b.taught or {}
  for _,row in ipairs(rows(q)) do b.taught[row[1]]=false end
 end
end
-- What a Hunter carries for his bow (Character.lua): the damage a second of his arrows, the haste of his quiver. What the client does not
-- say stays open: the engine then takes what most have at his level (D.supplies, HunterCombat.lua).
local function carried()
 if not S.class.ammo then return end
 local mine=DeltaSimCharacter.Shots()
 local quiver=mine.quiver and ranks.quiver and ranks.quiver[mine.bag]
 return {ammo=S.class.ammo[mine.ammo or 0],quiver=quiver or mine.quiver==false and 0 or nil}
end
-- The points that the skill of a weapon in his hands still lacks, a wand or a bow included. One of another line starts over: the balance
-- says what that costs.
local function lacking(b)
 local out
 for _,slot in ipairs(S.class.engine=="caster" and {18} or ranks.aimed and {16,17,18} or {16,17}) do
  local i=DeltaSimCatalog.items[b.gear[slot]]
  local own=i and S.facts.skill(i)
  local lack=own and 5*S.live.level-own.skill or 0
  local worn=DeltaSimCatalog.items[S.live.gear[slot]]
  if lack>0 and worn and i.wt==worn.wt and i.hand==worn.hand then out=out or {};out[slot]=lack end
 end
 return out
end
-- Every sheet of the character says at which level it fights (S.read): what is made from it, a trial or an outfit, fights there too.
function B.dress(b) b.at=B.on() and S.live.level or nil;if not b.at then b.lack,b.unlearned,b.shots,b.role=nil,nil,nil,nil end end
-- The creature in front of him: it parries, it blocks and it strikes back.
local function creature(level) return {level=level,armor=G.creature(level),front=true} end
local fight={}
-- A tank is judged where he holds the others' place: in a dungeon, two at once (Foe.lua, F.meets).
local function holds() return S.fought~=nil and S.fought.side=="hold" end
function B.settings()
 local level,role=S.live.level,holds()
 if fight.level~=level or fight.holds~=role then fight={level=level,holds=role,duration=LONG,durationVariation=AROUND,target=role and DeltaSimFoe.meets(level) or creature(level)} end
 fight.rates=DeltaSimDB.rates
 return fight
end
-- What few players do in front of one creature, read in the real fights of thirty-one Paladins from level 13 to level 55
-- (docs/AVANT-60.md): the Judgement of the Crusader first, three per cent more in twenty seconds, and a Consecration, a tenth of the
-- damage for a quarter of the mana. Each one with the spells that show it. usual: one that most have, Rend for a Warrior in Battle
-- Stance. Only a fight of his own can say that he goes without. Those of a Hunter are in his own file (HunterCombat.lua, D.solo).
-- What fights for him now: a Shaman or a Druid has two engines, one at a time (Stage.lua).
local function own() return S.class and S.class.combat or {} end
local habits=({PALADIN={noCrusader="crusader",noConsecration="ground"},WARRIOR={noRend="rend"}})[S.class and S.class.key] or own().solo or {}
local usual={noRend=true}
-- In a fight of his own he does what he did there: casts, by spell, in so many fights (Review.lua).
function B.played(p,casts,fights,pet)
 -- What only his class can read in them: how long the wand of a Mage was in his hand (MageCombat.lua), what a Hunter and his pet did.
 if own().played then return own().played(p,casts or {},fights or 1,pet or {}) end
 for key,word in pairs(habits) do
  local n=0
  for _,row in ipairs(ranks[word]) do n=n+(casts and casts[row[1]] or 0) end
  p.options[key]=n<.5*(fights or 1)
 end
end
-- taught: ranks that a question gives him (true) or takes from him (false), beside those that the client knows.
local function supposed(taught)
 local gone=unlearned()
 if not taught then return gone end
 local out={}
 for id in pairs(gone) do if taught[id]==nil then out[id]=true end end
 for id,has in pairs(taught) do if not has then out[id]="off" end end -- not even the rank that a talent gives (HunterCombat.lua)
 return out
end
-- The fight that the player chose is one of level 60: in its place, the one of his level.
DeltaSimStage.over(M,"build",function(build) return function(b,settings)
 -- Without a character in front of it, a sheet says by itself what it lacks and how it plays (tests/low_paladin.py).
 if not b.at or b.at>=60 or not S.live then return build(b,settings) end
 if settings==DeltaSimDB then settings=B.settings() end
 -- role: the spells of a Mage follow the page that he reads, not only his talents.
 b.lack,b.unlearned,b.shots,b.role=lacking(b),supposed(b.taught),carried(),S.roles.now and S.roles.now.key or nil
 local p=build(b,settings)
 -- A Consecration is for several: a tank meets two at once.
 for key in pairs(habits) do if p.options and p.options[key]==nil and not usual[key] and not (holds() and key=="noConsecration") then p.options[key]=true end end
 return p
end end)
-- The creature in front of him, for the fight that he really fights (Review.lua). The second value says that there was one: without it,
-- a creature of his level. An elite of a dungeon wears the armor of its level.
local function ask(f,...)
 if type(f)~="function" then return end
 local ok,v=pcall(f,...)
 if ok and plain(v) then return v end
end
function B.foe()
 local own=S.live.level
 local level=ask(UnitExists,"target") and not ask(UnitIsPlayer,"target") and ask(UnitCanAttack,"player","target")~=false and ask(UnitLevel,"target") or nil
 local met=type(level)=="number" and level>0
 level=met and math.min(63,level) or own
 local one=creature(level)
 if holds() and ask(IsInGroup) then local usual=DeltaSimFoe.meets(own);one.count,one.hard=usual.count,usual.hard end
 return one,met
end
-- A power that comes back in two minutes or more is not played (ManaEngine.lua, Abilities.lua, CasterProfiles.lua): what the piece says so
-- of itself. In minutes.
function B.rare(id)
 local mine=S.engine=="caster" and DeltaSimCasters.uses[id]
 local use=mine or (DeltaSimItems.items[id] or {}).onUse
 local cd=use and use.cd or 0
 return cd>=120 and math.floor(cd/60+.5) or nil
end
-- The same words as for a fight of level 60 (Modes.lua).
function B.context()
 local f=B.settings()
 return {key="beta",duration=f.duration,variation=f.durationVariation,level=f.target.level,armor=f.target.armor,targets=f.target.count or 1,warnings={},raidBuffs=false,raidDebuffs=false}
end

-- ---- the worth of each statistic, around what the character wears
local base,model,version,aside
-- What the hundreds of pieces of the goals and of the Workshop change, by place and by piece: their lists are read again each time that a few more
-- fights are over, and what separates a piece from the worn one stays the same. A kilobyte each, and never more than so many.
local FAR=1200
local parted={n=0}
local function around(sheet)
 if version==S.version and base==sheet then return model or nil end
 local p=M.build(sheet,DeltaSimDB)
 -- Below level 60 a stand-in build of 51 points is the character of nobody: no number is drawn from it.
 if p.error or sheet.needsTalents or sheet.fallback or S.live.unreadable then model=false
 else
  model=Q.model(p)
  -- What one point of attack power is worth to this character, or one of spell damage for who casts: the measure that stands between the
  -- two halves of a balance.
  local more=M.copy(p)
  local word=more.ap and "ap" or "sp"
  more[word]=more[word]+100
  if more.rap then more.rap=more.rap+100 end
  model.probe,model.casts=Q.read(model,more),word=="sp"
 end
 base,version=sheet,S.version
 aside=not (S.same(sheet.gear,S.live.gear) and S.same(sheet.ench,S.live.ench) and S.same(sheet.suffix,S.live.suffix))
 if parted.model~=model or not S.same(parted.worn,sheet) then parted={model=model,worn=M.copy(sheet),n=0} end
 return model or nil
end
-- The steps around what he wears, for who asks what one statistic is worth (Shares.lua).
function B.near() return B.on() and not B.answers() and around(L.baseline()) or nil end
-- Steps that this question needs better known than a list does: once more, before the pieces that wait for fights of their own.
local firm={}
function B.settle(steps) for _,s in ipairs(steps) do firm[s]=true end;B.wake() end
-- A point of weapon skill changes the profile of a sheet that stays the same, and what separates a piece from the worn one (Facts.lua).
function B.learnt() base,version,parted=nil,nil,{n=0} end
-- One exchange: {delta,margin,n}, n fights of its own or none for an estimate. Nil until something is known of it.
local known,order,waiting={},{},{}
local wake
local function sign(b)
 local out={}
 for _,slot in ipairs(M.slots) do out[#out+1]=(b.gear[slot] or 0)..":"..(b.ench[slot] or 0)..":"..(b.suffix[slot] or 0) end
 for _,hand in ipairs({"mh","oh"}) do local q=b.poisons and b.poisons[hand];out[#out+1]=q and q.kind..q.rank or "" end
 for slot=16,17 do out[#out+1]=b.stones and b.stones[slot] or "" end
 out[#out+1]=DeltaSimCharacter.TalentString(b.talents or {})
 local taught={}
 for id,has in pairs(b.taught or {}) do taught[#taught+1]=has and id or -id end
 table.sort(taught)
 for _,id in ipairs(taught) do out[#out+1]=id end
 return table.concat(out,",")
end
local function blur(margin,doubt,armed) return math.sqrt(margin^2+doubt^2+armed^2) end
-- The doubt above on what these statistics change. The damage of every spell and the damage of one school do the same work: 17 points of
-- Shadow for 14 of everything are three points more, and only the share of that school has a doubt of its own.
-- point: what one point of every spell is worth to who casts, nil for the others.
local function changed(terms,point)
 local size,spell,school=0,0,0
 for _,t in ipairs(terms) do
  local v,word=t.times*t.step.mean,t.step.name
  if word=="sp+" then
   spell=spell+v
   if holds() then school=school+MANY*math.abs(v) end
  elseif magic[word] then
   spell=spell+v
   if point then school=school+(SCHOOL[S.class.key] or OTHERS)[math.abs(t.step.mean)<ONLY*60*point and 1 or 2]*math.abs(v) end
  else size=size+math.abs(v) end
 end
 return math.sqrt((DOUBT*(size+math.abs(spell)))^2+school^2)
end
-- Three weapons do something that no engine plays, with a rate and a damage that the reference knows: their damage a second counts as
-- it is told on the page (Facts.lua), to half of itself.
local function silent(id) return id and S.facts.effect(id) and not DeltaSimItems.items[id] and S.facts.effect(id) or 0 end
B.guessed=silent
-- The damage a second of a weapon, as its tooltip tells it.
local function edge(id) local i=id and DeltaSimCatalog.items[id];return i and i.low and i.speed and (i.low+i.high)/2/i.speed or 0 end
-- What a long reading learned from these fights, so that it is not done again for others that change nothing of it (Goals.lua): B.asked holds the
-- steps of its answers while it asks, B.still says whether each of them stands as it was.
function B.ask() local m=B.on() and model;return {model=m,own=m and m.own.n or 0,turn=m and m.turn or 0,steps={}} end
local function unmoved(q,terms) for _,t in ipairs(terms) do if (t.step.turn or 0)>q.turn then return false end end return true end
function B.still(q)
 local m=B.on() and around(L.baseline())
 if not m or m~=q.model or (m.own.n or 0)~=q.own or not unmoved(q,m.probe) then return false end
 for s in pairs(q.steps) do if (s.turn or 0)>q.turn or s.n==0 then return false end end
 return true
end
-- near: the key of a piece that the player looks at or carries. The hundreds of the goals do with their estimate, and with the
-- weights of the class where no sum of steps can say.
-- before and after: the totals of both, that the comparison has already (Facts.lua). piece: what names the trial for who only reads it from afar.
local worth,whole={},{} -- two estimates written over
function B.tell(sheet,trial,slot,near,before,after,piece)
 if B.answers() then return after and B.answer() and B.sides[S.roles.now.side](sheet,trial,slot,before,after) or nil end
 if B.quiet==GetTime() or not B.on() or S.fought and S.fought~=S.roles.now then return end
 local m=around(sheet)
 if not m then return end
 local key=near and sign(trial)
 local far=not near and piece and parted
 local one=key and known[key] or far and far[slot] and far[slot][piece]
 if one and far then Q.again(one.terms) end
 if not one or one.model~=m then
  local p=M.build(trial,DeltaSimDB)
  if p.error then return end
  one={model=m,profile=p,item=near}
  one.terms,one.blind=Q.read(m,p)
  -- Another weapon, and not only an object in the other hand. Who shoots fights with his bow alone.
  for _,hand in ipairs(own().arms and own().arms(p) or {"mh","oh"}) do if not S.same(p[hand],m.ref[hand]) then one.armed=true end end
  if key then
   known[key]=one;order[#order+1]=key
   if #order>200 then known[table.remove(order,1)]=nil end
  elseif far and far.n<FAR then
   one.profile=nil
   far[slot]=far[slot] or {};far[slot][piece],far.n=one,far.n+1
  end
 end
 if B.asked then for _,t in ipairs(one.terms) do B.asked.steps[t.step]=true end end
 local dps,out=Q.dps(m),nil
 local armed=one.armed and ARMED*dps or 0
 local unit,sum=Q.value(m,m.probe,nil,worth),not one.blind and Q.value(m,one.terms,nil,whole) or nil
 if not unit or not sum and not one.blind then wake()
 elseif not one.n then out=sum and {delta=sum.delta,margin=blur(sum.margin,changed(one.terms,m.casts and unit.delta/100),armed),n=0} or nil
 else
  -- The sum of its statistics and its own fights: each counts for what it knows.
  local delta,margin,doubt=one.delta,one.margin,DOUBT*math.abs(one.delta)
  if sum and sum.margin>0 and margin>0 then
   local a,b=1/margin^2,1/sum.margin^2
   delta,margin,doubt=(a*delta+b*sum.delta)/(a+b),1/math.sqrt(a+b),math.max(doubt,changed(one.terms,m.casts and unit.delta/100))
  end
  out={delta=delta,margin=blur(margin,doubt,armed),n=one.n}
 end
 -- Its own fights, for what no sum can say and for what is too close to call.
 if near then
  local more
  if one.n then
   if math.abs(out.delta)<1.5*out.margin and one.margin>.004*dps then for _,n in ipairs(TRIES) do if n>one.n then more=n;break end end end
  elseif one.blind or out and one.armed and (math.abs(out.delta)<1.5*out.margin or out.margin>.015*dps) then more=TRIES[1] end
  if more and one.want~=more then one.want=more;waiting[#waiting+1]=one end
  if more then wake() end
 end
 if not out or dps<=0 then return end
 local more=silent(trial.gear[slot])-silent(sheet.gear[slot])
 out.delta,out.margin=out.delta+more,out.margin+.5*math.abs(more)
 -- Who casts and spares his mana strikes in between: from never to as often as the real ones do.
 local blows=own().blows and own().blows(S.live.level) or 0
 if blows>0 then
  local swings=.5*blows*(edge(trial.gear[16])-edge(sheet.gear[16]))
  out.delta,out.margin=out.delta+swings,out.margin+math.abs(swings)
 end
 out.key,out.slot,out.dps,out.rate="fights",slot,dps,S.path.rate(unit.delta/100)
 if aside then S.shares.aside[out]=true end
 -- A tank who asked for his damage reads what it costs him to hold (Verdict.lua, V.measures).
 if holds() and after then
  local one=DeltaSimFoe.outlasts(sheet,trial,slot,before,after)
  out.holds,out.beside=one,one and {{word="hold",delta=one.delta,margin=math.max(one.margin,one.torn or 0),share=one.delta}}
 end
 return out
end
-- What the worn equipment does in this fight, from the fights that measured the rest: {dps,n}.
function B.total() local m=B.on() and around(L.baseline());return m and (m.own.n or 0)>0 and Q.dps(m) or nil,m and m.own.n or 0 end

-- ---- the work, a few milliseconds a frame while nobody else holds the engine (Auto.lua, Worth.lua)
local running
local function rest() running,B.holding,B.awake=nil,nil,nil;worker:SetScript("OnUpdate",nil) end
function B.preempt() running,B.holding=nil,nil end
local function held(other) return other and other.holding end
local function next()
 -- What an answer waits for goes first, the last question before the others.
 local m=model
 if not m then return end
 local step,n=Q.next(m,FIRST,MOST,.02*math.max(1,Q.dps(m)))
 if step and step.n<FIRST then return {step=step,n=n} end
 local brief=combat()
 for s in pairs(brief and {} or firm) do firm[s]=nil;if m.steps[s.name]==s and s.n<MOST then return {step=s,n=MOST} end end
 while #waiting>0 do
  local one=table.remove(waiting)
  if one.model==m and one.want and (one.n or 0)<one.want then return {one=one,n=one.want} end
 end
 if step and not brief then return {step=step,n=n} end
end
local function play(job)
 local m=model
 if job.step then
  Q.measure(m,job.step,job.n,function(jobs,n,kept)
   local advance=S.makeSeries(jobs,n,nil,nil,nil,nil,kept)
   while true do
    local ok,res=advance(job.budget)
    if not ok then error(res,0) end
    if res then return end
    coroutine.yield()
   end
  end)
 else
  local one=job.one
  one.acc=one.acc or {}
  local jobs,kept={one.profile},{one.acc}
  if (m.own.n or 0)<job.n then jobs[2],kept[2]=m.play,m.own end
  local advance=S.makeSeries(jobs,job.n,nil,nil,nil,nil,kept)
  while true do
   local ok,res=advance(job.budget)
   if not ok then error(res,0) end
   if res then break end
   coroutine.yield()
  end
  one.delta,one.margin=S.pairedDiff(m.own.samples,one.acc.samples,job.n)
  one.n=job.n
 end
end
local told=0
-- Changes with the worth of the statistics: every answer made before is read again (Auto.lua, Goals.lua).
B.stamp=0
-- Counts the fights that are over: a list that was read between two of them would read the same again (RoomPieces.lua).
B.turns=0
-- An oil, a poison, two weapons to swap, the piece to look for: nobody else draws the open window when their fights are over. Not at each
-- one of them, a drawing takes a frame.
local fresh,drawn=nil,0
local function show(last)
 if not fresh or not last and math.abs(clock()-drawn)<400 then return end
 fresh,drawn=nil,clock()
 if S.frame and S.frame:IsShown() then S.Draw() end
 if S.reminders then S.reminders.update() end -- the card of a level tells the same numbers
end
local function tick()
 if hushed() or not B.on() or not S.supported() then rest();return end
 if not S.live or S.stale then rest();return end
 if S.engaged() or S.planner.running or held(S.goals) or held(S.bench) or held(S.worth) or S.fight and S.fight.holds() or not S.auto.idle() then running,B.holding=nil,nil;return end
 -- Another calculation played between two frames: the series that it cut starts again from the fights that it kept.
 if running and running.turn~=S.turn then running=nil end
 if not running then
  local job=next()
  if told>0 and not (job and job.step) then told=0;B.stamp=B.stamp+1;S.loot.invalidate();if S.reminders then S.reminders.update() end end
  if not job then rest();show(true);return end
  running={job=job,co=coroutine.create(play)};B.holding=true
 end
 running.job.budget=S.auto.pace()
 local ok,why=coroutine.resume(running.co,running.job)
 if not ok then B.lastError=tostring(why);rest();return end
 running.turn=S.turn
 if coroutine.status(running.co)=="dead" then
  local job=running.job
  running,B.holding=nil,nil
  B.turns=B.turns+1
  if job.step then told=told+1 else S.auto.renew(job.one.item);fresh=true;show() end
 end
end
wake=function()
 if hushed() or not B.on() then return end
 if not B.awake then B.awake=true;worker:SetScript("OnUpdate",tick) end
end
B.wake=function() wake() end
function B.set(on)
 DeltaSimDB.beta=on and true or false
 known,order,waiting,base,model={},{},{},nil,nil
 rest()
 if S.live and not S.read() then return end
 -- What the open window shows is another number now.
 if S.frame and S.frame:IsShown() then S.total() end
 if S.worth then S.worth.wake() end
end
-- A rank that he has just learned, or taught to his pet: the estimate and the advice are those of before. The client says that a book changed many
-- times in a row, and the one of a pet that comes back may be empty for a moment: it is read a second later, and not while he waits for a simulation.
local due
local function heard()
 if not missing or not S.live or S.stale or combat() then return end
 local before=missing
 missing=nil
 if S.same(before,unlearned()) then return end
 S.changed()
 if S.frame and S.frame:IsShown() then S.Draw();S.total() end
end
local function soon()
 if due then return end
 due=true
 local function read() due=nil;if S.busy then soon() else heard() end end
 if C_Timer and C_Timer.After then C_Timer.After(1,read) else due=nil;heard() end
end
for _,event in ipairs({"PLAYER_REGEN_ENABLED","PLAYER_REGEN_DISABLED"}) do worker:RegisterEvent(event) end
for _,event in ipairs({"LEARNED_SPELL_IN_SKILL_LINE","SPELLS_CHANGED"}) do pcall(worker.RegisterEvent,worker,event) end
worker:SetScript("OnEvent",function(_,event)
 if event=="PLAYER_REGEN_DISABLED" then rest()
 elseif DeltaSimDB then
  soon()
  if event=="PLAYER_REGEN_ENABLED" then wake() end
 end
end)
