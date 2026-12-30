"""The words of a tooltip, read with the eye of a player: a clear answer never denies its own number, a trade-off with a sure number names what
pulls the other way, an effect that nobody counts is said, and a gap of nothing is no "+0.0". Add the names of the parts to run."""
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'tests'),str(root/'tools')]
import beta,parallel,shares,ui

LUA=r'''
V,L,K,T=S.verdict,S.loot,S.shares,S.text
DeltaSimDB.lootAuto=true;S.auto.collect()
function bare(lines) local out={};for j,line in ipairs(lines) do out[j]=line:gsub("|T.-|t",""):gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r",""):gsub("\194\160"," ") end;return table.concat(out,"\n") end
-- Pieces near his level that he can wear, one in so many.
function pieces(most)
 local ids={};for id,i in pairs(db.items) do if type(i)=="table" and i.ilvl and i.kind and i.stats and not i.suffix and i.ilvl<=level+4 and i.ilvl>=level-9 then ids[#ids+1]=id end end
 table.sort(ids);local out={}
 for j=1,#ids,math.max(1,math.floor(#ids/most)) do out[#out+1]=ids[j] end
 return out
end
-- The answer of the bags, once its fights are played.
function read(id)
 local item=L.parse(mockItem(id));if not item then return end
 L.plan(item);settle()
 local r=L.plan(item)
 return r.facts and V.of(item,r) or nil,item
end
'''
def open_(name,level,**more):
    vm=beta.session(name,level,**more)
    if ui.FONTS:vm.globals().mockWidth=ui.game_width
    vm.execute(LUA,name='tests/words.py')
    return vm

def said(name,level):
    """Every answer of a character: its word against its own number."""
    vm=open_(name,level)
    print(vm.execute(r'''
local n,clear,trade,close,unread,even=0,0,0,0,0,0
for _,id in ipairs(pieces(90)) do
 local v,item=read(id)
 for _,row in ipairs(v and v.rows or {}) do
  local fights=row.facts and row.facts.fights
  if fights and row.cause~="level_item" and row.cause~="untrained" then
   local _,word=V.answer(row)
   local name=item.info.name.." · "..word..(" %+.2f ± %.2f"):format(fights.delta,fights.margin)
   local sure=math.abs(fights.delta)>fights.margin
   n=n+1
   if row.direction=="gain" or row.direction=="loss" then
    clear=clear+1
    -- What the statistics carry on their own can win over a number that is close, never over one that is sure of the contrary.
    local way=row.direction=="gain" and 1 or -1
    assert(not sure or fights.torn or fights.delta*way>0 or select(2,V.heaviest(row.facts,way,true))>-(fights.weight or 0)*way,name)
    assert(sure or V.against(row) or not row.weighed,name)
   end
   if word==T("answer.trade") then
    trade=trade+1
    local other=V.traded(row)
    assert(sure and other and not row.direction,name)
    -- What it names is on the other side of the number.
    local found
    for _,fact in ipairs(row.facts) do if S.facts.cell(fact).text==other then found=fact end end
    assert(found and (found.weight or found.delta)*fights.delta<0 or other==T("brief.unshielded") and fights.delta>0,name.." · "..other)
    local text=bare(V.lines(item,v));assert(#v.rows>1 or text:find(other,1,true),text)
   elseif word==T("answer.mixed") then
    -- What is left of "uncertain": the number itself is, or it names nothing.
    assert(not sure or fights.torn or row.swap or row.hands or not V.heaviest(row.facts,fights.delta>0 and -1 or 1) or row.unshielded,name)
   elseif word==T("answer.close") then close=close+1;assert(not sure,name)
   elseif row.unread then
    unread=unread+1
    local more,less=S.roles.beyond(L.baseline().gear,(function() local g=M.copy(L.baseline().gear);g[row.slot]=id;return g end)(),true)
    assert(word==T(row.unread=="new" and "answer.read" or "answer.readMine") and (row.unread=="new" and more or less) and not row.direction,name)
    -- Said once the whole is asked for, damage or not (it was not for who strikes: 347 tooltips out of 380).
    if #v.rows==1 then local text=bare(V.lines(item,v,true));local at=text:find(row.told,1,true);assert(at and not text:find(row.told,at+1,true),row.told.."\n"..text) end
   end
   -- A gap of nothing is a word.
   local text=bare(V.lines(item,v)).."\n"..bare(V.lines(item,v,true))
   if math.abs(fights.delta)<.05 then even=even+1 end
   assert(not text:find("[%+%-]0,0 DPS") and not text:find("[%+%-]0,0 %%"),text)
   -- What the notice of level 60 supposes is said on the pages, not under every piece.
   for _,line in ipairs(row.ahead and V.supposed(row.ahead) or {}) do assert(not text:find(line,1,true),text) end
  end
 end
end
assert(n>40 and clear>.3*n and trade+close+unread>0,n.." "..clear.." "..trade)
return ("%s %d: %d answers, %d clear, %d trade-offs that name the other side, %d too close, %d effects to read, %d gaps of nothing OK"):format(S.beta.who(),level,n,clear,trade,close,unread,even)'''))

