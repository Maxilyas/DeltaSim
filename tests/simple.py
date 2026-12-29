"""What a new player meets: the tooltip first. Two lines with the DPS of his level, a sign on the reward to take and on a loot roll,
nothing that opens by itself, the news of a level waiting in the window, one switch for who wants to be accompanied, and in a fight only
the answers known already. Add --zip <archive>, or the names of functions to run."""
import sys
import display,progression,quests

COMMON='''
mockSimple=true
S=DeltaSim
-- What the tooltip of a piece says, one line after another, without its pictures and its colours.
function read(id,shift)
 local down=IsShiftKeyDown
 if shift then IsShiftKeyDown=function() return true end end
 GameTooltip:hover(mockItem(id));local ok,err=pcall(mockDrain,60000);IsShiftKeyDown=down;assert(ok,err)
 local out={}
 for line in (GameTooltip:body().."\\n"):gmatch("(.-)\\n") do
  local bar=line:find("native.tga:10:",1,true)
  line=line:gsub("|T[^|]*|t",""):gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r",""):gsub("\\194\\160"," ")
  if bar then line="#" end
  line=line:gsub("^%s+",""):gsub("%s+"," ")
  if line:gsub("%s","")~="" then out[#out+1]=line end
 end
 return table.concat(out," / "),#out
end
function opened() return S.questFrame and S.questFrame:IsShown() or S.rollFrame and S.rollFrame:IsShown() or S.reminderFrame and S.reminderFrame:IsShown() or false end
-- The sign that a button of the game carries: up, mixed, same, or nil.
function sign(button)
 local t=button.textures and button.textures[1]
 if not t or not t.shown then return nil end
 for name,p in pairs(DeltaSimNative) do if name:find("^mark_") and p[1]==t.coord[1] and p[3]==t.coord[3] then return (name:gsub("^mark_","")) end end
 return "?"
end
function pictured(button)
 function button:CreateTexture() local t={SetTexture=function() end,SetSize=function() end,SetPoint=function(z,p,to) z.to=to end}
  function t:SetTexCoord(...) self.coord={...} end function t:Show() self.shown=true end function t:Hide() self.shown=false end
  self.textures=self.textures or {};self.textures[#self.textures+1]=t;return t end
 return button
end
'''
QUESTS='''
-- The buttons of the quest frame carry a picture, on which the sign stands.
local plain=rewardButtons
function rewardButtons(event) plain(event);for _,b in ipairs(QuestInfoFrame.rewardsFrame.RewardButtons) do pictured(b).Icon={} end end
function signs() local out={} for _,b in ipairs(QuestInfoFrame.rewardsFrame.RewardButtons) do out[#out+1]=sign(b) or "-" end return table.concat(out," ") end
'''
# The points of a Rogue of level 27: the client without a game gives none (tools/advice.py does the same).
TALENTS='''
local C=DeltaSimCharacter;local read=C.Read
function C.Read(settings) local p=read(settings);p.talents=C.ParseTalentString("-32003301120111");p.sources.talents="code";return p end
'''
def session(level=27,saved=None):
    vm=display.session("ROGUE",first=saved is None,level=level,saved=saved)
    vm.execute(progression.SETUP)
    vm.execute("worn=%s;mockBags[0]={}"%progression.GEAR["ROGUE",27][0])
    vm.execute(quests.QUEST,name="quest setup");vm.execute(COMMON,name="tests/simple.py");vm.execute(QUESTS,name="tests/simple.py")
    if level>=10:vm.execute(TALENTS)
    return vm
LOGIN='mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");settle()\n'

