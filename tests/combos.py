"""« Combinaisons » in the workshop (Combos.lua, RoomCombos.lua): the pieces that the player ticks, every way to wear them, the table from the
best to the worst. Nothing is worn, bought or moved in the game.

    python tests/combos.py            everything, or the names of functions
    python tests/combos.py --draw     its pages as well, in apercus/"""
import sys
import classes,ideal,quests,ui

SETUP='''
C,db=S.combos,DeltaSimCatalog
function open_() room();W.rooms.sets.view="combos";S.Draw();assert(not S.lastDrawError,S.lastDrawError) end
function pick(slot,...) for _,name in ipairs({...}) do local o=C.find(slot,name)[1];assert(o,"nobody is called "..name);if not C.on(slot,o.key) then C.toggle(slot,o.key) end end end
function play() C.start();assert(C.running(),C.reason);local n=0;while C.running() and n<400000 do advance();n=n+1 end;assert(not C.running() and not S.planner.lastError,S.planner.lastError);return C.results end
function names(q) local t={};for _,slot in ipairs(C.moving) do local i=db.items[q.base.gear[slot]];t[#t+1]=i and i.name or "-" end;return table.concat(t," + ") end
'''
def session(token="ROGUE",*more):
    vm=ideal.session(token,*more);vm.execute(SETUP,name="combos setup");vm.execute("open_()")
    return vm
