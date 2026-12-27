"""The page "Combat": model, private worker and drawing, for the three classes. Add --zip <archive>.

The page is composed inside the main window of the mock client, at the size the contract gives it.
Every simulated fight goes through a guard that fails when two calculations share the random stream,
or when the worker of the page runs while it must not."""
import re,sys
import display,progression,ui

HOST='''
local S,M=DeltaSim,DeltaSimProfiles
local F,N=S.fight,S.native
DeltaSimDB.iterations=60
-- The main window of the mock client shows the page alone, where the contract puts it.
function page(ui)
 local m=F.model()
 N.window(ui,16,16,816,640,m.title,m.sub)
 F.draw(ui,34,84,780,508,m)
end
local whole=S.essentialView
S.essentialView=function(ui,v) if S.essential.page==5 then return whole(ui,v) end page(ui) end
function model() S.Draw();assert(not S.lastDrawError and not F.lastError,S.lastDrawError or F.lastError);return F.model() end
function tile(key) for _,t in ipairs(F.model().contexts) do if t.key==key then return t end end end
function frames(n) for i=1,n do advance() end end
-- Fights of the page are recognized by the profile they run: none of the others uses it.
mine,private,running=0,{},nil
local prepare,run=DeltaSimEngine.Prepare,DeltaSimEngine.RunIteration
local series=S.makeSeries
function S.makeSeries(jobs,n,...)
 local own=debug.getinfo(2,"S").source:find("Fight.lua",1,true)
 for _,p in ipairs(jobs) do p.fromPage=own and true or nil end
 local advanceSeries=series(jobs,n,...)
 -- A series that goes on from kept fights plays the profile itself, the others play a copy.
 if not (own and select(5,...)) then for _,p in ipairs(jobs) do p.fromPage=nil end end
 return advanceSeries
end
function DeltaSimEngine.Prepare(p,...) local c=prepare(p,...);private[c]=p.fromPage;return c end
function DeltaSimEngine.RunIteration(c)
 local me={mine=private[c]}
 if private[c] then
  mine=mine+1
  assert(opened and not mockCombat,"the page is closed or the player fights")
  assert(not S.engaged() and not S.planner.running and S.auto.idle(),"another calculation is working")
 end
 running=me
 local r=run(c)
 -- Another fight started before this one ended: both drew from the same stream.
 assert(running==me,"two calculations share the random stream")
 me.done=true
 return r
end
local open,close=F.open,F.close
function F.open() opened=true;open() end
function F.close() opened=nil;close() end
'''
def session(token="ROGUE",ep=False,fight="raid",bags=False):
    """A level 60 character in one of the named fights. Its bags are empty unless the test needs them."""
    vm=display.session(token)
    vm.globals().useEP=ep
    login=display.ROGUE_LOGIN if token=="ROGUE" else display.CLASS_LOGIN
    vm.execute(login if bags else re.sub(r"mockBags\[0\]=\{.*\}","mockBags[0]={}",login))
    vm.execute(HOST,name="host")
    vm.execute('SlashCmdList.DELTASIM("essentiel");DeltaSimDB.customContext=nil')
    if not ep:
        # A named fight without the player's own settings kept aside.
        vm.execute('DeltaSim.context.write(DeltaSimDB,"%s");DeltaSim.changed();DeltaSim.simulate(false,true,true)'%fight)
    vm.execute("mockDrain(400000)")
    return vm

def bind(vm):
    g=vm.globals();ui.l,ui.g,ui.s=vm,g,g.DeltaSim

def picture(vm,name=None):
    """Everything stays inside the rectangle of the page, no two click regions overlap, no text is cut."""
    bind(vm)
    cmds=list(vm.execute("return DeltaSim.compose(page)").values())
    hits=[]
    for c in list(vm.execute("return DeltaSim.compose(function(ui) DeltaSim.fight.draw(ui,34,84,780,508,DeltaSim.fight.model()) end)").values()):
        assert c.x>=34-.01 and c.y>=84-.01 and c.x+c.w<=814.01 and c.y+c.h<=592.01,(name,c.k,c.text,c.x,c.y,c.w,c.h)
        if c.k=="hit":
            assert c.tip,(name,c.x,c.y)
            for o in hits:assert c.x>=o.x+o.w-.01 or o.x>=c.x+c.w-.01 or c.y>=o.y+o.h-.01 or o.y>=c.y+c.h-.01,(name,c.tip,o.tip)
            hits.append(c)
    if ui.FONTS:ui.draw(None,"combat-"+(name or "controle"),strict=True,commands=cmds,dims=(848,672),scale=2 if name else 1)
    return cmds

def text_of(vm):
    """Every text of the page, tooltips included."""
    return vm.execute('''
local out={}
for _,c in ipairs(DeltaSim.compose(page)) do out[#out+1]=c.text;out[#out+1]=c.tip;out[#out+1]=c.nativeTip end
return table.concat(out,"\\n")''')