def tooltip():
    """Two lines, then the way to the rest for a while. Shift tells everything, and the hint leaves."""
    vm=session();vm.execute(LOGIN)
    print(vm.execute('''
assert(S.beta.on() and S.sheet.at==27,"the DPS of his level from the first day")
for _,id in ipairs({720,776,8250,16886,1978}) do
 local text,n=read(id)
 -- A weapon that goes in either hand, like a ring, has one line more: the second place.
 assert(n<=(#S.loot.parse(mockItem(id)).slots>1 and 4 or 3) and text:find("Maj : le détail",1,true),text)
 assert(n<3 or text:find(" / # / ",1,true) and text:find("DPS",1,true),text)
 assert(not text:find("bêta",1,true) and not text:find("combats",1,true),text)
end
local gain=read(720);assert(gain:find("^Mieux ") and gain:find("+%d[%d,]* DPS"),gain)
local later=read(8250);assert(later:find("^Plus tard, au niveau 47"),later)
-- Everything with Shift, and the hint has done its work.
local whole,n=read(720,true);assert(n>3 and whole:find("bêta",1,true) and whole:find("Agilité",1,true) or whole:find("Force",1,true),whole)
local short,m=read(720);assert(m==2 and short:find(" / #",1,true),short)
-- The statistics always, or everything always: a setting.
DeltaSimDB.tips="stats";local stats,k=read(720);assert(k>m and stats:find("bêta",1,true),stats)
DeltaSimDB.tips,DeltaSimDB.detailed=nil,true;local all=select(2,read(720));assert(all>=n);DeltaSimDB.detailed=nil
-- A player who never presses Shift reads the hint on his first pieces only.
DeltaSimDB.hinted=nil;local told=0
for i=1,40 do if read(i%2==0 and 720 or 776):find("Maj",1,true) then told=told+1 end end
assert(told==15,told)
-- The game fills the tooltip again five times a second while the mouse rests: that is still one piece, and its line stays.
DeltaSimDB.hinted=14;read(776)
DeltaSimDB.hinted=14;for i=1,60 do assert(read(720):find("Maj",1,true),i) end
assert(DeltaSimDB.hinted==15,DeltaSimDB.hinted);assert(not read(776):find("Maj",1,true))
-- Shift on a piece that was just counted: its line leaves for good.
DeltaSimDB.hinted=nil;read(720);read(720,true);assert(not read(720):find("Maj",1,true))
-- Without the DPS, the same two lines with what counts for him.
S.beta.set(false);settle();local plain=read(720);assert(plain:find("^Mieux ") and not plain:find("DPS",1,true) and plain:find(" / #",1,true),plain)
return "Tooltip: "..gain.." OK"
'''))

def fight():
    """In a fight the answer known already still shows, with Shift too. A piece that somebody looks at has its own (tests/melee.py), and nothing else."""
    vm=session();vm.execute(LOGIN)
    print(vm.execute('''
local before=read(720)
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");local calls=engineCalls
GameTooltip:hover(mockItem(720));assert(GameTooltip:body():find("DPS",1,true),"known: "..GameTooltip:body())
IsShiftKeyDown=function() return true end;mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",1);local long=GameTooltip:body()
IsShiftKeyDown=function() return false end;mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",0)
assert(#long>#GameTooltip:body() and long:find("bêta",1,true),long)
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");settle()
-- A link of the chat is filled once by the game: what was still computing when the fight started goes on.
ItemRefTooltip:hover(mockItem(2941),"GetHyperlink");local wait=ItemRefTooltip:body()
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");assert(not wait:find("DPS",1,true),wait);for i=1,900 do advance() end;assert(ItemRefTooltip:body():find("DPS",1,true) or ItemRefTooltip:body():find("niveau",1,true),ItemRefTooltip:body());ItemRefTooltip:Hide()
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");settle();mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED")
GameTooltip:hover(mockItem(1978,0,0));for i=1,40 do advance() end
GameTooltip:hover(mockItem(2942));for i=1,900 do advance() end;assert(GameTooltip:body()~="","no answer under the mouse")
GameTooltip:Hide();for i=1,20 do advance() end;calls=engineCalls;for i=1,40 do advance() end;assert(engineCalls==calls,"fights computed for nobody")
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");settle()
assert(read(720):gsub(" / Maj.*","")==before:gsub(" / Maj.*",""))
return "In a fight: the answers already known, and no computing OK"
'''))

