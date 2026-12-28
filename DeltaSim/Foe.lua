-- The blows of who strikes the character: how often, how hard, and what becomes of each one. The same rules for a Warrior who
-- fights alone in front of a creature and for the three tanks (docs/CLASSES.md, « Les coups du boss »). File names in the comments
-- are those of the reference, github.com/wowsims/forever.
--
-- F.sheet(p,own) reads the statistics of a profile once, before the fights. own is what the class adds, in points of a hundred unless said:
--   dodge, parry, block   talents and base chances. No parry: he cannot (a Bear). No block: he has no shield in hand
--   def                   points of defense that a talent gives
--   taken                 what multiplies all that he takes (Defensive Stance, a talent), 1 without it
--   value                 what multiplies the block value (a talent), 1 without it
--   life                  his health. With it the fight measures what he takes; without it (a Warrior who levels) it only plays the blows
--   might                 what multiplies the Strength of a bonus over the one of everybody (a talent), 1 without it
--   hide, tough, skin     a form: what multiplies the armor of the pieces, not that of Agility; the armor of a point of defense; armor of its own
-- F.brings(p)         before level 60, what the class adds (own), from the file of each tank. raised: what his techniques add to his shield, 1 for
--   all blows. hearty: what multiplies his Stamina. grown: the health of a form
-- F.outlasts(...)     before level 60, how much longer another outfit holds, without a fight. Beta.lua asks it
-- F.fight(x,f) plays them. f is what the engine of the class lends: roll(name), schedule(at,fn,data), now(), crowd and targets(at),
-- busy(), moved() after an event changed its time, and met(what,raw,whole,j), called for each blow that the engine has something to do with:
--   "dodge", "parry"      he avoided it
--   "block"               his shield took a part of it. whole: all of it, then nothing hurts
--   "hit", "crit", "crush"
-- missed(), for a class that counts those that miss too
--   raw                   what the blow deals before his armor: that is what gives rage
--   j                     which one of them strikes, 1 being the one that he fights
-- It gives back:
--   start()               each one begins at its own point of its swing. To call at the start of every fight
--   parried(j)            the foe j, the first one without it, parried a blow of the character: his next one comes sooner
--   apply(stats,k)        a bonus begins (k=1) or ends (k=-1), in the words of the statistics of a piece
--   weaken(j,seconds)     the shout of the class lies on the foe j (own.weakens: the attack power that it takes)
--   slow(j,seconds)       his blows are slower (own.slows: 1.2 for a fifth)
--   shield(points,times)  so many more points of blocking while a technique lasts, 0 at its end. times: what multiplies the block value meanwhile
--   eased(part,seconds)   he takes this part of everything for a while (Iron Creed), 1 being the whole
--   use(def,luck,broken)  what a piece does for whoever is struck (FoePieces.lua, rows of the kind "guard"): a bubble, a slower foe, a
--                         bonus that so many blows use up. luck, from 0 to 1, sizes the bubble; broken is called when a blow empties it.
--                         def.under: how deep a bubble of the class waits below those of his pieces
--   value()               what the shield takes from a blow, now
--   taken()               what he took since the start: see "expected" below
-- F.clock(at,move,now) makes schedule() and moved() from the clock of the engines whose appointments have a key (ManaEngine.lua).
-- F.arm(c,x) reads those pieces once the engine has listed what is worn (Engine.lua, resolveItems, given F). c.hears.struck and
-- c.hears.blocked are then the lists to roll when a blow lands and when the shield takes one. It gives back what they multiply his threat by.
-- F.judge(c,aim,life) says what the fights of a tank are worth, for E.Run (Engine.lua). The engine of the class writes, for each fight:
--   c.menace              what multiplies the threat of his damage (his stance, his talents, F.arm)
--   c.loud                the threat of the fight that is not the damage of c.log, less that of c.lent(): the blows of a creature that
--                         a piece calls are no threat of his
--   c.taken               what he took, F.fight's taken()
-- F.outfit(sets), F.dressed(p), F.set(p,word) and F.step(id,n) are what the sets of the class give to whoever is struck (F.sets, F.setUnread).
-- F.on() says whether a tank is in place, F.join(D,held) gives the class what the windows ask of a tank: his aims, his preparation, what his
-- pieces and his sets do for him.
local class=DeltaSimClasses.active
if not class or not (class.key=="WARRIOR" or class.key=="PALADIN" or class.key=="DRUID") then return end
local E,G=DeltaSimEngine,DeltaSimGrowth
local min,max,floor,huge=math.min,math.max,math.floor,math.huge
local snap=E.snap
local F={}
DeltaSimFoe=F
-- The boss of the reference that only strikes (encounters/default_ai.go, "Default/Raid Target", with the melee of its raid, 1.05): what
-- it deals before any armor, how far apart two blows are, its attack power and what a point of it adds. It also has Onyxia and
-- Umbrinoth, who cast: half of what Umbrinoth takes from a tank are spells, and they rank his pieces nearly the same (docs/CLASSES.md).
local BOSS={every=3,base=4843*1.05,spread=.116,ap=321.4*1.05,each=.00143/1.05}
-- What a blow that he receives gives him: so much rage for each point that it deals before his armor, by the level of who strikes
-- (rage.go). His own armor, his health and his level play no part. The logs of leveling Warriors say the same (docs/AVANT-60.md).
local assumed={{38,.218},{42,.239},{44,.31},{46,.36},{47,.377},{50,.38},{55,.381},{59,.38},{63,.40}}
local function anger(level)
 local taken=assumed[#assumed][2]
 if level<=assumed[1][1] then taken=assumed[1][2]
 else for i=2,#assumed do
  local a,b=assumed[i-1],assumed[i]
  if level<=b[1] then taken=a[2]+(b[2]-a[2])*(level-a[1])/(b[1]-a[1]);break end
 end end
 return 2.5*(1-taken)/(.0091107836*level*level+3.225598133*level+4.2652911)
end
-- The armor of a buff or of a drink, which nothing multiplies (ArmorNoMods). The catalogue does not hold it: only a tank reads it.
-- stoneskin: what the totem takes from a blow before the armor.
F.firm={buffs={markOfTheWild=385,devotionAura=735},
 consumes={[1177]=50,[5997]=50,[3389]=150,[8951]=250,[13445]=450,[250329]=500,[286152]=150,[3013]=60,[1478]=120,[4421]=180,[10305]=240}}
F.stoneskin=30
-- What a drink of the moment gives of it, for two minutes and a minute and a half.
F.potions={[13455]=2000,[4623]=1000}
-- And the one drink that answers a blow: whoever strikes him takes eight more from every physical hit (consumables_gift_of_arthas.go).
F.brew={id=9088,row={spell=11374,label="Gift of Arthas",hears="struck",chance=.3,icd=3,kind="taken",amount=8,stacks=1,dur=180,threat=90}}
-- What a group puts on the boss, or on him, for him to live longer: the raid of the page of the reference (spec.ts). weakness and
-- vindication take from the blow, shout too, that of a Warrior beside a Paladin; swarm from its chance to land. inspired: how often a
-- healer has quickened his armor by a quarter (buffs/inspiration.go, InspirationUptime).
F.group={exposeArmor=true,curseOfRecklessness=true,faerieFire=true,insectSwarm=true,curseOfWeakness=true,vindication=true,inspired=.53}
if class.key=="PALADIN" then F.group={exposeArmor=true,sunder=true,curseOfElements=true,giftOfArthas=true,curseOfRecklessness=true,faerieFire=true,insectSwarm=true,shout=true,inspired=.53}
elseif class.key=="DRUID" then F.group={exposeArmor=true,sunder=true,vindication=true,inspired=.53} end
local EASES={"insectSwarm","curseOfWeakness","vindication","shout","inspired"}
-- A group that takes armor from the boss weakens his blows too, and heals: the player ticks the first ones (RoomPrep.lua), the others
-- come with them. An answer that is already there stands.
function F.helped(target)
 if target.front or not (target.sunder or target.exposeArmor or target.curseOfRecklessness or target.faerieFire) then return end
 for _,word in ipairs(EASES) do if target[word]==nil then target[word]=F.group[word] end end
end
local WEAKNESS,VINDICATION,SHOUT,SWARM=37,204,205,.02

-- ---- what a fight of a tank is worth
-- What a piece is judged on: the choice of the player. Without one, how long he holds, and his damage alone in front of a creature that
-- does not kill him. measure: the word of it when it is not his damage, for the unit and the sentences (Roles.lua).
F.aims={"hold","threat","damage"}
-- What a piece changes to how he holds, before what it changes to his blows, as the statistics of a role are told (Insights.lua).
local function worn(word,by,plain)
 return function(p) local s=p.stats or {};return (s[word] or 0)/(by or 1)+(plain and s[plain] or 0) end
end
-- What Strength and Agility bring is told by their own line, as on the piece: not a second time in power, critical and armor.
local function own(word,from,by,step) return function(p) return math.floor(((p[word] or 0)-(p[from] or 0)*(by or p.perAgility or .05))/step+.5)*step end end
F.lines={{"maxHealth","cell.hp"},{worn("armorValue"),"fact.armorValue"},{worn("def"),"cell.def"},{worn("dodge",12,"dodgep"),"cell.dodge",true},
 {worn("parry",15,"parryp"),"cell.parry",true},{worn("block",5,"blockp"),"cell.block",true},{worn("blockv"),"cell.blockv"},
 {own("ap","strength",2,1),"power"},{"agility","agi"},{"strength","str"},{"hit","hit",true},{own("crit","agility",nil,.1),"crit",true},{"expertise","er",true}}
function F.aim(target)
 local chosen=DeltaSim.state and DeltaSim.state.aim
 return chosen or (target or DeltaSimDB.target).front and "damage" or "hold"
end
function F.measure()
 local now=DeltaSim.roles.now
 local aim=now and now.side=="hold" and F.aim()
 return aim and aim~="damage" and aim or nil
end
-- Past so many seconds without a healer nothing threatens him, and a share of that time would say nothing: he holds that long, whatever
-- he wears (Verdict.lua says it). A creature met alone does not even wear out a tank of level 60.
F.SAFE=600
-- How long he would hold without a healer: his life over what he takes in a second, on average, less what his pieces give back to him in
-- that second (health every five seconds). Never the average of the fights one by
-- one: a lucky one, where nothing lands, would last for ever. Each keeps its part of the answer, which is a straight line around that
-- average, so that their mean is the number and two outfits are compared fight by fight.
local function holds(life,taken,mend,out,n)
 local all=0
 for i=1,n do all=all+taken[i] end
 local mean=all/n-mend
 if mean*F.SAFE<=life then for i=1,n do out[i]=F.SAFE end return end
 local lasts=life/mean
 for i=1,n do out[i]=lasts*(2-(taken[i]-mend)/mean) end
end
-- A spell of a piece whose threat is not its damage: the share of it that counts, and what it adds on each of so many foes.
F.odd={[21992]={share=.5,adds=63,most=5}} -- Thunderfury (sim/common/classic/items_weapons.go)
function F.judge(c,aim,life)
 -- Below level 60 a fight only says his damage: the threat of those ranks was not checked, and how long he holds needs no fight (F.outlasts).
 if (c.profile.level or 60)<60 then c.called,c.lent={},function() return 0 end;return end
 -- In the order they were called: a sum taken in another one differs by its last digit.
 local beside,order={},{}
 local called=setmetatable({},{__newindex=function(t,r,share) order[#order+1]=r;rawset(t,r,share) end})
 c.beside,c.called=beside,called
 function c.lent() local all=0;for _,r in ipairs(order) do all=all+called[r]*r.dmg end;return all end
 function c.worth(sum,d)
  local threat,damage=(sum*c.menace+c.loud)/d,sum/d
  beside.taken=c.taken/d
  if aim~="threat" then beside.threat=threat end
  if aim~="damage" then beside.damage=damage end
  return aim=="threat" and threat or damage
 end
 function c.settle(samples,aside,n)
  local mine=aim=="hold"
  if not mine then aside.hold=aside.hold or {} end
  holds(life,aside.taken,c.creature.mend,mine and samples or aside.hold,n)
  return mine
 end
end

-- A form multiplies the armor of the pieces, not what their set gives beside it (character.go, ApplyEquipScaling).
local function granted(p)
 local sum=0
 for id,steps in pairs(DeltaSimCatalog.setGives) do for n,gives in pairs(steps) do if ((p.sets or {})[id] or 0)>=n then sum=sum+(gives.armorValue or 0) end end end
 return sum
end
-- A point of defense adds a twenty-fifth of a point to each way out, a Night Elf dodges one blow in a hundred more (target.go,
-- spell_outcome.go). A creature strikes every two seconds for what Growth.lua says, a fifth more or less.
-- What it reads there and that the fights of the others leave aside, with the step that measures each one (Estimate.lua).
F.reads={maxHealth=500,strength=40,agility=40}
F.reads.stats={armorValue=500,def=10,dodge=12,dodgep=1,parry=15,parryp=1,block=10,blockp=2,blockv=30,hp5=20}
-- Before level 60 these fights only say his damage: his health, his armor and what mends him change nothing of it.
local strikes={maxHealth=false,strength=40,agility=40,stats={}}
for word,by in pairs(F.reads.stats) do if word~="armorValue" and word~="hp5" then strikes.stats[word]=by end end
function F.read() return DeltaSim.live and (DeltaSim.live.level or 60)<60 and strikes or F.reads end
function F.sheet(p,own)
 local s,tgt=p.stats or {},p.target or {}
 local level=tgt.level or 63
 local gap=min(3,level-(p.level or 60))
 local def,less=(s.def or 0)+(own.def or 0),.2*gap
 local whole,agi=floor(def)*.04,p.agility or 0
 local boss=not tgt.front
 local x={boss=boss,rage=anger(level),def=def,perAgility=p.perAgility or .05,primary=p.primaryMult or 1,might=(p.primaryMult or 1)*(own.might or 1),taken=own.taken or 1,times=own.value or 1,
  weakens=own.weakens,slows=own.slows,hide=own.hide or 1,tough=own.tough or 0,
  missPlain=5-less,critPlain=({[0]=5,5.2,5.4,5.6})[max(0,gap)],parries=own.parry~=nil,shield=own.block~=nil,
  miss=max(0,5-less+whole)/100,dodge=max(0,agi*(p.perAgility or .05)-less+(own.dodge or 0)+(s.dodge or 0)/12+(s.dodgep or 0)+(p.race=="NightElf" and 1 or 0)+.04*def)/100,
  parry=own.parry and max(0,5-less+own.parry+(s.parry or 0)/15+(s.parryp or 0)+.04*def)/100 or 0,
  block=own.block and max(0,5-less+own.block+(s.block or 0)/5+(s.blockp or 0)+.04*def)/100 or 0,
  crit=max(0,({[0]=5,5.2,5.4,5.6})[max(0,gap)]-whole)/100,crush=gap>=3 and .15 or 0}
 -- His armor, by who strikes. firm: the part that Inspiration leaves alone.
 local plain=own.hide and p.sets and granted(p) or 0
 x.worn,x.constant,x.firm=((s.armorValue or 0)-plain)*x.hide+plain+def*x.tough+(own.skin or 0)+2*agi,G.armor(level),0
 local part=DeltaSimProfiles.part
 for word,n in pairs(F.firm.buffs) do if (p.buffs or {})[word] then x.firm=x.firm+part(p,word,"firm",n) end end
 for id,n in pairs(F.firm.consumes) do if (p.consumes or {})[id] then x.firm=x.firm+n end end
 local tenth=DeltaSimProfiles.times(p,tgt).armor -- the fortune of Sayge multiplies all of it
 if tenth~=1 then x.worn,x.firm=x.worn*tenth,x.firm*tenth end
 x.strength,x.blockValue=p.strength or 0,s.blockv or 0
 if boss then
  if tgt.insectSwarm then x.swarm=100*SWARM;x.miss=x.miss+SWARM end
  local flat=-(tgt.curseOfWeakness and WEAKNESS or 0)-((p.buffs or {}).stoneskinTotem and part(p,"stoneskinTotem","skin",F.stoneskin) or 0)
  -- Only the strongest of what takes attack power counts.
  local function low(gone) return BOSS.base*(1+max(0,BOSS.ap-gone)*BOSS.each)+flat end
  local others=tgt.shout and SHOUT or tgt.vindication and VINDICATION or 0
  x.every,x.low,x.weak,x.span=BOSS.every,low(others),low(max(others,own.weakens or 0)),BOSS.base*BOSS.spread
 else
  local mean=2*G.blows(level)*(tgt.hard or 1) -- hard: an elite of a dungeon (F.crowd)
  x.every,x.low,x.weak,x.span=2,.8*mean,.8*mean,.4*mean
 end
 x.inspired=boss and tgt.inspired or 0
 x.life,x.mend=own.life,(s.hp5 or 0)/5
 -- A blow that his shield stops whole gives nothing: what is left of it after his armor against what the shield takes away.
 x.stops=x.shield and floor(max(0,.05*x.strength-1)+x.blockValue*x.times)*(x.worn+x.constant)/x.constant or 0
 return x
end
-- What a blow takes on average, as he stands when it leaves: every way that the one roll can go, with its chance. First how often his
-- shield takes a part of it, then what is left for the others, a critical strike counted twice and a crushing blow for one and a half.
local function chances(miss,dodge,parry,block,crit,crush)
 local left=1-miss
 left=left-min(left,dodge);left=left-min(left,parry)
 local blocked=min(left,block)
 left=left-blocked
 local critical=min(left,crit)
 left=left-critical
 local crushing=min(left,crush)
 left=left-crushing
 return blocked,2*critical+1.5*crushing+left
end
-- let: what his armor lets through. value: what the shield takes, some of the smallest blows may be stopped whole.
local function average(blocked,whole,let,value,low,span)
 local a,b=let*low-value,let*(low+span)-value
 local passed=a>=0 and (a+b)/2 or b>0 and b*b/(2*(b-a)) or 0
 return blocked*passed+whole*let*(low+span/2)
end
local function through(armor,constant) return max(.25,1-armor/(armor+constant)) end -- no armor stops more than three quarters
local function shielded(strength,value) return floor(max(0,.05*strength-1)+value) end

-- ---- before level 60: how long he would hold without a healer, worked out without a fight (docs/AVANT-60.md, « Les trois tanks »).
-- What strikes a tank in the dungeons of his level was read in 110 of them: creatures three levels under him, whose blow is one and a
-- half times that of the table, more than twice once they are level 40 themselves, and spells, a sixth of what he takes, that no armor stops. What nobody
-- knows of the next fight is asked again one thing at a time. A row: the levels between the creature and him, how hard it strikes
-- beside the usual one (false: a creature of the table), the share of the spells, what is left of his dodges and of his parries, then of
-- what his shield does more often with his techniques than without them (raised, in F.brings of each class).
local HARD,USUAL={1.5,2.3},{-3,1,.17,1,1}
local OTHERWISE={{1,{-6,1}},{2,{false,1.2}},{3,{.05,.3}},{4,{.8}},{5,{.5,1.6}}}
-- What strikes who levels alone: a creature about his level, which is no elite and rarely casts.
local ALONE={1,false,.05,1,1}
-- He pulls two of them at once. Life every five seconds is a share of what they take together.
local CROWD=2
-- How many times the blow of the table an elite of this level strikes.
local function strong(level) return HARD[level<40 and 1 or 2] end
-- The same two elites, for a tank who asks what he deals (Beta.lua).
function F.meets(level)
 level=level+USUAL[1]
 return {level=level,armor=G.creature(level),front=true,count=CROWD,hard=strong(level)}
end
local function outfit(total,b)
 local level,t=DeltaSim.live.level,total.stats
 local bare=G.bare(b.race,level)
 local p={stats=t,level=level,race=b.race,talents=b.talents,equipment=b.gear,perAgility=G.agility(level),agility=bare.agi+(t.agi or 0),strength=bare.str+(t.str or 0),target={level=level+USUAL[1],front=true}}
 local own=F.brings(p)
 local tall=b.race=="Tauren" and 1.05 or 1
 p.strength=floor(p.strength*(own.might or 1))
 local x=F.sheet(p,own)
 x.level,x.raised,x.mend,x.point=level,own.raised or 0,(t.hp5 or 0)/5,15*(own.hearty or 1)*tall
 x.life=(bare.hp+20+(floor((bare.sta+(t.sta or 0))*(own.hearty or 1)+1e-8)-20)*15+(t.hp or 0)+(own.grown or 0))*tall
 x.value=x.shield and shielded(x.strength,x.blockValue*x.times) or 0
 return x
end
-- What one creature of this row takes from him in a second, without its spells. A level more takes a fifth of a point from each way out,
-- as in F.sheet, and its critical strikes come more often above his own level only.
local function takes(x,row)
 local level,less=x.level+row[1],.002*(row[1]-USUAL[1])
 local blow=(row[2] and strong(level)*row[2] or 1)*2*G.blows(level)
 local blocked,whole=chances(x.miss-less,(x.dodge-less)*row[4],x.parries and max(0,x.parry-less)*row[4] or 0,x.shield and max(0,x.block-less+x.raised*row[5]) or 0,x.crit+.002*max(0,row[1]),0)
 return average(blocked,whole,through(x.worn,G.armor(level))*x.taken,x.value,.8*blow,.4*blow)/x.every
end
-- How much longer he holds with the other outfit, in points of a hundred. healed: the part of what he takes today that a healer gives back.
local function longer(old,new,row,healed)
 local a,b=takes(old,row),takes(new,row)
 local spells=row[3]/(1-row[3])*a
 local back=(healed or 0)*(a+spells)*CROWD
 return 100*(new.life*((a+spells)*CROWD-old.mend-back)/(old.life*max(1e-6,(b+spells)*CROWD-new.mend-back))-1)
end
local worn
-- One exchange, in the form of B.tell (Beta.lua). side: what it says takes the place of the weights of all that holds. torn: a healer
-- who gives back half of what he takes would turn the answer round, by so much.
function F.outlasts(sheet,trial,slot,before,after)
 if sheet.needsTalents or sheet.fallback or DeltaSim.live.unreadable then return end
 if not worn or worn.of~=before or worn.level~=DeltaSim.live.level then worn=outfit(before,sheet);worn.of,worn.level=before,DeltaSim.live.level end
 local new=outfit(after,trial)
 local delta=longer(worn,new,USUAL)
 local row,open={},0
 for _,other in ipairs(OTHERWISE) do
  local most=0
  for j=1,5 do row[j]=USUAL[j] end
  for _,v in ipairs(other[2]) do row[other[1]]=v;most=max(most,math.abs(longer(worn,new,row)-delta)) end
  open=open+most^2
 end
 local healed=longer(worn,new,USUAL,.5)
 return {key="fights",side="hold",slot=slot,delta=delta,margin=max(math.sqrt(open),math.abs(longer(worn,new,ALONE)-delta)),dps=100,n=0,
  torn=healed*delta<0 and math.abs(healed-delta) or nil,rate=DeltaSim.path.rate(100*worn.point/worn.life,"sta")}
end
-- An event keeps its own time, that the blows of the boss change; the clock of those engines reads it again after each change.
function F.clock(at,move,now)
 local events={}
 local function schedule(when,run,data)
  local ev={t=when,data=data}
  local function play()
   ev.t=huge;run(ev)
   if ev.t<huge then at(ev,max(ev.t,now()+1e-9),play) end
  end
  at(ev,when,play);events[#events+1]=ev
  return ev
 end
 return schedule,function() for i=1,#events do move(events[i],events[i].t) end end,function() for i=#events,1,-1 do events[i]=nil end end
end
-- What is left of a swing after a parry: four tenths of a whole one less, never under two tenths (attack.go, applyParryHaste).
F.sooner=G.sooner

function F.arm(c,x)
 local threat=1
 for _,list in ipairs(c.hears and {c.hears.struck,c.hears.blocked} or {}) do for _,l in ipairs(list) do
  if l.pr.def.foePpm then l.chance=l.pr.def.foePpm*x.every/60 end -- by the speed of who strikes
 end end
 for _,id in pairs(c.profile.equipment or {}) do threat=threat*(1+((F.pieces[id] or {}).threat or 0)/100) end
 for _,id in pairs(c.profile.enchants or {}) do threat=threat*(1+((F.enchants[id] or {}).threat or 0)/100) end
 return threat
end
-- What the sets of a class give to whoever is struck. Those who strike never read it: their tables leave it out.
local GIVES={"def","armorValue","blockp","hp5"}
function F.outfit(sets)
 local copy,given=DeltaSimProfiles.copy,DeltaSimCatalog.setGives
 local whole=copy(sets)
 -- A class whose table only holds a few sets reads the others where nothing fights: tools/tank_effects.py knows every step of them.
 for id,steps in pairs(given) do if not whole[id] then whole[id]=copy(steps) end end
 for id,steps in pairs(F.setStats) do for n,stats in pairs(steps) do whole[id][n]=stats end end
 for id,steps in pairs(whole) do for n,stats in pairs(given[id] or {}) do
  for _,word in ipairs(GIVES) do if stats[word] then steps[n]=steps[n] or {};steps[n][word]=stats[word] end end
 end end
 for id,steps in pairs(F.sets) do for n in pairs(steps) do if whole[id] then whole[id][n]=whole[id][n] or {} end end end -- the steps that change a technique
 return whole
end
-- The bonuses that no fight counts, and that a tank would want: each one is said.
function F.dressed(p)
 local T,names=DeltaSim.text,DeltaSimCatalog.setNames
 for id,steps in pairs(F.setUnread) do for _,n in ipairs(steps) do
  if ((p.sets or {})[id] or 0)>=n then p.warnings[#p.warnings+1]=T("warn.about",names[id] or T("warn.anySet"),T("unread."..id.."."..n)) end
 end end
end
-- In words, what a number of pieces gives to a tank and to nobody else. Nil when it is nothing, or only statistics.
function F.step(id,n)
 local T=DeltaSim.text
 -- The Darksoul gives its bonus to a blacksmith alone (item_sets_auto_gen.go). Whoever wears it is taken for one, and told.
 if id==444 and n==3 then return T("bonus.444.3") end
 local one=F.setProcs[id]==true and DeltaSimItems.sets[id].bonuses[n]
 if one and one.procs[1].kind~="energy" then return T("bonus."..id.."."..n) end
 for _,word in ipairs({"sets","setStats","setVersus","setProcs"}) do
  local steps=F[word][id]
  if type(steps)=="table" and steps[n] then return T("bonus."..id.."."..n) end
 end
 for _,k in ipairs(F.setUnread[id] or {}) do if k==n then return T("unread."..id.."."..n) end end
end
-- A creature that a piece calls strikes beside him, and the reference lets the boss parry it: the next blow comes sooner (sim/core/pet.go).
-- Nobody has seen it in game, and it decides how long he holds: it is said.
function F.called(id)
 local x=DeltaSimItems.items[id]
 return x and (x.onUse and x.onUse.custom=="guardian" or x.procs and x.procs[1] and x.procs[1].kind=="whelp") or false
end
function F.calls(p)
 local T=DeltaSim.text
 for _,id in pairs(p.equipment or {}) do
  if F.called(id) then p.warnings[#p.warnings+1]=T("warn.about",DeltaSimCatalog.items[id].name,T("warn.creature")) end
 end
end
-- ---- what a class exposes once a tank of it fights (docs/CLASSES.md). Below level 60 he fights for his damage alone, when he chose it
-- (Roles.lua, R.early): S.fought is then his role.
function F.on()
 local S=DeltaSim
 local now=S.roles and S.roles.now
 return now~=nil and now.side=="hold" and (not S.live or (S.live.level or 60)>=60 or S.fought==now)
end
-- held: what the page of the reference drinks for a tank of this class, and what his group gives him. To call once the tables of the class are read.
function F.join(D,held)
 local M,S,db,I=DeltaSimProfiles,DeltaSim,DeltaSimCatalog,DeltaSimItems
 local info=DeltaSimEffectInfo
 local usual={M.food,M.raid}
 D.aims,D.aim,D.measure,D.holds=F.aims,F.aim,F.measure,F.lines
 -- What his sets give to whoever is struck is read by a tank alone (ManaProfiles.lua, Ideal.lua).
 local guarded=F.outfit(db.sets)
 function D.outfits() return F.on() and guarded or db.sets end
 -- Another role is in place. A preparation that nobody touched becomes the one of this role.
 function D.turn()
  local new=F.on() and held or usual
  if M.food==new[1] then return end
  local old={M.food,M.raid}
  M.food,M.raid=new[1],new[2]
  local b=S.state and S.state.sheet
  if b and S.same(b.consumes,old[1]) and S.same(b.buffs,old[2]) then M.prepareRaid(b,true) end
 end
 -- A tank also reads what a piece does for whoever is struck: what the reference does not play is said, the rest is played.
 local partialItem,partialEnchant=M.partialItem,M.partialEnchant
 function M.partialItem(id)
  if F.on() and not S.ep then
   if F.unread[id] then return true elseif F.pieces[id] and not I.items[id] then return false end
  end
  return partialItem(id)
 end
 function M.partialEnchant(e)
  if e and F.on() and not S.ep and F.enchants[e.id] then return false end
  return partialEnchant(e)
 end
 -- The armor of a buff or of a drink, for who is struck.
 function D.firm(kind,id) return F.on() and F.firm[kind][id] or nil end
 -- What a piece does for a tank: said in his role alone, in place of what the other fights say of it (Insights.lua, Describe.lua).
 function D.guards(id,enchant)
  local text=F.on() and F.tell(id,enchant) or nil
  local also=text and (enchant and I.enchants[id] and info.enchTips[id] or not enchant and I.items[id] and info.tips[id])
  return also and S.note(also).."   ·   "..text or text
 end
 -- What a number of pieces of a set gives to a tank: his own bonuses, what is not counted, or the statistics that keep him alive.
 function D.step(id,n)
  if not F.on() then return end
  return F.step(id,n) or db.setGives[id] and db.setGives[id][n] and not (db.setOpen[id] or {})[n]
 end
end
-- What his sets add to one of his techniques, 0 without any.
function F.set(p,word)
 local sum=0
 for id,steps in pairs(F.sets) do for n,gives in pairs(steps) do if ((p.sets or {})[id] or 0)>=n then sum=sum+(gives[word] or 0) end end end
 return sum
end

function F.fight(x,f)
 local roll,schedule,now,targets,busy,met,moved=f.roll,f.schedule,f.now,f.targets,f.busy,f.met,f.moved
 local every,span,measured=x.every,x.span,x.life~=nil
 local foes={}
 local miss,dodge,parry,block,crit,crush=x.miss,x.dodge,x.parry,x.block,x.crit,x.crush
 -- What the bonuses of the moment add, in points of a hundred; a technique of the shield apart.
 local more={dodge=0,parry=0,block=0,def=0,armor=0,firm=0,str=0,blockv=0,less=0}
 local raised,held,sum=0,1,0 -- held: what a technique multiplies the block value by
 local soft,softTill=1,0 -- the part of everything that he takes, and until when
 local bubbles,charged,blown={},{},{} -- what absorbs blows, the last one first; the bonuses that blows use up; a bubble of each kind
 local chills={} -- until when each slow of a piece lies on the first foe
 local bare,quick,value -- what his armor lets through, without and with Inspiration, and what his shield takes
 local function settle()
  local whole=floor(x.def+more.def)*.04
  miss=max(0,x.missPlain+whole+(x.swarm or 0))/100
  dodge=max(0,x.dodge+(more.dodge+.04*more.def)/100)
  parry=x.parries and max(0,x.parry+(more.parry+.04*more.def)/100) or 0
  block=x.shield and max(0,x.block+(more.block+.04*more.def+raised)/100) or 0
  crit=max(0,x.critPlain-whole)/100
  local worn=x.worn+more.armor
  bare,quick=through(max(0,worn+x.firm+more.firm),x.constant)*x.taken*soft,through(max(0,1.25*worn+x.firm+more.firm),x.constant)*x.taken*soft
  value=x.shield and shielded(x.strength+more.str,(x.blockValue+more.blockv)*x.times*held) or 0
 end
 -- What a blow takes from him on average. The roll itself only decides what follows, his rage and what a dodge opens. The sum of these
 -- averages has the same mean as that of the blows, and a tenth of its luck: two pieces are told apart in as many fights less.
 local function expected(low,held)
  local blocked,whole=chances(miss,held and 0 or dodge,held and 0 or parry,held and 0 or block,crit,crush)
  local out=(1-x.inspired)*average(blocked,whole,bare,value,low,span)
  return x.inspired>0 and out+x.inspired*average(blocked,whole,quick,value,low,span) or out
 end
 local function burst(blow,t)
  for i=#bubbles,1,-1 do
   local b=bubbles[i]
   local n=t<b.untilT and min(b.left,blow) or 0
   b.left,blow,sum=b.left-n,blow-n,sum-n
   if b.left<=0 or t>=b.untilT then
    table.remove(bubbles,i)
    if b.left<=0 and b.broken then b.broken() end
   end
  end
 end
 -- A blow of the kind that it waits for takes one part of a bonus away, until nothing is left of it.
 local apply
 local function spend(what)
  for i=#charged,1,-1 do
   local b=charged[i]
   if b.spent==what then
    b.left=b.left-1
    if b.each or b.left==0 then apply(b.stats,-1) end
    if b.left==0 then b.ev.t=huge;table.remove(charged,i);moved() end
   end
  end
 end
 local function wane(ev)
  local b=ev.data
  for i=#charged,1,-1 do if charged[i]==b then table.remove(charged,i) end end
  apply(b.stats,b.each and -b.left or -1);ev.t=huge
 end
 -- One roll: miss, dodge, parry, block, critical strike, crushing blow, hit (spell_outcome.go).
 local function struck(ev)
  local j,t=ev.data,now()
  local foe=foes[j]
  ev.t=snap(t+every*foe.slow)
  if j>targets(t) then return end
  if soft~=1 and softTill<=t then soft=1;settle() end
  local low=(foe.weakened>t and x.weak or x.low)-more.less
  local u,held=roll("foe hit"),busy() -- nothing is dodged, parried or blocked during a cast (gcd.go)
  if measured then sum=sum+expected(low,held) end
  local at=miss
  if u<at then if f.missed then f.missed() end return end
  at=at+(held and 0 or dodge)
  if u<at then
   if charged[1] then spend("dodge") end
   met("dodge");return
  end
  at=at+(held and 0 or parry)
  if u<at then met("parry");return end
  local raw,what=low+roll("foe damage")*span,"hit"
  at=at+(held and 0 or block)
  if u<at then what="block"
  elseif u<at+crit then raw,what=2*raw,"crit"
  elseif u<at+crit+crush then raw,what=1.5*raw,"crush" end
  local whole
  if measured then whole=what=="block" and raw*bare<=value else whole=what=="block" and raw<=x.stops end
  if bubbles[1] then burst(max(0,raw*(bare+(quick-bare)*x.inspired)-(what=="block" and value or 0)),t) end
  if charged[1] then spend("struck") end
  met(what,raw,whole,j)
 end
 local out={}
 function out.start()
  for word in pairs(more) do more[word]=0 end
  raised,held,sum,soft,softTill=0,1,0,1,0
  for i=#bubbles,1,-1 do bubbles[i]=nil end
  for i=#charged,1,-1 do charged[i]=nil end
  for def in pairs(chills) do chills[def]=nil end
  if measured then settle() end
  for j=1,f.crowd do
   local foe=foes[j] or {};foes[j]=foe
   foe.slow,foe.weakened,foe.slowed,foe.free=1,0,0,nil
   foe.ev=schedule(roll(j==1 and "foe start" or "foe start others")*every,struck,j)
  end
 end
 function out.parried(j)
  local foe,t=foes[j or 1],now()
  local ev=foe.ev
  ev.t=snap(t+F.sooner(ev.t-t,every*foe.slow));moved()
 end
 function apply(st,k)
  local agi=(st.agi or 0)*x.primary
  more.str=more.str+k*(st.str or 0)*x.might
  more.dodge=more.dodge+k*(agi*x.perAgility+(st.dodge or 0)/12+(st.dodgep or 0))
  more.parry=more.parry+k*((st.parry or 0)/15+(st.parryp or 0))
  more.block=more.block+k*((st.block or 0)/5+(st.blockp or 0))
  more.def=more.def+k*(st.def or 0)
  more.armor=more.armor+k*(2*agi+(st.armorValue or 0)*x.hide+(st.def or 0)*x.tough)
  more.firm=more.firm+k*(st.firm or 0)
  more.blockv=more.blockv+k*(st.blockv or 0)
  more.less=more.less+k*(st.less or 0)
  settle()
 end
 out.apply=apply
 function out.weaken(j,seconds) foes[j].weakened=snap(now()+seconds) end
 -- A change of speed scales what is left of the running swing (attack.go, UpdateSwingTimers).
 local function pace(foe,slow)
  local t=now()
  if foe.slow~=slow then foe.ev.t=snap(t+(foe.ev.t-t)*slow/foe.slow);foe.slow=slow;moved() end
 end
 -- The strongest slow alone counts (buffs/slows.go): that of the class, and that of a piece.
 local function settles(ev)
  local foe,t=ev.data,now()
  local own=foe.slowed>t
  local slow,ends=own and x.slows or 1,own and foe.slowed or huge
  if foe==foes[1] then for def,til in pairs(chills) do if til>t then slow,ends=max(slow,def.slow),min(ends,til) end end end
  pace(foe,slow)
  ev.t=ends
  if ev.t==huge then foe.free=nil end
 end
 local function slowed(foe)
  if not foe.free then foe.free=schedule(huge,settles,foe) end
  settles(foe.free);moved()
 end
 function out.slow(j,seconds)
  foes[j].slowed=snap(now()+seconds)
  slowed(foes[j])
 end
 -- Until when this spell of a piece slows the first foe.
 function out.chilled(spell) for def,til in pairs(chills) do if def.spell==spell then return til end end return 0 end
 function out.shield(points,times) raised,held=points,times or 1;settle() end
 function out.eased(part,seconds)
  softTill=snap(now()+seconds)
  if soft~=part then soft=part;settle() end
 end
 function out.use(def,luck,broken)
  local t=now()
  local ends=snap(t+(def.dur or huge))
  if def.absorb then
   local b=blown[def]
   for i=1,b and #bubbles or 0 do if bubbles[i]==b then table.remove(bubbles,i);break end end
   if not b then b={def=def,broken=broken};blown[def]=b end
   b.left,b.untilT=def.absorb*(1+(def.spread or 0)*(luck-.5)),ends
   -- The deepest waits at the bottom: those of the class below the ones that his pieces give.
   local at=1
   while bubbles[at] and (bubbles[at].def.under or 0)>=(def.under or 0) do at=at+1 end
   table.insert(bubbles,at,b)
  elseif def.slow then
   chills[def]=ends
   slowed(foes[1])
  else
   -- Three dodges end it whole, ten blows take a tenth each.
   local b={stats=def.stats,each=def.stacks~=nil,left=def.stacks or def.charges,spent=def.stacks and "struck" or "dodge"}
   apply(def.stats,b.each and b.left or 1)
   charged[#charged+1]=b
   b.ev=schedule(ends,wane,b)
  end
 end
 function out.value() return value end
 function out.through(raw) return raw*(bare+(quick-bare)*x.inspired) end -- what is left of a blow after his armor
 function out.taken() return sum end
 return out
end

-- ---- what a piece does for a tank, in words, from the numbers that the engine plays (F.pieces, F.enchants)
local function amount(low,high)
 low,high=floor(low+.5),floor(high+.5)
 return low==high and low or DeltaSim.text("effect.between",low,high)
end
local function told(e)
 local T,l=DeltaSim.text,{}
 if e.kind=="damage" then l[1]=DeltaSim.count(amount(e.min,e.max),T("fact."..(e.school=="Physical" and "phys" or e.school:lower())))
 elseif e.absorb then local around=e.absorb*(e.spread or 0)/2;l[1]=T("effect.absorb",amount(e.absorb-around,e.absorb+around))
 elseif e.slow then l[1]=T("effect.slow",floor(100*(e.slow-1)+.5)) end
 if e.kind=="mana" then l[1]=DeltaSim.count(e.amount,T("fact.mana")) end
 local stats=e.stats or {}
 for _,word in ipairs({"str","agi","def","dodgep","parryp","blockp"}) do
  if stats[word] then l[#l+1]=DeltaSim.count("+"..stats[word]*(e.stacks or 1),T("fact."..word)) end
 end
 if stats.firm then l[#l+1]=DeltaSim.count("+"..stats.firm,T("fact.armorValue")) end
 if stats.less then l[#l+1]=T("effect.less",stats.less) end
 local text=table.concat(l,", ")
 return e.dur and not e.absorb and T("effect.during",text,e.dur) or text
end
function F.tell(id,enchant)
 local own,T,l=(enchant and F.enchants or F.pieces)[id],DeltaSim.text,{}
 if not own then return end
 for _,e in ipairs(own.procs or {}) do
  local often=e.ppm or e.foePpm
  l[#l+1]=often and T("effect.rate",DeltaSim.comma(tostring(often)),told(e)) or e.chance<1 and T("effect."..e.hears.."Chance",floor(100*e.chance+.5),told(e)) or T("effect."..e.hears,told(e))
 end
 local use=own.onUse
 if use then l[#l+1]=T("effect.use",told(use),use.cd<=90 and T("effect.seconds",use.cd) or T("effect.minutes",DeltaSim.comma((("%.1f"):format(use.cd/60):gsub("%.0$",""))))) end
 if own.shieldValue then l[#l+1]=T("relic."..id) end
 if own.threat then l[#l+1]=T("effect.threat",(own.threat>0 and "+" or "")..own.threat) end
 return table.concat(l,"   ·   ")
end
