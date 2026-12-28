-- Profiles for tests/engine.py: typical replacements for the margins, unusual sheets for the identity checks.
-- Everything is chosen by rank or by a small generator of its own: the same lists in every run.
local M,db=DeltaSimProfiles,DeltaSimCatalog
local class=DeltaSimClasses.active
local presets=class.builds or DeltaSimPresets
-- The Paladin's prints are older than his roles: they start from the builds of his fights, the first ones.
local known=#presets
-- One who heals beside one who hurts: the side that is in place, both of its roles (DeltaSim/Healers.lua).
local healer=class.combat and class.combat.heals
if class.key=="PALADIN" and way=="" then while presets[known].role~="retribution" do known=known-1 end end
-- A class that casts and heals: the builds of the side in place are the first ones too.
local function plays(b) return (DeltaSim.roles.find(b.role).side=="heal")==(healer==true) end
if DeltaSimCasters and class.roles and not class.engines then while not plays(presets[known]) do known=known-1 end end
-- One engine of two only plays the builds of its own roles, wherever they are in the list (DeltaSim/Stage.lua).
local own={}
-- The role that the tests put in place (tests/modules.py, way: the word after the class) only plays its own builds, and wears what answers a blow.
-- Without a word, a Priest is the one of the shadows. Who holds also wears what answers a blow, and has an aim.
local role=not healer and (way~="" and DeltaSim.roles.now or DeltaSimClasses.active.key=="PRIEST" and DeltaSim.roles.find("shadow")) or nil
local tank=role and role.side=="hold"
for j=1,known do if (not role or presets[j].role==role.key) and (not healer and not class.engines or plays(presets[j])) and (not class.engines or class.engines[presets[j].role]==class.engine) then own[#own+1]=j end end
local rogue=class.key=="ROGUE"
local X=(not class.engines or class.engine=="caster") and DeltaSimCasters or nil -- a class that casts keeps the effects of its pieces in a table of its own
engineCases={first=own[1],casts=X}
local C=engineCases
local function moving(id,i) if X then return X.procs[id]~=nil or X.uses[id]~=nil end return not not i.effects end
-- Level 60 pieces of the released phase that fit a slot, best item level first.
local function pieces(slot,effects)
 local list={}
 for id,i in pairs(db.items) do
  if M.fits(i,slot) and (i.phase or 0)<=DeltaSimSources.release.current and (i.ilvl or 0)>=52 and not i.suffix and (effects==nil or moving(id,i)==effects) then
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
 for j,b in ipairs(presets) do if b.name==index then index=j;break end end -- a number, or the name of a build
 return M.preset(index or own[1],raid,"Human")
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
 for _,slot in ipairs((rogue or class.key=="WARRIOR" and db.items[b.gear[16]].hand~=4) and {16,17} or (class.key=="PALADIN" or class.key=="WARRIOR") and {16} or {16,18}) do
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
-- Unusual sheets and fights, number k: any race, talents, options, special items, consumables, targets, pauses.
local effects={}
for id in pairs(DeltaSimItems.items) do if db.items[id] and not X then effects[#effects+1]=id end end
-- Ragged John's cup lost its effect since the prints were stored: it keeps its place, so that the characters stay the same.
-- The Warrior never had it in his list.
if not X and class.key~="WARRIOR" and db.items[15873] and not DeltaSimItems.items[15873] then effects[#effects+1]=15873 end
for _,list in ipairs(X and {X.procs,X.uses,X.low} or {}) do for id in pairs(list) do if db.items[id] then effects[#effects+1]=id end end end
if tank then for id in pairs(DeltaSimFoe.pieces) do if db.items[id] and not DeltaSimItems.items[id] then effects[#effects+1]=id end end end
table.sort(effects)
local all={}
for id in pairs(db.items) do all[#all+1]=id end
table.sort(all)
local consumes={}
for id in pairs(db.consumes) do consumes[#consumes+1]=id end
table.sort(consumes)
local buffs={}
-- The judgement of another Paladin helps the ones who hold and who heal: the prints of the one who strikes are older than it.
for name in pairs(db.buffs) do if name~="judgementOfWisdom" or class.key~="PALADIN" or way~="" then buffs[#buffs+1]=name end end
table.sort(buffs)
local strikes=class.key=="SHAMAN" and class.engine=="mana" -- the second engine of the Shaman
local races=(class.key=="WARRIOR" or strikes) and M.races or class.key=="DRUID" and {"NightElf","Tauren","HighOrderSkyborne","WindshaperSkyborne"} or {"Human","Dwarf","NightElf","Gnome","HighOrderSkyborne","Orc","Undead","Troll","WindshaperSkyborne"}
local families={}
for name in pairs(class.families or {}) do families[#families+1]=name end
table.sort(families)
function C.random(k)
 local state=k*7919+13
 local function u() state=state*48271%2147483647;return state/2147483647 end
 for _=1,5 do u() end
 local function pick(t) return t[math.floor(u()*#t)+1] end
 local function range(a,b) return a+math.floor(u()*(b-a+1)) end
 local function maybe(p) return u()<p or nil end
 local b=M.preset(own[range(1,#own)],u()<.6,pick(races))
 local o=b.options
 for _=1,range(0,6) do
  local id=pick(u()<.75 and effects or all)
  for _,slot in ipairs(M.slots) do
   if M.fits(db.items[id],slot) and M.canEquip(b.gear,slot,id) and (slot~=16 or u()<.5) then
    -- An enchant put aside stays out: these characters are those of the stored prints, drawn before it came back.
    M.equip(b,slot,id);b.aside=nil
    if db.items[id].suffix then b.suffix[slot]=pick(db.items[id].suffix) end
    break
   end
  end
 end
 for _,slot in ipairs({16,17}) do
  if db.items[b.gear[slot]] and u()<.4 then
   local list={}
   for _,e in ipairs(db.enchants) do if M.enchantFits(e,db.items[b.gear[slot]]) and (e.proc or DeltaSimItems.enchants[e.id]) then list[#list+1]=e.id end end
   if #list>0 then b.ench[slot]=pick(list) end
  end
  if u()<.15 then b.stones[slot]=pick(X and {20750,20747,18262} or {3824,3829,18262}) end
 end
 for _=1,range(0,4) do local id=pick(consumes);if db.consumes[id].kind~=6 then b.consumes[id]=true end end
 for _=1,range(0,3) do local name=pick(buffs);b.buffs[name]=not b.buffs[name] or nil end
 if u()<.1 then b.buffs.flametongueTotem=true;b.buffs.windfuryTotem=nil end
 if rogue then
  if u()<.25 then b.poisons={mh=pick({{kind="IP",rank=6},{kind="DP",rank=4},{kind="TX",rank=1}}),oh=pick({{kind="IP",rank=5},{kind="DP",rank=4},{kind="TX",rank=1}})} end
  local dagger=db.items[b.gear[16]] and db.items[b.gear[16]].wt=="Dagger"
  if maybe(.12) then o.expose=true end
  if maybe(.12) then o.prioSlice=true end
  if maybe(.2) then o.useSnD=u()<.5 end
  if maybe(.2) then o.useVanishGarrote=u()<.5 end
  if maybe(.12) then o.evisCP=range(3,5) end
  if maybe(.12) then o.ruptureMode=range(1,2) end
  if maybe(.1) then o.backstabRank9=true end
  if maybe(.1) then o.eviscerateRank9=true end
  if maybe(.15) then o.stealth=true;o.ambush=dagger end
  if dagger then
   if maybe(.12) then o.ambushVanish=true end
   if maybe(.12) then o.ambushGhost=true end
   if maybe(.2) then o.backstab=true end
  end
 elseif class.key=="HUNTER" then
  if maybe(.4) then o.pet=pick(families) end
  if maybe(.05) then o.pet="PetNone" end
  if maybe(.15) then o.cobra=true end
  if maybe(.15) then o.intimidation=true end
  if maybe(.15) then o.uptime=u() end
  if maybe(.1) then o.multi=true end
  if maybe(.1) then o.noQuiver=true end
  for _,name in ipairs({"noAimed","noArcane","noMulti","noRapid","noSting","noTrap","noVolley"}) do if maybe(.07) then o[name]=true end end
 elseif class.key=="MAGE" then
  if maybe(.25) then o.style=pick(class.combat.lists(b.talents)) end
  for _,name in ipairs({"noScorch","noFireBlast","noBlast","noMind","noCone","noLance","noBarrier","noBlizzard","noEvocation","noGems","bookFire","bookFrost","bookMissiles"}) do if maybe(.1) then o[name]=true end end
 elseif healer then
  if maybe(.5) then o.group=5 end
  local books={};for name in pairs(class.combat.books) do books[#books+1]=name end;table.sort(books)
  for _,name in ipairs(books) do if maybe(.3) then o[name]=true end end
  if class.key=="SHAMAN" and maybe(.3) then o.waterTotem="stream" end
  if class.key=="DRUID" and maybe(.3) then o.innervate="gift" end
  b.loose=true
  for _=1,range(0,8) do local t=pick(pick(DeltaSimData.talentTrees).talents);b.talents[t.key]=range(0,t.max);if b.talents[t.key]==0 then b.talents[t.key]=nil end end
 elseif class.key=="PRIEST" then
  for _,name in ipairs({"noDeath","noPlague","noFocus","embrace"}) do if maybe(.2) then o[name]=true end end
  if maybe(.3) then o.flay=2 end
  if role and role.key=="smite" and maybe(.3) then o.penance=true end
  -- Talents of all kinds, as for the Warrior: a build with some points taken away, others added without a look at the tree.
  b.loose=true
  for _=1,range(0,6) do local t=pick(pick(DeltaSimData.talentTrees).talents);b.talents[t.key]=range(0,t.max);if b.talents[t.key]==0 then b.talents[t.key]=nil end end
 elseif strikes then
  if maybe(.4) then o.imbue=pick({"flametongue","frostbrand","rockbiter","none"}) end
  if maybe(.25) then o.air=pick({"grace","none"}) end
  if maybe(.25) then o.fire=pick({"searing","none"}) end
  if maybe(.25) then o.shock=pick({"frost","none"}) end
  for _,name in ipairs({"noFlame","noStorm","noBolt","noNova","noChain","noEarth","noSpring","noWater","noRage","bookFlame","bookStrength","bookGrace"}) do if maybe(.1) then o[name]=true end end
  -- Talents of all kinds, as for the Warrior: lightning that takes time, no Stormstrike, no Flurry.
  b.loose=true
  for _=1,range(0,8) do local t=pick(pick(DeltaSimData.talentTrees).talents);b.talents[t.key]=range(0,t.max);if b.talents[t.key]==0 then b.talents[t.key]=nil end end
 elseif class.key=="SHAMAN" then
  for _,name in ipairs({"noFlame","noChain","noMastery","noLowRank","noFireTotem","noNova","noSpring","noTide","noWater","noGroupTotems","bookFlame"}) do if maybe(.1) then o[name]=true end end
 elseif class.key=="DRUID" and class.engine=="mana" then
  -- The cat: where he stands, a target that bleeds or cannot, techniques left out, and points moved without a look at the tree.
  for _,name in ipairs({"bleeding","bloodless","noRip","noRake","noShift","noInnervate","noFaerie","ready","bookBite"}) do if maybe(.12) then o[name]=true end end
  if maybe(.3) then o.place=pick({"side","front"}) end
  if tank then for _,name in ipairs({"noRoar","noLacerate","noEnrage"}) do if maybe(.12) then o[name]=true end end;o.aim=pick({"hold","threat","damage"}) end
  b.loose=true
  for _=1,range(0,6) do local t=pick(pick(DeltaSimData.talentTrees).talents);b.talents[t.key]=range(0,t.max);if b.talents[t.key]==0 then b.talents[t.key]=nil end end
 elseif class.key=="DRUID" then
  for _,name in ipairs({"noMoonfire","noSwarm","noStarfire","noHurricane","bookStarfire"}) do if maybe(.1) then o[name]=true end end
  if maybe(.3) then o.innervate=pick({"gift","never"}) end
  -- Out of his form, without Eclipse, with a talent of another tree: some points moved without a look at the tree.
  b.loose=true
  for _=1,range(0,6) do local t=pick(pick(DeltaSimData.talentTrees).talents);b.talents[t.key]=range(0,t.max);if b.talents[t.key]==0 then b.talents[t.key]=nil end end
 elseif class.key=="WARLOCK" then
  if maybe(.25) then o.style=pick(class.combat.lists(b.talents)) end
  if maybe(.25) then o.demon=pick({"Imp","Voidwalker","Succubus","Felhunter"}) end
  if maybe(.25) then o.gift=pick({"Imp","Voidwalker","Succubus","none"}) end
  for _,name in ipairs({"noCurse","noDoom","noAmplify","noCorruption","noSiphon","noImmolate","noBrand","noSoul","noConflagrate","noShadowburn","bookBolt","bookCorruption","bookImmolate"}) do if maybe(.1) then o[name]=true end end
  -- One stone on his weapon beside the oil, and sometimes a build with holes in it.
  if maybe(.4) then b.consumes[13603],b.consumes[13701]=nil,nil;b.consumes[pick({13603,13701})]=true end
  if maybe(.3) then
   b.loose=true
   for _=1,range(1,8) do local t=pick(pick(DeltaSimData.talentTrees).talents);b.talents[t.key]=range(0,t.max);if b.talents[t.key]==0 then b.talents[t.key]=nil end end
  end
 elseif class.key=="WARRIOR" then
  for _,name in ipairs({"overpower","rend","hamstring","dance"}) do if maybe(.12) then o[name]=false end end
  for _,name in ipairs({"recklessness","shoutRank7","heroicRank9"}) do if maybe(.25) then o[name]=true end end
  if maybe(.4) then o.sunder=pick({"none","keep"}) end
  if tank then o.aim=pick({"hold","threat","damage"}) end
  -- Talents of all kinds: a build with some points taken away, others added without a look at the tree.
  b.loose=true
  for _=1,range(0,8) do local t=pick(pick(DeltaSimData.talentTrees).talents);b.talents[t.key]=range(0,t.max);if b.talents[t.key]==0 then b.talents[t.key]=nil end end
 else
  if maybe(.15) then o.seal="righteous" end
  for _,name in ipairs({"noConsecration","noCrusader","noHammer","noShock"}) do if maybe(.1) then o[name]=true end end
 end
 local d={duration=range(8,120),durationVariation=pick({0,0,3,5}),rates={}}
 local t=M.copy(M.target)
 d.target=t
 if tank then t.front=maybe(.2) end
 t.level=pick({63,63,63,62,61,60});t.mob=u()<.6 and range(1,8) or nil;t.family=u()<.3 and range(1,14) or nil
 t.armor=pick({3731,3731,4500,2000,0});t.snowy=maybe(.2);t.bleeding=maybe(.2)
 if maybe(.2) then t.sunder=nil;t.exposeArmor=maybe(.5) end
 if maybe(.2) then t.curseOfElements=nil end
 if maybe(.2) then t.giftOfArthas=nil end
 if maybe(.2) then t.curseOfRecklessness=nil;t.faerieFire=maybe(.5) end
 if u()<.4 then
  t.count=range(2,8)
  if maybe(.5) then t.addStart=range(0,d.duration-2);t.addEnd=maybe(.5) and range(t.addStart+1,d.duration) end
 end
 if u()<.25 then t.pauseLen=range(1,math.floor(d.duration/2));t.pauseAt=range(0,d.duration-t.pauseLen) end
 for _,id in pairs(b.gear) do
  local key=M.rateKey(id)
  if key and u()<.8 then d.rates[key]=type(key)=="string" and range(200,2000) or range(1,6) end
 end
 if u()<.5 then d.rates.e7940=range(1,3) end
 local p=M.build(b,d)
 return not p.error and p or nil
end
