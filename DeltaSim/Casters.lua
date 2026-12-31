-- What the classes that fight with spells read besides the shared tables: CasterProfiles.lua and CasterEngine.lua.
-- Numbers of WoWSims Forever e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb (MIT), written by hand in the layout of
-- tools/casters.py. tests/mage.py compares spells, talents, auras and effects with the spell rows of that revision, and
-- buffs, sets and drinks through the statistics of 254 sheets.
local class=DeltaSimClasses and DeltaSimClasses.active
if not class or not DeltaSimStage.enter("caster") then return end
local S={}
DeltaSimCasters=S
-- What a buff of the group gives, measured on a bare character. Only what counts for a spell.
S.buffs={
arcaneIntellect={int=31},
atieshDruid={mp5=11},
atieshMage={sc=2},
atieshWarlock={sp=33},
campChair={sc=2},
campEnchantedLute={int=13,spi=13,sta=13},
campFactionBanner={spi=32},
campIncenseCandle={int=25},
campManaWell={mp5=29},
greaterBlessingOfWisdom={mp5=36},
headmastersCharge={int=20},
leaderOfThePack={sc=3},
manaSpringTotem={mp5=30},
markOfTheWild={int=16,spi=16,sta=16},
moonkinAura={sc=3},
prayerOfSpirit={spi=40},
}
-- Sets: what each step adds to the one before, then what a spell triggers.
S.sets={
[81]={[3]={sp=23},[5]={sh=1}},
[122]={[2]={hr=5},[5]={sp=23}},
[181]={[3]={sp=18},[6]={mp5=8}},
[182]={[3]={sp=18},[6]={mp5=8}},
[183]={[3]={sp=18},[6]={mp5=8}},
[261]={[3]={sc=1}},
[343]={[2]={sp=23},[6]={sta=20}},
[387]={[2]={sta=20},[6]={sp=23}},
[388]={[2]={sta=20},[6]={sp=23}},
[421]={[3]={sc=2}},
[473]={[2]={sta=5},[3]={sc=1}},
[482]={[2]={sp=12}},
[485]={[2]={sta=5},[3]={sc=1}},
[520]={[3]={pierce=5},[5]={sp=23}},
[542]={[2]={sp=23},[6]={sta=20}},
[546]={[2]={sp=23},[6]={sta=20}},
[1671]={[3]={mp5=8},[6]={sp=23}},
[1972]={[3]={spi=10},[6]={sp=8}},
[2098]={[2]={sh=1},[4]={sp=14}},
[2133]={[3]={int=10}},
[2134]={[3]={spi=10}},
}
-- What a step adds against one kind of creature. times multiplies every hit.
S.against={
[241]={[2]={mob=3,stats={sp=53}}},
[536]={[3]={mob=8,times=1.02}},
[2098]={[4]={mob=4,stats={sp=21}}},
}
-- Steps that change a fight and are not counted.
S.unread={
[2133]={[4]=true},
[2134]={[4]=true,[5]=true},
}
-- on="miss": after a spell that misses. stacks: one more each time. taken: spell damage that the target takes, which
-- nothing of the caster raises. spent="hit": gone with the next spell that lands.
S.bonuses={
[122]={[3]={id=1299737,on="hit",chance=.139,icd=.01,now=true,kind="bolt",spell=1299735,bolts={{school="shadow",min=28,max=28}}}},
[181]={[5]={id=450527,on="cast",chance=.05,kind="mana",spell=450554,mana={200,200}}},
[182]={[5]={id=450576,on="cast",chance=.05,kind="mana",spell=450554,mana={200,200}}},
[503]={[5]={id=26128,on="miss",chance=1,kind="buff",spell=26129,stats={sh=5},stacks=4,dur=20}},
[526]={[6]={id=28771,on="hit",chance=.2,kind="buff",spell=28772,stats={taken=200},spent="hit",dur=30}},
[1671]={[4]={id=450527,on="cast",chance=.05,kind="mana",spell=450554,mana={200,200}}},
}
-- Drinks, stones and scrolls whose row in Catalog.lua lacks something, and what restores mana.
S.consumes={
[1181]={stats={spi=3}},
[1712]={stats={spi=7}},
[4424]={stats={spi=11}},
[7806]={stats={sta=2,spi=2}},
[7807]={stats={sta=2,spi=2}},
[7808]={stats={sta=2,spi=2}},
[8424]={stats={spi=25}},
[9264]={stats={shadow=40}},
[10306]={stats={spi=15}},
[11584]={stats={sta=2,spi=2}},
[13447]={stats={int=18,spi=18}},
[13511]={stats={mana=2000}},
[13813]={stats={spi=10}},
[16971]={stats={sta=12,spi=12}},
[17197]={stats={sta=2,spi=2}},
[17198]={stats={sta=2,spi=2}},
[17708]={stats={frost=15}},
[18284]={stats={int=-5,spi=25}},
[19318]={stats={spi=10}},
[20745]={stats={mp5=5}},
[20747]={stats={mp5=10}},
[249871]={stats={spi=1}},
[249872]={stats={spi=3}},
[249873]={stats={spi=5}},
[249874]={stats={spi=10}},
[249875]={stats={spi=15}},
[249876]={stats={spi=20}},
[250336]={stats={mp5=10}},
[250338]={stats={spi=25,sc=2}},
[250339]={stats={mp5=3}},
[250340]={stats={mp5=6}},
[250341]={stats={mp5=20}},
[250344]={stats={spi=3}},
[250345]={stats={spi=6}},
[250346]={stats={spi=10}},
[250347]={stats={spi=18}},
[250348]={stats={spi=25,sc=2}},
[274947]={name="Scroll of Imbue Lesser Flame",kind=13,icon="inv_10_inscription2_repcontracts_scroll_02_uprez_color2",only={"MAGE"},mask=1024,group="Imbue",effect=8700,stats={fire=4}},
[277485]={name="Scroll of Imbue Frost",kind=13,icon="inv_10_inscription2_repcontracts_scroll_02_uprez",only={"MAGE"},mask=1024,group="Imbue",effect=8709,stats={frost=8}},
[277493]={name="Scroll of Cat Familiar",kind=4,icon="inv_10_inscription2_repcontracts_scroll_02_uprez_color1",only={"MAGE"},group="Familiar",apart=true,stats={int=12}},
[277494]={name="Scroll of Imbue Accuracy",kind=13,icon="inv_10_inscription2_repcontracts_scroll_02_uprez_color4",only={"MAGE"},mask=1024,group="Imbue",effect=8711,stats={hr=5}},
[277497]={name="Scroll of Imbue Flame",kind=13,icon="inv_10_inscription2_repcontracts_scroll_02_uprez_color2",only={"MAGE"},mask=1024,group="Imbue",effect=8713,stats={fire=12}},
[277500]={name="Scroll of Imbue Greater Flame",kind=13,icon="inv_10_inscription2_repcontracts_scroll_02_uprez_color2",only={"MAGE"},mask=1024,group="Imbue",effect=8716,stats={fire=20}},
[277501]={name="Scroll of Imbue Greater Frost",kind=13,icon="inv_10_inscription2_repcontracts_scroll_02_uprez",only={"MAGE"},mask=1024,group="Imbue",effect=8717,stats={frost=20}},
[277502]={name="Scroll of Imbue Precision",kind=13,icon="inv_10_inscription2_repcontracts_scroll_02_uprez_color4",only={"MAGE"},mask=1024,group="Imbue",effect=8718,stats={cr=14}},
}
S.mana={
[2455]={low=140,high=180,category=4,cd=120},
[3385]={low=280,high=360,category=4,cd=120},
[3827]={low=455,high=585,category=4,cd=120},
[6149]={low=700,high=900,category=4,cd=120},
[12662]={low=900,high=1500,category=1153,cd=120},
[13443]={low=900,high=1500,category=4,cd=120},
[13444]={low=1350,high=2250,category=4,cd=120},
[18841]={low=900,high=1500,category=4,cd=120},
[20520]={low=900,high=1500,category=1153,cd=120},
}
-- Mana that Judgement of Wisdom gives, one landed spell in two.
S.wisdom=59
-- Pieces and enchants. on: "cast" once a cast is over, "hit" each direct spell that lands, "damage" the same when it
-- hurts. A rate per minute (ppm) counts the time of the cast, a second and a half at least. now: at once, without the
-- hundredth of a second that the game takes to answer. either: one bolt or the other, not both. versus: harder
-- against these creatures. ticks: damage over time sets it off too. share: how often it strikes the enemy, not oneself.
-- mob: against this kind of creature alone.
-- any: what a spell throws by itself, an overload, sets it off too (Can Proc From Procs). levels: a low rank sets it off less.
S.procs={
[5028]={{id=1326019,on="hit",ppm=2,kind="bolt",spell=1312330,bolts={{school="holy",min=56,max=56}}}},
[9419]={{id=1293980,on="hit",ppm=2.05,icd=.1,kind="bolt",spell=18083,bolts={{school="fire",min=64.17,max=89.83}}}},
[11750]={{id=1300781,on="hit",ppm=1.85,icd=.01,now=true,kind="bolt",spell=1300782,bolts={{school="fire",min=59.5,max=80.5}},versus={times=3,families={8}}}},
[17780]={{id=21978,on="hit",ppm=1.8,icd=.1,plain=true,kind="bolt",spell=27860,bolts={{school="shadow",min=112,max=112,speed=30}},mana={104,104}}},
[18321]={{id=1302190,on="hit",ppm=2.05,kind="mana",spell=1302191,mana={48,48}}},
[19288]={{id=23688,on="cast",chance=.03,kind="buff",spell=23684,stats={spi=150},dur=15}},
[21190]={{id=25906,on="hit",chance=.05,any=true,kind="buff",spell=25907,stats={sp=132},dur=10}},
[22268]={{id=1318931,on="hit",chance=.08,kind="buff",spell=1318930,stats={sp=35},against={mob=3,sp=35},dur=10}},
[22458]={{id=1300435,on="hit",ppm=1.6,icd=.01,now=true,kind="bolt",either=true,spell=1300437,bolts={{school="shadow",min=91,max=91,speed=20},{school="arcane",min=91,max=91,speed=20}}}},
[260205]={{id=1318159,on="damage",ppm=2.95,now=true,kind="bolt",spell=1265634,bolts={{school="arcane",min=69,max=81}},versus={times=2,families={1,2}}}},
[278229]={{id=1307315,on="hit",ppm=2,icd=1,now=true,kind="bolt",spell=1307288,bolts={{school="shadow",min=81.83,max=114.17,speed=35}},versus={times=3,mobs={8}}}},
[280032]={{id=1311505,on="damage",ticks=true,chance=.15,icd=3,now=true,share=.75,kind="bolt",spell=1315996,bolts={{school="nature",min=60,max=60}},versus={times=3,families={17}}}},
[278990]={{id=1309320,on="hit",ppm=2.15,icd=.1,mob=2,kind="bolt",spell=1309321,bolts={{school="shadow",min=367.89,max=416.11}}}},
[278304]={{id=1308128,on="hit",ppm=2.65,icd=.1,now=true,area=0,kind="bolt",either=true,spell=1308132,bolts={{school="nature",min=123.2,max=184.8,speed=35},{school="arcane",min=123.2,max=184.8}},versus={times=3,families={19}}}},
}
-- Pieces with an effect that changes no spell of a fight: the blow of a weapon or of a wand that nobody uses, attack
-- power, Mana Shield, Counterspell, lost control, armor, running, breath, mana on a kill, the spells of the enemy.
-- 4696 and 273137 are drinks: seated, out of combat (the first attribute of spells 1135 and 1291782 forbids them there). The
-- reference drinks the tankard in the middle of a fight.
S.idle={}
for _,id in ipairs({937,1155,2042,2280,4696,273137,5243,7710,9452,9483,12344,12532,15873,16391,16440,16540,17064,18396,18483,18850,18859,19601,19949,21180,21670,22870,22954,23041,
 23290,23570,209618,209623,249470,251534,272455,272505,272703,272749,274425,276631,276632,276743,280071,282632,287025}) do S.idle[id]=true end
