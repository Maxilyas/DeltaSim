-- One reading of a comparison for the Essentiel view, the tooltips and the chat report.
-- V.row, V.item and V.value are pure: they read their arguments, apply the rules of
-- Insights and return plain tables. Numbers stay raw and an unknown field stays absent.
local S,M=DeltaSim,DeltaSimProfiles
local T=S.text
local V={statuses={"gain","loss","equal","uncertain","partial","stopped","preview","pending","unavailable","unusable","missing"}}
S.verdict=V
-- Why a comparison has no number, by the code set where the refusal happens.
local causes={level="unavailable",dual="unusable",untrained="unusable",talents="missing",sheet="missing",suffix="missing",worn_unknown="missing",
 worn_suffix="missing",enchant_pending="missing",enchant_unknown="missing",engine="missing",
 enchant="unavailable",equip="unusable",hands="unusable",build="unusable",stopped="stopped"}
-- The original message is kept when it names the exact rule that refused the item.
local specific={sheet=true,equip=true,hands=true,build=true}
local function add(list,text)
 if not text then return end
 for _,old in ipairs(list) do if old==text then return end end
 list[#list+1]=text
end
local function refuse(v,code,text)
 v.cause=code
 v.status=causes[code] or "missing"
 add(v.reasons,specific[code] and text or T("reason."..code))
 if code=="level" then add(v.reasons,T("reason.levelNext")) end
end
local function blank(slot,env)
 return {slot=slot,method=env.method,unit=env.unit,partial=false,reasons={},warnings={}}
end
local function clean(name) return name and (name:gsub("^Enchant .- %- ","")) or nil end
-- What the new piece does with the enchant of the one it replaces, in one line. Nil when there is none.
function V.charm(v)
 return v.lost and T("tip.enchantLost",v.lost) or v.enchant and T("tip.enchant",v.enchant) or nil
end
-- The same for a number that has no plan of its own: b is what the character wears.
function V.enchanted(v,b,item)
 local id,lost=S.loot.enchant(b,item,v.slot)
 local e=id and DeltaSimProfiles.enchant(b,v.slot)
 v.enchant,v.enchantId,v.lost=e and clean(S.describe.enchant(e)),id,lost and clean(S.describe.enchant(lost))
end
-- r is a plan from Loot.plan, scored or not. row is one of its rows.
-- env.method is "simulation" or "score" and env.unit its unit.
function V.row(r,row,env)
 local v=blank(row.slot,env)
 v.old={id=row.old}
 if row.error then refuse(v,row.code or "equip",row.error);return v end
 if not row.delta then v.status="pending";return v end
 v.delta=row.delta
 v.enchant,v.enchantId,v.lost=clean(row.enchantName),row.ench,clean(row.enchantLost)
 v.sets,v.mobs=row.setChanges,row.mobNotes
 for _,line in ipairs(row.details or {}) do add(v.reasons,line) end
 if env.method=="score" then
  -- A stat score has no fight sample, so it carries no margin.
  v.base,v.value=r.score,row.score
  v.direction=row.delta>0 and "gain" or row.delta<0 and "loss" or "equal"
  if not S.engine and row.delta~=0 and math.abs(row.delta)<S.roles.least then v.direction="uncertain" end
  -- What the points leave out can only help its owner: on the side of the answer, it makes it surer.
  v.least=row.floor and row.floor==v.direction or nil
  if row.note then v.partial=not v.least;add(v.warnings,row.note) end
  v.status=v.partial and "partial" or v.direction
  v.settled=true
 else
  local I=S.insights
  v.margin,v.samples,v.base,v.value=row.margin,r.n,r.dps,row.dps
  v.causes=row.causes
  local shared=not r.slotNotes and #r.notes>0
  local _,direction=I.dpsVerdict(row)
  -- A floor on the side of the answer makes it surer, not weaker: at least that much.
  v.least=row.floor and row.floor==direction or nil
  local _,kind=I.dpsVerdict(row,(row.note or shared) and not v.least,r.preview or r.n and r.n<60,r.interrupted)
  v.status,v.direction=kind,direction
  if kind=="partial" then
   v.partial=true
   if r.slotNotes then add(v.warnings,row.note)
   else for _,text in ipairs(r.notes) do add(v.warnings,text) end end
  end
  if v.least then add(v.warnings,row.note) end
  for _,text in ipairs(r.common or {}) do v.common=v.common or {};add(v.common,text) end
  -- The series is over, even when 24 clear fights keep the label of an estimate.
  v.settled=not r.preview and not r.interrupted or nil
 end
 -- A percentage of zero or of a negative base would mean nothing.
 if v.base and v.base>0 then v.percent=100*v.delta/v.base end
 return v
end
local headline={"delta","margin","samples","base","value","percent","direction","settled","cause"}
local rank={pending=1,stopped=2,unavailable=3,missing=4,unusable=5}
-- Below level 60: what the items alone say. No unit, no number that sums them up.
-- plan comes from Facts.plan. required is the level the client asks, when it is known.
local function factual(item,plan,required)
 local out={id=item.id,key=item.key,method="facts",partial=false,rows={},reasons={},warnings={},level=plan.level,required=required}
 local locked=required~=nil and plan.level~=nil and required>plan.level
 local first
 -- With two slots, the one where the piece reads best comes first.
 local order={gain=1,mixed=2,effect=2,type=3,armor=3,aside=4,equal=4,loss=5}
 local function place(v) return order[v.direction or v.open] or 6 end
 for j,row in ipairs(plan.rows) do
  local v={slot=row.slot,method="facts",partial=false,reasons={},warnings={},old={id=row.old}}
  if row.error then refuse(v,row.code or "equip",row.error)
  else
   v.facts,v.direction,v.open,v.mate,v.hands,v.swap=row.list,row.direction,row.open,row.mate,row.hands,row.swap
   -- The effect of a piece that has nothing else, in one sentence (Path.lua).
   v.tells=S.texts["relic."..item.id]
   -- What an effect is worth, when somebody measured it, instead of the bare word that there is one (Facts.lua). trait: one
   -- word for the column of the chart, this weapon has something that its numbers do not say: first of all, for a Rogue, that
   -- it is a dagger or that it is not.
   local worth=not row.swap and S.facts.effect(item.id)
   v.told,v.craft=row.told or row.beyond,row.craft
   v.trait=row.swap and T("cell.swap."..row.swap) or worth and T("cell.effectOf",S.facts.number(worth)) or item.info.low and S.roles.silent and S.roles.silent(item.id) and T("cell.effect") or row.craft and T("cell.craft") or nil
   v.traitBrief=worth and T("brief.effectOf",S.facts.number(worth)) or nil
   v.enchant,v.enchantId,v.lost,v.sets,v.mobs=clean(row.enchantName),row.ench,clean(row.enchantLost),row.setChanges,row.mobNotes
   if locked then
    v.status,v.cause="unusable","level_item"
    v.tilt,v.weighed=not row.untrained and row.direction~="equal" and row.tilt or nil,row.weighed
    add(v.reasons,T("reason.level_item",required,plan.level))
    add(v.reasons,row.untrained)
   elseif row.untrained then
    v.status,v.cause="unusable","untrained"
    v.learn,v.errand=row.once,row.errand
    if row.once and row.beyond then add(v.warnings,row.beyond) end
    add(v.reasons,row.untrained)
   else
    v.status,v.partial="partial",true
    v.tilt,v.weighed=not row.untrained and row.direction~="equal" and row.tilt or nil,row.weighed
    if row.armor then add(v.warnings,T("fact.heavy"..row.armor)) end
    if row.techniques then add(v.warnings,row.techniques) end
    if row.beyond then v.least=row.least end
    if v.craft then add(v.warnings,v.craft) end
    if v.told then add(v.warnings,v.told) end
    if row.plain then v.plain=true;add(v.warnings,T("fact.plain")) end
    local rare=row.list.fights and S.beta.rare(item.id)
    if rare then add(v.warnings,T("beta.rare",rare)) end
    add(v.warnings,T(row.list.fights and "beta.limit" or "fact.limit"))
    if required==nil then add(v.warnings,T("fact.requiredUnknown")) end
   end
   for _,fact in ipairs(row.list) do add(v.reasons,S.facts.text(fact)) end
   if #row.list==0 then add(v.reasons,v.tells or T("fact.none")) end
   if not first or place(v)<place(first) then first=v end
  end
  out.rows[j]=v
  for _,text in ipairs(v.warnings) do add(out.warnings,text) end
 end
 for _,v in ipairs(out.rows) do
  if not first or not first.facts and (rank[v.status] or 6)<(rank[first.status] or 6) then first=v end
 end
 for j,v in ipairs(out.rows) do if v==first then out.best=j end end
 out.slot,out.status,out.partial,out.direction,out.open,out.cause=first.slot,first.status,first.partial,first.direction,first.open,first.cause
 for _,text in ipairs(first.reasons) do add(out.reasons,text) end
 return out
end
-- item is an entry from Loot.parse. r is its plan, or nil before any calculation.
-- env.unavailable={code=,text=} when the method refuses this character.
function V.item(item,r,env,required)
 if r and r.facts then return factual(item,r.facts,required) end
 local out={id=item.id,key=item.key,method=env.method,unit=env.unit,partial=false,rows={},reasons={},warnings={},
  context=env.context,profile=env.profile}
 local function all(code,text)
  if code then refuse(out,code,text) else out.status="pending" end
  for j,slot in ipairs(item.slots) do
   local v=blank(slot,env)
   if code then refuse(v,code,text) else v.status="pending" end
   out.rows[j]=v
  end
  out.slot=item.slots[1]
  return out
 end
 if env.unavailable then return all(env.unavailable.code,env.unavailable.text) end
 if not r then return all() end
 if r.error then return all(r.code or (r.interrupted and "stopped") or "sheet",r.error) end
 for j,row in ipairs(r.rows) do
  local v=V.row(r,row,env)
  out.rows[j]=v
  for _,text in ipairs(v.warnings) do add(out.warnings,text) end
  if r.best==row then out.best=j end
 end
 local best=out.rows[out.best]
 if best then
  if #out.rows>1 then best.best=true end
  out.slot,out.status,out.partial=best.slot,best.status,best.partial
  for _,k in ipairs(headline) do out[k]=best[k] end
  for _,text in ipairs(best.reasons) do add(out.reasons,text) end
  return out
 end
 -- No slot has a number. Waiting wins over a refusal, and a refusal that a later
 -- reading could lift wins over an item that cannot be worn.
 local first
 for _,v in ipairs(out.rows) do
  if not first or (rank[v.status] or 6)<(rank[first.status] or 6) then first=v end
 end
 if not first then return all("equip",T("reason.equip")) end
 out.slot,out.status,out.cause=first.slot,first.status,first.cause
 for _,text in ipairs(first.reasons) do add(out.reasons,text) end
 return out
end
-- The same contract for a value of the upgrade planner.
function V.value(value,slot,env)
 local r={n=value.n,dps=value.base,score=value.base,notes={},slotNotes=true}
 local row={slot=slot,delta=value.delta,margin=value.margin,dps=value.dps,score=value.score,note=value.note,floor=value.floor,causes=value.causes,details=value.details}
 return V.row(r,row,env)
end

-- Session readers. They gather the current method, context and cached result.
function V.env()
 local method,unit,blocked=S.method()
 -- A plan that carries item facts answers below level 60. Until it exists, the item waits.
 if S.facts.available() then blocked=nil end
 return {method=method,unit=unit,unavailable=blocked,context=S.context.current(),profile=S.ep and S.ep.profile().name or nil}
end
-- V.of reads exactly the plan it is given, nil meaning that nothing is known yet.
function V.of(item,r,env)
 local v=V.item(item,r,env or V.env(),r and r.facts and S.facts.required(item) or nil)
 if not r and v.status=="pending" and DeltaSimDB and not DeltaSimDB.lootAuto then
  v.cause="auto_off";add(v.reasons,T("reason.auto_off"))
 end
 -- A piece that waits for its fights has an estimate already. The page writes it in grey: the answer stays pending.
 local guess=not r and v.status=="pending" and S.auto and S.auto.guess(item)
 if guess then for _,row in ipairs(v.rows) do row.guess=guess[row.slot] end end
 if S.insights.has(item.id) then v.favorite=true end
 -- From level 50 on, what the simulation says of level 60 stands beside the answer of today.
 if v.method=="facts" and S.companion then v.ahead=S.companion.reading(item,v.rows[v.best or 1]) end
 return v
end
function V.current(item,env)
 return V.of(item,item.result or S.auto and S.auto.cached(item.key),env)
end

-- "Mieux pour tuer, moins bien pour tenir", when the two sides of a trade-off say it. A healer heals instead.
function V.sides(v)
 if v.open~="mixed" then return end
 if v.hands then return T(v.hands=="object" and "fact.handsObject" or "fact.hands") end
 if v.swap then return T("fact.swap."..v.swap) end
 local job,hold,flow=S.path.sides(v.facts)
 local heals=S.path.job()=="heal"
 -- Three points of armor are no reason beside twelve of Intellect: the side that weighs the most gives its name.
 if heals and flow and flow~="both" and job and job~="both" and flow~=job then
  local much={hold=0,mana=0}
  for _,fact in ipairs(v.facts) do local side=S.path.side(fact);if much[side] then much[side]=much[side]+math.abs(fact.weight or 0) end end
  if hold==nil or hold==job or hold=="both" or much.mana>=much.hold then return T(job=="gain" and "fact.healsMore" or "fact.healsLonger") end
 end
 if job=="gain" and hold=="loss" then return T(heals and "fact.heals" or "fact.kill") end
 if job=="loss" and hold=="gain" then return T(heals and "fact.holds" or "fact.hold") end
end
-- Which way a trade-off leans for this class at this level. Only its label says so: the measure sorts pieces and is no
-- verdict (S.path.balance), so the answer stays a trade-off.
function V.lean(v)
 if v.open~="mixed" or v.hands or not (v.facts or v.list) then return end
 local t=v.tilt
 if t then local share=t.gap/math.max(1e-9,(t.high-t.low)/2);return share>=.3 and "for" or share<=-.3 and "against" or nil end
 local up,down=S.path.balance(v.facts or v.list)
 return up>=1.25*down and "for" or down>=1.25*up and "against" or nil
end
-- Text for a verdict, with the words of the Essentiel view. The keys are in Texts.lua.
local scored={gain=true,loss=true,equal=true,partial=true}
-- What the numbers say on their own, whatever the level the piece asks for.
function V.reading(v)
 if v.open=="guard" then return T("fact.guard."..v.direction) end
 if v.weighed and v.direction then return T("fact.weighed."..v.direction) end
 local way=V.lean(v)
 if way then return T("fact.mixed."..way) end
 return T("fact."..(v.direction or v.open or "mixed"))
end
function V.label(v)
 if v.method=="facts" and v.facts then
  if v.cause=="level_item" then return T("fact.later") end
  return V.sides(v) or V.reading(v)
 end
 if v.cause=="hands" then return T("status.hands") end
 return T((v.method=="score" and scored[v.status] and "status.score." or "status.")..v.status)
end
-- The sign of an answer, drawn by F.mark: the amber ones are told apart, "=" too close or equal, "±" a
-- trade-off, "?" something is not counted or not confirmed.
function V.badge(v)
 return V.stone(V.answer(v))
end
function V.stone(face,word)
 if face~="same" then return face end
 return word==T("answer.check") and "check" or word==T("answer.mixed") and "mixed" or face
end
local comma=S.comma
-- The answer before the numbers: which stone, and one or two words. Never more certain than the
-- verdict itself: a gain that its margin can cancel is "too close", a partial one is "to check".
function V.answer(v)
 if not v or v.status=="pending" or v.status=="stopped" then return "none",T("answer.wait") end
 if v.cause=="level_item" then return "none",T("answer.later") end
 if v.cause=="untrained" then return "none",T("answer.untrained") end
 if v.facts then
  if v.direction=="gain" then return "up",T("answer.gain") end
  if v.direction=="loss" then return "down",T("answer.loss") end
  if v.direction=="equal" or v.open=="aside" then return "same",T("answer.equal") end
  return "same",T(v.open=="mixed" and "answer.mixed" or "answer.check")
 end
 if not v.delta then return "none",T("answer.unknown") end
 if v.partial then return "same",T("answer.check") end
 -- A simulated gap without its margin, or inside it, never becomes a yes or a no.
 if v.unit=="DPS" and not (v.margin and v.samples and v.samples>1) then return "none",T("answer.unknown") end
 if v.margin and v.delta~=0 and math.abs(v.delta)<=v.margin then return "same",T("answer.close") end
 local way=v.direction or v.delta>0 and "gain" or v.delta<0 and "loss" or "equal"
 if way=="gain" then return "up",T("answer.gain") end
 if way=="loss" then return "down",T("answer.loss") end
 return "same",T(way=="equal" and "answer.equal" or "answer.close")
end
-- Which techniques carry the gap, in one line. Nothing when the gap itself is not sure, or when it is
-- spread over many of them.
local names
local function source(name)
 if not names or names.version~=S.version then names={version=S.version,ask=S.damageIcons(S.sheet)} end
 return (S.sourceName(name,names.ask(name)))
end
function V.because(v)
 if not v.causes or not v.margin or math.abs(v.delta)<=v.margin then return end
 local way,gap,out,sum=v.delta>0 and 1 or -1,math.abs(v.delta),{},0
 local function say(c) out[#out+1]=source(c[1]).." "..comma(string.format(math.abs(c[2])<9.95 and "%+.1f" or "%+.0f",c[2])) end
 for _,c in ipairs(v.causes) do if #out<2 and c[2]*way>=.2*gap then say(c);sum=sum+c[2]*way end end
 -- "Mostly" is half of the gap at least. When the ones named bring more than the whole, something else paid for it.
 if sum<.5*gap then return end
 if sum>1.25*gap then
  local cost
  for _,c in ipairs(v.causes) do if c[2]*way<0 and (not cost or c[2]*way<cost[2]*way) then cost=c end end
  if cost and math.abs(cost[2])>=.2*gap then say(cost) end
 end
 return T("tip.because",#out>2 and table.concat(out,", ") or table.concat(out,T("tip.and")))
end
-- What half of the gauge stands for: five percent of the worn damage, more when the gap is wider.
function V.span(v)
 return math.max(1,.05*math.abs(v.base or 0),(math.abs(v.delta or 0)+(v.margin or 0))*1.06)
end
-- What a gauge draws: the gap, how far it can go on each side, and what its half stands for. A fight and points give it as a
-- number. Without them it is the balance of the statistics (W.tilt, Path.lua), that no page writes. Nil without an answer.
function V.scale(v)
 if v.delta then return v.delta,v.delta-(v.margin or 0),v.delta+(v.margin or 0),V.span(v) end
 local t=v.tilt
 if not t then return end
 -- An answer is never on the other side of its own bar.
 return t.gap,v.direction=="gain" and math.max(t.low,0) or t.low,v.direction=="loss" and math.min(t.high,0) or t.high,t.full
end
-- Its colour is the one of the answer. A piece for later keeps the one of its numbers: worth keeping, or not.
function V.tone(v)
 if v.cause=="level_item" and v.tilt then return v.direction=="gain" and "up" or v.direction=="loss" and "down" or "same" end
 return (V.answer(v))
end
-- The same bar on every page. kind: another colour than the one of the answer. full: one half for several bars side by side.
function V.bar(ui,x,y,w,h,v,kind,full)
 local gap,low,high,half=V.scale(v)
 if not gap then return false end
 S.native.gauge(ui,x,y,w,h,kind or V.tone(v),gap,nil,full or half,low,high)
 return true
end
-- A piece that moves no DPS below level 60 is told by what it does move.
local function still(fights) return math.abs(fights.delta)<.05 end
-- The number that weighs the most on the side of an answer without a fight: it stands where the DPS would.
-- any: an uncertain answer has one too, on whichever side.
function V.lead(v,any)
 local fights=v.tilt and v.facts and v.facts.fights
 if fights and not still(fights) then return fights end
 local way=v.tilt and v.facts and (v.direction=="gain" and 1 or v.direction=="loss" and -1 or any and v.open=="mixed" and 0)
 local best,most=nil,0
 for _,fact in ipairs(way and v.facts or {}) do
  local n=fact.weight and (way==0 and math.abs(fact.weight) or fact.weight*way) or 0
  if n>most then best,most=fact,n end
 end
 return best or fights or nil
end
-- Under a bar without a number: what makes an answer uncertain. Nothing under one that is sure.
function V.unsure(v)
 local fights=v.facts and v.facts.fights
 if fights then
  local text=T(still(fights) and "beta.even" or "beta.within",comma(string.format("%.1f",math.max(.1,fights.margin))))
  return v.open=="mixed" and (V.sides(v) or V.reading(v)).."   ·   "..text or text
 end
 if v.open=="mixed" then return V.sides(v) or V.reading(v) end
end
function V.amount(v,digits)
 if not v.delta then return end
 local amount,color=S.deltaDisplay(v.delta,digits)
 return comma(amount).." "..v.unit,color
end

-- ---- what the tooltips say: an answer in words, a gauge, then how sure it is.
local slots=M.slotNames
local WIDE,GAP=212,14
local function ink(text,color) return "|cff"..color..text.."|r" end
-- The mark of DeltaSim, at the start of the first line.
V.sign="|TInterface\\AddOns\\DeltaSim\\Art\\mark.tga:13:13:0:0:64:64:0:64:0:64:169:143:85|t"
-- Where a number comes from, for the "?" beside it: what was compared, in which fight, how sure it is,
-- and how close this engine is to WoWSims for the class of the player.
-- later is the reading at level 60 that stands beside an answer below it.
function V.origin(v,later)
 local out={T("origin.title")}
 local function add(key,...) out[#out+1]=T("origin."..key,...) end
 -- The piece on trial has the enchant of the one it replaces.
 local function charm() if v.lost then add("enchantLost",v.lost) elseif v.enchant then add("enchant",v.enchant) end end
 if v.view or not v.delta then add("facts");if v.facts and v.facts.fights then add("beta") else if v.tilt then add("bar") end;out[#out+1]=S.beta.hint() end;charm()
 elseif S.ep then add("score");add("scoreWhy")
 else
  add("fights",v.samples or 0);charm()
  local c=S.context.current()
  if c then add("context",S.context.label(c,true)) end
  local buffs,drinks,group,bags=S.context.helped()
  add(buffs+drinks>0 and "with" or "without",group,bags)
  if v.margin and v.margin>0 then
   local digits=v.margin<9.95 and "%+.1f" or "%+.0f"
   add("margin",comma(digits:format(v.delta-v.margin)),comma(digits:format(v.delta+v.margin)))
  end
  local proof=DeltaSimProof and S.class and DeltaSimProof[S.class.combat and S.class.combat.key or S.class.key]
  if proof then
   local several=c and c.targets>1
   add("proof",comma(string.format("%.2f",several and proof.severalGap or proof.gap)),several and proof.several or proof.cases)
  end
 end
 for j,text in ipairs(v.warnings or {}) do if j<=3 then out[#out+1]=text end end
 if later then
  add("sixty",later.row.samples or 0)
  for _,text in ipairs(V.supposed(later)) do out[#out+1]=text end
 end
 return table.concat(out,"\n")
end
-- "Mieux que ta hache", with the answer that colours the number beside it. It follows V.answer.
-- required is the level of an item asked for later.
function V.phrase(v,required)
 local face,word=V.answer(v)
 if v.cause=="level_item" then return T("tip.later",required),face end
 if v.cause=="untrained" then return v.reasons[1],face end
 if v.open=="type" then return T("tip.type"),face end
 if v.open=="aside" or v.open=="armor" or v.open=="effect" then return V.reading(v),face end
 if V.sides(v) and not v.tilt then return V.sides(v),face end
 if face=="none" then return v.delta and v.status~="stopped" and word or V.label(v),face end
 if v.status=="preview" and not v.settled then return T("tip.preview"),face end
 if v.partial and not v.facts then return word,face end
 local key=face=="up" and "better" or face=="down" and "worse" or v.open=="mixed" and "mixed" or v.direction=="equal" and "same" or "close"
 return S.elide(T("tip."..key,S.yours(v.slot,v.old and v.old.id))),face
end
-- Whole numbers from ten on, unless rounding would let the margin catch up with the gap.
local function digits(v)
 local gap,margin=math.abs(v.delta),v.margin
 if not margin or gap<10 then return 1 end
 local a,b=tonumber(string.format("%.0f",gap)),tonumber(string.format("%.0f",margin))
 return (a>b)==(gap>margin) and 0 or 1
end
local function short(v) return (V.amount(v,digits(v)):gsub("[.,]0 "," ")) end
-- A margin is never written as zero. Without a gap there is nothing to be precise about.
local function precision(v,context)
 if not v.margin then return T("tip.score") end
 local text=T("tip.tie",v.unit)
 if v.status~="equal" then
  local whole=digits(v)==0 and v.margin>=1 or math.abs(v.delta)<10 and v.margin>=10
  local margin=string.format(whole and "%.0f" or "%.1f",math.max(.1,v.margin)):gsub("%.0$","")
  text=T(v.status=="preview" and v.settled and "tip.about" or "tip.within",comma(margin),v.unit)
 end
 return text..(context and ", "..T("tip.in."..context.key) or "")
end
-- A piece of Art\native.tga inside a line of text. |T takes a height, a width, a place in the file
-- in pixels and a tint, no opacity. from and to cut the piece in its width.
local SIDE=1024
local function piece(name,w,h,tint,from,to)
 if w<1 then return "" end
 local p=DeltaSimNative[name]
 local x,wide=p[1]*SIDE,(p[2]-p[1])*SIDE
 local r,g,b=255,255,255
 if tint then r,g,b=tint[1],tint[2],tint[3] end
 return string.format("|TInterface\\AddOns\\DeltaSim\\Art\\native.tga:%d:%d:0:0:%d:%d:%d:%d:%d:%d:%d:%d:%d|t",h,w,SIDE,SIDE,
  x+wide*(from or 0)+.5,x+wide*(to or 1)+.5,p[3]*SIDE+.5,p[4]*SIDE+.5,r,g,b)
end
local lit={up="3FD14A",down="E5503C",same="F0A93A",none="8C857A"}
-- The gauge of Native.lua, as text: zero in the middle, the lit part goes to the result, the dim part
-- shows its margin. Its pieces stand side by side, since a line of text cannot lay one over another.
-- v is nil while the fights are running.
function V.gauge(v,width)
 local half=math.floor((width-9)/2)
 local delta,low,high,full=0,0,0,1
 if v then delta,low,high,full=V.scale(v) end
 local bright,pale={},{}
 for i=1,3 do
  bright[i]=tonumber(lit[v and V.tone(v) or "none"]:sub(i*2-1,i*2),16)
  pale[i]=bright[i]*.38+7
 end
 local function reach(x) return math.floor(math.min(1,math.max(0,x)/full)*half+.5) end
 local function side(way)
  local a=reach(way*delta)
  -- A sure answer is always seen, however small.
  if v and a<2 and way*delta>0 and V.tone(v)~="same" then a=2 end
  local b=math.max(a,reach(way>0 and high or -low))
  return piece("bar",half-b,10,nil,.3,.7),piece("gloss",b-a,10,pale),piece("gloss",a,10,bright)
 end
 local rest,dim,light=side(-1)
 local text=piece("bar",3,10,nil,0,.14)..rest..dim..light..piece("tick",3,16,nil,.36,.64)
 rest,dim,light=side(1)
 return text..light..dim..rest..piece("bar",3,10,nil,.86,1)
end
local function rule(width) return piece("gloss",width,1,{96,90,80}) end
-- Width of a text on a line of a tooltip, nil when the client cannot tell.
local ruler
local function measure(text)
 if ruler==nil then
  local ok,line=pcall(function()
   local f=CreateFrame("Frame",nil,UIParent);f:Hide()
   return f:CreateFontString(nil,"ARTWORK","GameTooltipText")
  end)
  ruler=ok and line and line.GetStringWidth and line or false
 end
 if not ruler then return end
 ruler:SetText(text)
 local w=ruler:GetStringWidth()
 if type(w)=="number" and not (issecretvalue and issecretvalue(w)) and w>0 then return w end
end
-- The number ends where the gauge ends. Without a measure it simply follows the words.
local function join(left,right,width)
 if not right then return left end
 local a,b=width and measure(left),width and measure(right)
 return left..(a and b and "|TInterface\\Common\\spacer:1:"..math.max(GAP,math.floor(width-a-b)).."|t" or "   ")..right
end
-- "Au niveau 60 : +14 DPS, à 5 près", and its tone. two: the piece can go to two places. brief: on a card.
function V.ahead(a,two,brief)
 local v=a.row
 local text
 if brief then text=(a.face=="up" or a.face=="down") and short(v) or T(v.direction=="equal" and "sixty.equal" or "sixty.near")
 elseif a.face=="up" or a.face=="down" then
  local margin=string.format(digits(v)==0 and v.margin>=1 and "%.0f" or "%.1f",math.max(.1,v.margin)):gsub("%.0$","")
  text=T("sixty.gap",short(v),comma(margin))
 else text=T(v.direction=="equal" and "sixty.equal" or "sixty.close") end
 return two and T("sixty.place",S.inside(slots[v.slot]),text) or T("sixty.line",text),S.native.tone[a.face]
end
-- What this answer supposes.
function V.supposed(a)
 local out={T("sixty.how",T("tip.in."..a.context)),T("sixty.talents",a.name),T("sixty.gear")}
 if a.out>0 then out[4]=T(a.out>1 and "sixty.outs" or "sixty.out",a.out) end
 if not a.chosen then for line in T("sixty.choose"):gmatch("[^\n]+") do out[#out+1]=line end end
 return out
end
-- Stat differences of one slot, colored by sign, on lines of the same length as the rest.
-- What an answer leaves out, for a line under the name of the piece: "Éclair possible · fréquence inconnue".
function V.limit(text,id,old)
 local function bare(item,mine)
  local info=item and DeltaSimCatalog.items[item]
  local name=info and info.name.." · "
  if name and text:sub(1,#name)==name then text=(mine and T("limit.mine") or "")..text:sub(#name+1) end
 end
 bare(id);bare(old,true)
 return (text:gsub("^%l",string.upper))
end
local function letters(text) return select(2,text:gsub("[%z\1-\127\194-\244]","")) end
-- What counts comes first. The greys, the type and the speed of a weapon wait for who asks for the details, unless there is
-- nothing else to say.
local function telling(v,said,expand)
 local first,after={},{}
 for _,fact in ipairs(v.facts) do
  local grey=fact.neutral or not fact.delta
  if fact~=said then
   if not grey or fact.key=="freeHand" or fact.key=="spareHand" or fact.key=="offHand" or fact.key=="bothHands" or fact.key=="mate" then first[#first+1]=fact else after[#after+1]=fact end
  end
 end
 if expand or #first==0 and not said then for _,fact in ipairs(after) do first[#first+1]=fact end end
 return first
end
local function factLines(out,v,said,expand)
 local F=S.native
 local kept={}
 for n,fact in ipairs(telling(v,said,expand)) do kept[n],kept[fact]=fact,true end
 -- A trade-off is written on two lines, what helps to kill then what helps to hold. said: already beside the answer.
 -- A clear answer needs no sides: they are for who has to choose, or asks for the details.
 for _,group in ipairs((expand or v.open=="mixed") and S.path.parted(v) or {{facts=kept}}) do
  local line,used="",0
  local rest={}
  for _,fact in ipairs(group.facts) do if kept[fact] then rest[#rest+1]=fact end end
  if group.name and #rest>0 then line=ink(S.path.word(group.name),F.ink);used=letters(S.path.word(group.name)) end
  for _,fact in ipairs(rest) do
   local text=expand and S.facts.text(fact) or S.facts.cell(fact).text
   local n=letters(text)
   if used>0 and used+3+n>46 then out[#out+1]=line;line,used="",0 end
   line=line..(used>0 and "   " or "")..ink(text,(fact.neutral or not fact.delta) and F.dim or fact.delta>0 and F.tone.up or F.tone.down)
   used=used+n+(used>0 and 3 or 0)
  end
  if used>0 then out[#out+1]=line end
 end
end
-- Everything else about one slot. alone: the slot is not named above. told: the limits already written.
local function detail(out,v,alone,told)
 local F=S.native
 local function quiet(text) out[#out+1]=ink(text,F.dim) end
 -- Without a DPS, the line under the bar may have said it already. Which of two rings, of two trinkets or of two hands is still worth a line.
 local label=V.label(v)
 for _,line in ipairs(v.delta and {} or out) do if label and line:find(label,1,true) then label=nil end end
 local place=alone and (label or v.slot>=11 and v.slot<=17 and v.slot~=15) and slots[v.slot]
 if label or place then quiet((label or "")..(label and place and "   ·   " or "")..(place or "")) end
 if v.margin and v.samples then quiet(T("tip.margin",comma(string.format("%.1f",v.margin))).."   ·   "..T("tip.samples",v.samples)) end
 if v.percent and v.method=="simulation" and math.abs(v.percent)>=.05 then quiet(T("tip.percent",comma(string.format("%+.1f",v.percent)))) end
 local why=V.because(v)
 if why then out[#out+1]=ink(why,F.ink) end
 if v.delta and v.method=="simulation" then quiet(V.charm(v) or T("tip.noEnchant")) elseif v.facts and V.charm(v) then quiet(V.charm(v)) end
 if v.cause=="level_item" then quiet(v.reasons[1]);if v.open=="untrained" then quiet(v.reasons[2]) end end
 if v.direction=="uncertain" then quiet(T("reason.uncertain")) end
 if v.method=="score" and v.delta then quiet(T("reason.score")) end
 for _,text in ipairs(v.warnings) do
  if not told[text] then told[text]=true;out[#out+1]=ink(text,F.tone.same) end
 end
 for _,text in ipairs(v.common or {}) do
  if not told[text] then told[text]=true;quiet(T("tip.common",text)) end
 end
 -- Below level 60 the reasons are the differences, already written.
 for _,line in ipairs(v.facts and {} or v.reasons) do out[#out+1]=line end
 for _,line in ipairs(v.mobs or {}) do quiet(line) end
 for _,line in ipairs(v.sets or {}) do out[#out+1]=line end
end
-- One line for each other outfit of the player (Wardrobe.lua): its picture and its name, an arrow and a word. The bar stays the one of
-- what he wears. expand adds what this outfit has there, and what changes.
local function short_(name,most)
 local n=0
 local cut=name:gsub("[%z\1-\127\194-\244][\128-\191]*",function(c) n=n+1;if n>most then return "" end end)
 return n>most and cut.."…" or cut
end
function V.outfits(out,item,width,expand,plain)
 local F=S.native
 local all=S.wardrobe and (expand and S.wardrobe.answers(item) or S.wardrobe.brief(item)) or {}
 for j,one in ipairs(all) do
  local o=one.outfit
  local mark=one.face~="none" and not plain and piece("mark_"..V.stone(one.face,one.word),12,12).." " or ""
  local right=mark..ink(one.word,F.tone[one.face] or F.dim)
  local left=(o.icon and not plain and "|T"..o.icon..":14:14:0:0:64:64:5:59:5:59|t " or "")..ink(short_(o.name,16),F.ink)
  out[#out+1]=join(left,right,not plain and width)
  if expand and one.row and one.row.facts then
   local old=one.row.old and one.row.old.id
   if old then out[#out+1]=ink(T("outfit.than",S.names.of(old)),F.dim) end
   -- With the words of what this outfit is there for: attack power heals nobody.
   S.wardrobe.under(o.role or S.roles.now,factLines,out,one.row,nil,false)
  end
  local stale=expand and S.wardrobe.stale(o)
  if stale then out[#out+1]=ink(stale,F.dim) end
 end
 return #all
end
-- The tooltip. A thin line parts these from the text of the item. Then the best slot: its answer, its gauge and its
-- precision. Then one line for the other slot.
-- expand adds the reasons, the limits and the context. plain is the chat: words only.
-- expand: true for everything (Shift), "stats" for the margin and what changes. Nil is the answer alone, its number and its bar: two
-- lines, a third one for a second ring, and one for each other outfit: the second value is where these start. What it leaves out never makes the answer surer than it is.
function V.lines(item,verdict,expand,plain)
 local F=S.native
 local brief=not expand and not plain
 local stats=expand=="stats"
 if stats then expand=nil end
 local out,rows={},verdict.rows
 local head=plain and ink("DeltaSim",F.gold).."   " or V.sign.." "
 local favorite=verdict.favorite and "   "..ink(T("tip.favorite"),F.gold) or ""
 local first=verdict.best and rows[verdict.best] or rows[1]
 if not (first.delta or first.facts) then
  -- One line for a refusal or a wait shared by every slot, then what each slot adds.
  local waiting=verdict.status=="pending" and not verdict.cause
  if not plain then out[1]=rule(WIDE) end
  out[#out+1]=head..ink(V.label(verdict)..(waiting and "…" or ""),F.gold)..favorite
  if waiting and verdict.context and S.live and not S.facts.available() and not plain then
   -- The answer takes these places: the tooltip does not grow under the eyes.
   out[#out+1]=V.gauge(nil,WIDE)
   out[#out+1]=ink(T("tip.running",T("tip.in."..verdict.context.key)),F.dim)
  end
  for _,text in ipairs(verdict.reasons) do out[#out+1]=ink(text,F.dim) end
  for _,v in ipairs(#rows>1 and rows or {}) do
   for _,text in ipairs(v.reasons) do
    local seen=false
    for _,known in ipairs(verdict.reasons) do if known==text then seen=true end end
    if not seen then out[#out+1]=ink(slots[v.slot],F.ink).."   "..ink(text,F.dim) end
   end
  end
  local at=#out+1
  V.outfits(out,item,WIDE,expand,plain)
  return out,at
 end
 local order={first}
 for _,v in ipairs(rows) do if v~=first then order[#order+1]=v end end
 local heads,width,leads={},WIDE,{}
 for j,v in ipairs(order) do
  local text,face=V.phrase(v,verdict.required)
  local left,right=ink(text,face=="none" and F.dim or F.gold)
  -- The slot that refuses the piece says why.
  if not v.delta and not v.facts and v.reasons[1] then left=ink(v.reasons[1],F.dim) end
  if #rows>1 then left=ink(slots[v.slot],F.ink).."   "..left end
  if j==1 then left=head..left end
  if v.delta and v.status~="equal" then right=ink(expand and V.amount(v) or short(v),F.tone[face]) end
  local lead=not plain and V.lead(v)
  if lead then right,leads[v]=ink(S.facts.cell(lead).text,F.tone[V.tone(v)]),not expand and lead or nil end
  local a,b=measure(left),right and measure(right)
  if a then width=math.max(width,math.ceil(a+(b and b+GAP or 0))) end
  heads[j]={left,right}
 end
 if not plain then out[1]=rule(width) end
 local told={}
 for j,v in ipairs(order) do
  local left,right=heads[j][1],heads[j][2]
  local gauged=j==1 and (v.delta or v.tilt)
  out[#out+1]=join(left..(j==1 and not gauged and favorite or ""),right,not plain and width)
  if gauged then
   if not plain then out[#out+1]=V.gauge(v,width) end
   local note=not brief and (v.delta and precision(v,verdict.context) or V.unsure(v)) or nil
   if note then out[#out+1]=ink(note,F.dim)..favorite elseif favorite~="" then out[#out+1]=favorite:gsub("^ +","") end
   if v.least and not brief then out[#out+1]=ink(T("tip.least"),F.dim) end
   if v.partial and v.delta and not brief then out[#out+1]=ink(T("tip.partial"),F.tone.same) end
  end
  if v.facts and not brief then factLines(out,v,leads[v],expand or plain) end
  if expand and (v.delta or v.facts) then detail(out,v,#rows<2,told) end
 end
 local later=verdict.ahead
 -- A piece worth keeping for level 60 is not to be sold: the only thing said beside the answer.
 if brief then
  if later and later.keep then out[#out+1]=ink(T("sixty.keep"),F.gold) end
  local at=#out+1
  V.outfits(out,item,width)
  return out,at
 end
 local dressed=V.outfits(out,item,width,expand,plain)>0
 local other=not dressed and not later and S.roles.also(item,verdict)
 if other then out[#out+1]=ink(T("roll.also",T("side."..other)),F.gold) end
 if later then
  local text,color=V.ahead(later,#rows>1)
  out[#out+1]=ink(text,color)
  if later.keep then out[#out+1]=ink(T("sixty.keep"),F.gold) end
  if expand then
   for _,line in ipairs(V.supposed(later)) do out[#out+1]=ink(line,F.dim) end
   if later.row.samples then out[#out+1]=ink(T("tip.samples",later.row.samples),F.dim) end
   if later.row.least then out[#out+1]=ink(T("tip.least"),F.dim) end
  end
 end
 -- Whose answer it is. Two classes have a single role, and nothing to say.
 local role=expand and S.roles.now
 if role then out[#out+1]=ink(T("tip.role."..S.roles.why,role.name),S.roles.why=="first" and F.tone.same or F.dim) end
 if expand and verdict.delta then
  if verdict.context then
   out[#out+1]=ink(T("tip.context",S.context.label(verdict.context,true)),F.dim)
   for _,text in ipairs(verdict.context.warnings) do out[#out+1]=ink(text,F.tone.same) end
  elseif verdict.profile then out[#out+1]=ink(T("tip.profile",verdict.profile),F.dim) end
 end
 return out
end
-- Chat report for /dsim verdict. Prints locally and never sends a message.
function V.command(arg)
 local function say(text) print("|cffffd100DeltaSim|r "..text) end
 arg=arg or ""
 local id=tonumber(arg) or tonumber(arg:match("item:(%d+)"))
 local item=id and S.loot.parse(arg:find("item:",1,true) and arg or "item:"..id)
 if not item then say(arg=="" and T("command.verdict") or T("command.verdictUnknown"));return end
 local function report()
  for _,line in ipairs(V.lines(item,V.current(item),true,true)) do print(line) end
 end
 local _,_,blocked=S.method()
 if blocked or S.busy then report();return end
 -- Sixty fights, like a click in the bags. The report follows the last one.
 item.report=report
 S.loot.calculate(item,60)
 if not S.busy then item.report=nil;report() end
end
