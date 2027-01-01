"""The auction house of the game with only what makes the character better (Auction.lua): the box, the numbers beside the prices, the parts that the
house sends one after the other, and what is never done. Add the names of the parts to run.

The house of the test does what the one of the client does (Blizzard_AuctionHouseBrowseResultsFrame.lua, Blizzard_AuctionHouseItemList.lua,
client 1.60.1.71619): a table of results filled by an event, read again by a list that asks for more when its end is near."""
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'tests'),str(root/'tools')]
import advice,beta,parallel

HOUSE=r'''
S=DeltaSim;M,L,db=DeltaSimProfiles,S.loot,DeltaSimCatalog
K=S.auction;local V,Q=S.verdict,S.guess
sent,bought,LINES=0,0,18
local market,given,querying,byGame={},0,nil,nil
PART,hasty,laid=50,0,0
C_AuctionHouse={
 GetBrowseResults=function() local t={};for j=1,given do t[j]=market[j] end;return t end,
 HasFullBrowseResults=function() return not querying and given>=#market end,
 IsThrottledMessageSystemReady=function() return not pending and not querying end,
 -- The list of the game asks without a look at that. The addon never does.
 RequestMoreBrowseResults=function() if pending or querying then hasty=hasty+1;assert(byGame,"asked before the last answer") end;sent=sent+1;pending=pending or 0 end,
}
for _,name in ipairs({"PlaceBid","ConfirmCommoditiesPurchase","StartCommoditiesPurchase","SendBrowseQuery","SendSearchQuery","SearchForItemKeys","ReplicateItems","PostItem","CancelAuction"}) do
 C_AuctionHouse[name]=function() bought=bought+1;error(name.." from the addon") end
end
-- Frames with only what this window uses.
local function region() local r={shown=true};function r:Show() self.shown=true end;function r:Hide() self.shown=false end;function r:SetText(t) self.text=t end
 for _,n in ipairs({"SetTexture","SetSize","SetTexCoord","SetFont","SetTextColor"}) do r[n]=function() end end;function r:SetPoint(...) self.point={...} end;return r end
local function line() local b={};function b:CreateTexture() self.sign=region();return self.sign end;function b:CreateFontString() self.word=region();return self.word end;return b end
local lines={};for j=1,LINES do lines[j]=line() end
AuctionHouseFrame=CreateFrame("Frame")
local host,list=CreateFrame("Frame"),{}
AuctionHouseFrame.BrowseResultsFrame=host;host.ItemList=list
host.browseResults={};host.visible=false
function host:IsVisible() return self.visible end
function host:HookScript(what,fn) self.hook=fn end
function host:UpdateBrowseResults(added)
 self.searched=true
 if added then for _,r in ipairs(added) do table.insert(self.browseResults,r) end else self.browseResults=C_AuctionHouse.GetBrowseResults() end
 list:SetRefreshCallback(not C_AuctionHouse.HasFullBrowseResults() and function(last)
  if C_AuctionHouse.HasFullBrowseResults() then list:SetRefreshCallback(nil) elseif #host.browseResults-last<30 then byGame=true;C_AuctionHouse.RequestMoreBrowseResults();byGame=nil end end or nil)
 if added then list:DirtyScrollFrame() else list.at=0;list:RefreshScrollFrame() end
end
list.at=0
function list:IsMouseOver() return mouseOn==true end
function host:SetSortOrder(order) self.order=order end
function list:SetRefreshCallback(fn) self.refreshCallback=fn end
function list:DirtyScrollFrame() self.dirty=true end
-- The same state again writes nothing, and a text of its own replaces the one of the state.
function list:SetState(state) if self.state==state then return end;self.state=state;self.said=state=="none" and "nobody sells any" or nil end
function list:SetCustomError(text) self:SetState("none");self.said=text end
function list:RefreshScrollFrame()
 self.dirty=false
 local n=#host.browseResults
 if n==0 then self:SetState(C_AuctionHouse.HasFullBrowseResults() and "none" or "pending");for _,b in ipairs(lines) do b.rowData=nil end;return end
 self:SetState("results");laid=laid+1
 for j,b in ipairs(lines) do b.rowData=host.browseResults[self.at+j] end
 self:CallRefreshCallback()
end
function list:CallRefreshCallback() if self.refreshCallback then self.refreshCallback(math.min(#host.browseResults,self.at+LINES)) end end
list.ScrollBox={ForEachFrame=function(_,fn) for _,b in ipairs(lines) do if b.rowData then fn(b) end end end}
local create=CreateFrame
function CreateFrame(kind,...)
 local f=create(kind,...)
 if kind=="CheckButton" then
  assert(select(3,...)=="UICheckButtonTemplate")
  f.on=false;function f:SetChecked(v) self.on=v and true or false end;function f:GetChecked() return self.on end
  f.handlers={};function f:SetScript(n,fn) self.handlers[n]=fn end;f.shown=true;function f:SetShown(v) self.shown=v end
  function f:CreateFontString() return region() end
  function f:click() self.on=not self.on;self.handlers.OnClick(self) end
 end
 return f
end
function hooksecurefunc(t,name,fn) local old=t[name];t[name]=function(...) old(...);fn(...) end end
mockEvent("ADDON_LOADED","Blizzard_SomethingElse");assert(not K.box)
mockEvent("ADDON_LOADED","Blizzard_AuctionHouseUI");assert(K.box and not K.lastError,tostring(K.lastError).." "..type(AuctionHouseFrame).." "..tostring(hooksecurefunc))
CreateFrame=create
-- One search of the player: the game empties its table, then its first part arrives. Images of a sixtieth of a second, as in the game.
local goal
function search(goods) goal,querying,pending=goods,0,nil;host.browseResults={};list:DirtyScrollFrame();if not host.visible then host.visible=true;if host.hook then host.hook() end end end
function image()
 mockTime=(mockTime or 1000)+1/60;advance()
 if querying then querying=querying+1;if querying>=15 then market,given,querying=goal,math.min(PART,#goal),nil;host:UpdateBrowseResults() end
 elseif pending then pending=pending+1;if pending>=30 then pending=nil;local more={};for j=given+1,math.min(#market,given+PART) do more[#more+1]=market[j] end;given=given+#more;host:UpdateBrowseResults(more) end end
 if list.dirty then list:RefreshScrollFrame() end
 assert(not K.lastError and not S.auto.lastError and not S.auto.lastGuessError and not S.beta.lastError,K.lastError or S.auto.lastError or S.auto.lastGuessError or S.beta.lastError)
end
-- What only a work without an end goes through. How many images a true one needs depends on the machine.
LONG=100000
-- Until the sorting is over. The number of images that it took.
function images(n) for i=1,n or 40 do image();if not K.awake and not pending and not querying then return i end end return n end
-- Then the fights that the gains on his screen asked for below level 60: a number can still change with them.
function sorted()
 local n=images(LONG);assert(n<LONG,"never at rest "..tostring(K.awake).." "..#host.browseResults.." "..tostring(K.box.word.text))
 for i=1,LONG do if not S.beta.awake and not K.awake then break end;image();assert(i<LONG,"fights without an end") end
 return n
end
function good(id,suffix) return {itemKey={itemID=id,itemLevel=0,itemSuffix=suffix or 0},totalQuantity=1,minPrice=id} end
function seen() local t={};for _,r in ipairs(host.browseResults) do t[#t+1]=r.itemKey.itemID end;return t end
function words() local t={};for _,b in ipairs(lines) do if b.rowData and b.word and b.word.shown and b.sign.shown then t[b.rowData.itemKey.itemID]=b.word.text end end;return t end
-- What players sell: pieces of every kind near his level, one in so many, and things that nobody wears.
function goods(most)
 local ids={};for id,i in pairs(db.items) do if type(i)=="table" and i.ilvl and i.kind and i.stats and not i.suffix and i.ilvl<=S.live.level+6 and i.ilvl>=S.live.level-12 then ids[#ids+1]=id end end
 table.sort(ids);local out={}
 for j=1,#ids,math.max(1,math.floor(#ids/most)) do out[#out+1]=good(ids[j]);if j%7==0 then out[#out+1]=good(900000+j) end end
 return out
end
house,theirList=host,list
'''
def visitor(name,level,lang='fr'):
    token,role=(name.split('.')+[None])[:2]
    if level==60:
        import shares
        vm=shares.raider(token,role)
    elif name in beta.ROLE:vm=beta.session(name,level,lang=lang)
    else:
        vm=advice.session(token,role,level,'Alliance','',lang=lang);vm.execute('DeltaSim.beta.set(true)')
    vm.execute(HOUSE,name='tests/auction.py')
    return vm