def rewards():
    """Nothing opens beside the quest. One arrow on the reward to take, whether the quest is offered or handed in."""
    vm=session();vm.execute(LOGIN)
    print(vm.execute('''
local Q=S.quests
turnIn({{id=118},{id=720},{id=4768}})
assert(not opened() and Q.active)
settle(200)
local d=Q.state();assert(signs()=="- up -",signs().." "..tostring(d.status).." "..tostring(d.pick))
assert(QuestInfoFrame.rewardsFrame.RewardButtons[2].textures[1].to==QuestInfoFrame.rewardsFrame.RewardButtons[2].Icon,"on the picture, not at the end of the name")
assert(QuestInfoFrame.itemChoice==0,"nothing is chosen")
-- The number is in the tooltip of the reward.
GameTooltip:hover(mockItem(720),"GetQuestItem",{"choice",2});mockDrain(60000);assert(GameTooltip:body():find("DPS",1,true),GameTooltip:body())
leave();assert(signs()=="- - -" or #QuestInfoFrame.rewardsFrame.RewardButtons==0,signs())
-- Offered: the buttons are the same, and nobody can click yet.
turnIn({{id=118},{id=720},{id=4768}},"QUEST_DETAIL");settle(200);assert(not opened() and signs()=="- up -",signs());leave()
-- A single reward: the sign it would have in the bags.
turnIn({{id=720}});settle(200);assert(signs()=="up",signs());leave()
-- A currency given with it has the number of the piece, and is none (QuestInfo.lua).
turnIn({{id=720}});do local list=QuestInfoFrame.rewardsFrame.RewardButtons;for _,b in ipairs(list) do b.objectType="item" end
 list[#list+1]=pictured({type="choice",objectType="currency",Icon={},GetID=function() return 1 end,IsVisible=function() return true end}) end
settle(200);S.signs.draw();assert(signs()=="up -",signs());leave()
-- What is worse, or already worn, has none.
turnIn({{id=4768}});settle(200);assert(signs()=="-",signs());leave()
-- In a fight the signs leave with the rest.
turnIn({{id=118},{id=720}});settle(200);assert(signs()=="- up");mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");S.signs.draw();assert(signs()=="- -",signs())
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");leave()
-- The command opens the window for this quest only.
turnIn({{id=118},{id=720}});settle(200);SlashCmdList.DELTASIM("quetes");settle(30);assert(opened() and signs()=="- up");leave()
turnIn({{id=118},{id=720}});settle(200);assert(not opened());leave()
-- The switch of the arrows.
DeltaSimDB.bagMarks=false;turnIn({{id=118},{id=720}});settle(200);assert(signs()=="- -");DeltaSimDB.bagMarks=nil
assert(not S.signs.lastError,S.signs.lastError);leave()
local G=S.signs.offer
local function is(d,faces,n,want) local out,t=G(d,faces,n),{} for i=1,n do t[i]=out[i] or "-" end assert(table.concat(t," ")==want,table.concat(t," ")) end
is({status="waiting"},{"up"},2,"- -");is({status="clear",pick=2},{"up","up"},2,"- up");is({status="open"},{"up","up"},2,"mixed mixed");is({status="open"},{"same"},2,"same -")
return "Rewards: one arrow on the piece to take, offered or handed in, nothing opened OK"
'''))

def rolls():
    vm=session();vm.execute(LOGIN)
    print(vm.execute('''
for i=1,4 do local f=CreateFrame("Frame","GroupLootFrame"..i);f:Hide();f.IconFrame=pictured({});_G["GroupLootFrame"..i]=f end
local function roll(i,id,n) mockStart(id,mockItem(n),60);local f=_G["GroupLootFrame"..i];f.rollID=id;f:Show() end
roll(1,11,720);roll(2,12,118);for i=1,600 do advance() end
assert(not opened() and sign(GroupLootFrame1.IconFrame)=="up" and not sign(GroupLootFrame2.IconFrame))
-- Who plays with a gamepad has one list of rolls in place of the four windows (GroupLootFrame.lua).
do local row,pad=CreateFrame("Frame"),CreateFrame("Frame");row.IconFrame,row.rollID=pictured({}),11
 pad.ScrollBox={ForEachFrame=function(_,run) run(row) end};GamepadGroupLootRollFrame=pad;for i=1,120 do advance() end
 assert(sign(row.IconFrame)=="up");pad:Hide();for i=1,120 do advance() end;assert(not sign(row.IconFrame));GamepadGroupLootRollFrame=nil end
-- The roll ends, and its window serves another piece.
mockEnd(11);GroupLootFrame1:Hide();for i=1,120 do advance() end;assert(not sign(GroupLootFrame1.IconFrame))
roll(1,13,4768);for i=1,600 do advance() end;assert(not sign(GroupLootFrame1.IconFrame));mockEnd(12);mockEnd(13)
assert(not S.signs.lastError,S.signs.lastError)
return "Loot rolls: the sign on the window of the game, nothing opened OK"
'''))