NUMBERS='''
local S,M=DeltaSim,DeltaSimProfiles
local F,X=S.fight,S.context
-- Reading the page starts nothing and writes nothing.
local db,calls=serialize(DeltaSimDB),engineCalls
for i=1,5 do F.model();S.compose(page) end
assert(mockDrain(50)==1 and engineCalls==calls and serialize(DeltaSimDB)==db)
local m=model()
assert(m.title=="Ton combat" and m.sub=="Un boss de niveau 63, pendant 3 min" and not m.blocked and #m.rules==4)
assert(#m.contexts==3 and m.contexts[3].on and not m.contexts[1].on)
m.contexts[3].run();assert(not S.busy and S.results and serialize(DeltaSimDB)==db,"the chosen fight is not started again")
for j,q in ipairs({{"Solo","Un monstre de ton niveau","15 s"},{"Donjon","Un boss de niveau 62","45 s"},{"Raid","Un boss de niveau 63","3 min"}}) do
 -- A raid stands behind these three fights: each of them says it.
 local t=m.contexts[j];assert(t.label==q[1] and t.lines[1]==q[2] and t.lines[2]==q[3].." · "..S.texts["fight.helped"],t.label.." "..t.lines[2])
end
-- The chosen fight reads the common result. The others wait for the page to be open.
assert(m.contexts[3].value==S.results.dps and m.total==S.results.dps and not m.contexts[1].value and not m.contexts[2].value)
assert(m.contexts[1].tip:find("arrive tout seul",1,true) and mine==0)
-- More fights were played for the same outfit elsewhere: the tile gives that number, as the bottom of the page does.
do
 local one=S.worth.record();local kept=one.value
 one.value={dps=kept.dps+3,stdev=kept.stdev,n=4000}
 local t=model().contexts[3]
 assert(t.value==kept.dps+3 and t.n==4000 and t.tip:find("4 000 combats",1,true)==nil and t.tip:find("4000",1,true) and S.essentialModel().value==t.value,t.tip)
 one.value=kept
end
-- Sources: sorted, eight lines at most, the sum is the total and so is the sum of the whole numbers.
local function sources(m)
 local sum,shown,last=0,0,math.huge
 assert(#m.bars>0 and #m.bars<=8,#m.bars)
 for j,b in ipairs(m.bars) do
  sum=sum+b.value;shown=shown+b.shown
  assert(math.abs(b.value-b.shown)<1+1e-9 and b.text==(b.shown==0 and "< 1" or tostring(b.shown):reverse():gsub("(%d%d%d)","%1 "):reverse():gsub("^ ","")),b.name)
  assert(b.others and j==8 or not b.others and b.value<=last,b.name);last=b.value
  assert(b.tip:find("^"..b.name:gsub("%p","%%%0")))
 end
 assert(math.abs(sum-m.total)<1e-6 and shown==math.floor(m.total+.5),sum.." "..shown.." "..m.total)
 -- "Autres" would hide a wrong share: each source keeps its part of the damage, whatever the length of the fights.
 local all=0;for _,v in pairs(S.results.abilities) do all=all+v.dps end
 for _,b in ipairs(m.bars) do if not b.others then assert(math.abs(b.value/m.total-S.results.abilities[b.key].dps/all)<1e-12,b.name) end end
end
sources(m)
local count=0;for _,v in pairs(S.results.abilities) do if v.dps>0 then count=count+1 end end
assert(count<=8 and #m.bars==count or m.bars[8].name=="Autres")
assert(m.bars[1].tip:find("utilisation",1,true) or m.bars[1].tip:find("coup",1,true))
-- The page opens: its worker fills the other fights and goes to sleep.
F.open();mockDrain(400000)
-- Two other fights, then six statistics one after the other. The chosen fight is never played again.
assert(mine==120+360 and mockDrain(50)==1 and serialize(DeltaSimDB)==db and S.results.dps==m.total)
m=model()
local found={}
for _,t in ipairs(m.contexts) do
 assert(t.value and t.margin>0 and t.n==60 and not t.busy and t.tip:find("60 combats simulés",1,true) and t.tip:find("± ",1,true),t.label)
 found[t.key]={t.value,t.margin}
end
assert(m.contexts[3].tip:find("Tous les conseils",1,true) and m.contexts[1].tip:find("Clique pour choisir",1,true))
-- A click gives the same number, to the last bit, even once every memory of it is gone.
for _,key in ipairs({"solo","dungeon","raid"}) do
 local seed=S.seed
 F.close();S.newSeed();S.seed=seed
 if X.current().key==key then S.simulate(false,true,true) else press(tile(key).label) end
 mockDrain(400000)
 assert(X.current().key==key and S.results.iterations==60 and S.seed==seed)
 assert(S.results.dps==found[key][1],key..": "..S.results.dps.." vs "..found[key][1])
 assert(1.96*S.results.stdev/math.sqrt(60)==found[key][2])
 m=model();sources(m);assert(tile(key).on and m.total==found[key][1] and tile(key).value==found[key][1])
end
-- Talents, equipment or preparation: the numbers of the old sheet leave at once, and come back with it.
F.open();mockDrain(400000)
local before=mine
M.toggleBuff(S.sheet,"greaterBlessingOfKings");S.changed()
m=F.model();for _,t in ipairs(m.contexts) do assert(not t.value,t.label) end
S.Draw();mockDrain(400000)
m=model();for _,t in ipairs(m.contexts) do assert(t.value and t.value~=found[t.key][1],t.label) end
-- The total stood between two fights when the statistics began: their first twenty-four fights had to be played again.
local after=mine;assert(after==before+480 or after==before+504,after-before)
M.toggleBuff(S.sheet,"greaterBlessingOfKings");S.changed()
for _,t in ipairs(F.model().contexts) do assert(t.value==found[t.key][1],t.label) end
S.Draw();mockDrain(400000);assert(mine==after)
-- More fights asked: every number is measured again, the chosen one too.
DeltaSimDB.iterations=80;S.Draw();mockDrain(400000)
for _,t in ipairs(model().contexts) do assert(t.n==80 and t.value~=found[t.key][1],t.label) end
DeltaSimDB.iterations=60
'''
def numbers(token):
    vm=session(token)
    vm.execute(NUMBERS)
    picture(vm)
    # The player's own fight takes a fourth tile, with its number too.
    vm.execute('''
local S,M=DeltaSim,DeltaSimProfiles
local F,X,d=S.fight,S.context,DeltaSimDB
d.duration,d.durationVariation=95,7;d.target.count=3;d.target.pauseLen=10;d.target.pauseAt=20;d.target.armor=4100
S.encounter.normalize(d);S.changed();S.Draw();mockDrain(400000)
local m=model()
assert(#m.contexts==4 and m.contexts[4].label=="Autre" and m.contexts[4].on and m.contexts[4].value==S.results.dps)
assert(m.sub=="3 cibles de niveau 63, pendant 1 min 35 s" and m.note:find("3 cibles",1,true) and m.note:find("pause de 10 s",1,true),m.note)
local own=m.contexts[4].value
press("Donjon");mockDrain(400000)
m=model();assert(m.contexts[2].on and m.contexts[4].value==own and not m.contexts[4].on and d.target.armor==DeltaSimCreatures[62].armor)
assert(m.contexts[4].lines[1]=="3 cibles de niveau 63" and m.contexts[4].tip:find("4 100 d’armure",1,true))
press("Autre");mockDrain(400000)
assert(X.current().key=="custom" and d.target.armor==4100 and d.target.count==3 and S.results.dps==own)
''')
    picture(vm)
    print(token,": reading starts nothing, same numbers to the last bit after a click, sums, own fight, changes OK")

