-- The Druid who fights in a form: his numbers in it and out of it, his paw, and what he answers to the pages. The rest of a profile is in
-- ManaProfiles.lua, the fight in DruidCatCombat.lua, what a bear alone does in DruidBear.lua. File names in the comments are those of the reference,
-- github.com/wowsims/forever.
local class=DeltaSimClasses.active
if not class or class.key~="DRUID" or class.engine~="mana" then return end
local M,C,db,I=DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog,DeltaSimItems
local S,T=DeltaSim,DeltaSim.text
local D=class.combat
local floor,max,min=math.floor,math.max,math.min
D.key="DRUID.cat"
D.levels,D.first=true,DeltaSimStrikeRanks.form[1][2] -- his fights know every level from his form on (DruidCatCombat.lua)
for id,paw in pairs(DeltaSimStrikeRanks.paws) do class.paws[id]=class.paws[id] or paw end
for id,paw in pairs(DeltaSimStrikeRanks.weaker) do class.casterPaws[id]=class.casterPaws[id] or paw end
DeltaSimStrikeRanks.paws,DeltaSimStrikeRanks.weaker=nil,nil
for id,steps in pairs(class.sets) do db.sets[id]=steps end
-- The Feralheart is the Wildheart again, one piece sooner (items_sets.go, wildheartEnergize).
I.sets[1667]={name="Feralheart Raiment",bonuses={[4]=I.sets[185].bonuses[5]}}
for id,x in pairs(class.consumes) do db.consumes[id]=x end
-- His raid is that of the reference's page (spec.ts). He brings the Leader of the Pack himself.
M.raid.leaderOfThePack=nil
for _,name in ipairs({"prayerOfSpirit","manaSpringTotem","judgementOfWisdom"}) do M.raid[name]=true end
db.buffs.judgementOfWisdom=db.buffs.judgementOfWisdom or {}
-- What its page drinks (presets.ts), one explosive at a time. The stone goes by the weapon.
M.food={[274274]=true,[250072]=true,[13452]=true,[250341]=true,[12460]=true,[12451]=true,[8412]=true,[12217]=true,[10646]=true,[12662]=true,[13442]=true,[13444]=true}
function D.oil(b)
 local i=db.items[b.gear[16]]
 return M.stoneFits(i,db.consumes[12643]) and 12643 or 12404
