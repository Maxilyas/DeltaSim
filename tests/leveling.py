"""The leveling companion: the card of a level, the entrance of a dungeon, weapon skills, the way to a
build, the reading at level 60 and the two sides of a trade-off. Add --zip <archive> to test a release,
--draw to write the pictures in apercus/, or the names of functions to run.

The mock client answers with the signatures of the interface source of Forever 1.60.1: the generated
documentation of SpellBook, ClassTalents, SkillInfo, Spell and QuestLog."""
import sys
import display,progression,quests,ui

CLIENT=progression.SETUP+'''
C_PlayerInfo={CanUseItem=function(id) if cannot[id] then return false end;return DeltaSimLevels[id]==nil or DeltaSimLevels[id]<=mockLevel end}
cannot={}
for _,name in ipairs({"EquipItemByName","UseContainerItem","PickupContainerItem","LearnTalent","AcceptQuest"}) do _G[name]=function() error(name.." called by the addon") end end
-- The client counts the talent points that are free.
free=0
C_ClassTalents={HasUnspentTalentPoints=function() return free>0,free,0 end}
-- Techniques of each level. known holds what the character already learned.
taught,known,spells={},{},{}
C_SpellBook={GetCurrentLevelSpells=function(level) assert(type(level)=="number");return taught[level] end,IsSpellKnown=function(id) return known[id] or false end}
C_Spell={GetSpellName=function(id) return spells[id] and spells[id][1] or nil end,GetSpellSubtext=function(id) return spells[id] and spells[id][2] or "" end}
-- Weapon skills, by skill line: name, rank, maximum, modifier.
skills={}
C_SkillInfo={GetSkillLineInfoByID=function(id) local s=skills[id];return s and {skillID=id,name=s[1],rank=s[2],maxRank=s[3] or mockLevel*5,modifier=s[4] or 0} or nil end}
function shown() return DeltaSim.reminderFrame and DeltaSim.reminderFrame:IsShown() or false end
function texts()
 local S=DeltaSim
 assert(shown() and not S.reminderError,tostring(S.reminderError))
 local t,hits={},{}
 local width,height=S.reminders.size(#S.reminders.rows)
 for _,c in ipairs(S.reminderLayout(S.reminders.rows)) do
  assert(c.x>=0 and c.y>=0 and c.x+c.w<=width+.01 and c.y+c.h<=height+.01,c.k)
  if c.k=="label" then t[#t+1]=(c.text:gsub("|cff%x%x%x%x%x%x",""):gsub("|r","")) end
  if c.k=="hit" then
   for _,o in ipairs(hits) do assert(c.x>=o.x+o.w or o.x>=c.x+c.w or c.y>=o.y+o.h or o.y>=c.y+c.h,"overlapping clicks") end
   hits[#hits+1]=c
  end
 end
 return "\\n"..table.concat(t,"\\n").."\\n"
end
function has(text) return texts():find("\\n"..text.."\\n",1,true)~=nil end
-- The area whose tooltip contains a text, and a click on it.
function area(text) for _,c in ipairs(DeltaSim.reminderLayout(DeltaSim.reminders.rows)) do if c.k=="hit" and (c.tip or ""):find(text,1,true) then return c end end end
function click(text) local c=assert(area(text),text);c.fn("LeftButton") end
function levelUp(level,late)
 if not late then mockLevel=level end
 mockEvent("PLAYER_LEVEL_UP",level)
end
function settle(n) for i=1,n or 200 do advance() end;mockDrain(200000) end
function said(text) local n=0 for _,l in ipairs(printed) do if l:find(text,1,true) then n=n+1 end end return n end
function kinds() local t={} for _,l in ipairs(DeltaSim.reminders.lines) do t[#t+1]=l.kind end return table.concat(t," ") end
function start()
 login()
 S=DeltaSim;H=S.companion;E=S.essential;M=DeltaSimProfiles;R=S.reminders;V=S.verdict;G=S.goals;L=S.loot;C=DeltaSimCharacter
end
function open() SlashCmdList.DELTASIM("");mockDrain(60000) end
-- Closed by its button or by Escape: the client then calls the script of the window.
function shut() S.frame:Hide();S.frame.scripts.OnHide(S.frame) end
function room() E.lab("talents");S.Draw();assert(not S.lastDrawError,tostring(S.lastDrawError)) end
'''
GEAR="{[16]=1935,[17]=14151,[5]=2041,[8]=1121,[10]=4768,[11]=1156}"
def session(level,gear="{}",bags="{}",token="ROGUE",saved=None,before=""):
    vm=display.session(token,first=saved is None,level=level,saved=saved)
    vm.execute(CLIENT,name="leveling client")
    vm.execute("worn=%s;mockBags[0]=%s;%s"%(gear,bags,before))
    return vm
# The ways to level of each class (tools/gear_modules.py, tools/generate.py): a talent, its level, and whether the fights below level 60 measured
# the order.
WAYS=dict(
    WARRIOR=dict(armsRoad=('sweepingStrikes',30,'measured'),furyRoad=('deathWish',30,'measured'),fury2hRoad=('bloodthirst',40,'measured')),
    PALADIN=dict(retributionRoad=('sealOfCommand',20,'measured'),holyRoad=('healingLight',15,'proposed')),
    PRIEST=dict(shadowRoad=('shadowform',42,'measured'),smiteRoad=('penance',30,'measured')),
    MAGE=dict(frostRoad=('iceLance',27,'measured'),fireRoad=('ignite',24,'measured'),arcaneRoad=('arcaneWrath',25,'measured')),
    WARLOCK=dict(afflictionRoad=('siphonLife',30,'measured'),demonologyRoad=('demonicPact',40,'measured'),destructionRoad=('conflagrate',25,'measured')),
    SHAMAN=dict(enhancementRoad=('stormstrike',25,'measured'),elementalRoad=('callOfThunder',30,'measured'),restorationRoad=('riptide',40,'proposed')),
    DRUID=dict(balanceRoad=('moonkinForm',40,'measured'),catRoad=('leaderOfThePack',30,'measured'),hybridRoad=('leaderOfThePack',30,'measured')),
    ROGUE=dict(combatRoad=('AdrenalineRush',40,'measured')),
    HUNTER=dict(beastRoad=('bestialWrath',40,'measured'),marksmanRoad=('sniperShot',40,'measured')))
def dry():return '--draw' not in sys.argv
def picture(vm,name):
    """The card, with every text inside its box."""
    if not ui.FONTS:return
    quests.bind(vm)
    r=ui.s.reminders
    ui.draw(None,"niveau-"+name,strict=True,commands=list(ui.s.reminderLayout(r.rows).values()),dims=r.size(len(r.rows)),scale=2,dry=dry())
def window(vm,name):
    """The main window, every text inside its box."""
    if not ui.FONTS:return
    quests.bind(vm)
    ui.draw(None,"niveau-"+name,strict=True,commands=display.checked_layout(vm,name),dims=tuple(ui.s.extent()),scale=2,dry=dry())

TAUGHT='''
taught[23]={1766,1856,8647}
spells={[1766]={"Coup de pied","Rang 2"},[1856]={"Disparition","Rang 1"},[8647]={"Exposer l’armure","Rang 1"}}
'''
def card():
    """Five kinds of lines, in the order of their use. Each one leaves when it is done or refused."""
    vm=session(22,GEAR,"{mockItem(720),mockItem(1978)}")
    vm.execute(TAUGHT+'''
start();free=1
levelUp(23);for i=1,40 do advance() end;assert(not shown(),"two seconds for the level animation");settle()
-- Two pairs of gloves: the better one has its line, the other one is only counted.
assert(shown() and kinds()=="talent learn quest place" and #R.rows==1 and #R.others==1 and has("+ 1 autre pièce dans tes sacs"),kinds())
assert(has("Niveau 23") and has("Ce que ce niveau t’apporte") and has("À mettre") and has("Brawler Gloves") and has("À placer") and has("1 point de talent"),texts())
assert(has("À apprendre") and has("3 techniques") and has("Coup de pied, Disparition, Exposer l’armure") and area("Exposer l’armure   Rang 1"),texts())
-- The dungeon comes from the goals of this character, whose window was never opened.
-- The ring of the Rogues comes at this level: its letter was there at 20, its errand asks for 23.
assert(R.lines[3].text=="Quête de ta classe : Pyrewood Signet Ring",R.lines[3].text)
local p=G.place(R.lines[4].key)
assert(not S.frame and p.kind=="dungeon" and p.at==23 and has("Nouveau lieu") and has(G.name(p)) and has(#p.pieces.." pièces pour toi, dont "..p.gain.." dès maintenant"),texts())
assert(not has("Rien n’est fait à ta place.") and has("Ne plus me le dire") and engineCalls==0)
''')
    picture(vm,"23")
    vm.execute('''
-- A learned technique and a placed point leave the card as soon as the client tells one of them.
free=0;mockEvent("TRAIT_CONFIG_UPDATED",1187);assert(kinds()=="learn quest place",kinds())
click("Ne plus me le proposer");assert(kinds()=="learn place",kinds())
known[1766],known[1856]=true,true
mockEvent("PLAYER_TALENT_UPDATE");settle()
assert(shown() and kinds()=="learn place" and has("1 technique") and has("Exposer l’armure"),texts())
known[8647]=true;mockEvent("LEARNED_SPELL_IN_SKILL_LINE",8647,1);assert(kinds()=="place");known[8647]=nil;R.lines=H.refresh({{kind="learn"},R.lines[1]},22,23);R.draw()
-- The place is refused for good, a level later too.
local key=R.lines[2].key
click("Ne plus me proposer ce lieu");assert(kinds()=="learn" and S.state.refused[key])
click("Ferme cette carte");assert(not shown())
-- Asked again, the same card comes back without the button that stops it.
SlashCmdList.DELTASIM("oublis");settle();assert(shown() and has("1 technique") and not has("Ne plus me le dire"),texts());R.close()
-- One click opens the goals page on the place.
levelUp(24);settle();assert(not shown(),"nothing new: silence")
SlashCmdList.DELTASIM("oublis tout");settle();assert(not S.state.refused);R.close()
free,taught[25]=2,{1784};spells[1784]={"Camouflage",""}
levelUp(25);settle();assert(shown() and #R.rows==0 and has("2 points de talent") and has("1 technique") and has("Camouflage") and not has("À mettre") and has("Rien n’est fait à ta place."),texts())
click("point");mockDrain(60000);S.Draw();assert(S.frame:IsShown() and E.page==5 and S.workshop.room=="talents" and not shown() and not S.lastDrawError,S.lastDrawError)
shut();assert(shown() and has("2 points de talent"),"the card waits for the window to close");R.close();assert(not shown())
open();shut();assert(not shown(),"closed by the player, it stays closed")
-- The place opens the goals page on itself.
S.state.refused=nil;levelUp(26);settle();levelUp(27);settle()
local at;for _,one in ipairs(R.lines) do if one.kind=="place" then at=G.place(one.key) end end
assert(shown() and at and at.at==27 and has(G.name(at)),texts());click(G.name(at));mockDrain(60000);assert(E.page==2 and E.place==at.key and S.essentialModel().map.selected.key==at.key);S.frame:Hide();levelUp(28);settle()
-- The button on the card stops it. Settings and the command bring it back.
click("Plus de carte");assert(not shown() and DeltaSimDB.reminders==false and said("Pour la retrouver")==1)
levelUp(29);settle();assert(not shown() and not R.due)
SlashCmdList.DELTASIM("oublis on");levelUp(30);settle();assert(shown())
''')
    picture(vm,"27-sans-piece")
    print("Card: five kinds of lines, done and refused lines leave, silence, goals and talents in one click, switched off OK")

