-- What a character is before level 60, for the fights that are played there (docs/AVANT-60.md). At level 60 every number is
-- the one that the engines hold already, and none of them asks here.
-- The statistics of a Human without a piece, those of the original game: at level 60 they are the ones of WoW Forever
-- (sim/core/base_stats.go), and the Season of Discovery simulator of the same authors holds levels 25, 40 and 50 (wowsims/sod,
-- sim/core/base_stats.go, MIT). Between two of them, a straight line: never more than a point away.
local class=DeltaSimClasses.active
if not class then return end
local G={}
DeltaSimGrowth=G
local floor,max=math.floor,math.max
-- Level, then Strength, Agility, Stamina, Intellect, Spirit, health and mana of the class, the critical strike of one point of
-- Agility and of one point of Intellect, in percent.
local rows=({
 WARRIOR={{1,23,20,22,20,20,20,0},{25,54,39,50,23,28,274,0,.1111},{40,79,54,72,26,34,649,0,.0758},{50,98,66,90,28,39,1079,0,.0610},{60,120,80,110,30,45,1689,0,.05}},
 PALADIN={{1,22,20,22,20,21,28,60},{25,48,34,47,36,38,266,552,.1075,.0357},{40,70,46,67,49,52,621,987,.0741,.0246},{50,86,55,82,59,63,966,1257,.0606,.02},{60,105,65,100,70,75,1381,1512,.0506,.0167}},
 HUNTER={{1,20,23,21,20,21,46,65},{25,31,55,43,34,37,292,611,.0515,.0350},{40,40,81,61,46,49,667,1105,.0303,.0241},{50,47,102,74,55,59,1047,1420,.0234,.0197},{60,55,125,90,65,70,1467,1720,.0189,.0165}},
 ROGUE={{1,21,23,21,20,20,45,0},{25,40,57,38,25,30,318,0,.0952},{40,55,84,52,29,37,703,0,.0556},{50,67,106,63,32,43,1068,0,.0427},{60,80,130,75,35,50,1523,0,.0345}},
 PRIEST={{1,20,20,20,22,23,52,73},{25,25,26,30,53,55,302,497,.0769,.0457},{40,29,31,37,78,81,637,911,.0645,.0269},{50,32,35,43,98,102,972,1166,.0571,.0208},{60,35,40,50,120,125,1397,1376,.05,.0168}},
 SHAMAN={{1,21,20,21,21,22,40,55},{25,41,31,45,43,47,257,505,.0971,.0422},{40,58,40,63,61,67,610,975,.0717,.0262},{50,70,47,78,74,82,947,1255,.06,.0208},{60,85,55,95,90,100,1280,1520,.0508,.0169}},
 MAGE={{1,20,20,20,23,22,52,100},{25,23,25,28,55,53,315,481,.0720,.0475},{40,26,29,34,81,78,630,853,.0621,.0276},{50,28,32,39,102,98,955,1048,.0563,.0211},{60,30,35,45,125,120,1370,1213,.0514,.0168}},
 WARLOCK={{1,20,20,21,22,22,43,90},{25,28,30,35,50,52,279,498,.0909,.0429},{40,34,37,46,72,75,634,923,.0698,.0262},{50,39,43,55,90,94,979,1163,.0588,.0204},{60,45,50,65,110,115,1414,1373,.05,.0165}},
 DRUID={{1,21,20,20,22,22,44,60},{25,35,33,36,47,50,318,479,.1025,.0427},{40,46,43,49,67,72,683,854,.0719,.0260},{50,55,51,59,82,90,1038,1064,.0594,.0205},{60,65,60,70,100,110,1483,1244,.05,.0167}},
})[class.key]
-- Attack power that a level gives, before any Strength: so many for each, less the start. rap: the shots of a Hunter. The sheet of one at levels 42
-- and 43 takes 20 away, and so do eight real ones whose buffs are all known, to the point, from level 19 to level 35; none takes 10, as the reference
-- does at level 60.
local power=({WARRIOR={3,20},PALADIN={3,20},HUNTER={2,20,20},ROGUE={2,20},SHAMAN={2,20},DRUID={0,20}})[class.key] or {0,10}
-- What a people adds to the Human of the same class, at every level: Strength, Agility, Stamina, Intellect, Spirit.
local peoples={Human={0,0,0,0,0},Dwarf={2,-4,3,-1,-1},NightElf={-3,5,-1,0,0},Gnome={-5,3,-1,3,0},Orc={3,-3,2,-3,3},Undead={-1,-2,1,-2,5},Tauren={5,-5,2,-5,2},Troll={1,2,1,-4,1},
 HighOrderSkyborne={-3,4,-1,4,-3},WindshaperSkyborne={-4,3,0,-1,3}}