def level():
    """The card of a level never comes by itself. A button at the head of the window opens it, until it was read."""
    vm=session(26);vm.execute(LOGIN)
    print(vm.execute('''
local R=S.reminders
local function button() local v=S.essentialModel();return v.page==1 and v.back and v.back.label or nil end
SlashCmdList.DELTASIM("essentiel");settle();assert(not R.news() and not button());S.frame:Hide()
mockLevel=27;mockEvent("PLAYER_LEVEL_UP",27);settle(400)
assert(not opened() and R.news()==27,"it waits")
SlashCmdList.DELTASIM("essentiel");settle();assert(button()=="Niveau 27 : du nouveau",tostring(button()))
S.essentialModel().back.run();settle(3);assert(opened() and not R.news() and not button())
-- Closed: read once. The next level has its own.
R.close();assert(not opened() and not button())
mockLevel=28;mockEvent("PLAYER_LEVEL_UP",28);settle(400);assert(not opened() and (R.news()==28 or #R.rows+#R.lines==0))
-- The command always answers.
SlashCmdList.DELTASIM("oublis");settle(200);assert(opened() or said and true)
return "New level: it waits in the window, and opens on demand OK"
'''))

def guide():
    """One switch, one command: the three windows open by themselves again. Who had chosen keeps his choice."""
    vm=session();vm.execute(LOGIN)
    print(vm.execute('''
SlashCmdList.DELTASIM("guide on");assert(S.display.guided() and DeltaSimDB.questPopup and DeltaSimDB.lootPopup and DeltaSimDB.reminders)
turnIn({{id=118},{id=720}});settle(200);assert(opened());leave()
SlashCmdList.DELTASIM("guide off");turnIn({{id=118},{id=720}});settle(200);assert(not opened() and signs()=="- up");leave()
SlashCmdList.DELTASIM("guide");assert(S.display.guided());SlashCmdList.DELTASIM("guide");assert(not S.display.guided())
local n=0 for _,l in ipairs(printed) do if l:find("Du nouveau : ",1,true) then n=n+1 end end;assert(n==0,"a new player hears of no change")
return "Accompagne-moi: on, off, and back OK"
'''))
    # From 0.34: told once, and what he had chosen stays.
    vm=session(saved='{version=1,window=24,questPopup=true,reminders=false,beta=false,characters={}}')
    vm.globals().mockSavedAsIs=True
    vm.execute(LOGIN+'''
local d=DeltaSimDB;assert(d.questPopup==true and d.reminders==false and d.lootPopup==nil and not S.beta.on() and d.simple==1)
local n=0 for _,l in ipairs(printed) do if l:find("Du nouveau : ",1,true) then n=n+1 end end;assert(n==1,n)
turnIn({{id=118},{id=720}});settle(200);assert(opened())
''')
    print("From 0.34: told once, each choice kept OK")

def below_ten():
    """No talent, no fight: the statistics, in the same two lines."""
    vm=session(8);vm.execute("worn={[16]=2092};"+LOGIN)
    print(vm.execute('''
assert(not S.beta.on() and not S.beta.possible())
local text,n=read(2041);assert(not text:find("DPS",1,true) and n<=3,text)
return "Level 8: "..text.." OK"
'''))

def character(token,level,role=None,saved=None,tour=False):
    """One of the nine classes, with the talents of a known build of this role, or none that anybody can read."""
    vm=display.session(token,first=saved is None,level=level,saved=saved)
    if tour:vm.globals().mockTour=True
    vm.execute(progression.SETUP);vm.execute(quests.QUEST,name="quest setup");vm.execute(COMMON,name="tests/simple.py")
    vm.execute(LOGIN)
    if role:vm.execute('''for _,b in ipairs(S.class.builds) do if b.role=="%s" then S.state.talentString=b.code;break end end;S.read(true);settle()'''%role)
    return vm

