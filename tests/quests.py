"""Quest reward choices beside the quest giver: decision, window, lifecycle. Add --zip <archive> to test a release.

The mock client answers like the Mainline family functions of the Forever interface source:
GetQuestItemInfo returns name, texture, count, quality, usable and item id."""
import sys
import display,progression,ui

QUEST='''
offer,quest,given={},{},{}
QuestFrame=CreateFrame("Frame","QuestFrame")
QuestFrame:Hide()
hidden=false
C_QuestLog={ShouldShowQuestRewards=function(id) assert(id==777);return not hidden end}
function GetQuestID()return 777 end
function GetNumQuestChoices()return #offer end
function GetNumQuestRewards()return #given end
local function pool(kind) assert(kind=="choice" or kind=="reward");return kind=="choice" and offer or given end
function GetQuestItemInfoLootType(kind,i) return pool(kind)[i].currency and 1 or 0 end
prices={[776]=1520,[720]=930,[1978]=610,[4768]=455,[118]=5,[99999]=77,[270043]=1210,[8250]=4100}
equipment={[99999]="INVTYPE_FEET"}
function GetQuestItemInfo(kind,i)
 local q=pool(kind)[i]
 if q.slow then return "",134400,1,1,false,q.id end
 return q.name or (DeltaSimCatalog.items[q.id] or {}).name or "Récompense "..q.id,134400,q.count or 1,q.quality or 2,q.usable~=false,q.id
end
function GetQuestItemLink(kind,i)
 local q=pool(kind)[i]
 return not q.slow and mockItem(q.id,0,q.suffix) or nil
end
C_Item=C_Item or {}
C_Item.GetItemInfoInstant=function(link)
 local id=tonumber(tostring(link):match("item:(%d+)"))
 return id,"","",DeltaSimCatalog.items[id] and "INVTYPE_HAND" or equipment[id] or "",0,4,2
end
C_Item.GetItemInfo=function(link)
 local id=tonumber(tostring(link):match("item:(%d+)"))
 return "x",link,2,10,DeltaSimLevels[id] or 0,"","",1,"INVTYPE_HAND",0,prices[id]
end
requested={}
C_Item.RequestLoadItemDataByID=function(id) requested[id]=true end
-- Any of these would act for the player.
for _,name in ipairs({"GetQuestReward","CompleteQuest","AcceptQuest","DeclineQuest","CloseQuest"}) do
 _G[name]=function() error(name.." called by the addon") end
end
-- The reward window of the game, as QuestInfo.lua and QuestFrame.lua write it. A click on one of its buttons marks it, and
-- only the big button hands the quest in. An offered quest has the same buttons, that nothing chooses.
COMPLETE_QUEST="Terminer la quête"
QuestInfoFrame={itemChoice=0,rewardsFrame={RewardButtons={}}}
QuestFrameRewardPanel={IsVisible=function() return rewarding and QuestFrame:IsShown() or false end}
function QuestInfoItem_OnClick(self) if self.type=="choice" then QuestInfoFrame.itemChoice=self:GetID() end end
function hooksecurefunc(name,fn) assert(type(name)=="string");local old=_G[name];_G[name]=function(...) old(...);fn(...) end end
function rewardButtons(event)
 rewarding=event~="QUEST_DETAIL"
 QuestInfoFrame.chooseItems,QuestInfoFrame.itemChoice=rewarding and #offer>1 or nil,0
 local list=QuestInfoFrame.rewardsFrame.RewardButtons
 for i in pairs(list) do list[i]=nil end
 for kind,pack in pairs({choice=offer,reward=given}) do for i=1,#pack do
  list[#list+1]={type=kind,GetID=function() return i end,IsVisible=function() return QuestFrame:IsShown() and not replaced end}
 end end
end
function turnIn(list,event)
 offer=list;QuestFrame:Show();rewardButtons(event)
 mockEvent(event or "QUEST_COMPLETE");settle()
end
-- The page of the addon closes, as the client tells it.
function shut() local f=DeltaSim.frame;f:Hide();f.scripts.OnHide(f) end
-- The card of a reward, and the button of its page.
function area(e,tip)
 for _,c in ipairs(DeltaSim.questLayout(DeltaSim.quests.entries)) do
  if c.k=="hit" and (tip and c.tip==DeltaSim.texts[tip] or not tip and c.link==e.link) then return c end
 end
end
function settle(n) for i=1,n or 30 do advance() end;mockDrain(200000) end
function leave() QuestFrame:Hide();mockEvent("QUEST_FINISHED");settle(3) end
function visibleQuest() return DeltaSim.questFrame and DeltaSim.questFrame:IsShown() or false end
-- What a small window writes, one text a line and without its colours. Nothing leaves the window, no
-- click hides another, and nothing claims an exact number.
function read(commands,width,height)
 local t,hits={},{}
 for _,c in ipairs(commands) do
  assert(c.x>=0 and c.y>=0 and c.x+c.w<=width+.01 and c.y+c.h<=height+.01,c.k.." "..tostring(c.text))
  if c.k=="label" then t[#t+1]=(c.text:gsub("|cff%x%x%x%x%x%x",""):gsub("|r",""):gsub("\\194\\160"," ")) end
  if c.k=="hit" then
   for _,o in ipairs(hits) do assert(c.x>=o.x+o.w or o.x>=c.x+c.w or c.y>=o.y+o.h or o.y>=c.y+c.h,"overlapping clicks: "..tostring(c.tip).." / "..tostring(o.tip)) end
   hits[#hits+1]=c
  end
 end
 local all="\\n"..table.concat(t,"\\n").."\\n"
 assert(not all:find("± 0 ",1,true) and not all:find("à 0 ",1,true) and not all:find("± 0,0",1,true),"a margin of zero: "..all)
 return all
end
function texts()
 assert(visibleQuest() and not DeltaSim.questError,tostring(DeltaSim.questError))
 return read(DeltaSim.questLayout(DeltaSim.quests.entries),DeltaSim.quests.size(#DeltaSim.quests.entries))
end
-- A window shows whole numbers from ten up. The tooltip keeps the decimals.
function rounded(v)
 local a=math.abs(v)
 local n=a>=9.95 and math.floor(a+.5) or math.floor(a*10+.5)/10
 return (v<0 and "-" or "+")..(string.format("%g",n):gsub("%.",","))
end
function has(text) return texts():find("\\n"..text.."\\n",1,true)~=nil end
'''

