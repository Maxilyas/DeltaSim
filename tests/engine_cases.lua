-- Profiles for tests/engine.py: typical replacements for the margins, unusual sheets for the identity checks.
-- Everything is chosen by rank or by a small generator of its own: the same lists in every run.
local M,db=DeltaSimProfiles,DeltaSimCatalog
local class=DeltaSimClasses.active
local presets=class.builds or DeltaSimPresets
local rogue=class.key=="ROGUE"
engineCases={}
local C=engineCases
-- Level 60 pieces of the released phase that fit a slot, best item level first.
local function pieces(slot,effects)
 local list={}
 for id,i in pairs(db.items) do
  if M.fits(i,slot) and (i.phase or 0)<=DeltaSimSources.release.current and (i.ilvl or 0)>=52 and not i.suffix and (effects==nil or not not i.effects==effects) then
   list[#list+1]=id
  end
 end
 table.sort(list,function(a,b)
  local x,y=db.items[a].ilvl,db.items[b].ilvl
  if x~=y then return x>y end
  return a<b
 end)
 return list
end
-- Three kinds of fights: solo questing, a raid boss, a boss with two reinforcements.
C.fights={{name="45 s sans raid",raid=false,duration=45,variation=0},{name="180 s raid",raid=true,duration=180,variation=5},
 {name="90 s raid, 3 cibles",raid=true,duration=90,variation=5,targets=3}}
function C.settings(f)
 local t=M.copy(M.target)
 if f.targets then t.count=f.targets end
 return {duration=f.duration,durationVariation=f.variation or 0,target=t}
end
local base={ROGUE=3,HUNTER={mm=1},PALADIN=1}
function C.sheet(raid,index)
 return M.preset(index or 1,raid,"Human")
end
-- About forty replacements of one piece on a preset sheet: {group, label, apply(sheet)}.
function C.replacements(index)
 local b=C.sheet(true,index)
 local out={}
 local function add(group,label,apply)
  local z=M.copy(b)
  if apply(z)==false then return end
  if M.build(z,C.settings(C.fights[1])).error then return end
  out[#out+1]={group=group,label=label,apply=apply}
 end
 local function swap(group,slot,count,effects)
  local list=pieces(slot,effects)
  local span=math.min(#list,6*count)
  local n=0
  for j=1,span do
   local id=list[j]
   if n<count and (j-1)%math.max(1,math.floor(span/count))==0 and id~=b.gear[slot] and M.canEquip(b.gear,slot,id) then
    local before=#out
    add(group,db.items[id].name,function(z)
     if not M.equip(z,slot,id) then return false end
     z.ench[slot]=b.ench[slot]
     if z.ench[slot] and not M.enchant(z,slot) then z.ench[slot]=nil end
    end)
    n=n+#out-before
   end
  end
 end
 for _,slot in ipairs(rogue and {16,17} or class.key=="PALADIN" and {16} or {16,18}) do
  swap("weapon",slot,class.key=="PALADIN" and 5 or 3,true);swap("weapon",slot,class.key=="PALADIN" and 5 or 3,false)
 end
 swap("trinket",13,5,true);swap("trinket",14,3,true)
 swap("ring",11,3,false);swap("ring",12,3)
 for _,slot in ipairs({1,3,5,7,8,10,6,15}) do swap("armor",slot,1) end
 for _,slot in ipairs({5,7,10,1}) do
  if b.gear[slot] then add("set","sans emplacement "..slot,function(z) z.gear[slot]=nil;z.ench[slot]=nil end) end
 end
 local n=0
 for _,e in ipairs(db.enchants) do
  if n<6 and M.enchantFits(e,db.items[b.gear[16]]) and (e.proc or e.flat) and e.id~=b.ench[16] and (e.phase or 0)<=1 then
   local before=#out
   add("enchant",e.name,function(z) z.ench[16]=e.id end)
   n=n+#out-before
  end
 end
 for _,slot in ipairs({5,10,8,15}) do
  if b.ench[slot] then add("enchant","sans enchantement "..slot,function(z) z.ench[slot]=nil end) end
 end
 return out
end