def hunter(level):
    """A point of attack power of a Hunter serves his blows and his shots: until 0.46 his DPS weighed twenty times too little in his answers."""
    vm=open_('HUNTER',level)
    print(vm.execute(r'''
local W=S.path
local w=W.weights()
assert(w.ap and w.rap and math.abs(W.rate(1)*(w.ap+w.rap)-select(2,W.weights()))<1e-9 and math.abs(W.rate(1,"rap")*w.rap-W.rate(1)*(w.ap+w.rap))<1e-9)
local base=L.baseline();local before=F.total(base)
local n,better,left=0,0,0
for _,id in ipairs(pieces(110)) do local item=L.parse(mockItem(id))
 for _,slot in ipairs(item and item.slots or {}) do
  F.row(base,before,item,slot);settle()
  local row=F.row(base,before,item,slot);local f=row.list and row.list.fights
  if f and not row.untrained and row.open~="armor" then
   n=n+1;if row.direction=="gain" then better=better+1 end
   assert(not (row.direction=="gain" and f.delta<-f.margin or row.direction=="loss" and f.delta>f.margin),item.info.name.." "..tostring(row.direction).." "..f.delta)
   if not row.direction and row.open~="effect" and math.abs(f.delta)>.02*f.dps and math.abs(f.delta)>2*f.margin then left=left+1 end
  end
 end
end
assert(n>60 and better>4 and left<=.02*n,n.." "..better.." "..left)
return ("Hunter %d: %d exchanges, %d better, none against its own number, %d of more than 2 %% left open OK"):format(level,n,better,left)'''))

def mine():
    """A gain that he owes to a weapon that he has not learned to hold yet says so; what weakens him is no thing to go for."""
    vm=open_('ROGUE',40)
    print(vm.execute(r'''
-- Every weapon he holds is learned, then the one in his hand is not.
C_SkillInfo={GetSkillLineInfoByID=function(id) return {name="Ligne "..id,rank=RANKS and RANKS[id] or 200,maxRank=200,modifier=0} end}
local function lines() mockEvent("SKILL_LINES_CHANGED");mockEvent("PLAYER_REGEN_ENABLED");settle() end
local worn=db.items[S.live.gear[16]]
local other;for _,id in ipairs(pieces(400)) do local i=db.items[id];if not other and i.low and i.hand==worn.hand and i.wt~=worn.wt and (i.wt=="Sword" or i.wt=="Mace") then other=id end end
assert(worn and other)
lines()
local base=L.baseline()
local function fact() for _,f in ipairs(F.row(base,F.total(base),L.parse(mockItem(other)),16).list) do if f.key=="skill" and f.mine then return f end end end
assert(not fact())
RANKS=setmetatable({},{__index=function(_,id) return id==({Sword=43,Mace=54,Dagger=173,Fist=473})[worn.wt] and 90 or 200 end});lines()
local said=fact();assert(said and F.cell(said).text=="Ton arme : Ligne "..({Sword=43,Mace=54,Dagger=173,Fist=473})[worn.wt].." 90/200",said and F.cell(said).text)
return "A weapon not learned yet: "..F.cell(said).text.." OK"'''))

