-- One reading of a comparison for the Essentiel view, the tooltips and the chat report.
-- V.row, V.item and V.value are pure: they read their arguments, apply the rules of
-- Insights and return plain tables. Numbers stay raw and an unknown field stays absent.
local S,M=DeltaSim,DeltaSimProfiles
local T,slots=S.text,M.slotNames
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
  v.causes,v.beside,v.called=row.causes,row.beside,row.called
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
 -- A percentage of zero or of a negative base would mean nothing, and one of a percentage nothing more.
 if v.base and v.base>0 and S.measure~="hold" then v.percent=100*v.delta/v.base end
 return v
end
local headline={"delta","margin","samples","base","value","percent","direction","settled","cause"}
local rank={pending=1,stopped=2,unavailable=3,missing=4,unusable=5}
-- With two slots, the one where the piece reads best comes first.
local order={gain=1,mixed=2,effect=2,type=3,armor=3,aside=4,equal=4,loss=5}
local function place(v) return order[v.direction or v.open] or 6 end
-- Below level 60: what the items alone say. No unit, no number that sums them up.
-- plan comes from Facts.plan. required is the level the client asks, when it is known.
local function factual(item,plan,required)
 local out={id=item.id,key=item.key,method="facts",partial=false,rows={},reasons={},warnings={},level=plan.level,required=required}
 local locked=required~=nil and plan.level~=nil and required>plan.level
 local first
 for j,row in ipairs(plan.rows) do
  local v={slot=row.slot,method="facts",partial=false,reasons={},warnings={},remarks={},old={id=row.old}}
  -- What explains the number is no doubt about it: the tooltip writes it in grey.
  local function remark(text) add(v.warnings,text);v.remarks[text]=true end
  if row.error then refuse(v,row.code or "equip",row.error)
  else
   v.facts,v.direction,v.open,v.mate,v.hands,v.swap,v.unshielded=row.list,row.direction,row.open,row.mate,row.hands,row.swap,row.unshielded
   v.close,v.unread,v.uncounted=row.close,row.unread,not row.told and row.beyond or nil
   -- The effect of a piece that has nothing else, in one sentence (Path.lua).
   v.tells=S.texts["relic."..item.id]
   -- What an effect is worth, when somebody measured it, instead of the bare word that there is one (Facts.lua). trait: one
   -- word for the column of the chart, this weapon has something that its numbers do not say: first of all, for a Rogue, that
   -- it is a dagger or that it is not.
   local worth=not row.swap and S.facts.effect(item.id)
   v.told,v.craft=row.told or row.beyond,row.craft
   v.trait=row.swap and T("cell.swap."..row.swap) or worth and T("cell.effectOf",S.facts.number(worth)) or item.info.low and S.roles.silent and S.roles.silent(item.id) and T("cell.effect") or row.craft and T("cell.craft") or nil
   v.traitBrief,v.traitShort=worth and T("brief.effectOf",S.facts.number(worth)) or nil,worth and T("short.effectOf",S.facts.number(worth)) or nil
   v.enchant,v.enchantId,v.lost,v.sets,v.mobs=clean(row.enchantName),row.ench,clean(row.enchantLost),row.setChanges,row.mobNotes
   if locked then
    v.status,v.cause="unusable","level_item"
    v.tilt,v.weighed=not row.untrained and row.direction~="equal" and row.tilt or nil,row.weighed
    v.beside=row.list.fights and row.list.fights.beside -- a piece for later has the same two sides
    add(v.reasons,T("reason.level_item",required,plan.level))
    add(v.reasons,row.untrained)
    if v.uncounted then remark(v.uncounted) end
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
    if v.craft then remark(v.craft) end
    if v.told then remark(v.told) end
    if row.plain then v.plain=true;remark(T("fact.plain")) end
    local fights=row.list.fights
    local rare=fights and not fights.side and S.beta.rare(item.id)
    v.beside=fights and fights.beside
    if rare then remark(T("beta.rare",rare)) end
    if fights and fights.torn and row.open=="mixed" then remark(T("beta.torn"..(fights.better or ""))) end
    add(v.warnings,T(fights and S.facts.said("beta.limit",fights) or "fact.limit"))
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
  if S.shares then S.shares.piece[v]=item end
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
 return {method=method,unit=unit,unavailable=blocked,context=S.context.current(),profile=S.ep and S.ep.profile().description or nil}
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
 if v.unshielded then return T("fact.unshielded") end
 if v.swap then return T("fact.swap."..v.swap) end
 local job,hold,flow=S.path.sides(v.facts)
 local heals=S.path.job()=="heal"
 -- "Better for healing" over a number that says less healing would say two things at once: a trade-off, and no more.
 local fights=v.facts and v.facts.fights
 local told=fights and ((fights.side or "kill")==S.path.job() and job or fights.side=="hold" and hold)
 if told=="gain" and fights.delta<0 or told=="loss" and fights.delta>0 then return end
 -- Three points of armor are no reason beside twelve of Intellect: the side that weighs the most gives its name.
 if heals and flow and flow~="both" and job and job~="both" and flow~=job then
  local much={hold=0,mana=0}
  for _,fact in ipairs(v.facts) do local side=S.path.side(fact);if much[side] then much[side]=much[side]+math.abs(fact.weight or 0) end end
  if hold==nil or hold==job or hold=="both" or much.mana>=much.hold then return T(job=="gain" and "fact.healsMore" or "fact.healsLonger") end
 end
 -- A side that weighs next to nothing is not one: five points of armor do not help a healer hold.
 if heals and hold then
  local weight={}
  for _,fact in ipairs(v.facts) do local side=S.path.side(fact);weight[side]=(weight[side] or 0)+math.abs(fact.weight or 0) end
  if (weight.hold or 0)<.1*math.max(weight.heal or 0,weight.mana or 0) then return end
 end
 if job=="gain" and hold=="loss" then return T(heals and "fact.heals" or "fact.kill") end
 if job=="loss" and hold=="gain" then return T(heals and "fact.holds" or "fact.hold") end
