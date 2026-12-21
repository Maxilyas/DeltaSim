-- The group loot window: the answer as a stone, a gauge, then each slot. Presentation only.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local L,V,F,T=S.loot,S.verdict,S.forge,S.text
local W,H=428,402
S.rollSize={W,H}
local X,WIDE=36,356
local function comma(text) return (text:gsub("%.",",")) end
-- A margin is never written as zero.
local function within(margin) return comma(string.format(" ± %.1f",math.max(.1,margin))) end
local function itemName(id)
 local i=db.items[id]
 if not i then return id and ("#"..id) or T("roll.empty") end
 return C_Item and C_Item.GetItemNameByID and C_Item.GetItemNameByID(id) or i.name
end
local function slotTip(row)
 local tip=M.slotNames[row.slot].."   ·   "..itemName(row.old and row.old.id)
 local amount=V.amount(row)
 tip=tip.."\n"..V.label(row)..(amount and "   ·   "..amount or "")
 if row.margin then tip=tip..within(row.margin) end
 if row.base and row.value and row.delta then tip=tip..comma(string.format("\n%.1f %s portés, %.1f avec cet objet",row.base,row.unit or S.unit,row.value)) end
 if row.enchant then tip=tip.."\nÀ enchantement égal   ·   "..row.enchant end
 for _,list in ipairs({row.warnings,row.reasons,row.mobs or {},row.sets or {}}) do
  for _,line in ipairs(list) do tip=tip.."\n"..line end
 end
 return tip
