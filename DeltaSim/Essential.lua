-- Controller of the main window. It fills the table that Expedition.lua draws (docs/FENETRE.md)
-- from results that already exist. Building the table never starts a calculation.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local L,I,D,V,X,G=S.loot,S.insights,S.display,S.verdict,S.context,S.goals
local T=S.text
local E={page=1,first=1,count=0,rows=7,hands={}}
S.essential=E
local comma=S.comma
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local whole=S.signed

-- ---- navigation. 1 equipment (a list, or everything that fits one slot), 2 goals, 3 combat,
-- 4 settings, 5 the workshop (Workshop.lua).
function E.enter(page,slot)
 -- Whoever changes the page, the work of the one that is left stops with it.
 if E.page==3 and page~=3 and S.fight then S.fight.close() end
 if E.past then E.past=nil;S.bench.close() end
 if E.page==5 and page~=5 then S.workshop.leave() end
 E.page,E.slot,E.choice=page,slot,nil
end
function E.navigate(page)
 if page==E.page and not E.slot and not E.all and not E.real and not E.past then return end
 S.planner.stop();S.message=nil
 E.enter(page);E.first,E.all,E.real=1,nil,nil
 if page==1 then L.scanBags()
 elseif page==3 and S.fight then S.fight.open()
 elseif page==4 then E.settings=E.settings or 1
 elseif page==5 then S.workshop.enter() end
end
-- Page 3 has three faces: the simulated fights, "real" ones, and what the outfits of the "past" were worth. The last one
-- measures on the bench: the worker of the first one stops meanwhile.
function E.face(name)
 E.real,E.past=name=="real" or nil,name=="past" or nil
 S.history.before=nil
 if E.past then S.fight.close() else S.bench.close();S.fight.open() end
end
-- A click on the character: everything that can take this place. A second click goes back.
function E.pickSlot(slot,key)
 if E.page==5 and not key then S.workshop.pickSlot(slot);return end
 if E.page==1 and E.slot==slot and not key then E.enter(1);return end
 S.message=nil
 E.enter(1,slot);E.choice=key
end
function E.pickPlace(key)
 E.navigate(2)
 E.place=key;E.all=nil
end
-- Is the main window on a page that shows goals, or on the list of the pieces of the player?
function E.watching() return E.page==1 or E.page==2 or E.page==5 and S.ideal.waiting or false end
function E.listing() return E.page==1 end
-- What was just done stays written for eight seconds. Then each page says again what it is for.
local said
local function fades()
 if S.message==said then return end
 said=S.message
 local mine=said
 if mine and C_Timer and C_Timer.After then C_Timer.After(8,function() if S.message==mine then S.message=nil;S.Draw() end end) end
end
function E.setSource(i)
 E.first=1
 L.setSource(i)
end
-- One advice that needs no new piece (Tips.lua), from a line of the card of a level: it stands with the bags, whatever list
-- was read last.
function E.advise(key)
 E.navigate(1);E.setSource(1)
 E.tip=key
end
function E.scroll(step) E.first=math.max(1,math.min(E.first+step,math.max(1,E.count-E.rows+1))) end
local function sourceOf(item)
 for source,list in ipairs({L.bags,L.recent,L.bank}) do
  for _,other in ipairs(list) do if other==item then return source end end
 end
 return 2
end
-- Show a known comparison on the equipment page without computing anything.
function E.open(item)
 S.planner.stop()
 E.enter(1)
 L.source=sourceOf(item);L.pick=item
 S.message=nil;E.first=1
end

-- ---- the sheet. Nothing here is equipped in game.
function E.preview(item,row)
 if combat() then return end
 local b=M.copy(S.sheet)
 -- With the enchant that its number counts: the one of the piece it replaces. The numbers of a pair ask for both on trial.
 local err=L.swap(b,item,row.slot,(L.enchant(S.live,item,row.slot)))
 if err then S.message=err;return end
 if row.mate and M.equip(b,17,row.mate.id) then b.suffix[17]=row.mate.suffix end
 S.replace(b)
 S.message=T("essential.previewed",item.name)
end
-- Is this piece the one on trial in this place? The button that tried it puts the one of the player back.
local function onTrial(slot,item) return S.workshop.tried(slot) and S.sheet.gear[slot]==item.id and S.sheet.suffix[slot]==item.suffix end
local function mine(slot) return {label=T("action.mine"),tip=T("action.mineTip"),run=function() S.workshop.back(slot) end} end
-- Everything on trial, wherever it was put on: a picture for each change with its own way back, and the way back for all
-- of them. Nil when the sheet is the character of the game. Expedition.lua shows it at the foot of every page.
local function trial()
 local W=S.workshop
 if not W.trying() then return end
 local t={items={},run=W.reset,tip=T("work.resetTip")}
 local gear
 for _,c in ipairs(W.changes()) do
  -- Talents that nobody could read yet are not a trial: they have to be chosen first.
  if c.slot or not S.sheet.needsTalents then
   gear=gear or c.slot~=nil
   local info=c.id and db.items[c.id]
   t.items[#t.items+1]={slot=c.slot,id=c.id,icon=info and info.icon,quality=info and info.q,enchant=c.enchant,talents=c.aspect=="talents" or nil,
    name=c.name,run=function() W.change(c.run,c.slot and T("work.mine",M.slotNames[c.slot]) or T("work.mineTalents")) end}
  end
 end
 if #t.items==0 then return end
 t.label=T(gear and "home.restore" or "home.restoreTalents")
 return t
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

-- ---- pieces the player owns
local function caption(item)
 local first=item.slots[1]
 if #item.slots==1 then return M.slotNames[first] end
 return T(first==11 and "caption.ring" or first==13 and "caption.trinket" or "caption.weapon")
end
-- Clear gains first, then what is still open, then the rest.
local function rank(v)
 -- Not better today, clearly better at level 60: a list of its own, before the pieces to sell.
 if v.ahead and v.ahead.keep then return 2.5 end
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
 -- Without a common number, what brings the most to this class (Path.lua).
 if a.gap and b.gap and a.gap~=b.gap then return a.gap>b.gap end
 return a.index<b.index
end
-- Words and colors of a comparison without a fight, for Expedition.lua.
-- After what the fights of his level say, the one number that weighs the most among those that they leave out: with it, a piece that moves
-- no DPS says why it is better.
local function beyond(facts,side)
 local best
 for j,fact in ipairs(facts) do
  local n=fact.delta and not fact.neutral and math.abs(fact.weight or 0) or 0
  if n>0 and S.path.side(fact)~=side and (not best or n>math.abs(facts[best].weight)) then best=j end
 end
 return best and facts[best]
