"""The best talents and the best habits: legal, at least as good as the known builds, what the player keeps stays, one
random stream, a number that nobody flattered. Add --zip <archive>, or the names of functions to run."""
import sys
import display,ui,workshop

SETUP=workshop.SETUP+'''
X=DeltaSimEngine
-- bare: no help from a group, in a dungeon.
function start(gear,build,seconds,bare)
 login()
 -- The usual role of a Druid has no fight: the one of the build does.
 if not S.engine and S.class.builds then S.roles.choose(S.class.builds[gear].role);mockDrain(60000) end
 local b=M.preset(gear,not bare,S.sheet.race);b.level=60
 local q=M.preset(build or gear,true,S.sheet.race);b.talents,b.options=q.talents,S.mana and q.options or {}
 S.replace(b);DeltaSimDB.duration=seconds or 15;DeltaSimDB.durationVariation=0
 if bare then DeltaSimDB.target={level=62,armor=3500} end
 S.changed()
 enter();Q=S.search;H=S.companion
end
function talents() E.lab("talents");W.rooms.talents.show("best");S.stop();S.Draw() end
function habits() E.lab("target");S.stop();W.rooms.target.tune=true;S.Draw() end
-- The whole search, frame by frame. stop is asked after each frame.
function seek(kind,stop)
 Q.start(kind);local n=0
 while P.running and n<60000 do advance();n=n+1;if stop and stop(n) then break end end
 assert(not P.lastError and not Q[kind].reason and not S.lastDrawError,tostring(P.lastError)..tostring(Q[kind].reason)..tostring(S.lastDrawError))
 return Q.found(kind)
end
function with(a) local z=M.copy(S.sheet);z.talents,z.options=M.copy(a.talents),M.copy(a.options);return z end
function fights(b,n,seed) local p=M.build(b,DeltaSimDB);if p.error then return nil,p.error end return X.Run(p,n,seed) end
-- The gain of an answer on fights that nobody used.
function truth(a,n) return S.pairedDiff(fights(S.sheet,n,424242).samples,fights(with(a),n,424242).samples,n) end
function legal(a)
 assert(M.validTalents(a.talents) and M.points(a.talents)==51,DeltaSimCharacter.TalentString(a.talents))
 local p=M.build(with(a),DeltaSimDB);assert(not p.error,p.error)
end
'''
def session(token="ROGUE"):
    vm=display.session(token,first=True)
    vm.globals().mode="DPS";vm.globals().length=15
    vm.execute(SETUP+(workshop.CLASSES if token!="ROGUE" else ""),name="search setup")
    # A class whose usual role has no fight: the first one that fights is chosen.
    vm.execute('''
local enter=login
function login() enter()
 if S.class.fights and not S.engine then for _,role in ipairs(S.class.roles) do if S.class.fights[role.key] then S.roles.choose(role.key);mockDrain(60000);break end end end
end''',name="a role that fights")
    return vm