def steps():
    """What a class waits for: two weapons, mail or plate at the trainer, and the quest of the class whose reward is worth it.
    Said once, the day it opens, never when the character already has it."""
    vm=session(29,"{[16]=2205,[5]=2041}","{}",token="WARRIOR")
    vm.execute('''
function GetTalentInfo() return nil end;C_Traits=nil
C_SkillInfo=nil
start();assert(S.class.key=="WARRIOR")
levelUp(30);settle(400);assert(shown() and kinds():find("quest",1,true),kinds())
local line;for _,one in ipairs(R.lines) do if one.kind=="quest" then line=one end end
assert(line.title=="Whirlwind Weapon" and line.text:find("Quête de ta classe : Whirlwind",1,true) and has("Quête") and has("Whirlwind Weapon"),texts())
''')
    picture(vm,"30-quete")
    vm.execute('''
local key
click("Whirlwind Weapon");mockDrain(60000);assert(S.frame:IsShown() and E.page==2 and E.place=="quests" and not S.lastDrawError);S.frame:Hide()
-- Refused, it stays away; taken or done, it is not news.
for j,one in ipairs(R.lines) do if one.kind=="quest" then R.refuse(one) end end
assert(not kinds():find("quest",1,true) and S.state.refused["quest/1792"]);R.close()
levelUp(31);settle(400);R.close();S.state.refused=nil
local on=true;C_QuestLog=C_QuestLog or {};C_QuestLog.IsOnQuest=function(id) return on and id==1792 end
H.lines(29,30,function(list) for _,one in ipairs(list) do assert(one.kind~="quest") end end);settle(400)
on=false;local found;H.lines(29,30,function(list) for _,one in ipairs(list) do found=found or one.kind=="quest" end end);settle(400);assert(found)
-- Its reward already worn: nothing left to gain there.
worn[16]=6975;mockEvent("PLAYER_EQUIPMENT_CHANGED",16);settle(400)
H.lines(29,30,function(list) for _,one in ipairs(list) do assert(one.kind~="quest",one.title) end end);settle(400)
''')
    for token,level,title in (("WARRIOR",20,"Tenir deux armes"),("HUNTER",20,"Tenir deux armes"),("ROGUE",10,"Tenir deux armes"),("HUNTER",40,"Porter la maille"),("SHAMAN",40,"Porter la maille"),
        ("WARRIOR",40,"Porter les plaques"),("PALADIN",40,"Porter les plaques"),("WARLOCK",10,"Marcheur du Vide"),("WARLOCK",20,"Succube"),("WARLOCK",30,"Chasseur corrompu")):
        vm=session(level-1,"{[5]=2041}","{}",token=token)
        vm.globals().level,vm.globals().title=level,title
        vm.execute('''
function GetTalentInfo() return nil end;C_Traits=nil
C_SkillInfo=nil;dual=false;CanDualWield=function() return dual end
start();levelUp(level);settle(400)
assert(shown() and has(title) and has(S.class.key=="WARLOCK" and "Une quête de ta classe donne ce démon" or "Chez l’entraîneur de ta classe") and has("À apprendre"),texts());R.close()
levelUp(level+1);settle(400);if shown() then assert(not has(title));R.close() end
local function said_() local yes;H.lines(level-1,level,function(list) for _,one in ipairs(list) do yes=yes or one.kind=="train" end end);settle(400);return yes or false end
assert(said_())
-- The client names it itself, or the character already does it: no second line.
local id=title:find("deux",1,true) and 674 or title:find("maille",1,true) and 8737 or title:find("Vide",1,true) and 697 or title=="Succube" and 712 or title:find("corrompu",1,true) and 691 or 750
taught[level]={id};spells[id]={"Une leçon",""};assert(not said_());taught[level]=nil
known[id]=true;assert(not said_());known[id]=nil
if id==674 then dual=true;assert(not said_()) end
''',name="steps "+token)
    for token,level in (("MAGE",40),("DRUID",40),("PRIEST",20),("WARLOCK",25)):
        vm=session(level-1,"{}","{}",token=token);vm.globals().level=level
        vm.execute('''function GetTalentInfo() return nil end;C_Traits=nil;start();levelUp(level);settle(400);assert(not kinds():find("train",1,true),kinds())''')
    print("Steps of a class: two weapons, mail, plate, demons, the class quest worth its reward, once, silent when it is done OK")

def coats():
    """The oil or the stone that opens at a level: said once on the card, then on the page of the equipment while the weapon is
    bare, and nowhere once it is refused."""
    vm=session(29,"{[16]=6689,[5]=2292}","{mockItem(720)}",token="MAGE")
    vm.execute('''
function GetTalentInfo() return nil end;C_Traits=nil
C_SkillInfo=nil
start();assert(S.class.key=="MAGE")
local coat=S.tips.coat();assert(coat.id==20744 and coat.level==5 and coat.gain=="+8 dégâts des sorts" and coat.by=="enchanter" and not coat.both)
levelUp(30);settle(400);assert(shown() and kinds():find("coat",1,true),kinds())
assert(has("Sur ton arme") and has("Lesser Wizard Oil") and has("+16 dégâts des sorts, à partir de ce niveau"),texts())
''')
    picture(vm,"30-huile")
    vm.execute('''
-- The page was left on the loot of the session, a piece chosen there: the line still lands on the oil, with the bags.
L.open(2,mockItem(2292));mockDrain(60000);S.Draw();assert(L.source==2 and L.pick,tostring(S.message));shut()
assert(shown());click("Lesser Wizard Oil");mockDrain(60000);S.Draw();assert(S.frame:IsShown() and E.page==1 and E.tip=="tip/coat" and L.source==1 and not S.lastDrawError,S.lastDrawError)
-- The card would hide the character: it steps aside, and comes back when the window closes.
assert(not shown() and R.active);shut();assert(shown() and has("Lesser Wizard Oil"));click("Lesser Wizard Oil");mockDrain(60000);S.Draw();assert(not shown())
local v=S.essentialModel();assert(v.selected.key=="tip/coat" and v.selected.caption=="+16 dégâts des sorts" and v.action.label=="Ne plus la proposer" and v.action.quiet)
assert(v.selected.note:find("Ton arme n’a ni huile ni pierre.",1,true) and v.selected.note:find("Un enchanteur la fabrique",1,true) and not v.selected.note:find("Dernier prix",1,true))
''')
    window(vm,"30-huile-page")
    vm.execute('''
-- Its price, for who has Auctionator.
Auctionator={API={v1={GetAuctionPriceByItemID=function(_,id) return id==20746 and 4300 or nil end,GetAuctionAgeByItemID=function() return 1 end}}}
assert(S.tips.rows()[1].note:find("Dernier prix vu : 0,4 po.",1,true),S.tips.rows()[1].note);Auctionator=nil
-- Something on the weapon already, the smaller oil even: the page is silent, the card of the level is not.
function GetWeaponEnchantInfo() return true,60000,0,2623 end
assert(#S.tips.rows()==0 and S.tips.coat()==nil and S.tips.coat(30).id==20746);GetWeaponEnchantInfo=nil
-- No news at the next level. Refused from the page or from the card, it is gone from both, and the next one comes in its time.
R.close();levelUp(31);settle(400);if shown() then assert(not kinds():find("coat",1,true),kinds());R.close() end
E.tip="tip/coat";S.essentialModel().action.run();S.Draw();assert(S.state.refused["coat/20746"] and #S.tips.rows()==0 and not S.lastDrawError)
local function said_(from,to) local yes;H.lines(from,to,function(list) for _,one in ipairs(list) do yes=yes or one.kind=="coat" end end);settle(400);return yes or false end
assert(not said_(29,30) and said_(39,40));S.state.refused=nil;assert(said_(29,30) and not said_(30,31))
H.lines(29,30,function(list) for _,one in ipairs(list) do if one.kind=="coat" then one.refuse() end end end);settle(400);assert(S.state.refused["coat/20746"])
''')
    # A Warlock makes his own, beside the oil: the day it opens on the card, both on the page.
    vm=session(35,"{[16]=6689,[5]=2292}","{mockItem(720)}",token="WARLOCK")
    vm.execute('''
function GetTalentInfo() return nil end;C_Traits=nil
C_SkillInfo=nil
start();S.roles.choose("affliction");levelUp(36);settle(400)
assert(shown() and has("Sur ton arme") and has("Spellstone") and has("+14 dégâts d’Ombre   +1 % hâte sorts") and not has("…") and not has("Lesser Wizard Oil"),texts())
''')
    picture(vm,"36-pierre")
    vm.execute('''
click("Spellstone");mockDrain(60000);S.Draw();assert(E.page==1 and E.tip=="tip/own" and not S.lastDrawError,S.lastDrawError)
local v=S.essentialModel();assert(v.selected.key=="tip/own" and v.selected.note:find("Tu la crées toi-même, avec un fragment d’âme. Elle s’ajoute à une huile.",1,true),v.selected.note)
local list=S.tips.rows();assert(#list==2 and list[1].key=="tip/coat" and list[2].key=="tip/own")
''')
    window(vm,"36-pierre-page")
    print("Oils and stones: on the card the day they open, on the page of a bare weapon, with their price, never after a refusal, and the stone of a Warlock beside the oil OK")
    # A Rogue: the poisons of his level, from the day of the quest on.
    vm=session(19,"{[16]=1935,[17]=2632,[5]=2041}","{}",before='C_Traits=nil;function GetTalentInfo() return nil end;C_SkillInfo=nil')
    vm.execute('''
start();assert(S.tips.coat().id==2871 and S.tips.coat(nil,true)==nil)
local function lines(from,to) local out={};H.lines(from,to,function(list) for _,one in ipairs(list) do if one.kind=="coat" or one.kind=="train" then out[#out+1]=one.kind.." "..one.title.." "..one.text end end end);settle(400);return table.concat(out,"; ") end
-- At level 20 the quest speaks alone. Then each rank, the day it opens.
assert(lines(19,20)=="train Empoisonner tes armes Une quête de l’entraîneur de ta classe",lines(19,20))
for _,one in ipairs({{24,25,"Solid Sharpening Stone +6 dégâts par coup, à partir de ce niveau"},{27,28,"Poison instantané II 28 dégâts, un coup sur cinq"},{29,30,"Poison mortel I 8 dégâts toutes les 3 s"},{35,36,"Poison instantané III 40 dégâts, un coup sur cinq"},{45,46,"Poison mortel III 19 dégâts toutes les 3 s"},{53,54,"Poison mortel IV 24 dégâts toutes les 3 s"}}) do
 mockLevel=one[2];S.read(true);assert(lines(one[1],one[2])=="coat "..one[3],lines(one[1],one[2]))
end
assert(lines(30,31)=="" and lines(20,21)=="",lines(30,31))
-- The two blades are bare: the instant one alone until level 30, then the deadly one in the main hand. The stone comes after:
-- a poison leaves its place free.
mockLevel=27;S.read(true);local row,stone=unpack(S.tips.rows());assert(stone.key=="tip/coat" and stone.enchant.product==7964,stone.key)
assert(row.key=="tip/own" and row.name=="Poison instantané I" and row.caption=="18 dégâts, un coup sur cinq" and not row.after and row.note:find("Tes deux armes n’ont pas de poison.",1,true) and row.note:find("Le Poison mortel vient au niveau 30.",1,true),row.note)
mockLevel=33;S.read(true);row=S.tips.rows()[1]
assert(row.name=="Empoisonne tes deux armes" and row.after[1].name=="Poison mortel I" and row.after[2].name=="Poison instantané II" and #S.tips.rows()==2)
open();E.navigate(1);E.tip="tip/own";S.Draw();local v=S.essentialModel();assert(v.selected.key=="tip/own" and v.action.label=="Ne plus le proposer" and not S.lastDrawError,S.lastDrawError)
-- One blade has its poison: the other one is told. Both have it, or carry something else: silence.
local on={}
function GetWeaponEnchantInfo() return on[1]~=nil,60000,0,on[1],on[2]~=nil,60000,0,on[2] end
on[2]=323;S.read(true);row=S.tips.rows()[1];assert(row.name=="Poison mortel I" and row.note:find("Ton arme de main droite",1,true),row.name)
on[1],on[2]=7,nil;S.read(true);row=S.tips.rows()[1];assert(row.name=="Poison instantané II" and row.note:find("Ton arme de main gauche",1,true),row.name)
on[1],on[2]=324,nil;S.read(true);row=S.tips.rows()[1];assert(row.name=="Poison mortel I",row.name)
on[1],on[2]=324,13;S.read(true);assert(#S.tips.rows()==0);on={}
-- Refused, it is silent until the next rank.
S.read(true);S.tips.rows()[1].go();assert(#S.tips.rows()==1 and S.tips.rows()[1].key=="tip/coat");mockLevel=38;S.read(true);assert(S.tips.rows()[1].after[1].name=="Poison mortel II");GetWeaponEnchantInfo=nil
assert(engineCalls==0)
''')
    print("Poisons of a Rogue: the quest at 20, each rank the day it opens, the pair of a bare weapon, the hand that waits OK")

