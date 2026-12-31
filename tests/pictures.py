"""Clean pictures of every page, every room and the small windows, for the documentation. Scale 2, in apercus/.

    python tests/pictures.py [--english] [--publish] [sixty] [others] [low] [tour] [small] [world] [bar] [beta] [role] [mage] [priest] [shaman] [druid] [warlock]
    python tests/pictures.py classes [MAGE ...] [27 ...]     three sheets for each class without fights and each level

--english draws the same pictures of the English interface, under en-…, with the names of the catalogue.
--publish copies those of the guide to docs/media, or to docs/media/en.

A level 60 Rogue with its real talents and the equipment of its quests, and the same class at level 27.
The offline client has no French catalogue: pieces get simple French names made from their place, and the
places, the bosses and the quests a name of the same kind. Numbers are those of the addon. Icons and the
letters stand in for those of the game."""
import sys
import display,goals,ingame,leveling,progression,quests,reminders,rolls,ui

FRENCH='''
local nouns={[1]="Casque",[2]="Collier",[3]="Épaulières",[5]="Plastron",[6]="Ceinture",[7]="Jambières",[8]="Bottes",[9]="Brassards",[10]="Gants",[11]="Anneau",[13]="Talisman",[15]="Cape",[18]="Arc"}
local arms={Dagger="Dague",Sword="Épée",Mace="Masse",Axe="Hache",Fist="Griffes",Shield="Bouclier",OffHand="Orbe",Polearm="Lance",Staff="Bâton"}
local shots={[4]="Couteau de jet",[5]="Baguette",[6]="Idole",[7]="Libram",[8]="Totem"}
local ends={"du loup","de l’aube","du veilleur","des cendres","du faucon","de la tempête","du rôdeur","des ombres","de granit","du crépuscule","de la meute","du brasier","de minuit","du corbeau","de l’embuscade","du dragon",
 "de la vigie","du lynx","des brumes","de l’orage","du champion","de la lune","du serpent","des sables","de l’hiver","du gardien","de la ronce","du tonnerre","du givre","de l’ermite","de la chasse"}
local names={}
local function french(id)
 if names[id] then return names[id] end
 local i=DeltaSimCatalog.items[id]
 if not i then return end
 local noun
 for _,slot in ipairs(DeltaSimProfiles.slots) do if DeltaSimProfiles.fits(i,slot) then noun=slot>=16 and slot<18 and (arms[i.wt] or "Arme") or slot==18 and shots[i.ranged] or nouns[slot];break end end
 names[id]=(noun or "Objet").." "..ends[(id*7919+math.floor(id/31))%#ends+1]
 return names[id]
end
local brews={[1]="Potion",[2]="Élixir",[3]="Ragoût",[6]="Pierre à aiguiser",[11]="Flacon"}
local function name(id)
 local c=DeltaSimCatalog.consumes[id]
 return french(id) or c and (brews[c.kind] or "Philtre").." "..ends[(id*7+math.floor(id/31))%#ends+1] or nil
end
-- The enchants, the techniques and the known fights, as the French client would name them.
local marks={["Crusader"]="Croisé",["Fiery Weapon"]="Arme flamboyante",["Unholy Weapon"]="Arme impie",["Lifestealing"]="Vol de vie",["Icy Chill"]="Frisson glacial",
 ["Striking"]="Frappe",["Greater Striking"]="Frappe supérieure",["Superior Striking"]="Frappe excellente",["Agility"]="Agilité",["Greater Agility"]="Agilité supérieure",["Superior Agility"]="Agilité excellente",
 ["Strength"]="Force",["Greater Strength"]="Force supérieure",["Superior Strength"]="Force excellente",["Greater Stats"]="Caractéristiques supérieures",["Minor Speed"]="Vitesse mineure",["Minor Haste"]="Hâte mineure"}
local plain=DeltaSim.describe.enchant
DeltaSim.describe.enchant=function(e) return e and marks[e.name] or plain(e) end
local spells={[11294]="Attaque pernicieuse",[11300]="Éviscération",[11354]="Poison mortel",[8512]="Totem Furie-des-vents",[11337]="Poison instantané",[1329549]="Frappe d’ouverture",[11290]="Garrot",
 [1329256]="Éclaboussure de sang",[14128]="Létalité",[16513]="Poisons abominables",[14177]="Sang froid",[14113]="Poisons améliorés"}
for name,text in pairs({["Shadow Bolt"]="Trait de l’ombre",["Hack and Slash"]="Coup en plus",["Fatal Wounds"]="Blessure fatale"}) do DeltaSim.texts["source."..name]=text end
C_Spell={GetSpellName=function(id) return spells[id] end}
C_Item=C_Item or {}
C_Item.GetItemNameByID=name
C_Item.RequestLoadItemDataByID=C_Item.RequestLoadItemDataByID or function() end
local zones={[1583]="Pic Rochenoire",[1584]="Profondeurs de Rochenoire",[2017]="Stratholme",[2057]="Scholomance",[1477]="Temple englouti",[2159]="Repaire d’Onyxia",[2677]="Repaire de l’Aile noire",[2717]="Cœur du Magma",
 [3428]="Ahn’Qiraj",[3429]="Ruines d’Ahn’Qiraj",[3456]="Naxxramas",[2557]="Hache-tripes",[1977]="Zul’Gurub",[16871]="Refuge des Saisons",[1581]="Les Mortemines",[718]="Cavernes des Lamentations",
 [719]="Profondeurs de Brassenoire",[717]="La Prison",[209]="Donjon d’Ombrecroc",[491]="Kraal de Tranchebauge",[722]="Souilles de Tranchebauge",[796]="Monastère écarlate",[721]="Gnomeregan",[1337]="Uldaman",[1176]="Zul’Farrak",[16544]="Cité de Dalaran",[16554]="Fort de Gueule-noire",[16667]="Terrasse du Façonneur",[2100]="Maraudon",[2437]="Gouffre de Ragefeu",[1417]="Temple englouti",[16597]="Sommet d’Hyjal",
 [10]="Bois de la Pénombre",[11]="Les Paluns",[12]="Forêt d’Elwynn",[15]="Marécage d’Âprefange",[17]="Les Tarides",[28]="Maleterres de l’Ouest",[33]="Vallée de Strangleronce",[36]="Montagnes d’Alterac",[40]="Marche de l’Ouest",
 [44]="Les Carmines",[45]="Hautes-terres Arathies",[46]="Steppes ardentes",[47]="Les Hinterlands",[51]="Gorge des Vents brûlants",[130]="Forêt des Pins argentés",[139]="Maleterres de l’Est",[148]="Sombrivage",[267]="Contreforts de Hautebrande",
 [331]="Orneval",[361]="Gangrebois",[400]="Mille pointes",[405]="Désolace",[406]="Les Serres-Rocheuses",[490]="Cratère d’Un’Goro",[618]="Berceau-de-l’Hiver",[1519]="Hurlevent",[1537]="Forgefer"}
C_Map={GetAreaInfo=function(id) return zones[id] end}
local titles={"La menace du Pic","Dernier service","La clé perdue","L’alchimiste","Reliques volées","Au nom du roi","Le général","La crypte","Une dette","Le masque brisé"}
local log=C_QuestLog or {}
C_QuestLog=setmetatable({GetTitleForQuestID=function(id) return titles[id%#titles+1] end},{__index=log})
-- The bosses of the catalogue are in English. A name of the same length, always the same for the same boss.
local bosses={"le seigneur des cendres","l’ombre du dragon","le baron sans visage","la reine des brumes","le gardien de la crypte","le chef de guerre","la matriarche","le maître des clés"}
for _,list in pairs(DeltaSimSources.items) do for _,src in ipairs(list) do
 if src[1]<=3 and src[3]~="Trash" and src[3]~="Multiple NPCs" then local n=0;for c in src[3]:gmatch(".") do n=n+c:byte() end;src[3]=bosses[n%#bosses+1]
 elseif src[1]==6 then src[3]="le quartier-maître" end
end end
function UnitName()return "Élara" end
'''
# For the English client nothing is missing: the catalogue has the names, and the language follows the client.
ENGLISH='''
function GetLocale() return "enUS" end
function UnitName()return "Elara" end
'''
PREFIX="en-" if "--english" in sys.argv else ""
def client():return "mockBrief=true;"+(ENGLISH if PREFIX else FRENCH)
def said(french,english):return english if PREFIX else french
def show(vm,name):
    name=PREFIX+name
    ui.bind(vm)
    vm.execute("DeltaSim.message=nil;DeltaSim.Draw();assert(not DeltaSim.lastDrawError,DeltaSim.lastDrawError)")
    ui.draw(None,name,commands=display.checked_layout(vm,name),dims=tuple(ui.s.extent()),scale=2)
    print("apercus/%s.png"%name)

