"""« Comme en ce moment », in the preparation room: what the player carries becomes the preparation (Present.lua, Auras.lua).

    python tests/present.py            everything, or the names of functions
    python tests/present.py --draw     the room as well, in apercus/"""
import sys
import classes,display,logbook,modules,quests,ui

TOKENS=("ROGUE","HUNTER","PALADIN","WARRIOR","MAGE","PRIEST","WARLOCK","SHAMAN","DRUID")
CLIENT='''
-- The auras of the player: { spell, amount, who gave it }. secret hides one of them, as the client can.
auras,stones={},{}
hiddenValue=setmetatable({},{__index=function() error("a hidden value was read") end})
function issecretvalue(v) return v==hiddenValue end
local function aura(j)
 local a=auras[j]
 if not a then return nil end
 if a.secret then return hiddenValue end
 return {spellId=a[1],points=a[2] and {a[2]} or {},sourceUnit=a[3] or "party1",name="?"}
end
C_UnitAuras={GetBuffDataByIndex=function(unit,j) assert(unit=="player");return aura(j) end}
C_PaperDollInfo=C_PaperDollInfo or {}
C_PaperDollInfo.GetTemporaryEnchantmentInfo=function(slot) return stones[slot] and {enchantID=stones[slot]} or nil end
S,M,A=DeltaSim,DeltaSimProfiles,DeltaSimAuras
W,B=S.workshop,S.bench
function keys(t) local l={};for k,v in pairs(t or {}) do if v then l[#l+1]=tostring(k) end end;table.sort(l);return table.concat(l," ") end
function button(label) for _,c in ipairs(S.layout()) do if c.k=="hit" and c.fn then for _,o in ipairs(S.layout()) do if o.text==label and o.x>=c.x-1 and o.x<c.x+c.w and o.y>=c.y-8 and o.y<c.y+c.h then return c end end end end end
function press(label) local c=button(label);assert(c,"no button "..label);c.fn();S.Draw();assert(not S.lastDrawError,S.lastDrawError) end
function room() S.essential.lab("prep");S.Draw();mockDrain(60000);S.Draw();assert(not S.lastDrawError,S.lastDrawError) end
'''
def session(token):
    vm=classes.session(token,60)
    vm.execute(CLIENT,name="present client")
    vm.execute("start()");vm.execute("dress(level);reread();open();room()")
    return vm
def tables():
    """Every number of Auras.lua means something for the class that reads it."""
    for token in (*TOKENS,"DRUID.cat"):
        vm=modules.load(token)
        n=vm.execute('''
local db,A=DeltaSimCatalog,DeltaSimAuras
local buffs,dishes,stones=0,0,0
for _,list in ipairs({A.buffs,A.weaker}) do for id,key in pairs(list) do assert(db.buffs[key],key);buffs=buffs+1 end end
for id in pairs(A.buffs) do assert(not A.weaker[id],id) end
-- A lower rank gives less than the one of level 60, word by word. Every bonus of the world does something, and no word of it is unknown.
for id,key in pairs(A.weaker) do for word,n in pairs(A.ranks[id] or {}) do assert(n>0 and n<=(db.buffs[key][word] or n),id.." "..word) end end
local words={all=1,quick=1,swift=1,hurt=1,str=1,agi=1,sta=1,int=1,spi=1,armor=1}
for id in pairs(A.world) do assert(A.ranks[id] or A.times[id],id);assert(not A.weaker[id] and not A.buffs[id] and not A.drinks[id],id) end
for id,row in pairs(A.times) do assert(A.world[id],id);for word,n in pairs(row) do assert(words[word] and n>0 and n<=15,word) end end
for id,item in pairs(A.drinks) do if db.consumes[item] then dishes=dishes+1 end end
for _,list in pairs(A.meals) do for j,q in ipairs(list) do assert(not list[j-1] or list[j-1][1]<=q[1]);if db.consumes[q[2]] then dishes=dishes+1 end end end
for _,item in pairs(A.stones) do if db.consumes[item] then stones=stones+1 end end
-- What the reference's page prepares can be read back on the player.
local back={}
for id,item in pairs(A.drinks) do back[item]=true end
for _,list in pairs(A.meals) do for _,q in ipairs(list) do back[q[2]]=true end end
local lost={}
for item in pairs(DeltaSimProfiles.food or {}) do local x=db.consumes[item];if x and not back[item] and x.kind~=1 and x.kind~=5 and x.kind~=12 then lost[#lost+1]=x.name end end
assert(#lost==0,table.concat(lost,", "))
for key in pairs(DeltaSimProfiles.raid) do local found;for _,k in pairs(A.buffs) do found=found or k==key end;assert(found or key=="manaTideTotems" or key=="judgementOfWisdom",key) end
return {buffs,dishes,stones}''')
        assert n[1]>140 and n[2]>150 and n[3]>=18,(token,n[1],n[2],n[3])
    print("The auras of nine classes: every number has its buff, its dish or its stone, and a whole raid can be read back OK")