def moments():
    """Levels 1 to 60, a fight, several levels at once, a card still open, a client that does not answer."""
    vm=session(1,"{[16]=2092}","{}")
    vm.execute('''
start()
levelUp(2);settle();assert(not shown())
-- Several levels: one card. What the game taught by itself is not to be learned.
taught[3]={100,101};known[100]=true;spells={[100]={"Sue"},[101]={"Attaque sournoise","Rang 1"},[102]={"Attaque sournoise","Rang 2"}}
taught[5]={102}
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED")
levelUp(3,true);levelUp(4,true);levelUp(5,true);settle(300);assert(not shown() and R.due.from==2)
mockCombat=nil;mockLevel=5;mockEvent("PLAYER_REGEN_ENABLED");settle()
-- Two ranks of one technique count once.
assert(shown() and has("Niveau 5") and has("Ce que ces 3 niveaux t’apportent") and has("1 technique") and area("Attaque sournoise   Rang 2"),texts())
-- A fight hides the card and brings it back. Not read, it keeps its levels for the next one.
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");assert(not shown());mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED");settle();assert(shown())
levelUp(6);settle();assert(shown() and has("Ce que ces 4 niveaux t’apportent") and R.from==2)
R.close();known[101],known[102]=true,true
for level=7,9 do levelUp(level);settle();R.close() end
free=1;levelUp(10);settle();assert(shown() and has("Niveau 10") and has("1 point de talent") and has("Choisis où tu veux arriver au niveau 60"),texts())
''')
    picture(vm,"10")
    vm.execute('''
R.close()
-- Functions that fail, hide their values or do not exist: no line, no error.
taught[11],taught[12],taught[13],taught[14]={900},{900},{900},{900};spells[900]={"Feinte"}
local spellbook,class,skill=C_SpellBook,C_ClassTalents,C_SkillInfo
S.state.refused=setmetatable({},{__index=function() return true end})
issecretvalue=function(v) return v==true or v==1 or v==false end
levelUp(11);settle();assert(not shown())
issecretvalue=nil
C_SpellBook={GetCurrentLevelSpells=function() error("no") end,IsSpellKnown=function() error("no") end};C_ClassTalents={HasUnspentTalentPoints=function() error("no") end};C_SkillInfo={GetSkillLineInfoByID=function() error("no") end}
levelUp(12);settle();assert(not shown())
C_SpellBook,C_ClassTalents,C_SkillInfo=nil,nil,nil
levelUp(13);settle();assert(not shown() and not H.unspent())
C_SpellBook,C_ClassTalents,C_SkillInfo=spellbook,class,skill
levelUp(14);settle();assert(shown() and kinds()=="talent learn" and engineCalls==0)
''')
    # The step to 60: the simulated pieces and the other lines come together.
    vm=session(59)
    vm.execute(SIXTY+'''
DeltaSimDB={talentString=p.code,duration=30,durationVariation=0}
mockBags[0]={mockItem(17068),mockItem(18821)}
start();free=1;taught[60]={300};spells[300]={"Éviscération","Rang 9"}
levelUp(60);settle()
assert(shown() and S.live.level==60 and R.rows[1].id==17068 and R.rows[1].row.delta>R.rows[1].row.margin and kinds()=="talent learn",kinds())
assert(has("Niveau 60") and has("1 point de talent") and has("1 technique"),texts())
-- The pages of level 60 stay whole.
open();for page=1,5 do E.navigate(page);S.Draw();assert(not S.lastDrawError,tostring(S.lastDrawError)) end;S.frame:Hide()
''')
    picture(vm,"60")
    # Without the automatic comparisons the other lines still come.
    vm=session(59,GEAR)
    vm.execute('''
DeltaSimDB={lootAuto=false}
start();free=1;levelUp(60);settle();assert(shown() and #R.rows==0 and kinds()=="talent")
''')
    print("Moments: levels 2 to 14 and 60, several levels in a fight, open card, silent client, secret values OK")

def tour():
    """The card waits behind the five steps of the first opening."""
    vm=session(22,GEAR,"{mockItem(720)}",before="mockTour=true")
    vm.execute('''
start();DeltaSimDB.tour=true;open();S.tour.opening();S.Draw();assert(S.tour.step)
free=1;levelUp(23);settle();assert(R.active and not shown())
S.tour.stop();assert(shown() and has("Niveau 23"))
''')
    print("Tour: the card comes after the steps OK")

def names():
    """The longest names in every box."""
    vm=session(22,GEAR,"{mockItem(720),mockItem(1978)}",before="taught={[23]={1,2,3,4,5,6}};for i=1,6 do spells[i]={'Attaque sournoise de la mangouste '..i,'Rang '..i} end")
    vm.execute('''
start();free=3;H.choose(H.builds()[4])
C_Spell.GetSpellName=function(id) return "Spécialisation Armes de pugilat améliorée" end
levelUp(23);settle()
for j,name in ipairs({"Premier Lieutenant Commander's Chevalier Gloves","Thunderfury, Blessed Blade of the Windseeker","Rhok'delar, Longbow of the Ancient Keepers"}) do
 R.rows[j]=R.rows[j] or M.copy(R.rows[1]);R.rows[j].name,R.rows[j].place=name,"Banque 12"
end
if not R.lines[3] then R.lines[3]={kind="place",title="",text="",tip="",refuse=function() end} end
R.lines[3].title,R.lines[3].text="Profondeurs de Rochenoire, quartier de la Prison","12 pièces pour toi, dont 11 dès maintenant"
texts()
''')
    picture(vm,"longs")
    print("Names: the longest ones fit every box OK")

