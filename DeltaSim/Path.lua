-- What a leveling suggestion needs: a known way to get the piece, the level at which it is within
-- reach, and a number the class fights with. Goals.lua sorts them by place.
local S,db,D=DeltaSim,DeltaSimCatalog,DeltaSimSources
local W={ahead=5}
S.path=W
-- A suggestion must raise at least one number the class fights with. Stamina or Intelligence
-- alone would fill the list with cloth for casters. These are categories, not weights.
local offense=({
 ROGUE={dps=true,agi=true,str=true,ap=true,cr=true,crit=true,hr=true,hit=true,er=true,haste=true,speed=true,phys=true},
 HUNTER={dps=true,agi=true,ap=true,rap=true,cr=true,crit=true,rcrit=true,hr=true,hit=true,rhit=true,haste=true,speed=true,rspeed=true},
 PALADIN={dps=true,str=true,ap=true,cr=true,crit=true,hr=true,hit=true,er=true,haste=true,speed=true},
})[S.class and S.class.key] or {}
function W.useful(r,slot)
 if S.roles.now then return S.roles.useful(r,slot) end
 local fights,harder=false,false
 local worn=db.items[r.old]
 local blow=worn and worn.low and (worn.speed or 0)>0 and (worn.low+worn.high)/2/worn.speed or 0
 for _,fact in ipairs(r.list or {}) do
  if fact.delta and fact.delta>0 and not fact.neutral and offense[fact.key] then fights=true end
  if fact.key=="dps" and fact.slot==slot and fact.delta>=math.max(.5,.05*blow) then harder=true end
 end
 -- A weapon can hit harder and cost a stat. That trade-off is worth showing, named as such, when it is
 -- more than a twentieth of what the worn one does.
 return r.direction=="gain" and fights or r.open=="mixed" and harder
end
-- Two questions about a trade-off: does it kill faster, does it hold longer. Signs only, no weights:
-- a side whose numbers disagree, armor included, has no answer. mana answers neither.
-- A class that has several roles sorts its numbers for each of them (Roles.lua): a healer heals before it kills.
local holds,mana={sta=true,hp=true,armorValue=true},{int=true,spi=true,mp5=true}
-- The word in front of each side. A Rogue has no mana: the rest is only the rest.
function W.word(side) return S.text("side."..(side=="mana" and S.class.key=="ROGUE" and "other" or side)) end
function W.side(fact)
 local role=S.roles.now
 if role then return fact.neutral and fact.delta and fact.key~="armorValue" and "rest" or role.sides[fact.key] or "kill" end
 return holds[fact.key] and "hold" or mana[fact.key] and "mana" or "kill"
end
local ways={"kill","hold","mana"}
function W.ways() return S.roles.now and S.roles.now.ways or ways end
-- What stands against holding on: killing, or healing for a healer.
function W.job() return S.roles.now and S.roles.now.side=="heal" and "heal" or "kill" end
function W.sides(list)
 local out={}
 for _,fact in ipairs(list or {}) do
  local side=W.side(fact)
  if fact.delta and (not fact.neutral or side=="hold") then
   local way=fact.delta>0 and "gain" or "loss"
   out[side]=(out[side]==nil or out[side]==way) and way or "both"
  end
 end
 return out[W.job()],out.hold
end
-- The facts of a trade-off that has both sides, what the player is there for first. Nil otherwise.
function W.parted(row)
 if row.open~="mixed" or not row.facts then return end
 local kill,hold=W.sides(row.facts)
 if not (kill and hold) then return end
 local groups={}
 for _,name in ipairs(W.ways()) do
  local list={}
  for _,fact in ipairs(row.facts) do if W.side(fact)==name then list[#list+1]=fact end end
  if #list>0 then groups[#groups+1]={name=name,facts=list} end
 end
 return groups
end
function W.faction()
 local f=UnitFactionGroup and UnitFactionGroup("player")
 return f=="Alliance" and 1 or f=="Horde" and 2 or nil
end
-- A vendor with four pieces or more is a quartermaster: honor, reputation or tokens, that are not
-- read here. The others are plain shops.
local shelves
function W.shop(name)
 if not shelves then
  shelves={}
  for _,list in pairs(D.items) do for _,src in ipairs(list) do if src[1]==6 then shelves[src[3]]=(shelves[src[3]] or 0)+1 end end end
 end
 return (shelves[name] or 0)<4
end
-- Level at which the piece is within reach. Nine catalog items in ten ask for their item level
-- minus five. Quest rewards often state level 1 or nothing, so the higher of the two is used.
function W.reach(id)
 local i=db.items[id]
 local required=DeltaSimLevels[id]
 if not i or not i.ilvl then return nil,required end
 return math.max(required or 0,i.ilvl-5),required
end
