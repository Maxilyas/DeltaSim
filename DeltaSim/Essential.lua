-- Controller of the Essentiel display. It fills the table that Sanctuary.lua draws
-- (docs/ESSENTIEL.md) from results that already exist. Building the table never
-- starts a calculation. Only a click or a command does.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local L,I,D,V,X=S.loot,S.insights,S.display,S.verdict,S.context
local T=S.text
local E={first={1,1,1},count={0,0,0},hands={}}
S.essential=E
local tabs={1,7,8}
-- The settings are a fourth page without a tab of their own. Any move to another tab closes them.
local function page()
 if E.settings and E.settings.tab~=S.tab then E.settings=nil end
 return E.settings and 4 or S.tab==7 and 2 or S.tab==8 and 3 or 1
end
local function comma(text) return (text:gsub("%.",",")) end
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end

-- Same steps as a tab change in the expert window.
function E.navigate(i)
 if i==4 then S.message=nil;E.settings={tab=S.tab,index=E.settings and E.settings.index or 1};return end
 E.settings=nil
 local tab=tabs[i] or 1
 E.first[i]=1
 if tab==8 then
  if S.tab~=8 or S.planner.mode~=1 then S.planner.select(1) end
  if S.facts.available() then S.planner.message=nil;S.path.open() end
  return
 end
 S.path.stop()
 S.planner.stop()
 S.editSlot=nil;S.tab=tab;S.resetList();S.listPage=1;S.message=nil
 if tab==7 then L.scanBags() end
end
function E.setSource(i)
 E.first[2]=1
 L.setSource(i)
end
function E.scroll(step)
 local p=page()
 E.first[p]=math.max(1,math.min(E.first[p]+step,math.max(1,E.count[p]-5)))
end
local function sourceOf(item)
 for source,list in ipairs({L.bags,L.recent,L.bank}) do
  for _,other in ipairs(list) do if other==item then return source end end
 end
 return 2
end
-- Show a known comparison on the equipment page without computing anything.
function E.open(item)
 E.settings=nil
 S.planner.stop()
 L.source=sourceOf(item);L.pick=item
 S.editSlot=nil;S.tab=7;S.message=nil;E.first[2]=1
end
-- Put a piece on the simulated sheet and its model. Nothing is equipped in game.
function E.preview(item,row)
 if combat() then return end
 local b=M.copy(S.sheet)
 local err=L.swap(b,item,row.slot,row.enchantId)
 if err then S.message=err;return end
 L.pick=item
 S.replace(b)
 S.tab=1;S.editSlot=nil;S.message=T("essential.previewed",item.name)
end
-- Worn equipment only. Talents and preparation stay as the player set them.
function E.reset()
 if combat() or not S.sheet or not S.live then return end
 local b=M.copy(S.sheet)
 for _,key in ipairs({"gear","ench","suffix"}) do b[key]=M.copy(S.live[key]) end
 S.replace(b)
 S.tab=1;S.message=T("essential.restored")
 if not S.ep and not S.profile().error then S.simulate(false,true,true) end
end
local function modified(sheet,live)
 for _,slot in ipairs(M.slots) do
  for _,key in ipairs({"gear","ench","suffix"}) do
   if sheet[key][slot]~=live[key][slot] then return true end
  end
 end
 return false
end
local function slots(sheet,live)
 local out={}
 for _,slot in ipairs(M.slots) do
  local id=sheet.gear[slot]
  local e=M.enchant(sheet,slot)
  local data={id=id,enchantInfo=e}
  if id and id==live.gear[slot] and sheet.ench[slot]==live.ench[slot] and sheet.suffix[slot]==live.suffix[slot] then
   data.inventory=slot
  elseif id then
   data.changed=true;data.slot=slot
   local info=db.items[id]
   -- Same local preview link as the expert sheet. It never goes to chat.
   if info and info.suffix and sheet.suffix[slot] then
    data.previewLink="item:"..id..":"..(e and e.id or "")..string.rep(":",11).."1:"..sheet.suffix[slot]
   end
  elseif live.gear[slot] then data.changed=true end
  out[slot]=data
 end
 return out