def sixty():
    vm=goals.rogue(length=45)
    vm.execute(client(),name="names")
    vm.execute('''
-- What a player carries: some better pieces, some worse, two too close to tell, then the rest of the bags.
mockBags[0]={mockItem(12590),mockItem(15063),mockItem(17768),mockItem(12082),mockItem(8250),mockItem(13965),mockItem(18821),mockItem(9492)}
S=DeltaSim
login();S.context.write(DeltaSimDB,"dungeon");S.changed()
DeltaSimDB.iterations=200;W,B,P=S.workshop,S.bench,S.planner
SlashCmdList.DELTASIM("");search();mockDrain(400000)
function calm() S.Draw();mockDrain(400000);S.Draw() end
E.navigate(1);calm()''')
    show(vm,"equipement")
    vm.execute("E.pickSlot(3);search();calm()");show(vm,"emplacement")
    # On trial from that page, a second one on the other finger, then everything back.
    vm.execute("S.essentialModel().action.run();mockFinish();W.change(function(z) DeltaSimProfiles.equip(z,12,18821) end);mockFinish();calm()");show(vm,"essai")
    vm.execute("W.reset();mockFinish();calm()")
    vm.execute("E.navigate(2);search();calm()");show(vm,"objectifs")
    vm.execute("E.all=true;calm()");show(vm,"objectifs-pieces")
    vm.execute("E.navigate(3);calm()");show(vm,"combat")
    vm.execute('''
S.state.reviews={{at=1,dps=402,total=402*94,duration=94,label="Le chef de guerre",spells={[0]=402*94*.44,[11294]=402*94*.31,[11300]=402*94*.17,[11337]=402*94*.08}},
 {at=1,dps=371,total=371*61,duration=61,label="La matriarche",spells={}},{at=1,dps=318,total=318*48,duration=48,label="Saisie manuelle",spells={},manual=true}}
S.review.choose(1);E.real=true;S.review.compare();mockFinish()'''.replace("Le chef de guerre",said("Le chef de guerre","The warchief")).replace("La matriarche",said("La matriarche","The matriarch")).replace("Saisie manuelle",said("Saisie manuelle","Typed by hand")));show(vm,"vrais-combats")
    for i,name in enumerate(("alertes","combat","affichage","calcul"),1):
        vm.execute("E.navigate(4);E.settings=%d"%i);show(vm,"reglages-"+name)
    # The workshop, with one weapon on trial.
    vm.execute('''
E.lab("pieces",16);calm();W.change(W.rooms.pieces.shown[1].apply);mockFinish();calm()''');show(vm,"atelier-pieces")
    vm.execute('W.rooms.pieces.pick(16,"enchant");W.rooms.pieces.whole=true;calm()');show(vm,"atelier-enchantements")
    vm.execute('W.enter("talents");calm()');show(vm,"atelier-talents")
    vm.execute('W.rooms.talents.show("best");calm();S.search.start("talents");mockDrain(400000);calm()');show(vm,"atelier-meilleurs-talents")
    vm.execute('W.rooms.talents.show("models");calm()');show(vm,"atelier-specialisations")
    vm.execute('W.rooms.talents.models=nil;W.enter("prep");calm()');show(vm,"atelier-preparation")
    vm.execute('W.rooms.prep.part="drink";calm()');show(vm,"atelier-consommables")
    vm.execute('W.enter("target");calm()');show(vm,"atelier-adversaire")
    vm.execute('W.rooms.target.tune=true;S.search.start("habits");mockDrain(400000);calm()');show(vm,"atelier-habitudes")
    vm.execute('W.rooms.target.tune=nil;W.rooms.target.where=true;calm()');show(vm,"atelier-lieu")
    vm.execute('W.rooms.target.where=nil;W.enter("sets");W.rooms.sets.keep("%s");calm()'%said("Ma tenue de donjon","My dungeon outfit"));show(vm,"atelier-tenues")
    vm.execute('W.reset();mockFinish();W.rooms.sets.view="best";P.run();mockDrain(400000);S.Draw()');show(vm,"atelier-meilleure")
    # Trinkets that he ticks: two of his own, two that he only knows by name.
    vm.execute('''W.rooms.sets.view="combos";C=S.combos;C.slot=13
for id,i in pairs(DeltaSimCatalog.items) do if i.name=="Hand of Justice" or i.name=="Blackhand's Breadth" or i.name=="Chained Essence of Eranikus" then if not C.on(13,id.."/0") then C.toggle(13,id.."/0") end end end
S.Draw();C.start();assert(C.running(),C.reason);local n=0;while C.running() and n<60000 do advance();n=n+1 end;assert(C.results and #C.results==10,tostring(P.lastError).." "..#(C.results or {}));S.Draw()''');show(vm,"combinaisons")
    vm.execute("C.clear()")
    vm.execute('W.rooms.sets.view="trade"');show(vm,"atelier-echange")
    # The best outfit of the whole game for this character, kept as a target, then the map that counts what is left.
    vm.execute('''W.rooms.sets.view="best";S.ideal.choose("free");S.ideal.start()
local n=0;while (S.ideal.waiting or P.running) and n<60000 do advance();n=n+1 end;assert(S.outfit.complete,tostring(P.lastError)..tostring(S.outfit.reason))
S.Draw()''');show(vm,"tenue-ideale")
    vm.execute('S.ideal.keep(S.outfit.results[1],"free");E.navigate(2);S.Draw();search();calm()');show(vm,"objectifs-tenue-visee")

