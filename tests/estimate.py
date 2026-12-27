"""Estimates (Estimate.lua): what a piece is worth before its fights, against two hundred fights of its own, for each
class that fights; what is told apart; the first page while everything is still on its way.
Add --zip <archive>, or the names of functions to run."""
import sys
import display,ui

SHEET='''
S,M=DeltaSim,DeltaSimProfiles
Q,L,X=S.guess,S.loot,DeltaSimEngine
DeltaSimDB.duration,DeltaSimDB.durationVariation=45,0
S.context.write(DeltaSimDB,"raid");DeltaSimDB.duration=45;S.changed();S.seed=2027
base=L.baseline();ref=M.build(base,DeltaSimDB);assert(not ref.error,ref.error)
model=Q.model(ref)
played=0
function run(jobs,n,kept) for j,p in ipairs(jobs) do played=played+n-(kept[j].n or 0);X.Run(p,n,S.seed,nil,nil,kept[j]) end end
function measure(cost) while true do local s,n=Q.next(model,Q.first(),cost or 2*Q.first());if not s then return end;Q.measure(model,s,n,run) end end
'''
CLASSES=("ROGUE","HUNTER","PALADIN","MAGE","WARRIOR","PRIEST","PRIEST.smite","PRIEST.disc","PRIEST.holy","SHAMAN","SHAMAN.enhancement","DRUID","DRUID.cat","WARLOCK","WARRIOR.tank","PALADIN.tank","DRUID.tank")
# The second engine of a class (DeltaSim/Stage.lua) speaks when its first build is worn, or when the player chooses its role.
SECOND={"DRUID.cat":3}
def session(token):
    name,_,role=token.partition(".")
    vm=display.session(name,first=True)
    vm.execute(display.ROGUE_LOGIN if name=="ROGUE" else display.CLASS_LOGIN.replace("useEP=useEP or nil","").replace("builds[1]","builds[%d]"%SECOND.get(token,1)),name="login")
    if role and token not in SECOND:vm.execute('DeltaSim.roles.choose("%s");mockDrain(60000)'%{"DRUID.tank":"bear"}.get(token,role))
    vm.execute(SHEET,name="sheet")
    return vm

def honest(token):
    """Forty pieces of the catalogue, any slot: nearly all of them inside the margin of the estimate and of the fights."""
    vm=session(token)
    said=vm.execute('''
local ids={};for id,i in pairs(DeltaSimCatalog.items) do if i.kind and i.ilvl and i.ilvl>45 and not i.suffix then ids[#ids+1]=id end end;table.sort(ids)
local random=77
local function dice(n) random=(random*1103515245+12345)%2147483648;return math.floor(random/65536)%n+1 end
local list,blind={},0
for try=1,4000 do
 local item=L.parse("item:"..ids[dice(#ids)])
 local slot=item and item.slots[dice(#item.slots)]
 local p=slot and L.replacement(base,item,slot)
 if p then
  local terms,why=Q.read(model,p)
  if why then blind=blind+1 elseif #terms>0 then list[#list+1]={item=item,slot=slot,p=p,terms=terms} end
 end
 if #list==40 then break end
end
assert(#list==40,#list)
assert(Q.value(model,list[1].terms)==nil,"a number before any fight")
measure()
local worn=X.Run(ref,200,S.seed);local inside,far,sum,spread=0,nil,0,0
for _,one in ipairs(list) do
 local g=Q.value(model,one.terms)
 assert(g.guess and g.n==0 and g.margin>0)
 local delta,margin=S.pairedDiff(worn.samples,X.Run(one.p,200,S.seed).samples,200)
 local gap=math.abs(g.delta-delta)
 if gap<=math.sqrt(g.margin^2+margin^2) then inside=inside+1 elseif not far or gap>far.gap then far={gap=gap,text=one.item.name.." "..g.delta.." instead of "..delta} end
 sum,spread=sum+gap/worn.dps,spread+math.abs(delta)/worn.dps
end
assert(inside>=34,inside.." of 40; "..(far and far.text or ""))
-- The estimate says much more than nothing.
assert(sum<.5*spread,sum.." "..spread)
-- The same questions again cost nothing, and give the same digits.
local before,first=played,Q.value(model,list[1].terms).delta
measure();local again=Q.tell(ref,list[1].p);assert(played==before and again.delta==first)
-- What the next session keeps answers without a fight.
local saved=Q.save(model);Q.forget();model=Q.model(ref);Q.load(model,saved)
assert(math.abs(Q.tell(ref,list[1].p).delta-first)<1e-9)
return string.format("%d of 40 inside, %.2f %% of the damage away on average, pieces worth %.2f %%, %d fights, %d kinds of weapon apart",inside,100*sum/40,100*spread/40,before,blind)
''')
    print(token,":",said,"OK")