def pages():
    """The other pages: what they count and what they advise."""
    for name,level in (('PALADIN',40),('PRIEST.holy',40),('WARRIOR.tank',40)):
        vm=open_(name,level) if name=='PALADIN' else None
        if not vm:
            token,role=name.split('.');import advice
            vm=advice.session(token,role,level,'Alliance','',lang='fr');vm.execute(beta.LUA,name='tests/beta.py');vm.execute('B.set(true);settle()');vm.execute(LUA,name='tests/words.py')
        print(vm.execute(r'''
DeltaSimDB.goalsAuto=true
if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
for i=1,3 do S.essential.navigate(2);S.Draw();settle();pcall(mockDrain,20000);settle() end
assert(not S.goals.error and not S.lastDrawError,S.goals.error or S.lastDrawError)
local weak=S.goals.weakest()
-- "What you would gain the most by replacing" over a loss: 7 characters out of 72 until 0.46.
if weak then for _,row in ipairs(S.goals.list(weak.slot)) do if row.row==weak.row then local f=row.value.facts.list and row.value.facts.list.fights;assert(not f or f.delta>0,f and f.delta) end end end
return S.roles.now and S.roles.now.key.." "..level..": the place to renew "..(weak and "is place "..weak.slot or "is not known").." OK" or "the place to renew "..(weak and "is place "..weak.slot or "is not known").." OK"'''))

def beasts():
    """A bonus against beasts or undead is in no fight below level 60, and an answer that leaves it out says so."""
    for name in ('WARRIOR','DRUID.cat','PALADIN'):
        vm=open_(name,40)
        print(vm.execute(r'''
local n,opened,told=0,0,0
for id,i in pairs(db.items) do if type(i)=="table" and i.mobs and i.effects and i.ilvl and i.ilvl<=60 and not i.low then
 local v,item=read(id)
 for _,row in ipairs(v and v.rows or {}) do if row.facts and row.facts.fights and row.cause~="untrained" and row.open~="armor" and S.live.gear[row.slot]~=id then
  n=n+1
  assert(row.uncounted,item.info.name.." keeps its bonus for itself")
  if row.direction=="loss" then error(item.info.name.." is worse for sure") elseif row.unread then opened=opened+1 end
  if #v.rows==1 then assert(bare(V.lines(item,v,true)):find(row.uncounted,1,true));told=told+1 end
 end end
end end
assert(n>3 and opened>0,n.." "..opened)
return ("%s: %d pieces against a kind of creature, %d to read, said with Shift OK"):format(S.beta.who(),n,opened)'''))

def narrow(lang):
    """"Read your item's effect" is the longest word: it holds in the small windows, and leaves room for its reason on the page of a piece."""
    import advice
    vm=advice.session('PRIEST','holy',40,'Alliance','',lang=lang);vm.execute(beta.LUA);vm.execute('B.set(true);settle()')
    if ui.FONTS:vm.globals().mockWidth=ui.game_width
    ui.bind(vm);vm.execute(LUA)
    words=vm.execute(r'''
local out={}
mockBags[0]={mockItem(7888),mockItem(21567)};mockEvent("BAG_UPDATE_DELAYED");settle()
if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
for key,text in pairs(S.texts) do if key:find("^answer%.%a+$") and key~="answer.mixedNote" and key~="answer.guessNote" then local size=S.small.fit(text,140,16);assert(S.native.width(text,size)<=140,text);out[1]=(not out[1] or #text>#out[1]) and text or out[1] end end
for j,item in ipairs(S.loot.bags) do local v=V.current(item);out[#out+1]=select(2,V.answer(v.rows[v.best or 1])) end
return table.concat(out,", ")''')
    assert vm.eval('T("answer.readMine")') in words,words
    if ui.FONTS:
        for j in (1,2):
            vm.execute('S.essential.navigate(1);S.loot.open(1,nil,S.loot.bags[%d]);settle();S.Draw()'%j)
            ui.draw(None,'words',strict=True,commands=list(ui.s.layout().values()),dims=tuple(ui.s.extent()),dry=True)
    print(lang+": "+words+": in their place in the small windows and on the page of a piece OK")

