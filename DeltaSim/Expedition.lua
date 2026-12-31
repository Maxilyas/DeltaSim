-- The main window. Presentation only: navigation, comparisons and places belong to Essential.lua.
-- Two stones side by side, the character and the panel. Attached to the character window of the
-- game (Dock.lua), only the panel is drawn and the game's own slots replace ours.
local S,db,M=DeltaSim,DeltaSimCatalog,DeltaSimProfiles
local F,V,T=S.native,S.verdict,S.text
local fmt=string.format
local gold,ink,dim,tone,tier=F.gold,F.ink,F.dim,F.tone,F.effort
local EDGE,SHEET,WIDE,TALL,GAP=16,400,816,640,12
-- The body of a page, and what stays of it under the row of places.
local CHART,HIGH=780,302
local W={}
S.view=W
-- Empty units above the bronze edge: the dock levels it with the top of the character window.
W.blank=EDGE-4
-- Nothing is drawn outside this size.
function W.size()
 return 2*EDGE+WIDE+(S.dock and S.dock.active() and 0 or SHEET+GAP),2*EDGE+TALL+26
end
local comma=S.comma
local function plain(text) return (text:gsub("|cff%x%x%x%x%x%x",""):gsub("|r","")) end
local long,fit,lay=F.width,F.fit,F.lay
-- A row of places that is too long loses its last ones, never half of a name.
local function whole(text,w)
 if long(text,10)<=w or not text:find(", ",1,true) then return text end
 while long(text.."…",12)>w and text:find(", ",1,true) do text=text:match("^(.*), ") end
 return text.."…"
end
local function capital(text) return (text:gsub("^%l",string.upper)) end
local digits=S.figure
local function name(v) return v and (v.name or S.names.of(v.id)) or T("roll.empty") end
local function quality(ui,v) return ui.qcolor[v.quality or (db.items[v.id] or {}).q] or dim end
-- "+38" from ten up, "+4,5" below: a tenth of a DPS never decides anything beyond that.
local function short(delta) return math.abs(delta)<.05 and "=" or S.signed(delta) end
-- A gain that more fights can still move says so: a sign before it, and never a color.
local function gain(o)
 local delta=o.value.delta
 if o.rough then return math.abs(delta)<.05 and "…" or "≈ "..short(delta),dim end
 return short(delta),tone[(V.answer(o.verdict))]