FACE=r"""
-- What the tooltip of the same piece answers, once its fights are played.
function told(id)
 local item=L.parse(mockItem(id));if not item or not db.items[id] then return end
 local r,jobs=L.plan(item)
 if S.ep then if jobs then S.ep.scoreLoot(r,jobs) end
 elseif not r.facts then L.calculate(item,200);for i=1,12 do pcall(mockDrain,3000) end;r=item.result end
 local v=r and S.verdict.of(item,r);local row=v and v.rows[v.best or 1]
 return row and not row.cause and S.verdict.answer(row) or "none",row,item
end
function set(list) local is={};for _,id in ipairs(list) do is[id]=true end;return is end
"""
def sorted_(name,level):
    """Ticked: only gains, all of them, the biggest first, or in the order of the house. The answers are those of the tooltips."""
    vm=visitor(name,level);vm.execute(FACE)
    print(vm.execute(r"""
local all=goods(150);search(all);images(40)
-- Not ticked: the list of the game, untouched, and nothing more asked for than what it asks itself.
assert(#house.browseResults==PART and house.browseResults[1]==all[1] and sent==0,"touched before the box is ticked")
K.box:click();assert(DeltaSimDB.auctionBetter);local took=sorted()
assert(sent>0 and hasty==0,sent.." parts asked for, "..hasty.." before the last answer")
local kept,where=seen(),{};for j,r in ipairs(all) do where[r.itemKey.itemID]=j end
-- The biggest gain first, the cheapest of two that are worth the same. Without a number, what the statistics say.
local function falls(ids) for j=2,#ids do local a,b=K.answer(ids[j-1],0),K.answer(ids[j],0);local x,y=a.gap or 0,b.gap or 0;assert(a.delta>b.delta or a.delta==b.delta and (x>y or x==y and ids[j-1]<ids[j]),j..": "..a.delta.." "..x.." before "..b.delta.." "..y) end end
falls(kept);assert(K.first.shown and K.first:GetChecked())
-- A click on a column of the game, then the box again.
house:SetSortOrder(1);assert(DeltaSimDB.auctionGame and not K.first:GetChecked());search(all);sorted();local plain=seen();assert(#plain==#kept)
for j=2,#plain do assert(where[plain[j-1]]<where[plain[j]],"another order than the one of the house") end
K.first:click();sorted();falls(seen());assert(not DeltaSimDB.auctionGame and table.concat(seen()," ")==table.concat(kept," "))
local is=set(kept)
local n,wrong=0,{}
for _,r in ipairs(all) do local id=r.itemKey.itemID
 if n<60 then
  local face,row,item=told(id)
  if face then
   n=n+1
   -- An estimate and its fights can only part on what is close to nothing.
   if is[id] and face=="down" or face=="up" and not is[id] and row.delta and row.delta>2*row.margin+.005*(row.dps or 0) and not row.partial then wrong[#wrong+1]=item.info.name.." "..face end
  end
 end
end
assert(#wrong<=math.max(1,.05*n),table.concat(wrong,", "));assert(#kept>0,"nothing kept")
-- The number has its place in every layout of the game: two figures of quantity at its left, the star at its right.
local sample,count=nil,0
for id,text in pairs(words()) do assert(is[id]);count=count+1;assert(text=="" or text:find("^%+[%d,]+%A*$"),text);sample=text~="" and text or sample
 -- From the right of a line: five of margin and fourteen of star, then the sixty of the quantity, its ten of margin at the left (TableBuilder.lua).
 assert(K.margin>=5+14+2 and K.margin+S.native.width(text,K.size)<=29+60-10-15,text.." is "..S.native.width(text,K.size).." wide") end
assert(count==math.min(LINES,#kept),count.." numbers for "..#kept)
-- Ticked off: the list of the game comes back whole.
K.box:click();sorted();assert(#house.browseResults==#all and house.browseResults[7]==all[7] and bought==0)
return ("%s %d: %d of %d kept in %.0f seconds, %d parts asked for, %d of them against their tooltips, %s at the end of a line OK"):format(S.roles.now and S.roles.now.key or S.class.key,S.live.level,#kept,#all,took/60,sent,n,tostring(sample))"""))

