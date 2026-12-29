-- What a leveling suggestion needs: a known way to get the piece, the level at which it is within
-- reach, and a number the class fights with. Goals.lua sorts them by place.
local S,M,db,D=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimSources
local W={ahead=5}
S.path=W
-- A suggestion must raise at least one number the class fights with. Stamina or Intelligence
-- alone would fill the list with cloth for casters. These are categories, not weights.
local offense=({
 ROGUE={dps=true,agi=true,str=true,ap=true,cr=true,crit=true,hr=true,hit=true,er=true,haste=true,speed=true,phys=true},
 HUNTER={dps=true,agi=true,str=true,ap=true,rap=true,cr=true,crit=true,rcrit=true,hr=true,hit=true,rhit=true,er=true,haste=true,speed=true,rspeed=true},
 -- His seals, his judgements and his Consecration are spells.
 PALADIN={dps=true,str=true,agi=true,ap=true,cr=true,crit=true,sc=true,hr=true,hit=true,er=true,haste=true,speed=true,sp=true,holy=true},
})[S.class and S.class.key] or {}
-- ---- an order and a filter, never a number on screen (docs/PROGRESSION.md). What a point of each statistic is worth to
-- somebody who levels: in attack power for who strikes, in spell damage for a caster, in healing for a healer. Strength
-- against attack power, or weapon damage against both, does not depend on the level. A percentage does: it is worth a
-- hundredth of what the character already does. That is why the weights of a raid are no use here.
-- What helps to hold behind a shield, in points of Stamina, from level 20, 30, 40 and 50 on: the middle of the outfits asked, with the time
-- that each number adds (F.outlasts, Foe.lua). The share of life in a point of Stamina shrinks with the levels, not what a dodge stops.
local shield={{20,armorValue=.026,def=.19,dodge=.09,parry=.07,block=.065,blockv=.65,hp5=.55},{30,armorValue=.031,def=.3,dodge=.14,parry=.11,block=.12,blockv=1,hp5=.63},
 {40,armorValue=.033,def=.42,dodge=.2,parry=.155,blockv=.65,hp5=.41},{50,armorValue=.032,def=.55,dodge=.26,parry=.21,block=.13}}
