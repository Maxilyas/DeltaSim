-- Chained Essence of Eranikus, Forever item 10455, cloud 12766 and periodic 1300240.
local S,M,E=DeltaSim,DeltaSimProfiles,DeltaSimEngine
local name=DeltaSimCatalog.items[10455].name
local def=DeltaSimItems.items[10455].onUse
assert(not M.partialItem(10455) and def.spell==12766 and def.cd==600 and def.dur==20)
assert(def.category==1141 and def.categoryCd==20 and def.period==2 and def.ticks==9)
local opts={duration=180,durationVariation=0,target={level=63,armor=3731,mob=6}}
local b=M.preset(3,true)
assert(M.equip(b,13,nil) and M.equip(b,14,nil))
local empty=E.Run(M.build(b,opts),60,12345)
assert(M.equip(b,13,10455))
assert(not M.equip(b,14,10455))
assert(S.damageIcons(b)(name).id==10455)
local p=M.build(b,opts)
assert(not p.error and #p.warnings==0)
local active=E.Run(p,60,12345)
local a=assert(active.abilities[name])
-- Nine ticks of 140: since the reference of December 23, its cloud always hits.
assert(a.casts==1 and a.ticks==9 and a.miss==0 and a.crits==0)
assert(math.abs(a.dps-(active.dps-empty.dps))<1e-8)
-- Isolate the actual amount from all spell power, spell crit and target debuffs.
p.spellHit=100;p.spellCrit=100;p.stats.sp=500
local function run(seconds)
 p.duration=seconds
 return E.Run(p,1,12345).abilities[name]
end
local full=run(180)
assert(full.dmg==1260 and full.dps==7 and full.ticks==9 and full.crits==0)
local short=run(10)
assert(short.ticks>0 and short.ticks<=5 and short.dmg==short.ticks*140)
p.target.family=9
assert(run(180).dmg==2520)
p.target.curseOfElements=true
assert(math.abs(run(180).dmg-2772)<1e-7)
p.target.curseOfElements=nil;p.target.family=nil
p.spellHit=-100
local sure=run(180)
assert(sure.casts==1 and sure.dmg==1260 and sure.miss==0 and sure.ticks==9)
p.spellHit=100
assert(run(599).casts==1 and run(630).dmg==2520)
-- If the automatic cooldown window is disabled, use it when ready.
p.options.useSnD=false
assert(run(10).ticks==5 and run(630).casts==2)
-- A trinket that suffers more from waiting delays the cloud by 20 seconds, in either slot.
for _,two in ipairs({{21180,10455},{10455,21180}}) do
 assert(M.equip(b,13,nil) and M.equip(b,14,nil))
 assert(M.equip(b,13,two[1]) and M.equip(b,14,two[2]))
 p=M.build(b,opts);p.spellHit=100
 assert(not run(19) and run(48).dmg==1260)
 assert(M.equip(b,14,two[1])==false)
end
for j=1,#DeltaSimPresets do
 local z=M.preset(j,true)
 assert(M.equip(z,13,10455))
 local r=E.Run(M.build(z,opts),2,12345).abilities[name]
 assert(r and r.casts==1 and r.dps>0,z.name)
end
-- Both bag replacements must use the same effect as the character sheet.
local item=assert(S.loot.parse(mockItem(10455)))
local planned,jobs=S.loot.plan(item)
assert(not planned.error and #planned.notes==0 and #jobs==3)
for j=2,3 do
 assert(jobs[j].equipment[j+11]==10455 and E.Run(jobs[j],2,12345).abilities[name].dps>0)
end
-- The creature of the workshop reaches the families that count for it, one after the other.
local oldTarget,T=DeltaSimDB.target,S.texts
DeltaSimDB.target=M.copy(M.target);S.essential.lab("target");S.Draw()
local function another()
 local most
 for _,c in ipairs(S.layout()) do if c.k=="hit" and c.fn and c.tip==T["target.kind"] and (not most or c.x>most.x) then most=c end end
 clickAt(most.x+5,most.y+5);assert(not S.lastDrawError,S.lastDrawError);S.stop()
end
for i=1,9 do another() end
assert(S.profile().target.family==9 and S.profile().target.mob==6)
local _,vsTroll=S.loot.plan(item)
assert(vsTroll[2].target.family==9)
for _,pair in ipairs({{6,14},{1,7},{1,17},{4,4}}) do
 another()
 assert(S.profile().target.mob==pair[1] and S.profile().target.family==pair[2])
end
another()
assert(not S.profile().target.family and S.profile().target.mob==0)
DeltaSimDB.target=oldTarget
echo("Eranikus: 14 presets, both slots, 9 hit rolls, Troll, clipped cloud, cooldowns and loot OK")
