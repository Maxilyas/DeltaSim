-- Which engine is in place. The Shaman casts or strikes, the Druid is a moonkin or a cat: such a class has one engine for each
-- way to play (class.engines, a name for each role). The files of an engine were written for a class that has only one: when they
-- load, they replace the same functions (DeltaSimProfiles, DeltaSimEngine) and the same rows (DeltaSimCatalog, DeltaSimItems).
-- So each engine finds the stage as it was before the first one, what it puts there is kept apart, and the role of the player
-- says which one is in place (Roles.lua). A class with one engine keeps it for ever: nothing below changes anything for it.
-- docs/CLASSES.md
local class=DeltaSimClasses and DeltaSimClasses.active
local G={}
DeltaSimStage=G
if not class or not class.engines then
 function G.enter(name) return class~=nil and class.engine==name end
 function G.play() return false end
 function G.over(t,word,make) t[word]=make(t[word]) end
 return
end
local S,M,db,I,info=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimItems,DeltaSimEffectInfo
local owners={M,DeltaSimEngine,db,I,info,class,S.language}
-- What the files edit instead of replacing it: each engine has its own copy.
local edited={{M,"raid"},{M,"buffGroups"},{db,"sets"},{db,"buffs"},{db,"consumes"},{I,"items"},{I,"enchants"},{I,"sets"}}
for word in pairs(info) do edited[#edited+1]={info,word} end
local GONE={}
local before,kept={},{} -- the stage without an engine, then what each engine changed there
local on
local function copy(t)
 if type(t)~="table" then return t end
 local out={}
 for k,v in pairs(t) do out[k]=v end
 return out
end
local function deep(t)
 if type(t)~="table" then return t end
 local out={}
 for k,v in pairs(t) do out[k]=deep(v) end
 return out
end
-- The drinks are many and an engine changes a few of them: once its files are read, the others are the rows of everybody again.
local function same(a,b)
 if type(a)~="table" or type(b)~="table" then return a==b end
 for k,v in pairs(a) do if not same(v,b[k]) then return false end end
 for k in pairs(b) do if a[k]==nil then return false end end
 return true
end
local function share(mine,all) for id,row in pairs(mine) do if same(row,all[id]) then mine[id]=all[id] end end end
local function leave()
 if not on then return end
 if not kept[on] then
  share(db.consumes,before[3].consumes)
  local own={}
  for j,t in ipairs(owners) do
   own[j]={}
   for k,v in pairs(t) do if before[j][k]~=v then own[j][k]=v end end
   for k in pairs(before[j]) do if t[k]==nil then own[j][k]=GONE end end
  end
  kept[on]=own
 end
 for j,t in ipairs(owners) do for k in pairs(kept[on][j]) do t[k]=before[j][k] end end
 on=nil
end
local function plays(name) for _,one in pairs(class.engines) do if one==name then return true end end return false end
-- Asked by each file of an engine before it does anything. The first one of an engine opens its place.
function G.enter(name)
 if on==name then return true elseif not plays(name) then return false end
 assert(not kept[name],"The files of an engine follow each other")
 leave()
 for j,t in ipairs(owners) do before[j]=before[j] or copy(t) end
 for _,q in ipairs(edited) do q[1][q[2]]=(q[1]==db and deep or copy)(q[1][q[2]]) end
 on=name
 class.engine=name
 -- The words that these files keep are written again when a language comes, and when they come back.
 local follow=before[#owners].follow
 function S.language.follow(fn) follow(function() if on==name then fn() end end) end
 return true
end
-- A file that comes after the engines and puts something of its own over one of their functions (Beta.lua) puts it over that of each:
-- make gets the function that was there and gives the one that takes its place.
function G.over(t,word,make)
 for j,owner in ipairs(owners) do if owner==t then
  for _,own in pairs(kept) do if own[j][word] then own[j][word]=make(own[j][word]) end end
 end end
 t[word]=make(t[word])
end
-- The engine of this role takes its place, the usual one for a role that has none. True when it was another one.
function G.play(role)
 local name=class.engines[role] or class.engines[class.first]
 if on==name and kept[name] then return false end
 leave()
 for j,t in ipairs(owners) do for k,v in pairs(kept[name][j]) do
  if k~="follow" then if v==GONE then t[k]=nil else t[k]=v end end
 end end
 on=name
 return true
end