local basis={
 -- docs/VOLEUR-CHASSEUR-PALADIN.md, « Le Voleur avant le niveau 60 »: where each of his numbers comes from. One row for every
 -- way to fight: a sword or a dagger, Backstab, Hemorrhage or Mutilate, the fights of level 60 ask for the same pieces. Agility
 -- also dodges: 1.6 for the blows, a little more once a fight costs a meal. A point of his weapon's damage a second is
 -- worth ten, not fourteen: his attack power feeds two hands and what he ends with. His left hand strikes half as hard and
 -- misses more, until Dual Wield Specialization doubles it. Sinister Strike takes the whole blow of a slow weapon, a quick one
 -- poisons more often. Every technique rolls the effect of the right weapon again, nothing halves that of the left one, and
 -- armor stops few of them. types: what Hack and Slash makes of a weapon, a rank, in hundredths of all his blows: one more blow
 -- of an axe or a sword, critical strikes for a fist or a dagger, three hundredths of the armor for a mace.
 ROGUE={agi=1.6,str=1,ap=1,sta=.45,armorValue=.04,mh=10,oh=2.4,rates={cr=1.15,hr=.85,er=1.3,haste=.4},effect={mh=.9,oh=1.7},slow={mh={.5,3.4,early=true}},
  quiet={armorValue=true},talents={DualWieldSpecialization={oh=.6}},
  types={HackAndSlash={Mace={mh=1,oh=1,once=true},Sword={mh=.35,oh=.2},Axe={mh=.35,oh=.2},Fist={mh=.75,oh=.15},Dagger={mh=.75,oh=.15}}},
  {20,slow={mh={.5,3.4,early=true},oh={-.25,3.4}}},{45,agi=1.7}},
 -- docs/VOLEUR-CHASSEUR-PALADIN.md, « Le Chasseur avant le niveau 60 »: where each of his numbers comes from. His pet takes
 -- over all his critical strikes and all his hits, a tenth of his attack power: a hundredth of the blows is worth more than
 -- twice the usual one. The damage of his bow is worth nine of attack power, not fourteen: his attack power also feeds shots
 -- that do not read the bow, and the pet. talents: what one rank of a talent adds, once learned. Careful Aim turns Intellect
 -- into attack power, and the hawks of Summon Hawk strike with what the weapon in his hand adds to his attack power. Its
 -- effect waits for a blow that he does not give: worth nothing to him.
 HUNTER={agi=2.4,rap=1,ap=.05,int=.15,spi=.4,mp5=2,bow=9,mh=.4,oh=.1,rates={cr=2.3,hr=2.3},effect=0,talents={carefulAim={int=.21},summonHawk={mh=1.5}}},
 -- Who strikes with Survival: one point of attack power is one of each kind. The first one stays beside the enemy, with two
 -- weapons or a two-hander. His left hand strikes with the attack power too, and a quick weapon there opens Mongoose Bite more
 -- often. The second steps in for one blow between two shots: a heavy weapon, and a slow bow that leaves him the time to
 -- walk. Half of what a ranged hit or a ranged critical strike brings is lost for both.
 ["HUNTER.sv_melee"]={agi=1.9,str=.65,ap=.65,rap=.35,sta=.8,int=.15,spi=.4,mp5=2,bow=2,mh=8,oh=2.5,armorValue=.03,rates={cr=1.6,hr=2,rhit=.5,rcrit=.5},
  slow={mh={.4,3.4},oh={-2,3.4},bow={3,3,3}},quiet={armorValue=true},talents={carefulAim={int=.21}}},
 ["HUNTER.sv_weave"]={agi=2.2,str=.4,ap=.4,rap=.6,sta=.8,int=.15,spi=.4,mp5=2,bow=5,mh=6,oh=.1,armorValue=.03,rates={cr=1.5,hr=1.5,rhit=.5,rcrit=.6},
  slow={mh={1.5,3.4},bow={3,3,3}},quiet={armorValue=true},talents={carefulAim={int=.21}}},
 -- docs/VOLEUR-CHASSEUR-PALADIN.md, « Le Paladin avant le niveau 60 »: where his numbers come from. Seals, judgements and
 -- Holy Strike are of the Holy school, that no armor stops: one point of spell damage is worth nearly one of Strength.
 -- Champion of the Light turns his Intellect into spell damage from about level 38. The hit of a bow (rhit) only serves Hammer
 -- of Wrath and two of his judgements.
 PALADIN={str=2,agi=.9,ap=1,sp=2.2,holy=1.9,int=.3,sta=.7,spi=.5,mp5=2,rhit=2,mh=14,armorValue=.05,effect=1,slow={.55,4},
  rates={cr=1.4,hr=2,er=2.8},quiet={armorValue=true,spi=true},{20,sp=1.7,holy=1.4},{38,int=1},{40,agi=1.2,sp=2,holy=1.8}},
 -- What mana is worth to the four healers below level 60 is the middle that Dungeon.lua finds for a usual outfit and usual talents
 -- (tests/low_healer.py), between a group in danger and a quiet dungeon. Each of the two is as true as the other: W.tilt asks both.
 -- What fights ask at level 60 is another matter. Alone, a Paladin kills with the same spells as everybody.
 ["PALADIN.holy"]={heal=1,int=.45,spi=1.5,mp5=2.6,sp=.3,holy=.15,{30,int=.5,spi=1,mp5=3},{40,int=.6,spi=1.2,mp5=3.3},{60,int=2,spi=.8,mp5=2.3}},
 -- What helps to hold is `shield` above; the rest is his threat, that Holy damage makes.
 ["PALADIN.tank"]={sta=1,str=.25,agi=.1,ap=.08,sp=.3,holy=.3,armorValue=.014,def=.06,dodge=.03,parry=.02,block=.015,blockv=.25,hp=.067,hp5=.35,rhit=.3,mh=1.2,
  shield[1],shield[2],shield[3],shield[4],{20,agi=.2},{30,agi=.26},{40,str=.35,agi=.31},{50,agi=.34},
  -- A raid heals him and asks for threat: with these, the outfits that the reference gives to its tanks stand first.
  {60,str=.5,agi=.5,ap=.2,sp=.8,holy=.7,armorValue=.1,def=1.2,dodge=.7,parry=.6,block=.6,blockv=.5,hp5=.3,mh=3,rates={hr=4,er=4}}},
 -- docs/GUERRIER.md, « Avant le niveau 60 »: where each of his numbers comes from.
 WARRIOR={str=2,agi=1.2,ap=1,sta=1,mh=14,oh=6,armorValue=.05,spi=.5,rates={cr=1.8},quiet={armorValue=true,spi=true}},
 ["WARRIOR.fury"]={str=2,agi=1.2,ap=1,sta=1,mh=10,oh=4,armorValue=.05,spi=.5,rates={cr=1.8},quiet={armorValue=true,spi=true}},
 ["WARRIOR.tank"]={sta=1,str=.5,agi=.13,ap=.2,armorValue=.014,def=.06,dodge=.03,parry=.02,block=.02,blockv=.2,hp=.067,hp5=.35,mh=1.7,rates={cr=2.2,hr=2.2,er=2.2},
  shield[1],shield[2],shield[3],shield[4],{20,agi=.27},{30,agi=.35},{40,agi=.43},{50,agi=.49},
  {60,agi=.5,armorValue=.05,def=.5,dodge=.3,parry=.25,block=.15,blockv=.5,hp5=.3}},
 -- bow is the wand. Before level 40, casters let it finish what their mana does not: a point of its damage per second
 -- shoots for ten seconds of a fight, a point of spell damage goes into three spells.
 cast={sp=1,int=.5,spi=.3,bow=4,{40,bow=1}},
 heal={heal=1,int=.7,spi=.5},
 hold={sta=1,str=.5,agi=.5,ap=.2,armorValue=.1,def=1.2,dodge=.9,parry=.9,block=.6,blockv=.5,sp=.4,mh=3},
 -- A role whose numbers are its own. {20,...} is what changes from that level on.
 -- The claws of a Druid strike with the damage per second of his weapon, whatever its speed, in both forms (sim/druid/
 -- forms.go, and 218 blows out of 218 in EV-0268). One point is worth 14 of attack power for the blows, less once bleeds
 -- and bites, which only read the attack power, join them. Agility gives attack power to the cat alone, and nobody is a
 -- cat before level 20: until then it is a bear who fights.
 ["DRUID.cat"]={str=2,agi=.6,ap=1,feral=1,mh=14,phys=9,{20,str=2.1,agi=1.6,mh=10.5}},
 -- Measured as `shield` was. A point of defense is three points of armor too with Thick Hide, that nobody has whole before level 17.
 -- The form multiplies the armor of the pieces, and that one, by 2.8, by 4.6 from level 40.
 ["DRUID.bear"]={sta=1,str=.45,agi=.09,ap=.22,feral=.22,armorValue=.034,def=.04,dodge=.025,hp=.067,hp5=.3,mh=3,phys=1,{20,agi=.19,armorValue=.067,def=.33,dodge=.09,hp5=.52},
  {30,agi=.25,armorValue=.082,def=.46,dodge=.135},{40,agi=.29,armorValue=.126,def=.67,dodge=.19,hp5=.43},{50,agi=.34,armorValue=.127,def=.79,dodge=.27},{60,agi=.4,armorValue=.18,def=1,dodge=.25,hp5=.4}},
 -- Wrath is of Nature, Starfire and Moonfire of the Arcane: what helps one school helps a part of the spells.
 -- rates: against the usual spell below. A point of spell damage adds more to Wrath, for its size, than to a Fireball: one
 -- more hit in a hundred is worth half as many points.
 ["DRUID.balance"]={sp=1,arcane=.4,nature=.6,int=.4,spi=.2,rates={cr=.5,hr=.5,haste=.5}},
 -- Spirit brings mana back, and as much healing as points each time that a Rejuvenation ends, for who has Bloom. He kills with his
 -- spells too.
 ["DRUID.restoration"]={heal=1,int=.55,spi=1.2,mp5=3.1,sp=.25,talents={bloom={spi=.9}},{30,int=.65,spi=1.6,mp5=3.7},{60,int=1.4,spi=2,mp5=2.6,talents={}}},
 -- docs/CLASSES.md, « Le Chaman avant le niveau 60 »: where each number comes from. He strikes with one weapon. Talents
 -- that everybody takes change what a point brings: at level 17 one of Intellect is one of attack power (Mental
 -- Dexterity), at 35 some spell damage too (Mental Quickness), and Flurry makes a critical strike worth more. His shocks
 -- are spells. He is the one who is hit: armor counts as it does for a Warrior.
 ["SHAMAN.enhancement"]={str=2,agi=.6,ap=1,sp=1.3,nature=1,fire=.4,int=.4,spi=.8,mh=14,armorValue=.05,rates={cr=2,hr=2.3,er=2.2},quiet={armorValue=true},
  {17,int=1.3},{20,agi=1},{30,agi=1.4},{35,int=1.8}},
 -- Lightning is of Nature, Flame Shock alone of Fire. A spell that strikes twice as hard is half of one more spell, all of
 -- it once Elemental Fury has its five points. Up to level 34 he strikes three times in twenty seconds, when he spares his mana. The armor of a shield is worth something to who levels alone, a little.
 ["SHAMAN.elemental"]={sp=1,nature=.9,fire=.2,int=.4,spi=.3,mp5=1.2,mh=.5,armorValue=.003,rates={cr=.55,haste=.65},quiet={armorValue=true},{35,mh=0},{40,int=.5,rates={cr=.85,haste=.65}}},
 -- Half of what Spirit brings goes on during a fight (Mindfulness), and the globes of Water Shield give back a share of the whole
 -- pool. He kills with his spells too.
 ["SHAMAN.restoration"]={heal=1,int=.75,spi=1.8,mp5=3.8,sp=.25,armorValue=.003,quiet={armorValue=true},{60,int=1.8,spi=1,mp5=2.1}},
 -- A fight of a Priest lasts twenty seconds, fifteen of them with the wand: a point of its damage per second adds fifteen
 -- damage and more, a point of spell damage two. That stops with Shadowform, at level 40, for who takes it. Spirit Tap
 -- doubles the Spirit after each kill, so that a point of it saves more drinking than a point of Intellect. The
 -- wand of a healer only serves him alone.
 ["PRIEST.shadow"]={sp=1,shadow=1,int=.5,spi=.7,mp5=1,bow=7,{40,bow=1}},
 ["PRIEST.smite"]={sp=1,shadow=.5,int=.5,spi=.7,mp5=1,bow=7},
 ["PRIEST.disc"]={heal=1,int=.55,spi=1.1,mp5=3.3,bow=5,{30,int=.65,spi=1.4,mp5=3.7},{40,bow=3},{60,int=2.6,spi=1,mp5=3}},
 ["PRIEST.holy"]={heal=1,int=.55,spi=1.1,mp5=3.3,bow=5,{30,int=.65,spi=1.4,mp5=3.7},{40,bow=3},{60,int=2.6,spi=1,mp5=3}},
 -- docs/MAGE.md, « Avant le niveau 60 »: where each number comes from. The wand ends his first fights, less and less from
 -- level 20 on, when three spells kill. Some of his damage is Arcane, the free missiles of Missile Barrage: his school is
 -- worth nine tenths. Spirit works while he walks and drinks, sixteen times faster during Evocation: alone it saves more
 -- time than Intellect, which helps in a dungeon and against a pack. Precision, that everybody who levels in Frost takes,
 -- leaves nothing to miss up to two levels above him; Ignite adds to a critical strike. Each charge of Arcane Blast turns 12%
 -- of the Intellect into spell damage, and Arcane Meditation keeps half of the regeneration during a fight.
 ["MAGE.frost"]={sp=1,frost=.9,int=.4,spi=.4,mp5=1,bow=6,rates={hr=.3},{20,bow=2.5},{30,bow=1.5},{40,bow=1}},
 ["MAGE.fire"]={sp=1,fire=.9,int=.4,spi=.4,mp5=1,bow=6,rates={cr=1.2},{20,bow=2.5},{30,bow=1.5},{40,bow=1}},
 ["MAGE.arcane"]={sp=1,arcane=.9,int=.3,spi=.4,mp5=1,bow=6,{20,int=.5,bow=2.5},{30,int=.6,spi=.6,mp5=1.2,bow=1.5},{40,bow=1}},
 -- docs/DEMONISTE.md, « Avant le niveau 60 »: where each number comes from. His effects tick while the demon
 -- strikes and the wand shoots; then drained life takes the place of the wand, at level 30 for Affliction. Life Tap turns his life
 -- into mana, one for one: a point of Stamina is fifteen of it, like a point of Intellect. Suppression, that
 -- the way to level in Affliction takes first, leaves little to miss before the dungeons of level 60. Immolate is of Fire:
 -- grey for Affliction, whose other spells are all of Shadow, nearly everything for Destruction once Incinerate is there.
 -- Level 60: what a point adds to the raid builds of the reference in its own simulator (tools/weights_bench.go). Its page
 -- publishes none. The haste was measured again on 26 December 2026: his demon takes it too.
 ["WARLOCK.affliction"]={sp=1,shadow=.9,fire=.25,int=.3,spi=.3,sta=.3,mp5=.8,hp5=.6,bow=6,rates={cr=.6,hr=.4,haste=.3},quiet={fire=true},{15,bow=4.5},{20,bow=3},{25,bow=2},{30,bow=1},{40,bow=.5},{55,rates={cr=.6,hr=1,haste=.3}},
  {60,shadow=.95,fire=.05,int=.33,spi=.08,sta=.1,mp5=.3,hp5=.1,pierce=.8,rates={cr=1.3,hr=.95,haste=.7}}},
 ["WARLOCK.demonology"]={sp=1,shadow=.8,fire=.35,int=.3,spi=.3,sta=.3,mp5=.8,hp5=.6,bow=6,rates={cr=.7,haste=.4},{15,bow=4.5},{20,bow=4},{30,bow=2},{35,bow=1},
  {60,shadow=.6,fire=.45,int=.35,spi=.09,sta=.1,mp5=.3,hp5=.1,pierce=1.4,rates={cr=1.15,hr=1.55,haste=1.15}}},
 ["WARLOCK.destruction"]={sp=1,shadow=.7,fire=.45,int=.35,spi=.3,sta=.3,mp5=.8,hp5=.6,bow=6,rates={haste=.6},{15,bow=4.5},{20,bow=4},{30,bow=2},{40,shadow=.4,fire=.8,bow=1},
  {60,shadow=.35,fire=.67,int=.34,spi=.13,sta=.1,mp5=.3,hp5=.1,pierce=2.7,rates={cr=1.2,hr=1.35,haste=1}}},
}
-- The rows of the other classes are left behind.
for key in pairs(basis) do if key:find("^%u") and not (S.class and key:find(S.class.key,1,true)) then basis[key]=nil end end
local rated={cr=14,hr=10,haste=10,er=10}
local percent={hit="hr",rhit="hr",sh="hr",crit="cr",rcrit="cr",sc="cr",speed="haste",rspeed="haste",cast="haste",exp="er",dodgep="dodge",parryp="parry",blockp="block"}
local hands={[16]="mh",[17]="oh",[18]="bow"}
local known,scale,first
-- The same weights before what a level or a talent makes of them: what a point of Intellect is worth as mana alone.
local mere={}
-- What this class does not count and still looks at while it levels, written in grey beside a piece: it only tips the order
-- of a list.
local quiet={}
-- What a second of the effect of a weapon is worth beside a second of its blows, and what a point of its speed adds. The
-- effect of a bow counts whole: a quiver and talents multiply the shots, and armor takes as much away from them. The one of a
-- wand too: nothing multiplies it, and no armor stops it. A row can give a number for each hand.
local effect,slow,types
local function share(slot) return slot==18 and 1 or type(effect)=="table" and effect[slot==17 and "oh" or "mh"] or effect end
-- A Hunter has no roles, he has builds: does this one strike with the weapon in his hand? The destination of his talents says
-- it, else the talents that he learned (D.detect, ManaProfiles.lua): Predator's Edge at level 25, Strider Kick at 30. The
-- answer is that build: "sv_melee" stays beside the enemy, "sv_weave" steps in for one blow between two shots.
local aim={}
function W.strikes()
 if S.class.key~="HUNTER" then return false end
 local road=S.state and type(S.state.road)=="table" and S.state.road or {}
 local style=road.options and road.options.style
 if not style and type(road.code)=="string" then
  -- A code that he pasted, or a way of his own: its talents say it.
  if aim.code~=road.code then aim={code=road.code,style=S.class.builds[S.class.combat.detect(DeltaSimCharacter.ParseTalentString(road.code) or {})].style} end
  style=aim.style
 end
 style=style or S.live and S.live.options and S.live.options.style
 return (style=="sv_melee" or style=="sv_weave") and style
