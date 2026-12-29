-- The group loot window: the piece, the answer, how sure it is, then each slot. Presentation only.
-- S.small (QuestView.lua) holds what it shares with the two other small windows.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local L,V,F,P,T=S.loot,S.verdict,S.native,S.small,S.text
local OUT,X,WIDE=P.out,P.out+P.pad,P.wide-2*P.pad
local W,H=P.wide+2*OUT,356
S.rollSize={W,H}
local comma=S.comma
local function itemName(id)
 local i=db.items[id]
 if not i then return id and ("#"..id) or T("roll.empty") end
 return C_Item and C_Item.GetItemNameByID and C_Item.GetItemNameByID(id) or i.name
end
local function wornName(row) return S.shorten(itemName(P.worn(row)),28) end
local function slotTip(row)
 local tip=M.slotNames[row.slot].."   ·   "..itemName(P.worn(row))
 local amount=P.exact(row)
 tip=tip.."\n"..V.label(row)..(amount and "   ·   "..amount or "")
 if row.base and row.value and row.delta then tip=tip.."\n"..comma(T("roll.base",row.base,S.whose(row.unit),row.value)) end
 if row.enchant then tip=tip.."\n"..T("tip.enchant",row.enchant) end
 for _,list in ipairs({row.warnings,row.reasons,row.mobs or {},row.sets or {}}) do
  for _,line in ipairs(list) do tip=tip.."\n"..line end
 end
 return tip
end
-- Before and after. Their difference is the number shown above, whatever the rounding.
local function change(row)
 local unit=S.whose(row.unit)
 if row.direction=="equal" then return T("small.stay",S.measure=="hold" and S.figure(row.base) or string.format("%.0f",row.base),unit) end
 local gap=S.after(row.base,row.delta)-row.base
 local step=10^S.digits(gap)
 local before=math.floor(row.base*step+.5)/step
 local after=math.floor((before+gap)*step+.5)/step
 local form="%."..S.digits(gap).."f"
 return T("small.change",comma(form:format(before)),comma(form:format(after)),unit)
end
-- The piece worn in one slot, and what the item would change there. size: the letter of its name.
local function line(ui,one,y,best,size)
 local id=P.worn(one)
 local worn=db.items[id] or {}
 if id then F.slot(ui,X+10,y+2,24,{id=id,icon=worn.icon},ui.qcolor[worn.q]) else F.empty(ui,X+10,y+2,24) end
 F.text(ui,X+44,y,98,28,M.slotNames[one.slot],best and F.ink or F.dim,14)
 F.text(ui,X+144,y,206,28,wornName(one),F.dim,size)
 local _,word,tone=P.answer(one)
 local text=V.label(one)
 if one.status=="pending" then text="…"
 elseif one.direction=="equal" then text=word
 elseif one.delta then text=P.number(one.delta)..(one.margin and " ± "..P.margin(one.margin) or "").." "..one.unit end
 F.text(ui,X+WIDE-170,y,160,28,text,tone,14,"RIGHT")
 local area=ui.hit(X+2,y,WIDE-4,28,nil,slotTip(one),id)
 area.answer={row=one,titled=not id}
 if id then area.inventory=one.slot end