def session(token="ROGUE",level=27,saved=None):
    vm=display.session(token,first=saved is None,level=level,saved=saved)
    if level<60:
        vm.execute(progression.SETUP)
        vm.execute("worn=%s;mockBags[0]={}"%progression.GEAR[token,27][0])
    vm.execute(QUEST,name="quest setup")
    return vm

def bind(vm):
    g=vm.globals()
    ui.l,ui.g,ui.s=vm,g,g.DeltaSim

def picture(vm,name):
    """Draw with the metrics of the real font: no text may leave its box."""
    if not ui.FONTS:return
    bind(vm)
    ui.draw(None,name,strict=True,commands=list(ui.s.questLayout(ui.s.quests.entries).values()),dims=ui.s.quests.size(len(ui.s.quests.entries)),scale=2)

def decision():
    vm=display.session()
    vm.execute('''
local D=DeltaSim.quests.decide
local function fact(slot,direction,open,...)
 local list={}
 for j,p in ipairs({...}) do list[j]={key=p[1],delta=p[2],neutral=p[3]} end
 return {kind="read",slot=slot,direction=direction,open=open,list=list,price=100}
end
local function sim(delta,margin,partial)
 return {kind="read",slot=5,delta=delta,margin=margin,partial=partial,price=100,
  direction=math.abs(delta)<=margin and "uncertain" or delta>0 and "gain" or "loss"}
end
local function check(name,list,status,pick,sell,open)
 local before=serialize(list)
 local r=D(list)
 assert(r.status==status and r.pick==pick and r.sell==sell and r.open==(open or 0),name.." : "..serialize(r))
 assert(serialize(list)==before and serialize(D(list))==serialize(r),name.." is not pure")
 return r
end
local up=fact(5,"gain",nil,{"agi",4},{"sta",2})
local loss=fact(10,"loss",nil,{"agi",-3})
local mixed=fact(9,nil,"mixed",{"agi",4},{"sta",-2})
-- Before level 60: one clear gain is pointed at, two gains only when one contains the other.
assert(check("one gain",{loss,up,mixed},"only",2).trades==1)
check("dominated",{fact(5,"gain",nil,{"agi",2}),up},"best",2)
check("same slot, no order",{fact(5,"gain",nil,{"agi",6}),up},"several")
-- Two gains for one place, one stronger and the other tougher: each says what it is for.
local strong,tough=fact(5,"gain",nil,{"agi",6},{"sta",1}),fact(5,"gain",nil,{"agi",4},{"sta",9})
local r=check("stronger or tougher",{loss,strong,tough},"several");assert(r.sides[2]=="kill" and r.sides[3]=="hold")
r=check("the other way round",{tough,strong},"several");assert(r.sides[1]=="hold" and r.sides[2]=="kill")
assert(not check("both ways",{fact(5,"gain",nil,{"agi",6},{"hit",1}),fact(5,"gain",nil,{"agi",9})},"several").sides)
assert(not check("two places",{fact(10,"gain",nil,{"agi",9}),tough},"several").sides)
assert(check("two slots",{fact(10,"gain",nil,{"agi",9}),up,loss},"several").count==2)
check("equal gains",{up,fact(5,"gain",nil,{"agi",4},{"sta",2})},"several")
-- The three weapons of the Whirlwind quest: a fifth of a point a second is the rounding of their blows.
check("rounded blows",{fact(16,"gain",nil,{"dps",14.5},{"str",16}),fact(16,"gain",nil,{"dps",14.7},{"str",16}),fact(16,"gain",nil,{"dps",14.5},{"str",16})},"several")
check("harder blows",{fact(16,"gain",nil,{"dps",14.5},{"str",16}),fact(16,"gain",nil,{"dps",15},{"str",16})},"best",2)
check("trade-offs",{mixed,loss},"trade")
check("other weapon type",{fact(16,nil,"type",{"dps",5}),loss},"trade")
local later=fact(3,"gain",nil,{"agi",8});later.later=true;later.usable=false
check("for later",{later,loss},"later",1)
check("a gain now wins",{later,up},"only",2)
-- An enchant left out of the comparison forbids ordering two pieces.
local bare=fact(5,"gain",nil,{"agi",1});bare.plain=true
check("enchant left out",{bare,up},"several")
-- Nothing helps: the vendor price decides, only when every piece was read and priced.
local cheap,dear=fact(10,"loss",nil,{"agi",-3}),fact(5,"equal")
cheap.price,dear.price=120,340
check("vendor",{cheap,dear,{kind="other",price=5}},"none",nil,2)
cheap.price=nil;check("price unknown",{cheap,dear},"none");cheap.price=120
check("unread piece",{cheap,dear,{kind="unread",price=900}},"unread",nil,nil,1)
check("unread but unusable",{cheap,dear,{kind="unread",usable=false,price=900}},"none",nil,3)
check("a gain beside an unread piece",{up,{kind="unread",price=900}},"only",1,nil,1)
check("only neutral numbers",{fact(5,nil,"aside",{"int",3,true}),loss},"none",nil,1)
check("armor lost",{fact(5,"loss","guard",{"armorValue",-3,true}),loss},"none",nil,1)
check("nothing readable",{{kind="unread"},{kind="other",price=1}},"unread",nil,nil,1)
check("no price at all",{{kind="other",price=0},{kind="other",price=0}},"none")
check("still loading",{up,{loading=true}},"waiting")
local unusable=fact(5,"gain",nil,{"agi",9});unusable.usable=false
check("unusable gain",{unusable,loss},"none",nil,1)
-- Level 60: the whole interval must be above every other choice.
check("clear",{sim(20,4),sim(10,5),sim(-3,2)},"best",1)
check("overlap",{sim(20,6),sim(12,5)},"lead",1)
check("touching",{sim(20,5),sim(10,5)},"lead",1)
check("uncertain rival",{sim(20,4),sim(9,12)},"lead",1)
check("partial rival",{sim(20,4),sim(40,5,true)},"lead",1)
check("partial below",{sim(20,4),sim(3,5,true)},"best",1)
check("no gain",{sim(1,4),sim(-3,2)},"flat")
check("losses",{sim(-9,4),sim(-3,2)},"none",nil,1)
local wait=sim(20,4);wait.waiting=true
check("not finished",{wait,sim(10,5)},"waiting")
-- An equipment score has no margin. A strict order is enough.
local a,b=sim(12,0),sim(9,0);a.margin,b.margin=nil,nil
check("scores",{b,a},"best",2)
''',name="decision")
    print("Decision: one gain, order, trade-offs, later, vendor price, unread pieces, intervals and scores, pure OK")

