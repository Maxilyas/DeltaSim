-- Helpers shared by the sessions of tests/display.py. Loaded after the addon files.
printed={}
echo=print
function print(...)
 local parts={}
 for i=1,select("#",...) do parts[i]=tostring((select(i,...)));mockWritten(parts[i]) end
 printed[#printed+1]=table.concat(parts," ")
end
-- Every simulated fight of the three classes goes through this function.
engineCalls=0
local fight=DeltaSimEngine.RunIteration
DeltaSimEngine.RunIteration=function(...) engineCalls=engineCalls+1;return fight(...) end
function serialize(v)
 local t=type(v)
 if t=="string" then return string.format("%q",v) end
 if t=="boolean" or t=="nil" then return tostring(v) end
 if t=="number" then return string.format("%.17g",v) end
 assert(t=="table" and not getmetatable(v),"cannot serialize "..t)
 local s={"{"}
 for k,x in pairs(v) do s[#s+1]="["..serialize(k).."]="..serialize(x).."," end
 s[#s+1]="}"
 return table.concat(s)
end
-- First path where two values differ, for a readable failure.
function difference(a,b,path)
 path=path or "value"
 if type(a)~="table" or type(b)~="table" then
  if a==b then return nil end
  return path.." : "..tostring(a).." vs "..tostring(b)
 end
 for k,v in pairs(a) do
  local d=difference(v,b[k],path.."."..tostring(k))
  if d then return d end
 end
 for k in pairs(b) do if a[k]==nil then return path.."."..tostring(k).." : nil vs "..tostring(b[k]) end end
 return nil
end
-- Click the control that carries this label, or whose tooltip starts with it, wherever the view puts it.
function press(text)
 local list=DeltaSim.layout()
 for _,l in ipairs(list) do
  if l.k=="label" and l.text==text then
   local x,y=l.x+l.w/2,l.y+l.h/2
   for _,c in ipairs(list) do if c.k=="hit" and c.fn and x>=c.x and x<c.x+c.w and y>=c.y and y<c.y+c.h then clickAt(x,y);return end end
  end
 end
 for _,c in ipairs(list) do
  if c.k=="hit" and c.fn and (c.tip or ""):sub(1,#text)==text then clickAt(c.x+c.w/2,c.y+c.h/2);return end
 end
 error("no control named "..text,2)
end
-- Color of the first label on screen that contains the text.
function seen(text)
 DeltaSim.Draw()
 assert(not DeltaSim.lastDrawError,DeltaSim.lastDrawError)
 for _,cmd in ipairs(DeltaSim.layout()) do
  if cmd.k=="label" and cmd.text:find(text,1,true) then return cmd.color end
 end
end
-- How many times the player was told that the nine tabs are gone.
function notices()
 local n=0
 for _,line in ipairs(printed) do if line:find(DeltaSim.texts["display.notice"],1,true) then n=n+1 end end
 return n
end