def solver():
    """The exact solver: legal, every point spent, never beaten, whatever has to stay and whatever hangs on another talent."""
    for token in ("ROGUE","HUNTER","PALADIN","WARRIOR"):
        vm=session(token)
        vm.execute('''
login();Q=S.search
local trees=DeltaSimData.talentTrees
math.randomseed(11)
local function each(fn) for _,tr in ipairs(trees) do for _,v in ipairs(tr.talents) do fn(v) end end end
local function worth(t,build) local sum=0;for key,r in pairs(build) do sum=sum+t[key][r] end;return sum end
-- A legal build put together at random, point after point.
local function random(from)
 local b={talents=M.copy(from or {}),options={}}
 for _=1,2000 do
  if M.points(b.talents)==51 then break end
  local tr=trees[math.random(3)];M.rank(b,tr.talents[math.random(#tr.talents)],1)
 end
 return b.talents
end
for trial=1,25 do
 local t={}
 each(function(v)
  local gains,per={[0]=0},math.random()<.4 and 0 or math.random()*9-1
  for r=1,v.max do gains[r]=gains[r-1]+per*(.5+math.random()) end
  t[v.key]=gains
 end)
 -- What must stay: a few points of a legal build, or nothing.
 local floor={}
 if trial%2==0 then local own=random();for key,r in pairs(own) do if math.random()<.25 then floor[key]=r end end end
 local best,sum=Q.solve(t,floor)
 assert(M.validTalents(best) and M.points(best)==51 and math.abs(worth(t,best)-sum)<1e-6)
 for key,r in pairs(floor) do assert((best[key] or 0)>=r,key) end
 for _=1,40 do
  local other=random()
  local holds=true;for key,r in pairs(floor) do holds=holds and (other[key] or 0)>=r end
  if holds then assert(worth(t,other)<=sum+1e-6) end
 end
 -- One point moved anywhere never does better.
 each(function(v) each(function(w)
  if v~=w and (best[v.key] or 0)>(floor[v.key] or 0) and (best[w.key] or 0)<w.max then
   local z=M.copy(best);z[v.key]=z[v.key]>1 and z[v.key]-1 or nil;z[w.key]=(z[w.key] or 0)+1
   if M.validTalents(z) then assert(worth(t,z)<=sum+1e-6,v.key.." "..w.key) end
  end
 end) end)
end
-- The last talent of each tree is worth its way down, even when the ones that lead there bring nothing.
for _,tr in ipairs(trees) do
 local last=tr.talents[#tr.talents]
 local t={};each(function(v) t[v.key]={[0]=0};for r=1,v.max do t[v.key][r]=v==last and 100 or 0 end end)
 assert(Q.solve(t)[last.key]==last.max,last.name)
end
''')
    print("Solver: exact, legal, nothing that stays is lost, for the three classes OK")

BETTER='''
start(gear,build,seconds)
talents()
local before=serialize({S.sheet.talents,S.sheet.options,S.live.talents,S.live.gear})
local m=seek("talents")
assert(before==serialize({S.sheet.talents,S.sheet.options,S.live.talents,S.live.gear}),"a search changes nothing")
local best=m.answers[#m.answers]
-- The best of the known builds on this very outfit, each one played as it asks, on fights that nobody used.
local n=1200
local known,name=fights(S.sheet,n,424242),"the sheet"
for _,b in ipairs(H.builds()) do
 local z=M.copy(S.sheet);z.talents,z.options=M.copy(b.talents),M.copy(b.options or S.sheet.options)
 local r=fights(z,n,424242);if r and r.dps>known.dps then known,name=r,b.name end
end
local found=best and fights(with(best),n,424242) or fights(S.sheet,n,424242)
assert(found.dps>=.995*known.dps,string.format("%.1f, and %.1f with %s",found.dps,known.dps,name))
for j,a in ipairs(m.answers) do
 legal(a);assert(a.delta>a.margin and a.n>=200 and #a.moves>0)
 -- The number is the one of the engine alone, on fights that did not choose the build.
 local x,y=fights(S.sheet,a.n,S.seed+S.fresh),fights(with(a),a.n,S.seed+S.fresh)
 local delta,margin=S.pairedDiff(x.samples,y.samples,a.n)
 assert(math.abs(delta-a.delta)<1e-9 and math.abs(margin-a.margin)<1e-9,delta.." "..a.delta)
 -- The moves lead from the sheet to the answer, and each answer has a reason to be there.
 local t=M.copy(S.sheet.talents)
 for _,q in ipairs(a.moves) do assert((t[q.talent.key] or 0)==q.from);t[q.talent.key]=q.to>0 and q.to or nil end
 assert(S.same(t,a.talents) and a.points==Q.moved(S.sheet.talents,a.talents))
 if j>1 then assert(a.delta>m.answers[j-1].delta) end
 if a.name=="few" then assert(a.points<=Q.few) end
end
gained=string.format("%.0f DPS, the best known build %.0f (%s), the sheet %.0f",found.dps,known.dps,name,fights(S.sheet,n,424242).dps)
'''
CASES=(("ROGUE",3,3,45),("ROGUE",1,1,15),("HUNTER",1,1,45),("HUNTER",7,7,15),("PALADIN",1,1,60),("PALADIN",3,3,15),("WARRIOR",3,3,45),("WARRIOR",1,1,45),("DRUID",1,1,45),("DRUID",3,3,45))
def better(token,gear,build,seconds):
    """At least as good as the best known build, legal, and the number of the engine alone."""
    vm=session(token);g=vm.globals();g.gear,g.build,g.seconds=gear,build,seconds
    vm.execute(BETTER,name="better")
    print("Talents:",token,"outfit",gear,"%d s:"%seconds,g.gained,"OK")