# A second machine that never opened the page, in each fight, with the same seed.
def twin(token):
    values={}
    vm=session(token)
    vm.execute("DeltaSim.fight.open();mockDrain(400000)")
    for key in ("solo","dungeon","raid"):values[key]=vm.eval("tile('%s').value"%key)
    seed=vm.eval("DeltaSim.seed")
    for key in ("solo","dungeon"):
        other=session(token,fight=key)
        assert other.eval("mine")==0 and other.eval("DeltaSim.seed")==seed
        assert other.eval("DeltaSim.results.dps")==values[key],(token,key,other.eval("DeltaSim.results.dps"),values[key])
    print(token,": numbers of the page equal to another client that switched to each fight OK")

GIVING_WAY='''
local S,M=DeltaSim,DeltaSimProfiles
local F,A,P,L=S.fight,S.auto,S.planner,S.loot
local function done() local m=F.model();for _,t in ipairs(m.contexts) do if not t.value or t.rough then return false end end return true end
-- Every number has to be measured again, and the worker of the page is cut in the middle of a fight.
local function again() S.newSeed();S.Draw() end
local function inside()
 local before=mine
 for i=1,60000 do advance();if mine>before and running.mine and not running.done then break end end
 assert(mine>before and running.mine and not running.done,"the worker never started")
end
local function stopped(n) local at=mine;frames(n or 200);assert(mine==at,"still running") end
local function finish() mockDrain(400000);assert(done() and not F.lastError,F.lastError) end
DeltaSimDB.budget=3
F.open();inside()
-- The player fights: nothing runs, even while the window is still on screen. Then the work starts again.
mockCombat=true;stopped();assert(S.frame:IsShown());mockEvent("PLAYER_REGEN_DISABLED");stopped()
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");S.open();finish()
-- The page is left, then shown again.
again();inside();F.close();stopped()
F.open();finish()
-- The window is hidden without leaving the page. Nothing runs behind it, not even after a fight.
again();inside();S.frame:Hide();stopped()
S.changed();mockEvent("PLAYER_REGEN_ENABLED");stopped();assert(not S.busy and not S.results)
S.open();finish()
-- A series that starts and ends between two frames leaves nothing running, but it drew numbers.
again();inside()
local ok,short=S.makeSeries({S.profile()},2)(1e9)
assert(ok and short and not S.engaged());finish()
-- Another worker says that its series is cut in the middle of a fight: the page waits.
for _,name in ipairs({"goals","bench"}) do
 local other=S[name] or {}
 local missing=not S[name]
 again();inside();S[name]=other;other.holding=true;stopped();other.holding=nil
 if missing then S[name]=nil end
 finish()
end
-- A calculation asked by the player goes first and gives what it gives alone.
S.newSeed();S.seed=4242;S.changed();S.Draw();inside()
if S.busy then S.stop() end;S.simulate(false,true);assert(S.busy or S.results and not S.results.preview)
local at=mine
while S.busy do assert(mine==at);advance() end
finish()
local first=S.results.dps
S.newSeed();S.seed=4242;F.close();S.changed();S.simulate(false,true,true);mockDrain(400000);assert(S.results.dps==first)
-- The bags give the same answers beside the page, which waits for them.
local function compared()
 local t={}
 for j,item in ipairs(L.bags) do for k,row in ipairs(item.result.rows) do t[#t+1]={item.result.n,row.delta,row.margin} end end
 return serialize(t)
end
L.scanBags();mockDrain(400000)
local bags=compared()
F.open();again();inside()
S.newSeed();S.seed=4242;S.changed();S.Draw()
local waited=0
while not A.idle() do advance();waited=waited+1;assert(waited<400000) end
assert(waited>5);finish();assert(compared()==bags)
-- A hovered item, a comparison, the best outfit of the bags and the lists of the workshop.
again();inside();GameTooltip:hover(mockItem(19120));frames(3);GameTooltip:Hide();finish()
again();inside();L.bags[1].result=nil;L.calculate(L.bags[1],60);finish();assert(L.bags[1].result.n>=60)
local E,W=S.essential,S.workshop
again();inside();E.lab("sets");W.rooms.sets.view="best";P.run();assert(P.running);S.Draw();frames(40);assert(P.running);E.navigate(3);assert(not P.running);S.Draw();finish()
again();inside();E.lab("pieces");S.Draw();stopped(40);assert(S.bench.awake);E.navigate(3);S.Draw();finish()
-- Any mix of all these, in an order that no list would give.
local random=12345
local function dice(n) random=(random*1103515245+12345)%2147483648;return math.floor(random/65536)%n+1 end
local acts={
 again,function() F.close() end,function() F.open() end,
 function() M.toggleBuff(S.sheet,"battleShout");S.changed();S.Draw() end,
 function() local t=F.model().contexts[dice(3)];if t.run then t.run() end;S.Draw() end,
 function() GameTooltip:hover(L.bags[dice(#L.bags)].link) end,function() GameTooltip:Hide() end,
 function() if S.busy then S.stop() end;S.simulate(dice(2)==1,true,true) end,
 function() if S.busy then S.stop() end end,
 function() mockEvent("BAG_UPDATE_DELAYED") end,
 function() S.makeSeries({S.profile()},1)(1e9) end,
 function() mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");frames(dice(4));mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");S.open() end,
 function() if dice(2)==1 then E.lab(W.order[dice(#W.order)]) else E.navigate(3) end;S.Draw() end,
}
for i=1,260 do
 local act=dice(#acts)
 -- A foreign series never cuts another one: only the page may be in the middle of a fight.
 if act~=11 or not S.busy and not P.running and A.idle() then acts[act]() end
 frames(dice(6));assert(not S.lastDrawError and not F.lastError,F.lastError)
end
E.navigate(3);F.open();S.Draw();mockDrain(400000);S.Draw();finish()
return mine
'''
def giving_way():
    vm=session(fight="solo",bags=True)
    n=vm.execute(GIVING_WAY)
    print("Combat, closing, another calculation, bags, tooltip, analysis and 260 random steps: never two at once,",n,"fights of the page OK")