def leveling():
    vm=session()
    vm.execute('''
login()
local S=DeltaSim
local Q=S.quests
-- Three superior pieces and a potion. One brings more at the least than the others at the most (W.tilt, Path.lua), whatever its
-- place: it is named before any click. No fight, so no DPS.
turnIn({{id=776},{id=720},{id=118},{id=1978}})
assert(visibleQuest() and has("Quelle récompense choisir ?"))
assert(#Q.entries==4 and engineCalls==0 and not S.frame)
local s=Q.state()
assert(s.status=="best" and s.pick==1,serialize(s))
assert(Q.entries[1].tilt.low>Q.entries[2].tilt.high and Q.entries[1].tilt.low>Q.entries[4].tilt.high)
assert(has("Meilleur choix") and has("À prendre") and has("Pas un équipement") and not has("Compromis") and texts():find("\\nC’est mieux\\n+7,2 dégâts/s\\n+5 Agilité\\n",1,true) and not texts():find("DPS",1,true),texts())
-- Two pairs too close to each other: the player chooses.
leave();turnIn({{id=4253},{id=1978}});s=Q.state()
assert(s.status=="several" and s.count==2 and s.pick==nil and has("2 pièces supérieures, à toi de choisir"),serialize(s))
-- A pair that wins here and loses there, and nothing prevails: what it gains and what it costs stand first.
leave();assert(not visibleQuest() and #Q.entries==0)
turnIn({{id=2167},{id=720},{id=118}})
s=Q.state();assert(s.status=="only" and s.pick==2 and has("Seule pièce supérieure, 1 compromis à regarder") and has("À prendre") and has("+8 Force"),texts())
local a,b=texts():match("\\nIncertain\\n([^\\n]+)\\n([^\\n]+)\\n");assert(a and (a:sub(1,1)=="+")~=(b:sub(1,1)=="+"),texts())
leave();turnIn({{id=776},{id=720},{id=118},{id=1978}})
''')
    picture(vm,"quete-27")
    vm.execute('''
local S,Q=DeltaSim,DeltaSim.quests
-- Same reading as the tooltip, fact by fact. What counts for nobody of his role is in the window alone.
local e=Q.entries[2]
function IsShiftKeyDown() return true end;local body=tooltip(e.link);IsShiftKeyDown=nil
for _,fact in ipairs(e.row.facts) do assert(fact.neutral or mockTold(body,S.facts.cell(fact).text),body) end
-- The detail opens on that item. Nothing is chosen in the quest.
local n=#S.loot.recent
Q.detail(e);mockDrain(60000)
local v=S.essentialModel()
assert(v.page==1 and v.source==2 and v.selected.id==720 and v.selected.origin=="Récompense de quête" and #S.loot.recent==n+3)
assert(not visibleQuest());shut();assert(visibleQuest())
leave()
-- Nothing better: the best vendor price, stack included.
turnIn({{id=4768},{id=118,count=200},{id=1156,usable=true}})
local s=Q.state()
assert(s.status=="none",serialize(s))
assert(s.sell==nil);leave()
prices[1156]=250
turnIn({{id=4768},{id=118,count=5},{id=1156}})
s=Q.state()
assert(s.sell==1 and has("Aucune amélioration, meilleur prix : 4 pa 55 pc") and has("À vendre") and has("Pareil"),texts())
''')
    picture(vm,"quete-prix")
    vm.execute('''
local S,Q=DeltaSim,DeltaSim.quests
leave()
-- A piece that no source knows prevents both the vendor advice and any certainty.
turnIn({{id=4768},{id=99999}})
local s=Q.state();assert(s.open==1 and s.status=="unread" and not s.sell and has("Absent du catalogue"));leave()
turnIn({{id=720},{id=99999}})
s=Q.state();assert(s.status=="only" and s.pick==1 and has("Seule pièce supérieure, 1 pièce non comparée"));leave()
-- The client says what this character cannot wear, and what it already can.
turnIn({{id=720,usable=false},{id=4768}})
s=Q.state();assert(s.status=="none" and has("Inutilisable") and not s.pick);leave()
-- A better piece for later: the level is named, not hidden.
turnIn({{id=8250,usable=false},{id=4768}})
s=Q.state();assert(s.status=="later" and s.pick==1 and has("Rien pour maintenant, niveau 47 requis") and has("Plus tard") and has("Niveau 47 requis") and has("+4 Agilité"),texts())
''')
    picture(vm,"quete-plus-tard")
    vm.execute("leave();assert(engineCalls==0)")
    print("Before level 60: choice, trade-off, vendor price, unread, unusable and later pieces, detail OK")
    for token,ids in (("HUNTER",(279881,13136,279829)),("PALADIN",(279825,279885,279831))):
        vm=session(token)
        vm.execute("login();turnIn({%s})"%",".join("{id=%d}"%i for i in ids))
        vm.execute('''
local Q=DeltaSim.quests
-- The client confirms that mail or plate can be worn: the reading is no longer withheld.
for _,e in ipairs(Q.entries) do assert(e.usable and e.open~="armor" and e.row.facts,e.name) end
assert(not has("Armure à vérifier") and engineCalls==0)
''')
        picture(vm,"quete-"+token.lower())
        print(token,"level 27 quest choice, armor confirmed by the client OK")

