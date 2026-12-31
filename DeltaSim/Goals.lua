-- Where to find better, from the easiest place to the hardest. A piece is compared to the worn one
-- exactly like loot: same profiles, same paired fights at level 60, its statistics alone below, or its points and
-- its statistics for a class without an engine. facts: no number answers. low: level 60 is still to come.
-- Every piece has an estimate at once (Estimate.lua). Fights go to what the estimate cannot say and to what it leaves
-- open among the leaders: the others are set aside without one.
-- The work runs out of combat, after every other calculation: gently before the window opens, then with it.
local S,M,db,D=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimSources
local L,I,P,W,F,K,Q,T=S.loot,S.insights,S.planner,S.path,S.facts,S.kills,S.guess,S.text
local G={places={},rows={},shown={},hidden=0,done=0,total=0,limit=9,least=24,firm=60}
-- Two pieces closer than this share of the damage are worth the same trip: no fight tells them apart.
G.nearly=.002
S.goals=G
local worker=CreateFrame("Frame")
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function clock() return debugprofilestop and debugprofilestop() or GetTime()*1000 end
local function plain(v) return not (issecretvalue and issecretvalue(v)) end

-- ---- places. The quests of an instance and the wings of a raid belong to it.
local alias={[1417]=1477,[133]=721,[1717]=491,[1517]=1337,[978]=1176,[1216]=16554,[3217]=2557,[19]=1977,[16587]=16597,[16590]=16597,[16805]=16597}
function G.zone(z) return alias[z] or z end
-- What it takes: 1 alone, 2 five players or a craftsman, 3 a raid or weeks of honor and reputation.
local tiers={shop=1,auction=1,quests=1,party=2,world=2,craft=2,honor=3}
-- Quests that ask for weeks: the three battlegrounds, then two categories without a zone, the
-- Darkmoon Faire and the Library, and fishing. The last two categories ask for a trade. The other
-- ones are class quests.
local slow,trades={[2597]=true,[3277]=true,[3358]=true,[-364]=true,[-284]=true,[-101]=true},{[-264]=197,[-121]=164}
local skills={["Alchimie"]=171,["Forge"]=164,["Enchantement"]=333,["Ingénierie"]=202,["Travail du cuir"]=165,["Couture"]=197}
local function practises(line)
 if type(GetProfessions)~="function" or type(GetProfessionInfo)~="function" then return false end
 local ok,a,b=pcall(GetProfessions)
 for _,index in pairs(ok and {a,b} or {}) do
  local read,_,_,_,_,_,_,skill=pcall(GetProfessionInfo,index)
  if read and plain(skill) and skill==line then return true end
 end
 return false
end
-- Quest numbers come alone, or as the list of the versions of one quest.
local function quest(ids,name)
 local ask=type(C_QuestLog)=="table" and C_QuestLog[name]
 if not ids or type(ask)~="function" then return false end
 for _,id in ipairs(type(ids)=="table" and ids or {ids}) do
  local ok,yes=pcall(ask,id)
  if ok and plain(yes) and yes then return true end
 end
 return false