local words={"str","agi","sta","int","spi","hp","mana"}
-- The mana of a Hunter from level 13 to level 24, as real ones pay it: an Arcane Shot costs 11 % of it, a Multi-Shot 13.9 % (docs/AVANT-60.md).
-- The straight line from level 1 to level 25 gives him 5 to 15 % too much there, and is right from there on, to a point in a hundred.
local early=class.key=="HUNTER" and {[13]=264,[14]=300,[15]=318,[16]=346,[17]=374,[18]=391,[19]=427,[20]=454,[21]=473,[22]=518,[23]=542,[24]=566} or {}
-- What the sheet of the game says where the straight line is off by a point or more: characters read in the game, their pieces taken off. One
-- Hunter was read at levels 42, 43, 46 and 47: between two of them and up to level 50, a line through his own sheets. His mana grows by 30 a level.
local seen=({PALADIN={[42]={agi=47},[43]={str=74,agi=48}},HUNTER={[41]={agi=82,int=46,mana=1143},[42]={agi=83,int=46,mana=1180},[43]={agi=85,int=46,mana=1210},
 [44]={agi=87,int=47,mana=1240},[45]={agi=89,int=48,mana=1270},[46]={agi=91,int=49,mana=1300},[47]={agi=93,int=50,mana=1330},[48]={agi=96,int=52,mana=1360},
 [49]={agi=99,int=53,mana=1390}}})[class.key] or {}
local function around(level,k)
 local a,b=rows[1],rows[2]
 for i=2,#rows do a,b=rows[i-1],rows[i];if level<=b[1] then break end end
 if k and not a[k] then a,b=rows[2],rows[3] end
 return a,b,(level-a[1])/(b[1]-a[1])
end
-- Without a piece, a talent or a buff. The seven words above, and ap, rap. Asked for each profile: nobody writes in the answer.
local naked,who,when
function G.bare(race,level)
 if naked and who==race and when==level then return naked end
 local a,b,x=around(level)
 local people,t=peoples[race] or peoples.Human,{}
 for i,word in ipairs(words) do t[word]=(seen[level] and seen[level][word] or floor(a[i+1]+(b[i+1]-a[i+1])*x+.5))+(people[i] or 0) end
 if early[13] and level<25 then t.mana=early[level] or floor(65+(early[13]-65)*(level-1)/12+.5) end
 t.ap=power[1]*level-power[2]
 t.rap=power[3] and power[1]*level-power[3] or 0
 naked,who,when=t,race,level
 return t
end
-- Percent of critical strikes for a point of Agility, of Intellect. What one per cent costs grows in a straight line.
local function chance(level,k)
 if (rows[#rows][k] or 0)==0 then return 0 end
 local a,b,x=around(level,k)
 return 1/(1/a[k]+(1/b[k]-1/a[k])*x)
end
function G.agility(level) return chance(level,9) end
function G.intellect(level) return chance(level,10) end
-- What armor takes away from the blows of an attacker of this level: armor/(armor+this) (sim/core/spell_resistances.go).
function G.armor(level) return 400+85*level end
-- The armor of a creature, by level (CreatureStatsByLevel, sim/core/base_stats_auto_gen.go: the game's own table).
local creatures={20,21,46,82,126,180,245,322,412,518,545,580,615,650,685,721,756,791,826,861,897,932,967,1002,1037,1072,1108,1142,1177,1212,1247,1283,1317,1353,1387,1494,1607,1724,1849,1980,
 2117,2262,2414,2574,2742,2798,2853,2907,2963,3018,3072,3128,3183,3237,3292,3348,3402,3457,3512,3566,3622,3677,3731}
function G.creature(level) return creatures[max(1,math.min(#creatures,floor(level)))] end
-- What it deals in a second before any armor, by level (the same table). It strikes every two seconds. tools/warrior_ranks.py --check
-- reads it again.
local blows={.92,1.39,1.95,2.7,3.61,4.8,6.22,7.23,8.29,9.14,10.32,11.8,12.86,14.17,15.43,16.3,17.48,18.3,19.42,20.52,21.29,22.32,23.07,24.06,
 24.99,25.78,26.82,27.6,28.59,29.63,30.38,31.3,32.09,33.01,33.91,34.73,35.82,36.75,37.91,39.1,40.97,43.54,46.45,50.3,52.79,
 53.87,55.23,56.32,57.64,59.04,60.19,61.66,62.84,64.28,65.62,66.92,68.33,69.64,71.06,72.54,73.84,75.3,76.63}
function G.blows(level) return blows[max(1,math.min(#blows,floor(level)))] end
-- A creature strikes the player who faces it (p.target.front, unless p.target.strikes is false): the chance that he parries, and what is left of his own swing after
-- that, four tenths of a whole one less, never under two tenths (attack.go, applyParryHaste). Real fights show it.
function G.parry(p,gap)
 local s,T=p.stats or {},p.talents or {}
 return math.max(0,5-.2*gap+(T.deflection or T.Deflection or 0)+(s.parry or 0)/15+(s.parryp or 0)+.04*(s.def or 0))/100
end
function G.sooner(left,whole) return left>.2*whole and math.max(.2*whole,left-.4*whole) or left end
-- The last rank that this level can learn, in a ladder that gives the level of each one. Nothing yet: 0. book: the ranks from
-- there on come from a book of a raid.
function G.known(levels,level,book)
 local best=0
 for i=1,math.min(#levels,(book or 99)-1) do if levels[i]<=level then best=i end end
 return best
end