GAINS='''
local S,M=DeltaSim,DeltaSimProfiles
local F=S.fight
-- The chosen fight has its number, every other one a first idea, then the weights come by themselves, before the numbers are refined.
DeltaSimDB.iterations=400;S.newSeed();F.open();S.Draw()
-- Until then the block says that the measure comes, not that something changed.
local first=F.model().weights;assert(first.busy and first.text==S.texts["fight.gainsNext"] and first.label=="Arrêter" and not first.old)
local waited=0;while F.model().weights.text~=S.texts["fight.weighing"] do advance();waited=waited+1;assert(waited<400000) end
for _,t in ipairs(F.model().contexts) do assert(t.value and (t.on or t.rough) and not t.busy,t.label) end
local said,page=#printed,S.essential.page
frames(2);local m=model()
assert(m.weights.busy and m.weights.label=="Arrêter" and not S.weighing)
-- A player who stops them is obeyed: the other numbers go on without them.
press("Arrêter");S.Draw();mockDrain(400000);assert(not S.weights and #F.model().weights.rows==0)
for _,t in ipairs(F.model().contexts) do assert(t.n==400 and not t.rough,t.label) end
m=model();assert(#m.weights.rows==0 and m.weights.label=="Calculer" and not m.weights.old and m.weights.tip:find("200 combats",1,true))
press("Calculer")
-- Twenty-four fights give a first idea, in grey, without a word on the total.
waited=0;while not S.weights do advance();waited=waited+1;assert(waited<400000) end
m=model();assert(S.weights.n==24 and m.weights.rough and #m.weights.rows==4 and m.weights.rows[1].tip:find("24 combats",1,true) and not F.weights())
mockDrain(400000);assert(S.weights.n==200 and not F.model().weights.rough and F.weights()==S.weights)
DeltaSimDB.iterations=60;S.newSeed();S.Draw();mockDrain(400000)
assert(S.essential.page==page and #printed==said and #S.weights==6 and S.weights.n==60)
-- The same fights as one long measure of every statistic together.
do
 local p=S.profile();local base,others=DeltaSimEngine.Run(p,60,S.seed).samples,{}
 for j,q in ipairs(S.variants(p)) do others[j]=DeltaSimEngine.Run(q,60,S.seed).samples end
 for j,w in ipairs(S.weigh(base,others,60)) do assert(w.value==S.weights[j].value and w.margin==S.weights[j].margin and w.name==S.weights[j].name,w.name) end
end
m=model()
local rows=m.weights.rows
assert(#rows==4 and not m.weights.label)
-- Best first, and nothing is claimed while the margin holds zero.
local rank={up=1,unsure=2,zero=3,down=4}
local last=0
for j,row in ipairs(rows) do
 assert(rank[row.state]>=last,row.name);last=rank[row.state]
 if j>1 and rows[j-1].state==row.state then assert(rows[j-1].value>=row.value) end
 local signed=row.text:find("^[+-]") and true or false
 assert((row.state=="up")==(row.value>row.margin) and (row.state=="unsure" or row.state=="zero" or signed or row.text=="< 0,1"),row.name.." "..row.text)
 if row.state=="unsure" or row.state=="zero" then assert(not signed and not row.text:find("%d")) end
 assert(row.tip:find("60 combats simulés",1,true) and row.name:find("^10? "),row.name)
end
-- Each line is the measured weight for the amount it names.
for _,row in ipairs(rows) do
 local same=false
 for _,w in ipairs(S.weights) do if math.abs(row.value-w.value*(w.unit=="%" and 1 or 10))<1e-9 then same=true end end
 assert(same,row.name)
end
-- A margin is never written as zero. A flat or a noisy statistic says so, a loss keeps its sign.
local real=S.weights
S.weights={n=60,{name="Critique",unit="%",value=.4,margin=.001},{name="Toucher",unit="%",value=0,margin=0},{name="Expertise",unit="%",value=1.2,margin=2.8},
 {name="Hâte",unit="%",value=-1.5,margin=.4},{name="Agilité",unit="Agi",value=.46,margin=.02},{name="Puissance d'attaque",unit="PA",value=.31,margin=.31}}
m=model();rows=m.weights.rows
assert(rows[1].name=="10 Agilité" and rows[1].text=="+4,6" and rows[2].text=="+0,4" and rows[3].name=="10 Puissance d’attaque" and rows[3].text=="pas mesurable" and rows[4].text=="pas mesurable")
assert(seen("± 0,1") and not seen("± 0,0") and rows[4].tip:find("on ne peut pas dire",1,true))
S.weights={n=60,{name="Critique",unit="%",value=.01,margin=.001},{name="Toucher",unit="%",value=0,margin=0},{name="Hâte",unit="%",value=-1.5,margin=.4}}
m=model();rows=m.weights.rows
assert(#rows==3 and rows[1].text=="< 0,1" and rows[2].text=="aucun effet" and rows[3].text=="-1,5" and rows[3].state=="down")
'''
STALE='''
local S,M=DeltaSim,DeltaSimProfiles
local F=S.fight
F.open();S.Draw();mockDrain(400000);assert(S.weights)
local kept=serialize(model().weights.rows)
-- Another fight or another sheet: the measure belongs to the old one, and says so.
press("Donjon")
local m=F.model()
assert(#m.weights.rows==0 and (m.weights.text==S.texts["fight.gainsNext"] or m.weights.text==S.texts["fight.weighing"]) and not m.weights.old,m.weights.text)
-- The player stops it: only then does the block say that the measure belongs to another fight.
m.weights.run();m=F.model();assert(m.weights.old and m.weights.label=="Recalculer" and m.weights.text:find("a changé",1,true),m.weights.text)
m.weights.run();S.Draw();mockDrain(400000);local other=serialize(model().weights.rows);assert(#model().weights.rows==4 and other~=kept)
local calls=engineCalls;press("Raid");mockDrain(400000);assert(serialize(model().weights.rows)==kept and engineCalls-calls<=60,"measured again: "..engineCalls-calls)
M.toggleBuff(S.sheet,"battleShout");S.changed();assert(#F.model().weights.rows==0)
M.toggleBuff(S.sheet,"battleShout");S.changed();assert(serialize(F.model().weights.rows)==kept)
S.Draw();mockDrain(400000)
DeltaSimDB.iterations=80;assert(#F.model().weights.rows==0);DeltaSimDB.iterations=60
-- Without any result yet, the page brings the number of the fight, then the weights, without a click.
S.newSeed();F.close();S.Draw();assert(not S.results and seen("à calculer"))
F.open();S.Draw();mockDrain(400000);m=model();assert(S.results and m.total==S.results.dps and #m.weights.rows==4)
'''
def gains():
    vm=session("ROGUE")
    vm.execute(GAINS)
    picture(vm)
    session("ROGUE").execute(STALE)
    print("Weights: best first, no claim inside the margin, stopped, forgotten and found again, nothing moved elsewhere OK")

