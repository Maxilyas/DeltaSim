"""Why an answer is what it is: the techniques behind a gap, floors, shared limits, the weakest slot, the
origin of a number. Add --zip <archive>."""
import sys
import display,goals,workshop

def rules():
    vm=goals.rogue(False)
    vm.execute('''
login()
local L,V,db=S.loot,S.verdict,DeltaSimCatalog
local silent,plain
for id in pairs(db.items) do
 if M.partialItem(id) and not M.rateKey(id) then silent=math.min(silent or id,id) elseif not M.partialItem(id) then plain=math.min(plain or id,id) end
end
local function limits(a,b,new,old) local note,floor,common=L.limits({warnings=a},{warnings=b},new,old);return note,floor,common and table.concat(common,"/") end
local function check(a,b,new,old,note,floor,common)
 local x,y,z=limits(a,b,new,old)
 assert(x==note and y==floor and z==common,tostring(x).." "..tostring(y).." "..tostring(z))
end
-- What both sides miss changes nothing to the gap: it is told, and the answer stays whole.
check({"A"},{"A"},silent,plain,nil,nil,"A")
check({},{},silent,plain)
-- An effect of one side only: the gap is a floor on that side.
check({"A"},{"A","B"},silent,plain,"B","gain","A")
check({"A","B"},{"B"},plain,silent,"A","loss","B")
-- Something else is missing, or both sides lack something of their own: no floor.
check({},{"B"},plain,silent,"B")
check({"A"},{"B"},silent,silent,"B")
check({"A","A"},{"A"},plain,silent,"A","loss","A")
-- A proc whose rate the player gave is counted.
local proc;for id in pairs(db.items) do local key=M.partialItem(id) and M.rateKey(id);if key then proc=math.min(proc or id,id) end end
if proc then
 check({},{"B"},proc,plain,"B","gain")
 DeltaSimDB.rates={[M.rateKey(proc)]=1.5};check({},{"B"},proc,plain,"B");DeltaSimDB.rates=nil
end
-- Techniques, the biggest first, at most five, nothing under a twentieth of a DPS.
local function side(t) local a={};for name,dps in pairs(t) do a[name]={dps=dps} end;return {abilities=a} end
local list=L.causes(side({x=10,y=20,gone=5,same=7}),side({x=12,y=11,new=30,same=7.04}))
assert(serialize(list)==serialize({{"new",30},{"y",-9},{"gone",-5},{"x",2}}),serialize(list))
list=L.causes(side({}),side({a=1,b=2,c=3,d=4,e=5,f=6,g=7}));assert(#list==5 and list[1][1]=="g" and list[5][1]=="c")
assert(L.causes({},side({}))==nil)
-- One line: two names at most, those that carry a fifth of the gap, never against its sign.
local function because(delta,margin,causes) return V.because({delta=delta,margin=margin,causes=causes}) end
assert(not because(5,6,{{"mh",5}}) and not because(6,6,{{"mh",6}}) and not because(5,nil,{{"mh",5}}) and not because(5,1,nil))
assert(not because(50,1,{{"mh",9}}) and not because(50,1,{{"mh",-30}}))
local text=because(50,1,{{"mh",30},{"Sinister Strike",-12},{"oh",12.4},{"Eviscerate",11}})
assert(text:find("^Surtout : ") and text:find("+30",1,true) and text:find("+12",1,true) and not text:find("+11",1,true) and not text:find("-12",1,true),text)
text=because(-8,1,{{"mh",-6.25}});assert(text:find("-6,2",1,true) or text:find("-6,3",1,true),text)
''')
    print("Rules: shared limits, floors, techniques behind a gap OK")

def numbers():
    """The page, the tooltip and the bar tell the same thing for the same piece."""
    vm=display.session(first=True)
    vm.execute(display.ROGUE_LOGIN+'''
local S,V=DeltaSim,DeltaSim.verdict
SlashCmdList.DELTASIM("");mockDrain(60000);S.Draw()
local pick;for _,o in ipairs(S.essentialModel().items) do pick=pick or o.focus and V.answer(o.focus)=="up" and o or nil end
local v=pick.focus
-- The techniques add up to the gap: nothing is hidden and nothing is counted twice.
local item;for _,i in ipairs(S.loot.bags) do if i.id==pick.id then item=i end end
S.loot.calculate(item,60);mockDrain(60000)
local row=item.result.best
local sum=0;for _,c in ipairs(row.causes) do sum=sum+c[2] end
assert(#row.causes>=1 and (#row.causes==5 or math.abs(sum-row.delta)<.3),sum.." "..row.delta)
-- Sixty fights now, where the first answer may have needed fewer.
S.Draw();for _,o in ipairs(S.essentialModel().items) do if o.id==pick.id then v=o.focus end end
local text=V.origin(v)
local function has(t) assert(text:find(t,1,true),t.."\\n"..text) end
has("D’où vient ce chiffre ?");has(v.samples.." combats complets");has(S.context.label(S.context.current(),true))
has((string.format("%+.0f",v.delta-v.margin)));has((string.format("%.2f",DeltaSimProof.ROGUE.gap):gsub("%.",",")).." %")
local seen;for _,c in ipairs(S.layout()) do seen=seen or c.k=="hit" and c.tip==text end;assert(seen,"the question mark carries it")
-- What the group and the bags bring is counted in words.
S.sheet.buffs,S.sheet.consumes={battleShout=true},{};has=function(t) local text=V.origin(v);assert(text:find(t,1,true),t.."\\n"..text) end
has("Ta préparation compte aussi : 1 amélioration de groupe, aucun consommable.")
S.sheet.buffs={};has("Sans amélioration de groupe ni consommable.")
''')
    low=display.session(first=True,level=27)
    low.execute(display.ROGUE_LOGIN+'''
local S,V=DeltaSim,DeltaSim.verdict
SlashCmdList.DELTASIM("");mockDrain(60000);S.Draw()
local pick;for _,o in ipairs(S.essentialModel().items) do pick=pick or o.focus and o or nil end
local text=V.origin(pick.focus)
assert(text:find("statistiques",1,true) and not text:find("combats complets",1,true) and not text:find("WoWSims",1,true),text)
''')
    print("Origin: fights, conditions, margin and distance to WoWSims at 60, statistics before OK")