def rogue():
    """A Rogue in his raid: the group, his bags, the poisons. One press, one step back, the same numbers as by hand."""
    vm=session("ROGUE")
    vm.execute('''
local function now()
 local seen=S.present.read()
 local text,wears=S.present.say(seen)
 local b=M.copy(S.sheet)
 if wears then S.present.wear(b,seen) end
 return b,text,wears,seen
end
-- Nobody helps him.
local b,text,wears=now()
assert(wears and keys(b.buffs)=="" and keys(b.consumes)=="" and text==S.text("prep.nowBare"),text)
-- A raid before the pull. The Gift, the greater blessings, a totem, an elixir, a steak of 20, and a stranger's aura.
auras={{21850,16},{25898,10},{25916,185},{10612},{25362,86},{17538,25},{1248420,20},{16329,40},{999999,5},{11551,115}}
b,text,wears,seen=now()
assert(keys(b.buffs)=="battleShout greaterBlessingOfKings greaterBlessingOfMight2 markOfTheWild strengthOfEarthTotem2 windfuryTotem",keys(b.buffs))
assert(b.consumes[13452] and b.consumes[12460] and (b.consumes[250072] or b.consumes[250069]) and seen.help==6 and seen.drunk==3,keys(b.consumes))
assert(text==S.text("prep.nowDone",6,3),text)
-- The dish is the one of that amount: 5 points are not 20. Without its amount, no dish is supposed.
auras={{1248420,5}};b=now();local only=next(b.consumes);assert(only and not next(b.consumes,only) and only~=250072 and only~=250069,only)
auras={{1248420}};b,text=now();assert(keys(b.consumes)=="" and text==S.text("prep.nowBare"))
-- A lower rank counts for what it gives: its number stays on the sheet.
auras={{8907,11}};b,text=now();assert(b.buffs.markOfTheWild==8907 and text==S.text("prep.nowDone",1,0),text)
-- The client hides: nothing changes, and a sentence says why. One hidden aura among others is left out.
auras={{17538,25,secret=true}};b,text,wears=now();assert(not wears and text==S.text("prep.nowHidden") and keys(b.buffs)==keys(S.sheet.buffs),text)
auras={{21850,16},{17538,25,secret=true}};b,text,wears=now();assert(wears and b.buffs.markOfTheWild and not next(b.consumes))
local read=C_UnitAuras.GetBuffDataByIndex
C_UnitAuras.GetBuffDataByIndex=function() error("forbidden") end;b,text,wears=now();assert(not wears and text==S.text("prep.nowHidden"))
C_UnitAuras.GetBuffDataByIndex=nil;b,text,wears=now();assert(not wears and text==S.text("prep.nowNothing"))
C_UnitAuras.GetBuffDataByIndex=read
''',name="present rogue")
    # The button itself, then the step back. In combat nothing is read.
    vm.execute('''
auras={{21850,16},{25898,10},{17538,25}}
local before,past=S.exchange.sign(S.sheet)..keys(S.sheet.buffs)..keys(S.sheet.consumes),#S.past
press(S.text("prep.now"))
assert(keys(S.sheet.buffs)=="greaterBlessingOfKings markOfTheWild" and keys(S.sheet.consumes)=="13452" and #S.past==past+1,keys(S.sheet.buffs))
local shown;for _,c in ipairs(S.layout()) do shown=shown or c.text==S.text("prep.nowDone",2,1) end;assert(shown,tostring(S.message))
mockDrain(200000);S.Draw()
W.undo();assert(S.exchange.sign(S.sheet)..keys(S.sheet.buffs)..keys(S.sheet.consumes)==before)
C_UnitAuras.GetBuffDataByIndex=function() error("read in combat") end
local lock=InCombatLockdown;InCombatLockdown=function() return true end
press(S.text("prep.now"));assert(S.message==S.text("prep.nowFight"),S.message)
InCombatLockdown=lock
''',name="present button")
    commands=display.checked_layout(vm,"present")
    if ui.FONTS:
        quests.bind(vm)
        ui.draw(None,"en-ce-moment",strict=True,commands=commands,dims=tuple(ui.s.extent()),scale=2,dry='--draw' not in sys.argv)
    print("Rogue: the raid, the elixir and the dish of the right amount, a lower rank, a hidden aura, a silent client, the button and its step back OK")
