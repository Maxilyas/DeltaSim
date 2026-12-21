-- Exercisable controller fixture. Only the test client loads this file.
local S,L,I,M=DeltaSim,DeltaSim.loot,DeltaSim.insights,DeltaSimProfiles
local function candidate(id,caption,origin)
 local v=assert(L.parse(mockItem(id)))
 v.origin=origin;v.caption=caption
 L.calculate(v,60);mockDrain()
 local r=v.result
 assert(r.best and not r.error)
 v.rows={}
 for _,row in ipairs(r.rows) do
  local _,status=I.summary(r,row)
  local option={slot=row.slot,unit="DPS",status=status,delta=row.delta,margin=row.margin,
   samples=r.n,old={id=row.old,enchantInfo=M.enchant(S.live,row.slot)},enchant=row.enchantName and row.enchantName:gsub("^Enchant Weapon %- ",""),
   selected=row==r.best,warnings=row.note and {row.note},reasons=row.details}
  v.rows[#v.rows+1]=option
  if option.selected then v.focus=option end
 end
 local src=I.where(id)[1]
 v.location={art=1,zone=I.zone(src[2]) or I.label(src),boss=src[3],tip=I.label(src)}
 return v
end
DeltaSimDB.iterations=200
S.simulate(false,true);mockDrain()
local result=assert(S.results)
local items={
 candidate(17068,"Hache à une main","Butin"),
 candidate(12590,"Dague","Butin"),
 candidate(18821,"Anneau","Butin"),
 candidate(10455,"Bijou","Butin"),
 candidate(8250,"Épaules","Butin"),
 candidate(17075,"Épée à une main","Butin"),
}
local v={page=1,name="Maxilyas",class=S.class.name,level=S.sheet.level,gear=S.sheet.gear,
 unit="DPS",value=result.dps,items=items,source=2,selected=items[1],first=1,
 subtitle=string.format("%d combats    ·    ± %.1f à 95 %%",result.iterations,1.96*result.stdev/math.sqrt(result.iterations)):gsub("%.",","),
 context="Raid    ·    Cible de niveau "..DeltaSimDB.target.level.."    ·    "..DeltaSimDB.duration.." s"}
v.slots={}
for _,slot in ipairs(M.slots) do
 v.slots[slot]={id=v.gear[slot],inventory=slot,enchantInfo=M.enchant(S.sheet,slot)}
end
local function navigation(page)
 v.page=page
 v.items=page==3 and {items[1],items[2],items[4]} or v.source==2 and items or {}
 if page~=1 then v.selected=v.items[1] end
end
v.navigate=navigation
v.setSource=function(i) v.source=i;navigation(2) end
v.scroll=function(step) v.first=math.max(1,v.first+step) end
v.expert=function() S.essentialModel=nil end
v.reset=function() v.restored=true end
for _,obj in ipairs(items) do
 obj.open=function() v.selected=obj;v.page=2 end
 for _,row in ipairs(obj.rows) do
  row.choose=function()
   obj.focus=row
   for _,other in ipairs(obj.rows) do other.selected=row==other end
  end
 end
end
function S.essentialModel()
 if v.page==1 then v.action={label="Voir la comparaison",run=function() navigation(2) end}
 elseif v.page==2 then
  v.action=v.selected and {label="Essayer sur la fiche",run=function() v.tried=v.selected.focus.slot end}
 else
  v.action={label="Comparer les emplacements",run=v.selected.open}
 end
 return v
end
mockView=v
