-- The material of every DeltaSim window: dark stone, bronze edges, gold titles, like the game's own.
-- Only drawing commands. The pieces and their places come from NativeAtlas.lua.
local S,A=DeltaSim,DeltaSimNative
local F={}
S.native=F
F.gold,F.ink,F.dim="FFD21A","FFFFFF","C4BCAE"
-- The colour of an answer. Always beside a word, a sign or an arrow, never alone.
F.tone={up="45E650",down="FF6A55",same="FFC04D",none="C6BFB2"}
-- What it takes to get a piece: already owned, easy, medium, hard.
F.effort={[0]="8FC7FF","7FE07F","FFD21A","FF8F70"}
-- crop: the place in the atlas, the first four numbers of a piece. Shared by all the drawings that show it, never written.
local function skin(ui,k,x,y,w,h,crop,color,alpha)
 local t=S.command(k)
 t.asset,t.crop,t.color,t.alpha="native",crop,color,alpha
 return ui.add(k,x,y,w,h,t)
end
local function piece(ui,k,name,x,y,scale,color,alpha)
 local p=A[name]
 return skin(ui,k,x,y,p[5]*(scale or 1),p[6]*(scale or 1),p,color,alpha)
end
F.piece=piece
-- Stretch a whole piece to a rectangle.
local flipped={}
function F.stretch(ui,k,name,x,y,w,h,color,alpha,flip)
 local p=A[name]
 if flip then flipped[name]=flipped[name] or {p[2],p[1],p[3],p[4]};p=flipped[name] end
 return skin(ui,k,x,y,w,h,p,color,alpha)
end
-- Cut a piece in nine: corners keep their shape, the rest stretches. l, t, r, b are the sizes of
-- the corners inside the piece, scale is what they become on screen. hollow leaves the middle out.
-- The nine places in the atlas do not depend on the size on screen: a piece is cut once.
local cuts={}
local function cut(name,l,t,r,b)
 local c=cuts[name]
 if c and c.l==l and c.t==t and c.r==r and c.b==b then return c end
 local p=A[name]
 local ux,uy=(p[2]-p[1])/p[5],(p[4]-p[3])/p[6]
 local xs,ys={p[1],p[1]+l*ux,p[2]-r*ux,p[2]},{p[3],p[3]+t*uy,p[4]-b*uy,p[4]}
 c={l=l,t=t,r=r,b=b}
 for i=1,3 do for j=1,3 do c[3*i+j-3]={xs[i],xs[i+1],ys[j],ys[j+1]} end end
 cuts[name]=c
 return c
end
local function nine(ui,k,name,x,y,w,h,m,scale,color,alpha,hollow)
 local l,t,r,b=m[1],m[2],m[3] or m[1],m[4] or m[2]
 local c=cut(name,l,t,r,b)
 scale=math.min(scale or 1,w/(l+r),h/(t+b))
 for i=1,3 do
  local left=i==1 and 0 or i==2 and l*scale or w-r*scale
  local wide=i==1 and l*scale or i==2 and w-(l+r)*scale or r*scale
  if wide>.01 then
   for j=1,3 do
    local top=j==1 and 0 or j==2 and t*scale or h-b*scale
    local high=j==1 and t*scale or j==2 and h-(t+b)*scale or b*scale
    if high>.01 and not (hollow and i==2 and j==2) then skin(ui,k,x+left,y+top,wide,high,c[3*i+j-3],color,alpha) end
   end
  end
 end
end
F.nine=nine
-- top: the first line stands at the top of the box, beside a heading, however many lines the letters of the game make.
function F.text(ui,x,y,w,h,text,color,size,align,lines,top)
 local t=S.command("label")
 t.text,t.color,t.size,t.align,t.shadow,t.lines,t.top=tostring(text),color or F.ink,size or 14,align,true,lines,top
 return ui.add("label",x,y,w,h,t)
end
-- Widths of the letters from space to tilde, in hundredths of their size, for a font like the one
-- of the client. The letters of the game are up to 16 % wider: measured on a player's screenshot.
local letters="2728395954828023303042682240223954545454545454545454222268686845966557627051496971273658479075755675605352696293595557303830684227515946595231595724245024865759595935423457487246484530243068"
-- In the game each letter is measured once, with the font of the client: it changes with the language, and players change it.
local glyphs,font,ruler={},nil,nil
local function rule()
 font,glyphs,ruler=STANDARD_TEXT_FONT,{},nil
 local ok,frame=pcall(CreateFrame,"Frame")
 local s=ok and font and frame.CreateFontString and frame:CreateFontString(nil,"ARTWORK")
 if not s or not s.SetFont or not s.GetStringWidth then return end
 s:SetFont(font,20,"")
 local function take(text) s:SetText(text);return tonumber(s:GetStringWidth()) or 0 end
 local thin,wide=take("iiiiiiiiii"),take("MMMMMMMMMM")
 -- A font that is not there yet gives nothing, or the same for all: the table above serves until the next opening.
 if thin<=10 or wide<thin*1.5 or wide>500 then return end
 ruler=take
 -- A space at the end of a text has no width.
 glyphs[" "]=(take("i i i i i i i i i i i")-1.1*thin)/2
