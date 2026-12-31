-- What the tooltips say, under a piece of the bags as under a piece of a window: an answer, its bar, then what changes.
-- A block is composed whole before it is written. Its lines are measured first: the numbers end at the same place, and the
-- columns stand under one another from the first line to the last.
local S,M=DeltaSim,DeltaSimProfiles
local V,T,comma=S.verdict,S.text,S.comma
local slots=M.slotNames
-- LEAST is the width of a short answer. A line longer than MOST goes on under itself. A tooltip that something else made wider
-- gets a bar as wide as itself, up to FULL.
local LEAST,MOST,FULL,GAP=212,290,600,14
local function ink(text,color) return "|cff"..color..text.."|r" end
-- The mark of DeltaSim, at the start of the first line.
V.sign="|TInterface\\AddOns\\DeltaSim\\Art\\mark.tga:13:13:0:0:64:64:0:64:0:64:169:143:85|t"
-- The pages leave wide gaps around their points. A tooltip is narrower.
local function tight(text) return (text:gsub("%s%s+·%s%s+"," · "):gsub("%s%s+%("," (")) end
-- A piece of Art\native.tga inside a line of text. |T takes a height, a width, a place in the file
-- in pixels and a tint, no opacity. from and to cut the piece in its width.
local SIDE=1024
local function piece(name,w,h,tint,from,to)
 if w<1 then return "" end
 local p=DeltaSimNative[name]
 local x,wide=p[1]*SIDE,(p[2]-p[1])*SIDE
 local r,g,b=255,255,255
 if tint then r,g,b=tint[1],tint[2],tint[3] end
 return string.format("|TInterface\\AddOns\\DeltaSim\\Art\\native.tga:%d:%d:0:0:%d:%d:%d:%d:%d:%d:%d:%d:%d|t",h,w,SIDE,SIDE,
  x+wide*(from or 0)+.5,x+wide*(to or 1)+.5,p[3]*SIDE+.5,p[4]*SIDE+.5,r,g,b)
end
local lit={up="3FD14A",down="E5503C",same="F0A93A",none="8C857A"}
-- The gauge of Native.lua, as text: zero in the middle, the lit part goes to the result, the dim part
-- shows its margin. Its pieces stand side by side, since a line of text cannot lay one over another.
-- v is nil while the fights are running.
function V.gauge(v,width)
 local half=math.floor((width-9)/2)
 local delta,low,high,full=0,0,0,1
 if v then delta,low,high,full=V.scale(v) end
 local bright,pale={},{}
 for i=1,3 do
  bright[i]=tonumber(lit[v and V.tone(v) or "none"]:sub(i*2-1,i*2),16)
  pale[i]=bright[i]*.38+7
 end
 local function reach(x) return math.floor(math.min(1,math.max(0,x)/full)*half+.5) end
 local function side(way)
  local a=reach(way*delta)
  -- A sure answer is always seen, however small.
  if v and a<2 and way*delta>0 and V.tone(v)~="same" then a=2 end
  local b=math.max(a,reach(way>0 and high or -low))
  return piece("bar",half-b,10,nil,.3,.7),piece("gloss",b-a,10,pale),piece("gloss",a,10,bright)
 end
 local rest,dim,light=side(-1)
 local text=piece("bar",3,10,nil,0,.14)..rest..dim..light..piece("tick",3,16,nil,.36,.64)
 rest,dim,light=side(1)
 return text..light..dim..rest..piece("bar",3,10,nil,.86,1)
end
-- Width of a text on a line of a tooltip, nil when the client cannot tell.
local ruler
local function measure(text)
 if ruler==nil then
  local ok,line=pcall(function()
   local f=CreateFrame("Frame",nil,UIParent);f:Hide()
   return f:CreateFontString(nil,"ARTWORK","GameTooltipText")
  end)
  ruler=ok and line and line.GetStringWidth and line or false
 end
 if not ruler then return end
 ruler:SetText(text)
 local w=ruler:GetStringWidth()
 if type(w)=="number" and not (issecretvalue and issecretvalue(w)) and w>0 then return w end
end
-- The client writes the lines of a tooltip close together. Empty pieces as high as TALL hold those of DeltaSim apart.
local TALL=14
local function space(n) return n<1 and "" or "|TInterface\\Common\\spacer:"..TALL..":"..math.floor(n).."|t" end

