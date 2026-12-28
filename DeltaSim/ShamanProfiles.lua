-- The Shaman who strikes, before the fight: his numbers, his preparation, his habits and what the pages ask of him.
-- ManaProfiles.lua adds up the pieces, the buffs and the food; this file makes his statistics of them. The fight is in
-- ShamanStrikes.lua. File names in the comments are those of the reference, github.com/wowsims/forever. docs/CHAMAN.md
local class=DeltaSimClasses.active
if not class or class.key~="SHAMAN" or class.engine~="mana" then return end
local M,C,db,I=DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog,DeltaSimItems
local S,T=DeltaSim,DeltaSim.text
local D=class.combat
local floor,min,max=math.floor,math.min,math.max
D.key="SHAMAN.enhancement"
D.levels=true -- his fights know every level (ShamanStrikes.lua)

-- ---- what the shared tables do not say of him
-- What each step of a set gives (Gear.lua). Two of them give a rating, which the reading of their spells leaves out.
db.sets=M.copy(db.setGives)
for id,steps in pairs({[122]={[2]={hr=5}},[123]={[5]={cr=21}}}) do
 for n,stats in pairs(steps) do if db.sets[id] then db.sets[id][n]=stats end end
end
-- The raid of his page (defaults.siml).
M.raid.prayerOfSpirit,M.raid.greaterBlessingOfWisdom,M.raid.judgementOfWisdom=true,true,true
db.buffs.judgementOfWisdom={}
-- What the group gives him and the shared rows leave out, as for the Shaman who casts (Casters.lua).
for name,row in pairs({greaterBlessingOfWisdom={mp5=36},manaSpringTotem={mp5=30},campManaWell={mp5=29},atieshDruid={mp5=11},campFactionBanner={spi=32},campEnchantedLute={spi=13}}) do
 db.buffs[name]=db.buffs[name] or {}
 for word,n in pairs(row) do db.buffs[name][word]=n end
