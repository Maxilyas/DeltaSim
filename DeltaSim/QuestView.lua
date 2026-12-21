-- The two small lists: quest rewards (Quests.lua) and pieces to wear (Reminders.lua).
-- Presentation only.
local S,M=DeltaSim,DeltaSimProfiles
local Q,R,V,T=S.quests,S.reminders,S.verdict,S.text
local tones=S.tones
local line,night,panel,inset,fg,dim,aqua="283D56","081120","0E1B2E","162941","F0F6FF","A4BCD3","61EFDC"
local W,ROW=428,50
Q.width=W
local heads={best="gain",only="gain",lead="mixed",several="gain",trade="mixed",flat="closed",later="later",none="closed",unread="closed",waiting="closed"}
local simTone={gain="gain",loss="loss",equal="equal"}
-- Label, tone and second line of one choice.
local function length(text) return select(2,text:gsub("[%z\1-\127\194-\244]","")) end
-- What fits after the slot name: numbers that count first, then the others, then how many are left.
local function summary(row,room)
 local text,used,left=M.slotNames[row.slot],length(M.slotNames[row.slot]),#row.facts
 for pass=1,2 do
  for _,fact in ipairs(row.facts) do
   if ((fact.neutral or not fact.delta) and 2 or 1)==pass then
    local cell=S.facts.cell(fact)
    local size=length(cell.text)+3
    if used+size>(room or 46) then return text.."   +"..left end
    text=text.."   |cff"..tones[cell.tone]:lower()..cell.text.."|r";used=used+size;left=left-1
   end
  end
 end
 return text
