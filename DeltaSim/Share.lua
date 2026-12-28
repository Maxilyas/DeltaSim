-- One sentence about an answer, written in the chat line of the player. Nothing is ever sent from here: Enter sends it,
-- Escape forgets it. The client opens that line with ChatFrameUtil.OpenChat and adds to an open one with Insert, as it
-- does for its own links (ChatFrameUtil.lua, LinkItem). A line holds 255 visible bytes (ChatFrameEditBox.xml).
local S,M=DeltaSim,DeltaSimProfiles
local F,T,V,B=S.native,S.text,S.verdict,S.bench
local H={LIMIT=255}
S.share=H
local function plain(v) return type(v)=="string" and not (issecretvalue and issecretvalue(v)) end
-- ---- the words
-- The server refuses a link that the client did not make: those of the client go as they are, everything else is text.
local LINK="^|c[^|]+|Hitem:[^|]+|h%[[^|]+%]|h|r$"
function H.link(id,own)
 if plain(own) and own:find(LINK) then return own end
 local get=C_Item and C_Item.GetItemInfo
 if type(get)=="function" then
  local ok,_,made=pcall(get,id)
  if ok and plain(made) and made:find(LINK) then return made end
 end
 return ((S.names.of(id) or "?"):gsub("|",""))
end
local function worn(slot,id)
 local ok,link=pcall(GetInventoryItemLink,"player",slot)
 return H.link(id,ok and S.live.gear[slot]==id and link or nil)
end
-- A name typed by the player, or given by the game: no code of the client in it, and no more than sixty bytes.
local function short(text)
 text=text:gsub("|",""):gsub("%s+"," ")
 if #text<=60 then return text end
 local out=""
 for c in text:gmatch("[%z\1-\127\194-\244][\128-\191]*") do if #out+#c>57 then break end;out=out..c end
 return out.."…"
end
-- What the reader sees of a text: the colours and the numbers of a link take no room in the line.
function H.visible(text) return (text:gsub("|c[^|]+|H[^|]+|h",""):gsub("|h|r","")) end
-- The sentence is in the language of the window: its reader is most often of the same country.
-- A gap and its margin. Whole numbers from ten on, as in the window, unless rounding let the margin catch up with the gap.
local function numbers(delta,margin)
 local gap=math.abs(delta)
 local function round(v) return tonumber(string.format("%.0f",v)) end
 local fine=gap<9.95 or margin and (round(gap)>round(margin))~=(gap>margin)
 local function write(v,sign) return S.written((string.format((sign and "%+" or "%")..(fine and ".1f" or ".0f"),v):gsub("%.0$",""))) end
 return write(delta,true).." "..S.unit,margin and margin>0 and write(math.max(.1,margin)) or nil
end
-- "en raid". The fight of the player's own is told by its length and its enemies.
local function fight(key)
 local c=S.context.current()
 key=key or c and c.key
 if key~="custom" then return key and T("tip.in."..key) or "" end
 local length=T("fight.seconds",c.duration)
 return c.targets>1 and T("share.many",length,c.targets,c.level) or T("share.one",length,c.level)
end
-- The same reading as the window: v has the gap, its margin, and what its answer leaves out. close is the sentence for
-- a gap inside its margin.
local function reading(what,v,where,close)
 local gap,margin=numbers(v.delta,v.margin)
 if S.ep then return T(v.partial and "share.pointsPart" or "share.points",what,gap) end
 if v.delta==0 or not margin then return T("share.equal",what,where) end
 if v.partial then return T("share.partial",what,gap,where,margin) end
 if math.abs(v.delta)<=v.margin then return T(close,what,where,gap,margin) end
 return T(v.least and "share.least" or "share.gap",what,gap,where,margin)
end
local function sign(text) return text.." "..T("share.sign") end

-- ---- the three sentences
-- A piece: r is a line of its verdict, pick is {id=,link=}. Nothing to say while there is no answer.
function H.can(r) return V.answer(r)~="none" and (not r.delta or r.settled) or false end
function H.piece(r,pick)
 if not H.can(r) then return end
 local old=r.old and r.old.id
 local what=H.link(pick.id,pick.link)
 if old then what=T("share.versus",what,worn(r.slot,old)) end
 if not r.facts then return sign(reading(what,r,fight(),"share.close")) end
 -- Below level 60: what changes, statistic by statistic, as many as the line can hold.
 local head=T("share.facts",what,S.live.level)
 local list=""
 for _,fact in ipairs(r.facts) do
  local more=(list=="" and "" or ", ")..S.facts.cell(fact).text
  if #H.visible(head)+#list+#more+#T("share.sign")+8>H.LIMIT then list=list.."…";break end
  list=list..more
 end
 if list=="" then list=T("share.nothing") end
 return sign(head.." "..list..".")
