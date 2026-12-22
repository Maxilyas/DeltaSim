-- Every enchant, stone and source of damage has its picture.
local S,M,E,db=DeltaSim,DeltaSimProfiles,DeltaSimEngine,DeltaSimCatalog
local marks,stones=0,0
for _,e in ipairs(db.enchants) do assert(e.icon and e.spell and e.apply);marks=marks+1 end
for id,v in pairs(db.consumes) do if v.kind==6 then assert(v.icon,id);stones=stones+1 end end
assert(marks==204 and stones>0)
S.essential.navigate(3)
local seen={}
for i=1,14 do
 local b=M.preset(i,true)
 local source=S.damageIcons(b)
 local r=E.Run(M.build(b),2,328)
 for name,v in pairs(r.abilities) do if v.dps>0 then
  local a=source(name);assert(a.spell or a.id,name)
  if name=="Main Hand" then assert(a.id==b.gear[16]) end
  if name=="Off Hand" then assert(a.id==b.gear[17]) end
  seen[name]=true
 end end
 -- The page that shows them gives each line the tooltip of that spell or weapon.
 S.replace(b);S.results=r;S.fight.close();S.Draw();assert(not S.lastDrawError,S.lastDrawError)
 local n=0
 for _,bar in ipairs(S.fight.model().bars) do if not bar.others then assert(bar.spell or bar.item,bar.name);n=n+1 end end
 assert(n>=4,i.." "..n)
end
assert(seen.Mutilate and seen.Eviscerate and seen["Deadly Poison"] and seen["Ghostly Strike"])
echo("Icon sources: enchantments, weapon coatings, 14 damage breakdowns, both weapons and proc spells OK")