def role():
    """The role that the answer is for: under the first tooltips, with Shift always, again when it changes, and said to be a default."""
    ask='''
-- A chest of plate, leather or cloth that everybody can wear: none here, so a necklace and a ring.
local ids={}
for _,try in ipairs({20426,12103,2933,1980,720}) do local text=read(try);if text:find("^Mieux") or text:find("^Plus tard") or text:find(" / #",1,true) then ids[#ids+1]=try end end
local id,other=ids[1],ids[2]
assert(other,"no two pieces answer");DeltaSimDB.hinted=nil;S.state.told=nil
-- Two pieces in turn: the same one again is one piece, whatever the number of times that the game fills its tooltip.
local function count(words,n) local k=0;for i=1,n do if read(i%2==1 and id or other):find(words,1,true) then k=k+1 end end;return k end
'''
    vm=character("PALADIN",8)
    print(vm.execute(ask+'''
local text=read(id);assert(text:find("Rôle par défaut : Vindicte · Maj : le détail",1,true),text)
read(id);read(id);assert(S.state.told.n==1,S.state.told.n)
local n=count("Rôle",40);assert(n==15,n)
local whole=read(id,true);assert(whole:find("Rôle par défaut : Vindicte, faute de talents. Pour en changer : /dsim",1,true),whole)
-- He heals: his choice is heard, and said again a few times.
S.roles.choose("holy");settle();text=read(id);assert(text:find("Rôle : Sacré",1,true) and not text:find("défaut",1,true) and not text:find("Maj",1,true),text)
whole=read(id,true);assert(whole:find("Rôle : Sacré, ton choix",1,true),whole)
-- Shift said it: not again.
assert(not read(id):find("Rôle",1,true))
-- The setting that always shows the stats has no other line to learn, but the role is said there too.
DeltaSimDB.tips="stats";S.roles.choose("tank");settle();text=read(id);assert(text:find("Rôle : Protection",1,true) and not text:find("Maj",1,true),text)
assert(not S.auto.lastTipError,S.auto.lastTipError)
return "Role: a default, then a choice OK"
'''))
    # From the tenth level on, no talent to read is a doubt that lasts.
    vm=character("PALADIN",27)
    print(vm.execute(ask+'''
assert(S.roles.why=="first");assert(count("Rôle par défaut : Vindicte",40)==40);return "Role: said as long as nothing names it OK"
'''))
    for token,wanted,name in (("PALADIN","holy","Sacré"),("PRIEST","shadow","Ombre"),("DRUID","bear","Ours"),("SHAMAN","elemental","Élémentaire"),("WARRIOR","fury","Fureur"),("MAGE","fire","Feu"),("WARLOCK","destruction","Destruction")):
        vm=character(token,27,wanted)
        vm.globals().wanted=name
        print(vm.execute(ask+'''
assert(S.roles.why=="talents",tostring(S.roles.why));local text=read(id);assert(text:find("Rôle : "..wanted.." · Maj",1,true),text)
local whole=read(id,true);assert(whole:find("Rôle : "..wanted..", d’après tes talents",1,true),whole);return S.class.key.." "..wanted.." OK"
'''))
    # A class with a single role has nothing to say.
    vm=session();vm.execute(LOGIN)
    print(vm.execute(ask+'''assert(not read(id):find("Rôle",1,true) and not read(id,true):find("Rôle",1,true));return "A single role: nothing said OK"'''))

def newcomer():
    """The first login says where the answer is and where the rest is, once. Then the tooltip does, until the window was opened."""
    vm=character("ROGUE",27,tour=True)
    print(vm.execute('''
local function hello() local n=0;for _,l in ipairs(printed) do if l:find("Survole un objet",1,true) then n=n+1;assert(l:find("fenêtre du personnage",1,true) and l:find("/dsim",1,true),l) end end;return n end
assert(hello()==1,hello());assert(DeltaSimDB.tour)
local shift,window=0,0
for i=1,60 do local t=read(i%2==0 and 720 or 776);if t:find("Maj : le détail",1,true) then shift=shift+1 end;if t:find("/dsim : objectifs",1,true) then window=window+1 end end
assert(shift==15 and window==15,shift.." "..window)
-- Shift teaches the first one, the second one follows at once.
DeltaSimDB.hinted=nil;read(720,true);assert(read(720):find("/dsim : objectifs",1,true))
-- The window was seen: nothing more to learn.
SlashCmdList.DELTASIM("");settle();assert(S.tour.step==1);S.tour.stop();S.frame:Hide();settle();mockTime=mockTime+1;assert(not read(720):find("/dsim",1,true),read(720))
return "A new player: told once in the chat, then under the tooltips until the window opens OK"
'''))
    vm=character("ROGUE",27,saved="{version=1,window=24,simple=1,characters={}}")
    vm.execute('''for _,l in ipairs(printed) do assert(not l:find("Survole un objet",1,true) and not l:find("Du nouveau",1,true),l) end''')

if __name__=="__main__":
    import parallel
    names=("tooltip","fight","rewards","rolls","level","guide","below_ten","role","newcomer")
    parallel.run("simple",[(n,()) for n in names if n in sys.argv[1:] or not set(names)&set(sys.argv[1:])])
    print("The tooltip first OK")
