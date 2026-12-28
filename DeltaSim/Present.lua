-- What the player carries right now, for « Comme en ce moment » (RoomPrep.lua) and for his real fights (Review.lua): the buffs of his group, the
-- bonuses that he got in the world, what he drank and ate, the stone, the oil or the poison on each weapon. Auras.lua gives the numbers of the
-- spells, UnitAuraDocumentation.lua what the client answers: an aura can be hidden from an addon, during a fight above all.
local S,M,db,C=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimCharacter
local A,T=DeltaSimAuras,S.text
local N={}
S.present=N
-- What a class casts itself in the simulated fights: its own aura is no help from somebody else.
local casts={WARRIOR={battleShout=true,battleShout2=true},HUNTER={trueshotAura=true},DRUID={leaderOfThePack=true,moonkinAura=true},PRIEST={darkInspiration=true},
 SHAMAN={strengthOfEarthTotem=true,strengthOfEarthTotem2=true,graceOfAirTotem=true,graceOfAirTotem2=true,windfuryTotem=true,flametongueTotem=true,manaSpringTotem=true}}
local function plain(v) return v~=nil and not (issecretvalue and issecretvalue(v)) end
-- Every buff of the player: a list of { spell, amount, own }, and whether the client kept one for itself. Nil without an answer.
local function carried()
 local read=C_UnitAuras and (C_UnitAuras.GetBuffDataByIndex or C_UnitAuras.GetAuraDataByIndex)
 if not read then return nil end
 local list,hidden={},false
 for j=1,120 do
  local ok,a=pcall(read,"player",j,"HELPFUL")
  if not ok then hidden=true;break end
  if a==nil then break end
  if not plain(a) or type(a)~="table" or not plain(a.spellId) then hidden=true
  else
   local points=plain(a.points) and type(a.points)=="table" and a.points[1]
   list[#list+1]={spell=a.spellId,amount=plain(points) and tonumber(points) or nil,own=plain(a.sourceUnit) and a.sourceUnit=="player"}
  end
 end
 return list,hidden
end
-- A dish of the class with this amount: one aura is left by several of them.
local function dish(meals,amount)
 for _,q in ipairs(meals) do if q[1]==amount and db.consumes[q[2]] then return q[2] end end
end
-- What these auras are for him: buffs, what he drank, and how many of each. told: those that count, in one word for the logbook (Logbook.lua).
-- raid: there most bonuses of the world stay on him and do nothing, as their own text says.
local function sorted(list,raid)
 local own=casts[S.class.key] or {}
 local out={buffs={},consumes={},stones={},help=0,world=0,drunk=0,spells={}}
 local told={}
 for _,a in ipairs(list) do
  out.spells[#out.spells+1]=a.spell
  local key=A.buffs[a.spell] or A.weaker[a.spell]
  local item=A.drinks[a.spell] or A.meals[a.spell] and dish(A.meals[a.spell],a.amount)
  local far=A.world[a.spell]
  if far then
   if not (raid and A.outside[a.spell]) and not out.buffs[far] then out.buffs[far]=a.spell;out.world=out.world+1;told[#told+1]=a.spell end
  elseif key and db.buffs[key] and not (a.own and own[key]) and not out.buffs[key] then
   -- A lower rank keeps its number, which says what it gives (Profiles.lua, M.gives).
   out.buffs[key]=A.weaker[a.spell] and a.spell or true;out.help=out.help+1;told[#told+1]=a.spell
  elseif item and db.consumes[item] and not out.consumes[item] then
   out.consumes[item]=true;out.drunk=out.drunk+1;told[#told+1]=A.meals[a.spell] and not A.drinks[a.spell] and a.spell..":"..a.amount or a.spell
  end
 end
 out.told=table.concat(told,"/")
 return out
end
function N.read()
 local list,hidden=carried()
 if not list then return nil end
 local ok,_,place=pcall(IsInInstance or function() end)
 local out=sorted(list,ok and plain(place) and place=="raid")
 out.hidden=hidden
 local mh,oh=C.TemporaryEnchants()
 for slot,id in pairs({[16]=mh or false,[17]=oh or false}) do
  local item=id and A.stones[id]
  local x=item and db.consumes[item]
  if x and x.kind==6 then out.stones[slot]=item;out.drunk=out.drunk+1
  elseif x and x.kind==13 and S.class.key~="ROGUE" then out.consumes[item]=true;out.drunk=out.drunk+1 end
 end
 -- Nothing of his own on the weapon of his right hand: an answer, and no silence. What he puts there himself is named before a stone
 -- (PaperDollInfoDocumentation.lua).
 local look=C_PaperDollInfo and C_PaperDollInfo.GetTemporaryEnchantmentInfo
 local told,sits=pcall(look or function() error() end,16)
 out.bare=told and (sits==nil or plain(mh) and A.stones[mh]~=nil) or nil
 return out
end
-- The same from the word of the logbook.
function N.recall(told)
 local list={}
 for spell,amount in told:gmatch("(%d+):?(%d*)") do list[#list+1]={spell=tonumber(spell),amount=tonumber(amount)} end
 return sorted(list)
end
-- The preparation of the sheet becomes what was read. A potion, a rune or an explosive leaves no aura: none is supposed.
function N.wear(b,seen)
 M.prepareRaid(b,false)
 for key,on in pairs(seen.buffs) do b.buffs[key]=on end
 for id in pairs(seen.consumes) do b.consumes[id]=true end
 for slot,id in pairs(seen.stones) do if M.stoneFits(db.items[b.gear[slot]],db.consumes[id]) then b.stones[slot]=id end end
 if S.class.key=="ROGUE" and S.live then b.poisons=M.copy(S.live.poisons or {}) end
end
-- What he drank or threw during a real fight, by the spells that he cast.
function N.used(b,casts)
 for spell in pairs(casts or {}) do
  local item=A.uses[spell]
  if item and db.consumes[item] then b.consumes[item]=true end
 end
end
-- The bonuses of the world that a sheet or a reading holds, by the names that the game gives them, in the order of the alphabet, then how many. Nil without any.
function N.world(buffs)
 local names={}
 for _,on in pairs(buffs or {}) do if A.world[on] then names[#names+1]=S.names.spell(on) or T("prep.world") end end
 table.sort(names)
 return names[1] and table.concat(names,", ") or nil,#names
end
-- The sentence that says what was read, and whether there is something to put on the sheet. raid: he prepares a fight where most
-- bonuses of the world do nothing.
function N.say(seen,raid)
 if not seen then return T("prep.nowNothing"),false end
 local all=seen.help+seen.drunk+seen.world
 if seen.hidden and all==0 then return T("prep.nowHidden"),false end
 if all==0 then return T("prep.nowBare"),true end
 local idle=0
 for _,on in pairs(seen.buffs) do if raid and A.outside[on] then idle=idle+1 end end
 if seen.world>0 then return T(idle>0 and "prep.nowIdle" or "prep.nowWorld",seen.help,seen.drunk,seen.world,idle),true end
 return T("prep.nowDone",seen.help,seen.drunk),true
end