def level_sixty():
    vm=session(level=60)
    vm.execute(display.ROGUE_LOGIN+'''
local S,Q=DeltaSim,DeltaSim.quests
prices={}
turnIn({{id=17068},{id=8250},{id=18821}})
assert(visibleQuest() and not S.busy and engineCalls>0)
local s=Q.state()
assert((s.status=="best" or s.status=="lead") and Q.entries[s.pick].id==17068,serialize(s))
for i,e in ipairs(Q.entries) do
 local r=e.item.result
 assert(r.best and r.n>=24 and e.delta==r.best.delta and e.margin==r.best.margin and has(rounded(e.delta)),e.name.." "..texts())
 -- Same numbers as a click in the bags for the same item.
 for _,bag in ipairs(S.loot.bags) do if bag.key==e.item.key then assert(S.verdict.current(bag).slot==e.slot) end end
end
''')
    picture(vm,"quete-60")
    vm.execute('''
local S,Q=DeltaSim,DeltaSim.quests
leave()
-- Two close rings: the lead is not a promise, and the button extends the fights of both.
turnIn({{id=18821},{id=19325},{id=17068}});leave()
turnIn({{id=18821},{id=13098}})
local s=Q.state()
local before=Q.entries[1].item.result.n
Q.refine();settle(60)
assert(not Q.refining() and not S.busy)
for _,e in ipairs(Q.entries) do if e.delta then assert(e.item.result.n>=200 and e.item.result.n>=before,e.item.result.n) end end
leave()
-- Closing the quest stops its own calculation, and a combat hides the window until it ends.
S.newSeed();for _,item in ipairs(S.loot.bags) do item.result=nil end
DeltaSimDB.lootAuto=false;SlashCmdList.DELTASIM("auto off")
offer={{id=12590},{id=17068}};QuestFrame:Show();mockEvent("QUEST_COMPLETE")
for i=1,9 do advance() end
assert(S.busy and Q.state().status=="waiting" and has("Comparaison en cours…"))
QuestFrame:Hide();mockEvent("QUEST_FINISHED")
assert(not S.busy and not visibleQuest())
turnIn({{id=12590},{id=17068}});assert(visibleQuest())
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");for i=1,5 do advance() end;assert(not visibleQuest())
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");settle();assert(visibleQuest() and Q.state().status~="waiting")
-- New equipment voids the answers and computes them again.
local old=Q.entries[1].item.result
S.live.gear[3]=8250;S.changed();settle()
assert(Q.entries[1].item.result and Q.entries[1].item.result~=old)
leave()
''')
    for token,ep in (("HUNTER",True),("PALADIN",False)):
        vm=session(token,level=60)
        vm.globals().useEP=ep
        vm.execute(display.CLASS_LOGIN+'''
prices={}
turnIn({{id=12082},{id=11926},{id=15062}})
local S,Q=DeltaSim,DeltaSim.quests
local s=Q.state()
assert(s.status~="waiting" and visibleQuest(),serialize(s))
local all=texts()
if useEP then assert(all:find(" EP\\n",1,true) and not all:find("DPS",1,true) and not all:find("±",1,true) and not all:find("près",1,true),all) else assert(all:find(" DPS près\\n",1,true),all) end
''')
        picture(vm,"quete-60-"+token.lower())
    print("Level 60: simulated order, refinement, combat, cancellation, new equipment, score mode OK")

def drakkisath():
    # A real turn-in, 21 December 2026: Eranikus and Hand of Justice worn, Drakkisath's three rewards.
    # After 60 fights Eye of the Beast read -16.9 and -15.1, against the wrong slot.
    vm=session(level=60)
    vm.execute('''
login=function()
 local p=DeltaSimPresets[9]
 worn,enchant={},{}
 for k,v in pairs(p.gear) do worn[k]=v end
 for k,v in pairs(p.ench) do enchant[k]=v end
 worn[13],worn[14]=10455,11815
 enchant[16],enchant[17]=803,803
 mockBags[0]={}
 GetInventoryItemID=function(_,s) return worn[s] end
 GetInventoryItemLink=function(_,s) return worn[s] and mockItem(worn[s],enchant[s]) or nil end
 mockEvent("ADDON_LOADED","DeltaSim")
 DeltaSimDB.talentString=p.code
 mockEvent("PLAYER_ENTERING_WORLD");settle()
end
''')
    return vm