end
-- Which way a trade-off leans for this class at this level. Only its label says so: the measure sorts pieces and is no
-- verdict (S.path.balance), so the answer stays a trade-off.
function V.lean(v)
 if v.open~="mixed" or v.hands or not (v.facts or v.list) then return end
 local t=v.tilt
 if t then
  local share,fights=t.gap/math.max(1e-9,(t.high-t.low)/2),v.facts and v.facts.fights
  -- "Leaning towards" over a number of the other sign would say two things at once.
  if fights and share*fights.delta<0 then return end
  return share>=.3 and "for" or share<=-.3 and "against" or nil
 end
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
 return (word==T("answer.check") or word==T("answer.read") or word==T("answer.readMine")) and "check" or (word==T("answer.mixed") or word==T("answer.trade")) and "mixed" or face
end
local comma=S.comma
-- Gains and losses whose number is sure: what pulls the other way, in a few words. "Uncertain" beside "+0.7 DPS" says that DeltaSim doubts its own
-- number. It does not: he chooses.
function V.traded(v)
 local fights=v.facts and v.facts.fights
 if v.open~="mixed" or v.close or v.unread or v.swap or v.hands or not fights or fights.torn or math.abs(fights.delta)<=fights.margin then return end
 if v.unshielded then return fights.delta>0 and T("brief.unshielded") or nil end
 local one=V.heaviest(v.facts,fights.delta>0 and -1 or 1)
 return one and S.facts.cell(one).text or nil
end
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
  if v.unread then return "same",T(v.unread=="new" and "answer.read" or "answer.readMine") end
  return "same",T(v.open~="mixed" and "answer.check" or v.close and "answer.close" or V.traded(v) and "answer.trade" or "answer.mixed")
 end
 if not v.delta then return "none",T("answer.unknown") end
 if v.partial then return "same",T("answer.check") end
 -- A simulated gap without its margin, or inside it, never becomes a yes or a no.
 if (v.unit=="DPS" or S.measure and v.unit==S.unit) and not (v.margin and v.samples and v.samples>1) then return "none",T("answer.unknown") end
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
 local visual=names.ask(name)
 return S.sourceName(name,visual),visual
