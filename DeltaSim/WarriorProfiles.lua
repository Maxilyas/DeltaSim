-- What only the Warrior has in a profile: his four ways to fight, his races, his numbers. The rest is in
-- ManaProfiles.lua. File names in the comments are those of the reference, github.com/wowsims/forever.
local class=DeltaSimClasses.active
if not class or class.key~="WARRIOR" then return end
local M,C,db,I=DeltaSimProfiles,DeltaSimCharacter,DeltaSimCatalog,DeltaSimItems
local S,T=DeltaSim,DeltaSim.text
local D=class.combat
local floor=math.floor
D.warrior=true
D.levels=true -- his fights know every level (WarriorCombat.lua)
for id,steps in pairs(class.sets) do db.sets[id]=steps end
-- What his sets do (tools/warrior_effects.py), beside the tables that the Rogue shares. His pieces: ManaProfiles.lua.
local info=DeltaSimEffectInfo
for id,e in pairs(class.setEffects) do I.sets[id]=e end
-- Potions that give rage: what they give, and the row of the catalogue.
D.potions={}
for id,x in pairs(class.consumes) do db.consumes[id]=x;D.potions[id]=x.rage end
-- What the reference drinks for him (presets.ts), first in the list of consumables, and the stone it puts on both weapons.
M.food={[274274]=true,[20452]=true,[13452]=true,[12451]=true,[12460]=true,[8410]=true,[5206]=true,[12217]=true,[260814]=true,[13442]=true}
-- The tank of the reference has a page of his own: armor and life beside what strikes, and he shouts himself. His stones add to the
-- blows, the one for blades has the same worth as his weightstone.
local usual={M.food,M.raid}
local held={M.copy(M.food),M.copy(M.raid)}
for _,id in ipairs({274274,13442}) do held[1][id]=nil end
for _,id in ipairs({274275,250943,17048,9088,250335,13445}) do held[1][id]=true end
held[2].battleShout=nil
-- Is the tank in place? Only at level 60 for now: below it nothing fights for him (Roles.lua, R.early).
local function holds()
 local now=S.roles and S.roles.now
 return now~=nil and now.side=="hold" and not (S.live and (S.live.level or 60)<60)
end
function D.oil(b) return not holds() and 18262 or M.stoneFits(db.items[b.gear[16]],db.consumes[12643]) and 12643 or 12404 end
-- What his sets give to whoever is struck is read by a tank alone (ManaProfiles.lua, Ideal.lua).
local guarded=DeltaSimFoe.outfit(db.sets)
function D.outfits() return holds() and guarded or db.sets end
-- Another role is in place. A preparation that nobody touched becomes the one of this role.
function D.turn()
 local new=holds() and held or usual
 if M.food==new[1] then return end
 local old={M.food,M.raid}
 M.food,M.raid=new[1],new[2]
 local b=S.state and S.state.sheet
 if b and S.same(b.consumes,old[1]) and S.same(b.buffs,old[2]) then M.prepareRaid(b,true) end
end
-- Strength, Agility and Stamina beside a Human's (base_stats_auto_gen.go).
local races={Human={0,0,0},Orc={3,-3,2},Dwarf={2,-4,3},NightElf={-3,5,-1},Undead={-1,-2,1},Tauren={5,-5,2},
 Gnome={-5,3,-1},Troll={1,2,1},HighOrderSkyborne={-3,4,-1},WindshaperSkyborne={-4,3,0}}

-- ---- what is not counted is said. As for the Rogue (Profiles.lua): his fights know the same effects.
-- A tank also reads what a piece does for whoever is struck (Foe.lua): what the reference does not play is said, the rest is played.
local partialItem,partialEnchant=M.partialItem,M.partialEnchant
function M.partialItem(id)
 if DeltaSim and DeltaSim.ep then return partialItem(id) end
 if holds() then
  if DeltaSimFoe.unread[id] then return true elseif DeltaSimFoe.pieces[id] and not I.items[id] then return false end
 end
 local i=db.items[id]
 if i and (info.observed[id] or info.missing[id]) then return true end
 return i and i.special and not info.out[id] and (not I.items[id] or info.rate[id]) or false
end
-- The armor of a buff or of a drink, for who is struck.
function D.firm(kind,id) return holds() and DeltaSimFoe.firm[kind][id] or nil end
-- What a piece does for a tank: said in his role alone, in place of what the other fights say of it (Insights.lua, Describe.lua).
function D.guards(id,enchant)
 local text=holds() and DeltaSimFoe.tell(id,enchant) or nil
 local also=text and (enchant and I.enchants[id] and info.enchTips[id] or not enchant and I.items[id] and info.tips[id])
 return also and DeltaSim.note(also).."   ·   "..text or text
end
-- What a number of pieces of a set gives to a tank: his own bonuses, what is not counted, or the statistics that keep him alive.
function D.step(id,n)
 if not holds() then return end
 return DeltaSimFoe.step(id,n) or db.setGives[id] and db.setGives[id][n] and not (db.setOpen[id] or {})[n]
end
function M.partialEnchant(e)
 if DeltaSim and DeltaSim.ep then return partialEnchant(e) end
 if e and holds() and DeltaSimFoe.enchants[e.id] then return false end
 return e and e.proc and not info.enchOut[e.id] and (not I.enchants[e.id] or e.id==7940) or false
end

-- ---- how he fights. The priority list follows the talents and the weapon, so that a change of weapon is judged with
-- the list that suits it; the player can also choose one himself (options.style). A tank is a role, not a tree (Roles.lua).
function D.style(t,two)
 if holds() then return "tank" end
 if t.mortalStrike then return "arms" end
 if t.bloodthirst or not two then return two and "fury_2h" or "fury" end
 return M.points(t,1)>M.points(t,2) and "arms" or "fury_2h"