-- ---- a page of lines, whose width is known only once they are all there
local Page={}
Page.__index=Page
-- plain is the chat: words only. room is what the tooltip leaves, when it is already wider than its text needs.
local function page(plain,room) return setmetatable({plain=plain,room=room,united=S.shares.terse},Page) end
local function put(self,line) self[#self+1]=line;return line end
function Page:rule() if not self.plain then put(self,{rule=true}) end end
-- Words on the left, a number that ends where the bar ends.
function Page:pair(left,right) put(self,{left=left,right=right}) end
function Page:gauge(v) if not self.plain then put(self,{gauge=true,value=v}) end end
-- A sentence. It goes on under itself rather than widen the tooltip.
local softer={["00ff00"]="45E650",ff3333="FF6A55",ff6666="FF6A55"}
function Page:say(text,color)
 local own,rest=text:match("^|cff(%x%x%x%x%x%x)(.-)|r$")
 if own and not rest:find("|",1,true) then color,text=softer[own:lower()] or own,rest end
 put(self,{text=tight(text),color=color})
end
-- The first value of a statistic says its unit (Shares.lua).
local function unit(self,cells)
 for j=1,self.united and 0 or #cells do
  local text,n=cells[j]:gsub("(%([%+%-][%d.,]+)%)","%1 DPS)",1)
  if n>0 then cells[j],self.united=text,true;return end
 end
end
-- Short facts, two on a line, one under the other. label names what they are about, in a column of its own.
function Page:grid(cells,label) unit(self,cells);if cells[1] then put(self,{cells=cells,label=label}) end end
-- What is won on the left, what is lost on the right. One side alone takes both columns, and the greys come after. So does the longer
-- one when facing the other would leave most of a column empty: a tall tooltip hides the game.
function Page:facing(won,lost,rest)
 unit(self,won);unit(self,lost)
 local tall=math.max(#won,#lost)-math.ceil(#won/2)-math.ceil(#lost/2)>1
 if won[1] and lost[1] and tall and not self.plain then
  self:grid(won);self:grid(lost)
 elseif won[1] and lost[1] and not self.plain then
  local rows,cells={},{}
  for j=1,math.max(#won,#lost) do rows[j]={won[j] or "",lost[j]} end
  for _,list in ipairs({won,lost}) do for _,one in ipairs(list) do cells[#cells+1]=one end end
  put(self,{cells=cells,rows=rows,faced=true})
 else
  for _,one in ipairs(lost) do won[#won+1]=one end
  self:grid(won)
 end
 self:grid(rest)
end
-- A sentence cut at its spaces, no line wider than width. "10 s" stays whole.
local function fold(text,width)
 local out,line={},nil
 for word in text:gsub("(%d) ([%a%%]%a?%a?)%f[^%w%%]","%1\194\160%2"):gmatch("[^ ]+") do
  local trial=line and line.." "..word or word
  if line and (measure(trial) or 0)>width then out[#out+1]=line;line=word else line=trial end
 end
 out[#out+1]=line
 return out
end
local function colored(text,color) return color and ink(text,color) or text end
-- Without a measure, and in the chat, the facts follow one another as far as a line goes.
local function flow(out,line)
 local text,used=line.label and ink(line.label,S.native.ink) or "",line.label and #line.label or 0
 for _,cell in ipairs(line.cells) do
  local n=select(2,cell:gsub("|T.-|t",""):gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r",""):gsub("[%z\1-\127\194-\244]",""))
  if used>0 and used+3+n>46 then out[#out+1]=text;text,used="",0 end
  text=text..(used>0 and "   " or "")..cell
  used=used+n+(used>0 and 3 or 0)
 end
 if used>0 then out[#out+1]=text end
end
-- Where the second column starts: after the longest fact of the first one. A fact too long for its column has a line to itself: the
-- place of the second column is the one that leaves the fewest lines. Gives the width that all of them need.
function Page:columns(width,label)
 local all={}
 -- The two sides of what is won and lost keep their places.
 local first,last=0,0
 for _,line in ipairs(self) do
  if line.faced then
   for _,row in ipairs(line.rows) do
    row.wide=row[1]~="" and measure(row[1]) or 0
    first,last=math.max(first,row.wide+GAP),math.max(last,row[2] and measure(row[2]) or 0)
   end
  elseif line.cells then
   line.from=line.label and label or 0
   local list={line=line}
   for j,cell in ipairs(line.cells) do list[j]={cell,wide=measure(cell)};width=math.max(width,math.ceil(line.from+list[j].wide)) end
   all[#all+1]=list
  end
 end
 local best
 local most=math.max(width,MOST)
 for limit=most*.72,most*.3,-8 do
  local try={rows={},n=0,holes=0,second=0,last=0}
  for k,list in ipairs(all) do
   local rows,open={},nil
   for _,one in ipairs(list) do
    if open and one.wide<=most-limit then
     open[2]=one[1];try.second,try.last=math.max(try.second,list.line.from+open.wide+GAP),math.max(try.last,one.wide);open=nil
    else
     local row={one[1],wide=one.wide}
     rows[#rows+1]=row;open=list.line.from+one.wide+GAP<=limit and row or nil
    end
   end
   try.rows[k],try.n=rows,try.n+#rows
   -- Side by side from the first line: a line that is not full comes last.
   for j=1,#rows-1 do if not rows[j][2] then try.holes=try.holes+1 end end
  end
  if not best or try.n<best.n or try.n==best.n and (try.holes<best.holes or try.holes==best.holes and try.second+try.last<best.second+best.last) then best=try end
 end
 if not best and first==0 then return width,0 end
 for k,list in ipairs(all) do list.line.rows=best.rows[k] end
 if best then first,last=math.max(first,best.second),math.max(last,best.last) end
 width=math.max(width,math.ceil(first+last))
 return width,math.max(first,math.min(math.floor(width/2),width-last))
end
-- The lines, as the client takes them. at: the place of the line that was marked, see V.lines.
function Page:write()
 local out={}
 local known=not self.plain and measure("DeltaSim")~=nil
 local width=math.max(LEAST,math.min(FULL,self.room or 0))
 local label,second=0,0
 if known then
  for _,line in ipairs(self) do
   if line.left then width=math.max(width,math.ceil(measure(line.left)+(line.right and GAP+measure(line.right) or 0)))
   elseif line.text then width=math.max(width,math.min(MOST,math.ceil(measure(line.text))))
   elseif line.label then label=math.max(label,measure(line.label)+(line.label:sub(1,2)=="|T" and 4 or 12)) end
  end
  width,second=self:columns(width,label)
 end
 self.width=width
 for _,line in ipairs(self) do
  if self.mark==line then self.at=#out+1 end
  if line.rule then out[#out+1]=piece("gloss",width,1,{96,90,80})
  elseif line.gauge then out[#out+1]=V.gauge(line.value,width)
  elseif line.left then
   local gap=known and line.right and math.max(GAP,math.floor(width-measure(line.left)-measure(line.right)))
   out[#out+1]=line.right and line.left..(gap and space(gap) or "   ")..line.right or line.left..(known and measure(line.left)<width and space(1) or "")
  elseif line.text then
   for _,text in ipairs(known and measure(line.text)>width and fold(line.text,width) or {line.text}) do out[#out+1]=colored(text,line.color)..(known and measure(text)<width and space(1) or "") end
  elseif not known then flow(out,line)
  else
   for j,row in ipairs(line.rows) do
    local from=line.label and label or 0
    local text=line.label and (j==1 and (line.label:sub(1,2)=="|T" and line.label or ink(line.label,S.native.dim))..space(label-measure(line.label)) or space(label)) or ""
    out[#out+1]=text..row[1]..(row[2] and space(second-from-row.wide)..row[2] or from+row.wide<width and space(1) or "")
   end
  end
 end
 return out
end

-- ---- what is written about one slot
-- "+21 Agility": the number has the color of what it does, its name is white, and what it is worth is grey.
local function cell(text,color)
 local share=text:match(" %([%+%-][%d.,]+%)$")
 if share then text=text:sub(1,-#share-1);share=ink(share,S.native.dim) end
 local number,name=text:match("^([%+%-−]%s?[%d.,]+[%s\194\160]?%%?)%s+(.+)$")
 if number then return ink(number,color).." "..ink(name,S.native.ink)..(share or "") end
 return ink(text,color)..(share or "")
end
-- by: what each of them is worth (Shares.lua).
local function fact(one,expand,by)
 local F=S.native
 local text=tight(expand and S.facts.text(one,true) or S.facts.cell(one).text)
 if by and by[one] then text=text..S.insights.share(by[one]) end
 if one.key=="skill" and not one.mine and one.max-one.rank>=S.facts.BEHIND then return ink(T("fact.skillFull",one.name,one.rank,one.max),F.tone.same) end
 if one.neutral or not one.delta then return ink(text,F.dim) end
 return cell(text,one.delta>0 and F.tone.up or F.tone.down)
end
local hands={freeHand=true,spareHand=true,offHand=true,bothHands=true,mate=true}
-- What counts comes first. The greys, the type and the speed of a weapon wait for who asks for the details, unless there is
-- nothing else to say.
local function telling(v,said,expand,plain)
 local first,after={},{}
 for _,one in ipairs(v.facts) do
  -- Under the answer that says it, unless it comes from several places.
  if one==said and not (expand and one.parts) then
  -- A skill that he has not raised yet, and what it costs him at first: told, not counted.
  elseif not one.neutral and one.delta or hands[one.key] or expand and (one.key=="skill" or one.key=="unskilled") and one.rank<one.max then first[#first+1]=one
  -- The client writes the type of a weapon: only when it is what stays open. A full skill is no news.
  elseif not expand or (one.key~="weaponType" or v.open=="type") and not (one.key=="skill" and one.rank>=one.max) then after[#after+1]=one end
 end
 -- With Shift the client puts the worn piece beside: its type, its speed and what this role leaves aside are there.
 if plain or v.open=="type" or #first==0 and not said then for _,one in ipairs(after) do first[#first+1]=one end end
 return first
end
-- A picture of the game on a line of text, without the edge that it carries.
local function picture(file,size)
 if type(file)=="string" and not file:find("\\",1,true) then file="Interface\\Icons\\"..file end
 return "|T"..file..":"..size..":"..size..":0:0:64:64:5:59:5:59|t "
end
-- The differences of the statistics. A trade-off tells its sides apart: what helps to kill, then what helps to hold. A clear
-- answer needs none: they are for who has to choose, or asks for the details. said: already beside the answer.
local function facts(p,v,said,expand)
 local emblems=S.emblem.sides
 local kept={}
 local parts=(expand or v.open=="mixed") and S.path.parted(v)
 local by=expand and not p.plain and S.shares.of(v) or nil
 -- What pulls each way, side by side: that table is whole.
 for n,one in ipairs(telling(v,not parts and said,expand,expand and p.plain)) do kept[n],kept[one]=one,true end
 for _,group in ipairs(parts or {{facts=kept}}) do
  local cells={}
  local won,lost={},{}
  for _,one in ipairs(group.facts) do if kept[one] then
   local side=(group.name or one.neutral or not one.delta) and cells or one.delta>0 and won or lost
   side[#side+1]=fact(one,expand,by)
  end end
  -- The number of the first line is not written again on a line of its own.
  if group.name and #cells==1 and said and kept[said] and group.facts[1]==said and #group.facts==1 and not p.plain then
  elseif group.name then p:grid(cells,emblems[group.name] and not p.plain and picture(emblems[group.name],16) or S.path.word(group.name))
  else p:facing(won,lost,cells) end
 end
end
-- The picture of the piece that is worn in one of two places: it says which one better than "Ring 2". Its name comes back for two
-- pieces that look the same, and for an empty place.
local function place(v)
 local db,gear=DeltaSimCatalog.items,S.live and S.live.gear or {}
 local function icon(slot) return gear[slot] and db[gear[slot]] and db[gear[slot]].icon end
 local mine=v.old and v.old.id and db[v.old.id] and db[v.old.id].icon
 local other=v.slot==16 and 17 or v.slot==17 and 16 or v.slot%2==1 and v.slot+1 or v.slot-1
 if not mine or mine==icon(other) then return ink(slots[v.slot],S.native.ink).."  " end
 return picture(mine,16).." "
end
-- The same for another outfit, in two lines: what weighs most for its role (W.tilt), at most two on each side. A hand that empties is
-- a loss.
-- "…" says that there is more: the page of the outfits has it all.
local function main(p,v)
 local won,lost={},{}
 local list=telling(v,nil,false)
 for n,one in ipairs(list) do list[one]=n end
 table.sort(list,function(a,b)
  local x,y=math.abs(a.weight or 0),math.abs(b.weight or 0)
  if x~=y then return x>y end
  return list[a]<list[b]
 end)
 -- To who heals, a piece for damage and healing alike is its healing.
 local heals=S.roles.now and S.roles.now.side=="heal"
 for _,one in ipairs(list) do
  if heals and one.key=="sp" then
  elseif one.key=="offHand" or one.key=="bothHands" then table.insert(lost,1,ink(T("fact."..one.key),S.native.tone.down))
  elseif one.delta and not one.neutral then local side=one.delta>0 and won or lost;side[#side+1]=fact(one)
  elseif hands[one.key] then table.insert(won,1,ink(T("fact."..one.key),S.native.tone.up)) end
 end
 local most=(won[1] and lost[1]) and 2 or 4
 for _,side in ipairs({won,lost}) do
  if #side>most then side[most]=side[most].." "..ink("…",S.native.dim) end
  for j=#side,most+1,-1 do side[j]=nil end
 end
 p:facing(won,lost,{})
end
-- The techniques that carry the gap, each with its picture. A picture alone says nothing of why it is there: the line begins with it. A name does.
local function causes(p,v)
 local cells,named={},false
 for _,one in ipairs(V.sources(v) or {}) do
  local text=comma(string.format(math.abs(one.delta)<9.95 and "%+.1f" or "%+.0f",one.delta))
  local seen=one.icon and one.spell and not p.plain
  named=named or not seen
  cells[#cells+1]=(one.icon and not p.plain and picture(one.icon,16) or "")..(seen and "" or ink(one.name,S.native.dim).." ")..ink(text,one.delta>0 and S.native.tone.up or S.native.tone.down)
  if seen and #cells>1 then cells[#cells-1],cells[#cells]=cells[#cells-1].."     "..cells[#cells] end
 end
 if cells[1] and not named then p:pair(ink(T("tip.comes"),S.native.dim),cells[1]) else p:grid(cells) end
end
-- The differences come as lines of text from Insights.lua, in the two colors of the client: "+6 Agility   +0.21% crit".
local function spread(line,won,lost,grey,fought,again)
 local n=0
 for color,text in (line.."   "):gmatch("|cff(%x%x%x%x%x%x)(.-)|r%s%s%s") do
  n,color=n+1,color:lower()
  if again and text:find(again) then
  elseif color=="00ff00" then won[#won+1]=cell(text,S.native.tone.up) elseif color=="ff6666" then lost[#lost+1]=cell(text,S.native.tone.down)
  -- The client puts the worn piece beside: the speed of a weapon is there, and the fights have counted it.
  elseif color~="ffffff" then grey[#grey+1]=ink(text,S.native.tone.same)
  elseif not fought then grey[#grey+1]=ink(text,S.native.dim) end
 end
 return n>0
end
-- The reasons of an answer: its numbers for the columns, and its sentences.
-- first: the other measures of a tank or of a healer, above what the statistics change.
local function told(p,v,quiet,first)
 local won,lost,grey,rest=first and first.won or {},first and first.lost or {},{},{}
 if quiet and first then p:facing(won,lost,grey) end
 local fought=v.margin and not p.plain
 -- What a spell heals more already says the healing of the piece.
 local again=first and first.spell and "^[%+%-][%d.,]+ "..T("fact.heal").."$"
 for _,line in ipairs(v.reasons or {}) do
  if not (line:find("^|cff%x%x%x%x%x%x[%+%-−]") and spread(line,won,lost,grey,fought,again)) then rest[#rest+1]=line end
 end
 if not quiet then p:facing(won,lost,grey) end
 return rest
end
-- How sure the number is, and what it weighs, on the line under the bar.
local function sure(v,context,expand,plain)
 if v.margin then
  if v.status=="equal" then return T("tip.tie",v.unit)..(context and ", "..T("tip.in."..context.key) or "") end
  local whole=V.digits(v)==0 and v.margin>=1 or math.abs(v.delta)<10 and v.margin>=10
  local text=T(v.status=="preview" and v.settled and not expand and "tip.about" or "tip.within",S.written((string.format(whole and "%.0f" or "%.1f",math.max(.1,v.margin)):gsub("%.0$",""))),v.unit)
  if not expand then return text..(context and ", "..T("tip.in."..context.key) or "") end
  if plain then return text..(v.percent and math.abs(v.percent)>=.05 and " · "..T("tip.percent",comma(string.format("%+.1f",v.percent))) or "") end
  return (context and T("context."..context.key).." · " or "").."± "..S.written((string.format(whole and "%.0f" or "%.1f",math.max(.1,v.margin)):gsub("%.0$","")))..(S.measure=="hold" and "" or " "..v.unit),
   v.percent and math.abs(v.percent)>=.05 and S.percent(string.format("%+.1f",v.percent)) or nil
 end
 if v.delta then return T("tip.score") end
 local fights=expand and not plain and v.facts and v.facts.fights
 -- What pulls each way is under this line, a picture before each side: no sentence for it.
 if fights and V.even(v,fights) then return T("context.beta").." · "..T(S.facts.said("tip.even",fights),S.facts.within(fights)).." · "..T("tip.beta") end
 if fights then return T("context.beta").." · "..(V.against(v) and S.facts.gap(fights).." " or "").."± "..S.facts.within(fights)..(fights.side and "" or " DPS").." · "..T("tip.beta") end
 if expand and not plain and v.open=="mixed" and S.path.parted(v) then return end
 return V.unsure(v)
end
-- Two rings, two trinkets, two weapons: which one is not said by "your ring".
local function twin(slot)
 local gear=S.live and S.live.gear or {}
 return slot and (slot>=11 and slot<=14 or (slot==16 or slot==17) and gear[16] and gear[17]) and true or false
end
-- What stands under the bar of one slot. alone: the slot is not named above. told: what another slot already said.
-- The margin stands alone at the start of a line, or inside one.
local function capital(text) return (text:gsub("^\195\160","\195\128"):gsub("^%l",string.upper)) end
local function under(p,v,o)
 local F=S.native
 local note,share=sure(v,o.context,o.expand,o.plain)
 -- What points leave out is said at the end, in the detail only.
 if o.expand and v.delta and not v.margin then note=nil end
 if o.expand and o.alone and twin(v.slot) then note=slots[v.slot]..(note and " · "..note or "") end
 if note then
  local count=o.plain and o.expand and v.samples and T("tip.samples",v.samples)
  p:pair(ink(tight(capital(note)),F.dim)..(o.after or ""),count and ink(count,F.dim) or share and ink(share,F.tone[V.tone(v)]) or nil)
 elseif o.after then p:pair((o.after:gsub("^%s+",""))) end
 -- The other measures of a tank or of a healer, on the side of what is won or lost: a picture where one says it as well as the word.
 local text,measures=V.measures(v)
 if text and not o.plain then
  local won,lost,spell={},{},nil
  for _,one in ipairs(measures) do
   spell=spell or one.word=="spell"
   local tone=one.delta>0 and F.tone.up or F.tone.down
   -- Below level 60 the pictures stand before the statistics of each side: here the word says it.
   local seen=not v.facts and (one.word=="hold" and "hold" or one.word=="lasts" and "mana")
   local side=one.delta>0 and won or lost
   side[#side+1]=seen and picture(S.emblem.sides[seen],16)..ink(one.text,tone) or cell(T("beside."..one.word,one.text),tone)
  end
  if o.expand and not v.facts then o.first={won=won,lost=lost,spell=spell} else p:facing(won,lost,{}) end
 elseif text then p:say(text,F.dim) end
 -- The detail gives this one with the others.
 local beside=V.beside(v)
 if beside and not (o.expand and (beside==v.warnings[1] or beside==T("tip.creature"))) then p:say(beside,v.least and F.dim or F.tone.same) end
end
local function enchantIcon(id)
 for _,e in ipairs(M.enchants(id)) do if e.icon then return e.icon end end
end
-- What changes, then what it comes from, then what the answer leaves out.
local function detail(p,v,o,second)
 local F,said=S.native,o.told
 local function once(text,color) if text and not said[text] then said[text]=true;p:say(text,color) end end
 local after={}
 -- Below level 60 the reasons are the differences, already written.
 local by=not v.facts and not p.plain and S.shares.of(v) or nil
 if not v.facts then
  after=told(p,by and setmetatable({reasons=by.lines},{__index=v}) or v,not by and second and V.sources(v),o.first);o.first=nil
 end
 -- One explanation: what the statistics are worth, or the techniques that carry the gap.
 if not by then causes(p,v) end
 for _,line in ipairs(v.sets or {}) do once(line,F.ink) end
 for _,line in ipairs(v.mobs or {}) do once(line,F.dim) end
 for _,line in ipairs(after) do
  -- A sum of points is a table: what changes, in its colour, then what it is worth at the end of the line.
  local what,worth
  if v.delta and not v.margin and not said[line] then what,worth=line:match("^([%+%-][%d.,]+[%s%%].-)%s%s+·%s%s+(.+)$") end
  if what then said[line]=true;p:pair(cell(tight(what),what:find("^%+") and F.tone.up or F.tone.down),ink(tight(worth),F.dim)) else once(line,F.dim) end
 end
 -- The enchant that the number keeps: its picture and its name. The one that is lost keeps its sentence.
 local charm=v.enchantId and not v.lost and not p.plain and enchantIcon(v.enchantId)
 if charm then once(picture(charm,16)..ink(v.enchant,F.dim)) else once(V.charm(v),v.lost and F.tone.same or F.dim) end
 if v.cause=="level_item" and v.open=="untrained" then once(v.reasons[2],F.dim) end
 -- An effect that the fights played is in their number.
 local fights=v.facts and v.facts.fights
 local played=not p.plain and fights and not fights.side and not v.uncounted and v.told
 for _,text in ipairs(v.warnings) do if text~=T(fights and S.facts.said("beta.limit",fights) or "beta.limit") and text~=T("fact.limit") and text~=played then once(text,(v.remarks and v.remarks[text]) and F.dim or F.tone.same) end end
 for _,text in ipairs(v.common or {}) do once(T("tip.common",text),F.dim) end
end
-- One line for each other outfit of the player (Wardrobe.lua): its picture and its name, an arrow and a word. The bar stays the one of
-- what he wears. expand adds what this outfit has there, and what changes.
local function brief(name,most)
 local n=0
 local cut=name:gsub("[%z\1-\127\194-\244][\128-\191]*",function(c) n=n+1;if n>most then return "" end end)
 return n>most and cut.."…" or cut
end
local function outfits(p,item,expand)
 local F=S.native
 local all=S.wardrobe and (expand and S.wardrobe.answers(item) or S.wardrobe.brief(item)) or {}
 for _,one in ipairs(all) do
  if expand then p:rule() end
  local o=one.outfit
  local mark=one.face~="none" and not p.plain and piece("mark_"..V.stone(one.face,one.word),12,12).." " or ""
  local left=(o.icon and not p.plain and picture(o.icon,14) or "")..ink(brief(o.name,16),F.ink)
  local old=expand and one.row and one.row.facts and one.row.old and one.row.old.id
  -- What this outfit has there: its picture beside the name of the outfit, or its own name.
  local worn=old and not p.plain and (DeltaSimCatalog.items[old] or {}).icon or old and C_Item and C_Item.GetItemIconByID and C_Item.GetItemIconByID(old)
  if worn==0 or p.plain then worn=nil end
  p:pair(left..(worn and "  "..picture(worn,14) or ""),mark..ink(one.word,F.tone[one.face] or F.dim))
  if old and not worn then p:say(T("outfit.than",S.names.of(old)),F.dim) end
  -- With the words of what this outfit is there for: attack power heals nobody.
  if expand and one.row and one.row.facts then S.wardrobe.under(o.role or S.roles.now,p.plain and facts or main,p,one.row,nil,false) end
  local stale=expand and S.wardrobe.stale(o)
  if stale then p:say(stale,F.dim) end
 end
 return #all
end
-- "Better than your axe", and the number that goes with it. named: the slot stands before the words. lead: a statistic that took
-- the place of the number, so that it is not written twice.
local function head(v,o)
 local F=S.native
 local text,face
 if o.words then text,face=o.words,(V.answer(v))
 elseif v.cause=="level_item" and not o.required then text,face=V.label(v),(V.answer(v))
 elseif not v.slot then face,text=V.answer(v)
 else text,face=V.phrase(v,o.required,not o.plain) end
 local left,right,lead=ink(text,face=="none" and F.dim or F.tone[face]),nil,nil
 -- The slot that refuses the piece says why.
 if not v.delta and not v.facts and v.reasons[1] then left=ink(v.reasons[1],F.dim) end
 if o.named then left=(o.plain and ink(slots[v.slot],F.ink).."  " or place(v))..left end
 if o.words then left=ink(text,F.gold) end
 if v.delta and v.status~="equal" then right=ink(o.exact and V.amount(v) or V.short(v),F.tone[face]) end
 local most=not o.plain and V.lead(v)
 if most then right,lead=ink(S.facts.cell(most).text,F.tone[V.tone(v)]),most end
 return left,right,lead,not o.plain and face~="none" and piece("mark_"..V.stone(face,(select(2,V.answer(v)))),16,16).." " or nil
end
-- Where the piece comes from, then what a click does. joined: the end of the answer has its rule already.
local function close(p,o,joined)
 if not (o.from and o.from~="" or o.notes and o.notes~="") then return end
 if not joined then p:rule() end
 for line in ((o.from or "").."\n"..(o.notes or "")):gmatch("[^\n]+") do p:say(line,S.native.dim) end
end
-- The tooltip. A thin line parts these from the text of the item. Then the best slot: its answer, its gauge and its
-- precision. Then one line for the other slot.
-- expand: true for everything (Shift), "stats" for the margin and what changes. Nil is the answer alone, its number and its bar: two
-- lines, a third one for a second ring, and one for each other outfit: the second value is where these start. What it leaves out never makes the answer surer than it is.
-- plain is the chat: words only. room: the width that the tooltip already has. The third value is the width that was used.
local function lines(item,verdict,expand,plain,room,tail)
 local F=S.native
 local short=not expand and not plain
 local stats=expand=="stats"
 if stats then expand=nil end
 local p,rows=page(plain,room),verdict.rows
 local start=plain and ink("DeltaSim",F.gold).."   " or V.sign.." "
 local favorite=verdict.favorite and "   "..ink(T("tip.favorite"),F.gold) or ""
 local first=verdict.best and rows[verdict.best] or rows[1]
 local function done(joined)
  if tail then close(p,tail,joined) end
  local out=p:write()
  return out,p.at,p.width
 end
 -- The lines of the other outfits, and where they start.
 local function others()
  local at=#p+1
  local n=outfits(p,item,expand)
  p.mark=p[at]
  return n
 end
 if not (first.delta or first.facts) then
  -- One line for a refusal or a wait shared by every slot, then what each slot adds.
  local waiting=verdict.status=="pending" and not verdict.cause
  p:rule()
  p:pair(start..ink(V.label(verdict)..(waiting and "…" or ""),F.gold)..favorite)
  if waiting and verdict.context and S.live and not S.facts.available() and not plain then
   -- The answer takes these places: the tooltip does not grow under the eyes.
   p:gauge()
   p:say(T("tip.running",T("tip.in."..verdict.context.key)),F.dim)
  end
  for _,text in ipairs(verdict.reasons) do p:say(text,F.dim) end
  for _,v in ipairs(#rows>1 and rows or {}) do
   for _,text in ipairs(v.reasons) do
    local seen=false
    for _,known in ipairs(verdict.reasons) do if known==text then seen=true end end
    if not seen then p:say(slots[v.slot].." · "..text,F.dim) end
   end
  end
  others()
  return done()
 end
 local order={first}
 for _,v in ipairs(rows) do if v~=first then order[#order+1]=v end end
 p:rule()
 local o={context=verdict.context,required=verdict.required,named=#rows>1,alone=#rows<2,plain=plain,exact=expand,expand=expand,told={}}
 for j,v in ipairs(order) do
  local left,right,lead,mark=head(v,o)
  local known=v.delta or v.facts
  local gauged=(j==1 or expand) and (v.delta or v.tilt)
  if j>1 and expand and known then p:rule() end
  -- The other slot starts under the words of the first one, not under the mark.
  p:pair((mark or j==1 and start or not plain and space(13).." " or "")..left..(j==1 and not gauged and favorite or ""),right)
  if gauged then
   p:gauge(v)
   o.after=j==1 and favorite~="" and favorite or nil
   local price=short and V.price(v) or not expand and not plain and V.unready(item,v)
   if price then p:say(price,F.tone.same) end
   if not short then under(p,v,o) elseif o.after then p:pair((o.after:gsub("^%s+",""))) end
  end
  if v.facts and not short then facts(p,v,lead,expand or plain) end
  if expand and known then detail(p,v,o,j>1) end
 end
 local later=verdict.ahead
 -- A piece worth keeping for level 60 is not to be sold: the only thing said beside the answer.
 if short then
  if later and later.keep then p:say(T("sixty.keep"),F.gold) end
  others()
  return done()
 end
 local dressed=others()>0
 local other=not dressed and not later and select(2,S.roles.also(item,verdict))
 if other then p:say(T("roll.also",other),F.gold) end
 if later then
  if expand then p:rule() end
  local text,color=V.ahead(later,#rows>1)
  p:say(text,color)
  if later.keep then p:say(T("sixty.keep"),F.gold) end
  -- The outfit and the talents that it supposes are in the "?" of the pages: six lines, the same under every piece.
  if expand then
   if later.row.samples then p:say(T("tip.samples",later.row.samples),F.dim) end
   if later.row.least then p:say(V.beside(later.row),F.dim) end
  end
 end
 return done(expand and V.foot(p,verdict,first))
end
function V.lines(...)
 local item,verdict,expand,plain,room,tail=...
 if not expand or expand=="stats" or plain then return lines(...) end
 return S.shares.lean(function() return lines(item,verdict,expand,plain,room,tail) end)
end
-- What the points are for, in the words of the settings: "Points : pour soigner surtout une personne". Nil when the role says it all.
local function aim(text)
 return text~="" and T("tip.profile",(text:gsub("%.$",""):gsub("^%u",string.lower))) or nil
end
-- Which fight this is, and whose answer: the last lines, in grey.
function V.foot(p,verdict,first)
 local F=S.native
 local role=S.roles.now
 -- The place of the fights stands under the bar. The chat has no bar.
 local fought=verdict.delta and verdict.context
 local from=not (fought and first.margin and not p.plain) and verdict.delta and (verdict.context and S.context.label(verdict.context,true) or verdict.profile and aim(verdict.profile)) or
  first.facts and (p.plain and T(first.facts.fights and S.facts.said("tip.footBeta",first.facts.fights) or "fact.limit") or not first.facts.fights and T("tip.facts")) or nil
 local points=verdict.delta and not verdict.context
 local limits=fought and fought.warnings or {}
 if not (role or from or points or limits[1]) then return end
 p:rule()
 if points then p:say(T("reason.score"),F.dim) end
 if from then p:say(from,F.dim) end
 for _,text in ipairs(limits) do p:say(text,F.tone.same) end
 -- Two classes have a single role, and nothing to say.
 if role then p:say(T("tip.role."..S.roles.why,role.name),S.roles.why=="first" and F.tone.same or F.dim) end
 return true
end

-- ---- the same block in the windows, under the text of the item
-- What is written after the block: where the piece comes from, then what a click does.
-- One row of a comparison. o.from, o.notes: see above. o.words: said instead of "Better than your axe". o.more: lines of their own, after
-- what changes. o.titled: the slot is the title of the tooltip.
local function card(p,v,o)
 local F=S.native
 local known=v.delta or v.facts
 local way={required=o.required,words=o.words,alone=not o.titled,exact=true,expand=true,told={}}
 local left,right,lead
 if known then left,right,lead=head(v,way)
 elseif v.guess then left,right=ink(o.words or T("answer.guess"),F.gold),ink("≈ "..V.short({delta=v.guess.delta,margin=v.guess.margin,unit=v.unit or S.unit or "DPS"}),F.dim)
 else left=ink(V.label(v),F.gold) end
 p:pair(V.sign.." "..left,right)
 if known then
  if v.delta or v.tilt then p:gauge(v);under(p,v,way) end
  if v.facts then facts(p,v,lead,true) end
  detail(p,v,way)
  if v.delta and not v.margin then p:say(T("reason.score"),F.dim) end
 else
  -- What the piece changes on the sheet is known before its fights.
  for _,text in ipairs(told(p,v)) do p:say(text,F.dim) end
 end
end
-- The first line of a text without a comparison has the mark and the color of an answer, the others say more. "Equipped   ·   Shoulders":
-- the second word goes to the end of the line.
local function words(p,text)
 local F=S.native
 local first=true
 for line in text:gmatch("[^\n]+") do
  local a,b=line:match("^(.-)%s%s+·%s%s+(.+)$")
  -- What a click does, alone: a sentence is no title.
  if first and (line:find("[%.!]$") or line:sub(-3)=="…") then p:say(line,F.dim)
  elseif not first or (measure(tight(line)) or 0)>MOST-20 then p:say(line,first and F.gold or F.dim)
  elseif a and not b:find("%s%s+·%s%s+") then p:pair(V.sign.." "..ink(a,F.gold),ink(b,F.dim))
  else p:pair(V.sign.." "..colored(tight(line),not line:find("|c",1,true) and F.gold or nil)) end
  first=false
 end
end
-- What an area of a window says, below the text of the game. answer: {row=} one place, {item=,verdict=} every place of a piece, or
-- nothing but words. text: the same in plain words, for an area without an answer. room: the width of the tooltip.
function V.block(answer,text,room)
 if answer and answer.item then
  return (V.lines(answer.item,answer.verdict,true,nil,room,answer))
 end
 -- What changes on the sheet costs two builds of the character: read when somebody looks at it.
 if answer and answer.row and answer.why then for _,line in ipairs(answer.why() or {}) do answer.row.reasons[#answer.row.reasons+1]=line end;answer.why=nil end
 return S.shares.lean(function()
  local p=page(nil,room)
  if answer and answer.row then
   p:rule();card(p,answer.row,answer)
   for line in (answer.more or ""):gmatch("[^\n]+") do p:say(line,S.native.dim) end
   close(p,answer)
  elseif text and text~="" then p:rule();words(p,text) end
  local out=p:write()
  return out,p.at,p.width
 end)
end