STATES='''
local S,M=DeltaSim,DeltaSimProfiles
local F=S.fight
-- Nothing calculated: the page starts the chosen fight itself, once. A player who stops it is obeyed.
-- A small budget: the first estimate must not come before the button is pressed.
local budget=DeltaSimDB.budget;DeltaSimDB.budget=.2
local function started() frames(3);assert(S.busy);S.Draw() end
S.newSeed();F.open();S.Draw()
assert(not S.busy);started()
local m=model();assert(m.contexts[3].busy and m.empty.busy and m.empty.label=="Arrêter" and not m.contexts[3].value)
press("Arrêter");frames(30);assert(not S.busy and not S.results)
m=model();assert(m.empty.label=="Calculer" and m.empty.run and m.contexts[3].locked=="à calculer" and #m.bars==0)
-- Also when the calculation came from a click on another fight, or from the button.
press("Donjon");started();press("Arrêter");S.Draw();frames(30);assert(not S.busy and not S.results)
press("Calculer");started();press("Arrêter");S.Draw();frames(30);assert(not S.busy and not S.results)
DeltaSimDB.budget=budget
local function halt() S.stop(S.text("essential.cancelled")) end
press("Raid");halt();S.Draw();frames(2)
if S.busy then halt();S.Draw();frames(30) end;assert(not S.busy and not S.results)
-- Cut by something else, the total comes back by itself.
press("Donjon");S.stop();S.Draw();mockDrain(400000);assert(S.results and not S.results.preview);press("Raid");halt();S.newSeed();S.Draw();if S.busy then halt() end;frames(30)
S.newSeed();F.close();m.empty.run();assert(S.busy)
-- An estimate is said to be one, with the fights behind it.
while S.busy and not S.results do advance() end
m=model()
assert(S.results.preview and m.rough and m.contexts[3].rough and not m.contexts[3].busy and m.contexts[3].tip:find("Estimation sur 20 combats",1,true))
assert(seen("estimation") and m.bars[1].tip:find("20 combats",1,true))
mockDrain(400000);m=model();assert(not m.rough and not seen("estimation") and m.contexts[3].n==60)
-- The bars of a calculation move between two drawings.
local set=getmetatable(S.frame).__index
local old,widths=set.SetWidth,{}
set.SetWidth=function(self,w) widths[#widths+1]=w end
S.newSeed();S.simulate(false,true,true);S.Draw();S.updateProgress(.5)
assert(#widths==1 and widths[1]==(140-2)*.5,#widths);S.stop();S.Draw();widths={};S.updateProgress(.5);assert(#widths==0)
set.SetWidth=old
-- Notes: true for the fight and the preparation.
local function note(key) S.context.write(DeltaSimDB,key);S.changed();return F.model().note end
local alone="Le calcul suppose une seule cible immobile, que tu frappes dans le dos sans t’arrêter."
assert(note("raid")==alone,note("raid"));S.simulate(false,true,true);mockDrain(400000)
local m=F.model();local real=S.beta.crowd(m.total,true);assert(m.note==alone.." "..real and real:find("Avec ton équipement, de vrais Voleurs font souvent de ",1,true),m.note)
assert(note("solo")=="Le monstre est seul et te fait face : il pare, il bloque et il te frappe. Le calcul suppose qu’il ne bouge pas. Il compte aussi 9 améliorations de groupe et les affaiblissements de raid.",note("solo"))
S.sheet.buffs={battleShout=true};assert(note("solo"):find("Il compte aussi 1 amélioration de groupe et les",1,true),note("solo"))
S.sheet.buffs={};assert(note("solo"):find("ne bouge pas. Il compte aussi les affaiblissements de raid.",1,true))
for _,k in ipairs({"sunder","curseOfRecklessness","curseOfElements","giftOfArthas"}) do DeltaSimDB.target[k]=nil end
assert(note("solo"):find("ne bouge pas.$"))
-- The four rules lead to their rooms of the workshop.
for _,room in ipairs({"target","prep","talents","sets"}) do
 S.essential.navigate(3);S.Draw();press(S.texts["room."..room]);assert(S.essential.page==5 and S.workshop.room==room and not S.lastDrawError,room)
end
'''
def states():
    vm=session("ROGUE")
    vm.execute(STATES)
    # Every note and the longest boss name, at both widths of the tiles.
    vm=session("HUNTER")
    for change in ('X.write(d,"raid")','X.write(d,"solo")','S.sheet.buffs={};d.target.sunder=true','S.sheet.buffs={battleShout=true};for _,k in ipairs({"sunder","curseOfRecklessness","curseOfElements","giftOfArthas"}) do d.target[k]=nil end',
            'X.write(d,"raid");d.duration=233;d.target.boss=longest','d.target.pauseLen=12;d.target.pauseAt=5','d.target.count=4','S.sheet.options.style="sv_melee"'):
        vm.execute("""
local S=DeltaSim
local X,d=S.context,DeltaSimDB
longest=nil
for id,b in pairs(DeltaSimSources.bosses) do local old=longest and DeltaSimSources.bosses[longest][1] or "";if #b[1]>#old or #b[1]==#old and b[1]<old then longest=id end end
%s;S.encounter.normalize(d);S.changed();assert(#S.fight.model().note>40)"""%change)
        picture(vm)
    # Names of the client first, and the longest ones stay in place.
    vm=session("HUNTER")
    vm.execute('''
C_Spell={GetSpellName=function(id) return ({[75]="Tir du client",[20904]="Visée du client",[19434]="Visée du client"})[id] end}
local S=DeltaSim
local names={}
for _,b in ipairs(model().bars) do names[b.name]=b end
assert(names["Tir du client"] and names["Visée du client (rang 1)"] and names["Attaques du familier"],"names")
assert(names["Tir du client"].spell==75 and names["Tir du client"].native:find("Par combat",1,true) and not names["Tir du client"].native:find("Tir du client",1,true))
C_Spell={GetSpellName=function(id) return "Attaque extraordinairement longue "..id end}
''')
    picture(vm)
    vm.execute("C_Spell=nil")
    text=text_of(vm)
    for word in ("Auto Shot","Pet Attack","Aimed Shot","Serpent Sting","Arcane Shot"):assert word not in text,word
    print("Missing, running, estimated and stopped results, live bars, notes, rules, names of the client OK")

