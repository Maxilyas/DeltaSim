local db,M,E,info=RogueSimCatalog,RogueSimProfiles,RogueSimEngine,RogueSimEffectInfo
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
assert(n==56 and manual==12)
for id,ppm in pairs({[1728]=1.9,[899]=1,[8708]=1.95,[12531]=2.95,[274271]=2,[278665]=4.2,[285102]=4.05}) do
 assert(RogueSimItems.items[id].procs[1].ppm==ppm and not info.rate[id],id)
end
assert(not info.rate[9386] and RogueSimItems.items[9386].procs[1].ppm>0)
local b=M.preset(3,true)
b.ench[16]=7940
assert(not run(b,7)["Grand Crusader"])
assert(run(b,7,"e7940")["Grand Crusader"].casts>0)
b.ench[16]=7942
assert(run(b,7)["Grand Sorcerer"].casts>0)
b.ench[16]=7210
assert(not run(b,2).Dismantle)
assert(run(b,7).Dismantle.dps>0)
print("56 additional items, manual rates, guardians, offhand accuracy and 3 enchantments OK")