def ranking():
    """Six trinkets, fifteen pairs: the table against each of them fought three thousand times with other draws."""
    vm=session()
    print("Rogue:",vm.execute('''
S.context.apply("raid");DeltaSimDB.durationVariation=0;open_()
local before=serialize(S.live.gear)
assert(C.count()==1 and not S.state.picks);C.start();assert(not C.running() and C.reason==S.text("combo.few"))
pick(13,"Hand of Justice","Blackhand's Breadth","Chained Essence of Eranikus","Weakness Analyzer")
assert(C.ticked(13)==6 and C.count()==15 and not C.reason,C.count())
local list=play();assert(#list==15 and serialize(S.live.gear)==before)
local ref=DeltaSimEngine.Run(M.build(L.baseline(),DeltaSimDB),3000,987654)
local best,seen,out=-1e9,{},0
for j,q in ipairs(list) do
 local r=DeltaSimEngine.Run(M.build(q.base,DeltaSimDB),3000,987654)
 local delta,margin=S.pairedDiff(ref.samples,r.samples,3000)
 q.real,best=delta,math.max(best,delta);if math.abs(delta-q.delta)>q.margin+margin then out=out+1 end
 assert(j==1 or list[j-1].delta>=q.delta);assert(not seen[names(q)],names(q));seen[names(q)]=true
 for _,slot in ipairs(M.slots) do assert(M.canEquip(q.base.gear,slot,q.base.gear[slot])) end
 if q.worn then assert(q.delta==0 and q.margin==0 and names(q)==db.items[S.live.gear[13]].name.." + "..db.items[S.live.gear[14]].name) end
end
-- Nineteen margins out of twenty hold; the first one is the best one, or its equal.
assert(out<=2,out.." lines out of their margin");assert(best-list[1].real<=list[1].margin,best.." "..list[1].real)
assert(list[1].tied and list[1].n==1000 and C.ties>=1 and not list[#list].tied)
-- One of them on the trial character, and back.
C.pick=2;S.Draw();press("Essayer cette tenue");for _,slot in ipairs(M.slots) do assert(S.sheet.gear[slot]==list[2].base.gear[slot]) end
S.undo();for _,slot in ipairs(M.slots) do assert(S.sheet.gear[slot]==S.live.gear[slot]) end
-- What is ticked stays with the character; what he wears is ticked until he says no.
assert(S.state.picks[13]);local worn=C.key(S.live.gear[13],S.live.suffix[13]);C.toggle(13,worn)
assert(not C.on(13,worn) and C.ticked(13)==5 and C.count()==10 and not C.results)
C.toggle(13,worn);C.clear();assert(not S.state.picks and C.count()==1 and C.on(13,worn))
-- Five thousand fights when two are nearly equal.
pick(13,"Hand of Justice","Blackhand's Breadth","Chained Essence of Eranikus");C.amount=5000;list=play();C.amount=1000
assert(list[1].n==5000,list[1].n)
return string.format("%s first, +%.1f give or take %.1f",names(list[1]),list[1].delta,list[1].margin)'''))
def hands():
    """What the game refuses is never in the table, a piece owned once is worn once, and a weapon for two hands leaves the other one empty."""
    vm=session("PALADIN",1)
    vm.execute('''
S.context.apply("solo");open_()
local function has(id,slot) for _,q in ipairs(C.outfits(L.baseline())) do if q.base.gear[slot]==id then return true end end end
-- A ring that nothing forbids to wear twice, once it is there twice.
local ring,only
for id,i in pairs(db.items) do if i.kind==11 and not i.suffix and not i.leveling and i.ilvl>=55 then if i.unique or i.limit then only=math.min(only or 1e9,id) else ring=math.min(ring or 1e9,id) end end end
local function doubles(id) for _,q in ipairs(C.outfits(L.baseline())) do if q.base.gear[11]==id and q.base.gear[12]==id then return true end end end
for _,id in ipairs({ring,only}) do C.clear();C.toggle(11,id.."/0");assert(has(id,11) or has(id,12),id);assert(not doubles(id),id) end
mockBags[0]={mockItem(ring),mockItem(ring)};L.scanBags(true);C.clear();C.toggle(11,ring.."/0");assert(doubles(ring),"two of them, never both")
mockBags[0]={mockItem(only),mockItem(only)};L.scanBags(true);C.clear();C.toggle(11,only.."/0");assert(not doubles(only))
mockBags[0]={};L.scanBags(true);C.clear()
-- Swords for one hand and for two, with shields.
local one,two,shield
for id,i in pairs(db.items) do if not i.suffix and not i.leveling and i.ilvl>=55 and id~=S.live.gear[16] and id~=S.live.gear[17] then
 if i.hand==4 and i.low and i.wt=="Sword" then two=math.min(two or 1e9,id) elseif i.low and i.wt=="Sword" and M.fits(i,16) then one=math.min(one or 1e9,id) elseif i.wt=="Shield" then shield=math.min(shield or 1e9,id) end
end end
assert(one and two and shield)
C.toggle(16,one.."/0");C.toggle(16,two.."/0");C.toggle(17,shield.."/0")
local seen={}
for _,q in ipairs(C.outfits(L.baseline())) do
 local g=q.base.gear;local wide=(db.items[g[16]] or {}).hand==4
 assert(not (wide and g[17]),"both hands and a shield");seen[g[16].."+"..(g[17] or 0)]=true
end
local t={};for k in pairs(seen) do t[#t+1]=k end;assert(seen[two.."+0"] and seen[one.."+"..shield],"a way is missing: "..table.concat(t,", ").." for "..one.." "..two.." "..shield)
assert(#C.outfits(L.baseline())==C.count(),#C.outfits(L.baseline()).." "..C.count())
-- The shield alone, beside a weapon that takes both hands: he is told why nothing can be compared.
assert(db.items[S.live.gear[16]].hand==4);C.clear();C.toggle(17,shield.."/0");C.start();for i=1,20 do advance() end;assert(not C.running() and C.reason==S.text("combo.hands"),tostring(C.reason));S.Draw()
-- And one for two hands takes the shield that he wears away.
C.clear();C.toggle(16,two.."/0");local base=L.baseline();base.gear[16],base.gear[17]=one,shield;for _,q in ipairs(C.outfits(base)) do assert(not ((db.items[q.base.gear[16]] or {}).hand==4 and q.base.gear[17])) end
''')
    print("Paladin: unique rings once, two of the same when he has them, one hand and a shield or two hands OK")
def limits():
    """Too many of them, another fight in the middle, another page, a fight in the game, another outfit once it is over."""
    vm=session()
    vm.execute('''
S.context.apply("raid");open_()
-- Beyond five hundred, he is told so, and nothing starts.
for _,slot in ipairs({1,3,5,7,8,10}) do local n=0;for _,o in ipairs(C.find(slot,"of")) do if n<4 and not C.on(slot,o.key) then C.toggle(slot,o.key);n=n+1 end end end
assert(C.count()>C.limit,C.count());C.start();assert(not C.running() and C.reason:find("500",1,true),C.reason);S.Draw();C.clear()
local function begin() pick(13,"Hand of Justice","Blackhand's Breadth");C.start();assert(C.running());local n=0;while C.running() and C.progress()==0 and n<3000 do advance();n=n+1 end;assert(C.running() and C.progress()>0 and C.progress()<1,C.progress()) end
begin();S.context.apply("solo");for i=1,5 do advance() end;assert(not C.running() and not C.results,"another fight")
S.context.apply("raid");begin();press("Comparer");assert(not C.running() and W.rooms.sets.view=="list")
open_();begin();mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");advance();assert(not C.running());mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");mockDrain();SlashCmdList.DELTASIM("")
open_();begin();C.toggle(13,C.key(11815));assert(not C.running(),"what is ticked changed")
C.clear();pick(13,"Hand of Justice");play();assert(C.results);S.Draw();assert(C.results)
S.context.apply("solo");S.Draw();assert(not C.results,"the table of another fight stays")
-- A search by its number, by a word of one letter, by nobody's name.
assert(#C.find(13,"11815")>=1 and #C.find(13,"h")==0 and #C.find(13,"zzzz")==0)
''')
    print("Too many, another fight, another page, the game in combat, the table of before OK")