def others():
    """The outfit of another player beside mine, then what each change of outfit brought since level 60."""
    import social,workshop
    vm=workshop.rogue(length=45)
    vm.execute(client()+social.OTHER+social.CLOCK,name="others")
    vm.execute('login();S.context.write(DeltaSimDB,"dungeon");S.changed();DeltaSimDB.iterations=200')
    vm.execute(social.KAELIS+"room();read(kaelis)");show(vm,"tenue-d-un-autre")
    vm.execute("target(someone({name='Brannoch',class='%s',token='SHAMAN'}))"%said("Chaman","Shaman"));show(vm,"tenue-autre-classe")
    # Three weeks of play, one evening after the other.
    vm.execute('''
for _,evening in ipairs({{2,{[15]=15421}},{1,{[16]=12590}},{3,{[3]=12082,[10]=15063}},{1,{[13]=13965}},{4,{[11]=18821,[8]=226831}},{2,{[15]=272414}},{6,{[16]=17068}}}) do wear(24*evening[1],evening[2]) end
past()''');show(vm,"progression")

# The real fights that a Rogue kept from level 14 to level 27: an example, whose sums are made by the addon.
FOUGHT='''
local S=DeltaSim;local L,named=S.logbook,C_Spell and C_Spell.GetSpellName
C_Spell=C_Spell or {};C_Spell.GetSpellName=function(id) return ranks[id] or named and named(id) or nil end
math.randomseed(27)
local log={on=true,last=2,rows={},levels={},sheets={"27;;16=776;;;ap=120","27;;16=16886;;;ap=128"}}
local function add(level,sheet,dps)
 local seconds=11+math.random(0,15);local total=math.floor(seconds*dps*(.78+.44*math.random()))
 local q=log.levels[level] or {0,0,0,0,0,0,1e9,0};log.levels[level]=q
 q[1],q[2],q[3],q[4],q[5],q[6]=q[1]+1,q[2]+seconds,q[3]+total,q[4]+seconds^2,q[5]+total^2,q[6]+seconds*total
 q[7],q[8]=math.min(q[7],total/seconds),math.max(q[8],total/seconds)
 if level<27 then return end
 local strikes,ends=math.floor(seconds/3.1),math.max(1,math.floor(seconds/11))
 local white,strike,finish,poison=math.floor(total*.49),math.floor(total*.31),math.floor(total*.13),math.floor(total*.07)
 log.rows[#log.rows+1]=table.concat({sheet,26,"normal",1190,1,1,seconds,total,"0="..white..",1759="..strike.."/"..strikes..",6761="..finish.."/"..ends..",8680="..poison,math.floor(seconds/2.1).."/"..math.floor(seconds/1.8).."/0"},";")
end
for level,q in ipairs({{21,24},{26,27},{31,28},{24,33},{29,37},{33,38},{35,44},{30,46},{38,50},{34,52},{36,57},{41,59},{37,62}}) do for _=1,q[1] do add(13+level,1,q[2]) end end
for _=1,24 do add(27,1,64) end;for _=1,33 do add(27,2,73) end
S.state.log=log;L.known=nil
S.state.reviews={}
for j,q in ipairs({{71,16},{66,21},{83,14},{69,19},{58,24}}) do S.state.reviews[j]={at=j,label=foes[j],dps=q[1],total=q[1]*q[2],duration=q[2],spells={}} end
S.review.whole=true;S.essential.face("real")'''
# Techniques and creatures of level 27, as each client names them.
RANKS=('ranks={[1759]="Attaque pernicieuse",[6761]="Éviscération",[8680]="Poison instantané"};foes={"Vieux sanglier","Loup des collines","Brigand","Loup des collines","Araignée tisseuse"}',
    'ranks={[1759]="Sinister Strike",[6761]="Eviscerate",[8680]="Instant Poison"};foes={"Old Boar","Hill Wolf","Brigand","Hill Wolf","Weaver Spider"}')
