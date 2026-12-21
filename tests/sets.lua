-- Regression checks at every piece count, on the way up and back down.
local M,E,S,db=DeltaSimProfiles,DeltaSimEngine,DeltaSim,DeltaSimCatalog
local function bare(i)
 local b=M.preset(i or 3,false)
 b.gear={[16]=b.gear[16],[17]=b.gear[17]};b.ench={}
 return b
end
local b=bare()
local base=M.build(b)
assert(M.equip(b,10,15063))
local one=M.build(b)
assert(one.hit==base.hit and one.spellHit==base.spellHit and one.ap==base.ap+28)
assert(M.equip(b,7,15062))
local two=M.build(b)
assert(two.hit==base.hit+2 and two.spellHit==base.spellHit+2)
assert(M.equip(b,10,nil))
assert(M.build(b).hit==base.hit)
assert(M.equip(b,10,15063))
local parts={{9,226830},{1,226829},{3,226826},{8,226831},{5,226825},{6,226832},{7,226827},{10,226828}}
local function validate(n)
 local p=M.build(b)
 assert((p.sets[1676] or 0)==n)
 local c=E.Prepare(p)
 local gain=0
 for _,pr in ipairs(c.procs) do
  if pr.def.spell==27788 then
   gain=gain+1
   assert(pr.def.amount==20 and pr.def.ppm==.8 and pr.mhWhite and pr.ohWhite and not pr.mhSpecial)
  end
 end
 assert(gain==(n>=4 and 1 or 0))
 local ap=100
 for _,id in pairs(b.gear) do ap=ap+(db.items[id].stats.ap or 0) end
 assert(p.stats.ap==ap+(n>=6 and 40 or 0))
 return p
end
validate(0)
for n,x in ipairs(parts) do
 assert(M.equip(b,x[1],x[2]))
 local p=validate(n)
 assert((p.sets[143] or 0)==(n<=6 and 2 or 8-n))
end
for n=8,1,-1 do assert(M.equip(b,parts[n][1],nil));validate(n-1) end
-- Force a successful proc roll. Only a counted Windfury swing and the normal white swing qualify.
local c=E.Prepare(M.build(M.preset(3,true)))
local energy
for _,pr in ipairs(c.procs) do if pr.def.spell==27788 then energy=pr end end
assert(energy);energy.mhChance=1;c.procs={energy}
local triggered=0
local it=setmetatable({t=0,c=c,procReady={},fireProc=function(_,pr)assert(pr==energy);triggered=triggered+1 end},E.Iter)
it:rollProcs("mh",true);assert(triggered==0)
it:rollProcs("mh",true,nil,false,true);assert(triggered==1)
it:rollProcs("mh",false);assert(triggered==2)
-- A replacement can lose one threshold and reach a different one simultaneously.
local live=S.live
S.live=M.preset(3,true);S.live.level=60
assert(M.equip(S.live,9,nil) and M.equip(S.live,10,226828))
local r,jobs=S.loot.plan(S.loot.parse(mockItem(15063,931)))
local row=r.rows[1]
assert(row.ench==8206 and jobs[1].sets[1676]==4 and jobs[2].sets[1676]==3)
assert(jobs[1].sets[143]==1 and jobs[2].sets[143]==2)
assert(row.setChanges[1]:find("Darkmantle 4 → 3",1,true))
assert(row.setChanges[2]:find("Devilsaur 1 → 2",1,true))
S.live=live
-- Conditional set stats, weapon skill and combo point spender costs.
local z=bare(1)
for slot,id in pairs({[5]=10399,[7]=10400,[10]=10401,[8]=10402,[6]=10403}) do assert(M.equip(z,slot,id)) end
local normal=M.build(z)
assert(M.build(z,{target={mob=6}}).ap==normal.ap+15 and normal.mh.skill==M.build(bare(1)).mh.skill+1)
local x=bare()
assert(M.equip(x,15,18204) and M.equip(x,2,18205))
assert(M.build(x,{target={mob=6}}).ap==M.build(x).ap+15+27+30)
local budget=E.Prepare(M.build(x)).costs[11275]
for slot,id in pairs({[13]=19954,[5]=19834,[3]=19835,[2]=19617,[9]=19836}) do assert(M.equip(x,slot,id)) end
assert(E.Prepare(M.build(x)).costs[11275]==budget-5)
local grim=M.preset(8,true)
local cost=E.Prepare(M.build(grim)).costs[1325758]
assert(M.equip(grim,10,nil) and E.Prepare(M.build(grim)).costs[1325758]==cost+5)
print("Set counts and thresholds, simultaneous gain/loss, Windfury, ability costs and conditional stats OK")
