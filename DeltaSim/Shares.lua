-- What each statistic of an exchange is worth, for who holds Shift: "+3 Strength (+0.4 DPS)   -7 crit rating (-0.4)". Only where he has to
-- wonder, when what serves his blows goes both ways: with everything on one side, the number of the answer says it. No line more, each value
-- stands beside its statistic, and none of them when they do not add up to that number: an effect, a set, luck.
local S,M,L,Q=DeltaSim,DeltaSimProfiles,DeltaSim.loot,DeltaSim.guess
local K={}
S.shares=K
local abs,max=math.abs,math.max
-- A copy of the first level of a table, with one thing changed.
local function with(t,word,value) local out={};for k,v in pairs(t) do out[k]=v end;out[word]=value;return out end
-- From the steps that the estimates measured already (Estimate.lua). A handful of fights is enough to order a list, not to tell a player what
-- one of his statistics is worth: a step goes to late until it is known to a third, FIRM fights at most. Nil when it stays vague.
local FIRM=200
local function firm(m) return m.ref.level<60 and 2*FIRM or FIRM end
local function worth(m,q,late)
 local terms,blind=Q.read(m,q)
 if blind then return end
 local n,var,wait=0,0,{}
 for _,t in ipairs(terms) do
  if t.step.n<(t.step.rare and 3 or 1)*firm(m) then wait[#wait+1]=t.step end
  n,var=n+t.times*t.step.mean,t.step.n>0 and var+t.times^2*t.step.var or math.huge
 end
 -- Three thousandths of the damage are no error (Path.lua, W.tilt).
 if 2*math.sqrt(var)<=max(.003*Q.dps(m),abs(n)/3) then return n end
 for _,s in ipairs(wait) do late[#late+1]=s end
end
-- list: {{name,value}}. blow: the name that takes what is left, the damage of a weapon. Gives back the values by name.
local function settle(list,total,blow)
 local sum,size=0,0
 for _,one in ipairs(list) do if not one[2] then return end;sum,size=sum+one[2],size+abs(one[2]) end
 local rest=total-sum
 if blow then list[#list+1]={blow,rest} elseif abs(rest)>max(.1,.15*size) then return end
 local by,up,down={},0,0
 for _,one in ipairs(list) do
  if abs(one[2])>=.05 then by[one[1]]=one[2];up,down=up+max(0,one[2]),down+max(0,-one[2]) end
 end
 -- One side that is nothing beside the other leaves nothing to wonder about.
 return up>0 and math.min(up,down)>=.2*max(up,down) and by or nil
end
-- Before level 60: the statistics of the pieces.
local function facts(v)
 local fights=v.facts.fights
 local m=fights and not fights.side and not v.mate and S.beta.near()
 if not m then return end
 local base,list,late,blow=L.baseline(),{},{},nil
 for _,fact in ipairs(v.facts) do
  if fact.key=="unskilled" then return end
  if fact.key=="dps" and not fact.neutral then if blow then return end;blow=fact
  elseif fact.delta and not fact.neutral and fact.key~="armorValue" then
   local more={}
   for _,q in ipairs(fact.parts or {{fact.key,fact.delta},{fact.both or fact.key,fact.delta}}) do more[q[1]]=q[2] end
   local p=M.build(with(base,"more",more),DeltaSimDB)
   if p.error then return end
   list[#list+1]={fact,worth(m,p,late)}
  end
 end
 if late[1] then S.beta.settle(late);return end
 return settle(list,fights.delta,blow)
end
-- At level 60: the numbers of the sheet that the fights read.
local with_blows={rangedHit="hit",spellHit="hit",rangedCrit="crit",spellCrit="crit",rap="ap"}
local function sheet(v)
 if S.measure or S.ep or not v.margin or v.status=="preview" or not v.piece then return end
 local base=L.baseline()
 local ref,p=M.build(base,DeltaSimDB),L.replacement(base,v.piece,v.slot)
 if ref.error or not p then return end
 local m,list,late,blow=Q.model(ref),{},{},nil
 for _,hand in ipairs({"mh","oh","bow"}) do local a,b=ref[hand],p[hand];if a and b and (a.min~=b.min or a.max~=b.max or a.speed~=b.speed) then if blow then return end;blow="blow" elseif (a==nil)~=(b==nil) then return end end
 local own={};for _,q in ipairs(S.mana and S.mana.lines or {}) do own[q[1]]=true end
 local home,sum={},{}
 for word in pairs(Q.fields) do
  if type(p[word])=="number" and ref[word] and p[word]~=ref[word] then
   local n=worth(m,with(ref,word,p[word]),late)
   -- One point of hit is written once, for his blows and for his spells.
   local at=not own[word] and with_blows[word] or word
   home[at]=true;sum[at]=n and sum[at]~=false and (sum[at] or 0)+n
  end
 end
 for word in pairs(home) do list[#list+1]={word,sum[word] or nil} end
 if late[1] then S.auto.weigh(late);return end
 local by=settle(list,v.delta,blow)
 return by and {fields=by,lines=S.insights.explain(ref,p,v.old and v.old.id,v.piece.id,by)} or nil
end
-- Below level 60, the values by fact. At level 60, {lines=} what the piece changes, written again with its values.
-- Asked again while the same tooltip is written (K.lean).
function K.of(v)
 if K.mute then return end
 if v.shares==nil then v.shares=(v.facts and facts or sheet)(v) or false end
 if v.shares then K.used=true end
 return v.shares or nil
end
-- A tooltip never takes a line more for them: first without the unit, then without any. build gives back its lines first.
function K.lean(build)
 K.used=nil
 local out,at,width=build()
 if not K.used then return out,at,width end
 K.mute=true;local bare,where,wide=build();K.mute=nil
 if #out<=#bare then return out,at,width end
 K.terse=true;out,at,width=build();K.terse=nil
 if #out<=#bare then return out,at,width end
 return bare,where,wide
end
