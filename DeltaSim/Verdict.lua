-- One reading of a comparison for the Essentiel view, the tooltips and the chat report.
-- V.row, V.item and V.value are pure: they read their arguments, apply the rules of
-- Insights and return plain tables. Numbers stay raw and an unknown field stays absent.
local S,M=DeltaSim,DeltaSimProfiles
local T=S.text
local V={statuses={"gain","loss","equal","uncertain","partial","stopped","preview","pending","unavailable","unusable","missing"}}
S.verdict=V
-- Why a comparison has no number, by the code set where the refusal happens.
local causes={level="unavailable",talents="missing",sheet="missing",suffix="missing",worn_unknown="missing",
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
-- item is an entry from Loot.parse. r is its plan, or nil before any calculation.
-- env.unavailable={code=,text=} when the method refuses this character.
function V.item(item,r,env)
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
 local rank={pending=1,stopped=2,unavailable=3,missing=4,unusable=5}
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
 return {method=method,unit=unit,unavailable=blocked,context=S.context.current(),profile=S.ep and S.ep.profile().name or nil}
end
-- V.of reads exactly the plan it is given, nil meaning that nothing is known yet.
function V.of(item,r,env)
 local v=V.item(item,r,env or V.env())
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
function V.label(v)
 return T((v.method=="score" and scored[v.status] and "status.score." or "status.")..v.status)
end
local function comma(text) return (text:gsub("%.",",")) end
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
-- Short form: verdict, difference and slot. With expand: reasons, limits and context.
function V.lines(item,verdict,expand)
 local title="|cff54f2dcDeltaSim|r   ·   "
 local slots=M.slotNames
 local out={}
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
