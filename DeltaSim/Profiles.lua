-- Build both sides from the same level-60 rules. Never add gear to sheet totals.
local db, C = DeltaSimCatalog, DeltaSimCharacter
local S, T = DeltaSim, DeltaSim.text
local M = {}
DeltaSimProfiles = M

M.slots = {1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18}
M.slotNames,M.mobNames = {},{}
S.language.follow(function()
 for slot=1,18 do M.slotNames[slot]=slot==4 and "" or T("slot."..slot) end
 for mob=0,13 do M.mobNames[mob+1]=T("mob."..mob) end
end)
M.families={[10]={6,9},[11]={6,14},[12]={1,7},[13]={1,17},[14]={4,4}}
-- The peoples of each class, as the character creation of the client offers them (CLASS_RACES of the reference).
local peoples={WARRIOR="Human Dwarf NightElf Gnome HighOrderSkyborne Orc Undead Tauren Troll WindshaperSkyborne",PALADIN="Human Dwarf Undead",
 HUNTER="Human Dwarf NightElf HighOrderSkyborne Orc Tauren Troll WindshaperSkyborne",ROGUE="Human Dwarf NightElf Gnome HighOrderSkyborne Orc Undead Troll WindshaperSkyborne",
 PRIEST="Human Dwarf NightElf Gnome Undead Troll",SHAMAN="Dwarf Orc Tauren Troll WindshaperSkyborne",MAGE="Human Gnome HighOrderSkyborne Orc Undead Troll",
 WARLOCK="Human Gnome Orc Undead Troll",DRUID="NightElf HighOrderSkyborne Tauren WindshaperSkyborne"}