def world():
    """The bonuses that he gets in the world: read, named, on a tile that comes off and back, and without any effect on the boss of a raid."""
    for token in ("ROGUE","WARRIOR","MAGE","SHAMAN"):
        vm=session(token)
        vm.execute('''
C_Spell={GetSpellName=function(id) return ({[22888]="Rallying Cry of the Dragonslayer",[16609]="Warchief's Blessing",[23768]="Sayge's Dark Fortune of Damage",[24425]="Spirit of Zandalar"})[id] end}
auras={{22888},{16609},{23768},{24425},{10157,31}}
local function made(b) return M.build(b,DeltaSimDB) end
-- The first known build that his weapons allow.
for _,q in ipairs(DeltaSimPresets) do
 local b=M.copy(S.sheet);b.talents,b.needsTalents=DeltaSimCharacter.ParseTalentString(q.code or ""),nil
 if S.sheet.needsTalents and M.points(b.talents)==51 and not made(b).error then S.replace(b) end
end
DeltaSimDB.target.level=62
press(S.text("prep.now"))
assert(S.present.world(S.sheet.buffs)=="Rallying Cry of the Dragonslayer, Sayge's Dark Fortune of Damage, Spirit of Zandalar, Warchief's Blessing")
assert(S.message==S.text("prep.nowWorld",1,0,4) and S.sheet.buffs.rallyingCry==22888 and S.sheet.buffs.warchiefsBlessing==16609,S.message)
said=S.message
local bare=M.copy(S.sheet);for _,k in ipairs({"rallyingCry","warchiefsBlessing","sayge","spiritOfZandalar"}) do bare.buffs[k]=nil end
local zandalar=M.copy(bare);zandalar.buffs.spiritOfZandalar=24425
local x,y=made(bare),made(S.sheet)
assert(math.abs(y.hurt-1.1)<1e-12 and not x.hurt and y.spellCrit-x.spellCrit>=10 and ((y.hasteMult or 0)/(x.hasteMult or 1)>1.149 or y.castSpeed/x.castSpeed>1.149),tostring(y.spellCrit-x.spellCrit))
if y.strength then assert(y.strength>=math.floor(1.14*x.strength)) else assert(y.intellect>=math.floor(1.14*x.intellect)) end
-- All that he deals, a tenth more, fight by fight.
local dull=M.copy(S.sheet);dull.buffs.sayge=nil
local a,b=DeltaSimEngine.Run(made(dull),30,4),DeltaSimEngine.Run(made(S.sheet),30,4);assert(math.abs(b.dps/a.dps-1.1)<1e-9,b.dps/a.dps)
mockDrain(200000);S.Draw()
local function tile(name) for _,row in ipairs(W.rooms.prep.shown) do if row.name==name then return row end end end
local cry=assert(tile("Rallying Cry of the Dragonslayer"));assert(cry.text~="" and cry.text~=S.text("world.raid") and tile("Sayge's Dark Fortune of Damage").text==S.text("world.hurt",10) and tile("Spirit of Zandalar").text==S.text("world.all",15),cry.text)
for _=1,40 do if cry.value then break end;mockDrain(200000);S.Draw();cry=tile("Rallying Cry of the Dragonslayer") end
assert(cry.value and cry.value.delta>0,tostring(cry.error or B.blocked))
''',name="present world "+token)
        vm.execute('S.message=said;S.Draw()');commands=display.checked_layout(vm,"present-world")
        if ui.FONTS and token=="WARRIOR":
            quests.bind(vm);ui.draw(None,"bonus-du-monde",strict=True,commands=commands,dims=tuple(ui.s.extent()),scale=2,dry='--draw' not in sys.argv)
        vm.execute('''
local function made(b) return M.build(b,DeltaSimDB) end
local function tile(name) for _,row in ipairs(W.rooms.prep.shown) do if row.name==name then return row end end end
local bare,cry=M.copy(S.sheet),tile("Rallying Cry of the Dragonslayer")
for _,k in ipairs({"rallyingCry","warchiefsBlessing","sayge"}) do bare.buffs[k]=nil end
-- It comes off by its tile, and back with what was read.
W.rooms.prep.toggle(cry);S.Draw();assert(not S.sheet.buffs.rallyingCry and tile("Rallying Cry of the Dragonslayer"));W.rooms.prep.toggle(tile("Rallying Cry of the Dragonslayer"));assert(S.sheet.buffs.rallyingCry==22888)
-- The boss of a raid: the same outfit without those whose text says so, and the tiles say it as soon as the enemy changes. Spirit of Zandalar says
-- nothing of the kind, and counts there. A fight that he fought keeps what worked there.
S.fight.lastError=nil;DeltaSimDB.target.level=63;S.changed();S.Draw()
assert(tile("Rallying Cry of the Dragonslayer").text==S.text("world.raid") and tile("Spirit of Zandalar").text==S.text("world.all",15),tile("Rallying Cry of the Dragonslayer").text)
assert(S.same(made(S.sheet).stats,made(bare).stats) and not made(S.sheet).hurt and M.times(S.sheet,DeltaSimDB.target).all==1.15 and M.times(S.sheet,DeltaSimDB.target).quick==1)
DeltaSimDB.target.level=62;S.changed();S.Draw();assert(tile("Rallying Cry of the Dragonslayer").text~=S.text("world.raid"));DeltaSimDB.target.level=63;S.changed();S.Draw()
press(S.text("prep.now"));assert(S.message==S.text("prep.nowIdle",1,0,4,3),S.message);assert(tile("Rallying Cry of the Dragonslayer").text==S.text("world.raid"))
local lived=M.copy(S.sheet);lived.lived=true;assert(made(lived).hurt)
-- Inside a raid nothing of them is read. The whole raid of the workshop, or nothing at all, takes them away.
local inside=IsInInstance;IsInInstance=function() return true,"raid" end;press(S.text("prep.now"));assert(not S.sheet.buffs.rallyingCry and S.sheet.buffs.spiritOfZandalar==24425 and S.message==S.text("prep.nowWorld",1,0,1),S.message);IsInInstance=inside
press(S.text("prep.now"));assert(S.sheet.buffs.rallyingCry);press(S.text("prep.none"));assert(not S.sheet.buffs.rallyingCry and not tile("Rallying Cry of the Dragonslayer"))
-- A lower rank says what it gives as long as the reading stands: a whole raid, or its tile taken off then put back, is the one of level 60 again.
auras={{8907,11}};press(S.text("prep.now"))
local function mark() for _,row in ipairs(W.rooms.prep.shown) do if row.buff=="markOfTheWild" then return row end end end
local usual=S.describe.worn("buffs","markOfTheWild",S.describe.item({stats=DeltaSimCatalog.buffs.markOfTheWild}))
local low=mark();if low then
 assert(S.sheet.buffs.markOfTheWild==8907 and low.text:find("11",1,true) and low.text~=usual,low.text)
 press(S.text("prep.raid"));assert(S.sheet.buffs.markOfTheWild==true and mark().text==usual,mark().text)
 press(S.text("prep.now"));assert(mark().text==low.text);W.rooms.prep.toggle(mark());S.Draw();assert(not S.sheet.buffs.markOfTheWild and mark().text==usual)
 W.rooms.prep.toggle(mark());S.Draw();assert(S.sheet.buffs.markOfTheWild==true and mark().text==usual)
end
assert(not S.lastDrawError,S.lastDrawError)
''',name="present world "+token)
    print("Rallying Cry, the Warchief, a fortune, Zandalar: read, named, taken off and back, worth something but against the boss of a raid OK")