def trinkets(seed):
    vm=drakkisath()
    vm.globals().seed=seed
    vm.execute('''
login();prices={}
local S,Q=DeltaSim,DeltaSim.quests
S.seed=seed*7919
offer={{id=13966},{id=13968},{id=13965}};QuestFrame:Show();rewardButtons();mockEvent("QUEST_COMPLETE")
local first,longer,steps=nil,false,{}
for i=1,200000 do
 local busy=advance()
 local s=Q.state()
 if s.status~="waiting" then
  if not first then first=Q.entries[2].item.result;assert(first.n==60) end
  -- The bags, the window and a click stay available: nothing holds the foreground.
  if Q.refining() then longer=true;assert(not S.busy and has("Calcul prolongé…")) end
  -- Eye of the Beast is settled by the first sixty fights since both sides share their luck
  -- (docs/MOTEUR.md): Blackhand's Breadth is the piece that asks for more.
  for _,e in ipairs(Q.entries) do steps[e.item.result.n]=true end
 else assert(not first,"the finished answer left the screen") end
 if not busy then break end
end
assert(first and longer and steps[60] and steps[200],serialize(steps))
local s=Q.state()
assert(s.status=="best" and s.pick==3 and has("Meilleur choix") and has("Clique sur une récompense pour la choisir."),texts())
for _,e in ipairs(Q.entries) do
 local r=e.item.result
 local a,b=r.rows[1],r.rows[2]
 local margin=math.sqrt(a.margin^2+b.margin^2)
 assert(r.n==600 or math.abs(a.delta-b.delta)>margin or margin<=3,e.name)
 assert(e.slot==13,e.name.." is compared with slot "..e.slot)
end
local tyranny,eye,breadth=Q.entries[1],Q.entries[2],Q.entries[3]
assert(math.abs(eye.delta-tyranny.delta)<6 and eye.delta<0 and breadth.delta-breadth.margin>0,eye.delta.." "..tyranny.delta)
-- Both slots with their margins on the tooltip of each card, and the exact number behind the rounded one.
local n=0
for _,c in ipairs(S.questLayout(Q.entries)) do
 if c.k=="hit" and c.nativeTip and c.nativeTip:find("Bijou 1   ·   ",1,true) then
  n=n+1;assert(select(2,c.nativeTip:gsub(" DPS ± %d","")) ==2 and c.nativeTip:find((S.verdict.amount(Q.entries[n].row)),1,true) and has(rounded(Q.entries[n].delta)),c.nativeTip)
 end
end
assert(n==3)
-- One scale for the three bars: the lit part of each one follows its number.
local lit,bars={},{}
for _,c in ipairs(S.questLayout(Q.entries)) do if c.k=="skin5" and c.h==9 and not c.alpha then lit[#lit+1]=c.w end end
assert(#lit==3)
for j,e in ipairs(Q.entries) do bars[j]=lit[j]/math.abs(e.delta) end
assert(math.abs(bars[1]-bars[2])<1e-6 and math.abs(bars[2]-bars[3])<1e-6,table.concat(bars," "))
''')
    if seed==1:picture(vm,"quete-bijoux")
    print("Trinkets of a real turn-in, draw",seed,": extra fights in the background, right slot, margins OK")

def trinkets_stop():
    vm=drakkisath()
    vm.globals().DeltaSim.seed=7919
    vm.execute('''
login();prices={}
local S,Q=DeltaSim,DeltaSim.quests
-- Leaving stops the extra fights. So does a fight, and new equipment voids them.
S.newSeed();settle()
local function opened()
 for draw=1,8 do
  offer={{id=13966},{id=13968},{id=13965}};QuestFrame:Show();rewardButtons();mockEvent("QUEST_COMPLETE")
  for i=1,60000 do
   local busy=advance()
   if Q.state().status~="waiting" then if Q.refining() then return end;if not busy then break end end
  end
  -- Sixty fights were enough with this luck: nothing to stop here, another draw.
  leave();S.newSeed();settle()
 end
 error("never refined")
end
opened();for i=1,40 do advance() end
QuestFrame:Hide();mockEvent("QUEST_FINISHED")
local calls=engineCalls;settle();assert(engineCalls-calls<=2,"still computing after the quest was closed")
S.newSeed();settle();opened()
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");calls=engineCalls;for i=1,60 do advance() end
assert(engineCalls==calls and not visibleQuest())
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");settle()
assert(visibleQuest() and not Q.refining() and Q.entries[3].item.result.n>=200)
leave()
-- Without automatic comparisons the window still finishes its own answers.
SlashCmdList.DELTASIM("auto off")
local n
for draw=1,8 do
 S.newSeed();settle();turnIn({{id=13966},{id=13965}})
 assert(not Q.refining() and Q.entries[2].slot==13);n=Q.entries[2].item.result.n;leave()
 if n>=200 then break end
end
assert(n>=200,n)
''')
    print("Extra fights stop with the quest, a fight or new equipment, and work without automatic comparisons OK")