def low():
    vm=display.session(first=True,level=27)
    gear,bags=progression.GEAR["ROGUE",27]
    vm.execute(progression.SETUP+client()+"worn=%s;mockBags[0]=%s;login();SlashCmdList.DELTASIM('');mockDrain(60000);E=DeltaSim.essential"%(gear,bags))
    vm.execute("E.navigate(1)");show(vm,"niveau-27-equipement")
    vm.execute("E.pickSlot(16);mockDrain(60000)");show(vm,"niveau-27-emplacement")
    vm.execute("E.navigate(2);DeltaSim.Draw();mockDrain(60000)");show(vm,"niveau-27-objectifs")
    vm.execute("E.navigate(3)");show(vm,"niveau-27-combat")
    # The same character since level 14: the average of its sheet, as the client gives it.
    vm.execute('''
local S=DeltaSim;function GetAverageItemLevel() return 21,21,21 end
local worn={[16]=2092,[5]=2379,[8]=1121}
S.state.levels={}
for _,q in ipairs({{14,6},{15,7,{[16]=14151}},{16,7},{17,8,{[10]=4768}},{18,10,{[5]=2041}},{19,10},{20,12,{[11]=1156,[17]=2092}},{21,12},{22,14,{[16]=1935}},{23,14},{24,15,{[17]=14151}},{25,17,{[10]=720}},{26,18,{[16]=776}},{27,21,{[16]=16886,[5]=270043}}}) do
 for slot,id in pairs(q[3] or {}) do worn[slot]=id end
 S.state.levels[q[1]]={i=q[2],o=S.exchange.pack({gear=worn,ench={},suffix={}})}
end
S.essential.face("past")''');show(vm,"niveau-27-progression")
    vm.execute(said(*RANKS)+FOUGHT);show(vm,"niveau-27-vrais-combats")
    vm.execute('DeltaSim.essential.face("past");DeltaSim.history.real=true');show(vm,"niveau-27-vrai-dps")
    vm.execute("GetAverageItemLevel,DeltaSim.history.real,DeltaSim.state.log,DeltaSim.state.reviews=nil")
    vm.execute('local live=DeltaSim.live;live.fallback,live.unreadable=nil,nil;live.talents=DeltaSimCharacter.ParseTalentString("0053031-3201");DeltaSim.sheet.talents=live.talents;E.lab("talents");DeltaSim.companion.choose(DeltaSim.companion.builds()[1]);DeltaSim.workshop.rooms.talents.view="trees"');show(vm,"niveau-27-talents")

def tour():
    vm=display.session(first=True);vm.globals().mockTour=True
    vm.execute(client()+display.ROGUE_LOGIN+'''SlashCmdList.DELTASIM("");mockDrain(60000)
for i=1,2 do
 for _,c in pairs(DeltaSim.tour.words()) do if c.k=="hit" and c.tip==DeltaSim.texts["tour.next"] then c.fn("LeftButton");break end end
 DeltaSim.Draw()
end''')
    show(vm,"visite")
    # Its words have a window of their own, over the character (renderTour in Widgets.lua).
    from PIL import Image
    ui.draw(None,PREFIX+"visite-mots",commands=[c for c in vm.eval("DeltaSim.tour.words()").values()],dims=tuple(vm.eval("DeltaSim.tour.size").values()),scale=2)
    page,words=(Image.open("apercus/%s.png"%(PREFIX+n)) for n in ("visite","visite-mots"))
    page.paste(words,(60,260));page.save("apercus/%svisite.png"%PREFIX)

def small():
    """The windows that open by themselves: a reward, a loot roll, pieces that became wearable."""
    vm=quests.session()
    vm.execute(client()+'login();for id in pairs({[720]=1,[776]=1,[1978]=1}) do DeltaSimCatalog.items[id].name=DeltaSim.names.of(id) end;turnIn({{id=720},{id=776},{id=1978}})');quests.picture(vm,PREFIX+"recompense-de-quete");print("apercus/"+PREFIX+"recompense-de-quete.png")
    vm=rolls.session()
    vm.execute(client()+'''login()
mockStart(1,mockItem(17068),40);until_(function() return fights(1)>=60 end);frames(900)''')
    rolls.picture(vm,PREFIX+"jet-de-butin");print("apercus/"+PREFIX+"jet-de-butin.png")
    vm=reminders.session(22,"{[16]=1935,[17]=14151,[5]=2041,[8]=1121,[10]=4768,[11]=1156}","{mockItem(720),mockItem(1978),mockItem(252447),mockItem(8250)}")
    vm.execute(client()+"login();levelUp(23);for i=1,40 do advance() end;settle();assert(shown())")
    reminders.picture(vm,PREFIX+"a-porter");print("apercus/"+PREFIX+"a-porter.png")
    vm=leveling.session(22,leveling.GEAR,"{mockItem(720),mockItem(1978)}")
    vm.execute(client()+(leveling.TAUGHT.replace("Coup de pied","Kick").replace("Disparition","Vanish").replace("Exposer l’armure","Expose Armor").replace("Rang ","Rank ") if PREFIX else leveling.TAUGHT)+"start();free=1;levelUp(23);for i=1,40 do advance() end;settle();assert(shown())")
    reminders.picture(vm,PREFIX+"carte-de-niveau");print("apercus/"+PREFIX+"carte-de-niveau.png")

def world():
    """What the addon adds to the game itself: tooltips, signs on the bags, the followed goal, beside the character window."""
    import dock
    vm=ingame.session();vm.globals().mockWidth=ui.game_width
    vm.execute(client()+ingame.LOGIN+"""
better=DeltaSimPresets[3].gear[3]
local read,link=GetInventoryItemID,GetInventoryItemLink
GetInventoryItemID=function(u,k) if k==3 then return 8250 end;return read(u,k) end
GetInventoryItemLink=function(u,k) if k==3 then return mockItem(8250) end;return link(u,k) end
mockBags[0]={mockItem(17068),mockItem(15063),mockItem(18821),mockItem(9492),mockItem(118),mockItem(better),mockItem(12590),mockItem(19019)}
mockBags[1]={mockItem(13965),mockItem(18814),mockItem(118),mockItem(10108)}
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000);SlashCmdList.DELTASIM("contexte donjon");mockDrain(200000)
openBags(true)
""")
    ingame.bag_picture(vm,PREFIX+"sacs",said("Sac à dos","Backpack"),4);print("apercus/"+PREFIX+"sacs.png")
    better=vm.eval("better")
    ingame.sheet(PREFIX+"infobulles",[[ingame.shot(vm,better),ingame.shot(vm,17068),ingame.shot(vm,13965)]]);print("apercus/"+PREFIX+"infobulles.png")
    ingame.sheet(PREFIX+"infobulles-detail",[[ingame.shot(vm,17068,True)]]);print("apercus/"+PREFIX+"infobulles-detail.png")
    dock.picture(PREFIX+"fiche",before=client());print("apercus/"+PREFIX+"fiche.png")