def entrance():
    """Entering a dungeon: always told below level 60, from what is known at level 60."""
    vm=session(24,GEAR,"{}")
    vm.execute('''
local zones={[717]="La Prison",[718]="Cavernes des lamentations",[719]="Profondeurs de Brassenoire"}
C_Map={GetAreaInfo=function(id) return zones[id] end}
where="Azeroth"
function GetInstanceInfo() return where end
journal=false
C_QuestLog={IsQuestFlaggedCompleted=function(id) return done==id end,IsOnQuest=function(id) return journal end,GetTitleForQuestID=function(id) return id==6922 and "Baron Aquanis" or nil end}
start();printed={}
mockEvent("ZONE_CHANGED_NEW_AREA");settle();assert(#printed==0,"nothing outside a dungeon")
where="La Prison";mockEvent("ZONE_CHANGED_NEW_AREA");settle()
local p=G.place(717)
assert(not S.frame and p and #p.pieces>0 and engineCalls==0 and said("La Prison   ·   "..#p.pieces.." pièces pour toi ici : ")==1,table.concat(printed,"/"))
assert(printed[1]:find(p.pieces[1].item.name,1,true) or printed[1]:find("autres",1,true),printed[1])
mockEvent("ZONE_CHANGED_NEW_AREA");settle();assert(#printed<=2,"told once")
-- A dungeon inside the capital of the other side is never a place to go.
assert(G.place(717) and not G.place(2437))
-- The quests of the place that reward a useful piece, open ones first, then those of the journal.
printed={};where="Profondeurs de Brassenoire"
UnitFactionGroup=function() return "Horde" end;G.sign=nil;S.auto.reset();mockDrain(60000)
mockEvent("ZONE_CHANGED_NEW_AREA");settle()
p=G.place(719);assert(not G.place(717))
local list=G.quests(p)
assert(#list>0 and said("ici : « ")==1,table.concat(printed,"/"))
for _,q in ipairs(list) do assert(said("« "..q.name.." »")==1,q.name) end
journal=true;where="Azeroth";mockEvent("ZONE_CHANGED_NEW_AREA");where="Profondeurs de Brassenoire";printed={};mockEvent("ZONE_CHANGED_NEW_AREA");settle()
assert(said("Déjà dans ton journal : « ")==1 and said("ici : « ")==0,table.concat(printed,"/"))
-- Left before the answer, or fighting: nothing is said.
where="Azeroth";mockEvent("ZONE_CHANGED_NEW_AREA");printed={};where="Cavernes des lamentations";G.sign=nil;mockEvent("ZONE_CHANGED_NEW_AREA");where="Azeroth";mockEvent("ZONE_CHANGED_NEW_AREA");settle();assert(#printed==0,table.concat(printed,"/"))
mockCombat=true;where="Cavernes des lamentations";mockEvent("ZONE_CHANGED_NEW_AREA");settle(50);assert(#printed==0);mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED");settle();assert(said("Cavernes des lamentations")==1)
''')
    # The names of the game arrive a moment later: the line of the chat waits for them, not longer.
    vm=session(24,GEAR,"{}")
    vm.execute('''
C_Map={GetAreaInfo=function(id) return id==717 and "La Prison" or nil end};where="Azeroth"
function GetInstanceInfo() return where end
local french,asked={},0
C_Item.GetItemNameByID=function(id) return french[id] end
C_Item.RequestLoadItemDataByID=function(id) asked=asked+1;wanted=wanted or {};wanted[#wanted+1]=id end
start();printed={};where="La Prison";mockEvent("ZONE_CHANGED_NEW_AREA")
-- A slow machine needs more frames to find the pieces of the place. Once their names are asked for, the line waits.
for i=1,6000 do if asked>0 then break end;advance() end;for i=1,10 do advance() end
assert(#printed==0 and asked>0);for _,id in ipairs(wanted) do french[id]="Pièce "..id;mockEvent("ITEM_DATA_LOAD_RESULT",id,true) end
settle();assert(said("ici : Pièce ")==1,table.concat(printed,"/"))
french={};S.goals.places[1]=S.goals.places[1];where="Azeroth";mockEvent("ZONE_CHANGED_NEW_AREA");printed={};where="La Prison";mockEvent("ZONE_CHANGED_NEW_AREA");settle();assert(said("La Prison")==1,"a client without an answer does not hide the line")
''')
    vm=display.session()
    vm.execute(CLIENT+"worn,enchant=DeltaSimPresets[3].gear,DeltaSimPresets[3].ench")
    vm.execute('''
where="Stratholme";function GetInstanceInfo() return where end
DeltaSimDB={talentString=DeltaSimPresets[3].code,duration=15,durationVariation=0,goalsAuto=false}
start();printed={};mockEvent("ZONE_CHANGED_NEW_AREA");settle(50);assert(said("Stratholme")==0 and #G.places==0,"at level 60 nothing is computed for a message")
''')
    print("Entrance: told once with its quests, window closed, left or fighting, nothing computed at level 60 OK")

def weapons():
    """Skill read, cost of a new type, type never learned, for the three classes."""
    vm=session(30,"{[16]=1935,[5]=2041,[10]=4768}","{mockItem(3935),mockItem(776),mockItem(1455)}")
    vm.execute('''
local function find(wt,hand,ilvl) local best for id,i in pairs(DeltaSimCatalog.items) do if i.wt==wt and i.hand==hand and not i.suffix and (i.ilvl or 0)<=ilvl and (DeltaSimLevels[id] or 99)<=mockLevel and (not best or i.ilvl>DeltaSimCatalog.items[best].ilvl or i.ilvl==DeltaSimCatalog.items[best].ilvl and id<best) then best=id end end return best end
sword,mace,axe=find("Sword",1,30) or find("Sword",2,30),find("Mace",1,30),find("Axe",2,30)
skills={[173]={"Dagues",150},[43]={"Épées",1},[162]={"Mains nues",40}}
mockBags[0]={mockItem(sword),mockItem(mace),mockItem(776)}
-- The client refuses the weapons this character never learned.
cannot=setmetatable({},{__index=function(_,id) local i=DeltaSimCatalog.items[id];return i and i.low and (i.ranged or i.wt~="Dagger" and i.wt~="Sword" and i.wt~="Fist") and true or nil end})
start()
local v=verdictOf(sword).rows[1]
local fact={};for _,f in ipairs(v.facts) do fact[f.key]=f end
-- The table of WoWSims, that the fights of a Paladin settled against the panel of the client: thirty points behind, a plain blow is worth next to nothing.
assert(fact.skill.rank==1 and fact.unskilled.delta==-94)
local lost={};for _,lag in ipairs({0,5,12,22,37,60}) do lost[#lost+1]=math.floor(S.facts.early({skill=150-lag})+.5) end
assert(table.concat(lost," ")=="0 3 21 58 94 94",table.concat(lost," "))
local body=tooltip(mockItem(sword))
assert(not body:find("au début",1,true) and not body:find("Compétence Épées",1,true),body)
function IsShiftKeyDown() return true end;body=tooltip(mockItem(sword));IsShiftKeyDown=nil
assert(body:find("Compétence Épées 1/150, comptée au maximum",1,true) and body:find("-94 % aux attaques auto au début",1,true),body)
-- A Rogue leaves the dagger: what he loses is said beside what he wins, and nothing is chosen for him.
assert(v.open=="mixed" and v.swap=="blade" and V.label(v)=="Sans Attaque sournoise ni Embuscade" and v.warnings[1]:find("dague en main droite",1,true),V.label(v))
-- A mace was never learned: said, and never an advice.
v=verdictOf(mace);local row=v.rows[1]
assert(v.status=="unusable" and v.cause=="untrained" and row.facts and V.answer(row)=="none",v.status)
assert(tooltip(mockItem(mace)):find("Tu n’as pas appris à manier les masses à une main.",1,true))
SlashCmdList.DELTASIM("oublis");settle();for _,e in ipairs(R.rows) do assert(e.id~=mace) end;R.close()
G.survey(function() ready=true end);settle();assert(ready and #G.rows>0)
-- Only one that brings much more than his own has a value: to be looked at on its page, never on the map.
for _,one in ipairs(G.rows) do for _,value in pairs(one.values) do if one.item.info.low and S.facts.trained(one.item.info)==false then assert(value.facts.errand and value.check and not value.later,one.item.info.name) end end end
-- Two known types in the off hand or for a Rogue without dagger: the cost is told, and never counted.
skills[43]={"Épées",60};skills[44]={"Haches",5};worn[16]=sword;mockBags[0]={mockItem(axe)}
mockEvent("SKILL_LINES_CHANGED");mockEvent("PLAYER_EQUIPMENT_CHANGED",16);mockEvent("BAG_UPDATE_DELAYED");settle()
row=verdictOf(axe).rows[1];fact={};for _,f in ipairs(row.facts) do fact[f.key]=f end
assert(fact.weaponType and not fact.weaponType.blocks and row.open~="type" and fact.unskilled.delta==-94 and fact.unskilled.neutral,tostring(row.open))
local told=row.direction;skills[44]={"Haches",60};mockEvent("SKILL_LINES_CHANGED");settle();assert(verdictOf(axe).rows[1].direction==told);skills[44]={"Haches",5};mockEvent("SKILL_LINES_CHANGED");settle()
-- A point won in a fight is read after it. Nearly equal skills are written without counting.
mockCombat=true;skills[44]={"Haches",50};mockEvent("SKILL_LINES_CHANGED");assert(S.facts.skills():find("44:5/",1,true))
mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED");settle();assert(S.facts.skills():find("44:50/",1,true))
row=verdictOf(axe).rows[1];for _,f in ipairs(row.facts) do if f.key=="unskilled" then assert(f.neutral and f.delta==-94) end;if f.key=="skill" then assert(f.rank==50) end end
-- The client says that this very piece can be used: nothing contradicts it.
skills[44]=nil;cannot[axe]=false;mockEvent("SKILL_LINES_CHANGED");settle();assert(verdictOf(axe).cause~="untrained");cannot[axe]=true;S.changed();S.auto.reset();settle();assert(verdictOf(axe).cause=="untrained")
-- No weapon line at all, secret or failing answers: nothing is claimed.
for _,case in ipairs({function() skills={} end,function() C_SkillInfo={GetSkillLineInfoByID=function() error("no") end} end,function() C_SkillInfo=nil end}) do
 case();mockEvent("SKILL_LINES_CHANGED");settle()
 row=verdictOf(axe).rows[1];assert(row.open=="type" and S.facts.trained(DeltaSimCatalog.items[axe])==nil)
 for _,f in ipairs(row.facts) do assert(f.key~="skill" and f.key~="unskilled") end
end
assert(engineCalls==0)
''')
    vm=session(27,"{[16]=1935,[5]=2041,[10]=4768}","{}",before='skills={[173]={"Dagues",135},[43]={"Épées",1}}')
    vm.execute('''
for id,i in pairs(DeltaSimCatalog.items) do if i.wt=="Mace" and i.hand==1 and i.ilvl and i.ilvl<=32 and (DeltaSimLevels[id] or 99)<=27 and not i.suffix then mace=id end end
mockBags[0]={mockItem(3935),mockItem(mace),mockItem(776)};cannot[mace]=true
start();open();E.navigate(1)
for _,e in ipairs(S.essentialModel().items) do if e.id==3935 then e.open() end end;S.Draw()
''')
    window(vm,"arme-autre")
    vm.execute("for _,e in ipairs(S.essentialModel().items) do if e.id==mace then e.open() end end;S.Draw()")
    window(vm,"arme-pas-apprise")
    # Hunter: a bow and a gun have no weapon type in the catalogue, but two skills.
    vm=session(27,"{[16]=279887,[18]=2505,[5]=252434}","{}",token="HUNTER",before='skills={[45]={"Arcs",135},[46]={"Armes à feu",1}}')
    vm.execute('''
for id,i in pairs(DeltaSimCatalog.items) do if i.ranged==3 and (DeltaSimLevels[id] or 99)<=27 and i.ilvl and i.ilvl>=28 and not i.suffix then gun=id elseif i.ranged==2 and (DeltaSimLevels[id] or 99)<=27 and not i.suffix then cross=id end end
mockBags[0]={mockItem(gun),mockItem(cross)};cannot[cross]=true;start()
local row=verdictOf(gun).rows[1];local cost for _,f in ipairs(row.facts) do if f.key=="unskilled" then cost=f end end
assert(DeltaSimCatalog.items[2505].ranged==1 and math.abs(cost.delta+100*(1-.682/(.95*1.15)))<1e-6 and cost.neutral and row.direction=="gain",tostring(row.open))
assert(verdictOf(cross).cause=="untrained" and tooltip(mockItem(cross)):find("tirer à l’arbalète",1,true))
''')
    # Paladin: two learned types with the same skill are read like any other pair.
    vm=session(27,"{}","{}",token="PALADIN",before='skills={[54]={"Masses",135},[43]={"Épées",135},[160]={"Masses à deux mains",20}}')
    vm.execute('''
local pick={} for id,i in pairs(DeltaSimCatalog.items) do if (i.wt=="Mace" or i.wt=="Sword" or i.wt=="Polearm") and (DeltaSimLevels[id] or 99)<=27 and i.ilvl and not i.suffix then local k=i.wt..(i.hand==4 and 2 or 1);if not pick[k] or i.ilvl>DeltaSimCatalog.items[pick[k]].ilvl then pick[k]=id end end end
worn={[16]=2524};worn[16]=pick.Sword1;mockBags[0]={mockItem(pick.Mace1),mockItem(pick.Mace2),mockItem(pick.Polearm2)};cannot[pick.Polearm2]=true
start()
local one=verdictOf(pick.Mace1).rows[1];assert(one.open~="type")
for _,f in ipairs(one.facts) do assert(f.key~="unskilled") end
function IsShiftKeyDown() return true end
-- A full skill is no news.
assert(not tooltip(mockItem(pick.Mace1)):find("Compétence",1,true))
assert(verdictOf(pick.Mace2).rows[1].open~="type" and tooltip(mockItem(pick.Mace2)):find("-94 % aux attaques auto au début",1,true))
assert(verdictOf(pick.Polearm2).cause=="untrained")
''')
    print("Weapons: skill, cost, types never learned, points won in a fight, silent client, three classes OK")