def unskilled(lang):
    """At level 60 the DPS supposes a skill at its maximum. Who is far from it reads so, once, with what it takes from his plain attacks, and can hush it."""
    import advice
    vm=advice.session('PALADIN','retribution',60,'Alliance','16=20504,1=16727,5=16726',lang=lang)
    if ui.FONTS:vm.globals().mockWidth=ui.game_width
    ui.bind(vm)
    vm.execute(r'''
S=DeltaSim;T=S.text;RANK=242
C_SkillInfo={GetSkillLineInfoByID=function(id) return {name=id==55 and "Épées à deux mains" or "Ligne "..id,rank=id==55 and RANK or 300,maxRank=300,modifier=0} end}
function lines() mockEvent("SKILL_LINES_CHANGED");mockEvent("PLAYER_REGEN_ENABLED");mockDrain(60000) end
function tip() for _,e in ipairs(S.tips.rows()) do if e.key=="tip/skill" then return e end end end
lines();local e=assert(tip());assert(e.name=="Épées à deux mains 242/300" and e.caption==T("tips.skill") and not e.worth and not e.rows[1])
-- 58 points behind: what was measured at that distance, and the level of the creatures where nothing is lost.
assert(e.note==T("tips.skillWhy",94,49),e.note)
if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
S.essential.navigate(1);S.Draw();mockDrain(60000);S.Draw();assert(not S.lastDrawError,S.lastDrawError)
for _,one in ipairs(S.essentialModel().items) do if one.key=="tip/skill" then found=one end end;assert(found,"not on the page");found.open();S.Draw();assert(not S.lastDrawError,S.lastDrawError)
''')
    if ui.FONTS:ui.draw(None,'words',strict=True,commands=list(ui.s.layout().values()),dims=tuple(ui.s.extent()),dry=True)
    vm.execute(r'''
tip().go();assert(not tip(),"hushed")
S.state.refused=nil;RANK=286;lines();assert(not tip(),"a few points are no news")
''')
    # Who casts, heals or fights in a form asks nothing of his weapon.
    for token,role in (('MAGE','frost'),('PRIEST','holy'),('DRUID','bear'),('WARRIOR','tank')):
        vm=advice.session(token,role,60,'Alliance','16=17075' if role=='tank' else '',lang='fr')
        if role=='tank':vm.execute('assert(DeltaSim.measure=="hold")')
        vm.execute('C_SkillInfo={GetSkillLineInfoByID=function(id) return {name="Ligne "..id,rank=1,maxRank=300,modifier=0} end};mockEvent("SKILL_LINES_CHANGED");mockDrain(60000);for _,e in ipairs(DeltaSim.tips.rows()) do assert(e.key~="tip/skill") end')
    print(lang+": 242 of 300 with the sword in his hands, said once with what it costs, on a page where it holds OK")