def rules():
    """Nothing for him, the effects to read, a fight, a window that closes, a box ticked off in the middle, a search in the middle of another."""
    vm=visitor('PALADIN',40);vm.execute(FACE)
    print(vm.execute(r"""
-- Ticked since the last time, and nothing searched yet: nothing is asked for.
K.box:click();assert(K.more.shown);house.visible=true;house.hook();images(300);assert(sent==0,"asked without a search")
-- Nothing here for him: said, once everything was read. Until then, that it is being sorted.
search({good(900001),good(900002)});sorted();assert(#house.browseResults==0 and theirList.said==S.text("auction.nothing"),tostring(theirList.said))
local all=goods(120);search(all);images(16);for i=1,60 do if #house.browseResults>0 or theirList.said==S.text("auction.sorting") then break end;image();assert(i<60,tostring(theirList.said)) end
sorted();local before=seen();local is=set(before);assert(#before>0 and theirList.state=="results")
-- His own piece is no purchase, nor one that waits for a level.
for _,id in ipairs(before) do for _,own in pairs(S.live.gear) do assert(id~=own) end;local need=S.facts.required(L.parse(mockItem(id)));assert(not need or need<=S.live.level) end
-- The effects to read join when he asks for them, with their sign and no number. So does a green piece whose suffix the house does not tell.
local loose;for id,i in pairs(db.items) do if i.suffix and i.kind and (DeltaSimLevels[id] or 60)<=40 and L.parse(mockItem(id)) and M.fits(i,5) and (not loose or id<loose) then loose=id end end
K.more:click();sorted();assert(#house.browseResults>#before,"no effect to read")
all[#all+1]=good(loose);search(all);sorted();assert(set(seen())[loose],"its suffix is unknown, and nothing says so");K.more:click();sorted();assert(#house.browseResults==#before)
-- A fight stops everything, and it goes on after it.
search(all);mockCombat=true;images(60);assert(K.awake);local at=#house.browseResults;images(30);assert(#house.browseResults==at)
mockCombat=nil;sorted();assert(#house.browseResults==#before)
-- Closed in the middle of it.
search(all);images(20);house.visible=false;images(20);assert(not K.awake);house.visible=true;house.hook();sorted();assert(#house.browseResults==#before)
-- Ticked off while parts are still on their way, then read to its end: nothing twice.
search(all);images(20);K.box:click();assert(not K.box:GetChecked())
for i=1,40 do theirList.at=math.max(0,#house.browseResults-LINES);theirList:RefreshScrollFrame();images(40);if C_AuctionHouse.HasFullBrowseResults() then break end end
assert(#house.browseResults==#all,#house.browseResults.." lines for "..#all);local once={};for _,id in ipairs(seen()) do assert(not once[id],id.." twice");once[id]=true end
-- Another search while the first one is sorted: nothing of the first comes back.
K.box:click();search(all);images(30);local other={good(900001),good(all[3].itemKey.itemID)};search(other);for i=1,12 do image();assert(#house.browseResults==0,"the search of before") end
sorted();assert(#house.browseResults<=1)
-- The box clicked while the answer is on its way, both ways: the game waits with an empty list.
search(all);sorted();search(all);images(5);K.box:click();assert(#house.browseResults==0,#house.browseResults.." lines of before, ticked off");images(3);K.box:click();assert(#house.browseResults==0,#house.browseResults.." lines of before, ticked");sorted();assert(#house.browseResults==#before)
-- Nothing for him in a search of several parts: never the word of the game, that nobody sells any.
local none={};for j=1,3*PART do none[j]=good(910000+j) end;search(none)
local words={};for i=1,900 do image();if theirList.said then words[theirList.said]=(words[theirList.said] or 0)+1 end;if not K.awake and i>60 then break end end
assert((words["nobody sells any"] or 0)<=1 and theirList.said==S.text("auction.nothing"),tostring(words["nobody sells any"]).." images")
return "Nothing asked for, nothing for him, effects to read, a fight, a window closed, a box ticked off, two searches OK" """))