def single():
    """A player's report, 22 December 2026: nothing opened for a quest with one reward."""
    vm=session()
    vm.execute('''
login()
local Q=DeltaSim.quests
local function one(choices,rewards,event) given=rewards or {};turnIn(choices or {},event) end
-- One object to choose, or one given in any case.
one({{id=720}});assert(visibleQuest() and has("Ta récompense") and has("Mieux que tes gants") and has("Mains, à la place de tes gants") and has("À porter") and has("Tu la reçois en rendant la quête."),texts());leave()
one(nil,{{id=720}});assert(visibleQuest() and has("Mieux que tes gants") and Q.entries[1].given);leave()
one(nil,{{id=720}},"QUEST_DETAIL");assert(visibleQuest());leave()
-- Started by an item or by a place: the game puts it in its list and closes it, no window shows. Nothing is read there.
offer,given={},{{id=720}};mockEvent("QUEST_DETAIL",11122);settle();assert(not Q.active and not visibleQuest())
QuestGetAutoAccept,QuestIsFromAreaTrigger=function() return true end,function() return true end;mockEvent("QUEST_DETAIL",0);settle();assert(not Q.active)
QuestIsFromAreaTrigger=function() return false end;one(nil,{{id=720}},"QUEST_DETAIL");assert(visibleQuest());leave();QuestGetAutoAccept,QuestIsFromAreaTrigger=nil,nil
one(nil,{{id=1978},{id=118},{id=776}});assert(visibleQuest() and #Q.entries==2 and has("Tes récompenses"),texts());leave()
-- Not better: said plainly, with what a merchant gives.
prices[2167]=1520;one(nil,{{id=2167}});assert(has("Incertain, des gains et des pertes") and has("Tu la reçois en rendant la quête. Prix au marchand : 15 pa 20 pc."),texts());leave()
one(nil,{{id=776}});assert(has("Mieux que ta dague") and has("À porter") and texts():find("\\n+7,2 dégâts/s\\n+5 Agilité\\n",1,true),texts());leave()
one(nil,{{id=8250,usable=false}});assert(has("Rien pour maintenant, niveau 47 requis") and has("Plus tard"),texts());leave()
one(nil,{{id=99999}});assert(visibleQuest() and has("Absent du catalogue"),texts());leave()
-- Another type of weapon: what there is to check is named, alone or among others.
one(nil,{{id=3935}});assert(has("Type d’arme différent") and has("Main droite, à la place de ta dague") and not has("À porter"),texts());leave()
one({{id=3935},{id=720}});assert(has("À vérifier") and has("Type d’arme différent"),texts());leave()
-- Money, a potion or a currency open nothing, and nothing keeps running.
for _,q in ipairs({{},{{id=118}},{{id=118,currency=true}}}) do one(nil,q);assert(not visibleQuest());leave() end
one({{id=118}});assert(not visibleQuest());leave()
-- With a real choice, what is given besides stays out of the comparison.
one({{id=720},{id=1978}},{{id=776}});assert(#Q.entries==2 and has("Quelle récompense choisir ?"));leave()
-- The link can arrive after the window of the game.
given={{id=720,slow=true}};offer={};QuestFrame:Show();mockEvent("QUEST_COMPLETE");for i=1,20 do advance() end
assert(not visibleQuest());given[1].slow=nil;mockEvent("QUEST_ITEM_UPDATE");settle();assert(visibleQuest() and has("Mieux que tes gants"));leave()
-- An empty slot is not a piece to compare with.
worn[10]=nil;mockEvent("PLAYER_EQUIPMENT_CHANGED",10);settle()
one({{id=720}});assert(has("C’est mieux, l’emplacement est vide") and has("Mains, emplacement libre"),texts());leave()
worn[10]=4768;mockEvent("PLAYER_EQUIPMENT_CHANGED",10);settle();one({{id=720}})
''')
    picture(vm,"quete-seule")
    vm=drakkisath()
    vm.execute('''
login();prices={}
local Q=DeltaSim.quests
given={{id=17068}};offer={};QuestFrame:Show();mockEvent("QUEST_COMPLETE");settle()
local e=Q.entries[1]
assert(visibleQuest() and has("Mieux que "..(e.slot==16 and "ta masse" or "ta hache")) and has(rounded(e.delta)) and not Q.refining(),texts());leave()
given={{id=13966}};mockEvent("QUEST_COMPLETE");QuestFrame:Show();settle();assert(has("Moins bien que ton bijou") and has(rounded(Q.entries[1].delta)) and not has("À porter"),texts());leave()
''')
    print("Single reward: chosen or given, better, worse, later, unread, nothing for a potion or a currency OK")