end
local function describe(e,room)
 if e.loading then return T("quest.loading"),"closed","" end
 if e.kind=="other" then return T("quest.other"),"closed","" end
 if e.usable==false and not e.later then return T("quest.unusable"),"closed",e.item and M.slotNames[e.item.slots[1]] or "" end
 if e.kind=="unread" then return T("quest.missing"),"closed","" end
 local row=e.row
 if not row then return T("status.pending"),"closed","" end
 local parts={M.slotNames[row.slot]}
 local label,tone
 if row.facts then
  label=e.later and T("view.required",e.required) or V.reading(row)
  tone=e.later and "later" or row.direction or row.open=="aside" and "equal" or "mixed"
  parts[1]=summary(row,room)
 elseif row.delta then
  label=V.amount(row)
  tone=row.partial and "mixed" or simTone[row.direction] or "mixed"
  parts[#parts+1]=V.label(row)
  if row.margin then parts[#parts+1]=(string.format("± %.1f",row.margin):gsub("%.",",")) end
 else label,tone=V.label(row),"closed" end
 return label,tone,table.concat(parts,"   ")
end
local function tip(e)
 local lines={e.name or "",e.place and T("remind.where",e.item.origin or e.place) or T("quest.click")}
 if e.verdict then
  for _,one in ipairs(e.verdict.rows) do
   local amount=V.amount(one)
   if amount and one.margin then amount=amount..(string.format(" ± %.1f",one.margin):gsub("%.",",")) end
   lines[#lines+1]=M.slotNames[one.slot].."   ·   "..V.label(one)..(amount and "   ·   "..amount or "")
   for _,fact in ipairs(one.facts or {}) do lines[#lines+1]="    "..S.facts.text(fact) end
   for _,text in ipairs(one.warnings) do lines[#lines+1]="    "..text end
   if not one.facts and not one.delta then for _,text in ipairs(one.reasons) do lines[#lines+1]="    "..text end end
  end
 end
 if e.price and e.price>0 then lines[#lines+1]=T("quest.price",Q.money(e.price)) end
 return table.concat(lines,"\n")
end
function Q.height(n) return 88+n*ROW+42 end
local function short(text,n)
 local i=0
 for pos in text:gmatch("()[%z\1-\127\194-\244]") do i=i+1;if i>n then return text:sub(1,pos-1).."…" end end
 return text
end
local function view(ui,entries)
 local state=Q.state()
 local h=Q.height(#entries)
 ui.box(0,0,W,h,line);ui.box(1,1,W-2,h-2,night)
 ui.art("strip",1,1,W-2,42);ui.art("run",1,1,W-2,2)
 ui.art("tab7",14,12,22,22,aqua)
 ui.txt(43,5,300,34,T("quest.title"),fg,15)
 ui.btn(W-44,9,31,26,"×",Q.dismiss,nil,T("quest.closeTip"))
 ui.box(13,48,W-26,34,inset)
 local head=T("quest."..state.status,state.count or 0)
 local tone=tones[heads[state.status]] or dim
 local note=state.sell and T("quest.sell",Q.money(entries[state.sell].price))
  or state.open>0 and state.status~="unread" and T(state.open>1 and "quest.opens" or "quest.open",state.open)
  or (state.status=="several" or state.status=="trade") and T("quest.yours")
  -- One superior piece can still be worth less than a stronger weapon that costs a stat.
  or (state.status=="only" or state.status=="best") and not S.ep and state.trades>0 and T(state.trades>1 and "quest.besides" or "quest.beside",state.trades)
  or state.status=="later" and state.pick and T("view.required",entries[state.pick].required) or nil
 -- The headline of two superior pieces is the longest. It never comes with a long note.
 local split=state.sell and 190 or 250
 ui.txt(23,48,note and split-23 or W-46,34,head,state.sell and fg or tone,15)
 if note then ui.txt(split,48,W-split-23,34,note,state.sell and tones.mixed or dim,13,"RIGHT") end
 for j,e in ipairs(entries) do
  local y=88+(j-1)*ROW
  local pointed=state.pick==j and state.status~="lead" or state.sell==j
  local label,color,second=describe(e)
  ui.box(13,y,W-26,ROW-4,pointed and "133344" or panel)
  if pointed or state.pick==j then ui.box(13,y,3,ROW-4,pointed and not state.sell and aqua or tones.mixed) end
  local quality=e.quality or e.item and e.item.info.q
  ui.icon(22,y+6,34,{id=e.id,icon=e.item and e.item.info.icon})
  local wide=label and #label>0 and 150 or 0
  ui.txt(66,y+2,W-94-wide,23,short(e.name or "…",math.floor((W-94-wide)/7.6)),ui.qcolor[quality] or fg,14)
  ui.txt(W-26-wide+4,y+2,wide,23,label,tones[color] or dim,13,"RIGHT")
  ui.txt(66,y+23,W-92,20,second,dim,12)
  local area=ui.hit(13,y,W-26,ROW-4,e.item and function() Q.detail(e) end or nil,tip(e),e.id,e.row and e.row.slot)
  area.link=e.link;area.nativeTip=select(2,tip(e):match("^([^\n]*)\n(.*)$"))
 end
 local y=88+#entries*ROW
 ui.box(1,y,W-2,41,panel)
 local more=state.status=="lead" and not S.ep and Q.refinable()
 ui.txt(15,y,more and W-190 or W-30,41,T(Q.refining() and "quest.refining" or "quest.foot"),dim,12)
 if more and not Q.refining() then ui.btn(W-165,y+6,152,29,T("quest.refine"),Q.refine,true,T("quest.refineTip")) end
end
R.width=W
function R.height(n) return 88+math.min(n,R.limit)*ROW+42 end
local function reminders(ui,rows)
 local shown=math.min(#rows,R.limit)
 local h=R.height(#rows)
 local total,new=R.counts()
 ui.box(0,0,W,h,line);ui.box(1,1,W-2,h-2,night)
 ui.art("strip",1,1,W-2,42);ui.art("run",1,1,W-2,2)
 ui.art("tab2",14,12,22,22,aqua)
 ui.txt(43,5,300,34,T("remind.title"),fg,15)
 ui.btn(W-44,9,31,26,"×",R.close,nil,T("remind.closeTip"))
 ui.box(13,48,W-26,34,inset)
 local head=new>0 and T(new>1 and "remind.levels" or "remind.level",S.live.level,new) or T(total>1 and "remind.many" or "remind.one",total)
 local old=new>0 and total-new or 0
 ui.txt(23,48,old>0 and 236 or W-46,34,head,tones.gain,15)
 if old>0 then ui.txt(260,48,W-283,34,T(old>1 and "remind.olds" or "remind.old",old),dim,13,"RIGHT") end
 for j=1,shown do
  local e=rows[j]
  local y=88+(j-1)*ROW
  local label,color,second=describe(e,33)
  local w=W-26-30
  ui.box(13,y,w,ROW-4,e.new and "133344" or panel)
  if e.new then ui.box(13,y,3,ROW-4,aqua) end
  ui.icon(22,y+6,34,{id=e.id,icon=e.item.info.icon})
  local wide=150
  ui.txt(66,y+2,w-60-wide,23,short(e.name or "…",math.floor((w-60-wide)/7.6)),ui.qcolor[e.quality] or fg,14)
  ui.txt(13+w-6-wide,y+2,wide,23,label,tones[color] or dim,13,"RIGHT")
  ui.txt(66,y+23,w-60-92,20,second,dim,12)
  ui.txt(13+w-6-90,y+23,90,20,short(e.place,13),dim,12,"RIGHT")
  local text=tip(e)
  local area=ui.hit(13,y,w,ROW-4,function() R.open(e) end,text,e.id,e.row.slot)
  area.link=e.link;area.nativeTip=select(2,text:match("^([^\n]*)\n(.*)$"))
  ui.btn(W-39,y+10,26,26,"×",function() R.ignore(e) end,nil,T("remind.ignoreTip"))
 end
 local y=88+shown*ROW
 ui.box(1,y,W-2,41,panel)
 ui.txt(15,y,W-30,41,#rows>shown and T("remind.more",#rows-shown) or T("remind.foot"),dim,12)
end
function S.reminderLayout(rows) return S.compose(function(ui) reminders(ui,rows) end) end
function S.questLayout(entries) return S.compose(function(ui) view(ui,entries) end) end
