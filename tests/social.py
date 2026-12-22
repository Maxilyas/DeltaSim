"""Three things around the numbers: the outfit of another player, one sentence for the chat, the way of the character.
What the client refuses stays refused, nothing is sent, no name is kept without a click, no old number is trusted.
Add --zip <archive>, or the names of functions to run."""
import sys
import display,goals,progression,ui,workshop

# ---- the world around the player. Other units, what the client says of them and how it says no.
OTHER='''
units,requests,cleared,loads={},{},0,{}
hidden={} -- values that the client hides from addons
function issecretvalue(v) return v~=nil and hidden[v]==true or false end
local guid,name,class,level=UnitGUID,UnitName,UnitClass,UnitLevel
local function mine(u) return u==nil or u=="player" end
function UnitGUID(u) if mine(u) then return guid() end return units[u] and units[u].guid end
function UnitExists(u) return mine(u) or units[u]~=nil end
function UnitIsPlayer(u) return mine(u) or units[u]~=nil and not units[u].npc end
function UnitClass(u) if mine(u) then return class(u) end if units[u] then return units[u].class,units[u].token end end
function UnitName(u) if mine(u) then return name(u) end return units[u] and units[u].name end
function UnitLevel(u) if mine(u) then return level(u) end return units[u] and units[u].level or 0 end
function UnitCanAttack(a,u) return units[u] and units[u].enemy or false end
function UnitTokenFromGUID(id) for u,o in pairs(units) do if o.guid==id then return u end end end
function CanInspect(u) return units[u]~=nil and not units[u].far and not units[u].enemy and not units[u].refused end
function CheckInteractDistance(u,k) assert(k==1,"the distance of an inspection");return units[u]~=nil and not units[u].far end
function ClearInspectPlayer() cleared=cleared+1 end
function NotifyInspect(u) assert(not mockCombat,"asked in combat");requests[#requests+1]=u end
local id,link=GetInventoryItemID,GetInventoryItemLink
function GetInventoryItemID(u,s) if mine(u) then return id(u,s) end return units[u] and units[u].gear[s] end
function GetInventoryItemLink(u,s)
 if mine(u) then return link(u,s) end
 local o=units[u]
 if o and o.gear[s] and not (o.late and o.late[s]) then return mockItem(o.gear[s],o.ench[s],o.suffix[s]) end
end
C_Item=C_Item or {}
C_Item.RequestLoadItemDataByID=function(id) loads[#loads+1]=id end
local people=1
function someone(o)
 people=people+1
 o.guid,o.level,o.class,o.token=o.guid or "Player-1-000"..people,o.level or 60,o.class or DeltaSim.class.name,o.token or DeltaSim.class.key
 o.gear,o.ench,o.suffix=o.gear or {},o.ench or {},o.suffix or {}
 return o
end
function target(o) units.target=o;mockEvent("PLAYER_TARGET_CHANGED") end
function frames(n) for i=1,n do advance() end end
-- The strip under the list: what it says, and whether its button is there.
function strip(text,button)
 S.Draw();assert(not S.lastDrawError,S.lastDrawError)
 local words,found={},false
 for _,c in ipairs(S.layout()) do if c.k=="label" then words[#words+1]=c.text;if c.text=="Lire sa tenue" or c.text=="Relire" then found=true end end end
 local all=table.concat(words,"\\n")
 assert(all:find(text,1,true),text.." is not in\\n"..all)
 assert(found==(button or false),text..(found and ": a button too many" or ": no button"))
end
function room() SlashCmdList.DELTASIM("");mockDrain(60000);W,B,P=S.workshop,S.bench,S.planner;Z=W.rooms.sets;K=S.inspect;H=S.share;E.lab("sets");S.Draw();settle() end
function read(o) target(o);press("Lire sa tenue");mockEvent("INSPECT_READY",o.guid);frames(3);settle();S.Draw() end
'''
KAELIS='''
local gear,ench=M.copy(gearT),{[16]=1900}
gear[16],gear[3],gear[13],gear[5],gear[15],gear[8]=17068,15058,11815,15056,272414,226831
kaelis=someone({name="Kaelis",gear=gear,ench=ench})
'''
def session(length=15,saved=None):
    vm=workshop.rogue(length,saved)
    vm.execute(OTHER+"login()"+KAELIS,name="others")
    return vm