def kept():
    """What the player keeps stays in every answer. What changes no damage is named, and one answer keeps it all."""
    vm=session()
    vm.execute('''
start(3,3,45,true);talents()
local own=M.copy(S.sheet.talents)
local m=seek("talents")
local by={};for _,a in ipairs(m.answers) do by[a.name]=a end
local function idle(key) local z=M.copy(S.sheet);z.loose=true;z.talents[key]=nil;local a,b=X.Run(M.build(S.sheet,DeltaSimDB),24,S.seed),X.Run(M.build(z,DeltaSimDB),24,S.seed);return a.dps==b.dps end
for key,r in pairs(own) do assert((m.kept[key]~=nil)==idle(key),key) end
assert(m.kept.ImprovedSprint and m.kept.Endurance and not m.kept.AdrenalineRush)
-- Points that bring nothing here leave the best build, and it says so.
local lost=0;for _,q in ipairs(by.best.moves) do if q.to<q.from and m.kept[q.talent.key] then assert(q.idle,q.talent.key);lost=lost+q.from-q.to end end
assert(lost>0);S.Draw();assert(seen("En ambre : "..lost.." points que tu perds"))
for _,name in ipairs({"few","kept"}) do local a=by[name];if a then for key,r in pairs(m.kept) do assert((a.talents[key] or 0)>=r,name.." "..key) end end end
assert(by.few and by.kept and #m.answers==3 and by.few.points<by.kept.points and by.kept.delta<by.best.delta,"two answers that lose nothing")
-- Two talents locked with a click: the old answers leave, the new ones hold them. Unlocked, the old ones are back.
local function click(key) local v;for _,tr in ipairs(DeltaSimData.talentTrees) do for _,q in ipairs(tr.talents) do if q.key==key then v=q end end end
 for _,c in ipairs(S.layout()) do if c.k=="hit" and c.spell==v.spell and c.x<800 then clickAt(c.x+5,c.y+5);return end end error("no "..key) end
click("AdrenalineRush");click("ImprovedSprint");assert(Q.keep.AdrenalineRush and Q.keep.ImprovedSprint and not Q.found("talents") and seen("gardé"))
local z=seek("talents")
for _,a in ipairs(z.answers) do legal(a);assert(a.talents.AdrenalineRush==1 and a.talents.ImprovedSprint==2,a.name) end
click("AdrenalineRush");click("ImprovedSprint");assert(Q.found("talents")==m and not next(Q.keep))
-- Everything locked: nothing can move, and the page says that nothing does better.
for key in pairs(own) do Q.keep[key]=true end
z=seek("talents");assert(#z.answers==0);S.Draw();assert(seen("font déjà partie des meilleurs"));Q.keep={}
''')
    print("Kept points: locked ones stay everywhere, idle ones are named, an answer without any loss OK")

