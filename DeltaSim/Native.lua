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
local function piece(ui,k,name,x,y,scale,color,alpha)
 local p=A[name]
 return ui.add(k,x,y,p[5]*(scale or 1),p[6]*(scale or 1),{asset="native",crop={p[1],p[2],p[3],p[4]},color=color,alpha=alpha})
end
F.piece=piece
-- Stretch a whole piece to a rectangle.
function F.stretch(ui,k,name,x,y,w,h,color,alpha,flip)
 local p=A[name]
 return ui.add(k,x,y,w,h,{asset="native",crop=flip and {p[2],p[1],p[3],p[4]} or {p[1],p[2],p[3],p[4]},color=color,alpha=alpha})
end
-- Cut a piece in nine: corners keep their shape, the rest stretches. l, t, r, b are the sizes of
-- the corners inside the piece, scale is what they become on screen. hollow leaves the middle out.
local function nine(ui,k,name,x,y,w,h,m,scale,color,alpha,hollow)
 local p=A[name]
 local l,t,r,b=m[1],m[2],m[3] or m[1],m[4] or m[2]
 scale=math.min(scale or 1,w/(l+r),h/(t+b))
 local ux,uy=(p[2]-p[1])/p[5],(p[4]-p[3])/p[6]
 local cols={{0,l*scale,p[1],p[1]+l*ux},{l*scale,w-(l+r)*scale,p[1]+l*ux,p[2]-r*ux},{w-r*scale,r*scale,p[2]-r*ux,p[2]}}
 local rows={{0,t*scale,p[3],p[3]+t*uy},{t*scale,h-(t+b)*scale,p[3]+t*uy,p[4]-b*uy},{h-b*scale,b*scale,p[4]-b*uy,p[4]}}
 for i,c in ipairs(cols) do
  for j,q in ipairs(rows) do
   if c[2]>.01 and q[2]>.01 and not (hollow and i==2 and j==2) then
    ui.add(k,x+c[1],y+q[1],c[2],q[2],{asset="native",crop={c[3],c[4],q[3],q[4]},color=color,alpha=alpha})
   end
  end
 end
end
F.nine=nine
function F.text(ui,x,y,w,h,text,color,size,align,lines)
 return ui.add("label",x,y,w,h,{text=tostring(text),color=color or F.ink,size=size or 14,align=align,shadow=true,lines=lines})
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
function F.well(ui,x,y,w,h,hot) nine(ui,"skin3",hot and "well_hot" or "well",x,y,w,h,{6,6},1) end
-- kind: red for what the player came for, dark for the rest.
function F.button(ui,x,y,w,h,text,fn,kind,tip,size)
 nine(ui,"skin4","button_"..(kind=="red" and "red" or "dark"),x,y,w,h,{6,7},1)
 local letter=text=="×" and h*.7 or size or math.min(15,h*.46)
 if text~="" then F.text(ui,x+4,y,w-8,h,text,kind=="red" and "FFE28A" or "EFE8DA",letter,"CENTER") end
 return ui.hit(x,y,w,h,fn,tip or text)
end
-- The tabs hang under the window, like those of the character.
function F.tab(ui,x,y,w,text,on,fn)
 local h=on and 38 or 34
 nine(ui,"skin3",on and "tab_on" or "tab",x,y,w,h,{8,10},1)
 F.text(ui,x+4,y,w-8,h-2,text,on and F.gold or "D8CFBE",14,"CENTER")
 return ui.hit(x,y,w,h,fn,text)
end
-- An item in a border of its quality.
function F.slot(ui,x,y,size,item,color)
 local b=math.max(1,size/24)
 F.stretch(ui,"skin4","rim",x,y,size,size,color or "8A8172")
 ui.icon(x+b*2,y+b*2,size-b*4,item)
end
-- An empty place keeps its border and shows a cross.
function F.empty(ui,x,y,size)
 F.stretch(ui,"skin4","rim",x,y,size,size,"5F574A")
 F.text(ui,x,y,size,size,"+",F.dim,size*.42,"CENTER")
end
-- The answer as a sign. size is its width.
function F.mark(ui,kind,cx,cy,size)
 piece(ui,"skin7","mark_"..kind,cx-size/2,cy-size/2,size/32)
end
local function fill(ui,x,y,w,h,color,alpha)
 if w>.5 then return F.stretch(ui,"skin5","gloss",x,y,w,h,color,alpha) end
end
F.fill=fill
local shade={up="3FD14A",down="E5503C",same="F0A93A",none="8C857A"}
-- Zero in the middle. The lit part goes to the result, the dim part shows its margin.
function F.gauge(ui,x,y,w,h,kind,delta,margin,full)
 local middle=x+w/2
 local function at(v) return math.max(x+1,math.min(x+w-1,middle+v/full*(w/2-1))) end
 nine(ui,"skin4","bar",x,y,w,h,{4,4},1)
 local a,b=math.min(middle,at(delta)),math.max(middle,at(delta))
 local low,high=at(delta-(margin or 0)),at(delta+(margin or 0))
 fill(ui,a,y+1,b-a,h-2,shade[kind])
 fill(ui,low,y+1,math.min(high,a)-low,h-2,shade[kind],.38);fill(ui,math.max(low,b),y+1,high-math.max(low,b),h-2,shade[kind],.38)
 local s=(h+12)/30
 piece(ui,"skin6","tick",middle-7*s,y+h/2-17*s,s)
end
-- live: the bar follows the running simulation between two drawings.
function F.timer(ui,x,y,w,h,part,live)
 nine(ui,"skin4","bar",x,y,w,h,{4,4},1)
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
 if high-low>.2 then F.stretch(ui,"skin3","wedge",x,base-high,w,high-low,color,alpha,h1>h2) end
end