def bar():
    """The bar of an answer without a fight, on a Paladin of level 40 who strikes: worse, better, uncertain."""
    sys.path.insert(0,"tools")
    import advice
    advice.SETUP=client()+advice.SETUP
    vm=advice.session("PALADIN","retribution",40,"Alliance","16=13042,1=3836,3=4835,5=2870,7=4831,8=8160,10=4833,11=2933",lang="en" if PREFIX else "fr")
    vm.globals().mockWidth=ui.game_width
    vm.execute("DeltaSimDB.lootAuto=true;C_SkillInfo={GetSkillLineInfoByID=function(id) local n=id==44 and 1 or 200;return {name=id==44 and '%s' or '%s',rank=n,maxRank=200,modifier=0} end};mockEvent('SKILL_LINES_CHANGED');mockEvent('PLAYER_REGEN_ENABLED');mockDrain(60000)"%(said("Haches","Axes"),said("Armes","Weapons")))
    pieces=(7721,870,10574)
    for id in pieces:vm.execute("GameTooltip:hover(mockItem(%d));mockDrain(60000);GameTooltip:Hide()"%id)
    ingame.sheet(PREFIX+"barre",[[ingame.shot(vm,id) for id in pieces]]);print("apercus/"+PREFIX+"barre.png")

LEVEL40='''
math.randomseed(40)
local L=S.logbook
local log={on=true,last=1,rows={},levels={},sheets={"40;;16=13042;;;ap=276,on=-"}}
local q={0,0,0,0,0,0,1e9,0};log.levels[40]=q
for _=1,19 do
 local seconds=12+math.random(0,13);local total=math.floor(seconds*94*(.8+.4*math.random()))
 q[1],q[2],q[3],q[4],q[5],q[6]=q[1]+1,q[2]+seconds,q[3]+total,q[4]+seconds^2,q[5]+total^2,q[6]+seconds*total
 q[7],q[8]=math.min(q[7],total/seconds),math.max(q[8],total/seconds)
 local judged,struck=math.floor(seconds/9)+1,math.floor(seconds/8)
 local seal,judgement,strike=math.floor(total*.22),math.floor(total*.2),math.floor(total*.14)
 log.rows[#log.rows+1]=table.concat({1,40,"normal",1890,1,1,seconds,total,"0="..(total-seal-judgement-strike)..",20424="..seal..",20467="..judgement.."/"..judged..",2495="..strike.."/"..struck,math.floor(seconds/3.4).."/0/0/"..seconds},";")
end
S.state.log=log;L.known=nil
S.state.reviews={}
for j,row in ipairs({{101,16,"%(ogre)s"},{88,21,"%(wolf)s"},{97,14,"%(brigand)s"},{79,19,"%(ogre)s"}}) do S.state.reviews[j]={at=j,label=row[3],dps=row[1],total=row[1]*row[2],duration=row[2],spells={}} end'''
def beta():
    """The DPS below level 60, on the same Paladin: a tooltip, his equipment, his fight, a real fight beside the estimate."""
    sys.path.insert(0,"tools")
    import advice
    advice.SETUP=client()+advice.SETUP
    vm=advice.session("PALADIN","retribution",40,"Alliance","16=13042,1=3836,3=4835,5=2870,7=4831,8=8160,11=2933",lang="en" if PREFIX else "fr",talents="--05233011201301351")
    vm.globals().mockWidth=ui.game_width
    vm.execute("""DeltaSimDB.lootAuto=true;C_SkillInfo={GetSkillLineInfoByID=function(id) local n=id==44 and 1 or 200;return {name=id==44 and '%s' or '%s',rank=n,maxRank=200,modifier=0} end}
mockBags[0]={mockItem(863),mockItem(870),mockItem(7721),mockItem(10574)}
mockEvent('SKILL_LINES_CHANGED');mockEvent('PLAYER_REGEN_ENABLED');mockEvent('BAG_UPDATE_DELAYED');mockDrain(60000);S.beta.set(true);mockDrain(90000);E=S.essential"""%(said("Haches","Axes"),said("Armes","Weapons")))
    pieces=(7721,870,10574)
    for id in pieces:vm.execute("GameTooltip:hover(mockItem(%d));mockDrain(60000);GameTooltip:Hide()"%id)
    ingame.sheet(PREFIX+"beta-infobulles",[[ingame.shot(vm,id) for id in pieces]]);print("apercus/"+PREFIX+"beta-infobulles.png")
    ingame.sheet(PREFIX+"beta-detail",[[ingame.shot(vm,7721,True)]]);print("apercus/"+PREFIX+"beta-detail.png")
    vm.execute("E.navigate(1);S.Draw();mockDrain(60000)");show(vm,"beta-equipement")
    # A level later, for who has no card by itself: its button at the head of the window. Then what the addon says, and when.
    vm.execute("local R=S.reminders;DeltaSimDB.reminders=nil;R.active,R.to,R.lines,R.rows=true,40,{{}},{};S.Draw()");show(vm,"nouveau-niveau")
    vm.execute("S.reminders.active=nil;E.navigate(4);E.settings=1;S.Draw()");show(vm,"reglages-alertes");vm.execute("E.settings=3;S.Draw()");show(vm,"reglages-affichage")
    vm.execute("E.navigate(3);S.Draw();mockDrain(60000)");show(vm,"beta-combat")
    # The same name for every rank, as in the client: his own spells and those of the estimate share a line.
    names=said("Attaque auto|Sceau d’autorité|Jugement d’autorité|Frappe sacrée|Sceau de piété|Jugement de piété","Auto Attack|Seal of Command|Judgement of Command|Holy Strike|Seal of Righteousness|Judgement of Righteousness").split("|")
    ids=(0,20424,20968,10333,25713,20286,20467,2495)
    vm.execute("local n={%s};C_Spell={GetSpellName=function(id) return n[id] or 'Technique '..id end}"%",".join("[%d]='%s'"%(i,names[j]) for i,j in zip(ids,(0,1,2,3,4,5,2,3))))
    # A level of his: the fight log adds up what he killed, and one minute is enough to place him among the real Paladins.
    vm.execute(LEVEL40%dict(zip(("ogre","wolf","brigand"),said("Ogre des collines|Loup des collines|Brigand","Hill Ogre|Hill Wolf|Brigand").split("|"))),name="level 40")
    vm.execute("S.review.whole=true;E.navigate(3);E.face('real');S.review.compare();mockDrain(60000);S.Draw()")
    show(vm,"beta-vrais-combats")