def road():
    """The way to a build: legal at every step, exact at its end, whatever was placed before."""
    for token in ("ROGUE","HUNTER","PALADIN"):
        vm=session(27,token=token)
        vm.execute('''
start()
local builds,n=H.builds(),0
assert(#builds>=2,S.class.key.." "..#builds)
for _,b in ipairs(builds) do
 for _,from in ipairs({{},builds[1].talents,builds[#builds].talents}) do
  -- The first points of another build, then this one.
  local first=H.steps(from,{})
  for _,cut in ipairs({0,1,7,19,#first}) do
   local have={}
   for j=1,math.min(cut,#first) do have[first[j].talent.key]=first[j].rank end
   assert(M.validTalents(have))
   local before=serialize(have)
   local steps,extra=H.steps(b.talents,have)
   assert(serialize(have)==before,"pure")
   local now=M.copy(have)
   for _,s in ipairs(steps) do
    now[s.talent.key]=(now[s.talent.key] or 0)+1
    assert(now[s.talent.key]==s.rank and s.rank<=b.talents[s.talent.key] and M.validTalents(now),s.talent.name)
   end
   local lost=0 for k,v in pairs(have) do lost=lost+math.max(0,v-(b.talents[k] or 0)) end
   assert(lost==extra and M.points(have)+#steps<=51)
   if extra==0 then assert(S.same(now,b.talents),b.name) else assert(M.points(have)+#steps==math.min(51,M.points(b.talents)+extra),b.name) end
   n=n+1
  end
 end
 -- The main tree comes first.
 local steps,main=H.steps(b.talents,{}),1
 for j=1,3 do if M.points(b.talents,j)>M.points(b.talents,main) then main=j end end
 assert(steps[1].tree==main and #steps==M.points(b.talents))
end
''')
    # A way made for who levels: its own order, legal at every step, first on the list and gone at level 60.
    vm=session(27,token="PRIEST")
    vm.execute('''
start()
local own=S.class.roads[1]
local b=H.builds()[1];assert(b.code==own.code and b.role=="shadow" and b.name=="Ombre, pour monter de niveau" and #H.builds()==5)
local function follow(have)
 local now,at=M.copy(have),{}
 local steps,extra=H.steps(b.talents,have,own.order)
 for j,s in ipairs(steps) do
  now[s.talent.key]=(now[s.talent.key] or 0)+1;at[s.talent.key..s.rank]=j
  assert(now[s.talent.key]==s.rank and M.validTalents(now),s.talent.name)
 end
 return steps,at,extra
end
local steps,at,extra=follow({})
-- Level 10 is the first point: the wand at 11, Spirit Tap at 16, Mind Flay at 22, Shadowform at 42.
assert(#steps==51 and extra==0 and at.wandSpecialization2==2 and at.spiritTap5==7 and at.mindFlay1==13 and at.shadowform1==33)
-- Points placed elsewhere before do not stop it.
steps,at,extra=follow({shadowFocus=5,silentResolve=nil,blackout=2});assert(extra==2 and #steps==51-7)
free=18;H.choose(b);assert(H.road().steps[1].talent.key=="wandSpecialization" and S.roles.now.key=="shadow")
S.live.level=60;assert(#H.builds()==4)
''')
    # The one of the Rogue: each talent that changes his fights on the day it opens, and no dagger to hold.
    vm=session(27,token="ROGUE")
    vm.execute('''
start()
local own=S.class.roads[1]
local b=H.builds()[1];assert(b.code==own.code and b.name=="Combat, pour monter de niveau" and #S.class.roads==1)
local now,at={},{}
local steps,extra=H.steps(b.talents,{},own.order)
for j,s in ipairs(steps) do
 now[s.talent.key]=(now[s.talent.key] or 0)+1;at[s.talent.key..s.rank]=j+9
 assert(now[s.talent.key]==s.rank and M.validTalents(now),s.talent.name)
end
assert(#steps==51 and extra==0 and at.EfficientStrikes1==10 and at.Riposte1==20 and at.Aggression1==25 and at.DualWieldSpecialization1==30 and at.FlashOfSteel1==35 and at.AdrenalineRush1==40)
H.choose(b);assert(not S.path.dagger());H.choose(H.builds()[4]);assert(S.path.dagger())
local n=#H.builds();S.live.level=60;assert(#H.builds()==n-1)
''')
    # The one of the Hunter has no role: the hawks at level 25, Bestial Wrath at 40, and nothing to strike with.
    vm=session(27,token="HUNTER")
    vm.execute('''
start()
local own=S.class.roads[1]
local b=H.builds()[1];assert(b.code==own.code and not b.role and b.name=="Maîtrise des bêtes, pour monter de niveau")
local now,at={},{}
local steps,extra=H.steps(b.talents,{},own.order)
for j,s in ipairs(steps) do
 now[s.talent.key]=(now[s.talent.key] or 0)+1;at[s.talent.key..s.rank]=j+9
 assert(now[s.talent.key]==s.rank and M.validTalents(now),s.talent.name)
end
assert(#steps==51 and extra==0 and at.summonHawk1==25 and at.bestialWrath1==40)
H.choose(b);assert(not S.path.strikes())
local n=#H.builds();S.live.level=60;assert(#H.builds()==n-1)
''')
    # Every way of every class: legal at each step, first on the list in the place of the raid build that it ends on, and the
    # talent that names it on the day it opens. The order is said measured where tools/roads.py measured it, for who strikes.
    for token,ways in WAYS.items():
        vm=session(27,token=token)
        vm.globals().ways=vm.table_from({name:'%s %d %s'%row for name,row in ways.items()})
        vm.execute('''
start()
local list,left=H.builds(),0
for name in pairs(ways) do left=left+1 end
assert(left==#S.class.roads,left.." "..#S.class.roads)
for i,own in ipairs(S.class.roads) do
 local b=list[i];assert(b.code==own.code and b.name==S.texts["build."..own.name] and b.name:find("pour monter de niveau",1,true),own.name)
 local key,level,mark=ways[own.name:match("%.(.*)")]:match("(%S+) (%S+) (%S+)")
 local now,at={},{}
 local steps,extra=H.steps(b.talents,{},own.order)
 for j,s in ipairs(steps) do
  now[s.talent.key]=(now[s.talent.key] or 0)+1;at[s.talent.key]=at[s.talent.key] or j+9
  assert(now[s.talent.key]==s.rank and M.validTalents(now),s.talent.name)
 end
 assert(#steps==51 and extra==0 and at[key]==tonumber(level),own.name.." "..key.." "..tostring(at[key]))
 -- Nothing the order names is left for the rule to place.
 local last={};for word,n in own.order:gmatch("(%a+)=(%d+)") do last[word]=tonumber(n) end
 for word,n in pairs(b.talents) do assert(last[word]==n,own.name.." "..word) end
 assert((own.measured or false)==(mark=="measured"),own.name)
 free=18;H.choose(b);assert(#H.road().steps==51 and (H.road().measured or false)==(mark=="measured"),own.name)
end
''')
    vm=session(27,GEAR,"{}",before='DeltaSimDB={talentString="0053-32"};free=3')
    vm.execute('''
start();open();room()
assert(S.workshop.rooms.talents and seen("Où veux-tu arriver au niveau 60 ?") and seen("Tes 13 points y sont déjà") and seen("de tes 13 points y sont déjà"))
-- Each line of the list has its button, and at most one is named the closest to the talents already learned.
local function count(text) local n=0;for _,c in pairs(S.layout()) do if c.k=="label" and c.text==text then n=n+1 end end return n end
assert(count("Choisir")>=5 and count("la plus proche de tes talents")<=1,count("Choisir").." "..count("la plus proche de tes talents"))
''')
    window(vm,"destinations")
    vm.execute('''
press("Combat, attaque pernicieuse");room()
assert(S.state.road.code==DeltaSimPresets[3].code and seen("Vers Combat, attaque pernicieuse") and seen("Ensuite : ") and seen("L’ordre est une proposition, il n’est pas mesuré.") and seen("3 points à placer"))
-- With the beta on, what a talent answers is said after it. A way that was measured says so, until a point goes elsewhere.
S.beta.set(true);S.Draw();assert(seen("L’ordre est une proposition, il n’est pas mesuré. Sur un talent : le DPS d’un point de plus."));S.beta.set(false);S.Draw()
do
 local kept,learned=S.state.road,H.learned
 H.choose(H.builds()[1]);room();assert(H.road().extra==0 and H.road().measured and seen("Ordre mesuré (bêta), à 2 % près le meilleur trouvé."))
 local other={Opportunity=1};for k,n in pairs(learned()) do other[k]=n end
 H.learned=function() return other end;room();assert(H.road().extra==1 and not H.road().measured and seen("il n’est pas mesuré"))
 H.learned=learned;S.state.road=kept;room()
end
''')
    # The longest line under the trees: measured, with the beta on.
    vm.execute("kept=S.state.road;H.choose(H.builds()[1]);S.beta.set(true);room()")
    window(vm,"voie-mesuree")
    vm.execute("S.beta.set(false);S.state.road=kept;kept=nil;room()")
    vm.execute('''
local road=H.road();assert(road.right==13 and road.extra==0 and #road.steps==38,road.right.." "..road.extra.." "..#road.steps)
''')
    window(vm,"voie")
    vm.execute('''
-- The card names the next talent. Placed as proposed, the way goes on from there.
levelUp(28);settle();assert(has("3 points de talent") and texts():find("\\nLes prochains : ",1,true) and area("Vers ta destination « Combat, attaque pernicieuse »"),texts());R.close()
local step=H.road().steps[1]
-- Points that lead elsewhere are counted and shown, and the way still ends with fifty-one points.
H.choose(H.builds()[7]);room();road=H.road();assert(road.extra==3 and #road.steps==51-13 and seen("3 points hors plan") and seen("hors plan"))
''')
    window(vm,"voie-ailleurs")
    vm.execute('''
-- A respec: nothing placed, every point free. The same destination starts again from its first point.
DeltaSimDB.characters["Mock-1"].talentString=nil;free=19;mockEvent("PLAYER_TALENT_UPDATE");settle();room()
road=H.road();assert(S.live.bare and not S.live.unreadable and road.have and next(road.have)==nil and road.spent==0 and #road.steps==51 and seen("19 points à placer"))
-- Unreadable talents: the whole destination is shown, no next point is invented, only the count is told.
free=2;S.read();settle();room();road=H.road();assert(S.live.unreadable and not road.have and #road.steps==0 and seen("Tes talents ne se lisent pas"))
levelUp(29);settle();assert(has("2 points de talent") and not texts():find("prochain",1,true),texts());R.close()
-- A code of another version of the game is no destination.
S.state.road={code="99999999999999",name="Ancienne"};assert(not H.target() and H.lost());room();S.workshop.rooms.talents.view="trees";S.Draw();assert(seen("n’existe plus"))
levelUp(30);settle();assert(has("2 points de talent") and has("Choisis où tu veux arriver au niveau 60"));R.close()
-- An imported code, then one point more and one less in the destination itself.
free=0
for _,c in ipairs(S.layout()) do if c.k=="input" then c.fn("pas un code");assert(S.message and not H.target());c.fn("0053-3200132") break end end
assert(H.target().name=="Code importé");S.Draw()
local before=M.points(H.target().talents)
local v=DeltaSimData.talentTrees[3].talents[1]
assert(not H.edit(v,1) and H.target().name=="Ma voie" and M.points(H.target().talents)==before+1);assert(not H.edit(v,-1) and M.points(H.target().talents)==before)
assert(H.edit(DeltaSimData.talentTrees[3].talents[#DeltaSimData.talentTrees[3].talents],1),"a refusal says why")
press("Oublier");assert(not S.state.road and not H.target());room()
''')
    window(vm,"sans-destination")
    saved=None
    vm.execute('H.choose(H.builds()[2])')
    saved=display.logout(vm)
    again=session(30,GEAR,saved=saved)
    again.execute('start();assert(H.target().name=="Estropier" and H.target().code==DeltaSimPresets[1].code)')
    # Below level 10 a Hunter has no talent, and no build of 51 points stands in for them.
    vm=session(9,token="HUNTER")
    vm.execute('''
start();assert(S.live.bare and not S.live.fallback and next(S.live.talents)==nil and next(H.learned())==nil);H.choose(H.builds()[3]);assert(#H.road().steps==51);open();room();assert(seen("Vers Maîtrise des bêtes"))
free=1;levelUp(10);settle();assert(has("1 point de talent") and texts():find("\\nLe prochain : ",1,true),texts())
''')
    window(vm,"voie-chasseur")
    print("Road: every step legal, exact arrival, points elsewhere, respec, unreadable, import, edit, reload OK")

