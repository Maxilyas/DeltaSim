-- The material of the Sanctuary windows: engraved gold, leather, parchment and cut stones.
-- Only drawing commands. The pieces and their places come from ForgeAtlas.lua.
local S,A=DeltaSim,DeltaSimForge
local F={}
S.forge=F
F.gold,F.ink,F.dim="FFD873","F8ECD2","D3BC95"
F.tone={up="86EE5A",down="FF8A6E",same="FFCB55",none="C3CBD3"}
-- The same meanings, dark enough to be read on parchment.
F.paper={ink="2E1605",soft="5A3511",up="1C6410",down="96190F",same="7A4A00",none="4B4238"}
F.stone={up="green",down="red",same="amber",none="teal"}
local function piece(ui,k,name,x,y,scale,color,alpha)
 local p=A[name]
 return ui.add(k,x,y,p[5]*(scale or 1),p[6]*(scale or 1),{crop={p[1],p[2],p[3],p[4]},color=color,alpha=alpha})
end
F.piece=piece
-- Cut a piece in nine: corners keep their shape, the rest stretches. l, t, r, b are the sizes of
-- the corners inside the piece, scale is what they become on screen.
local function nine(ui,k,name,x,y,w,h,m,scale,color,alpha)
 local p=A[name]
 local l,t,r,b=m[1],m[2],m[3] or m[1],m[4] or m[2]
 scale=math.min(scale or 1,w/(l+r),h/(t+b))
 local ux,uy=(p[2]-p[1])/p[5],(p[4]-p[3])/p[6]
 local cols={{0,l*scale,p[1],p[1]+l*ux},{l*scale,w-(l+r)*scale,p[1]+l*ux,p[2]-r*ux},{w-r*scale,r*scale,p[2]-r*ux,p[2]}}
 local rows={{0,t*scale,p[3],p[3]+t*uy},{t*scale,h-(t+b)*scale,p[3]+t*uy,p[4]-b*uy},{h-b*scale,b*scale,p[4]-b*uy,p[4]}}
 for _,c in ipairs(cols) do
  for _,q in ipairs(rows) do
   if c[2]>.01 and q[2]>.01 then ui.add(k,x+c[1],y+q[1],c[2],q[2],{crop={c[3],c[4],q[3],q[4]},color=color,alpha=alpha}) end
  end
 end
end
F.nine=nine
-- A ground that repeats every 256 units.
function F.leather(ui,k,x,y,w,h,color)
 ui.add(k,x,y,w,h,{asset="forge_leather",wrap=true,crop={0,w/256,0,h/256},color=color})
end
function F.text(ui,x,y,w,h,text,color,size,align,lines)
 return ui.add("label",x,y,w,h,{text=tostring(text),color=color or F.ink,size=size or 14,align=align,shadow=true,lines=lines})
end
-- Ink on parchment throws no shadow.
function F.write(ui,x,y,w,h,text,color,size,align,lines)
 return ui.add("label",x,y,w,h,{text=tostring(text),color=color or F.paper.ink,size=size or 14,align=align,lines=lines})
end
-- ---- the window itself. SIDE is what the ornaments need outside the leather.
local SIDE,TOP,SCALE=14,20,.72
F.side,F.top=SIDE,TOP
-- skip leaves one corner bare for the medallion of the main window.
local function frame(ui,x0,y0,x1,y1,s,stone,skip)
 local across,down=(x1-x0)/s/32,(y1-y0)/s/32
 ui.add("skin4",x0,y0-16*s,x1-x0,48*s,{asset="forge_edgeh",wrap=true,crop={0,across,8/256,104/256}})
 ui.add("skin4",x0,y1-32*s,x1-x0,48*s,{asset="forge_edgeh",wrap=true,crop={0,across,136/256,232/256}})
 ui.add("skin4",x0-16*s,y0,48*s,y1-y0,{asset="forge_edgev",wrap=true,crop={8/256,104/256,0,down}})
 ui.add("skin4",x1-32*s,y0,48*s,y1-y0,{asset="forge_edgev",wrap=true,crop={136/256,232/256,0,down}})
 for _,c in ipairs({{"tl",x0,y0,16,16,1,1},{"tr",x1,y0,80,16,-1,1},{"bl",x0,y1,16,80,1,-1},{"br",x1,y1,80,80,-1,-1}}) do
  if c[1]~=skip then
   piece(ui,"skin5","corner_"..c[1],c[2]-c[4]*s,c[3]-c[5]*s,s)
   piece(ui,"skin7","stud_"..(stone or "teal"),c[2]+(c[6]*7-12)*s,c[3]+(c[7]*7-12)*s,s)
  end
 end
