-- The statistics of an object and the bonuses of its set, in words. Shared by every window.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local T,count=S.text,S.count
local fmt,max=string.format,math.max
local W={}
S.describe=W
-- For a class that has roles: every statistic, in the words and the order of its comparisons.
local function said(stats)
 local l={}
 for _,word in ipairs(S.roles.now.order) do
  local v=stats[word]
  if v and v~=0 then l[#l+1]=count(S.comma((fmt("%.1f",v):gsub("%.0$",""))),T("fact."..word)) end
 end
 return l
end
function W.item(i)
 if S.roles.now then
  local l=said(i.stats or {})
  if i.low then table.insert(l,1,fmt("%d–%d / %.1f s",i.low,i.high,i.speed)) end
  if i.flat then l[#l+1]="+"..i.flat.." "..S.text("role.weapon") end
  if i.effects or i.proc then l[#l+1]=S.text("limit.effect") end
  return table.concat(l,"   ")
 end
 local l={}
 if i.low then l[1]=fmt("%d–%d / %.1f s",i.low,i.high,i.speed) end
 if i.flat then l[#l+1]=T("short.flat",i.flat) end
 for _,k in ipairs({"agi","str","ap","rap","holy","pierce","mp5","spi","cr","hr","er","haste","arp","phys","crit","hit","speed","sp","sta","hp","int","sc","sh"}) do
  if i.stats[k] then l[#l+1]=count(i.stats[k],T("short."..k)) end
 end
 if i.damage then l[#l+1]=T("short.damage",i.damage) end
 if i.skills then for id,n in pairs(i.skills) do l[#l+1]="+"..n.." "..(S.texts["short.skill"..id] or T("short.skill")) end end
 if i.effects or i.proc then l[#l+1]=T("short.effect") end
 return table.concat(l,"   ")
end
-- Native set highlights reflect the player's equipment. Show the simulated thresholds separately.
-- What a set gives is only known to an engine. The others say at how many pieces it gives something.
local class=S.class
-- What fights is asked each time: a class can have two engines, one of them in place (Stage.lua).
local function own() return class and class.combat or nil end
local none={}
local rogue={[65]={2},[141]={3},[142]={2,3},[143]={2},[161]={3,4,5},[184]={5},[185]={5},[261]={2},[478]={5},[497]={5},[498]={3},[524]={4,8},[1676]={4},[2071]={2},[2099]={2,4,5},[2130]={3},[2136]={4,5}}
local warrior={[1]={4},[65]={2},[123]={3},[141]={3},[142]={2},[161]={3,4},[163]={3},[189]={5},[261]={2},[474]={5},[496]={3},[523]={6},[1778]={4},[2071]={2},[2102]={4,5},[2130]={3},[2136]={5}}
local striker={[1673]={4},[2101]={3,5},[2106]={5}}
local function special()
 local fights=own()
 if not class then return rogue elseif fights and fights.warrior then return warrior end
 if class.engine=="mana" and not fights.setTexts then return striker end
 return (class.roles or fights) and none or rogue
end
-- setText: what an engine counts. steps: the numbers of pieces that give something, for the roles without one, with the
-- statistics given there and a word for the effect beside them.
local function gives(sid,n)
 local stats,out=db.setGives[sid] and db.setGives[sid][n] or {},{}
 local both=stats.hit and stats.hit==stats.sh
 if both then out[1]=T("bonus.hit",stats.hit) end
 local list,at={},{}
 for j,word in ipairs(S.facts.order) do at[word]=j end
 for word in pairs(stats) do if not (both and (word=="hit" or word=="sh")) then list[#list+1]=word end end
 table.sort(list,function(a,b) if (at[a] or 99)~=(at[b] or 99) then return (at[a] or 99)<(at[b] or 99) end return a<b end)
 for _,word in ipairs(list) do out[#out+1]=S.facts.text({key=word,delta=stats[word]}) end
 if db.setOpen[sid] and db.setOpen[sid][n] then out[#out+1]=T("short.effect") end
 return #out>0 and table.concat(out,", ") or nil
end
local setText,steps
-- A class that casts names what its sets change in a spell (setTexts). Its table only holds what a caster gains: a role that
-- it leaves aside reads the steps, as before its engine.
local function named() local fights=own();return fights and (fights.caster or fights.setTexts) and fights or nil end
S.language.follow(function()
 setText,steps={},{}
 for sid,list in pairs(special()) do
  setText[sid]={}
  for _,n in ipairs(list) do setText[sid][n]=T("bonus."..sid.."."..n) end
 end
 for sid in pairs(db.setNames) do
  local tiers=setText[sid] or {}
  setText[sid]=tiers
  for n,stats in pairs(db.sets[sid] or {}) do
   tiers[n]=tiers[n] or (stats.hit and stats.hit==stats.sh and T("bonus.hit",stats.hit) or W.item({stats=stats}))
  end
  steps[sid]={}
  for _,n in ipairs(class and class.roles and db.setSteps[sid] or {}) do
   local what=gives(sid,n)
   steps[sid][n]=what and T("sets.gives",n,what) or T("sets.bonus",n)
  end
  local texts=named() and named().setTexts
  for n,key in pairs(texts and texts[sid] or {}) do tiers[n]=T(key) end
  local model=S.engine=="rogue" and DeltaSimItems.sets[sid]
  if model then
   for n,bonus in pairs(model.bonuses) do
    local proc=bonus.procs and bonus.procs[1]
    if proc then tiers[n]=tiers[n] or proc.label end
   end
  end
 end
end)
-- A tank reads more of it: what his fights alone count, and what they leave out (WarriorProfiles.lua).
local function counted(sid,n)
 local fights=own()
 local more=fights and fights.step and fights.step(sid,n)
 return more==true and gives(sid,n) or more or setText[sid][n]
end
function W.sets(counts,id)
 if S.ep and S.engine then return "" end
 local sid=db.items[id] and db.items[id].set
 if not sid then return "" end
 local worn=counts[sid] or 0
 local lines={S.engine and T(worn==1 and "bonus.worn" or "bonus.worns",S.names.set(sid),worn) or T(worn>1 and "sets.counts" or "sets.count",S.names.set(sid),worn)}
 for n=1,9 do
  local label=(S.engine or not named()) and counted(sid,n) or not S.engine and steps[sid][n]
  if label then
   lines[#lines+1]=(worn>=n and "|cff00ff00" or "|cff9cb2ca")..(S.engine and T("bonus.line",T(worn>=n and "bonus.on" or "bonus.off"),n,label) or label).."|r"
  end
 end
 if #lines==1 and S.engine then lines[2]="|cff9cb2ca"..T("bonus.none").."|r" end
 return "\n"..table.concat(lines,"\n")
end
function S.setChanges(before,after,oldID,newID)
 local old=db.items[oldID] and db.items[oldID].set
 local new=db.items[newID] and db.items[newID].set
 if old==new then return end
 local changes={}
 if not S.engine then
  -- Each number of pieces crossed, on the way up or down.
  for _,sid in ipairs({old or false,new or false}) do
   local a,b=before[sid] or 0,after[sid] or 0
   for _,n in ipairs(sid and db.setSteps[sid] or {}) do
    if (a>=n)~=(b>=n) then
     local what=gives(sid,n)
     changes[#changes+1]=(b>=n and "|cff00ff00" or "|cffff3333")..S.text(b>=n and "sets.won" or "sets.lost",S.names.set(sid),n)..(what and "   ·   "..what or "").."|r"
    end
   end
  end
  return changes[1] and changes or nil
 end
 local function change(sid,gain)
  if not sid then return end
  local a,b=before[sid] or 0,after[sid] or 0
  local n=max(a,b)
  local label=counted(sid,n)
  if not label or a==b then return end
  local name=S.names.set(sid):gsub(" Armor$","")
  if sid==1676 and n==4 or sid==184 and n==5 then label=T("bonus.energy")
  elseif #label>26 then label=T("bonus.pieces",n) end
  local state=(gain and "|cff00ff00" or "|cffff3333")..T(gain and "bonus.on" or "bonus.lost")
  changes[#changes+1]=fmt("%s   ·   %s (%d)   ·   %s|r",state,name,n,label)
 end
 change(old,false);change(new,true)
 if #changes>0 then return changes end
end
-- What a piece would change in the sets of a sheet.
function W.preview(gear,sets,slot,id)
 local old=gear[slot]
 if not (db.items[id] and db.items[id].set or db.items[old] and db.items[old].set) then return "" end
 local ok,why=M.canEquip(gear,slot,id)
 if not ok then return "\n"..why end
 local after=M.setCounts(gear,slot,id)
 local changes=S.setChanges(sets,after,old,id)
 local note=W.sets(after,id)
 local lost=db.items[old] and db.items[old].set
 if changes and lost and setText[lost][sets[lost]] then
  note=note.."\n"..changes[1]
 end
 return note
end
W.name=S.names.of
-- What a random suffix gives on this piece: its points depend on the piece.
function W.suffix(i,s)
 if not i or not s then return "" end
 local stats={}
 for k,v in pairs(s.stats or {}) do stats[k]=math.floor(v*(i.points or 0)/10000+.5) end
 for k,v in pairs(s.extra or {}) do stats[k]=(stats[k] or 0)+v end
 return W.item({stats=stats})
end
local ranks={"I","II","III","IV","V","VI"}
local vials={IP={6947,6949,6950,8926,8927,8928},DP={2892,2893,8984,8985,20844},TX={5654}}
function W.poison(p) return p and {id=(vials[p.kind] or {})[p.rank],name=T("vial."..p.kind).." "..(ranks[p.rank] or p.rank)} end
W.poisons={}
S.language.follow(function() for j,q in ipairs({{"IP",6},{"DP",5},{"DP",4},{"IP",5},{"IP",4},{"IP",3},{"IP",2},{"IP",1},{"DP",3},{"DP",2},{"DP",1},{"TX",1}}) do
 local one=W.poison({kind=q[1],rank=q[2]})
 W.poisons[j]={kind=q[1],rank=q[2],id=one.id,name=one.name}
end end)
-- Raid and camp buffs: their names, what they do when no number says it, and a spell for the icon.
W.buffs,W.buffTips={},{}
local usual={"markOfTheWild","greaterBlessingOfKings","greaterBlessingOfMight","battleShout","leaderOfThePack","moonkinAura","strengthOfEarthTotem","graceOfAirTotem",
 "windfuryTotem","powerWordFortitude","furiousHowl","atieshMage","campChair","campLodestone","campFishBowl","campSharpeningWheel","campEnchantedLute","darkInspiration"}
S.language.follow(function()
 for j in pairs(W.buffs) do W.buffs[j]=nil end
 for k in pairs(W.buffTips) do W.buffTips[k]=nil end
 local fights=own()
 for _,k in ipairs({"greaterBlessingOfKings","campFishBowl"}) do W.buffTips[k]="" end
 -- Those of a class that casts are other ones (CasterProfiles.lua).
 if not (fights and fights.caster) then W.buffTips.windfuryTotem,W.buffTips.flametongueTotem="","" end
 for _,k in ipairs(fights and fights.tips or {}) do W.buffTips[k]="" end
 local listed,extras={},{}
 for j,k in ipairs(usual) do W.buffs[j]={k};listed[k]=true end
 for k in pairs(db.buffs) do if not listed[k] then extras[#extras+1]=k end end
 local function weight(k) return (W.buffTips[k] or k:find("2$")) and 1 or next(db.buffs[k]) and 2 or 3 end
 table.sort(extras,function(x,y)
  if weight(x)~=weight(y) then return weight(x)<weight(y) end
  return x<y
 end)
 for _,k in ipairs(extras) do W.buffs[#W.buffs+1]={k} end
 for _,q in ipairs(W.buffs) do q[2]=S.texts["buff."..q[1]] or q[1]:gsub("(%u)"," %1"):gsub("^%l",string.upper) end
 for k in pairs(W.buffTips) do W.buffTips[k]=T("buff."..k..".tip") end
end)
W.buffIcons={markOfTheWild=1126,greaterBlessingOfKings=25898,greaterBlessingOfMight=25782,battleShout=6673,leaderOfThePack=17007,moonkinAura=24907,strengthOfEarthTotem=8075,graceOfAirTotem=8835,windfuryTotem=8512,powerWordFortitude=1243,furiousHowl=24604,arcaneIntellect=1459,flametongueTotem=8227,bloodPact=6307,devotionAura=465,
 battleShout2=6673,graceOfAirTotem2=8835,greaterBlessingOfMight2=25782,strengthOfEarthTotem2=8075,retributionAura=7294,greaterBlessingOfSalvation=25895,greaterBlessingOfLight=25890,
 atieshMage=28142,atieshWarlock=28143,atieshPriest=28144,atieshDruid=28145,darkInspiration=1326168,admiralsHat=12022,aspectOfTheWild=20190,
 campChair=1307229,campLodestone=1307254,campFishBowl=1307245,campSharpeningWheel=1307392,campEnchantedLute=1307234,campFirstAidKit=1307244,campIncenseCandle=1307251,campFactionBanner=1307239,campManaWell=1307259,
 concentrationAura=19746,fireResistanceAura=19900,fireResistanceTotem=10538,frostResistanceAura=19898,frostResistanceTotem=10479,shadowResistanceAura=19896,natureResistanceTotem=10601,shadowProtection=10958,
 greaterBlessingOfWisdom=25894,judgementOfWisdom=20355,innervates=29166,manaSpringTotem=10497,manaTideTotems=1325256,powerInfusions=10060,prayerOfSpirit=27681,stoneskinTotem=10408,thorns=9910,trueshotAura=20906}
-- A buff that comes from an item shows that item.
W.buffItems={headmastersCharge=13937}
-- For a tank, the armor of a buff or of a drink comes first: the catalogue does not hold it (Foe.lua).
-- low: the number of the lower rank that he carries.
function W.worn(kind,id,text,low)
 local armor=S.mana and S.mana.firm and S.mana.firm(kind,id)
 armor=armor and (DeltaSimAuras.ranks[low or 0] or {}).firm or armor
 return armor and S.count("+"..armor,T("fact.armorValue"))..(text~="" and "   "..text or "") or text
end
-- What a bonus of the world gives: what it adds, then what it multiplies. Most of them do nothing in a raid.
local parts={"quick","swift","hurt","all","str","agi","sta","int","spi","armor"}
function W.raid() return (S.live and S.live.level or 60)>=60 and (DeltaSimDB.target.level or 63)>=63 end
function W.world(id)
 if W.raid() and DeltaSimAuras.outside[id] then return T("world.raid") end
 local text=W.item({stats=DeltaSimAuras.ranks[id] or {}})
 for _,word in ipairs(parts) do
  local n=(DeltaSimAuras.times[id] or {})[word]
  if n then text=text..(text~="" and "   " or "")..(S.texts["world."..word] and T("world."..word,n) or T("world.one",n,T(word=="armor" and "fact.armorValue" or "fact."..word))) end
 end
 return text
end
-- What a consumable does in the simulation. Nil when nothing of it is simulated.
function W.consume(id,i)
 local mana=S.mana and S.mana.potions[id]
 if mana then
  if not S.mana.warrior then return mana[1].."–"..mana[2].." mana" end
  local more=W.item(i)
  return T("use.rage",mana[1],mana[2])..(more~="" and "   "..more or "")
 end
 -- Thistle Tea is for who has energy: a class with mana says itself whether it drinks some.
 if S.texts["use."..id] and not (S.mana and id==7676 and not (S.mana.drink and S.mana.drink(id,i))) then return T("use."..id) end
 if i.zone then return T("use.zone") end
 local text=W.worn("consumes",id,W.item(i))
 if i.mobs and text=="" then return T("use.target") end
 return text~="" and text or nil
end
-- An enchant: its short name, then what it gives.
local function value(n) return S.comma((fmt("%.2f",n):gsub("0+$",""):gsub("%.$",""))) end
function W.enchant(e)
 if not e then return T("aspect.none") end
 if e.name:find("Amalgamation") then return T("enchant.amalgam") end
 -- The client names an armor kit by its item and the work of an enchanter by its spell:
 -- "Enchant Weapon - Crusader" in English, "Ench. d’arme (Croisé)" in French.
 if e.product then S.names.ask(e.product);return S.names.item(e.product) or (e.name:gsub("^Enchant .- %- ","")) end
 local name=(S.names.spell(e.apply) or e.name):gsub("^Enchant .- %- ","")
 return name:match("%((.+)%)%s*$") or name
end
function W.bonus(e)
 if not e then return T("work.noEnchant") end
 local s=e.stats or {}
 if S.roles.now then
  local l=said(s)
  for j,text in ipairs(l) do l[j]=(text:find("^%-") and "" or "+")..text end
  if e.flat then table.insert(l,1,"+"..e.flat.." "..S.text("role.weapon")) end
  return l[1] and table.concat(l,"   ") or S.mana and S.mana.tell and S.mana.tell(e.id,true) or S.texts["enchant."..e.id] or S.text("limit.effect")
 end
 local l={}
 if e.flat then l[#l+1]=T("enchant.flat",e.flat) end
 for _,k in ipairs({"agi","rap","holy","str","ap","hit","crit","hr","cr","haste","er","sp","sta","int","hp"}) do
  local n=s[k]
  if n and n~=0 then l[#l+1]=count((n>0 and "+" or "")..value(n),T("enchant."..k)) end
 end
 for _,k in ipairs({"speed","spi","mp5","mana","fire","nature","pierce"}) do
  local n=s[k]
  if n and n~=0 then l[#l+1]=count((n>0 and "+" or "")..value(n),T("short."..k)) end
 end
 if #l>0 then return table.concat(l,"   ") end
 -- Armor, resistances, a trade: nothing that the fights of this class count.
 return S.mana and S.mana.guards and S.mana.guards(e.id,true) or S.texts["enchant."..e.id] or S.note(DeltaSimEffectInfo.enchTips[e.id]) or T(e.proc and "enchant.proc" or "enchant.idle")
end