end
local room=S.around
local function amount(r) if r.delta and r.unit then return short(r.delta) end end
-- What does not count for a role is written in grey: the page of the role says so.
local function shade(cell) return cell.tone=="gain" and tone.up or cell.tone=="loss" and tone.down or S.roles.now and "9C9588" or ink end
local function rowTip(r)
 local lines={M.slotNames[r.slot] or ""}
 if r.view then
  lines[2]=r.view.label
  if r.view.reading and r.view.reading~=r.view.label then lines[#lines+1]=r.view.reading end
  for _,cell in ipairs(r.view.cells) do lines[#lines+1]=cell.tip end
 else
  local text=V.amount(r)
  lines[2]=V.label(r)..(text and "    "..text or "")
  if r.margin and text then lines[#lines+1]=T("tip.margin",room(r.margin))..(r.samples and r.samples>0 and "   ·   "..T("tip.samples",r.samples) or "") end
  lines[#lines+1]=V.because(r)
  local beside=V.beside(r)
  if r.least and beside~=r.warnings[1] then lines[#lines+1]=beside end
 end
 lines[#lines+1]=V.charm(r)
 for _,list in ipairs({r.sets or {},not r.view and r.reasons or (r.view and #r.view.cells==0 and r.reasons) or {},r.warnings or {}}) do
  for _,v in ipairs(list) do lines[#lines+1]=v end
 end
 return table.concat(lines,"\n")
end
-- r: the row whose answer is told, with the block of the bags (Hover.lua). from: where the piece comes from. notes: what a click does.
local function hover(ui,v,x,y,w,h,fn,tip,r,from,notes)
 local extra=tip or v.tip or ""
 local area=ui.hit(x,y,w,h,fn,name(v)..(extra~="" and "\n"..extra or ""),v.id,v.slot)
 area.link=v.link;area.inventory=v.inventory;area.previewLink=v.previewLink;area.nativeTip=extra
 if r then area.answer={row=r,from=from,notes=notes,required=v.verdict and v.verdict.required or v.later} end
 return area
end
local function icon(ui,v,x,y,size)
 if v.id then F.slot(ui,x,y,size,v,quality(ui,v)) else F.empty(ui,x,y,size) end
 -- Its numbers count an object of the left hand: both pictures are there.
 local small=v.mate and math.floor(size*.55)
 if small then F.slot(ui,x+size-small+5,y+size-small+3,small,v.mate,quality(ui,v.mate)) end
end

-- What he owns for a place: the picture of the better piece in the corner, and the arrow on it. Another answer keeps its sign alone.
local function owned(ui,mark,x,y,size)
 local b=mark.better
 if not b then return F.mark(ui,mark.mark,x+size-3,y+(size>40 and 3 or 2),size>40 and 20 or 17) end
 local small=math.floor(size*.5)
 F.slot(ui,x+size-small+5,y-5,small,b,quality(ui,b))
 F.mark(ui,mark.mark,x+size+1,y+small-2,math.floor(small*.72))
end

-- ---- the character, drawn by the addon when its panel stands alone
local places={1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18}
local function told(data,mark,slot)
 local tip=(data.enchantInfo and S.describe.enchant(data.enchantInfo).."\n" or "")..(mark.tip or "")
 return data.id and tip or M.slotNames[slot].."\n"..tip
end
local function sheet(ui,v,X,Y)
 F.window(ui,X,Y,SHEET,TALL,S.shorten(v.name,24),T("sheet.who",v.class,v.level))
 ui.add("under",X+74,Y+84,252,444,{color="57503F"});ui.add("fill",X+75,Y+85,250,442,{color="10161A"})
 F.stretch(ui,"glow","halo",X+75,Y+110,250,380,"3B5560",.75)
 ui.add("model",X+80,Y+96,240,410,{gear=v.gear,asset="native_hero"})
 for i,s in ipairs(places) do
  local x=i>14 and X+116+(i-15)*62 or i<8 and X+18 or X+338
  local y=i>14 and Y+540 or Y+92+(i-1)%7*58
  local data,mark=v.slots[s] or {},v.marks[s] or {}
  icon(ui,data,x,y,44)
  local e=data.enchantInfo
  if e then
   ui.add("badge",x+27,y+27,16,16,{color="0A0908"})
   local badge=ui.icon(x+28,y+28,14,{icon=e.icon},e.apply)
   badge.product=e.product;badge.k="mini"
  end
  if data.changed then F.stretch(ui,"skin6","plate",x+1,y+30,42,13);F.text(ui,x+1,y+29,42,14,T("sheet.tried"),"9FD8FF",10,"CENTER") end
  if mark.weak and not data.changed then F.stretch(ui,"skin6","plate",x-3,y+30,50,13);F.text(ui,x-3,y+29,50,14,T(data.id and "sheet.weak" or "sheet.weakEmpty"),tone.same,10,"CENTER") end
  if mark.dim then F.stretch(ui,"skin6","gloss",x,y,44,44,"0A0908",.66) end
  if mark.selected or mark.lit then F.stretch(ui,"skin6","select",x-8,y-8,60,60,nil,not mark.selected and v.many and .38 or nil) end
  if mark.mark then owned(ui,mark,x,y,44) end
  hover(ui,data,x-3,y-3,50,50,mark.fn,told(data,mark,s))
 end
end
-- The same places in a row, above the page of the equipment and the page of one of them: nobody has to guess that the
-- character can be clicked. Under each piece, the most that this place can gain.
local function strip(ui,v,X,Y)
 local pitch=CHART/#places
 for i,s in ipairs(places) do
  local data,mark=v.slots[s] or {},v.marks[s] or {}
  local x=math.floor(X+(i-.5)*pitch-18+.5)
  icon(ui,data,x,Y,36)
  if data.changed then F.stretch(ui,"skin6","plate",x+1,Y+23,34,12);F.text(ui,x-3,Y+22,42,13,T("sheet.tried"),"9FD8FF",10,"CENTER") end
  if mark.selected then F.stretch(ui,"skin6","select",x-7,Y-7,50,50) end
  if mark.mark then owned(ui,mark,x,Y,36) end
  local best=mark.best
  -- Without a number, one place alone says something: its words can go past it.
  -- A share takes the place of its sign, in both languages: its space goes, and two points of its size when it is an estimate.
  if best then
   local text=best.text:gsub("(%d) %%$","%1%%")
   local share=text:find("%%$")
   F.text(ui,x-(best.weak and 17 or 4),Y+37,best.weak and 70 or 44,17,text,best.sure and tone.up or best.weak and tone.same or dim,share and not best.sure and 11 or (best.weak or share) and 12 or 13,"CENTER")
  end
  hover(ui,data,x-4,Y-3,44,58,mark.fn,told(data,mark,s)..(best and (best.tip or best.sure and T("page.slotMost",best.text.." "..v.unit)) and "\n"..(best.tip or T("page.slotMost",best.text.." "..v.unit)) or ""))
 end
end

-- ---- what every page shares: title, tabs, the worth of the sheet and the kind of fight
local pages={{1,"gear"},{2,"goals"},{3,"fight"},{5,"work"},{4,"settings"}}
local function frame(ui,v,X,Y)
 for i,p in ipairs(pages) do F.tab(ui,X+18+(i-1)*122,Y+TALL,118,T("tab."..p[2]),v.page==p[1],function() v.navigate(p[1]) end) end
 F.window(ui,X,Y,WIDE,TALL,v.title,fit(v.message or v.sub or "",13,WIDE-60))
 -- The signs of the page in a few lines, beside its name: what the guided tour says once, always at hand.
 -- A role that nothing fights for reads its own words (Roles.lua), and so does whoever compares by points.
 local at="help."..(v.page==1 and v.chart and "slot" or v.page)
 if S.beta.on() and S.texts[at.."Beta"] then at=at.."Beta"
 elseif S.facts.available() then at=S.texts[at.."Low"] and at.."Low" or at elseif S.ep then at="plain."..at end
 local help=S.texts[at] and not (v.past or v.real) and T(at)
 if help then
  local own=v.page==1 and S.beta.answer()
  local hint=own and T("beta.sign."..own) or (v.page==1 or v.page==3) and S.beta.hint()
  if hint then help=help.."\n"..hint end
  local hx=X+WIDE/2+long(v.title,18)/2+10
  F.help(ui,hx,Y+15,18,help)
 end
 F.button(ui,X+WIDE-38,Y+11,26,26,"×",function() S.frame:Hide() end,"red",T("set.close"))
 if v.back then F.button(ui,X+14,Y+12,v.back.wide or 142,28,v.back.label,v.back.run,v.back.wide and "red" or "dark",v.back.tip,13) end
 if v.more then F.button(ui,X+WIDE-188,Y+12,142,28,v.more.label,v.more.run,"dark",v.more.tip,13) end
 F.text(ui,X+WIDE-190,Y+TALL+9,172,18,T("display.version",S.auto.build),dim,11,"RIGHT")
end
-- The buttons at the right of the bar: the kind of fight, or the role of a class that has several. Names of roles are
-- longer: each button then has the width of its own.
-- Something is on trial: the bar turns gold, shows each change and says how to come back. The same on every page.
local function pictured(ui,q,x,y,size)
 if q.enchant then
  F.stretch(ui,"skin4","rim",x,y,size,size,"7E9ED6")
  ui.icon(x+2,y+2,size-4,{icon=q.enchant.icon},q.enchant.apply).product=q.enchant.product
 elseif q.talents then
  F.stretch(ui,"skin4","rim",x,y,size,size,"7E9ED6");F.text(ui,x,y,size,size,"T",gold,size*.55,"CENTER")
 elseif q.id then F.slot(ui,x,y,size,q,quality(ui,q)) else F.empty(ui,x,y,size) end
end
local function trial(ui,v,X,y,right)
 local t=v.trial
 local left=X+14
 F.well(ui,left,y-5,right-left,48,true)
 local x=left+12
 if v.value then
  local number=v.unit=="EP" and comma(fmt("%.0f",v.value)) or digits(v.value)
  local w=math.ceil(long(number,25))+6
  F.text(ui,x,y,w,38,number,v.stale and dim or ink,25)
  local wide=math.ceil(long(v.unit,11))+4
  if v.gain then
   local face=v.gainMargin and math.abs(v.gain)<=v.gainMargin and "same" or v.gain>0 and "up" or "down"
   local text=short(v.gain)
   wide=math.max(wide,math.ceil(long(text,17))+4)
   F.text(ui,x+w,y,wide,22,text,v.stale and dim or tone[face],17)
  end
  F.text(ui,x+w,v.gain and y+20 or y+10,wide,16,v.unit,dim,11)
  ui.hit(x-6,y-2,w+wide+8,42,nil,v.summaryTip or v.subtitle)
  if v.busy then ui.add("fill",x,y+38,math.max(1,(w+wide)*(S.progress or 0)),2,{color="FFD94F"}).progressBar=w+wide end
  x=x+w+wide+12
 elseif v.missing then
  -- What stands in the way of a number: a hand left empty, talents to choose.
  F.text(ui,x,y,250,38,lay(v.missing,13,250,2),tone.same,13,nil,2)
  ui.hit(x-6,y-2,258,42,nil,v.missing)
  x=x+266
 end
 local button=math.max(128,math.ceil(long(t.label,14))+22)
 local at=right-button-7
 F.button(ui,at,y+1,button,36,t.label,t.run,"red",t.tip,14)
 local n=#t.items
 if v.undo then
  -- The word gives way to an arrow before the pictures lose their place.
  local wide=math.ceil(long(T("work.undo"),13))+18
  local brief=at-wide-13-x<math.max(76,29*math.min(n,3))
  if brief then wide=34 end
  at=at-wide-5
  F.button(ui,at,y+3,wide,32,brief and "" or T("work.undo"),v.undo,"dark",T("work.undo")..".  "..T("work.undoTip"),13)
  if brief then F.stretch(ui,"skin7","undo",at+6,y+8,22,22,"EFE8DA") end
 end
 -- As many pictures as there is room for, then how many are left.
 local free=math.max(1,at-x-8)
 local most=math.max(1,math.floor((free+3)/29))
 local shown=n>most and most-1 or n
 F.text(ui,x,y-3,free,15,fit(T("bar.trying"),11,free),gold,11)
 for j=1,shown do
  local q=t.items[j]
  local px=x+(j-1)*29
  pictured(ui,q,px,y+13,26)
  ui.hit(px-1,y+12,28,28,q.run,(q.slot and M.slotNames[q.slot].."\n" or "")..q.name.."\n"..T("bar.tryTip"),q.id)
 end
 if shown<n then F.text(ui,x+shown*29,y+13,30,26,"+"..(n-shown),dim,13) end
end
local function widths(v)
 local n,wide,total=#v.contexts,{},0
 for k,c in ipairs(v.contexts) do wide[k]=v.roles and math.ceil(long(c.label,14))+18 or n>3 and math.max(62,math.ceil(long(c.label,14))+20) or 86;total=total+wide[k]+6 end
 return wide,WIDE-12-total
end
local function choices(ui,v,X,Y)
 local wide,from=widths(v)
 local x=X+from
 local r=v.role
 if v.trial then
 elseif r then
  -- "[Vindicte] surtout en [Solo] [Donjon] [Raid]": who it is simulated for, one click away from the other roles.
  local word,own=math.ceil(long(T("home.mostly"),13))+2,math.ceil(long(r.label,13))+20
  F.button(ui,x-18-word-own,Y+2,own,34,r.label,r.run,"dark",r.tip,13)
  F.text(ui,x-10-word,Y+2,word,34,T("home.mostly"),dim,13,"RIGHT")
 else F.text(ui,x-150,Y+2,140,34,T(v.roles and "plain.home.play" or "home.play"),dim,13,"RIGHT") end
 for k,c in ipairs(v.contexts) do F.button(ui,x,Y+2,wide[k],34,c.label,c.run,c.on and "red" or "dark",c.tip,long(c.label,14)<=wide[k]-8 and 14 or 13);x=x+wide[k]+6 end
end
local function bar(ui,v,X,Y)
 local y=Y+588
 if v.trial then
  local right=X+WIDE-18
  if v.contexts then right=X+select(2,widths(v))-10 end
  -- Below level 60 no total stands here: its sentence keeps the other half.
  if not v.contexts and not v.value and not v.missing then
   right=X+430
   F.text(ui,right+16,y,WIDE-464,38,lay(v.subtitle or "",12,WIDE-466,2),dim,12,nil,2)
   ui.hit(right+12,y,WIDE-456,38,nil,v.summaryTip or v.subtitle)
  end
  trial(ui,v,X,y,right)
 elseif v.busy and not v.value then
  F.text(ui,X+20,y,190,20,T("home.running"),gold,14).progress=true
  F.timer(ui,X+20,y+24,188,10,S.progress or 0,true)
  F.button(ui,X+218,y+6,84,30,T("home.stop"),v.stop,"dark",nil,13)
 elseif v.repair then
  F.button(ui,X+18,y+2,232,36,v.repair.label,v.repair.run,"red",v.repair.tip,15)
 -- Below level 60 the page of the fight has one fight: its tile already says this number, and what is left to say is how sure it is.
 elseif v.value and not (v.fight and S.beta.on()) then
  local number=v.unit=="EP" and comma(fmt("%.0f",v.value)) or ((v.rough or S.beta.on()) and "≈ " or "")..digits(v.value)
  local w=math.ceil(long(number,27))+8
  F.text(ui,X+20,y,w,38,number,(v.stale or v.rough) and dim or ink,27)
  local worn=T(S.beta.on() and "bar.wornBeta" or "bar.worn",v.unit)
  F.text(ui,X+22+w,y+8,240,24,worn,dim,14)
  ui.hit(X+16,y,w+10+math.ceil(long(worn,14)),38,nil,v.summaryTip or v.subtitle)
  if v.busy then ui.add("fill",X+20,y+38,math.max(1,188*(S.progress or 0)),2,{color="FFD94F"}).progressBar=188 end
 else
  -- The DPS of his level is one click away: its button stands between the sentence and the roles. A class with four of them leaves less
  -- room: the first words of the sentence are enough there.
  local button=v.offer and math.ceil(long(v.offer.label,13))+22 or 0
  local free=v.offer and 580 or 770
  if v.contexts then
   local _,from=widths(v)
   free=math.min(v.offer and 292 or 330,from-math.ceil(long(T(v.roles and "plain.home.play" or "home.play"),13))-44-button)
  end
  local two=v.contexts or v.offer
  local words=v.subtitle or ""
  if two and F.rows(words,13,free)>2 then words=words:match("^(.-%.)%s") or words end
  F.text(ui,X+20,y,free,38,two and lay(words,13,free,2) or fit(words,13,free),dim,13,nil,two and 2 or nil)
  if v.summaryTip then ui.hit(X+16,y,v.contexts and free+4 or math.min(700,free),38,nil,v.summaryTip) end
  if v.offer then
   F.button(ui,v.contexts and X+26+free or X+WIDE-18-button,y+2,button,34,v.offer.label,v.offer.run,"dark",v.offer.tip,13)
  end
 end
 if v.contexts then choices(ui,v,X,y) end
end

-- ---- page 1, the list of pieces and the answer for one of them
local groups={up="items.better",same="items.open",none="items.wait",down="items.worse"}
local function group(e)
 if e.free then return "up","items.free" end
 local r=e.focus
 if not r then return "none","items.none" end
 if e.ahead and e.ahead.keep then return "up","items.keep" end
 local face=V.answer(r)
 if r.cause=="level_item" then return "none","items.later" end
 if r.cause=="untrained" then return "none","items.untrained" end
 if face=="same" and (r.direction=="equal" or r.open=="aside") then return "same","items.same" end
 if face=="none" and r.status~="pending" and r.status~="stopped" then return "none","items.none" end
 return face,groups[face]
end
-- The difference that weighs the most, as in the tooltip; without one the first that counts, then a remark. good: what a
-- trade-off brings, for a place that advises it to a role.
local function leading(r,good)
 local first
 if r.view and r.view.main and not (good and r.open=="mixed") then return r.view.main end
 for _,cell in ipairs(r.view and r.view.cells or {}) do
  if cell.tone=="gain" or cell.tone=="loss" and not (good and S.roles.now and r.open=="mixed") then return cell end
  first=first or cell
 end
 return first
end
local function brief(r)
 local number=amount(r)
 if number then return number end
 -- Its fights are on their way: an estimate, in the grey of the pieces that wait.
 if r.guess and not r.view then return "≈"..short(r.guess.delta) end
 local cell=leading(r)
 return cell and F.word(cell,11,92) or ""
end
local LIST,LINE=318,52
-- The picture of an advice without a new piece: the two poisons, the two weapons, or a letter.
local function freely(ui,e,x,y,size)
 if e.after then
  local half=math.floor(size*.68)
  icon(ui,e.after[2],x+size-half,y+size-half,half);icon(ui,e.after[1],x,y,half)
 elseif e.enchant then
  F.stretch(ui,"skin4","rim",x,y,size,size,"7E9ED6")
  ui.icon(x+3,y+3,size-6,{icon=e.enchant.icon},e.enchant.apply).product=e.enchant.product
 else F.stretch(ui,"skin4","rim",x,y,size,size,"7E9ED6");F.text(ui,x,y,size,size,e.letter or "",gold,size*.5,"CENTER") end
end
local function list(ui,v,x,top,limit)
 local entries=v.items or {}
 -- The first line that still shows the last one. The headings take room too.
 local room,last,seen=limit-top-10,math.max(1,#entries),nil
 for j=#entries,1,-1 do
  local _,key=group(entries[j])
  room=room-LINE-(key~=seen and 27 or 0);seen=key
  if room<0 then break end
  last=j
 end
 local start,lines=math.max(1,math.min(v.first or 1,last)),#entries-last+1
 S.essential.rows=lines
 F.well(ui,x,top,LIST,limit-top)
 if #entries==0 then
  F.text(ui,x+20,top+30,LIST-40,70,v.empty or T("items.empty"),dim,14,"CENTER",3)
  return
 end
 -- One sign for a heading: the one that all its pieces share, else the question.
 local sign={}
 for _,e in ipairs(entries) do
  local face,key=group(e)
  local badge=face=="same" and e.focus and V.badge(e.focus) or face
  sign[key]=(sign[key]==nil or sign[key]==badge) and badge or "check"
 end
 local y,shown=top+6,nil
 for j=0,8 do
  local e=entries[start+j]
  if not e then break end
  local face,key=group(e)
  if key~=shown then
   if y+26+LINE>limit-4 then break end
   F.mark(ui,sign[key],x+19,y+13,18)
   F.text(ui,x+34,y,LIST-44,26,T(key),tone[face],14)
   y=y+27;shown=key
  end
  if y+LINE>limit-2 then break end
  local on=v.selected==e
  local r=e.focus
  if on then F.well(ui,x+5,y,LIST-10,LINE-4,true) end
  if e.free then freely(ui,e,x+12,y+5,38) else icon(ui,e,x+12,y+5,38) end
  -- An oil or a poison in the beta (Tips.lua): the same words as a piece.
  local value=r and brief(r) or e.worth and S.facts.cell(e.worth).text or ""
  if key=="items.keep" then value=short(e.ahead.row.delta).." "..e.ahead.row.unit end
  local wide=long(value,16)>62
  -- Without a number on its right, a tip has the whole row.
  local box=e.free and value=="" and LIST-70 or wide and 158 or 186
  local size=long(name(e),13)<=box and 13 or 12
  -- What an advice says is a sentence: it ends.
  if e.free then size=select(2,F.snug(name(e),13,box,10)) end
  F.text(ui,x+58,y+3,box,22,fit(name(e),size,box),e.free and ink or quality(ui,e),size)
  if e.free then
   local words,letter=F.snug(whole(e.brief and long(e.caption,12)>box and e.brief or e.caption,box),12,box,10)
   F.text(ui,x+58,y+24,box,18,words,dim,letter)
  else F.text(ui,x+58,y+24,158,18,fit(r and e.rows and #e.rows>1 and M.slotNames[key=="items.keep" and e.ahead.row.slot or r.slot] or e.caption or "",12,158),dim,12) end
  F.text(ui,x+(wide and 211 or 241),y,wide and 92 or 62,LINE-4,fit(value,wide and 11 or 16,wide and 92 or 64),tone[face],wide and 11 or 16,"RIGHT")
  if e.free then ui.hit(x+5,y,LIST-10,LINE-4,e.open,e.name.."\n"..e.caption..(e.note and "\n"..e.note or ""))
  else hover(ui,e,x+5,y,LIST-10,LINE-4,e.open,r and rowTip(r) or e.tip,r).slot=r and r.slot or e.slot end
  y=y+LINE
 end
 -- How to ask about any other piece, when the list leaves room for it.
 if last==1 and limit-y>=44 then F.text(ui,x+16,limit-38,LIST-32,32,lay(T("items.drop"),12,LIST-32,2),dim,12,"CENTER",2) end
 if last>1 and v.scroll then
  local h=limit-top
  F.wheel(x+LIST+3,top,h,v.scroll)
  ui.add("fill",x+LIST+3,top,4,h,{color="0B0A09"})
  ui.add("edge",x+LIST+3,top+math.floor((start-1)*h/#entries),4,math.max(16,math.floor(lines*h/#entries)),{color="A08A55"})
 end
end
-- The gauge and what its middle stands for.
local function gauge(ui,r,x,y,w,rough,full)
 V.bar(ui,x,y,w,14,r,rough and "none" or nil,full)
 F.text(ui,x,y+20,w*.3,18,T("items.low"),dim,12)
 F.text(ui,x+w*.28,y+20,w*.44,18,r.old and r.old.id and fit(capital(S.yours(r.slot,r.old.id)),12,w*.44) or T("items.bare"),dim,12,"CENTER")
 F.text(ui,x+w*.7,y+20,w*.3,18,T("items.high"),dim,12,"RIGHT")
end
-- What counts first, then the remarks: speed, type of weapon, armor.
-- The hand that a weapon frees is no statistic: the answer says it, and it takes the place of none.
local function counted(list)
 local out={}
 for pass=1,2 do for _,cell in ipairs(list) do if (cell.tone=="neutral")==(pass==2) and not (cell.frees and #list>1) then out[#out+1]=cell end end end
 return out
end
local LEAD=26
-- How many lines they ask for: two on each, and a side of a trade-off starts its own.
local function lines(r)
 local all,n=counted(r.view.cells),0
 if not r.view.parted then return math.max(2,math.ceil(#all/2)) end
 for _,name in ipairs(S.path.ways()) do
  local of=0
  for _,cell in ipairs(all) do if cell.side==name then of=of+1 end end
  n=n+math.ceil(of/2)
 end
 return math.max(2,n)
end
local function cells(ui,r,x,y,w,rows,pitch)
 local all=counted(r.view.cells)
 pitch=pitch or LEAD
 -- Beside the chart the panel is narrow: the words take no more room than they need.
 local head=96
 if r.view.parted and w<300 then
  head=0
  for _,cell in ipairs(all) do head=math.max(head,long(S.path.word(cell.side),13)+8) end
  head=math.min(96,math.ceil(head))
 end
 -- A trade-off with two sides: what helps to kill, what helps to hold, each behind its word. Every side that counts
 -- gets a line: a Paladin who heals has four of them. What finds no room is counted at the end of the last one.
 if r.view.parted and rows>2 then
  local groups={}
  for _,name in ipairs(S.path.ways()) do
   local list={}
   for _,cell in ipairs(all) do if cell.side==name then list[#list+1]=cell end end
   if #list>0 then groups[#groups+1]={name=name,list=list} end
  end
  -- Who heals looks at his mana before what keeps him alive.
  if #groups>rows and S.path.job()=="heal" then for k=3,#groups do if groups[k].name=="mana" then table.insert(groups,2,table.remove(groups,k)) end end end
  local line,wide=0,(w-head)/2
  for k,g in ipairs(groups) do
   if line>=rows then break end
   local after,left=0,0
   for n=k+1,#groups do if groups[n].name~="rest" then after,left=after+1,left+#groups[n].list end end
   local free=math.max(1,rows-line-after)
   if line+free<rows then left=0 end
   local count=#g.list>free*2 or left>0
   local shown=math.min(#g.list,free*2-(count and 1 or 0))
   F.text(ui,x,y+line*pitch,head,24,S.path.word(g.name),gold,13)
   for j=1,shown+(count and 1 or 0) do
    local cell=j<=shown and g.list[j] or nil
    local text=cell and F.word(cell,12,wide-8) or T(#g.list-shown+left>1 and "view.more" or "view.moreOne",#g.list-shown+left)
    local size=long(text,14)<=wide-8 and 14 or 12
    F.text(ui,x+head+(j-1)%2*wide,y+(line+math.floor((j-1)/2))*pitch,wide-8,24,fit(text,size,wide-8),cell and shade(cell) or dim,size)
   end
   line=line+math.min(free,math.ceil((shown+(count and 1 or 0))/2))
  end
  return
 end
 local fits=rows*2
 for j=1,math.min(fits,#all) do
  local cell,more=all[j],j==fits and #all>fits
  local text=more and T("view.more",#all-fits+1) or F.word(cell,12,w/2-8)
  local size=long(text,14)<=w/2-8 and 14 or 12
  F.text(ui,x+(j-1)%2*(w/2),y+math.floor((j-1)/2)*pitch,w/2-8,24,fit(text,size,w/2-8),more and dim or shade(cell),size)
 end
 if #all==0 then F.text(ui,x,y,w,40,r.view.note or T("fact.none"),dim,13,nil,2) end
end
-- The pieces without an enchant: the best one for each, what it brings and its price. A click opens the list of its place.
local TALLEST=386
local function charms(ui,list,X,y,WI,bottom)
 local rows=math.floor((bottom-y)/36)
 local two=#list>rows
 local wide=two and (WI-44)/2 or WI-28
 local most=rows*(two and 2 or 1)
 for j=1,math.min(#list,most) do
  local c=list[j]
  local x,top=X+14+(two and (j-1)%2*(wide+16) or 0),y+math.floor((j-1)/(two and 2 or 1))*36
  if j==most and #list>most then F.text(ui,x+38,top,wide-38,32,T("work.trialsMore",#list-most+1),dim,13);break end
  local e=c.enchant
  local number=c.delta and (c.sure and "" or "≈ ")..short(c.delta) or c.wait and "…" or ""
  local box=wide-40-(number=="" and 0 or math.ceil(long(number,two and 14 or 16))+8)
  local what=e and S.describe.enchant(e) or S.names.of(c.id)
  if e then ui.icon(x+2,top+3,28,{icon=e.icon},e.apply).product=e.product else icon(ui,{id=c.id},x+2,top+3,28) end
  local size=long(what,13)<=box and 13 or long(what,12)<=box and 12 or 11
  F.text(ui,x+38,top,box,20,fit(what,size,box),e and ink or quality(ui,{quality=(DeltaSimCatalog.items[c.id] or {}).q}),size)
  F.text(ui,x+38,top+18,box,16,fit(M.slotNames[c.slot]..(c.price and (two and " · " or "   ·   ")..c.price or ""),11,box),dim,11)
  if number~="" then F.text(ui,x+wide-66,top,62,34,number,c.sure and tone.up or dim,two and 14 or 16,"RIGHT") end
  local tip=S.names.of(c.id)..(e and "\n"..what.."\n"..S.describe.bonus(e) or "")..(c.price and "\n"..c.price or "")..(number~="" and number~="…" and "\n"..number.." "..S.unit or "").."\n"..T("tips.bareTip")
  ui.hit(x,top,wide,34,c.go,tip)
 end
 return y+math.min(rows,math.ceil(#list/(two and 2 or 1)))*36
end
-- What the character can do now with what it has: the answer, then what is in each hand today and what would be.
local function gift(ui,pick,X,Y,WI)
 -- beta: what the fights of his level say of an oil, a stone or a poison. An estimate, like the one of a piece (Beta.lua).
 local beta=not pick.focus and pick.worth
 local r=pick.focus or beta and {delta=beta.delta,margin=beta.margin,samples=2,base=beta.dps,unit="DPS",percent=beta.dps>0 and beta.delta/beta.dps*100 or nil}
 freely(ui,pick,X+16,Y+16,56)
 local box=r and WI-206 or WI-100
 local size=long(name(pick),17)<=box and 17 or 14
 F.text(ui,X+84,Y+14,box,30,fit(name(pick),size,box),ink,size)
 local tight=long(pick.caption,13)>box
 F.text(ui,X+84,Y+44,box,tight and 34 or 22,tight and lay(pick.caption,12,box,2) or pick.caption,dim,tight and 12 or 13,nil,tight and 2 or nil)
 local y=Y+92
 if r then
  local face,word=V.answer(r)
  F.text(ui,X+WI-118,Y+10,102,38,(beta and "≈ " or "")..short(r.delta),tone[face],beta and 22 or 28,"RIGHT")
  F.text(ui,X+WI-118,Y+46,102,20,r.unit,dim,13,"RIGHT")
  F.mark(ui,V.badge(r),X+32,Y+104,32)
  F.text(ui,X+58,Y+86,WI-74,34,word,tone[face],20)
  if r.percent then
   local after=long(word,20)+16
   F.text(ui,X+58+after,Y+88,WI-74-after,32,fit(T("items.more",comma(fmt(r.percent<9.95 and "%.1f" or "%.0f",r.percent))),13,WI-74-after),dim,13)
  end
  F.gauge(ui,X+18,Y+140,WI-36,14,face,r.delta,r.margin,V.span(r))
  F.text(ui,X+18,Y+160,100,18,T("items.low"),dim,12)
  F.text(ui,X+118,Y+160,WI-236,18,T("tips.today"),dim,12,"CENTER")
  F.text(ui,X+WI-118,Y+160,100,18,T("items.high"),dim,12,"RIGHT")
  F.text(ui,X+18,Y+184,WI-66,22,fit(beta and S.facts.text(beta) or T("items.precise",short(r.delta).." "..r.unit,room(r.margin),S.whole(r.samples or 0)),13,WI-66),dim,13)
  F.help(ui,X+WI-38,Y+185,19,beta and T("origin.title").."\n"..T("origin.beta") or V.origin(r))
  local why=V.because(r)
  if why then F.text(ui,X+18,Y+206,WI-36,22,fit(why,13,WI-36),ink,13) end
  y=beta and Y+214 or Y+240
 end
 if pick.after then
  local half=(WI-44)/2
  for k,side in ipairs({pick.now,pick.after}) do
   local x=X+14+(k-1)*(half+16)
   F.well(ui,x,y,half,104,k==2)
   F.text(ui,x+12,y+4,half-24,22,T(k==1 and "tips.today" or "tips.better"),k==2 and gold or dim,13)
   for j,q in ipairs(side) do
    icon(ui,q,x+10,y+28+(j-1)*36,30)
    F.text(ui,x+48,y+27+(j-1)*36,half-56,16,M.slotNames[15+j],dim,11)
    F.text(ui,x+48,y+41+(j-1)*36,half-56,18,fit(q.id and name(q) or T("aspect.none"),12,half-56),ink,12)
   end
  end
  y=y+112
 end
 if pick.charms then y=charms(ui,pick.charms,X,y,WI,Y+TALLEST)+8 end
 -- Without a number above, the note has the room to say how it works.
 local small,rows=r and 12 or 14,beta and 4 or r and 2 or 6
 if pick.charms then
  if y+36<=Y+TALLEST then F.text(ui,X+18,y,WI-36,34,lay(pick.note,12,WI-36,2),dim,12,nil,2) end
 elseif pick.note then F.text(ui,X+18,y,WI-36,beta and 68 or r and 34 or 128,lay(pick.note,small,WI-36,rows),r and dim or ink,small,nil,rows) end
end
local function answer(ui,v,pick,X,Y,WI,HE)
 F.well(ui,X,Y,WI,HE)
 local r=pick and pick.focus
 if pick and pick.free then gift(ui,pick,X,Y,WI)
 elseif not r and v.advice then
  local a=v.advice
  F.text(ui,X+20,Y+30,WI-40,26,T("advice.title"),ink,17,"CENTER")
  F.text(ui,X+30,Y+60,WI-60,40,T("advice.text"),dim,13,"CENTER",2)
  F.well(ui,X+14,Y+118,WI-28,176,true)
  F.text(ui,X+28,Y+126,WI-56,22,M.slotNames[a.slot],gold,14)
  if a.old.id then icon(ui,a.old,X+28,Y+154,44) else F.empty(ui,X+28,Y+154,44) end
  F.text(ui,X+82,Y+154,WI-120,24,fit(name(a.old),14,WI-122),quality(ui,a.old),14)
  F.text(ui,X+82,Y+178,WI-120,20,T(a.old.id and "advice.now" or "items.nothing"),dim,12)
  if a.old.id then hover(ui,a.old,X+24,Y+150,WI-48,52,nil,M.slotNames[a.slot]).inventory=a.slot end
  icon(ui,a,X+28,Y+230,44)
  local lines={}
  -- His DPS first, even too close to call, then what has a colour.
  for _,cell in ipairs(a.verdict and a.verdict.view and a.verdict.view.cells or {}) do if cell.tone~="neutral" then lines[#lines+1]=cell end end
  local wide=WI-120-(a.amount and 74 or lines[1] and 126 or 0)
  F.text(ui,X+82,Y+230,wide,24,fit(name(a),14,wide),quality(ui,a),14)
  -- The object for the other hand is named under the pointer when both names do not fit.
  local from=F.lay(a.from,12,wide,2)
  if a.origin and from:find("…",1,true) then from=F.lay(a.origin,12,wide,2) end
  F.text(ui,X+82,Y+254,wide,34,from,dim,12,nil,2)
  if a.amount then F.text(ui,X+WI-104,Y+230,76,44,a.amount,tone.up,22,"RIGHT") end
  -- Three lines beside the picture: the first ones, then how many are left.
  local top=Y+230+(#lines<3 and 22-11*#lines or -6)
  for j=1,math.min(3,#lines) do
   local rest=j==3 and #lines>3
   F.text(ui,X+WI-154,top+(j-1)*20,126,20,rest and T("view.more",#lines-2) or fit(F.word(lines[j],14,126),14,126),rest and dim or shade(lines[j]),rest and 12 or 14,"RIGHT")
  end
  F.mark(ui,"up",X+50,Y+215,22)
  hover(ui,a,X+24,Y+226,WI-48,52,a.open,a.from).slot=a.slot
 elseif not r then
  F.mark(ui,"none",X+WI/2,Y+150,46)
  F.text(ui,X+40,Y+190,WI-80,60,pick and pick.tip or v.hint or v.empty or T("items.empty"),ink,15,"CENTER",3)
  if not pick and v.progress then F.timer(ui,X+110,Y+262,WI-220,10,v.progress) end
 else
  local face,word=V.answer(r)
  local guess=not r.delta and not r.view and r.guess or nil
  -- Before level 60 what the fights of his level say is an estimate, whatever its colour (Beta.lua).
  local fights=r.tilt and r.facts and r.facts.fights
  local own=fights and fights.side -- a role that does not kill has its own number (Beta.lua)
  local number=amount(r) or own and "≈ "..S.facts.gap(fights) or (guess or fights) and "≈ "..short((guess or fights).delta)
  local told=S.share.can(r)
  local function tell() return S.share.piece(r,pick) end
  icon(ui,pick,X+16,Y+16,56)
  local box=number and WI-206 or told and WI-184 or WI-100
  local size=long(name(pick),17)<=box and 17 or 14
  F.text(ui,X+84,Y+14,box,30,fit(name(pick),size,box),quality(ui,pick),size)
  local wide=number and WI-200 or WI-100
  -- The name of the piece that leaves matters more than the one of the place, already said in the list.
  local old=r.old and r.old.id and S.names.of(r.old.id)
  local place=M.slotNames[r.slot]..(old and T("items.insteadOf",old) or T("items.freeSlot"))
  if old and long(place,12)>wide then place=T("roll.instead",old) end
  local letter=long(place,13)<=wide and 13 or 12
  F.text(ui,X+84,Y+44,wide,22,fit(place,letter,wide),dim,letter)
  hover(ui,pick,X+12,Y+10,WI-130,66,nil,rowTip(r),r).slot=r.slot
  if number then
   F.text(ui,X+WI-118,Y+10,102,38,number,guess and dim or tone[fights and not r.delta and V.shade(r) or face],(guess or fights) and 22 or 28,"RIGHT")
   F.text(ui,X+WI-118,Y+46,102,20,r.unit or own and T(own=="heal" and "fact.heal" or "unit."..own) or "DPS",dim,13,"RIGHT")
   ui.hit(X+WI-116,Y+10,104,58,told and S.share.shift(tell) or nil,rowTip(r)..(told and "\n"..T("share.shift") or "")).answer={row=r,titled=true,required=pick.verdict and pick.verdict.required,notes=told and T("share.shift") or nil}
  elseif told then S.share.button(ui,X+WI-90,Y+18,tell) end
  if guess then word=T("answer.guess") end
  F.mark(ui,V.badge(r),X+32,Y+104,32)
  local note
  if guess then note=T("answer.guessNote")
  elseif r.view then
   note=r.view.label~=word and r.view.label or r.view.reading
   if note==word then note=r.open=="mixed" and T("answer.mixedNote") or nil end
  elseif r.partial then note=V.beside(r)
  elseif r.status~="equal" then
   note=V.label(r)
   if r.percent and (r.unit=="DPS" or S.measure and r.unit==S.unit) and (face=="up" or face=="down") then
    local p=math.abs(r.percent)
    note=T(face=="up" and "items.more" or "items.less",comma(fmt(p<9.95 and "%.1f" or "%.0f",p)))
   end
  end
  if note==word then note=nil end
  -- "Compromis", then "Plutôt défavorable": the word is not said twice.
  if note and note:sub(1,#word)==word then note=(note:sub(#word+1):gsub("^[,%s]+",""):gsub("^%l",string.upper)) end
  -- The "?" of a comparison without a fight stands at the end of this line. "Read your item's effect" leaves room for its reason.
  local free,after,letter=0,0,21
  repeat
   letter=letter-1;after=long(word,letter)+16
   free=WI-74-after-(r.view and 28 or 0)
  until letter==14 or long(note or "",12)<=1.7*free
  F.text(ui,X+58,Y+86+math.floor((20-letter)/2),WI-74,34,word,tone[face],letter)
  local single=long(note or "",13)<=free
  F.text(ui,X+58+after,Y+88,free,32,lay(note or "",single and 13 or 12,free,single and 1 or 2),dim,single and 13 or 12,nil,not single and 2 or nil)
  local y=Y+134
  if r.view then
   if r.tilt then gauge(ui,r,X+18,y+2,WI-36);y=y+48 end
   -- Every difference has its place, as far as the panel goes: the answer for later, the one for the other place, the enchant and the
   -- other role take theirs first. Two lines at least, closer to each other when they have to be.
   local free=Y+HE-60-y-10-(#(pick.rows or {})>1 and 60 or 0)-(pick.ahead and (pick.ahead.keep and 90 or 66) or 0)-(r.view.note and #r.view.cells>0 and 32 or 0)-(V.charm(r) and 57 or 0)-(pick.also and 57 or 0)
   local rows=lines(r)
   local pitch=rows*LEAD>free and 21 or LEAD
   rows=math.min(rows,math.max(2,math.floor(free/pitch)))
   cells(ui,r,X+20,y,WI-40,rows,pitch)
   F.help(ui,X+WI-38,Y+94,19,V.origin(r,pick.ahead))
   y=y+rows*pitch
   if r.view.note and #r.view.cells>0 then F.text(ui,X+20,y+2,WI-40,34,r.view.note,tone.same,12,nil,2);y=y+32 end
   y=y+10
   if pick.ahead then
    local a=pick.ahead
    local text,color=V.ahead(a,#(pick.rows or {})>1)
    F.well(ui,X+14,y,WI-28,a.keep and 78 or 54,a.keep)
    F.mark(ui,a.face,X+36,y+(a.keep and 39 or 27),26)
    local top=y+4
    if a.keep then F.text(ui,X+58,top,WI-80,24,fit(T("sixty.keep"),15,WI-80),gold,15);top=top+24 end
    F.text(ui,X+58,top,WI-80,24,fit(text,a.keep and 13 or 15,WI-80),color,a.keep and 13 or 15)
    F.text(ui,X+58,top+22,WI-80,20,fit(T("sixty.short",a.name),12,WI-80),dim,12)
    ui.hit(X+14,y,WI-28,a.keep and 78 or 54,nil,text.."\n"..table.concat(V.supposed(a),"\n"))
    y=y+(a.keep and 90 or 66)
   end
  elseif guess then
   gauge(ui,setmetatable({delta=guess.delta,margin=guess.margin},{__index=r}),X+18,y+6,WI-36,true);y=y+58
  elseif r.delta then
   gauge(ui,r,X+18,y+6,WI-36)
   local line=r.margin and (math.abs(r.delta)<.05 and r.margin<.05 and T("items.nogap",r.samples or 0) or T("items.precise",short(r.delta).." "..r.unit,room(r.margin),S.whole(r.samples or 0))) or T("roll.gaugeScore")
   local beside=WI-(told and 146 or 66)
   local two=long(line,13)>beside
   F.text(ui,X+18,y+(two and 45 or 50),beside,two and 32 or 22,lay(line,two and 12 or 13,beside,two and 2 or 1),dim,two and 12 or 13,nil,two and 2 or nil)
   if told then S.share.button(ui,X+WI-122,y+50,tell) end
   F.help(ui,X+WI-38,y+51,19,V.origin(r))
   for _,text in ipairs({V.because(r) or V.measures(r) or false,r.least and V.beside(r) or false}) do
    -- What counts most comes first; the rest goes under it rather than off the page.
    if text then
     local rows=long(text,13)>WI-36 and 2 or 1
     F.text(ui,X+18,y+72,WI-36,rows*16+6,rows>1 and lay(text,12,WI-36,2) or text,ink,rows>1 and 12 or 13,nil,rows>1 and 2 or nil);y=y+rows*14+8
    end
   end
   -- Both sides have the enchant of the player: said here, because a trial without it would prove nothing.
   if V.charm(r) then F.text(ui,X+18,y+71,WI-36,20,fit(V.charm(r),12,WI-36),r.lost and tone.same or dim,12);y=y+20 end
   y=y+80
  end
  -- The reasons, as the tooltips give them. Then what limits the answer.
  local lines={}
  if not r.view then for _,text in ipairs(r.reasons or {}) do if #lines<6 then lines[#lines+1]={S.numbers(text),ink} end end
  elseif V.charm(r) then lines[1]={V.charm(r),r.lost and tone.same or dim} end
  local warned=r.warnings and r.warnings[1] and not r.view and V.beside(r)~=r.warnings[1]
  if warned then lines[#lines+1]={V.limit(plain(r.warnings[1]),pick.id,r.old and r.old.id),tone.same} end
  -- Two short ones share a line. The answer for the other place and the buttons keep theirs: the last reasons leave
  -- first, what limits the answer never does.
  local half,count=(WI-36)/2
  local function settle()
   local row,col=0,0
   for _,line in ipairs(lines) do
    local size=long(plain(line[1]),13)
    line.brief,line.tall=size<=half-8,size>WI-36 and 2 or 1
    if not line.brief and col>0 then row,col=row+1,0 end
    line.row,line.col=row,col
    if line.brief and col==0 then col=1 else row,col=row+line.tall,0 end
   end
   count=row+col
  end
  settle()
  local free=math.floor((Y+HE-(#(pick.rows or {})>1 and 120 or 60)-y-28)/21)
  while count>free and #lines>(warned and 1 or 0) do table.remove(lines,#lines-(warned and 1 or 0));settle() end
  if #lines>0 and count<=free then
   F.text(ui,X+18,y,WI-36,24,T("items.changes"),gold,14)
   for _,line in ipairs(lines) do
    local bare,wide=plain(line[1]),line.brief and half-8 or WI-36
    F.text(ui,X+18+line.col*half,y+25+line.row*21,wide,21*line.tall-(line.tall>1 and 6 or 0),line.tall>1 and lay(bare,13,wide,2) or line[1],line[2],13,nil,line.tall>1 and 2 or nil)
   end
   ui.hit(X+14,y,WI-28,28+count*21,nil,rowTip(r)).answer={row=r,titled=true,required=pick.verdict and pick.verdict.required}
   y=y+36+count*21
  end
  -- What this role leaves can serve another one of the same player: said before he sells it.
  if pick.also and y<=Y+HE-(#(pick.rows or {})>1 and 176 or 116) then
   F.text(ui,X+18,y,WI-36,24,T("items.before"),gold,14)
   F.text(ui,X+18,y+25,WI-36,20,fit(T("roll.also",pick.also),13,WI-36),ink,13)
  end
  -- The other hand, ring or trinket
  for _,other in ipairs(pick.rows or {}) do
   if other~=r then
    local kind,answered=V.answer(other)
    local top=Y+HE-116
    F.well(ui,X+14,top,WI-28,46)
    F.mark(ui,V.badge(other),X+34,top+23,22)
    F.text(ui,X+54,top+2,WI-190,22,T("items.also").."   ·   "..M.slotNames[other.slot],ink,13)
    F.text(ui,X+54,top+23,WI-190,18,fit(other.old and other.old.id and T("roll.instead",name(other.old)) or T("items.nothing"),12,WI-190),dim,12)
    local number=amount(other) or not other.view and other.guess and "≈ "..short(other.guess.delta)
    -- "Read your item's effect" takes two lines there.
    local twice=not number and long(answered,13)>108
    F.text(ui,X+WI-134,top+(twice and 6 or 0),108,46,number or twice and lay(answered,13,108,2) or answered,tone[kind],number and 17 or 13,"RIGHT",twice and 2 or nil)
    hover(ui,other.old or {},X+14,top,WI-28,46,other.choose,rowTip(other),other).slot=other.slot
    break
   end
  end
 end
 -- Alone, the button takes the whole width.
 local a,wide=v.action,v.numbers and 200 or WI-28
 if a then F.button(ui,X+14,Y+HE-54,wide,40,fit(a.label,15,wide-8),a.run,a.run and not a.quiet and "red" or "dark",a.tip or a.label,15) end
 if v.numbers then F.button(ui,X+WI-200,Y+HE-54,186,40,T("items.numbers"),v.numbers,"dark",T("items.numbersTip"),14) end
end
local function gear(ui,v,X,Y)
 strip(ui,v,X+18,Y+66)
 for i=1,3 do
  local label=T("items.source"..i)
  F.button(ui,X+18+(i-1)*107,Y+128,104,30,label,function() v.setSource(i) end,v.source==i and "red" or "dark",T("items.sourceTip"..i),13)
 end
 local t=v.together
 list(ui,v,X+18,Y+165,Y+(t and 536 or 576))
 if t then F.button(ui,X+18,Y+543,LIST,33,t.label,t.run,"dark",t.tip,14) end
 answer(ui,v,v.selected,X+352,Y+128,WIDE-370,448)
end

-- ---- page 1, one slot: effort from left to right, gain from bottom to top
local bands={[0]="zone.own","zone.easy","zone.medium","zone.hard","zone.later"}
-- Four steps at most, on round numbers.
local function steps(top)
 for _,step in ipairs({.5,1,2,5,10,20,25,50,100,200,500}) do if top/step<=4.6 then return step end end
 return 1000
end
local function columns(options,wide,facts)
 local count,shown,total={},{},0
 for _,o in ipairs(options) do count[o.tier]=(count[o.tier] or 0)+1 end
 for t=0,4 do if count[t] or t>0 and t<4 and not (facts and t==3) then shown[#shown+1]=t;total=total+math.max(1,count[t] or 0)+.35 end end
 local zones,x={},0
 for _,t in ipairs(shown) do
  local w=wide*(math.max(1,count[t] or 0)+.35)/total
  zones[#zones+1]={tier=t,x=x,w=w,n=count[t] or 0};x=x+w
 end
 return zones
end
-- Without a common number there is no height to draw: each piece shows what it changes instead.
local function column(ui,v,o,cx,Y,w)
 local on=v.chart.selected==o
 if on then F.well(ui,cx-w/2,Y+12,w,HIGH-56,true) end
 F.text(ui,cx-w/2,Y+14,w,18,o.own and T("chart.own") or o.later and T("view.level",o.later) or o.verdict.learn and T("view.learn") or "",o.own and gold or "D9A441",12,"CENTER")
 icon(ui,o,cx-22,Y+34,44)
 local size=w<100 and 11 or 12
 F.text(ui,cx-w/2+2,Y+80,w-4,30,lay(name(o),size,w-4,2),quality(ui,o),size,"CENTER",2)
 -- A number stays with its word: "emplacement 1".
 F.text(ui,cx-w/2+2,Y+110,w-4,30,lay(((o.where or ""):gsub(" (%d+)$","\194\160%1")),11,w-4,2),dim,11,"CENTER",2)
 if o.own then hover(ui,o,cx-w/2,Y+12,w,HIGH-56,o.open,o.from).inventory=o.slot;return end
 -- The sign that the piece has in every list. One that waits for a level keeps what its numbers say.
 local r=o.verdict
 local sign=o.later and (r.direction=="gain" and "up" or r.open=="mixed" and "mixed" or "check") or V.badge(r)
 if sign~="none" then F.mark(ui,sign,cx+20,Y+40,18) end
 local list={}
 -- "To learn", above the picture, already says that its skill starts from nothing.
 for _,cell in ipairs(o.verdict.view and o.verdict.view.cells or {}) do if cell.tone~="neutral" and not (cell.start and o.verdict.errand) then list[#list+1]=cell end end
 if #list==0 and o.verdict.tells then F.text(ui,cx-w/2+4,Y+142,w-8,80,lay(o.verdict.tells,size,w-8,5),dim,size,"CENTER",5) end
 -- As many as the column holds. The last line counts the others. A pair names what goes in the other hand first.
 local top=142
 if V.scale(o.verdict) then V.bar(ui,cx-math.min(w-12,96)/2,Y+top+2,math.min(w-12,96),8,o.verdict,nil,v.chart.full);top=top+16 end
 if o.mate then F.text(ui,cx-w/2+2,Y+top,w-4,19,fit("+ "..o.mate.name,11,w-4),"D9A441",11,"CENTER");top=top+19 end
 local most=math.floor((HIGH-40-top)/19)
 for j=1,math.min(most,#list) do
  local more=j==most and #list>most
  F.text(ui,cx-w/2+2,Y+top+(j-1)*19,w-4,19,fit(more and T("view.more",#list-most+1) or F.word(list[j],size,w-4),size,w-4),more and dim or shade(list[j]),size,"CENTER")
 end
 local trait=o.verdict.trait
 for _,less in ipairs({"traitBrief","traitShort"}) do if trait and o.verdict[less] and F.width(trait,size)>w-4 then trait=o.verdict[less] end end
 if trait and #list<most then F.text(ui,cx-w/2+2,Y+top+#list*19,w-4,19,fit(trait,size,w-4),dim,size,"CENTER") end
 hover(ui,o,cx-w/2,Y+12,w,HIGH-56,o.open,o.from.."\n"..rowTip(o.verdict),o.verdict,o.from).slot=o.slot
end
local function chart(ui,v,X,Y)
 local c=v.chart
 -- One half for the bars of all the columns: the longest is the best piece.
 c.full=nil
 for _,o in ipairs(c.facts and c.options or {}) do
  local half=o.verdict and not o.verdict.delta and select(4,V.scale(o.verdict))
  if half then c.full=math.max(c.full or 0,half) end
 end
 local left,base=c.facts and 8 or 54,HIGH-36
 F.well(ui,X,Y,CHART,HIGH)
 local zones=columns(c.options,CHART-left-8,c.facts)
 for _,z in ipairs(zones) do
  local color=tier[z.tier] or "8C857A"
  F.stretch(ui,"skin4","gloss",X+left+z.x+1,Y+8,z.w-2,base-8,color,.075)
  ui.add("edge",X+left+z.x+1,Y+base,z.w-2,3,{color=color})
  local label=T(bands[z.tier])
  if long(label,14)>z.w-6 then label=T(bands[z.tier].."Short") end
  F.text(ui,X+left+z.x,Y+base+7,z.w,24,label,color,z.w<90 and 12 or 14,"CENTER")
 end
 if #c.options==(c.own and 1 or 0) then
  F.mark(ui,"none",X+CHART/2+20,Y+88,40)
  F.text(ui,X+left+206,Y+120,CHART-left-372,60,v.empty or "",ink,16,"CENTER",3)
  if not c.own then return end
 end
 local top=0
 for _,o in ipairs(c.options) do top=math.max(top,(o.value.delta or 0)+(o.value.margin or 0)*.8) end
 top=math.max(top*1.06,1)
 local function height(value) return Y+base-math.max(0,math.min(1,value/top))*(base-30) end
 if not c.facts then
  local step=steps(top)
  for k=1,4 do
   if k*step<top then
    local y=height(k*step)
    F.text(ui,X+4,y-10,44,20,short(k*step),dim,12,"RIGHT")
    F.way(ui,X+left,y,X+CHART-10,y,"7C6C50",1.6,9,.7)
   end
  end
 end
 local at={}
 for _,z in ipairs(zones) do at[z.tier]={z=z,n=0} end
 for _,o in ipairs(c.options) do
  local a=at[o.tier]
  a.n=a.n+1
  local room=a.z.w/a.z.n
  local cx=X+left+a.z.x+(a.n-.5)*room
  if c.facts then column(ui,v,o,cx,Y,math.min(room-6,132))
  elseif o.own then
   -- Zero: every other piece stands above it by what it brings.
   local w=math.min(room-4,136)
   local y=Y+base-26
   if c.selected==o then F.stretch(ui,"skin5","select",cx-31,y-31,62,62) end
   icon(ui,o,cx-22,y-22,44)
   F.text(ui,cx-w/2,y-72,w,20,T("chart.own"),gold,13,"CENTER")
   F.text(ui,cx-w/2,y-53,w,28,lay(name(o),w<92 and 11 or 12,w,2),quality(ui,o),w<92 and 11 or 12,"CENTER",2)
   hover(ui,o,cx-w/2,y-74,w,98,o.open,o.from).inventory=o.slot
  else
  local value=o.value.delta or 0
  local y=math.min(height(value),Y+base-26)
  local on=c.selected==o
  if o.value.margin then
   local a1,b1=height(value+o.value.margin),height(math.max(0,value-o.value.margin))
   -- The bar never promises more than the answer: green for a settled gain only.
   -- As wide as the piece and very light: the number and the name are read over it.
   F.stretch(ui,"glow","gloss",cx-26,a1,52,math.max(2,b1-a1),o.rough and "8C857A" or value>o.value.margin and "3FD14A" or "D9962E",.17)
  end
  if on then F.stretch(ui,"skin5","select",cx-31,y-31,62,62) end
  icon(ui,o,cx-22,y-22,44)
  if o.accepted then F.mark(ui,"none",cx+20,y-20,16)
  elseif not o.rough and (V.answer(o.verdict))=="same" then F.mark(ui,V.badge(o.verdict),cx+20,y-20,18) end
  local w=math.min(room-4,136)
  -- The number and the name stay with their piece, below it when there is room. The band of the margin passes behind.
  local label=name(o)
  local letter=w<92 and 11 or 12
  local lines=F.rows(label,letter,w,3)
  local tall=20+lines*14
  -- The golden frame of the chosen one goes seven points around its picture.
  local ty=y+30
  if ty+tall>Y+base then ty=math.max(Y+4,y-31-tall) end
  local text,color=gain(o)
  F.text(ui,cx-w/2,ty,w,22,text,color,o.rough and 15 or 17,"CENTER")
  F.text(ui,cx-w/2,ty+20,w,lines*14,lay(label,letter,w,lines),quality(ui,o),letter,"CENTER",lines)
  local first,last=math.min(ty,y-31),math.max(ty+tall,y+31)
  hover(ui,o,cx-w/2,first,w,last-first,o.open,o.from.."\n"..rowTip(o.verdict),o.verdict,o.from).slot=o.slot
  end
 end
end
-- "+15 Force   ·   +33 pts" without its points.
local function bare(text) return (text:gsub("%s%s+·%s%s+.*$","")) end
local function detail(ui,v,X,Y)
 local c=v.chart
 local o=c.selected
 F.well(ui,X,Y,CHART,130)
 if not o then
  if v.hint then F.text(ui,X+30,Y+30,CHART-60,70,v.hint,dim,14,"CENTER",3) end
  return
 end
 if v.action then F.button(ui,X+CHART-148,Y+20,132,40,v.action.label,v.action.run,"red",v.action.tip,long(v.action.label,15)<=122 and 15 or 12) end
 if v.second then F.button(ui,X+CHART-148,Y+70,132,40,v.second.label,v.second.run,"dark",v.second.tip,14) end
 icon(ui,o,X+16,Y+18,58)
 if o.own then
  F.text(ui,X+88,Y+10,250,26,fit(name(o),long(name(o),16)<=250 and 16 or 14,250),quality(ui,o),long(name(o),16)<=250 and 16 or 14)
  F.text(ui,X+88,Y+36,250,20,o.where,ink,13)
  F.text(ui,X+354,Y+24,250,72,lay(o.from,14,250,4),o.tried and gold or dim,14,nil,4)
  hover(ui,o,X+10,Y+8,330,112,nil,o.from).inventory=o.slot
  return
 end
 local r=o.verdict
 local face=V.answer(r)
 F.text(ui,X+88,Y+10,250,26,fit(name(o),long(name(o),16)<=250 and 16 or 14,250),quality(ui,o),long(name(o),16)<=250 and 16 or 14)
 F.text(ui,X+88,Y+36,250,20,fit(o.where or "",13,250),ink,13)
 F.text(ui,X+88,Y+56,250,36,lay((o.origin or o.from or "")..(o.choice and ", "..o.choice or ""),12,250,2),dim,12,nil,2)
 if r.errand then F.text(ui,X+88,Y+94,250,20,T("view.learnNote"),tone.same,12)
 elseif o.killed then F.text(ui,X+88,Y+94,250,20,T(o.killed>1 and "from.killed" or "from.killedOnce",o.killed),tier[1],12)
 elseif o.accepted then F.text(ui,X+88,Y+94,250,20,T("from.accepted"),tier[1],12)
 elseif V.charm(r) then F.text(ui,X+88,Y+94,250,20,fit(V.charm(r),12,250),r.lost and tone.same or dim,12) end
 hover(ui,o,X+10,Y+8,330,112,nil,(o.from or "").."\n"..rowTip(r),r,o.from).slot=o.slot
 if r.view then
  local note=o.later or r.learn or o.hand or r.told or r.craft
  -- Two lines of numbers under the bar, whatever has to be said below them.
  if r.tilt then gauge(ui,r,X+354,Y+(note and 8 or 14),250,nil,c.full);cells(ui,r,X+354,Y+(note and 44 or 54),264,2,note and 21)
  else cells(ui,r,X+354,Y+12,264,note and 3 or 4) end
  if o.later then F.text(ui,X+354,Y+92,264,22,T("view.reachNote",o.later),dim,12)
  elseif o.hand then F.text(ui,X+354,Y+90,264,34,lay(o.hand,12,264,2),tone.same,12,nil,2)
  elseif r.errand then F.text(ui,X+354,Y+90,264,34,lay(T("view.errandNote"),12,264,2),tone.same,12,nil,2)
  elseif r.learn then F.text(ui,X+354,Y+92,264,22,T("view.learnNote"),tone.same,12)
  -- What a talent makes of the type of the weapon, and an effect, are not in the numbers above: said where they are read. The
  -- effect has its number in the column too, the talent has not: it goes first.
  elseif r.craft or r.told then F.text(ui,X+354,Y+90,264,34,lay(r.craft or r.told,12,264,2),dim,12,nil,2) end
 elseif r.delta then
  gauge(ui,r,X+354,Y+22,250,o.rough)
  local text=o.rough and T("items.rough",short(r.delta).." "..r.unit) or r.margin and T("items.near",short(r.delta).." "..r.unit,room(r.margin)) or short(r.delta).." "..r.unit
  local size;text,size=F.snug(text,14,250)
  F.text(ui,X+354,Y+64,250,22,text,o.rough and dim or tone[face],size)
  local limit=r.partial and r.warnings[1] and V.limit(plain(r.warnings[1]),o.id,r.old and r.old.id) or not o.rough and V.because(r) or r.least and V.beside(r) or r.reasons[1] and S.numbers(r.reasons[1])
  -- Two lines of statistics when there are two: the second one often holds what makes the difference. The points of each are in the
  -- tooltip: here they would push a unit alone on the next line.
  local first=limit and r.reasons[1] and limit==S.numbers(r.reasons[1])
  if first and not r.margin then limit=S.numbers(bare(r.reasons[1])) end
  local second=first and r.reasons[2] and S.numbers(r.margin and r.reasons[2] or bare(r.reasons[2]))
  if second and long(limit,12)<=250 and long(second,12)<=250 then limit=limit.."\n"..second
  elseif limit and long(limit,12)>250 then limit=lay(plain(limit),12,250,2) end
  if limit then F.text(ui,X+354,Y+87,250,36,limit,r.partial and tone.same or ink,12,nil,2) end
  local told=not o.rough and S.share.can(r)
  ui.hit(X+350,Y+8,262,112,told and S.share.shift(function() return S.share.piece(r,o) end) or nil,rowTip(r)..(told and "\n"..T("share.shift") or "")).answer={row=r,titled=true,required=o.later,notes=told and T("share.shift") or nil}
 else F.text(ui,X+354,Y+30,250,40,r.reasons[1] or V.label(r),dim,13,nil,2) end
end

-- ---- page 2, the map. Its places are ordered by difficulty: a journey, not real positions.
local PINS={{.075,.76},{.19,.36},{.335,.72},{.43,.22},{.545,.72},{.62,.30},{.725,.72},{.815,.28},{.92,.66}}
local function spot(j,n)
 j=math.min(j,#PINS)
 if n>=9 then return PINS[j][1],PINS[j][2] end
 local x=n==1 and .5 or .08+(j-1)*.84/(n-1)
 -- On the right, the pins stay below the button of the ideal outfit.
 return x,x>.55 and math.max(.30,PINS[j][2]) or PINS[j][2]
end
local MAPW,MAPH=776,284
local function map(ui,v,X,Y)
 local m=v.map
 ui.add("skin2",X+4,Y+4,MAPW-8,MAPH-8,{asset="native_relief",crop={0,1,0,.98}})
 F.nine(ui,"skin4","map_edge",X,Y,MAPW,MAPH,{8,8},1,nil,nil,true)
 local n=#m.places
 if n==0 then
  F.stretch(ui,"skin3","plate",X+148,Y+94,MAPW-296,96)
  F.text(ui,X+168,Y+100,MAPW-336,52,v.empty or "",ink,16,"CENTER",2)
  if m.idle and v.action then F.button(ui,X+MAPW/2-75,Y+148,150,34,v.action.label,v.action.run,"red",v.action.tip,15)
  elseif not m.ready and not m.error and not m.blocked then F.timer(ui,X+248,Y+164,MAPW-496,12,m.progress) end
  return
 end
 local at={}
 for j in ipairs(m.places) do local x,y=spot(j,n);at[j]={X+x*MAPW,Y+y*MAPH} end
 for j=1,n-1 do
  local to=m.places[j+1]
  local a,b=at[j],at[j+1]
  local lead=m.selected and m.selected.index>j
  F.way(ui,a[1],a[2],b[1],b[2],lead and "FFD21A" or "1A130A",lead and 5 or 4,lead and 8 or 11,lead and 1 or .75)
 end
 for j,p in ipairs(m.places) do
  local on=m.selected==p
  local x,y=at[j][1],at[j][2]
  -- A picture tells the place before its name. The ones for later have no color.
  local z=on and 60 or 46
  if on then F.stretch(ui,"skin5","halo",x-56,y-56,112,112,"FFD21A",.8) end
  F.medal(ui,x-z/2,y-z/2,z,p.icon,on and "FFE27A" or p.reach and tier[p.tier] or "8C857A",not p.reach and not on)
  if p.recommended and not on then F.mark(ui,"up",x+18,y-18,18) end
  -- Two lines at most, inside the map whatever the pin.
  local size=on and 14 or 13
  local wide=math.min(138,long(p.name,size)+16)
  local text=lay(p.name,size,wide-4,2)
  local tall=long(text,size)>wide-4 and 36 or 20
  local lx=math.max(X+8,math.min(X+MAPW-8-wide,x-wide/2))
  local ly=y+z/2+3
  if ly+tall>Y+MAPH-6 then ly=y-z/2-tall-3 end
  F.stretch(ui,"skin7","plate",lx,ly,wide,tall)
  F.text(ui,lx+2,ly,wide-4,tall,text,on and gold or p.reach and ink or "C4BCAE",size,"CENTER",tall>30 and 2 or nil)
  ui.hit(x-z/2-4,y-z/2-4,z+8,z+8,p.open,p.tip or p.name)
 end
 if not m.ready and not m.error then
  F.stretch(ui,"skin3","plate",X+MAPW-232,Y+10,222,30)
  F.text(ui,X+MAPW-226,Y+11,120,28,T("page.searching"),ink,12)
  F.timer(ui,X+MAPW-104,Y+20,86,9,m.progress)
 elseif m.aim then
  local a=m.aim
  F.button(ui,X+MAPW-(a.gap and 262 or 172)-10,Y+10,a.gap and 262 or 172,32,a.label,a.run,"dark",a.tip,13)
  if a.part then F.fill(ui,X+MAPW-(a.gap and 262 or 172)-8,Y+39,((a.gap and 262 or 172)-4)*a.part,2,tone.up) end
 end
end
local function climb(ui,v,X,Y)
 local m=v.map
 F.well(ui,X,Y,CHART,96)
 F.text(ui,X+12,Y+4,460,20,T(m.facts and "page.climbFacts" or S.ep and "plain.page.climb" or "page.climb"),dim,12)
 local n=#m.places
 if n==0 then return end
 local base,inner=Y+94,CHART-2
 local xs,hs={},{}
 for j,p in ipairs(m.places) do
  local x=spot(j,n)
  xs[j]=X+1+x*inner;hs[j]=8+p.effort*44
 end
 local px,ph=X+1,4
 for j=1,n do F.slope(ui,px,base,xs[j]-px,ph,hs[j],"3A3326");px,ph=xs[j],hs[j] end
 F.slope(ui,px,base,X+1+inner-px,ph,ph+3,"3A3326")
 for j,p in ipairs(m.places) do
  local on=m.selected==p
  local z=on and 16 or 11
  local y=base-hs[j]
  F.stretch(ui,"skin5","dot",xs[j]-z/2-2,y-z/2-2,z+4,z+4,"0A0908")
  F.stretch(ui,"skin6","dot",xs[j]-z/2,y-z/2,z,z,on and gold or p.reach and tier[p.tier] or "8C857A")
  local text=p.amount
  local lx=math.max(X+4,math.min(X+CHART-74,xs[j]-35))
  F.text(ui,lx,y-28,70,20,text,p.rough and dim or p.gain>0 and p.reach and tone.up or p.gain>0 and "8FBF8F" or dim,on and 17 or 15,"CENTER")
 end
end
-- Where a piece comes from, on one line. The object for the other hand is named under the pointer when both names do not fit.
local function whence(o,before,size,w)
 local text=before..(o.from or "")
 if o.origin and long(text,size)>w then text=before..o.origin end
 return fit(text,size,w)
end
local function reward(ui,o,x,y,w)
 local r=o.verdict
 local value,color="",dim
 if o.value.delta then value,color=gain(o) end
 local cell=leading(r,true)
 local text=w-48-(cell and 118 or value~="" and 62 or 0)
 icon(ui,o,x,y+2,38)
 F.text(ui,x+48,y,text,22,fit(name(o),14,text),quality(ui,o),14)
 -- A piece of the next levels says so before anything else.
 F.text(ui,x+48,y+22,text,18,whence(o,o.later and T("view.level",o.later).."  ·  " or "",12,text),o.later and "D9A441" or dim,12)
 if value~="" then
  local size;value,size=F.snug(value,o.rough and 15 or 19,66)
  F.text(ui,x+w-66,y,66,42,value,color,size,"RIGHT")
 elseif cell then F.text(ui,x+w-112,y,112,42,fit(F.word(cell,13,112),13,112),shade(cell),13,"RIGHT") end
 hover(ui,o,x-4,y-1,w+6,44,o.open,o.from.."\n"..rowTip(r),r,o.from).slot=o.slot
end
local function tag(p)
 if p.followed then return T("goal.tagFollowed"),gold end
 if p.recommended then return T("goal.tagStart"),gold end
 if not p.reach then return T(p.tier==3 and p.kind~="raid" and "goal.tagLong" or "goal.tagLater"),tier[3] end
 return T("goal.tagReach"),tier[1]
end
local function chosen(ui,v,X,Y)
 local p=v.map.selected
 F.well(ui,X,Y,CHART,112,p~=nil)
 if not p then
  F.text(ui,X+30,Y+20,CHART-60,70,T(v.map.blocked and "page.goalsBlocked" or v.map.idle and "page.goalsAskText" or v.map.ready and "page.goalsBestText" or "home.wait"),dim,14,"CENTER",3)
  return
 end
 local text,color=tag(p)
 local all=p.together
 local size=12
 if all then text,size=F.snug(text,12,108,10) end
 F.text(ui,X+16,Y+8,all and 110 or 250,18,text,color,size)
 if all then
  text,size=F.snug(T("goal.together",all.amount),12,168,10)
  F.text(ui,X+126,Y+8,168,18,text,tone.up,size)
  ui.hit(X+124,Y+6,170,20,nil,T("goal.togetherTip",all.count,room(all.margin))..(all.left>0 and "\n"..T(all.left>1 and "goal.lefts" or "goal.left",all.left) or ""))
 end
 F.medal(ui,X+12,Y+22,38,p.icon,p.reach and tier[p.tier] or "8C857A")
 F.text(ui,X+56,Y+26,224,28,fit(p.name,long(p.name,18)<=224 and 18 or 14,224),ink,long(p.name,18)<=224 and 18 or 14)
 F.text(ui,X+16,Y+60,266,50,lay(p.why or "",12,266,3),"E4DCCB",12,nil,3)
 for j=1,math.min(2,#p.pieces) do reward(ui,p.pieces[j],X+298,Y+(p.count>1 and 10 or 34)+(j-1)*48,350) end
 if v.action then F.button(ui,X+CHART-120,Y+14,106,38,v.action.label,v.action.run,p.followed and "dark" or "red",v.action.tip,15) end
 if v.second then F.button(ui,X+CHART-120,Y+60,106,36,v.second.label,v.second.run,"dark",v.second.tip,13) end
end
-- Everything one place holds, boss by boss.
local function everything(ui,v,X,Y)
 local list=v.map.all
 F.well(ui,X,Y,CHART,386)
 local start=math.max(1,math.min(v.first or 1,math.max(1,#list-7)))
 for j=0,7 do
  local o=list[start+j]
  if not o then break end
  local y=Y+6+j*47
  local r=o.verdict
  icon(ui,o,X+12,y+4,38)
  F.text(ui,X+60,y+2,240,22,fit(name(o),14,240),quality(ui,o),14)
  F.text(ui,X+60,y+23,240,18,M.slotNames[o.slot]..(o.later and "   ·   "..T("view.reach",o.later) or ""),dim,12)
  F.text(ui,X+308,y+2,214,22,whence(o,"",13,214),ink,13)
  local note=o.killed and T(o.killed>1 and "from.killed" or "from.killedOnce",o.killed) or o.accepted and T("from.accepted") or o.near and T("from.near",o.where) or not v.map.selected.p.zone and o.where~=v.map.selected.name and o.where or ""
  if o.choice then note=note~="" and note.."   ·   "..o.choice or T("from.choices") end
  F.text(ui,X+308,y+23,214,18,fit(note,12,214),(o.killed or o.accepted or o.near) and tier[1] or dim,12)
  if r.view then
   local two={r.view.main}
   for _,cell in ipairs(r.view.cells) do if #two<2 and cell~=two[1] then two[#two+1]=cell end end
   for k,cell in ipairs(two) do F.text(ui,X+524,y+2+(k-1)*21,240,20,cell.text,shade(cell),13,"RIGHT") end
  elseif r.delta then
   F.gauge(ui,X+530,y+18,150,11,o.rough and "none" or (V.answer(r)),r.delta,r.margin,V.span(r))
   local text,color=gain(o)
   F.text(ui,X+686,y,80,44,text,color,o.rough and 15 or 17,"RIGHT")
  end
  hover(ui,o,X+6,y,CHART-12,45,o.open,o.from..(o.choice and "\n"..T("from.choices") or "").."\n"..rowTip(r),r,o.from..(o.choice and "\n"..T("from.choices") or "")).slot=o.slot
  if j>0 then ui.add("fill",X+10,y-1,CHART-20,1,{color="3A342A"}) end
 end
 if #list>8 and v.scroll then
  F.wheel(X+CHART-5,Y+2,382,v.scroll)
  ui.add("fill",X+CHART-5,Y+2,3,382,{color="0B0A09"})
  ui.add("edge",X+CHART-5,Y+2+math.floor((start-1)*382/#list),3,math.max(20,math.floor(8*382/#list)),{color="A08A55"})
 end
end
local function goals(ui,v,X,Y)
 if v.map.all then everything(ui,v,X+18,Y+68)
 else map(ui,v,X+20,Y+66);climb(ui,v,X+18,Y+358) end
 chosen(ui,v,X+18,Y+462)
end

-- ---- page 4: a question, then a few answers in plain words
local function settings(ui,v,X,Y)
 local set=v.settings
 for j,name in ipairs(set.names) do
  local label,i=name[1],name[2]
  local y=Y+68+(j-1)*52
  F.well(ui,X+18,y,176,44,i==set.index)
  F.text(ui,X+24,y,164,44,label,i==set.index and gold or ink,15,"CENTER")
  ui.hit(X+18,y,176,44,function() set.pick(i) end,label).echo=true
 end
 local x,w=X+206,WIDE-224
 if set.index==5 then S.checkup.draw(ui,x,Y+66,w,508);return end
 F.text(ui,x,Y+66,w,30,set.title,gold,18)
 -- Six rows still end above the bar. A seventh one, the aim of a tank, brings the words of each under its name.
 local pitch=math.min(94,math.floor(474/math.max(1,#set.rows)))
 local up,low=pitch<94 and 5 or 0,pitch<72 and 7 or 0
 for k,row in ipairs(set.rows) do
  local y=Y+102+(k-1)*pitch
  F.well(ui,x,y,w,pitch-8+up/2)
  y=y-up
  local n=row.options and #row.options or 0
  local width=n>4 and 58 or n>3 and 66 or n==1 and 150 or 92
  for _,q in ipairs(row.options or {}) do width=math.max(width,math.ceil(long(q.label,13))+18) end
  local wide,total={},0
  for j,q in ipairs(row.options or {}) do wide[j]=row.fit and math.ceil(long(q.label,13))+18 or width;total=total+wide[j]+6 end
  local taken=row.kind=="switch" and 96 or total+20
  F.text(ui,x+18,y+10-(low>0 and 3 or 0),w-taken-22,26,row.title,ink,15)
  F.text(ui,x+18,y+38-low-(low>0 and 4 or 0),w-taken-22,38,row.text,dim,12,nil,2)
  if row.kind=="switch" then
   F.switch(ui,x+w-82,y+24-low,row.on,row.run,row.title)
  end
  local at=x+w-14-total
  for j,q in ipairs(row.options or {}) do
   F.button(ui,at,y+26-low,wide[j],34,q.label,q.run,q.on and "red" or "dark",q.tip or row.title,13);at=at+wide[j]+6
  end
 end
end
function S.essentialView(ui,v)
 local X,Y=EDGE,EDGE
 if not (S.dock and S.dock.active()) then sheet(ui,v,X,Y);X=X+SHEET+GAP end
 S.paneX=X
 frame(ui,v,X,Y)
 if v.page==1 and v.chart then strip(ui,v,X+18,Y+66);chart(ui,v,X+18,Y+128);detail(ui,v,X+18,Y+442)
 elseif v.page==1 then gear(ui,v,X,Y)
 elseif v.page==2 then goals(ui,v,X,Y)
 elseif v.page==3 and v.real then S.review.draw(ui,X+18,Y+68,CHART,508)
 elseif v.page==3 and v.past then S.history.draw(ui,X+18,Y+68,CHART,508)
 elseif v.page==3 then S.fight.draw(ui,X+18,Y+68,CHART,508,v.fight)
 elseif v.page==4 then settings(ui,v,X,Y)
 elseif v.page==5 then S.workshop.draw(ui,X+18,Y+68,CHART,508,v) end
 bar(ui,v,X,Y)
 return X,Y
end