end
-- A Rogue strikes with any one-handed weapon, but Backstab, Ambush and Mutilate ask for a dagger in his right hand. Do his
-- talents, or where he takes them, live on these three? Sinister Strike leads the others, and wants a slow weapon there.
function W.dagger()
 if S.class.key~="ROGUE" then return false end
 local goal=S.companion and S.companion.target()
 local t=goal and goal.talents or S.live and not S.live.fallback and not S.live.unreadable and S.live.talents or {}
 return (t.Mutilate or 0)+(t.PuncturingWounds or 0)+(t.ImprovedAmbush or 0)>0
end
function W.weights()
 local role,key,level=S.roles.now,S.class.key,S.live and S.live.level or 60
 local kind=not role and "strike" or role.side=="kill" and (role.caster and "cast" or "strike") or role.side
 local row=role and basis[key.."."..role.key] or basis[W.strikes() and key.."."..W.strikes() or kind=="strike" and key or kind]
 local learned=S.live and not S.live.fallback and not S.live.unreadable and S.live.talents or {}
 -- Asked for each statistic of each piece: the same row, the same level and the same talents give the same weights.
 local way=role or W.strikes()
 -- A tank who asks what he deals looks for it first (Roles.lua, R.aim).
 local bold=role~=nil and kind=="hold" and level<60 and S.fought==role
 if known and known.row==row and known.way==way and known.level==level and known.bold==bold then
  local new
  for word,n in pairs(known.ranks) do if (learned[word] or 0)~=n then new=true;break end end
  if not new then return scale,first end
 end
 local ranks={}
 for word in pairs(row.talents or {}) do ranks[word]=learned[word] or 0 end
 for word in pairs(row.types or {}) do ranks[word]=learned[word] or 0 end
 -- A row has its weights by the name of the statistic, {20,...} for what changes from that level on, and these marks:
 -- rates, what a hundredth of the blows is worth beside the usual one, word by word; quiet, the numbers written in grey that
 -- still order two close pieces; effect and slow, for the weapons (W.extra); talents, what each rank of a talent adds to a
 -- weight; types, what it makes of a type of weapon.
 local w,mark={},{rates={},quiet={},effect=.5,slow={.4,3.4},talents={},types={}}
 local function lay(row) for word,v in pairs(row) do if mark[word]~=nil then mark[word]=v elseif type(word)=="string" then w[word]=v end end end
 lay(row)
 mere={int=w.int,spi=w.spi,mp5=w.mp5,mana=w.mana}
 for _,step in ipairs(row) do if level>=step[1] then lay(step) end end
 for talent,adds in pairs(mark.talents) do for word,v in pairs(adds) do w[word]=(w[word] or 0)+v*(learned[talent] or 0) end end
 -- What helps to hold then weighs what it does for who strikes: Strength is worth twice Stamina to a Warrior who kills, half of it to one who holds.
 if bold then for _,word in ipairs({"sta","hp","hp5","armorValue","def","dodge","parry","block","blockv"}) do if w[word] then w[word]=.25*w[word] end end end
 -- A wand is a weapon until the last level, like in Roles.lua.
 if role and level>=60 then w.bow=nil end
 if role and kind=="cast" then for _,word in ipairs({"arcane","fire","frost","holy","nature","shadow"}) do if role.count[word] then w[word]=w[word] or .8 end end end
 -- One hundredth of the blows of this level: the damage of a usual weapon and the attack power, or a usual spell.
 local one=(kind=="strike" and 14.6 or 8.3)*(level/60)^(kind=="strike" and 1.25 or 2.2)
 for word,points in pairs(rated) do w[word]=w[word] or one/points*(kind=="hold" and .3 or 1)*(mark.rates[word] or 1) end
 quiet,effect,slow,types=mark.quiet,mark.effect,mark.slow,nil
 for talent,by in pairs(mark.types) do if (learned[talent] or 0)>0 then types={rank=learned[talent],by=by,talent=talent} end end
 local main=0
 for _,v in pairs({w.str or 0,w.agi or 0,w.sp or 0,w.heal or 0,w.sta or 0}) do main=math.max(main,v) end
 for word,share in pairs({sta=.27,hp=.027,int=.1,spi=.1,mp5=.6,hp5=.4,mana=.005}) do w[word]=w[word] or share*main end
 for word,rating in pairs(percent) do w[word]=w[word] or (w[rating] or 0)*(rated[rating] or 12)*(mark.rates[word] or 1) end
 known,scale,first={row=row,way=way,level=level,bold=bold,ranks=ranks},w,main
 return w,main
