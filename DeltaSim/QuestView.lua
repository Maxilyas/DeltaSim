-- Two windows of the Sanctuary: quest rewards on parchment (Quests.lua) and pieces to wear on
-- leather (Reminders.lua). Presentation only.
local S,M=DeltaSim,DeltaSimProfiles
local Q,R,V,F,T=S.quests,S.reminders,S.verdict,S.forge,S.text
local paper=F.paper
local function comma(text) return (text:gsub("%.",",")) end
-- A margin is never written as zero.
local function within(margin) return comma(string.format("± %.1f",math.max(.1,margin))) end
local heads={best="up",only="up",lead="same",several="up",trade="same",flat="none",later="same",none="none",unread="none",waiting="none"}
local function length(text) return select(2,text:gsub("[%z\1-\127\194-\244]","")) end
-- Long labels take a smaller letter instead of leaving their card.
local function fit(text) local n=length(text);return n>=19 and 10 or n>=17 and 11 or 12 end
-- The numbers that count first, then the others.
local function ordered(row)
 local list={}
 for pass=1,2 do
  for _,fact in ipairs(row.facts) do
   if ((fact.neutral or not fact.delta) and 2 or 1)==pass then list[#list+1]=S.facts.cell(fact) end
  end
 end
 return list
end
local function tip(e)
 local lines={e.name or "",e.place and T("remind.where",e.item.origin or e.place) or T(Q.single and "quest.clickOne" or "quest.click")}
 if e.verdict then
  for _,one in ipairs(e.verdict.rows) do
   local amount=V.amount(one)
   if amount and one.margin then amount=amount.." "..within(one.margin) end
   lines[#lines+1]=M.slotNames[one.slot].."   ·   "..V.label(one)..(amount and "   ·   "..amount or "")
   for _,fact in ipairs(one.facts or {}) do lines[#lines+1]="    "..S.facts.text(fact) end
   for _,text in ipairs(one.warnings) do lines[#lines+1]="    "..text end
   if not one.facts and not one.delta then for _,text in ipairs(one.reasons) do lines[#lines+1]="    "..text end end
  end
 end
 if e.price and e.price>0 then lines[#lines+1]=T("quest.price",Q.money(e.price)) end
 return table.concat(lines,"\n")
end

-- ---- quest rewards. One card for each choice, four side by side at most.
local CARD,TALL,GAP=134,224,10
local function columns(n) return n<=4 and n or math.ceil(n/2) end
function Q.size(n)
 local rows=math.ceil(n/columns(n))
 return math.max(440,columns(n)*CARD+(columns(n)-1)*GAP+90),170+rows*TALL+(rows-1)*(GAP+14)
end
-- What a card says under the name: a stone, the main number, then three short lines.
local function reading(e)
 if e.loading then return "none",nil,{T("quest.loading")} end
 if e.kind=="other" then return "none",nil,{T("quest.other")} end
 local slot=e.item and M.slotNames[e.item.slots[1]]
 if e.usable==false and not e.later then return "none",nil,{T("quest.unusable"),nil,slot} end
 if e.kind=="unread" then return "none",nil,{T("quest.missing")} end
 local row=e.row
 if not row then return "none",nil,{T("status.pending")} end
 slot=M.slotNames[row.slot]
 if row.facts then
  local face=V.answer(row)
  if e.later then face="none" end
  local cells=ordered(row)
  local more=#cells-2
  local third=cells[3] and (more>1 and T("view.more",more) or cells[3].text) or nil
  return face,cells[1],{cells[2],third and {text=third,tone=more>1 and "neutral" or cells[3].tone},{text=e.later and T("view.required",e.required) or V.reading(row),face=face}}
 end
 local face=V.answer(row)
 return face,V.amount(row),{V.label(row),row.margin and within(row.margin) or nil,slot}
end
local function ink(cell) return cell.face and paper[cell.face] or cell.tone=="gain" and paper.up or cell.tone=="loss" and paper.down or paper.soft end
local function card(ui,e,x,y,ribbon,hot)
 F.card(ui,x,y,CARD,TALL,hot)
 local quality=e.quality or e.item and e.item.info.q
 F.slot(ui,x+(CARD-50)/2,y+28,50,{id=e.id,icon=e.item and e.item.info.icon},ui.qcolor[quality])
 local name=S.shorten(e.name or "…",36)
 local small=length(name)>23
 F.write(ui,x+6,y+86,CARD-12,39,name,paper.ink,small and 11 or 14,"CENTER",small and 3 or 2)
 local face,main,lines=reading(e)
 local facts=type(main)=="table"
 if main then
  F.gem(ui,face,x+25,y+144,32)
  F.write(ui,x+44,y+127,CARD-48,34,facts and main.text or main,facts and ink(main) or paper[face],facts and 12 or 16,nil,facts and 2 or nil)
 else F.gem(ui,face,x+CARD/2,y+144,32) end
 for j=1,3 do
  local line=lines[j]
  if line then
   local text=type(line)=="table" and line.text or line
   F.write(ui,x+5,y+162+(j-1)*17+(j==3 and 2 or 0),CARD-10,17,text,type(line)=="table" and ink(line) or paper.soft,fit(text),"CENTER")
  end
 end
 if ribbon then F.ribbon(ui,x-9,y-13,CARD+18,ribbon) end
 local text=tip(e)
 local area=ui.hit(x,y,CARD,TALL,e.item and function() Q.detail(e) end or nil,text,e.id,e.row and e.row.slot)
 area.link=e.link;area.nativeTip=select(2,text:match("^([^\n]*)\n(.*)$"))
end
-- A reward that comes in any case: is it better than the piece worn?
local function alone(e,state)
 if state.status=="waiting" or state.status=="later" or state.status=="unread" then return T("quest."..state.status),heads[state.status] end
 local row=e.row
 if e.usable==false or not row or not (row.delta or row.facts) then return T("quest.unusable"),"none" end
 local face=V.answer(row)
 if face=="up" then return T("quest.better"),"up" end
 if face=="down" then return T("quest.worse"),"down" end
 if row.direction=="equal" or row.open=="aside" then return T("quest.alike"),"same" end
 local key=row.facts and (row.open=="mixed" and "quest.compare" or "quest.check") or row.partial and "quest.check" or "quest.close"
 return T(key),"same"
end
local function quest(ui,entries)
 local state=Q.state()
 local n=#entries
 local w,h=Q.size(n)
 F.window(ui,w,h,T(Q.single and (n>1 and "quest.titleGiven" or "quest.titleOne") or "quest.title"),"teal",290)
 F.parchment(ui,F.side+15,F.top+17,w-2*F.side-30,h-F.side-F.top-33)
 F.button(ui,w-F.side-62,F.top+30,24,24,"×",Q.dismiss,"red",T("quest.closeTip"))
 local head=T("quest."..state.status,state.count or 0)
 local note=state.sell and T("quest.sell",Q.money(entries[state.sell].price))
  or state.open>0 and state.status~="unread" and T(state.open>1 and "quest.opens" or "quest.open",state.open)
  or (state.status=="several" or state.status=="trade") and T("quest.yours")
  -- One superior piece can still be worth less than a stronger weapon that costs a stat.
  or (state.status=="only" or state.status=="best") and not S.ep and state.trades>0 and T(state.trades>1 and "quest.besides" or "quest.beside",state.trades)
  or state.status=="later" and state.pick and T("view.required",entries[state.pick].required) or nil
 local tone=heads[state.status]
 if Q.single then
  -- Nothing to choose, so nothing to recommend against the others.
  if n==1 then
   local e=entries[1]
   head,tone=alone(e,state)
   note=tone~="up" and e.price and e.price>0 and T("quest.price",Q.money(e.price)) or state.status=="later" and T("view.required",e.required) or nil
  elseif state.status=="best" or state.status=="only" or state.status=="lead" then head,note=T("quest.only"),nil
  elseif state.status=="several" then note=nil end
 end
 F.write(ui,90,F.top+(note and 26 or 34),w-180,24,head,state.sell and not Q.single and paper.ink or tone=="none" and paper.soft or paper[tone],17,"CENTER")
 if note then F.write(ui,90,F.top+48,w-180,20,note,state.sell and paper.same or paper.soft,13,"CENTER") end
 local cols=columns(n)
 local flags={best="quest.take",only="quest.take",lead="quest.first",later="quest.wait"}
 if Q.single then flags={best="quest.wear",only="quest.wear",lead="quest.wear",later="quest.wait"} end
 for j,e in ipairs(entries) do
  local line=math.floor((j-1)/cols)
  local count=math.min(cols,n-line*cols)
  local x=(w-count*CARD-(count-1)*GAP)/2+((j-1)%cols)*(CARD+GAP)
  local picked=state.pick==j
  card(ui,e,x,F.top+84+line*(TALL+GAP+14),state.sell==j and not Q.single and T("quest.sale") or picked and flags[state.status] and T(flags[state.status]) or nil,picked and state.status~="later" or state.sell==j and not Q.single)
 end
 local y=h-F.side-50
 local more=not Q.single and state.status=="lead" and not S.ep and Q.refinable() and not Q.refining()
 F.write(ui,more and 52 or 60,y,more and w-236 or w-120,28,T(Q.refining() and "quest.refining" or Q.single and (n>1 and "quest.footGiven" or "quest.footOne") or "quest.foot"),paper.soft,13,more and "LEFT" or "CENTER")
 if more then F.button(ui,w-172,y,120,28,T("quest.refine"),Q.refine,"red",T("quest.refineTip")) end
end
function S.questLayout(entries) return S.compose(function(ui) quest(ui,entries) end) end

-- ---- pieces to wear
local WIDE,LINE=500,64
function R.size(n) return WIDE,154+math.min(n,R.limit)*LINE end
-- What fits after the slot name, then how many are left.
local function summary(row,room)
 local text,used=M.slotNames[row.slot],length(M.slotNames[row.slot])
 local cells=ordered(row)
 for j,cell in ipairs(cells) do
  local size=length(cell.text)+3
  if used+size>room then return text.."   +"..(#cells-j+1) end
  local tone=cell.tone=="gain" and F.tone.up or cell.tone=="loss" and F.tone.down or F.dim
  text=text.."   |cff"..tone:lower()..cell.text.."|r";used=used+size
 end
 return text
end
local function reminders(ui,rows)
 local shown=math.min(#rows,R.limit)
 local w,h=R.size(#rows)
 local total,new=R.counts()
 F.window(ui,w,h,T("remind.title"),"green",250)
 F.button(ui,w-F.side-58,F.top+24,24,24,"×",R.close,"red",T("remind.closeTip"))
 local head=new>0 and T(new>1 and "remind.levels" or "remind.level",S.live.level,new) or T(total>1 and "remind.many" or "remind.one",total)
 local old=new>0 and total-new or 0
 F.text(ui,84,F.top+(old>0 and 20 or 28),w-168,24,head,F.gold,17,"CENTER")
 if old>0 then F.text(ui,84,F.top+42,w-168,18,T(old>1 and "remind.olds" or "remind.old",old),F.dim,12,"CENTER") end
 for j=1,shown do
  local e=rows[j]
  local x,y,wide=F.side+22,F.top+68+(j-1)*LINE,w-2*F.side-44
  local row=e.row
  F.panel(ui,x,y,wide,LINE-8,e.new and "FFE2C4" or nil,e.new)
  F.slot(ui,x+9,y+8,40,{id=e.id,icon=e.item.info.icon},ui.qcolor[e.quality])
  F.gem(ui,(V.answer(row)),x+70,y+(LINE-8)/2,28)
  F.text(ui,x+92,y+5,wide-226,24,S.shorten(e.name or "…",24),ui.qcolor[e.quality] or F.ink,14)
  F.text(ui,x+wide-130,y+5,90,24,S.shorten(e.place,12),F.dim,12,"RIGHT")
  F.text(ui,x+92,y+28,wide-132,22,row.facts and summary(row,38) or M.slotNames[row.slot].."   ·   |cff"..F.tone[(V.answer(row))]:lower()..V.amount(row).."|r"..(row.margin and "   "..within(row.margin) or ""),F.dim,12)
  local text=tip(e)
  local area=ui.hit(x,y,wide-36,LINE-8,function() R.open(e) end,text,e.id,row.slot)
  area.link=e.link;area.nativeTip=select(2,text:match("^([^\n]*)\n(.*)$"))
  F.button(ui,x+wide-32,y+16,24,24,"×",function() R.ignore(e) end,nil,T("remind.ignoreTip"))
 end
 F.text(ui,60,h-F.side-46,w-120,24,#rows>shown and T("remind.more",#rows-shown) or T("remind.foot"),F.dim,13,"CENTER")
end
function S.reminderLayout(rows) return S.compose(function(ui) reminders(ui,rows) end) end