end
function G.finished(ids) return quest(ids,"IsQuestFlaggedCompleted") end
function G.accepted(ids) return quest(ids,"IsOnQuest") end
-- The item level in the middle of what an instance drops: the harder it is, the higher it stands. wild is the level at
-- which a region begins, read from what its quests and its rare monsters give: within two levels of the known one on
-- average (docs/PROGRESSION.md).
local medians,wild={},{}
local function measureZones(phase,pause)
 local all,out={},{}
 for id,i in pairs(db.items) do
  if i.ilvl and P.fitsPhase(i,phase) then
   for _,src in ipairs(D.items[id] or {}) do
    if src[1]<=2 then local z=G.zone(src[2]);all[z]=all[z] or {};table.insert(all[z],i.ilvl)
    elseif (src[1]==3 or src[1]==5) and i.ilvl>3 then local z=src[2];out[z]=out[z] or {};table.insert(out[z],i.ilvl) end
   end
  end
  pause()
 end
 medians,wild={},{}
 for z,list in pairs(all) do table.sort(list);medians[z]=list[math.ceil(#list/2)] end
 for z,list in pairs(out) do table.sort(list);wild[z]=#list>4 and list[math.ceil(#list/4)]-5 or nil end
end
-- The Stockade is inside Stormwind, the Hall of Thanes under the throne of Ironforge, Ragefire Chasm inside Orgrimmar:
-- nowhere to go for the other side.
local inside={[717]=1,[16919]=1,[2437]=2}
-- The place a source belongs to. Nil when there is nowhere to go, or not for this character.
local function whither(src,i,id)
 local kind,zone=src[1],G.zone(src[2])
 if inside[zone] and W.faction() and W.faction()~=inside[zone] then return nil end
 -- An epic piece that binds when it is worn drops anywhere in the world: the place where somebody once saw it is luck, and
 -- no goal for who levels. The auction house has it.
 if G.low and kind<=3 and i.q==4 and I.traded(id) then return nil end
 if kind<=2 or kind==5 and D.kind[zone] then
  -- Dungeons of the first levels have nothing left to teach at level 60. What a creature of Scholomance drops for a level
  -- 5 character is no goal: nobody goes to a dungeon ten levels above.
  local far=G.low and kind<=2 and (medians[zone] or 0)-5>S.live.level+10
  return medians[zone] and not far and (G.low or medians[zone]>=50) and zone or nil
 end
 -- A rare monster lives where its region says, whatever the level of what it carries.
 if kind==3 then return zone~=0 and not (G.low and (wild[src[2]] or 0)>S.live.level+1) and "world" or nil end
 -- The goggles and trinkets of engineers only work for engineers, whatever their binding.
 if kind==4 then return (not src[5] and (src[3]~="Ingénierie" or i.kind==14) or practises(skills[src[3]])) and "craft" or nil end
 if kind==5 then
  -- A reward above dungeon loot ends a raid: Onyxia's head is no errand, for who will be level 60 tomorrow neither.
  if slow[zone] or i.ilvl>63 then return "honor" end
  -- A quest that ends in a raid waits like one, and one that ends in a dungeon is no errand, as soon as the client says so.
  local task=S.names.task(src[5])
  if task=="raid" then return "honor" end
  return (not trades[zone] or practises(trades[zone])) and (task and "party" or "quests") or nil
 end
 if kind==6 then return W.shop(id) and "shop" or "honor" end
 return (kind==7 or kind==8) and "honor" or nil
end
-- Below level 60, raids, honor and reputation wait: they are for later, and ranks are not read.
local function placeOf(src,i,id)
 local key=whither(src,i,id)
 return not (G.low and (key=="honor" or D.kind[key]==2)) and key or nil
end
-- The first way this character has to get a piece: its source and its place. free leaves raids out,
-- ranks lets honor, reputations and tokens in.
function G.from(id,free,ranks)
 local i,side=db.items[id],W.faction()
 for _,src in ipairs(i and D.items[id] or {}) do
  local key=(src[4]==0 or not side or src[4]==side) and placeOf(src,i,id)
  -- The head of a dragon is turned in to a quest giver, and still ends a raid.
  local raid=D.kind[key]==2 or key=="honor" and src[1]==5 and not slow[G.zone(src[2])]
  if key and not (src[1]==5 and G.finished(src[5])) and not (free and raid) and (ranks or raid or key~="honor") then return src,key end
 end
end
-- From 0 to 1, for the order of the places and for the charts.
local function effort(p)
 if p.kind=="raid" then return math.max(.88,math.min(1,.9+(p.level-66)/60)) end
 if p.kind~="dungeon" then return ({shop=.04,quests=.09,auction=.14,party=.3,world=.34,craft=.52,honor=.85})[p.kind] end
 if G.low then return math.max(.2,math.min(.8,.2+.6*(p.level-20)/45)) end
 return math.max(.2,math.min(.8,.24+.52*(p.level-52)/11))
end
local function easier(a,b)
 if a.effort~=b.effort then return a.effort<b.effort end
 if a.level~=b.level then return a.level<b.level end
 return tostring(a.key)<tostring(b.key)
end
local function newPlace(key)
 local zone=type(key)=="number" and key or nil
 local p={key=key,zone=zone,kind=zone and (D.kind[zone]==2 and "raid" or "dungeon") or key,rows={},pieces={},gain=0}
 p.level=zone and medians[zone] or 0
 p.tier=p.kind=="raid" and 3 or p.kind=="dungeon" and 2 or tiers[key]
 -- About the level of its players: nine pieces in ten ask for their item level minus five.
 p.at=zone and math.max(1,math.min(60,p.level-5)) or nil
 p.effort=effort(p)
 return p
end
function G.name(p) return p.zone and (I.zone(p.zone) or "") or T("goal."..p.key) end
function G.place(key) for _,p in ipairs(G.places) do if p.key==key then return p end end end

-- ---- where this character stands: what was killed already, else the worn equipment.
local function standing()
 local sum,n,raids,dungeon,raid=0,0,0,0,0
 for _,id in pairs(S.live.gear) do
  local i=db.items[id]
  if i and i.ilvl then sum=sum+i.ilvl;n=n+1 end
  for _,src in ipairs(D.items[id] or {}) do if src[1]==2 then raids=raids+1;break end end
 end
 for zone,seen in pairs(K.zones) do
  local level=seen.bosses>0 and medians[zone] or 0
  if D.kind[zone]==1 then dungeon=math.max(dungeon,level) else raid=math.max(raid,level) end
 end
 return {worn=n>0 and sum/n or 0,dungeon=dungeon,raid=raid,raids=raids}
end
-- One step past what was done already. The player can also say whether raids are part of the plan.
local function reachable(p,at)
 local seen=p.zone and K.zone(p.zone)
 if seen and seen.bosses>0 then return true end
 if p.kind=="honor" then return false end
 if G.low then return p.kind~="raid" and (not p.at or S.live.level>=p.at) end
 if p.kind=="raid" then
  local choice=S.state and S.state.raids
  if choice~=nil then return choice end
  if at.raid>0 then return p.level<=at.raid+2 end
  return at.raids>=3 or at.worn>=p.level-8
 end
 return p.kind~="dungeon" or p.level<=math.max(at.worn,at.dungeon)+4
end

-- ---- the pieces worth comparing. The order is a cheap guess and never becomes a number on screen.
local function family(slot) return slot==12 and 11 or slot==14 and 13 or slot end
-- How many pieces of one place are tried for one slot. Checked against every piece of the
-- catalogue (docs/OBJECTIFS.md): numbers say little about a trinket and nearly all about armor.
G.tries={weapon=4,other=5,offhand=2,ring=2,armor=1}
local function allowance(fam,other)
 local class,n=S.class and S.class.key,G.tries
 if G.facts then return 8 end
 if fam==13 or fam==18 and (class=="PALADIN" or class=="SHAMAN") then return 99 end
 return fam==16 and (other and n.other or n.weapon) or fam==17 and n.offhand or fam==11 and n.ring or fam==18 and class=="HUNTER" and n.weapon or n.armor
end
function G.owned()
 local mine={}
 for _,list in ipairs({L.bags,L.bank}) do for _,v in ipairs(list) do mine[v.id]=true end end
 for _,id in pairs(S.live.gear) do mine[id]=true end
 return mine
end
-- Thousands of them for the few that a place keeps: only these are read whole (collect).
local SHY=.8
local function candidate(work,id,i,worn)
 local slots=L.slots(i)
 if not slots then return false end
 local row={id=id,info=i,where={},values={},fam=family(slots[1]),order=worn and 0 or W.measure(id)}
 if worn then
  local bare
  row.order,bare=P.priority(row,work.ref.sets,slots[1])
  local least,prize=math.huge,math.huge
  for _,slot in ipairs(slots) do least,prize=math.min(least,worn[slot]),math.min(prize,worn.prize[slot]) end
  -- Far below the worn piece on every number: no fight would turn that around. The prize that the paper gives to the set of the worn one, or to its
  -- effect, is no such number: it only leaves this piece for the second look (widen).
  if row.fam~=13 then if bare<least*SHY then return false end;row.shy=row.order<prize*.97 or nil end
 end
 return row
end
-- The greens of the auction house, below level 60. Which suffix drops is a matter of luck, but players sell them all, each
-- under its name. For each slot, the best piece and suffix for this role: an example of what to look for, whose price nobody
-- knows. shelf: the pieces within reach by slot, the two-handed weapons apart.
local link="item:%d"..string.rep(":",12).."1:%d"
local function greens(shelf,put,pause)
 local worth={}
 for _,list in pairs(shelf) do
  local best
  for _,one in ipairs(list) do
   local v,sid=nil,nil
   for _,n in ipairs(one.i.suffix) do
    local w=worth[n]
    if not w then w={W.suffix(n)};worth[n]=w end
    local x=w[1] and w[1]*one.i.points+w[2]
    if x and (not v or x>v) then v,sid=x,n end
   end
   v=v and v+W.measure(one.id,nil,list.slot)
   if v and (not best or v>best.v or v==best.v and one.id<best.id) then best={v=v,id=one.id,sid=sid} end
   pause()
  end
  local item=best and L.parse(link:format(best.id,best.sid))
  if item and item.suffix then put({id=item.id,info=item.info,key=item.key,item=item,where={},values={},fam=family(list.slot),order=best.v},"auction",{10,0,"",0,false}) end
 end
end
-- What this character can spend, in gold.
local function purse()
 local ok,n=pcall(GetMoney or error)
 return ok and type(n)=="number" and plain(n) and n/10000 or 0
end
local function collect(work,pause)
 local base,phase=work.base,P.defaultPhase()
 measureZones(phase,pause)
 local side,mine,level=W.faction(),G.owned(),S.live.level
 local worn
 if not G.facts then
  worn={prize={}}
  for _,slot in ipairs(M.slots) do
   local id=base.gear[slot]
   worn.prize[slot],worn[slot]=0,0
   if db.items[id] then worn.prize[slot],worn[slot]=P.priority({id=id,info=db.items[id],suffix=base.suffix[slot]},work.ref.sets,slot) end
  end
 end
 local hand=(db.items[base.gear[16]] or {}).wt
 local pools,gold,shelf={},purse(),{}
 local function put(row,key,src)
  if not row.where[key] then
   -- A weapon of another type can cost the fighting style: it never takes the place of the others.
   local i=row.info
   local other=row.fam==16 and i.wt~=hand
   -- Nor does a piece of the next levels take the place of one to wear today.
   -- Below level 60 a two-handed weapon does not take the place of the one-handed ones either: whoever fights with two
   -- weapons, or with a shield, would find none of them.
   local name=key.."/"..row.fam..(other and "/other" or "")..(G.facts and i.hand==4 and "/two" or "")..(G.low and W.reach(row.id)>level and "/later" or "")
   local pool=pools[name] or {key=key,fam=row.fam,other=other}
   pools[name]=pool;pool[#pool+1]=row
  end
  if not row.where[key] or src[1]==5 and G.accepted(src[5]) then row.where[key]=src end
 end
 for id,i in pairs(db.items) do
  -- A random suffix is not known before the piece drops, so it cannot be promised here.
  if i.kind and i.ilvl and not i.suffix and not mine[id] and P.fitsPhase(i,phase) and (not side or not i.faction or i.faction==side)
     and (not G.low or (W.reach(id) or 99)<=level+W.ahead) and (G.low or not i.leveling) then
   local row
   for _,src in ipairs(D.items[id] or {}) do
    local key=(src[4]==0 or not side or src[4]==side) and placeOf(src,i,id)
    if key and not (src[1]==5 and G.finished(src[5])) then
     if row==nil then row=candidate(work,id,i,worn) end
     if row then put(row,key,src) end
    end
   end
   -- What another player sells, when its price is known and within the means of this character.
   if gold>0 and row~=false and I.traded(id) then
    local price=I.price(id)
    if price and price<=gold then
     if row==nil then row=candidate(work,id,i,worn) end
     if row then put(row,"auction",{10,0,"",0,false,price}) end
    end
   end
  elseif G.low and i.suffix and i.points and i.kind and not mine[id] and I.traded(id) and P.fitsPhase(i,phase) and (not side or not i.faction or i.faction==side) and (W.reach(id) or 99)<=level then
   for _,slot in ipairs(M.slots) do if M.fits(i,slot) then
    local name=slot..(i.hand==4 and "/two" or "")
    local list=shelf[name] or {slot=slot};shelf[name]=list
    list[#list+1]={id=id,i=i}
    break
   end end
  end
  pause()
 end
 greens(shelf,put,pause)
 local places,rows,list={},{},{}
 for _,pool in pairs(pools) do
  table.sort(pool,function(a,b) if a.shy~=b.shy then return b.shy==true end if a.order~=b.order then return a.order>b.order end return a.id<b.id end)
  local p=places[pool.key] or newPlace(pool.key)
  places[pool.key]=p
  for j=1,math.min(#pool,allowance(pool.fam,pool.other)) do
   local row=pool[j]
   if row.shy then break end
   if not row.item then row.item=L.parse("item:"..row.id);row.key=row.item.key end
   p.rows[#p.rows+1]=row
   if not row.rank then rows[#rows+1]=row end
   row.rank=math.min(row.rank or j,j)
   pause()
  end
 end
 for _,p in pairs(places) do
  table.sort(p.rows,function(a,b) if a.rank~=b.rank then return a.rank<b.rank end return a.item.id<b.item.id end)
  list[#list+1]=p
 end
 table.sort(list,easier)
 -- At level 60 the others have a second chance, once the fights have said what each statistic is worth to him (widen).
 work.pools=work.ref and not S.ep and pools or nil
 return list,rows
end

-- ---- answers. A value is {slot,n,delta,margin,base,dps,note} or, from the statistics alone,
-- {slot,facts,gap,reach,later}, where gap only sorts (W.balance). old marks a number measured with other equipment: it only ranks.
-- check: better, but for an effect that nobody reads (Roles.lua). It has its place on the page of a slot, to be looked
-- at, and never on the map.
local function check(v) return v.check or not S.engine and not v.facts and v.note~=nil and v.floor~="gain" and v.delta>=S.roles.least or false end
local function clear(v)
 if check(v) then return false end
 if v.facts then return true end
 if not S.engine and v.delta<S.roles.least then return false end
 return v.delta>=.05 and (not v.margin or v.delta>v.margin)
end
-- A gap just inside its margin: a few more fights usually settle it.
local function doubtful(v) return v.n<200 and v.delta<=v.margin and v.delta>.6*v.margin end
-- A number that more fights will still move. fresh: read on fights that did not choose the piece. Twenty-four of them
-- are enough for a gap well outside its margin, as in a tooltip.
local function open(v)
 return not v.facts and v.margin~=nil and (v.old or not v.fresh or v.n<G.firm and math.abs(v.delta)<1.5*v.margin or doubtful(v))
end
G.clear,G.rough=clear,open
-- near is a small push, below level 60, for the quest of the journal and for the zone the player is in.
local function weight(v) return (v.facts and v.gap+(v.near or 0)-(v.later and 1000 or 0) or v.delta)-(check(v) and 1e6 or 0) end
local function best(row)
 row.value=nil
 for _,slot in ipairs(row.item.slots) do
  local v=row.values[slot]
  if v and (not row.value or weight(v)>weight(row.value)) then row.value=v end
 end
end
-- How sure a piece of a dungeon is: a quest gives it, a boss carries it, or any monster of the place may drop it one day,
-- a few times in a hundred runs.
local function chance(src)
 if src[1]==10 then return src[6] and "plain" or "luck" end
 return src[1]==5 and "quest" or src[1]<=2 and (src[3]=="Trash" or src[3]=="Multiple NPCs") and "luck" or "plain"
end
-- One piece for each slot of a place: a clear gain, or a promising one that is still being measured. From the statistics
-- alone, one that any monster of a dungeon may drop gives way to one that a quest or a boss gives. Alone for its slot, it
-- stands after the others and is no reason to go there. A weapon that changes the techniques of a Rogue gives way too.
local lists={}
local function summarize()
 G.at,lists=standing(),{}
 -- A piece can be in ten places, and a place compares each of its pieces several times: what it weighs is read once.
 local worth={}
 for _,p in ipairs(G.places) do
  local by,luck={},{}
  local function second(row) return luck[row] or row.value.facts and row.value.facts.swap~=nil or false end
  local function first(a,b)
   local x,y=second(a),second(b)
   if x~=y then return y end
   x,y=worth[a],worth[b]
   if x~=y then return x>y end
   return a.item.id<b.item.id
  end
  p.left=0
  for _,row in ipairs(p.rows) do
   local v=row.value
   if v and (clear(v) or open(v) and v.delta>0) then
    local fam=family(v.slot)
    worth[row]=worth[row] or weight(v)
    luck[row]=G.facts and p.zone and chance(row.where[p.key])=="luck" or false
    if not by[fam] or first(row,by[fam]) then by[fam]=row end
   elseif not v and not row.failed and not row.aside then p.left=p.left+1 end
  end
  p.pieces={}
  for _,row in pairs(by) do p.pieces[#p.pieces+1]=row end
  table.sort(p.pieces,first)
  p.best=p.pieces[1]
  p.reach=reachable(p,G.at)
  p.seen=p.zone and K.zone(p.zone) or nil
  if G.facts then
   -- Pieces that already fit count, the others only announce the place.
   p.gain=0
   for _,row in ipairs(p.pieces) do if not row.value.later and not luck[row] then p.gain=p.gain+1 end end
  else p.gain=p.best and p.best.value.delta or 0 end
  -- The number of the place is settled once its best piece is.
  p.rough=p.left>0 or p.best and open(p.best.value) or false
 end
end
-- The easiest place within reach that gives most of what the best one gives. Somebody who never
-- killed a dungeon boss, in the equipment of such a player, starts with quests: their reward is
-- certain. Rare monsters and craftsmen stay on the map without being the advice: nobody can plan
-- the first ones, and the price of the second is not known.
local planned={quests=true,party=true,shop=true,dungeon=true,raid=true}
local function choose()
 G.recommended=nil
 local fixed=G.fixed
 local function fits(p) return planned[p.kind] and (not fixed or fixed[p.key]) end
 local top,quests=0,nil
 for _,p in ipairs(G.places) do
  if p.reach and p.gain>0 and fits(p) then
   if p.kind=="quests" then quests=p end
   top=math.max(top,p.gain)
  end
 end
 if top<=0 then return end
 local beginner=not G.low and G.at.dungeon==0 and G.at.raid==0 and G.at.worn<57
 if quests and (beginner or quests.gain>=.5*top) then G.recommended=quests.key;return end
 for _,p in ipairs(G.places) do
  if p.reach and fits(p) and p.gain>=.75*top then G.recommended=p.key;return end
 end
end
-- At most nine places on the map, like the stages of a journey: the recommended and the followed
-- one, five places within reach, the dungeons that come next, then one raid on the horizon. The estimates draw
-- it once: until the next search the places keep their order and only their numbers change.
local function show()
 local list,taken,total,top={},{},0,0
 local goal=S.state and S.state.goal
 local function take(p) if p and p.best and not taken[p.key] and #list<G.limit then taken[p.key]=true;list[#list+1]=p end end
 if not G.ready then
  -- Before the first answers, the stages themselves: the places within reach, easiest first.
  for _,near in ipairs({true,false}) do
   for _,p in ipairs(G.places) do if (p.reach or false)==near and #list<(near and 6 or G.limit) and (p.left>0 or p.best) then list[#list+1]=p end end
  end
  table.sort(list,easier)
  G.shown,G.hidden=list,0
  return
 end
 for _,p in ipairs(G.places) do if p.best then total=total+1 end end
 if G.fixed then
  for _,p in ipairs(G.places) do
   if G.fixed[p.key] or goal and p.key==goal.key and p.best or G.look and p.key==G.look.place then list[#list+1]=p end
  end
  -- The map holds nine places. When the player asks for another one, the one that brings the least leaves it, the farthest of
  -- two equal ones.
  while #list>G.limit do
   local out
   for j,p in ipairs(list) do
    local kept=p.key==G.recommended or goal and p.key==goal.key or G.look and p.key==G.look.place
    if not kept and (not out or p.gain<=list[out].gain) then out=j end
   end
   table.remove(list,out)
  end
  G.shown,G.hidden=list,math.max(0,total-#list)
  return
 end
 for _,p in ipairs(G.places) do
  if p.best and p.reach then top=math.max(top,p.gain) end
 end
 for _,key in ipairs({G.recommended or false,goal and goal.key or false,G.look and G.look.place or false}) do take(key and G.place(key)) end
 local function add(count,test,better)
  local pool={}
  for _,p in ipairs(G.places) do if p.best and not taken[p.key] and test(p) then pool[#pool+1]=p end end
  table.sort(pool,function(a,b)
   local x,y=better(a),better(b)
   if x~=y then return x>y end
   return a.effort<b.effort
  end)
  for j=1,math.min(count,#pool) do take(pool[j]) end
 end
 local function gain(p) return p.gain end
 local function near(p) return -p.effort end
 -- A place that brings a tenth of what another one does is not a stage.
 add(5-#list,function(p) return p.reach and p.gain>=.12*top end,gain)
 add(G.limit-1-#list,function(p) return not p.reach and p.kind=="dungeon" end,near)
 add(1,function(p) return not p.reach and p.kind=="raid" end,near)
 add(G.limit,function(p) return p.reach and p.gain>=.12*top or not p.reach end,gain)
 -- Below level 60, a place within reach whose pieces all wait for a level: for later, like a far dungeon.
 if G.facts then add(G.limit,function(p) return p.reach and p.gain==0 end,near) end
 G.hidden=total-#list
 table.sort(list,easier)
 G.shown=list
 -- Points and statistics are all there at once. Fights go on: what they start from stays.
 if not G.facts and not S.ep and #list>0 then G.fixed={};for _,p in ipairs(list) do G.fixed[p.key]=true end end
end
local function settle()
 summarize()
 if G.ready then choose() end
 show()
 G.refreshGoal()
end
G.settle=settle
-- The quest that gives a piece. Nil for what comes another way.
local function asked(src) return src[1]==5 and (type(src[5])=="table" and src[5][1] or src[5]) or nil end
-- What one has to do for a piece: its quest, or the piece itself. All that a trade makes shares one row of the sources.
local function errand(one) return asked(one.src) or one.row.item.id end
-- Does the same quest give another piece of this place? The player takes one of them.
function G.shared(p,src)
 local same,n=asked(src),0
 if not same then return false end
 for _,row in ipairs(p.pieces or {}) do local other=row.where[p.key];if other and asked(other)==same then n=n+1 end end
 return n>1
end
-- What can replace the piece of one slot: the best of each place, easiest first, and beside it the best of what waits for a
-- level: at level 27, what quests give today does not hide the Whirlwind weapon of level 30. From the statistics alone, a
-- weapon that needs an object beside it, or a piece to check, does not hide the best one that asks for nothing: it stands
-- beside it when it has more to give. In a dungeon, what a boss carries stands the same way beside what a quest gives, and
-- after both what its ordinary monsters drop. So does the sword of a Rogue who holds a dagger, or the reverse. Read at every
-- drawing for all the slots: the answer stays until the next summary.
local kinds={"quest","plain","luck","swap","mate","check","learn"}
-- The best of each kind in the place being read: today, then for a level to come. Emptied for the next one.
local tops={{},{}}
function G.list(slot)
 if lists[slot] then return lists[slot] end
 local list,seen={},{}
 lists[slot]=list
 for _,p in ipairs(G.places) do
  for _,top in ipairs(tops) do for kind in pairs(top) do top[kind]=nil end end
  -- Quests and craftsmen are many places in one: below level 60 their second piece has its chance too, when it is worth
  -- half of the first one. It can be much nearer. Two rewards of one quest are one choice.
  local many=G.low and (p.key=="quests" or p.key=="party" or p.key=="craft")
  for _,row in ipairs(p.rows) do
   local v=row.values[slot]
   if v and not seen[row.key] and (clear(v) or check(v) or open(v) and v.delta>0) then
    local src=row.where[p.key]
    local rare=(p.zone or p.key=="auction") and chance(src)
    local top,kind=tops[v.later and 2 or 1],v.facts and (v.facts.errand and "learn" or check(v) and "check" or v.facts.mate and "mate" or v.facts.swap and "swap" or rare) or "plain"
    local old=top[kind]
    local better=not old or weight(v)>weight(old.value)
    if better or many and kind=="plain" then
     -- The one that it replaces is a choice too where a second piece has its chance. Elsewhere its place is taken.
     local one=old and not (many and kind=="plain") and old or {place=p}
     one.row,one.value,one.src,one.luck=row,v,src,kind=="luck" or kind=="swap" and rare=="luck" or nil
     if better then one,top[kind]=old,one end
     if many and one and kind=="plain" then top.rest=top.rest or {};table.insert(top.rest,one) end
    end
   end
  end
  for when=1,2 do
   local more
   for _,kind in ipairs(kinds) do
    local one=tops[when][kind]
    if one and (not more or (one.value.gap or 0)>more) then more=one.value.gap or 0;seen[one.row.key]=true;list[#list+1]=one end
   end
   local first,second=tops[when].plain
   for _,one in ipairs(tops[when].rest or {}) do
    if errand(one)~=errand(first) and (not second or weight(one.value)>weight(second.value)) then second=one end
   end
   if second and weight(second.value)>=.5*weight(first.value) then seen[second.row.key]=true;list[#list+1]=second end
  end
 end
 return list
end

-- The best piece within reach for one place. Nil when nothing there is worth a look.
function G.top(slot)
 local top
 for _,one in ipairs(G.list(slot)) do
  if one.place.reach and not check(one.value) and (not top or weight(one.value)>weight(top.value)) then top=one end
 end
 return top
end
-- The estimate of a piece before its fights, or nil: {guess, delta, margin}. A number to announce, never a verdict.
function G.guess(row,slot)
 local v=row.values[slot or row.item.slots[1]]
 if v and v.guess then return v end
 return G.work and G.work.model and row.terms and row.terms[slot] and Q.value(G.work.model,row.terms[slot]) or nil
end
-- The place of the character with the most to gain from what is within reach. Below level 60 the order of the lists says
-- it (W.balance), only toward what can be planned: nobody hunts a rare monster for a level 5 dagger, nor kills a whole
-- dungeon until one of its guards drops a sword. The easiest of those that give most of it, like the piece chosen on the
-- page of a slot.
function G.weakest()
 if G.blocked or #G.places==0 or not (G.ready or G.facts) then return end
 local best
 local function worth(one,slot)
  if not one.place.reach or not clear(one.value) then return end
  if not G.facts then return not open(one.value) and one.value.delta or nil end
  -- What a guess carries is to be looked at, never the first thing to go for (Beta.lua).
  if S.beta.on() and S.beta.guessed(one.row.item.id)>0 then return end
  local fights=one.value.facts.list and one.value.facts.list.fights
  -- Nor is a gain that its margin takes back, unless the place is empty.
  if fights and fights.delta<=(S.live.gear[slot] and fights.margin or 0) or not fights and S.beta.on() then return end
  return not one.value.later and planned[one.place.kind] and not one.luck and not one.value.facts.swap and one.value.gap or nil
 end
 for _,slot in ipairs(M.slots) do
  local top=0
  if G.facts then for _,one in ipairs(G.list(slot)) do top=math.max(top,worth(one,slot) or 0) end end
  for _,one in ipairs(G.list(slot)) do
   local n=worth(one,slot)
   if n and n>=.75*top and (not best or math.max(n,top)>best.worth) then best={slot=slot,worth=math.max(n,top),delta=one.value.delta,mate=one.value.facts and one.value.facts.mate,place=one.place,row=one.row} end
  end
 end
 return best
end

-- ---- fights. The estimate ranks, a few fights settle what it leaves open, new ones give the number of a leader.
-- The fights of the worn equipment are played once for the whole search, and each piece goes on from its own.
local function run(jobs,n,kept,fresh)
 -- Between two series only: a tooltip can take the engine without breaking a fight.
 while S.auto.focused() do G.yielded=true;coroutine.yield() end
 G.yielded,G.holding=nil,true
 local advance=S.makeSeries(jobs,n,nil,nil,nil,fresh,kept)
 local res
 repeat
  local ok,values=advance(math.max(.5,G.deadline-clock()))
  if not ok then error(values,0) end
  res=values
  if not res then coroutine.yield() end
 until res
 G.holding=nil
 return res
end
-- n fights of a profile against the worn one: the mean gap, its margin and both results. own holds the worn side: its
-- damage by technique is kept at each length, so that both sides of a comparison have the same fights. A series cut between the two sides
-- leaves the worn one with its fights and without that note: its number comes from the same fights all the same.
local function against(work,own,p,held,n,fresh)
 local jobs,kept={},{}
 if (own.n or 0)<n then jobs[1],kept[1]=work.model.play,own end
 if (held.n or 0)<n then jobs[#jobs+1],kept[#kept+1]=p,held end
 if #jobs>0 then
  local res=run(jobs,n,kept,fresh)
  own.at=own.at or {}
  if jobs[1]==work.model.play then own.at[n]={abilities=res[1].abilities} end
  if jobs[#jobs]==p then held.last=res[#jobs] end
 end
 own.at=own.at or {}
 local at=own.at[n] or {}
 own.at[n]=at
 if not at.dps then
  local sum=0
  for i=1,n do sum=sum+own.samples[i] end
  at.dps=sum/n
 end
 local delta,margin=S.pairedDiff(own.samples,held.samples,n)
 return delta,margin,at,held.last
end
local function quick() return math.max(6,math.min(12,math.floor(270/math.max(10,DeltaSimDB.duration)+.5))) end
-- One standard error of a number, whatever it comes from.
local function doubt(v) return v.margin/(v.fresh and 2.6 or 2) end
-- An estimate and a few fights say more together than either alone. An effect that the estimate does not know leaves
-- the fights alone.
local function blend(guess,delta,margin)
 if not guess then return delta,margin/1.3 end
 local a,b=(2/guess.margin)^2,(2.6/math.max(.1,margin))^2
 return (a*guess.delta+b*delta)/(a+b),2/math.sqrt(a+b)
end
local function guessed(work,row,slot,v) return row.terms and row.terms[slot] and Q.value(work.model,row.terms[slot],nil,v) or nil end
-- The estimate of every piece that has no fight of its own. An effect seen in one place is worth the same in the other.
local function appraise(work)
 local base=Q.dps(work.model)
 for _,row in ipairs(G.rows) do
  for slot in pairs(row.terms or {}) do
   local v=row.values[slot]
   if not v or v.guess or v.old then
    local g=guessed(work,row,slot,v and v.guess and not v.old and v or nil)
    if g and row.blind[slot] and not row.excess then g=nil end
    if g then
     if row.blind[slot] then g.delta,g.margin=g.delta+row.excess,math.sqrt(g.margin^2+row.unsure^2) end
     local limit=row.limit[slot]
     g.slot,g.base,g.dps,g.note,g.floor=slot,base,S.after(base,g.delta),limit[1],limit[2]
     row.values[slot]=g
    elseif v and v.guess then row.values[slot]=nil end
   end
  end
  best(row)
 end
end
local function measure(work,row,slot,n,fresh)
 local p=L.replacement(work.base,row.item,slot)
 local held=row[fresh and "new" or "held"] or {}
 row[fresh and "new" or "held"]=held
 held[slot]=held[slot] or {}
 if not work.new then work.new={} end
 local delta,margin,ref,own=against(work,fresh and work.new or work.model.own,p,held[slot],n,fresh)
 local limit=row.limit[slot]
 local v={slot=slot,n=n,note=limit[1],floor=limit[2]}
 local base=ref.dps
 if fresh then
  v.fresh,v.delta,v.margin=true,delta,margin
  v.causes=ref.abilities and own and L.causes(ref,own)
 else
  local g=guessed(work,row,slot)
  if row.blind[slot] then
   row.excess,row.unsure=g and delta-g.delta or nil,margin/1.3
   g=nil
  end
  v.delta,v.margin=blend(g,delta,margin)
 end
 v.base,v.dps=base,S.after(base,v.delta)
 row.values[slot],row.aside=v,nil
 work.memory.values[row.key]=row.values
 if row.blind[slot] and not fresh then appraise(work) else best(row) end
end
-- Every piece of a place worn together. Two of them can ask for the same hand or break a set: their
-- gains do not add up, so this outfit is simulated as a whole.
local function bundleKey(p)
 local ids={p.key}
 for _,row in ipairs(p.pieces) do ids[#ids+1]=row.key end
 return table.concat(ids,"/")
end
-- The finished answer for a place: {delta,margin,n,count,left}. left counts the pieces that found no room.
function G.together(p)
 local list=not G.facts and G.work and G.work.memory and G.work.memory.bundles
 return list and list[bundleKey(p)] or nil
end
local function bundle(work,p)
 local z,count,left=work.base,0,0
 for _,row in ipairs(p.pieces) do
  local done
  for _,slot in ipairs({row.value.slot,unpack(row.item.slots)}) do
   if not done and z.gear[slot]==work.base.gear[slot] then
    local trial=L.trial(z,row.item,slot)
    if trial then z,done=trial,true end
   end
  end
  if done then count=count+1 else left=left+1 end
 end
 local value=false
 local built=M.build(z,DeltaSimDB)
 if count>1 and not built.error then
  work.new=work.new or {}
  local delta,margin,ref=against(work,work.new,built,{},G.firm,true)
  value={n=G.firm,delta=delta,margin=margin,base=ref.dps,count=count,left=left}
 end
 work.memory.bundles=work.memory.bundles or {}
 work.memory.bundles[bundleKey(p)]=value
end
-- The place on screen, else the advice, once its own pieces have their numbers.
local function gather(work)
 if G.facts or S.ep then return end
 local p=G.look and G.look.place and G.place(G.look.place) or G.ready and G.recommended and G.place(G.recommended)
 if not p or p.rough or #p.pieces<2 or (work.memory.bundles or {})[bundleKey(p)]~=nil then return end
 for _,row in ipairs(p.pieces) do if open(row.value) then return end end
 return p
end
-- The outfit the player aims for (Ideal.lua), worn as a whole against the present one.
local function aimKey(t)
 local ids={"ideal"}
 for _,slot in ipairs(M.slots) do ids[#ids+1]=(t.gear[slot] or 0)..":"..(t.suffix[slot] or 0) end
 return table.concat(ids,"/")
end
local function aim() return not G.facts and not S.ep and S.state and S.state.ideal or nil end
function G.gap()
 local t=aim()
 local list=t and G.work and G.work.memory and G.work.memory.bundles
 return list and list[aimKey(t)] or nil
end
local function reckon(work,t)
 local z=M.copy(work.base)
 -- The places first: a unique ring or a weapon can move from one side to the other.
 for _,slot in ipairs(M.slots) do if z.gear[slot]~=t.gear[slot] then z.gear[slot],z.suffix[slot]=nil,nil end end
 for _,slot in ipairs(M.slots) do
  local id=t.gear[slot]
  if id and z.gear[slot]~=id then
   local _,code=L.swap(z,{id=id,suffix=t.suffix[slot]},slot,work.base.ench[slot])
   if code=="enchant" then z.ench[slot]=nil end
  end
 end
 local value=false
 local built=M.build(z,DeltaSimDB)
 if not built.error then
  work.new=work.new or {}
  local delta,margin,ref=against(work,work.new,built,{},G.firm,true)
  local worn=ref.dps
  value={n=G.firm,delta=delta,margin=margin,base=worn,dps=S.after(worn,delta)}
 end
 work.memory.bundles=work.memory.bundles or {}
 work.memory.bundles[aimKey(t)]=value
end
-- The loss to expect from keeping a when b could be the better one.
local function regret(a,b)
 local gap,sd=weight(a)-weight(b),math.sqrt(doubt(a)^2+doubt(b)^2)
 if sd<=0 then return math.max(0,-gap) end
 local z=gap/sd
 if z>4 then return 0 end
 -- The tail of the normal law (Abramowitz and Stegun 26.2.17).
 local x=math.abs(z)
 local t=1/(1+.2316419*x)
 local density=math.exp(-x*x/2)*.3989423
 local tail=density*t*(.319381530+t*(-.356563782+t*(1.781477937+t*(-1.821255978+t*1.330274429))))
 if z<0 then tail=1-tail end
 return sd*(density-z*tail)
end
-- What is left to do for the best of these pieces: {row, slot}. It stops when the leader has its number and nobody
-- else is worth a fight. slot looks at one place of the character only.
local function contest(work,rows,slot)
 local dps=S.scale(Q.dps(work.model))
 local lead,at
 -- A ring or a trinket stands once for each place it can take: the right piece in the wrong one is a loss too.
 local function each(fn)
  for _,row in ipairs(rows) do
   for _,s in ipairs(row.item.slots) do
    local v=row.values[s]
    if v and (not slot or s==slot) and not check(v) then fn(v,row) end
   end
  end
 end
 each(function(v,row) if not lead or weight(v)>weight(lead) then lead,at=v,row end end)
 local ahead=math.max(0,lead and weight(lead) or 0)
 -- What no estimate knows, the most promising first.
 local pick,where,top
 for _,row in ipairs(rows) do
  if row.blind and not row.failed then
   for s,terms in pairs(row.terms) do
    if row.blind[s] and not row.values[s] and (not slot or s==slot) then
     local g=Q.value(work.model,terms)
     local least=g and g.delta or 0
     if least+(g and g.margin or 0)+Q.most()*dps>ahead then
      if not top or least>top or least==top and row.item.id<pick.item.id then pick,where,top=row,s,least end
     else row.aside=true end
    end
   end
  end
 end
 if pick then return pick,where,quick() end
 if not lead or weight(lead)<=0 then return end
 local cap,worst=4*quick(),math.max(.3*S.grain,G.nearly*dps)
 -- A number read on new fights is final: it never goes back to those that choose.
 local function may(v) return not v.fresh and (v.old or v.n<cap) end
 local other,by
 each(function(v,row)
  if v~=lead and (may(v) or may(lead)) then
   local loss=regret(lead,v)
   if loss>worst then other,by,worst=v,row,loss end
  end
 end)
 if other then
  -- The less certain of the two fights, as long as it may.
  if may(lead) and (not may(other) or doubt(lead)>doubt(other)) then other,by=lead,at end
  return by,other.slot,math.min(cap,math.max(quick(),other.old and 0 or 2*other.n))
 end
 if open(lead) then return at,lead.slot,not lead.fresh and G.least or lead.n<G.firm and G.firm or 200,true end
end
-- The same question for each slot of a place, the best piece first.
local function all(work,p)
 local row,slot,n,fresh=contest(work,p.rows)
 if row then return row,slot,n,fresh end
 local by,order={},{}
 for _,q in ipairs(p.rows) do
  -- A blade is judged with those of the hand where it does best.
  local fam=q.value and family(q.value.slot) or q.fam
  if not by[fam] then by[fam]={};order[#order+1]=fam end
  table.insert(by[fam],q)
 end
 table.sort(order)
 for _,fam in ipairs(order) do
  row,slot,n,fresh=contest(work,by[fam])
  if row then return row,slot,n,fresh end
 end
end
-- The piece that he reads on the page of a slot: {key, slot}. Its number goes further than what the choice between pieces asks for, until its margin is
-- a fifth of it: sixty fights said +7.2 give or take 5.9 for a totem worth 3.
local STUDY=600
function G.known(v) return not v.margin or (v.n or 0)>=STUDY or v.margin<=math.max(.5*S.grain,.2*math.abs(v.delta)) end
function G.further(v) return v.n<G.firm and G.firm or v.n<200 and 200 or STUDY end
local function studied(slot)
 local pick=G.pick
 if not pick or pick.slot~=slot then return end
 for _,row in ipairs(G.rows) do
  local v=row.key==pick.key and row.values[slot]
  if v then
   if v.margin and not (v.fresh and not v.old and G.known(v)) then return row,slot,(not v.fresh or v.old) and G.firm or G.further(v),true end
   return
  end
 end
end
-- What to do next. The question of the player goes first, then the places on the map with the advice at their head.
local function todo(work)
 local look=G.look
 if look then
  local p=look.place and G.place(look.place)
  if p then
   local row,slot,n,fresh=all(work,p)
   if row then return row,slot,n,fresh end
  elseif look.slot then
   for _,q in ipairs(G.places) do
    local row,slot,n,fresh=contest(work,q.rows,look.slot)
    if row then return row,slot,n,fresh end
   end
   local row,slot,n,fresh=studied(look.slot)
   if row then return row,slot,n,fresh end
  end
 end
 local first=G.recommended and G.place(G.recommended)
 if first then
  local row,slot,n,fresh=contest(work,first.rows)
  if row then return row,slot,n,fresh end
 end
 for _,near in ipairs({true,false}) do
  for _,p in ipairs(G.places) do
   if (p.reach or false)==near and G.fixed and G.fixed[p.key] then
    local row,slot,n,fresh=contest(work,p.rows)
    if row then return row,slot,n,fresh end
   end
  end
  if near and first then
   local row,slot,n,fresh=all(work,first)
   if row then return row,slot,n,fresh end
  end
 end
end
-- Then the ones that the map leaves out: their number is ready when the player gets there.
local function beyond(work)
 for _,p in ipairs(G.places) do
  if not (G.fixed and G.fixed[p.key]) then
   local row,slot,n,fresh=contest(work,p.rows)
   if row then return row,slot,n,fresh end
  end
 end
end

-- ---- numbers kept: three fights in memory, so that going from Solo to Donjon and back is instant,
-- and the last one between two sessions.
local memories={}
local function kin(a,b)
 local x,y=M.copy(a),M.copy(b)
 for _,c in ipairs({x,y}) do c.seed=nil;c.base.gear,c.base.ench,c.base.suffix,c.base.name,c.base.warnings=nil,nil,nil,nil,nil end
 return S.same(x,y)
end
local function memory(context)
 local saved=S.state and S.state.goals
 if saved and type(saved.context)=="table" and type(saved.values)=="table" and type(saved.bases)=="table" then
  S.state.goals=nil
  local values={}
  for key,list in pairs(saved.values) do
   values[key]={}
   for slot,v in pairs(list) do
    local base=saved.bases[v[1]]
    if base then values[key][slot]={slot=slot,n=v[1],delta=v[2],margin=v[3],base=base,dps=base+v[2],note=v[4],old=v[5],floor=v[6],fresh=v[7]} end
   end
  end
  memories[#memories+1]={context=saved.context,values=values,bundles=type(saved.bundles)=="table" and saved.bundles or nil,worth=saved.worth}
  -- A character that did not simulate anything yet takes the seed of its memory.
  if not S.seed and saved.context.seed then S.seed=saved.context.seed;context.seed=S.seed end
 end
 for j,m in ipairs(memories) do
  if S.same(m.context,context) then table.remove(memories,j);table.insert(memories,1,m);return m end
 end
 local new={context=context,values={}}
 -- Same fight with one piece changed: the numbers of the other slots still say what to try first.
 for _,m in ipairs(memories) do
  if m.context.build==context.build and kin(m.context,context) then
   for key,values in pairs(m.values) do
    local list={}
    for slot,v in pairs(values) do
     if m.context.base.gear[slot]==context.base.gear[slot] then
      local copy=M.copy(v)
      copy.old,copy.details=true,nil
      list[slot]=copy
     end
    end
    if next(list) then new.values[key]=list end
   end
   break
  end
 end
 table.insert(memories,1,new)
 while #memories>3 do table.remove(memories) end
 return new
end
function G.save()
 local m=memories[1]
 if not S.state or not m or S.ep or not S.live or S.live.level~=60 then return end
 -- The worn equipment gives the same damage in every series of one length: kept once.
 local values,bases,count={},{},0
 for key,list in pairs(m.values) do
  if count<700 then
   local copy={}
   for slot,v in pairs(list) do if not v.guess then bases[v.n]=bases[v.n] or v.base end;if not v.guess then copy[slot]={v.n,v.delta,v.margin,v.note,v.old,v.floor,v.fresh} end end
   if next(copy) then values[key]=copy;count=count+1 end
  end
 end
 S.state.goals={context=M.copy(m.context),values=values,bases=bases,bundles=m.bundles and M.copy(m.bundles),worth=m.model and Q.save(m.model) or m.worth}
end

-- ---- the search itself, spread over frames
-- Below level 60 the places are known in a few frames, without a fight: the card of a level and the
-- entrance of a dungeon ask for them while the window is closed.
local asking={}
local function reply()
 local list=asking
 asking={}
 for _,fn in ipairs(list) do fn() end
end
-- Another addon can set this clock back (debugprofilestart): the time gone by has no sign.
local function since(t) return math.abs(clock()-(t or 0)) end
local function redraw()
 G.drawn,G.fresh=clock(),true;settle()
 if S.essential and S.essential.watching() and S.frame and S.frame:IsShown() then S.Draw() end
end
-- What separates one piece from the worn one, place by place, for the estimates.
local function weigh(work,row,pause)
 row.terms,row.blind,row.limit={},{},{}
 for _,slot in ipairs(row.item.slots) do
  local p=L.replacement(work.base,row.item,slot)
  if p then
   local why
   row.terms[slot],why=Q.read(work.model,p)
   row.blind[slot]=why and true or nil
   row.limit[slot]={L.limits(work.ref,p,row.item.id,work.base.gear[slot])}
  else row.values[slot]=nil end
  pause(true)
 end
 row.failed=next(row.terms)==nil or nil
end
local function prepare(work)
 local n=0
 local function pause(heavy)
  n=n+1
  if (heavy or n%25==0) and clock()>=G.deadline then coroutine.yield() end
 end
 if not K.read then K.scan(pause) end
 local places,rows=collect(work,pause)
 for _,row in ipairs(rows) do
  local known=work.memory.values[row.key]
  if known then row.values=known;best(row) end
 end
 local role=S.roles.now
 local shield=role and S.roles.shield(role)
 if G.facts then
  local before=F.total(work.base)
  work.told=S.beta.ask()
  -- The off hand needs proof of Dual Wield: the client says so, or a weapon is already there. A role that does not strike
  -- with that hand wants no weapon in it, and one that holds a shield no weapon that fills both. Who fights with a two-hander
  -- and holds one wants another: from level 20, the day of Slam, the techniques of Arms are made for it.
  local off=db.items[work.base.gear[17]]
  local two=(F.dual() or off and off.low and true or false) and (not role or S.roles.blow(role,17))
  local broad=(db.items[work.base.gear[16]] or {}).hand==4
  local heavy=broad and role and role.two and S.live.level>=20
  local here=G.sign and G.sign.zone
  local held={}
  for _,slot in ipairs(M.slots) do held[slot]=W.measure(work.base.gear[slot],work.base.suffix[slot],slot) end
  -- Who strikes with neither hand and holds a staff: a one-handed weapon is only half of what takes its place. It is read
  -- with the best object of the left hand that can be had today, rare monsters left out. One of the bags is enough when it
  -- gives three quarters of that. place: where it is, nil for what the player owns. A Hunter takes a second weapon instead,
  -- for what it carries: never the same one twice, nor one that only luck gives. Who steps in for one blow wants it heavy.
  local objects,arms={},not role and S.class.key=="HUNTER" and W.strikes()~="sv_weave"
  if (role and role.caster or arms and two) and (db.items[work.base.gear[16]] or {}).hand==4 then
   local at=standing()
   local function offer(id,suffix,place)
    local i=db.items[id]
    if not i or (i.low~=nil)~=arms or not M.fits(i,17) or G.low and (DeltaSimLevels[id] or 0)>S.live.level then return end
    local v=W.measure(id,suffix,17)
    if v>0 then objects[#objects+1]={id=id,suffix=suffix,v=v,rank=place and v or v/.75,place=place} end
   end
   for _,list in ipairs({L.bags,L.bank}) do for _,one in ipairs(list) do offer(one.id,one.suffix) end end
   for _,row in ipairs(rows) do
    local easy
    for _,p in ipairs(places) do if p.key~="world" and row.where[p.key] and reachable(p,at) then easy=p;break end end
    if easy and (not G.low or W.reach(row.item.id)<=S.live.level) and not (arms and chance(row.where[easy.key])=="luck") then offer(row.item.id,nil,easy) end
   end
   table.sort(objects,function(a,b) if a.rank~=b.rank then return a.rank>b.rank end return a.id<b.id end)
  end
  -- A two-hander leaves a tank no hand for his shield. The one-handed weapons that free it are offered whatever they cost,
  -- and the shields are compared with the empty hand that he would then have.
  local free,bare,empty=shield and broad or nil
  if free then
   bare=M.copy(work.base)
   bare.gear[16],bare.ench[16],bare.suffix[16]=nil,nil,nil
   empty,held[16]=F.total(bare),0
  end
  G.free=free
  for _,row in ipairs(rows) do
   local i,reach=row.item.info,W.reach(row.item.id)
   local src=row.where.quests or row.where.party
   local near=src and (G.accepted(src[5]) and 6 or here and src[2]==here and 3) or nil
   -- A quest of the journal can be finished: only the level that the piece itself states can still make it wait.
   for _,q in pairs(row.where) do if reach and q[1]==5 and G.accepted(q[5]) then reach=math.min(reach,math.max(S.live.level,DeltaSimLevels[row.item.id] or 0)) end end
   -- Whoever can wear plate learns it at level 40, like the mail of a Hunter: a piece that waits for that level waits for
   -- nothing else.
   if G.low and reach>S.live.level and W.late(row.item.id) then row.item.proven=true end
   for _,slot in ipairs(row.item.slots) do
    local own=W.measure(row.item.id,row.item.suffix,slot)
    local mate=slot==16 and i.hand~=4 and objects[objects[1] and objects[1].id==row.item.id and 2 or 1] or nil
    -- One point of Strength is not worth a dungeon: a tenth of what the place holds, half of that for a weapon, whose
    -- damage weighs more than everything else, and one point for the first levels.
    local least=math.max(1,((slot>15) and .05 or .1)*held[slot])
    local steps=slot==18 and W.relic(row.item.id,work.base.gear[slot])
    if steps then
     -- Nothing but an effect: to be looked at, never an advice.
     local r=F.row(work.base,before,row.item,slot)
     if not r.error then row.values[slot]={slot=slot,facts=r,gap=steps,check=true,reach=G.low and reach or nil,later=G.low and reach>S.live.level,near=near} end
    elseif (slot~=17 or two or not i.low) and not (shield and i.hand==4) and not (heavy and slot==16 and i.hand~=4) and own+(mate and mate.v or 0)-held[slot]>=.8*least then
     -- What the place becomes, with the piece alone or with the object of the other hand: the facts when they are worth
     -- showing, what they weigh, and what makes them doubtful.
     local function read(with)
      S.beta.asked=work.told
      local r=F.row(free and slot==17 and bare or work.base,free and slot==17 and empty or before,row.item,slot,with)
      S.beta.asked=nil
      -- A type to learn for a weapon that waits for a level too: two waits, nothing to do today.
      if r.error or r.errand and G.low and reach>S.live.level then return end
      local up,down,more=W.balance(r.list)
      -- The fights of his level already play the speed and the effect of every weapon (Beta.lua).
      local played=r.list.fights and not r.list.fights.side
      if not played then more=more+W.extra(row.item.id,slot,true)-W.extra(work.base.gear[slot],slot,true)-(slot==16 and i.hand==4 and W.extra(work.base.gear[17],17) or 0) end
      -- What the second weapon does not say counts too. One that has to be found is a second trip: at equal worth, the
      -- two-handed one comes first.
      if with and arms then more=more+(played and 0 or W.extra(with.id,17))-(with.place and .25*with.v or 0) end
      if free and slot==17 then r.list[#r.list+1]={key="oneHand",neutral=true}
      elseif free and slot==16 then up,down,more=own,0,0 end
      -- A weapon whose type has to be learned first stands on its page, to be looked at: never the advice.
      local doubt=S.roles.now and S.roles.check(r) or r.errand or nil
      return up-down>=least and (doubt or r.hands or W.useful(r,slot)) and r or nil,up-down+more,doubt
     end
     local r,gap,doubt=read()
     local spare
     if mate then
      -- Better on its own already: it keeps its numbers. The hand that it frees counts in the order, and the page says for what.
      local pair,much,unsure=read(mate)
      if not r then r,gap,doubt=pair,much,unsure elseif pair and much>gap then gap,spare=much,mate end
     end
     if r then row.values[slot]={slot=slot,facts=r,gap=gap,check=doubt,spare=spare,reach=G.low and reach or nil,later=G.low and reach>S.live.level,near=near} end
    end
    pause(true)
   end
   best(row);row.failed=not row.value or nil
  end
 elseif S.ep then
  for _,row in ipairs(rows) do
   local r,jobs=L.plan(row.item)
   if jobs then S.ep.scoreLoot(r,jobs) end
   for _,one in ipairs(r.rows) do
    if one.delta and not (shield and row.item.info.hand==4) then row.values[one.slot]={slot=one.slot,n=0,delta=one.delta,base=r.score,score=one.score,note=one.note,floor=one.floor} end
   end
   best(row);row.failed=not row.value or nil;pause(true)
  end
 else
  work.model=Q.model(work.ref)
  Q.load(work.model,work.memory.worth)
  work.memory.model=work.model
  for _,row in ipairs(rows) do weigh(work,row,pause) end
 end
 G.places,G.rows,G.total=places,rows,#rows
 G.collected=true
 -- What each quest asks for decides where it stands: the client is asked for those of the lists at once, so that they do
 -- not move one after the other under the eyes of the player.
 if S.frame and S.frame:IsShown() then
  local n=0
  for _,p in ipairs(places) do if p.key=="quests" then for _,row in ipairs(p.rows) do if n<40 and S.names.expect(row.where.quests[5]) then n=n+1 end end end end
 end
end
-- The worth of each statistic and of each effect, then every estimate: the map is drawn from them.
-- A piece whose statistics leave it behind the best one of its slot, even with the strongest effect ever seen, does
-- not need to show its own.
local function sift(work)
 local m=work.model
 local dps=S.scale(Q.dps(m))
 local tops,known={},{}
 for _,p in ipairs(G.places) do
  local top={}
  tops[p]=top
  for _,row in ipairs(p.rows) do
   for slot,terms in pairs(row.terms) do
    local v=Q.value(m,terms)
    if v then top[slot]=math.max(top[slot] or 0,v.delta-v.margin) end
   end
  end
 end
 for _,s in pairs(m.steps) do if s.light and s.n==0 then s.idle=true end end
 for _,p in ipairs(G.places) do
  for _,row in ipairs(p.rows) do
   for slot,terms in pairs(row.terms) do
    local v=Q.value(m,terms,true)
    if v.delta+v.margin+Q.most()*dps>(tops[p][slot] or 0) then
     known[row]=true
     for _,t in ipairs(terms) do t.step.idle=nil end
    end
   end
  end
 end
 for _,row in ipairs(G.rows) do if not known[row] then row.aside=true end end
end
-- The order on paper knows the class, not this character: it gave a prize to the set that he wears, and one piece of each place to each slot. Now that
-- the fights have said what a point of each statistic is worth to him, the best of each place by that measure join the search. Weapons and what only
-- has an effect keep the paper. docs/OBJECTIFS.md
G.again=2
local function widen(work)
 local m,pools=work.model,work.pools
 if not pools then return end
 local worth,n={},0
 local function pause(heavy) n=n+1;if (heavy or n%25==0) and clock()>=G.deadline then coroutine.yield() end end
 local function point(key)
  if worth[key]==nil then
   local b={};for k,v in pairs(work.base) do b[k]=v end
   b.more={[key]=10}
   local p=M.build(b,DeltaSimDB)
   local v=not p.error and Q.value(m,(Q.glance(m,p)),true)
   worth[key]=v and v.delta/10 or 0
   pause(true)
  end
  return worth[key]
 end
 local function score(row)
  if row.worth==nil then
   local v=0
   for key,x in pairs(row.info.stats or {}) do if type(x)=="number" then v=v+x*point(key) end end
   local armor=DeltaSimArmor and DeltaSimArmor[row.id]
   if armor then v=v+armor*point("armorValue") end
   row.worth=v
  end
  return row.worth
 end
 local added=0
 for key,pool in pairs(pools) do
  local p=G.place(pool.key)
  if p and (pool.fam<16 or pool.fam==17) then
   for _,row in ipairs(pool) do if not row.info.low then score(row) else row.worth=-math.huge end;pause() end
   table.sort(pool,function(a,b) if a.worth~=b.worth then return a.worth>b.worth end return a.id<b.id end)
   for j=1,math.min(#pool,G.again*allowance(pool.fam)) do
    local row=pool[j]
    local here;for _,one in ipairs(p.rows) do if one==row then here=true;break end end
    if not here and row.worth>0 then
     if not row.item then row.item=L.parse("item:"..row.id);row.key=row.item.key end
     if not row.rank then
      -- Weighed before it joins the others. A fight or another page can stop this look between two images: it starts again from the first place, and
      -- finds each piece either there or not.
      local known=work.memory.values[row.key];if known then row.values=known;best(row) end
      weigh(work,row,pause)
      row.rank=j
      G.rows[#G.rows+1]=row;added=added+1
     end
     p.rows[#p.rows+1]=row
    end
   end
  end
 end
 G.total,work.pools=#G.rows,nil
 return added
end
local function learn(work)
 local m,first=work.model,Q.first()
 local sifted
 local function fights(jobs,n,kept) return run(jobs,n,kept) end
 while true do
  local s,n=Q.next(m,first,2*first,math.max(.5*S.grain,.002*S.scale(Q.dps(m))))
  if work.pools and (not s or s.light or s.n>0) then widen(work);s,n=Q.next(m,first,2*first,math.max(.5*S.grain,.002*S.scale(Q.dps(m)))) end
  if s and s.light and not sifted then sifted=true;sift(work);s,n=Q.next(m,first,2*first,math.max(.5*S.grain,.002*S.scale(Q.dps(m)))) end
  if not G.ready and (not s or s.n>0) then
   appraise(work);G.ready=true
   summarize();choose();show();choose();G.moved,G.drawn=true,0
   coroutine.yield()
  end
  if not s then break end
  Q.measure(m,s,n,fights)
  if not G.ready then
   local known,wanted=0,0
   for _,one in pairs(m.steps) do if one.use>0 and not one.idle then wanted=wanted+1;if one.n>0 then known=known+1 end end end
   G.done=math.floor(.3*#G.rows*known/math.max(1,wanted))
  end
  if G.ready then appraise(work) end
  if clock()>=G.deadline then coroutine.yield() end
 end
 work.learned=true
end
local function analyse(work)
 if not G.collected then prepare(work) end
 if work.model and not work.learned then learn(work) end
 while true do
  summarize()
  if G.facts or S.ep then G.ready=true;G.done=#G.rows
   local waiting=0
   for _,row in ipairs(G.rows) do if not row.value and not row.failed then waiting=waiting+1 end end
   G.done=#G.rows-waiting
   return
  end
  choose()
  if not G.later then
   local settled=0
   for _,p in ipairs(G.shown) do if not p.rough then settled=settled+1 end end
   G.done=math.floor(#G.rows*(.3+.7*settled/math.max(1,#G.shown)))
  end
  local place=gather(work)
  local target=aim()
  if place then bundle(work,place)
  elseif target and (work.memory.bundles or {})[aimKey(target)]==nil then reckon(work,target)
  else
   local row,slot,n,fresh=todo(work)
   if not row then
    -- Everything on screen has its number. What follows changes none of it.
    if not G.later then
     G.later,G.quiet,G.asked,G.done=true,true,nil,#G.rows;redraw();reply()
     coroutine.yield()
    end
    row,slot,n,fresh=beyond(work)
   end
   if not row then break end
   local before=row.values[slot]
   measure(work,row,slot,n,fresh)
   -- Each answer goes further than the last one, or the search is over: never the same question twice.
   local after=row.values[slot]
   if before and not before.old and (before.fresh or false)==(after.fresh or false) and after.n<=before.n then error("The search asks the same question again") end
  end
  if clock()>=G.deadline then coroutine.yield() end
 end
 G.done=#G.rows
 -- The numbers stay, their fights leave.
 for _,row in ipairs(G.rows) do row.held,row.new=nil,nil end
 work.new=nil
end
-- The search starts alone with the window. Switched off, it waits for a click. Below level 60, or
-- without an engine, it takes no time and never waits.
local function allowed() return DeltaSimDB.goalsAuto~=false or G.asked or F.available() or not S.engine end
function G.waiting() return not allowed() end
function G.ask() G.asked=true;G.quiet=nil;G.wake() end
local function watched() return S.frame and S.frame:IsShown() and S.essential and S.essential.watching() or false end
-- With the window closed the same search runs ahead, for a character that fights (Worth.lua gives it its turn).
local function early() return DeltaSimDB.goalsAuto~=false and S.engine and not S.ep and S.live.level==60 and not F.available() and not (S.frame and S.frame:IsShown()) end
local function wanted()
 if not S.live or not S.sheet or S.stale or combat() then return false end
 return #asking>0 and F.available() or watched() and allowed() or G.before and early() or false
end
-- Starts or goes on with the window closed. False when nothing is left to look for.
function G.ahead()
 if not S.live or not S.sheet or S.stale or combat() or not early() then return false end
 G.before=true;G.wake()
 return G.awake or false
end
-- The page of the goals waits for its map: that goes before the bags. The page of the equipment shows the bags first.
function G.urgent() return G.awake and not G.ready and watched() and S.essential.page~=1 end
local function signature()
 local bags=0
 for id in pairs(G.owned()) do bags=bags+id*7919%104729 end
 -- Below level 60 the zone counts: the quests of this very place come first.
 local zone
 if F.available() then local _;_,zone=S.biomes.here() end
 return {zone=zone,context=S.auto.inputs(),bags=bags,phase=P.defaultPhase(),dual=F.dual(),turned=G.turned,tasks=S.names.tasks}
end
-- Every piece worth comparing has its number, for the sheet and the fight of right now.
function G.settled()
 return G.quiet and not G.blocked and not G.error and not G.facts and not S.ep and G.sign~=nil and S.same(G.sign,signature()) or false
end
-- Are the numbers of the places those of the sheet and of the fight of right now? Asked at each drawing: read once for each change.
local asked,answer
function G.current()
 if not G.collected or not G.sign then return false end
 if asked~=S.version or answer~=G.sign then asked,answer=S.version,S.same(G.sign.context,S.auto.inputs()) and G.sign or nil end
 return answer==G.sign
end
-- The places are in points, in statistics or in damage. When the player changes it, or reaches level 60, they are of no use
-- any more: a page that reads one kind as another one stops on an error. The search in progress leaves with them.
function G.forget()
 G.preempt()
 G.places,G.rows,G.shown,G.hidden={},{},{},0
 G.recommended,G.collected,G.ready,G.facts,G.quiet,G.fixed,G.sign,G.checked=nil,nil,nil,nil,nil,nil,nil,nil
 settle()
end
-- A few more fights below level 60, for the Workshop or for a piece of the bags: nothing that these places were read with has moved.
local function still(now)
 local told=G.sign and G.facts and G.work and G.work.told
 if not told or not told.model then return false end
 local before=G.sign.context.fights
 G.sign.context.fights=now.context.fights
 if S.same(G.sign,now) and S.beta.still(told) then return true end
 G.sign.context.fights=before
 return false
end
local kind
local function same()
 local now=F.available() and "statistics" or S.ep and "points" or "damage"
 if kind and kind~=now then G.forget() end
 kind=now
end
local function launch()
 same()
 local base=L.baseline()
 G.facts,G.low,G.free=F.available() or nil,F.low() or nil,nil
 local ref=not G.facts and M.build(base,DeltaSimDB) or nil
 G.blocked=not G.facts and (S.live.level~=60 and T("reason.level") or base.needsTalents and not next(base.talents) and T("reason.talents") or ref.error) or nil
 if not G.facts and not S.ep and not G.blocked and not S.seed and not (S.state and S.state.goals) then S.seed=math.floor(time()%100000)+1 end
 G.work={base=base,ref=ref,weak={},memory=(G.facts or S.ep or G.blocked) and {values={}} or memory(S.auto.inputs())}
 G.sign=signature()
 G.error,G.collected,G.ready,G.quiet,G.fixed,G.later=nil,nil,nil,nil,nil,nil
 if G.blocked then G.places,G.rows,G.shown,G.recommended,G.quiet={},{},{},nil,true end
end
local function rest() G.awake=nil;worker:SetScript("OnUpdate",nil) end
-- A calculation asked by the player takes the engine: the series in progress is thrown away and
-- the search goes on afterwards from what is finished.
function G.preempt() G.running,G.holding,G.yielded,G.over=nil,nil,nil,nil end
function G.stop() G.preempt();rest();if S.worth then S.worth.wake() end end
local function turn()
 if #asking>0 and not combat() and (not S.live or S.stale) then
  if not S.read() then asking={};G.stop() end
  return
 end
 -- Asked before the character was read, and it turns out to be of level 60.
 if #asking>0 and not F.available() then reply() end
 if not wanted() then G.stop();return end
 -- The last slice had its frame, the last drawing has another one.
 if G.over then G.quiet,G.asked,G.later=true,nil,nil;G.stop();redraw();reply();return end
 -- A series in progress goes to its end. Between two, everything else comes first.
 if S.engaged() or S.planner.running or S.worth.holding then return end
 if not G.holding and not (G.running and G.yielded) and not S.auto.idle() then
  if not G.urgent() or S.auto.focused() then return end
  S.auto.preempt()
 end
 if G.yielded and S.auto.focused() then return end
 -- Reading every condition costs more than a frame should spend: twice a second is enough, and at
 -- once when the sheet or the fight just changed, even in the middle of a series.
 if not G.checked or not G.holding and since(G.checked)>=500 then
  G.checked=clock()
  local now=signature()
  if not S.same(G.sign,now) and not still(now) then G.preempt();launch() end
 end
 if G.quiet and not G.later then rest();redraw();reply();return end
 -- A drawing has a frame of its own: on top of a slice of fights it would be felt.
 if G.running and G.moved and since(G.drawn)>=400 then G.moved=nil;redraw();return end
 G.moved=true
 local work=G.work
 G.running=G.running or coroutine.create(function() analyse(work) end)
 G.deadline=clock()+(watched() and DeltaSimDB.budget or watched() and 5 or S.worth.gentle)
 local ok,why=coroutine.resume(G.running)
 if not ok then
  -- What is already measured stays readable. A new sheet or another place starts again.
  G.error=tostring(why);G.quiet=true;G.stop();redraw();reply();return
 end
 G.over=G.running~=nil and coroutine.status(G.running)=="dead" or nil
end
local function tick()
 local ok,why=pcall(turn)
 if not ok then G.error=tostring(why);G.preempt();rest() end
end
-- Called after each drawing of a page that shows goals. Costs little when the answers are current.
function G.wake()
 if G.awake or not wanted() and (#asking==0 or combat()) then return end
 if wanted() and G.quiet and not G.later and S.same(G.sign,signature()) then reply();return end
 G.awake,G.checked=true,nil;worker:SetScript("OnUpdate",tick)
end
-- fn runs once, out of combat, when the places are those of the character as it is. False at level 60,
-- where only the fights already done can answer.
function G.survey(fn)
 if S.live and not F.available() then return false end
 asking[#asking+1]=fn
 G.wake()
 return true
end
-- The quests of a place that reward a useful piece, those still to accept first.
function G.quests(p)
 local list,seen={},{}
 for _,row in ipairs(p.rows) do
  local src=row.where[p.key]
  if src[1]==5 and row.value and clear(row.value) then
   local name=S.names.quest(src[5],src[3])
   if not seen[name] then seen[name]=true;list[#list+1]={name=name,taken=G.accepted(src[5]),row=row} end
  end
 end
 table.sort(list,function(a,b) if a.taken~=b.taken then return b.taken end return a.name<b.name end)
 return list
end
-- Asks the client for the names of a place, before they are written in the chat. True when some are on
-- their way.
function G.naming(here)
 local waiting=false
 for _,p in ipairs(G.places) do
  if p.zone and here(p.zone) then
   for _,row in ipairs(p.pieces) do
    if not S.names.item(row.item.id) and C_Item and C_Item.RequestLoadItemDataByID then S.names.ask(row.item.id);waiting=true end
   end
   G.quests(p)
  end
 end
 return waiting
end
-- What is left to win in the place the player just entered, from finished answers only, then its quests.
function G.announce(here)
 if G.blocked then return end
 for _,p in ipairs(G.places) do
  if p.zone and here(p.zone) and p.best and not p.rough and #p.pieces>0 then
   local best=G.amount(p.best.value)
   local text=T(#p.pieces>1 and "goal.heres" or "goal.here",#p.pieces,S.names.of(p.best.item.id)..(best and " ("..best..")" or ""))
   if G.facts then
    -- Without a common number nothing is called the best: up to three names, those that fit now first.
    local names={}
    for pass=1,2 do for _,row in ipairs(p.pieces) do if (row.value.later or false)==(pass==2) then names[#names+1]=S.names.of(row.item.id) end end end
    local more=#names-3
    for j=#names,4,-1 do names[j]=nil end
    text=T(#p.pieces>1 and "goal.all" or "goal.here",#p.pieces,table.concat(names,", "))..(more>0 and " "..T(more>1 and "goal.mores" or "goal.more",more) or "")
   end
   local open,taken={},{}
   for _,q in ipairs(G.quests(p)) do local list=q.taken and taken or open;list[#list+1]=S.quote(q.name) end
   local quests={}
   if #open>0 then quests[1]=T(#open>1 and "goal.questsOpen" or "goal.questOpen",table.concat(open,", ")) end
   if #taken>0 then quests[#quests+1]=T(#taken>1 and "goal.questsTaken" or "goal.questTaken",table.concat(taken,", ")) end
   return text,quests[1] and table.concat(quests," ") or nil
  end
 end
end
-- What the player looks at: a place, a slot, or nothing in particular. Read before each drawing.
function G.watch(place,slot)
 same()
 local look=(place or slot) and {place=place,slot=slot} or nil
 if S.same(G.look or false,look or false) then return end
 G.look=look
 if not G.error and not G.blocked then G.quiet=nil end
 settle()
end
-- The piece chosen on that page. Read after each drawing.
function G.study(key,slot)
 local pick=G.pick
 if pick and pick.key==key and pick.slot==slot or not pick and not (key and slot) then return end
 G.pick=key and slot and {key=key,slot=slot} or nil
 if G.pick and studied(slot) then
  if not G.error and not G.blocked then G.quiet=nil end
  settle();G.wake()
 end
end
function G.progressed() if #G.places>0 then settle() end end
-- Numbers of one piece, explained: what changes on the sheet.
function G.explain(row,slot)
 local v=row.values[slot]
 if v and not v.facts and not v.details then
  local base=L.baseline()
  local ref=M.build(base,DeltaSimDB)
  local p=L.replacement(base,row.item,slot)
  v.details=p and I.explain(ref,p,base.gear[slot],row.item.id) or {}
 end
 return v
end

-- ---- the followed place, shown on screen by Tracker.lua
local function amount(v)
 if v.facts then return nil end
 return (S.deltaDisplay(v.delta,S.digits(v.delta)))
end
G.amount=amount
local function lines(p)
 local list={}
 for j=1,math.min(4,#p.pieces) do
  local row=p.pieces[j]
  local src=row.where[p.key]
  list[j]={id=row.item.id,suffix=row.item.suffix,text=row.item.name,where=src[3],kind=src[1],amount=amount(row.value),rough=not row.value.facts and open(row.value) or nil}
 end
 return list
end
function G.follow(key)
 local state=S.state
 if not state then return end
 local p=key and G.place(key)
 if not p or state.goal and state.goal.key==key then state.goal=nil
 else state.goal={key=key,name=G.name(p),lines=lines(p)} end
 show()
 -- The first followed place shows itself. Switched off since, the text on screen stays off.
 if S.tracker and state.goal and DeltaSimDB.tracker==nil then S.tracker.set(true) elseif S.tracker then S.tracker.draw() end
end
function G.following(key) local goal=S.state and S.state.goal;return goal and (not key or goal.key==key) and goal or nil end
-- New numbers replace the old ones. A piece found since stays on the list, checked off.
function G.refreshGoal()
 local goal=G.following()
 local p=goal and G.ready and not G.blocked and G.place(goal.key)
 if not p or p.rough then return end
 local mine,kept,new=G.owned(),{},lines(p)
 for _,line in ipairs(goal.lines) do if mine[line.id] then kept[#kept+1]=line end end
 for _,line in ipairs(new) do if #kept<5 then kept[#kept+1]=line end end
 if not S.same(goal.lines,kept) then goal.lines=kept;if S.tracker then S.tracker.draw() end end
end
function G.tracked()
 local goal=G.following()
 if not goal or not S.live then return end
 local mine,list,left=G.owned(),{},0
 for _,line in ipairs(goal.lines or {}) do
  local done=mine[line.id] or nil
  if not done then left=left+1 end
  list[#list+1]={text=line.suffix and S.names.suffixed(line.id,line.suffix) or S.names.item(line.id) or line.text,where=line.where and I.who({line.kind or 0,0,line.where}),amount=line.amount,tone=line.rough and "same" or "up",done=done}
 end
 return {place=goal.name,note=left==0 and T("goal.reached") or nil,lines=list}
end
local events=CreateFrame("Frame")
for _,event in ipairs({"QUEST_TURNED_IN","PLAYER_LOGOUT","PLAYER_REGEN_ENABLED"}) do pcall(events.RegisterEvent,events,event) end
events:SetScript("OnEvent",function(_,event)
 if event=="PLAYER_LOGOUT" then G.save()
 elseif event=="PLAYER_REGEN_ENABLED" then if #asking>0 then G.wake() end
 else G.turned=(G.turned or 0)+1 end
end)