end
local function firm(v) return v and not v.same and (S.ep or v.n>=B.firm) or false end
H.ready=firm
-- An outfit of the workshop, in the fight of the bar or in the one of place. Then the pieces that carry the gap.
function H.outfit(row,place)
 local v=place and place.value or row.value
 if not firm(v) then return end
 local name=row.trial and T("share.trial") or row.read and short(row.name) or T("share.outfit",S.quote(short(row.name)))
 -- Read without them, the gap would be the one of the pieces.
 if row.talents then name=T("share.talents",name) end
 local face=B.face(v)
 local own=v.note and v.floor~=(v.delta>0 and "gain" or "loss")
 local text=reading(name,{delta=v.delta,margin=v.margin,partial=own or nil,least=v.note and not own or nil},fight(place and place.where),"share.near")
 if row.read and S.inspect.note(row.read) then text=text.." "..T("share.part") end
 if face~="up" or place then return sign(text) end
 local best={}
 for _,q in ipairs(row.parts or {}) do if not q.talents and row.shown.gear[q.slot] and firm(q.value) and B.face(q.value)=="up" then best[#best+1]=q end end
 table.sort(best,function(a,b) return a.value.delta>b.value.delta end)
 local names={}
 for j=1,math.min(2,#best) do names[j]=H.link(row.shown.gear[best[j].slot]).." ("..numbers(best[j].value.delta,best[j].value.margin):gsub(" [^ ]*$","")..")" end
 if #best>0 and #row.parts>1 then
  local more=text.." "..T("share.mostly",table.concat(names,T("tip.and")))
  if #H.visible(sign(more))<=H.LIMIT then text=more end
 end
 return sign(text)
end
-- A real fight of the player, read by the counter of the game or typed in, or all those of a level.
function H.fight(r)
 -- What he healed is said with other words.
 local kind=r.heals and ".healed" or ""
 if r.fights then return sign(T("share.level"..kind,S.review.digits(r.dps),r.level,r.fights)) end
 local dps,length=S.review.digits(r.dps),T("fight.seconds",math.floor(r.duration+.5))
 -- A share of the estimate goes with what it compares: what he did while he fought, when that was a part of the fight (Review.lua, R.rate).
 local rate,known=S.review.rate(r)
 local part=known and r.model and r.model>0 and r.busy<r.duration
 if part then dps,length=S.review.digits(rate),T("fight.seconds",math.floor(r.busy+.5)) end
 local text=part and (r.boss and T("share.boss.part",short(r.label),dps,length) or T("share.fight.part",dps,length)) or r.manual and T("share.typed",dps,length) or r.boss and T("share.boss"..kind,short(r.label),dps,length) or T("share.fight"..kind,dps,length)
 if r.model and r.model>0 and not r.heals then text=text.." "..T("share.model",S.percent((r.bare and "%d–%d" or "%d"):format(math.floor(100*rate/r.model+.5),math.floor(100*r.dps/(r.bare or r.model)+.5)))) end
 return sign(text)
end

-- ---- into the chat line
function H.put(text)
 if not text then return false end
 local U=type(ChatFrameUtil)=="table" and ChatFrameUtil or {}
 local ok,line=pcall(U.GetActiveWindow or ChatEdit_GetActiveWindow or function() end)
 if ok and type(line)=="table" and line.Insert then
  ok=pcall(line.Insert,line,text)
  if line.SetFocus then pcall(line.SetFocus,line) end
 else
  local open=U.OpenChat or ChatFrame_OpenChat
  ok=type(open)=="function" and pcall(open,text)
 end
 S.message=T(ok and "share.done" or "share.none")
 return ok and true or false
end
-- One discreet control beside an answer. make gives the sentence when it is pressed.
function H.button(ui,x,y,make) F.button(ui,x,y,74,22,T("share.button"),function() H.put(make()) end,"dark",T("share.tip"),12) end
-- The same from a number, with the key that puts a link in the chat everywhere else.
function H.shift(make) return function() if IsShiftKeyDown and IsShiftKeyDown() then H.put(make()) end end end