M.races = {}
for race in (peoples[DeltaSimClasses and DeltaSimClasses.active and DeltaSimClasses.active.key] or peoples.ROGUE):gmatch("%a+") do M.races[#M.races+1]=race end
local offsets = {Human={0,0},Dwarf={2,-4},NightElf={-3,5},Gnome={-5,3},HighOrderSkyborne={-3,4},Orc={3,-3},Undead={-1,-2},Troll={1,2},WindshaperSkyborne={-4,3}}
local skills={Axe=1,Mace=3,Sword=5,Dagger=9,Fist=10}
local kind = {1,2,3,0,5,8,9,10,6,7,11,11,12,12,4,13,13,14}
M.raid = {markOfTheWild=true,strengthOfEarthTotem=true,windfuryTotem=true,battleShout=true,leaderOfThePack=true,graceOfAirTotem=true,powerWordFortitude=true,greaterBlessingOfKings=true,greaterBlessingOfMight=true}
M.food = {[274275]=true,[13452]=true,[250335]=true,[247755]=true,[12460]=true,[12451]=true,[8412]=true,[12217]=true,[250072]=true,[250943]=true,[7676]=true}
M.target = {level=63,armor=3731,sunder=true,curseOfElements=true,curseOfRecklessness=true,giftOfArthas=true}
M.buffGroups = {
 {"leaderOfThePack","moonkinAura","campChair"},{"windfuryTotem","flametongueTotem"},
 {"greaterBlessingOfKings","campFishBowl"},{"markOfTheWild","campEnchantedLute"},
 {"strengthOfEarthTotem","strengthOfEarthTotem2","campSharpeningWheel"},
 {"greaterBlessingOfMight","greaterBlessingOfMight2","campLodestone"},
 {"battleShout","battleShout2","furiousHowl"},{"graceOfAirTotem","graceOfAirTotem2"},
 {"powerWordFortitude","campFirstAidKit"},{"arcaneIntellect","campIncenseCandle"}
}
function M.copy(t)
 if type(t)~="table" then return t end
 local r={}; for k,v in pairs(t) do r[k]=type(v)=="table" and M.copy(v) or v end; return r
end
-- A table that a sheet can change and that no profile ever writes: its talents, its buffs, what it drinks. The profiles of a search
-- share one copy, and it is compared each time: a sheet changed since then gets another one.
local shared=setmetatable({},{__mode="k"})
function M.share(t)
 if type(t)~="table" then return t end
 local c=shared[t]
 if not c or not S.same(c,t) then c=M.copy(t);shared[t]=c end
 return c
end
function M.raidMode(b,enable)
 b.buffs=M.copy(enable and M.raid or {})
 b.consumes=M.copy(enable and M.food or {})
 b.stones=enable and {[16]=18262,[17]=18262} or {}
end
-- A sheet kept before the fights of its class, read again: take(b) gives it the talents that it lacks. A raid is prepared behind
-- the player at level 60 only (UI.lua, characterSheet). From 0.29 to 0.38.1 this very step prepared one below it too, blessings
-- without a drink nor an oil: the second version of a sheet has lost them.
function M.migrate(b,live,take)
 if not b or b.dpsVersion==2 then return end
 local young,first=(live.level or 60)<60,not b.dpsVersion
 if first then take(b) end
 if first and not young then M.raidMode(b,true)
 elseif young and (first or b.autoRaid and next(b.buffs or {}) and not next(b.consumes or {}) and not next(b.stones or {}) and S.same(b.buffs,M.raid)) then
  -- What was read of him, as for a new character.
  for _,k in ipairs({"buffs","consumes","stones","poisons"}) do b[k]=M.copy(live[k] or {}) end
  b.kept,b.autoRaid=nil,nil
 end
 b.dpsVersion=2
end
function M.preset(index,raid,race)
 local x=DeltaSimPresets[index]
 local ip,dp={kind="IP",rank=6},{kind="DP",rank=4}
 local b={name=S.modelName(x.name),race=race or "Human",gear=M.copy(x.gear),ench=M.copy(x.ench),suffix=M.copy(x.suffix or {}),talents=C.ParseTalentString(x.code),
  options={backstab=x.backstab or false,useSnD=not x.noSlice},poisons={mh=x.flip and dp or ip,oh=x.flip and ip or dp}}
 M.raidMode(b,raid);b.autoRaid=raid;return b
end
-- The name of a people as the data write it. The client says Scourge for an undead, and one single word for the two Skyborne
-- peoples: their faction tells them apart (CLASS_RACES of the reference).
function M.people(race)
 if race=="Scourge" then return "Undead" end
 if race=="Skyborne" then return UnitFactionGroup and UnitFactionGroup("player")=="Horde" and "WindshaperSkyborne" or "HighOrderSkyborne" end
 return race
end
function M.live(settings,prev)
 local p=C.Read(settings)
 local b={name=UnitName("player") or T("sheet.current"),race=M.people(p.race) or "Human",gear=p.equipment,ench=p.allEnchants,suffix=p.suffix,pendingLinks=p.pendingLinks,
  talents=p.talents,poisons=p.poisons,level=p.level,options={useVanishGarrote=settings.useVanishGarrote},warnings={}}
 if not p.sources.talents then
  if (p.level or 60)<60 and C.untouched(p.level) then b.bare=true else b.unreadable=true;b.warnings[1]=T("warn.talents") end
 end
 if p.secrets>0 then b.warnings[#b.warnings+1]=T("warn.hidden") end
 if p.talentPoints>0 and p.talentPoints<51 and p.level==60 then b.warnings[#b.warnings+1]=T("warn.points",p.talentPoints) end
 if not next(p.poisons) then b.warnings[#b.warnings+1]=T("warn.poison") end
 if p.level~=60 then b.warnings[#b.warnings+1]=T("warn.level") end
 M.raidMode(b,false)
 if not prev then
  local mh,oh=C.TemporaryEnchants()
  for id,stone in pairs(db.consumes) do if stone.kind==6 and stone.effect then
   if mh==stone.effect then b.stones[16]=id end
   if oh==stone.effect then b.stones[17]=id end
  end end
 end
 if prev then
  for _,k in ipairs({"consumes","buffs","stones","options"}) do b[k]=prev[k] or {} end
 end
 return b
end
-- A fishing pole is no weapon: whoever holds one is asked about the pieces that he fights with, so the hands are those of his last weapon. Without
-- this, the whole addon stopped at "pick a weapon" while he fished. The client says what it is, by its class and its kind.
function M.pole(id)
 local ask=C_Item and C_Item.GetItemInfoInstant or GetItemInfoInstant
 if not ask or not id or issecretvalue and issecretvalue(id) then return false end
 local ok,_,_,_,_,_,class,kind=pcall(ask,id)
 return ok and not (issecretvalue and (issecretvalue(class) or issecretvalue(kind))) and class==2 and kind==20
end
-- Why nothing fights: no weapon, or a fishing pole and no weapon seen before.
function M.unarmed() local S=DeltaSim;return T(S and S.live and S.live.fishing and "error.fishing" or "error.mainHand") end
function M.angler(live,state)
 local ok,id=pcall(GetInventoryItemID,"player",16)
 if not ok or not state then return live end
 if M.pole(id) then
  live.fishing=true
  -- No weapon known: the pole stays where it is, with both hands on it. No shield is better than an empty place beside it.
  local kept=state.hands
  if not kept or not kept[16] then return live end
  for slot=16,17 do
   local one=kept[slot] or {}
   live.gear[slot],live.ench[slot],live.suffix[slot]=one.id,one.ench,one.suffix
   if live.pendingLinks then live.pendingLinks[slot]=nil end
  end
  if live.pendingLinks and not next(live.pendingLinks) then live.pendingLinks=nil end
 elseif live.gear[16] and not (live.pendingLinks and (live.pendingLinks[16] or live.pendingLinks[17])) then
  local hands={}
  for slot=16,17 do if live.gear[slot] then hands[slot]={id=live.gear[slot],ench=live.ench[slot],suffix=live.suffix[slot]} end end
  state.hands=hands
 end
 return live
end
-- The areas ("biomes") of a fight, by the AreaType numbers of WoWSims (sim/core/target.go). Any number of
-- them, none when unset. Snow keeps the field that earlier versions saved.
local rules=DeltaSimAreas or {items={},sets={}}
function M.areas(target)
 local here={}
 for a,on in pairs(target and target.biomes or {}) do if on then here[a]=true end end
 if target and target.snowy then here[3]=true end
 return here
end
-- A factor counts once, however many of its areas the fight is in (sim/core/area.go).
function M.inside(rule,here)
 for _,a in ipairs(rule.areas) do if here[a] then return true end end
 return false
end
-- Stats of areas add to the printed ones, one entry per area (sim/core/database.go areaStats).
function M.areaStats(i,here,add)
 if i.areas then for a,stats in pairs(i.areas) do if here[a] then add(stats) end end end
end
local function times(stats,k)
 local out={}
 for key,v in pairs(stats) do out[key]=v*k end
 return out
end
function M.setStats(id,pieces,stats,here)
 local rule=(rules.sets[id] or {})[pieces]
 return rule and rule.amount and M.inside(rule,here) and times(stats,rule.amount) or stats
end
local function placed(effect,rule,here)
 if not effect or not rule or not M.inside(rule,here) then return effect end
 local z=M.copy(effect)
 local use=z.onUse
 if use and use.stats then
  if rule.amount then use.stats=times(use.stats,rule.amount) end
  if rule.dur then use.dur=use.dur*rule.dur end
 end
 if use and use.mana and rule.amount then use.mana=use.mana*rule.amount end
 for _,a in ipairs(z.procs or {}) do if rule.amount and a.stats then a.stats=times(a.stats,rule.amount) end end
 -- WoWSims casts the second spell on the same proc. A roll of its own at the same rate has the same mean.
 if rule.extra then z.procs[#z.procs+1]=rule.extra end
 return z
end
-- The rows of Items.lua as these areas make them. Both engines read their effects here.
function M.itemEffect(id,target)
 local rule=rules.items[id]
 return rule and placed(DeltaSimItems.items[id],rule,M.areas(target)) or DeltaSimItems.items[id]
end
function M.setEffect(id,target)
 local set,list=DeltaSimItems.sets[id],rules.sets[id]
 if not set or not list then return set end
 local z={name=set.name,bonuses={}}
 for n,bonus in pairs(set.bonuses) do z.bonuses[n]=placed(bonus,list[n],M.areas(target)) end
 return z
end
function M.fits(i,slot)
 return i and i.kind==kind[slot] and not (slot==16 and i.hand==3 or slot==17 and i.hand==1)
end
-- Only occupied, matching equipment slots contribute. A preview replaces one slot.
function M.setCounts(gear,replaceSlot,replacement)
 local counts={}
 for _,slot in ipairs(M.slots) do
  local id=gear[slot]
  if slot==replaceSlot then id=replacement end
  local i=db.items[id]
  if i and i.set and M.fits(i,slot) then counts[i.set]=(counts[i.set] or 0)+1 end
 end
 return counts
end
local effectInfo=DeltaSimEffectInfo
-- The effect of a bow waits for its own shots: it does nothing for a class that never shoots in a fight.
if not (DeltaSimClasses and DeltaSimClasses.active and DeltaSimClasses.active.key=="HUNTER") then
 for id in pairs(effectInfo.tips) do
  local item,rules=db.items[id],DeltaSimItems.items[id]
  local shots=item and item.ranged and rules and rules.procs and #rules.procs>0
  for _,proc in ipairs(shots and rules.procs or {}) do
   local hears=proc.hears
   shots=shots and (hears=="weapon" or hears=="rangedAuto" or type(hears)=="table" and hears.bowWhite and not hears.mhWhite)
  end
  if shots then effectInfo.tips[id]=nil;effectInfo.out[id]="Attaques à distance uniquement" end
 end
end
function M.rateKey(id,enchant)
 if enchant then return id==7940 and "e7940" or nil end
 if effectInfo.observed[id] then return "summon"..id end
 return effectInfo.rate[id] and id or nil
end
function M.partialItem(id)
 local i=db.items[id]
 if i and (effectInfo.observed[id] or effectInfo.missing[id]) then return true end
 return i and not effectInfo.out[id] and (i.effects or DeltaSimItems.unsupportedItems[id]) and (not DeltaSimItems.items[id] or effectInfo.rate[id]) or false
end
function M.partialEnchant(e)
 return e and not effectInfo.enchOut[e.id] and (e.proc or DeltaSimItems.unsupportedEnchants[e.id]) and (not DeltaSimItems.enchants[e.id] or e.id==7940) or false
end
function M.enchantFits(e,i)
 if not i or (e.off or false)~=(i.wt=="OffHand") or i.ranged==4 then return false end
 for _,k in ipairs(e.types) do if k==i.kind then return true end end
 return false
end
-- The enchants that carry this number: one for each kind of piece. The search of an outfit asks a hundred thousand times.
local named,of,count
local nobody={}
function M.enchants(id)
 if of~=db.enchants or count~=#db.enchants then
  named,of,count={},db.enchants,#db.enchants
  for _,e in ipairs(of) do named[e.id]=named[e.id] or {};named[e.id][#named[e.id]+1]=e end
 end
 return named[id] or nobody
end
function M.enchant(b,s)
 local id=b.ench[s]
 if id then for _,e in ipairs(M.enchants(id)) do if M.enchantFits(e,db.items[b.gear[s]]) then return e end end end
end
-- Enchants that say nothing but against one kind of creature: so many points more on each blow and on each spell
-- (enchants_auto_gen.go, A_MOD_DAMAGE_DONE_CREATURE). A second one of the same name adds nothing.
for id,q in pairs({[249]={1,2,"+2 dégâts par coup et par sort contre les Bêtes"},[853]={1,6,"+6 dégâts par coup et par sort contre les Bêtes"},[854]={4,6,"+6 dégâts par coup et par sort contre les Élémentaires"}}) do
 for _,e in ipairs(M.enchants(id)) do e.mobs={[q[1]]={phys=q[2],sp=q[2]}} end
 if DeltaSimEffectInfo and DeltaSimEffectInfo.enchTips then DeltaSimEffectInfo.enchTips[id]=q[3] end
end
-- What an enchant adds against this target. seen: those of the other hand.
function M.hunt(e,target,seen)
 if not e.mobs or seen[e.id] then return end
 seen[e.id]=true
 return e.mobs[target.mob or 0]
end
-- The types of the game, with one hand when both exist. Staves and polearms take stones and oils too: no Rogue holds one.
local subclasses={Axe=0,Mace=4,Polearm=6,Sword=7,Staff=10,Fist=13,Dagger=15}
-- Those of the lower levels are in no preparation (Tips.lua): only the beta asks what one brings.
M.coats={}
function M.stone(id) return id and (db.consumes[id] or M.coats[id]) or nil end
function M.stoneFits(i,stone)
 local n=i and subclasses[i.wt]
 return n and stone and stone.kind==6 and (not stone.mask or math.floor(stone.mask/2^n)%2==1)
end
-- Raid defaults are applied only on import, explicit reset or a new weapon.
function M.prepareHand(b,slot)
 local hand=slot==16 and "mh" or "oh"
 local i=db.items[b.gear[slot]]
 if not i or not subclasses[i.wt] then b.poisons[hand]=nil;b.stones[slot]=nil;return end
 local instantFirst=b.talents.Mutilate or b.talents.Venom
 local ip=(slot==16)==(not not instantFirst)
 b.poisons[hand]=b.poisons[hand] or (ip and {kind="IP",rank=6} or {kind="DP",rank=4})
 if not b.stones[slot] and M.stoneFits(i,db.consumes[18262]) then b.stones[slot]=18262 end
end
function M.prepareRaid(b,enabled,overrides)
 M.raidMode(b,enabled)
 b.autoRaid=enabled
 b.poisons={};b.kept=nil
 if enabled then
  b.poisons.mh=M.copy(overrides and overrides.poisonMH)
  b.poisons.oh=M.copy(overrides and overrides.poisonOH)
  for _,slot in ipairs({16,17}) do
   b.stones[slot]=nil
   M.prepareHand(b,slot)
  end
 end
end
-- How many pieces of one family can be worn together. The reference counts two crafted pieces of the "Artisan's Tier", as
-- after an unlock that this character may not have: the client answers for him (ItemDocumentation.lua).
local allowed={}
function M.limit(id,i)
 local family=i.limit
 if allowed[family]==nil and C_Item and type(C_Item.GetItemUniquenessByID)=="function" then
  local ok,_,_,count,category=pcall(C_Item.GetItemUniquenessByID,id)
  local function plain(v) return type(v)=="number" and not (issecretvalue and issecretvalue(v)) end
  if ok and plain(count) and count>0 and plain(category) and category==family then allowed[family]=count end
 end
 local most=allowed[family] or i.quantity or 1
 -- What the character wears already is allowed, whatever the count says.
 local worn=0
 for _,other in pairs(DeltaSim.live and DeltaSim.live.gear or {}) do if db.items[other] and db.items[other].limit==family then worn=worn+1 end end
 return math.max(most,worn)
end
function M.forget() allowed={} end
-- A weapon that the catalog does not know, a fishing pole first: the client says at once that it takes both hands.
local function unknownWide(id)
 local ask=C_Item and C_Item.GetItemInfoInstant or GetItemInfoInstant
 if not id or db.items[id] or type(ask)~="function" then return false end
 local ok,_,_,_,where,_,class,kind=pcall(ask,id)
 return ok and (where=="INVTYPE_2HWEAPON" or class==2 and kind==20)
end
function M.canEquip(gear,s,id)
 local i=db.items[id]
 if id and not M.fits(i,s) then return false,T("error.slot") end
 if s==17 and id and unknownWide(gear[16]) then return false,T("error.twoHands") end
 if i then
  local n=0
  for j,other in pairs(gear) do if j~=s then
   if i.unique and other==id then return false,T("error.unique") end
   if i.limit and db.items[other] and i.limit==db.items[other].limit then n=n+1 end
  end end
  if i.limit and n>=M.limit(id,i) then return false,T("error.limit") end
 end
 return true
end
-- The poison and the stone of a hand leave with a weapon that cannot take them, and wait in the sheet for one that can:
-- a trial never spoils the preparation. bare remembers that a hand had no poison by choice. True when there is nothing
-- left to prepare.
function M.hold(b,s)
 local h=s==16 and "mh" or "oh"
 local i=db.items[b.gear[s]]
 local k=M.copy(b.kept and b.kept[s] or {})
 local armed=i and subclasses[i.wt] and true or false
 local done=not armed
 if DeltaSimClasses.active.key=="ROGUE" then
  if not armed and not k.bare then k.bare,k.poison,b.poisons[h]=true,b.poisons[h],nil
  elseif armed and k.bare then b.poisons[h],k.bare,k.poison,done=k.poison,nil,nil,true end
 end
 local stone=b.stones[s]
 if stone and not M.stoneFits(i,db.consumes[stone]) then k.stone,b.stones[s]=stone,nil
 elseif not stone and k.stone and M.stoneFits(i,db.consumes[k.stone]) then b.stones[s],k.stone=k.stone,nil
 elseif stone then k.stone=nil end
 if next(k) or b.kept then
  b.kept=M.copy(b.kept or {});b.kept[s]=next(k) and k or nil
  if not next(b.kept) then b.kept=nil end
 end
 return done
end
-- The enchant of a place follows the pieces that can hold it. An empty place, or a piece that cannot, puts it aside:
-- the next one takes it back, as it does for a poison.
function M.follow(b,s)
 local e,aside=b.ench[s],b.aside and b.aside[s]
 if e and not M.enchant(b,s) then
  b.ench[s]=nil;b.aside=M.copy(b.aside or {});b.aside[s]=e
 elseif not e and aside and b.gear[s] then
  b.ench[s]=aside
  if not M.enchant(b,s) then b.ench[s]=nil;return end
  b.aside=M.copy(b.aside);b.aside[s]=nil
  if not next(b.aside) then b.aside=nil end
 end
end
function M.equip(b,s,id)
 local ok,reason=M.canEquip(b.gear,s,id)
 if not ok then return false,reason end
 local i=db.items[id]
 local prior=db.items[b.gear[s]]
 local newSlot=not prior or not subclasses[prior.wt]
 b.gear[s]=id; b.suffix[s]=nil
 M.follow(b,s)
 if (s==16 or s==17) and not M.hold(b,s) and newSlot and b.autoRaid then M.prepareHand(b,s) end
 return true
end
function M.points(t,tree)
 local n=0
 for j,tr in ipairs(DeltaSimData.talentTrees) do if not tree or j==tree then
  for _,v in ipairs(tr.talents) do n=n+(t[v.key] or 0) end
 end end
 return n
end
local talents={}
for _,tr in ipairs(DeltaSimData.talentTrees) do for _,v in ipairs(tr.talents) do talents[v.key]=v end end
function M.validTalents(t)
 if not t or M.points(t)>(M.most or 51) then return nil,T("error.points") end
 for _,tr in ipairs(DeltaSimData.talentTrees) do
  local spent,last,prior=0,-1,0
  for _,v in ipairs(tr.talents) do
   if v.row~=last then prior=spent; last=v.row end
   local r=t[v.key] or 0
   if r>v.max or r<0 then return nil,T("error.rank") end
   if r>0 and prior<v.row*5 then return nil,T("error.row",v.name,v.row*5) end
   local req=talents[DeltaSimPrereqs[v.key]]
   if r>0 and req and (t[req.key] or 0)<req.max then return nil,T("error.need",v.name,req.name) end
   spent=spent+r
  end
 end
 return true
end
function M.rank(b,t,d)
 local nextRank=(b.talents[t.key] or 0)+d
 if nextRank<0 or nextRank>t.max then return false,T("error.bounds") end
 local now=M.copy(b.talents);now[t.key]=nextRank>0 and nextRank or nil
 local ok,msg=M.validTalents(now);if not ok then return false,msg end
 b.talents=now; b.options.useSnD=nil;b.options.backstab=nil
 return true
end
function M.toggleBuff(b,k)
 local on=not b.buffs[k]
 for _,g in ipairs(M.buffGroups) do
  for _,v in ipairs(g) do if v==k then for _,a in ipairs(g) do b.buffs[a]=nil end end end
 end
 b.buffs[k]=on or nil
end
-- What a buff of the sheet gives. b.buffs[k] is true, or the number of the spell that was read on him (Present.lua): a rank below that of
-- level 60, or a bonus that he went and got in the world. Auras.lua has the numbers of those. Most of these do nothing in a raid instance,
-- as their text says (outside): the target tells it, but for a fight that he really fought (b.lived, Review.lua), read where it does something.
local function void(b,on,target) return DeltaSimAuras.outside[on] and not b.lived and target and (target.level or 63)>=63 end
function M.gives(b,k,target)
 local on=b.buffs and b.buffs[k]
 if not on or on==true then return on and db.buffs[k] or nil end
 local A=DeltaSimAuras
 local row,more=A.ranks[on],A.grown[on]
 if void(b,on,target) then return nil end
 if not more then return row or not A.world[on] and db.buffs[k] or nil end
 -- Who cast it is taken for as old as he is.
 local out,level={},b.at or b.level or 60
 for word,n in pairs(row) do out[word]=math.floor(n+more[1]*math.max(0,math.min(level,more[3])-more[2])+1e-8) end
 return out
end
-- One number of a buff that an engine plays by itself, a totem or thorns: usual, but for a lower rank.
function M.part(p,k,word,usual)
 local on=p.buffs and p.buffs[k]
 local row=on and on~=true and DeltaSimAuras.ranks[on]
 return row and row[word] or usual
end
-- What they multiply: the five attributes (all) or one of them, the pace of everything (quick) or that of the blows (swift), the damage (hurt),
-- the armor. Every word answers 1 without any of them.
local once=setmetatable({},{__index=function() return 1 end})
function M.times(b,target)
 local whole,parts
 for _,on in pairs(b.buffs or {}) do
  local row=on~=true and on and DeltaSimAuras.times[on]
  -- Whole numbers until the end: the order of the buffs changes no digit.
  if row and not void(b,on,target) then
   whole,parts=whole or {},parts or {}
   for word,n in pairs(row) do whole[word],parts[word]=(whole[word] or 1)*(100+n),(parts[word] or 1)*100 end
  end
 end
 if not whole then return once end
 for word,n in pairs(whole) do whole[word]=n/parts[word] end
 return setmetatable(whole,getmetatable(once))
end
-- What cannot stay beside this consumable.
function M.rivals(b,id)
 local c=db.consumes[id]
 local remove={}
 for k in pairs(c and b.consumes or {}) do
  local v=db.consumes[k]
  if k==id or not v then
  elseif (c.group and c.group==v.group) or (c.category==103 and v.category==103) or (v.kind==c.kind and (c.kind==1 or c.kind==2 or c.kind==5 or c.kind==12 or c.kind==3 and k~=12217 and id~=12217)) then
   remove[#remove+1]=k
  end
 end
 return remove
end
function M.toggleFood(b,id)
 if b.consumes[id] then b.consumes[id]=nil;return true end
 for _,k in ipairs(M.rivals(b,id)) do b.consumes[k]=nil end
 b.consumes[id]=true;return true
end
-- Elixirs, scrolls, Juju Power, Juju Might and Bogling Root: as many as wanted, but each statistic counts the strongest
-- of them alone. Three buffs of the group already give more of theirs than any of them (ruling R-0054 of the reference).
-- The cat of a Mage counts beside them all (`apart`, EV-0329).
local beside={[12451]=true,[12460]=true,[5206]=true}
function M.brew(id,x) return x.kind==11 or x.kind==4 and not x.apart or beside[id] or false end
function M.brews(b)
 local best,full={},{int=b.buffs.arcaneIntellect,spi=b.buffs.prayerOfSpirit,sta=b.buffs.powerWordFortitude}
 for id in pairs(b.consumes) do
  local x=db.consumes[id]
  if x and M.brew(id,x) then for k,v in pairs(x.stats) do if not full[k] then best[k]=math.max(best[k] or 0,v) end end end
 end
 return best
end
-- b.at: the level where the fights are played, 60 when it says nothing. Below it the bare character is the one of Growth.lua.
-- b.lack: the points of weapon skill that each hand lacks. b.unlearned: the ranks that he has not learned, by spell.
function M.build(b,settings)
 settings=settings or {}
 local level=b.at or 60
 local bare=level<60 and DeltaSimGrowth.bare(b.race,level) or nil
 local p={level=level,unlearned=b.unlearned,race=b.race,target=M.copy(settings.target or M.target),duration=settings.duration or 180,durationVariation=settings.durationVariation or 5,
  talents=M.share(b.talents),equipment=M.copy(b.gear),enchants={},poisons=M.copy(b.poisons),options=M.copy(b.options),warnings=M.copy(b.warnings or {}),
  buffs=M.share(b.buffs),consumes=M.share(b.consumes),sets=M.setCounts(b.gear),stats={},stones={}}
 local function warn(s) p.warnings[#p.warnings+1]=s end
 local here=M.areas(p.target)
 p.target.biomes=next(here) and here or nil;p.target.snowy=here[3]
 p.rates={}
 local function effect(key,label,id)
  if not key then warn(T("warn.about",label,S.note(effectInfo.missing[id]) or T("warn.effect")));return end
  local value=settings.rates and settings.rates[key]
  if effectInfo.observed[id] then
   if value and value>0 then
    p.rates[key]=value
    warn(T("warn.summoned",label,value))
   else warn(T("warn.summon",label)) end
  elseif value and value>0 then
   p.rates[key]=value
   warn(T("warn.rated",label,value))
  else warn(T("warn.rate",label)) end
 end
 local s,t=p.stats,p.talents
 local offset=offsets[b.race]
 if not offset then warn(T("warn.race"));offset={0,0} end
 s.str,s.agi,s.ap=80+offset[1],130+offset[2],100
 if bare then s.str,s.agi,s.ap=bare.str,bare.agi,bare.ap end
 local function add(st,scale)
  for k,v in pairs(st or {}) do s[k]=(s[k] or 0)+(scale and math.floor(v*scale/10000+0.5) or v) end
 end
 local skill,flat,hunts={},{},{}
 for _,slot in ipairs(M.slots) do
  local id=b.gear[slot];local i=db.items[id]
  if i and M.fits(i,slot) then
   add(i.stats); if i.mobs then add(i.mobs[p.target.mob]) end
   M.areaStats(i,here,add)
   if i.suffix then
    local suffix
    for _,sid in ipairs(i.suffix) do if sid==b.suffix[slot] then suffix=db.suffixes[sid];break end end
    if suffix then add(suffix.stats,i.points);add(suffix.extra) else warn(T("warn.suffix",i.name)) end
   end
   if i.skills then for k,v in pairs(i.skills) do skill[k]=(skill[k] or 0)+v end end
   if id==276743 and p.target.bleeding then add({str=DeltaSimItems.items[id].bleedStrength}) end
   if M.partialItem(id) then effect(M.rateKey(id),i.name,id) end
   local e=M.enchant(b,slot)
   if e then
    add(e.stats);add(M.hunt(e,p.target,hunts));flat[slot]=e.flat
    if slot==16 or slot==17 then p.enchants[slot==16 and "mh" or "oh"]=e.id end
    if M.partialEnchant(e) then effect(M.rateKey(e.id,true),e.name) end
   elseif b.ench[slot] then warn(T("warn.enchant",b.ench[slot],M.slotNames[slot])) end
   local stone=M.stone(b.stones[slot])
   if M.stoneFits(i,stone) then
    p.stones[slot]=b.stones[slot];add(stone.stats); flat[slot]=(flat[slot] or 0)+(stone.flat or 0)
   elseif stone then warn(T("warn.stone",stone.name,i.name)) end
  elseif id then warn(T("warn.item",M.slotNames[slot],id)) end
 end
 add(b.more) -- Shares.lua
 for id,n in pairs(p.sets) do
  for qty,st in pairs(db.sets[id] or {}) do if n>=qty then add(M.setStats(id,qty,st,here)) end end
 end
 if p.target.mob==6 then
  if (p.sets[161] or 0)>=3 then add({ap=15}) end
  if (p.sets[261] or 0)>=2 then add({ap=30}) end
  if (p.sets[2099] or 0)>=4 then add({ap=36}) end
 end
 if (p.sets[161] or 0)>=5 then skill[skills.Dagger]=(skill[skills.Dagger] or 0)+1 end
 if (p.sets[2136] or 0)>=4 then skill[skills.Sword]=(skill[skills.Sword] or 0)+1 end
 local function weapon(slot)
  local i=db.items[b.gear[slot]]
  if not i or not skills[i.wt] or not i.speed or not i.low or not M.fits(i,slot) then return end
  local mn,mx=i.low,i.high
  local suf=i.suffix and db.suffixes[b.suffix[slot]]
  if i.reduced and suf and suf.caster then mn=i.reduced.weaponDamageMin or mn;mx=i.reduced.weaponDamageMax or mx end
  return {type=i.wt,speed=i.speed,min=mn+(flat[slot] or 0),max=mx+(flat[slot] or 0),skill=(skill[skills[i.wt]] or 0)-(b.lack and b.lack[slot] or 0)}
 end
 p.mh,p.oh=weapon(16),weapon(17)
 if not p.oh then p.poisons.oh=nil end
 
 if not b.loose and not M.validTalents(t) then p.error=T("error.tree") end
 if not p.mh then p.error=M.unarmed() end
 -- Below level 60 a Rogue fights with what he has found: without two daggers, he does without Mutilate (Abilities.lua).
 if t.Mutilate and not bare and (not p.mh or p.mh.type~="Dagger" or not p.oh or p.oh.type~="Dagger") then p.error=T("error.daggers") end
 -- Backstab takes the back of the target. There, below level 60, a dagger serves it better than Sinister Strike until he has
 -- Aggression or a better technique: 2 to 12 % more damage on average in this engine, from level 5 to level 50.
 if p.options.backstab==nil then p.options.backstab=not p.target.front and not t.Mutilate and not t.Hemorrhage and (t.PuncturingWounds or bare and not t.Aggression) and p.mh and p.mh.type=="Dagger" or false end
 if (p.options.backstab or p.options.ambush or p.options.ambushVanish or p.options.ambushGhost) and (not p.mh or p.mh.type~="Dagger") then p.error=T("error.dagger") end
 for k,on in pairs(b.buffs) do if on then add(M.gives(b,k,p.target)) end end
 local times=M.times(b,p.target)
 add(M.brews(b))
 for id in pairs(b.consumes) do
  local x=db.consumes[id]
  if x then
   if x.kind==1 then p.potion=x;p.potionID=id
   elseif x.kind==5 and x.damage then
    if (id==13180 or id==22151) and p.target.mob~=8 then warn(T("warn.undead",x.name))
    elseif x.stun and p.target.level>=63 then warn(T("warn.stun",x.name))
    else p.bomb=x end
   elseif id==12450 then p.juju=true
   elseif x.kind~=12 and x.kind~=5 and not M.brew(id,x) then add(x.stats) end
   if x.mobs then add(x.mobs[p.target.mob]) end
   if x.zone and p.target.zone then
    for _,z in ipairs(x.zone) do for _,zone in ipairs(z.zoneIds) do if zone==p.target.zone then add(z.stats) end end end
   end
  end
 end
 p.primaryMult=(b.buffs.greaterBlessingOfKings and 1.10 or b.buffs.campFishBowl and 1.08 or 1)*times.all
 p.strength=math.floor(s.str*p.primaryMult*times.str+1e-8);p.agility=math.floor(s.agi*p.primaryMult*times.agi+1e-8)
 p.ap=s.ap+p.strength+p.agility
 if b.race=="Undead" then
  p.maxHealth=(bare and bare.hp or 1523)+20+(math.floor(((bare and bare.sta or 76)+(s.sta or 0))*p.primaryMult*times.sta+1e-8)-20)*15+(s.hp or 0)
 end
 local racial=b.race=="Human" and 1 or 0
 local crit=(s.cr or 0)/14+(t.Malice or 0)+racial
 p.agiCrit=p.agility*(bare and DeltaSimGrowth.agility(level) or DeltaSimData.critPerAgi)
 p.crit=crit+p.agiCrit+(s.crit or 0);p.spellCrit=crit+(s.sc or 0)
 local hit=(s.hr or 0)/10+(t.Precision or 0)+(b.race=="Dwarf" and 1 or 0)
 p.hit=hit+(s.hit or 0);p.spellHit=hit+(s.sh or 0)
 if p.equipment[10]==278264 then p.ohHit=p.hit+2 end
 p.expertise=(s.er or 0)/10+(t.WeaponExpertise or 0)+(s.exp or 0)
 p.hasteMult=(1+(s.haste or 0)/1000+(s.speed or 0)/100)*(b.race:find("Skyborne") and 1.02 or 1)*times.quick*times.swift
 if times.hurt~=1 then p.hurt=times.hurt end -- all that he deals (Engine.lua, E.Run)
 p.armorPen=s.arp or 0;p.flatPhysicalDamage=s.phys or 0
 if p.error then table.insert(p.warnings,1,p.error) end
 return p
end
