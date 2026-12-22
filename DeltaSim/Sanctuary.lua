-- The main window. Presentation only: navigation, equipment and comparisons belong to Essential.lua.
local S,db,M=DeltaSim,DeltaSimCatalog,DeltaSimProfiles
local F,V,T=S.forge,S.verdict,S.text
local fmt=string.format
local gold,ink,dim,tone=F.gold,F.ink,F.dim,F.tone
local OX,OY=F.main.x,F.main.y
local function comma(text) return (text:gsub("%.",",")) end
local function plain(text) return (text:gsub("|cff%x%x%x%x%x%x",""):gsub("|r","")) end
local function whole(n) return (tostring(math.floor(n+.5)):reverse():gsub("(%d%d%d)","%1 "):reverse():gsub("^ ","")) end
-- The client knows the localized name once the item is cached. The catalog is in English.
local function clientName(id)
 if not id or not C_Item or not C_Item.GetItemNameByID then return end
 local ok,text=pcall(C_Item.GetItemNameByID,id)
 if ok and type(text)=="string" and not (issecretvalue and issecretvalue(text)) and text~="" then return text end
end
local function name(v) return v and (v.name or clientName(v.id) or (db.items[v.id] or {}).name) or T("roll.empty") end
local function quality(ui,v) return ui.qcolor[v.quality or (db.items[v.id] or {}).q] or dim end
local function within(margin) return comma(fmt("± %.1f",math.max(.1,margin))) end
-- "+40,2" and "DPS", or the first difference below level 60.
local function amount(r)
 if r.delta and r.unit then
  local text=V.amount(r)
  local number,unit=text:match("^(%S+)%s*(.*)$")
  return number,unit
 end
