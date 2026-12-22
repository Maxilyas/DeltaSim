-- One reading of a comparison for the Essentiel view, the tooltips and the chat report.
-- V.row, V.item and V.value are pure: they read their arguments, apply the rules of
-- Insights and return plain tables. Numbers stay raw and an unknown field stays absent.
local S,M=DeltaSim,DeltaSimProfiles
local T=S.text
local V={statuses={"gain","loss","equal","uncertain","partial","stopped","preview","pending","unavailable","unusable","missing"}}
S.verdict=V
-- Why a comparison has no number, by the code set where the refusal happens.
local causes={level="unavailable",dual="unusable",talents="missing",sheet="missing",suffix="missing",worn_unknown="missing",
 worn_suffix="missing",enchant_pending="missing",enchant_unknown="missing",engine="missing",
 enchant="unavailable",equip="unusable",build="unusable",stopped="stopped"}
-- The original message is kept when it names the exact rule that refused the item.
local specific={sheet=true,equip=true,build=true}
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
-- r is a plan from Loot.plan, scored or not. row is one of its rows.
-- env.method is "simulation" or "score" and env.unit its unit.
function V.row(r,row,env)
 local v=blank(row.slot,env)
 v.old={id=row.old}
 if row.error then refuse(v,row.code or "equip",row.error);return v end
 if not row.delta then v.status="pending";return v end
 v.delta=row.delta
 v.enchant,v.enchantId=clean(row.enchantName),row.ench
 v.sets,v.mobs=row.setChanges,row.mobNotes
 for _,line in ipairs(row.details or {}) do add(v.reasons,line) end
 if env.method=="score" then
  -- A stat score has no fight sample, so it carries no margin.
  v.base,v.value=r.score,row.score
  v.direction=row.delta>0 and "gain" or row.delta<0 and "loss" or "equal"
  if row.note then v.partial=true;add(v.warnings,row.note) end
  v.status=v.partial and "partial" or v.direction
  v.settled=true
 else
  local I=S.insights
  v.margin,v.samples,v.base,v.value=row.margin,r.n,r.dps,row.dps
  local shared=not r.slotNotes and #r.notes>0
  local _,kind=I.dpsVerdict(row,row.note or shared,r.preview or r.n and r.n<60,r.interrupted)
  local _,direction=I.dpsVerdict(row)
  v.status,v.direction=kind,direction
  if kind=="partial" then
   v.partial=true
   if r.slotNotes then add(v.warnings,row.note)
   else for _,text in ipairs(r.notes) do add(v.warnings,text) end end
  end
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
 local order={gain=1,mixed=2,type=3,armor=3,aside=4,equal=4,loss=5}
 local function place(v) return order[v.direction or v.open] or 6 end
 for j,row in ipairs(plan.rows) do
  local v={slot=row.slot,method="facts",partial=false,reasons={},warnings={},old={id=row.old}}
  if row.error then refuse(v,row.code or "equip",row.error)
  else
   v.facts,v.direction,v.open=row.list,row.direction,row.open
   v.enchant,v.enchantId,v.sets=clean(row.enchantName),row.ench,row.setChanges
   if locked then
    v.status,v.cause="unusable","level_item"
    add(v.reasons,T("reason.level_item",required,plan.level))
   else
    v.status,v.partial="partial",true
    if row.armor then add(v.warnings,T("fact.heavy"..row.armor)) end
    if row.plain then v.plain=true;add(v.warnings,T("fact.plain")) end
    add(v.warnings,T("fact.limit"))
    if required==nil then add(v.warnings,T("fact.requiredUnknown")) end
   end
   for _,fact in ipairs(row.list) do add(v.reasons,S.facts.text(fact)) end
   if #row.list==0 then add(v.reasons,T("fact.none")) end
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
 local row={slot=slot,delta=value.delta,margin=value.margin,dps=value.dps,score=value.score,note=value.note,details=value.details}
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
 if S.insights.has(item.id) then v.favorite=true end
 return v