end
-- Does this class look at a number that its role does not count?
function W.minds(word) W.weights();return quiet[word] or false end
-- What rises and what falls, each as so many points of the first statistic of the class. A weapon of a type that is not
-- trained yet is trained within the hour: that cost is written, not weighed. The third number is for the order alone:
-- what is written in grey and still helps this class. The effect of a weapon that the page tells counts too (Facts.lua).
-- fights: what is known at this level of one side, all that kills without another word (Beta.lua). It takes the place of the weights of
-- that side. What Agility gives to the blows of a tank is not in how long he holds: it stays, as critical strikes.
-- What a healer gives back counts his mana too (Dungeon.lua).
local function answers(said,side) return said~=nil and (side==said or said=="heal" and side=="mana") end
function W.balance(list)
 local w,one=W.weights()
 local up,down,more=0,0,0
 local fights=list and list.fights
 local said=fights and (fights.side or "kill")
 for _,fact in ipairs(list or {}) do
  local mine=not fact.neutral and answers(said,W.side(fact))
  if fact.delta and fact.key~="unskilled" and (not mine or said=="hold" and fact.key=="agi") then
   local v=0
   -- both: the same number for a second statistic, that the page writes once (Facts.lua).
   if mine then v=fact.delta*DeltaSimGrowth.agility(S.live.level)*(w.crit or 0)/one
   elseif fact.force then for _,q in ipairs(fact.parts) do v=v+q[2]*(w[q[1]] or .1*one)/one end
   elseif fact.both then v=fact.delta*((w[fact.key] or 0)+(w[fact.both] or 0))/one
   else v=fact.delta*(w[fact.key=="dps" and hands[fact.slot] or fact.key] or .1*one)/one end
   if fact.neutral then more=more+(quiet[fact.key] and v or 0) elseif v>0 then up=up+v else down=down-v end
  end
 end
 local told=said~="kill" and list and list.effect
 local v=fights and fights.delta/fights.rate or 0
 if v>0 then up=up+v else down=down-v end
 v=told and share(told.slot)*told.delta*(w[hands[told.slot]] or 0)/one or 0
 if v>0 then up=up+v else down=down-v end
 return up,down,more