def button():
    """One click puts the answer on the character on trial, undo takes it away, and the answer stays on the page."""
    vm=session()
    vm.execute('''
start(3,3,15);W.fight(function(d) d.duration=45 end);settle();talents()
local real=serialize({S.live.gear,S.live.talents})
local m=seek("talents");local a=m.answers[#m.answers]
local old=M.copy(S.sheet)
S.Draw();press("Essayer ces talents");settle()
assert(S.same(S.sheet.talents,a.talents) and S.same(S.sheet.options,a.options) and S.same(S.sheet.gear,old.gear) and S.same(S.sheet.buffs,old.buffs))
assert(S.results and seen("À l’essai") and select(2,Q.found("talents"))==#m.answers and not M.build(S.sheet,DeltaSimDB).error)
assert(real==serialize({S.live.gear,S.live.talents}),"nothing is learned in the game")
press("Revenir en arrière");settle();assert(S.same(S.sheet.talents,old.talents) and S.same(S.sheet.options,old.options) and Q.found("talents")==m and seen("Essayer ces talents"))
-- Another fight has its own answer. Back to the first one, nothing has to be fought again.
W.fight(function(d) d.duration=60 end);settle();S.Draw();assert(not Q.found("talents") and seen("Lance la recherche"))
W.fight(function(d) d.duration=45 end);settle();assert(Q.found("talents")==m)
-- From the best build, there is nothing left to say: the search does not go round in circles.
S.Draw();press("Essayer ces talents");settle()
local again=seek("talents")
for _,q in ipairs(again.answers) do assert(q.delta<.01*S.results.dps,q.delta) end
''')
    print("Button: on trial with its way to play, undo, the answers of two fights, no circle OK")

def interruptions():
    """Combat, another sheet, another page, a tooltip, a drawing: the search stops or waits, and gives the same answer."""
    vm=session()
    vm.execute('''
start(3,3,20);talents()
seed=S.seed
plain=seek("talents");plain=serialize({plain.answers,plain.kept})
''')
    plain,seed=vm.globals().plain,vm.globals().seed
    vm=session();g=vm.globals();g.expected,g.seed=plain,seed
    vm.execute('''
-- One fight at a time: a fight that ends must be the last one that started.
local fight,current,mixed=X.RunIteration
X.RunIteration=function(c) local me={};current=me;local r=fight(c);if current~=me then mixed=true end;return r end
start(3,3,20);S.seed=seed;S.changed();settle();talents()
local function steps(n) for i=1,n do advance() end end
local function halted() return not P.running and Q.halted("talents") and not S.busy end
-- Combat closes the window and stops the search. It goes on from the fights already fought.
Q.start("talents");steps(60);assert(P.running and Q.running("talents"))
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");steps(3);assert(not P.running);mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED");SlashCmdList.DELTASIM("");settle()
talents();assert(halted() and seen("Recherche interrompue"));local calls=engineCalls
-- Another room, another tab, another page, another sheet, the window closed.
local tries=Q.talents.tried
press("Reprendre la recherche");steps(40);assert(P.running);W.enter("prep");S.Draw();assert(not P.running);settle();talents()
Q.start("talents");steps(40);W.rooms.talents.show("trees");S.Draw();assert(not P.running);settle();talents()
Q.start("talents");steps(40);E.navigate(1);S.Draw();assert(not P.running);steps(5);E.navigate(5);S.Draw();talents();assert(halted())
Q.start("talents");steps(40);S.frame:Hide();steps(2);assert(not P.running);S.frame:Show();S.Draw()
Q.start("talents");steps(40);W.change(function(b) b.stones[16]=nil end);assert(not P.running and not Q.halted("talents"));settle();W.undo();settle();talents()
-- A total asked in the middle takes the engine, then the player starts again. One that is known comes without a fight.
local usual=DeltaSimDB.iterations
Q.start("talents");steps(40);DeltaSimDB.iterations=usual+20;S.simulate(false,true,true);assert(not P.running and S.busy);settle();DeltaSimDB.iterations=usual
-- To the end, with a tooltip that needs fights, new loot and a drawing at any moment.
local n=0
local m=seek("talents",function()
 n=n+1
 if n%37==0 then S.Draw();assert(not S.lastDrawError,S.lastDrawError) end
 if n==50 then GameTooltip:hover(mockItem(18821)) elseif n==260 then GameTooltip:Hide() elseif n==300 then mockBags[0]={mockItem(12590)};mockEvent("BAG_UPDATE_DELAYED") end
end)
assert(serialize({m.answers,m.kept})==expected,"the same answers, to the last digit")
assert(not mixed,"two calculations share the random stream")
''')
    print("Interruptions: combat, rooms, tabs, pages, another sheet, a total, a tooltip, loot: the same answers OK")

