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
 local fights,harder=false,false
 for _,fact in ipairs(r.list or {}) do
  if fact.delta and fact.delta>0 and not fact.neutral and offense[fact.key] then fights=true end
  if fact.key=="dps" and fact.slot==slot and fact.delta>0 then harder=true end
 end
 -- A weapon can hit harder and cost a stat. That trade-off is worth showing, named as such.
 return r.direction=="gain" and fights or r.open=="mixed" and harder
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