end
-- What the numbers of a weapon do not say, for the order alone: the damage a second that its effect adds, when the
-- reference gives it (tools/gear.py), and what its speed decides, for who strikes with the whole of it.
-- The effect counts for half: techniques, talents and Strength multiply the blows, not what it deals (docs/GUERRIER.md). For
-- a Paladin who strikes it counts whole: his seals and his Holy Strike roll it again (sim/paladin/seal_of_righteousness.go).
-- rest: only what W.balance leaves out, an effect whose rate nobody gives and the speed.
local function heavy(i,hand)
 local row=slow[hand] or S.roles.now and S.roles.now.two and i.hand==4 and slow
 return row and (row.early or (S.live and S.live.level or 60)>=20) and row or nil
end
function W.extra(id,slot,rest)
 local i,w,one=db.items[id],W.weights()
 if not i or not i.low or not i.speed or i.speed<=0 then return 0 end
 local hand=i.ranged and "bow" or slot==17 and "oh" or "mh"
 local more=rest and not i.unrated and 0 or share(i.ranged and 18 or slot)*(i.proc or 0)
 -- The same damage a second in quicker blows: four tenths of what the speed lacks beside 3.4 for the techniques of Arms
 -- (docs/GUERRIER.md). Seal of Command strikes seven times a minute for most of a blow, however long the blow takes. A Hunter
 -- has a number for each hand, below zero when a quick weapon is better: what it is worth, where it stops, beside which speed.
 -- A Rogue has his own, early: Sinister Strike is there from the first level on.
 local pace=heavy(i,hand)
 if pace then more=more+pace[1]*(math.min(i.speed,pace[2])/(pace[3] or 3.4)-1)*(i.low+i.high)/2/i.speed end
 -- The type that a talent of this character rewards. What opens the armor does it once for both hands.
 local skill,other=types and not i.ranged and types.by[i.wt],S.live and db.items[S.live.gear[slot==17 and 16 or 17]]
 local talent=skill and not (skill.once and other and other.wt==i.wt) and types.rank*skill[hand]*(w.crit or 0) or 0
 return (more*(w[hand] or 0)+talent)/one
end
-- The reason that no statistic gives: a talent of this character rewards the type of this weapon, and not the type of the
-- one it replaces. The word of the sentence, the talent, and how much it gives in percent: the second list of numbers of the
-- talent is the armor that a mace ignores, the third the blows that an axe or a sword adds, the first the critical strikes.
local gives={Mace=2,Sword=3,Axe=3,Fist=1,Dagger=1}
function W.craft(new,old,slot)
 W.weights()
 local i,worn=db.items[new],db.items[old]
 local skill=types and i and not i.ranged and types.by[i.wt]
 if not skill or worn and worn.wt==i.wt then return end
 local other=S.live and db.items[S.live.gear[slot==17 and 16 or 17]]
 if skill.once and other and other.wt==i.wt then return end
 local talent=DeltaSimData.ranks[types.talent]
 return i.wt,talent.ids[types.rank],talent.e[gives[i.wt]][types.rank]
end
-- Is a weapon of a type that he never learned worth a trip to a weapon master, for who strikes with it? Its skill starts from
-- one, and rises within the hour: it has to bring more than a seventh of all that the worn weapon gives. Before level 10
-- everything changes too fast.
function W.errand(r,slot,suffix)
 if (S.live and S.live.level or 60)<10 then return false end
 local up,down=W.balance(r.list)
 return up-down+W.extra(r.id,slot,true)-W.extra(r.old,slot,true)>=math.max(1,W.measure(r.old,suffix,slot)/7)
end
-- Only what the role counts: ten points of Intellect do not make a ring for a Warrior.
local function gather(v,stats,w,role,by)
 if not stats then return v end
 for word,n in pairs(stats) do if not role or role.count[word] or quiet[word] then v=v+(w[word] or 0)*n*(by or 1) end end
 return v
end
-- The parts of a piece: its own statistics, those of a random suffix on top, and its blows. A one-handed weapon strikes with the main hand
-- unless the place says otherwise.
local function bare(id,i,w,role)
 local v=gather(0,i.stats,w,role)
 if role and (role.count.armorValue or quiet.armorValue) then v=v+(w.armorValue or 0)*(DeltaSimArmor[id] or 0) end
 return v
end
local function dressed(v,i,s,w,role) return gather(gather(v,s.stats,w,role,(i.points or 0)/10000),s.extra,w,role) end
local function blows(i,slot,w)
 return i.low and i.speed and i.speed>0 and (w[i.ranged and "bow" or (slot==17 or i.hand==3) and "oh" or "mh"] or 0)*(i.low+i.high)/2/i.speed or 0
end
-- The same measure for a whole piece, in one place of the character: which ones are worth comparing first.
function W.measure(id,suffix,slot)
 local i,w,one=db.items[id],W.weights()
 if not i then return 0 end
 local role=S.roles.now
 local v=bare(id,i,w,role)
 local s=i.suffix and db.suffixes[suffix]
 if s then v=dressed(v,i,s,w,role) end
 return (v+blows(i,slot,w))/one+W.extra(id,slot)
end
-- The random suffix with the best measure. A green can have twenty of them and a list has hundreds of greens: the piece itself is read once.
function W.finest(id)
 local i,w,one=db.items[id],W.weights()
 local role=S.roles.now
 local v,blow,more=bare(id,i,w,role),blows(i,nil,w),W.extra(id)
 local best,top
 for _,sid in ipairs(i.suffix) do
  local s=db.suffixes[sid]
  local n=s and (dressed(v,i,s,w,role)+blow)/one+more
  if n and (not top or n>top) then best,top=sid,n end
 end
 return best
end
-- ---- the answer in one look: better, worse, or nobody can say. What rises and what falls is weighed as above, and each weight
-- can be wrong by this share of itself. It was measured: 2 700 exchanges of pieces, played in the fights of level 60 for the
-- eighteen ways to fight that have some (tools/tilt.py, docs/PROGRESSION.md). What helps to hold on is worth nothing or
-- twice as much to who kills: that is for the player to say. Mana too depends on his fights. Hit stops counting at a cap.
-- For a healer, what comes back is worth little when somebody is in danger, and nearly twice the middle over a whole dungeon; what fills his
-- bar once is worth a fifth more in the first case, and a fifth less in the other (Dungeon.lua). They go wrong together: this is said of
-- their sum. At level 60 the fights count another mana, and all of it goes the same way (DRY).
local DRY,dry=.8,{int=-.2,spi=.8,mp5=.8,mana=-.2}
local doubts={str=.2,agi=.2,ap=.2,rap=.2,feral=.2,phys=.2,sp=.2,heal=.2,mh=.2,oh=.2,bow=.2,arcane=.3,fire=.3,frost=.3,holy=.3,nature=.3,shadow=.3,
 cr=.4,crit=.4,rcrit=.4,sc=.4,er=.4,exp=.4,haste=.4,speed=.4,rspeed=.4,cast=.4,hr=.8,hit=.8,rhit=.8,sh=.8,int=.6,spi=.6,mp5=.6,mana=.6}