end
function V.current(item,env)
 return V.of(item,item.result or S.auto and S.auto.cached(item.key),env)
end

-- Text for a verdict, with the words of the Essentiel view. The keys are in Texts.lua.
local scored={gain=true,loss=true,equal=true,partial=true}
-- What the numbers say on their own, whatever the level the piece asks for.
function V.reading(v)
 if v.open=="guard" then return T("fact.guard."..v.direction) end
 return T("fact."..(v.direction or v.open or "mixed"))
end
function V.label(v)
 if v.method=="facts" and v.facts then
  if v.cause=="level_item" then return T("fact.later") end
  return V.reading(v)
 end
 return T((v.method=="score" and scored[v.status] and "status.score." or "status.")..v.status)
end
local function comma(text) return (text:gsub("%.",",")) end
-- The answer before the numbers: which stone, and one or two words. Never more certain than the
-- verdict itself: a gain that its margin can cancel is "too close", a partial one is "to check".
function V.answer(v)
 if not v or v.status=="pending" or v.status=="stopped" then return "none",T("answer.wait") end
 if v.cause=="level_item" then return "none",T("answer.later") end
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
-- What half of the gauge stands for: five percent of the worn damage, more when the gap is wider.
function V.span(v)
 return math.max(1,.05*math.abs(v.base or 0),(math.abs(v.delta or 0)+(v.margin or 0))*1.06)
end
function V.amount(v)
 if not v.delta then return end
 local amount,color=S.deltaDisplay(v.delta)
 return comma(amount).." "..v.unit,color
end
local tint={gain="00ff00",loss="ff3333",equal="9cb2ca",uncertain="f1c575",partial="f1c575",stopped="f1c575",
 preview="f1c575",pending="f1c575",unusable="b3a3ff",missing="b3a3ff",unavailable="b3a3ff"}
local function phrase(v)
 local text="|cff"..tint[v.status]..V.label(v).."|r"
 local amount,color=V.amount(v)
 if amount and v.status~="equal" then text=text.."   |cff"..color..amount.."|r" end
 return text