# ---- the outfit of another player
def same_class():
    """A click, one question to the client, one outfit in the list, and the numbers of the engine."""
    vm=session()
    vm.execute('''
room()
local real=serialize({S.live.gear,S.live.ench,S.live.suffix,S.live.talents})
strip("Cible un joueur de ta classe, à côté de toi")
target(kaelis);strip("Kaelis, Voleur de niveau 60",true);strip("Vois ce que sa tenue donnerait sur toi.",true)
assert(#requests==0,"a target alone asks nothing")
press("Lire sa tenue");assert(#requests==1 and requests[1]=="target");strip("Je lis sa tenue")
-- The answer for somebody else, for a tooltip addon for instance, is not ours.
frames(20);mockEvent("INSPECT_READY","Player-1-9999");frames(20);assert(#K.seen==0 and K.wait)
mockEvent("INSPECT_READY",kaelis.guid);frames(3);settle();S.Draw()
assert(#K.seen==1 and not K.wait and cleared==1 and #requests==1 and not K.lastError,K.lastError)
strip("Sa tenue est dans la liste.",true)
local row=Z.picked
assert(row.name=="La tenue de Kaelis" and row.seen==K.seen[1] and row.outfit.ench[16]==1900 and not row.outfit.talents and not row.talents)
assert(seen("La tenue de Kaelis") and seen("tes talents"))
-- What the engine says of these fights: my talents, my race, my preparation, his pieces.
local function mine(b,o) b.gear,b.ench,b.suffix=M.copy(o.gear),M.copy(o.ench),M.copy(o.suffix);return M.build(b,DeltaSimDB) end
local X=DeltaSimEngine
local function check(v,z)
 local one,two=X.Run(M.build(W.real(),DeltaSimDB),v.n,S.seed),X.Run(z,v.n,S.seed)
 local delta,margin=S.pairedDiff(one.samples,two.samples,v.n)
 assert(math.abs(delta-v.delta)<1e-9 and math.abs(margin-v.margin)<1e-9,delta.." "..v.delta)
end
local his=mine(W.real(),kaelis);assert(his.race==S.live.race and S.same(his.talents,M.build(W.real(),DeltaSimDB).talents))
assert(row.value.n==200);check(row.value,his)
assert(#row.parts==6 and #row.diff==6)
for _,q in ipairs(row.parts) do
 assert(q.value and q.value.n>=B.firm and not q.error,q.slot)
 local b=W.real();b.gear[q.slot],b.ench[q.slot],b.suffix[q.slot]=kaelis.gear[q.slot],kaelis.ench[q.slot],nil
 check(q.value,M.build(b,DeltaSimDB))
end
assert(seen("Pièce par pièce"))
-- One piece alone on the character on trial, back, then the whole outfit: with the total of the bar, and undone.
local first;for _,q in ipairs(row.parts) do if q.slot==16 then first=q end end
press(S.describe.name(17068));settle();S.Draw()
assert(S.sheet.gear[16]==17068 and S.sheet.gear[3]==S.live.gear[3] and S.sheet.ench[16]==1900 and S.results.gain>0)
W.undo();settle();S.Draw();press("La tenue de Kaelis");press("Essayer");settle();S.Draw()
for _,slot in ipairs(M.slots) do assert(S.sheet.gear[slot]==kaelis.gear[slot],slot) end
assert(S.same(S.sheet.talents,S.live.talents) and W.trying() and S.results.gain>S.results.gainMargin)
W.undo();settle()
assert(not W.trying() and serialize({S.live.gear,S.live.ench,S.live.suffix,S.live.talents})==real)
-- Nothing of him is in the saved file until the player keeps the outfit. Then only the outfit, under this name.
local function file() return serialize(DeltaSimDB) end
assert(not file():find("Kaelis",1,true) and not file():find(kaelis.guid,1,true))
S.Draw();press("La tenue de Kaelis");local value=Z.picked.value.delta
press("Garder");settle();S.Draw()
assert(#K.seen==0 and #S.state.saved==1 and S.state.saved[1].name=="La tenue de Kaelis" and not S.state.saved[1].talents)
assert(not file():find(kaelis.guid,1,true) and Z.picked.saved==1 and Z.picked.value.delta==value,"the same outfit, the same number")
strip("Vois ce que sa tenue donnerait sur toi.",true)
kept=file()
''')
    other=session(saved=vm.eval("kept"))
    other.execute('''
room()
assert(#S.state.saved==1 and #K.seen==0);S.Draw();press("La tenue de Kaelis");settle();S.Draw()
assert(Z.picked.saved==1 and Z.picked.value and seen("tes talents") and Z.picked.outfit.gear[16]==17068)
press("Essayer");settle();assert(S.sheet.gear[16]==17068 and S.same(S.sheet.talents,S.live.talents));W.undo();settle();S.Draw()
press("La tenue de Kaelis");press("Supprimer");press(S.texts["sets.sure"]);assert(#S.state.saved==0 and not serialize(DeltaSimDB):find("Kaelis",1,true))
''')
    print("Same class: one question, his pieces on my character, the numbers of the engine, kept only by a click OK")