def told(vm):
    """The page without what may speak of a DPS below level 60: where to read the one of the real fights, and for the classes that
    have it the beta that nobody turned on yet (tests/beta.py)."""
    text=text_of(vm).replace("\n"," ");where="Ton vrai DPS se lit dans « Mes vrais combats »."
    assert where in text,text
    if vm.eval("DeltaSim.beta.possible()"):
        assert not vm.eval("DeltaSim.beta.on()")
        for offer in ("Une bêta estime aussi ton DPS à ton niveau.","Mon DPS (bêta)","Ton DPS estimé à ton niveau"):assert offer in text,text;text=text.replace(offer,"")
    return text.replace(where,"")
def low_level(token):
    vm=display.session(token,first=True,level=27)
    vm.execute(progression.SETUP)
    vm.execute("worn=%s;mockBags[0]={mockItem(720)}"%progression.GEAR[token,27][0])
    vm.execute(HOST.replace("DeltaSimDB.iterations=60",""),name="host")
    vm.execute('login();SlashCmdList.DELTASIM("");mockDrain(60000);DeltaSim.fight.open();S=DeltaSim;S.Draw();mockDrain(60000)')
    if vm.eval("DeltaSim.roles.now~=nil"):
        # A class with several roles has its choice there, at every level (tests/classes.py checks that page).
        vm.execute('assert(not model().blocked and engineCalls==0);DeltaSim.essential.navigate(3);DeltaSim.Draw();assert(not DeltaSim.lastDrawError)')
        text=told(vm)
        assert "DPS" not in text and "DeltaSim compare tes statistiques." in text,text
        print(token,": level 27 shows its roles, no number, no fight OK")
        return
    vm.execute('''
local m=model()
-- No fight to choose and no number: how far they are, what counts meanwhile, and three ways forward.
assert(not m.blocked and #m.contexts==0 and #m.rules==0 and #m.bars==0 and engineCalls==0)
-- One more for who has the beta of the DPS at his level.
local beta=S.beta.possible()
assert(m.band.part==27/60 and #m.known.text==(beta and 2 or 3) and #m.known.actions==(beta and 4 or 3) and #m.known.groups>=2)
local kill,hold=m.known.groups[1],m.known.groups[2]
assert(kill.word=="Pour tuer" and kill.text:find("Agilité",1,true) and kill.text:find("toucher",1,true) and hold.word=="Pour tenir" and hold.text:find("Endurance",1,true),kill.text.." / "..hold.text)
-- What the comparisons write in grey is not said to count.
for _,g in ipairs(m.known.groups) do for _,word in ipairs(token=="ROGUE" and {"Intelligence","mana","Esprit"} or {"dégâts des sorts"}) do assert(not g.text:find(word,1,true),word) end end
-- Page 1 holds the equipment, page 2 the goals.
local asked,navigate={},S.essential.navigate
S.essential.navigate=function(i) asked[#asked+1]=i end
press("Équipement");press("Où trouver mieux ?");S.essential.navigate=navigate
assert(#asked==2 and asked[1]==1 and asked[2]==2)
''')
    picture(vm)
    text=told(vm)
    assert "DPS" not in text and "combats simulés," not in text and "Niveau 27 sur 60" in text,text
    print(token,": level 27 told what counts, how far the fights are, three ways forward, no number, no fight OK")

