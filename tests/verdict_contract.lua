-- The verdict contract on the examples, on live comparisons and through the Essentiel view.
-- Run by tests/display.py after a Rogue login, with `examples` loaded from verdict_examples.lua.
local S,M=DeltaSim,DeltaSimProfiles
local V,I,L=S.verdict,S.insights,S.loot
local known={}
for _,status in ipairs(V.statuses) do known[status]=true end
assert(#V.statuses==11)
local function near(a,b) return type(a)=="number" and type(b)=="number" and math.abs(a-b)<1e-9 end
local function check(got,want,where)
 for k,v in pairs(want) do
  if k=="absent" then
   for _,field in ipairs(v) do assert(got[field]==nil,where.." keeps "..field) end
  elseif k=="rows" then
   assert(#got.rows==#v,where.." rows "..#got.rows)
   for j,row in ipairs(v) do check(got.rows[j],row,where.." row "..j) end
  elseif type(v)=="table" then
   assert(S.same(got[k],v),where.." "..k.." : "..tostring(difference(got[k],v)))
  else
   assert(got[k]==v or near(got[k],v),where.." "..k.." : "..tostring(got[k]).." vs "..tostring(v))
  end
 end
end
local globals=0
for _ in pairs(_G) do globals=globals+1 end
local states={}
for _,x in ipairs(examples) do
 local before=serialize({x.item,x.plan or false,x.env})
 local v=V.item(x.item,x.plan,x.env)
 local again=V.item(x.item,x.plan,x.env)
 -- Pure: same answer twice and arguments left as they were.
 assert(S.same(v,again),x.name)
 assert(serialize({x.item,x.plan or false,x.env})==before,x.name.." changed its arguments")
 check(v,x.expect,x.name)
 assert(known[v.status] and v.id==x.item.id and v.key==x.item.key and v.method==x.env.method and v.unit==x.env.unit,x.name)
 assert(#v.rows==#x.item.slots,x.name)
 for j,row in ipairs(v.rows) do
  assert(known[row.status] and row.slot==x.item.slots[j] and row.unit==x.env.unit and type(row.partial)=="boolean",x.name)
  assert(type(row.reasons)=="table" and type(row.warnings)=="table")
  for _,text in ipairs(row.reasons) do assert(type(text)=="string") end
  for _,text in ipairs(row.warnings) do assert(type(text)=="string") end
  states[row.status]=true
  -- No number without a result, no margin without a fight sample, no percentage without a base.
  if row.delta==nil then assert(row.margin==nil and row.samples==nil and row.percent==nil and row.direction==nil,x.name) end
  if x.env.method=="score" then assert(row.margin==nil and row.samples==nil,x.name) end
  if row.percent then assert(row.base>0 and near(row.percent,100*row.delta/row.base),x.name) end
  if row.margin then
   assert(row.samples and row.samples>0,x.name)
   -- A margin that touches zero never reads as a gain or a loss.
   if math.abs(row.delta)<=row.margin and not (row.delta==0 and row.margin==0) then
    assert(row.direction=="uncertain" and row.status~="gain" and row.status~="loss",x.name)
   end
  end
  if row.partial then assert(row.status=="partial" and #row.warnings>0,x.name) end
  -- Same rule as the expert tab, row by row.
  local source=x.plan and x.plan.rows and x.plan.rows[j]
  if source and source.delta and x.env.method=="simulation" then
   local _,kind=I.summary(x.plan,source)
   assert(row.status==kind,x.name.." "..row.status.." vs "..kind)
  end
 end
 -- The short tooltip names the verdict, the difference and the slot.
 local lines=V.lines(x.item,v,false)
 assert(lines[1]:find(V.label(v),1,true),x.name.." "..lines[1])
 if v.delta and v.status~="equal" then assert(lines[1]:find(V.amount(v),1,true),x.name) end
 if v.delta then
  assert(lines[1]:find(M.slotNames[v.slot],1,true) and #lines==(#v.rows>1 and 1+#v.rows or 1),x.name.." "..#lines)
  for _,line in ipairs(lines) do assert(not line:find("±",1,true) and not line:find("combats",1,true),line) end
  local long=table.concat(V.lines(x.item,v,true),"\n")
  if x.env.method=="simulation" then assert(long:find("± ",1,true) and long:find(v.samples.." combats",1,true),long)
  else assert(not long:find("±",1,true) and not long:find("combats",1,true) and long:find("Statistiques seules",1,true),long) end
  for _,text in ipairs(v.warnings) do assert(long:find(text,1,true),x.name) end
 else
  for _,text in ipairs(v.reasons) do assert(table.concat(lines,"\n"):find(text,1,true),x.name) end
 end
end
for status in pairs(known) do assert(states[status],"no example for "..status) end
local now=0
for _ in pairs(_G) do now=now+1 end
assert(now==globals,"the contract wrote a global")

-- Live comparisons: the numbers are those of the plan and the status that of Insights.
DeltaSimDB.iterations=60
SlashCmdList.DELTASIM("expert");mockDrain(60000)
local env=V.env()
assert(env.method=="simulation" and env.unit=="DPS" and env.context and not env.unavailable)
local compared=0
for _,item in ipairs(L.bags) do
 local r=item.result
 local v=V.current(item)
 assert(S.same(v,V.item(item,r,env)) and v.context.key==S.context.current().key)
 for j,row in ipairs(r.rows) do
  local got=v.rows[j]
  if row.delta then
   local _,kind=I.summary(r,row)
   assert(got.status==kind and got.delta==row.delta and got.margin==row.margin and got.samples==r.n and got.value==row.dps and got.base==r.dps)
   assert(near(got.percent,row.percent) and got.enchantId==S.live.ench[row.slot] and got.old.id==S.live.gear[row.slot])
   compared=compared+1
  else assert(got.status=="unusable" or got.status=="missing" or got.status=="unavailable") end
 end
 assert(v.slot==r.best.slot and v.delta==r.best.delta and v.rows[v.best].slot==r.best.slot)
end
assert(compared>=7,compared)
-- The partial hat keeps its limit, on the item and in the long tooltip.
local hat
for _,item in ipairs(L.bags) do if item.id==9492 then hat=V.current(item) end end
assert(hat.status=="partial" and hat.partial and hat.delta and #hat.warnings>0 and hat.direction)
-- /dsim verdict prints the same reading in the chat and leaves the sheet alone.
local sheet,count=M.copy(S.sheet),#printed
SlashCmdList.DELTASIM("verdict "..mockItem(19019));mockDrain(60000)
local report=table.concat(printed,"\n",count+1)
local thunder=V.current(L.parse(mockItem(19019)))
assert(thunder.delta and thunder.samples==60 and report:find(V.label(thunder),1,true) and report:find("60 combats",1,true) and report:find("Contexte",1,true),report)
assert(S.same(S.sheet,sheet) and S.live.gear[16]~=19019)
count=#printed
SlashCmdList.DELTASIM("verdict 9999999")
assert(printed[#printed]:find("absent du catalogue",1,true))
SlashCmdList.DELTASIM("verdict")
assert(printed[#printed]:find("/dsim verdict",1,true))

-- Every example through the Essentiel view of Sanctuary.lua, as page 2 would show it.
local words={gain="Gain probable",loss="Perte probable",equal="Identique",uncertain="Écart incertain",partial="Calcul partiel",
 stopped="Calcul arrêté",preview="Estimation",pending="Calcul en cours",unavailable="Indisponible",unusable="Incompatible",missing="Données manquantes"}
local controller=S.essentialModel
local view={page=2,name="Maxilyas",class="Voleur",level=60,gear=S.sheet.gear,unit="DPS",source=1,first=1,
 navigate=function() end,expert=function() end,setSource=function() end,scroll=function() end,items={}}
function S.essentialModel() return view end
for _,x in ipairs(examples) do
 local v=V.item(x.item,x.plan,x.env)
 local focus=v.rows[v.best or 1]
 for _,row in ipairs(v.rows) do row.selected=row==focus end
 local entry={id=x.item.id,name=x.item.name,caption=M.slotNames[x.item.slots[1]],origin="Sac à dos   ·   case 1",rows=v.rows,focus=focus,tip=v.reasons[1]}
 view.items={entry};view.selected=entry;view.unit=x.env.unit
 for page=1,2 do
  view.page=page
  S.open()
  assert(not S.lastDrawError,x.name.." "..tostring(S.lastDrawError))
  local label=words[focus.status]
  if x.env.method=="score" and focus.status=="gain" then label="Gain en EP" end
  if x.env.method=="score" and focus.status=="loss" then label="Perte en EP" end
  local found=false
  for _,cmd in ipairs(S.layout()) do
   assert(cmd.x>=0 and cmd.y>=0 and cmd.x+cmd.w<=S.extent()+.01 and cmd.y+cmd.h<=select(2,S.extent())+.01,x.name)
   if cmd.k=="label" and cmd.text:find(label,1,true) then found=true end
   -- The view never shows a margin for a score, nor a confident gain for an open result.
   if cmd.k=="label" and x.env.method=="score" then assert(not cmd.text:find("±",1,true),cmd.text) end
   if cmd.k=="label" and #v.rows==1 and focus.status~="gain" then assert(not cmd.text:find("Gain probable",1,true),x.name) end
  end
  assert(found,x.name.." : "..label.." not drawn on page "..page)
 end
end
S.essentialModel=controller
echo("Verdict contract: "..#examples.." examples, 11 states, purity, Insights parity, tooltips, chat report and the Essentiel view OK")