def outfits():
    """A Paladin with three outfits in the equipment manager: the lines of a tooltip, and the page where each one gets its role."""
    sys.path.insert(0,"tools")
    import advice,outfits as sets
    advice.SETUP=client()+advice.SETUP
    vm=advice.session("PALADIN","retribution",40,"Alliance","16=13042,1=3836,3=4835,5=2870,7=4831,8=8160,11=2933",lang="en" if PREFIX else "fr",talents="--05233011201301351")
    vm.globals().mockWidth=ui.game_width
    vm.execute("DeltaSimDB.lootAuto=true;C_SkillInfo={GetSkillLineInfoByID=function() return {name='%s',rank=200,maxRank=200,modifier=0} end}"%said("Armes","Weapons"))
    vm.execute("mockEvent('SKILL_LINES_CHANGED');mockEvent('PLAYER_REGEN_ENABLED');mockDrain(60000);DeltaSim.beta.set(true);mockDrain(90000)")
    vm.execute(sets.CLIENT,name="outfits client")
    names=said("Dégâts|Tank|Soins","Damage|Tank|Healing").split("|")
    pieces=(870,vm.eval('best("tank",40,1,1,true)[17]'),7721)
    vm.execute("""S,W,R,E=DeltaSim,DeltaSim.wardrobe,DeltaSim.roles,DeltaSim.essential;worn=copy(S.live.gear)
outfits={{id=0,icon=135875,name="%s",gear=copy(worn)},{id=1,icon=135893,name="%s",gear=best("tank",38,2,1,true)},{id=2,icon=135907,name="%s",gear=best("holy",38,2,1,true)}}
pack({%s});mockEvent("EQUIPMENT_SETS_CHANGED");mockEvent("BAG_UPDATE_DELAYED");mockDrain(90000)"""%(*names,",".join(map(str,pieces))))
    for i in pieces:vm.execute("GameTooltip:hover(mockItem(%d));mockDrain(60000);GameTooltip:Hide()"%i)
    ingame.sheet(PREFIX+"tenues",[[ingame.shot(vm,i) for i in pieces]]);print("apercus/"+PREFIX+"tenues.png")
    vm.execute("E.navigate(4);E.settings=6;S.Draw()");show(vm,"reglages-tenues")

def role():
    """What takes the place of the fight for a class that has none."""
    import classes
    vm=classes.session("DRUID",27)
    vm.execute(client()+"begin();E.navigate(3)");show(vm,"role")

def caster(token,roles):
    """A level 60 class that fights with spells, in roles that fight: the pages that it does not share with the others. The
    Shaman has one more that strikes: what he puts on his weapon."""
    import classes
    for role in roles:
        vm=classes.session(token,60)
        vm.execute(client()+'''
start();S.state.talentString=learn("%s",60);dress(60);reread();open()
S.context.write(DeltaSimDB,"dungeon");S.changed();DeltaSimDB.iterations=200;W=S.workshop
function calm() S.Draw();mockDrain(400000);S.Draw() end'''%role)
        for name,code in (("equipement","E.navigate(1)"),("combat","E.navigate(3)"),("preparation",'E.lab("prep")'),("habitudes",'E.lab("target")'),
         *([("arme",'E.lab("pieces",16);W.rooms.pieces.pick(16,"imbue")')] if role=="enhancement" else [])):
            vm.execute(code+";calm()");show(vm,"%s-%s-%s"%(token.lower(),role,name))
def held(who=(("WARRIOR","tank",(18168,275981,278297)),("PRIEST","holy",(19382,17743,13102))),sheet="tenir-soigner",own=""):
    """Who holds and who heals at level 60, in the outfit of a guide: three pieces of the bags, short then with Shift, and the pages of
    their fight."""
    import classes
    columns=[]
    for token,way,pieces in who:
        vm=classes.session(token,60);vm.globals().mockWidth=ui.game_width
        vm.execute(client()+'''
start();DeltaSimDB.lootAuto,DeltaSimDB.iterations=true,200;W=S.workshop
local b;for _,x in ipairs(S.class.builds) do if x.role=="%s" then b=b or x end end
worn={};for k,v in pairs(b.gear) do worn[k]=v end
S.state.talentString=b.code;mockBags[0]={%s}
reread();open();mockEvent("BAG_UPDATE_DELAYED")
function calm() S.Draw();mockDrain(400000);S.Draw() end;calm()'''%(way,",".join("mockItem(%d)"%i for i in pieces)),name=way)
        for i in pieces:vm.execute("GameTooltip:hover(mockItem(%d));mockDrain(200000);GameTooltip:Hide()"%i)
        columns.append([ingame.shot(vm,i) for i in pieces]);columns.append([ingame.shot(vm,i,True) for i in pieces])
        for name,code in (("equipement","E.navigate(1)"),("combat","E.navigate(3)"),("mon-combat","E.settings=2;E.navigate(4)")):
            vm.execute(code+";calm()");show(vm,"%s%s-%s"%(own,way,name))
    ingame.sheet(PREFIX+sheet,columns[::2]);ingame.sheet(PREFIX+sheet+"-detail",columns[1::2]);print("apercus/%s%s.png"%(PREFIX,sheet))