def beside():
    """A bonus that raises his damage raises his own blows: a pet or a demon has a multiplier of its own. A hawk takes that of its master
    (hunter/summon_hawk.go), and the brand is a blow of the demon (warlock/pets.go)."""
    for token,theirs,also in (("HUNTER",("Pet Attack","Claw","Bite"),"Hawk"),("WARLOCK",("Demon Attack","Firebolt","Lash of Pain","Demonic Brand"),"Demonic Brand")):
        vm=session(token);vm.globals().list=vm.table_from({n:True for n in theirs});vm.globals().also=also
        got=vm.execute('''
local b=M.copy(S.sheet);b.needsTalents=nil;local far={level=60,armor=3000}
local function run() local p=M.build(b,{duration=60,durationVariation=0,target=far});return not p.error and DeltaSimEngine.Run(p,60,5).abilities or {} end
local his,hers,found=0,0,{}
-- Every build: some give their companion away, few have the hawk or the brand.
for _,one in ipairs(S.companion.builds(true)) do
 b.talents,b.options=DeltaSimCharacter.ParseTalentString(one.code),{pet="Cat"};b.buffs.sayge=nil
 local plain=run();b.buffs.sayge=23768;local more=run()
 for name,v in pairs(plain) do if v.dps>0 then
  local k=more[name].dps/v.dps;assert(math.abs(k-(list[name] and 1 or 1.1))<1e-9,name.." "..k)
  found[name]=true;if list[name] then hers=hers+1 else his=his+1 end
 end end
end
assert(found[also],"no build has "..also)
return his.." "..hers''')
        his,hers=map(int,got.split());assert his>0 and hers>0,(token,got)
    print("A tenth more damage: his own blows, and none of his pet or of his demon OK")