def choosing():
    """A player's report, 23 December 2026: a click on a reward is meant for the reward, not for the window of the addon."""
    vm=session()
    vm.execute('''
login()
local S,Q=DeltaSim,DeltaSim.quests
local function marked() return QuestInfoFrame.itemChoice end
local function chosen() local n=0;for _ in texts():gmatch("\\nChoisie\\n") do n=n+1 end;return n end
turnIn({{id=776},{id=1,currency=true},{id=720},{id=118}})
assert(has("Clique sur une récompense pour la choisir.") and has("À prendre") and chosen()==0 and marked()==0,texts())
-- One click marks the same reward in the window of the game: its third one, a currency stands between. Nothing else moves.
local e=Q.entries[2];assert(e.index==3 and Q.selectable(e))
assert(area(e).tip:find("Clique pour choisir cette récompense. Tu la prends ensuite avec « Terminer la quête ».",1,true),area(e).tip)
area(e).fn("LeftButton")
assert(marked()==3 and Q.chosen(e) and not S.frame and visibleQuest() and chosen()==1 and has("Choisie. Il reste à cliquer « Terminer la quête »."),texts())
assert(area(e).tip:find("C’est ton choix.",1,true) and has("À prendre"),"the advice stays on its card")
-- Any reward can be taken, a potion too. The advice is one of them, and gives its place to the choice.
area(Q.entries[3]).fn("LeftButton");assert(marked()==4 and chosen()==1)
area(Q.entries[1]).fn("LeftButton");assert(marked()==1 and chosen()==1 and not has("À prendre"),texts())
-- The other way: a click in the window of the game shows on the cards, without waiting for anything.
local drawn;local paint=S.paintQuest;S.paintQuest=function(list) drawn=list;paint(list) end
QuestInfoItem_OnClick(QuestInfoFrame.rewardsFrame.RewardButtons[3]);S.paintQuest=paint
assert(drawn==Q.entries and Q.chosen(e) and chosen()==1)
-- The page has its own button. The rewards stand in its list, this window steps aside and comes back with the choice.
area(e,"quest.detailTip")
local more={};for _,c in ipairs(S.questLayout(Q.entries)) do if c.tip==S.texts["quest.detailTip"] then more[#more+1]=c end end
assert(#more==2,"a button for each piece of equipment, none for the potion: "..#more)
more[1].fn("LeftButton");mockDrain(60000)
local v=S.essentialModel();assert(S.frame:IsShown() and not visibleQuest() and v.source==2 and v.selected.id==776 and marked()==3)
local list={};for _,i in ipairs(S.loot.recent) do list[i.id]=i.origin end;assert(list[776]=="Récompense de quête" and list[720]=="Récompense de quête" and not list[118])
settle();assert(not visibleQuest(),"it stays aside while the page is read")
shut();assert(visibleQuest() and Q.chosen(e) and chosen()==1)
-- Aside, the command brings it back. A quest that ends while the page is open leaves nothing behind.
Q.detail(e);assert(not visibleQuest());SlashCmdList.DELTASIM("quetes");settle(3);assert(visibleQuest())
Q.detail(e);leave();shut();settle(3);assert(not visibleQuest() and not Q.aside)
-- An offered quest, a reward that comes alone or another addon in place of that window: nothing to mark, and it is said.
turnIn({{id=776},{id=720}},"QUEST_DETAIL");e=Q.entries[1]
assert(not Q.selectable(e) and not area(e).fn and area(e).tip:find("Tu choisiras en rendant la quête.",1,true) and area(e,"quest.detailTip"));Q.choose(e);assert(marked()==0);leave()
turnIn({{id=720}});e=Q.entries[1];assert(not Q.selectable(e) and not area(e).fn and area(e,"quest.detailTip"));Q.choose(e);assert(marked()==0)
area(e,"quest.detailTip").fn("LeftButton");mockDrain(60000);assert(S.frame:IsShown() and not visibleQuest());shut();assert(visibleQuest());leave()
replaced=true;turnIn({{id=776},{id=720}});e=Q.entries[1]
assert(not Q.selectable(e) and has("Le choix se fait dans la fenêtre de quête.") and area(e).tip:find("Le choix se fait dans la fenêtre de quête.",1,true));Q.choose(e);assert(marked()==0);leave();replaced=nil
for _,broken in ipairs({"QuestInfoFrame","QuestFrameRewardPanel","QuestInfoItem_OnClick"}) do
 local old=_G[broken];turnIn({{id=776},{id=720}});_G[broken]=nil;Q.draw();assert(visibleQuest() and not Q.selectable(Q.entries[1]) and has("Le choix se fait dans la fenêtre de quête."),broken);_G[broken]=old;leave()
end
-- The client would not finish with a choice that came from here: said once, never tried again, and only then.
turnIn({{id=776},{id=720}});e=Q.entries[1]
mockEvent("ADDON_ACTION_FORBIDDEN","DeltaSim","something else");assert(Q.selectable(e),"nothing was marked here")
Q.choose(e);mockEvent("ADDON_ACTION_FORBIDDEN","Another","x");assert(Q.selectable(e))
local said={};local out=print;print=function(...) said[#said+1]=table.concat({...}," ") end
mockEvent("ADDON_ACTION_FORBIDDEN","DeltaSim","x");mockEvent("ADDON_ACTION_BLOCKED","DeltaSim","x");print=out
assert(#said==1 and said[1]:find("Clique la récompense dans la fenêtre de quête",1,true) and DeltaSimDB.questClick==false and not Q.selectable(e) and has("Le choix se fait dans la fenêtre de quête."))
leave();turnIn({{id=776},{id=720}});assert(not Q.selectable(Q.entries[1]));DeltaSimDB.questClick=nil;Q.draw();assert(Q.selectable(Q.entries[1]))
-- In combat the window is gone, and nothing is marked.
e=Q.entries[1];mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");Q.choose(e);assert(marked()==0 and not visibleQuest());mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED");settle();assert(visibleQuest())
area(e).fn("LeftButton")
''')
    picture(vm,"quete-choisie")
    print("Choosing: a click marks the reward in the window of the game, both ways; its page has a button and the window steps aside; offered, alone, replaced, refused OK")

def names():
    """Every item name of the three classes stays whole in the box of each small window. A layout only
    knows the length of a name: one drawing for each length gives the letter and the lines, and all the
    names of that length are measured against them."""
    if not ui.FONTS:return
    import functools
    from PIL import Image,ImageDraw,ImageFont
    pen=ImageDraw.Draw(Image.new("RGB",(4,4)))
    font=functools.lru_cache(None)(lambda n:ImageFont.truetype(str(ui.FONTS/"segoeui.ttf"),n))
    done=set()
    for token in ("ROGUE","HUNTER","PALADIN"):
        rules,all_names=session(token).execute('''
login()
local S,Q,R,db=DeltaSim,DeltaSim.quests,DeltaSim.reminders,DeltaSimCatalog
Q.state=function() return {status="unread",open=1,trades=0} end
local item
for id in pairs(db.items) do
 item=S.loot.parse(mockItem(id))
 if item then S.loot.calculate(item,60);if item.result and item.result.facts then break end end
end
local verdict=S.verdict.of(item,item.result)
item.origin="Sac à dos"
local owned={item=item,row=verdict.rows[verdict.best or 1],verdict=verdict,id=item.id,place="Sac à dos",quality=2}
R.rows={owned}
local out,names,seen={},{},{}
local function keep(box,commands,name)
 for _,c in ipairs(commands) do
  if c.k=="label" and c.text==name then out[#out+1]=table.concat({box,#name,c.size,c.w,c.h,c.lines or 1},"\\t");return end
 end
 error("no name on the window: "..name)
end
for _,i in pairs(db.items) do
 local name=i.name
 if name then
  names[#names+1]=name
  if not seen[#name] then
   seen[#name]=true
   local list={}
   for n=1,4 do
    list[n]={id=1,name=n==1 and name or "",kind="unread",quality=2}
    Q.single=n==1 or nil;keep(n,S.questLayout(list),name)
   end
   owned.name,item.name=name,name
   keep("reminder",S.reminderLayout(R.rows),name);keep("loot",S.rollLayout({item=item,seconds=40}),name)
  end
 end
end
return table.concat(out,"\\n"),table.concat(names,"\\n")
''')
        by_length={}
        for name in set(all_names.split("\n"))-done:by_length.setdefault(len(name.encode()),[]).append(name);done.add(name)
        for rule in rules.split("\n"):
            box,length,size,w,h,most=rule.split("\t")
            size,w,most=round(float(size)),float(w),int(most)
            for name in by_length.get(int(length),()):
                lines=ui.wrapped(pen,name,font(size),w) if most>1 else [name]
                assert len(lines)<=most and len(lines)*size*1.18<=float(h)+2 and all(pen.textlength(q,font=font(size))*ui.GAME<=w+.5 for q in lines),(box,name,size,w,lines)
    print(len(done),"item names of the three classes whole in the six boxes of the small windows OK")