end
function F.measure() if not ruler or font~=STANDARD_TEXT_FONT then rule() end end
function F.measured() F.measure();return ruler~=nil end
local function glyph(c)
 local w=glyphs[c]
 if w==nil then
  w=c~="|" and ruler(c:rep(10))/2 or 0
  w=w>0 and w or false;glyphs[c]=w
 end
 return w
end
-- An accented letter is as wide as its base, near enough. Colour codes take no room. What is measured keeps a little room for
-- what the screen rounds, what is guessed keeps more.
function F.width(text,size)
 if font~=STANDARD_TEXT_FONT then rule() end
 local total=0
 text=tostring(text):gsub("|cff%x%x%x%x%x%x",""):gsub("|r","")
 for c in text:gmatch("[%z\1-\127\194-\244][\128-\191]*") do
  local real=ruler and glyph(c)
  if real then total=total+real*.90
  else
   local b=c:byte()
   total=total+(b>=32 and b<=126 and tonumber(letters:sub(2*b-63,2*b-62)) or b==226 and 73 or 60)
  end
 end
 return total*size*.0116
end
-- Cut a text to a width, with the sign that says so.
function F.fit(text,size,w)
 text=tostring(text)
 if F.width(text,size)<=w then return text end
 local out=""
 for c in text:gmatch("[%z\1-\127\194-\244][\128-\191]*") do
  if F.width(out..c.."…",size)>w then break end
  out=out..c
 end
 -- Statistics side by side end on a whole one: what is left of the next would say something else.
 local whole=not out:find("·",1,true) and out:match("^(.*%S)   ")
 if whole then return whole.."   …" end
 return (out:gsub("[%s,:]+$","")).."…"
end
-- A name on one line: smaller when it is too long, and cut only when the smallest size does not hold it either.
function F.snug(text,size,w,least)
 while size>(least or 11) and F.width(text,size)>w do size=size-1 end
 return F.fit(text,size,w),size
end
-- A statistic in its own words, or in its short ones when they do not fit.
function F.word(cell,size,w)
 if not cell.brief or F.width(cell.text,size)<=w then return cell.text end
 return cell.short and F.width(cell.brief,size)>w and cell.short or cell.brief