def steady(name,level):
    """Nothing jumps under his mouse: what is there stays, new gains come after it. The order is made when he leaves the list, or stops on it."""
    vm=visitor(name,level)
    print(vm.execute(r"""
local at=0;function GetCursorPosition() return at,0 end
local all=goods(200);K.box:click();search(all)
local before,moves,grew={},0,0
local function falls() local ids=seen();local function gain(id) return (K.answer(id,0) or {}).delta or -1 end;for j=2,#ids do if gain(ids[j-1])<gain(ids[j]) then return false end end return true end
for i=1,LONG do
 if #seen()>1 then mouseOn=true end
 at=at+1;image()
 local now=seen()
 if mouseOn then
  -- Those that stay keep the order that they had.
  local place={};for j,id in ipairs(now) do place[id]=j end
  local last=0;for _,id in ipairs(before) do local j=place[id];if j then assert(j>last,"a line jumped under his mouse");last=j end end
  if #now>#before then grew=grew+1 end
 end
 before=mouseOn and now or {}
 if K.waits and not K.todo then break end
end
assert(grew>0 and K.waits and K.awake and not falls(),"nothing waits for him: "..#seen().." gains, "..grew.." times more, "..tostring(K.waits).." "..tostring(K.awake).." "..tostring(falls()))
-- He goes on moving: still nothing. He stops: a second later.
for i=1,120 do at=at+1;image() end;assert(not falls())
for i=1,50 do image() end;assert(not falls());local late=0;while not falls() and late<20 do image();late=late+1 end;assert(late<20,"he stopped, and nothing is in order")
-- Below level 60 the gains that he sees then have fights of their own, sooner or later with the machine: their numbers move, no line does.
local held=table.concat(seen()," ");for i=1,900 do image();assert(table.concat(seen()," ")==held,"a line moved while he reads") end;assert(not K.awake or K.waits)
-- Or he leaves the list.
mouseOn=nil;search(all);for i=1,LONG do if #seen()>1 then mouseOn=true end;at=at+1;image();if K.waits and not K.todo then break end end
assert(not falls());mouseOn=false;at=at+1;image();image();assert(falls() and not K.waits)
return ("%s %d: %d gains, %d times more lines under his mouse, none that jumped OK"):format(S.class.key,S.live.level,#seen(),grew)"""))

