-- What the character can do now with what it already has: the poisons in another order, the two weapons in the other
-- hands, the pieces that wait for an enchant, a talent point to place, and below level 60 what to put on a bare weapon.
-- The first three fight, like a piece of the bags:
-- the worn equipment against the same one with this change. Worth.lua plays these fights last, when the total, the bags
-- and the goals are known. A gain is told once it is beyond its margin, never before.
local S,M,L=DeltaSim,DeltaSimProfiles,DeltaSim.loot
local db=DeltaSimCatalog
local K={first=24,firm=200,least=.5}
S.tips=K

-- ---- the changes that fight. Each one is {key, family, apply, base}; the best of a family is its answer. base prepares
-- the other side when it is not the sheet: a sheet supposes the poisons of a raid, the blades of the game carry others.
local function swapped(b)
 for _,field in ipairs({"gear","ench","suffix"}) do b[field][16],b[field][17]=b[field][17],b[field][16] end
 -- The poison and the stone belong to the hand: both can be put again.
 M.hold(b,16);M.hold(b,17)
end
local function light(id) local i=db.items[id];return i and i.low and i.wt~=nil end
local function word(p) return p and p.kind..p.rank or "none" end
-- The poisons on the blades right now. Nil when neither has any: they last half an hour, nobody needs to hear it in town.
local function coated() local p=S.live.poisons;return p and (p.mh or p.oh) and p or nil end
local function hands(b,list)
 local m,o=b.gear[16],b.gear[17]
 if not (light(m) and light(o)) then return end
 -- A blade that belongs to one hand stays there.
 if m~=o or b.ench[16]~=b.ench[17] or b.suffix[16]~=b.suffix[17] then
  if M.fits(db.items[o],16) and M.fits(db.items[m],17) then list[1]={key="hands",family="hands",apply=swapped} end
 end
 local on=S.class.key=="ROGUE" and coated()
 if on then
  -- The ranks that this character has: those on its blades, or the ones a trainer gives at level 60.
  local top={DP=4,IP=6}
  for _,hand in ipairs({"mh","oh"}) do local p=on[hand];if p and top[p.kind] then top[p.kind]=math.max(top[p.kind],p.rank) end end
  local function wear(x,y) return function(z) z.poisons.mh,z.poisons.oh=x and M.copy(x),y and M.copy(y) end end
  for _,q in ipairs({{"DP","IP"},{"IP","DP"},{"DP","DP"},{"IP","IP"}}) do
   local x,y={kind=q[1],rank=top[q[1]]},{kind=q[2],rank=top[q[2]]}
   if word(x)~=word(on.mh) or word(y)~=word(on.oh) then
    list[#list+1]={key=table.concat({"poison",word(on.mh),word(on.oh),word(x),word(y)}," "),family="poison",pair={x,y},apply=wear(x,y),base=wear(on.mh,on.oh)}
   end
  end
 end
end
-- The pieces of the player that could take an enchant and have none.
local naked
local function bare(b)
 if naked and naked.version==S.version and naked.live==b then return naked end
 local list={version=S.version,live=b}
 naked=list
 for _,slot in ipairs(M.slots) do
  local i=db.items[b.gear[slot]]
  if i and not b.ench[slot] and S.workshop.rooms.pieces.fits(b,slot,"enchant") then list[#list+1]=slot end
 end
 return list
end
-- Each bare piece is a family: the enchants that the workshop lists for the whole character.
local function questions(b)
 local list={}
 hands(b,list)
 for _,slot in ipairs(bare(S.live)) do
  for _,row in ipairs(S.workshop.rooms.pieces.charms(b,slot)) do
   list[#list+1]={key="charm "..slot.." "..row.enchant.id,family="charm"..slot,slot=slot,enchant=row.enchant,apply=row.apply}
  end
 end
 return list
end
-- one: what Worth.lua holds for the worn equipment, {profile, play, seed, acc, value}. Its answers stay with it, and
-- they are saved with its total: one.tips={[key]={n,delta,margin,base,dps,causes}}.
local function jobs(one)
 local p=coated()
 local sign=(p and word(p.mh)..word(p.oh) or "").." "..table.concat(bare(S.live)," ")
 if one.jobs and one.jobs.sign==sign then return one.jobs end
 local b=L.baseline()
 if not S.live.unreadable and next(S.live.talents) then b.talents=M.copy(S.live.talents) end
 one.jobs,one.tips=questions(b),one.tips or {}
 one.jobs.sign,one.jobs.sheet=sign,b
 return one.jobs
end
-- The two sides of a question, built when its turn comes: forty outfits at once would be felt. Both blades as they are: one
-- side for all the pairs of poisons. Nil for a question that has no answer: an effect that nobody counts would make one side
-- look better than the other.
local function built(one,q)
 if q.play or q.out then return q.play end
 local list=one.jobs
 local z=M.copy(list.sheet);q.apply(z)
 local profile,ref=M.build(z,DeltaSimDB),one.profile
 if q.base then
  if not list.other then local y=M.copy(list.sheet);q.base(y);list.other={play=M.build(y,DeltaSimDB),acc={}} end
  q.ref=list.other;ref=q.ref.play
  if S.same(ref,one.profile) then q.ref=nil;ref=one.profile end
 end
 if profile.error or ref.error or L.limits(ref,profile) then q.out=true;return end
 q.play,q.acc=profile,{}
 return profile
end
local function leaders(one)
 local best={}
 for _,q in ipairs(jobs(one)) do
  local v=one.tips[q.key]
  if v and (not best[q.family] or v.delta>one.tips[best[q.family].key].delta) then best[q.family]=q end
 end
 return best
end
-- A gain that can be told.
local function proven(v) return v and v.n>=60 and v.delta>v.margin and v.delta>=K.least end
-- The best enchant of every bare piece, all of them at once: their gains do not add up.
local function together(one,best)
 local list={}
 for _,slot in ipairs(bare(S.live)) do
  local q=best["charm"..slot]
  if q and proven(one.tips[q.key]) then list[#list+1]=q end
 end
 if #list<2 then return list[1] end
 local key="charms"
 for _,q in ipairs(list) do key=key.." "..q.slot.."/"..q.enchant.id end
 local all=one.jobs.all
 if not all or all.key~=key then
  all={key=key,family="charms",apply=function(z) for _,q in ipairs(list) do q.apply(z) end end}
  one.jobs.all=all
 end
 return all
end
-- The next change to play, and up to how many fights: a first look at each, a second one at those that could be the best of
-- their family, then the best one as long as it could be a gain. The enchants together come last. Nil when everything is said.
function K.next(one)
 if S.ep or not S.engine or DeltaSimDB.goalsAuto==false then return end
 local list=jobs(one)
 local tips=one.tips
 for _,q in ipairs(list) do if not tips[q.key] and built(one,q) then return q,K.first end end
 local best=leaders(one)
 local function open(q,n) local v=tips[q.key];return v and v.n<n and v.delta+v.margin>K.least and built(one,q) end
 for _,q in ipairs(list) do
  local v=tips[q.key]
  local top=v and tips[best[q.family].key]
  if v and v.delta+v.margin>=top.delta-top.margin and open(q,60) then return q,60 end
 end
 for _,q in ipairs(list) do if best[q.family]==q and open(q,K.firm) then return q,K.firm end end
 local all=together(one,best)
 if all and not tips[all.key] and built(one,all) then return all,K.first end
 for _,n in ipairs({60,K.firm}) do if all and open(all,n) then return all,n end end
end
-- Six fights more for this question, both sides with the same luck. The second value is how many it has then.
function K.series(one,q,upto)
 local ref=q.ref or one
 if ref.seed~=S.seed then ref.seed,ref.acc=S.seed,{} end
 if q.seed~=S.seed then q.seed,q.acc=S.seed,{} end
 upto=math.min(upto,(q.acc.n or 0)+6)
 return S.makeSeries({ref.play,q.play},upto,nil,nil,nil,nil,{ref.acc,q.acc}),upto
end
function K.learn(one,q,base,other,n)
 if n~=K.first and n~=60 and n<K.firm then return false end
 -- The number of the last session stays until there is a better one.
 if one.tips[q.key] and one.tips[q.key].n>n then return false end
 local delta,margin=S.pairedDiff(base.samples,other.samples,math.min(#base.samples,#other.samples))
 -- What a first look says of its causes is never read: fifty enchants would fill the saved file with it.
 one.tips[q.key]={n=n,delta=delta,margin=margin,base=base.dps,dps=other.dps,causes=n>=60 and L.causes(base,other) or nil}
 return true
end

-- What each bare piece lacks: {slot, id, enchant, delta, sure}. Without its fights yet, a place waits. One that nothing improves
-- leaves the list: its enchant would change no damage.
local function lacking(one,best)
 local out={}
 local fights=one and DeltaSimDB.goalsAuto~=false and jobs(one) and true
 for _,slot in ipairs(bare(S.live)) do
  local c={slot=slot,id=S.live.gear[slot],wait=fights or nil}
  local family="charm"..slot
  local some
  if fights then
   c.wait=nil
   for _,q in ipairs(jobs(one)) do if q.family==family and not q.out then some=true;if not one.tips[q.key] then c.wait=true end end end
   local q=not c.wait and best[family]
   local v=q and one.tips[q.key]
   if v then
    some=v.delta+v.margin>K.least and v.delta>=.05
    c.enchant,c.delta,c.sure=q.enchant,v.delta,proven(v) or nil
   end
  end
  if some or not fights then out[#out+1]=c end
 end
 -- The biggest gain first: a short list tells what counts.
 local at={}
 for j,c in ipairs(out) do at[c]=j end
 table.sort(out,function(a,b)
  local x,y=a.delta or -1,b.delta or -1
  if x~=y then return x>y end
  return at[a]<at[b]
 end)
 return out
end
-- The places of these pieces, for the list of the workshop that keeps to them.
function K.bare()
 local out={}
 if not S.live or S.stale or not (S.engine or S.ep) then return out end
 local one=S.worth.record()
 for j,c in ipairs(lacking(one,one and one.tips and leaders(one) or {})) do out[j]=c.slot end
 table.sort(out)
 return out
end

-- ---- what the page of the equipment shows: at most one line for each family, and only what is sure.
-- A line with a number has a focus like the one of a piece: Verdict.lua reads it the same way.
local function answer(one,q)
 local v=one.tips[q.key]
 if not proven(v) then return end
 return {delta=v.delta,margin=v.margin,samples=v.n,base=v.base,unit=S.unit,method="fight",status="gain",direction="gain",
  percent=v.base and v.base>0 and v.delta/v.base*100 or nil,causes=v.causes,reasons={},warnings={}}
end
-- ---- what goes on a weapon for a while. Below level 60 an oil is often worth more than a new piece, and nothing else says
-- it. Weighed like a piece (Path.lua): the best of those that this level can use, on this weapon, for this role. Nothing
-- is told to a Hunter who shoots, whose arrows take none. One who strikes with Survival reads the stone alone: its damage
-- comes with every blow.
-- The Firestone or the Spellstone of a Warlock and the poisons of a Rogue have a place of their own beside the oil or the
-- stone (WeaponImbue and TempEnchant, sim/core/database.go): own asks for these, and each of the two is an answer. So has the
-- spell that a Shaman puts on his weapon (sim/shaman/weapon_imbues.go): a stone or an oil joins it.
local coats=DeltaSimCoats or {}
DeltaSimCoats=nil
for _,c in ipairs(coats) do M.coats[c.id]=c end
local without={HUNTER=1}
local function best(slot,level,own)
 local id,role,strikes=S.live.gear[slot],S.roles.now,S.path.strikes()
 if not light(id) or level>=(without[S.class.key] or 61) and not strikes then return end
 local i,W=db.items[id],S.path
 local w,one=W.weights()
 local top,most
 for _,c in ipairs(coats) do
  if c.level<=level and (c.by=="own")==(own or false) and (c.flat or not strikes) and M.stoneFits(i,c) then
   local v=0
   -- What it gives to the spells is given once: the other hand of who strikes takes a stone.
   if slot==16 then for word,n in pairs(c.stats) do if not role or role.count[word] then v=v+(w[word] or 0)*n end end end
   if c.flat and (not role or S.roles.blow(role,slot)) then v=v+(w[slot==17 and "oh" or "mh"] or 0)*c.flat/S.roles.pace(i) end
   if v>0 and (not top or v>=most) then top,most=c,v end
  end
 end
 -- Less than a fiftieth of what the weapon is worth is not worth the trip.
 return top and most/one>=math.max(1,.02*W.measure(id,S.live.suffix[slot],slot)) and top or nil
end
-- In full words, then in the short ones of a cell.
local function gains(c)
 local role,out,short=S.roles.now,{},{}
 if c.flat then out[1]=S.text("coat.flat",c.flat);short[1]=out[1] end
 for _,word in ipairs({"heal","sp","shadow","fire","crit","sc","cast","mp5"}) do
  local n=c.stats[word]
  -- An oil gives as much to every spell: who heals reads his word, the others theirs.
  if n and (not role or role.count[word]) and not (word=="sp" and out[1]) then
   local fact={key=word,delta=n}
   out[#out+1],short[#short+1]=S.facts.text(fact),S.facts.cell(fact).text
  end
 end
 return table.concat(out,", "),table.concat(short,"   ")
end
-- ---- the poisons of a Rogue, from the day of his trainer's quest. From level 30 the deadly one goes in the main hand, that
-- strikes most often, and the instant one in the other: first of the four pairs in the fights of level 60 that last as long as
-- a monster does (docs/VOLEUR-CHASSEUR-PALADIN.md).
local vials,QUEST={IP="InstantPoison",DP="DeadlyPoison"},20
-- The last rank that a level can use, the level it opens at and the damage it does.
function K.vial(kind,level)
 local r,n=DeltaSimData.ranks[vials[kind]],0
 while r and (r.lvl[n+1] or 99)<=level do n=n+1 end
 if n>0 then return {kind=kind,rank=n,level=r.lvl[n],hurt=r.e[1][n]} end
end
-- What each one does, at the ranks of this level.
function K.vials(level)
 local ip,dp=K.vial("IP",level),K.vial("DP",level)
 return S.text(dp and "poison.lowBoth" or "poison.low",ip.hurt,dp and dp.hurt)
end
local function vial(p,both,hand)
 local one=S.describe.poison(p)
 local info=db.consumes[one.id]
 return {id=one.id,name=one.name,icon=info and info.icon,gain=S.text("coat."..p.kind,p.hurt),by="rogue",level=p.level,both=both,hand=hand,poison=true,vial=p}
end
-- reached: the level of the card, that tells the rank that opened last. The first one comes with the quest, that has its own
-- line (Companion.lua). main, other: what each blade carries already.
local function brew(level,reached,main,other)
 if level<QUEST then return end
 local m,o=light(S.live.gear[16]),light(S.live.gear[17])
 local ip,dp=K.vial("IP",level),K.vial("DP",level)
 if reached then
  local new=dp and dp.level>ip.level and dp or ip
  return (m or o) and new.level>QUEST and vial(new) or nil
 end
 m,o=m and not main,o and not other
 if m and o and dp then
  local c=vial(dp)
  c.name,c.gain,c.pair=S.text("coat.poisons"),S.text("tips.hands"),{dp,ip}
  return c
 end
 if not m and not o then return end
 -- One blade alone waits for its own. In the left hand the deadly one serves when the right hand has the instant one.
 local right=(S.live.poisons or {}).mh
 return vial(dp and (m or right and right.kind=="IP") and dp or ip,m and o,m and 16 or 17)
end
-- {id, name, icon, gain, short, by, level, both}: what to put on the weapon, nil when it carries something already: the client may
-- name one thing out of two. level: the one that the character reaches, whatever is on its weapon today. own: what a Warlock
-- or a Rogue makes himself. At level 60 the classes that fight have a room for it.
function K.coat(level,own)
 if not S.live or not S.class or S.live.level>=60 and S.engine then return end
 -- What the client says of his hands is about the fishing pole. The oil is on the weapon, in his bags.
 if S.live.fishing and not level then return end
 local rogue=S.class.key=="ROGUE"
 if own and not rogue and S.class.key~="WARLOCK" then return end
 local main,other
 if not level then main,other=DeltaSimCharacter.TemporaryEnchants() end
 if own and rogue then return brew(level or S.live.level,level,main,other) end
 level=level or S.live.level
 local c=not main and best(16,level,own) or nil
 local d=not other and best(17,level,own) or nil
 local one=c or d
 if not one then return end
 S.names.ask(one.id)
 local gain,short=gains(one)
 return {id=one.id,name=S.names.item(one.id) or one.name,icon=one.icon,gain=gain,short=short,by=one.by,level=one.level,both=c and d and c.id==d.id or nil,hand=not c and 17 or 16}
end
-- With the beta on, what it brings to the DPS of his level (Beta.lua). Nil until something is known.
local function put(c,z)
 if c.pair then for j,hand in ipairs({"mh","oh"}) do z.poisons[hand]={kind=c.pair[j].kind,rank=c.pair[j].rank} end
 elseif c.poison then
  for _,slot in ipairs(c.both and {16,17} or {c.hand}) do z.poisons[slot==16 and "mh" or "oh"]={kind=c.vial.kind,rank=c.vial.rank} end
 else for _,slot in ipairs(c.both and {16,17} or {c.hand}) do z.stones[slot]=c.id end end
end
local function worth(c)
 -- The rank of a poison that a level opens belongs to no hand yet.
 if not S.beta.on() or c.poison and not (c.pair or c.hand or c.both) then return end
 local b=L.baseline()
 local z=M.copy(b);put(c,z)
 return S.beta.tell(b,z,c.hand or 16,"coat/"..c.id)
end
K.worth=worth
-- kind: "rank" for a technique, an oil, a stone or a poison without it.
function K.refused(id,kind) return S.state and S.state.refused and S.state.refused[(kind or "coat").."/"..id] or false end
function K.refuse(id,kind) if S.state then S.state.refused=S.state.refused or {};S.state.refused[(kind or "coat").."/"..id]=true end end
local function coat(own)
 local c=K.coat(nil,own)
 if not c or K.refused(c.id) then return end
 local T=S.text
 local price=not own and S.insights.price(c.id,true)
 local note=T(c.both and "coat.both" or c.hand==17 and "coat.other" or "coat.one").." "..T("coat.why").." "..T("coat."..c.by)..(price and " "..T("coat.price",S.insights.gold(price)) or "")
 local e={free=true,key=own and "tip/own" or "tip/coat",rows={},name=c.name,caption=c.gain,brief=c.short,note=note,enchant={icon=c.icon,product=c.id},
  go=function() K.refuse(c.id);S.essential.tip=nil end,label=T(c.poison and "coat.hush" or "coat.refuse"),quiet=true}
 if c.poison then
  local lacks=c.both and "coat.dry" or c.hand==17 and "coat.dryLeft" or "coat.dryRight"
  e.note=(c.pair and "" or T(lacks).." ")..K.vials(S.live.level).." "..T("coat.rogue").." "..T("coat.beside")
  if c.pair then e.now,e.after={{},{}},{S.describe.poison(c.pair[1]),S.describe.poison(c.pair[2])} end
 end
 e.worth,e.put=worth(c),function(z) put(c,z) end
 return e
end
-- Two weapons in the wrong hands: statistics cannot say it, the fights of his level can. Told only when it is sure.
local function turned()
 if not S.beta.on() then return end
 local b,list=L.baseline(),{}
 hands(b,list)
 if not list[1] or list[1].key~="hands" then return end
 local z=M.copy(b);swapped(z)
 local r=S.beta.tell(b,z,16,"tip/hands")
 if not r or r.delta<=r.margin or r.delta<K.least then return end
 local e={free=true,key="tip/hands",rows={},name=S.text("tips.swapHands"),caption=S.text("tips.hands"),worth=r,put=swapped,apply=swapped}
 e.now={{id=b.gear[16]},{id=b.gear[17]}};e.after={e.now[2],e.now[1]}
 return e
end
-- ---- a rank that waits for him, or for his pet: his level opens it, the client says that it is not learned, and the fights of his level say
-- what it brings. One of his own and one of his pet, the best of each: a list would be read by nobody. Nothing is told while others are
-- still to be measured, nor what the card of a level names on the screen right now (Companion.lua).
local function carded(id) local R,told=S.reminders,S.companion.told;return R and R.active and told and told[id] end
-- A pet learns for points of its own, that the client counts (PetInfoDocumentation.lua): without one left, it learns nothing.
local function spent()
 local ok,all,used=pcall(C_PetInfo and C_PetInfo.GetPetTrainingPoints or function() end)
 return ok and type(all)=="number" and type(used)=="number" and not (issecretvalue and (issecretvalue(all) or issecretvalue(used))) and all>0 and all<=used
end
local function ranks(out)
 if not S.beta.on() then return end
 local b=L.baseline()
 local pet=S.live.beast and S.live.beast==b.options.pet and not spent() and S.class.families[S.live.beast]
 local plays={}
 for _,word in ipairs(pet and pet.skills or {}) do plays[word]=true end
 local best,wait={},false
 for _,one in ipairs(S.beta.waiting()) do
  if (not one.pet or plays[one.pet]) and not K.refused(one.id,"rank") and not carded(one.id) and S.names.spell(one.id) then
   local function put(z) z.taught=one.ids end
   local z=M.copy(b);put(z)
   local r=S.beta.tell(b,z,16,"rank/"..one.id)
   local whose=one.pet and "pet" or "own"
   if not r then wait=true
   elseif r.delta>r.margin and r.delta>=K.least and (not best[whose] or r.delta>best[whose].worth.delta) then best[whose]={id=one.id,worth=r,put=put} end
  end
 end
 if wait and S.beta.awake then return end
 local T=S.text
 local order=best.own and best.pet and best.pet.worth.delta>best.own.worth.delta and {"pet","own"} or {"own","pet"}
 for _,whose in ipairs(order) do
  local one=best[whose]
  if one then
   local rank=S.names.rank(one.id)
   out[#out+1]={free=true,key="tip/rank/"..whose,rows={},name=S.names.spell(one.id)..(rank and " ("..rank..")" or ""),caption=T("rank."..whose),
    note=T("rank."..whose.."Why",S.names.spell(5149) or T("rank.training")),enchant={apply=one.id},worth=one.worth,put=one.put,
    go=function() K.refuse(one.id,"rank");S.essential.tip=nil end,label=T("coat.hush"),quiet=true}
  end
 end
end
-- The fights suppose that he masters his weapon, at every level. A Paladin had 242 of 300 with the sword in his hands (29 December 2026): his blows
-- miss more than the DPS of the page says, and nothing told him. No number: how much one point costs is not proven. Who reads his survival or his
-- healing has no DPS.
local function clumsy()
 if S.measure=="hold" or S.live.level<60 and (not S.beta.on() or S.beta.answers()) then return end
 local worst=S.facts.behind(S.live.gear,K.refused)
 if not worst then return end
 local T,own=S.text,worst.own
 return {free=true,key="tip/skill",rows={},name=own.name.." "..own.rank.."/"..own.max,caption=T("tips.skill"),note=T(worst.info.ranged and "tips.skillShots" or "tips.skillWhy",math.floor(S.facts.early(own)+.5),math.floor(own.skill/5)+1),enchant={icon=worst.info.icon},
  go=function() K.refuse(worst.slot,"skill");S.essential.tip=nil end,label=T("coat.hush"),quiet=true}
end
-- A role that he picked against his talents answers for every piece, long after he forgot it. It stays his choice: one click follows his talents.
local function astray()
 local R=S.roles
 if not R or R.why~="chosen" then return end
 local base,why=R.base()
 if why~="talents" or base.side==R.now.side then return end
 local T=S.text
 return {free=true,key="tip/role",rows={},name=T("tip.role",R.now.name),caption=T("tips.role",base.name),note=T("tips.roleWhy",R.now.name,base.name),letter="?",
  go=function() S.essential.tip=nil;R.choose(nil) end,label=T("tips.roleBack"),quiet=true}
end
function K.rows()
 local out={}
 if not S.live or not S.sheet or S.stale then return out end
 out[1]=astray()
 if S.live.level<60 then
  -- A Rogue thinks of his poisons first, the others of what a craftsman sells.
  local first=S.class.key=="ROGUE"
  out[#out+1]=coat(first);out[#out+1]=turned();out[#out+1]=coat(not first);ranks(out);out[#out+1]=clumsy()
  return out
 end
 local T=S.text
 local one=S.worth.record and S.worth.record()
 local best=one and one.tips and leaders(one) or {}
 for _,family in ipairs({"poison","hands"}) do
  local q=best[family]
  local r=q and answer(one,q)
  if r then
   local e={free=true,key="tip/"..family,focus=r,rows={r},verdict=r,caption=T("tips.hands"),apply=q.apply}
   if family=="hands" then
    e.name=T("tips.swapHands");e.now={{id=S.live.gear[16]},{id=S.live.gear[17]}};e.after={e.now[2],e.now[1]}
   else
    local was={S.live.poisons.mh or false,S.live.poisons.oh or false}
    local turned=was[1] and was[2] and S.same(was[1],q.pair[2]) and S.same(was[2],q.pair[1])
    e.name=T(turned and "tips.swapPoisons" or "tips.poisons")
    e.now,e.after={},{}
    for j=1,2 do e.now[j]=was[j] and S.describe.poison(was[j]) or {};e.after[j]=S.describe.poison(q.pair[j]) end
    e.note=T("poison.shared")
   end
   out[#out+1]=e
  end
 end
 local left=next(S.live.talents) and not S.live.unreadable and 51-M.points(S.live.talents) or 0
 if left>0 then
  out[#out+1]={free=true,key="tip/talents",rows={},name=T(left>1 and "tips.points" or "tips.point",left),caption=T("tips.pointsWhere"),note=T("tips.pointsWhy"),
   letter="T",go=function() S.essential.lab("talents") end}
 end
 out[#out+1]=S.engine and clumsy() or nil
 local list=(S.engine or S.ep) and lacking(one,best) or {}
 if #list>0 then
  local words={}
  local function look(slot)
   return function()
    S.essential.lab("pieces",slot or list[1].slot)
    local R=S.workshop.rooms.pieces
    R.pick(slot or list[1].slot,"enchant");R.whole=not slot and not S.ep and #list>1 and "bare" or nil
   end
  end
  local enchant,sure
  for j,c in ipairs(list) do
   words[j]=M.slotNames[c.slot]
   c.go,enchant=look(c.slot),enchant or c.enchant
   c.price=c.enchant and S.insights.priced(c.enchant)
   if c.sure then sure=(sure or 0)+1 end
  end
  if not enchant then for _,e in ipairs(db.enchants) do if M.enchantFits(e,db.items[S.live.gear[list[1].slot]]) then enchant=e;break end end end
  -- Nothing is told together while one of them waits, nor when the player turned these fights off after they were played.
  local all=sure and one.jobs and together(one,best)
  local r=all and answer(one,all)
  out[#out+1]={free=true,key="tip/bare",rows={r},focus=r,verdict=r,name=T(#list>1 and "tips.bares" or "tips.bare",#list),caption=table.concat(words,", "),note=T("tips.bareWhy"),
   enchant=enchant,charms=list,apply=r and all.apply,trial=r and T(sure>1 and "tips.charms" or "tips.charm",sure),go=not r and look() or nil,look=look()}
 end
 -- What has a gain to show comes first, the biggest one above.
 local at={}
 for j,e in ipairs(out) do at[e]=j end
 table.sort(out,function(a,b)
  local x,y=a.focus and a.focus.delta or -1,b.focus and b.focus.delta or -1
  if x~=y then return x>y end
  return at[a]<at[b]
 end)
 if not S.engine then out[#out+1]=coat();out[#out+1]=coat(true) end
 return out
end