def points():
    vm=display.session("HUNTER",first=True)
    vm.globals().mode="EP"
    vm.execute(workshop.SETUP+workshop.CLASSES+'''
login()
local text=S.verdict.origin({delta=12,unit="EP",method="score",warnings={}})
assert(S.ep and text:find("poids",1,true) and not text:find("combats complets",1,true) and not text:find("DPS, à",1,true),text)
''')
    print("Origin: a score is called a score OK")

def weakest():
    vm=goals.rogue()
    vm.execute('''
login();open()
local w=assert(G.weakest())
-- No reachable place holds a better clear gain than the one that names the slot.
for _,p in ipairs(G.places) do
 if p.reach then for _,row in ipairs(p.rows) do
  for slot,v in pairs(row.values) do if v.n>=60 and v.delta>v.margin and not v.note then assert(v.delta<=w.delta,row.item.name) end end
 end end
end
S.Draw();assert(seen("Ton point faible") or S.essentialModel().sub,"named")
''')
    import progression
    for level in (1,12,27):
        gear,bags=progression.GEAR["ROGUE",level]
        vm=display.session("ROGUE",first=True,level=level)
        vm.execute(progression.SETUP+"worn=%s;mockBags[0]=%s;login()"%(gear,bags)+'''
SlashCmdList.DELTASIM("");mockDrain(60000);DeltaSim.Draw()
local w=DeltaSim.goals.weakest()
assert(not w or w.place.kind~="world" and w.place.kind~="craft" and not w.delta,w and w.place.kind)
''')
    print("Weakest: the slot with the widest clear gain within reach, before 60 toward a place that can be planned OK")

def keys():
    """One text per key, no key read without its text."""
    import re,ui
    source=ui.read('DeltaSim/Texts.lua');keys=re.findall(r'\["([\w.]+)"\]=',source)
    twice=sorted({k for k in keys if keys.count(k)>1});assert not twice,twice
    asked=set()
    for f in ui.read('DeltaSim/DeltaSim.toc').splitlines():
        if f.endswith('.lua') and f!='Texts.lua':asked|=set(re.findall(r'(?:\bT|\.text)\("([\w.]+)"[,)]',ui.read('DeltaSim/'+f)))
    assert not asked-set(keys),sorted(asked-set(keys))
    print("Texts:",len(keys),"keys, each once, none missing OK")

def tips():
    """What is good to know of a role fits its box (Fight.lua, drawKnown): six lines at most, in both languages. More is cut
    without a word."""
    import ui
    from lupa.lua51 import LuaRuntime
    vm=LuaRuntime(unpack_returned_tuples=True)
    vm.execute(ui.read('tests/mock.lua'))
    for f in ('Classes.lua','Language.lua','Texts.lua','TextsEN.lua','NativeAtlas.lua'):vm.execute(ui.read('DeltaSim/'+f),name=f)
    vm.execute('for _,name in ipairs({"Native.lua"}) do end')
    vm.execute(ui.read('DeltaSim/Native.lua'),name='Native.lua')
    wide=int(__import__('re').search(r'LEFT,RIGHT,TOP,ROW=122,(\d+),',ui.read('DeltaSim/Fight.lua'))[1])-136
    vm.globals().wide=wide
    vm.execute('''
long,seen={},0
for name,texts in pairs(DeltaSim.language.list) do for key,text in pairs(texts) do
 if key:find("^role%..+%.tip%d*$") then
  seen=seen+1;local n=DeltaSim.native.rows(text,14,wide)
  if n>6 then long[#long+1]=name.." "..key..": "..n.." lines" end
 end
end end
table.sort(long);long=table.concat(long,", ")
''')
    assert vm.globals().seen>=40 and not vm.globals().long,(vm.globals().seen,vm.globals().long)
    print("Good to know:",vm.globals().seen,"texts, six lines at most in both languages OK")

PARTS=("keys","tips","rules","numbers","points","weakest")
if __name__=="__main__":
    import parallel
    parallel.run("explain",[(name,()) for name in [a for a in sys.argv[1:] if a in PARTS] or PARTS])
    print("Every answer explained OK")