end
function F.window(ui,w,h,title,stone,plate,ground)
 local x0,y0,x1,y1=SIDE,TOP,w-SIDE,h-SIDE
 nine(ui,"skin1","glow",x0-12,y0-8,x1-x0+24,y1-y0+22,{32,32},.8,"000000",.8)
 F.leather(ui,"skin2",x0+5,y0+5,x1-x0-10,y1-y0-10,ground or "8A7F78")
 frame(ui,x0,y0,x1,y1,SCALE,stone)
 plate=plate or 190
 nine(ui,"skin6","plate",(w-plate)/2,y0-18,plate,43,{34,27},.8)
 F.text(ui,(w-plate)/2+26,y0-15,plate-52,34,title,F.gold,15,"CENTER")
end
-- The main window: the same frame at full size, with the medallion of DeltaSim.
F.main={w=1128,h=768,x=24,y=26,right=1104,bottom=750}
function F.great(ui,title)
 local m=F.main
 nine(ui,"skin1","glow",m.x-18,m.y-12,m.right-m.x+36,m.bottom-m.y+26,{32,32},1,"000000",.85)
 F.leather(ui,"skin2",m.x+8,m.y+8,m.right-m.x-16,m.bottom-m.y-16,"8A7F78")
 frame(ui,m.x,m.y,m.right,m.bottom,1,"teal","tl")
 piece(ui,"skin7","medal",m.x+34-58,m.y+34-56,1)
 nine(ui,"skin6","plate",(m.w-260)/2,m.y-22,260,54,{34,27},1)
 F.text(ui,(m.w-200)/2,m.y-18,200,42,title,F.gold,20,"CENTER")
end
function F.rule(ui,x,y,w)
 local p=A.line
 for _,q in ipairs({{x,w/2-22},{x+w/2+22,w/2-22}}) do ui.add("skin5",q[1],y-4,q[2],8,{crop={p[1]+.002,p[2]-.002,p[3],p[4]},alpha=.8}) end
 piece(ui,"skin5","jewel",x+w/2-18,y-14,1)
end
function F.switch(ui,x,y,on,fn,tip)
 piece(ui,"skin5",on and "switch_on" or "switch_off",x,y,1)
 return ui.hit(x,y,62,38,fn,tip)
end
-- A picture with a gold border and no leather.
function F.picture(ui,x,y,w,h,asset,crop)
 ui.add("skin3",x,y,w,h,{asset=asset,crop=crop or {0,1,0,1}})
 nine(ui,"skin4","panel_hot",x-4,y-4,w+8,h+8,{28,28},1)
end
function F.button(ui,x,y,w,h,text,fn,kind,tip,size)
 local s=h/44
 nine(ui,"skin5","button_"..(kind or "dark"),x-5*s,y-5*s,w+10*s,h+12*s,{13,14,13,18},s)
 local letter=text=="×" and h*.7 or size or math.min(14,h*.48)
 -- Dark letters on gold throw no shadow.
 if kind=="gold" then F.write(ui,x+3,y,w-6,h,text,"2B1503",letter,"CENTER")
 elseif text~="" then F.text(ui,x+3,y,w-6,h,text,kind=="red" and "FFE7A6" or F.ink,letter,"CENTER") end
 return ui.hit(x,y,w,h,fn,tip)
end
function F.panel(ui,x,y,w,h,color,hot)
 if hot then nine(ui,"skin1","glow",x-10,y-10,w+20,h+20,{32,32},.6,"FFB347",.75) end
 F.leather(ui,"skin3",x+1,y+1,w-2,h-2,color or "C9B7A8")
 nine(ui,"skin4",hot and "panel_hot" or "panel",x-4,y-4,w+8,h+8,{28,28},1)