end
-- The picture of a technique or of a piece, a name of file or a number. Nil when nothing tells it.
local function face(v)
 local tex=v.picture or v.icon
 if not tex and v.spell and C_Spell and C_Spell.GetSpellTexture then tex=C_Spell.GetSpellTexture(v.spell) end
 if not tex and v.id and C_Item and C_Item.GetItemIconByID then tex=C_Item.GetItemIconByID(v.id) end
 return tex~=0 and tex or nil
end
function V.sources(v)
 if not v.causes or not v.margin or math.abs(v.delta)<=v.margin then return end
 local way,gap,out,sum=v.delta>0 and 1 or -1,math.abs(v.delta),{},0
 local function say(c) local name,visual=source(c[1]);out[#out+1]={name=name,delta=c[2],icon=face(visual),spell=not c[1]:find("^Extra Attack") and visual.spell or nil} end
 for _,c in ipairs(v.causes) do if #out<2 and c[2]*way>=.2*gap then say(c);sum=sum+c[2]*way end end
 -- "Mostly" is half of the gap at least. When the ones named bring more than the whole, something else paid for it.
 if sum<.5*gap then return end
 if sum>1.25*gap then
  local cost
  for _,c in ipairs(v.causes) do if c[2]*way<0 and (not cost or c[2]*way<cost[2]*way) then cost=c end end
  if cost and math.abs(cost[2])>=.2*gap then say(cost) end
 end
 return out
end
function V.because(v)
 local out=V.sources(v)
 if not out then return end
 for j,c in ipairs(out) do out[j]=c.name.."\194\160"..comma(string.format(math.abs(c.delta)<9.95 and "%+.1f" or "%+.0f",c.delta)) end
 return T("tip.because",#out>2 and table.concat(out,", ") or table.concat(out,T("tip.and")))
end
-- What the answer pays for, or brings along, for who asks for the details: "+35 TPS   ·   -4 DPS". A gap within its margin is not told.
function V.measures(v)
 local out,list={},{}
 for _,one in ipairs(v.beside or {}) do
  if math.abs(one.delta)>math.max(.05,one.margin) then
   local text=string.format("%+."..S.digits(one.delta).."f",one.delta)
   text=one.word=="hold" and S.percent(text) or one.word=="lasts" and string.format("%+.0f s",one.delta) or comma(text)
   out[#out+1]=T("beside."..one.word,text);list[#list+1]={word=one.word,delta=one.delta,text=text}
  end
 end
 return out[1] and table.concat(out,"   ·   ") or nil,list
end
-- "Mais -12 % de menace": the worst of what a better piece costs, under the shortest answer, when it is worth a second thought. Damage
-- is most of the threat of a tank: a weapon that costs both says the threat, which he lives by.
local DEAR=5
-- A new type of weapon whose skill is far behind: a gain supposes a full one, and says so. So does what he loses until then, when it is much.
local WEAK=40
function V.unready(item,v)
 local info=DeltaSimCatalog.items[item.id]
 if V.answer(v)~="up" or not v.slot or not (info and info.low) then return end
 local low=S.facts.behind({[v.slot]=item.id})
 local worn=low and S.facts.skill(DeltaSimCatalog.items[S.live.gear[v.slot]])
 if not low or worn and worn.name==low.own.name then return end
 return T(not info.ranged and S.facts.early(low.own)>=WEAK and "skill.weak" or "skill.raise",low.own.name,low.own.rank,low.own.max)
end
function V.price(v)
 -- Nothing threatens him with either piece: that is why both are worth the same (Foe.lua, SAFE).
 if S.measure=="hold" and v.margin and v.base and v.value and math.min(v.base,v.value)>=DeltaSimFoe.SAFE then return T("safe.hold") end
 if V.answer(v)~="up" then return end
 if V.against(v) then
  local fights=v.facts.fights
  return -fights.delta>fights.margin and T("price.fights",S.facts.cell(fights).text) or nil
 end
 local worst,threat
 for _,one in ipairs(v.beside or {}) do
  if -one.delta>one.margin and one.share<=-DEAR then
   if one.word=="threat" then threat=one end
   if not (worst and worst.share<=one.share) then worst=one end
  end
 end
 if worst and worst.word=="damage" then worst=threat or worst end
 return worst and T(worst.word=="hold" and v.called and "price.called" or "price."..worst.word,S.percent(string.format("%.0f",worst.share))) or nil
end
-- What stands beside a number: an effect that nobody counts, or the hand of the shield (Roles.lua), said as it is.
function V.beside(v)
 local key=v.least and "tip.least" or v.partial and v.delta and "tip.partial"
 local note=v.warnings[1]
 local called=T("warn.creature")
 if key and note and note:sub(-#called)==called then return T("tip.creature") end
 return key and ((note==T("fact.hands") or note==T("fact.unshielded")) and note or T(key)) or nil
end
-- What half of the gauge stands for: five percent of the worn damage, more when the gap is wider.
function V.span(v)
 return math.max(1,.05*S.scale(math.abs(v.base or 0)),(math.abs(v.delta or 0)+(v.margin or 0))*1.06)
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
-- The one that weighs the most on one side, 1 or -1, or on both, 0. The fights are not one of them. own: without the blows of who holds or
-- heals, that never turn his answer round (Path.lua).
local function heaviest(facts,way,own)
 local best,most=nil,0
 for _,fact in ipairs(facts) do
  local n=not (own and facts.fights and facts.fights.side and S.path.side(fact)=="kill") and fact.weight and (way==0 and math.abs(fact.weight) or fact.weight*way) or 0
  if n>most then best,most=fact,n end
 end
 return best,most
end
V.heaviest=heaviest
-- A sure answer that its statistics carry, not its fights: "better, -0.3 DPS" would say two things at once, and "better, +0.1 DPS" within 0.2
-- would name what has no part in it. What carries it stands first, and what the fights say is told under it.
function V.against(v)
 local fights=v.tilt and v.facts and v.facts.fights
 local way=v.direction=="gain" and 1 or v.direction=="loss" and -1
 if not fights or not way then return false end
 if fights.delta*way<0 then return true end
 local _,most=heaviest(v.facts,way,true)
 return math.abs(fights.delta)<=fights.margin and most>(fights.weight or 0)*way
end
-- Its fights then say the same of both pieces, as far as they can tell.
local function even(v,fights) return still(fights) or math.abs(fights.delta)<=fights.margin and V.against(v) end
V.even=even
-- The colour of the number of the fights: the one of the answer, unless they do not carry it.
function V.shade(v)
 if not V.against(v) then return V.tone(v) end
 local fights=v.facts.fights
 return even(v,fights) and "same" or fights.delta>0 and "up" or "down"
end
-- The number that weighs the most on the side of an answer without a fight: it stands where the DPS would.
-- any: an uncertain answer has one too, on whichever side.
function V.lead(v,any)
 local fights=v.tilt and v.facts and v.facts.fights
 if fights and not still(fights) and not V.against(v) then return fights end
 local way=v.tilt and v.facts and (v.direction=="gain" and 1 or v.direction=="loss" and -1 or any and v.open=="mixed" and 0)
 return way and (heaviest(v.facts,way,way~=0) or heaviest(v.facts,way)) or fights or nil
end
-- Under a bar without a number: what makes an answer uncertain. Nothing under one that is sure.
function V.unsure(v)
 local fights=v.facts and v.facts.fights
 if fights then
  local text=T(S.facts.said(even(v,fights) and "beta.even" or "beta.within",fights),S.facts.within(fights))
  -- "Trade-off" is the first word already: only what it leans to, or what it is better at, adds something.
  local more=v.open=="mixed" and (V.sides(v) or V.reading(v))
  return more and more~=T("fact.mixed") and more.."   ·   "..text or text
 end
 if v.open=="mixed" then return V.sides(v) or V.reading(v) end
end
function V.amount(v,digits)
 if not v.delta then return end
 local amount,color=S.deltaDisplay(v.delta,digits)
 return amount.." "..v.unit,color
end

-- Where a number comes from, for the "?" beside it: what was compared, in which fight, how sure it is,
-- and how close this engine is to WoWSims for the class of the player.
-- later is the reading at level 60 that stands beside an answer below it.
function V.origin(v,later)
 local out={T("origin.title")}
 local function add(key,...) out[#out+1]=T("origin."..key,...) end
 -- The piece on trial has the enchant of the one it replaces.
 local function charm() if v.lost then add("enchantLost",v.lost) elseif v.enchant then add("enchant",v.enchant) end end
 if v.view or not v.delta then add("facts");if v.facts and v.facts.fights then add(S.facts.said("beta",v.facts.fights)) else if v.tilt then add("bar") end;out[#out+1]=S.beta.hint() end;charm()
 elseif S.ep then add("score");add("scoreWhy")
 else
  add("fights",v.samples or 0);charm()
  local c=S.context.current()
  if c then add("context",S.context.label(c,true)) end
  local buffs,drinks,group,bags=S.context.helped()
  add(buffs+drinks>0 and "with" or "without",group,bags)
  if v.margin and v.margin>0 then
   local digits="%+."..S.digits(v.margin).."f"
   add("margin",S.written(digits:format(v.delta-v.margin)),S.written(digits:format(v.delta+v.margin)))
  end
  local proof=DeltaSimProof and DeltaSimProof[S.beta.who() or ""]
  -- A tank has his own, for what he asks (tools/proof.py).
  if DeltaSimProof and S.mana and S.mana.aims and S.roles.now.side=="hold" then proof=DeltaSimProof[S.class.key..".tank"];proof=proof and (proof[S.mana.aim()] or proof) end
  if proof then
   local several=c and c.targets>1
   if S.measure=="heal" then several=S.sheet and S.sheet.options.group end -- how many he heals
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
-- required is the level of an item asked for later. brief: "Mieux", when what stands beside says better than what.
function V.phrase(v,required,brief)
 local face,word=V.answer(v)
 if v.cause=="level_item" then return T("tip.later",required),face end
 if v.cause=="untrained" then return v.reasons[1],face end
 if v.open=="type" then return T("tip.type"),face end
 if v.unread and brief then return word,face end
 if v.open=="aside" or v.open=="armor" or v.open=="effect" then return V.reading(v),face end
 if V.sides(v) and not v.tilt then return V.sides(v),face end
 if face=="none" then return v.delta and v.status~="stopped" and word or V.label(v),face end
 if v.status=="preview" and not v.settled then return T("tip.preview"),face end
 if v.partial and not v.facts then return word,face end
 -- An empty place is said: that is why the gap is wide.
 local against=V.traded(v)
 if brief and against then return word.." · "..against,face end
 if brief and v.old and v.old.id then return face=="up" and T("outfit.gain") or word,face end
 if v.unread then return word,face end
 local key=face=="up" and "better" or face=="down" and "worse" or v.close and "close" or against and "trade" or v.open=="mixed" and "mixed" or v.direction=="equal" and "same" or "close"
 return S.elide(T("tip."..key,S.yours(v.slot,v.old and v.old.id))),face
end
-- Whole numbers from ten on, unless rounding would let the margin catch up with the gap.
local function digits(v)
 local gap,margin=math.abs(v.delta),v.margin
 if not margin or gap<10 then return 1 end
 local a,b=tonumber(string.format("%.0f",gap)),tonumber(string.format("%.0f",margin))
 return (a>b)==(gap>margin) and 0 or 1
end
local function short(v) return (V.amount(v,digits(v)):gsub("[.,]0([ %%])","%1")) end
V.digits,V.short=digits,short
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