end
local function detail(out,v)
 local function quiet(text) out[#out+1]="|cff9cb2ca"..text.."|r" end
 if v.margin and v.samples then quiet(T("tip.margin",comma(string.format("%.1f",v.margin))).."   ·   "..T("tip.samples",v.samples)) end
 if v.delta and v.method=="simulation" then quiet(T("tip.enchant",v.enchant or T("tip.noEnchant"))) end
 if v.direction=="uncertain" then quiet(T("reason.uncertain")) end
 if v.method=="score" and v.delta then quiet(T("reason.score")) end
 for _,text in ipairs(v.warnings) do out[#out+1]="|cfff1c575"..text.."|r" end
 for _,line in ipairs(v.reasons) do out[#out+1]=line end
 for _,line in ipairs(v.mobs or {}) do quiet(line) end
 for _,line in ipairs(v.sets or {}) do out[#out+1]=line end
end
-- Stat differences of one slot, three to a line, colored by sign.
local shade={gain="00ff00",loss="ff3333",equal="9cb2ca"}
local function factLines(out,v,expand)
 local parts={}
 for _,fact in ipairs(v.facts) do
  local color=(fact.neutral or not fact.delta) and "9cb2ca" or fact.delta>0 and "00ff00" or "ff3333"
  parts[#parts+1]="|cff"..color..S.facts.text(fact).."|r"
 end
 for i=1,#parts,3 do out[#out+1]=table.concat(parts,"   ",i,math.min(i+2,#parts)) end
 if v.cause=="level_item" then out[#out+1]="|cffb3a3ff"..v.reasons[1].."|r" end
 if expand then
  if v.enchant then out[#out+1]="|cff9cb2ca"..T("fact.enchant",v.enchant).."|r" end
  for _,line in ipairs(v.sets or {}) do out[#out+1]=line end
  for _,text in ipairs(v.warnings) do out[#out+1]="|cfff1c575"..text.."|r" end
 end
end
local function factTitle(v)
 local color=v.cause=="level_item" and "b3a3ff" or shade[v.direction] or "f1c575"
 return "|cff"..color..V.label(v).."|r"
end
-- Short form: verdict, difference and slot. With expand: reasons, limits and context.
function V.lines(item,verdict,expand)
 local title="|cff54f2dcDeltaSim|r   ·   "
 local slots=M.slotNames
 local out={}
 if verdict.method=="facts" then
  local favorite=verdict.favorite and "   |cffffd27a"..T("tip.favorite").."|r" or ""
  local rows=verdict.rows
  if #rows<2 then
   local v=rows[1]
   out[1]=title..(v.facts and factTitle(v) or "|cff"..tint[v.status]..V.label(v).."|r").."   ·   "..slots[v.slot]..favorite
   if v.facts then factLines(out,v,expand) else for _,text in ipairs(v.reasons) do out[#out+1]="|cffb3a3ff"..text.."|r" end end
  else
   out[1]=title..T("fact.title")..favorite
   for _,v in ipairs(rows) do
    out[#out+1]="|cffbfcde0"..slots[v.slot].."|r    "..(v.facts and factTitle(v) or "|cffb3a3ff"..(v.reasons[1] or V.label(v)).."|r")
    if v.facts then factLines(out,v,expand) end
   end
  end
  return out
 end
 local rows=verdict.rows
 local numbers=verdict.delta~=nil
 local favorite=verdict.favorite and "   |cffffd27a"..T("tip.favorite").."|r" or ""
 if not numbers then
  -- One line for a refusal or a wait shared by every slot, then what each slot adds.
  out[1]=title..phrase(verdict)..(#rows<2 and "   ·   "..slots[verdict.slot] or "")..favorite
  for _,text in ipairs(verdict.reasons) do out[#out+1]="|cffb3a3ff"..text.."|r" end
  for _,v in ipairs(#rows>1 and rows or {}) do
   for _,text in ipairs(v.reasons) do
    local seen=false
    for _,known in ipairs(verdict.reasons) do if known==text then seen=true end end
    if not seen then out[#out+1]="|cffbfcde0"..slots[v.slot].."|r    |cffb3a3ff"..text.."|r" end
   end
  end
 elseif #rows<2 then
  out[1]=title..phrase(verdict).."   ·   "..slots[verdict.slot]..favorite
  if expand then detail(out,rows[1]) end
 else
  out[1]=title..phrase(verdict).."   ·   "..slots[verdict.slot]..favorite
  for _,v in ipairs(rows) do
   local text=phrase(v)
   if not v.delta and v.reasons[1] then text=text.."   |cffb3a3ff"..v.reasons[1].."|r" end
   out[#out+1]="|cffbfcde0"..slots[v.slot].."|r    "..text
   if expand and v.delta then detail(out,v) end
  end
 end
 if expand and numbers then
  if verdict.context then
   out[#out+1]="|cff9cb2ca"..T("tip.context",S.context.label(verdict.context,true)).."|r"
   for _,text in ipairs(verdict.context.warnings) do out[#out+1]="|cfff1c575"..text.."|r" end
  elseif verdict.profile then out[#out+1]="|cff9cb2ca"..T("tip.profile",verdict.profile).."|r" end
 end
 if S.planner and numbers and item.info then
  local duo=S.planner.hint(item,expand)
  if duo then out[#out+1]="|cffffd27a"..duo.."|r" end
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
  for _,line in ipairs(V.lines(item,V.current(item),true)) do print(line) end
 end
 local _,_,blocked=S.method()
 if blocked or S.busy then report();return end
 -- Sixty fights, like a click in the bags. The report follows the last one.
 item.report=report
 S.loot.calculate(item,60)
 if not S.busy then item.report=nil;report() end
end
