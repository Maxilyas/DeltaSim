-- What the character can do now with what it already has: the poisons in another order, the two weapons in the other
-- hands, the pieces that wait for an enchant, a talent point to place. The first two fight, like a piece of the bags:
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
local function questions(b)
 local list={}
 local m,o=b.gear[16],b.gear[17]
 if not (light(m) and light(o)) then return list end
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
 return list
end
-- one: what Worth.lua holds for the worn equipment, {profile, play, seed, acc, value}. Its answers stay with it, and
-- they are saved with its total: one.tips={[key]={n,delta,margin,base,dps,causes}}.
local function jobs(one)
 local p=coated()
 local sign=p and word(p.mh)..word(p.oh) or ""
 if one.jobs and one.jobs.sign==sign then return one.jobs end
 one.jobs,one.tips={sign=sign},one.tips or {}
 local b=L.baseline()
 if not S.live.unreadable and next(S.live.talents) then b.talents=M.copy(S.live.talents) end
 -- The two sides of a question, built once. Both blades as they are: one side for all the pairs of poisons.
 local bases={}
 for _,q in ipairs(questions(b)) do
  local z=M.copy(b);q.apply(z)
  local profile,ref=M.build(z,DeltaSimDB),one.profile
  if q.base then
   if not bases[1] then local y=M.copy(b);q.base(y);bases[1]={play=M.build(y,DeltaSimDB),acc={}} end
   q.ref=bases[1];ref=q.ref.play
   if S.same(ref,one.profile) then q.ref=nil;ref=one.profile end
  end
  -- An effect that nobody counts would make one hand look better than the other.
  if not profile.error and not ref.error and not L.limits(ref,profile) then q.play,q.acc=profile,{};one.jobs[#one.jobs+1]=q end
 end
 return one.jobs
end
local function leaders(one)
 local best={}
 for _,q in ipairs(jobs(one)) do
  local v=one.tips[q.key]
  if v and (not best[q.family] or v.delta>one.tips[best[q.family].key].delta) then best[q.family]=q end
 end
 return best
end
-- The next change to play, and up to how many fights: a first look at each, then the best of each family as long as it
-- could be a gain. Nil when everything is said.
function K.next(one)
 if S.ep or not S.engine or DeltaSimDB.goalsAuto==false then return end
 for _,q in ipairs(jobs(one)) do local v=one.tips[q.key];if not v or v.n<K.first then return q,K.first end end
 for _,q in pairs(leaders(one)) do
  local v=one.tips[q.key]
  if v.n<K.firm and v.delta+v.margin>K.least then return q,v.n<60 and 60 or K.firm end
 end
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
 local delta,margin=S.pairedDiff(base.samples,other.samples,math.min(#base.samples,#other.samples))
 one.tips[q.key]={n=n,delta=delta,margin=margin,base=base.dps,dps=other.dps,causes=L.causes(base,other)}
 return true
end

-- ---- what the page of the equipment shows: at most one line for each family, and only what is sure.
-- A line with a number has a focus like the one of a piece: Verdict.lua reads it the same way.
local function answer(one,q)
 local v=one.tips[q.key]
 if not v or v.n<60 or v.delta<=v.margin or v.delta<K.least then return end
 return {delta=v.delta,margin=v.margin,samples=v.n,base=v.base,unit="DPS",method="fight",status="gain",direction="gain",
  percent=v.base and v.base>0 and v.delta/v.base*100 or nil,causes=v.causes,reasons={},warnings={}}
end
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
function K.rows()
 local out={}
 if not S.live or not S.sheet or S.live.level~=60 or S.stale then return out end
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
 table.sort(out,function(a,b) return a.focus.delta>b.focus.delta end)
 local left=next(S.live.talents) and not S.live.unreadable and 51-M.points(S.live.talents) or 0
 if left>0 then
  out[#out+1]={free=true,key="tip/talents",rows={},name=T(left>1 and "tips.points" or "tips.point",left),caption=T("tips.pointsWhere"),note=T("tips.pointsWhy"),
   letter="T",go=function() S.essential.lab("talents") end}
 end
 local slots=bare(S.live)
 if #slots>0 and (S.engine or S.ep) then
  local words={}
  for j,slot in ipairs(slots) do words[j]=M.slotNames[slot] end
  local enchant
  for _,e in ipairs(db.enchants) do if M.enchantFits(e,db.items[S.live.gear[slots[1]]]) then enchant=e;break end end
  out[#out+1]={free=true,key="tip/bare",rows={},name=T(#slots>1 and "tips.bares" or "tips.bare",#slots),caption=table.concat(words,", "),note=T("tips.bareWhy"),enchant=enchant,
   go=function()
    S.essential.lab("pieces",slots[1])
    local R=S.workshop.rooms.pieces
    R.pick(slots[1],"enchant");R.whole=S.engine and not S.ep and #slots>1 or nil
   end}
 end
 return out
end
