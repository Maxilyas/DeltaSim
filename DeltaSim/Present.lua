-- What the player carries right now, for « Comme en ce moment » (RoomPrep.lua): the buffs of his group, what he drank and ate,
-- the stone, the oil or the poison on each weapon. Read when he asks for it, never kept. Auras.lua gives the numbers of the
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
function N.read()
 local list,hidden=carried()
 if not list then return nil end
 local own=casts[S.class.key] or {}
 local out={buffs={},consumes={},stones={},help=0,drunk=0,weaker=0,hidden=hidden,spells={}}
 for _,a in ipairs(list) do
  out.spells[#out.spells+1]=a.spell
  local key=A.buffs[a.spell] or A.weaker[a.spell]
  local item=A.drinks[a.spell] or A.meals[a.spell] and dish(A.meals[a.spell],a.amount)
  if key and db.buffs[key] and not (a.own and own[key]) and not out.buffs[key] then
   out.buffs[key]=true;out.help=out.help+1
   if A.weaker[a.spell] then out.weaker=out.weaker+1 end
  elseif item and db.consumes[item] and not out.consumes[item] then out.consumes[item]=true;out.drunk=out.drunk+1 end
 end
 local mh,oh=C.TemporaryEnchants()
 for slot,id in pairs({[16]=mh or false,[17]=oh or false}) do
  local item=id and A.stones[id]
  local x=item and db.consumes[item]
  if x and x.kind==6 then out.stones[slot]=item;out.drunk=out.drunk+1
  elseif x and x.kind==13 and S.class.key~="ROGUE" then out.consumes[item]=true;out.drunk=out.drunk+1 end
 end
 return out
end
-- The preparation of the sheet becomes what was read. A potion, a rune or an explosive leaves no aura: none is supposed.
function N.wear(b,seen)
 M.prepareRaid(b,false)
 for key in pairs(seen.buffs) do b.buffs[key]=true end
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
-- The sentence that says what was read, and whether there is something to put on the sheet.
function N.say(seen)
 if not seen then return T("prep.nowNothing"),false end
 if seen.hidden and seen.help+seen.drunk==0 then return T("prep.nowHidden"),false end
 local words={seen.help+seen.drunk==0 and T("prep.nowBare") or T("prep.nowDone",seen.help,seen.drunk)}
 if seen.weaker>0 then words[2]=T("prep.nowWeaker") end
 return table.concat(words," "),true
end