def paladin():held((("PALADIN","tank",(18168,275981,12640)),("PALADIN","holy",(19382,16727,13102))),"tenir-soigner-paladin","paladin-")
def bear():held((("DRUID","bear",(13046,275981,8345)),),"tenir-ours","druid-")
def totems():held((("SHAMAN","restoration",(22466,19382,13102)),),"soigner-chaman","shaman-")
def healed():
    """The real fights of who heals: a raid at level 60, before and after his mana was put beside it, the same list seen by the caster that he was the
    day before, then a dungeon at level 38. The numbers are an example, the sums are made by the addon."""
    import classes
    words=[said(a,b) for a,b in (("Le chef de guerre","The warchief"),("La matriarche","The matriarch"),("Ogre du Pic","Spire ogre"),("Myrmidon","Myrmidon"),("Gardien du temple","Temple guardian"))]
    vm=classes.session("DRUID",60)
    vm.execute(client()+'''
start();S.state.talentString=learn("restoration",60);dress(60);reread();open()
S.context.write(DeltaSimDB,"raid");S.changed();DeltaSimDB.iterations=200
local named={[9841]="%s",[9858]="%s",[1238215]="%s",[1328622]="%s",[18562]="%s",[9889]="%s",[9912]="%s",[9876]="%s"}
local old=C_Spell and C_Spell.GetSpellName
C_Spell=C_Spell or {};C_Spell.GetSpellName=function(id) return named[id] or old and old(id) end
local raid=DeltaSimProfiles.copy(S.sheet);raid.options.group=5
local function row(label,dps,seconds,parts,casts,more)
 local r={at=1,label=label,dps=dps,total=dps*seconds,duration=seconds,spells={},casts=casts}
 for id,part in pairs(parts) do r.spells[id]=dps*seconds*part end
 for k,v in pairs(more) do r[k]=v end
 return r
end
S.state.reviews={
 row("%s",476,214,{[9841]=.36,[9858]=.28,[1238215]=.17,[1328622]=.1,[18562]=.07,[9889]=.02},{[9841]=31,[9858]=13,[1238215]=5,[18562]=6,[9889]=1},{heals=true,boss=true,crowd=true,left=.41,carried={5,3},snapshot={sheet=raid,target=DeltaSimProfiles.copy(DeltaSimDB.target)}}),
 row("%s",388,158,{[9841]=.5,[9858]=.5},{},{heals=true,boss=true,left=.12}),
 row("%s",512,63,{[9912]=.7,[9876]=.3},{[9912]=22,[9876]=6},{})}
S.review.choose(1);E.navigate(3);E.face("real");S.Draw()'''%(*[said(a,b) for a,b in (("Récupération","Rejuvenation"),("Rétablissement","Regrowth"),("Croissance sauvage","Wild Growth"),("Floraison","Bloom"),("Prompte guérison","Swiftmend"),("Toucher guérisseur","Healing Touch"),("Colère","Wrath"),("Feu stellaire","Starfire"))],*words[:3]))
    show(vm,"soins-60-avant")
    vm.execute("S.review.compare();mockDrain(400000);S.Draw()");show(vm,"soins-60")
    vm.execute("S.roles.choose('balance');mockDrain(100000);E.navigate(3);E.face('real');S.Draw()");show(vm,"soins-60-autre-role")
    vm=classes.session("PRIEST",38)
    vm.execute(client()+'''
start();S.state.talentString=learn("holy",38);dress(38);reread();open();S.roles.choose("holy");mockDrain(100000)
local named={[6064]="%s",[2053]="%s",[6076]="%s",[1240723]="%s"}
C_Spell=C_Spell or {};local old=C_Spell.GetSpellName;C_Spell.GetSpellName=function(id) return named[id] or old and old(id) end
S.state.reviews={{at=1,label="%s",dps=94,total=94*52,duration=52,heals=true,left=.63,spells={[6064]=94*52*.42,[6076]=94*52*.24,[1240723]=94*52*.2,[2053]=94*52*.14},casts={[6064]=3,[6076]=4,[1240720]=2,[2053]=2}},
 {at=1,label="%s",dps=71,total=71*38,duration=38,heals=true,spells={}}}
E.navigate(3);E.face("real");S.Draw()'''%(*[said(a,b) for a,b in (("Soins","Heal"),("Soins inférieurs","Lesser Heal"),("Rénovation","Renew"),("Pénitence","Penance"))],*words[3:]))
    show(vm,"soins-38")
def mage():caster("MAGE",("frost","fire","arcane"))
def priest():caster("PRIEST",("shadow","holy"))
def shaman():caster("SHAMAN",("elemental","enhancement","restoration"))
def druid():caster("DRUID",("balance","cat","restoration"))
def warlock():caster("WARLOCK",("affliction","demonology","destruction"))