end
db.consumes[17708].stats.frost=15
-- Buffs that give the same thing: the strongest alone counts.
for _,group in ipairs({{"greaterBlessingOfWisdom","campManaWell"},{"prayerOfSpirit","campFactionBanner"}}) do M.buffGroups[#M.buffGroups+1]=group end
-- Three pieces of the armor against Undead: 2 % more of everything he does to them. Shocks that strike critically 2 % more
-- often with the gloves and the bracers of the arenas. Then what a set gives against one kind of creature alone: pieces, kind,
-- statistic, points (items_sets.go, item_sets.go).
D.slayer={[533]=true,[534]=true,[535]=true,[536]=true}
D.shockCrit={[301]=4,[538]=4,[2088]=4,[2090]=4,[2092]=4,[2094]=4,[2096]=4,[386]=3,[2089]=3,[2091]=3,[2093]=3,[2095]=3,[2097]=3}
-- An effect that is stronger against this creature (tools/striker_effects.py reads them in the reference).
function D.times(spell,target)
 local q=class.against[spell]
 return q and (q.mobs and q.mobs[target.mob or 0] or q.families and q.families[target.family or 0]) and q.times or 1
end
D.versus={[2110]={4,4,"ap",36},[2111]={4,4,"sp",21},[241]={2,3,"sp",53},[163]={3,8,"ap",30},[161]={3,6,"ap",15}}
-- A rune goes with a potion: each has its own cooldown (consumables_potions_auto_gen.go).
D.potions[18841],D.potions[12662],D.potions[20520]={900,1500},{900,1500},{900,1500}
function D.runeName(id) return db.consumes[id].name end

-- ---- his pieces
-- What ShamanStrikes.lua reads by its number: totems of the ranged slot, claws, boots, a necklace, a crystal. With the word of
-- its sentence (Texts.lua). The numbers are those of item_totems.go, item_weapons.go and stat_bonus_procs_auto_gen.go.
D.read={[280607]="relic.228176",[19609]="effect.cheapSpring",[278238]="effect.cheapSpells"}
for _,id in ipairs({22395,23199,228176,272432,272433,278963,23200,249398,263412,278440,280604,19344,278970}) do D.read[id]="relic."..id end
-- The tables that every striker shares say of these that they change nothing: a Rogue has neither mana nor spells. A spell that
-- lands wakes some of them, a cast the card (hears). Two rows are corrected: the rate of the prism, and what the ring hears.
local info=DeltaSimEffectInfo
local function piece(id,tip,name,procs,use)
 for _,q in ipairs(procs or {}) do q.label=name;if q.min then q.kind,q.magic,q.canCrit="damage",true,true end end
 I.items[id],info.tips[id],info.out[id],info.missing[id]={name=name,procs=procs,onUse=use},tip,nil,nil
end
piece(19344,nil,"Natural Alignment Crystal",nil,{spell=23734,custom="aligned",dur=20,cd=300,category=1141,categoryCd=20})
piece(272439,"+72 Esprit pendant 15 s","Serenity Field",nil,{spell=1291103,stats={spi=72},dur=15,cd=360,category=1141,categoryCd=15})
piece(21473,"+50 dégâts des sorts et 100 de pénétration des sorts pendant 30 s","Eye of Moam",nil,{spell=26166,stats={sp=50,pierce=100},dur=30,cd=180,category=1141,categoryCd=30})
piece(9397,"Rend 320 points de mana","Energy Cloak",nil,{spell=1294025,custom="mana",mana=320,spread=.125,cd=600})
piece(23027,"Rend 500 points de mana","Warmth of Forgiveness",nil,{spell=28760,custom="mana",mana=500,cd=180})
piece(20525,"Rend 400 points de mana en 10 s","Earthen Sigil",nil,{spell=24884,custom="mana",mana=40,count=10,every=1,cd=180})
piece(11819,"Rend 630 points de mana en 10 s, le double en montagne","Second Wind",nil,{spell=15604,custom="mana",mana=63,count=10,every=1,cd=900,category=2554,categoryCd=10,areas={[2]=2}})
piece(18371,"Rend 1250 points de mana en 10 s, −60 Intelligence pendant 2 min","Mindtap Talisman",nil,{spell=1302205,custom="mana",mana=125,count=10,every=1,stats={int=-60},dur=120,cd=420,category=2554,categoryCd=10})
piece(13143,"Rend 22 points de mana toutes les 5 s pendant 30 min","Mark of the Dragon Lord",nil,{spell=17252,custom="mana",mana=22,count=360,every=5,cd=1800})
piece(18321,"Rend 48 points de mana à un sort qui touche · 2.05 déclenchements/min","Energetic Rod",{{spell=1302191,hears="spell",ppm=2.05,kind="mana",amount=48}})
piece(19288,"3 % par sort · +150 Esprit pendant 15 s","Darkmoon Card: Blue Dragon",{{spell=23684,hears="cast",chance=.03,kind="buff",stats={spi=150},dur=15}})
piece(21190,"5 % par sort qui touche · +132 dégâts des sorts pendant 10 s","Wrath of Cenarius",{{spell=25907,hears="spell",any=true,chance=.05,kind="buff",stats={sp=132},dur=10}})
piece(11750,"70 dégâts de feu à un sort qui touche, triplés contre les plantes · 1.85 déclenchements/min","Kindling Stave",{{spell=1300782,hears="spell",ppm=1.85,icd=.01,school="Fire",min=59.5,max=80.5,family=8,multiplier=3}})
piece(17780,"112 dégâts d’ombre et 104 points de mana à un sort qui touche · 1.8 déclenchements/min","Blade of Eternal Darkness",{{spell=27860,hears="spell",ppm=1.8,icd=.1,school="Shadow",min=112,max=112,mana=104}})
piece(278229,"98 dégâts d’ombre à un sort qui touche, triplés contre les morts-vivants · 2 déclenchements/min","Soulrip Staff",{{spell=1307288,hears="spell",ppm=2,icd=1,school="Shadow",min=81.83,max=114.17,versus={mob=8,times=3}}})
piece(278304,"154 dégâts à un sort qui touche, triplés contre les elfes · 2.6 déclenchements/min","Prism of Duality",{{spell=1308128,hears="spell",ppm=2.6,icd=.1,school="Arcane",min=123.2,max=184.8,family=19,multiplier=3}})
piece(260205,"75 dégâts des arcanes · 2.95 déclenchements/min","Highborne Research Tablet",{{spell=1265634,hears="both",ppm=2.95,school="Arcane",min=69,max=81,versus={[1]=true,[2]=true,times=2}}})
-- Two enchants of a weapon that a spell wakes. Two others are for somebody who lives on his spells, and four pieces do what the
-- list of his page makes no use of, or what the reference leaves out: said, not counted.
for id,q in pairs({[7941]={"Grand Arcanist",1231138,140},[7942]={"Grand Sorcerer",1231162,70}}) do
 I.enchants[id]={name=q[1],procs={{spell=q[2],label=q[1],hears="spell",chance=.07,icd=.1,kind="buff",stats={sp=q[3]},dur=20,mana=400,spread=.25}}}
end
info.enchTips[7941],info.enchTips[7942]="7 % par sort qui touche · +140 dégâts des sorts pendant 20 s et 400 points de mana","7 % par sort qui touche · +70 dégâts des sorts pendant 20 s et 400 points de mana"
I.enchants[8216],I.enchants[8217],info.enchOut[8216],info.enchOut[8217]=nil,nil,nil,nil
-- Dismantle hears the spells that hurt a mechanical one (enchants_auto_gen.go).
I.enchants[7210]={name="Dismantle",procs={{spell=439164,label="Dismantle",hears="spell",chance=.3,icd=12,kind="damage",school="Nature",magic=true,canCrit=true,min=60,max=90,mob=7}}}
-- The gloves hear the blows alone, the eye and the fists the spells as well (items_armor.go, stat_bonus_procs_auto_gen.go).
for id,hears in pairs({[22194]={mhWhite=true,mhSpecial=true},[273840]="both",[10760]="both"}) do
 local q=M.copy(I.items[id].procs[1]);q.hears=hears
 I.items[id]={name=I.items[id].name,procs={q}}
end
for id,text in pairs({[2243]="Un sort instantané de temps en temps · effet non compté",[940]="Un sort moins cher · la référence ne le simule pas",[11832]="Sorts moins chers pendant 10 s · la référence ne le simule pas",
 [18637]="Soin et mana · la référence ne compte pas la mana"}) do info.missing[id],info.out[id]=text,nil end
-- Sets that the shared rows leave out: pieces, then what their blows, their spells or their casts wake (items_sets.go). gale: a
-- strike of Windfury Weapon counts as a swing there.
local ANY,WHITE={mhWhite=true,mhSpecial=true},{mhWhite=true}
local function insight(hears) return {{spell=450554,label="Sudden Insight",hears=hears,chance=.05,kind="mana",amount=200}} end
for id,q in pairs({
 [181]={5,insight("cast")},[1671]={4,insight("cast")},[182]={5,insight("cast")},[1675]={4,insight("cast")},[186]={5,insight(WHITE)},[1669]={4,insight(WHITE)},
 [1]={4,{{spell=1301124,label="Roar of the Crowd",hears=ANY,chance=.072,kind="buff",stats={haste=5},dur=10}}},
 [123]={3,{{spell=1299739,label="Bloodmail",hears=WHITE,gale=true,chance=.107,kind="damage",school="Physical",magic=false,canCrit=false,plain=true,dot={tick=7,period=1,dur=10}}}},
 [122]={3,{{spell=1299735,label="Necropile Drain",hears="spell",chance=.139,icd=.01,kind="damage",school="Shadow",magic=true,alwaysHits=true,min=28,max=28}}},
}) do I.sets[id]={name=db.setNames[id] or "",bonuses={[q[1]]={procs=q[2]}}} end
-- What ShamanStrikes.lua reads of the sets by itself, and what nobody plays.
D.steps={[2110]={4,5},[2111]={4,5},[527]={2,4},[1679]={4},[187]={5},[185]={5},[1667]={4},[501]={3},[502]={3},[161]={3},[163]={3},[241]={2}}
for id in pairs(D.slayer) do D.steps[id]={3} end
for id,n in pairs(D.shockCrit) do D.steps[id]={n} end
D.unplayed={[2133]={[4]="200 mana quand il t’en reste moins de 15 %, toutes les 5 min · effet non compté"},[2134]={[4]="Une part de ta régénération de mana pendant tes sorts · effet non compté",[5]="Un élémentaire des arcanes de temps en temps · effet non compté"},
 [2131]={[2]="+50 Force de temps en temps · la référence ne connaît pas la fréquence"}}
DeltaSim.language.follow(function() for id,word in pairs(D.read) do info.tips[id]=DeltaSim.texts[word] end end)

-- ---- his numbers
-- Strength, Agility, Intellect, Spirit of a bare Shaman, then of his people (base_stats.go). His health plays no part here.
local bare={88,52,87,100}
local peoples={Orc={3,-3,-3,3},Dwarf={2,-4,-1,-1},Tauren={5,-5,-5,2},Troll={1,2,-4,1},WindshaperSkyborne={-4,3,-1,3}}
-- Points of each rank (spell_data_auto_gen.go).
local ladders={mentalDexterity={33,66,100},mentalQuickness={15,30},maelstromWeapon={1,3,5,7,9},mindfulness={17,33,50}}
local function rank(has,name) return ladders[name][has[name] or 0] or 0 end
function D.sheet(p,b)
 local t,has=p.stats,p.talents
 for id,q in pairs(D.versus) do if (p.sets[id] or 0)>=q[1] and p.target.mob==q[2] then t[q[3]]=(t[q[3]] or 0)+q[4] end end
 for id in pairs(p.consumes) do
  local row=db.consumes[id]
  if row and row.kind==12 and D.potions[id] and (not p.rune or id<p.rune) then p.rune=id end
 end
 for id,steps in pairs(D.unplayed) do for n,text in pairs(steps) do
  if (p.sets[id] or 0)>=n then p.warnings[#p.warnings+1]=T("warn.about",db.setNames[id] or T("warn.anySet"),S.note(text)) end
 end end
 if not b.loose and not M.validTalents(has) then p.error=T("error.ranks") end
 if not p.mh then p.error=T("error.mainHand") end
 -- Below level 60 the bare character is the one of Growth.lua, which already has what his people adds.
 local G=p.level<60 and DeltaSimGrowth
 local low=G and G.bare(b.race,p.level)
 local own,r=low and {low.str,low.agi,low.int,low.spi} or bare,low and {0,0,0,0} or peoples[b.race] or peoples.Orc
 local times=M.times(b,p.target)
 local mult=(b.buffs.greaterBlessingOfKings and 1.10 or b.buffs.campFishBowl and 1.08 or 1)*times.all
 if times.hurt~=1 then p.hurt=times.hurt end -- all that he deals (Engine.lua, E.Run)
 p.primaryMult,p.intMult=mult,mult*(1+.02*(has.ancestralKnowledge or 0))
 local function stat(j,word,k) return floor((own[j]+r[j]+(t[word] or 0))*k*times[word]+1e-8) end
 p.strength,p.agility=stat(1,"str",mult),stat(2,"agi",mult)
 p.intellect,p.spirit=stat(3,"int",p.intMult),stat(4,"spi",mult)
 p.baseMana=low and low.mana or 1520 -- what the level gives alone: Stormstrike costs a share of it
 p.mana=p.baseMana+20+(p.intellect-20)*15+(t.mana or 0)
 p.mp5=t.mp5 or 0
 -- Mental Dexterity and Mental Quickness: a share of Intellect.
 p.wit,p.mind=rank(has,"mentalDexterity")/100,rank(has,"mentalQuickness")/100
 p.ap=(low and low.ap or 100)+2*p.strength+p.wit*p.intellect+(t.ap or 0)
 p.sp=(t.sp or 0)+p.mind*p.intellect
 p.fire,p.nature,p.frost,p.pierce=t.fire or 0,t.nature or 0,t.frost or 0,t.pierce or 0
 local hit=(t.hr or 0)/10+(has.tidalFocus or 0)+(b.race=="Dwarf" and 1 or 0)
 p.hit,p.spellHit=hit+(t.hit or 0),hit+(t.sh or 0)+rank(has,"maelstromWeapon")
 local crit=(t.cr or 0)/14+(has.thunderingStrikes or 0)
 p.perAgility=G and G.agility(p.level) or nil -- critical strikes of a point of Agility, for the engine too: .0508 at level 60
 p.agiCrit=p.agility*(p.perAgility or .0508)
 p.crit=1.7+crit+p.agiCrit+(t.crit or 0)
 p.critPerInt,p.baseSpellCrit=G and G.intellect(p.level) or .0169,2.3
 p.spellCrit=2.3+crit+p.intellect*p.critPerInt+(t.sc or 0)
 p.expertise=(t.er or 0)/10+(t.exp or 0)
 p.armorPen=t.arp or 0
 local wind=b.race=="WindshaperSkyborne" and 1.02 or 1
 -- A Weapon Counterweight is one bonus of 3 %, not three of 1 %.
 local weight=p.enchants.mh==34 and 1.03/1.01^3 or 1
 p.hasteMult=(1+(t.haste or 0)/1000)*1.01^(t.speed or 0)*weight*wind*times.quick*times.swift
 p.castSpeed=(1+(t.haste or 0)/1000)*1.01^(t.cast or 0)*wind*times.quick
 p.castingRegen=rank(has,"mindfulness")/100+(b.gear[18]==249398 and .08 or 0)
 return p
end

-- ---- his habits. A word of a list that nobody touched is that of the reference's page (defaults.siml).
function D.ways(o)
 o=o or {}
 local function word(key,usual)
  local v=o[key]
  if v==nil then return usual end
  return v~="none" and v
 end
 return {imbue=word("imbue","windfury"),air=word("air","wind"),fire=word("fire","magma"),shock=word("shock","earth"),earth=not o.noEarth,spring=not o.noSpring,water=not o.noWater,
  flame=not o.noFlame,storm=not o.noStorm,bolt=not o.noBolt,nova=not o.noNova,chain=not o.noChain,rage=not o.noRage,bookFlame=o.bookFlame,bookStrength=o.bookStrength,bookGrace=o.bookGrace}
end
-- The ranks learned from a book are facts about the character: nothing gives them back, nothing takes them away.
D.books={bookFlame=29228,bookStrength=25361,bookGrace=25359}
local function knows(id)
 local ask=C_SpellBook and C_SpellBook.IsSpellKnown
 if type(ask)~="function" then return false end
 local ok,yes=pcall(ask,id)
 return ok and not (issecretvalue and issecretvalue(yes)) and yes==true
end
-- One list of priorities, whatever the talents: a line that needs a talent is not there without it.
function D.style() return "enhancement" end
function D.lists() return {"enhancement"} end
local known
for j,build in ipairs(class.builds) do if build.role=="enhancement" then known=known or j end end
function D.detect() return known end
-- His habits belong to no talent: new talents leave them alone, `all` gives back those of the page.
function D.auto(b,all)
 local o=b.options or {}
 if all then
  local learned={}
  for word in pairs(D.books) do learned[word]=o[word] end
  o=learned
 end
 o.style=nil
 b.options=o
end
function D.choose(b,j)
 b.talents=C.ParseTalentString(class.builds[j].code)
 b.options={}
 b.fallback=nil;b.needsTalents=nil;b.dpsVersion=1
end
-- What sits on his weapon today, by the number of the temporary enchant (spells_auto_gen.go, the misc of each rank). His usual
-- one says nothing, a bare weapon neither: it lasts half an hour, and he puts it back before a fight.
local sits={}
for word,ids in pairs({flametongue={5,4,3,523,1665,1666},frostbrand={2,12,524,1667,1668},rockbiter={29,6,1,503,1663,683,1664}}) do for _,id in ipairs(ids) do sits[id]=word end end
local live=M.live
function M.live(state,found)
 local b=live(state)
 -- Talents that nobody could read: a known build stands in, at level 60, for this role alone. The others keep their pieces.
 if b.fallback then
  b.fallback,b.talents,b.unreadable=nil,{},true
  local role=state and state.role or found or class.first
  if b.level==60 and class.engines[role]=="mana" then D.choose(b,known);b.fallback=known end
 end
 b.options={}
 for word,id in pairs(D.books) do if knows(id) then b.options[word]=true end end
 local ok,enchant=pcall(C.TemporaryEnchants)
 b.options.imbue=ok and sits[enchant or 0] or nil
 return b
end
-- The preparation of his page: what he drinks, eats and throws, and a stone beside his own enchant.
M.food={[13512]=true,[250067]=true,[12662]=true,[260814]=true,[13444]=true,[250341]=true,[250343]=true,[13454]=true,[13452]=true,[9088]=true,[6373]=true,[12217]=true,[12460]=true,[8410]=true,[12451]=true}
function D.oil() return 18262 end

-- ---- what the pages ask
-- The four imbues, as the poisons of a Rogue: what each one is, for the workshop (RoomPieces.lua).
local IMBUES={{nil,"windfury",16362},{"flametongue","flametongue",16342},{"frostbrand","frostbrand",16356},{"rockbiter","rockbiter",16316},{"none","bare"}}
function D.imbues()
 local list,sheet={},S.sheet or {}
 local more=sheet.talents and sheet.talents.elementalWeapons or 0
 -- Below level 60: those that he has learned, at their rank. The first one is what sits there unless he says otherwise (ShamanStrikes.lua).
 local rows=sheet.at and sheet.at<60 and D.known({level=sheet.at,unlearned=sheet.unlearned})
 local usual="windfury"
 if rows then for _,word in ipairs({"rockbiter","flametongue","windfury"}) do if not rows[word].none then usual=word end end end
 -- The attack power of two of them, once Elemental Weapons is counted (weapon_imbues.go).
 local power={windfury=(rows and rows.windfury.ap or 333)*(1+(({.13,.27,.40})[more] or 0)),rockbiter=(rows and rows.rockbiter.ap or 653)*(1+(({.07,.13,.20})[more] or 0))}
 local function add(word,value,spell)
  list[#list+1]={value=value,spell=spell,name=T("imbue."..word),text=T("imbue."..word..".text",power[word] and floor(power[word]+.5))}
 end
 for _,q in ipairs(IMBUES) do if q[2]==usual then add(usual,nil,rows and rows[usual].id or q[3]) end end
 for _,q in ipairs(IMBUES) do
  local word=q[2]
  if word~=usual and (not rows or word=="bare" or word~="windfury" and not rows[word].none) then add(word,q[1],rows and rows[word] and rows[word].id or q[3]) end
 end
 return list
end
function D.imbued(b) for _,q in ipairs(D.imbues()) do if (b.options or {}).imbue==q.value then return q end end end
function D.habits(b,flag,words)
 local has,many,out=b.talents,(DeltaSimDB.target.count or 1)>1,{}
 local function list(key,...)
  local values={}
  for j,q in ipairs({...}) do values[j]={q[1] or nil,T("play."..q[2])} end
  out[#out+1]=words(key,values)
 end
 local function add(key,negative,spell,plain,tip)
  local o=flag(key,negative,spell,plain)
  o.tip=tip and T(tip) or o.tip
  out[#out+1]=o
 end
 out[1]=words("imbue",{})
 for j,q in ipairs(IMBUES) do out[1].values[j]={q[1],T("play.imbue."..q[2])} end
 list("air",{false,"wind"},{"grace","grace"},{"none","none"})
 list("fire",{false,"magma"},{"searing","searing"},{"none","none"})
 add("noFlame",true,10448)
 if has.stormstrike then add("noStorm",true,17364) end
 if has.maelstromWeapon then add("noBolt",true,15208) end
 list("shock",{false,"earthShock"},{"frost","frostShock"},{"none","none"})
 add("noNova",true,408345,nil,"play.nova.strikes")
 if many and has.stormstrike and (has.elementalAlacrity or 0)>=3 then add("noChain",true,10605,nil,"play.chain.strikes") end
 add("noEarth",true,10442);add("noSpring",true,10497,nil,"play.spring.strikes")
 if has.waterShield then add("noWater",true,408510) end
 if has.rageOfTheFarseer then add("noRage",true,425336) end
 add("bookFlame",false,29228,true);add("bookStrength",false,25361,true)
 if (b.options or {}).air=="grace" then add("bookGrace",false,25359,true) end
 return out
end
-- One more of each statistic, to see what the next piece should bring (UI.lua).
local function wits(p,n) p.ap=p.ap+n*p.wit;p.sp=p.sp+n*p.mind;p.spellCrit=p.spellCrit+n*p.critPerInt;p.mana=p.mana+15*n end
D.weights={
 {label="Force",unit="For",delta=50,change=function(p) p.ap=p.ap+100*p.primaryMult end},
 {label="Agilité",unit="Agi",delta=50,change=function(p) local n=50*p.primaryMult*(p.perAgility or .0508);p.crit,p.agiCrit=p.crit+n,p.agiCrit+n end},
 {label="Intelligence",unit="Int",delta=50,change=function(p) wits(p,50*p.intMult) end},
 {label="Puissance d'attaque",unit="PA",delta=100,change=function(p) p.ap=p.ap+100 end},
 {label="Puissance des sorts",unit="PS",delta=50,change=function(p) p.sp=p.sp+50 end},
 {label="Critique",unit="%",delta=2,change=function(p) p.crit,p.spellCrit=p.crit+2,p.spellCrit+2 end},
 {label="Toucher",unit="%",delta=2,change=function(p) p.hit,p.spellHit=p.hit+2,p.spellHit+2 end},
 {label="Expertise",unit="%",delta=2,change=function(p) p.expertise=p.expertise+2 end},
 {label="Hâte",unit="%",delta=3,change=function(p) p.hasteMult,p.castSpeed=p.hasteMult*1.03,p.castSpeed*1.03 end},
}
-- What a comparison says of two profiles: field, word of Texts.lua (diff.), percentage, and the field that says it already.
D.lines={{"ap","power"},{"sp","sp"},{"fire","fact.fire"},{"nature","fact.nature"},{"frost","fact.frost"},{"strength","str"},{"agility","agi"},{"intellect","fact.int"},
 {"hit","hit",true},{"spellHit","sh",true,"hit"},{"crit","crit",true},{"spellCrit","sc",true},{"expertise","er",true},{"pierce","fact.pierce"},{"spirit","fact.spi"},{"mana","mana",false,"intellect"},{"mp5","fact.mp5"}}
-- His Intellect is counted where it goes: attack power, spell power, critical strikes, mana (Estimate.lua).
D.silent={intellect=true}
-- What is left to gain against this target: the blows from behind, then the spells.
function D.caps(p)
 local level=max(0,min(3,(p.target.level or 63)-(p.level or 60)))
 local gap=5*level-(p.mh and p.mh.skill or 0)
 return {{T("caps.techniques"),max(0,5+gap*(gap>10 and .2 or .1)-p.hit)},{T(p.target.front and "caps.avoid" or "caps.dodge"),max(0,5+.1*gap-p.expertise)+(p.target.front and max(0,5+5*level*(level>2 and .6 or .1)-p.expertise) or 0)},{T("caps.spells"),max(0,(level==3 and 17 or 4+level)-p.spellHit)},{T("caps.spellCrit"),p.spellCrit}}
end
-- The room of the preparation: what changes something for him.
local counts={ap=true,str=true,agi=true,int=true,spi=true,mp5=true,sp=true,fire=true,nature=true,frost=true,crit=true,sc=true,hit=true,sh=true,hr=true,cr=true,er=true,haste=true,speed=true,cast=true,arp=true,pierce=true,phys=true,mana=true}
local function serves(stats) for word in pairs(stats or {}) do if counts[word] then return true end end return false end
D.tips={"judgementOfWisdom"}
local helps={greaterBlessingOfKings=true,campFishBowl=true,windfuryTotem=true,flametongueTotem=true,judgementOfWisdom=true}
function D.help(name) return helps[name] or serves(db.buffs[name]) end
-- Three explosives start the global cooldown themselves: his list only throws one while it runs, so never these
-- (core/major_cooldown.go, getFirstReadyMCD). A fourth one asks for forty-five yards.
D.unthrown={[1127]=true,[1399]=true,[1402]=true,[276145]=true}
function D.drink(id,row)
 if D.unthrown[id] then return false end
 if D.potions[id] or row.damage or row.effect or row.flat or id==12217 or id==9088 or id==8956 or id==250951 or id==250953 then return true end
 return serves(row.stats) or row.mobs~=nil or row.zone~=nil
end
function D.charm(e) return e.flat~=nil or I.enchants[e.id]~=nil or serves(e.stats) end
-- An enchant that acts, in words: the short sentence of the page, else the note of the effect.
function D.tell(id,enchant) return enchant and (S.texts["enchant."..id] or S.note(info.enchTips[id])) or nil end
-- Sentences that take the place of those of who only strikes (Roles.lua): no pet, no ammunition, no poison, and spells that miss.
D.says={["tune.startTip"]="tune.startTip.caster",["ui.help"]="ui.help.caster",["target.capsTip"]="target.capsTip.both"}
-- What a real fight tells: a cooldown never used, and the names that the meter of the client gives to his blows.
D.cooldowns={{425336,"rageOfTheFarseer"},{16166,"lightningMastery"}}
local icons={["Lightning Bolt"]=15208,["Lightning Bolt overload"]=408438,["Chain Lightning"]=10605,["Chain Lightning overload"]=408438,["Earth Shock"]=10414,["Frost Shock"]=10473,["Flame Shock"]=10448,["Flame Shock burn"]=10448,
 ["Fire Nova"]=408345,["Magma Totem"]=10587,["Searing Totem"]=10438,Stormstrike=17364,["Windfury Weapon"]=16362,["Flametongue Weapon"]=16342,["Frostbrand Weapon"]=16356,["Windfury Totem"]=10614,
 ["Strength of Earth Totem"]=10442,["Grace of Air Totem"]=10627,["Mana Spring Totem"]=10497,["Mana Tide Totem"]=1325256,["Water Shield"]=408510,["Rage of the Farseer"]=425336,["Lightning Mastery"]=16166,
 ["Nature's Swiftness"]=16188,["Blood Fury"]=20572,Berserking=20554}
function D.icon(name,b)
 if (b.options or {}).bookFlame and (name=="Flame Shock" or name=="Flame Shock burn") then return D.books.bookFlame end
 return icons[name]
end
local metered={["Main Hand"]=0,["Windfury Weapon"]=439440,["Windfury Totem"]=10610,["Fire Nova"]=408428,["Magma Totem"]=10581,["Searing Totem"]=10436,["Flametongue Weapon"]=10444,["Frostbrand Weapon"]=16353,
 ["Lightning Bolt overload"]=408477,["Chain Lightning overload"]=408484}
function D.meter(name,b) return metered[name] or D.icon(name,b) end
-- What his sets change, in words, beside their statistics (Describe.lua).
D.setTexts={[1]={[4]="bonus.1.4"},[65]={[2]="bonus.65.2"},[122]={[3]="bonus.122.3"},[123]={[3]="bonus.123.3"},[141]={[3]="bonus.141.3"},[142]={[2]="bonus.142.2"},[161]={[3]="bonus.161.3",[4]="bonus.161.4"},
 [163]={[3]="bonus.163.3"},[181]={[5]="bonus.insight"},[182]={[5]="bonus.insight"},[1671]={[4]="bonus.insight"},[1675]={[4]="bonus.insight"},[186]={[5]="bonus.insightBlow"},[1669]={[4]="bonus.insightBlow"},
 [185]={[5]="bonus.bounty"},[1667]={[4]="bonus.bounty"},[187]={[5]="bonus.furiousStorm"},[1679]={[4]="bonus.furiousStorm"},[241]={[2]="bonus.241.2"},[501]={[3]="bonus.501.3"},[502]={[3]="bonus.502.3"},
 [527]={[2]="bonus.527.2",[4]="bonus.527.4"},[2071]={[2]="bonus.2071.2"},[2110]={[4]="bonus.2110.4",[5]="bonus.2110.5"},[2111]={[4]="bonus.2111.4",[5]="bonus.2111.5"},[2130]={[3]="bonus.2130.3"},[2136]={[5]="bonus.2136.5"}}
for id in pairs(D.slayer) do if db.setNames[id] then D.setTexts[id]={[3]="bonus.slayer"} end end
for id,n in pairs(D.shockCrit) do D.setTexts[id]=D.setTexts[id] or {};D.setTexts[id][n]="bonus.shocks" end