def refusals():
    """Every reason the client can have to say no, told before the click or after it. Never a second question alone."""
    vm=session()
    vm.execute('''
room()
local n=0
local function no(o,text,button) target(o);strip(text,button);assert(not K.read("target") and #requests==n,text) end
no(someone({name="Hogger",npc=true}),"Cible un joueur de ta classe")
no(someone({name="Brannoch",class="Chaman",token="SHAMAN"}),"DeltaSim ne compare ici que des tenues de Voleur")
assert(seen("Brannoch, Chaman de niveau 60"))
no(someone({name="Vol",enemy=true}),"Le jeu ne laisse pas inspecter un adversaire")
no(someone({name="Loin",far=true}),"Trop loin. Approche-toi, puis clique.",true)
no(someone({name="Refus",refused=true}),"Le jeu ne le permet pas pour l’instant.",true)
no(someone({name="Moi",guid=UnitGUID("player")}),"C’est toi.")
local ghost=someone({name="Ombre"});hidden[ghost.guid]=true
no(ghost,"Le jeu cache l’identité des joueurs ici");hidden={}
local masked=someone({name="Masque",token="hidden"});hidden["hidden"]=true;no(masked,"Le jeu cache l’identité");hidden={}
-- A name alone can be hidden: the outfit can still be read.
local unnamed=someone({name="Secret",gear=M.copy(gearT)});hidden["Secret"]=true;target(unnamed);strip("Ce joueur, Voleur de niveau 60",true);hidden={}
-- He was too far when the strip was drawn. The click looks again.
local far=someone({name="Loin",far=true,gear=M.copy(gearT)});target(far);far.far=nil
press("Lire sa tenue");n=n+1;assert(#requests==n);mockEvent("INSPECT_READY",far.guid);frames(3);assert(#K.seen==1)
-- Too fast: the server would drop the question.
target(kaelis);press("Lire sa tenue");assert(#requests==n);strip("Trop vite",true)
mockTime=mockTime+1;press("Lire sa tenue");assert(#requests==n);strip("Trop vite",true)
mockTime=mockTime+1.5;press("Lire sa tenue");n=n+1;assert(#requests==n)
-- One question at a time, and no answer: said once, never asked again by itself.
assert(not K.read("target") and #requests==n)
frames(400);strip("Pas de réponse du jeu",true);assert(not K.wait and cleared==2 and mockDrain(50)==1 and #requests==n)
-- Late, his answer finds nobody waiting.
mockEvent("INSPECT_READY",kaelis.guid);frames(20);assert(#K.seen==1 and mockDrain(50)==1)
-- Gone before the answer.
mockTime=mockTime+5;press("Lire sa tenue");n=n+1;target(nil);strip("Je lis sa tenue");mockEvent("INSPECT_READY",kaelis.guid);frames(20)
strip("Parti avant la réponse");assert(seen("Kaelis, Voleur de niveau 60") and not K.wait and #K.seen==1)
target(someone({name="Autre",gear=M.copy(gearT)}));strip("Vois ce que sa tenue",true);target(nil);strip("Cible un joueur de ta classe")
-- Another target, and he is still in the group: his outfit all the same.
mockTime=mockTime+5;target(kaelis);press("Lire sa tenue");n=n+1;units.party1=kaelis;target(someone({name="Autre"}));mockEvent("INSPECT_READY",kaelis.guid);frames(3)
assert(#K.seen==2 and K.seen[1].name=="Kaelis" and K.seen[1].gear[16]==17068 and Z.picked and #requests==n);units.party1=nil
-- Everything taken off, or nothing read: the client is asked again for its answer only, then it is said.
local bare=someone({name="Nu"});mockTime=mockTime+5;target(bare);press("Lire sa tenue");n=n+1;mockEvent("INSPECT_READY",bare.guid);frames(20);assert(K.wait)
frames(300);strip("Le jeu n’a donné aucune pièce",true);assert(#requests==n and mockDrain(50)==1)
-- The same player twice is one line. Six outfits at most.
for j=1,8 do mockTime=mockTime+5;read(someone({name="Joueur "..j,gear=M.copy(gearT)}));n=n+1 end
assert(#K.seen==6 and K.seen[1].name=="Joueur 8" and K.seen[6].name=="Joueur 3")
mockTime=mockTime+5;local same=units.target;press("Relire");n=n+1;mockEvent("INSPECT_READY",same.guid);frames(3);settle();assert(#K.seen==6 and K.seen[1].guid==same.guid and #requests==n)
assert(not K.lastError and not serialize(DeltaSimDB):find("Joueur",1,true))
''')
    print("Refusals: no target, creature, class, enemy, far, hidden, too fast, silent, gone, empty: said, never repeated OK")