def fishing(name,level):
    """With a fishing pole in hand, his two blades are in his bags. They are what he wears: no arrow on them, no second copy, and no oil that lacks."""
    vm=beta.session(name,level) if level<60 else shares.raider(*(name.split('.')+[None])[:2])
    print(name,level,vm.execute(r'''
local S,M,db,L=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSim.loot
DeltaSimDB.lootAuto=true;S.auto.set(true)
GetItemInfoInstant=function(id) if type(id)=="string" then id=tonumber(id:match("item:(%d+)")) end;return id,"Arme","","INVTYPE_2HWEAPON",1,2,id==6256 and 20 or 7 end
if C_Item then C_Item.GetItemInfoInstant=GetItemInfoInstant end
for _,name in ipairs({"SetOwner","SetInventoryItem","ClearLines","SetHyperlink"}) do GameTooltip[name]=GameTooltip[name] or function() end end
-- The client only speaks of what is in his hands: an oil on the blades, nothing on the pole.
function GetWeaponEnchantInfo() if worn39[16]~=6256 then return true,1000000,50,2626,worn39[17]~=nil,1000000,50,2626 end end
local list={}
for id,i in pairs(db.items) do local r=S.path.reach(id);if type(i)=="table" and i.low and i.speed and M.fits(i,16) and M.fits(i,17) and i.hand~=4 and not i.unique and not i.suffix and S.facts.trained(i)~=false and r and r<=S.live.level and r>=S.live.level-12 and L.parse(mockItem(id)) then list[#list+1]={id=id,d=(i.low+i.high)/2/i.speed} end end
table.sort(list,function(a,b) if a.d~=b.d then return a.d>b.d end return a.id<b.id end)
local a,b,other=list[1].id,list[#list].id,list[2].id
local function settle() for i=1,80 do pcall(mockDrain,3000);if S.auto.idle() and not S.beta.awake then return end end error("never at rest") end
local function hold(main,off,...) worn39[16],worn39[17]=main,off;mockBags[0]={};for j,id in ipairs({...}) do mockBags[0][j]=mockItem(id) end;mockEvent("PLAYER_EQUIPMENT_CHANGED",16,false);mockEvent("BAG_UPDATE_DELAYED");settle();L.scanBags(true);settle() end
local function bags() local t={};for _,v in ipairs(L.bags) do t[#t+1]=v.id end;return table.concat(t," ") end
local function oil() for _,e in ipairs(S.tips.rows()) do if tostring(e.key):find("coat") or tostring(e.name)==S.text("coat.poisons") then return true end end end
local function says(id) GameTooltip:hover(mockItem(id));settle();return GameTooltip:body() end
hold(a,b,other);local before=oil();assert(bags()==tostring(other))
hold(6256,nil,a,other,b);assert(S.live.fishing and S.live.gear[16]==a and S.live.gear[17]==b)
assert(bags()==tostring(other),"his own weapons in his bags: "..bags());assert(oil()==before,"an oil for the pole")
assert(says(a)=="" and says(b)=="",says(a)..says(b));assert(says(other)~="")
-- A second copy is one: it has its answer.
hold(6256,nil,a,a,b);assert(bags()==tostring(a),bags());assert(says(a)~="" and says(b)=="")
-- The blades back in his hands: a copy in the bags is a copy again.
hold(a,b,a);assert(not S.live.fishing and bags()==tostring(a));assert(says(a)~="")
-- A character read again from nothing, his talents taken from a code: he still fishes with his blades in mind.
hold(6256,nil,a,b);S.state.talentString=DeltaSimCharacter.TalentString(S.live.talents);S.read();S.read(true);assert(S.live.gear[16]==a,tostring(S.live.gear[16]))
-- The page says what it counts, or what to do when no weapon was ever seen.
local function page() if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end;S.essential.navigate(1);S.Draw();settle();S.Draw();assert(not S.lastDrawError,S.lastDrawError);return S.essentialModel().sub end
assert(page()==S.text("page.fishing",S.yours(16,a)),page());S.state.hands=nil;S.read(true);assert(page()==S.text("error.fishing"),page())
return "fishing: his own weapons are no news, no oil for the pole, the page says what it counts OK"'''))