end
local function view(ui,roll)
 local item=roll.item
 local verdict=V.of(item,item.result)
 local row=verdict.rows[verdict.best or 1] or verdict
 local face,word=V.answer(row)
 local list,index=L.available()
 local tone=F.tone[face]
 F.window(ui,W,H,T("roll.title"),F.stone[face],168)
 if #list>1 then
  F.button(ui,X+20,42,24,22,"<",function() L.nextRoll(-1) end)
  F.text(ui,X+47,42,56,22,index.." / "..#list,F.dim,13,"CENTER")
  F.button(ui,X+106,42,24,22,">",function() L.nextRoll(1) end)
 end
 local seconds=roll.seconds
 F.text(ui,W-X-104,42,62,22,(seconds or "…").." s",seconds and seconds<=10 and F.tone.down or F.gold,15,"RIGHT")
 F.button(ui,W-X-34,41,24,24,"×",L.dismiss,"red",T("roll.closeTip"))
 F.timer(ui,X+4,74,WIDE-8,8,(seconds or 60)/math.max(roll.whole or 60,seconds or 1))
 -- What is rolled for
 local quality=ui.qcolor[item.info.q]
 F.slot(ui,X+8,94,52,{id=item.id,icon=item.info.icon},quality)
 F.text(ui,X+76,95,WIDE-76,26,S.shorten(item.name or "…",30),quality or F.ink,15)
 local place=row.slot and M.slotNames[row.slot] or ""
 F.text(ui,X+76,121,WIDE-76,22,row.old and row.old.id and S.shorten(T("roll.instead",itemName(row.old.id)),37) or T("roll.free",place),F.dim,13)
 local link=ui.hit(X,92,WIDE,56,nil,item.origin.."   ·   À enchantement égal",item.id,item.slots[1])
 link.link=item.link;link.nativeTip=link.tip
 -- The answer
 F.gem(ui,face,X+44,196,78)
 F.text(ui,X+96,166,WIDE-96-(row.delta and 92 or 0),34,word,tone,face=="none" and 18 or 23)
 local label=row.cause=="level_item" and verdict.required and T("view.required",verdict.required) or V.label(row)
 -- The same words as the tooltip of the item, down to "DPS identique".
 local source=item.result and item.result.rows and item.result.rows[verdict.best or 1]
 if row.delta and verdict.method=="simulation" and source then label=S.insights.summary(item.result,source) end
 if label==word then label=T("answer.mixedNote") end
 local count=verdict.samples and verdict.samples>0 and T("roll.samples",verdict.samples)
 F.text(ui,X+96,200,WIDE-96-(row.delta and 60 or 0),20,label..(count and "   ·   "..count or ""),F.dim,12)
 if row.delta then
  local number,unit=(V.amount(row)):match("^(%S+)%s*(.*)$")
  F.text(ui,W-X-98,163,94,36,number,tone,26,"RIGHT")
  F.text(ui,W-X-64,199,60,20,unit,F.dim,12,"RIGHT")
 end
 local footer=H-F.side-46
 if row.facts then
  -- Below level 60 the numbers of the pieces speak, six at most.
  local cells=row.facts
  for j=1,math.min(6,#cells) do
   local cell=S.facts.cell(cells[j])
   local more=j==6 and #cells>6
   F.text(ui,X+4+(j-1)%2*178,246+math.floor((j-1)/2)*27,174,24,more and T("view.more",#cells-5) or cell.text,more and F.dim or cell.tone=="gain" and F.tone.up or cell.tone=="loss" and F.tone.down or F.ink,14)
  end
  if #cells==0 then F.text(ui,X,246,WIDE,24,T("fact.none"),F.dim,13,"CENTER") end
  local tips={}
  for _,one in ipairs(verdict.rows) do tips[#tips+1]=slotTip(one) end
  ui.hit(X,158,WIDE,footer-162,nil,table.concat(tips,"\n"))
 else
  if row.delta then
   F.gauge(ui,X+8,252,WIDE-16,12,face,row.delta,row.margin,V.span(row))
   ui.hit(X,158,WIDE,116,nil,slotTip(row).."\n"..T(row.margin and "roll.gauge" or "roll.gaugeScore"))
  end
  for j,one in ipairs(verdict.rows) do
   local y=280+(j-1)*29
   if one.old and one.old.id then
    F.slot(ui,X+8,y+2,24,{id=one.old.id,icon=(db.items[one.old.id] or {}).icon})
   end
   local kind=V.answer(one)
   local amount=V.amount(one)
   F.text(ui,X+44,y,92,28,M.slotNames[one.slot],one==row and F.ink or F.dim,13)
   local text=amount and amount:match("^(%S+)")..(one.margin and within(one.margin) or "").." "..(amount:match("(%S+)$") or "") or V.label(one)
   F.text(ui,X+136,y,WIDE-140,28,text,F.tone[kind],13,"RIGHT")
   local area=ui.hit(X,y,WIDE,28,nil,slotTip(one),one.old and one.old.id)
   if one.old and one.old.id then area.inventory=one.slot end
  end
  if #verdict.rows==1 and row.delta and row.base then
   F.text(ui,X,309,WIDE,28,T("roll.change",comma(string.format("%.1f",row.base)),row.unit or S.unit,comma(string.format("%.1f",row.value or row.base+row.delta))),F.dim,13,"CENTER")
  end
 end
 -- What the player can do from here
 local r=item.result
 local limits=#verdict.warnings>0
 local improving=r and r.best and S.auto and S.auto.improving(item.key)
 local refine=r and r.best and r.n==60 and not r.preview and not S.busy and not improving
 F.text(ui,X+8,footer,112,30,T(limits and "roll.limits" or "roll.where"),limits and F.tone.same or F.dim,12)
 ui.hit(X+4,footer,114,30,nil,limits and table.concat(verdict.warnings,"\n") or row.facts and T("roll.tip") or T(S.ep and "roll.aboutScore" or "roll.about"))
 if improving then F.text(ui,X+116,footer,110,30,T("quest.refining"),F.gold,12,"CENTER") end
 if refine then
  local n=math.max(200,math.min(500,DeltaSimDB.iterations))
  F.button(ui,X+124,footer+1,96,28,T("roll.refine"),function() L.calculate(item,n) end,nil,T("roll.refineTip",n))
 end
 F.button(ui,W-X-128,footer+1,122,28,T("roll.detail"),function() L.open(2,nil,item) end,"red",T("roll.detailTip"))
end
function S.rollLayout(roll) return S.compose(function(ui) view(ui,roll) end) end