end
-- Mana that a rune gives back.
D.potions[12662],D.potions[20520]={900,1500},{900,1500}
-- What he casts on himself before a fight is no help from a group.
D.own={markOfTheWild=true}
local raid=M.raidMode
function M.raidMode(b,enable) raid(b,enable);if not enable then b.buffs=M.copy(D.own) end end
-- A potion of mana stands beside the one that helps his blows: his list drinks either, two minutes apart.
local rivals=M.rivals
function M.rivals(b,id)
 local out={}
 for _,k in ipairs(rivals(b,id)) do
  local two=db.consumes[k].kind==1 and db.consumes[id].kind==1
  if not (two and (D.potions[k]==nil)~=(D.potions[id]==nil)) then out[#out+1]=k end
 end
 return out
end

-- ---- what a piece does for a cat, and for him alone. The fight reads them by their number (DruidCatCombat.lua), the sentence of
-- each is "relic." and its number.
D.read={[8345]=true,[19340]=true,[22397]=true,[220606]=true,[249396]=true,[263411]=true,[272427]=true,[278969]=true}
I.items[19340]={name="Rune of Metamorphosis",onUse={spell=23724,label="Rune of Metamorphosis",custom="shapes",cd=300,dur=20}}
local info=DeltaSimEffectInfo
info.out[17943]=nil -- the mana of its blows counts for him
-- What waits for a harmful spell: he has none in his form but Faerie Fire, less than 0.2 DPS with any of these pieces.
local idle={[10844]="spells",[11750]="spells",[18082]="spells",[278229]="spells"}
for id,e in pairs(I.items) do
 local other=e.onUse
 for _,a in ipairs(e.procs or {}) do if a.hears~="spell" then other=true end end
 if not other and e.procs and #e.procs>0 then idle[id]="spells" end
end
for id in pairs(class.barred) do if db.items[id] then idle[id]="barred" end end
for id in pairs(idle) do if idle[id]=="spells" then I.items[id]=nil end;info.missing[id],info.rate[id],info.tips[id]=nil,nil,nil end
S.language.follow(function()
 for id in pairs(D.read) do
  info.tips[id]=T("relic."..id)
 end
 for id,word in pairs(idle) do info.out[id]=T("relic."..word) end
 -- The commands of the chat, without those for poisons.
 S.texts["ui.help."..D.key]=S.texts["ui.help.caster"]
end)

-- ---- which build: the bear when he is the one in place (Roles.lua), else the cat with Shredding Attacks, who strikes from behind, or the one
-- with claws.
local function known(style) for i,x in ipairs(class.builds) do if x.style==style then return i end end end
function D.detect(t) return known(DeltaSimFoe.on() and "bear" or t.shreddingAttacks and "cat" or "hybrid") end
function D.style(t) return class.builds[D.detect(t)].style end
-- His habits belong to no talent: new talents leave them alone, `all` gives back those of the reference. Where he stands, a
-- target that bleeds and a rank learned from a book are facts, no habits.
function D.auto(b,all)
 local o=b.options or {}
 b.options=all and {bookBite=o.bookBite,place=o.place,bleeding=o.bleeding,bloodless=o.bloodless} or o
 b.options.style=D.style(b.talents or {})
end
function D.choose(b,i)
 local x=class.builds[i]
 b.talents,b.options=C.ParseTalentString(x.code),{style=x.style}
 b.fallback=nil;b.needsTalents=nil;b.dpsVersion=1
end
function D.migrate(b,live)
 M.migrate(b,live,function()
  if not (b.talents and next(b.talents)) then b.talents,b.fallback=M.copy(live.talents),live.fallback end
  b.options={style=D.style(b.talents)}
 end)
end
D.books={bookBite=31018}
local function knows(id)
 local ask=C_SpellBook and C_SpellBook.IsSpellKnown
 if not ask then return false end
 local ok,yes=pcall(ask,id)
 return ok and not (issecretvalue and issecretvalue(yes)) and yes==true
end
local live=M.live
function M.live(state,found)
 local b=live(state)
 -- Talents that nobody can read: the usual build of the role, when it is one of these two that is asked for.
 if b.fallback then
  local role=state and state.role or found or DeltaSimFoe.on() and "bear" or class.first
  b.fallback,b.talents,b.options=nil,{},{}
  if b.level==60 and class.engines[role]=="mana" then
   local i=known(role);D.choose(b,i);b.fallback=i
  end
 end
 for key,id in pairs(D.books) do if knows(id) then b.options[key]=true end end
 return b
end

-- ---- his numbers, once the pieces, the buffs and the food are added up (ManaProfiles.lua).
-- Strength, Agility, Stamina, Intelligence and Spirit beside a Human's (base_stats_auto_gen.go).
local races={NightElf={-3,5,-1,0,0},Tauren={5,-5,2,-5,2},HighOrderSkyborne={-3,4,-1,4,-3},WindshaperSkyborne={-4,3,0,-1,3}}
-- Below level 60 the bare character is the one of Growth.lua, which already has what his people adds.
local function bare(p) return p.level<60 and DeltaSimGrowth.bare(p.race,p.level) or nil end
-- What the pieces give before any multiplier, with the points of his race. The fight rounds a bonus with them.
function D.raw(p)
 local r,t,low=races[p.race] or races.Tauren,p.stats,bare(p)
 if low then return {str=low.str+(t.str or 0),agi=low.agi+(t.agi or 0),int=low.int+(t.int or 0)} end
 return {str=65+r[1]+(t.str or 0),agi=60+r[2]+(t.agi or 0),int=100+r[4]+(t.int or 0)}
end
-- What his form adds: Heart of the Wild to the Strength of a cat, attack power and critical strikes (forms.go, talents_restoration.go). Two
-- points of attack power for each level, three for a bear, half a point more for each rank of Predatory Strikes.
function D.shape(p)
 local has,t=p.talents,p.stats
 local level,bear=p.level or 60,D.bears(p)
 return bear and 1 or 1+.02*(has.heartOfTheWild or 0),(bear and 3 or 2)*level+.5*level*(has.predatoryStrikes or 0)+(t.feral or 0),3*(has.sharpenedClaws or 0)
end
function D.bears(p) return (p.options or {}).style=="bear" end
-- What several buffs give alike, and the strongest alone counts: his own aura is one of them.
local crits={"leaderOfThePack","moonkinAura","campChair"}
function D.sheet(p,b)
 local t,has=p.stats,p.talents
 -- The role says which form he takes, the talents only which cat he is: both roles can share them.
 p.options.style=D.style(has)
 local bear=D.bears(p)
 -- Alone, the creature looks at him, unless he says that he stands beside it.
 if bear then p.options.place=nil elseif p.target.front then p.options.place=p.options.place or "front" end
 local raw=D.raw(p)
 local wild,power,claws=D.shape(p)
 local function rank(name) return has[name] or 0 end
 if not b.loose and not M.validTalents(has) then p.error=T("error.ranks") end
 -- Before level 20 he has no form of a cat: nothing here says what he does there.
 local G,low=p.level<60 and DeltaSimGrowth,bare(p)
 if G and not D.known(p)[bear and "bear" or "form"] then p.error=T("error.level") end
 local r=low and {0,0,0,0,0} or races[p.race] or races.Tauren
 local times=M.times(b,p.target)
 local mult=(b.buffs.greaterBlessingOfKings and 1.10 or b.buffs.campFishBowl and 1.08 or 1)*times.all
 if times.hurt~=1 then p.hurt=times.hurt end -- all that he deals (Engine.lua, E.Run)
 p.primaryMult=mult
 -- One floor at the end: the multipliers of a statistic act on what is not rounded yet.
 local function whole(v,more) return floor(v*mult*(more or 1)+1e-8) end
 p.strength,p.agility,p.stamina=whole(raw.str,wild*times.str),whole(raw.agi,times.agi),whole((low and low.sta or 70)+r[3]+(t.sta or 0),(bear and 1+.04*rank"heartOfTheWild" or 1)*times.sta)
 p.intellect=whole(raw.int,(1+.02*rank"heartOfTheWild")*times.int)
 p.spirit=whole((low and low.spi or 110)+r[5]+(t.spi or 0),(1+.05*rank"livingSpirit")*(b.gear[18]==249396 and 1.05 or 1)*times.spi)
 p.maxHealth=((low and low.hp or 1483)+20+(p.stamina-20)*15+(t.hp or 0)+(bear and D.thick(p.level) or 0))*(b.race=="Tauren" and 1.05 or 1)
 p.baseMana=low and low.mana or 1244 -- what the level gives alone: his form costs a share of it
 p.mana=p.baseMana+20+(p.intellect-20)*15+(t.mana or 0)
 p.mp5=t.mp5 or 0
 -- Attack power: twice his Strength, what the form adds, and his Agility for a cat (forms.go, spell 3025).
 local ap=t.ap or 0
 if (p.sets[161] or 0)>=3 and p.target.mob==6 then ap=ap+15 end
 if (p.sets[2115] or 0)>=4 and p.target.mob==2 then ap=ap+36 end
 p.ap=2*p.strength+ap-20+(bear and 0 or p.agility)+power
 local hit=(t.hr or 0)/10+2*rank"naturesReach"
 p.hit,p.spellHit=hit+(t.hit or 0),hit+(t.sh or 0)
 local crit=(t.cr or 0)/14+2*rank"naturesMajesty"
 local own,ownSpell=has.leaderOfThePack and 3 or 0,has.leaderOfThePack and 3 or 0
 for _,name in ipairs(crits) do
  local buff=b.buffs[name] and db.buffs[name]
  if buff then own,ownSpell=max(0,own-(buff.crit or 0)),max(0,ownSpell-(buff.sc or 0)) end
 end
 -- The class's own critical strikes go with those of Agility: a boss takes nothing from either (spell_result.go).
 p.perAgility=G and G.agility(p.level) or nil -- critical strikes of a point of Agility, for the engine too: .05 at level 60
 p.agiCrit=.9+(p.perAgility or .05)*p.agility
 p.crit=p.agiCrit+crit+own+(t.crit or 0)+claws
 p.baseSpellCrit=1.8
 p.spellCrit=p.baseSpellCrit+(G and G.intellect(p.level) or .0167)*p.intellect+crit+ownSpell+(t.sc or 0)+claws
 p.expertise=(t.er or 0)/10+(t.exp or 0)
 p.armorPen,p.sp=t.arp or 0,t.sp or 0
 local sky=b.race and b.race:find("Skyborne") and 1.02 or 1
 -- Each source multiplies the others: one per cent each, but for the counterweight of a weapon, which gives three at once.
 local heavy=b.ench[16]==34 and 3 or 0
 p.hasteMult=(1+(t.haste or 0)/1000)*1.01^((t.speed or 0)-heavy)*(1+heavy/100)*sky*times.quick*times.swift
 p.castSpeed=(1+(t.haste or 0)/1000)*1.01^(t.cast or 0)*sky*times.quick
 -- What strikes is his paw: the damage a second of the weapon, once a second whatever its speed, a fifth less or more, or that of two
 -- seconds and a half for a bear. A stone or an enchant adds its number as it is (forms.go, feralWeapon). Without a weapon, one point.
 local i=p.mh and db.items[b.gear[16]]
 local low,high,flat,pace=1,1,0,bear and 2.5 or 1
 if i then
  local suf=i.suffix and db.suffixes[b.suffix[16]]
  local weaker=i.reduced and suf and suf.caster
  local printed=weaker and i.reduced.weaponDamageMin or i.low
  flat=p.mh.min-printed
  local paw=(weaker and class.casterPaws or class.paws)[b.gear[16]]
  if bear and paw then paw=floor(paw/1e6) end
  if paw and paw>0 then low,high=floor(paw/1000)%1000,paw%1000
  else
   -- A weapon that the files do not know: what its tooltip prints.
   local mean=(printed+(weaker and i.reduced.weaponDamageMax or i.high))/2/i.speed*pace
   low,high=max(1,floor(mean*.8)),max(1,floor(mean*1.2+.5))
  end
 end
 -- Every page reads it as his main hand. The weapon itself strikes the blow that falls while he is out of his form.
 p.mh={min=low+flat,max=high+flat,speed=pace,skill=t.feralSkill or 0,type="Paw",two=true,held=p.mh and {min=p.mh.min,max=p.mh.max,speed=p.mh.speed}}
 -- Two potions: one for his mana, one for his blows. They share their cooldown. Beside them a rune, or the tea.
 p.potion,p.potionID=nil,nil
 for id in pairs(b.consumes) do
  local x=db.consumes[id]
  if x and x.kind==1 then
   if D.potions[id] then p.manaPotion=id else p.rush=id end
  elseif id==7676 or x and x.kind==12 and D.potions[id] then p.rune=id end
  if class.barred[id] then p.warnings[#p.warnings+1]=T("warn.form",x.name) end
 end
 if bear then D.armed(p,b) end
 if (p.sets[2133] or 0)>=4 then p.warnings[#p.warnings+1]=T("warn.set",db.setNames[2133] or T("warn.anySet")) end
 return p
end

-- ---- what the pages ask (docs/DRUIDE.md)
-- One list of priorities, that the talents steer by themselves.
function D.lists(t) return {D.style(t)} end
-- What a comparison says of two profiles: field, word of Texts.lua (diff.), percentage.
D.lines={{"ap","power"},{"agility","agi"},{"strength","str"},{"hit","hit",true},{"crit","crit",true},{"expertise","er",true},{"mana","mana"},{"mp5","fact.mp5"}}
-- One more of each statistic, to see what the next piece should bring (UI.lua).
D.weights={
 {label="Puissance d'attaque",unit="PA",delta=100,change=function(p) p.ap=p.ap+100 end},
 {label="Force",unit="For",delta=50,change=function(p)
  local n=50*p.primaryMult*D.shape(p)
  p.strength,p.ap=p.strength+n,p.ap+2*n
 end},
 {label="Agilité",unit="Agi",delta=50,change=function(p)
  local n=50*p.primaryMult
  local per=p.perAgility or .05
  p.agility,p.ap,p.agiCrit,p.crit=p.agility+n,p.ap+n,p.agiCrit+per*n,p.crit+per*n
 end},
 {label="Critique",unit="%",delta=2,change=function(p) p.crit,p.spellCrit=p.crit+2,p.spellCrit+2 end},
 {label="Toucher",unit="%",delta=2,change=function(p) p.hit,p.spellHit=p.hit+2,p.spellHit+2 end},
 {label="Expertise",unit="%",delta=2,change=function(p) p.expertise=p.expertise+2 end},
 {label="Hâte",unit="%",delta=3,change=function(p) p.hasteMult=p.hasteMult*1.03 end},
}
-- What is left to gain against this target (Encounter.lua): his techniques that miss or are dodged, then the room for critical
-- strikes among his blows, where four in ten glance off a boss.
function D.caps(p)
 local gap=5*max(0,min(3,(p.target.level or 63)-(p.level or 60)))
 local short=gap-p.mh.skill
 local miss,dodge,parry=max(0,5+short*(short>10 and .2 or .1)-p.hit),max(0,5+.1*short-p.expertise),0
 local list={{T("caps.techniques"),miss},{T("caps.dodge"),dodge}}
 if p.options.place=="front" then
  parry=max(0,5+gap*(gap>10 and .6 or .1)-p.expertise)
  list[3]={T("caps.parry"),parry}
 end
 list[#list+1]={T("caps.room"),max(0,90-miss-dodge-parry-2*gap+gap/5+(gap>=15 and 1.8 or 0)-p.crit)}
 return list
end

-- What counts for him, for the lists of the workshop: a buff, a drink, a stone.
local rough
for _,x in ipairs(class.profiles) do if x.role=="cat" then rough=x.weights end end
local mana={int=true,spi=true,mp5=true,mana=true}
local function useful(stats)
 for word in pairs(stats or {}) do if rough[word] or mana[word] then return true end end
 return false
end
local helps={windfuryTotem=true,flametongueTotem=true,judgementOfWisdom=true,greaterBlessingOfKings=true,campFishBowl=true}
function D.help(name) return helps[name] or useful(db.buffs[name]) end
local works={[3824]=true,[3829]=true,[7676]=true,[8956]=true,[12217]=true,[250951]=true}
function D.drink(id,row)
 if class.barred[id] then return false end
 return works[id] or D.potions[id]~=nil or row.damage~=nil or row.flat~=nil or row.mobs~=nil or row.zone~=nil or useful(row.stats)
end
-- A number to choose what is tried first, never one to show: the weights of the reference's page, four times as large.
function D.priority(v)
 local i,score=v.info,0
 local function add(stats,scale)
  for word,n in pairs(stats or {}) do score=score+(rough[word] or 0)*(scale and n*scale/10000 or n) end
 end
 local target=DeltaSimDB and DeltaSimDB.target
 add(i.stats);add(i.mobs and target and i.mobs[target.mob])
 M.areaStats(i,M.areas(target),add)
 local suffix=db.suffixes[v.suffix]
 if suffix then add(suffix.stats,i.points);add(suffix.extra) end
 local paw=class.paws[v.id]
 if paw then score=score+rough.mh*(floor(paw/1000)%1000+paw%1000)/2 end
 if D.read[v.id] or I.items[v.id] then score=score+8 end
 return 4*score
end

-- ---- what the player can decide (RoomTarget.lua)
function D.habits(b,flag,words)
 local t,o,out=b.talents,b.options,{}
 local function add(...) out[#out+1]=flag(...) end
 local alone=DeltaSimDB.target.front
 out[1]=words("place",alone and {{nil,T("play.place.front")},{"side",T("play.place.side")}} or {{nil,T("play.place.back")},{"side",T("play.place.side")},{"front",T("play.place.front")}},alone and function(z) return z.options.place~="front" and z.options.place or nil end or nil,nil,true)
 if t.rendAndTear and not o.bloodless then add("bleeding",false,12162,true) end
 add("bloodless",false,9896,true)
 if not o.bloodless then add("noRip",true,9896);add("noRake",true,9904) end
 if t.shiftingPower then add("noShift",true,1322605) end
 add("noInnervate",true,29166)
 -- It lowers the target's armor for everybody, where nobody else does.
 local target=DeltaSimDB.target
 if not (target.curseOfRecklessness or target.faerieFire) then add("noFaerie",true,9907);out[#out].shared=true end
 add("ready",false,16870)
 add("bookBite",false,31018,true)
 return out
end
-- Shifting Power makes a sixth of what he deals: said when a real fight went without it (Review.lua).
D.cooldowns={{1322605,"shiftingPower"}}
local icons={Paw=768,Shred=9830,Claw=9850,Rake=9904,Rip=9896,Ravage=9867,["Shifting Power"]=1322605,["Cat Form"]=768,Innervate=29166,["Faerie Fire"]=9907,["Windfury Totem"]=8512,
 ["Elune's Light"]=1259799}
function D.icon(name,b) return name=="Ferocious Bite" and (b.options.bookBite and 31018 or 22829) or icons[name] end
-- The damage meter counts the blows of the paw as any automatic blow, and the totem's strike under a number of its own.
function D.meter(name) return name=="Paw" and 0 or name=="Windfury Totem" and 10610 or nil end

-- What a set changes in a fight: the pieces that it asks for, and a sentence of Texts.lua.
D.setTexts={[141]={[3]="bonus.141.3"},[142]={[2]="bonus.142.2",[3]="bonus.142.3"},[161]={[3]="bonus.161.3",[4]="bonus.161.4"},[184]={[5]="bonus.184.5"},
 [185]={[5]="bonus.185.5"},[479]={[3]="bonus.faerie"},[494]={[3]="bonus.unending"},[1667]={[4]="bonus.185.5"},[2115]={[4]="bonus.demons",[5]="bonus.shifting"},[2136]={[5]="bonus.2136.5"}}
-- Those that no estimate can read: they fight (Estimate.lua).
D.steps={[161]={3},[261]={2},[479]={3},[494]={3},[2115]={4,5}}

