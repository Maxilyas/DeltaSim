local S,M,E,db=DeltaSim,DeltaSimProfiles,DeltaSimEngine,DeltaSimCatalog
local marks,stones=0,0
for _,e in ipairs(db.enchants) do assert(e.icon and e.spell and e.apply);marks=marks+1 end
for id,v in pairs(db.consumes) do if v.kind==6 then assert(v.icon,id);stones=stones+1 end end
assert(marks==204 and stones>0)
local oldItem,oldSpell=C_Item,C_Spell
local items,spells={},{}
C_Item={GetItemIconByID=function(i)items[i]=true;return i end}
C_Spell={GetSpellTexture=function(i)spells[i]=true;return i end}
S.tab=1;S.slot=16;S.editSlot=true
for _,mode in ipairs({2,4}) do
 S.mode=mode;S.Draw()
 local n=0
 for _,v in ipairs(S.layout()) do
  if v.k=="icon" and v.x==564 then
   assert(v.icon and (mode==4 and v.item and items[v.item] or mode==2 and v.spell and (v.product and items[v.product] or not v.product and spells[v.spell])))
   n=n+1
  end
 end
 assert(n==7)
end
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
 S.replace(b);S.tab=2;S.results=r;S.Draw();assert(not S.lastDrawError)
 for _,v in ipairs(S.layout()) do if v.k=="icon" and v.x==446 then
  assert(v.spell and spells[v.spell] or v.item and items[v.item])
 end end
end
assert(seen.Mutilate and seen.Eviscerate and seen["Deadly Poison"] and seen["Ghostly Strike"])
C_Item=oldItem;C_Spell=oldSpell
print("Icon sources: enchantments, weapon coatings, 14 damage breakdowns, both weapons and proc spells OK")