local function doubt(word,side)
 local goal=S.roles.now and S.roles.now.side or "kill"
 -- What helps a tank to hold moves by so much with his outfit and his healer; what the rest is worth beside it is his to say.
 if goal=="hold" then return side=="hold" and .4 or .6 end
 return side=="hold" and 1 or doubts[word] or 1
end
-- The half of the gauge: five hundredths of what a character does, a seventh of what his pieces weigh.
local heft={}
local function half(base)
 local w,one=W.weights()
 if heft.base~=base or heft.scale~=w then
  local sum=0
  for _,slot in ipairs(M.slots) do if base.gear[slot] then sum=sum+W.measure(base.gear[slot],base.suffix[slot],slot) end end
  heft={base=base,scale=w,sum=math.max(sum,20/one)}
 end
 return heft.sum/7
end
-- One point of the first statistic in damage a second, when one of attack power brings so much (Beta.lua).
-- word: another statistic than attack power (Foe.lua). A point of it serves the blows and the shots of a Hunter: that is how it was measured, and
-- how W.tilt counts it.
function W.rate(power,word)
 local w,one=W.weights()
 local point=word and w[word] or S.class.key=="HUNTER" and w.ap and w.rap and w.ap+w.rap or w.ap or w.rap or one
 return math.max(1e-6,power*one/math.max(.05,point))
end
-- row is one of Facts.lua, id the new piece. gap: the balance. low and high: how far it goes when every weight is as wrong as it can
-- be, on the same side. full: the half of the gauge. sure: "gain" or "loss" when the whole of it is on one side. told: the same
-- before the effects that nobody reads.
function W.tilt(row,id,base)
 local w,one=W.weights()
 -- less and more: what can only lower the balance, or raise it. open: how wrong the weights can be. rest: what no statistic says.
 local gap,open,rest,less,more,stats,flow=0,0,0,0,0,0,0
 local heals=S.roles.now and S.roles.now.side=="heal"
 local signs,struck={},0
 local fights=row.list.fights
 local said=fights and (fights.side or "kill") -- the side that it answers for, whose weights it replaces
 local kills=said=="kill"
 local held=fights and fights.holds -- how long a tank would hold, when it is his damage that he asked for (Beta.lua)
 local function put(word,delta,side,none)
  -- The fights counted already what Intellect gives to the blows and to the spells: it is mana that is left.
  local v=delta*(kills and side=="mana" and mere[word] or w[word] or none or .1*one)/one
  gap=gap+v;stats=stats+v
  -- What the blows of a tank or of a healer are worth beside his number is his to say: nothing, or twice as much. It never turns it round.
  if heals and dry[word] then flow=flow+v*((S.live.level or 60)<60 and dry[word] or DRY) elseif (said=="hold" or said=="heal") and side=="kill" then flow=flow+v else open=open+(v*doubt(word,side))^2 end
  return v
 end
 local function aside(v) if v<0 then less=less-v else more=more+v end end
 for _,fact in ipairs(row.list) do
  if fact.delta and fact.key=="unskilled" then
   -- An hour of practice: the whole cost today, nothing once it is over.
   less=less-fact.delta*((w.hit or 0)+(w.crit or 0))/one
  elseif row.open=="guard" and fact.key=="armorValue" and said~="hold" and not held then
   -- Alone between two white pieces, armor decides.
   fact.weight=put("armorValue",fact.delta,"hold",.04*one);signs[fact.delta>0 and "up" or "down"]=true
  elseif fact.delta and fact.neutral then
   -- A hand that this role does not count still strikes for who holds a weapon in it.
   if fact.key=="dps" and fact.slot~=18 and not (S.roles.now and (S.roles.now.caster or S.roles.now.forms)) then aside(fact.delta*(w[hands[fact.slot]] or 0)/one) end
  elseif fact.delta then
   local side,v=W.side(fact),0
   if held and side=="hold" then v=fact.delta*(w[fact.key] or 0)/one -- only to tell which one says the most
   elseif answers(said,side) then
    if side=="hold" and fact.key=="agi" then put("crit",fact.delta*DeltaSimGrowth.agility(S.live.level),"kill",0) end
   elseif fact.force then for _,q in ipairs(fact.parts) do v=v+put(q[1],q[2],side) end
   elseif fact.both then v=put(fact.key,fact.delta,side,0)+put(fact.both,fact.delta,side,0)
   else v=put(fact.key=="dps" and hands[fact.slot] or fact.key,fact.delta,side) end
   if fact.key=="dps" then struck=struck+fact.delta end
   fact.weight=v
   signs[v>0 and "up" or v<0 and "down" or "none"]=true
  end
 end
 if fights then
  -- Three thousandths of the damage more or less are no error: nobody would feel them, and no answer is called wrong for them
  -- (tools/tilt.py).
  -- torn: how far a healer takes it, on the other side (Foe.lua), or the other end of his own dungeon (Dungeon.lua).
  local v=fights.delta/fights.rate
  gap=gap+v;rest=rest+math.max(0,fights.margin-.003*fights.dps,fights.torn or 0)/fights.rate;fights.weight=v
  signs[v>0 and "up" or v<0 and "down" or "none"]=true
 end
 -- It tempers the number that he asked for, and never turns it round either.
 if held then
  local v=held.delta/held.rate
  gap,stats,flow=gap+v,stats+v,flow+v
  signs[v>0 and "up" or v<0 and "down" or "none"]=true
 end
 local new,old=db.items[id],db.items[row.old]
 local slot=row.slot
 local hand=slot==18 and "bow" or slot==17 and "oh" or "mh"
 local function blows(i) return (i.low+i.high)/2/math.max(.1,i.speed or 1)*(w[hand] or 0)/one end
 local own=not kills and row.list.effect
 if own then
  local v=share(own.slot)*own.delta*(w[hands[own.slot]] or 0)/one
  gap=gap+v;rest=rest+math.abs(v)*.6
 end
 if slot>=16 and new and new.low and not kills then
  local v=W.extra(id,slot,true)-W.extra(row.old,slot,true)
  gap=gap+v;rest=rest+math.abs(v)
  if old and old.low and not (S.roles.now and (S.roles.now.caster or S.roles.now.forms)) then
   local most=math.max(blows(new),blows(old))
   -- The speed of a weapon always matters to some technique, even where no rule was measured for it. Who leaves a two-handed
   -- weapon for a single one also leaves the talents and the blows that asked for it, a quarter of what it strikes at most.
   if not heavy(new,hand) and new.speed and old.speed then rest=rest+.4*math.abs(math.min(new.speed,3.4)-math.min(old.speed,3.4))/3.4*most end
   if old.hand==4 and new.hand~=4 then less=less+.3*most elseif new.hand==4 and old.hand~=4 then more=more+.3*most end
  end
 end
 -- One weight is too high when another is too low: together they go wrong by less than their sum.
 open=math.sqrt(1.5625*open+flow^2)
 -- When every number goes the same way, how much each is worth does not change the answer: a fifth of it stays, at the least.
 if signs.up~=signs.down then open=math.min(open,.8*math.abs(stats)) end
 local low,high=gap-open-rest-less,gap+open+rest+more
 -- A weapon that strikes a twentieth harder and leaves a tank weaker, or the other way round: he chooses. So does his healer.
 if said=="hold" or said=="heal" then
  local held=db.items[base.gear[16]] or {}
  if fights.torn or said=="hold" and struck*fights.delta<0 and math.abs(struck)>.05*((held.low or 0)+(held.high or 0))/2/math.max(.1,held.speed or 1) then low,high=math.min(low,-1e-6),math.max(high,1e-6) end
 end
 local function side() return low>1e-9 and "gain" or high<-1e-9 and "loss" or nil end
 local told=side()
 -- An effect that nobody reads only helps who wears it: a weapon as much as the strongest effect that the reference knows. That of
 -- another piece can be worth anything: no balance is sure against it.
 local function hidden(i,at)
  if not i or not i.effects or i.stated and not i.mobs or i.proc and not i.unrated or fights and not fights.side and not S.roles.unread(at) then return 0 end
  return i.low and .18*blows(i) or math.max(half(base),1.5*math.abs(gap))
 end
 low,high=low-hidden(old,row.old),high+hidden(new,id)
 -- A sure answer fills its side with what it is, not with what it could be: the end of its dim part can leave the bar.
 local sure=side()
 return {gap=gap,low=low,high=high,full=math.max(half(base),1.25*math.abs(gap),sure and 0 or 1.06*math.max(math.abs(low),math.abs(high))),sure=sure,told=told}
