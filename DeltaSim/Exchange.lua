-- An outfit as text: the format that wowsims.com reads (Import, Addon) and the one it writes
-- (Export, JSON), plus a weight string for Pawn. Read from ui/features/import-export of WoWSims.
local S,M,db,C=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimCharacter
local max=math.max
local X={}
S.exchange=X
-- The seventeen places in the order of the simulator.
local order={1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18}
local races={Human="Human",Dwarf="Dwarf",NightElf="Night Elf",Gnome="Gnome",Orc="Orc",Undead="Undead",Troll="Troll",
 HighOrderSkyborne="High Order Skyborne",WindshaperSkyborne="Windshaper Skyborne"}

-- ---- JSON, only what these two formats need
local function quote(s) return '"'..tostring(s):gsub('[%c"\\]',function(c) return string.format("\\u%04x",c:byte()) end)..'"' end
local function read(text)
 local at=1
 local value
 local function skip() at=text:find("[^ \t\r\n]",at) or #text+1 end
 local function fail() error("json",0) end
 local function word()
  local out={}
  at=at+1
  while true do
   local a=text:find('["\\]',at) or fail()
   out[#out+1]=text:sub(at,a-1)
   if text:sub(a,a)=='"' then at=a+1;return table.concat(out) end
   local e=text:sub(a+1,a+1)
   if e=="u" then
    local n=tonumber(text:sub(a+2,a+5),16) or fail()
    out[#out+1]=n<128 and string.char(n) or "?";at=a+6
   else out[#out+1]=({n="\n",t="\t",r="\r",b="",f=""})[e] or e;at=a+2 end
  end
 end
 local function list(close,one)
  local t={}
  at=at+1;skip()
  if text:sub(at,at)==close then at=at+1;return t end
  local n=0
  while true do
   n=n+1;one(t,n);skip()
   local c=text:sub(at,at);at=at+1
   if c==close then return t,n elseif c~="," then fail() end
  end
 end
 local depth=0
 function value()
  skip()
  depth=depth+1
  if depth>40 then fail() end
  local c=text:sub(at,at)
  local v
  if c=="{" then
   v=list("}",function(t)
    skip()
    if text:sub(at,at)~='"' then fail() end
    local k=word();skip()
    if text:sub(at,at)~=":" then fail() end
    at=at+1;t[k]=value()
   end)
  elseif c=="[" then
   local count
   v,count=list("]",function(t,n) t[n]=value() end)
   v.count=count or 0
  elseif c=='"' then v=word()
  else
   local token=text:match("^[%w%+%-%.]+",at) or fail()
   at=at+#token
   if token=="null" then v=nil elseif token=="true" then v=true elseif token=="false" then v=false
   else v=tonumber(token);if not v then fail() end end
  end
  depth=depth-1
  return v
 end
 return value()
end
function X.decode(text)
 local ok,v=pcall(read,text or "")
 return ok and type(v)=="table" and v or nil
end

-- ---- out
function X.export(b)
 local items={}
 for j,slot in ipairs(order) do
  local id=b.gear[slot]
  if id then
   local one='{"id":'..id
   if b.ench[slot] then one=one..',"enchant":'..b.ench[slot] end
   if b.suffix[slot] then one=one..',"randomSuffix":'..b.suffix[slot] end
   items[j]=one.."}"
  else items[j]="null" end
 end
 return '{"class":'..quote(S.class.key:lower())..',"race":'..quote(races[b.race] or b.race)..',"level":'..(b.level or 60)..',"flavor":"forever","talents":'..quote(C.TalentString(b.talents))
  ..',"gear":{"items":['..table.concat(items,",").."]}}"
end

-- ---- the whole fight, as a page of the site writes it (Export, JSON): the outfit, what he drinks, who helps him, who he
-- strikes and for how long. The names are those of its files (proto/buffs.proto, common.proto). A habit of the workshop has no
-- word there, and the list of priorities stays the one of the page.
local groups={
 raidBuffs="arcaneIntellect prayerOfSpirit markOfTheWild powerWordFortitude shadowProtection fireResistanceAura frostResistanceAura shadowResistanceAura fireResistanceTotem frostResistanceTotem natureResistanceTotem strengthOfEarthTotem graceOfAirTotem windfuryTotem flametongueTotem battleShout trueshotAura furiousHowl aspectOfTheWild leaderOfThePack moonkinAura campLodestone campSharpeningWheel campFirstAidKit campIncenseCandle campFactionBanner campEnchantedLute campFishBowl campManaWell campChair",
 partyBuffs="bloodPact devotionAura manaSpringTotem manaTideTotems retributionAura concentrationAura atieshMage atieshWarlock atieshDruid atieshPriest stoneskinTotem darkspear admiralsHat darkInspiration headmastersCharge",
 buffs="greaterBlessingOfKings greaterBlessingOfMight greaterBlessingOfWisdom greaterBlessingOfSalvation greaterBlessingOfLight innervates powerInfusions thorns",
 debuffs="judgementOfWisdom"}
local part={}
for key,names in pairs(groups) do for name in names:gmatch("%a+") do part[name]=key end end
-- A rank, or how many cast it, where the others are a plain yes.
local number={strengthOfEarthTotem=1,graceOfAirTotem=1,battleShout=1,greaterBlessingOfMight=1,greaterBlessingOfWisdom=1,manaTideTotems=1,darkInspiration=5,innervates=1,powerInfusions=1,
 atieshMage=1,atieshWarlock=1,atieshDruid=1,atieshPriest=1,stoneskinTotem=1}
local weakens={sunder="sunderArmor",exposeArmor="exposeArmor",curseOfRecklessness="curseOfRecklessness",faerieFire="faerieFire",curseOfElements="curseOfElements",giftOfArthas="giftOfArthas",
 insectSwarm="insectSwarm",curseOfWeakness="curseOfWeakness",vindication="vindication",shout="demoralizingShout"}
-- The cat of a Hunter, by its attack speed (ManaProfiles.lua).
local tamed={[.74]="SlowerAttackIII",[.8]="SlowerAttackII",[1.17]="FasterAttackI",[1.25]="FasterAttackII",[1.33]="FasterAttackIII",[1.43]="FasterAttackIV",[1.54]="FasterAttackV",[1.67]="FasterAttackVI",[2]="FasterAttackVII"}
-- What the page of each class asks besides: its word for the class, the options, the distance and the reaction (presets.ts,
-- defaults.siml, builds/*.siml).
local pages={
 ROGUE=function() return "rogue","{}",5 end,
 HUNTER=function(o) return "hunter",'{"quiverBonus":18714,"ammo":18042,"petType":'..quote(o.pet and o.pet~="PetNone" and o.pet or "PetNone")..',"petUptime":'..(o.uptime or 1)..(o.cobra and ',"cobraReflexes":true' or "")..(o.pet=="Cat" and tamed[o.petSpeed or 1] and ',"petAttackSpeed":'..quote(tamed[o.petSpeed]) or "")..(o.style=="sv_weave" and ',"missedWeaves":0.1' or "").."}",(o.style=="sv_melee") and 5 or 12 end,
 PALADIN=function() return "retributionPaladin","{}",25 end,
 WARRIOR=function(o) return "dpsWarrior",'{"queueDelay":250,"startingRage":50,"useBattleShout":true,"defaultStance":"WarriorStanceBerserker","stanceSnapshot":true'..(o.shoutRank7 and ',"hasBattleShoutRank7":true' or "").."}",25 end,
 MAGE=function() return "mage",'{"defaultMageArmor":"MageArmorMageArmor"}',20 end,
 PRIEST=function(_,b) return "dpsPriest",'{"armor":"InnerFire","preShadowform":true}',S.class.combat.homeless(b) and 8 or 20 end,
 WARLOCK=function(o,b,d)
  local D=S.class.combat
  local demon,gift
  if D and D.demons then demon,gift=D.demons(b.talents or {},D.style(b,d.duration),o) end
  return "warlock",'{"armor":"DemonArmor","soulShards":32,"summon":'..quote(demon or "NoSummon")..',"sacrificedDemon":'..quote(gift or "NoSummon")..',"curseOptions":'..quote(o.noCurse and "NoCurse" or "Elements").."}",20
 end,
 SHAMAN=function() return "elementalShaman","{}",20 end,
 DRUID=function() return "balanceDruid","{}",20 end,
 -- A healer has the page of a healer: a prayer heals his group there, and one jump is enough for one person.
 ["PRIEST.heal"]=function(o) return "healerPriest",'{"armor":"InnerFire"}',20,nil,',"prayerOfMendingJumps":'..(o.group or 1) end,
 ["PALADIN.heal"]=function() return "holyPaladin","{}",20 end,
 ["SHAMAN.heal"]=function() return "restorationShaman","{}",20 end,
 ["DRUID.heal"]=function() return "restorationDruid","{}",20 end,
 -- The second engine of a class has a page of its own (Stage.lua). Then come its reaction, the options that are not those of the
 -- class, whether he stands in front, whether the enemy bleeds.
 ["SHAMAN.enhancement"]=function(o)
  local sits=({flametongue="FlametongueWeapon",frostbrand="FrostbrandWeapon",rockbiter="RockbiterWeapon",none="NoImbue"})[o.imbue or ""] or "WindfuryWeapon"
  return "enhancementShaman",'{"imbueMh":'..quote(sits).."}",5,"100"
 end,
 ["DRUID.cat"]=function(o)
  return "feralCatDruid","{}",25,nil,(o.place and ',"cannotShredTarget":true' or "")..(o.bleeding and not o.bloodless and ',"assumeBleedActive":true' or ""),o.place=="front",o.bloodless
 end,
}
-- Who holds the enemy has the page of a tank: he is the one it looks at, and somebody heals him (defaults.siml, presets.ts).
local holders={
 WARRIOR=function(o) return "protectionWarrior",'{"queueDelay":250,"useBattleShout":true,"defaultStance":"WarriorStanceDefensive","stanceSnapshot":true'..(o.shoutRank7 and ',"hasBattleShoutRank7":true' or "").."}",0,nil,nil,true end,
 PALADIN=function() return "protectionPaladin","{}",5,nil,nil,true end,
 DRUID=function(o) return "feralBearDruid","{}",25,nil,o.bleeding and not o.bloodless and ',"assumeBleedActive":true' or "",true,o.bloodless end,
}
X.pages=pages
local function object(t) local keys={};for k in pairs(t) do keys[#keys+1]=k end;table.sort(keys);for j,k in ipairs(keys) do keys[j]=quote(k)..":"..t[k] end;return "{"..table.concat(keys,",").."}" end
function X.fight(b,d)
 local D=S.class.combat
 local t,sides=d.target,{raidBuffs={},partyBuffs={},buffs={},debuffs={}}
 local role=S.roles.now
 local holds=role and role.side=="hold" and holders[S.class.key]
 if holds then t=M.copy(t);DeltaSimFoe.helped(t) end
 for name,on in pairs(b.buffs) do
  local plain=name:gsub("2$","")
  local side=on and part[plain]
  if side then
   local value=number[plain]
   if value and plain~=name then value=2 end
   -- The totem of a group that improved it gives a fifth more.
   if plain=="manaSpringTotem" then value=(db.buffs[plain].mp5 or 0)>=30 and 2 or 1 end
   sides[side][plain]=tostring(value or true)
  end
 end
 for word,name in pairs(weakens) do if t[word] then sides.debuffs[name]="true" end end
 -- ---- what he drinks and spreads: one place for each kind, a list for the elixirs and for the rest (ConsumesSpec).
 local drinks,elixirs,rest={},{},{}
 for id,on in pairs(b.consumes) do
  local x=on and db.consumes[id]
  local kind=x and x.kind
  local place=kind==1 and (holds and DeltaSimFoe.potions[id] and "defensivePotId" or (x.mana or D and D.potions and D.potions[id]) and "resourcePotId" or "offensivePotId") or kind==2 and "flaskId" or kind==3 and id~=12217 and "foodId"
   or kind==5 and id~=10646 and "explosiveId" or kind==12 and "conjuredId" or (kind==13 or kind==6) and "mhWeaponImbueId"
  if kind==11 then elixirs[#elixirs+1]=id elseif place and not drinks[place] then drinks[place]=tostring(id) elseif x then rest[#rest+1]=id end
 end
 for slot,place in pairs({[16]="mhImbueId",[17]="ohImbueId"}) do if b.stones[slot] then drinks[place]=tostring(b.stones[slot]) end end
 for hand,place in pairs({mh="mhWeaponImbueId",oh="ohWeaponImbueId"}) do
  local poison=S.describe.poison(b.poisons[hand])
  if poison then drinks[place]=tostring(poison.id) end
 end
 table.sort(elixirs);table.sort(rest)
 if #elixirs>0 then drinks.elixirIds="["..table.concat(elixirs,",").."]" end
 if #rest>0 then drinks.extraIds="["..table.concat(rest,",").."]" end
 -- ---- the outfit
 local items={}
 for j,slot in ipairs(order) do
  local id=b.gear[slot]
  items[j]=id and object({id=tostring(id),enchant=b.ench[slot] and tostring(b.ench[slot]),randomSuffix=b.suffix[slot] and tostring(b.suffix[slot])}) or "{}"
 end
 -- ---- the enemy: the 28th number of the list is his armor, the 30th his health
 local stats={}
 for j=1,30 do stats[j]=0 end
 stats[28],stats[30]=max(0,(t.armor or 3731)-(t.armorReduction or 0)),1428900
 local page,options,away,reaction,more,front,bloodless=(holds or D and pages[D.key or ""] or pages[S.class.key])(b.options or {},b,d)
 -- The creature looks at who is alone: whoever strikes from up close, but for the cat that stands beside it.
 if t.front and S.context.strikes() and not (b.options or {}).place then front=true end
 local one=object({level=tostring(t.level or 63),mobType=tostring(t.mob or 0),creatureFamily=tostring(t.family or 0),bleedImmune=bloodless and "true" or nil,stats="["..table.concat(stats,",").."]"})
 local foes={}
 for j=1,max(1,t.count or 1) do foes[j]=one end
 local race=b.race or "Human"
 return object({
  player=object({name=quote("DeltaSim"),race=quote("Race"..race),class=quote("Class"..S.class.key:sub(1,1)..S.class.key:sub(2):lower()),talentsString=quote(C.TalentString(b.talents)),
   equipment='{"items":['..table.concat(items,",").."]}",consumables=object(drinks),buffs=object(sides.buffs),
   -- The list of priorities of the page, not the one that was left there.
   rotation='{"type":"TypeAuto"}',[page]='{"options":{"classOptions":'..options..(more or "").."}}",inFrontOfTarget=front and "true" or nil,
   -- The site reads the race and the options with these beside them only.
   healingModel=holds and '{"hps":550,"cadenceSeconds":0.63,"cadenceVariation":1.45,"absorbFrac":0.033,"burstWindow":6,"inspirationUptime":'..(t.inspired or 0).."}" or "{}",profession1=quote("Engineering"),profession2=(b.gear[13]==13503 or b.gear[14]==13503) and quote("Alchemy") or nil,reactionTimeMs=reaction or "150",reactionTimeMaxMs=reaction or "350",channelClipDelayMs="100",channelClipDelayMaxMs="250",distanceFromTarget=tostring(away)}),
  tanks=holds and '[{"type":"Player"}]' or nil,
  raidBuffs=object(sides.raidBuffs),partyBuffs=object(sides.partyBuffs),debuffs=object(sides.debuffs),
  encounter=object({duration=tostring(d.duration or 180),durationVariation=tostring(S.context.around(d) or 0),executeProportion20="0.2",executeProportion35="0.35",targets="["..table.concat(foes,",").."]"}),
 })
end

-- ---- in. Returns a sheet part and a report of what was read, or nothing and a reason.
local function find(t) return t.gear or t.equipment or type(t.player)=="table" and (t.player.equipment or t.player.gear) or nil end
function X.import(text)
 local t=X.decode(text)
 if not t then return nil,S.text("trade.unreadable") end
 local player=type(t.player)=="table" and t.player or t
 local class=tostring(player.class or ""):lower():gsub("^class","")
 if class~="" and class~=S.class.key:lower() then return nil,S.text("trade.otherClass") end
 local gear=find(t)
 local items=type(gear)=="table" and type(gear.items)=="table" and gear.items
 local code=player.talentsString or player.talents
 if not items and type(code)~="string" then return nil,S.text("trade.nothing") end
 local out={read=0,unknown=0,enchants=0}
 if items then
  out.gear,out.ench,out.suffix={},{},{}
  local spare={}
  local function put(slot,q)
   out.gear[slot]=q.id;out.read=out.read+1
   local suffix=tonumber(q.randomSuffix)
   if suffix and suffix~=0 and db.suffixes[suffix] then out.suffix[slot]=suffix end
   local enchant=tonumber(q.enchant)
   if enchant and enchant~=0 then
    out.ench[slot]=enchant
    if not M.enchant(out,slot) then out.ench[slot]=nil;out.enchants=out.enchants+1 end
   end
  end
  for j=1,items.count or 0 do
   local q=items[j]
   local id=type(q)=="table" and tonumber(q.id)
   if id and id~=0 then
    q.id=id
    local i=db.items[id]
    -- A list with holes keeps its places. Otherwise the kind of the piece decides.
    if not i then out.unknown=out.unknown+1
    elseif order[j] and M.fits(i,order[j]) and not out.gear[order[j]] then put(order[j],q)
    else spare[#spare+1]=q end
   end
  end
  for _,q in ipairs(spare) do
   for _,slot in ipairs(order) do if not out.gear[slot] and M.fits(db.items[q.id],slot) then put(slot,q);break end end
  end
  if out.read==0 then return nil,S.text("trade.nothing") end
 end
 if type(code)=="string" and code~="" and code~="--" then
  local talents=C.ParseTalentString(code)
  if talents and M.points(talents)>0 and M.validTalents(talents) then out.talents=talents end
 end
 return out
end

-- ---- an outfit in short, "1=19984/1508,2=15411//12": place, piece, enchant, suffix. Two outfits are the same one
-- when these lines are, and one of them fits in the saved file (History.lua).
function X.pack(o)
 local list={}
 for _,slot in ipairs(M.slots) do
  local id,ench,suffix=o.gear[slot],(o.ench or {})[slot],(o.suffix or {})[slot]
  if id then list[#list+1]=slot.."="..id..((ench or suffix) and "/"..(ench or "") or "")..(suffix and "/"..suffix or "") end
 end
 return table.concat(list,",")
end
function X.unpack(text)
 local o={gear={},ench={},suffix={}}
 for slot,id,rest in tostring(text):gmatch("(%d+)=(%d+)([^,]*)") do
  local ench,suffix=rest:match("^/(%d*)/?(%d*)$")
  slot=tonumber(slot)
  o.gear[slot],o.ench[slot],o.suffix[slot]=tonumber(id),tonumber(ench or ""),tonumber(suffix or "")
 end
 return o
end
-- The same with the talents and the way of playing: what a number was measured on.
function X.sign(o)
 local play={}
 for k,v in pairs(o.options or {}) do play[#play+1]=k.."="..tostring(v) end
 table.sort(play)
 return X.pack(o).."|"..(o.talents and C.TalentString(o.talents) or "").."|"..table.concat(play,",")
end

-- ---- weights for Pawn, in the names it knows. Rates are per percent, as its tooltip lines read.
local pawn={["Puissance d'attaque"]="Ap",["PA à distance"]="Rap",["Agilité"]="Agility",["Force"]="Strength",["Critique"]="CritRating",["Toucher"]="HitRating",
 ["Expertise"]="ExpertiseRating",["Hâte"]="HasteRating",["Puissance des sorts"]="SpellDamage"}
function X.pawn(weights,name)
 local out={}
 for _,w in ipairs(weights or {}) do
  local key=pawn[w.name]
  if key and w.value>0 then out[key]=w.value end
 end
 -- A piece with "+X attack power" gives as much ranged attack power, and Pawn reads one line only.
 if out.Rap then out.Ap=(out.Ap or 0)+out.Rap end
 for _,key in ipairs({"Ap","Rap","Agility","Strength","SpellDamage","CritRating","HitRating","ExpertiseRating","HasteRating"}) do
  if out[key] then out[#out+1]=key.."="..string.format("%.3f",out[key]) end
 end
 if #out==0 then return end
 return '( Pawn: v1: "DeltaSim '..(name or S.text("class."..S.class.key))..'": Class='..S.class.key:sub(1,1)..S.class.key:sub(2):lower()..", "..table.concat(out,", ").." )"
end