def changed(name,level):
    """What he buys and wears is no gain any more, and another role has its own list: at once, on the same search."""
    vm=visitor(name,level);vm.execute(FACE)
    print(vm.execute(r"""
DeltaSimDB.lootAuto=true;S.auto.collect()
local all=goods(100);K.box:click();search(all);sorted();local before=seen()
local best,gain;for _,id in ipairs(before) do local a=K.answer(id,0);if not gain or a.delta>gain then best,gain=id,a.delta end end
local item=L.parse(mockItem(best));local slot=item.slots[1];local old,other=worn39[slot],worn39[17]
worn39[slot]=best;if item.info.hand==4 then worn39[17]=nil end;mockEvent("PLAYER_EQUIPMENT_CHANGED",slot,false);sorted()
assert(S.live.gear[slot]==best and not set(seen())[best],item.info.name.." is on him, and still a gain")
worn39[slot],worn39[17]=old,other;mockEvent("PLAYER_EQUIPMENT_CHANGED",slot,false);sorted()
local now=seen();assert(math.abs(#now-#before)<=1 and set(now)[best],#now.." "..#before)
-- Another role.
local role;for _,r in ipairs(S.roles.list or {}) do if r.side~=S.roles.now.side then role=r end end
local said=""
if role then S.roles.choose(role.key);sorted();local theirs=table.concat(seen()," ");assert(theirs~=table.concat(now," "),"the same list for "..role.key);said=", another list for "..role.key end
return ("%s %d: %s bought and worn, no more a gain%s OK"):format(S.class.key,S.live.level,item.info.name,said)"""))