end
local function view(ui,roll)
 local item=roll.item
 local verdict=V.of(item,item.result)
 local row=verdict.rows[verdict.best or 1] or verdict
 local list,index=L.available()
 F.window(ui,OUT,OUT,W-2*OUT,H-2*OUT,T("roll.title"))
 if #list>1 then
  F.button(ui,X,OUT+12,26,24,"<",function() L.nextRoll(-1) end,nil,T("small.previous"),16)
  F.text(ui,X+28,OUT+12,52,24,index.." / "..#list,F.dim,14,"CENTER")
  F.button(ui,X+82,OUT+12,26,24,">",function() L.nextRoll(1) end,nil,T("small.next"),16)
 end
 local seconds=roll.seconds
 F.text(ui,X+WIDE-104,OUT+12,70,24,T("roll.seconds",seconds or "…"),seconds and seconds<=10 and F.tone.down or F.gold,16,"RIGHT")
 F.button(ui,X+WIDE-24,OUT+12,24,24,"×",L.dismiss,"red",T("roll.closeTip"))
 F.timer(ui,X,OUT+48,WIDE,12,(seconds or 60)/math.max(roll.whole or 60,seconds or 1))
 -- What is rolled for, and the answer
 local y=OUT+76
 P.piece(ui,X,y,WIDE-140,{id=item.id,icon=item.info.icon},item.name or "…",ui.qcolor[item.info.q],P.place(row))
 local link=ui.hit(X,y,WIDE-142,62,nil,item.origin.."   ·   "..T("roll.equal"),item.id,item.slots[1])
 link.link=item.link;link.nativeTip=link.tip
 link.answer={item=item,verdict=verdict,from=link.tip}
 -- Nothing resumes a cancelled comparison while the automatic ones are off.
 P.result(ui,X+WIDE-140,y,140,row,false,row.status=="stopped" and not DeltaSimDB.lootAuto and V.label(row))
 local label=row.cause=="level_item" and verdict.required and T("view.required",verdict.required) or V.label(row)
 -- The same words as the tooltip of the item, down to "DPS identique".
 local source=item.result and item.result.rows and item.result.rows[verdict.best or 1]
 if row.delta and verdict.method=="simulation" and source then label=S.insights.summary(item.result,source) end
 if row.facts then
  -- Below level 60 the numbers of the pieces speak.
  local tips={}
  for _,one in ipairs(verdict.rows) do tips[#tips+1]=slotTip(one) end
  local tip=table.concat(tips,"\n")
  -- From level 50 on, the last line is for level 60.
  local ahead=verdict.ahead
  -- What this role leaves can serve another one. Asked once for each answer: the clock draws this window all the time.
  if roll.asked~=item.result then roll.asked,roll.also=item.result,row.status~="unusable" and row.direction~="gain" and select(3,S.roles.other(item)) or nil end
  local other=not ahead and roll.also
  -- The bar of an answer without a fight stands where the one of a fight would, and takes a line of the numbers.
  local under=V.bar(ui,X,y+74,WIDE,14,row) and 24 or 0
  local room=(ahead or other) and 2 or 3
  if under>0 then room=room-1 end
  local lines=math.min(room,math.max(row.direction=="equal" and 0 or 1,math.ceil(#row.facts/3)))
  local top=y+80+under+12*(room-lines)
  F.well(ui,X,y+74+under,WIDE,116-under)
  if label==select(2,V.answer(row)) then label=T("answer.mixedNote") end
  if ahead then
   local text,color=V.ahead(ahead,#verdict.rows>1)
   F.text(ui,X+14,top+30+lines*24,WIDE-28,22,text,color,14)
   tip=tip.."\n"..text.."\n"..table.concat(V.supposed(ahead),"\n")
  end
  if other then F.text(ui,X+14,top+30+lines*24,WIDE-28,22,T("roll.also",other),F.ink,14) end
  F.text(ui,X+14,top,WIDE-28,22,label,F.dim,14)
  if lines>0 then P.cells(ui,X+14,top+30,WIDE-28,row,room) end
  ui.hit(X+WIDE-140,y,140,62,nil,tip);ui.hit(X,y+74,WIDE,116,nil,tip)
 else
  local count=verdict.samples and verdict.samples>0 and T("small.fights",verdict.samples)
  local tip=slotTip(row)..(row.delta and "\n"..T(row.margin and "roll.gauge" or "roll.gaugeScore") or "")
  P.gauge(ui,X,y+78,WIDE,row,not row.delta and row.reasons[1] or label,count)
  ui.hit(X+WIDE-140,y,140,62,nil,tip);ui.hit(X,y+70,WIDE,52,nil,tip)
  local size=13
  for _,one in ipairs(verdict.rows) do size=P.fit(wornName(one),206,size,.6) end
  F.well(ui,X,y+124,WIDE,66)
  for j,one in ipairs(verdict.rows) do line(ui,one,y+129+(j-1)*28,one==row,size) end
  if #verdict.rows==1 and row.delta and row.base then F.text(ui,X+44,y+157,WIDE-60,28,change(row),F.dim,13) end
 end
 -- What the player can do from here
 local r,foot=item.result,H-OUT-44
 -- That the beta is one is no limit of this piece.
 local limits=false
 for _,text in ipairs(verdict.warnings) do limits=limits or not (text==T("fact.limit") or text==T("beta.limit") or text==T("beta.limit.hold") or text==T("beta.limit.heal")) end
 local improving=r and r.best and S.auto and S.auto.improving(item.key)
 local refine=r and r.best and r.n==60 and not r.preview and not S.busy and not improving
 F.text(ui,X,foot,264,30,T(limits and "roll.limits" or "small.dice"),limits and F.tone.same or F.dim,12)
 ui.hit(X,foot,264,30,nil,limits and table.concat(verdict.warnings,"\n") or row.facts and T("roll.tip") or T(S.ep and "roll.aboutScore" or "roll.about"))
 if improving then F.text(ui,X+WIDE-244,foot,112,30,T("quest.refining"),F.gold,12,"RIGHT") end
 if refine then
  local n=math.max(200,math.min(500,DeltaSimDB.iterations))
  F.button(ui,X+WIDE-222,foot,90,30,T("roll.refine"),function() L.calculate(item,n) end,nil,T("roll.refineTip",n))
 end
 F.button(ui,X+WIDE-124,foot,124,30,T("roll.detail"),function() L.open(2,nil,item) end,"red",T("roll.detailTip"))
end
function S.rollLayout(roll) return S.compose(function(ui) view(ui,roll) end) end
