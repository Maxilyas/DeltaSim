local db,M,E,info=DeltaSimCatalog,DeltaSimProfiles,DeltaSimEngine,DeltaSimEffectInfo
local function run(b,mob,key)
 local cfg={duration=300,durationVariation=0,target=M.copy(M.target),rates={}}
 if key then cfg.rates[key]=10 end
 cfg.target.mob=mob
 local p=M.build(b,cfg);assert(not p.error,p.error)
 local r=E.Run(p,2,123)
 assert(r.dps>0 and r.dps<math.huge)
 return r.abilities,p
end
local n,manual=0,0
for id,tip in pairs(info.tips) do
 local b=M.preset(3,true)
 local slot
 for _,s in ipairs(M.slots) do if M.fits(db.items[id],s) then slot=s;break end end
 assert(slot,id)
 b.ench[slot]=nil;b.stones[slot]=nil
 assert(M.equip(b,slot,id))
 local a,p=run(b,2,id)
 if info.rate[id] then
  manual=manual+1;assert(p.rates[id]==10,id)
  local base=M.build(b);assert(not base.rates[id] and M.partialItem(id),id)
 end
 if id==278264 then assert(p.ohHit==p.hit+2) end
 if id==10725 then assert(a["Gnomish Battle Chicken"].dps>0 and a["Battle Squawk"].casts>0) end
 n=n+1
end
assert(n==78 and manual==7,n.." "..manual)
-- He never shoots: what a bow does when it shoots is out of his fight, and is said so.
for _,id in ipairs({2099,2824,3078,13040,284050}) do assert(info.out[id]=="Attaques à distance uniquement" and not M.partialItem(id),id) end
local guardians=0
for id,seconds in pairs(info.observed) do
 local b=M.preset(3,true)
 for _,s in ipairs(M.slots) do
  if M.fits(db.items[id],s) then assert(M.equip(b,s,id));break end
 end
 local key=M.rateKey(id)
 assert(key=="summon"..id and M.partialItem(id))
 local p=M.build(b,{duration=seconds+15,durationVariation=0,rates={[key]=1200}})
 p.options.useSnD=false
 local name=DeltaSimItems.items[id].name
 assert(E.Run(p,1,12345).abilities[name].dmg==1200,id)
 p.duration=seconds/2
 assert(E.Run(p,1,12345).abilities[name].dmg==600,id)
 p.rates[key]=nil
 assert(not E.Run(p,1,12345).abilities[name])
 guardians=guardians+1
end
assert(guardians==9)
local stamp=M.preset(3,true)
assert(M.equip(stamp,13,276743))
local target=M.copy(M.target)
local normal=M.build(stamp,{target=target})
target.bleeding=true
assert(M.build(stamp,{target=target}).stats.str==normal.stats.str+38)
for id,ppm in pairs({[1728]=1.95,[899]=1,[276786]=2,[280573]=1.75,[8708]=1.95,[12531]=2.95,[274271]=2,[278665]=4.2,[285102]=4.05}) do
 assert(DeltaSimItems.items[id].procs[1].ppm==ppm and not info.rate[id],id)
end
assert(not info.rate[9386] and DeltaSimItems.items[9386].procs[1].ppm>0)
local b=M.preset(3,true)
b.ench[16]=7940
assert(not run(b,7)["Grand Crusader"])
assert(run(b,7,"e7940")["Grand Crusader"].casts>0)
b.ench[17]=7940
local both=M.build(b,{rates={e7940=1}})
local byHand={}
for _,pr in ipairs(E.Prepare(both).procs) do
 if pr.def.rateKey=="e7940" then
  assert(pr.def.stats.str==120 and pr.def.dur==20)
  byHand[pr.hand]=pr
 end
end
assert(byHand.mh.key~=byHand.oh.key and not byHand.mh.ohWhite and not byHand.oh.mhWhite)
assert(byHand.mh.mhChance~=byHand.oh.ohChance)
assert(not run(b,7)["Grand Crusader"])
b.ench[17]=nil
-- A poison is no spell that he casts: these two enchants never answer him (tests/rogue_wear_refs.json).
b.ench[16]=7942
assert(not run(b,7)["Grand Sorcerer"])
b.ench[16]=7210
assert(not run(b,2).Dismantle and not run(b,7).Dismantle)
echo(n,"additional items, manual rates, guardians, offhand accuracy and 3 enchantments OK")