def apart():
    """No number is invented for what a sum cannot say, and a field that nobody described is measured, not ignored."""
    vm=session("ROGUE")
    vm.execute('''
local function changed(fn) local p=M.copy(ref);fn(p);return p end
assert(#Q.read(model,M.copy(ref))==0)
local _,why=Q.read(model,changed(function(p) for k in pairs(p.talents) do p.talents[k]=nil;break end end));assert(why[1]=="talents")
_,why=Q.read(model,changed(function(p) p.options={backstab=true,odd=true} end));assert(why[1]=="options")
assert(Q.tell(ref,changed(function(p) p.options={odd=true} end))==nil)
local terms;terms,why=Q.read(model,changed(function(p) p.someday=3 end));assert(not why and #terms==1 and terms[1].step.name=="someday=3")
-- A cap: the first point of hit is not worth the third one of three when the cap is near.
terms=Q.read(model,changed(function(p) p.hit=p.hit+.5 end));assert(#terms==1 and terms[1].step.name=="hit+1" and terms[1].times==.5)
terms=Q.read(model,changed(function(p) p.hit=p.hit+2 end));assert(#terms==2 and terms[1].times==.5 and terms[2].times==.5)
-- The worn trinket takes its effect away, whatever comes: seen once for all.
local gone=changed(function(p) p.equipment[13]=nil end)
local effect=M.itemEffect(ref.equipment[13],ref.target)
terms=Q.read(model,gone);assert(effect and #terms==1 and terms[1].step.name=="without 13" or not effect and #terms==0)
''')
    print("Apart: talents and habits fight, an unknown number is measured, caps and worn effects have their own step OK")

def first_page():
    """The window opens at once after a login: the worn total, an estimate for each piece, then the fights."""
    vm=display.session(first=True)
    vm.execute(display.ROGUE_LOGIN.replace("mockDrain(60000)","for i=1,3 do advance() end").replace("duration=45","duration=180"),name="login")
    vm.execute('''
S=DeltaSim;A,V=S.auto,S.verdict;DeltaSimDB.goalsAuto=nil;SlashCmdList.DELTASIM("")
local function rows() local fought,guess,none=0,0,0
 for _,e in ipairs(S.essentialModel().items) do for _,r in ipairs(e.rows) do if r.delta then fought=fought+1;assert(not r.guess) elseif r.guess then guess=guess+1 elseif not r.reasons[1] then none=none+1 end end end
 return fought,guess,none end
local worth,first,all,frames
for i=1,20000 do
 advance();frames=i
 local w=S.worth()
 worth=worth or w and i
 local fought,guess,none=rows()
 if guess>0 and not first then
  first=i;assert(w and w.n>=60 and w.rough,"the first number of the worn equipment goes first, its last one after the estimates")
  -- An idea for the page, and for nothing else.
  for _,e in ipairs(S.loot.bags) do
   if A.guess(e) then assert(not A.cached(e.key) and V.current(e).status=="pending" and V.answer(V.current(e))~="up") end
  end
 end
 if none==0 and fought+guess>0 and not all then
  all=i;assert(guess>fought,"the estimates come before the fights")
  kept={};for _,e in ipairs(S.loot.bags) do kept[e.key]=A.guess(e) end
 end
 if A.idle() and w and not w.rough and S.goals.quiet then break end
end
assert(worth and first and all and worth<first and first<=all and not A.lastGuessError and not A.lastError,tostring(worth).." "..tostring(first).." "..tostring(all).." "..tostring(A.lastGuessError)..tostring(A.lastError))
local fought,guess=rows();assert(guess==0 and fought>=6)
-- The fights that followed agree with what was announced.
local n=0
for _,e in ipairs(S.loot.bags) do for _,r in ipairs(e.result.rows) do local g=kept[e.key] and kept[e.key][r.slot]
 if g and r.delta then n=n+1;assert(math.abs(g.delta-r.delta)<=1.5*(g.margin+r.margin),e.name.." "..g.delta.." then "..r.delta) end end end
assert(n>=3,n)
-- Switched off, no estimate either: nothing fights for the bags.
A.set(false);for _,e in ipairs(S.loot.bags) do assert(not A.guess(e)) end
''')
    print("First page: the worn total, every piece estimated, then its fights, which agree OK")

PARTS=("honest","apart","first_page")
if __name__=="__main__":
    import parallel
    names=[a for a in sys.argv[1:] if a in PARTS] or PARTS
    parallel.run("estimate",[(name,args) for name in names for args in ([(t,) for t in CLASSES] if name=="honest" else [()])])
    print("Estimates before the fights OK")
