-- What a leveling suggestion needs: a known way to get the piece, the level at which it is within
-- reach, and a number the class fights with. Goals.lua sorts them by place.
local S,M,db,D=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimSources
local W={ahead=5}
S.path=W
-- A suggestion must raise at least one number the class fights with. Stamina or Intelligence
-- alone would fill the list with cloth for casters. These are categories, not weights.
local offense=({
 ROGUE={dps=true,agi=true,str=true,ap=true,cr=true,crit=true,hr=true,hit=true,er=true,haste=true,speed=true,phys=true},
 HUNTER={dps=true,agi=true,ap=true,rap=true,cr=true,crit=true,rcrit=true,hr=true,hit=true,rhit=true,haste=true,speed=true,rspeed=true},
 -- His seals, his judgements and his Consecration are spells.
 PALADIN={dps=true,str=true,agi=true,ap=true,cr=true,crit=true,sc=true,hr=true,hit=true,er=true,haste=true,speed=true,sp=true,holy=true},
})[S.class and S.class.key] or {}
-- ---- an order and a filter, never a number on screen (docs/PROGRESSION.md). What a point of each statistic is worth to
-- somebody who levels: in attack power for who strikes, in spell damage for a caster, in healing for a healer. Strength
-- against attack power, or weapon damage against both, does not depend on the level. A percentage does: it is worth a
-- hundredth of what the character already does. That is why the weights of a raid are no use here.
local basis={
 ROGUE={agi=1.6,str=1,ap=1,mh=14,oh=6},
 HUNTER={agi=2.3,rap=1,ap=.1,str=.1,int=.3,bow=14,mh=1},
 PALADIN={str=2.2,agi=.8,ap=1,sp=1.2,holy=1.1,int=.4,mh=14},
 WARRIOR={str=2.2,agi=.9,ap=1,mh=14,oh=6},
 SHAMAN={str=2.2,agi=.9,ap=1,sp=.9,nature=.5,fire=.4,int=.5,mh=14,oh=6},
 DRUID={str=2.2,agi=1.8,ap=1,feral=1,mh=9},
 cast={sp=1,int=.5,spi=.3},
 heal={heal=1,int=.7,spi=.5},
 hold={sta=1,str=.5,agi=.5,ap=.2,armorValue=.1,def=1.2,dodge=.9,parry=.9,block=.6,blockv=.5,sp=.4,mh=3},
}
local rated={cr=14,hr=10,haste=10,er=10}
local percent={hit="hr",rhit="hr",sh="hr",crit="cr",rcrit="cr",sc="cr",speed="haste",rspeed="haste",cast="haste",exp="er",dodgep="dodge",parryp="parry",blockp="block"}
local hands={[16]="mh",[17]="oh",[18]="bow"}
local known,scale,first
function W.weights()
 local role,key,level=S.roles.now,S.class.key,S.live and S.live.level or 60
 local sign=key..(role and role.key or "")..level
 if known==sign then return scale,first end
 local kind=not role and "strike" or role.side=="kill" and (role.caster and "cast" or "strike") or role.side
 local w=M.copy(basis[kind=="strike" and key or kind])
 if role and kind=="cast" then for _,word in ipairs({"arcane","fire","frost","holy","nature","shadow"}) do if role.count[word] then w[word]=.8 end end end
 -- One hundredth of the blows of this level: the damage of a usual weapon and the attack power, or a usual spell.
 local one=(kind=="strike" and 14.6 or 8.3)*(level/60)^(kind=="strike" and 1.25 or 2.2)
 for word,points in pairs(rated) do w[word]=w[word] or one/points*(kind=="hold" and .3 or 1) end
 local main=0
 for _,v in pairs({w.str or 0,w.agi or 0,w.sp or 0,w.heal or 0,w.sta or 0}) do main=math.max(main,v) end
 for word,share in pairs({sta=.27,hp=.027,int=.1,spi=.1,mp5=.6,hp5=.4,mana=.005}) do w[word]=w[word] or share*main end
 for word,rating in pairs(percent) do w[word]=(w[rating] or 0)*(rated[rating] or 12) end
 known,scale,first=sign,w,main
 return w,main
end
-- What rises and what falls, each as so many points of the first statistic of the class. A weapon of a type that is not
-- trained yet is trained within the hour: that cost is written, not weighed.
function W.balance(list)
 local w,one=W.weights()
 local up,down=0,0
 for _,fact in ipairs(list or {}) do
  if fact.delta and not fact.neutral and fact.key~="unskilled" then
   local v=fact.delta*(w[fact.key=="dps" and hands[fact.slot] or fact.key] or .1*one)/one
   if v>0 then up=up+v else down=down-v end
  end
 end
 return up,down
end
-- The same measure for a whole piece: which ones are worth comparing first.
function W.measure(id,suffix)
 local i,w,one=db.items[id],W.weights()
 if not i then return 0 end
 local v=0
 local function add(stats,by) for word,n in pairs(stats or {}) do v=v+(w[word] or 0)*n*(by or 1) end end
 add(i.stats)
 local s=i.suffix and db.suffixes[suffix]
 if s then add(s.stats,(i.points or 0)/10000);add(s.extra) end
 if i.low and i.speed and i.speed>0 then v=v+(w[i.ranged and "bow" or i.hand==2 and "oh" or "mh"] or 0)*(i.low+i.high)/2/i.speed end
 return v/one
end
-- A trade-off is worth showing, named as such, when what it brings clearly outweighs what it takes.
function W.useful(r,slot)
 if S.roles.now then return S.roles.useful(r,slot) end
 local fights=false
 for _,fact in ipairs(r.list or {}) do
  if fact.delta and fact.delta>0 and not fact.neutral and offense[fact.key] then fights=true end
 end
 if not fights or r.direction~="gain" and r.open~="mixed" then return false end
 local up,down=W.balance(r.list)
 return up>=1.25*down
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