def roles():
    """Who heals and who holds: the same page, with their own number."""
    for token,role in (("PRIEST","holy"),("WARRIOR","tank")):
        vm=classes.session(token,60)
        vm.execute('start();dress(60);S.state.talentString=learn("%s",60);S.roles.choose("%s");mockDrain(100000);reread()'%(role,role))
        said=vm.execute('''
W,L,E,C,db=S.workshop,S.loot,S.essential,S.combos,DeltaSimCatalog
SlashCmdList.DELTASIM("")
E.navigate(5);E.lab("sets");W.rooms.sets.view="combos";S.Draw();assert(not S.lastDrawError and C.able(),S.lastDrawError)
local n=0
for id,i in pairs(db.items) do if n<4 and i.kind==11 and not i.suffix and not i.leveling and i.ilvl>=58 and (i.stats and (i.stats.heal or i.stats.sta)) and not C.on(11,id.."/0") then C.toggle(11,id.."/0");n=n+1 end end
C.start();assert(C.running(),C.reason);local k=0;while C.running() and k<400000 do advance();k=k+1 end
assert(C.results and #C.results>=6,tostring(C.reason)..tostring(S.planner.lastError));S.Draw();assert(not S.lastDrawError,S.lastDrawError)
return S.unit..", "..#C.results.." outfits"''')
        print(token,role,said)
def drawing(lang="fr"):
    """Every state of the page, in both languages: each text in its box."""
    vm=session()
    vm.execute('S.context.apply("raid");DeltaSimDB.durationVariation=0;DeltaSimDB.language=%r;S.language.speak();S.language.again();open_()'%lang)
    vm.execute('assert(S.text("combo.door")==%r)'%dict(fr="Comparer plusieurs",en="Compare several")[lang])
    def shot(name):
        vm.execute("S.Draw();assert(not S.lastDrawError,S.lastDrawError)");quests.bind(vm);ui.draw(None,name+("-en" if lang=="en" else ""),strict=True,dry='--draw' not in sys.argv)
    if not ui.FONTS:print("Not drawn: tools/preview_fonts.sh first");return
    vm.execute('W.enter("pieces");W.pickSlot(14);S.Draw();press(S.text("combo.door"));assert(W.rooms.sets.view=="combos" and C.slot==13)');shot("combos-vide")
    vm.execute('''pick(13,"Hand of Justice","Blackhand's Breadth","Chained Essence of Eranikus","Weakness Analyzer")''');shot("combos-coche")
    vm.execute("C.start();for i=1,200 do advance() end");shot("combos-cours")
    vm.execute("while C.running() do advance() end");shot("combos-fini")
    vm.execute("C.first=99;C.pick=#C.results");shot("combos-bas")
    vm.execute('''C.clear();pick(16,"Persuader","Ironfoe","Dal'Rend's Sacred Charge");pick(17,"Felstriker");pick(13,"Hand of Justice");C.slot,C.query=16,"dal";play()''');shot("combos-armes")
    # Two lines that are not the same outfit never have the same words.
    vm.execute('local seen={};for _,q in ipairs(C.results) do local t=C.named(q);assert(not seen[t],t);seen[t]=true end')
    print(lang+": the page empty, ticked, at work, done, its end, four places at once: every text in its box OK")
PARTS=("ranking","hands","limits","roles","drawing")
if __name__=="__main__":
    import parallel
    each=dict(drawing=[("fr",),("en",)])
    parallel.run("combos",[(name,args) for name in [a for a in sys.argv[1:] if a in PARTS] or PARTS for args in each.get(name,[()])])
    print("Combinations OK")