end
-- An item in its gold rim, with the colour of its quality.
function F.slot(ui,x,y,size,item,color)
 local s=size/46
 ui.icon(x+2*s,y+2*s,size-4*s,item)
 piece(ui,"skin6","rim",x-10*s,y-10*s,s)
 if color then piece(ui,"skin6","quality",x-10*s,y-10*s,s,color) end
end
-- The answer as a stone. size is the width of its gold setting.
function F.gem(ui,kind,cx,cy,size)
 local small=size<44
 local p=small and "gems_" or "gem_"
 local s=size/(small and 30 or 92)
 local half=(small and 20 or 58)*s
 piece(ui,"skin7",p..kind,cx-half,cy-half,s)
end
local function well(ui,x,y,w,h) nine(ui,"skin4","bar",x-8*h/12,y-8*h/12,w+16*h/12,h+16*h/12,{14,14},h/12) end
local function fill(ui,x,y,w,h,color,alpha)
 if w>.5 then
  local p=A.gloss
  ui.add("skin5",x,y,w,h,{crop={p[1]+.002,p[2]-.002,p[3]+.001,p[4]-.001},color=color,alpha=alpha})
 end
end
local shade={up="4CC03A",down="DB4630",same="E5A228",none="8C98A4"}
-- Zero in the middle. The lit part goes to the result, the dim part shows its margin.
function F.gauge(ui,x,y,w,h,kind,delta,margin,full)
 local middle=x+w/2
 local function at(v) return math.max(x,math.min(x+w,middle+v/full*w/2)) end
 well(ui,x,y,w,h)
 local a,b=math.min(middle,at(delta)),math.max(middle,at(delta))
 local low,high=at(delta-(margin or 0)),at(delta+(margin or 0))
 fill(ui,a,y,b-a,h,shade[kind])
 fill(ui,low,y,math.min(high,a)-low,h,shade[kind],.38);fill(ui,math.max(low,b),y,high-math.max(low,b),h,shade[kind],.38)
 piece(ui,"skin6","tick",middle-7*h/12,y-11*h/12,h/12)
 piece(ui,"skin7","marker_"..(kind=="none" and "same" or kind),at(delta)-20*h/14,y+h/2-20*h/14,h/14)
end
-- live: the bar follows the running simulation between two drawings, so it carries no spark.
function F.timer(ui,x,y,w,h,part,live)
 well(ui,x,y,w,h)
 part=math.max(0,math.min(1,part))
 if live then
  local p=A.gloss
  ui.add("skin5",x,y,math.max(1,w*part),h,{crop={p[1]+.002,p[2]-.002,p[3]+.001,p[4]-.001},color="FFC94D",progressBar=w});return
 end
 fill(ui,x,y,w*part,h,"FFC94D")
 if part>0 and part<1 then piece(ui,"skin6","spark",x+w*part-8*h/20,y-4*h/20-h*.2,h/20) end
end
function F.parchment(ui,x,y,w,h)
 local m=36
 local function cut(v,size) return {{0,m,0,m/256},{m,size-2*m,m/256,1-m/256},{size-m,m,1-m/256,1}} end
 for _,c in ipairs(cut(x,w)) do for _,q in ipairs(cut(y,h)) do
  ui.add("skin3",x+c[1],y+q[1],c[2],q[2],{asset="forge_parchment",crop={c[3],c[4],q[3],q[4]}})
 end end
end
-- One choice on the parchment. The one put forward is lit and rimmed with gold.
function F.card(ui,x,y,w,h,hot)
 if hot then
  nine(ui,"skin4","glow",x-14,y-14,w+28,h+28,{32,32},.8,"FFC23A",.9)
  ui.add("skin5",x,y,w,h,{asset="forge_page",crop={0,math.min(1,w/160),0,math.min(1,h/240)}})
  nine(ui,"skin6","gilt",x-4,y-4,w+8,h+8,{16,16},1)
 else nine(ui,"skin4","ink",x-4,y-4,w+8,h+8,{16,16},1) end
end
function F.ribbon(ui,x,y,w,text)
 nine(ui,"skin7","ribbon",x,y,w,46,{34,28},46/56)
 F.text(ui,x+22,y+3,w-44,29,text,"FFE9A8",14,"CENTER")
end