SIXTY='''
p=DeltaSimPresets[index or 3]
worn,enchant=DeltaSimProfiles.copy(p.gear),DeltaSimProfiles.copy(p.ench)
-- Pieces of the class for several places, near the end of the leveling and beyond.
function pieces()
 local best={}
 for id,i in pairs(DeltaSimCatalog.items) do
  if not i.leveling and not i.suffix and i.ilvl and i.ilvl>=58 and i.ilvl<=66 and i.phase==1 and (DeltaSimLevels[id] or 60)<=60 and not DeltaSimProfiles.partialItem(id) then
   local k=i.kind..(i.wt or "")..(i.hand or "")
   if not best[k] or id<best[k] then best[k]=id end
  end
 end
 local keys,list={},{}
 for k in pairs(best) do keys[#keys+1]=k end;table.sort(keys)
 for j,k in ipairs(keys) do if j%every==offset then list[#list+1]=mockItem(best[k]) end end
 return list
end
'''
def sixty():
    """The answer for level 60 is the one of a level-60 character: same equipment, same talents, same fights."""
    count=0
    for token,index,build,every in (("ROGUE",3,3,4),("ROGUE",1,2,5),("HUNTER",1,1,5),("PALADIN",1,1,5)):
        before="index=%d;every,offset=%d,1"%(index,every)
        low=session(56,token=token,before=before)
        low.execute(SIXTY+'''
DeltaSimDB={duration=15,durationVariation=0,talentString="0053-32"}
mockBags[0]=pieces();DeltaSim.seed=4242
start();H.choose(H.builds()[%d]);settle()
assert(H.now and H.now.chosen and #L.bags>=3,#L.bags)
out={code=H.target().code,options=H.now.base.options,rows={}}
for _,item in ipairs(L.bags) do
 local v=V.current(item)
 -- The answer of today never takes a number from the fights.
 assert(v.method=="facts" and not v.delta and not v.unit)
 local r=H.now.values[item.key]
 if r then for _,row in ipairs(r.rows) do if row.delta then out.rows[item.key.."/"..row.slot]={r.n,row.delta,row.margin,row.dps,r.dps} end end end
end
'''%build)
        saved=low.eval("serialize(out)")
        high=session(60,token=token,before=before)
        high.globals().expected=high.execute("return "+saved)
        high.execute(SIXTY+'''
DeltaSimDB={duration=15,durationVariation=0,lootAuto=false}
mockBags[0]=pieces();DeltaSim.seed=4242
start();S.read()
local b=S.sheet;b.talents,b.options=C.ParseTalentString(expected.code),M.copy(expected.options);b.needsTalents,b.fallback=nil,nil
M.prepareRaid(b,false);S.replace(b);L.scanBags()
n=0
for _,item in ipairs(L.bags) do
 for _,fights in ipairs({24,60}) do
  L.calculate(item,fights);mockDrain(60000)
  for _,row in ipairs(item.result.rows) do
   local one=expected.rows[item.key.."/"..row.slot]
   if one and one[1]==fights then assert(one[2]==row.delta and one[3]==row.margin and one[4]==row.dps and one[5]==item.result.dps,item.name.." "..one[2].." "..row.delta);n=n+1 end
  end
  item.result=nil
 end
end
local all=0 for _ in pairs(expected.rows) do all=all+1 end
assert(n==all and n>=3,n.." of "..all)
''')
        count+=high.eval("n")
    print("Level 60 from level 50 on: %d answers equal to those of a level-60 character, fight for fight OK"%count)