def others():
    """What a class casts itself is no help from another. A stone, an oil and a scroll go where the class keeps them."""
    for token,own,key,stone,item in (("WARRIOR",11551,"battleShout",2506,18262),("HUNTER",20906,"trueshotAura",1643,12404),("PRIEST",1326168,"darkInspiration",2627,20750),("MAGE",23028,None,2627,20750),("WARLOCK",21850,None,1825,13701)):
        vm=session(token)
        vm.globals().own,vm.globals().key,vm.globals().stone,vm.globals().item=own,key,stone,item
        vm.execute('''
local function now() local seen=S.present.read();local b=M.copy(S.sheet);S.present.wear(b,seen);return b,seen end
local name=key or A.buffs[own]
auras={{own,20,"player"}};local mine=now()
auras={{own,20,"raid7"}};local his=now()
assert(his.buffs[name],name)
assert(not key or not mine.buffs[name],name) -- his own cry is in his rotation already
stones={[16]=stone};local b=now()
if M.stoneFits(DeltaSimCatalog.items[b.gear[16]],DeltaSimCatalog.consumes[item]) then assert(b.stones[16]==item,tostring(b.stones[16])) else assert(not b.stones[16]) end
-- A talent of the same name that only waits for his spell is no buff.
if name=="darkInspiration" then auras={{1326159,15,"player"},{1326159,15,"raid7"}};assert(not (now()).buffs[name]) end
-- The sheet still fights.
local p=M.build(b,DeltaSimDB);assert(not p.error,p.error)
''',name="present "+token)
    print("Warrior, Hunter, Priest, Mage, Warlock: their own aura left out, somebody else's counted, the stone on the weapon OK")
def staff():
    """Headmaster's Charge, carried by one raider in eleven when a boss is pulled: read on the player, and counted once for who wears the staff."""
    vm=session("MAGE")
    vm.execute('''
auras={{18264,20}};local B=M.copy(S.sheet);S.present.wear(B,S.present.read())
assert(B.buffs.headmastersCharge,keys(B.buffs))
local function int(staff,buff)
 B.gear[16]=staff;B.gear[17]=nil;B.buffs.headmastersCharge=buff or nil
 return M.build(B,{duration=60,durationVariation=0,target={level=63,armor=3731}}).intellect
end
local items,other=DeltaSimCatalog.items,nil
for id,item in pairs(items) do if item.wt==items[13937].wt and not item.effects and id~=13937 then other=math.min(other or id,id) end end
local bare,helped,own,both=int(other),int(other,true),int(13937),int(13937,true)
assert(helped-bare>=20 and helped-bare<=24,bare.." "..helped)
assert(own>bare and own==both,"the staff's own Intellect once: "..own.." "..both)
''',name="present staff")
    print("Headmaster's Charge is read on the player and its Intellect counts once OK")