end
local function caption(item)
 local first=item.slots[1]
 if #item.slots==1 then return M.slotNames[first] end
 return T(first==11 and "caption.ring" or first==13 and "caption.trinket" or "caption.weapon")
end
-- Clear gains first, then what is still open, then the rest.
local function rank(v)
 if v.method=="facts" then
  if v.cause=="level_item" then return 3 end
  if v.open=="aside" then return 4 end
  return v.status~="partial" and 6 or v.direction=="gain" and 1 or v.direction=="equal" and 4 or v.direction=="loss" and 5 or 2
 end
 if v.delta and not v.partial and v.direction=="gain" then return 1 end
 if v.delta and (v.partial or v.direction=="uncertain") then return 2 end
 if not v.delta and (v.status=="pending" or v.status=="stopped") then return 3 end
 if v.direction=="equal" then return 4 end
 if v.direction=="loss" then return 5 end
 return 6
end
local function order(a,b)
 local x,y=rank(a.verdict),rank(b.verdict)
 if x~=y then return x<y end
 local u,w=a.verdict.delta,b.verdict.delta
 if u and w and u~=w then return u>w end
 -- Without a common number, the piece furthest above the worn one in item level.
 if a.gap and b.gap and a.gap~=b.gap then return a.gap>b.gap end
 return a.index<b.index