end
-- What a random suffix is worth in W.measure: for each point of the piece that carries it, then what does not depend on them.
-- Nil for one that the reference does not know.
function W.suffix(sid)
 local s,w,one=db.suffixes[sid],W.weights()
 if not s then return end
 local role=S.roles.now
 local function sum(stats) local v=0;for word,n in pairs(stats or {}) do if not role or role.count[word] or quiet[word] then v=v+(w[word] or 0)*n end end;return v/one end
 return sum(s.stats)/10000,sum(s.extra)
end
-- A trade-off is worth showing, named as such, when what it brings clearly outweighs what it takes.
function W.useful(r,slot)
 -- Nothing is worn there: whatever counts, Stamina alone included, is better than an empty place.
 if r.bare and r.direction=="gain" then return true end
 if S.roles.now then return S.roles.useful(r,slot) end
 -- What its numbers say of the weapon of a class quest, that a weapon master teaches first (Facts.lua).
 local direction,open=r.direction,r.open
 if r.once then direction,open=r.once[1],r.once[2] end
 local fights=false
 for _,fact in ipairs(r.list or {}) do
  if fact.delta and fact.delta>0 and not fact.neutral and offense[fact.key] then fights=true end
 end
 if not fights or direction~="gain" and open~="mixed" then return false end
 local up,down=W.balance(r.list)
 return up>=1.25*down
end
-- Two questions about a trade-off: does it kill faster, does it hold longer. Signs only, no weights:
-- a side whose numbers disagree, armor included, has no answer. mana answers neither.
-- A class that has several roles sorts its numbers for each of them (Roles.lua): a healer heals before it kills.
local holds,mana={sta=true,hp=true,armorValue=true},{int=true,spi=true,mp5=true}
-- The word in front of each side. A Rogue has no mana: the rest is only the rest.
function W.word(side) return S.text("side."..(side=="mana" and S.class.key=="ROGUE" and "other" or side)) end
function W.side(fact)
 local role=S.roles.now
 if fact.key=="freeHand" then return "hold" end
 -- A second piece neither kills nor heals: it is what comes with the first one.
 if role then return fact.neutral and (fact.delta or fact.key=="mate" or fact.key=="bothHands" or fact.key=="spareHand") and fact.key~="armorValue" and "rest" or role.sides[fact.key] or "kill" end
 return holds[fact.key] and "hold" or mana[fact.key] and "mana" or "kill"