end
local function twoHanded(b) return (db.items[b.gear[16]] or {}).hand==4 end
local function build(style) for i,x in ipairs(class.builds) do if x.style==style then return i end end end
function D.detect(t,two)
 if two==nil then two=(t.twohandedWeaponSpecialization or 0)>0 end
 return build(D.style(t,two)) or 1
end
-- His habits belong to no talent: new talents leave them alone, `all` gives back those of the reference. The ranks
-- learned from a book are facts about the character.
function D.auto(b,all)
 local o=b.options or {}
 b.options=all and {shoutRank7=o.shoutRank7,heroicRank9=o.heroicRank9} or o
 o.style=nil
end
function D.choose(b,i)
 b.talents=C.ParseTalentString(class.builds[i].code)
 b.options={}
 b.fallback=nil;b.needsTalents=nil;b.dpsVersion=1
end
-- An outfit kept before this engine has its own talents.
function D.migrate(b,live)
 M.migrate(b,live,function()
  if not (b.talents and next(b.talents)) then b.talents,b.fallback=M.copy(live.talents),live.fallback end
  b.options=b.options or {}
 end)
end
local live=M.live
function M.live(state)
 local b=live(state)
 b.options={}
 -- Without readable talents, the weapon says which build is the closest.
 if b.fallback then
  local i=build(twoHanded(b) and "fury_2h" or "fury")
  D.choose(b,i);b.fallback=i
 end
 return b
end

-- ---- his numbers, once the pieces, the buffs and the food are added up (ManaProfiles.lua).
function D.sheet(p,b)
 local t,has=p.stats,p.talents
 if not b.loose and not M.validTalents(has) then p.error=T("error.ranks") end
 if not p.mh then p.error=T("error.mainHand") end
 -- Below level 60 the bare character is the one of Growth.lua, which already has what his people adds.
 local G=p.level<60 and DeltaSimGrowth
 local bare=G and G.bare(b.race,p.level)
 local r=bare and {0,0,0} or races[b.race] or races.Human
 local mult=b.buffs.greaterBlessingOfKings and 1.10 or b.buffs.campFishBowl and 1.08 or 1
 p.primaryMult=mult
 local function stat(base,index,key) return floor((base+r[index]+(t[key] or 0))*mult+1e-8) end
 p.strength,p.agility,p.stamina=stat(bare and bare.str or 120,1,"str"),stat(bare and bare.agi or 80,2,"agi"),stat(bare and bare.sta or 110,3,"sta")
 p.maxHealth=((bare and bare.hp or 1689)+20+(p.stamina-20)*15+(t.hp or 0))*(b.race=="Tauren" and 1.05 or 1)
 p.ap=(bare and bare.ap or 160)+2*p.strength+(t.ap or 0)
 for id,steps in pairs(class.setVersus) do for n,mobs in pairs(steps) do if (p.sets[id] or 0)>=n then p.ap=p.ap+(mobs[p.target.mob] or 0) end end end
 local hit=(t.hr or 0)/10+(b.race=="Dwarf" and 1 or 0)
 p.hit,p.spellHit=hit+(t.hit or 0),hit+(t.sh or 0)
 local crit=(t.cr or 0)/14+(has.cruelty or 0)+(b.race=="Human" and 1 or 0)
 p.perAgility=G and G.agility(p.level) or nil -- critical strikes of a point of Agility, for the engine too: .05 at level 60
 p.agiCrit=p.agility*(p.perAgility or .05)
 p.crit=crit+p.agiCrit+(t.crit or 0)
 p.spellCrit=crit-(has.cruelty or 0)+(t.sc or 0) -- Cruelty only helps the weapons
 p.expertise=(t.er or 0)/10+(t.exp or 0)
 p.armorPen,p.flatPhysicalDamage=t.arp or 0,t.phys or 0
 -- Each piece quickens by one per cent, the counterweight of a two-handed weapon by three at once.
 p.hasteMult=(1+(t.haste or 0)/1000)*1.01^(t.speed or 0)*(b.ench[16]==34 and 1.03/1.01^3 or 1)
 if b.race:find("Skyborne") then p.hasteMult=p.hasteMult*1.02 end
 if b.gear[10]==278264 then p.ohHit=p.hit+2 end
 for id,steps in pairs(class.setMissing) do for n,text in pairs(steps) do
  if (p.sets[id] or 0)>=n then p.warnings[#p.warnings+1]=T("warn.about",db.setNames[id] or T("warn.anySet"),S.note(text)) end
 end end
 if p.target.mob==8 then for _,id in ipairs(class.slayer) do if (p.sets[id] or 0)>=3 then p.slayer=1.02 end end end
 p.options.style=p.options.style or D.style(has,p.mh and p.mh.two)
 if p.options.style=="tank" then
  p.options.aim=p.options.aim or D.aim(p.target)
  p.enchants.chest,p.enchants.hands,p.enchants.back=b.ench[5],b.ench[10],b.ench[15] -- some absorb a blow, or change his threat
  DeltaSimFoe.helped(p.target);DeltaSimFoe.dressed(p)
  if p.options.aim=="hold" and not p.target.front then DeltaSimFoe.calls(p) end
 end
 -- Berserker Stance adds 3 % of critical strikes, which the fight counts by itself.
 p.stanceCrit=(p.options.style=="fury" or p.options.style=="fury_2h") and 3 or 0
 return p
end