def safety():
    """When it speaks, when it stays silent, and that the engine is never shared."""
    vm=session(56,before="every,offset=1,0")
    vm.execute(SIXTY+'''
DeltaSimDB={duration=15,durationVariation=0,talentString="0053-32"}
worn[1]=nil;enchant[1]=nil
-- Weak today, strong at sixty; a leveling piece; a piece in the place of a worn leveling one.
for id,i in pairs(DeltaSimCatalog.items) do if i.kind==1 and not i.suffix and i.stats.agi and i.stats.agi>=20 and i.ilvl==63 then helm=id end end
mockBags[0]={mockItem(17068),mockItem(8250),mockItem(720)}
start();settle()
local item=L.bags[1]
local v=V.current(item);assert(v.ahead and v.ahead.name and not v.ahead.chosen)
local body=tooltip(item.link)
assert(body:find("Au niveau 60, main droite : +",1,true) and body:find("DPS, à ",1,true) and body:find("Garde cette pièce pour le niveau 60",1,true),body)
function IsShiftKeyDown() return true end
body=tooltip(item.link);IsShiftKeyDown=nil
-- What this answer supposes is said on the pages, not under every piece of the bags.
assert(body:find("Au niveau 60, main droite : +",1,true) and not body:find("Simulé comme si tu avais le niveau 60",1,true) and not body:find("Destination non choisie",1,true),body)
local how=table.concat(V.supposed(v.ahead)," ");assert(how:find("Simulé comme si tu avais le niveau 60",1,true) and how:find("Talents : "..v.ahead.name,1,true) and how:find("Ton équipement d’aujourd’hui, sans préparation",1,true) and how:find("Destination non choisie",1,true),how)
-- A destination that the weapons in hand do not allow gives no answer. Another one starts again.
H.choose(H.builds()[2]);settle();assert(not H.now and not V.current(item).ahead)
H.choose(H.builds()[6]);settle();assert(H.now.name=="Combat, venin" and V.current(item).ahead.chosen)
-- A destination changed in the middle of a series: its fights are not those of the new one.
local want=V.current(item).ahead.row.delta
S.newSeed();local seed=S.seed;settle();want=V.current(item).ahead.row.delta;H.choose(H.builds()[3]);for i=1,12 do advance() end;H.choose(H.builds()[6]);settle()
assert(S.seed==seed and V.current(item).ahead.row.delta==want)
-- Kept over a level, and over a login.
local calls=engineCalls;levelUp(57);settle();assert(V.current(L.bags[1]).ahead and engineCalls==calls,"a level more computes nothing")
open();E.navigate(1);S.Draw();assert(seen("À garder pour le niveau 60"))
for _,e in ipairs(S.essentialModel().items) do if e.id==17068 then e.open() end end;S.Draw();assert(seen("Garde cette pièce pour le niveau 60") and seen("Avec les talents « Combat, venin »"))
assert(S.bags.face(L.bags[1])=="none")
''')
    window(vm,"soixante")
    saved=display.logout(vm)
    again=session(57,saved=saved)
    again.execute(SIXTY+'''
worn[1]=nil;enchant[1]=nil;mockBags[0]={mockItem(17068),mockItem(8250),mockItem(720)}
start();settle();assert(engineCalls==0 and V.current(L.bags[1]).ahead,"kept over a login")
-- Combat stops everything and a tooltip goes before the bags.
S.newSeed();mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");settle(20);local calls=engineCalls;settle(50);assert(engineCalls==calls and not V.current(L.bags[1]).ahead)
mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED");for i=1,25 do advance() end
local last=L.bags[3];GameTooltip:hover(last.link)
local n=0 while not V.current(last).ahead and n<4000 do advance();n=n+1 end
assert(V.current(last).ahead,"the piece under the mouse first");GameTooltip:Hide();settle()
-- Changing the fight or the equipment forgets the old answers.
local old=V.current(L.bags[1]).ahead.row.delta
DeltaSimDB.duration=20;S.changed();assert(not V.current(L.bags[1]).ahead);settle();assert(V.current(L.bags[1]).ahead.row.delta~=old)
worn[10]=720;enchant[10]=nil;mockEvent("PLAYER_EQUIPMENT_CHANGED",10);settle();assert(V.current(L.bags[1]).ahead)
-- Level 60 takes over: no second reading, no leftover.
levelUp(60);settle();assert(not H.now and not V.current(L.bags[1]).ahead and V.current(L.bags[1]).delta)
''')
    # The numbers do not depend on what interrupts them.
    plain=None
    for broken in (False,True):
        vm=session(55,before="every,offset=3,0;broken=%s"%str(broken).lower())
        vm.execute(SIXTY+'''
DeltaSimDB={duration=15,durationVariation=0,talentString="0053-32"}
mockBags[0]=pieces()
DeltaSim.seed=77;login();S,L,H=DeltaSim,DeltaSim.loot,DeltaSim.companion
if broken then
 for j=1,6 do
  for i=1,15+j*7 do advance() end
  if j%3==0 then mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");advance();mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED")
  elseif j%3==1 then GameTooltip:hover(L.bags[#L.bags-j].link);for i=1,40 do advance() end;GameTooltip:Hide()
  else mockEvent("BAG_UPDATE_DELAYED") end
 end
end
settle();out={};for key,r in pairs(H.now.values) do for _,row in ipairs(r.rows) do if row.delta and r.n<=60 then out[key.."/"..row.slot]={r.n,row.delta,row.margin} end end end
''')
        rows=vm.eval("serialize(out)")
        if plain is None:plain=rows
        else:
            vm.globals().expected=vm.execute("return "+plain)
            vm.execute('local n=0;for k,v in pairs(out) do local e=expected[k];if e and e[1]==v[1] then assert(e[2]==v[2] and e[3]==v[3],k);n=n+1 end end;assert(n>=5,n)')
    # Silent outside its levels, in points, and for what level 60 does not know.
    for level in (1,9,49,60):
        vm=session(level,GEAR if level<50 else "{}")
        vm.execute((SIXTY if level==60 else '')+"mockBags[0]={mockItem(720),mockItem(776)};start();settle();assert(not H.applies() and not H.now);for _,i in ipairs(L.bags) do assert(not V.current(i).ahead) end;assert(%d==60 or engineCalls==0)"%level)
    vm=session(55,token="HUNTER")
    vm.execute(SIXTY+'''
DeltaSimDB={duration=15,durationVariation=0};mockBags[0]={mockItem(18738)}
start();settle();assert(H.now);S.toggleMode(true);settle();assert(not H.now);for _,i in ipairs(L.bags) do assert(not V.current(i).ahead) end
''')
    vm=session(55)
    vm.execute(SIXTY+'''
DeltaSimDB={duration=15,durationVariation=0,talentString="0053-32"}
DeltaSimArmory.extend();for id,i in pairs(DeltaSimCatalog.items) do if i.leveling and i.kind==7 and not i.suffix then gloves=id elseif i.leveling and i.kind==5 and not i.suffix and not chest then chest=id end end
worn[10],enchant[10]=gloves,nil;mockBags[0]={mockItem(720),mockItem(17068),mockItem(chest)}
start();settle()
local by={};for _,i in ipairs(L.bags) do by[i.id]=V.current(i) end
assert(H.now.out==1 and not by[720].ahead and not by[chest].ahead and by[17068].ahead and by[17068].ahead.out==1)
''')
    print("Safety: hypothesis named, destination, kept over a level and a login, combat, tooltip first, same numbers when interrupted, silent elsewhere OK")

def rewards():
    """Quest rewards and rolls from level 50 on: what is worth keeping, and nothing sold too early."""
    vm=session(56,before="every,offset=1,0")
    vm.execute(quests.QUEST+SIXTY+'''
local D=DeltaSim.quests.decide
local function e(way,more) local t={kind="read",slot=5,direction=way,list={},price=100};for k,v in pairs(more or {}) do t[k]=v end;return t end
local r=D({e("loss"),e("loss",{keep=true}),e(nil,{open="mixed"})});assert(r.status=="keep" and r.pick==2 and r.trades==1 and not r.sell)
r=D({e("loss",{keep=true}),e("loss",{keep=true})});assert(r.status=="keep" and not r.pick and r.count==2)
r=D({e("gain"),e("loss",{keep=true})});assert(r.status=="only" and r.pick==1)
assert(D({e("loss"),e("loss",{price=200})}).sell==2)
-- An answer on its way, or a weapon still to learn: no advice to sell.
assert(not D({e("loss",{unsure=true}),e("loss",{price=200})}).sell and not D({e(nil,{untrained=true}),e("loss")}).sell)
DeltaSimDB={duration=15,durationVariation=0,talentString="0053-32"}
-- Shoulders worse than the worn ones today, and clearly better at sixty with a set of the character.
for _,k in ipairs({17068,8250}) do prices[k]=900 end
start();H.choose(H.builds()[3]);settle()
turnIn({{id=17068},{id=8250}});settle()
local x,y=Q and Q.entries or S.quests.entries,nil
assert(x[1].ahead and x[1].keep and not x[1].unsure and x[2].ahead,"both read for level 60")
assert(has("Rien de mieux aujourd’hui, une pièce le sera au niveau 60") and has("Pour le niveau 60") and texts():find("\\nAu niveau 60 : ",1,true),texts())
''')
    if ui.FONTS:
        quests.bind(vm)
        def draw(name):
            q=ui.s.quests
            ui.draw(None,"niveau-"+name,strict=True,commands=list(ui.s.questLayout(q.entries).values()),dims=q.size(len(q.entries)),scale=2,dry=dry())
        draw("quete-56")
        vm.execute("leave();turnIn({{id=17068}});settle();assert(has('Pas mieux aujourd’hui, mieux au niveau 60'),texts())")
        draw("quete-seule-56")
        vm.execute("leave();turnIn({{id=8250}});settle();assert(not texts():find('Garde',1,true))")
        draw("quete-moins-bien-56")
        vm.execute("leave();mockStart(1,mockItem(17068),60);for i=1,400 do advance() end;assert(L.active and S.verdict.current(L.active.item).ahead)")
        ui.draw(None,"niveau-jet-56",roll=True,strict=True,scale=2,dry=dry())
    print("Rewards: a piece to keep, no early sale, one reward, a roll OK")

def sides():
    """Signs only, and never a word that one of the numbers contradicts."""
    vm=session(27,"{[10]=4768}","{}")
    vm.execute('''
start()
local W=S.path
local function f(...) local t={};for _,p in ipairs({...}) do t[#t+1]={key=p[1],delta=p[2],neutral=p[1]=="armorValue" or p[1]=="int" or nil} end;return t end
local function read(list) local before=serialize(list);local a,b=W.sides(list);assert(serialize(list)==before);return tostring(a).." "..tostring(b) end
assert(read(f({"str",4},{"agi",2},{"sta",-3}))=="gain loss")
assert(read(f({"str",-4},{"sta",3},{"armorValue",12}))=="loss gain")
assert(read(f({"str",4},{"agi",-2},{"sta",3}))=="both gain")
assert(read(f({"str",4},{"sta",3},{"armorValue",-12}))=="gain both")
assert(read(f({"str",4},{"int",-9}))=="gain nil" and read({})=="nil nil")
local function row(list) local way,open=S.facts.direction(list);return {facts=list,direction=way,open=open,slot=10,method="facts",status="partial",old={id=4768},reasons={},warnings={}} end
local r=row(f({"str",4},{"sta",-3}));assert(V.phrase(r)=="Mieux pour tuer, moins bien pour tenir" and V.label(r)==V.phrase(r) and V.answer(r)=="same")
r=row(f({"str",-4},{"sta",3}));assert(V.phrase(r)=="Mieux pour tenir, moins bien pour tuer")
r=row(f({"str",4},{"agi",-3},{"sta",3}));assert(V.phrase(r)=="Incertain face à tes gants" and V.label(r)=="Compromis")
-- A clear gain or loss never becomes a trade-off, and its lines stay as they were.
r=row(f({"str",4},{"sta",3},{"armorValue",-12}));assert(r.direction=="gain" and V.phrase(r)=="Mieux que tes gants" and not W.parted(r))
-- Real pieces: every number that counts is written once, behind the picture of its side.
local function sided(text,side) return text:find("Icons\\\\"..S.emblem.sides[side]..":",1,true)~=nil end
local n=0
for id,i in pairs(DeltaSimCatalog.items) do
 if i.kind==7 and (DeltaSimLevels[id] or 99)<=27 and not i.suffix and n<200 then
  local item=L.parse(mockItem(id));local v=V.of(item,L.plan(item));local one=v.rows[1]
  local groups=one.facts and W.parted(one)
  if groups then
   n=n+1;local seen=0 for _,g in ipairs(groups) do seen=seen+#g.facts end;assert(seen==#one.facts)
   -- With Shift. The short tooltip keeps the sides for who has to choose, and what counts for everybody.
   local body,short=table.concat(V.lines(item,v,true),"\\n"),table.concat(V.lines(item,v,"stats"),"\\n")
   -- A side whose only number already ends the first line has no line of its own.
   for _,g in ipairs(groups) do
    local counted=0;for _,fact in ipairs(g.facts) do if not fact.neutral then counted=counted+1 end end
    assert(counted==0 or S.emblem.sides[g.name] and (sided(body,g.name) or counted==1 and mockTold(body:match("^[^\\n]+\\n([^\\n]+)"),S.facts.cell(V.lead(one)).text)),body)
   end
   assert(not body:find("Pour tuer",1,true),body)
   for _,fact in ipairs(one.facts) do assert(fact.neutral and (fact.delta or fact.key=="weaponSpeed" or fact.key=="weaponType") or mockTold(body,S.facts.cell(fact).text) or mockTold(body,S.facts.text(fact,true)),body) end
   assert(one.open=="mixed" or not sided(short,"kill"),short)
   for _,fact in ipairs(one.facts) do if fact.delta and not fact.neutral then assert(mockTold(short,S.facts.cell(fact).text),short) end end
   if V.sides(one) and not sample then sample=id end
  end
 end
end
assert(n>5 and sample,n);mockBags[0]={mockItem(sample)};mockEvent("BAG_UPDATE_DELAYED");settle();open();E.navigate(1);S.Draw();assert(seen("Pour tuer") and seen("Pour tenir") and seen("moins bien pour"),i)
''')
    window(vm,"deux-cotes")
    print("Sides: pure, contradicted by nothing, every number kept OK")

