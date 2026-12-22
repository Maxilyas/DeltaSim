-- What this character has already killed, to know which dungeons and raids are within reach.
-- Two readings of the client, both about the player only: the Statistics tab of the character
-- window, which remembers fights from before the addon, and the end of each encounter since.
local S,D,I=DeltaSim,DeltaSimSources,DeltaSim.insights
local K={zones={},read=false}
S.kills=K
local function call(f,...)
 if type(f)~="function" then return end
 local r={pcall(f,...)}
 if not r[1] then return end
 for j=2,4 do if issecretvalue and issecretvalue(r[j]) then return end end
 return r[2],r[3],r[4]
end
-- "The Deadmines" and "Deadmines", "Onyxia’s Lair" and "Onyxia's Lair" are the same place. The
-- client lowers no accented letter here, so the first letter of a name is lowered by hand.
local accents={["É"]="é",["È"]="è",["Ê"]="ê",["À"]="à",["Â"]="â",["Î"]="î",["Ô"]="ô",["Û"]="û",["Ç"]="ç",["Œ"]="œ"}
local function plain(text)
 text=tostring(text):lower():gsub("’","'")
 for up,low in pairs(accents) do text=text:gsub(up,low) end
 for _,article in ipairs({"^the ","^les ","^le ","^la ","^l'"}) do text=text:gsub(article,"") end
 return (text:gsub("[%p%s]+"," "):gsub("^ ",""):gsub(" $",""))
end
K.plain=plain
local places,bosses
-- Names of the instances and of their bosses, in the language of the client and in English.
local function names()
 if places then return end
 places,bosses={},{}
 for zone in pairs(D.kind) do
  for _,name in ipairs({D.zones[zone] or "",I.zone(zone) or ""}) do if name~="" then places[plain(name)]=zone end end
 end
 for _,list in pairs(D.items) do
  for _,src in ipairs(list) do
   local zone=S.goals and S.goals.zone(src[2]) or src[2]
   if src[1]<=2 and D.kind[zone] and src[3]~="Trash" and src[3]~="Multiple NPCs" and src[3]~="Tribute" then
    local name=plain(src[3])
    -- A name shared by two places proves neither.
    if bosses[name]~=nil and bosses[name]~=zone then bosses[name]=false elseif bosses[name]==nil then bosses[name]=zone end
   end
  end
 end
end
-- "Edwin VanCleef kills (Deadmines)": the place is written between brackets. Without it, a boss
-- known to drop something names its own place.
function K.match(text)
 names()
 local inside=text:match("%(([^()]+)%)%s*$")
 if inside then
  inside=plain(inside)
  if places[inside] then return places[inside] end
  -- "Mortemines" for "Les Mortemines", "Temple englouti" for a longer name. Short words prove nothing.
  local found
  for name,zone in pairs(places) do
   if #inside>=7 and #name>=7 and (name:find(inside,1,true) or inside:find(name,1,true)) then
    if found and found~=zone then return end
    found=zone
   end
  end
  if found then return found end
 end
 local line=" "..plain(text).." "
 for name,where in pairs(bosses) do
  if where and #name>5 and line:find(" "..name.." ",1,true) then return where end
 end
end
local function add(zone,name,count)
 zone=S.goals and S.goals.zone(zone) or zone
 local z=K.zones[zone] or {bosses=0,kills=0,names={}}
 K.zones[zone]=z
 local old=z.names[name]
 if not old then z.bosses=z.bosses+1 end
 if not old or count>old then z.kills=z.kills+count-(old or 0);z.names[name]=count end
end
-- The short name of a boss: what stands before the word of the statistic and its bracket.
local function boss(text) return plain((text:gsub("%s*%b()%s*$",""))) end
-- Read every line of the Statistics tab once. pause lets a long list span several frames.
function K.scan(pause)
 names()
 K.zones={}
 local list=call(GetStatisticsCategoryList)
 for _,category in pairs(type(list)=="table" and list or {}) do
  local n=call(GetCategoryNumAchievements,category)
  for j=1,type(n)=="number" and n or 0 do
   local quantity,_,id=call(GetStatistic,category,j)
   local value=tonumber(quantity)
   if value and value>0 and id then
    local _,name=call(GetAchievementInfo,id)
    local zone=type(name)=="string" and K.match(name)
    if zone then add(zone,boss(name),value) end
   end
   if pause then pause() end
  end
 end
 -- What the addon saw itself. The names differ from those above, so each zone keeps the larger count.
 for zone,seen in pairs(S.state and S.state.kills or {}) do
  local z=K.zones[zone]
  local n,total=0,0
  for _,count in pairs(seen) do n=n+1;total=total+count end
  if not z then K.zones[zone]={bosses=n,kills=total,names=seen}
  else z.bosses=math.max(z.bosses,n);z.kills=math.max(z.kills,total) end
 end
 K.read=true
end
function K.zone(zone) return K.zones[zone] end
-- Is there any raid boss, any dungeon boss?
function K.any(kind)
 for zone,z in pairs(K.zones) do if D.kind[zone]==kind and z.bosses>0 then return true end end
 return false
end
-- Where the player stands. The name of the instance is compared in both languages.
local function here()
 local name=call(GetInstanceInfo)
 if type(name)~="string" or name=="" then return end
 names()
 return places[plain(name)]
end
function K.record(name,zone)
 if not S.state or type(name)~="string" then return end
 zone=zone or here() or K.match(name)
 if not zone then return end
 local all=S.state.kills or {};S.state.kills=all
 local seen=all[zone] or {};all[zone]=seen
 name=plain(name);seen[name]=(seen[name] or 0)+1
 local z=K.zones[zone]
 local n,total=0,0
 for _,count in pairs(seen) do n=n+1;total=total+count end
 if not z then K.zones[zone]={bosses=n,kills=total,names=seen} else z.bosses=math.max(z.bosses,n);z.kills=z.kills+1 end
 if S.goals then S.goals.progressed() end
end
local frame=CreateFrame("Frame")
frame:RegisterEvent("ENCOUNTER_END")
frame:SetScript("OnEvent",function(_,_,_,name,_,_,success)
 if (success==1 or success==true) and not (issecretvalue and issecretvalue(name)) then K.record(name) end
end)