def full(name,level):
    """A weapon is worth the same whatever the skill of the day, on both sides: it rises, and the weapon stays. A Hunter read -13 DPS under a bow that adds
    seven points a second to his gun (29 December 2026). What is far behind is told, and never counted."""
    vm=beta.session(name,level)
    print(name,level,vm.execute(r'''
local V,L,W=S.verdict,S.loot,S.path;local top=5*S.live.level;DeltaSimDB.lootAuto=true
local lacks={}
C_SkillInfo={GetSkillLineInfoByID=function(id) return {name="ligne "..id,rank=top-(lacks[id] or 0),maxRank=top,modifier=0} end}
local function settle() for i=1,60 do pcall(mockDrain,3000);if S.auto.idle() and not S.beta.awake then return end end error("never at rest") end
local function skill(all) lacks={};for id,n in pairs(all) do lacks[id]=n end;mockEvent("SKILL_LINES_CHANGED");mockEvent("PLAYER_REGEN_ENABLED");settle() end
local ranged=S.class.key=="HUNTER";local slot=ranged and 18 or 16
local ids={};for id,i in pairs(db.items) do if type(i)=="table" and i.low and i.speed and not i.suffix and M.fits(i,slot) and (ranged or i.hand==4) and (W.reach(id) or 99)<=S.live.level and (W.reach(id) or 0)>=S.live.level-8 and L.parse(mockItem(id)) then ids[#ids+1]=id end end
-- The weakest one in his hands: many others are a gain.
local function hits(id) local i=db.items[id];return (i.low+i.high)/i.speed end;table.sort(ids,function(a,b) if hits(a)~=hits(b) then return hits(a)<hits(b) end return a<b end)
worn39[slot]=ids[1];if not ranged then worn39[17]=nil end;mockEvent("PLAYER_EQUIPMENT_CHANGED",slot);skill({})
local function bare(text) return (text:gsub("|T.-|t",""):gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r","")) end
local own=S.facts.skill(db.items[ids[1]]).name
local function read(id,shift) local item=L.parse(mockItem(id));local v=V.of(item,L.plan(item));local row=v.rows[1];local f=row.facts and row.facts.fights;return row.direction,f and ("%.6f %.6f"):format(f.delta,f.margin) or "-",bare(table.concat(V.lines(item,v,shift or false),"\\n")),V.answer(row),S.facts.skill(item.info),row end
local list={};for j=2,#ids,math.max(1,math.floor(#ids/14)) do list[#list+1]=ids[j] end
-- Until nobody asks for one more fight.
for i=1,12 do local turns=S.beta.turns;for _,id in ipairs(list) do read(id);read(id,true) end;settle();if S.beta.turns==turns then break end;assert(i<12,"the fights never end") end
local before={};for _,id in ipairs(list) do before[id]={read(id)} end
local total=S.beta.total()
local every={};for id=1,240 do every[id]=top-1 end
local told,types=0,{}
for _,way in ipairs({"new","worn","both"}) do
 local set={};for _,id in ipairs({43,55,44,172,54,160,173,229,136,45,226,46,176,228}) do local mine="ligne "..id==own;if way=="both" or mine==(way=="worn") then set[id]=60 end end
 skill(set)
 assert(S.beta.total()==total,"another total, "..way)
 for _,id in ipairs(list) do
  local way_,number,text,face,line,row=read(id);local was=before[id]
  assert(way_==was[1] and number==was[2] and face==was[4],db.items[id].name..", "..way..": "..tostring(way_).." "..number.." for "..tostring(was[1]).." "..was[2])
  -- Another type, far behind, and a gain: one line says it. Nothing else changes in the tooltip.
  local other=line.name~=own and line.rank<line.max-10
  -- Sixty points behind, a plain blow is worth next to nothing. A shot misses more, and that is all.
  local said=S.text(ranged and "skill.raise" or "skill.weak",line.name,line.rank,line.max)
  assert((text:find(said,1,true)~=nil)==(other and face=="up"),text)
  if other and face=="up" then told=told+1 else assert(text==was[3],text.."\\n--\\n"..was[3]) end
  local long=select(3,read(id,true));if other and row.facts then assert(long:find(S.text("fact.skillFull",line.name,line.rank,line.max),1,true),long);types[line.name]=true end
 end
end
assert(told>0 and next(types),"nothing told")
-- On his page: the one in his hands, once, and he can hush it.
local function tip() for _,e in ipairs(S.tips.rows()) do if e.key=="tip/skill" then return e end end end
local one=assert(tip(),"his own weapon, far behind, and nobody says so");assert(one.name:find(own,1,true));one.go();assert(not tip());S.state.refused=nil
skill({});assert(not tip());local small={};for id=1,240 do small[id]=10 end;skill(small);assert(not tip(),"ten points are no news")
return ("%d weapons, three ways to be behind, the same answers; %d gains say what is still to raise OK"):format(#list,told)'''))

PARTS=("said","hunter","mine","pages","beasts","narrow","unskilled","fishing","full")
if __name__=="__main__":
    names=[a for a in sys.argv[1:] if a in PARTS] or PARTS
    each=dict(said=[('PALADIN',40),('ROGUE',40),('MAGE',40),('DRUID.cat',40),('WARLOCK',20),('WARRIOR',40),('HUNTER',30),('SHAMAN.enhancement',40)],hunter=[(20,),(40,)],narrow=[("fr",),("en",)],unskilled=[("fr",),("en",)],fishing=[("ROGUE",40),("WARRIOR",40),("ROGUE",60)],full=[("HUNTER",40),("WARRIOR",40),("PALADIN",40),("SHAMAN.enhancement",40)])
    parallel.run("words",[(name,args) for name in names for args in each.get(name,[()])])