def pictures():
    """The tooltips of the game and the small windows, drawn with --draw."""
    import ingame
    from ingame import shot,sheet
    if not ui.FONTS or dry():print("Pictures: only with --draw and the preview fonts");return
    vm=session(27,"{[16]=1935,[5]=2041,[8]=1121,[10]=4768,[18]=2505}","{}",before='skills={[173]={"Dagues",135},[43]={"Épées",1},[45]={"Arcs",135}}')
    vm.globals().mockWidth=ui.game_width
    vm.execute("for id,i in pairs(DeltaSimCatalog.items) do if i.wt=='Mace' and i.hand==1 and i.ilvl and i.ilvl<=32 and (DeltaSimLevels[id] or 99)<=27 and not i.suffix then mace=id end end;cannot[mace]=true;start();for id,i in pairs(DeltaSimCatalog.items) do if i.kind==7 and (DeltaSimLevels[id] or 99)<=27 and not i.suffix then local item=L.parse(mockItem(id));local r=V.of(item,L.plan(item)).rows[1];if V.sides(r) and #r.facts>2 then if S.path.sides(r.facts)=='gain' then kill=id else hold=id end end end end")
    names=[v for v in ("kill","hold") if vm.eval(v)]
    vm.execute("mockBags[0]={mockItem(3935),mockItem(mace),kill and mockItem(kill),hold and mockItem(hold)};mockEvent('BAG_UPDATE_DELAYED');settle()")
    sheet("niveau-infobulles-27",[[shot(vm,3935),shot(vm,vm.eval("mace"))],[shot(vm,vm.eval(v)) for v in names]])
    vm=session(56,before="every,offset=1,0")
    vm.globals().mockWidth=ui.game_width
    vm.execute(SIXTY+'''
DeltaSimDB={duration=60,durationVariation=0,talentString="0053-32"}
worn[1],enchant[1]=nil,nil;worn[7]=nil;enchant[7]=nil
mockBags[0]={mockItem(17068),mockItem(8250),mockItem(18821),mockItem(720)}
start();H.choose(H.builds()[3]);settle()''')
    sheet("niveau-infobulles-56",[[shot(vm,17068),shot(vm,8250)],[shot(vm,17068,True)]])

def lesson():
    """A Rogue who only knows daggers, the state in which everyone starts: his page shows the best weapon whose type is worth a
    trip to a weapon master, beside the daggers that he can hold today and never instead of them. It is not the advice, it says
    where the type is taught, and the skill that starts from one is not repeated in its column."""
    def rogue(level,skills,knives=False):
        vm=session(level,'{}','{}',before='skills={%s}'%skills)
        vm.globals().knives=knives
        vm.execute('''
local db=DeltaSimCatalog.items
local best for id,i in pairs(db) do if i.wt=="Dagger" and not i.suffix and (DeltaSimLevels[id] or 99)<=mockLevel-3 and (i.ilvl or 0)<=mockLevel+2 and (i.q or 0)<=2 and (not best or (i.low+i.high)/i.speed>(db[best].low+db[best].high)/db[best].speed) then best=id end end
worn={[16]=best}
cannot=setmetatable({},{__index=function(_,id) local i=db[id];return i and i.low and S.facts.trained(i)==false or nil end})
start()
-- Where his talents go decides, before those that he has: Mutilate lives on two daggers.
if knives then for _,b in ipairs(H.builds()) do if (b.talents.Mutilate or 0)>0 then H.choose(b);break end end;assert(S.path.dagger()) end
open();E.navigate(1);E.pickSlot(16);S.Draw();mockDrain(200000);S.Draw();assert(not S.lastDrawError,S.lastDrawError)
function lessons()
 local c,t=S.essentialModel().chart,{}
 for _,o in ipairs(c.options) do if o.verdict and o.verdict.errand then t[#t+1]=o end end
 return #t,t[1] and t[1].id or 0,#c.options,c.selected and c.selected.id or 0,t[1]
end''')
        return vm
    daggers='[173]={"Dagues",%d},[176]={"Armes de jet",%d}'
    vm=rogue(20,daggers%(100,100));g=vm.globals()
    n,id,shown,chosen,_=g.lessons()
    assert (n,id)==(1,5191) and chosen!=5191 and g.S.goals.top(16).row.item.id!=5191,(n,id,chosen) # Cruel Barb, the sword of Edwin VanCleef
    window(vm,'lecon')
    vm.execute('''
local _,_,_,_,o=lessons();E.choice=o.key;S.Draw();assert(not S.lastDrawError,S.lastDrawError)
local where,cost,column=0,0,0
for _,c in ipairs(S.layout()) do if c.k=="label" then
 if c.text=="À apprendre chez un maître d’armes" then where=where+1 end
 if c.text=="maîtrise 1/100" then cost=cost+1 end
end end
assert(where==1 and cost==1,where.." "..cost)
local v=o.verdict;assert(v.cause=="untrained" and v.swap=="blade" and V.answer(v)=="none")
''')
    # With swords learned it is a piece like another, and the number of columns does not change.
    vm=rogue(20,daggers%(100,100)+',[43]={"Épées",100}');m=vm.globals().lessons()
    assert m[1]!=5191 and any(o.id==5191 and not o.verdict.errand for o in vm.eval('S.essentialModel().chart.options').values()),m[1]
    assert abs(m[2]-shown)<=1,(m[2],shown)
    # Talents that live on a dagger: no sword. Before level 10: nothing yet.
    vm=rogue(20,daggers%(100,100),True);assert vm.globals().lessons()[0]==0
    vm=rogue(9,daggers%(45,45));assert vm.globals().lessons()[0]==0
    print("A type of weapon to learn: the best one, beside the others, where it is taught, never the advice, nothing before level 10 OK")

def amount():
    """Nothing better in the bags: the box names what to replace first and says how much it brings, in the numbers that the page
    of the slot gives for the same piece. Three lines at most, the last one counts what is left."""
    sys.path.insert(0,'tools')
    import advice
    counts=[]
    for token,role,level in (('WARRIOR','arms',12),('PRIEST','holy',45),('ROGUE',None,27),('DRUID','bear',34),('PALADIN','holy',52)):
        vm=advice.session(token,role,level,'Alliance','')
        vm.execute('''
if not S.frame then SlashCmdList.DELTASIM("") end;S.frame:Show();S.essential.navigate(1);S.Draw();mockDrain(200000);S.Draw();assert(not S.lastDrawError,S.lastDrawError)
local v=S.essentialModel();local a=assert(v.advice,"no advice");local weak=S.goals.weakest()
assert(a.slot==weak.slot and a.id==weak.row.item.id and not a.amount)
local want={};for _,cell in ipairs(a.verdict.view.cells) do if cell.tone=="gain" or cell.tone=="loss" then want[#want+1]=cell end end
assert(#want>0)
local texts={};for _,c in ipairs(S.layout()) do if c.k=="label" then texts[c.text]=true end end
for j=1,math.min(#want,#want>3 and 2 or 3) do assert(texts[want[j].text] or texts[want[j].brief or ""] or texts[want[j].short or ""],want[j].text) end
assert(#want<=3 or texts[S.text("view.more",#want-2)],#want)
lines=#want
-- The same piece on the page of its slot, one click away.
a.open();S.Draw();local o=S.essentialModel().chart.selected;assert(o.id==a.id and #o.verdict.view.cells==#a.verdict.view.cells and not S.lastDrawError,o.name)
for j,cell in ipairs(o.verdict.view.cells) do assert(cell.text==a.verdict.view.cells[j].text) end''')
        counts.append(vm.globals().lines)
    print("Weakest place: what it would win is said, %s numbers for %d characters, the same as on the page of the slot OK"%(counts,len(counts)))

def craft():
    """A Rogue whose talent rewards types of weapon: the page says what it makes of the new one, beside its numbers, when the
    worn one is of another type. The mace opens the armor once, whatever the number of maces."""
    sys.path.insert(0,'tools')
    import advice
    SWORD,MACE,OTHER,LEFT=10823,279852,9427,2912
    def rogue(worn,talents):
        vm=advice.session('ROGUE',None,45,'Alliance',worn,talents=talents)
        vm.execute('''
function said(slot,id)
 local v=S.verdict.of(S.loot.parse(mockItem(id)),{facts=S.facts.plan(S.live,S.loot.parse(mockItem(id)))})
 for _,r in ipairs(v.rows) do if r.slot==slot then return r.craft or "",table.concat(r.warnings,"\\n"),r.trait or "" end end
end''')
        return vm.globals()
    for rank,pierced in ((5,15),(2,6)):
        g=rogue('16=%d,17=%d'%(SWORD,LEFT),'003-3200332002012321%d'%rank)
        craft,warnings,_=g.said(16,MACE)
        assert craft=='Hack and Slash : une masse ignore %d %% de l’armure de l’ennemi.'%pierced and craft in warnings,craft
        assert g.said(16,SWORD)[0]=='' and g.said(17,SWORD)[0]=='Hack and Slash : %d %% de tes coups d’épée frappent une fois de plus.'%rank,g.said(17,SWORD)[0]
    # A mace in the right hand already opens the armor for both.
    g=rogue('16=%d,17=%d'%(MACE,LEFT),'003-32003320020123215')
    assert g.said(17,OTHER)[0]=='' and g.said(16,OTHER)[0]=='' and 'épée' in g.said(16,SWORD)[0]
    # Without the talent, nothing to say.
    g=rogue('16=%d,17=%d'%(SWORD,LEFT),'003-3200332002012321')
    assert g.said(16,MACE)[0]=='' and g.said(17,SWORD)[0]==''
    print("Types of weapon that a talent rewards: said beside the numbers, once for the armor, never without the talent OK")

if __name__=="__main__":
    import parallel
    jobs=[a for a in sys.argv[1:] if not a.startswith('-') and callable(globals().get(a))] or ["card","steps","coats","craft","lesson","amount","moments","tour","names","entrance","weapons","road","sixty","safety","rewards","sides"]
    if len(jobs)==1:globals()[jobs[0]]()
    else:parallel.run("leveling",[(n,()) for n in jobs])
    print("Leveling OK")