def fight():
    """A real fight is played again with what he had on him, read at the start, or at the end when the client hid it."""
    vm=logbook.session("ROGUE",60)
    vm.execute(CLIENT,name="present client")
    vm.execute('''
boss={level=63,id=12017,name="Maître des éclairs"}
-- This client gives no talents: the first usual ones that go with his weapons, as if he had chosen them.
local style
for j=1,#DeltaSimPresets do
 local z,q=M.copy(S.sheet),M.preset(j,true)
 z.talents,z.options,z.needsTalents,z.fallback=q.talents,q.options,nil,nil
 if not style and not M.build(z,DeltaSimDB).error then style=q end
end
for _,b in ipairs({S.sheet,S.live}) do b.talents,b.options,b.needsTalents,b.fallback=M.copy(style.talents),M.copy(style.options),nil,nil end
local usual=keys(S.sheet.buffs)
local function last() return S.state.reviews[1] end
auras={{21850,16},{17538,25}}
-- He drinks Thistle Tea (its spell) and throws nothing.
battle{target=boss,seconds=60,casts={1752,1752,9512},swings={[0]=20,[1]=20},spells=dealt{[6603]=20000,[1752]=9000}}
local r=last()
assert(r.snapshot and r.carried and r.carried[1]==1 and r.carried[2]==1)
assert(keys(r.snapshot.sheet.buffs)=="markOfTheWild" and keys(r.snapshot.sheet.consumes)=="13452 7676",keys(r.snapshot.sheet.consumes))
assert(keys(S.sheet.buffs)==usual,"the sheet of the player does not move")
-- Hidden during the fight, open again after it.
local read,locked=C_UnitAuras.GetBuffDataByIndex,true
C_UnitAuras.GetBuffDataByIndex=function(unit,j) if mockCombat then return j==1 and hiddenValue or nil end return read(unit,j) end
auras={{25898,10}}
battle{target=boss,seconds=61,casts={1752},swings={[0]=20,[1]=20},spells=dealt{[6603]=20000,[1752]=9100}}
r=last();assert(r.carried and keys(r.snapshot.sheet.buffs)=="greaterBlessingOfKings" and keys(r.snapshot.sheet.consumes)=="",keys(r.snapshot.sheet.buffs))
-- Never readable: the preparation of the sheet, as before.
C_UnitAuras.GetBuffDataByIndex=function() return hiddenValue end
battle{target=boss,seconds=62,casts={1752},swings={[0]=20,[1]=20},spells=dealt{[6603]=20000,[1752]=9200}}
r=last();assert(not r.carried and keys(r.snapshot.sheet.buffs)==usual,tostring(r.carried and r.carried[1]).." "..r.duration.." "..keys(r.snapshot.sheet.buffs).." | "..usual)
C_UnitAuras.GetBuffDataByIndex=read
-- The number beside his is the one of that preparation.
auras={{21850,16},{17538,25}}
battle{target=boss,seconds=63,casts={1752,1752},swings={[0]=20,[1]=20},spells=dealt{[6603]=20000,[1752]=9000}}
real();press(T["real.compare"]);assert(S.busy,tostring(S.review.error));mockDrain(400000);S.Draw()
r=last();assert(r.model and r.model>0,tostring(S.review.error))
local d={duration=r.duration,durationVariation=0,target=M.copy(r.snapshot.target),rates=M.copy(DeltaSimDB.rates)}
S.encounter.normalize(d)
local z=DeltaSimEngine.Run(M.build(r.snapshot.sheet,d),r.n,S.seed)
assert(math.abs(z.dps-r.model)<1e-6,z.dps.." "..r.model)
local tip;for _,c in ipairs(S.layout()) do tip=tip or type(c.tip)=="string" and c.tip:find("1 du groupe, 1 de tes sacs",1,true) end;assert(tip,"the bars say it")
r.advice,r.warn=nil,nil;S.Draw();assert(texts():find("1 du groupe, 1 de tes sacs",1,true),"the page says it")
assert(not r.bare and not texts():find(S.text("real.blind"):sub(1,40),1,true),"nothing is unknown here")
-- He died before the end, and the client hid what he had: nothing on a dead player is no answer.
C_UnitAuras.GetBuffDataByIndex=function(unit,j) if mockCombat then return j==1 and hiddenValue or nil end end
local alive=UnitIsDeadOrGhost;function UnitIsDeadOrGhost() return true end
battle{target=boss,seconds=64,casts={1752},swings={[0]=20,[1]=20},spells=dealt{[6603]=20000,[1752]=9000}}
r=last();assert(r.duration==64 and not r.carried,"a dead player had nothing on him")
UnitIsDeadOrGhost,C_UnitAuras.GetBuffDataByIndex=alive,read
-- What he had is unknown: played with the preparation of the workshop, then with nothing but his poisons. The page gives both, and the reason.
M.prepareRaid(r.snapshot.sheet,true,S.state);assert(#keys(r.snapshot.sheet.buffs)>40)
S.review.choose(1);S.Draw();press(T["real.compare"]);mockDrain(400000);r.advice,r.warn=nil,nil;S.Draw()
assert(r.model and r.bare and r.bare<.9*r.model,tostring(r.bare).." "..tostring(r.model))
local bare=M.copy(r.snapshot.sheet);local coats=bare.poisons;M.prepareRaid(bare,false);bare.poisons=coats;assert(coats.mh and coats.oh)
local d={duration=r.duration,durationVariation=0,target=M.copy(r.snapshot.target),rates=M.copy(DeltaSimDB.rates)};S.encounter.normalize(d)
assert(math.abs(DeltaSimEngine.Run(M.build(bare,d),r.n,S.seed).dps-r.bare)<1e-6)
local shown=texts()
assert(shown:find(string.format("Entre %d et %d %%",math.floor(100*r.dps/r.model+.5),math.floor(100*r.dps/r.bare+.5)),1,true),shown)
assert(shown:find("de ce jour-là inconnues",1,true),shown)
-- A fight kept by the first versions: its white hits stand on one line with those of the simulation.
r.spells[6603],r.spells[0]=r.spells[0],nil;S.state.reviews=M.copy(S.state.reviews);S.review.choose(1);S.Draw()
local white=0;for _,row in ipairs(S.review.techniques(S.state.reviews[1])) do assert(row.id~=6603);if row.id==0 then white=white+1;assert(row.real>0 and row.model>0) end end;assert(white==1,white)
''',name="present fight")
    logbook.drawn(vm,"en-ce-moment")
    print("A real fight: what he carried at its start, or at its end when it was hidden, what he drank, the same number as by hand, and both ends when nobody knows OK")