def apart(name,way):
    """Points in place of fights, automatic comparisons switched off, no weapon at all: the same answers as the tooltips, or the reason."""
    vm=visitor(name,60);vm.globals().way=way;vm.execute(FACE)
    print(name+vm.execute(r"""
DeltaSimDB.lootAuto=true;S.auto.collect()
local all=goods(150)
if way=="bare" then
 worn39[16],worn39[17]=nil,nil;mockEvent("PLAYER_EQUIPMENT_CHANGED",16,false);local why=M.build(L.baseline(),DeltaSimDB).error;assert(why)
 K.box:click();search(all);sorted();assert(#house.browseResults==0 and theirList.said==why,tostring(theirList.said));return ": without a weapon, the reason OK"
end
if way=="untold" then
 -- His talents were not read: the reason, and an end.
 local make=L.baseline;L.baseline=function() local b=make();b.talents,b.needsTalents={},true;return b end
 K.box:click();search(all);sorted();assert(#house.browseResults==0 and theirList.said==S.text("reason.talents"),tostring(theirList.said));return ": his talents unread, the reason OK"
end
if way=="points" then S.toggleMode(true);assert(S.ep) else S.auto.set(false);S.newSeed();S.guess.forget() end
K.box:click();search(all);sorted();local is=set(seen())
if way=="off" then
 assert(#seen()>0,"nothing without the automatic comparisons");local n=#seen()
 K.box:click();sorted();assert(next(words())==nil,"signs that nobody wants");return ": automatic comparisons off, "..n.." gains all the same OK"
end
local n,up=0,0
for _,r in ipairs(all) do local id=r.itemKey.itemID;local face,row,item=told(id)
 if face and (S.facts.required(item) or 0)<=60 and S.live.gear[item.slots[1]]~=id then n=n+1;if face=="up" then up=up+1 end;assert((face=="up")==(is[id]==true),item.info.name.." "..face.." "..tostring(is[id])) end end
assert(up>0);return ": in points, "..up.." gains of "..n..", those of the tooltips OK" """))