def combat():
    """In combat nothing is asked, what was asked is forgotten, and nothing comes back alone after it."""
    vm=session()
    vm.execute('''
room();target(kaelis)
local function fight() mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED") end
local function peace() mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED") end
fight();assert(not S.frame:IsShown() and not K.read("target") and #requests==0)
mockEvent("PLAYER_TARGET_CHANGED");mockEvent("INSPECT_READY",kaelis.guid);assert(#K.seen==0 and mockDrain(50)==1);peace()
SlashCmdList.DELTASIM("");mockDrain(60000);E.lab("sets");S.Draw();settle()
press("Lire sa tenue");assert(K.wait and #requests==1);frames(5);fight();assert(not K.wait)
mockEvent("INSPECT_READY",kaelis.guid);frames(50);assert(#K.seen==0 and #requests==1);peace();mockDrain(60000);frames(50)
assert(#K.seen==0 and #requests==1 and not K.lastError)
-- Combat between the answer and the reading.
SlashCmdList.DELTASIM("");mockDrain(60000);E.lab("sets");S.Draw();settle();mockTime=mockTime+5
press("Lire sa tenue");mockEvent("INSPECT_READY",kaelis.guid);mockCombat=true;frames(5);assert(#K.seen==0 and not K.wait);mockCombat=nil
assert(#requests==2 and mockDrain(60000))
''')
    print("Combat: no question, no reading, nothing left behind OK")