def of_class(token,level):
    """One sheet of four pages for a class that has no engine: the bags, a slot, the places, the role. Then two more."""
    import classes
    from PIL import Image
    vm=classes.session(token,level)
    vm.execute(FRENCH+"begin()")
    def sheet(name,steps):
        images=[]
        for j,step in enumerate(steps):
            vm.execute(step+";mockDrain(100000);S.Draw();assert(not S.lastDrawError,S.lastDrawError)")
            ui.bind(vm)
            part="classe-%s-%d-%s-%d"%(token.lower(),level,name,j)
            ui.draw(None,part,commands=display.checked_layout(vm,part),dims=tuple(ui.s.extent()),scale=1)
            images.append(Image.open("apercus/%s.png"%part).convert("RGB"))
        w,h=images[0].size
        whole=Image.new("RGB",(2*w,h*((len(images)+1)//2)))
        for j,img in enumerate(images):whole.paste(img,(w*(j%2),h*(j//2)))
        whole.save("apercus/classe-%s-%d-%s.png"%(token.lower(),level,name))
        from pathlib import Path
        for j in range(len(images)):Path("apercus/classe-%s-%d-%s-%d.png"%(token.lower(),level,name,j)).unlink()
        print("apercus/classe-%s-%d-%s.png"%(token.lower(),level,name))
    sheet("pages",["E.navigate(1)","E.pickSlot(16)","E.enter(1);E.navigate(2)","E.navigate(3)"])
    sheet("atelier",["for _,b in ipairs(H.builds()) do if b.role==R.now.key then H.choose(b);break end end;E.lab('talents')","E.lab('pieces',16)","E.navigate(4);E.settings=2","E.navigate(4);E.settings=4"])
    # What opens by itself: two tooltips, a quest reward, a loot roll and the card of a level, in the order of the role.
    vm.execute("S.frame:Hide();function carried(slot) for _,i in ipairs(S.loot.bags) do if i.slots[1]==slot then return i.id end end end")
    tips=[ingame.shot(vm,n) for n in (vm.eval("carried(5)"),vm.eval("carried(16)")) if n]
    vm.execute("local list={};for _,q in ipairs({{10,1},{8,4},{7,2}}) do local id=pick(q[1],level,q[2]);if id then list[#list+1]={id=id} end end;turnIn(list)")
    name="classe-%s-%d-"%(token.lower(),level);parts=[]
    def small(kind,draw,found):
        if vm.eval(found):draw(vm,name+kind);parts.append(name+kind)
    small("quete",quests.picture,"S.questFrame and S.questFrame:IsShown()")
    vm.execute("leave();mockStart(1,mockItem(pick(5,level,1)),40);for i=1,400 do advance() end")
    small("jet",rolls.picture,"S.rollFrame and S.rollFrame:IsShown()")
    if level<60:
        vm.execute("mockEnd(0);S.loot.active=nil;free=level>=10 and 1 or 0;reminding=true;levelUp(level+1);for i=1,200 do advance() end")
        small("carte",reminders.picture,"S.reminderFrame and S.reminderFrame:IsShown() and true or false")
    ingame.sheet(name+"fenetres",[tips]+[[Image.open("apercus/%s.png"%p).convert("RGB")] for p in parts])
    from pathlib import Path
    for p in parts:Path("apercus/%s.png"%p).unlink()
    print("apercus/%sfenetres.png"%name)

PARTS=("sixty","others","low","tour","small","world","bar","beta","outfits","role","held","paladin","bear","totems","healed","mage","priest","shaman","druid","warlock")
def run(names=()):
    if not ui.FONTS:raise SystemExit("The pictures need the fonts of tools/preview_fonts.sh")
    import parallel
    jobs=[(n,()) for n in PARTS if not names or n in names]
    # The six classes at five levels, only when asked: python tests/pictures.py classes [MAGE ...] [27 ...]
    if "classes" in names:
        import classes
        chosen=[n for n in names if n in classes.CLASSES] or classes.CLASSES
        jobs+=[("of_class",(token,level)) for token in chosen for level in [int(n) for n in names if n.isdigit()] or classes.LEVELS]
    parallel.run("pictures",jobs)
# The pictures of the guide: their name in docs/media and the width they are kept at.
MEDIA={"equipement":("equipement.jpg",1260),"emplacement":("emplacement.jpg",1260),"essai":("essai.jpg",1260),"objectifs":("objectifs.jpg",1260),"atelier-pieces":("atelier-pieces.jpg",1260),
 "atelier-talents":("atelier-talents.jpg",1260),"atelier-meilleurs-talents":("meilleurs-talents.jpg",1260),"atelier-preparation":("atelier-preparation.jpg",1260),"tenue-ideale":("tenue-ideale.jpg",1260),"combinaisons":("combinaisons.jpg",1260),"combat":("combat.jpg",1260),"tenue-d-un-autre":("tenue-d-un-autre.jpg",1260),"progression":("progression.jpg",1260),
 "niveau-27-equipement":("niveau-27.jpg",1260),"niveau-27-talents":("voie-talents.jpg",1260),"niveau-27-vrais-combats":("vrais-combats.jpg",1260),"niveau-27-vrai-dps":("vrai-dps.jpg",1260),"carte-de-niveau":("carte-23.png",None),"a-porter":("rappel-23.png",None),
 "recompense-de-quete":("quete-27.png",None),"jet-de-butin":("jet-de-butin.png",None),"infobulles":("infobulles.png",None),"infobulles-detail":("infobulles-detail.png",None),"barre":("barre-38.png",None),"tenir-soigner":("tenir-soigner.png",None),"beta-infobulles":("beta-infobulles.png",None),"tenues":("tenues.png",None),"reglages-tenues":("tenues-reglages.jpg",1260),"beta-vrais-combats":("vrais-joueurs.jpg",1260),"soins-60":("vrais-soins.jpg",1260),"role":("role.jpg",1260)}
def publish(start):
    """Copies the pictures of the guide that were just drawn to docs/media, the English ones to docs/media/en. One that no
    page shows stays in apercus."""
    from pathlib import Path
    from PIL import Image
    shown="".join(p.read_text(encoding="utf8") for p in [Path("README.md"),*Path("docs").glob("*.md")])
    for name,(target,width) in MEDIA.items():
        drawn=Path("apercus/%s.png"%(PREFIX+name))
        if not drawn.exists() or drawn.stat().st_mtime<start or "media/"+("en/" if PREFIX else "")+target not in shown:continue
        img=Image.open(drawn).convert("RGB")
        if width:img=img.resize((width,round(img.height*width/img.width)),Image.Resampling.LANCZOS)
        folder=Path("docs/media/en" if PREFIX else "docs/media");folder.mkdir(exist_ok=True)
        img.save(folder/target,**({"quality":88,"optimize":True} if target.endswith(".jpg") else {"optimize":True}))
        print(folder.as_posix()+"/"+target)
if __name__=="__main__":
    from time import time
    start=time()
    run([a for a in sys.argv[1:] if a in PARTS or a=="classes" or a.isupper() or a.isdigit()])
    if "--publish" in sys.argv:publish(start)