def ways():
    """A Hunter has no roles: below level 60 his page says what counts for his way of fighting, his weapon first, what is good
    to know of it, and what the client says of his quiver and of his ammunition. No more than it says."""
    vm=display.session("HUNTER",first=True,level=45)
    vm.execute(progression.SETUP)
    vm.execute("worn={[16]=274431,[18]=17686,[10]=7359,[6]=3985};mockBags[0]={}")
    vm.execute(HOST.replace("DeltaSimDB.iterations=60",""),name="host")
    vm.execute('''
login();SlashCmdList.DELTASIM("");mockDrain(60000);S=DeltaSim;S.fight.open();S.Draw()
-- What the client holds in the slot of the ammunition and in the four slots of the bags: an item, and its class.
ammo,bags,class=nil,{},{}
local worn=GetInventoryItemID
function GetInventoryItemID(unit,slot) if slot==0 then return ammo elseif slot>30 then return bags[slot-30] end return worn(unit,slot) end
C_Item=C_Item or {};local instant=C_Item.GetItemInfoInstant
C_Item.GetItemInfoInstant=function(id) if class[id] then return id,"","","",1,class[id],0 end if id~=777 and instant then return instant(id) end end
function said(word) for _,g in ipairs(model().known.groups) do if g.word==word then return g.text end end end
local T=S.texts
local function follow(style) for _,b in ipairs(S.companion.builds()) do if b.options and b.options.style==style then S.companion.choose(b);return end end error(style) end
-- Who shoots: his bow first, his blade without a word until the hawks strike with it, one attack power, nothing that he leaves.
local kill=said("Pour tuer")
assert(kill:find("^Dégâts de ton arc") and kill:find("Agilité",1,true) and kill:find("puissance d’attaque",1,true),kill)
for _,word in ipairs({"arme","Force","expertise","distance"}) do assert(not kill:find(word,1,true),word.." / "..kill) end
assert(said("À savoir")==T["role.HUNTER.tip"])
local read=DeltaSimCharacter.Read
function DeltaSimCharacter.Read(...) local p=read(...);p.talents,p.sources.talents=DeltaSimCharacter.ParseTalentString("53200015011"),"code";return p end
S.read(true);kill=said("Pour tuer");assert(kill:find("^Dégâts de ton arc") and kill:find("dégâts de l’arme",1,true),kill)
DeltaSimCharacter.Read=read;S.read(true)
-- Who strikes: his blade first, then his bow, with Strength and expertise.
for _,style in ipairs({"sv_melee","sv_weave"}) do
 follow(style);kill=said("Pour tuer")
 assert(kill:find("^Dégâts de l’arme, dégâts de ton arc") and kill:find("Force",1,true) and kill:find("expertise",1,true) and not kill:find("distance",1,true),kill)
 assert(said("À savoir")==T["role.HUNTER."..style..".tip"])
end
S.live.level=19;follow("sv_melee");assert(said("À savoir")==T["role.HUNTER.sv_melee.tip20"]);S.live.level=45
S.companion.choose(nil)
-- A client that says nothing, or half of it: the rule, and no absence.
C_Container=nil;assert(said("Tes tirs")==T["fight.quiver"])
C_Container={ContainerIDToInventoryID=function(bag) return 30+bag end}
bags={777};assert(said("Tes tirs")==T["fight.quiver"],"a bag that the client does not know yet")
bags={};C_Container.GetContainerNumSlots=function(bag) return bag==2 and 12 or 0 end
assert(said("Tes tirs")==T["fight.quiver"],"a bag with room that the client does not name");C_Container.GetContainerNumSlots=nil
-- No quiver once every bag has answered, then an ammunition pouch in the last one.
bags,class={4496},{[4496]=1,[2102]=11};assert(said("Tes tirs")==T["fight.noQuiver"])
bags[4]=2102;assert(said("Tes tirs")==T["fight.quiver"],"the ammunition is still unknown")
-- What each arrow adds, against what the shops sell at this level.
local function low(a,b) return string.format(T["fight.ammo"],a,b) end
ammo=2515;assert(said("Tes tirs")==low("3,5","13"),said("Tes tirs"))
S.live.level=39;assert(said("Tes tirs")==low("3,5","7,5"));ammo=3030;assert(not said("Tes tirs"));ammo=9399;assert(not said("Tes tirs"))
S.live.level=45;ammo=11285;assert(not said("Tes tirs"));ammo=123456;assert(said("Tes tirs")==T["fight.quiver"])
bags[4]=nil;ammo=2512;assert(said("Tes tirs")==T["fight.noQuiver"].." "..low("1,5","13"))
-- A fifth slot, when the client has one, is read before anything is said to be missing.
NUM_TOTAL_EQUIPPED_BAG_SLOTS,bags[5]=5,2102;assert(said("Tes tirs")==low("1,5","13"));NUM_TOTAL_EQUIPPED_BAG_SLOTS,bags[5]=nil,nil
''')
    # The longest of each way stays in its box, in both languages.
    for style in ("","sv_melee","sv_weave"):
        for lang in ("en","fr"):
            vm.execute('DeltaSimDB.language="%s";S.language.speak();S.companion.choose(nil);for _,b in ipairs(S.companion.builds()) do if b.options and b.options.style=="%s" then S.companion.choose(b) end end;S.Draw()'%(lang,style))
            assert ("No quiver" in text_of(vm))==(lang=="en")
            picture(vm)
    print("Hunter below level 60: what counts for three ways, his quiver and his ammunition as far as the client tells, in its box OK")

def points(token):
    vm=session(token,ep=True)
    vm.execute('''
local S=DeltaSim
local F=S.fight
F.open();S.Draw();mockDrain(400000)
local m=model()
assert(m.blocked.code=="score" and m.total==S.profile().score and m.contexts[1].on and m.contexts[1].value==m.total and engineCalls==0)
local sum,shown=0,0
for _,b in ipairs(m.bars) do sum=sum+b.value;shown=shown+b.shown end
assert(#m.bars<=8 and math.abs(sum-m.total)<1e-6 and shown==math.floor(m.total+.5))
assert(#m.weights.rows==4 and m.weights.rows[1].text:find("^%+") and not m.weights.rows[1].margin and #m.rules==2)
-- A rating and its percentage are the same statistic: the page gives the first one.
-- Past its cap a rating brings less, or nothing: ten more points are read from where the character stands.
local p,caps,best=S.profile(),S.ep.profile().caps or {},0
for k,w in pairs(S.ep.profile().weights) do if not S.ep.percent[k] then
 local gain=w*(S.texts["fight.score."..k] and 1 or 10)
 if caps[k] then
  -- A percentage of its own, that a set can give, counts for the rating it is worth.
  local now=p.granted[k]+(p.stats[k] or 0)/10
  for word,rating in pairs({hit="hr",sh="hr",exp="er"}) do if rating==k then now=now+(p.stats[word] or 0)*(S.ep.profile().weights[word] or 0)/w/10 end end
  local function lost(x) local t,rate=0,w;for _,step in ipairs(caps[k].steps) do t=t+(rate-step[2])*10*math.max(0,x-step[1]);rate=step[2] end;return t end
  gain=gain-lost(now+1)+lost(now)
 end
 best=math.max(best,gain)
end end
assert(math.abs(m.weights.rows[1].value-best)<1e-6,m.weights.rows[1].value.." "..best)
local name=m.contexts[2].label
press(name);assert(S.ep.profile().name==name and model().contexts[2].on and model().contexts[2].value==S.profile().score)
press(S.texts["room.pieces"]);assert(S.essential.page==5 and S.workshop.room=="pieces");S.essential.navigate(3);S.Draw()
''')
    picture(vm)
    text=text_of(vm)
    assert "DPS" not in text and "±" not in text and "combats simulés" not in text,text
    vm.execute('press("Simuler un combat");assert(not DeltaSim.ep and DeltaSim.busy);mockDrain(400000);assert(model().total==DeltaSim.results.dps and not model().blocked)')
    print(token,": points add up to the score, weights of the profile, no DPS written, way back to the fights OK")