def raiders():
    """At level 60, a boss of a raid places the player among real raiders of his talents; a dungeon, or a short fight, does not."""
    vm=logbook.session("ROGUE",60)
    vm.execute(CLIENT,name="present client")
    print(vm.execute('''
local R,crowd,out=S.beta,0,{}
for key,trees in pairs(R.raid) do for j,r in pairs(trees) do
 assert(T["folk."..key] and j>=1 and j<=3 and #r==7 and r[1]>=20,key..j)
 assert(r[2]<r[3] and r[3]<r[4] and r[5]<r[6] and r[6]<r[7] and r[5]<r[2] and r[7]<r[4],key..j)
 crowd=crowd+r[1];out[#out+1]=key.." "..j
end end
local boss={level=63,id=12017,name="Le boss"}
for j=1,#DeltaSimPresets do
 local q=M.preset(j,true);local z=M.copy(S.sheet);z.talents,z.options,z.needsTalents,z.fallback=q.talents,q.options,nil,nil
 if not M.build(z,DeltaSimDB).error and R.raiders(z) then for _,b in ipairs({S.sheet,S.live}) do b.talents,b.options,b.needsTalents,b.fallback=M.copy(q.talents),M.copy(q.options),nil,nil end;break end
end
local table_=assert(R.raiders(S.sheet),"the usual talents of a Rogue have their raiders")
local swings={[0]=20,[1]=20}
local function struck(name,seconds)
 mockEvent("ENCOUNTER_START",3491,name,9,20)
 battle{target=boss,seconds=seconds,casts={1752,1752},swings=swings,spells=dealt{[6603]=20000,[1752]=9000}}
 mockEvent("ENCOUNTER_END",3491,name,9,20,1)
 real();press(T["real.compare"]);mockDrain(400000)
 local r=S.state.reviews[1];assert(r.model and r.label==name,tostring(S.review.error).." "..tostring(r.label));return r
end
local folk=T["beta.folk"]:format(T["folk.ROGUE"])
local r=struck("Un raid",90);assert(r.raid and r.boss)
for share,word in pairs({[table_[4]+.01]="top",[table_[3]+.01]="high",[table_[2]+.01]="mid",[table_[2]-.05]="low"}) do
 r.dps=share*r.model;S.Draw();assert(not S.lastDrawError,S.lastDrawError)
 local said=T["raid.ratio."..word]:format(T["folk.ROGUE"],math.floor(share*100+.5))
 assert(texts():find(said,1,true) and texts():find(folk,1,true),said.."\\n"..texts())
end
return table.concat({"Real raiders: "..crowd.." outfits, "..#out.." roles; the four places"}," ")''',name="present raiders"))
    logbook.drawn(vm,"en-raid")
    vm.execute('''
local folk=T["beta.folk"]:format(T["folk.ROGUE"])
local function fight(name,number,seconds)
 mockEvent("ENCOUNTER_START",number,name,9,20)
 battle{target={level=62,id=9019,name=name},seconds=seconds,casts={1752,1752},swings={[0]=20,[1]=20},spells=dealt{[6603]=20000+seconds,[1752]=9000}}
 mockEvent("ENCOUNTER_END",number,name,9,20,1)
 real();press(T["real.compare"]);mockDrain(400000);S.Draw();return S.state.reviews[1]
end
-- The boss that hurries his raid, and one of a dungeon.
assert(S.beta.lone(53344) and not S.beta.lone(nil) and not S.beta.lone(1))
local r=fight("Le puits",53483,92);assert(r.boss and not r.raid and not texts():find(folk,1,true))
r=fight("Un donjon",1084,91);assert(r.boss and not r.raid and not texts():find(folk,1,true) and not texts():find(T["folk.ROGUE"],1,true),texts())
r=fight("Un raid court",53344,40);r.advice,r.warn=nil,nil;S.Draw();assert(r.raid and texts():find(folk,1,true) and texts():find(T["beta.short"],1,true) and not texts():find("en raid :",1,true),texts())
-- Simulated against something else than a boss alone, it is not the fight that was measured.
r.snapshot.target.count=3;S.Draw();assert(not texts():find(folk,1,true));r.snapshot.target.count=nil
-- The number of the character window says it too, for the preparation of a raid only.
S.context.apply("raid");mockDrain(60000);assert(S.beta.crowd(100) and S.beta.crowd(100):find("en raid",1,true))
S.context.apply("solo");mockDrain(60000);assert(S.beta.crowd(100)==nil)
''',name="present dungeon")
    # Who holds the boss stands among those who held it: his damage, whatever he asks of his pieces. The number of his window says it when it is a DPS.
    for token,role,name in (("WARRIOR","tank","WARRIOR.tank"),("DRUID","bear","DRUID.bear")):
        vm=logbook.session(token,60,role)
        vm.globals().name=name
        print(vm.execute(CLIENT+'''
local R=S.beta
for j=1,#DeltaSimPresets do
 local q=M.preset(j,true)
 if q.role=="tank" or q.role=="bear" then for _,b in ipairs({S.sheet,S.live}) do b.talents,b.options,b.needsTalents,b.fallback=M.copy(q.talents),M.copy(q.options),nil,nil end;break end
end
local table_=assert(R.raiders(S.sheet));assert(table_==R.raid[S.class.key].hold and #table_==7 and table_[1]>=20 and table_[2]<table_[3] and table_[3]<table_[4] and table_[7]<table_[4])
mockEvent("ENCOUNTER_START",53344,"Un raid",9,20)
battle{target={level=63,id=12017,name="Le boss"},seconds=90,casts={11601},swings={[0]=20,[1]=0},spells=dealt{[6603]=20000}}
mockEvent("ENCOUNTER_END",53344,"Un raid",9,20,1)
real();press(T["real.compare"]);mockDrain(900000)
local r=S.state.reviews[1];assert(r.model and r.raid,tostring(S.review.error))
r.dps=(table_[3]+.01)*r.model;S.Draw();assert(not S.lastDrawError,S.lastDrawError)
assert(texts():find(T["raid.ratio.high"]:format(T["folk.hold"],math.floor((table_[3]+.01)*100+.5)),1,true) and texts():find(T["beta.folk"]:format(T["folk.hold"]),1,true),texts())
S.context.apply("raid");mockDrain(60000)
S.roles.aim("hold");mockDrain(60000);assert(S.beta.crowd(100)==nil,"seconds are no DPS")
S.roles.aim("damage");mockDrain(60000);assert(S.beta.crowd(100):find(T["folk."..name],1,true))
return "Real "..name..": he has his place, and the sentence stands beside his damage alone OK"''',name="present tank"))
        logbook.drawn(vm,"en-raid-"+role)
    # The note under the bars has four lines: the sentence is whole, or left to the tooltip of the number.
    said=[]
    for token,role in (("ROGUE",None),("MAGE","fire"),("WARLOCK",None),("SHAMAN","enhancement"),("PRIEST","shadow")):
        vm=logbook.session(token,60,role)
        said.append(token+" "+vm.execute('''
local style
for j=1,#DeltaSimPresets do
 local z,q=M.copy(S.sheet),M.preset(j,true)
 z.talents,z.options,z.needsTalents,z.fallback=q.talents,q.options,nil,nil
 if not style and not M.build(z,DeltaSimDB).error then style=q end
end
for _,b in ipairs({S.sheet,S.live}) do b.talents,b.options,b.needsTalents,b.fallback=M.copy(style.talents),M.copy(style.options),nil,nil end
S.context.apply("raid");real();press(T["fight.title"]);mockDrain(900000);S.Draw()
local brief,all=S.beta.crowd(S.results.dps,true),texts()
assert(all:find(T["fight.from"],1,true))
return brief and (all:find(brief,1,true) and "says it" or "leaves it to the tooltip") or "has no raiders"''',name="present note"))
        logbook.drawn(vm,"note-"+token.lower())
    assert said[0]=="ROGUE says it",said
    print("The note of the fight: "+", ".join(said))
    print("A dungeon has no raiders beside it, a short fight no place among them, and a raid says it beside its DPS OK")
if __name__=='__main__':
    names=[a for a in sys.argv[1:] if a in globals()]
    for test in [globals()[a] for a in names] or (tables,rogue,world,beside,others,staff,fight,raiders):test()
    print("As I am right now OK")
