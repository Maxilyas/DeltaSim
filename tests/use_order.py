"""Two on-use trinkets of one shared cooldown: the best order, in either slot. Add --zip <archive>."""
import json
from pathlib import Path
import modules
# A class that casts reads its trinkets in a table of its own (Casters.lua).
USED='''
local class=DeltaSimClasses.active
local X=(not class.engines or class.engine=="caster") and DeltaSimCasters or nil
function used(id)
 if X then return X.uses[id] end
 return DeltaSimItems.items[id] and DeltaSimItems.items[id].onUse
end
-- What is thrown from eight yards at least only serves a Hunter: the others never use it (tools/use_order.py).
function shared()
 local list={}
 for id in pairs(X and X.uses or DeltaSimItems.items) do local u=used(id);if DeltaSimCatalog.items[id] and u and u.category==1141 and (not u.minRange or token=="HUNTER") then list[#list+1]=id end end
 return list
end
'''

FIGHTS='''
function fights(preset,first,second,n)
 local M=DeltaSimProfiles
 local b=M.preset(preset,true)
 b.gear[13],b.gear[14]=first,second;b.ench[13],b.ench[14]=nil,nil
 local p=M.build(b,{duration=180,durationVariation=5,target=M.copy(M.target)});assert(not p.error,p.error)
 return DeltaSimEngine.Run(p,n,4242).samples
end
function gain(a,b,n)
 local sum,square=0,0
 for i=1,n do local d=b[i]-a[i];sum=sum+d;square=square+d*d end
 return sum/n,1.96*math.sqrt(math.max(0,square/n-(sum/n)^2)/n)
end
'''

def rule():
    vm=modules.load("ROGUE")
    vm.execute('''
local O=DeltaSimUseOrder
O.delay={ROGUE={[1]=3,[2]=1,[5]=1,[7]=-2}}
local function u(id,category) return {id=id,def={category=category or 1141}} end
local function order(...) local list={...};O.sort(list);local t={} for _,x in ipairs(list) do t[#t+1]=x.id end return table.concat(t," ") end
assert(order(u(2),u(1))=="1 2" and order(u(1),u(2))=="1 2")
-- An unknown item loses nothing by waiting, and one that gains by waiting goes last.
assert(order(u(9),u(2))=="2 9" and order(u(7),u(9))=="9 7" and order(u(7),u(9),u(1))=="1 9 7")
-- Equal items follow their id, whatever their slot.
assert(order(u(9),u(8))=="8 9" and order(u(8),u(9))=="8 9" and order(u(5),u(2))=="2 5")
-- Two cooldowns that do not meet are left alone.
assert(order(u(2),u(1,94))=="2 1" and order(u(2,0),u(1,0))=="2 1" and order(u(3))=="3" and order()=="")
O.delay={};assert(order(u(2),u(1))=="1 2")
-- An enchantment that is used has no item id.
assert(order(u(2),u(nil))=="2" and #{u(2),u(nil)}==2)
''')
    print("Rule: the costliest wait first, ties ignore the slots, separate cooldowns are left alone OK")

def table(token):
    vm=modules.load(token);vm.execute(USED)
    token=vm.eval("DeltaSimClasses.active.combat and DeltaSimClasses.active.combat.key or DeltaSimClasses.active.key")
    proof=json.loads(Path("tests/use_order.json").read_text(encoding="utf-8"))[token]
    delay=dict(vm.eval("DeltaSimUseOrder.delay")[token].items())
    assert {r["id"]:r["kept"] for r in proof if r["kept"]}==delay and len(delay)>=2,token
    for r in proof:
        assert vm.eval("used(%d).category"%r["id"])==1141,r
        if r["kept"]:
            assert abs(r["cost"])>=1.9*r["margin"],r
            assert not any(v[0]*r["cost"]<0 and abs(v[0])>max(v[1],.26,.26*abs(r["cost"])) for v in r["builds"].values()),r
    # Every on-use trinket of the shared cooldown was measured.
    known=vm.eval("#shared()")
    assert known==len(proof),(token,known,len(proof))
    print(token,len(delay),"measured trinkets of",known,"decide an order OK")

def references(token):
    vm=modules.load(token)
    n=vm.execute('''
local n=0
for i,p in ipairs(DeltaSimPresets) do
 local shared=0
 for _,id in pairs(p.gear) do
  local item=DeltaSimItems.items[id]
  if item and item.onUse and item.onUse.category==1141 then shared=shared+1 end
 end
 assert(shared<=1,p.name);n=n+1
end
return n''')
    print(token,n,"builds compared with WoWSims, none with two shared cooldowns: their measures stand OK")

def swap(token,preset,first,second,n=300):
    vm=modules.load(token);vm.execute(FIGHTS)
    # An active trinket, one that is never used, one of another cooldown.
    one,passive,other=(18820,22268,11819) if token in ("MAGE","PRIEST","SHAMAN","DRUID","WARLOCK") else (21180,11815,14023)
    value,margin=vm.execute('''
local preset,first,second,n,one,passive,other=%d,%d,%d,%d,%d,%d,%d
for _,two in ipairs({{first,second},{23570,10455},{18820,21473},{13965,23041}}) do
 local a,b=fights(preset,two[1],two[2],40),fights(preset,two[2],two[1],40)
 for i=1,40 do assert(a[i]==b[i],two[1].." and "..two[2].." differ when their slots are swapped") end
end
-- A single active trinket, and two that do not share a cooldown, keep their exact fights.
local delay=DeltaSimUseOrder
local single,apart=fights(preset,one,passive,40),fights(preset,one,other,40)
local good=fights(preset,second,first,n)
-- The order of the slots, as in WoWSims, with the weaker trinket in the first one.
DeltaSimUseOrder=nil
local slots=fights(preset,second,first,n)
for i,x in ipairs(fights(preset,one,passive,40)) do assert(x==single[i]) end
for i,x in ipairs(fights(preset,one,other,40)) do assert(x==apart[i]) end
DeltaSimUseOrder=delay
return gain(slots,good,n)'''%(preset,first,second,n,one,passive,other))
    assert value>margin,(token,preset,value,margin)
    print("%s preset %d: slots can be swapped, %d before %d is worth %.1f ± %.1f DPS OK"%(token,preset,first,second,value,margin))

if __name__=="__main__":
    import parallel
    # The classes that cast wear two trinkets of one cooldown in the presets of WoWSims, or in some changes of gear: their
    # references are compared in the order of the slots (tests/casters.py).
    parallel.run("use_order",[("rule",())]+[(f,(t,)) for f in ("table","references") for t in ("ROGUE","HUNTER","PALADIN","WARRIOR")]+[("table",(t,)) for t in ("MAGE","PRIEST","SHAMAN","DRUID","DRUID.cat","WARLOCK","SHAMAN.enhancement","PRIEST.disc","PALADIN.holy","SHAMAN.restoration","DRUID.restoration")]
        +[("swap",a) for a in (("ROGUE",9,21180,13968,1200),("ROGUE",1,23041,18820),("HUNTER",1,21180,18820),("PALADIN",1,13965,21180,1200),("MAGE",1,18820,13968),("SHAMAN",1,22678,13968),("SHAMAN.enhancement",5,23570,13968,1200),("DRUID",1,22678,19950),("DRUID.cat",3,13171,23570,1200),("WARLOCK",3,22678,18820))])
    print("Shared trinket cooldown OK")