def missing():
    """Links that come late, pieces that the data do not know, places that the client hides."""
    vm=session()
    vm.execute('''
room()
-- The id is there, the whole link comes a moment later: with its enchant and its suffix.
local gear=M.copy(gearT);gear[16],gear[15]=17068,15421
local slow=someone({name="Tard",gear=gear,ench={[16]=1900},late={[16]=true,[15]=true}})
target(slow);press("Lire sa tenue");mockEvent("INSPECT_READY",slow.guid);frames(5)
local called={};for _,id in ipairs(loads) do called[id]=(called[id] or 0)+1 end
assert(K.wait and #K.seen==0 and called[17068]==1 and called[15421]==1);slow.late=nil;frames(30);settle()
assert(#K.seen==1 and K.seen[1].ench[16]==1900 and K.seen[1].bare==0 and not S.inspect.note(K.seen[1]) and #requests==1)
-- A link that never comes: the piece counts, its enchant does not, and it is told.
mockTime=mockTime+5
local never=someone({name="Jamais",gear=gear,ench={[16]=1900},late={[16]=true}});read(never);frames(300);settle();S.Draw()
assert(#K.seen==2 and K.seen[1].gear[16]==17068 and not K.seen[1].ench[16] and K.seen[1].bare==1 and seen("1 enchantement illisible, non compté."))
-- An enchant that the data do not know, a suffix with its points, one that never came, a piece from nowhere.
mockTime=mockTime+5
gear=M.copy(gearT);gear[15],gear[9],gear[1]=15603,11764,999999
local odd=someone({name="Étrange",gear=gear,ench={[16]=424242},suffix={[15]=-12718}})
read(odd);assert(K.wait);frames(300);settle();S.Draw()
local o=K.seen[1]
assert(o.name=="Étrange" and not o.ench[16] and o.bare==1 and o.gear[15]==15603 and o.suffix[15]==12718,serialize(o))
assert(not o.gear[1] and o.miss[1] and not o.gear[9] and o.miss[9],"no whole link, or no data: the piece is not counted")
local z,real=Z.picked,W.real()
for slot in pairs(o.miss) do assert(z.outfit.gear[slot]==real.gear[slot] and z.outfit.ench[slot]==real.ench[slot],"my own piece stays there") end
for _,q in ipairs(z.parts) do assert(not o.miss[q.slot] and q.slot~=16,"an unknown piece is no difference") end
assert(#z.parts==1 and z.parts[1].slot==15 and z.outfit.suffix[15]==12718)
assert(S.inspect.note(o)=="2 pièces inconnues : les tiennes restent à leur place. 1 enchantement illisible, non compté.",S.inspect.note(o))
assert(seen("2 pièces inconnues"))
-- A place that the client hides, whatever it holds.
mockTime=mockTime+5
gear=M.copy(gearT);gear[13]=11815;hidden[11815]=true
local shy=someone({name="Discret",gear=gear});local get=GetInventoryItemLink
function GetInventoryItemLink(u,s) local link=get(u,s);if u~="player" and s==13 then hidden[link]=true end;return link end
read(shy);settle();assert(K.seen[1].miss[13] and not K.seen[1].gear[13] and not K.seen[1].miss[14]);GetInventoryItemLink=get;hidden={}
assert(not K.lastError)
''')
    print("Missing data: late links, unknown enchant, suffix and piece, hidden place: told, never guessed OK")

