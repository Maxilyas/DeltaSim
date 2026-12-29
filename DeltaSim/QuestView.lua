-- Quest rewards (Quests.lua), pieces to wear (Reminders.lua), and what these two small windows
-- share with the group loot window (RollView.lua). Presentation only.
local S,M=DeltaSim,DeltaSimProfiles
local Q,R,V,F,T=S.quests,S.reminders,S.verdict,S.native,S.text
-- out: room for the frame around the stone, nothing is drawn outside the window. pad: stone to content.
local P={out=16,pad=18,wide=548}
S.small=P
local OUT,PAD=P.out,P.pad
local comma=S.comma
local function length(text) return select(2,text:gsub("[%z\1-\127\194-\244]","")) end
-- The largest letter that keeps one line inside its box. A layout cannot measure a text: broad is
-- the average width of a letter in the widest case, .57 in the lines of this file. Item names have
-- more capitals: with NAME, the 9 900 names of the three classes hold.
local NAME=.64
local function fit(text,w,size,broad)
 local plain=text:gsub("|cff%x%x%x%x%x%x",""):gsub("|r","")
 local best=math.max(10,math.min(size,math.floor(w/(length(plain)*(broad or .57)))))
 -- Wide letters take more than the average: "+14 Shadow damage".
 while not broad and best>11 and F.width(plain,best)>w do best=best-1 end
 return best
end
P.fit=fit
-- Whole numbers from ten up: the margin of a simulation is wider than their decimals. The
-- tooltips keep them.
local digits=S.digits
local function short(text) return (text:gsub("[.,]0( ?%%?)$","%1")) end
function P.number(v) return short((S.deltaDisplay(v,digits(v)))) end
-- A margin is never written as zero.
function P.margin(v) return short(S.around(v)) end
function P.exact(row)
 local amount=V.amount(row)
 return amount and amount..(row.margin and " ± "..S.written(string.format("%.1f",math.max(.1,row.margin))) or "")
end
-- The words of a comparison, then how far its number can be wrong.
function P.sure(row,label)
 if not row.margin or row.direction=="equal" then return label end
 return T("small.sure",label,P.margin(row.margin),row.unit)
end
-- Sign, word and colour. "Pareil" asks for no attention: it is the grey one.
function P.answer(row)
 local face,word=V.answer(row)
 return face,word,word==T("answer.equal") and F.dim or F.tone[face]
end
-- The piece worn in the slot of an answer. Before any calculation, the character itself tells.
function P.worn(row)
 if row.old then return row.old.id end
 return S.live and S.live.gear[row.slot]
end
function P.place(row)
 local id,slot=P.worn(row),M.slotNames[row.slot]
 -- The hand that a two-hander fills is empty, not free.
 return id and T("small.instead",slot,S.yours(row.slot,id)) or row.old and row.cause~="hands" and T("small.free",slot) or slot
end
-- The word above its number, or above its sign when there is no number.
-- alone: the word is already written elsewhere. instead: another word than the one of the verdict.
function P.result(ui,x,y,w,row,alone,instead)
 local face,word,tone=P.answer(row)
 word=instead or word
 local number=row.delta and P.number(row.delta)
 if number=="0" then number=nil end
 if not number and tone==F.dim then F.text(ui,x,y+10,w,40,word,tone,26,"RIGHT");return end
 if not alone then F.text(ui,x,y-1,w,22,word,tone,fit(word,w,16),"RIGHT") end
 local at=y+(alone and 10 or 20)
 if number then
  local unit=math.ceil(F.width(row.unit,12))+6
  local size=alone and 34 or 30
  while size>20 and F.width(number,size)>w-unit do size=size-1 end
  F.text(ui,x,at,w-unit,40,number,tone,size,"RIGHT")
  F.text(ui,x+w-unit,at+(alone and 15 or 13),unit,20,row.unit,F.dim,12,"RIGHT")
 else F.mark(ui,V.badge(row),x+w-(alone and 24 or 19),at+20,alone and 44 or 36) end
