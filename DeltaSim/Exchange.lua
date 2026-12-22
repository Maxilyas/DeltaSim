-- An outfit as text: the format that wowsims.com reads (Import, Addon) and the one it writes
-- (Export, JSON), plus a weight string for Pawn. Read from ui/features/import-export of WoWSims.
local S,M,db,C=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimCharacter
local X={}
S.exchange=X
-- The seventeen places in the order of the simulator.
local order={1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18}
local races={Human="Human",Dwarf="Dwarf",NightElf="Night Elf",Gnome="Gnome",Orc="Orc",Undead="Undead",Troll="Troll",
 HighOrderSkyborne="High Order Skyborne",WindshaperSkyborne="Windshaper Skyborne"}

-- ---- JSON, only what these two formats need
local function quote(s) return '"'..tostring(s):gsub('[%c"\\]',function(c) return string.format("\\u%04x",c:byte()) end)..'"' end
local function read(text)
 local at=1
 local value
 local function skip() at=text:find("[^ \t\r\n]",at) or #text+1 end
 local function fail() error("json",0) end
 local function word()
  local out={}
  at=at+1
  while true do
   local a=text:find('["\\]',at) or fail()
   out[#out+1]=text:sub(at,a-1)
   if text:sub(a,a)=='"' then at=a+1;return table.concat(out) end
   local e=text:sub(a+1,a+1)
   if e=="u" then
    local n=tonumber(text:sub(a+2,a+5),16) or fail()
    out[#out+1]=n<128 and string.char(n) or "?";at=a+6
   else out[#out+1]=({n="\n",t="\t",r="\r",b="",f=""})[e] or e;at=a+2 end
  end
 end
 local function list(close,one)
  local t={}
  at=at+1;skip()
  if text:sub(at,at)==close then at=at+1;return t end
  local n=0
  while true do
   n=n+1;one(t,n);skip()
   local c=text:sub(at,at);at=at+1
   if c==close then return t,n elseif c~="," then fail() end
  end
 end
 local depth=0
 function value()
  skip()
  depth=depth+1
  if depth>40 then fail() end
  local c=text:sub(at,at)
  local v
  if c=="{" then
   v=list("}",function(t)
    skip()
    if text:sub(at,at)~='"' then fail() end
    local k=word();skip()
    if text:sub(at,at)~=":" then fail() end
    at=at+1;t[k]=value()
   end)
  elseif c=="[" then
   local count
   v,count=list("]",function(t,n) t[n]=value() end)
   v.count=count or 0
  elseif c=='"' then v=word()
  else
   local token=text:match("^[%w%+%-%.]+",at) or fail()
   at=at+#token
   if token=="null" then v=nil elseif token=="true" then v=true elseif token=="false" then v=false
   else v=tonumber(token);if not v then fail() end end
  end
  depth=depth-1
  return v
 end
 return value()
end
function X.decode(text)
 local ok,v=pcall(read,text or "")
 return ok and type(v)=="table" and v or nil
end

-- ---- out
function X.export(b)
 local items={}
 for j,slot in ipairs(order) do
  local id=b.gear[slot]
  if id then
   local one='{"id":'..id
   if b.ench[slot] then one=one..',"enchant":'..b.ench[slot] end
   if b.suffix[slot] then one=one..',"randomSuffix":'..b.suffix[slot] end
   items[j]=one.."}"
  else items[j]="null" end
 end
 return '{"class":'..quote(S.class.key:lower())..',"race":'..quote(races[b.race] or b.race)..',"level":'..(b.level or 60)..',"flavor":"forever","talents":'..quote(C.TalentString(b.talents))
  ..',"gear":{"items":['..table.concat(items,",").."]}}"
end

-- ---- in. Returns a sheet part and a report of what was read, or nothing and a reason.
local function find(t) return t.gear or t.equipment or type(t.player)=="table" and (t.player.equipment or t.player.gear) or nil end
function X.import(text)
 local t=X.decode(text)
 if not t then return nil,S.text("trade.unreadable") end
 local player=type(t.player)=="table" and t.player or t
 local class=tostring(player.class or ""):lower():gsub("^class","")
 if class~="" and class~=S.class.key:lower() then return nil,S.text("trade.otherClass") end
 local gear=find(t)
 local items=type(gear)=="table" and type(gear.items)=="table" and gear.items
 local code=player.talentsString or player.talents
 if not items and type(code)~="string" then return nil,S.text("trade.nothing") end
 local out={read=0,unknown=0,enchants=0}
 if items then
  out.gear,out.ench,out.suffix={},{},{}
  local spare={}
  local function put(slot,q)
   out.gear[slot]=q.id;out.read=out.read+1
   local suffix=tonumber(q.randomSuffix)
   if suffix and suffix~=0 and db.suffixes[suffix] then out.suffix[slot]=suffix end
   local enchant=tonumber(q.enchant)
   if enchant and enchant~=0 then
    out.ench[slot]=enchant
    if not M.enchant(out,slot) then out.ench[slot]=nil;out.enchants=out.enchants+1 end
   end
  end
  for j=1,items.count or 0 do
   local q=items[j]
   local id=type(q)=="table" and tonumber(q.id)
   if id and id~=0 then
    q.id=id
    local i=db.items[id]
    -- A list with holes keeps its places. Otherwise the kind of the piece decides.
    if not i then out.unknown=out.unknown+1
    elseif order[j] and M.fits(i,order[j]) and not out.gear[order[j]] then put(order[j],q)
    else spare[#spare+1]=q end
   end
  end
  for _,q in ipairs(spare) do
   for _,slot in ipairs(order) do if not out.gear[slot] and M.fits(db.items[q.id],slot) then put(slot,q);break end end
  end
  if out.read==0 then return nil,S.text("trade.nothing") end
 end
 if type(code)=="string" and code~="" and code~="--" then
  local talents=C.ParseTalentString(code)
  if talents and M.points(talents)>0 and M.validTalents(talents) then out.talents=talents end
 end
 return out
end

-- ---- an outfit in short, "1=19984/1508,2=15411//12": place, piece, enchant, suffix. Two outfits are the same one
-- when these lines are, and one of them fits in the saved file (History.lua).
function X.pack(o)
 local list={}
 for _,slot in ipairs(M.slots) do
  local id,ench,suffix=o.gear[slot],(o.ench or {})[slot],(o.suffix or {})[slot]
  if id then list[#list+1]=slot.."="..id..((ench or suffix) and "/"..(ench or "") or "")..(suffix and "/"..suffix or "") end
 end
 return table.concat(list,",")
end
function X.unpack(text)
 local o={gear={},ench={},suffix={}}
 for slot,id,rest in tostring(text):gmatch("(%d+)=(%d+)([^,]*)") do
  local ench,suffix=rest:match("^/(%d*)/?(%d*)$")
  slot=tonumber(slot)
  o.gear[slot],o.ench[slot],o.suffix[slot]=tonumber(id),tonumber(ench or ""),tonumber(suffix or "")
 end
 return o
end
-- The same with the talents and the way of playing: what a number was measured on.
function X.sign(o)
 local play={}
 for k,v in pairs(o.options or {}) do play[#play+1]=k.."="..tostring(v) end
 table.sort(play)
 return X.pack(o).."|"..(o.talents and C.TalentString(o.talents) or "").."|"..table.concat(play,",")
end

-- ---- weights for Pawn, in the names it knows. Rates are per percent, as its tooltip lines read.
local pawn={["Puissance d'attaque"]="Ap",["PA à distance"]="Rap",["Agilité"]="Agility",["Force"]="Strength",["Critique"]="CritRating",["Toucher"]="HitRating",
 ["Expertise"]="ExpertiseRating",["Hâte"]="HasteRating",["Puissance des sorts"]="SpellDamage"}
function X.pawn(weights,name)
 local out={}
 for _,w in ipairs(weights or {}) do
  local key=pawn[w.name]
  if key and w.value>0 then out[key]=w.value end
 end
 -- A piece with "+X attack power" gives as much ranged attack power, and Pawn reads one line only.
 if out.Rap then out.Ap=(out.Ap or 0)+out.Rap end
 for _,key in ipairs({"Ap","Rap","Agility","Strength","SpellDamage","CritRating","HitRating","ExpertiseRating","HasteRating"}) do
  if out[key] then out[#out+1]=key.."="..string.format("%.3f",out[key]) end
 end
 if #out==0 then return end
 return '( Pawn: v1: "DeltaSim '..(name or S.text("class."..S.class.key))..'": Class='..S.class.key:sub(1,1)..S.class.key:sub(2):lower()..", "..table.concat(out,", ").." )"
end