-- Pieces that the file of a class reads by their number: they change a fight and hold no rule above.
S.read={}
-- What helps once the target is low: a share of its health, then the statistics.
S.low={
[278501]={under=.25,stats={sc=6}},
}
-- Used by hand. reach and from: no farther and no nearer than so many yards, or it stays in the bag. cast: the time it
-- takes, when nothing else is cast.
S.uses={
[744]={spell=12278,cd=300,reach=10,bolt={school="fire",min=75,max=75},every=1,count=5,versus={times=2,families={8}}},
[940]={spell=18820,dur=12,cd=600,stats={less=200}},
[7515]={spell=9253,cd=1800,mana={400,1200}},
[9397]={spell=1294025,cd=600,mana={300,340}},
[11832]={spell=15646,dur=10,cd=360,category=2554,categoryCd=10,stats={less=150}},
[11819]={spell=15604,cd=900,category=2554,categoryCd=10,mana={63,63},every=1,count=10,areas={[2]={times=2}}},
[11905]={spell=15712,cast=.5,from=8,cd=180,category=1141,categoryCd=10,bolt={school="physical",min=113,max=187,speed=20}},
[13143]={spell=17252,cd=1800,mana={22,22},every=5,count=360},
[13171]={spell=17283,reach=15,cd=90,category=1141,categoryCd=10,bolt={school="fire",min=210,max=210},versus={times=2,families={8}}},
[13965]={spell=1318944,dur=20,cd=300,category=1141,categoryCd=20,stats={sc=5},versus={times=2,families={10,11}}},
[13968]={spell=1287840,dur=20,cd=300,category=1141,categoryCd=20,stats={sh=7}},
[14134]={spell=18374,cd=120,reach=8,bolt={school="fire",min=25,max=25,plain=true},every=5,count=3},
[14152]={spell=18385,cd=300,mana={375,625}},
[18371]={spell=1302205,cd=420,category=2554,categoryCd=10,mana={125,125},every=1,count=10,stats={int=-60},dur=120},
[18820]={spell=23271,dur=15,cd=90,category=1141,categoryCd=15,stats={sp=175}},
[19339]={spell=23723,dur=20,cd=300,category=1141,categoryCd=20,stats={cast=33}},
[19950]={spell=24658,dur=20,cd=120,category=1141,categoryCd=20,step=17,count=12,falls=true},
[19959]={spell=24544,dur=20,cd=180,category=1141,categoryCd=20,only="MAGE",key="arcanePotency"},
[20525]={spell=24884,cd=180,mana={40,40},every=1,count=10},
[21473]={spell=26166,dur=30,cd=180,category=1141,categoryCd=30,stats={sp=50,pierce=100}},
[21891]={spell=26789,cd=180,bolt={school="fire",min=400,max=442}},
[22678]={spell=28200,dur=20,cd=60,category=1141,categoryCd=20,step=40,count=5},
[23027]={spell=28760,cd=180,mana={500,500}},
[23046]={spell=28779,dur=20,cd=120,category=1141,categoryCd=20,stats={sp=130}},
[219345]={spell=443265,cd=300,category=1141,categoryCd=12,bolt={school="fire",min=84,max=84},every=2,count=6},
[249469]={spell=1249110,dur=15,cd=300,category=1141,categoryCd=15,stats={frost=29,shadow=29},areas={[3]={times=2}}},
[270226]={spell=1287571,dur=15,cd=300,category=1141,categoryCd=15,stats={int=16,spi=16},areas={[1]={times=2,dur=2}}},
[272438]={spell=1291101,dur=20,cd=360,category=1141,categoryCd=20,stats={sc=5},spent="crit"},
[272439]={spell=1291103,dur=15,cd=360,category=1141,categoryCd=15,stats={spi=72}},
[284042]={spell=1321504,dur=20,cd=180,stats={spi=25}},
}
S.enchants={
[7941]={id=1231152,on="hit",chance=.07,icd=.1,kind="buff",spell=1231138,stats={sp=140},dur=20,mana={350,450}},
[7942]={id=1231163,on="hit",chance=.07,icd=.1,kind="buff",spell=1231162,stats={sp=70},dur=20,mana={350,450}},
[8216]={id=1248758,on="hit",chance=.35,icd=45,once=true,any=true,levels=true,kind="buff",spell=1299796,spirit=100,dur=10},
[8217]={id=1248806,on="damage",chance=.08,once=true,any=true,levels=true,noCrit=true,kind="sure",spell=1248806,dur=15},
}
if class.key=="MAGE" then
local C={}
S.class=C
-- talents={field={talent=effect}}: the effect of that talent, at its rank, changes this field of the spell. direct and
-- ticks multiply the damage, bonus adds to what a critical strike adds, cast and cd are thousandths of a second.
C.spells={
arcaneBlast={id=1239700,name="Arcane Blast",school="arcane",base=269,gain=0,spread=.1510204,coef=.429,share=15,cast=1.5,gcd=1.5,
 talents={direct={arcaneInstability=1},crit={arcaneImpact=1,incineration=1},bonus={arcaneMind=2}}},
arcaneMissiles={id=10212,name="Arcane Missiles",school="arcane",cost=595,gcd=1.5,dur=5,every=1},
arcaneMissilesBook={id=25345,name="Arcane Missiles",school="arcane",cost=655,gcd=1.5,dur=5,every=1},
arcaneWrath={id=1326082,name="Arcane Wrath",school="arcane",base=537,gain=0,spread=.201005,coef=1,cost=395,cast=3.5,gcd=1.5,cd=6,category=2601,speed=24,binary=true,
 talents={direct={arcaneInstability=1},crit={arcaneImpact=1},bonus={arcaneMind=2},cast={accelerant=1}}},
blink={id=1953,name="Blink",school="arcane",share=35,gcd=1.5,cd=15,category=44,dur=1},
blizzard={id=10187,name="Blizzard",school="frost",cost=1400,gcd=1.5,category=2518,dur=8,every=1,talents={cost={frostChanneling=1}}},
blizzardTick={id=1279949,name="Blizzard",school="frost",base=146,gain=0,coef=.042,
 talents={direct={arcaneInstability=1},bonus={iceShards=1}}},
coneOfCold={id=10161,name="Cone of Cold",school="frost",base=340,gain=3,spread=.08571429,coef=.129,cost=555,gcd=1.5,cd=10,category=50,binary=true,
 talents={direct={arcaneInstability=1,improvedConeOfCold=1},bonus={iceShards=1},cost={frostChanneling=1}}},
evocation={id=12051,name="Evocation",school="arcane",gcd=1.5,cd=480,dur=8,every=1},
fireBlast={id=10199,name="Fire Blast",school="fire",base=477,gain=16.5,spread=.1659575,coef=.429,cost=340,gcd=1.5,cd=8,category=19,
 talents={direct={arcaneInstability=1},crit={incineration=1,criticalMass=1},cd={improvedFireBlast=1}}},
fireball={id=10151,name="Fireball",school="fire",base=510,gain=0,spread=.2413793,coef=1,dot={tick=14,period=2,count=4},cost=395,cast=3.5,gcd=1.5,speed=24,
 talents={direct={arcaneInstability=1},ticks={arcaneInstability=2},crit={criticalMass=1},cast={accelerant=1}}},
fireballBook={id=25306,name="Fireball",school="fire",base=546,gain=0,spread=.2418879,coef=1,dot={tick=15,period=2,count=4},cost=410,cast=3.5,gcd=1.5,speed=24,
 talents={direct={arcaneInstability=1},ticks={arcaneInstability=2},crit={criticalMass=1},cast={accelerant=1}}},
flamestrike={id=10216,name="Flamestrike",school="fire",base=417,gain=6.8,spread=.2014388,coef=.157,cost=990,cast=3,gcd=1.5,dur=8,every=2,binary=true,
 talents={direct={arcaneInstability=1},crit={criticalMass=1,improvedFlamestrike=1}}},
flamestrikeTick={id=1279990,name="Flamestrike",school="fire",base=83,gain=0,coef=.032,
 talents={direct={arcaneInstability=1},crit={criticalMass=1,improvedFlamestrike=1}}},
frostbolt={id=10181,name="Frostbolt",school="frost",base=386,gain=11.6,spread=.07623319,coef=.814,cost=260,cast=3,gcd=1.5,speed=28,binary=true,
 talents={direct={arcaneInstability=1},bonus={iceShards=1},cast={improvedFrostbolt=1},cost={frostChanneling=1}}},
frostboltBook={id=25304,name="Frostbolt",school="frost",base=475,gain=0,spread=.07476635,coef=.814,cost=290,cast=3,gcd=1.5,speed=28,binary=true,
 talents={direct={arcaneInstability=1},bonus={iceShards=1},cast={improvedFrostbolt=1},cost={frostChanneling=1}}},
frostfireBolt={id=1237313,name="Frostfire Bolt",school="fire",also="frost",base=292,gain=0,spread=.1534091,coef=.814,dot={tick=19,period=3,count=3},cost=370,cast=3,gcd=1.5,speed=24,binary=true,
 talents={direct={arcaneInstability=1},crit={criticalMass=1},bonus={iceShards=1},cast={accelerant=1},cost={frostChanneling=1}}},
iceBarrier={id=13033,name="Ice Barrier",school="frost",cost=480,gcd=1.5,cd=30,category=471,dur=60,talents={cost={frostChanneling=1}}},
iceLance={id=1240047,name="Ice Lance",school="frost",base=145,gain=3.6,spread=.1666667,coef=.115,cost=160,gcd=1.5,cd=8,category=19,speed=38,binary=true,
 talents={direct={arcaneInstability=1},crit={incineration=1},bonus={iceShards=1},cost={frostChanneling=1}}},
missile={id=10274,name="Arcane Missiles",school="arcane",base=193,gain=4,coef=.286,speed=20,
 talents={direct={arcaneInstability=1},crit={arcaneImpact=1},bonus={arcaneMind=2}}},
missileBook={id=25346,name="Arcane Missiles",school="arcane",base=236,gain=0,coef=.286,speed=20,
 talents={direct={arcaneInstability=1},crit={arcaneImpact=1},bonus={arcaneMind=2}}},
pyroblast={id=18809,name="Pyroblast",school="fire",base=647,gain=0,spread=.2166874,coef=1,dot={tick=53,coef=.15,period=3,count=4},cost=440,cast=6,gcd=1.5,speed=24,
 talents={direct={arcaneInstability=1},ticks={arcaneInstability=2},crit={criticalMass=1}}},
scorch={id=10207,name="Scorch",school="fire",base=199,gain=3.8,spread=.1653543,coef=.429,cost=150,cast=1.5,gcd=1.5,
 talents={direct={arcaneInstability=1},crit={incineration=1,criticalMass=1}}},
}
-- Effects of each talent, rank by rank.
C.talents={
accelerant={{-100,-200,-300,-400,-500}},
arcaneConcentration={{2,4,6,8,10}},
arcaneImpact={{2,4,6}},
arcaneInstability={{1,2,3},{1,2,3},{1,2,3}},
arcaneMeditation={{17,33,50}},
arcaneMind={{2,4,6,8,10},{20,40,60,80,100}},
arcaneSubtlety={{-15,-30},{-8,-15}},
criticalMass={{2,4,6}},
fingersOfFrost={{1,2},{15,15}},
firePower={{1,2,3}},
frostChanneling={{-5,-10,-15}},
frostbite={{5,10,15}},
iceShards={{20,40,60,80,100}},
ignite={{8,16,24,32,40}},
improvedConeOfCold={{12,23,35}},
improvedFireBlast={{-1000,-2000}},
improvedFlamestrike={{5,10,15}},
improvedFrostbolt={{-100,-200,-300,-400,-500}},
improvedScorch={{33,67,100}},
incineration={{2,4,6,8,10}},
masterOfElements={{10,20,30}},
missileBarrage={{20,40}},
precision={{2,4,6}},
shatter={{17,33,50}},
wandSpecialization={{13,25}},
wintersChill={{5,5,5,5,5},{20,40,60,80,100}},
}
-- Auras: seconds, stacks, points of each effect.
C.auras={
agate={id=5405,mana={375,425}},
arcaneCharge={id=400573,dur=18,stacks=4,e={12,100}},
arcanePotency={id=24544,dur=20,e={5,50}},
arcanePower={id=12042,dur=15,cd=180,e={30,30,30}},
arcaneWrath={id=1326082,e={5}},
citrine={id=10057,mana={775,925}},
clearcasting={id=12536,dur=15},
coldSnap={id=12472,cd=600},
combustion={id=11129,stacks=3,cd=180,category=1151},
combustionCrit={id=28682,stacks=10,e={10}},
elementalVulnerability={id=28771,chance=20},
enigma={id=26129,dur=20,stacks=4,e={5}},
evocation={id=12051,e={1500,100}},
evocationSet={id=28763,e={-60000}},
fingersOfFrost={id=400669,dur=15},
fireVulnerability={id=22959,dur=30,stacks=5,e={3}},
frigidPower={id=1326891,dur=60,e={15}},
heatingUp={id=400625,dur=20,stacks=3,e={-25}},
iceBarrier={id=13033,dur=60,e={5}},
iceLance={id=1240047,e={300}},
ignite={id=412538,dur=4,every=2},
jade={id=10052,mana={550,650}},
mageArmor={id=22783,e={50}},
manaflare={id=1301488,e={-60000,1,5}},
missileBarrage={id=400589,dur=15,e={-50,-500,-100}},
presenceOfMind={id=12043,cd=180,category=1151},
ruby={id=10058,mana={1000,1200}},
wintersChill={id=12579,dur=15,stacks=5,e={20,7}},
}
end