def lifecycle():
    vm=session()
    vm.execute('''
login()
local S,Q=DeltaSim,DeltaSim.quests
-- No window without a piece of equipment.
turnIn({});assert(not visibleQuest());leave()
turnIn({{id=118},{id=858}});assert(not visibleQuest(),"two potions");leave()
-- A currency among the choices is not an item.
turnIn({{id=720},{id=1,currency=true},{id=776}});assert(#Q.entries==2 and visibleQuest());leave()
-- The offer shows the same choice, unless the game keeps the rewards hidden.
-- Offered, not finished: nothing says to take one of them now. The same rewards at the end ask the question.
turnIn({{id=720},{id=776}},"QUEST_DETAIL");assert(visibleQuest())
assert(has("Les récompenses de cette quête") and has("Rien à choisir maintenant : ce sera en rendant la quête.") and not has("À prendre") and not has("Quelle récompense choisir ?"),shownText and shownText() or "offer")
leave()
turnIn({{id=720},{id=776}});assert(visibleQuest() and has("Quelle récompense choisir ?") and not has("Les récompenses de cette quête"));leave()
hidden=true;turnIn({{id=720},{id=776}},"QUEST_DETAIL");assert(not visibleQuest());leave()
turnIn({{id=720},{id=776}});assert(visibleQuest(),"hidden rewards are shown at completion");leave();hidden=false
-- Items still loading: the client is asked once and the list completes by itself.
offer={{id=720,slow=true},{id=776,slow=true}};QuestFrame:Show();mockEvent("QUEST_COMPLETE")
for i=1,20 do advance() end
assert(requested[720] and requested[776] and has("Chargement…") and Q.state().status=="waiting")
offer[1].slow=nil;offer[2].slow=nil;mockEvent("QUEST_ITEM_UPDATE");settle()
assert(not Q.loading and Q.state().status=="best" and not has("Chargement…"));leave()
-- Beside the quest window, past the portrait the client may show there, until the player drags it.
local where
turnIn({{id=720},{id=776}})
S.questFrame.SetPoint=function(self,point,relative) where=relative end
Q.draw();assert(where==QuestFrame)
QuestModelScene=CreateFrame("Frame");Q.draw();assert(where==QuestModelScene)
QuestModelScene:Hide();Q.draw();assert(where==QuestFrame)
S.questFrame.StartMoving=function() end
S.questFrame.scripts.OnDragStart(S.questFrame);where=nil;Q.draw();assert(where==nil and visibleQuest());leave()
-- The whole list can arrive late, or change while the window is open. Known answers are kept.
turnIn({});assert(not visibleQuest())
offer={{id=720},{id=776}};mockEvent("QUEST_ITEM_UPDATE");settle();assert(visibleQuest() and #Q.entries==2)
local first=Q.entries[1]
offer={{id=720},{id=1978}};mockEvent("QUEST_ITEM_UPDATE");settle()
assert(Q.entries[1]==first and Q.entries[2].id==1978 and Q.state().status~="waiting");leave()
-- Closed for this quest only. The command brings it back, and turns it off for good.
turnIn({{id=720},{id=776}});Q.dismiss();assert(not visibleQuest())
mockEvent("QUEST_ITEM_UPDATE");settle();assert(not visibleQuest())
SlashCmdList.DELTASIM("quetes");settle();assert(visibleQuest())
leave();turnIn({{id=720},{id=776}});assert(visibleQuest())
SlashCmdList.DELTASIM("quetes off");assert(not visibleQuest() and DeltaSimDB.questPopup==false);leave()
turnIn({{id=720},{id=776}});assert(not visibleQuest());leave()
SlashCmdList.DELTASIM("quetes on");turnIn({{id=720},{id=776}});assert(visibleQuest())
-- The next page of the quest giver closes it.
mockEvent("QUEST_GREETING");settle(3);assert(not visibleQuest())
-- Hovering the reward itself works even when the client exposes only its position.
offer={{id=720}}
GameTooltip.link=nil
GameTooltip.shown=true;GameTooltip.lines={};GameTooltip:AddLine("Native item");GameTooltip:AddLine("Other addon")
local get=GameTooltip.GetItem;GameTooltip.GetItem=nil
GameTooltip.data={id=720};GameTooltip.info={getterName="GetQuestItem",getterArgs={"choice",1}}
mockItemTooltip(GameTooltip,GameTooltip.data);mockDrain(60000)
assert(GameTooltip:body():find("Mieux",1,true) and not GameTooltip:body():find("tes gants",1,true),GameTooltip:body())
GameTooltip.GetItem=get;GameTooltip:Hide()
assert(engineCalls==0)
''')
    saved=display.logout(vm)
    assert '"questPopup"]=true' in saved
    print("Lifecycle: offer, hidden rewards, currency, loading, close, command, next page, reward tooltip, saved choice OK")

if __name__=="__main__":
    import parallel
    parallel.run("quests",[(n,()) for n in ("decision","leveling","level_sixty","single","choosing","names","trinkets_stop","lifecycle")]+[("trinkets",(k,)) for k in (1,2,3)])
    print("Quest reward choices OK")