end
-- Words and colors of a comparison without a fight, for Sanctuary.lua.
local function present(row,required,reach)
 if row.method~="facts" then return end
 local view={cells={}}
 row.view=view
 if not row.facts then
  view.label,view.tone,view.note=V.label(row),"closed",row.reasons[1]
  return
 end
 for _,fact in ipairs(row.facts) do view.cells[#view.cells+1]=S.facts.cell(fact) end
 view.reading=V.reading(row)
 if row.cause=="level_item" then view.label,view.tone=T("view.required",required),"later"
 elseif reach then view.label,view.tone=T("view.reach",reach),"later"
 else view.label,view.tone=view.reading,row.direction or row.open=="aside" and "equal" or "mixed" end
 if row.open=="armor" or row.plain then view.note=row.warnings[1] end
 if #view.cells==0 then view.note=T("fact.none") end
end
local function wornLevel(slot) return (db.items[S.live.gear[slot]] or {}).ilvl or 0 end
local function itemLevel(item,required)
 local parts={}
 if required and required>1 then parts[1]=T("view.required",required) end
 if item.info.ilvl then parts[#parts+1]=T("view.itemLevel",item.info.ilvl) end
 return table.concat(parts,"   ·   ")
end
local function entry(item,index,env)
 local plan=item.result or S.auto and S.auto.cached(item.key)
 local verdict=V.of(item,plan,env)
 local e={id=item.id,link=item.link,name=item.name,origin=item.origin,caption=caption(item),quality=item.info.q,
  rows={},item=item,plan=plan,verdict=verdict,index=index,tip=verdict.reasons[1]}
 for j,row in ipairs(verdict.rows) do
  if j>2 then break end
  row.old=row.old or {id=S.live.gear[row.slot]}
  row.old.enchantInfo=row.old.id and M.enchant(S.live,row.slot) or nil
  row.plan=plan and plan.rows[j]
  row.choose=function() E.hands[item.key]=row.slot end
  if row.slot==E.hands[item.key] then e.focus=row end
  e.rows[j]=row
  present(row,verdict.required)
 end
 if verdict.method=="facts" then
  e.gap=(item.info.ilvl or 0)-wornLevel(verdict.slot)
  e.infoText=itemLevel(item,verdict.required)
 end
 e.focus=e.focus or e.rows[verdict.best or 1]
 for _,row in ipairs(e.rows) do row.selected=row==e.focus end
 e.open=function() L.select(item) end
 return e
end
-- The same reading for the group loot window, below level 60 only.
function E.facts(item)
 if not item.result or not item.result.facts then return end
 local e=entry(item,1,V.env())
 return e.focus,e.rows
end
local function listed(group)
 local list,seen={},{}
 local env=V.env()
 for index,item in ipairs(group) do
  if not seen[item.key] then seen[item.key]=true;list[#list+1]=entry(item,index,env) end
 end
 table.sort(list,order)
 return list
end
-- What the bags and the bank hold for the front page: clear gains, then what is too close to call.
local function owned()
 local gains,close,better={},{},{}
 -- wait: not compared yet. unknown: compared, and nobody can say.
 local rest={wait=0,unknown=0,total=0}
 local groups={}
 for _,group in ipairs({L.bags,L.bank}) do for _,item in ipairs(group) do groups[#groups+1]=item end end
 for _,e in ipairs(listed(groups)) do
  local place,status=rank(e.verdict),e.verdict.status
  rest.total=rest.total+1
  if place==1 then gains[#gains+1]=e;better[e.focus.slot]=true
  elseif place==2 then close[#close+1]=e
  elseif e.verdict.cause=="level_item" or status=="unusable" then rest.total=rest.total-1
  elseif status=="pending" or status=="stopped" then rest.wait=rest.wait+1
  elseif place==6 then rest.unknown=rest.unknown+1 end
  e.open=function() E.open(e.item) end
 end
 return gains,close,better,rest
end
-- The comparison to show first: the clearest gain, else the player's last pick.
local function highlight()
 local best,picked
 local seen={}
 local env=V.env()
 for _,group in ipairs({L.recent,L.bags,L.bank}) do
  for index,item in ipairs(group) do
   if not seen[item.key] and (item.result or item==L.pick) then
    seen[item.key]=true
    local e=entry(item,index,env)
    if item==L.pick and (e.verdict.delta or e.verdict.method=="facts") then picked=e end
    if rank(e.verdict)==1 and (not best or order(e,best)) then best=e end
   end
  end
 end
 return best or picked,best~=nil
end
local function phrase(verdict)
 local amount=V.amount(verdict)
 return V.label(verdict)..(amount and "   ·   "..amount or "")
end
local function precision(r)
 local margin=comma(string.format("%.1f",1.96*r.stdev/math.sqrt(r.iterations)))
 return T("essential.samples",r.iterations,margin)
end
-- Below level 60 the first panel counts what the bags hold instead of a DPS nobody can check.
local function counts(v)
 local up,trade,later=0,0,0
 for _,e in ipairs(listed(L.bags)) do
  local r=e.verdict
  if r.cause=="level_item" then later=later+1
  elseif r.direction=="gain" then up=up+1
  elseif r.open and r.open~="aside" and not r.direction then trade=trade+1 end
 end
 v.title=T("essential.levelTitle",S.live.level)
 if up>0 then v.headline=T(up>1 and "essential.ups" or "essential.up",up)
 elseif trade>0 then v.headline=T(trade>1 and "essential.trades" or "essential.trade",trade)
 else v.headline=T(#L.bags>0 and "essential.none" or "essential.emptyBags") end
 local parts={}
 if up>0 and trade>0 then parts[1]=T("essential.alsoTrade",trade) end
 if later>0 then parts[#parts+1]=T("essential.alsoLater",later) end
 v.subtitle=#parts>0 and table.concat(parts,"   ·   ") or T("essential.wornReference")
 v.summaryTip=T("essential.levelTip")
 v.heading=T("essential.first")
end
local function result(v,profile,blocked)
 local lines={}
 if blocked and S.facts.available() then counts(v);return end
 if blocked or profile.error then
  v.subtitle=blocked and blocked.text or profile.error
  lines[1]=v.subtitle
  if blocked then lines[2]=T("reason.levelNext") end
 elseif S.ep then
  v.value=profile.score
  v.subtitle=T("essential.score",S.ep.profile().name)
  lines[1]=T("reason.score")
 else
  local r=S.results
  local running=S.busy and not S.comparing
  if r then
   v.value=r.dps
   v.subtitle=r.preview and T("essential.preview",r.iterations) or precision(r)
   lines[1]=v.subtitle
  else v.subtitle=T(running and "essential.busy" or "essential.noResult") end
 end
 for j=1,math.min(4,#(profile.warnings or {})) do
  if profile.warnings[j]~=profile.error then lines[#lines+1]=profile.warnings[j] end
 end
 if #lines>0 then v.summaryTip=table.concat(lines,"\n") end
end
local function context(v,blocked)
 local c=X.current()
 if blocked then
  v.context=T("context.blocked")
  v.contextTip=T("context.blockedTip")
 elseif not c then
  v.context=T("context.scoreLabel",S.ep.profile().name)
  v.contextTip=T("context.score")
 else
  v.context=X.label(c)
  v.contextTip=X.tip(c)
  v.setContext=function()
   if X.cycle() and not S.profile().error then S.simulate(false,true,true) end
  end
 end
end
local function stop() S.stop(T("essential.cancelled")) end
local function contexts(v)
 local c=X.current()
 if not c then return end
 v.contexts={}
 local function choice(key,label,run)
  v.contexts[#v.contexts+1]={label=label,on=c.key==key,tip=X.tip(c),run=function()
   if c.key~=key and run() and not S.profile().error then S.simulate(false,true,true) end
  end}
 end
 for _,key in ipairs({"solo","dungeon","raid"}) do choice(key,T("context."..key),function() return (X.apply(key)) end) end
 if c.key=="custom" or DeltaSimDB.customContext then choice("custom",T("context.own"),function() return X.restore() end) end
end
local function home(v,profile,blocked)
 v.gains,v.close,v.better,v.rest=owned()
 v.missing=not blocked and profile.error or nil
 if not blocked and not v.missing then contexts(v) end
 v.busy=S.busy and not S.comparing or nil
 local pick,gain=highlight()
 v.selected=pick
 if pick then pick.open=function() E.open(pick.item) end end
 if pick and blocked and not gain then v.heading=T("essential.firstOther") end
 local facts=blocked and S.facts.available()
 if not pick then
  local auto=S.auto
  v.empty=T(facts and "essential.emptyFacts" or blocked and "essential.emptyBlocked" or not DeltaSimDB.lootAuto and "essential.emptyManual"
   or auto.total>auto.done and "essential.emptyBusy" or "essential.emptyNone")
 end
 if facts and gain then v.action={label=T("action.upgrade"),tip=pick.name.."\n"..pick.focus.view.label,run=pick.open}
 elseif facts then v.action={label=T("action.path"),tip=T("action.pathTip"),run=function() E.navigate(3) end}
 elseif blocked then v.action={label=T("action.level"),tip=blocked.text}
 elseif profile.error then
  local talents=S.sheet.needsTalents and not next(S.sheet.talents)
  v.action={label=T(talents and "action.talents" or "action.fix"),tip=profile.error,
   run=function() D.advanced(talents and 3 or 1) end}
 elseif S.busy then v.action={label=T("action.stop"),run=stop}
 elseif gain then v.action={label=T("action.upgrade"),tip=pick.name.."\n"..phrase(pick.focus),run=pick.open}
 elseif not S.ep and not S.results then
  v.action={label=T("action.simulate"),tip=T("action.simulateTip"),run=function() S.simulate(false,true) end}
 else v.action={label=T("action.search"),tip=T("action.searchTip"),run=function() E.navigate(3) end} end
end
local function equipment(v)
 local source=L.source==3 and 3 or L.source==2 and 2 or 1
 local list=listed(source==1 and L.bags or source==3 and L.bank or L.recent)
 v.source=source;v.setSource=E.setSource;v.items=list
 for _,e in ipairs(list) do if e.item==L.pick then v.selected=e end end
 v.selected=v.selected or list[1]
 if #list==0 then
  v.empty=T(source==3 and not L.bankOpen and "essential.bankClosed" or source==2 and "essential.noLoot" or "essential.noItem")
 end
 local pick=v.selected
 local row=pick and pick.focus
 if S.busy then v.action={label=T("action.stop"),run=stop}
 elseif not pick then
  if source~=2 then v.action={label=T(source==3 and "action.refreshBank" or "action.refreshBags"),run=function() E.setSource(source) end} end
 elseif row and row.facts then
  v.action={label=T("action.try"),tip=T("action.tryTip"),run=function() E.preview(pick.item,row) end}
 elseif row and row.delta and row.plan and row.plan.index then
  local item,plan=pick.item,pick.plan
  -- An open result is refined first. A settled one can go on the sheet.
  local open=row.direction=="uncertain" or row.status=="stopped" or row.status=="preview" and not row.settled
  if open and not S.ep and plan.n<DeltaSimDB.iterations then
   v.action={label=T("action.refine",DeltaSimDB.iterations),tip=T("action.refineTip"),
    run=function() L.pick=item;L.calculate(item,DeltaSimDB.iterations) end}
  else
   v.action={label=T("action.try"),tip=T("action.tryTip"),
    run=function() L.pick=item;item.result=item.result or plan;L.tryOn(row.plan) end}
  end
 elseif pick.verdict.status=="pending" or pick.verdict.status=="stopped" then
  v.action={label=T("action.compare"),tip=T("action.compareTip"),run=function() L.select(pick.item) end}
 else v.action={label=V.label(row or pick.verdict),tip=pick.tip} end
end
-- ---- settings, in plain words. Each one changes an option that already exists.
local function advanced(tab)
 return function()
  S.planner.stop();S.editSlot=nil;S.resetList();S.listPage=1;S.message=nil
  E.settings=nil;D.advanced(tab)
 end
end
local pages={}
pages[1]=function()
 local d=DeltaSimDB
 return {
  {kind="switch",key="loot",on=d.lootPopup~=false,run=L.togglePopup},
  {kind="switch",key="quest",on=d.questPopup~=false,run=function() d.questPopup=d.questPopup==false;S.quests.draw() end},
  {kind="switch",key="level",on=d.reminders~=false,run=function() d.reminders=d.reminders==false;S.reminders.draw() end},
  {kind="switch",key="auto",on=d.lootAuto and true or false,run=function() S.auto.set(not d.lootAuto) end},
 }
end
pages[2]=function(v)
 local list={}
 if S.ep then list[1]={kind="note",key="score"}
 elseif v.contexts then list[1]={kind="choice",key="context",options=v.contexts}
 else list[1]={kind="note",key="low"} end
 if not S.ep then
  list[#list+1]={kind="choice",key="fight",options={{label=T("set.open"),run=advanced(5)}}}
  list[#list+1]={kind="choice",key="ready",options={{label=T("set.open"),run=advanced(4)}}}
  list[#list+1]={kind="choice",key="talents",options={{label=T("set.open"),run=advanced(3)}}}
 end
 return list
end
pages[3]=function()
 local options={}
 for _,n in ipairs({.8,.9,1,1.1}) do
  options[#options+1]={label=string.format("%d %%",n*100+.5),on=math.abs((DeltaSimDB.windowScale or 1)-n)<.01,run=function() DeltaSimDB.windowScale=n end}
 end
 return {{kind="choice",key="size",options=options}}
end
pages[4]=function()
 local d,list=DeltaSimDB,{}
 local function choice(key,field,values)
  local options={}
  for _,q in ipairs(values) do options[#options+1]={label=q[2],on=d[field]==q[1],run=function() d[field]=q[1] end} end
  list[#list+1]={kind="choice",key=key,options=options}
 end
 if S.mana or S.ep then
  list[1]={kind="choice",key="method",options={{label="DPS",on=not S.ep,run=function() if S.ep then S.toggleMode(false) end end},
   {label="EP",on=S.ep and true or false,run=function() if not S.ep then S.toggleMode(true) end end}}}
 end
 if not S.ep then choice("fights","iterations",{{200,"200"},{500,"500"},{1000,"1000"}}) end
 choice("speed","budget",{{3,T("set.gentle")},{5,T("set.normal")},{8,T("set.fast")}})
 return list
end
pages[5]=function()
 local list={}
 if not S.ep then
  list[1]={kind="choice",key="results",options={{label=T("set.damage"),run=advanced(2)},{label=T("set.review"),run=advanced(9)}}}
  list[2]={kind="choice",key="sheet",options={{label=T("set.talents"),run=advanced(3)},{label=T("set.prepare"),run=advanced(4)}}}
  list[3]={kind="choice",key="models",options={{label=T("set.models"),run=advanced(6)},{label=T("set.outfit"),run=function() advanced(8)();S.planner.open(6) end}}}
 end
 list[#list+1]={kind="choice",key="expert",options={{label=T("set.switch"),run=function() E.settings=nil;D.set("expert") end}}}
 return list
end
local function settings(v)
 if not S.ep and S.live.level==60 then contexts(v) end
 local index=E.settings.index
 local set={index=index,title=T("set.title"..index),about=T("set.about"..index),names={},rows=pages[index](v),
  pick=function(i) E.settings.index=i end}
 for i=1,#pages do set.names[i]=T("set.page"..i) end
 for _,row in ipairs(set.rows) do row.title,row.text=T("set."..row.key),T("set."..row.key.."Text") end
 v.settings=set
end
local function localized(item)
 if C_Item and C_Item.GetItemNameByID then
  local ok,text=pcall(C_Item.GetItemNameByID,item.id)
  if ok and type(text)=="string" and not (issecretvalue and issecretvalue(text)) and text~="" then return text end
 end
 return item.name
end
local function path(v)
 local W=S.path
 local list={}
 local side=S.live.level
 for index,q in ipairs(W.rows) do
  local item=q.v
  local verdict=V.of(item,{facts={level=side,rows={q.row}}})
  local row=verdict.rows[1]
  row.old={id=S.live.gear[q.slot],enchantInfo=S.live.gear[q.slot] and M.enchant(S.live,q.slot) or nil}
  row.selected=true
  present(row,verdict.required,q.later and q.reach or nil)
  local src=q.src
  local zone=src[2]~=0 and I.zone(src[2]) or nil
  local e={id=item.id,name=localized(item),caption=M.slotNames[q.slot],origin=I.label(src),quality=item.info.q,rows={row},focus=row,
   item=item,index=index,infoText=itemLevel(item,verdict.required),
   location={zone=zone or I.sources[src[1]] or src[3],boss=src[3]~=I.sources[src[1]] and src[3] or nil,zoneId=src[2],art=(src[2] or 0)%6,tip=I.label(src),
    note=q.later and row.cause~="level_item" and T("view.reachNote",q.reach) or zone and I.sources[src[1]] or nil}}
  e.open=function() E.pick=item.id end
  if item.id==E.pick then v.selected=e end
  list[#list+1]=e
 end
 v.items=list
 v.selected=v.selected or list[1]
 if #list==0 then v.empty=T(W.running and "essential.searching" or W.error and "reason.engine" or W.context and "essential.pathNone" or "essential.noSuggestion") end
 local pick=v.selected
 if W.running then v.action={label=T("action.stopSearch"),run=function() W.stop();W.context=nil end}
 elseif not pick then v.action={label=T("action.analyze"),tip=T("action.pathTip"),run=W.run}
 else
  local followed=I.has(pick.id)
  v.action={label=T(followed and "action.unfollow" or "action.follow"),tip=T("action.followTip"),run=function() I.toggle(pick.id) end}
 end
end
local function progression(v,blocked)
 if blocked and S.facts.available() then return path(v) end
 local P=S.planner
 local env=V.env()
 local list={}
 if not blocked and P.mode==1 then
  for _,q in ipairs(P.rows) do
   local value=q.value
   if q.v and value and value.delta and value.delta>0 and not (q.worn or q.other or q.ench or q.area) then
    local row=V.value(value,q.slot,env)
    local worn=M.enchant(S.live,q.slot)
    row.old={id=S.live.gear[q.slot],enchantInfo=S.live.gear[q.slot] and worn or nil}
    row.enchant=worn and (worn.name:gsub("^Enchant .- %- ","")) or nil
    row.selected=true
    local e={id=q.v.id,link=q.v.link,name=q.v.name,caption=M.slotNames[q.slot],quality=q.v.info.q,rows={row},focus=row,q=q,
     tip=row.warnings[1]}
    local src=(q.v.sources or I.where(q.v.id))[1]
    if src then
     local zone=src[2]~=0 and I.zone(src[2]) or nil
     e.origin=I.label(src)
     e.location={zone=zone or I.sources[src[1]] or src[3],boss=zone and src[3] or nil,
      note=q.v.owned and T("essential.owned") or nil,zoneId=src[2],art=(src[2] or 0)%6,tip=I.label(src)}
    end
    e.open=function() E.pick=q.key end
    if q.key==E.pick then v.selected=e end
    list[#list+1]=e
   end
  end
 end
 v.items=list
 v.selected=v.selected or list[1]
 if #list==0 then
  v.empty=blocked and T("essential.levelRule",S.live.level) or P.running and T("essential.searching")
   or P.mode==1 and P.message or T("essential.noSuggestion")
 end
 v.search=P.running and P.total>0 and P.done/P.total or nil
 local pick=v.selected
 if blocked then v.action={label=T("action.level"),tip=blocked.text}
 elseif P.running then v.action={label=T("action.stopSearch"),run=function() P.stop() end}
 elseif S.busy then v.action={label=T("action.stop"),run=stop}
 elseif pick then v.action={label=T("action.try"),tip=T("action.tryTip"),run=function() P.try(pick.q) end}
 else v.action={label=T("action.analyze"),tip=T("action.analyzeTip"),run=function() P.select(1) end} end
end
function E.model()
 local sheet,live=S.sheet,S.live
 local p=page()
 local _,unit,blocked=S.method()
 local profile=S.profile()
 local v={page=p,navigate=E.navigate,expert=function() D.set("expert") end,
  name=live.name or "",class=S.class and S.class.name or "",level=live.level or 60,
  gear=sheet.gear,slots=slots(sheet,live),unit=unit,first=E.first[p],scroll=E.scroll}
 result(v,profile,blocked)
 context(v,blocked)
 if p==1 then home(v,profile,blocked) elseif p==2 then equipment(v) elseif p==3 then progression(v,blocked) else settings(v) end
 E.count[p]=v.items and #v.items or 0
 if modified(sheet,live) then v.reset=E.reset end
 local facts=blocked and S.facts.available()
 -- Every number of the focused piece, in the nine tabs.
 if p==2 and v.selected and not facts then
  local pick=v.selected.item
  v.numbers=function() advanced(7)();L.pick=pick end
 end
 v.hint=S.message or T(p==4 and "essential.hintSettings" or p==1 and "essential.hint" or p==2 and (facts and "essential.hintFacts" or "essential.hintItems") or facts and "essential.hintPath" or "essential.hintProgress")
 return v
end
-- Read by Layout.lua before each normal draw. Nil keeps the expert window.
function S.essentialModel()
 if not D.essential() or D.visiting() or not S.live or not S.sheet then return nil end
 return E.model()
end
