-- Where to find better, from the easiest place to the hardest. A piece is compared to the worn one
-- exactly like loot: same profiles, same paired fights at level 60, its statistics alone below, or its points and
-- its statistics for a class without an engine. facts: no number answers. low: level 60 is still to come.
-- The work runs while the window is open, out of combat, after every other calculation.
local S,M,db,D=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimSources
local L,I,P,W,F,K,T=S.loot,S.insights,S.planner,S.path,S.facts,S.kills,S.text
local G={places={},rows={},shown={},hidden=0,done=0,total=0,limit=9,firm=60}
S.goals=G
local worker=CreateFrame("Frame")
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function clock() return debugprofilestop and debugprofilestop() or GetTime()*1000 end
local function plain(v) return not (issecretvalue and issecretvalue(v)) end

-- ---- places. The quests of an instance and the wings of a raid belong to it.
local alias={[1417]=1477,[133]=721,[1717]=491,[1517]=1337,[978]=1176,[1216]=16554,[3217]=2557,[19]=1977,[16587]=16597,[16590]=16597,[16805]=16597}
function G.zone(z) return alias[z] or z end
-- What it takes: 1 alone, 2 five players or a craftsman, 3 a raid or weeks of honor and reputation.
local tiers={shop=1,quests=1,world=2,craft=2,honor=3}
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
-- The item level in the middle of what an instance drops: the harder it is, the higher it stands.
local medians={}
local function measureZones(phase,pause)
 local all={}
 for id,i in pairs(db.items) do
  if i.ilvl and P.fitsPhase(i,phase) then
   for _,src in ipairs(D.items[id] or {}) do
    if src[1]<=2 then local z=G.zone(src[2]);all[z]=all[z] or {};table.insert(all[z],i.ilvl) end
   end
  end
  pause()
 end
 medians={}
 for z,list in pairs(all) do table.sort(list);medians[z]=list[math.ceil(#list/2)] end
end
-- The Stockade is inside Stormwind, Ragefire Chasm inside Orgrimmar: nowhere to go for the other side.
local inside={[717]=1,[2437]=2}
-- The place a source belongs to. Nil when there is nowhere to go, or not for this character.
local function whither(src,i)
 local kind,zone=src[1],G.zone(src[2])
 if inside[zone] and W.faction() and W.faction()~=inside[zone] then return nil end
 if kind<=2 or kind==5 and D.kind[zone] then
  -- Dungeons of the first levels have nothing left to teach at level 60.
  return medians[zone] and (G.low or medians[zone]>=50) and zone or nil
 end
 if kind==3 then return zone~=0 and "world" or nil end
 -- The goggles and trinkets of engineers only work for engineers, whatever their binding.
 if kind==4 then return (not src[5] and (src[3]~="Ingénierie" or i.kind==14) or practises(skills[src[3]])) and "craft" or nil end
 if kind==5 then
  -- At level 60 a reward above dungeon loot ends a raid: Onyxia's head, not an errand.
  if slow[zone] or not G.low and i.ilvl>63 then return "honor" end
  return (not trades[zone] or practises(trades[zone])) and "quests" or nil
 end
 if kind==6 then return W.shop(src[3]) and "shop" or "honor" end
 return (kind==7 or kind==8) and "honor" or nil
end
-- Below level 60, raids, honor and reputation wait: they are for later, and ranks are not read.
local function placeOf(src,i)
 local key=whither(src,i)
 return not (G.low and (key=="honor" or D.kind[key]==2)) and key or nil
end
-- The first way this character has to get a piece: its source and its place. free leaves raids out,
-- ranks lets honor, reputations and tokens in.
function G.from(id,free,ranks)
 local i,side=db.items[id],W.faction()
 for _,src in ipairs(i and D.items[id] or {}) do
  local key=(src[4]==0 or not side or src[4]==side) and placeOf(src,i)
  -- The head of a dragon is turned in to a quest giver, and still ends a raid.
  local raid=D.kind[key]==2 or key=="honor" and src[1]==5 and not slow[G.zone(src[2])]
  if key and not (src[1]==5 and G.finished(src[5])) and not (free and raid) and (ranks or raid or key~="honor") then return src,key end
 end
end
-- From 0 to 1, for the order of the places and for the charts.
local function effort(p)
 if p.kind=="raid" then return math.max(.88,math.min(1,.9+(p.level-66)/60)) end
 if p.kind~="dungeon" then return ({shop=.04,quests=.09,world=.34,craft=.52,honor=.85})[p.kind] end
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
 if G.facts then return 6 end
 if fam==13 or fam==18 and class=="PALADIN" then return 99 end
 return fam==16 and (other and n.other or n.weapon) or fam==17 and n.offhand or fam==11 and n.ring or fam==18 and class=="HUNTER" and n.weapon or n.armor
end
function G.owned()
 local mine={}
 for _,list in ipairs({L.bags,L.bank}) do for _,v in ipairs(list) do mine[v.id]=true end end
 for _,id in pairs(S.live.gear) do mine[id]=true end
 return mine
end
local function candidate(work,id,i,worn)
 local item=L.parse("item:"..id)
 if not item then return false end
 local row={key=item.key,item=item,where={},values={},fam=family(item.slots[1]),order=i.ilvl}
 if worn then
  row.order=P.priority(item,work.ref.sets,item.slots[1])
  local least=math.huge
  for _,slot in ipairs(item.slots) do least=math.min(least,worn[slot]) end
  -- Far below the worn piece on every number: no fight would turn that around.
  if row.fam~=13 and row.order<least*.97 then return false end
 end
 return row
end
local function collect(work,pause)
 local base,phase=work.base,P.defaultPhase()
 measureZones(phase,pause)
 local side,mine,level=W.faction(),G.owned(),S.live.level
 local worn
 if not G.facts then
  worn={}
  for _,slot in ipairs(M.slots) do
   local id=base.gear[slot]
   worn[slot]=db.items[id] and P.priority({id=id,info=db.items[id],suffix=base.suffix[slot]},work.ref.sets,slot) or 0
  end
 end
 local hand=(db.items[base.gear[16]] or {}).wt
 local pools={}
 for id,i in pairs(db.items) do
  -- A random suffix is not known before the piece drops, so it cannot be promised here.
  if i.kind and i.ilvl and not i.suffix and not mine[id] and P.fitsPhase(i,phase) and (not side or not i.faction or i.faction==side)
     and (not G.low or (W.reach(id) or 99)<=level+W.ahead) and (G.low or not i.leveling) then
   local row
   for _,src in ipairs(D.items[id] or {}) do
    local key=(src[4]==0 or not side or src[4]==side) and placeOf(src,i)
    if key and not (src[1]==5 and G.finished(src[5])) then
     if row==nil then row=candidate(work,id,i,worn) end
     if row then
      if not row.where[key] then
       -- A weapon of another type can cost the fighting style: it never takes the place of the others.
       local other=row.fam==16 and i.wt~=hand
       local name=key.."/"..row.fam..(other and "/other" or "")
       local pool=pools[name] or {key=key,fam=row.fam,other=other}
       pools[name]=pool;pool[#pool+1]=row
      end
      if not row.where[key] or src[1]==5 and G.accepted(src[5]) then row.where[key]=src end
     end
    end
   end
  end
  pause()
 end
 local places,rows,list={},{},{}
 for _,pool in pairs(pools) do
  table.sort(pool,function(a,b) if a.order~=b.order then return a.order>b.order end return a.item.id<b.item.id end)
  local p=places[pool.key] or newPlace(pool.key)
  places[pool.key]=p
  for j=1,math.min(#pool,allowance(pool.fam,pool.other)) do
   local row=pool[j]
   p.rows[#p.rows+1]=row
   if not row.rank then rows[#rows+1]=row end
   row.rank=math.min(row.rank or j,j)
  end
 end
 for _,p in pairs(places) do
  table.sort(p.rows,function(a,b) if a.rank~=b.rank then return a.rank<b.rank end return a.item.id<b.item.id end)
  list[#list+1]=p
 end
 table.sort(list,easier)
 return list,rows
end

-- ---- answers. A value is {slot,n,delta,margin,base,dps,note} or, from the statistics alone,
-- {slot,facts,gap,reach,later}. old marks a number measured with other equipment: it only ranks.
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
-- A number that more fights will still move.
local function open(v) return not v.facts and v.margin~=nil and (v.old or v.n<G.firm or doubtful(v)) end
G.clear,G.rough=clear,open
-- near is a small push, below level 60, for the quest of the journal and for the zone the player is in.
local function weight(v) return (v.facts and v.gap+(v.near or 0)+(v.slot==16 and 100 or 0)-(v.later and 1000 or 0) or v.delta)-(check(v) and 1e6 or 0) end
local function best(row)
 row.value=nil
 for _,slot in ipairs(row.item.slots) do
  local v=row.values[slot]
  if v and (not row.value or weight(v)>weight(row.value)) then row.value=v end
 end
end
local function above(a,b)
 local x,y=weight(a.value),weight(b.value)
 if x~=y then return x>y end
 return a.item.id<b.item.id
end
-- One piece for each slot of a place: a clear gain, or a promising one that is still being measured.
local function summarize()
 G.at=standing()
 for _,p in ipairs(G.places) do
  local by={}
  p.left=0
  for _,row in ipairs(p.rows) do
   local v=row.value
   if v and (clear(v) or open(v) and v.delta>0) then
    local fam=family(v.slot)
    if not by[fam] or above(row,by[fam]) then by[fam]=row end
   elseif not v and not row.failed then p.left=p.left+1 end
  end
  p.pieces={}
  for _,row in pairs(by) do p.pieces[#p.pieces+1]=row end
  table.sort(p.pieces,above)
  p.best=p.pieces[1]
  p.reach=reachable(p,G.at)
  p.seen=p.zone and K.zone(p.zone) or nil
  if G.facts then
   -- Pieces that already fit count, the others only announce the place.
   p.gain=0
   for _,row in ipairs(p.pieces) do if not row.value.later then p.gain=p.gain+1 end end
  else p.gain=p.best and p.best.value.delta or 0 end
  -- The number of the place is settled once its best piece is.
  p.rough=p.left>0 or p.best and open(p.best.value) or false
 end
end
-- The easiest place within reach that gives most of what the best one gives. Somebody who never
-- killed a dungeon boss, in the equipment of such a player, starts with quests: their reward is
-- certain. Rare monsters and craftsmen stay on the map without being the advice: nobody can plan
-- the first ones, and the price of the second is not known.
local planned={quests=true,shop=true,dungeon=true,raid=true}
local function choose()
 G.recommended=nil
 local top,quests=0,nil
 for _,p in ipairs(G.places) do
  if p.reach and p.gain>0 and planned[p.kind] then
   if p.kind=="quests" then quests=p end
   top=math.max(top,p.gain)
  end
 end
 if top<=0 then return end
 local beginner=not G.low and G.at.dungeon==0 and G.at.raid==0 and G.at.worn<57
 if quests and (beginner or quests.gain>=.5*top) then G.recommended=quests.key;return end
 for _,p in ipairs(G.places) do
  if p.reach and planned[p.kind] and p.gain>=.75*top then G.recommended=p.key;return end
 end
end
-- At most nine places on the map, like the stages of a journey: the recommended and the followed
-- one, five places within reach, the dungeons that come next, then one raid on the horizon.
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
 for _,p in ipairs(G.places) do
  if p.best then total=total+1;if p.reach then top=math.max(top,p.gain) end end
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
 G.hidden=total-#list
 table.sort(list,easier)
 G.shown=list
end
local function settle()
 summarize()
 if G.ready then choose() end
 show()
 G.refreshGoal()
end
G.settle=settle
-- What can replace the piece of one slot: the best of each place, easiest first.
function G.list(slot)
 local list,seen={},{}
 for _,p in ipairs(G.places) do
  local top
  for _,row in ipairs(p.rows) do
   local v=row.values[slot]
   if v and not seen[row.key] and (clear(v) or check(v) or open(v) and v.delta>0) and (not top or weight(v)>weight(top.value)) then
    top={row=row,value=v,place=p,src=row.where[p.key]}
   end
  end
  if top then seen[top.row.key]=true;list[#list+1]=top end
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
-- The place of the character with the most to gain from what is within reach. Below level 60 the
-- numbers do not add up: the piece that lags the most behind the level, a weapon before the rest, and
-- only toward places that can be planned: nobody hunts a rare monster for a level 5 dagger.
function G.weakest()
 if G.blocked or #G.places==0 or not (G.ready or G.facts) then return end
 local best
 for _,slot in ipairs(M.slots) do
  local id=S.live.gear[slot]
  for _,one in ipairs(G.list(slot)) do
   if one.place.reach and clear(one.value) and (G.facts and not one.value.later and planned[one.place.kind] or not G.facts and not open(one.value)) then
    local worth=one.value.delta
    if G.facts then worth=S.live.level+5-((db.items[id] or {}).ilvl or 0)+(slot==16 and 4 or 0) end
    if not best or worth>best.worth then best={slot=slot,worth=worth,delta=one.value.delta,place=one.place,row=one.row} end
   end
  end
 end
 return best
end

-- ---- fights. A short pass finds the best piece of each place, a long one gives its number.
local function run(jobs,n)
 -- Between two series only: a tooltip can take the engine without breaking a fight.
 while S.auto.focused() do G.yielded=true;coroutine.yield() end
 G.yielded,G.holding=nil,true
 -- The few fights that choose the best piece of a place flatter it: its number comes from others.
 local fresh=n>=G.firm
 local advance=S.makeSeries(jobs,n,fresh and G.firm or nil,nil,fresh,fresh)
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
local function measure(work,row,n,slots)
 local jobs,index={work.ref},{}
 for _,slot in ipairs(slots) do
  local p=L.replacement(work.base,row.item,slot)
  if p then jobs[#jobs+1]=p;index[slot]=#jobs else row.values[slot]=nil;row.refused=row.refused or {};row.refused[slot]=true end
 end
 if #jobs>1 then
  local res=run(jobs,n)
  for slot,j in pairs(index) do
   local delta,margin=L.itemDiff(res[1].samples,res[j].samples,n,#jobs==3)
   local note,floor=L.limits(work.ref,jobs[j],row.item.id,work.base.gear[slot])
   row.values[slot]={slot=slot,n=n,delta=delta,margin=margin,base=res[1].dps,dps=res[j].dps,note=note,floor=floor,causes=L.causes(res[1],res[j])}
  end
 end
 best(row)
 if #jobs==3 and (row.fam==11 or row.fam==13) then work.weak[row.fam]=row.value.slot end
 row.failed=not row.value or nil
 work.memory.values[row.key]=row.values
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
  local res=run({work.ref,built},G.firm)
  local delta,margin=S.pairedDiff(res[1].samples,res[2].samples,G.firm)
  value={n=G.firm,delta=delta,margin=margin,base=res[1].dps,count=count,left=left}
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
  local res=run({work.ref,built},G.firm)
  local delta,margin=S.pairedDiff(res[1].samples,res[2].samples,G.firm)
  value={n=G.firm,delta=delta,margin=margin,base=res[1].dps,dps=res[2].dps}
 end
 work.memory.bundles=work.memory.bundles or {}
 work.memory.bundles[aimKey(t)]=value
end
-- Both sides share their luck (docs/MOTEUR.md): six fights choose a piece as well as twenty-four did before.
-- Short fights differ more from one to the next, they get up to twelve.
local function quick() return math.max(6,math.min(12,math.floor(270/math.max(10,DeltaSimDB.duration)+.5))) end
-- Slots tried in the first pass. Once one ring shows which finger holds the weaker one, only that one.
local function tried(work,row)
 local weak=work.weak[row.fam]
 return weak and not (row.refused and row.refused[weak]) and {weak} or row.item.slots
end
-- More fights for a leader: its number first, then the doubt that is left.
local function firmer(v) return open(v) and ((v.old or v.n<G.firm) and G.firm or 200) or nil end
-- What to do next. The question of the player goes first.
local function todo(work)
 local look=G.look
 if look then
  for _,p in ipairs(G.places) do
   for _,row in ipairs(p.rows) do
    if look.place==p.key and not row.value and not row.failed then return row,quick(),tried(work,row) end
    if look.slot and not row.values[look.slot] and not (row.refused and row.refused[look.slot]) then
     for _,slot in ipairs(row.item.slots) do if slot==look.slot then return row,quick(),{slot} end end
    end
   end
  end
  local p=look.place and G.place(look.place)
  local rows=p and p.pieces or {}
  if look.slot then rows={};for _,one in ipairs(G.list(look.slot)) do rows[#rows+1]=one.row end end
  for _,row in ipairs(rows) do
   local n=firmer(look.slot and row.values[look.slot] or row.value)
   if n then return row,n,row.item.slots end
  end
 end
 for _,near in ipairs({true,false}) do
  local choice
  for _,p in ipairs(G.places) do
   if p.reach==near then
    for _,row in ipairs(p.rows) do
     if not row.value and not row.failed and (not choice or row.rank<choice.rank) then choice=row end
    end
   end
  end
  if choice then return choice,quick(),tried(work,choice) end
  for _,p in ipairs(G.places) do
   local n=p.reach==near and p.best and firmer(p.best.value)
   if n then return p.best,n,p.best.item.slots end
  end
  if near then
   -- A leader that lost its lead can change the advice: read it again each time.
   G.ready=true;choose()
   local p=G.recommended and G.place(G.recommended)
   for _,row in ipairs(p and p.pieces or {}) do
    local n=firmer(row.value)
    if n then return row,n,row.item.slots end
   end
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
    if base then values[key][slot]={slot=slot,n=v[1],delta=v[2],margin=v[3],base=base,dps=base+v[2],note=v[4],old=v[5],floor=v[6]} end
   end
  end
  memories[#memories+1]={context=saved.context,values=values,bundles=type(saved.bundles)=="table" and saved.bundles or nil}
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
   for slot,v in pairs(list) do bases[v.n]=bases[v.n] or v.base;copy[slot]={v.n,v.delta,v.margin,v.note,v.old,v.floor} end
   values[key]=copy;count=count+1
  end
 end
 S.state.goals={context=M.copy(m.context),values=values,bases=bases,bundles=m.bundles and M.copy(m.bundles)}
end

-- ---- the search itself, spread over frames
-- Another addon can set this clock back (debugprofilestart): the time gone by has no sign.
local function since(t) return math.abs(clock()-(t or 0)) end
local function redraw()
 G.drawn=clock();settle()
 if S.essential and S.essential.watching() then S.Draw() end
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
 if G.facts then
  local before=F.total(work.base)
  -- The off hand needs proof of Dual Wield: the client says so, or a weapon is already there.
  local off=db.items[work.base.gear[17]]
  local two=F.dual() or off and off.low and true or false
  local here=G.sign and G.sign.zone
  for _,row in ipairs(rows) do
   local i,reach=row.item.info,W.reach(row.item.id)
   local src=row.where.quests
   local near=src and (G.accepted(src[5]) and 6 or here and src[2]==here and 3) or nil
   for _,slot in ipairs(row.item.slots) do
    local gap=i.ilvl-((db.items[work.base.gear[slot]] or {}).ilvl or 0)
    if (slot~=17 or two or not i.low) and gap>0 then
     local r=F.row(work.base,before,row.item,slot)
     local doubt=not r.error and S.roles.now and S.roles.check(r) or nil
     if not r.error and (doubt or W.useful(r,slot)) then row.values[slot]={slot=slot,facts=r,gap=gap,check=doubt,reach=G.low and reach or nil,later=G.low and reach>S.live.level,near=near} end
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
    if one.delta then row.values[one.slot]={slot=one.slot,n=0,delta=one.delta,base=r.score,score=one.score,note=one.note,floor=one.floor} end
   end
   best(row);row.failed=not row.value or nil;pause(true)
  end
 end
 G.places,G.rows,G.total=places,rows,#rows
 G.collected=true
end
local function analyse(work)
 if not G.collected then prepare(work) end
 while true do
  summarize()
  local done=0
  for _,row in ipairs(G.rows) do if row.value or row.failed then done=done+1 end end
  G.done=done
  local row,n,slots
  if G.facts or S.ep then G.ready=true else row,n,slots=todo(work) end
  local place=gather(work)
  local target=aim()
  if place then bundle(work,place)
  elseif target and G.ready and (work.memory.bundles or {})[aimKey(target)]==nil then reckon(work,target)
  elseif not row then return
  else measure(work,row,n,slots) end
  if clock()>=G.deadline then coroutine.yield() end
 end
end
-- The search starts alone with the window. Switched off, it waits for a click. Below level 60, or
-- without an engine, it takes no time and never waits.
local function allowed() return DeltaSimDB.goalsAuto~=false or G.asked or F.available() or not S.engine end
function G.waiting() return not allowed() end
function G.ask() G.asked=true;G.quiet=nil;G.wake() end
-- Below level 60 the places are known in a few frames, without a fight: the card of a level and the
-- entrance of a dungeon ask for them while the window is closed.
local asking={}
local function wanted()
 if not S.live or not S.sheet or S.stale or combat() then return false end
 return #asking>0 and F.available() or S.frame and S.frame:IsShown() and S.essential and S.essential.watching() and allowed()
end
local function reply()
 local list=asking
 asking={}
 for _,fn in ipairs(list) do fn() end
end
local function signature()
 local bags=0
 for id in pairs(G.owned()) do bags=bags+id*7919%104729 end
 -- Below level 60 the zone counts: the quests of this very place come first.
 local zone
 if F.available() then local _;_,zone=S.biomes.here() end
 return {zone=zone,context=S.auto.inputs(),bags=bags,phase=P.defaultPhase(),dual=F.dual(),turned=G.turned}
end
-- Every piece worth comparing has its number, for the sheet and the fight of right now.
function G.settled()
 return G.quiet and not G.blocked and not G.error and not G.facts and not S.ep and G.sign~=nil and S.same(G.sign,signature()) or false
end
local function launch()
 local base=L.baseline()
 G.facts,G.low=F.available() or nil,F.low() or nil
 local ref=not G.facts and M.build(base,DeltaSimDB) or nil
 G.blocked=not G.facts and (S.live.level~=60 and T("reason.level") or base.needsTalents and not next(base.talents) and T("reason.talents") or ref.error) or nil
 if not G.facts and not S.ep and not G.blocked and not S.seed and not (S.state and S.state.goals) then S.seed=math.floor(time()%100000)+1 end
 G.work={base=base,ref=ref,weak={},memory=(G.facts or S.ep or G.blocked) and {values={}} or memory(S.auto.inputs())}
 G.sign=signature()
 G.error,G.collected,G.ready,G.quiet=nil,nil,nil,nil
 if G.blocked then G.places,G.rows,G.shown,G.recommended,G.quiet={},{},{},nil,true end
end
local function rest() G.awake=nil;worker:SetScript("OnUpdate",nil) end
-- A calculation asked by the player takes the engine: the series in progress is thrown away and
-- the search goes on afterwards from what is finished.
function G.preempt() G.running,G.holding,G.yielded=nil,nil,nil end
function G.stop() G.preempt();rest() end
local function tick()
 if #asking>0 and not combat() and (not S.live or S.stale) then
  if not S.read() then asking={};G.stop() end
  return
 end
 -- Asked before the character was read, and it turns out to be of level 60.
 if #asking>0 and not F.available() then reply() end
 if not wanted() then G.stop();return end
 -- A series in progress goes to its end. Between two, everything else comes first.
 if S.busy or S.planner.running or not G.holding and not (G.running and G.yielded) and not S.auto.idle() then return end
 if G.yielded and S.auto.focused() then return end
 -- Reading every condition costs more than a frame should spend: twice a second is enough, and at
 -- once when the sheet or the fight just changed, even in the middle of a series.
 if not G.checked or not G.holding and since(G.checked)>=500 then
  G.checked=clock()
  if not S.same(G.sign,signature()) then G.preempt();launch() end
 end
 if G.quiet then rest();redraw();reply();return end
 -- A drawing has a frame of its own: on top of a slice of fights it would be felt.
 if G.running and G.moved and since(G.drawn)>=400 then G.moved=nil;redraw();return end
 G.moved=true
 local work=G.work
 G.running=G.running or coroutine.create(function() analyse(work) end)
 G.deadline=clock()+(DeltaSimDB.budget or 5)
 local ok,why=coroutine.resume(G.running)
 if not ok then
  -- What is already measured stays readable. A new sheet or another place starts again.
  G.error=tostring(why);G.quiet=true;G.stop();redraw();reply();return
 end
 if G.running and coroutine.status(G.running)=="dead" then G.quiet,G.asked=true,nil;G.stop();redraw();reply() end
end
-- Called after each drawing of a page that shows goals. Costs little when the answers are current.
function G.wake()
 if G.awake or not wanted() and (#asking==0 or combat()) then return end
 if wanted() and G.quiet and S.same(G.sign,signature()) then reply();return end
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
-- What the player looks at: a place, a slot, or nothing in particular.
function G.watch(place,slot)
 local look=(place or slot) and {place=place,slot=slot} or nil
 if S.same(G.look or false,look or false) then return end
 G.look=look
 if not G.error and not G.blocked then G.quiet=nil end
 settle()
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
 return S.comma((S.deltaDisplay(v.delta,math.abs(v.delta)<9.95 and 1 or 0)))
end
G.amount=amount
local function lines(p)
 local list={}
 for j=1,math.min(4,#p.pieces) do
  local row=p.pieces[j]
  local src=row.where[p.key]
  list[j]={id=row.item.id,text=row.item.name,where=src[3],kind=src[1],amount=amount(row.value),rough=not row.value.facts and open(row.value) or nil}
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
  list[#list+1]={text=S.names.item(line.id) or line.text,where=line.where and I.who({line.kind or 0,0,line.where}),amount=line.amount,tone=line.rough and "same" or "up",done=done}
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