end
local function describe(row)
 local view={cells={}}
 row.view=view
 if not row.facts then
  view.label,view.tone,view.note=V.label(row),"closed",row.reasons[1]
  return
 end
 local lead=V.lead(row,true)
 -- What the fights of his level say comes first, before the statistics that make it.
 local fights=row.facts.fights
 local next
 if fights and (fights==lead or V.against(row)) then
  view.cells[1]=S.facts.cell(fights)
  if fights==lead then view.main=view.cells[1] end
  next=beyond(row.facts,fights.side or "kill")
  if next then view.cells[2]=S.facts.cell(next) end
 end
 for _,fact in ipairs(row.facts) do
  local cell=fact==next and view.cells[2] or S.facts.cell(fact)
  if fact==lead then view.main=cell end
  -- Alone between two white pieces, armor decides: it is not one of the greys of a role.
  if S.roles.now and row.open=="guard" and fact.key=="armorValue" then cell.tone=fact.delta>0 and "gain" or "loss" end
  -- A full weapon skill is no news on a page, where each line counts. The tooltip still says it.
  if fact~=next and (fact.key~="skill" or fact.rank<fact.max) then view.cells[#view.cells+1]=cell end
 end
 view.reading=V.sides(row) or V.reading(row)
 view.parted=S.path.parted(row)~=nil or nil
 if row.cause=="level_item" then view.label,view.tone=T("view.required",row.required),"later"
 elseif row.reach then view.label,view.tone=T("view.reach",row.reach),"later"
 else view.label,view.tone=view.reading,row.direction or row.open=="aside" and "equal" or "mixed" end
 if row.open=="armor" or row.plain or row.swap or row.open=="type" and #row.warnings>1 then view.note=row.warnings[1] elseif row.open=="untrained" then view.note=row.reasons[row.cause=="level_item" and 2 or 1]..(row.learn and " "..T("reason.learn") or "") end
 if #view.cells==0 then view.note=row.tells or T("fact.none") end
end
-- A page shows a few pieces of a long list: each one is put into words when it is drawn.
local drawn={__index=function(row,key) if key=="view" then describe(row);return rawget(row,key) end end}
local function present(row,required,reach)
 if row.method=="facts" then row.required,row.reach=required,reach;setmetatable(row,drawn) end
end
local function itemLevel(item,required)
 local parts={}
 if required and required>1 then parts[1]=T("view.required",required) end
 if item.info.ilvl then parts[#parts+1]=T("view.itemLevel",item.info.ilvl) end
 return table.concat(parts,"   ·   ")
end
local function worn(row)
 row.old=row.old or {id=S.live.gear[row.slot]}
 row.old.enchantInfo=row.old.id and M.enchant(S.live,row.slot) or nil
end
-- A page is drawn again at each answer of the other pieces: the words of a comparison stay as long as its numbers do.
local said=setmetatable({},{__mode="k"})
local function unmoved(old,plan)
 for j,row in ipairs(plan.rows or {}) do if old[3*j-2]~=row.delta or old[3*j-1]~=row.margin or old[3*j]~=row.note then return false end end
 return old.n==plan.n and old.dps==plan.dps and old.facts==plan.facts and old.preview==plan.preview and old.interrupted==plan.interrupted
end
local function reading(item,plan,env)
 if not plan or not plan.facts and env.unavailable then return V.of(item,plan,env) end
 local old,required=said[plan],plan.facts and S.facts.required(item)
 if old and unmoved(old,plan) and old.unit==env.unit and old.key==S.language.key and old.required==required and old.role==S.roles.now and old.heard==S.names.heard then
  local v=old.verdict
  v.favorite=I.has(item.id) or nil
  if plan.facts then v.ahead=S.companion and S.companion.reading(item,v.rows[v.best or 1]) else v.context=env.context end
  return v
 end
 local verdict=V.of(item,plan,env)
 old={n=plan.n,dps=plan.dps,facts=plan.facts,preview=plan.preview,interrupted=plan.interrupted,unit=env.unit,key=S.language.key,required=required,role=S.roles.now,heard=S.names.heard,verdict=verdict}
 for j,row in ipairs(plan.rows or {}) do old[3*j-2],old[3*j-1],old[3*j]=row.delta,row.margin,row.note end
 said[plan]=old
 return verdict
end
local function entry(item,index,env)
 local plan=item.result or S.auto and S.auto.cached(item.key)
 local verdict=reading(item,plan,env)
 local e={id=item.id,link=item.link,name=item.name,origin=item.origin,caption=caption(item),quality=item.info.q,
  rows={},item=item,plan=plan,verdict=verdict,index=index,tip=verdict.reasons[1]}
 for j,row in ipairs(verdict.rows) do
  if j>2 then break end
  worn(row)
  row.plan=plan and plan.rows[j]
  row.choose=function() E.hands[item.key]=row.slot end
  if row.slot==E.hands[item.key] then e.focus=row end
  e.rows[j]=row
  present(row,verdict.required)
 end
 if verdict.method=="facts" then
  -- Sorts the pieces that have no common number, never shown.
  local up,down=S.path.balance((e.rows[verdict.best or 1] or {}).facts)
  e.gap=up-down
  e.ahead=verdict.ahead
  e.infoText=itemLevel(item,verdict.required)
 end
 e.focus=e.focus or e.rows[verdict.best or 1]
 for _,row in ipairs(e.rows) do row.selected=row==e.focus end
 e.open=function() E.tip=nil;L.select(item) end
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
-- What the bags and the bank hold: clear gains, what is too close to call, what is not known yet.
local function owned()
 local hold={all={},gains={},close={},better={},open={},look={},keep=0,wait=0,unknown=0,total=0}
 local groups={}
 for _,group in ipairs({L.bags,L.bank}) do for _,item in ipairs(group) do groups[#groups+1]=item end end
 for _,e in ipairs(listed(groups)) do
  local place,status=rank(e.verdict),e.verdict.status
  hold.all[#hold.all+1]=e;hold.total=hold.total+1
  if place==1 then hold.gains[#hold.gains+1]=e;hold.better[e.verdict.slot]=hold.better[e.verdict.slot] or e -- sorted: the first one is the best
  elseif place==2 then hold.close[#hold.close+1]=e;hold.look[e.verdict.slot]=hold.look[e.verdict.slot] or e;hold.open[e.verdict.slot]=hold.open[e.verdict.slot] or V.badge(e.verdict.rows[e.verdict.best or 1])
  elseif place==2.5 then hold.keep=hold.keep+1
  elseif e.verdict.cause=="level_item" or status=="unusable" then hold.total=hold.total-1
  elseif status=="pending" or status=="stopped" then hold.wait=hold.wait+1
  elseif place==6 then hold.unknown=hold.unknown+1 end
 end
 return hold
end
-- One sentence about them. It never announces a gain that is still open.
local function sentence(v,hold)
 local gains,close=0,#hold.close
 for _ in pairs(hold.better) do gains=gains+1 end -- four swords for one hand are one place
 if v.missing then return v.missing,"none" end
 if gains>0 then return T(gains>1 and "home.gains" or "home.gain",gains),"up" end
 -- Switched off, the bags are not even listed before the player opens them.
 if not DeltaSimDB.lootAuto and close==0 and (hold.wait>0 or #L.bags==0) then return T("home.manual"),"none" end
 if hold.keep>0 and close==0 then return T(hold.keep>1 and "home.keeps" or "home.keep",hold.keep),"up" end
 if (hold.wait>0 or not L.scanned) and DeltaSimDB.lootAuto then return T(hold.wait==0 and "home.open" or hold.wait>1 and "home.lefts" or "home.left",hold.wait),"none" end
 if close>0 then
  -- One sentence for one reason. Several reasons share a broader one.
  local kinds,key={}
  for _,e in ipairs(hold.close) do
   local r=e.verdict
   key=r.method=="facts" and (r.open=="mixed" and "home.mixed" or "home.check") or r.partial and "home.check" or "home.close"
   kinds[key]=true
  end
  if next(kinds,(next(kinds))) then return T("home.look",close),"same" end
  return T(key..(close>1 and "s" or ""),close),"same"
 end
 if #L.bags==0 then return T("home.empty"),"none" end
 if hold.unknown>0 then return T("home.unknown"),"none" end
 return T("home.best"),"same"
end

-- ---- what the sheet is worth, for the bar at the bottom of every page
local function precision(r)
 return T("essential.samples",r.iterations,comma(string.format("%.1f",1.96*r.stdev/math.sqrt(r.iterations))))
end
local function result(v,profile,blocked)
 local lines={}
 if blocked and S.facts.available() then
  -- No fight is simulated there. What the player really did, when he keeps his fights, is no simulation.
  local real=S.logbook.here()
  local hint=S.beta.hint()
  v.value=nil;v.subtitle=real and T(real.heals and "bar.measuredHeal" or "bar.measured",S.review.digits(real.dps),real.fights) or T(S.beta.answer() and "bar.facts."..S.beta.answer() or "bar.facts")
  v.summaryTip=T("essential.levelTip")..(hint and "\n"..hint or "");return
 end
 if blocked or profile.error then
  v.subtitle=blocked and blocked.text or profile.error
  lines[1]=v.subtitle
  if blocked then lines[2]=T("reason.levelNext") end
 elseif S.ep then
  v.value=profile.score
  local own=S.workshop.own(profile)
  if own then v.gain=profile.score-own.score end
  v.subtitle=T("essential.score",S.ep.profile().name)
  lines[1]=T("reason.score")
 else
  local r=S.results
  local running=S.busy and not S.comparing
  if r then
   v.value,v.gain,v.gainMargin,v.rough=r.dps,r.gain,r.gainMargin,r.preview or nil
   -- The worn equipment has one number wherever it stands, the one with the most fights: the character window shows it too. On
   -- trial, the total is that number and the difference: 1 030 and +27 make 1 057.
   local worn,trying=S.worth(),S.workshop.trying()
   if worn and worn.n>=r.iterations and not trying then
    v.value,v.rough=worn.dps,worn.rough
    v.subtitle=T("essential.samples",worn.n,comma(string.format("%.1f",math.max(.1,worn.margin))))
   else
    if worn and r.gain and not worn.rough and trying then v.value=S.after(worn.dps,r.gain) end
    v.subtitle=r.preview and T("essential.preview",r.iterations) or precision(r)
   end
   lines[1],lines[2]=T("fight.what.dps"),v.subtitle
  else
   -- The worn equipment can have its number already, from the fights played before the window opened (Worth.lua).
   local worn=not S.workshop.trying() and S.worth()
   if worn then
    v.value,v.rough=worn.dps,worn.rough
    v.subtitle=T("essential.samples",worn.n,comma(string.format("%.1f",math.max(.1,worn.margin))))
    lines[1],lines[2]=T("fight.what.dps"),v.subtitle
   else v.subtitle=T(running and "essential.busy" or "essential.noResult") end
  end
 end
 if v.value then lines[#lines+1]=S.beta.crowd(v.value) end
 for j=1,math.min(4,#(profile.warnings or {})) do
  if profile.warnings[j]~=profile.error then lines[#lines+1]=profile.warnings[j] end
 end
 -- The last total stays readable, dimmed, while the next one is computed.
 if v.value then E.last={value=v.value,gain=v.gain,unit=v.unit}
 elseif S.busy and not S.comparing and E.last and E.last.unit==v.unit and not blocked and not profile.error then v.value,v.gain,v.stale=E.last.value,E.last.gain,true end
 if v.gain then
  lines[#lines+1]=T("work.gainTip",whole(v.gain).." "..v.unit,v.gainMargin and S.around(v.gainMargin) or "0")
  lines[#lines+1]=S.results and S.results.causes and V.because({delta=v.gain,margin=v.gainMargin,causes=S.results.causes}) or nil
 end
 if #lines>0 then v.summaryTip=table.concat(lines,"\n") end
end
local function stop() S.stop(T("essential.cancelled")) end
local function contexts(v)
 -- Without a fight to choose, there is a role to choose.
 if not S.engine or S.ep and S.roles.now then v.contexts,v.roles=S.roles.options(),true;return end
 local c=X.current()
 if not c then return end
 local role=S.roles.now
 -- At his own level there is one fight only (Beta.lua): the roles keep their place there.
 if c.key=="beta" then if role then v.contexts,v.roles=S.roles.options(),true end;return end
 -- With both, the role stands before the fights: a click leads to the others, in the settings.
 if role then v.role={label=role.name,tip=role.name.."\n"..T("role.side."..role.side).."\n"..T("role.change"),run=function() E.settings=2;E.navigate(4) end} end
 v.contexts={}
 local function choice(key,label,run)
  v.contexts[#v.contexts+1]={label=label,on=c.key==key,tip=X.tip(X.other(key,c)),run=function()
   if c.key~=key and run() and not S.profile().error then S.simulate(false,true,true) end
  end}
 end
 for _,key in ipairs({"solo","dungeon","raid"}) do choice(key,T("context."..key),function() return (X.apply(key)) end) end
 if c.key=="custom" or DeltaSimDB.customContext then choice("custom",T("context.own"),function() return X.restore() end) end
end
-- One room of the workshop, from any page.
function E.lab(room,slot)
 E.navigate(5);S.workshop.enter(room)
 if slot then S.workshop.pickSlot(slot) end
end
local function lab(room) return function() E.lab(room) end end
-- The one thing to do when the sheet cannot be calculated.
local function repair(v,profile)
 local talents=S.sheet.needsTalents and not next(S.sheet.talents)
 v.repair={label=T(talents and "action.talents" or "action.fix"),tip=profile.error,run=lab(talents and "talents" or "pieces")}
end

local function localized(item) return S.names.item(item.id) or item.name or db.items[item.id].name end

-- ---- page 1, the list: my bags, the loot of the session, the bank
local function equipment(v)
 local source=L.source==3 and 3 or L.source==2 and 2 or 1
 local list=source==1 and #L.bank==0 and v.hold.all or listed(source==1 and L.bags or source==3 and L.bank or L.recent)
 v.source=source;v.setSource=E.setSource
 for _,e in ipairs(list) do if e.item==L.pick then v.selected=e end end
 v.selected=v.selected or list[1]
 -- What needs no new piece stands above the bags when it has a gain to show, else after them: a missing enchant is no
 -- news of the day (Tips.lua). The first piece stays the one that is read at first.
 local tips=source==1 and S.tips.rows() or {}
 if #tips>0 then
  local all={}
  for _,e in ipairs(tips) do
   e.open=function() E.tip=e.key;S.message=nil end
   if e.key==E.tip or not v.selected and e.focus then v.selected=e end
  end
  for _,part in ipairs(tips[1].focus and {tips,list} or {list,tips}) do for _,e in ipairs(part) do all[#all+1]=e end end
  list=all
 end
 v.items=list
 if #list==0 then
  v.empty=T(source==3 and not L.bankOpen and "essential.bankClosed" or source==2 and "essential.noLoot" or "essential.noItem")
 end
 local pick=v.selected
 -- What this role leaves can serve another one: said on the piece that is read, before it is sold.
 if pick and pick.item then pick.also=select(2,S.roles.also(pick.item,pick.verdict)) end
 local row=pick and pick.focus
 -- The total of a trial is on its way: the button already says how to come back from it.
 if S.busy and S.comparing then v.action={label=T("action.stop"),run=stop}
 elseif pick and pick.free then
  if pick.go then v.action={label=pick.label or T("tips.go"),run=pick.go,quiet=pick.quiet}
  else
   v.action={label=T("action.try"),tip=T("tips.tryTip"),run=function() S.workshop.change(pick.apply,T("essential.previewed",pick.trial or pick.name)) end}
   v.numbers=pick.look or function() E.lab("pieces",16);S.workshop.rooms.pieces.pick(16,pick.key=="tip/poison" and "poison" or "item") end
  end
 elseif row and onTrial(row.slot,pick.item) then v.action=mine(row.slot)
 elseif not pick then
  -- A bank can only be read again while it is open.
  if source==1 or source==3 and L.bankOpen then v.action={label=T(source==3 and "action.refreshBank" or "action.refreshBags"),run=function() E.setSource(source) end} end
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
 -- Several pieces are better, one by one. Their gains do not add up: the search tries them together.
 local places=0
 for _ in pairs(v.hold.better) do places=places+1 end
 if places>1 and source==1 and not S.ep and v.hold.gains[1].verdict.delta then
  v.together={label=T("items.together"),tip=T("items.togetherTip"),run=function()
   E.lab("sets");S.workshop.rooms.sets.view="best"
   S.ideal.choose("mine")
   if not S.planner.running then S.ideal.start() end
  end}
 end
 v.title=T("page.gear")
 -- What the last level brought, for who does not have the card by itself (Reminders.lua).
 local level=S.reminders.news()
 if level then v.back={label=T("card.news",level),tip=T("card.newsTip"),run=S.reminders.read,wide=176} end
 local text,face=sentence(v,v.hold)
 -- A sentence of its own ends with a point, and leaves room for the way to more only when it is short.
 text=text:find("[.…]$") and text or text.."."
 local weak=G.weakest()
 -- Nothing to compare: the most useful thing to look for takes the place of an empty panel.
 if not pick and source~=2 then
  local searching=source==1 and G.awake and not G.ready and not G.facts and G.total>0
  v.hint=T(searching and "advice.wait" or "advice.click");v.progress=searching and G.done/G.total or nil
 end
 if not pick and v.missing then v.hint,v.progress,v.action=v.missing,nil,nil
 elseif not pick and weak and source~=2 then
  local id,slot,key=S.live.gear[weak.slot],weak.slot,weak.row.key
  v.advice={slot=weak.slot,old={id=id,name=id and S.names.of(id),quality=(db.items[id] or {}).q},id=weak.row.item.id,name=localized(weak.row.item),quality=weak.row.item.info.q,
   amount=weak.delta and G.amount(weak) or nil,from=E.origin(weak.row.where[weak.place.key] or G.from(weak.row.item.id,false,true) or {9}),place=G.name(weak.place),
   open=function() E.pickSlot(slot,key) end}
  -- Below level 60: what it changes, in the words of the page of its slot.
  local value=weak.row.values[slot]
  if value and value.facts then
   local facts=value.facts
   -- One piece, in the first page that he sees: its DPS comes from fights of its own, like those that he carries (Beta.lua).
   if S.beta.on() then
    local base=S.loot.baseline()
    S.facts.near=key
    local own=S.facts.row(base,S.facts.total(base),weak.row.item,slot,weak.mate)
    S.facts.near=nil
    if not own.error then facts=own end
   end
   v.advice.verdict=V.of(weak.row.item,{facts={level=S.live.level,rows={facts}}}).rows[1]
   present(v.advice.verdict,S.facts.required(weak.row.item))
  end
  E.paired(v.advice,weak.mate)
  v.action={label=T("action.advice"),tip=T("action.adviceTip"),run=v.advice.open}
 end
 -- What he has in his bags for this place is better already: that is the thing to do.
 if weak and v.hold.better[weak.slot] then weak=nil end
 if weak then
  -- The empty hand of a tank who holds a two-hander: what he looks for is a weapon that leaves room for the shield.
  local grip
  for _,one in ipairs(G.free and weak.slot==17 and not S.live.gear[17] and G.list(16) or {}) do
   if not grip and one.place.reach and not one.value.later and one.row.item.info.hand~=4 then grip=one end
  end
  v.weak=grip and 16 or weak.slot
  local where,id=G.name((grip or weak).place),S.live.gear[weak.slot]
  -- The place is told when there is room for its whole name.
  local gain=weak.delta and G.amount(weak)
  local short=id and T("home.weak",S.yours(weak.slot,id))..(gain and T("home.weakAmount",gain.." "..v.unit) or "") or grip and T("home.weakShield") or T("home.weakEmpty",M.slotNames[weak.slot])
  local full=short..T((gain or not id) and "home.weakFrom" or "home.weakWhere",where)
  weak=(S.native.width(text.." "..full..".",13)<=700 and full or short).."."
 end
 v.sub=#text<56 and text.." "..(weak or T("page.gearHow")) or text;v.face=face
 -- With a fishing pole in hand, his last weapon stands in the place of it (Profiles.lua): said, or the page would look wrong.
 if S.live.fishing then v.sub=S.state.hands and S.state.hands[16] and T("page.fishing",S.yours(16,S.live.gear[16])) or T("error.fishing") end
end

-- ---- everything that can take one place, from what is owned to what a raid holds
-- "Butin de l’Ombre d’Éranikus", "Quête « … »", "Vendu par …"
local function origin(src)
 local kind,label=src[1],S.names.giver(src)
 if kind<=2 then
  if label=="Trash" or label=="Multiple NPCs" then return T("from.many") end
  return T("from.boss",label)
 end
 if kind==3 then return T("from.boss",label) end
 if kind==4 then return T("from.craft",I.who(src)) end
 if kind==5 then
  local text=T("from.quest"..(S.names.task(src[5]) or ""),S.names.quest(src[5],label))
  local level=S.names.questLevel(src[5])
  return level and T("from.questLevel",text,level) or text
 end
 if kind==6 then return T("from.vendor",label) end
 if kind==7 then return T("from.pvp") end
 -- A weak place kept from another level can hold a piece that this one does not look for.
 if kind==10 and src[6] then return T("from.auction",I.gold(src[6])) end
 if kind>=9 then return I.sources[kind] end
 local who=I.who(src)
 return who==I.sources[8] and who or T("from.reputation",who)
end
E.origin=origin
-- A piece that is read with an object of the left hand (Goals.lua): both pictures, both names, and where the second one is.
-- spare is the object for the hand that a weapon frees, when that weapon is better on its own already.
local function paired(o,mate,spare)
 if mate then o.mate={id=mate.id,name=localized(mate),quality=db.items[mate.id].q};o.origin,o.from=o.from,T("from.mate",o.from,localized(mate)) end
 local one=mate or spare
 if one then o.hand=T(mate and "view.with" or "view.free",localized(one),one.place and G.name(one.place) or T("from.own"):gsub("^%u",string.lower)) end
 return o
end
E.paired=paired
local function verdictOf(row,value,env)
 local out
 if value.facts then
  out=V.of(row.item,{facts={level=S.live.level,rows={value.facts}}},env).rows[1]
  present(out,S.facts.required(row.item),value.later and value.reach or nil)
 else out=V.value(value,value.slot,env);S.shares.piece[out]=row.item;V.enchanted(out,S.live,row.item) end
 worn(out);out.old.id=S.live.gear[value.slot];out.selected=true
 return out
end
-- A piece of a place, ready to draw. where is the place for its name, nil on the page of that place.
local function piece(row,value,p,env)
 local src=row.where[p.key]
 local info=row.item.info
 local o={key=row.key,id=row.item.id,link=row.item.link,name=localized(row.item),quality=info.q,slot=value.slot,tier=p.tier,item=row.item,
  verdict=verdictOf(row,value,env),value=value,row=row,place=p,from=origin(src),choice=G.shared(p,src) and T("from.choice") or nil,rough=G.rough(value) or nil,later=value.later and value.reach or nil}
 o.where=p.zone and G.name(p) or src[2] and src[2]>0 and I.zone(src[2]) or G.name(p)
 -- A green counts by its suffix: another one of the same level does as well.
 if row.item.suffix then o.name,o.from="… "..S.names.suffix(row.item.id,row.item.suffix),T("from.greens",S.names.of(row.item.id)) end
 paired(o,value.facts and value.facts.mate,value.spare)
 if o.verdict.swap then o.hand=T("fact.dagger") end
 o.accepted=src[1]==5 and G.accepted(src[5]) or nil
 o.near=value.near and not o.accepted or nil
 o.killed=p.seen and src[1]<=2 and S.kills.count(p.seen,src[3]) or nil
 return o
end
local function chart(v,env)
 local slot=E.slot
 local c={slot=slot,options={},worn=S.live.gear[slot],facts=S.facts.available() or nil}
 for _,e in ipairs(v.hold.all) do
  for _,row in ipairs(e.rows) do
   local place=row.slot==slot and rank(row)
   if place and (place==1 or place==2 and (row.facts or row.delta and row.delta>0) or row.learn and S.path.useful({list=row.facts,once=row.learn},slot)) then
    c.options[#c.options+1]={key="own"..e.item.key,id=e.id,link=e.link,name=e.name,quality=e.quality,slot=slot,tier=0,item=e.item,verdict=row,entry=e,
     where=e.origin,from=T("from.own"),hand=row.swap and T("fact.dagger") or nil,value={delta=row.delta,margin=row.margin,n=row.samples,gap=e.gap}}
   end
  end
 end
 -- What asks for a higher level stands apart, after everything the player can wear today: two pieces at most.
 local future={}
 for _,one in ipairs(G.list(slot)) do
  local o=piece(one.row,one.value,one.place,env)
  o.luck=one.luck
  if o.later then o.tier=4;future[#future+1]=o else c.options[#c.options+1]=o end
 end
 -- Seven at most: two owned, two easy, three medium and two hard ones at first, then the biggest
 -- differences. A list of raid weapons alone would tell nobody where to start.
 local function worth(o) return o.value.delta or o.value.gap or 0 end
 table.sort(future,function(a,b) if worth(a)~=worth(b) then return worth(a)>worth(b) end return a.key<b.key end)
 local kept=math.min(2,#future)
 -- Of the weapons whose type has to be learned first, the best one, beside those that he can hold today.
 local lesson,ready=nil,{}
 for _,o in ipairs(c.options) do
  if not o.verdict.errand then ready[#ready+1]=o
  elseif not lesson or o.key==E.choice or lesson.key~=E.choice and (worth(o)>worth(lesson) or worth(o)==worth(lesson) and o.key<lesson.key) then lesson=o end
 end
 local seen=#c.options
 c.options=ready
 local room=7-kept-(lesson and 1 or 0)
 for j=3,#future do if future[j].key==E.choice then future[2]=future[j] end end
 c.hidden=#future-kept
 if #c.options>room then
  local top,rest={},{}
  table.sort(c.options,function(a,b) if worth(a)~=worth(b) then return worth(a)>worth(b) end return a.key<b.key end)
  local seats={[0]=2,2,3,2}
  for tier=0,3 do
   for _,o in ipairs(c.options) do
    if o.tier==tier then
     if o.key==E.choice or seats[tier]>0 and #top<room then seats[tier]=seats[tier]-1;top[#top+1]=o else rest[#rest+1]=o end
    end
   end
  end
  table.sort(rest,function(a,b) if worth(a)~=worth(b) then return worth(a)>worth(b) end return a.key<b.key end)
  for _,o in ipairs(rest) do if #top<room then top[#top+1]=o end end
  c.options=top
 end
 c.options[#c.options+1]=lesson
 c.hidden=c.hidden+seen-#c.options
 table.sort(c.options,function(a,b)
  local x,y=a.place and a.place.effort or 0,b.place and b.place.effort or 0
  if x~=y then return x<y end
  if worth(a)~=worth(b) then return worth(a)<worth(b) end
  return a.key<b.key
 end)
 -- The two that bring the most, the nearest level first.
 if kept==2 and future[1].later>future[2].later then future[1],future[2]=future[2],future[1] end
 for j=1,kept do c.options[#c.options+1]=future[j] end
 -- A trade-off of the bags that costs more than it brings is shown, never chosen for the player. Nor is what only luck gives,
 -- nor a weapon that changes the techniques of a Rogue.
 local function pays(o)
  local r=o.verdict
  return not o.later and not o.luck and not r.swap and not r.errand and (not (o.entry and r.facts) or r.direction=="gain" or S.path.useful({list=r.facts,direction=r.direction,open=r.open,once=r.learn},slot))
 end
 -- From the statistics, one that is sure goes before one that is not, whatever this one promises.
 local firm=false
 -- What a guess carries is not sure either (Beta.lua), as for the advice of the first page (Goals.lua).
 local function sure(o) return pays(o) and o.verdict.direction=="gain" and not (S.beta.on() and S.beta.guessed(o.item.id)>0) end
 for _,o in ipairs(c.facts and c.options or {}) do firm=firm or sure(o) end
 local function first(o) if firm then return sure(o) end return pays(o) end
 local best
 for _,o in ipairs(c.options) do
  o.open=function() E.choice=o.key end
  if o.key==E.choice then c.selected=o end
  -- Without a click, the piece that is easiest to get among those that bring most of the gain.
  if first(o) and (not best or worth(o)>worth(best)) then best=o end
 end
 local tried=S.workshop.tried(slot)
 local worn=S.live.gear[slot]
 if not c.selected then
  for _,o in ipairs(c.options) do if best and first(o) and worth(o)>=.75*worth(best) and (not o.place or o.place.reach) then c.selected=o;break end end
  c.selected=c.selected or best or not worn and c.options[1] or nil
 end
 -- The piece of the player stands first, at the height of zero: everything is compared to it.
 if worn then
  local info=db.items[worn] or {}
  local own={own=true,key="mine",id=worn,name=S.names.item(worn) or info.name,quality=info.q,slot=slot,tier=0,value={delta=0},tried=tried or nil,
   where=T("chart.worn"),from=T("chart.ownText"),open=function() E.choice="mine" end}
  if tried then
   local id=S.sheet.gear[slot]
   own.from=id and id~=worn and T("chart.ownTried",S.names.item(id) or (db.items[id] or {}).name or "") or T("chart.ownBack")
  end
  table.insert(c.options,1,own);c.own=own
  if E.choice=="mine" or not c.selected then c.selected=own end
 end
 local pick=c.selected
 if pick and pick.own then
  v.action=tried and mine(slot) or nil
 elseif pick then
  if pick.row and pick.value.delta and not S.ep then pick.verdict.reasons=(G.explain(pick.row,slot) or {}).details or pick.verdict.reasons end
  if S.busy and S.comparing then v.action={label=T("action.stop"),run=stop}
  elseif onTrial(slot,pick.item) then v.action=mine(slot)
  else v.action={label=T("action.wear"),tip=T("action.tryTip"),run=function()
   if pick.entry and pick.verdict.plan and pick.verdict.plan.index then
    L.pick=pick.item;pick.item.result=pick.item.result or pick.entry.plan;L.tryOn(pick.verdict.plan)
   else
    E.preview(pick.item,pick.verdict)
    if not S.ep and S.beta.plays() and not S.profile().error then S.simulate(false,true,true) end
   end
  end} end
  if pick.place then v.second={label=T("action.map"),tip=T("action.mapTip"),run=function() E.pickPlace(pick.place.key) end}
  else v.second={label=T("action.detail"),tip=T("action.detailTip"),run=function() E.open(pick.item) end} end
 end
 v.chart=c
 v.title=M.slotNames[slot]
 -- A tank who holds a two-hander: the page says why it offers less damage, and what a shield asks for (Goals.lua).
 local wide=(db.items[S.live.gear[16]] or {}).hand==4
 local grip=wide and S.roles.now and S.roles.shield(S.roles.now)
 local free=grip and #c.options>1 and (slot==16 and "page.slotFree" or slot==17 and "page.slotShield")
 -- The estimate of his level is announced once a column shows it. At level 60 the amber of a piece has its reason above the chart.
 local fights,aside=false,false
 for _,o in ipairs(c.options) do
  local r=o.verdict
  fights=fights or r and r.facts and r.facts.fights
  aside=aside or r and r.delta and not o.rough and V.badge(r)=="check"
 end
 v.sub=T(free or c.facts and (fights and S.facts.said("page.slotBeta",fights) or "page.slotFacts") or (S.ep and "plain." or "")..(aside and "page.slotAside" or "page.slot"),S.yours(slot,c.worn))
 if #c.options==(c.own and 1 or 0) then
  -- Nothing is looked for in the hand that a two-handed weapon fills: a shield is not "nothing better".
  local filled=slot==17 and wide and "page.slotFilled" or slot==16 and grip and "page.slotGrip"
  -- An idol, a libram or a totem only has an effect: "nothing better" would be a guess for a role that has no order of them
  -- (Path.lua). The first libram that is not made by an enchanter for himself asks for level 52.
  local relic=slot==18 and not S.engine and ({PALADIN=true,SHAMAN=true,DRUID=true})[S.class.key]
   and (not S.path.ranked(worn) and "page.slotRelic" or S.class.key=="PALADIN" and not worn and S.live.level<52 and "page.slotLibram")
  v.empty=G.blocked or T(filled or relic or (G.ready or c.facts and G.collected) and "page.slotBest" or G.waiting() and "page.goalsAsk" or "page.search")
 end
 -- Switched off, the pieces of the bags still answer. The rest of the game waits for a click.
 if not G.blocked and G.waiting() and #G.places==0 then v.second={label=T("action.seek"),tip=T("set.goalsText"),run=G.ask} end
 v.back={label=T("action.back"),run=function() E.enter(1) end}
 v.more={label=T("action.pieces"),tip=T("action.piecesTip"),run=function() E.lab("pieces",slot) end}
end

-- ---- page 2, the places
local function plural(key,n,...) return T(S.many(n) and key.."s" or key,n,...) end
-- Two short sentences: what this place asks, then what stands beyond it.
local function reasons(p)
 local first,second
 local seen=p.seen and p.seen.bosses or 0
 if seen>0 then first=plural("why.seen",seen)
 elseif p.kind=="quests" then
  -- "Alone" is said once the client has confirmed it for every piece of the page.
  local alone=true
  for _,row in ipairs(p.pieces) do alone=alone and S.names.task(row.where[p.key][5])==false end
  first=T(alone and "why.quests" or "why.questsSure")
 elseif p.kind=="party" then first=T("why.party")
 elseif p.kind=="shop" then first=T("why.shop")
 elseif p.kind=="auction" then
  -- Prices are those of Auctionator. Without it, only the greens stand here.
  local priced=false
  for _,row in ipairs(p.pieces) do priced=priced or row.where.auction[6]~=nil end
  first=T(priced and "why.auction" or "why.greens")
 elseif p.kind=="craft" then first=T("why.craft")
 elseif p.kind=="world" then first=T("why.world")
 elseif p.kind=="honor" then first=T("why.honor")
 elseif not p.reach then first=G.low and T("why.level",p.at) or T(p.kind=="raid" and "why.raid" or "why.harder")
 elseif p.kind=="raid" then first=T("why.raidNow")
 elseif p.key==G.recommended then
  first=T("why.first")
  -- A craftsman, a seller or a rare monster can give as much with less effort. Nobody can promise it: said beside the advice.
  if not G.facts and not p.rough then
   for _,q in ipairs(G.places) do
    if q~=p and q.reach and q.effort<p.effort and not q.rough and q.gain>=p.gain and (q.kind=="craft" or q.kind=="auction" or q.kind=="world") then
     second=T("why.sooner",G.name(q),G.amount(q.best.value));break
    end
   end
  end
 else first=T("why.near") end
 if not second and not G.facts and p.gain>0 and not p.rough then
  for _,near in ipairs({true,false}) do
   for _,q in ipairs(second and {} or G.places) do
    if q~=p and (q.reach or false)==near and q.effort>=p.effort and not q.rough and q.gain>=p.gain*1.15 and q.kind~="honor" then second=T("why.beyond",G.name(q),G.amount(q.best.value));break end
   end
  end
  if not second and p.key==G.recommended and p.tier<3 then second=T("why.enough") end
 elseif G.facts and p.key==G.recommended and p.kind~="quests" then second=T("why.most") end
 if G.facts and p.kind=="quests" then
  local near=0
  for _,row in ipairs(p.pieces) do if row.value.near then near=near+1 end end
  if near>0 then second=plural("why.here",near) end
 end
 return first..(second and " "..second or "")
end
local function map(v,env)
 local current=not G.facts and G.current()
 local m={places={},progress=G.total>0 and G.done/G.total or 0,ready=G.ready,facts=G.facts or S.facts.available() or nil,hidden=G.hidden,error=G.error}
 local key=E.place
 for j,p in ipairs(G.shown) do
  local place={key=p.key,icon=S.emblem.of(p.key) or "inv_misc_spyglass_01",index=j,name=G.name(p),tier=p.tier,effort=p.effort,reach=p.reach and not (G.facts and p.gain==0) or false,rough=p.rough,seen=p.seen,at=p.at,kind=p.kind,
   recommended=p.key==G.recommended or nil,followed=G.following(p.key) and true or nil,count=#p.pieces,gain=p.gain,
   -- A leader that more fights can still move says so. Without any piece yet, three dots.
   amount=G.facts and tostring(p.gain>0 and p.gain or #p.pieces) or p.best and current and (p.rough and "≈ " or "")..G.amount(p.best.value) or "…",p=p}
  -- Under the mouse, a pin says why it is for now or for later.
  place.tip=place.name.."\n"..reasons(p)
  place.open=function() E.place=p.key;E.first=1 end
  m.places[j]=place
  if p.key==key then m.selected=place end
 end
 if not m.selected then
  for _,place in ipairs(m.places) do if place.recommended then m.selected=place end end
 end
 if not m.selected and G.ready then m.selected=m.places[1] end
 local pick=m.selected
 if pick then
  pick.why=reasons(pick.p)
  local all=G.together(pick.p)
  pick.together=all and all.delta>all.margin and {amount=G.amount(all),margin=all.margin,count=all.count,left=all.left} or nil
  pick.pieces={}
  for j,row in ipairs(pick.p.pieces) do
   local o=piece(row,row.value,pick.p,env)
   o.open=function() E.pickSlot(row.value.slot,row.key) end
   pick.pieces[j]=o
  end
  v.action={label=T(pick.followed and "action.unfollow" or "action.follow"),tip=T(pick.followed and "action.unfollowTip" or "action.followTip"),run=function() G.follow(pick.key) end}
  if pick.count>2 or E.all then
   v.second={label=E.all and T("action.back2map") or T("action.all",pick.count),tip=T("action.allTip"),run=function() E.all=not E.all or nil;E.first=1 end}
  end
  if E.all then m.all=pick.pieces end
 end
 -- The outfit to aim for: one click away, then what is left of it.
 if G.settled() or S.state.ideal and G.ready and not G.facts and not S.ep then
  local t=S.ideal.progress()
  local function open() E.lab("sets");S.workshop.rooms.sets.view="best";if not t then S.ideal.choose("free") end end
  if not t then m.aim={label=T("goal.aim"),tip=T("goal.aimTip"),run=open}
  else
   local left=#t.left
   local tip=left==0 and T("goal.aimedAll") or left==1 and T("goal.aimedOne") or T("goal.aimedTip",left)
   if t.gap then tip=tip.."\n"..T("goal.aimedGap",(G.amount(t.gap)),S.measure=="hold" and S.around(t.gap.margin) or string.format("%.0f",math.max(1,t.gap.margin))) end
   m.aim={label=T("goal.aimed",t.have,t.all)..(t.gap and left>0 and t.gap.delta>t.gap.margin and "   "..G.amount(t.gap).." "..S.unit or ""),tip=tip.."\n"..T("goal.aimedOpen"),run=open,
    gap=t.gap and left>0 and t.gap.delta>t.gap.margin or nil,part=t.all>0 and t.have/t.all or 0}
  end
 end
 m.blocked=G.blocked and true or nil
 v.map=m
 v.title=T("page.goals")
 v.sub=m.all and T("page.goalsPieces",pick.name) or T(m.facts and "page.goalsFacts" or "page.goalsHow")
 if #m.places==0 then
  m.idle=G.waiting() and not G.blocked or nil
  v.empty=G.blocked or m.error and T("reason.engine") or T(G.ready and "page.goalsBest" or m.idle and "page.goalsAsk" or "page.search")
  if m.idle then v.action={label=T("action.seek"),tip=T("set.goalsText"),run=G.ask} end
 end
end

-- ---- settings, in plain words. Each one changes an option that already exists.
local pages={}
pages[1]=function()
 local d=DeltaSimDB
 local list={
  {kind="switch",key="auto",on=d.lootAuto and true or false,run=function() S.auto.set(not d.lootAuto) end},
  {kind="switch",key="guide",on=S.display.guided(),run=function() S.display.guide(not S.display.guided()) end},
  {kind="choice",key="guides",options={
   {label=T("set.quest"),on=d.questPopup==true,run=function() d.questPopup=d.questPopup~=true;S.quests.draw() end},
   {label=T("set.loot"),on=d.lootPopup==true,run=L.togglePopup},
   {label=T("set.level"),on=d.reminders==true,run=function() d.reminders=d.reminders~=true;S.reminders.draw() end}}},
 }
 if S.bags then list[#list+1]={kind="switch",key="bags",on=d.bagMarks~=false,run=function() S.bags.set(d.bagMarks==false) end} end
 if S.engine then list[#list+1]={kind="switch",key="worth",on=d.sheetWorth~=false,run=function() d.sheetWorth=d.sheetWorth==false;S.dock.tag() end} end
 local other=S.gearscore.other()
 list[#list+1]={kind="switch",key="gearscore",text=other and T("set.gearscoreOther",other),on=d.gearScore~=false,run=function() d.gearScore=d.gearScore==false;S.gearscore.show() end}
 return list
end
pages[2]=function(v)
 local list={}
 if S.roles.now then S.roles.settings(list) end
 if S.ep and S.engine then list[#list+1]={kind="note",key="score"}
 elseif S.engine and v.contexts and not v.roles then list[#list+1]={kind="choice",key="context",options=v.contexts}
 elseif S.beta.possible() then
 elseif S.engine then list[#list+1]={kind="note",key="low"} end
 if S.beta.possible() or S.beta.answers() then
  local on=S.beta.on() or S.beta.answer()~=nil
  list[#list+1]={kind="switch",key=S.beta.answers(true) and "beta."..S.roles.now.side or "beta",on=on,run=function() S.beta.set(not on) end}
 end
 if S.live.level==60 then
  local state=S.state
  local function raids(value) return function() state.raids=value;G.settle() end end
  list[#list+1]={kind="switch",key="upcoming",on=state.showUnreleased and true or false,run=function() state.showUnreleased=not state.showUnreleased or nil;S.planner.phase=S.planner.defaultPhase();G.quiet=nil end}
  list[#list+1]={kind="choice",key="raids",options={{label=T("set.guess"),on=state.raids==nil,run=raids(nil)},{label=T("set.yes"),on=state.raids==true,run=raids(true)},{label=T("set.no"),on=state.raids==false,run=raids(false)}}}
 end
 -- These two rooms answer at level 60 only, like the fights they describe.
 if S.workshop.useful("target") then
  list[#list+1]={kind="choice",key="fight",options={{label=T("set.open"),run=lab("target")}}}
  list[#list+1]={kind="choice",key="ready",options={{label=T("set.open"),run=lab("prep")}}}
 end
 return list
end
pages[3]=function()
 local d=DeltaSimDB
 -- An older size lights the nearest choice.
 local options,scales,near={},{.8,.9,1,1.15,1.3},nil
 for j,n in ipairs(scales) do if not near or math.abs(S.ownScale()-n)<math.abs(S.ownScale()-scales[near]) then near=j end end
 for j,n in ipairs(scales) do
  options[j]={label=S.percent(math.floor(n*100+.5)),on=j==near,run=function() d.windowScale=n end}
 end
 local list={{kind="choice",key="size",options=options}}
 if S.dock then list[2]={kind="switch",key="dock",on=S.dock.wanted(),run=function() d.docked=d.docked==false;if S.dock.wanted() then S.dock.attach() else S.dock.detach() end end} end
 list[#list+1]={kind="choice",key="tour",options={{label=T("set.see"),run=S.tour.start}}}
 local function long(all,tips) return function() d.detailed,d.tips=all,tips;S.auto.refresh() end end
 list[#list+1]={kind="choice",key="detail",options={{label=T("set.short"),on=not d.detailed and not d.tips,run=long()},
  {label=T("set.stats"),on=not d.detailed and d.tips=="stats",run=long(nil,"stats")},{label=T("set.whole"),on=d.detailed and true or false,run=long(true)}}}
 if S.tracker then list[#list+1]={kind="switch",key="tracker",on=d.tracker~=false,run=function() S.tracker.set(d.tracker==false) end} end
 -- The texts of this session are already written: the choice waits for the next one, and says so in its own words.
 local G=S.language
 local function speak(key) return function() d.language=key;S.message=G.wanted()~=G.key and G.list[G.wanted()]["set.languageNext"] or nil end end
 local tongues={{label=T("set.languageAuto"),on=d.language==nil,run=speak()}}
 for _,q in ipairs(G.order) do tongues[#tongues+1]={label=q.name,on=d.language==q.key,run=speak(q.key)} end
 list[#list+1]={kind="choice",key="language",options=tongues}
 return list
end
pages[4]=function()
 local d,list=DeltaSimDB,{}
 local function choice(key,field,values)
  local options={}
  for _,q in ipairs(values) do options[#options+1]={label=q[2],on=d[field]==q[1],run=function() d[field]=q[1] end} end
  list[#list+1]={kind="choice",key=key,options=options}
 end
 -- Below level 60 nothing here has an effect yet but the speed: one line says what waits.
 local fights=S.engine and S.live.level==60
 if S.engine and not fights then list[1]={kind="note",key=(S.beta.on() or S.beta.answer()) and "count" or "low"}
 elseif fights and (S.mana or S.ep) and not (S.roles.now and #S.roles.now.profiles==0) then
  list[1]={kind="choice",key="method",options={{label=S.mana and S.mana.aims and S.roles.now.side=="hold" and T("set.fought") or S.mana and S.mana.heals and T("unit.heal") or "DPS",on=not S.ep,run=function() if S.ep then S.toggleMode(false) end end},
   {label="EP",on=S.ep and true or false,run=function() if not S.ep then S.toggleMode(true) end end}}}
 end
 if fights and not S.ep then choice("fights","iterations",{{200,"200"},{500,"500"},{1000,"1000"}}) end
 choice("speed","budget",{{3,T("set.gentle")},{5,T("set.normal")},{8,T("set.fast")}})
 if fights and not S.ep then
  if S.measure~="heal" then list[#list+1]={kind="choice",key="vary",options={{label=T("set.fixed"),on=d.durationVariation==0,run=function() d.durationVariation=0;S.changed() end},{label="± "..T("fight.seconds",5),on=d.durationVariation==5,run=function() d.durationVariation=math.min(d.duration-1,5);S.changed() end}}} end -- a healer has no choice (X.around, Modes.lua)
  list[#list+1]={kind="choice",key="seed",options={{label=T("set.newSeed"),run=function() S.newSeed();if not S.profile().error then S.simulate(false,true,true) end end}}}
 end
 if fights then list[#list+1]={kind="switch",key="goals",on=d.goalsAuto~=false,run=function() d.goalsAuto=d.goalsAuto==false end} end
 return list
end
-- What the client answers to DeltaSim, to copy (Checkup.lua): no row, a page of its own.
pages[5]=function() return {} end
-- The outfits that the game keeps for him, and what each one is for (Wardrobe.lua).
pages[6]=function() return S.wardrobe.settings(S.wardrobe.page) end
local shelf={1,2,6,3,4,5}
local function settings(v)
 local index=type(E.settings)=="number" and E.settings or 1
 local set={index=index,title=T("set.title"..index),about=T("set.about"..index),names={},rows=pages[index](v),pick=function(i) E.settings=i end}
 for j,i in ipairs(shelf) do set.names[j]={T("set.page"..i),i} end
 for _,row in ipairs(set.rows) do row.title,row.text=row.title or T("set."..row.key),row.text or T("set."..row.key.."Text") end
 v.settings=set
 v.title,v.sub=T("nav.settings"),set.about
end

-- ---- the character: what a click on each slot does, and what each slot shows
-- What the row of places writes under each piece: the most this place can gain, from what the player owns or from what is
-- within reach. sure is a settled gain, the only one in color.
local function most(v,slot)
 local top
 for _,e in ipairs(v.hold.gains) do
  for _,r in ipairs(e.rows) do if r.slot==slot and r.delta and r.direction=="gain" and not r.partial then top=math.max(top or 0,r.delta) end end
 end
 -- Just after level 60, the places still hold what they said in statistics.
 -- What the search found for another fight or another outfit waits for its new fights: three dots, not an old number.
 local one=v.current and G.top(slot) or nil
 if one and not G.rough(one.value) then top=math.max(top or 0,one.value.delta) end
 if top and top>=.05 then return {text=whole(top),sure=true} end
 -- Under a small picture an estimate has no decimal: seventeen of them stand side by side.
 if one and one.value.delta>=.05 then return {text="≈"..(one.value.delta>=.95 and S.written(string.format("%+.0f",one.value.delta)) or whole(one.value.delta)),tip=T("page.slotGuess",whole(one.value.delta).." "..S.unit)} end
 if one or G.awake and not G.ready or not G.facts and G.sign and not v.current then return {text="…",tip=T("page.slotWait")} end
 -- Nothing better within reach is no equality: the page of the slot can still hold the piece of a raid.
 return G.ready and {text="0",tip=T("page.slotNone")} or nil
end
local function marks(v)
 local out={}
 -- One question for the seventeen places: a search that starts again would build its answer for each.
 v.current=not G.facts and G.current()
 local lit={}
 if v.map and v.map.selected then for _,o in ipairs(v.map.selected.pieces) do lit[o.slot]=o end end
 for _,slot in ipairs(M.slots) do
  local data=v.slots[slot]
  local m={id=data.id,fn=function() E.pickSlot(slot) end}
  local tip=T("page.slotTip")
  if v.page==1 then
   m.selected=E.slot==slot or nil
   m.mark=v.hold.better[slot] and "up" or v.hold.open[slot] or nil
   m.weak=v.weak==slot or nil
   -- Below level 60 no gain is a number: one word, under the place that lags behind.
   if S.facts.available() then m.best=m.weak and {text=T(data.id and "sheet.weak" or "sheet.weakEmpty"),weak=true} or nil else m.best=most(v,slot) end
   if m.weak then tip=T("home.weakTip").."\n"..tip end
   -- An arrow alone on a piece that he wears reads as "this one is better", which it means in the bags: the better one is shown, and named.
   local e=m.mark and (v.hold.better[slot] or v.hold.look[slot])
   if e then
    local row=e.verdict.rows[e.verdict.best or 1]
    local gain=m.mark=="up" and (V.amount(row) or row.facts and row.facts.fights and S.facts.cell(row.facts.fights).text)
    m.better=m.mark=="up" and not data.changed and {id=e.id,icon=e.item.icon,quality=e.quality} or nil
    tip=T(m.mark=="up" and "page.slotOwn" or "page.slotLook",e.name)..(gain and "   "..gain or "").."\n"..tip
   end
  elseif v.page==5 then
   m.selected=S.workshop.slot()==slot or nil
   tip=T("work.slotTip")
  elseif v.page==2 and v.map.selected then
   local o=lit[slot]
   m.lit,m.dim=o and true or nil,not o or nil
   if o then
    -- A role can ask for a trade-off: its sign says so.
   m.mark=o.later and "none" or not S.engine and V.badge(o.verdict) or "up";m.fn=o.open
    tip=o.name.."   "..(o.value.delta and G.amount(o.value).." "..v.unit or "").."\n"..o.from.."\n"..tip
   end
  end
  -- On trial, a place left empty too: the right button puts the piece of the player back.
  if data.changed then
   local info=db.items[data.id]
   local open=m.fn
   m.tried={id=data.id,icon=info and info.icon,quality=info and info.q}
   m.fn=function(button) if button=="RightButton" then S.workshop.back(slot) else open() end end
   tip=T("page.slotBack").."\n"..tip
  end
  m.tip=tip
  out[slot]=m
 end
 v.marks=out
 local n=0
 for _ in pairs(lit) do n=n+1 end
 v.many=n>4 or nil
end
function E.model()
 local sheet,live=S.sheet,S.live
 local _,unit,blocked=S.method()
 local profile=S.profile()
 local env=V.env()
 local v={page=E.page,navigate=E.navigate,
  name=live.name or "",class=S.class and T("class."..S.class.key) or "",level=live.level or 60,
  gear=sheet.gear,slots=slots(sheet,live),unit=unit,first=E.first,scroll=E.scroll}
 local facts=blocked and S.facts.available()
 v.missing=not blocked and profile.error or nil
 v.busy=S.busy and not S.comparing or nil
 v.stop=S.busy and stop or nil
 result(v,profile,blocked)
 if not S.engine or not blocked and not v.missing then contexts(v) end
 v.offer=S.fight.ways().dps
 if v.missing then repair(v,profile) end
 -- The verdict of each piece of the bags is read for the page that shows them.
 if v.page==1 then v.hold=owned() end
 if v.page==1 and E.slot then chart(v,env) elseif v.page==1 then equipment(v) elseif v.page==2 then map(v,env)
 elseif v.page==3 then
  local both=S.engine and not S.ep and v.level==60
  -- The way of the character has its own page, at every level where it has one (History.lua).
  local way=S.history.kind()
  if E.past and way then
   v.past=true;v.title,v.sub=T("history.title"),S.history.sub()
   v.back={label=T("fight.title"),run=function() E.face() end}
  elseif E.real then
   v.real=true;v.title,v.sub=T("real.view.real"),T(both and "real.view.realTip" or "real.view.low")
   v.back={label=T("fight.title"),run=function() E.face() end}
  else
   v.fight=S.fight.model()
   v.title,v.sub=v.fight.title or T("page.fight"),v.fight.sub or ""
   v.back={label=T("real.view.real"),tip=not both and T("real.view.low") or nil,run=function() E.face("real") end}
   if way then v.more={label=T("history.title"),tip=S.history.sub(),run=function() E.face("past") end} end
  end
 elseif v.page==5 then S.workshop.model(v)
 else settings(v) end
 E.count=v.items and #v.items or v.map and v.map.all and #v.map.all or 0
 E.rows=v.items and 7 or 8
 v.trial=trial()
 if v.trial then v.reset,v.resetTip=v.trial.run,v.trial.tip end
 -- The focused piece on the character of the workshop, among everything else that fits there.
 if v.items and v.selected and v.selected.focus and not v.selected.free then
  local pick,row=v.selected.item,v.selected.focus
  v.numbers=function()
   if row.facts or row.delta then E.preview(pick,row) end
   E.lab("pieces",row.slot);S.workshop.run()
  end
 end
 v.message=S.message
 fades()
 marks(v)
 return v
end
-- Read by Layout.lua before each drawing. recovering: a page failed, the frame and its tabs are left.
function S.essentialModel(recovering)
 if not S.live or not S.sheet then return end
 if recovering then
  return {page=0,navigate=function(page) E.page=0;E.navigate(page) end,name=S.live.name or "",class=T("class."..S.class.key),level=S.live.level or 60,
   gear=S.sheet.gear,slots={},marks={},unit=S.unit,title=T("page.lost"),sub=T("page.lostText"),subtitle=""}
 end
 -- What the player looks at is measured first.
 G.watch(E.page==2 and E.place or nil,E.page==1 and E.slot or nil)
 local v=E.model()
 -- Then the piece that he reads there, further than the others: one of the game with the goals, one of his own with the tooltips.
 local o=v.chart and v.chart.selected
 local own=o and o.entry and o.value.delta and o.value.n and not S.ep and not S.busy and not G.known(o.value) and o.item or nil
 G.study(o and o.row and o.key or nil,v.chart and E.slot or nil)
 S.auto.improve("slot",own,own and G.further(o.value))
 S.dockSlots=v.marks
 return v
end