def tuning():
    """The habits: as good as every combination of them, facts and shared duties left alone, one button, undo."""
    for token,gear,build in (("PALADIN",1,1),("HUNTER",7,1),("ROGUE",3,3),("WARRIOR",3,3)):
        vm=session(token);g=vm.globals();g.gear,g.build=gear,build
        vm.execute('''
start(gear,build,30)
local R=W.rooms.target
-- A way to play that nobody would choose.
W.change(function(b)
 if S.class.key=="PALADIN" then b.options.seal,b.options.noHammer="righteous",true
 elseif S.class.key=="WARRIOR" then b.options.overpower,b.options.rend,b.options.heroicRank9=false,false,true
 elseif S.class.key=="HUNTER" then b.options.noAimed,b.options.noRapid,b.options.noQuiver,b.options.ammo,b.options.uptime=true,true,true,7.5,.75
 else b.options.useSnD,b.options.evisCP,b.options.eviscerateRank9=false,3,true end
end);settle();habits()
local own=M.copy(S.sheet)
local m=seek("habits");local a=assert(m.answers[1],"nothing found")
assert(a.delta>a.margin and #a.habits>=1)
local x,y=fights(S.sheet,a.n,S.seed+S.fresh),fights(with(a),a.n,S.seed+S.fresh)
assert(math.abs(S.pairedDiff(x.samples,y.samples,a.n)-a.delta)<1e-9)
-- What is known, owned or read on the character is not a habit.
for _,o in ipairs(R.switches(own)) do if o.plain then
 local z=with(a);if o.values then assert(o.read(z)==o.read(own),o.key) else assert(o.on(z)==o.on(own),o.key) end
end end
assert(a.options.pet==own.options.pet)
-- Every combination of the habits, when they are few enough to be tried one by one.
if S.mana then
 local axes={}
 for _,o in ipairs(R.switches(own)) do if not o.plain and not o.pets and not (o.shared and o.on(own)) then axes[#axes+1]=o end end
 local top,count=0,0
 local function walk(j,b)
  local o=axes[j]
  if not o then local r=fights(b,120,S.seed);if r then count=count+1;top=math.max(top,r.dps) end;return end
  for _,v in ipairs(o.values or {{true},{false}}) do local z=M.copy(b);if o.values then o.write(z,v[1]) else o.put(z,v[1]) end;walk(j+1,z) end
 end
 walk(1,own)
 local dps=fights(with(a),120,S.seed).dps
 assert(dps>=.997*top,string.format("%.1f of %.1f over %d",dps,top,count))
end
S.Draw();press("Jouer comme ça");settle()
assert(S.same(S.sheet.options,a.options) and S.same(S.sheet.talents,own.talents) and not R.tune and select(2,Q.found("habits"))==1)
press("Revenir en arrière");settle();assert(S.same(S.sheet.options,own.options) and Q.found("habits")==m)
-- From there, no other way to play does better.
W.change(function(b) b.options=M.copy(a.options) end);settle();habits();local z=seek("habits");assert(not z.answers[1] or z.answers[1].delta<.01*a.dps)
if S.class.key=="ROGUE" then
 -- Expose Armor helps the group: when the player already does it, the search does not take it away.
 W.change(function(b) b.options.expose=true end);settle();habits();z=seek("habits")
 assert(R.switches(S.sheet)[9].key=="expose" and (not z.answers[1] or z.answers[1].options.expose))
end
''')
    print("Habits: as good as every combination, facts, pet and shared duty untouched, button and undo OK")