def incomplete():
    vm=session("ROGUE")
    vm.execute('''
local S=DeltaSim
local F=S.fight
local calls=engineCalls
local talents=S.sheet.talents
S.sheet.talents={};S.sheet.needsTalents=true;S.changed();F.open();S.Draw();frames(20)
local m=model()
assert(m.blocked.code=="sheet" and m.blocked.text[1]==S.profile().error and m.blocked.actions[1].label=="Choisir mes talents" and #m.rules==4)
for _,t in ipairs(m.contexts) do assert(not t.value and not t.busy and t.tip:find(m.blocked.text[1],1,true)) end
press("Donjon");assert(S.context.current().key=="dungeon" and not S.busy)
''')
    picture(vm)
    vm.execute('''
local S,M=DeltaSim,DeltaSimProfiles
press("Choisir mes talents");assert(S.essential.page==5 and S.workshop.room=="talents");S.essential.navigate(3)
S.sheet.talents=M.copy(S.live.talents);S.sheet.needsTalents=nil
local gear=S.sheet.gear[16];S.sheet.gear[16]=nil;S.changed();S.Draw()
assert(model().blocked.text[1]:find("main droite",1,true));press("Corriger ma fiche");assert(S.essential.page==5 and S.workshop.room=="pieces");S.essential.navigate(3)
S.sheet.gear[16]=gear;S.changed();S.Draw();mockDrain(400000)
for _,t in ipairs(model().contexts) do assert(t.value,t.label) end
''')
    # A client that has not read its character yet.
    vm=display.session()
    vm.execute(HOST.replace("DeltaSimDB.iterations=60",""),name="host")
    vm.execute('mockEvent("ADDON_LOADED","DeltaSim");DeltaSim.fight.open();for i=1,3 do advance() end;assert(DeltaSim.fight.model().blocked.code=="read" and engineCalls==0)')
    picture(vm)
    print("Incomplete sheet: what is missing, where to fix it, no fight, numbers once it is fixed OK")

def alone():
    """Alone, a player has the creature in front of him; in a group it looks at somebody else. Who casts, or has a pet, does not care."""
    for token,strikes in (("ROGUE",True),("WARRIOR",True),("PALADIN",True),("HUNTER",False),("MAGE",False)):
        vm=session(token,fight="solo");vm.globals().strikes=strikes
        vm.execute('''
local C,d,M=DeltaSim.context,DeltaSimDB,DeltaSimProfiles
local function told() return DeltaSim.exchange.fight(DeltaSim.sheet,d):find('"inFrontOfTarget":true',1,true)~=nil end
assert(C.strikes()==strikes and d.target.front and C.current().key=="solo" and told()==strikes)
assert((C.tip(C.current()):find(DeltaSim.text("context.frontTip"),1,true)~=nil)==strikes)
C.apply("dungeon");assert(not d.target.front and C.current().key=="dungeon" and not told())
C.apply("solo");assert(d.target.front)
-- A creature that turns its back is a fight of the player's own, and so is a boss that looks at him.
d.target.front=nil;DeltaSim.changed();assert(C.current().key=="custom")
C.apply("raid");d.target.front=true;DeltaSim.changed();assert(C.current().key=="custom" and told()==strikes)
''')
        if token=="ROGUE":
            vm.execute('''
local C,d,M=DeltaSim.context,DeltaSimDB,DeltaSimProfiles
local i;for n,x in ipairs(DeltaSimPresets) do if x.name:find("Backstab",1,true) then i=i or n end end
local function styled() local p=M.build(M.preset(i,true,"Human"),d);assert(not p.error,p.error);return p end
C.apply("dungeon");assert(styled().options.backstab)
local function stabs(p) local r=DeltaSimEngine.Run(p,40,3).abilities;return r.Backstab~=nil,r["Sinister Strike"]~=nil end
local back,plain=stabs(styled());assert(back and not plain)
C.apply("solo");back,plain=stabs(styled());assert(plain and not back,"nobody stabs in the back a creature that looks at him")
for _,o in ipairs(DeltaSim.workshop.rooms.target.switches()) do
 local need=({backstab=true,useVanishGarrote=true,ambushVanish=true,ambushGhost=true})[o.key]
 assert(not need or o.needs(DeltaSim.sheet)=="play.needsBack" and not o.on(DeltaSim.sheet),o.key)
end
''')
    # The settings of an earlier version: an exact length, a creature that turned its back. A fight that the player made stays his.
    for before,front,spread in (("duration=15,durationVariation=0,target={level=60,armor=3731}",True,5),("duration=45,durationVariation=0,target={level=62,armor=3731}",False,5),("duration=33,durationVariation=0,target={level=60,armor=3731}",False,0)):
        vm=display.session("ROGUE",saved="{iterations=60,%s}"%before)
        vm.execute(display.ROGUE_LOGIN.replace("d.durationVariation=0","local _=0").replace("duration=45","iterations=60"),name="login")
        got=vm.eval("(function() local d=DeltaSimDB;return (d.target.front or false),d.durationVariation,d.lengths end)()")
        assert tuple(got)==(front,spread,True),(before,tuple(got))
    print("Alone, the creature faces whoever strikes: five classes, the ways of a Rogue, and the settings of an earlier version OK")

def pictures():
    """The states a player meets, drawn at scale 2 in apercus/combat-*.png."""
    vm=session("ROGUE",fight="dungeon")
    vm.execute("DeltaSimDB.iterations=200;DeltaSim.fight.open();mockDrain(900000);DeltaSim.fight.model().weights.run();mockDrain(900000)")
    picture(vm,"voleur-donjon")
    vm=session("ROGUE")
    vm.execute("DeltaSim.fight.open();mockDrain(900000)");picture(vm,"voleur-raid")
    vm.execute("DeltaSim.fight.close();DeltaSim.newSeed();DeltaSim.fight.model().contexts[1].run();while not DeltaSim.results do advance() end");picture(vm,"voleur-solo")
    vm=session("HUNTER")
    vm.execute("DeltaSim.fight.open();mockDrain(900000);DeltaSim.fight.model().weights.run();mockDrain(900000)");picture(vm,"chasseur")
    vm=session("PALADIN")
    vm.execute("DeltaSim.fight.open();mockDrain(900000)");picture(vm,"paladin")
    for token in ("HUNTER","PALADIN"):picture(session(token,ep=True),"points-"+token.lower())
    print("Pictures drawn in apercus/combat-*.png")

if __name__=="__main__":
    import parallel
    classes=("ROGUE","HUNTER","PALADIN")
    jobs=[(name,(token,)) for name in ("numbers","twin","low_level") for token in classes]
    jobs+=[("points",(token,)) for token in classes[1:]]+[(name,()) for name in ("ways","giving_way","gains","states","incomplete","alone")]
    if "--pictures" in sys.argv:jobs+=[("pictures",())]
    parallel.run("fight",jobs)
    print("Combat page OK")