NATIVE='''
-- The inspect window of the game. Whatever DeltaSim writes on it stops the test.
local function plain(o) o=o or {};o.shown=o.shown~=false;function o:IsShown() return o.shown end;return o end
inspection={unit=nil,shown=false,ModeTabs=plain({Tabs={plain(),plain(),plain({shown=false})}})}
function inspection:IsShown() return self==InspectFrame and inspection.shown end
InspectFrame=setmetatable({},{__index=inspection,__newindex=function(_,k) error("DeltaSim wrote InspectFrame."..tostring(k),2) end})
function inspect(o) inspection.unit,units.target="target",o;inspection.shown=true;mockEvent("PLAYER_TARGET_CHANGED");mockEvent("INSPECT_READY",o.guid);frames(3) end
function uninspect() inspection.unit,inspection.shown=nil,false end
function badge() for _,f in ipairs(mockFrames) do if f.tip==S.texts["other.badge"] then return f end end end
'''
def window():
    """The inspect window of the game stays the player's: read without a question, never closed, never written to."""
    vm=session()
    vm.execute(NATIVE+'''
-- The button beside it: same class, level 60, out of combat. It opens the room on his outfit.
inspect(someone({name="Brannoch",class="Chaman",token="SHAMAN"}));assert(not badge(),"another class has no button")
mockCombat=true;inspect(kaelis);assert(not badge(),"nothing is created in combat");mockCombat=nil
inspect(kaelis);local b=assert(badge());assert(b.shown and not S.frame and #requests==0)
b.scripts.OnClick(b,"LeftButton");frames(3);mockDrain(400000);W,B,Z,K,H=S.workshop,S.bench,S.workshop.rooms.sets,S.inspect,S.share
assert(S.frame:IsShown() and E.page==5 and W.room=="sets" and Z.view=="list")
S.Draw();assert(#K.seen==1 and Z.picked.name=="La tenue de Kaelis" and #requests==0 and cleared==0,"the window of the game had his pieces already")
-- Read again from the room while that window shows him: still no question, and the client keeps following him.
press("Relire");frames(3);settle();assert(#K.seen==1 and #requests==0 and cleared==0)
-- It shows somebody else than the target: his turn.
units.party1=kaelis;inspection.unit="party1"
target(someone({name="Autre",gear=M.copy(gearT)}));strip("La fenêtre d’inspection du jeu montre quelqu’un d’autre");assert(not K.read("target") and #requests==0)
uninspect();strip("Vois ce que sa tenue",true)
-- The talents of somebody in the window of talents count as well, once it is on screen.
PlayerSpellsFrame={inspectUnit="party1",shown=true,IsShown=function(self) return self.shown end};strip("montre quelqu’un d’autre")
PlayerSpellsFrame.shown=false;strip("Vois ce que sa tenue",true)
-- A question of ours never ends the one that the game has just asked: its unit is written before the window shows.
press("Lire sa tenue");assert(#requests==1);mockEvent("INSPECT_READY",units.target.guid);frames(3);assert(#K.seen==2 and cleared==0)
PlayerSpellsFrame=nil;mockTime=mockTime+5;press("Relire");mockEvent("INSPECT_READY",units.target.guid);frames(3);assert(#requests==2 and cleared==1)
-- The button leaves with the class, with combat, and comes back.
inspect(someone({name="Brannoch",class="Chaman",token="SHAMAN"}));assert(not b.shown)
inspect(kaelis);assert(b.shown and badge()==b);mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");assert(not b.shown);mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED");mockDrain(60000)
assert(not K.lastError,K.lastError)
''')
    low=display.session(first=True,level=27)
    low.execute(progression.SETUP+"S=DeltaSim;"+OTHER+NATIVE+'''
worn={[16]=1935,[5]=2041};login();E,M=S.essential,DeltaSimProfiles
inspect(someone({name="Kaelis",level=27,gear={[16]=1935}}));assert(not badge(),"no comparison of outfits before level 60")
SlashCmdList.DELTASIM("");E.lab("sets");S.Draw();assert(S.workshop.room~="sets")
''')
    print("Inspect window of the game: read as it is, a button for the same class, nothing written, nothing closed OK")