def whole():
    """The outfit of the bags, then its talents and its habits: one number for all of it, one button, and the talents one by one."""
    vm=session()
    vm.execute('''
start(3,3,20)
-- Two points taken from his swords for a talent that only parries: 16 DPS to find again, whatever the outfit.
local spent=M.copy(S.sheet);spent.talents=DeltaSimCharacter.ParseTalentString("00530320201-3200332202012321351");assert(M.validTalents(spent.talents))
S.replace(spent);S.changed()
local p,q=DeltaSimPresets[3],DeltaSimPresets[4]
mockBags[0]={mockItem(q.gear[16]),mockItem(q.gear[17]),mockItem(q.gear[5]),mockItem(q.gear[1]),mockItem(q.gear[10])};mockEvent("BAG_UPDATE_DELAYED")
settle();mockDrain(60000)
local N,O=S.ideal,S.outfit
function find() local n=0;while P.running and n<60000 do advance();n=n+1 end;assert(not P.lastError and not O.reason and O.complete,tostring(P.lastError)..tostring(O.reason));S.Draw();return O.results[1] end
E.lab("sets");W.rooms.sets.view="best";S.stop();S.Draw()
local worn=S.live.gear
N.start();local alone=find();assert(alone.delta>alone.margin and not alone.extra and S.same(alone.base.talents,S.sheet.talents))
-- The same search with its box ticked. The first answer leaves, the outfit comes back with more.
press("Puis mes talents et mes habitudes");assert(O.whole and not O.complete);N.start()
local halfway;while P.running do advance();if O.following and not halfway then halfway=O.results[1].delta;S.Draw();assert(seen("Et maintenant, tes talents")) end end
local r=find();assert(halfway==alone.delta and S.same(r.base.gear,alone.base.gear) and r.extra and r.extra.points>0 and r.extra.delta>r.extra.margin,"talents for this outfit")
assert(r.delta>alone.delta and M.validTalents(r.base.talents) and seen("Dont "..W.number(r.extra.delta)))
-- The number is the one of the engine: what is worn against all of it, on fights that chose nothing.
local x,y=fights(L.baseline(),r.n,S.seed+S.fresh),fights(r.base,r.n,S.seed+S.fresh)
assert(math.abs(S.pairedDiff(x.samples,y.samples,r.n)-r.delta)<1e-9)
press("Essayer cette tenue");settle()
assert(S.same(S.sheet.gear,r.base.gear) and S.same(S.sheet.talents,r.base.talents) and S.same(S.live.gear,worn) and S.results.gain>S.results.gainMargin)
talents();local m,on=Q.found("talents");assert(m and on==#m.answers and m.answers[on].points==r.extra.points and seen("À l’essai"))
-- With these talents, the search finds the same outfit again, or one that is hardly better.
O.whole=nil;E.lab("sets");W.rooms.sets.view="best";S.stop();N.start();local again=find()
local before,after=fights(r.base,2000,424242).dps,fights(again.base,2000,424242).dps
assert(after<=1.01*before,after.." "..before)
W.undo();settle()
-- Stopped by a fight while the talents are searched: the outfit already found is still the answer.
O.whole=true;P.forget();N.start();while P.running and not O.following do advance() end;for i=1,20 do advance() end
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");advance();assert(not P.running and O.complete and not O.results[1].extra and O.results[1].delta==alone.delta);mockCombat=nil
''')
    print("Outfit, then talents and habits: one number, one button, the points in their room, nothing more on a second round OK")

def honest(token,build):
    """The number of an answer, over several searches: right on average, and right within its margin."""
    vm=session(token);g=vm.globals();g.build=build
    vm.execute('''
start(1,build,15);talents()
local sum,flat,wrong,count,known,square=0,0,0,0,{},0
for seed=1,8 do
 S.seed=seed*977;S.newSeed();local m=seek("talents")
 for _,a in ipairs(m.answers) do
  local key=DeltaSimCharacter.TalentString(a.talents)..serialize(a.options)
  known[key]=known[key] or {truth(a,4000)}
  local real,around=known[key][1],known[key][2]
  count=count+1;sum=sum+a.delta-real;square=square+a.margin^2+around^2
  if math.abs(a.delta-real)>a.margin+around then wrong=wrong+1 end
  -- The same answer read on the first fights of the search, the ones that chose it.
  local n=36
  flat=flat+S.pairedDiff(fights(S.sheet,n,S.seed).samples,fights(with(a),n,S.seed).samples,n)-real
 end
end
-- Two DPS and a half on average, or what chance allows with margins as wide as these.
local chance=1.3*math.sqrt(square)/count
assert(count>=8 and wrong<=1 and math.abs(sum/count)<math.max(2.5,chance),string.format("%d answers, %d wrong, %+.2f, chance alone %.2f",count,wrong,sum/count,chance))
said=string.format("%d answers, %+.2f DPS from the truth on average, %+.2f on the fights that chose them",count,sum/count,flat/count)
''')
    print("Honest:",token,g.said,"OK")