end
-- A piece and what it replaces. A long name takes two smaller lines instead of losing its end.
function P.piece(ui,x,y,w,item,name,color,place)
 F.slot(ui,x,y,60,item,color)
 local long=length(name)>30
 F.text(ui,x+74,y+(long and 0 or 5),w-74,long and 36 or 26,S.shorten(name,60),color or F.ink,long and 14 or fit(name,w-74,18,NAME),nil,long and 2 or nil)
 F.text(ui,x+74,y+(long and 37 or 32),w-74,20,place,F.dim,fit(place,w-74,14))
end
-- How far, then how sure. Without an answer the bar has no zero: an empty one would read as "Pareil".
function P.gauge(ui,x,y,w,row,label,note)
 if not V.bar(ui,x,y,w,14,row) then F.nine(ui,"skin4","bar",x,y,w,14,{4,4},1) end
 local text=row.status=="pending" and T("small.soon") or P.sure(row,label)
 F.text(ui,x,y+21,w,20,text,F.dim,fit(text,w,14))
 if note then F.text(ui,x+w-160,y+21,160,20,note,F.dim,14,"RIGHT") end
end
local function ink(cell) return cell.tone=="gain" and F.tone.up or cell.tone=="loss" and F.tone.down or F.dim end
-- Below level 60 the statistics speak for the piece, three on a line.
function P.cells(ui,x,y,w,row,lines)
 local room,wide=lines*3,math.floor(w/3)
 -- What counts first: the speed and the type of a weapon wait behind.
 local list={row.facts.fights}
 local count=#row.facts+#list
 for pass=1,2 do for _,fact in ipairs(row.facts) do if ((fact.neutral or not fact.delta) and 2 or 1)==pass then list[#list+1]=fact end end end
 for j=1,math.min(room,count) do
  local cell=S.facts.cell(list[j])
  local more=j==room and count>room
  local text=more and T("view.more",count-room+1) or cell.text
  F.text(ui,x+(j-1)%3*wide,y+math.floor((j-1)/3)*24,wide-8,22,text,more and F.dim or list[j]==row.facts.fights and F.tone[V.shade(row)] or ink(cell),fit(text,wide-8,14))
 end
 if count==0 then F.text(ui,x,y,w,22,T("fact.none"),F.dim,14) end
end

local heads={keep="up",best="up",only="up",lead="same",several="up",trade="same",flat="none",later="same",none="none",unread="none",waiting="none"}
-- The number that weighs the most, the others that count, then the rest.
local function ordered(row)
 local lead=V.lead(row)
 local list={lead and S.facts.cell(lead)}
 for pass=1,2 do
  for _,fact in ipairs(row.facts) do
   if fact~=lead and ((fact.neutral or not fact.delta) and 2 or 1)==pass then list[#list+1]=S.facts.cell(fact) end
  end
 end
 -- A trade-off shows its two sides at once, even where only two numbers fit.
 if row.open=="mixed" then
  for j=2,#list do
   if list[j].tone~="neutral" and list[j].tone~=list[1].tone then table.insert(list,2,table.remove(list,j));break end
  end
 end
 return list
end
-- What a click does: it marks this reward in the window of the game, or there is nothing to choose there yet.
local function action(e)
 return e.place and T("remind.where",e.item.origin or e.place)
  or not Q.single and T(Q.chosen(e) and "quest.isChosen" or Q.selectable(e) and "quest.click" or Q.offered and "quest.clickOffer" or "quest.elsewhere",Q.finish()) or nil
end
local function tip(e)
 local lines={e.name or "",action(e)}
 if e.verdict then
  for _,one in ipairs(e.verdict.rows) do
   local amount=P.exact(one)
   lines[#lines+1]=M.slotNames[one.slot].."   ·   "..V.label(one)..(amount and "   ·   "..amount or "")
   for _,fact in ipairs(one.facts or {}) do lines[#lines+1]="    "..S.facts.text(fact) end
   for _,text in ipairs(one.warnings) do lines[#lines+1]="    "..text end
   if not one.facts and not one.delta then for _,text in ipairs(one.reasons) do lines[#lines+1]="    "..text end end
  end
 end
 local a=e.verdict and e.verdict.ahead
 if a then
  lines[#lines+1]=(V.ahead(a,#e.verdict.rows>1))
  for _,text in ipairs(V.supposed(a)) do lines[#lines+1]="    "..text end
 end
 if e.price and e.price>0 then lines[#lines+1]=T("quest.price",Q.money(e.price)) end
 return table.concat(lines,"\n")
end
-- The whole piece answers to the mouse, with the tooltip of the game.
local function hover(ui,e,x,y,w,h,fn)
 local text=tip(e)
 local area=ui.hit(x,y,w,h,fn,text,e.id,e.row and e.row.slot)
 area.link=e.link;area.nativeTip=select(2,text:match("^([^\n]*)\n(.*)$")) or ""
 if e.verdict and e.item then area.answer={item=e.item,verdict=e.verdict,from=e.price and e.price>0 and T("quest.price",Q.money(e.price)) or nil,notes=action(e)} end
end
-- The page of a piece opens from its own button: a click on a reward is meant for the reward.
local function detail(ui,e,x,y,w,h)
 if e.item then F.button(ui,x,y,w,h,T("roll.detail"),function() Q.detail(e) end,"dark",T("quest.detailTip"),13) end
end
local function quality(ui,e) return ui.qcolor[e.quality or e.item and e.item.info.q] end
local function picture(e) return {id=e.id,icon=e.item and e.item.info.icon} end

-- ---- quest rewards. One card for each choice, four side by side at most, one wide card for a
-- reward that comes alone.
-- With five choices or more they stand in two rows: the picture gives its room, for a screen of 768 lines.
local GAP,TOP,LONE,FOOT,LESS=9,66,170,54,22
local function tall(n) return n>4 and 286-LESS or 286 end
local function columns(n) return n<=4 and n or math.ceil(n/2) end
local function each(cols) return cols==2 and 212 or cols==4 and 150 or 164 end
function Q.size(n)
 if n==1 then return P.wide+2*OUT,TOP+LONE+FOOT+2*OUT end
 local cols=columns(n)
 local rows=math.ceil(n/cols)
 return cols*each(cols)+(cols-1)*GAP+2*PAD+2*OUT,TOP+rows*tall(n)+(rows-1)*GAP+FOOT+2*OUT
end
-- Why a reward has no comparison to show.
local function silent(e)
 if e.loading then return T("quest.loading") end
 if e.kind=="other" then return T("quest.other") end
 if e.usable==false and not e.later then return T("quest.unusable") end
 if e.kind=="unread" then return T("quest.missing") end
 if not e.row then return T("status.pending") end
end
-- The words of the button that hands the quest in, as the client writes them.
function Q.finish() return type(COMPLETE_QUEST)=="string" and COMPLETE_QUEST or T("quest.finish") end
-- The advice over a card. A button of the game where a click takes it at its word, red, then green once the reward is chosen.
-- A plain ribbon where it only informs.
local function band(ui,x,y,w,flag,live,chosen)
 if chosen then F.nine(ui,"skin5","button_dark",x-1,y-1,w+2,29,{6,7},1,"8CFF98")
 elseif live and flag~="quest.wait" then F.nine(ui,"skin5","button_red",x-1,y-1,w+2,29,{6,7},1)
 else F.fill(ui,x+1,y+1,w-2,26,flag=="quest.wait" and "5E574C" or "8A6A20",.9) end
 F.text(ui,x+4,y,w-8,27,T(chosen and "quest.chosen" or flag),chosen and "E4FFE6" or flag=="quest.wait" and "EFE8DA" or "FFE28A",15,"CENTER")
end
-- Readings that say more than the word above them.
local telling={guard=true,aside=true,type=true,armor=true,effect=true}
-- full: what half a gauge stands for, the same on every card so that the bars can be compared.
local function card(ui,e,x,y,w,h,flag,hot,full)
 local live,chosen=Q.selectable(e),Q.chosen(e)
 local tight=h<286
 local side=tight and 40 or 58
 F.well(ui,x,y,w,h,hot)
 if flag or chosen then band(ui,x,y,w,flag,live,chosen) end
 F.slot(ui,x+(w-side)/2,y+(tight and 30 or 34),side,picture(e),quality(ui,e))
 hover(ui,e,x,y,w,h-34,live and function() Q.choose(e) end or nil)
 detail(ui,e,x+14,y+h-31,w-28,24)
 if tight then y=y-LESS end
 local name=e.name or "…"
 local long=length(name)*6.6>w-6
 F.text(ui,x+3,y+93,w-6,42,S.shorten(name,54),quality(ui,e) or F.ink,long and 12 or 15,"CENTER",long and 3 or 2)
 local row,why=e.row,silent(e)
 local slot=row and row.slot or e.item and e.item.slots[1]
 if slot then F.text(ui,x+6,y+133,w-12,17,M.slotNames[slot]..(e.side and T("quest.side."..e.side) or ""),e.side and F.gold or F.dim,12,"CENTER") end
 local face,word,tone=P.answer(row)
 local function line(at,text,color,size) F.text(ui,x+6,y+at,w-12,18,text,color or F.dim,fit(text,w-12,size or 13),"CENTER") end
 if why or not row.facts and not row.delta then
  F.mark(ui,"none",x+w/2,y+176,30)
  line(196,why or word,F.ink,14)
  if not why and V.label(row)~=word then line(215,V.label(row)) end
 elseif row.facts then
  if e.later and e.required then word=T("view.required",e.required) end
  F.text(ui,x+6,y+151,w-12,28,word,tone,fit(word,w-12,19),"CENTER")
  local cells=ordered(row)
  local reading=#cells==0 and T("fact.equal") or not e.later and telling[row.open] and V.reading(row)
  local ahead=e.ahead and V.ahead(e.ahead,nil,true)
  -- The bar takes the place of one number.
  local under=V.bar(ui,x+14,y+183,w-28,11,row,nil,full) and 20 or 0
  local room=math.min((reading and 3 or 4)-(ahead and 1 or 0)-(under>0 and 1 or 0),#cells)
  for j=1,room do
   local more=j==room and #cells>room
   line(162+under+j*17,more and T("view.more",#cells-room+1) or cells[j].text,more and F.dim or ink(cells[j]))
  end
  if reading then line(179+under+room*17,reading) end
  if ahead then line(231,ahead,F.tone[e.ahead.face],13) end
 else
  local number=P.number(row.delta)
  local zero=math.abs(row.delta)<.05
  F.text(ui,x+6,y+150,w-12,34,zero and word or number,tone,zero and fit(word,w-12,24) or 28,"CENTER")
  F.gauge(ui,x+14,y+192,w-28,11,face,row.delta,row.margin,full)
  if row.direction~="equal" then
   line(209,V.label(row))
   if row.margin then line(226,T("small.within",P.margin(row.margin),row.unit),F.dim,12) end
  end
 end
end
-- A reward that comes in any case: is it better than the piece worn?
local function alone(e,state)
 if state.status=="waiting" or state.status=="later" or state.status=="unread" then return T("quest."..state.status),heads[state.status] end
 local row=e.row
 if state.status=="keep" then return T("quest.keepOne"),"up" end
 if row and (row.cause=="untrained" or row.cause=="hands") then return row.reasons[1],"none" end
 if e.usable==false or not row or not (row.delta or row.facts) then return T("quest.unusable"),"none" end
 local face,word=V.answer(row)
 local id=P.worn(row)
 local mine=id and S.yours(row.slot,id)
 if face=="up" then return mine and T("quest.better",mine) or T("small.empty"),"up" end
 if face=="down" then return mine and T("quest.worse",mine) or word,"down" end
 if row.direction=="equal" or row.open=="aside" then return mine and T("quest.alike",mine) or word,"none" end
 -- What there is to check, when a word can say it.
 if row.facts and telling[row.open] then return V.reading(row),"same" end
 local key=row.facts and (row.open=="mixed" and "quest.compare" or "quest.check") or row.partial and "quest.check" or "quest.close"
 return T(key),"same"
end
-- Drawn like the loot window: one piece, one answer. Its word is the heading above.
local function lone(ui,e,x,y,w,flag)
 F.well(ui,x,y,w,LONE,flag=="quest.wear")
 if flag then band(ui,x+(w-164)/2,y,164,flag) end
 local row,why=e.row,silent(e)
 local inner=w-2*PAD
 local top=y+(why and 55 or flag and 38 or 26)
 P.piece(ui,x+PAD,top,inner-120,picture(e),e.name or "…",quality(ui,e),row and P.place(row) or e.item and M.slotNames[e.item.slots[1]] or T("quest.missing"))
 if why then F.mark(ui,"none",x+w-PAD-24,top+30,44)
 else
  P.result(ui,x+w-PAD-120,top,120,row,true)
  if row.facts then
   local under=V.bar(ui,x+PAD,top+70,inner,12,row) and 17 or 0
   P.cells(ui,x+PAD,top+74+under,inner,row,(e.ahead or under>0 and flag) and 1 or 2)
   if e.ahead then
    local text,color=V.ahead(e.ahead,#e.verdict.rows>1)
    F.text(ui,x+PAD,top+98+math.min(under,LONE-(top-y)-120),inner,22,text,color,fit(text,inner,14))
   end
  else P.gauge(ui,x+PAD,top+76,inner,row,not row.delta and row.reasons[1] or V.label(row)) end
 end
 hover(ui,e,x,y,w,LONE)
end
local function quest(ui,entries)
 local state=Q.state()
 local n=#entries
 for j,e in ipairs(entries) do e.side=state.sides and state.sides[j] or nil end
 local w,h=Q.size(n)
 local X,wide=OUT+PAD,w-2*OUT-2*PAD
 F.window(ui,OUT,OUT,w-2*OUT,h-2*OUT,T(Q.single and (n>1 and "quest.titleGiven" or "quest.titleOne") or Q.offered and "quest.titleOffer" or "quest.title"))
 F.button(ui,X+wide-24,OUT+12,24,24,"×",Q.dismiss,"red",T("quest.closeTip"))
 local head=T("quest."..(state.status=="trade" and state.check and "check" or state.status)..(state.status=="keep" and state.count>1 and "s" or ""),state.count or 0)
 local note=state.sell and T("quest.sell",Q.money(entries[state.sell].price))
  or state.open>0 and state.status~="unread" and T(state.open>1 and "quest.opens" or "quest.open",state.open)
  or (state.status=="several" or state.status=="trade") and T("quest.yours")
  -- One superior piece can still be worth less than a stronger weapon that costs a stat.
  or (state.status=="only" or state.status=="best" or state.status=="keep") and not S.ep and state.trades>0 and T(state.check and (state.trades>1 and "quest.checks" or "quest.checkOne") or state.trades>1 and "quest.besides" or "quest.beside",state.trades)
  or state.status=="later" and state.pick and T("small.level",entries[state.pick].required) or nil
 local tone=heads[state.status]
 local chosen,live
 for _,e in ipairs(entries) do live=live or Q.selectable(e);if Q.chosen(e) then chosen=e end end
 if Q.single then
  -- Nothing to choose, so nothing to recommend against the others.
  if n==1 then
   head,tone=alone(entries[1],state)
   note=state.status=="later" and T("small.level",entries[1].required) or nil
  elseif state.status=="best" or state.status=="only" or state.status=="lead" then head,note=T("quest.only"),nil
  elseif state.status=="several" then note=nil end
 end
 F.text(ui,OUT+20,OUT+38,w-2*OUT-40,20,"|cff"..F.tone[tone]:lower()..head.."|r"..(note and ", "..note or ""),F.dim,14,"CENTER")
 local take=Q.offered and "quest.best" or "quest.take" -- nothing to take yet
 local flags={keep="quest.keepFlag",best=take,only=take,lead="quest.first",later="quest.wait"}
 if Q.single then flags={keep="quest.keepFlag",best="quest.wear",only="quest.wear",lead="quest.wear",later="quest.wait"} end
 if n==1 then lone(ui,entries[1],X,OUT+TOP,wide,state.pick==1 and flags[state.status])
 else
  local cols,full=columns(n),1
  local broad=each(cols)
  for _,e in ipairs(entries) do if e.row and e.row.delta then full=math.max(full,V.span(e.row)) end end
  local half
  for _,e in ipairs(entries) do if e.row and e.row.tilt then half=math.max(half or 0,(select(4,V.scale(e.row)))) end end
  full=half or full
  for j,e in ipairs(entries) do
   local line=math.floor((j-1)/cols)
   local count=math.min(cols,n-line*cols)
   local x=(w-count*broad-(count-1)*GAP)/2+((j-1)%cols)*(broad+GAP)
   local sold,picked=state.sell==j and not Q.single,state.pick==j
   -- Once a reward is chosen, it alone stands in gold: the advice keeps its word.
   local hot=chosen==e or not chosen and (sold or picked and state.status~="later")
   card(ui,e,x,OUT+TOP+line*(tall(n)+GAP),broad,tall(n),sold and "quest.sale" or picked and flags[state.status] or nil,hot,full)
  end
 end
 local y=h-OUT-41
 local refining=Q.refining()
 local more=not Q.single and state.status=="lead" and not S.ep and Q.refinable() and not refining
 local foot=T(refining and "quest.refining" or Q.single and (n>1 and "quest.footGiven" or "quest.footOne") or Q.offered and "quest.footOffer" or live and "quest.foot" or "quest.elsewhere")
 local price=n==1 and tone~="up" and entries[1].price
 if price and price>0 then foot=foot.." "..T("quest.price",(Q.money(price):gsub(" ","\194\160"))).."." end
 local also
 for _,e in ipairs(entries) do if e.also and (not also or e.more>also.more) then also=e end end
 if also and not refining then foot=T("quest.also",T("side."..also.also),also.name or "") end
 if chosen then foot=T("quest.footChosen",Q.finish()) end
 -- One piece alone keeps its button beside this line, like the loot window.
 local open=n==1 and entries[1].item
 local room=wide-((more or open) and 128 or 0)
 F.text(ui,X,y,room,30,foot,(refining or chosen) and F.gold or F.dim,open and (F.width(foot,14)>room and 13 or 14) or fit(foot,room,14),(more or open) and "LEFT" or "CENTER",open and 2 or nil)
 if more then F.button(ui,X+wide-118,y,118,30,T("quest.refine"),Q.refine,"red",T("quest.refineTip")) end
 if open then detail(ui,entries[1],X+wide-118,y,118,30) end
end
function S.questLayout(entries) return S.compose(function(ui) quest(ui,entries) end) end

-- ---- pieces to wear. At the left the piece, at the right what it changes.
local LINE=62
-- With other lines than pieces, the window is the card of the level: a word on the left says what each
-- line is for. Three pieces at most leave the room to the rest.
local KIND,FIRST,ROW=104,3,56
function R.size(n)
 if #R.lines>0 then return P.wide+2*OUT,TOP+(math.min(n,FIRST)+#R.lines)*ROW+46+2*OUT end
 return P.wide+2*OUT,TOP+math.min(n,R.limit)*LINE+46+2*OUT
end
local function changes(row,room)
 if row.delta then return P.number(row.delta).." "..row.unit,select(3,P.answer(row)),row.margin and T("small.within",P.margin(row.margin),row.unit) end
 local cells=ordered(row)
 if not cells[1] then return T("fact.none"),F.dim end
 local second=cells[2]
 if not second then return cells[1].text,ink(cells[1]) end
 local rest=#cells>2 and ", "..T(#cells>3 and "small.others" or "small.other",#cells-2) or ""
 -- A long pair of speeds keeps only the new one where the room is small, a statistic its short word where the smallest
 -- letters do not fit either.
 local text=second.small or second.text
 if room and second.brief and F.width(text..rest,second.small and 12 or 10)>room then text=second.brief end
 return cells[1].text,ink(cells[1]),"|cff"..ink(second):lower()..text.."|r"..rest
end
local names={talent="card.place",learn="card.study",train="card.study",coat="card.put",quest="card.quest",place="card.go"}
-- What stops the card, on the card itself.
local function stop(ui,x,y) F.button(ui,x,y,138,26,T("card.off"),R.silence,nil,T("card.offTip"),13) end
-- One line of the card: its word, its picture, then what it brings.
local function entry(ui,X,y,w,word,hot)
 if word then F.text(ui,X,y,KIND-8,ROW-6,T(word),F.gold,14) end
 F.well(ui,X+KIND,y,w-KIND,ROW-6,hot)
 return X+KIND
end
local function bring(ui,line,X,y,w,above)
 local word=names[line.kind]
 local x=entry(ui,X,y,w,word~=(above and names[above.kind]) and word or nil)
 if line.kind=="place" then
  local p=DeltaSimNative.land_dungeon
  F.stretch(ui,"skin4","rim",x+8,y+6,38,38,F.effort[2])
  ui.add("fill",x+10,y+8,34,34,{color="10161A"})
  -- The gate of the picture alone.
  ui.add("skin5",x+10,y+8,34,34,{asset="native",crop={p[1]+.34*(p[2]-p[1]),p[1]+.56*(p[2]-p[1]),p[3],p[4]}})
 elseif line.item then F.slot(ui,x+8,y+6,38,{id=line.item.id,icon=line.item.info.icon},ui.qcolor[line.item.info.q])
 elseif line.spell then
  F.stretch(ui,"skin4","rim",x+8,y+6,38,38,line.kind=="talent" and F.gold or "7E9ED6")
  ui.icon(x+11,y+9,32,nil,line.spell)
 elseif line.icon then
  F.stretch(ui,"skin4","rim",x+8,y+6,38,38,"7E9ED6")
  ui.icon(x+11,y+9,32,{icon=line.icon}).product=line.product
 else F.empty(ui,x+8,y+6,38) end
 local room=w-KIND-60-(line.refuse and 38 or 10)
 F.text(ui,x+60,y+2,room,26,F.fit(line.title,17,room),F.ink,17)
 -- The two gains of a stone are too long for one line: its short words then.
 F.text(ui,x+60,y+27,room,18,F.fit(line.brief and F.width(line.text,13)>room and line.brief or line.text,13,room),F.dim,13)
 ui.hit(x,y,w-KIND-(line.refuse and 38 or 0),ROW-6,line.run and function() R.follow(line) end,line.title.."\n"..line.tip)
 if line.refuse then F.button(ui,X+w-32,y+14,22,22,"×",function() R.refuse(line) end,nil,T(line.kind=="place" and "card.refuseTip" or "card.refuseLine")) end
end
local function owned(ui,e,X,y,w,first)
 local x=entry(ui,X,y,w,first and "card.wear" or nil,e.new)
 F.slot(ui,x+8,y+6,38,picture(e),quality(ui,e))
 F.mark(ui,V.badge(e.row),x+44,y+8,17)
 local name,wide=F.lay(e.name or "…",14,190,2),nil
 wide=F.width(name,14)>190
 F.text(ui,x+60,y+(wide and 0 or 3),190,wide and 34 or 24,name,quality(ui,e) or F.ink,14,nil,wide and 2 or nil)
 local place=M.slotNames[e.row.slot]
 if e.place~="" then place=T("small.kept",place,e.place:gsub("^%u",string.lower)) end
 F.text(ui,x+60,y+(wide and 33 or 27),190,17,F.fit(place,12,190),F.dim,12)
 local gain,color,second=changes(e.row,120)
 F.text(ui,x+246,y+3,120,24,gain,color,fit(gain,120,16),"RIGHT")
 if second then F.text(ui,x+246,y+27,120,17,second,F.dim,fit(second,120,12),"RIGHT") end
 hover(ui,e,x,y,w-KIND-38,ROW-6,function() R.open(e) end)
 F.button(ui,X+w-32,y+14,22,22,"×",function() R.ignore(e) end,nil,T("remind.ignoreTip"))
end
local function level(ui,rows)
 local w,h=R.size(#rows)
 local X,wide=OUT+PAD,w-2*OUT-2*PAD
 local from,to=R.from or S.live.level-1,R.to or S.live.level
 F.window(ui,OUT,OUT,w-2*OUT,h-2*OUT,T("card.title",to))
 F.button(ui,X+wide-24,OUT+12,24,24,"×",R.close,"red",T("card.closeTip"))
 F.text(ui,OUT+20,OUT+38,w-2*OUT-40,20,T(to-from>1 and "card.subs" or "card.sub",to-from),F.dim,14,"CENTER")
 local y=OUT+TOP
 for j=1,math.min(#rows,FIRST) do owned(ui,rows[j],X,y,wide,j==1);y=y+ROW end
 for j,line in ipairs(R.lines) do bring(ui,line,X,y,wide,R.lines[j-1]);y=y+ROW end
 local more=math.max(0,#rows-FIRST)+#R.others
 local stops=R.came and not R.asked
 F.text(ui,X,h-OUT-39,stops and wide-150 or wide,26,more>0 and T(more>1 and "card.mores" or "card.more",more) or T("card.foot"),F.dim,13,not R.came and "CENTER" or nil)
 if stops then stop(ui,X+wide-138,h-OUT-39) end
end
local function reminders(ui,rows)
 if #R.lines>0 then level(ui,rows);return end
 local shown=math.min(#rows,R.limit)
 local w,h=R.size(#rows)
 local X,wide=OUT+PAD,w-2*OUT-2*PAD
 local total,new=R.counts()
 F.window(ui,OUT,OUT,w-2*OUT,h-2*OUT,T("remind.title"))
 F.button(ui,X+wide-24,OUT+12,24,24,"×",R.close,"red",T("remind.closeTip"))
 local head=new>0 and T(new>1 and "remind.levels" or "remind.level",S.live.level,new) or T(total>1 and "remind.many" or "remind.one",total)
 local old=new>0 and total-new or 0
 F.text(ui,OUT+20,OUT+38,w-2*OUT-40,20,head..(old>0 and ", "..T(old>1 and "remind.olds" or "remind.old",old) or ""),F.dim,14,"CENTER")
 for j=1,shown do
  local e=rows[j]
  local y=OUT+TOP+(j-1)*LINE
  F.well(ui,X,y,wide,LINE-6,e.new)
  F.mark(ui,V.badge(e.row),X+22,y+28,26)
  F.slot(ui,X+42,y+8,40,picture(e),quality(ui,e))
  local name=e.name or "…"
  local long=length(name)>24
  F.text(ui,X+94,y+(long and 3 or 6),206,long and 32 or 24,S.shorten(name,56),quality(ui,e) or F.ink,long and (length(name)>40 and 12 or 13) or fit(name,206,16,NAME),nil,long and 2 or nil)
  -- The place is a name of its own, "Sac à dos", and a plain word after the slot.
  local place=M.slotNames[e.row.slot]
  if e.place~="" then place=T("small.kept",place,e.place:gsub("^%u",string.lower)) end
  if e.new then place="|cff"..F.gold:lower()..T("small.new").."|r   "..place end
  F.text(ui,X+94,y+(long and 35 or 30),206,18,place,F.dim,fit(place,206,12))
  local first,color,second=changes(e.row)
  F.text(ui,X+300,y+6,168,24,first,color,fit(first,168,16),"RIGHT")
  if second then F.text(ui,X+300,y+30,168,18,second,F.dim,fit(second,168,12),"RIGHT") end
  hover(ui,e,X,y,wide-36,LINE-6,function() R.open(e) end)
  F.button(ui,X+wide-32,y+17,22,22,"×",function() R.ignore(e) end,nil,T("remind.ignoreTip"))
 end
 local more=#rows-shown+#R.others
 if R.came and not R.asked then
  F.text(ui,X,h-OUT-39,wide-150,26,more>0 and T(more>1 and "card.mores" or "card.more",more) or T("remind.foot"),F.dim,14)
  stop(ui,X+wide-138,h-OUT-39)
 else F.text(ui,X,h-OUT-36,wide,22,more>0 and T("remind.more",more) or T("remind.foot"),F.dim,14,"CENTER") end
end
function S.reminderLayout(rows) return S.compose(function(ui) reminders(ui,rows) end) end