def hands():
    """Two hands, unique blades, rings in the other order, one name for two outfits."""
    vm=session()
    vm.execute('''
local db=DeltaSimCatalog.items
room()
-- The same rings and trinkets on the other side are no difference.
local gear=M.copy(gearT);gear[11],gear[12],gear[13],gear[14]=gear[12],gear[11],gear[14],gear[13]
read(someone({name="Miroir",gear=gear}));assert(#Z.picked.diff==0 and seen("Aucune différence") or #Z.picked.diff==0,#Z.picked.diff)
-- One ring in common on the other side, one new: one line, against the ring that leaves.
mockTime=mockTime+5;gear=M.copy(gearT);gear[11],gear[12]=gear[12],18821;read(someone({name="Anneau",gear=gear}))
assert(#Z.picked.parts==1 and Z.picked.parts[1].slot==11 and Z.picked.shown.gear[11]==18821,serialize(Z.picked.shown.gear))
-- Alone, a change is the whole change.
assert(Z.picked.value and seen("Ce qui change"))
-- A unique blade that goes from one hand to the other changes with its neighbour.
mockTime=mockTime+5
local real=W.real()
gear=M.copy(gearT);gear[16],gear[17]=gear[17],12590;local other=gear[16]
assert(M.fits(db[other],16) and M.fits(db[12590],17))
local was=db[other].unique;db[other].unique=true
read(someone({name="Croisé",gear=gear}))
assert(#Z.picked.parts==1 and Z.picked.parts[1].pair and Z.picked.parts[1].slot==16 and Z.picked.parts[1].value and seen("Les deux mains"),#Z.picked.parts);db[other].unique=was
-- Two outfits kept under one name: each has its own number, and its own line.
S.state.saved={{name="Une",gear=(function() local g=M.copy(gearT);g[16]=19019;return g end)(),ench={},suffix={},talents=M.copy(S.sheet.talents),options=M.copy(S.sheet.options)},
 {name="Une",gear=(function() local g=M.copy(gearT);g[16]=17068;return g end)(),ench={},suffix={},talents=M.copy(S.sheet.talents),options=M.copy(S.sheet.options)}}
Z.stamp=(Z.stamp or 0)+1;S.Draw();settle();S.Draw()
local one,two;for _,q in ipairs(Z.rows) do if q.saved==1 then one=q elseif q.saved==2 then two=q end end
assert(one.pick~=two.pick and one.key~=two.key and one.value.delta~=two.value.delta)
''')
    for token in ("HUNTER","PALADIN"):
        for mode in ("DPS","EP"):
            vm=display.session(token,first=True);vm.globals().mode=mode
            vm.execute(workshop.SETUP+workshop.CLASSES+OTHER+"gearT={};for s,id in pairs(DeltaSimPresets[1].gear) do gearT[s]=id end;gearT[1]=nil;gearT[8]=nil;login()",name="others")
            vm.execute('''
if S.sheet.needsTalents then S.replace(M.preset(1,true,S.sheet.race)) end
room()
local twin=DeltaSimPresets[1]
read(someone({name="Double",gear=M.copy(twin.gear),ench=M.copy(twin.ench)}))
local row=Z.picked
assert(row.seen and row.value and #row.parts>=2 and (S.ep or row.value.n>=B.firm),#row.parts)
for _,q in ipairs(row.parts) do assert(q.value or q.error,q.slot);assert(not (S.ep and q.value and q.value.margin)) end
local two;for id,i in pairs(DeltaSimCatalog.items) do if i.hand==4 and i.kind and M.fits(i,16) and (not two or id<two) then two=id end end
if two and (DeltaSimCatalog.items[gearT[16]] or {}).hand~=4 then
 mockTime=mockTime+5;local gear=M.copy(gearT);gear[16],gear[17]=two,nil;read(someone({name="Lourd",gear=gear}))
 assert(#Z.picked.parts==1 and Z.picked.parts[1].slot==16 and (Z.picked.parts[1].pair or not gearT[17]),#Z.picked.parts)
end
assert(not K.lastError)
''')
            workshop.picture(vm,"other player "+token+" "+mode)
    print("Hands: two-handed, unique, sides, one name twice, Hunter and Paladin, DPS and points OK")