LONG='C_Spell={GetSpellName=function(id) return "Attaque extraordinairement longue" end}\n'
def drawing(token):
    """Every state of both searches, with long names: nothing blank, cut or over another text."""
    vm=session(token)
    vm.execute(LONG+"start(1,%d,30)"%(3 if token=="HUNTER" else 1))
    def look(name):workshop.picture(vm,"search %s %s"%(token,name))
    vm.execute('talents();settle()');look("before")
    vm.execute('assert(seen("Des points à garder") and seen("Lance la recherche"));Q.start("talents");for i=1,3 do advance() end;S.Draw()');look("first frames")
    vm.execute('local n=0;while P.running and not Q.talents.best and n<60000 do advance();n=n+1 end;S.Draw()');look("so far")
    vm.execute('while P.running do advance() end;S.Draw();found=Q.found("talents").answers')
    for i in range(vm.eval("#found")):
        vm.execute("W.rooms.talents.pick,W.rooms.talents.first=%d,1;S.Draw()"%(i+1));look("answer %d"%(i+1))
        vm.execute("W.rooms.talents.first=99;S.Draw()");look("answer %d, end of the list"%(i+1))
    vm.execute('''Q.start("talents");for i=1,30 do advance() end;Q.stop();S.Draw();for key in pairs(S.sheet.talents) do Q.keep[key]=true end;S.Draw()''');look("all kept")
    vm.execute('seek("talents");S.Draw()');look("nothing better")
    vm.execute('Q.keep={};W.rooms.talents.show("trees");S.Draw();settle()');look("trees")
    vm.execute('habits()');look("habits before")
    vm.execute('Q.start("habits");for i=1,4 do advance() end;S.Draw()');look("habits running")
    vm.execute('while P.running do advance() end;S.Draw()');look("habits done")
    vm.execute('''W.change(function(b) if S.class.key=="PALADIN" then b.options.seal,b.options.noHammer,b.options.noConsecration="righteous",true,true elseif S.class.key=="HUNTER" then b.options.noAimed,b.options.noRapid,b.options.noArcane,b.options.style=true,true,true,"sv_melee" elseif S.class.key=="WARRIOR" then b.options.overpower,b.options.rend,b.options.sunder=false,false,"keep" elseif S.class.key=="WARLOCK" then b.options.noCorruption,b.options.noDoom,b.options.demon=true,true,"Voidwalker" else b.options.useSnD,b.options.evisCP,b.options.ruptureMode=false,3,1 end end);settle();habits();seek("habits");S.Draw()''');look("habits to change")
    # Without a weapon there is no fight: the page says why.
    vm.execute('W.change(function(b) b.gear[16],b.gear[17],b.gear[18]=nil,nil,nil end);talents();Q.start("talents");S.Draw()');look("no weapon")
    print("Drawing:",token,"every state of both searches fits OK")

JOBS=[("solver",())]+[("better",c) for c in CASES]+[("kept",()),("button",()),("interruptions",()),("tuning",()),("whole",()),("honest",("HUNTER",5)),("honest",("PALADIN",3)),
 *(("drawing",(t,)) for t in ("ROGUE","HUNTER","PALADIN","WARRIOR","MAGE","PRIEST","SHAMAN","DRUID","WARLOCK"))]
if __name__=="__main__":
    import parallel
    names=[a for a in sys.argv[1:] if a in {j[0] for j in JOBS}]
    parallel.run("search",[j for j in JOBS if not names or j[0] in names])
    print("Best talents and habits OK")