def alike(name,level):
    """He hovers what the list says: its number is the one of the tooltip, and no line moves under his mouse, even one that is no gain after all."""
    vm=visitor(name,level)
    print(vm.execute(r"""
DeltaSimDB.lootAuto=true;S.auto.collect()
local all=goods(150);K.box:click();search(all);sorted();local first,before=seen(),{};for _,id in ipairs(first) do before[id]=K.answer(id,0).text end
assert(#first>=3,#first.." gains")
local function flat(ids) return table.concat(ids," ") end
mouseOn=true;local moved,n=0,0
function GetCursorPosition() return 5,5 end
for j=1,math.min(#first,LINES,8) do
 local id=first[j];local item=L.parse(mockItem(id))
 GameTooltip:hover(mockItem(id),"GetItemKey")
 for i=1,LONG do image();if S.auto.idle() and not S.beta.awake and not K.todo then break end;assert(i<LONG,"fights without an end") end
 -- He stays a few seconds more.
 for i=1,200 do image() end
 assert(flat(seen())==flat(first),"a line moved under his mouse")
 local r=S.auto.cached(item.key);assert(r and not r.preview,item.info.name)
 local v=V.of(item,r);local row=v.rows[v.best or 1];local a=K.answer(id,0)
 if V.answer(row)=="up" then
  local said=row.delta and V.short(row) or row.facts.fights and S.facts.gap(row.facts.fights) or ""
  assert(a.face=="up" and (a.text or "")~="" and said:find((a.text:gsub("[.,]0$","")),1,true),item.info.name..": "..tostring(a.text).." in the list, "..said.." in the tooltip")
  assert(mockSaid(GameTooltip:body()):find((a.text:gsub("[.,]0$","")),1,true),a.text.." is not in: "..GameTooltip:body())
 else assert(a.face~="up",item.info.name.." is no gain, and the list says that it is") end
 n=n+1;if a.text~=before[id] then moved=moved+1 end
 GameTooltip:Hide()
end
-- He leaves: the biggest gain first, and what is no gain has gone.
mouseOn=false;sorted();local now=seen();for j,id in ipairs(now) do local a=K.answer(id,0);assert(a.face=="up" and (j==1 or K.answer(now[j-1],0).delta>=a.delta),j) end
return ("%s %d: %d lines hovered, %d of them with another number than their estimate, the list and the tooltip alike OK"):format(S.class.key,S.live.level,n,moved)"""))

def crowd():
    """Thousands of lines below level 60, in five parts: begun again a few times, not at each statistic that is measured. How long it takes is the affair
    of the machine. That something moves at each moment until the end is the one of the addon."""
    vm=visitor('PALADIN',40)
    print(vm.execute(r"""
local all={};for id,i in pairs(db.items) do if type(i)=="table" and i.kind and #all<2500 then all[#all+1]=good(id) end end
table.sort(all,function(a,b) return a.itemKey.itemID<b.itemKey.itemID end);PART=500
local reads,row=0,S.facts.row;S.facts.row=function(...) reads=reads+1;return row(...) end
-- Images without a line read nor a fight: the pauses between two readings, and the house that answers. most: the longest wait.
local still,most,idle=0,0,0
do
 local play,was=image,0
 function image()
  play()
  if reads+engineCalls~=was or S.beta.holding then was,still=reads+engineCalls,0 else still,idle=still+1,idle+1;most=math.max(most,still) end
 end
end
K.box:click();search(all);local took=sorted();local worn=0;for _,r in ipairs(all) do local item=L.parse(mockItem(r.itemKey.itemID));local need=item and S.facts.required(item) or 0;if item and need<=40 then worn=worn+#item.slots end end
assert(reads<=6*worn,reads.." readings for "..worn.." places");assert(most<=2*60 and idle<20*60,most.." images in a row without anything, "..idle.." in all");assert(#seen()>10)
return ("%d lines in %.0f seconds, %.0f of them without work, %d readings for %d places OK"):format(#all,took/60,idle/60,reads,worn)"""))

PARTS=("sorted_","steady","alike","rules","changed","apart","crowd")
if __name__=="__main__":
    names=[a for a in sys.argv[1:] if a in PARTS] or PARTS
    each=dict(alike=[('PALADIN',40),('MAGE',30),('PRIEST.holy',60)],steady=[('PALADIN',40),('PRIEST.holy',60)],sorted_=[('PALADIN',40),('MAGE',30),('HUNTER',40),('PRIEST.holy',40),('WARRIOR.tank',40),('ROGUE',60),('DRUID.bear',60),('PRIEST.holy',60),('WARRIOR.tank',60)],changed=[('PALADIN',40),('PRIEST.holy',60)],apart=[('PALADIN.retribution','points'),('WARRIOR.fury','points'),('PRIEST.holy','off'),('ROGUE','bare'),('PRIEST.holy','untold')])
    parallel.run("auction",[(name,args) for name in names for args in each.get(name,[()])])