end
local function rowTip(r)
 local lines={M.slotNames[r.slot] or ""}
 if r.view then
  lines[2]=r.view.label
  if r.view.reading and r.view.reading~=r.view.label then lines[#lines+1]=r.view.reading end
  for _,cell in ipairs(r.view.cells) do lines[#lines+1]=cell.tip end
 else
  local number,unit=amount(r)
  lines[2]=V.label(r)..(number and "    "..number.." "..unit or "")
  if r.margin and number then lines[#lines+1]=within(r.margin).." à 95 %" end
 end
 if r.enchant then lines[#lines+1]=r.enchant end
 for _,list in ipairs({r.sets or {},not r.view and r.reasons or (r.view and #r.view.cells==0 and r.reasons) or {},r.warnings or {}}) do
  for _,v in ipairs(list) do lines[#lines+1]=v end
 end
 return table.concat(lines,"\n")
end
local function hover(ui,v,x,y,w,h,fn,tip)
 local extra=tip or v.tip or ""
 local area=ui.hit(x,y,w,h,fn,name(v)..(extra~="" and "\n"..extra or ""),v.id,v.slot)
 area.link=v.link;area.inventory=v.inventory;area.previewLink=v.previewLink;area.nativeTip=extra
 return area
end
-- An item with its enchant, and a teal stud when it only is on the simulated sheet.
local function slot(ui,v,x,y,size,better)
 if v.id then F.slot(ui,x,y,size,v,quality(ui,v))
 else
  F.piece(ui,"skin6","rim",x-10*size/46,y-10*size/46,size/46)
  F.text(ui,x,y,size,size,"+",dim,size*.42,"CENTER")
 end
 local e=v.enchantInfo
 if e and size>=44 then
  ui.add("badge",x+size-17,y+size-17,17,17,{color="1A1009"})
  local badge=ui.icon(x+size-16,y+size-16,15,{icon=e.icon},e.apply)
  badge.product=e.product;badge.k="mini"
 end
 if v.changed then F.piece(ui,"skin7","stud_teal",x-9,y-9,.85) end
 if better then F.gem(ui,"up",x+size-6,y+4,24) end
end
local function header(ui,v)
 F.great(ui,"DeltaSim")
 ui.hit(OX+4,OY+4,60,60,nil,T("display.version",S.auto.build))
 for i,key in ipairs({"character","items","path"}) do
  local x=OX+116+(i-1)*184
  F.button(ui,x,OY+44,174,42,T("nav."..key),function() v.navigate(i) end,v.page==i and "red" or "dark",T("nav."..key),16)
 end
 local x=F.main.right-138
 F.button(ui,x,OY+48,34,34,"",function() v.navigate(4) end,v.page==4 and "red" or "dark",T("nav.settings"))
 F.piece(ui,"skin7","cog",x+3,OY+51,1)
 F.button(ui,x+44,OY+48,34,34,"×",function() S.frame:Hide() end,"red",T("set.close"))
end

-- ---- my character
local order={1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18}
local function character(ui,v)
 local X,Y=OX+34,OY+104
 F.picture(ui,X,Y,430,572,"forge_hall")
 F.text(ui,X+65,Y+12,300,34,S.shorten(v.name,18),gold,23,"CENTER")
 F.text(ui,X+65,Y+44,300,22,fmt("%s, niveau %d",v.class,v.level),ink,14,"CENTER")
 ui.add("model",X+72,Y+146,286,356,{gear=v.gear,asset="forge_hero"})
 for i,s in ipairs(order) do
  local x=i>14 and X+119+(i-15)*73 or i<8 and X+18 or X+366
  local y=i>14 and Y+508 or Y+72+(i-1)%7*61
  local id=v.gear[s]
  local data=v.slots and v.slots[s]
  if not data then
   local worn=id and S.live and id==S.live.gear[s]
   data={id=id,inventory=worn and s or nil,changed=not worn and id~=nil,slot=not worn and id and s or nil}
  end
  slot(ui,data,x,y,46,v.better and v.better[s])
  local tip=data.tip or M.slotNames[s]
  if data.enchantInfo then tip=tip.."\n"..data.enchantInfo.name end
  hover(ui,data,x-3,y-3,52,52,data.open,tip)
 end
 if v.reset then F.button(ui,X+112,Y+74,206,28,T("home.restore"),v.reset,"dark",T("home.restoreTip"),12) end
end
local function card(ui,pick,x,y)
 local r=pick.focus
 local face=V.answer(r)
 F.panel(ui,x,y,558,98)
 slot(ui,pick,x+20,y+19,60)
 F.text(ui,x+98,y+9,300,28,S.shorten(name(pick),28),quality(ui,pick),17)
 local old=r.old and r.old.id and name(r.old)
 F.text(ui,x+98,y+36,320,20,S.shorten(old and T("home.instead",M.slotNames[r.slot],old) or T("home.free",M.slotNames[r.slot]),44),dim,13)
 local number,unit=amount(r)
 if number then
  F.gauge(ui,x+104,y+68,292,11,face,r.delta,r.margin,V.span(r))
  F.text(ui,x+400,y+8,112,36,number,tone[face],27,"RIGHT")
  F.text(ui,x+400,y+43,112,18,unit,dim,12,"RIGHT")
  F.text(ui,x+400,y+64,112,20,V.label(r),tone[face],12,"RIGHT")
 elseif r.view then
  for j=1,math.min(3,#r.view.cells) do
   local cell=r.view.cells[j]
   local more=j==3 and #r.view.cells>3
   F.text(ui,x+98+(j-1)*134,y+62,130,24,more and T("view.more",#r.view.cells-2) or cell.text,more and dim or cell.tone=="gain" and tone.up or cell.tone=="loss" and tone.down or ink,13)
  end
  F.gem(ui,face,x+494,y+34,36)
  F.text(ui,x+392,y+62,120,24,#r.view.cells<3 and r.view.label or "",tone[face],12,"RIGHT")
 else
  F.gem(ui,face,x+494,y+34,36)
  F.text(ui,x+98,y+62,380,24,V.label(r),tone[face],14)
 end
 F.piece(ui,"skin5","chevron",x+522,y+35,1)
 hover(ui,pick,x,y,558,98,pick.open,rowTip(r)).slot=r.slot
end
-- One sentence, one stone. It never announces a gain that is still open.
local function summary(v)
 local gains,close=v.gains or {},v.close or {}
 local rest=v.rest or {wait=0,unknown=0,total=0}
 if v.missing then return "none",T("home.missing"),v.missing end
 if #gains>0 then return "up",T(#gains>1 and "home.gains" or "home.gain",#gains),rest.wait>0 and T(rest.wait>1 and "home.lefts" or "home.left",rest.wait) or T("home.click") end
 -- Switched off, the bags are not even listed before the player opens them.
 if not DeltaSimDB.lootAuto and #close==0 and (rest.wait>0 or #S.loot.bags==0) then return "none",T("home.manual"),T("home.manualText"),"pick" end
 if (rest.wait>0 or not S.loot.scanned) and DeltaSimDB.lootAuto then
  return "none",T("home.busy"),T(rest.wait==0 and "home.open" or rest.wait>1 and "home.lefts" or "home.left",rest.wait),"wait"
 end
 if #close>0 then
  -- One sentence for one reason. Several reasons share a broader one.
  local kinds,key={}
  for _,e in ipairs(close) do
   local r=e.verdict
   key=r.method=="facts" and (r.open=="mixed" and "home.mixed" or "home.check") or r.partial and "home.check" or "home.close"
   kinds[key]=true
  end
  local first=next(kinds)
  if next(kinds,first) then return "same",T("home.look",#close),T("home.lookText") end
  return "same",T(key..(#close>1 and "s" or ""),#close),T(key.."Text")
 end
 if #S.loot.bags==0 then return "none",T("home.empty"),T("home.emptyText"),"search" end
 if rest.unknown>0 then return "none",T("home.unknown"),T(rest.unknown>1 and "home.unknownTexts" or "home.unknownText",rest.unknown),"pick" end
 return "same",T("home.best"),T("home.bestText"),"search"
end
local function home(ui,v)
 character(ui,v)
 local X=OX+488
 local face,title,text,way=summary(v)
 F.gem(ui,face,X+40,OY+148,84)
 F.text(ui,X+98,OY+112,460,38,title,gold,#title>38 and 19 or 23)
 F.text(ui,X+98,OY+152,460,22,S.shorten(text,64),dim,14)
 local shown={}
 for _,list in ipairs({v.gains or {},v.close or {}}) do for _,e in ipairs(list) do if #shown<3 then shown[#shown+1]=e end end end
 if #shown==0 and v.selected and v.selected.focus then shown[1]=v.selected end
 for k,pick in ipairs(shown) do card(ui,pick,X,OY+208+(k-1)*110) end
 if #shown==0 then
  -- Nothing to show yet: what happens now, or where to go next.
  F.panel(ui,X,OY+208,558,98)
  if way=="wait" then
   F.timer(ui,X+36,OY+246,486,12,v.rest.total>0 and 1-v.rest.wait/v.rest.total or 0)
   F.text(ui,X+30,OY+270,498,24,T("home.wait"),dim,13,"CENTER")
  elseif v.missing then
   F.button(ui,X+124,OY+235,310,42,S.shorten(v.action.label,30),v.action.run,"red",v.action.tip,16)
  else
   local key=way=="pick" and "home.pick" or "home.search"
   F.text(ui,X+28,OY+223,340,32,T(key),ink,18)
   F.text(ui,X+28,OY+257,340,24,T(key.."Text"),dim,13)
   F.button(ui,X+376,OY+236,158,42,T(key.."Run"),function() v.navigate(way=="pick" and 2 or 3) end,"red",T(key.."Text"),15)
  end
 end
 local count=#(v.gains or {})
 if count>3 then F.text(ui,X+30,OY+538,498,24,T("home.also",count-3),dim,13,"CENTER") else F.rule(ui,X+10,OY+552,538) end
 -- What the worn equipment is worth, and for which fight
 F.panel(ui,X,OY+584,558,92)
 local L=X+22
 F.text(ui,L,OY+591,250,20,v.title or T(v.reset and "home.sheet" or "home.worn"),dim,13)
 if v.busy then
  F.text(ui,L,OY+612,230,26,T("home.running"),gold,16).progress=true
  F.timer(ui,L+4,OY+648,138,9,S.progress or 0,true)
  F.button(ui,L+154,OY+638,90,28,T("home.stop"),v.action and v.action.run,"dark",v.action and v.action.tip,12)
 elseif v.value then
  F.text(ui,L,OY+610,240,36,(v.unit=="EP" and comma(fmt("%.1f",v.value)) or whole(v.value)).." "..v.unit,gold,25)
  F.text(ui,L,OY+648,242,20,S.shorten(v.subtitle or "",36),dim,12)
 elseif v.headline then
  F.text(ui,L,OY+611,250,34,v.headline,gold,#v.headline>24 and 14 or 17)
  F.text(ui,L,OY+648,270,20,S.shorten(v.subtitle or "",38),dim,12)
 else
  F.text(ui,L,OY+611,v.contexts and 240 or 510,22,S.shorten(v.subtitle or "",v.contexts and 32 or 68),ink,13)
  if v.action and v.action.run and not (v.missing and #shown==0) then F.button(ui,L,OY+638,196,28,S.shorten(v.action.label,26),v.action.run,"red",v.action.tip,12) end
 end
 if v.busy or v.value or v.headline then ui.hit(X+8,OY+588,v.busy and 156 or 252,48,nil,v.summaryTip or v.subtitle) end
 local R=X+536
 if v.contexts then
  local n=#v.contexts
  local w=n>3 and 62 or 78
  F.text(ui,R-250,OY+591,250,20,T("home.play"),dim,13,"RIGHT")
  for k,c in ipairs(v.contexts) do
   F.button(ui,R-(n-k+1)*(w+6)+6,OY+622,w,36,c.label,c.run,c.on and "gold" or "dark",c.tip,n>3 and 12 or 14)
  end
 else
  if not v.missing then F.text(ui,R-250,OY+591,250,40,S.shorten(v.context or "",60),dim,13,"RIGHT",2) end
  if v.action and v.action.run and (v.value or v.headline) then F.button(ui,R-206,OY+638,206,28,S.shorten(v.action.label,26),v.action.run,"red",v.action.tip,12) end
 end
end

-- ---- my items and where to progress
local groups={up="items.better",same="items.open",none="items.wait",down="items.worse"}
local function group(e)
 local r=e.focus
 if not r then return "none","items.none" end
 local face=V.answer(r)
 if r.cause=="level_item" then return "none","items.later" end
 if face=="same" and (r.direction=="equal" or r.open=="aside") then return "same","items.same" end
 if face=="none" and r.status~="pending" and r.status~="stopped" then return "none","items.none" end
 return face,groups[face]
end
local function short(r)
 local number=amount(r)
 if number then return number end
 if r.view then local cell=r.view.cells[1];return cell and cell.text or "" end
 return ""
end
local LEFT,WIDE,LINE=OX+34,400,54
local function list(ui,v,top,limit)
 local entries=v.items or {}
 local start=math.max(1,math.min(v.first or 1,#entries-5))
 if #entries==0 then
  local empty=v.empty or T("items.empty")
  F.panel(ui,LEFT,top,WIDE,70)
  F.text(ui,LEFT+18,top+8,WIDE-36,54,empty,dim,14,"CENTER",3)
  ui.hit(LEFT,top,WIDE,70,nil,empty)
  return
 end
 local y,last=top,nil
 for j=0,5 do
  local e=entries[start+j]
  if not e then break end
  local face,key=group(e)
  if v.page==2 and key~=last then
   F.gem(ui,face,LEFT+14,y+14,26)
   F.text(ui,LEFT+36,y,WIDE-40,28,T(key),tone[face],15)
   y=y+31;last=key
  end
  if y+LINE-6>limit then break end
  local on=v.selected==e
  local r=e.focus
  F.panel(ui,LEFT,y,WIDE,LINE-6,on and "FFE2C4" or nil,on)
  slot(ui,e,LEFT+9,y+5,38)
  local value=r and short(r) or ""
  local long=#value>7
  F.text(ui,LEFT+62,y+(r and 3 or 10),long and 208 or 262,24,S.shorten(name(e),long and 21 or 28),quality(ui,e),14)
  F.text(ui,LEFT+62,y+25,208,18,S.shorten(r and e.rows and #e.rows>1 and M.slotNames[r.slot] or e.caption or "",26),dim,12)
  F.text(ui,LEFT+(long and 272 or 322),y,long and 118 or 68,LINE-6,S.shorten(value,17),tone[face],long and 12 or 17,"RIGHT")
  hover(ui,e,LEFT,y,WIDE,LINE-6,e.open,r and rowTip(r) or e.tip).slot=r and r.slot or e.slot
  y=y+LINE
 end
 if #entries>6 and v.scroll then
  S.wheel=function(step) v.scroll(-step) end
  local x,h=LEFT+WIDE+7,limit-top
  ui.add("fill",x,top,4,h,{color="160D07"})
  ui.add("fill",x,top+math.floor((start-1)*h/#entries),4,math.max(12,math.floor(6*h/#entries)),{color="C9953F"})
 end
end
local PX,PY,PW,PH=OX+458,OY+104,588,572
-- Up to three lines beside the picture, whatever the length of the name.
local function beside(ui,x,y,w,label,text,color)
 local long=#text>26
 F.text(ui,x,y+(long and 0 or 8),w,18,label,dim,13)
 F.text(ui,x,y+(long and 17 or 25),w,long and 48 or 34,S.shorten(text,54),color,long and 13 or 14,nil,long and 3 or 2)
end
-- The piece worn and the piece that would replace it, face to face.
local function facing(ui,pick,r,y)
 local old=r.old or {}
 slot(ui,old,PX+34,y,62)
 beside(ui,PX+110,y,138,T("items.wear"),old.id and name(old) or T("items.nothing"),old.id and quality(ui,old) or dim)
 local area=hover(ui,old,PX+28,y-4,218,70,nil,M.slotNames[r.slot])
 if old.id then area.inventory=r.slot end
 F.piece(ui,"skin5","arrow",PX+252,y+12,.9)
 slot(ui,pick,PX+330,y,62)
 beside(ui,PX+406,y,166,T("items.would"),name(pick),quality(ui,pick))
 hover(ui,pick,PX+324,y-4,250,70,nil,rowTip(r)).slot=r.slot
end
local function action(ui,v,y)
 local a=v.action
 local w=v.numbers and 326 or 526
 if a then F.button(ui,PX+31,y,w,46,S.shorten(a.label,v.numbers and 32 or 48),a.run,a.run and "red" or "dark",a.tip or a.label,16) end
 if v.numbers then F.button(ui,PX+369,y,188,46,T("items.numbers"),v.numbers,"dark",T("items.numbersTip"),15) end
end
local function cells(ui,r,y,rows)
 local all=r.view.cells
 local room=rows*2
 for j=1,math.min(room,#all) do
  local cell,more=all[j],j==room and #all>room
  F.text(ui,PX+36+(j-1)%2*266,y+math.floor((j-1)/2)*30,258,28,more and T("view.more",#all-room+1) or cell.text,more and dim or cell.tone=="gain" and tone.up or cell.tone=="loss" and tone.down or ink,16)
 end
 if #all==0 then F.text(ui,PX+36,y,516,28,S.shorten(r.view.note or T("fact.none"),66),dim,14) end
end
local function answer(ui,r,y)
 local face,word=V.answer(r)
 F.gem(ui,face,PX+82,y+58,98)
 local number,unit=amount(r)
 local small=face=="none"
 F.text(ui,PX+150,y+18,number and 262 or 410,46,word,tone[face],small and 24 or 33)
 local second
 if r.view then second=r.view.label~=word and r.view.label or r.view.reading
 else
  second=V.label(r)
  if r.percent and r.unit=="DPS" and (face=="up" or face=="down") then
   local p=math.abs(r.percent)
   second=second..",  "..T(face=="up" and "items.more" or "items.less",comma(fmt(p<9.95 and "%.1f" or "%.0f",p)))
  end
 end
 F.text(ui,PX+152,y+68,number and 330 or 410,24,S.shorten(second or "",number and 46 or 60),ink,14)
 if number then
  F.text(ui,PX+408,y+12,150,54,number,tone[face],38,"RIGHT")
  F.text(ui,PX+488,y+68,70,24,unit,dim,14,"RIGHT")
 end
 ui.hit(PX+20,y,PW-40,112,nil,rowTip(r))
 return face
end
local function comparison(ui,v,pick)
 local r=pick.focus
 F.panel(ui,PX,PY,PW,PH,"BCA998")
 if not r then
  F.text(ui,PX+40,PY+60,PW-80,60,pick.tip or v.empty or "",ink,16,"CENTER",3)
  return action(ui,v,PY+504)
 end
 local face=answer(ui,r,PY+8)
 if r.view then
  cells(ui,r,PY+134,3)
  if r.view.note and #r.view.cells>0 then F.text(ui,PX+36,PY+226,516,20,S.shorten(r.view.note,74),tone.same,12) end
 elseif r.delta then
  local y=PY+150
  F.text(ui,PX+32,y-20,160,18,T("items.low"),dim,12);F.text(ui,PX+214,y-20,160,18,T("items.zero"),dim,12,"CENTER");F.text(ui,PX+396,y-20,160,18,T("items.high"),dim,12,"RIGHT")
  F.gauge(ui,PX+36,y+8,516,16,face,r.delta,r.margin,V.span(r))
  local low,high=r.margin and r.delta-r.margin,r.margin and r.delta+r.margin
  F.text(ui,PX+32,y+36,524,22,low and comma(T("items.between",fmt("%+.0f",low),fmt("%+.0f",high)))..(r.samples and "   "..T("roll.samples",r.samples) or "") or T("roll.gaugeScore"),dim,12)
 end
 F.rule(ui,PX+26,PY+252,PW-52)
 facing(ui,pick,r,PY+276)
 -- The reasons, as the tooltips give them. Then what limits the answer.
 local y=PY+360
 local lines={}
 if not r.view then
  for _,text in ipairs(r.reasons or {}) do if #lines<2 then lines[#lines+1]={(text:gsub("(%d)%.(%d)","%1,%2")),ink} end end
 elseif r.enchant then lines[1]={r.enchant,dim} end
 if r.warnings and r.warnings[1] and not r.view then lines[#lines+1]={plain(r.warnings[1]),tone.same} end
 for k=1,math.min(3,#lines) do
  local text=lines[k][1]
  local bare=plain(text)
  F.text(ui,PX+36,y+(k-1)*22,520,22,#bare>72 and S.shorten(bare,72) or text,lines[k][2],13)
 end
 if #lines>0 then ui.hit(PX+30,y,528,66,nil,rowTip(r)) end
 -- The other hand, ring or trinket
 for _,other in ipairs(pick.rows or {}) do
  if other~=r then
   local kind,word=V.answer(other)
   F.panel(ui,PX+30,PY+434,PW-60,50)
   F.gem(ui,kind,PX+54,PY+459,28)
   F.text(ui,PX+76,PY+436,250,24,T("items.also").."   ·   "..M.slotNames[other.slot],ink,14)
   F.text(ui,PX+76,PY+458,290,20,S.shorten(other.old and other.old.id and T("roll.instead",name(other.old)) or T("items.nothing"),40),dim,12)
   local number,unit=amount(other)
   F.text(ui,PX+360,PY+434,182,50,number and number.." "..unit or word,tone[kind],number and 17 or 14,"RIGHT")
   hover(ui,other.old or {},PX+30,PY+434,PW-60,50,other.choose,rowTip(other)).slot=other.slot
   break
  end
 end
 action(ui,v,PY+504)
end
local function items(ui,v)
 for i=1,3 do
  local label=T("items.source"..i)
  F.button(ui,LEFT+(i-1)*136,OY+106,128,38,label,function() v.setSource(i) end,v.source==i and "gold" or "dark",label,15)
 end
 list(ui,v,OY+158,OY+680)
 if v.selected then comparison(ui,v,v.selected)
 else
  F.panel(ui,PX,PY,PW,PH,"BCA998")
  F.gem(ui,"none",PX+PW/2,PY+190,98)
  F.text(ui,PX+60,PY+260,PW-120,56,v.empty or T("items.empty"),ink,17,"CENTER",2)
  action(ui,v,PY+504)
 end
end
local function path(ui,v)
 F.text(ui,LEFT+4,OY+104,WIDE,38,T("path.title"),gold,22)
 list(ui,v,OY+158,OY+680)
 local pick=v.selected
 F.panel(ui,PX,PY,PW,PH,"BCA998")
 if not pick then
  F.gem(ui,"none",PX+PW/2,PY+190,98)
  F.text(ui,PX+60,PY+260,PW-120,56,v.empty or T("items.empty"),ink,17,"CENTER",2)
  if v.search then F.timer(ui,PX+150,PY+330,PW-300,12,v.search) end
  return action(ui,v,PY+504)
 end
 local r=pick.focus
 if r then
  answer(ui,r,PY+8)
  if r.view then cells(ui,r,PY+130,2) elseif r.delta then F.gauge(ui,PX+36,PY+146,516,14,(V.answer(r)),r.delta,r.margin,V.span(r)) end
  facing(ui,pick,r,PY+206)
 end
 local src=pick.location
 if src then
  F.rule(ui,PX+26,PY+296,PW-52)
  F.text(ui,PX+34,PY+314,400,30,T("path.where"),gold,18)
  local x,y=PX+38,PY+352
  if src.zoneId and src.zoneId~=0 and S.journal and S.journal.scene then S.journal.scene(ui,src.zoneId,x,y,118)
  else ui.art("vista"..(src.art or 0),x,y,118,118) end
  F.nine(ui,"skin4","panel_hot",x-4,y-4,126,126,{28,28},1)
  F.text(ui,x+142,y+10,370,34,S.shorten(src.zone or "",34),ink,19)
  F.text(ui,x+142,y+46,370,26,S.shorten(src.boss or "",44),gold,15)
  F.text(ui,x+142,y+76,370,40,src.note or pick.infoText or "",dim,13,nil,2)
  ui.hit(PX+30,y-4,PW-60,126,src.open,src.tip or src.zone)
 end
 action(ui,v,PY+504)
end

-- ---- settings: a question, then a few answers in plain words
local function settings(ui,v)
 local set=v.settings
 for i,label in ipairs(set.names) do
  local y=OY+112+(i-1)*62
  F.panel(ui,LEFT+2,y,246,52,i==set.index and "FFE2C4" or nil,i==set.index)
  F.text(ui,LEFT+12,y,226,52,label,i==set.index and gold or ink,17,"CENTER")
  ui.hit(LEFT+2,y,246,52,function() set.pick(i) end,label)
 end
 local X,W=OX+318,728
 F.text(ui,X,OY+104,W,38,set.title,gold,24)
 F.text(ui,X,OY+144,W,24,set.about,dim,14)
 for k,row in ipairs(set.rows) do
  local y=OY+188+(k-1)*100
  F.panel(ui,X,y,W,88)
  local n=row.options and #row.options or 0
  local width=n>3 and 78 or n==1 and 168 or 104
  local room=row.kind=="switch" and 100 or n*(width+6)+24
  F.text(ui,X+28,y+13,W-room-44,30,row.title,ink,17)
  F.text(ui,X+28,y+43,W-room-44,34,row.text,dim,13,nil,2)
  if row.kind=="switch" then
   F.switch(ui,X+W-92,y+25,row.on,row.run,row.title)
  end
  for j,q in ipairs(row.options or {}) do
   F.button(ui,X+W-18-(n-j+1)*(width+6),y+24,width,40,q.label,q.run,q.on and "gold" or "dark",q.tip or row.title,n>3 and 13 or 14)
  end
 end
end
local function footer(ui,v)
 local hint=v.hint or ""
 if v.page==4 and not S.message then hint=hint.."   ·   "..T("display.version",S.auto.build) end
 F.text(ui,OX+130,F.main.bottom-42,F.main.right-OX-260,24,S.shorten(hint,96),dim,13,"CENTER")
 ui.hit(OX+130,F.main.bottom-42,F.main.right-OX-260,24,nil,hint)
end
function S.essentialView(ui,v)
 header(ui,v)
 if v.page==1 then home(ui,v) elseif v.page==2 then items(ui,v) elseif v.page==3 then path(ui,v) else settings(ui,v) end
 footer(ui,v)
end
