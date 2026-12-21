local db,M,E=DeltaSimCatalog,DeltaSimProfiles,DeltaSimEngine
local function run(b,t,duration)
 local p=M.build(b,{target=t,duration=duration or 5,durationVariation=0})
 assert(not p.error,p.error)
 local r=E.Run(p,1,123)
 assert(r.dps>=0 and r.dps<math.huge)
 return r,p
end
local weapon={};local count,missing,procs,suffix=0,0,0,0
for id,v in pairs(db.items) do
 local slot
 for _,s in ipairs(M.slots) do if M.fits(v,s) then slot=s;break end end
 assert(slot,id)
 local b=M.preset(3,false)
 b.gear[11],b.gear[12],b.gear[13],b.gear[14]=nil,nil,nil,nil
 b.ench={}
 if slot==16 or slot==17 then b.gear[16],b.gear[17]=nil,nil end
 if slot==17 then b.gear[16]=DeltaSimPresets[3].gear[16] end
 assert(M.equip(b,slot,id))
 if v.suffix then
  for _,sid in pairs(v.suffix) do
   assert(db.suffixes[sid],tostring(id).." suffix "..sid)
   assert(v.points,id)
   local link="item:"..id.."::::::::60:1485::1:2:999999:"..sid..":1:28:5239:::::"
   assert(select(3,DeltaSimCharacter.LinkParts(link))==sid,link)
   b.suffix[slot]=sid
   assert(M.build(b).ap>0)
   suffix=suffix+1
  end
 end
 local r,p=run(b,nil,DeltaSimItems.items[id] and 90 or 3)
 if DeltaSimItems.items[id] then procs=procs+1 end
 if M.partialItem(id) then
  local found=false
  for _,w in ipairs(p.warnings) do if w:find(v.name.." · ",1,true)==1 then found=true;break end end
  assert(found,id)
  missing=missing+1
 end
 weapon[slot]=id;count=count+1
end
assert(missing==25,missing)
print("items",count,"with handlers",procs,"warning",missing,"suffix pairs",suffix)
local fits,skipped,uncertain=0,0,0
for _,e in ipairs(db.enchants) do
 local ok
 for id,v in pairs(db.items) do
  if M.enchantFits(e,v) then
   local b=M.preset(3,false)
   for _,s in ipairs(M.slots) do if M.fits(v,s) then
    b.gear[s]=id;b.ench[s]=e.id
    assert(M.enchant(b,s).id==e.id,e.name)
    local r,p=run(b)
    for _,w in ipairs(p.warnings) do if w:find(e.name.." · effet",1,true) then uncertain=uncertain+1 end end
    ok=true;break
   end end
  end
  if ok then break end
 end
 if ok then fits=fits+1 else skipped=skipped+1;print("incompatible",e.name,e.id) end
end
assert(uncertain==1,uncertain)
print("enchants",fits,skipped,"warning",uncertain)
local n=0
for id,x in pairs(db.consumes) do
 local b=M.preset(3,false)
 if x.kind==6 then b.stones[16]=id
 elseif x.kind~=13 then assert(M.toggleFood(b,id)) end
 run(b,nil,22);n=n+1
end
local buffs=0
for k in pairs(db.buffs) do
 local b=M.preset(3,false);M.toggleBuff(b,k);run(b);buffs=buffs+1
end
print("consumes",n,"buffs",buffs)
local b=M.preset(3,false,"Undead")
b.gear[13],b.gear[14]=19949,21670
b.poisons.mh={kind="TX",rank=1}
b.stones={[16]=3824,[17]=3829}
b.consumes={[8956]=true,[250953]=true,[10646]=true,[12450]=true}
b.buffs.flametongueTotem=true
local r=run(b,nil,240)
for _,n in ipairs({"Zandalarian Hero Medallion","Badge of the Swarmguard","Shadow Oil","Frost Oil","Instant Toxin","Oil of Immolation","Dragonfire Potion","Goblin Sapper Charge","Juju Flurry","Touch of the Grave","Flametongue Totem"}) do
 assert(r.abilities[n] and r.abilities[n].casts>0,n)
end
M.toggleFood(b,250951);assert(not b.consumes[250953])
assert(run(b,nil,40).abilities["Caustic Smog Potion"].ticks==12)
M.toggleBuff(b,"battleShout");M.toggleBuff(b,"battleShout2");assert(not b.buffs.battleShout)
for _,race in ipairs(M.races) do
 for mob=1,8 do run(M.preset(7,true,race),{mob=mob},60) end
end
local total=0
for _,tree in ipairs(DeltaSimData.talentTrees) do
 for _,node in ipairs(tree.talents) do
  local p=M.preset(1,false)
  p.talents={[node.key]=node.max}
  local profile=M.build(p,{duration=35,durationVariation=0})
  assert(E.Run(profile,1,123).dps>=0);total=total+1
 end
end
print("races",#M.races,"nodes",total,"extras OK")