end
-- The names of what counts below level 60 on one side, for a class that has one way to be played: the words that have a
-- weight and are not written in grey, its weapon first.
local words={"agi","str","ap","rap","cr","hr","er","haste","arp","sta","hp","int","spi","mp5"}
function W.names(side)
 local w,out=W.weights(),{}
 if side=="mana" and S.class.key=="ROGUE" then return out end
 if side=="kill" then
  -- One that weighs less than a tenth of the other is not worth a word: the blade of a Hunter who shoots, without hawks.
  local a,b=w.bow or 0,w.mh or 0
  local bow,blade=a>0 and a>=.1*b and S.text("fight.bow"),b>0 and b>=.1*a and S.text("role.weapon")
  if bow and a>=b then out={bow,blade or nil} else out={blade or nil,bow or nil} end
 end
 for _,word in ipairs(words) do
  -- The attack power of a piece serves the blows and the shots of a Hunter: said once.
  if (w[word] or 0)>0 and word~="rap" and not W.minds(word) and not S.facts.grey(word) and W.side({key=word})==side then out[#out+1]=S.text((S.texts["role.stat."..word] and "role.stat." or "fact.")..word) end
 end
 return out
end
local ways={"kill","hold","mana"}
function W.ways() return S.roles.now and S.roles.now.ways or ways end
-- What stands against holding on: killing, or healing for a healer.
function W.job() return S.roles.now and S.roles.now.side=="heal" and "heal" or "kill" end
function W.sides(list)
 local out={}
 for _,fact in ipairs(list or {}) do
  local side=W.side(fact)
  if fact.delta and (not fact.neutral or side=="hold") then
   local way=fact.delta>0 and "gain" or "loss"
   out[side]=(out[side]==nil or out[side]==way) and way or "both"
  end
 end
 -- More armor and less life: one number says what they make together.
 local fights=list and list.fights
 local one=fights and (fights.side and fights or fights.holds)
 if one and (out[one.side] or one.side=="heal" and out.mana) and math.abs(one.delta)>one.margin and not one.torn then
  out[one.side]=one.delta>0 and "gain" or "loss"
  if one.side=="heal" then out.mana=nil end
 end
 return out[W.job()],out.hold,out.mana
end
-- The facts of a trade-off that has both sides, what the player is there for first. Nil otherwise.
function W.parted(row)
 if row.open~="mixed" and not row.weighed or not row.facts then return end
 local kill,hold,flow=W.sides(row.facts)
 if not (kill and (hold or flow and W.job()=="heal")) then return end
 local groups={}
 for _,name in ipairs(W.ways()) do
  local list={}
  for _,fact in ipairs(row.facts) do if W.side(fact)==name then list[#list+1]=fact end end
  if #list>0 then groups[#groups+1]={name=name,facts=list} end
 end
 return groups
end
function W.faction()
 local f=UnitFactionGroup and UnitFactionGroup("player")
 return f=="Alliance" and 1 or f=="Horde" and 2 or nil
end
-- Is gold enough to buy it? What a plain shop sells can change hands, or is white. A piece that binds when it is picked up
-- asks for a reputation, honor, tokens or a fishing contest, and so does one that names a reputation.
function W.shop(id)
 for _,src in ipairs(D.items[id] or {}) do if src[1]==7 or src[1]==8 then return false end end
 local i=db.items[id]
 return i~=nil and ((i.q or 0)<2 or S.insights.traded(id))
end
-- The level at which a class quest is given, when it is three levels or more from what its reward would say (the open
-- classic database, cmangos classic-db, and the guides of WoW Forever): the staves and the first wand of the Mage, the totem
-- of fire, the forms of the Druid, the shields of the Warrior, Verigan's Fist and the two blades that the Paladins of the
-- Horde receive for it, their cloak at 22 for the others, the ring of the Rogue, whose letter comes at 20 for an errand of
-- level 23 that he runs alone in Shadowfang Keep, the Whirlwind weapons, the Tempest's Weapons of the Shaman, then what each
-- class receives in the Sunken Temple. A step in a dungeon counts for its own level: the wands of the Mage ask for
-- a book of the Scarlet Monastery, whose library is at 34, what their item level says already; Celestial Power asks for the
-- power source of the Obsidian Sentinel, in Uldaman; the fragments of the Warlock's orb are on monsters of level 24 in
-- Blackfathom Deeps. Kroshius, whom he fights for a shard, is an elite of level 55, and a Doomguard Commander is only asked
-- for at level 60.
local given={[1861]=10,[1880]=10,[1882]=10,[1884]=10,[93797]=10,[1527]=10,[6124]=14,[6129]=14,[31]=16,[5061]=16,[1702]=20,[1824]=20,[1806]=20,[95126]=20,[95140]=20,[78093]=22,[78307]=23,[1792]=30,[1958]=39,[79442]=30,[96016]=30,
 [8232]=50,[8236]=50,[8249]=50,[8253]=50,[8257]=50,[8413]=50,[8418]=50,[8422]=50,[8425]=50,[9053]=50,
 [1740]=23,[7603]=52,[7583]=60}
-- The quests that one class alone receives, by the part of the quest log where they stand.
local classes={[-61]=true,[-81]=true,[-82]=true,[-141]=true,[-161]=true,[-162]=true,[-261]=true,[-262]=true,[-263]=true}
function W.classQuest(src) return src[1]==5 and (classes[src[2]] or given[type(src[5])=="table" and src[5][1] or src[5]]~=nil) or false end
-- Is it the reward of one of them? A weapon that they give is worth learning its type.
function W.given(id)
 for _,src in ipairs(D.items[id] or {}) do if W.classQuest(src) then return true end end
 return false
end
-- Level at which the piece is within reach. Nine catalog items in ten ask for their item level
-- minus five. Quest rewards often state level 1 or nothing, so the higher of the two is used. What a craftsman
-- makes is for sale: the level it states is the only one, 5 and 13 for the two Magic Wands instead of 10 and 18.
-- Plate is worn from level 40: 111 pieces ask for that level and a single one for less (39). A Hunter and a Shaman wear
-- leather until then, their trainers teach mail at 40 (warcraft.wiki.gg, abilities of the Hunter in WoW Forever). A polearm
-- is taught from level 20, whatever the piece says.
local heavy=(S.class and (S.class.key=="HUNTER" or S.class.key=="SHAMAN")) and 3 or 4
function W.late(id) return (DeltaSimHeavyArmor[id] or 0)>=heavy end
function W.reach(id)
 local i=db.items[id]
 local required=DeltaSimLevels[id]
 if not i or not i.ilvl then return nil,required end
 local level,made=i.ilvl-5
 for _,src in ipairs(D.items[id] or {}) do
  -- A quest that has several versions comes with the list of their numbers.
  local quest=type(src[5])=="table" and src[5][1] or src[5]
  if src[1]==5 and given[quest] then level=given[quest] elseif src[1]==4 and required and required>1 then made=required end
 end
 level=made or level
 if W.late(id) and i.ilvl>1 then level=math.max(level,40) elseif i.wt=="Polearm" then level=math.max(level,20) end
 return math.max(required or 0,level),required
end
-- An idol, a libram or a totem only has an effect, and no number says which one helps. This order was written by hand from the
-- effects of the reference (sim/druid/item_idols.go, sim/paladin/item_librams.go, sim/shaman/item_totems.go and items.go), for
-- each role, the best last. The sentence of each one is "relic." and its number. Two totems too close to call are left out of
-- the order.
-- The Paladin: four more seconds on a seal of thirty save an eighth of its casts, more than a twentieth of its mana. What only
-- serves at level 60 is there for his roles that nothing fights for: the healer, and the tank until Protection fights (PaladinTank.lua).
local relics={["PALADIN.retribution"]={249397,249442,22401},["PALADIN.holy"]={249442,22401,22400,22402,228175,279248,272436,23006},
 ["PALADIN.tank"]={249397,249442,22401,272435,23203,279247},
 ["DRUID.cat"]={263411,22397},["DRUID.bear"]={263411},["DRUID.balance"]={263411,249396,249441},["DRUID.restoration"]={263411,249396,22398},
 ["SHAMAN.enhancement"]={263412,249398,22395,272433,272432},["SHAMAN.elemental"]={249398,263412,228176,272433,23199},["SHAMAN.restoration"]={263412,22345,249398,23200}}
-- Has this role an order of its own, and does somebody know the worn one? A page that offers nothing can then say so.
function W.ranked(worn)
 local known=worn==nil
 for _,list in pairs(relics) do for _,one in ipairs(list) do known=known or one==worn end end
 return known and S.roles.now~=nil and relics[S.class.key.."."..S.roles.now.key]~=nil
end
-- How many steps above the worn one. Nil when it is no better, or when nobody placed one of the two.
function W.relic(id,worn)
 local mine=S.roles.now and relics[S.class.key.."."..S.roles.now.key]
 if not mine then return end
 local rank={}
 for n,one in ipairs(mine) do rank[one]=n end
 local steps=W.ranked(worn) and rank[id] and rank[id]-(worn and rank[worn] or 0) or 0
 return steps>0 and steps or nil
end