end
-- The same on several lines: words fill them one after the other, the last line is cut.
function F.lay(text,size,w,lines)
 local out,line,n={},"",1
 -- The screen breaks lines the same way (Widgets.lua): a sign stays with its word.
 for word in (tostring(text):gsub(" ([:;!?»%%])","\194\160%1")):gmatch("%S+") do
  word=F.fit(word,size,w)
  local trial=line=="" and word or line.." "..word
  if F.width(trial,size)>w then
   if n==lines then line=F.fit(line.." "..word.."…",size,w);break end
   out[#out+1]=line;line=word;n=n+1
  else line=trial end
 end
 out[#out+1]=line
 return (table.concat(out," "):gsub("\194\160"," "))
end
-- How many lines F.lay fills.
function F.rows(text,size,w,lines)
 local line,n="",1
 for word in (tostring(text):gsub(" ([:;!?»%%])","\194\160%1")):gmatch("%S+") do
  local trial=line=="" and word or line.." "..word
  if line~="" and F.width(trial,size)>w then line=word;n=n+1 else line=trial end
 end
 return math.min(n,lines or n)
end
-- What the frame of a window needs around its stone.
F.out=8
-- x, y, w, h are those of the stone. The title is centred, the second line is smaller and dim.
function F.window(ui,x,y,w,h,title,sub)
 ui.add("skin1",x,y,w,h,{asset="native_stone",wrap=true,crop={0,w/256,0,h/256}})
 nine(ui,"skin2","window",x-16,y-16,w+32,h+32,{36,36},1,nil,nil,true)
 if title then F.text(ui,x+50,y+11,w-100,26,title,F.gold,18,"CENTER") end
 if sub then F.text(ui,x+30,y+37,w-60,20,sub,F.dim,13,"CENTER") end
end
-- The corners of the pieces that a page shows by dozens.
local WELL,BUTTON,TAB,BAR={6,6},{6,7},{8,10},{4,4}
function F.well(ui,x,y,w,h,hot) nine(ui,"skin3",hot and "well_hot" or "well",x,y,w,h,WELL,1) end
-- kind: red for what the player came for, dark for the rest.
function F.button(ui,x,y,w,h,text,fn,kind,tip,size)
 -- A tooltip that begins with the words of its button says only the rest.
 if tip and text~="" and tip:sub(1,#text+1)==text.."\n" then tip=tip:sub(#text+2) end
 nine(ui,"skin4","button_"..(kind=="red" and "red" or "dark"),x,y,w,h,BUTTON,1)
 local letter=text=="×" and h*.7 or size or math.min(15,h*.46)
 if text~="" then F.text(ui,x+4,y,w-8,h,text,kind=="red" and "FFE28A" or "EFE8DA",letter,"CENTER") end
 local area=ui.hit(x,y,w,h,fn,tip or text)
 area.echo=not tip or tip==text or nil
 return area
end
-- The tabs hang under the window, like those of the character.
function F.tab(ui,x,y,w,text,on,fn)
 local h=on and 38 or 34
 nine(ui,"skin3",on and "tab_on" or "tab",x,y,w,h,TAB,1)
 F.text(ui,x+4,y,w-8,h-2,text,on and F.gold or "D8CFBE",14,"CENTER")
 local area=ui.hit(x,y,w,h,fn,text)
 area.echo=true
 return area
end
-- An item in a border of its quality.
function F.slot(ui,x,y,size,item,color)
 S.names.ask(item and item.id)
 local b=math.max(1,size/24)
 F.stretch(ui,"skin4","rim",x,y,size,size,color or "8A8172")
 ui.icon(x+b*2,y+b*2,size-b*4,item)
end
-- An empty place keeps its border and shows a cross.
function F.empty(ui,x,y,size)
 F.stretch(ui,"skin4","rim",x,y,size,size,"5F574A")
 F.text(ui,x,y,size,size,"+",F.dim,size*.42,"CENTER")
end
-- A round picture in a ring of bronze. The icon is square: the ring hides its corners. far leaves it without color.
function F.medal(ui,x,y,size,icon,color,far)
 local side=size*42/64
 local picture=ui.icon(x+(size-side)/2,y+(size-side)/2,side,{icon=icon})
 picture.dim=far or nil
 F.stretch(ui,"skin6","medal",x,y,size,size,color)
 return picture
end
-- A small question mark that explains the line beside it.
function F.help(ui,x,y,size,tip)
 F.stretch(ui,"skin5","disc",x,y,size,size,"6F675A")
 F.text(ui,x,y,size,size,"?",F.ink,size*.66,"CENTER")
 return ui.hit(x-3,y-3,size+6,size+6,nil,tip)
end
-- The answer as a sign. size is its width.
function F.mark(ui,kind,cx,cy,size) piece(ui,"skin7","mark_"..kind,cx-size/2,cy-size/2,size/32) end
local function fill(ui,x,y,w,h,color,alpha)
 if w>.5 then return F.stretch(ui,"skin5","gloss",x,y,w,h,color,alpha) end
end
F.fill=fill
local shade={up="3FD14A",down="E5503C",same="F0A93A",none="8C857A"}
-- Zero in the middle. The lit part goes to the result, the dim part shows its margin: the same on both sides, or from low to high.
function F.gauge(ui,x,y,w,h,kind,delta,margin,full,lowest,highest)
 local middle=x+w/2
 local function at(v) return math.max(x+1,math.min(x+w-1,middle+v/full*(w/2-1))) end
 nine(ui,"skin4","bar",x,y,w,h,BAR,1)
 local a,b=math.min(middle,at(delta)),math.max(middle,at(delta))
 local low,high=at(lowest or delta-(margin or 0)),at(highest or delta+(margin or 0))
 -- A sure answer is always seen, however small.
 if (kind=="up" or kind=="down") and delta~=0 and b-a<3 then if delta>0 then b=a+3 else a=b-3 end end
 fill(ui,a,y+1,b-a,h-2,shade[kind])
 fill(ui,low,y+1,math.min(high,a)-low,h-2,shade[kind],.38);fill(ui,math.max(low,b),y+1,high-math.max(low,b),h-2,shade[kind],.38)
 local s=(h+12)/30
 piece(ui,"skin6","tick",middle-7*s,y+h/2-17*s,s)
end
-- live: the bar follows the running simulation between two drawings.
function F.timer(ui,x,y,w,h,part,live)
 nine(ui,"skin4","bar",x,y,w,h,BAR,1)
 part=math.max(0,math.min(1,part))
 if live then
  F.stretch(ui,"skin5","gloss",x+1,y+1,math.max(1,(w-2)*part),h-2,"FFD94F").progressBar=w-2;return
 end
 fill(ui,x+1,y+1,(w-2)*part,h-2,"FFD94F")
end
function F.switch(ui,x,y,on,fn,tip)
 piece(ui,"skin5",on and "switch_on" or "switch_off",x,y,1)
 return ui.hit(x,y,62,38,fn,tip)
end
-- A line to type in. fn receives the text when it is confirmed, live at every letter.
function F.input(ui,x,y,w,h,key,value,fn,live,hint)
 F.well(ui,x,y,w,h)
 if hint and value=="" then F.text(ui,x+10,y,w-16,h,hint,"8C857A",13) end
 return ui.add("input",x+10,y+1,w-18,h-2,{key=key,text=tostring(value),fn=fn,update=live})
end
-- One thing that can be on or off, with its icon. note stands on the right: what it brings.
-- what: {id=item} or {spell=number}.
function F.check(ui,x,y,w,h,label,on,fn,tip,what,note,color)
 F.well(ui,x,y,w,h,on)
 local left=x+10
 -- Without a picture, a box to tick says that it can be on or off.
 if not what then
  local side=math.min(16,h-8)
  local top=y+math.floor((h-side)/2)
  F.stretch(ui,"skin4","rim",left-2,top,side,side,on and F.gold or "8A8172")
  if on then ui.add("edge",left+2,top+4,side-8,side-8,{color=F.gold}) end
  left=left+side+6
 end
 if what then ui.icon(x+5,y+4,h-8,what.id and what or nil,what.spell,not on);left=x+h+4 end
 local right=note and note~="" and F.width(note,12)+10 or 0
 local room=x+w-left-right-8
 local size=F.width(label,13)<=room and 13 or F.width(label,12)<=room and 12 or 11
 F.text(ui,left,y,x+w-left-right-6,h,F.fit(label,size,room),on and F.ink or F.dim,size)
 if right>0 then F.text(ui,x+w-right-4,y,right,h,note,color or F.dim,12,"RIGHT") end
 return ui.hit(x,y,w,h,fn,tip or label,what and what.id,nil,what and what.spell)
end
-- The lists of the page. Two can stand side by side: the wheel moves the one under the mouse, whichever was drawn last. A list
-- stands on the left of its bar, up to the bar of the one before.
local lists={}
function F.unroll() lists={};S.wheel=nil end
-- Where the mouse is, in the measures of the window.
local function mouse()
 local f=S.frame
 if not f or not GetCursorPosition then return end
 local k,left,top=f:GetEffectiveScale(),f:GetLeft(),f:GetTop()
 local x,y=GetCursorPosition()
 if x and y and left and top and k and k>0 then return x/k-left,top-y/k end
end
local function pointed()
 if #lists<2 then return lists[1] end
 local x,y=mouse()
 if not x then return lists[#lists] end
 for pass=1,2 do
  local best
  for _,q in ipairs(lists) do
   if x<=q.x+10 and (pass==2 or y>=q.y-12 and y<=q.y+q.h+12) and (not best or q.x<best.x) then best=q end
  end
  if best then return best end
 end
 return lists[#lists]
end
function F.wheel(x,y,h,move)
 lists[#lists+1]={x=x,y=y,h=h,move=move}
 S.wheel=function(step) local q=pointed();if q then q.move(-step) end end
end
-- The wheel moves the list, the bar shows where it is, and a click on it goes there. first is the first line on screen.
function F.scroll(ui,x,y,h,first,shown,total,move)
 if total<=shown then return end
 F.wheel(x,y,h,move)
 ui.hit(x-4,y,12,h,function()
  local _,at=mouse()
  if at then move(math.floor((at-y)/h*total-shown/2+1.5)-first) end
 end)
 ui.add("fill",x,y,4,h,{color="0B0A09"})
 local size=math.max(18,math.floor(shown*h/total))
 ui.add("edge",x,y+math.floor((first-1)*(h-size)/math.max(1,total-shown)),4,size,{color="A08A55"})
end
-- A dotted way between two points.
function F.way(ui,x1,y1,x2,y2,color,size,step,alpha)
 local n=math.max(1,math.floor(math.sqrt((x2-x1)^2+(y2-y1)^2)/(step or 9)))
 size=size or 4
 for j=1,n-1 do
  F.stretch(ui,"skin5","dot",x1+(x2-x1)*j/n-size/2,y1+(y2-y1)*j/n-size/2,size,size,color,alpha)
 end
end
-- One band of a chart, whose top goes from h1 to h2 above its base.
function F.slope(ui,x,base,w,h1,h2,color,alpha)
 local low,high=math.min(h1,h2),math.max(h1,h2)
 if low>.2 then ui.add("fill",x,base-low,w,low,{color=color}) end
 if high-low>.2 then F.stretch(ui,"glow","wedge",x,base-high,w,high-low,color,alpha,h1>h2) end
end
