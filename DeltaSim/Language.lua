-- The language of the session: French for a French client, English for every other one, or the choice of the player
-- (settings, « Langue »). The files load before the saved variables: the texts are first those of the client, then
-- those of the saved choice once the client has read it (UI.lua, ADDON_LOADED). Nothing is drawn in between.
-- Texts.lua is the reference: a text that TextsEN.lua lacks stays in French, and tests/english.py fails.
DeltaSim=DeltaSim or {}
local S=DeltaSim
local G={list={},order={}}
S.language=G
-- One table for the whole session, filled again when the language changes: files may keep it.
S.texts={}
local users={}
local notes={}
-- known translates the notes that the data files hold in French.
function G.add(key,name,texts,known) G.list[key]=texts;notes[key]=known;G.order[#G.order+1]={key=key,name=name} end
function G.client()
 local ok,name=pcall(GetLocale)
 return ok and name=="frFR" and "fr" or "en"
end
function G.wanted()
 local own=type(DeltaSimDB)=="table" and DeltaSimDB.language
 return G.list[own] and own or G.client()
end
-- fn fills the words that a file keeps in a table of its own. Called now, and again if the language changes.
function G.follow(fn) users[#users+1]=fn;fn() end
-- What was said is forgotten first: those files read it again.
local heard={}
function G.again() heard={};for _,fn in ipairs(users) do fn() end end
-- A page asks for hundreds of sentences: said looks for each one once, until another role or another language speaks (Roles.lua).
function G.heard(key,said)
 local text=heard[key]
 if text==nil then text=said(key) or false;heard[key]=text end
 return text or nil
end
function G.speak()
 local key=G.wanted()
 if key==G.key then return end
 G.key=key
 local T=S.texts
 for k in pairs(T) do T[k]=nil end
 for k,v in pairs(G.list.fr) do T[k]=v end
 if key~="fr" then for k,v in pairs(G.list[key]) do T[k]=v end end
 G.again()
end
-- A character that nothing fights for hears other words wherever a sentence speaks of fights (Roles.lua).
function G.voice(key)
 local class=DeltaSimClasses and DeltaSimClasses.active
 if class and not class.engine then return S.texts["plain."..key] end
end
function S.text(key,...)
 local s=G.voice(key) or S.texts[key] or key
 if select("#",...)>0 then return string.format(s,...) end
 return s
end

-- ---- how each language writes numbers and joins words
local function french() return G.key=="fr" end
-- A number that is already written: "3.5" becomes "3,5" in French.
function S.comma(text) return french() and (text:gsub("%.",",")) or text end
-- The same for the numbers inside a sentence.
function S.numbers(text) return french() and (text:gsub("(%d)%.(%d)","%1,%2")) or text end
-- "1 055" or "1,055".
function S.whole(n)
 local text=tostring(math.floor(n+.5)):reverse():gsub("(%d%d%d)",french() and "%1 " or "%1,"):reverse()
 return (text:gsub("^[ ,]",""))
end
function S.percent(text) return S.comma(tostring(text))..(french() and " %" or "%") end
-- A number and what it counts: "+2 % de toucher" and "+2% hit", "+5 Agi" in both.
function S.count(number,label) return number..(not french() and label:find("^%%") and "" or " ")..label end
function S.quote(name) return S.text("quote",name) end
-- Does this number of things take the second form of a text? "1,5 coup" in French, "1.5 hits" in English. from: the
-- first French plural when it is not two, for a number that is written with one decimal.
function S.many(n,from)
 if french() then return n>=(from or 2) end
 return math.abs(n-1)>=.05
end
-- A name in the middle of a sentence: "main droite", "Main Hand".
function S.inside(name) return french() and (name:gsub("^%u",string.lower)) or name end
-- The type of a weapon, for a narrow cell. The name comes from the client.
function S.brief(name) return french() and name or (name:gsub("^Two%-[Hh]anded ","2H ")) end
-- "que un" is written "qu’un".
function S.elide(text) return french() and (text:gsub("que un ","qu’un "):gsub("de un ","d’un ")) or text end
-- The notes of the data files are in French (tools/effect_rules.py). English has them by their French text, then by
-- the form of the ones that hold numbers.
function S.note(text)
 if not text or french() then return text end
 local known=notes[G.key]
 if known[text] then return known[text] end
 for _,q in ipairs(known) do text=text:gsub(q[1],q[2]) end
 return text
end

-- ---- what the saved file keeps in words. A new language forgets the answers that can be made again, and says the
-- rest again. Without a word about it, a file is in French.
local function again(text,keys,old)
 for _,key in ipairs(keys) do if text==old[key] then return S.texts[key] end end
 return text
end
function G.renew(saved)
 local before=G.list[saved.spoken] and saved.spoken or "fr"
 saved.spoken=G.key~="fr" and G.key or nil
 if before==G.key then return end
 local old=setmetatable({},{__index=function(_,k) return G.list[before][k] or G.list.fr[k] end})
 for _,state in pairs(type(saved.characters)=="table" and saved.characters or {}) do
  state.lootMemo,state.plannerMemo,state.sixty=nil,nil,nil
  for _,seen in ipairs(state.bankSeen or {}) do seen.origin=nil end
  for _,r in ipairs(state.reviews or {}) do
   r.label=again(r.label,{"review.session","review.manual","review.fight"},old)
   r.model,r.sd,r.n,r.predicted,r.reference,r.scenario,r.warn,r.advice=nil,nil,nil,nil,nil,nil,nil,nil
  end
  if type(state.goal)=="table" then state.goal.name=again(state.goal.name,{"goal.quests","goal.party","goal.shop","goal.auction","goal.world","goal.craft","goal.honor"},old) end
  local road=state.road
  if type(road)=="table" then
   road.name=again(road.name,{"road.own","road.mine"},old)
   for key,text in pairs(G.list.fr) do if key:find("^build%.") and road.name==old[key] then road.name=S.texts[key];break end end
  end
 end
end
